#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CÂY CHUYÊN KHOA ENDNOTE — ảnh chụp CHỈ ĐỌC bộ nhóm (chuyên khoa) → nhóm (vấn đề) → bản ghi (05/12/2026).

Bác sĩ yêu cầu 05/12/2026, nguyên văn: «Với từng vấn đề ,từng chuyên khoa và từng vấn đề trong mỗi chuyên khoa trong Endnote
hãy giúp tôi có một bản đồ kết nối,từ đó sẽ tìm được khoảng trống cho nghiên cứu và áp dụng cho thực hành lâm sàng,hãy giúp tôi
vấn đề này thật tốt».

VÌ SAO CÓ. Bác sĩ xếp thư viện EndNote theo CHUYÊN KHOA bằng «Group Set» (Tim mạch, Thần Kinh, Lão Khoa…), mỗi bộ chứa các nhóm
= vấn đề. Chưa công cụ nào đọc tầng bộ nhóm: phiếu tháng (`cap_nhat_thang_thu_muc_endnote.py`) và đối chiếu ba nơi chỉ thấy nhóm
rời. Đo 05/12/2026 trên bản sao `sdb.eni`: bộ nhóm nằm ở bảng `misc` (mã 17, mỗi bộ một dòng XML `<groupset>` liệt kê UUID các
nhóm thành viên), thứ tự hiển thị ở `misc` mã 18 (`<setlist>`); UUID của nhóm nằm trong `groups.spec` (`<ids><id>`).

LÀM GÌ. Đọc trên BẢN SAO TẠM (`endnote_suc_khoe.ban_sao_csdl`) — không mở EndNote, không AppleScript, không ghi gì vào thư viện:
  • bộ nhóm theo thứ tự hiển thị: {uuid, ten, nhom: [uuid nhóm]};
  • nhóm TỰ TẠO (custom): {group_id, uuid, ten, rec: [id bản ghi]} — nhóm tìm kiếm trực tuyến (online) bỏ qua;
  • bản ghi thành viên: {rec: [PMID, DOI, năm, ở thùng rác?]} — chỉ định danh + năm (không chép tiêu đề/tóm tắt).
Ghi `<gốc>/state/endnote-cay-chuyen-khoa.json` (`--ghi`). Lớp vault «Bản đồ chuyên khoa EndNote» (`obsidian_chuyen_khoa.py`) đọc
ảnh chụp này; đổi nội dung ⇒ vault làm mới ở nền.

KHÔNG ĐO ĐƯỢC ≠ RỖNG. Không khai thư viện / tệp vắng / đọc hỏng ⇒ ảnh chụp `do_duoc: false` kèm lý do (vault ghi ⚪), KHÔNG
BAO GIỜ ghi một cây rỗng như thể bác sĩ không có chuyên khoa nào.

  python3 tools/cay_chuyen_khoa_endnote.py            # chạy khô: in tóm tắt cây, không ghi
  python3 tools/cay_chuyen_khoa_endnote.py --ghi      # ghi ảnh chụp + phóng làm mới vault ở nền
  python3 tools/cay_chuyen_khoa_endnote.py --kiem     # không đọc EndNote: mã 1 khi chưa có / thư viện đã đổi / quá 7 ngày
  python3 tools/cay_chuyen_khoa_endnote.py --phong-nen  # --kiem báo cũ ⇒ phóng --ghi ở nền (mục tự sửa mỗi phiên)
Mã thoát: 0 ổn · 1 (`--kiem`) cũ/chưa có · 2 không đọc được thư viện.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", line_buffering=True)
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
PHIEN_BAN = 1
TEN_TEP = "endnote-cay-chuyen-khoa.json"
HAN_NGAY = 7                  # ảnh chụp cũ hơn chừng này ngày ⇒ chụp lại dù dấu vân tay thư viện chưa đổi
TEP_KHOA = Path.home() / ".cache" / "ebm-locks" / "cay-chuyen-khoa-endnote.khoa"
HAN_KHOA_GIAY = 1800
_RE_PMID = re.compile(r"^(?:pmid:)?(\d{1,9})$")


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


def _es():
    return _nap("_es_cay_ck", "endnote_suc_khoe.py")


# ───────────────────────────── giải XML ─────────────────────────────
def _chuoi(v) -> str:
    return v.decode("utf-8", "replace") if isinstance(v, (bytes, bytearray)) else str(v or "")


def giai_bo_nhom(xml) -> dict | None:
    """Một dòng `misc` mã 17 → {uuid, ten, nhom: [uuid…]} hoặc None nếu không phải `<groupset>`."""
    s = _chuoi(xml)
    if "<groupset" not in s:
        return None
    m_id = re.search(r"<ids>\s*<id>(.*?)</id>", s, re.S)
    m_ten = re.search(r"<name>(.*?)</name>", s, re.S)
    if not m_id:
        return None
    return {"uuid": m_id.group(1).strip(), "ten": html.unescape(m_ten.group(1)).strip() if m_ten else "",
            "nhom": [x.strip() for x in re.findall(r"<member>(.*?)</member>", s, re.S) if x.strip()]}


def giai_thu_tu(xml) -> list[str]:
    """`misc` mã 18 (`<setlist>`) → UUID bộ nhóm theo thứ tự hiển thị trong EndNote."""
    # `<set(?:\s[^>]*)?>` — KHÔNG khớp thẻ bao `<sets>` (đo 05/12/2026: mẫu `<set[^>]*>` nuốt `<sets><set …>` làm bộ đầu tiên
    # «Tim mạch» mất chỗ trong thứ tự và rơi xuống cuối)
    return [x.strip() for x in re.findall(r"<set(?:\s[^>]*)?>([^<]*)</set>", _chuoi(xml)) if x.strip()]


def uuid_nhom(spec) -> str:
    m = re.search(r"<ids>\s*<id>(.*?)</id>", _chuoi(spec), re.S)
    return m.group(1).strip() if m else ""


def dinh_danh(acc, doi) -> tuple[str, str]:
    """(PMID, DOI) từ Accession Number và Electronic Resource Number — cùng luật cảm biến `tra_dinh_danh` (số trần hoặc
    «PMID: n»; DOI bỏ tiền tố doi.org, chữ thường). Mã WoS/khác trong Accession ⇒ không phải PMID."""
    a = re.sub(r"\s+", "", str(acc or "").strip().lower())
    m = _RE_PMID.match(a)
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", str(doi or "").strip(), flags=re.I).lower()
    return (m.group(1) if m else ""), d


# ───────────────────────────── đọc cây ─────────────────────────────
def doc_cay(kn, es=None) -> dict:
    """Cây từ một kết nối SQLite tới (bản sao) `sdb.eni`. Thuần đọc."""
    es = es or _es()
    bo, thu_tu = {}, []
    for code, _sub, val in kn.execute("SELECT code, subcode, value FROM misc ORDER BY code, subcode"):
        s = _chuoi(val)
        b = giai_bo_nhom(s)
        if b:
            bo[b["uuid"]] = b
        elif "<setlist" in s:
            thu_tu = giai_thu_tu(s)
    sap = [u for u in thu_tu if u in bo] + sorted((u for u in bo if u not in thu_tu), key=lambda u: (bo[u]["ten"], u))
    nhom, can = [], set()
    for gid, spec, mem in kn.execute("SELECT group_id, spec, members FROM groups ORDER BY group_id").fetchall():
        ten, loai = es._giai_spec(spec)
        if loai != "custom":
            continue
        try:
            rec = sorted(set(es.giai_thanh_vien(mem)))
            loi = ""
        except ValueError as e:
            rec, loi = [], "KHÔNG ĐO ĐƯỢC thành viên: %s" % e
        nhom.append({"group_id": int(gid), "uuid": uuid_nhom(spec), "ten": ten, "rec": rec, **({"loi": loi} if loi else {})})
        can.update(rec)
    ban_ghi = {}
    if can:
        for i, y, tr, acc, doi in kn.execute(
                "SELECT id, year, trash_state, accession_number, electronic_resource_number FROM refs ORDER BY id"):
            if i in can:
                p, d = dinh_danh(acc, doi)
                ban_ghi[str(i)] = [p, d, str(y or "").strip()[:4], bool(tr)]
    return {"chuyen_khoa": [bo[u] for u in sap], "nhom": nhom, "ban_ghi": ban_ghi}


def dau_van(thu_vien: Path, es=None) -> str:
    """Dấu vân tay RẺ của thư viện (cỡ + mtime `sdb.eni`) — đổi ⇒ ảnh chụp cũ. Không đọc được ⇒ ""."""
    es = es or _es()
    try:
        st = es.sdb(Path(thu_vien)).stat()
    except (OSError, AttributeError):
        return ""
    return hashlib.sha256(("%d:%d" % (st.st_size, st.st_mtime_ns)).encode()).hexdigest()[:16]


def thu_vien_khai() -> Path | None:
    try:
        v = json.loads((Path.home() / ".ebm-endnote.json").read_text(encoding="utf-8")).get("thu_vien")
    except (OSError, ValueError, AttributeError):
        return None
    return Path(v).expanduser() if isinstance(v, str) and v.strip() else None


def chup(thu_vien: Path | None, hom_nay: dt.date, es=None) -> dict:
    """Ảnh chụp đầy đủ. Không khai / tệp vắng / đọc hỏng ⇒ {do_duoc: False, ly_do} — không bao giờ là cây rỗng."""
    goc = {"phien_ban": PHIEN_BAN, "do_luc": hom_nay.isoformat()}
    if thu_vien is None:
        return dict(goc, do_duoc=False, ly_do="chưa khai thư viện EndNote (~/.ebm-endnote.json → thu_vien)")
    es = es or _es()
    if not Path(thu_vien).is_file():
        return dict(goc, do_duoc=False, ly_do="tệp thư viện .enl vắng (OneDrive chưa tải về?)")
    try:
        with es.ban_sao_csdl(Path(thu_vien)) as kn:
            cay = doc_cay(kn, es)
    except Exception as e:  # noqa: BLE001 — cảm biến hỏng phải LỘ RA thành «không đo được», không im lặng
        return dict(goc, do_duoc=False, ly_do="không đọc được thư viện EndNote — %s: %s" % (type(e).__name__, str(e)[:160]))
    return dict(goc, do_duoc=True, ly_do="", dau_van=dau_van(thu_vien, es), **cay)


def kiem_cay(d) -> dict | None:
    """Ảnh chụp hợp khuôn ⇒ chính nó; sai khuôn ⇒ None (lớp vault coi như chưa có)."""
    if not isinstance(d, dict) or d.get("phien_ban") != PHIEN_BAN:
        return None
    if not d.get("do_duoc"):
        return d if isinstance(d.get("ly_do"), str) else None
    if not (isinstance(d.get("chuyen_khoa"), list) and isinstance(d.get("nhom"), list) and isinstance(d.get("ban_ghi"), dict)):
        return None
    return d


def van_tay(d) -> str:
    """Vân tay NỘI DUNG (bỏ ngày chụp và dấu vân tay tệp): chụp lại mà cây y hệt thì vault không ghi lại."""
    if not isinstance(d, dict):
        return ""
    noi_dung = {k: v for k, v in d.items() if k not in ("do_luc", "dau_van")}
    return hashlib.sha256(json.dumps(noi_dung, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


# ───────────────────────────── tệp & tình trạng ─────────────────────────────
def goc_mac_dinh(chi_dinh: str | None = None) -> Path:
    """Gốc dữ liệu đúng như `xuat_obsidian.goc_du_lieu` (cây chính khi chạy từ worktree)."""
    return Path(_nap("xuat_obsidian", "xuat_obsidian.py").goc_du_lieu(chi_dinh))


def duong_tep(goc: Path) -> Path:
    return Path(goc) / "state" / TEN_TEP


def doc_tep(goc: Path) -> dict | None:
    try:
        return kiem_cay(json.loads(duong_tep(goc).read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return None


def tinh_trang(du_lieu: dict | None, dau_van_nay: str, hom_nay: dt.date) -> tuple[bool, str]:
    """(cũ?, mô tả). Chưa có / không đo được lần trước / thư viện đổi / quá HAN_NGAY ⇒ cũ."""
    if not isinstance(du_lieu, dict):
        return True, "chưa có ảnh chụp cây chuyên khoa EndNote"
    if not du_lieu.get("do_duoc"):
        return True, "lần chụp trước không đọc được thư viện (%s) ⇒ chụp lại" % du_lieu.get("ly_do", "")
    try:
        tuoi = (hom_nay - dt.date.fromisoformat(str(du_lieu.get("do_luc") or ""))).days
    except ValueError:
        return True, "ảnh chụp không ghi ngày"
    mo_ta = "ảnh chụp %s (%d ngày) · %d chuyên khoa · %d nhóm" % (
        du_lieu.get("do_luc"), tuoi, len(du_lieu.get("chuyen_khoa") or []), len(du_lieu.get("nhom") or []))
    if dau_van_nay and dau_van_nay != du_lieu.get("dau_van"):
        return True, mo_ta + " — thư viện EndNote đã đổi"
    return tuoi > HAN_NGAY, mo_ta


def ghi_tep(goc: Path, d: dict) -> Path:
    p = duong_tep(goc)
    p.parent.mkdir(parents=True, exist_ok=True)
    tam = p.with_suffix(".json.tmp")
    tam.write_text(json.dumps(d, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, p)
    return p


# ───────────────────────────── nền ─────────────────────────────
def _khoa_dang_chay() -> bool:
    try:
        return dt.datetime.now().timestamp() - TEP_KHOA.stat().st_mtime < HAN_KHOA_GIAY
    except OSError:
        return False


def phong_nen(goc: Path, spawner=None) -> bool:
    """Phóng `--ghi` ở nền (một tiến trình tại một thời điểm — khoá ngoài OneDrive)."""
    if _khoa_dang_chay():
        return False
    try:
        TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
        TEP_KHOA.write_text(str(os.getpid()), encoding="utf-8")
    except OSError:
        return False
    lenh = [sys.executable, str(Path(__file__).resolve()), "--ghi", "--trong-nen", "--goc", str(goc)]
    if spawner is not None:
        spawner(lenh)
        return True
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return True
    try:
        subprocess.Popen(lenh, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        return False
    return True


def lam_moi_vault(goc: Path) -> None:
    """Ảnh chụp đổi ⇒ vân tay đổi ⇒ `xuat_obsidian --phong-nen` thấy vault cũ. Bỏ qua dưới pytest."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return
    try:
        subprocess.run([sys.executable, str(TOOLS / "xuat_obsidian.py"), "--phong-nen", "--im", "--goc-du-lieu", str(goc)],
                       timeout=120, capture_output=True)
    except (OSError, subprocess.SubprocessError):
        pass


# ───────────────────────────── in ─────────────────────────────
def tom_tat(d: dict, in_ra=print) -> None:
    if not d.get("do_duoc"):
        in_ra("⚪ KHÔNG ĐO ĐƯỢC cây chuyên khoa EndNote: %s" % d.get("ly_do"))
        return
    theo_uuid = {n["uuid"]: n for n in d["nhom"]}
    da_xep = set()
    for ck in d["chuyen_khoa"]:
        ds = [theo_uuid[u] for u in ck["nhom"] if u in theo_uuid]
        da_xep.update(n["uuid"] for n in ds)
        so_bai = sum(len(n["rec"]) for n in ds)
        in_ra("• %s — %d vấn đề (nhóm) · %d bài%s" % (ck["ten"], len(ds), so_bai,
                                                      " · %d UUID không khớp nhóm nào" % (len(ck["nhom"]) - len(ds))
                                                      if len(ck["nhom"]) != len(ds) else ""))
    con = [n for n in d["nhom"] if n["uuid"] not in da_xep and n["rec"]]
    in_ra("• Chưa xếp chuyên khoa — %d nhóm có bài" % len(con))
    co_pmid = sum(1 for v in d["ban_ghi"].values() if v[0])
    in_ra("Bản ghi thành viên: %d (có PMID %d)" % (len(d["ban_ghi"]), co_pmid))


# ───────────────────────────── chính ─────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Ảnh chụp chỉ-đọc cây chuyên khoa (bộ nhóm) → vấn đề (nhóm) của EndNote")
    ap.add_argument("--ghi", action="store_true", help="ghi state/%s + làm mới vault (mặc định chạy khô)" % TEN_TEP)
    ap.add_argument("--kiem", action="store_true", help="không đọc EndNote: mã 1 khi chưa có / thư viện đổi / quá %d ngày" % HAN_NGAY)
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ghi ở nền nếu --kiem báo cũ")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--goc", default=None, help="thư mục chứa state/ (mặc định như xuat_obsidian)")
    a = ap.parse_args(argv)
    hom_nay = dt.date.today()
    goc = goc_mac_dinh(a.goc)
    tv = thu_vien_khai()
    if a.kiem or a.phong_nen:
        cu, mo_ta = tinh_trang(doc_tep(goc), dau_van(tv) if tv else "", hom_nay)
        print(("🛎 " if cu else "✓ ") + mo_ta)
        if a.phong_nen and cu:
            print("→ đã phóng chụp lại ở nền" if phong_nen(goc) else "→ đang có lượt chạy (khoá) — không phóng chồng")
        return 1 if (cu and a.kiem) else 0
    try:
        d = chup(tv, hom_nay)
        tom_tat(d)
        if a.ghi:
            cu = doc_tep(goc)
            if not d.get("do_duoc") and isinstance(cu, dict) and cu.get("do_duoc"):
                # không đọc được lần này: GIỮ ảnh chụp tốt lần trước (không đo được ≠ đã hết), chỉ báo
                print("⚪ giữ ảnh chụp lần trước (%s) — lần này không đọc được" % cu.get("do_luc"))
            else:
                doi = van_tay(cu) != van_tay(d)
                print("✓ Đã ghi %s" % ghi_tep(goc, d).as_posix())
                if doi:
                    lam_moi_vault(goc)
        return 0 if d.get("do_duoc") else 2
    finally:
        if a.trong_nen:
            try:
                TEP_KHOA.unlink()
            except OSError:
                pass


if __name__ == "__main__":
    sys.exit(main())
