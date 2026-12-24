#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""endnote_suc_khoe.py — SỨC KHOẺ thư viện EndNote và tra cứu CHỈ-ĐỌC trên cơ sở dữ liệu của nó (19/10/2026).

Bác sĩ 19/10/2026: «Hãy làm tất cả 6 việc giúp tôi» (kết nối EndNote ↔ Claude thông suốt). Mô-đun này là nền dùng chung cho
máy chủ MCP `tools/mcp/endnote_ebm_mcp.py`, nút `Chuyen Nhom Vao Thung Rac.command` và giác quan EndNote của hòm việc.

Nguyên tắc:
  • Đọc BẢN CHÉP của `<thư viện>.Data/sdb/sdb.eni` — KHÔNG BAO GIỜ ghi tệp này, và KHÔNG mở SQLite có khoá trên tệp thật (22/12/2026).
  • Không gửi sự kiện AppleScript nào ở đây (không khởi động EndNote, không chiếm giao diện bác sĩ).
  • «Không đo được» ⇒ trả lý do, không bao giờ coi là «ổn».
  • NHÓM đọc theo group_id trên BẢN SAO TẠM của sdb.eni (`ban_sao_csdl`, 21/10/2026) — tên trùng là các nhóm RIÊNG, không
    bao giờ cộng thành viên (AppleScript `get records in "<tên>"` trả HỢP nên che việc nhóm bị tách đôi).

Đo 19/10/2026 (bản sao thư viện): bảng `refs` (id, trash_state, title, year, accession_number,
electronic_resource_number…), `file_res` (refs_id, file_path) — mỗi hàng là một tệp đính kèm. Thư viện bác sĩ nằm ở
OneDrive/EndNote/ theo lựa chọn của bác sĩ (19/10/2026) ⇒ phải canh BẢN SAO XUNG ĐỘT của OneDrive và tệp bị OneDrive đẩy
lên mây (dataless) — hai rủi ro Clarivate cảnh báo cho thư viện đặt trong thư mục đồng bộ.

Chạy tay: `python3 tools/endnote_suc_khoe.py [--json]` — in tình trạng; mã 0 ổn · 1 có cảnh báo · 2 không đo được.
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import os
import re
import shutil
import sqlite3
import struct
import sys
import tempfile
import time
import unicodedata
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

CAU_HINH = Path.home() / ".ebm-endnote.json"
SF_DATALESS = 0x40000000  # cờ macOS: tệp chỉ còn trên mây (File Provider đã đẩy đi), mở ra mới tải về
TIEN_TO_NHOM_THUNG_RAC = "_Cho thung rac"
TEP_PHU_SQLITE = ("-wal", "-shm", "-journal")
# Đo 21/10/2026 trên bản sao thư viện (171 nhóm): `<rule>TYPE;3</rule>` = nhóm tự tạo (CUSTOM), `TYPE;6` = nhóm tìm trực tuyến.
LOAI_NHOM = {"3": "custom", "6": "online"}
# Bản sao xung đột của OneDrive/iCloud: «Tên 2.enl», «Tên (1).enl», «Tên-<tên máy>.enl», «Tên (conflicted copy …).enl».
_XUNG_DOT = r"(?: \d+| \(\d+\)|-[A-Za-z0-9][A-Za-z0-9 ._'’-]*| \(conflicted copy[^)]*\))"


def tep_cho_vao_nhom() -> Path:
    """HÀNG CHỜ ĐƯA VÀO NHÓM (24/10/2026): bản ghi cần thêm vào một nhóm EndNote ĐÃ CÓ — AppleScript không cộng thêm được (post
    luôn sinh nhóm mới cùng tên) ⇒ bác sĩ kéo tay. Ghi bởi `nap_endnote_chu_de.ghi_cho_vao_nhom`; mô-đun này chỉ ĐỌC. Riêng máy,
    ngoài OneDrive. `EBM_ENDNOTE_CHO_VAO_NHOM` trỏ sang tệp khác (thư viện thử nghiệm, kiểm thử) — đọc LÚC GỌI."""
    return Path(os.environ.get("EBM_ENDNOTE_CHO_VAO_NHOM") or (Path.home() / ".ebm-endnote-cho-vao-nhom.json"))


def thu_vien_cau_hinh(tep: Path | None = None) -> Path | None:
    """Đường dẫn `.enl` khai ở ~/.ebm-endnote.json (chưa khai / hỏng ⇒ None)."""
    try:
        d = json.loads((tep or CAU_HINH).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    tv = d.get("thu_vien") if isinstance(d, dict) else None
    return Path(tv) if isinstance(tv, str) and tv.endswith(".enl") else None


def sdb(thu_vien: Path) -> Path:
    return thu_vien.with_suffix(".Data") / "sdb" / "sdb.eni"


class _KetNoiBanChep(sqlite3.Connection):
    """Kết nối tới một bản chép tạm; đóng kết nối thì dọn luôn thư mục tạm."""
    thu_muc_tam: tempfile.TemporaryDirectory | None = None

    def close(self) -> None:
        super().close()
        tam, self.thu_muc_tam = self.thu_muc_tam, None
        if tam is not None:
            tam.cleanup()


def _mo_ban_chep(thu_vien: Path, so_lan: int = 3, ngu=time.sleep) -> _KetNoiBanChep:
    """Chép sdb.eni (+ -wal/-shm/-journal nếu có) ra thư mục tạm rồi mở `mode=ro` BẢN CHÉP. Tệp gốc đổi trong lúc chép ⇒ chép lại;
    vẫn đổi sau `so_lan` lượt ⇒ OSError (KHÔNG ĐO ĐƯỢC)."""
    goc = sdb(thu_vien)
    if not goc.is_file():
        raise OSError(f"không thấy cơ sở dữ liệu {goc}")
    tam = tempfile.TemporaryDirectory(prefix="ebm-sdb-")
    try:
        dich = Path(tam.name) / "sdb.eni"
        so_lan = max(1, so_lan)
        for lan in range(so_lan):
            truoc = _dau_tep(goc)
            for duoi, co, _mt in truoc:
                Path(str(dich) + duoi).unlink(missing_ok=True)
                if co is None:
                    continue
                try:
                    shutil.copyfile(str(goc) + duoi, str(dich) + duoi)
                except FileNotFoundError:
                    break  # tệp phụ vừa biến mất ⇒ dấu tệp sẽ khác ⇒ chép lại
            if _dau_tep(goc) == truoc:
                break
            if lan + 1 < so_lan:
                ngu(0.5)
        else:
            raise OSError("sdb.eni đổi liên tục trong lúc chép (EndNote đang ghi) — KHÔNG ĐO ĐƯỢC, thử lại sau")
        kn = sqlite3.connect(dich.as_uri() + "?mode=ro", uri=True, factory=_KetNoiBanChep)
    except BaseException:
        tam.cleanup()
        raise
    kn.thu_muc_tam = tam
    return kn


def _ket_noi(thu_vien: Path) -> sqlite3.Connection:
    """Kết nối CHỈ ĐỌC tới BẢN CHÉP của sdb.eni — người gọi đóng bằng `close()`.

    22/12/2026: trước đây hàm này mở `mode=ro` THẲNG tệp thật. Kết nối như vậy giữ khoá đọc (SHARED) suốt câu SELECT; EndNote
    COMMIT đúng lúc đó bị SQLite từ chối («database is locked»), không thử lại, và giữ giao dịch mở cho tới khi khởi động lại —
    hai lần treo trong một ngày (13:55, 18:18). «Chỉ đọc» không có nghĩa là không cản người ghi.
    EndNote đang giữ giao dịch đã tràn xuống đĩa ⇒ GiaoDichDangMo (OSError), như «database is locked» trước đây."""
    if giao_dich_mo(thu_vien):
        raise GiaoDichDangMo("EndNote đang giữ một giao dịch ghi — sdb.eni là ảnh chụp giữa giao dịch, KHÔNG ĐO ĐƯỢC")
    return _mo_ban_chep(thu_vien)


def vi_tri_dong_bo(thu_vien: Path, nha: Path | None = None) -> str | None:
    """Tên dịch vụ đồng bộ đám mây chứa thư viện («OneDrive», «iCloud», «Dropbox», «Google Drive») hoặc None.

    iCloud «Desktop & Documents» giữ đường dẫn ~/Documents nhưng tệp nằm trong iCloud Drive — đo 19/10/2026 bằng inode trùng
    với `~/Library/Mobile Documents/com~apple~CloudDocs/Documents/<tên>` ⇒ phải so tệp, không chỉ so đường dẫn."""
    nha = nha or Path.home()
    s = str(thu_vien)
    if "/Library/CloudStorage/OneDrive" in s or "\\OneDrive" in s:
        return "OneDrive"
    if "/Library/Mobile Documents/" in s:
        return "iCloud"
    if "/Library/CloudStorage/Dropbox" in s or "/Dropbox/" in s:
        return "Dropbox"
    if "/Library/CloudStorage/GoogleDrive" in s:
        return "Google Drive"
    try:
        rel = thu_vien.resolve().relative_to((nha / "Documents").resolve())
        ban_icloud = nha / "Library" / "Mobile Documents" / "com~apple~CloudDocs" / "Documents" / rel
        if ban_icloud.exists() and os.path.samefile(ban_icloud, thu_vien):
            return "iCloud"
    except (ValueError, OSError):
        pass
    return None


def ban_sao_xung_dot(thu_vien: Path) -> list[Path]:
    """Bản sao xung đột đồng bộ của thư viện (cạnh `.enl`) và của cơ sở dữ liệu (trong `.Data/sdb`)."""
    ra: list[Path] = []
    goc = thu_vien.parent
    mau_enl = re.compile("^" + re.escape(thu_vien.stem) + _XUNG_DOT + r"\.(enl|Data)$")
    mau_sdb = re.compile(r"^(sdb|pdb)" + _XUNG_DOT + r"\.eni$")
    try:
        ra += sorted(p for p in goc.iterdir() if mau_enl.match(p.name))
    except OSError:
        pass
    try:
        ra += sorted(p for p in sdb(thu_vien).parent.iterdir() if mau_sdb.match(p.name))
    except OSError:
        pass
    return ra


def tep_chua_tai(thu_vien: Path, gioi_han: int = 20000) -> int | None:
    """Số tệp của thư viện mà dịch vụ đồng bộ đã đẩy lên mây (cờ dataless) — None nếu không đo được (không phải macOS)."""
    if not hasattr(os.stat_result, "st_flags"):
        return None
    dem = 0
    tep = [thu_vien] + [p for p in thu_vien.with_suffix(".Data").rglob("*") if p.is_file()][:gioi_han]
    for p in tep:
        try:
            if os.lstat(p).st_flags & SF_DATALESS:
                dem += 1
        except OSError:
            continue
    return dem


def dem_ban_ghi(thu_vien: Path) -> dict:
    """{"trong_thu_vien", "thung_rac", "co_tep"} đếm trên cơ sở dữ liệu (mode=ro)."""
    kn = _ket_noi(thu_vien)
    try:
        song = kn.execute("SELECT count(*) FROM refs WHERE trash_state = 0").fetchone()[0]
        rac = kn.execute("SELECT count(*) FROM refs WHERE trash_state <> 0").fetchone()[0]
        co_tep = kn.execute("SELECT count(DISTINCT f.refs_id) FROM file_res f JOIN refs r ON r.id = f.refs_id "
                            "WHERE r.trash_state = 0").fetchone()[0]
    finally:
        kn.close()
    return {"trong_thu_vien": song, "thung_rac": rac, "co_tep": co_tep}


def _chuan_doi(doi: str) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (doi or "").strip(), flags=re.I).lower()


def _cot_refs(kn: sqlite3.Connection) -> set[str]:
    """Tên cột của bảng `refs` — đọc cột tuỳ chọn (author, year) chỉ khi có, không làm hỏng lượt đọc trên thư viện thiếu cột."""
    try:
        return {str(r[1]) for r in kn.execute("PRAGMA table_info(refs)")}
    except sqlite3.Error:
        return set()


# `file_res.file_type` (đo trên thư viện thật 16/12/2026): 1 = tệp CHÉP vào `<thư viện>.Data/PDF/` (đường dẫn tương đối) ·
# 2 = tệp LIÊN KẾT ngoài thư viện (đường dẫn tuyệt đối — vd bản tóm tắt tiếng Việt `…_TomTatChungCu.pdf`).
FILE_TYPE_LIEN_KET = 2
_O_DIA_WINDOWS = re.compile(r"[A-Za-z]:[\\/]")


def duong_dan_file_res(file_path, file_type) -> str:
    """Đường dẫn tệp đính kèm như EndNote HIỂU nó. Tệp LIÊN KẾT (`file_type` 2) là đường dẫn TUYỆT ĐỐI, nhưng EndNote có lúc lưu
    trong `sdb.eni` THIẾU dấu «/» đầu (đo 16/12/2026: 5/436 liên kết tóm tắt gắn cùng ngày mang «Users/…», 431 mang «/Users/…»;
    AppleScript `File Attachments` trả CẢ HAI kiểu là «file://localhost/Users/…» — EndNote mở được). Đọc nguyên văn thì bộ đối chiếu
    ba nơi ghép nó vào `.Data/PDF/` ⇒ báo «tệp KHÔNG còn trên đĩa» oan và vault mất liên kết PDF tóm tắt. Luật: liên kết không bắt
    đầu bằng «/», ổ đĩa Windows hay «\\\\» ⇒ thêm «/» đầu; tệp chép (loại khác) giữ nguyên tương đối."""
    p = str(file_path or "")
    if (file_type == FILE_TYPE_LIEN_KET and p and not p.startswith(("/", "\\\\"))
            and not _O_DIA_WINDOWS.match(p)):
        return "/" + p
    return p


def sql_tep_dinh_kem(kn) -> str:
    """Câu SELECT (refs_id, file_path, file_type) của `file_res`; thư viện/fixture tối giản không có cột `file_type` ⇒ NULL (đường
    dẫn giữ nguyên văn như trước 16/12/2026)."""
    co = {r[1] for r in kn.execute("PRAGMA table_info(file_res)")}
    return ("SELECT refs_id, file_path, %s FROM file_res ORDER BY refs_id, file_pos, rowid"
            % ("file_type" if "file_type" in co else "NULL"))


def tac_gia_dau(author) -> str:
    """Ô Author của EndNote (mỗi tác giả một dòng, ngăn bằng \\r hoặc \\n; tác giả tổ chức thường mang dấu phẩy cuối như «Bộ Y tế,»)
    → tác giả ĐẦU, thêm « và cs.» khi có ≥ 2 tác giả. Trống ⇒ "". Thuần, không đoán tên."""
    ds = [x.strip().rstrip(",").strip() for x in re.split(r"[\r\n]+", str(author or ""))]
    ds = [x for x in ds if x]
    if not ds:
        return ""
    return ds[0][:80] + (" và cs." if len(ds) > 1 else "")


def tra_dinh_danh(thu_vien: Path, dinh_danh: list[str], tac_gia: bool = False) -> dict[str, list[dict]]:
    """{PMID|DOI: [{rec, tieu_de, nam, thung_rac, so_tep, tep, acc}]} — tra trên cơ sở dữ liệu, không qua giao diện EndNote.

    `tac_gia=True` (05/12/2026) thêm khoá `tac_gia`: tác giả ĐẦU kèm «và cs.» khi có nhiều tác giả (`tac_gia_dau`) — bảng TLTK
    trên vault hiện [n] · tác giả · năm · tiêu đề thay cho DOI/PMID trần — và khoá `tap_chi` (tên tạp chí, cột `secondary_title`;
    hồ sơ TLTK của đề tài trên vault, 05/12/2026). Mặc định False ⇒ đầu ra Y HỆT bản cũ (chốt tương đương
    `test_mo_nhanh_moi_ho_so_20261203` so với câu SQL cũ chép nguyên văn).

    `tep` (03/12/2026): đường dẫn TƯƠNG ĐỐI của tệp đính kèm trong `<thư viện>.Data/PDF/` (theo `file_pos`) — để vault Obsidian mở
    thẳng toàn văn; `acc`: Accession Number (rỗng = ô trống — chỗ duy nhất `dien_pmid_endnote` được điền; mã WoS thì giữ nguyên).

    Đọc MỘT LƯỢT (03/12/2026): bảng `refs` không có chỉ mục trên Accession Number/DOI, nên mỗi định danh một câu SQL là một lượt quét
    trọn bảng — đo trên thư viện thật: 5777 định danh (mọi hồ sơ nguồn của vault) mất 57,5 giây. Nay quét `refs` và `file_res` mỗi
    bảng một lần; KHOÁ SO KHỚP do CHÍNH SQLite chuẩn hoá (`trim`, `lower`, `replace` trong câu SELECT) nên luật khớp y hệt câu
    `WHERE … = ?` cũ (so chuỗi nhị phân), thứ tự bản ghi theo `id` như lượt quét bảng cũ, tệp theo `file_pos, rowid`."""
    kn = _ket_noi(thu_vien)
    ra: dict[str, list[dict]] = {}
    try:
        theo_acc: dict[str, list[int]] = {}       # trim(acc) → [id]
        theo_pmid_tt: dict[str, list[int]] = {}   # replace(lower(trim(acc)), ' ', '') → [id]   («PMID: n» ⇒ «pmid:n»)
        theo_doi: dict[str, list[int]] = {}       # lower(trim(DOI)) → [id]
        hang: dict[int, tuple] = {}
        cot = _cot_refs(kn)
        cot_tac_gia = "author" if "author" in cot else "NULL"     # thư viện tối giản (fixture) có thể thiếu cột
        cot_tap_chi = "secondary_title" if "secondary_title" in cot else "NULL"
        for i, t, y, tr, acc, a1, a2, e, au, tc in kn.execute(
                "SELECT id, title, year, trash_state, accession_number, trim(accession_number), "
                "replace(lower(trim(accession_number)), ' ', ''), lower(trim(electronic_resource_number)), %s, %s "
                "FROM refs ORDER BY id" % (cot_tac_gia, cot_tap_chi)):
            hang[i] = (t, y, tr, acc, au, tc)
            for chi_muc, khoa in ((theo_acc, a1), (theo_pmid_tt, a2), (theo_doi, e)):
                chi_muc.setdefault(khoa, []).append(i)        # NULL ⇒ khoá None: không định danh chuỗi nào tra trúng
        tep_theo_rec: dict[int, list[str]] = {}
        for r, p, ft in kn.execute(sql_tep_dinh_kem(kn)):
            tep_theo_rec.setdefault(r, []).append(duong_dan_file_res(p, ft))
    finally:
        kn.close()
    for dd in dinh_danh:
        dd = (dd or "").strip()
        if not dd:
            continue
        if re.fullmatch(r"\d{1,9}", dd):
            # «PMID: n» trong Accession Number cũng là PMID n — cùng luật công cụ nạp (`nap_endnote_chu_de._la_pmid_khac`,
            # `gan_kho` tra cả tiền tố). Đo 03/12/2026: rec 6336 mang «PMID: 35687369» mà bộ đối chiếu ba nơi chỉ thấy qua
            # DOI vì cảm biến này đòi số trần.
            ids = set(theo_acc.get(dd, ())) | set(theo_pmid_tt.get("pmid:" + dd, ()))
        else:
            ids = set(theo_doi.get(_chuan_doi(dd), ())) | set(theo_doi.get("https://doi.org/" + _chuan_doi(dd), ()))
        ra[dd] = []
        for i in sorted(ids):
            t, y, tr, acc, au, tc = hang[i]
            tep = list(tep_theo_rec.get(i, ()))
            ra[dd].append({"rec": i, "tieu_de": (t or "")[:200], "nam": y or "", "thung_rac": bool(tr), "so_tep": len(tep),
                           "tep": tep, "acc": str(acc or "").strip()[:80],
                           **({"tac_gia": tac_gia_dau(au), "tap_chi": str(tc or "").strip()[:120]} if tac_gia else {})})
    return ra


def so_rec(ma: str) -> int | None:
    """`<RecordID database="1" recNum="7327" />` hoặc «7327» → 7327."""
    m = re.search(r'recNum="(\d+)"', ma or "") or re.fullmatch(r"\s*(\d+)\s*", ma or "")
    return int(m.group(1)) if m else None


def kiem_thung_rac(thu_vien: Path, rec: list[int]) -> dict[str, list[int]]:
    """Bản ghi nào đã vào THÙNG RÁC (trash_state <> 0), còn ở thư viện, hay không còn hàng (đã bị xoá hẳn)."""
    kn = _ket_noi(thu_vien)
    ra: dict[str, list[int]] = {"da_vao_thung_rac": [], "con_o_thu_vien": [], "khong_con_hang": []}
    try:
        for r in rec:
            h = kn.execute("SELECT trash_state FROM refs WHERE id = ?", (r,)).fetchone()
            ra["khong_con_hang" if h is None else ("da_vao_thung_rac" if h[0] else "con_o_thu_vien")].append(r)
    finally:
        kn.close()
    return ra


def giai_thanh_vien(blob: bytes) -> list[int]:
    """Giải cột `groups.members`: 4 byte phiên bản (00 00 00 02) + số lượng (uint32 little-endian) + từng recNum (uint32 LE).

    Đo 19/10/2026 trên thư viện thật: nhóm 4 bản ghi = `00000002 04000000 89190000 8a190000 …` (recNum 6537, 6538…). Khuôn lạ
    (thiếu byte, số lượng không khớp độ dài) ⇒ ValueError — người gọi báo KHÔNG ĐO ĐƯỢC, không coi là nhóm rỗng."""
    b = bytes(blob or b"")
    if len(b) < 8:
        raise ValueError("members quá ngắn")
    n = int.from_bytes(b[4:8], "little")
    if len(b) != 8 + 4 * n:
        raise ValueError(f"members: số lượng {n} không khớp độ dài {len(b)}")
    return [int.from_bytes(b[8 + 4 * i:12 + 4 * i], "little") for i in range(n)]


def _dau_tep(goc: Path) -> tuple:
    """(đuôi, kích thước, mtime_ns) của sdb.eni và từng tệp phụ SQLite — so trước/sau khi chép để biết có bị ghi giữa chừng."""
    ra = []
    for duoi in ("",) + TEP_PHU_SQLITE:
        try:
            st = os.stat(str(goc) + duoi)
            ra.append((duoi, st.st_size, st.st_mtime_ns))
        except FileNotFoundError:
            ra.append((duoi, None, None))
    return tuple(ra)


@contextmanager
def ban_sao_csdl(thu_vien: Path, so_lan: int = 3, ngu=time.sleep):
    """Kết nối `mode=ro` tới BẢN SAO TẠM của sdb.eni (+ -wal/-shm/-journal nếu có) — không mở tệp thật của thư viện.

    Cách đo nhóm đúng (21/10/2026): chép ra thư mục tạm rồi mới mở — không giữ khoá đọc trên tệp EndNote đang ghi, không để
    SQLite tạo tệp phụ cạnh thư viện trong thư mục OneDrive. Tệp gốc đổi (kích thước, mtime, tệp phụ xuất hiện/biến mất) trong
    lúc chép ⇒ chép lại; vẫn đổi sau `so_lan` lượt ⇒ OSError (KHÔNG ĐO ĐƯỢC). Bản sao mang nhật ký rollback «nóng» ⇒ `mode=ro`
    báo lỗi sqlite3 khi đọc — cũng là KHÔNG ĐO ĐƯỢC, không bao giờ đọc trạng thái ghi dở."""
    kn = _mo_ban_chep(thu_vien, so_lan, ngu)
    try:
        yield kn
    finally:
        kn.close()


MAGIC_NHAT_KY = bytes.fromhex("d9d505f920a163d7")  # đầu tệp rollback journal của SQLite


class GiaoDichDangMo(OSError):
    """EndNote đang giữ một giao dịch ghi CHƯA commit — sdb.eni trên đĩa là ảnh chụp giữa giao dịch, không đo được."""


def tep_nhat_ky(thu_vien: Path) -> Path:
    return sdb(thu_vien).with_name("sdb.nal")


def giao_dich_mo(thu_vien: Path) -> bool:
    """`sdb.nal` là rollback journal của EndNote (tên lạ nên SQLite đọc từ ngoài KHÔNG coi là nhật ký nóng). Header còn magic ⇒ có
    giao dịch ghi chưa commit (đo 03/11/2026: một giao dịch mở từ 19:00:59 ngày 02/11 tới khi EndNote khởi động lại 16:56 ngày
    03/11). Tệp vắng hoặc header đã xoá ⇒ False; lỗi đọc khác ⇒ ném ra (không đo được)."""
    try:
        with open(tep_nhat_ky(thu_vien), "rb") as f:
            return f.read(8) == MAGIC_NHAT_KY
    except FileNotFoundError:
        return False


def giao_dich_chua_dong_bo(thu_vien: Path) -> bool:
    """Giao dịch ghi ĐANG MỞ mà nhật ký CHƯA đồng bộ: SQLite tạo `sdb.nal` với 12 byte 0 ở chỗ magic + số bản ghi, phần còn lại
    của header (số trang gốc, cỡ sector, cỡ trang) đã đúng; magic chỉ được điền khi nhật ký xuống đĩa, tức là khi sắp ghi trang
    dở vào tệp db. Đo 22/12/2026: nhật ký tạo 13:55:56, 89 trang gốc, 89/89 trang trên đĩa còn y nguyên sau hơn 3 giờ, mà
    `giao_dich_mo` trả False nên giác quan báo xanh. Lúc này sdb.eni trên đĩa vẫn là trạng thái đã commit gần nhất (đọc được,
    chỉ CŨ) ⇒ không gộp vào `giao_dich_mo`. Header bị xoá sau commit là 28 byte 0 ⇒ False. Lỗi đọc khác ⇒ ném ra."""
    try:
        with open(tep_nhat_ky(thu_vien), "rb") as f:
            dau = f.read(28)
    except FileNotFoundError:
        return False
    if len(dau) < 28 or any(dau[:12]):
        return False
    so_trang, sector, trang = (int.from_bytes(dau[i:i + 4], "big") for i in (16, 20, 24))
    return so_trang > 0 and 32 <= sector <= 65536 and sector & (sector - 1) == 0 \
        and 512 <= trang <= 65536 and trang & (trang - 1) == 0


NGUONG_TREO_GIAY = 30 * 60  # giao dịch ghi của EndNote thường xong trong vài giây — mở quá 30 phút là TREO
HUONG_DAN_GIAO_DICH_TREO = (
    "Đừng ghi thêm vào EndNote. Bác sĩ: Library › Sync TRƯỚC (đẩy thay đổi lên bản online — chính bản online đã cứu dữ liệu "
    "03/11/2026), rồi thoát EndNote êm (EndNote › Quit), mở lại, Sync lần nữa và đo lại: python3 tools/endnote_suc_khoe.py "
    "(bị cuộn lại thì Sync kéo bản online về nhưng có thể sinh bản trùng — audit/nhat-ky/2026-11-03-endnote-giao-dich-treo-cuon-lai.md)")


def luc_mo_nhat_ky(tep: Path) -> float:
    """Giờ (epoch) TẠO tệp nhật ký = giờ mở giao dịch. EndNote xoá `sdb.nal` khi giao dịch xong (đo 03/11/2026: tệp vắng trước
    19:00:59 ngày 02/11 và sau khi EndNote khởi động lại) ⇒ mỗi giao dịch một tệp mới. macOS/Windows có giờ tạo (`st_birthtime`;
    Windows trước Python 3.12 là `st_ctime`). Nền không có giờ tạo ⇒ `st_mtime` — tuổi chỉ NGẮN đi (bỏ sót, không báo đỏ giả)."""
    st = tep.stat()
    tao = getattr(st, "st_birthtime", None)
    if not tao and os.name == "nt":
        tao = st.st_ctime
    return float(tao or st.st_mtime)


def giao_dich_treo(thu_vien: Path, *, bay_gio: float | None = None, nguong: float | None = None,
                   luc_mo=None) -> dict | None:
    """Giao dịch ghi EndNote đang mở: None = không có; dict {tep, tu_epoch, tu_luc, phut, treo, mo_ta}; `treo` = mở ≥ `nguong` giây.

    Sự cố 02–03/11/2026: EndNote giữ MỘT giao dịch từ 19:00:59 ngày 02/11 tới 16:56 ngày 03/11 (~22 giờ). Mọi thay đổi của mọi phiên
    trong khoảng đó chỉ nằm trong giao dịch; EndNote khởi động lại ⇒ cuộn lại, chỉ cứu được nhờ bản EndNote online (Sync). Suốt
    22 giờ không giác quan nào đo tuổi giao dịch. Lỗi đọc ⇒ ném ra (KHÔNG ĐO ĐƯỢC, không bao giờ là «không treo»).
    22/12/2026: tính cả giao dịch mà nhật ký chưa đồng bộ (`giao_dich_chua_dong_bo`) — treo hơn 3 giờ mà vẫn báo xanh."""
    if not giao_dich_mo(thu_vien) and not giao_dich_chua_dong_bo(thu_vien):
        return None
    tep = tep_nhat_ky(thu_vien)
    try:
        mo = (luc_mo or luc_mo_nhat_ky)(tep)
    except FileNotFoundError:
        return None  # giao dịch vừa xong giữa hai phép đọc
    giay = max(0.0, (time.time() if bay_gio is None else bay_gio) - mo)
    gd = {"tep": str(tep), "tu_epoch": mo, "tu_luc": datetime.fromtimestamp(mo).strftime("%H:%M %d/%m/%Y"),
          "phut": int(giay // 60), "treo": giay >= (NGUONG_TREO_GIAY if nguong is None else nguong)}
    gio, phut = divmod(gd["phut"], 60)
    tuoi = f"{gio} giờ {phut} phút" if gio else f"{phut} phút"
    gd["mo_ta"] = (f"EndNote giữ một giao dịch ghi CHƯA HOÀN TẤT từ {gd['tu_luc']} ({tuoi}) — mọi thay đổi từ mốc đó chưa ghi "
                   "xuống đĩa, EndNote sập hoặc khởi động lại sẽ CUỘN LẠI (02–03/11/2026 mất ~22 giờ thay đổi, chỉ cứu được nhờ "
                   f"Sync). {HUONG_DAN_GIAO_DICH_TREO}")
    return gd


# ── CỔNG CHỜ ENDNOTE RẢNH trước lệnh ghi (15/12/2026) ────────────────────────────────────────────────────────────────────
# Đo 15/12/2026 (`audit/nhat-ky/2026-12-15-endnote-database-error-nhap-khi-chua-ranh.md`): lượt nạp nối 24 chủ đề KHÔNG chờ gặp
# hộp thoại modal «Database error … write access» 2 lần trong 4 chủ đề (05:38:56, 07:51), lệnh nhập hụt 0/1; ngay trước lần
# 07:51 phép đọc `mode=ro` sdb.eni báo «database is locked» — EndNote còn đang ghi việc của chủ đề trước (gắn PDF, Abstract,
# đánh chỉ mục PDF vào pdb.eni) khi lệnh nhập kế tiếp phát ra. Vòng có chờ theo đúng ba điều kiện dưới: 20/20 chủ đề, 24 bài,
# 0 lỗi (hai lần phải chờ 168 s và 163 s).
YEN_GIAY_RANH = 45        # sdb.eni và pdb.eni không đổi ≥ 45 giây ⇒ EndNote đã xong việc nền
TRAN_CHO_NHAP = 15 * 60   # trần chờ trước lệnh NHẬP; ≤ khoa_ghi_endnote.HAN_KHOA (15 phút) để khoá ghi còn hiệu lực khi nhập
TRAN_CHO_GHI = 120        # trần chờ trước lệnh ghi khác (chỉ chờ giao dịch/khoá ghi đóng — thường không phải chờ)
BUOC_CHO_RANH = 10        # giây giữa hai lần đo


class EndNoteChuaRanh(RuntimeError):
    """Chờ tới trần mà EndNote vẫn chưa rảnh (hoặc không đo được) ⇒ BỎ LƯỢT, KHÔNG ghi gì — ⚪ «không đo được», không phải lỗi
    của thư viện. Kế thừa RuntimeError như các lỗi «bỏ lượt ghi» của khoá ghi: mọi chỗ đang bắt lỗi ghi EndNote vẫn bắt được."""

    def __init__(self, ly_do_ban: str, cho_giay: float, tran_giay: float, ly_do_ghi: str = "ghi"):
        self.ly_do_ban, self.cho_giay, self.tran_giay = ly_do_ban, cho_giay, tran_giay
        super().__init__(f"⚪ không đo được EndNote rảnh trước «{ly_do_ghi}» sau {cho_giay:.0f} giây (trần {tran_giay:.0f}): "
                         f"{ly_do_ban} — bỏ lượt, KHÔNG ghi gì; chạy lại khi EndNote xong việc nền (15/12/2026: nhập khi "
                         "EndNote chưa rảnh ⇒ hộp thoại «Database error»)")


def tep_chi_muc_pdf(thu_vien: Path) -> Path:
    """`pdb.eni` — chỉ mục toàn văn PDF; EndNote ghi nó SAU khi gắn PDF (việc nền, kéo dài sau khi lệnh AppleScript đã trả)."""
    return sdb(thu_vien).with_name("pdb.eni")


# Vị trí khoá của SQLite trên tệp (os_unix.c/os_win.c): PENDING, RESERVED, rồi 510 byte SHARED.
_BYTE_PENDING, _BYTE_SHARED, _DAI_SHARED = 0x40000000, 0x40000002, 510


def khoa_ghi_sqlite(tep: Path) -> int | None:
    """HỎI (F_GETLK) có tiến trình nào đang giữ khoá chặn người đọc (PENDING hoặc EXCLUSIVE) trên tệp SQLite: trả pid, None = không.

    Chỉ hỏi, KHÔNG xin khoá nào ⇒ không bao giờ làm lệnh COMMIT của EndNote bị từ chối (22/12/2026). F_GETLK không thấy khoá của
    CHÍNH tiến trình gọi, và đóng tệp ở đây nhả mọi khoá POSIX của tiến trình này trên tệp đó — vì vậy không gọi khi chính mình đang
    mở SQLite trên tệp thật. Máy không có fcntl (Windows) ⇒ NotImplementedError."""
    try:
        import fcntl
    except ImportError as e:
        raise NotImplementedError("máy này không có F_GETLK") from e
    mac = sys.platform == "darwin"
    khuon = "qqihh" if mac else "hhqqi"      # macOS: start,len,pid,type,whence · Linux: type,whence,start,len,pid (căn lề máy)
    fd = os.open(tep, os.O_RDONLY)
    try:
        for bat_dau, dai in ((_BYTE_PENDING, 1), (_BYTE_SHARED, _DAI_SHARED)):
            hoi = (bat_dau, dai, 0, fcntl.F_RDLCK, 0) if mac else (fcntl.F_RDLCK, 0, bat_dau, dai, 0)
            dem = struct.pack(khuon, *hoi)
            tra = struct.unpack(khuon, fcntl.fcntl(fd, fcntl.F_GETLK, dem + bytes(-len(dem) % 8))[:len(dem)])
            loai, pid = (tra[3], tra[2]) if mac else (tra[0], tra[4])
            if loai != fcntl.F_UNLCK:
                return pid
    finally:
        os.close(fd)
    return None


def do_ranh(thu_vien: Path, *, yen_giay: float = YEN_GIAY_RANH, bay_gio: float | None = None) -> str | None:
    """MỘT lần đo: None = EndNote RẢNH; chuỗi = lý do còn BẬN. Ba điều kiện đã đo 15/12/2026, đo theo thứ tự rẻ trước (không
    mở sdb.eni khi đã biết EndNote đang ghi — không tranh khoá với EndNote):
      ① không có `sdb.nal` (nhật ký giao dịch ghi của EndNote — có tệp là đang ghi);
      ② `sdb.eni` và `pdb.eni` không đổi ≥ `yen_giay` giây (`yen_giay` = 0 ⇒ bỏ điều kiện này; thiếu pdb.eni = chưa có PDF);
      ③ không tiến trình nào giữ khoá PENDING/EXCLUSIVE trên `sdb.eni` (`khoa_ghi_sqlite`, chỉ HỎI khoá) và `SELECT count(*) FROM
        refs` chạy được qua `immutable=1` (SQLite không xin khoá). Trước 22/12/2026 điều kiện này mở `mode=ro` thường: vòng chờ của
        nhiều phiên đo mỗi 10 giây, lần nào trùng lúc EndNote COMMIT thì chính phép đo làm EndNote treo giao dịch.
    Không đo được (thiếu sdb.eni, lỗi sqlite khác) ⇒ ném OSError/sqlite3.Error — KHÔNG BAO GIỜ coi là rảnh."""
    goc = sdb(thu_vien)
    if not goc.is_file():
        raise OSError(f"không thấy cơ sở dữ liệu {goc}")
    if tep_nhat_ky(thu_vien).exists():
        return "EndNote đang giữ giao dịch ghi (có sdb.nal)"
    if yen_giay > 0:
        nay = time.time() if bay_gio is None else bay_gio
        for tep in (goc, tep_chi_muc_pdf(thu_vien)):
            try:
                tuoi = nay - tep.stat().st_mtime
            except FileNotFoundError:
                if tep == goc:
                    raise
                continue  # thư viện chưa đánh chỉ mục PDF nào
            if tuoi < yen_giay:
                return f"{tep.name} vừa đổi {max(0, int(tuoi))} giây trước (cần yên ≥ {yen_giay:.0f} giây)"
    che_do = "?mode=ro&immutable=1"
    try:
        pid = khoa_ghi_sqlite(goc)
        if pid is not None:
            return f"sdb.eni đang bị khoá ghi (database is locked — tiến trình {pid})"
    except NotImplementedError:     # Windows: không có đường ghi EndNote nào của hệ; giữ phép đo cũ để không báo rảnh giả
        che_do = "?mode=ro"
    try:
        kn = sqlite3.connect(goc.resolve().as_uri() + che_do, uri=True, timeout=0)
        try:
            kn.execute("SELECT count(*) FROM refs").fetchone()
        finally:
            kn.close()
    except sqlite3.OperationalError as e:
        if re.search(r"locked|busy", str(e), re.I):
            return f"sdb.eni đang bị khoá ghi ({e})"
        raise
    return None


def cho_ranh(thu_vien: Path, *, yen_giay: float = YEN_GIAY_RANH, tran_giay: float = TRAN_CHO_NHAP,
             buoc: float = BUOC_CHO_RANH, ly_do: str = "ghi", dong_ho=time.monotonic, bay_gio=time.time, ngu=time.sleep,
             bao=None) -> float:
    """CỔNG CHỜ ENDNOTE RẢNH: đo `do_ranh` mỗi `buoc` giây tới khi rảnh; trả số giây đã chờ. Quá `tran_giay` ⇒
    `EndNoteChuaRanh` (bỏ lượt, KHÔNG ghi). Không đo được trong lúc chờ ⇒ coi là CHƯA rảnh (đo tiếp, tới trần thì bỏ lượt);
    thiếu hẳn sdb.eni ⇒ bỏ lượt ngay. Đồng hồ (`dong_ho` đếm trần, `bay_gio` so mtime) và `ngu` tiêm được — test không ngủ thật.
    `bao(dòng)` in tiến trình chờ (mặc định ra stderr — máy chủ MCP dùng stdout làm kênh giao thức)."""
    bao = bao or (lambda dong: print(dong, file=sys.stderr, flush=True))
    if not sdb(thu_vien).is_file():
        raise EndNoteChuaRanh(f"không thấy cơ sở dữ liệu {sdb(thu_vien)}", 0.0, tran_giay, ly_do)
    bat_dau = dong_ho()
    het = bat_dau + tran_giay
    da_bao = False
    while True:
        try:
            ban = do_ranh(thu_vien, yen_giay=yen_giay, bay_gio=bay_gio())
        except (OSError, sqlite3.Error) as e:
            ban = f"không đo được ({type(e).__name__}: {str(e)[:120]})"
        nay = dong_ho()
        if ban is None:
            if da_bao:
                bao(f"✓ EndNote rảnh sau {nay - bat_dau:.0f} giây — {ly_do}")
            return nay - bat_dau
        if nay >= het:
            raise EndNoteChuaRanh(ban, nay - bat_dau, tran_giay, ly_do)
        if not da_bao:
            bao(f"⏳ chờ EndNote rảnh trước «{ly_do}»: {ban} (tối đa {tran_giay:.0f} giây)")
            da_bao = True
        ngu(min(buoc, het - nay))


def kiem_cau_truc(thu_vien: Path, gioi_han: int = 100) -> list[str]:
    """`PRAGMA quick_check` trên BẢN SAO TẠM của sdb.eni (03/11/2026): [] = cấu trúc lành, danh sách = dòng lỗi.

    Đo thật 03/11/2026: ⑨ của bộ năm sập vì lỗi giải mã UTF-8 ở `accession_number`, bản sao sdb.eni ra quick_check 101 dòng
    («invalid page number», «2nd reference to page») — sáng hôm đó bị kết luận NHẦM là hỏng cấu trúc; chiều đo lại: đó là ảnh chụp
    giữa một giao dịch ghi chưa commit (`sdb.nal`). Vì vậy giao dịch đang mở (trước hoặc sau phép đo) ⇒ GiaoDichDangMo, KHÔNG
    BAO GIỜ trả dòng lỗi. EndNote dùng collation riêng ENCIN_Base/ENCI_Base: đăng ký bản so sánh nhị phân thay thế chỉ để
    quick_check chạy được (bản sao lưu lành vẫn ra «ok» với bản thay thế này). Sqlite tự báo «malformed» ⇒ hỏng. Lỗi khác (chép
    không được, nhật ký «nóng») ⇒ ném ra cho bên gọi: KHÔNG ĐO ĐƯỢC, không bao giờ là «lành»."""
    if giao_dich_mo(thu_vien):
        raise GiaoDichDangMo("EndNote đang giữ giao dịch ghi chưa commit (sdb.nal còn header) — sdb.eni trên đĩa là ảnh chụp "
                             "giữa giao dịch, quick_check không kết luận được")
    loi = _quick_check_ban_sao(thu_vien, gioi_han)
    if loi and giao_dich_mo(thu_vien):  # giao dịch mở ra trong lúc chép ⇒ ảnh chụp không dùng được
        raise GiaoDichDangMo("giao dịch ghi của EndNote mở ra trong lúc đo (sdb.nal) — quick_check không kết luận được")
    return loi


def _quick_check_ban_sao(thu_vien: Path, gioi_han: int) -> list[str]:
    with ban_sao_csdl(thu_vien) as kn:
        for ten in ("ENCIN_Base", "ENCI_Base"):
            kn.create_collation(ten, lambda a, b: (a > b) - (a < b))
        try:
            dong = [r[0] for r in kn.execute(f"PRAGMA quick_check({int(gioi_han)})")]
        except sqlite3.DatabaseError as e:
            if "malformed" in str(e).lower():
                return [f"{type(e).__name__}: {e}"]
            raise
    return [] if dong == ["ok"] else dong


def _giai_spec(spec) -> tuple[str, str]:
    """(tên nhóm, loại) từ cột `groups.spec` (XML): tên bỏ mã thực thể XML; loại theo `<rule>TYPE;n</rule>`."""
    s = spec.decode("utf-8", "replace") if isinstance(spec, (bytes, bytearray)) else str(spec or "")
    m = re.search(r"<name>(.*?)</name>", s, re.S)
    t = re.search(r"<rule>\s*TYPE;(\d+)\s*</rule>", s)
    return (html.unescape(m.group(1)) if m else ""), (LOAI_NHOM.get(t.group(1), f"TYPE;{t.group(1)}") if t else "khong_ro")


def _doc_nhom_kn(kn: sqlite3.Connection) -> list[dict]:
    ra = []
    for gid, spec, mem in kn.execute("SELECT group_id, spec, members FROM groups ORDER BY group_id").fetchall():
        ten, loai = _giai_spec(spec)
        muc = {"group_id": gid, "ten": ten, "loai": loai}
        try:
            rec = giai_thanh_vien(mem)
            muc.update(so_ban_ghi=len(rec), rec=rec)
        except ValueError as e:
            muc.update(so_ban_ghi=None, rec=None, loi=f"KHÔNG ĐO ĐƯỢC thành viên: {e}")
        ra.append(muc)
    return ra


def khoa_ten(ten: str) -> str:
    """Khoá so tên nhóm: NFC, bỏ khoảng trắng hai đầu, không phân biệt hoa thường — EndNote gọi nhóm qua AppleScript theo TÊN
    nên hai nhóm chỉ khác hoa/thường cũng bị coi là trùng (chiều an toàn cho chốt chặn ghi)."""
    return unicodedata.normalize("NFC", ten or "").strip().casefold()


def doc_nhom(thu_vien: Path) -> list[dict]:
    """Mọi nhóm trong bảng `groups` THEO group_id: [{group_id, ten, loai, so_ban_ghi, rec}] — đọc bản sao tạm, chỉ đọc.

    Không qua AppleScript: `get records in "<tên>"` trả HỢP mọi nhóm cùng tên (đo 21/10/2026: nhóm 114 có 5 bài và nhóm 162 có
    4 bài cùng tên bị báo thành «1 nhóm 9 bài»). Thành viên không giải được ⇒ so_ban_ghi/rec = None + `loi`, không phải rỗng."""
    with ban_sao_csdl(thu_vien) as kn:
        return _doc_nhom_kn(kn)


def nhom_trung_ten(nhom: list[dict]) -> list[dict]:
    """Mọi tên đang có ≥2 nhóm: [{ten, so_nhom, nhom: [{group_id, so_ban_ghi}]}] — từng nhóm RIÊNG, không cộng thành viên."""
    gom: dict[str, list[dict]] = {}
    for n in nhom:
        if khoa_ten(n["ten"]):
            gom.setdefault(khoa_ten(n["ten"]), []).append(n)
    return [{"ten": ds[0]["ten"], "so_nhom": len(ds),
             "nhom": [{"group_id": n["group_id"], "so_ban_ghi": n["so_ban_ghi"]} for n in ds]}
            for ds in gom.values() if len(ds) >= 2]


def _chi_tiet_rec(kn: sqlite3.Connection, r: int) -> dict:
    cot = _cot_refs(kn)
    h = kn.execute("SELECT title, trash_state, %s, %s FROM refs WHERE id = ?" % (
        "year" if "year" in cot else "NULL", "author" if "author" in cot else "NULL"), (r,)).fetchone()
    if h is None:
        return {"rec": r, "khong_con_hang": True}
    so_tep = kn.execute("SELECT count(*) FROM file_res WHERE refs_id = ?", (r,)).fetchone()[0]
    return {"rec": r, "tieu_de": (h[0] or "")[:160], "so_tep": so_tep, "thung_rac": bool(h[1]),
            "nam": h[2] or "", "tac_gia": tac_gia_dau(h[3])}


def nhom_theo_ten(thu_vien: Path, ten: str, chi_tiet: bool = False) -> list[dict]:
    """Các nhóm mang tên `ten` (so bằng `khoa_ten`), mỗi nhóm RIÊNG theo group_id — không bao giờ trả hợp thành viên.

    `chi_tiet=True` thêm `ban_ghi` [{rec, tieu_de, so_tep, thung_rac}] và `chua_co_tep`, đọc trên CÙNG một bản sao."""
    k = khoa_ten(ten)
    with ban_sao_csdl(thu_vien) as kn:
        ra = [n for n in _doc_nhom_kn(kn) if k and khoa_ten(n["ten"]) == k]
        if chi_tiet:
            for n in ra:
                n["ban_ghi"] = [_chi_tiet_rec(kn, r) for r in n["rec"] or []]
                n["chua_co_tep"] = sum(1 for b in n["ban_ghi"] if not b.get("khong_con_hang") and not b["so_tep"])
    return ra


def nhom_theo_ten_ds(thu_vien: Path, ten_ds: list[str]) -> dict[str, list[dict]]:
    """{tên: [nhóm mang tên đó (khoa_ten), mỗi nhóm RIÊNG theo group_id, kèm `ban_ghi` chi tiết]} cho NHIỀU tên trên MỘT bản sao
    tạm (05/12/2026 — cảm biến nhóm EndNote của đề tài trong `doi_chieu_ba_noi`; mỗi lần `nhom_theo_ten` là một lần chép sdb.eni).
    Không bao giờ trả hợp thành viên các nhóm trùng tên; thành viên không giải được ⇒ nhóm mang `loi`, `rec` None."""
    khoa = {t: khoa_ten(t) for t in ten_ds if khoa_ten(t)}
    with ban_sao_csdl(thu_vien) as kn:
        tat_ca = _doc_nhom_kn(kn)
        ra: dict[str, list[dict]] = {}
        for t, k in khoa.items():
            ds = [dict(n) for n in tat_ca if khoa_ten(n["ten"]) == k]
            for n in ds:
                n["ban_ghi"] = [_chi_tiet_rec(kn, r) for r in n["rec"] or []]
            ra[t] = ds
    return ra


def nhom_trong_csdl(thu_vien: Path) -> list[tuple[str, list[int]]]:
    """[(tên nhóm, [recNum])] của mọi nhóm có tên (đọc `groups` trên bản sao tạm). Tên trùng thì trả từng nhóm riêng;
    thành viên không giải được ⇒ ValueError (người gọi báo KHÔNG ĐO ĐƯỢC)."""
    ra = []
    for n in doc_nhom(thu_vien):
        if not n["ten"]:
            continue
        if n.get("loi"):
            raise ValueError(f"nhóm {n['group_id']}: {n['loi']}")
        ra.append((n["ten"], n["rec"]))
    return ra


def nhom_cho_thung_rac(thu_vien: Path) -> list[dict]:
    """Nhóm «_Cho thung rac…» gộp theo tên: số bản ghi CÒN ở thư viện (chưa vào thùng rác) — chỉ đọc cơ sở dữ liệu."""
    gop: dict[str, set[int]] = {}
    so_nhom: dict[str, int] = {}
    for ten, rec in nhom_trong_csdl(thu_vien):
        if ten.startswith(TIEN_TO_NHOM_THUNG_RAC):
            gop.setdefault(ten, set()).update(rec)
            so_nhom[ten] = so_nhom.get(ten, 0) + 1
    ra = []
    for ten, rec in gop.items():
        tt = kiem_thung_rac(thu_vien, sorted(rec))
        ra.append({"ten": ten, "so_nhom_cung_ten": so_nhom[ten], "tong": len(rec), "con_o_thu_vien": len(tt["con_o_thu_vien"])})
    return ra


def khoa_thu_vien(thu_vien: Path) -> str:
    """Khoá của một thư viện trong hàng chờ: đường dẫn tuyệt đối dạng NFC (tên tệp tiếng Việt từ Finder có thể ở dạng NFD)."""
    return unicodedata.normalize("NFC", os.path.normpath(str(Path(thu_vien).expanduser())))


def doc_cho_vao_nhom(tep: Path | None = None) -> dict:
    """Hàng chờ đưa vào nhóm: {"thu_vien": {<khoa_thu_vien>: {<tên nhóm>: {rec, group_id, dashboard, cap_nhat}}}}.

    Tệp vắng ⇒ hàng chờ rỗng hợp lệ. Tệp HỎNG/sai khuôn ⇒ ValueError — người gọi báo KHÔNG ĐO ĐƯỢC, không coi là rỗng."""
    tep = Path(tep or tep_cho_vao_nhom())
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"thu_vien": {}}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise ValueError(f"hàng chờ đưa vào nhóm hỏng ({tep}): {type(e).__name__}") from e
    if not (isinstance(d, dict) and isinstance(d.get("thu_vien"), dict)
            and all(isinstance(tv, dict) and all(isinstance(m, dict) and isinstance(m.get("rec"), list)
                                                  and all(isinstance(r, int) for r in m["rec"]) for m in tv.values())
                    for tv in d["thu_vien"].values())):
        raise ValueError(f"hàng chờ đưa vào nhóm sai khuôn ({tep})")
    return d


def cho_vao_nhom_con_lai(thu_vien: Path, tep: Path | None = None, nhom: list[dict] | None = None) -> list[dict]:
    """Bản ghi trong hàng chờ CHƯA nằm trong nhóm nào mang tên đích, đo theo group_id trên bản sao sdb.eni:
    [{ten, rec, group_id, so_nhom, dashboard}]. Bản ghi bác sĩ đã kéo vào nhóm không còn trong kết quả. `nhom` = kết quả
    `doc_nhom` đã đọc (đỡ chép sdb.eni lần nữa). Không đọc được / thành viên hỏng ⇒ ngoại lệ, không bao giờ «hết việc»."""
    muc = doc_cho_vao_nhom(tep)["thu_vien"].get(khoa_thu_vien(thu_vien)) or {}
    if not muc:
        return []
    nhom = doc_nhom(thu_vien) if nhom is None else nhom
    ra = []
    for ten, m in muc.items():
        cung = [n for n in nhom if khoa_ten(n["ten"]) == khoa_ten(ten)]
        hong = [n["group_id"] for n in cung if n.get("loi")]
        if hong:
            raise ValueError(f"không giải được thành viên nhóm {hong} của «{ten[:60]}»")
        da_vao = {r for n in cung for r in n["rec"]}
        con = [r for r in m["rec"] if r not in da_vao]
        if con:
            ra.append({"ten": ten, "rec": con, "group_id": [n["group_id"] for n in cung], "so_nhom": len(cung),
                       "dashboard": list(m.get("dashboard") or [])})
    return ra


def _chan_doan_cau_truc(thu_vien: Path) -> str:
    """Đuôi chẩn đoán cho một lần đọc sdb.eni thất bại — đo quick_check rồi nói rõ hỏng cấu trúc hay chưa đo được (03/11/2026)."""
    try:
        loi = kiem_cau_truc(thu_vien)
    except GiaoDichDangMo as e:
        return f" — {e}: KHÔNG kết luận thư viện hỏng. {HUONG_DAN_GIAO_DICH_TREO}"
    except (OSError, sqlite3.Error) as e:
        return f" — chưa kiểm được cấu trúc ({type(e).__name__}), đo lại sau"
    if not loi:
        return " — quick_check lành: đo lại sau (EndNote có thể đang ghi); còn lỗi thì báo bác sĩ"
    return (f" — sdb.eni HỎNG CẤU TRÚC (quick_check {len(loi)} dòng lỗi, vd «{loi[0][:80]}»): KHÔNG ghi EndNote (nạp, gắn PDF, "
            "Abstract) tới khi bác sĩ sửa — EndNote › Library › Recover Library…, hoặc khôi phục bản sao lưu lành trong "
            "~/.ebm-endnote-sao-luu/")


def tinh_trang(thu_vien: Path | None = None) -> dict:
    """Tình trạng tổng hợp. Khoá `canh_bao` liệt kê việc cần bác sĩ để ý. Không gửi AppleScript TỚI EndNote; riêng khoá
    `ket_ghi` (15/12/2026) đọc CHỈ ĐỌC hộp thoại modal của EndNote qua System Events khi EndNote ĐANG chạy (không bao giờ khởi
    động EndNote, không bấm nút) — «Database Is Read-Only» ⇒ `ket_ghi` 🔴 kèm `nguyen_nhan`."""
    thu_vien = thu_vien or thu_vien_cau_hinh()
    if thu_vien is None:
        return {"do_duoc": False, "ly_do": f"chưa khai thư viện ở {CAU_HINH}"}
    kq: dict = {"do_duoc": True, "thu_vien": str(thu_vien), "dong_bo": vi_tri_dong_bo(thu_vien), "canh_bao": []}
    if not thu_vien.is_file():
        return {"do_duoc": False, "ly_do": f"không thấy tệp thư viện {thu_vien}", "thu_vien": str(thu_vien)}
    xd = ban_sao_xung_dot(thu_vien)
    kq["ban_sao_xung_dot"] = [str(p) for p in xd]
    if xd:
        kq["canh_bao"].append(f"{len(xd)} bản sao xung đột đồng bộ của thư viện — đóng EndNote trên MỌI máy, giữ bản mới nhất, "
                              "dời bản thừa ra ngoài (không xoá vội)")
    kq["tep_chua_tai"] = tep_chua_tai(thu_vien)
    if kq["tep_chua_tai"]:
        kq["canh_bao"].append(f"{kq['tep_chua_tai']} tệp của thư viện chỉ còn trên mây — Finder: chuột phải thư mục EndNote → "
                              "«Always Keep on This Device»")
    if kq["dong_bo"]:
        # 24/12/2026 (BH206): nhật ký hệ thống cho thấy dịch vụ đồng bộ chép đè `sdb.nal` giữa giao dịch nhập ⇒ «Database error».
        kq["canh_bao"].append(f"thư viện đang dùng nằm trong {kq['dong_bo']} — nguyên nhân của lỗi «Database error» khi nhập; "
                              "đưa ra ngoài, giữ bản dự phòng: `python3 tools/endnote_vi_tri.py chuyen`")
    kq["du_phong"] = _du_phong(thu_vien)
    if kq["du_phong"].get("trang_thai") in ("qua_han", "chua_co", "khong_do_duoc"):
        dp = kq["du_phong"]
        kq["canh_bao"].append("bản dự phòng EndNote " + (f"đã cũ {dp['gio']:.0f} giờ" if dp["trang_thai"] == "qua_han" else
                              f"chưa đo được hoặc chưa có ({dp.get('ly_do')})") + " — `python3 tools/endnote_vi_tri.py du-phong --ap-dung`")
    try:
        # Khoá RIÊNG (không vào `canh_bao`): treo là 🔴 — hòm việc và `main` đọc khoá này; mở ngắn (EndNote đang ghi) không báo.
        kq["giao_dich_mo"] = giao_dich_treo(thu_vien)
    except OSError as e:
        kq["giao_dich_mo"] = None
        kq["canh_bao"].append(f"không đọc được nhật ký giao dịch sdb.nal: {type(e).__name__} — chưa biết EndNote có giữ giao "
                              "dịch ghi treo không")
    try:
        kq["dem"] = dem_ban_ghi(thu_vien)
    except (OSError, sqlite3.Error) as e:
        kq["dem"] = None
        kq["canh_bao"].append(f"không đọc được cơ sở dữ liệu: {type(e).__name__}" + _chan_doan_cau_truc(thu_vien))
    try:
        kq["nhom_cho_thung_rac"] = [n for n in nhom_cho_thung_rac(thu_vien) if n["con_o_thu_vien"]]
    except (OSError, sqlite3.Error, ValueError) as e:
        kq["nhom_cho_thung_rac"] = None
        kq["canh_bao"].append(f"không đọc được nhóm chờ thùng rác: {type(e).__name__}")
    nhom = None
    try:
        nhom = doc_nhom(thu_vien)
        kq["nhom_trung_ten"] = nhom_trung_ten(nhom)
    except (OSError, sqlite3.Error) as e:
        kq["nhom_trung_ten"] = None  # KHÔNG ĐO ĐƯỢC — khác danh sách rỗng
        kq["canh_bao"].append(f"không đọc được danh sách nhóm: {type(e).__name__}")
    try:
        kq["cho_vao_nhom"] = cho_vao_nhom_con_lai(thu_vien, nhom=nhom)
    except (OSError, sqlite3.Error, ValueError) as e:
        kq["cho_vao_nhom"] = None  # KHÔNG ĐO ĐƯỢC — khác «không còn bài chờ»
        kq["canh_bao"].append(f"không đọc được hàng chờ đưa vào nhóm: {type(e).__name__}")
    kq["ket_ghi"] = danh_gia_ket_ghi()
    return kq


def _du_phong(thu_vien: Path) -> dict:
    """Tình trạng bản dự phòng của thư viện ĐANG KHAI (`tools/endnote_vi_tri.py`). Thư viện khác ⇒ `khong_ap_dung`; hỏng ⇒
    `khong_do_duoc`, không bao giờ coi là «đã có dự phòng»."""
    if thu_vien != thu_vien_cau_hinh():
        return {"trang_thai": "khong_ap_dung", "ly_do": "không phải thư viện đang khai"}
    try:
        sp = importlib.util.spec_from_file_location("_evt_sk", Path(__file__).resolve().parent / "endnote_vi_tri.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m.do_du_phong(cau_hinh=CAU_HINH)
    except Exception as e:  # noqa: BLE001 — cảm biến hỏng phải hiện ra (KN-06)
        return {"trang_thai": "khong_do_duoc", "ly_do": f"{type(e).__name__}: {str(e)[:100]}"}


def danh_gia_ket_ghi(danh_gia=None) -> dict:
    """Khoá RIÊNG `ket_ghi` (14/12/2026 — `tools/endnote_ket_ghi.py`): phiên EndNote kẹt ghi đã được một lượt ghi phát hiện
    mà CHƯA khởi động lại, hoặc (15/12/2026) EndNote đang mở hộp thoại lỗi cơ sở dữ liệu (`nguyen_nhan` = `thu_vien_chi_doc`
    · `loi_csdl_ghi`) ⇒ 🔴 (giác quan hòm việc đọc khoá này). Mô-đun hỏng/không đo được (kể cả không đo được hộp thoại khi
    EndNote đang chạy) ⇒ `khong_do_duoc`, KHÔNG BAO GIỜ coi là «không kẹt»."""
    try:
        if danh_gia is None:
            sp = importlib.util.spec_from_file_location("_ekg_sk", Path(__file__).resolve().parent / "endnote_ket_ghi.py")
            m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
            danh_gia = m.danh_gia
        kq = danh_gia()
        if not isinstance(kq, dict) or "trang_thai" not in kq:
            raise ValueError("kết quả sai khuôn")
        return kq
    except Exception as e:  # noqa: BLE001 — cảm biến hỏng phải hiện ra (KN-06)
        return {"trang_thai": "khong_do_duoc", "mo_ta": f"không đo được trạng thái kẹt ghi: {type(e).__name__}"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sức khoẻ thư viện EndNote (chỉ đọc)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    kq = tinh_trang()
    treo = bool((kq.get("giao_dich_mo") or {}).get("treo"))
    kg = kq.get("ket_ghi") or {}
    ket = kg.get("trang_thai") == "ket_ghi"
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=1))
    elif not kq.get("do_duoc"):
        print(f"⚪ KHÔNG ĐO ĐƯỢC — {kq.get('ly_do')}")
    else:
        dem = kq.get("dem") or {}
        print(f"Thư viện: {kq['thu_vien']}" + (f" (đồng bộ: {kq['dong_bo']})" if kq["dong_bo"] else ""))
        if dem:
            print(f"  {dem['trong_thu_vien']} bản ghi · {dem['co_tep']} có tệp đính kèm · {dem['thung_rac']} trong thùng rác")
        if treo:
            print(f"  🔴 {kq['giao_dich_mo']['mo_ta']}")
        if ket:
            print(f"  🔴 {kg['mo_ta']}")
        elif kg.get("trang_thai") in ("da_khoi_dong_lai", "khong_do_duoc"):
            print(f"  {'🛎' if kg['trang_thai'] == 'da_khoi_dong_lai' else '⚪'} {kg['mo_ta']}")
        for c in kq["canh_bao"]:
            print(f"  🟠 {c}")
        for n in kq.get("nhom_cho_thung_rac") or []:
            print(f"  👤 nhóm «{n['ten']}» còn {n['con_o_thu_vien']}/{n['tong']} bản ghi chờ bác sĩ chuyển vào thùng rác — "
                  "bấm đúp «Chuyen Nhom Vao Thung Rac.command»")
        for n in kq.get("nhom_trung_ten") or []:
            ds = ", ".join(f"group_id {g['group_id']}: {g['so_ban_ghi']} bài" for g in n["nhom"])
            print(f"  🟡 «{n['ten'][:80]}» đang có {n['so_nhom']} nhóm RIÊNG ({ds}) — chưa gộp")
        for n in kq.get("cho_vao_nhom") or []:
            print(f"  👤 {len(n['rec'])} bản ghi chờ bác sĩ đưa vào nhóm «{n['ten'][:80]}» — "
                  "python3 tools/nap_endnote_chu_de.py --cho-vao-nhom")
        if not kq["canh_bao"] and not treo and kg.get("trang_thai") == "khong":
            print("  🟢 không có bản sao xung đột, không có tệp chỉ còn trên mây, không có giao dịch ghi treo, không kẹt ghi")
    if not kq.get("do_duoc"):
        return 2
    return 1 if kq["canh_bao"] or treo or ket else 0


if __name__ == "__main__":
    sys.exit(main())
