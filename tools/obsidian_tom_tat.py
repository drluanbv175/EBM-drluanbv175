#!/usr/bin/env python3
"""Bản TÓM TẮT CHỨNG CỨ TIẾNG VIỆT (TomTatChungCu) → hồ sơ nguồn trong vault Obsidian (02/12/2026).

Vì sao có — bác sĩ 02/12/2026: «Trích dẫn áp dụng cho thực hành lâm sàng đã có bản toàn văn tiếng việt một cách chi tiết chưa được
đồng bộ đúng». Đo cùng ngày: 294/311 nguồn «Áp dụng» có bản tóm tắt tiếng Việt gắn ĐÚNG bản ghi EndNote, nhưng 0/311 hiện trong
vault — hồ sơ nguồn `04 Bằng chứng/PMID n.md` chỉ có tên bài, bảng chủ đề và liên kết, không có một chữ nào của bản tóm tắt.

Nguồn DUY NHẤT: `<thư mục EndNote>/TomTatChungCu/_nguon/<khoá>.json` — đúng tệp `tom_tat_chung_cu_word.dung()` ghi SAU KHI bản tóm tắt
qua cổng số liệu (`kiem_tom_tat`) và kiểm chéo độc lập (`kiem_ket_qua_kiem_cheo`), cùng lúc dựng Word/PDF gắn vào EndNote. Mô-đun này:
- chỉ ĐỌC; không sửa JSON, không đụng EndNote, không ghi ngược về hệ;
- trình bày lại NGUYÊN VĂN theo đúng thứ tự mục của bản Word (`dung_word`: 11 mục, nguyên tắc/nhãn thuốc 10 mục), cùng quy ước trình
  bày tiếng Việt (`trinh_bay_vi`: thập phân dấu phẩy, thuật ngữ thống nhất) và cùng dấu nhấn (đỏ = cảnh báo, xanh = lợi ích, cam =
  [CẦN …], xám nghiêng = [ngoài bài …]) — không thêm, không bớt, không diễn giải; test khoá «mọi lá chữ bản Word in ra đều có mặt»;
- bài ĐÃ RÚT/QUAN NGẠI ⇒ KHÔNG hiện nội dung tóm tắt (bộ dựng Word cũng chặn bài đã rút), chỉ ghi rõ là đã ẩn;
- giữ nguyên lời «CẦN BÁC SĨ KIỂM CHỨNG» của bản Word: đây là bản máy soạn, không phải phê duyệt; quyết định cho người bệnh là Cổng A.

Chữ Markdown phải AN TOÀN: dữ liệu có thể chứa `[[`, `#ESC`, `$`, `%%`, `<5`, `|` — để nguyên thì Obsidian biến thành liên kết giả,
tag giả, công thức, chú thích ẩn, thẻ HTML hay vỡ bảng. Mọi chữ dữ liệu đi qua `thoat()` (thoát bằng `\\` theo CommonMark; `<` → `&lt;`).

Hàm chính (thuần, tất định): `nap_kho(thu_muc) -> KhoTomTat` · `van_tay(thu_muc)` · `phan_hub(ban, ...) -> list[str]`.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

TEN_MUC = "Tóm tắt chứng cứ tiếng Việt"
TEN_THU_MUC_NGUON = "_nguon"
DUOI_TEP = "_TomTatChungCu"
BIEN_THU_MUC = "EBM_TOM_TAT_THU_MUC"        # ghi đè thư mục TomTatChungCu (test/máy khác); chuỗi rỗng = tắt lớp này
TOI_DA_VI_TRI = 3                            # như `tom_tat_chung_cu_word.TOI_DA_VI_TRI`


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, str(Path(__file__).with_name(tep)))
    if sp is None or sp.loader is None:
        raise ImportError(tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


# Dùng CHUNG hằng và hàm trình bày của bộ dựng Word — một nguồn sự thật: đổi quy ước ở đó thì vault đổi theo, không lệch.
W = sys.modules.get("tom_tat_chung_cu_word") or _nap("tom_tat_chung_cu_word", "tom_tat_chung_cu_word.py")


def sha16(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:16]


# ───────────────────────────── kho tóm tắt ─────────────────────────────
@dataclass
class BanTomTat:
    khoa: str                     # PMID-123 / REC-456
    tt: dict                      # nội dung `_nguon/<khoa>.json` (đã qua cổng)
    tep_json: Path
    sha: str                      # băm nội dung tệp JSON (16 ký tự)
    pdf: Path | None = None       # <khoá>_TomTatChungCu.pdf (bản gắn trong EndNote)
    docx: Path | None = None


@dataclass
class KhoTomTat:
    thu_muc: Path | None = None
    do_duoc: bool = False         # đọc được thư mục `_nguon` (False ⇒ «không đo được», KHÔNG phải «không có bản nào»)
    loi: str = ""
    theo_pmid: dict = field(default_factory=dict)
    theo_doi: dict = field(default_factory=dict)
    hong: list = field(default_factory=list)          # tệp JSON hỏng/không đúng khuôn — báo ra, không đoán
    trung: list = field(default_factory=list)         # hai tệp cùng một định danh — báo ra
    so_tep: int = 0

    def tra(self, pmid: str, doi: str) -> BanTomTat | None:
        """PMID trước, DOI sau (cùng thứ tự với khoá hồ sơ nguồn của vault)."""
        if pmid and pmid in self.theo_pmid:
            return self.theo_pmid[pmid]
        d = (doi or "").strip().lower()
        return self.theo_doi.get(d) if d else None


def thu_muc_mac_dinh() -> Path | None:
    """Thư mục `TomTatChungCu` cạnh thư viện EndNote khai ở `~/.ebm-endnote.json`. Dưới pytest KHÔNG tự đọc thư viện thật của
    bác sĩ (chỉ khi test khai `EBM_TOM_TAT_THU_MUC`); biến khai rỗng ⇒ tắt lớp này."""
    if BIEN_THU_MUC in os.environ:
        v = os.environ[BIEN_THU_MUC].strip()
        return Path(v).expanduser() if v else None
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return None
    try:
        sk = sys.modules.get("endnote_suc_khoe") or _nap("endnote_suc_khoe", "endnote_suc_khoe.py")
        tv = sk.thu_vien_cau_hinh()
    except Exception:  # noqa: BLE001 — không nạp được cấu hình EndNote ⇒ không đo được, không sập lượt sinh
        return None
    return W.thu_muc_ra(Path(tv)) if tv else None


def _chuan_pmid(v) -> str:
    s = re.sub(r"(?i)^pmid[:\s]*", "", str(v or "").strip())
    return s if re.fullmatch(r"\d{1,9}", s) else ""


def van_tay(thu_muc: Path | None) -> str | None:
    """Dấu vân tay RẺ của kho (tên · cỡ · mtime của mọi JSON nguồn + tên/cỡ PDF/Word) để biết vault đã cũ chưa mà không đọc nội dung.
    None = không đo được (chưa khai/không đọc được thư mục) — người gọi KHÔNG được coi là «kho đổi»."""
    if thu_muc is None:
        return None
    try:
        dong = []
        for p in sorted((thu_muc / TEN_THU_MUC_NGUON).glob("*.json")):
            st = p.stat()
            dong.append("j|%s|%d|%d" % (p.name, st.st_size, st.st_mtime_ns))
        if not dong:
            return None
        for p in sorted(thu_muc.glob("*" + DUOI_TEP + ".*")):
            if p.suffix.lower() in (".pdf", ".docx"):
                dong.append("t|%s|%d" % (p.name, p.stat().st_size))
    except OSError:
        return None
    return sha16("\n".join(dong).encode("utf-8"))


def nap_kho(thu_muc: Path | None) -> KhoTomTat:
    """Đọc mọi `_nguon/*.json`. Hai tệp cùng một định danh: giữ tệp đứng TRƯỚC theo thứ tự tên (tất định; `PMID-…` — khoá chuẩn
    của bộ dựng — luôn đứng trước `REC-…`) và ghi vào `trung` để lộ ra, không đoán bản nào đúng."""
    kho = KhoTomTat(thu_muc=thu_muc)
    if thu_muc is None:
        kho.loi = "chưa khai thư viện EndNote (~/.ebm-endnote.json) — không đo được kho tóm tắt tiếng Việt"
        return kho
    nguon = thu_muc / TEN_THU_MUC_NGUON
    try:
        tep = sorted(nguon.glob("*.json"))
    except OSError as e:
        kho.loi = "không đọc được %s: %s" % (nguon, e)
        return kho
    if not nguon.is_dir() or not tep:
        kho.loi = "không thấy %s (OneDrive chưa tải về?)" % nguon
        return kho
    kho.do_duoc = True
    kho.so_tep = len(tep)
    for p in tep:
        try:
            b = p.read_bytes()
            tt = json.loads(b.decode("utf-8"))
        except (OSError, ValueError) as e:
            kho.hong.append("%s: %s" % (p.name, e))
            continue
        if not isinstance(tt, dict) or not isinstance(tt.get("loai_thiet_ke"), str):
            kho.hong.append("%s: không đúng khuôn tóm tắt" % p.name)
            continue
        khoa = p.stem
        pdf = thu_muc / (khoa + DUOI_TEP + ".pdf")
        docx = thu_muc / (khoa + DUOI_TEP + ".docx")
        ban = BanTomTat(khoa=khoa, tt=tt, tep_json=p, sha=sha16(b), pdf=pdf if pdf.is_file() else None,
                        docx=docx if docx.is_file() else None)
        pmid = _chuan_pmid(tt.get("pmid"))
        doi = str(tt.get("doi") or "").strip().lower()
        for bang, k in ((kho.theo_pmid, pmid), (kho.theo_doi, doi)):
            if not k:
                continue
            cu = bang.get(k)
            if cu is None:
                bang[k] = ban
                continue
            kho.trung.append("trùng định danh %s: %s và %s (dùng %s)" % (k, cu.khoa, khoa, bang[k].khoa))
    return kho


# ───────────────────────────── chữ Markdown an toàn ─────────────────────────────
# Ký tự CommonMark/Obsidian có nghĩa đặc biệt trong dòng: liên kết/wiki `[ ]`, nhấn `* _`, tag `#`, công thức `$`, mã `` ` ``,
# bảng `|`, thoát `\` — thoát từng ký tự bằng `\` (CommonMark cho phép với MỌI dấu câu ASCII). `%%` (chú thích ẩn), `==` (tô sáng),
# `~~` (gạch ngang) chỉ có nghĩa khi ĐI ĐÔI ⇒ chỉ thoát cặp, để «20%» hay «p = 0,03» giữ nguyên chữ trong chế độ sửa.
_CAN_THOAT = re.compile(r"([\\`*_\[\]#$|])")
_CAP_THOAT = re.compile(r"(%%|==|~~)")
MAU_OBS = {  # biến màu của CHÍNH giao diện Obsidian ⇒ đọc rõ ở cả nền sáng lẫn nền tối
    "do": "var(--color-red)", "la": "var(--color-green)", "cam": "var(--color-orange)", "duong": "var(--color-blue)",
    "xam": "var(--text-muted)", "navy": "var(--text-accent)",
}


def thoat(s: str) -> str:
    """Thoát chữ dữ liệu cho Markdown của Obsidian. Đọc ra (chế độ xem) giữ NGUYÊN từng ký tự."""
    s = _CAN_THOAT.sub(r"\\\1", s)
    s = _CAP_THOAT.sub(lambda m: "\\" + m.group(1)[0] + "\\" + m.group(1)[1], s)
    return s.replace("<", "&lt;")


def _to(chu: str, mau: str | None, *, dam: bool = False, nghieng: bool = False) -> str:
    """Bọc chữ ĐÃ THOÁT bằng màu/đậm/nghiêng. `<span>` nằm giữa dòng là HTML nội dòng ⇒ Markdown bên trong vẫn được hiểu."""
    if not chu:
        return ""
    if (dam or nghieng) and chu.strip():
        # Khoảng trắng ở mép nằm NGOÀI dấu nhấn: «**chữ **» không phải in đậm theo CommonMark, dấu sao hiện ra màn hình (128 chỗ, 22/12/2026)
        loi, dau = chu.strip(), chu[:len(chu) - len(chu.lstrip())]
        nhan = ("**" if dam else "") + ("*" if nghieng else "")
        chu = dau + nhan + loi + nhan[::-1] + chu[len(dau) + len(loi):]
    return '<span style="color:%s">%s</span>' % (MAU_OBS[mau], chu) if mau else chu


def viet(text, *, mau: str | None = None, dam: bool = False) -> str:
    """Bản Markdown của `tom_tat_chung_cu_word._viet`: cùng `trinh_bay_vi`, cùng năm dấu nhấn. Chữ thường mang `mau`/`dam` của ô."""
    text = W.trinh_bay_vi(W._o(text))
    manh: list = []                                # [(chữ, màu, đậm, nghiêng)]

    def them(chu: str, m_: str | None, d: bool = False, n: bool = False) -> None:
        # Hai mảnh kề nhau CÙNG kiểu ⇒ một mảnh: bọc riêng cho «**a****b**», Obsidian đọc thành chữ kèm dấu sao thừa (22/12/2026)
        if chu and manh and manh[-1][1:] == (m_, d, n):
            manh[-1] = (manh[-1][0] + chu, m_, d, n)
        elif chu:
            manh.append((chu, m_, d, n))
    vt = 0
    for m in W._DANH_DAU.finditer(text):
        them(text[vt:m.start()], mau, dam)
        if m.group(1):
            them(m.group(1), mau, True)
        elif m.group(2):
            them(W.bo_dam_long(m.group(2)), "do", True)
        elif m.group(3):
            them(W.bo_dam_long(m.group(3)), "la", True)
        elif m.group(4):
            them(m.group(4), "cam", True)
        else:
            them(m.group(5), "xam", False, True)
        vt = m.end()
    them(text[vt:], mau, dam)
    ra = []
    for i, (c, m_, d, n) in enumerate(manh):
        t = _to(thoat(c), m_, dam=d, nghieng=n)
        if (d or n) and not m_ and c.strip():
            truoc, sau = (manh[i - 1][0][-1:] if i else ""), (manh[i + 1][0][:1] if i + 1 < len(manh) else "")
            if (truoc.isalnum() and not c[0].isalnum() and not c[0].isspace()) or (sau.isalnum() and not c[-1].isalnum() and not c[-1].isspace()):
                t = "<span>%s</span>" % t        # «chữ**(ghi chú)**chữ»: dấu nhấn sát chữ ở phía ngoài, sát dấu câu ở phía trong ⇒ không được hiểu
        ra.append(t)
    return "".join(ra)


def van_ban_tron(md: str) -> str:
    """Chữ ĐỌC ĐƯỢC của một đoạn Markdown do mô-đun này viết (bỏ thẻ màu, dấu nhấn, dấu thoát) — để test so với bản Word."""
    s = re.sub(r'<span(?: style="[^"]*")?>|</span>', "", md)
    ra, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            ra.append(s[i + 1])
            i += 2
            continue
        if c == "*":
            i += 1
            continue
        ra.append(c)
        i += 1
    return "".join(ra).replace("&lt;", "<")


def chu_word(text) -> str:
    """Chữ bản Word IN RA cho một lá dữ liệu (`_viet`: `trinh_bay_vi` + bỏ dấu nhấn, giữ nguyên [CẦN …]/[ngoài bài …])."""
    t = W.trinh_bay_vi(W._o(text))
    return W._DANH_DAU.sub(lambda m: W.bo_dam_long(m.group(2) or m.group(3)) if (m.group(2) or m.group(3)) else next(g for g in m.groups() if g), t)


# ───────────────────────────── khối dựng ─────────────────────────────
def _hop(loai: str, nhan: str, noi_dung, *, danh_sach: bool = False) -> list[str]:
    """Bản Markdown của ô tô nền `_hop`: callout Obsidian. Rỗng ⇒ vẫn in (bản Word in «—»)."""
    if danh_sach:
        ds = [x for x in noi_dung or [] if not W._rong(x)]
        return ["> [!%s] %s" % (loai, nhan)] + ["> %d. %s" % (i, viet(x)) for i, x in enumerate(ds, 1)] + [""]
    return ["> [!%s] %s" % (loai, nhan), "> " + viet(noi_dung), ""]


def _danh_sach(xs) -> list[str]:
    return ["- " + viet(x) for x in xs or [] if not W._rong(x)]


def _nhan_dong(nhan: str, noi_dung, mau: str) -> list[str]:
    return [_to(thoat(nhan + ":"), mau, dam=True) + " " + viet(noi_dung), ""]


def _nhan(nhan: str, mau: str) -> str:
    return _to(thoat(nhan), mau, dam=True)


def _o_bang(gt) -> str:
    """Ô bảng: chuỗi hoặc (chuỗi, {dam, mau, nen}) như `_bang` của bản Word. Nền ô không có trong bảng Markdown ⇒ màu chữ thay nền."""
    kieu = {}
    if isinstance(gt, tuple):
        gt, kieu = gt
    mau = kieu.get("mau") or kieu.get("nen")
    if mau not in MAU_OBS:
        mau = None
    return viet(gt, mau=mau, dam=bool(kieu.get("dam")))


def _bang(tieu_de: list[str], hang: list[list]) -> list[str]:
    ra = ["| " + " | ".join(thoat(t) for t in tieu_de) + " |", "|" + "|".join("---" for _ in tieu_de) + "|"]
    ra.extend("| " + " | ".join(_o_bang(o) for o in h) + " |" for h in hang)
    return ra + [""]


def _muc(so: int, ten: str) -> list[str]:
    return ["### %d. %s" % (so, thoat(ten)), ""]


def lien_ket_tep(p: Path | None, nhan: str) -> str:
    """Liên kết mở tệp bằng ứng dụng mặc định của máy (Xem trước/Word) — đường dẫn tuyệt đối, mã hoá %."""
    return "[%s](file://%s)" % (nhan, quote(str(p))) if p else ""


def than_tom_tat(ban: BanTomTat, *, vi_tri: list[str] | None = None, nhan_rut: str = "") -> list[str]:
    """Toàn bộ bản tóm tắt, ĐÚNG thứ tự mục và nhãn của `tom_tat_chung_cu_word.dung_word`. `vi_tri`: dòng «bài là nguồn của khuyến cáo
    trên dashboard» (bản Word đọc từ ngữ cảnh dashboard; vault tính từ chính các dòng hiện hành của hồ sơ nguồn — ĐÃ thoát Markdown);
    `nhan_rut`: tình trạng rút bài theo sổ xác minh của hệ (chính dòng «Rút bài» ở đầu hồ sơ nguồn)."""
    tt = ban.tt
    tk = str(tt.get("loai_thiet_ke") or "")
    ten_tk = W.TEN_THIET_KE.get(tk, tk)
    dn = tt.get("diem_nhan") or {}
    la_guideline = tk in ("guideline", "nhan_thuoc")
    L: list[str] = []

    so = 1
    L += _muc(so, "Kết luận cho thực hành")
    L += _hop("success", "ĐIỂM NHẤN CHO THỰC HÀNH", tt.get("ket_luan_thuc_hanh"), danh_sach=True)

    so += 1
    gy = tt.get("goi_y_ap_dung") or {}
    L += _muc(so, "Áp dụng nhanh tại phòng khám")
    if vi_tri:
        L += ["> [!info] BÀI LÀ NGUỒN CỦA KHUYẾN CÁO TRÊN DASHBOARD"] + ["> %d. %s" % (i, x) for i, x in enumerate(vi_tri, 1)] + [""]
    L += _hop("tip", "ĐIỂM NHẤN:", dn.get("goi_y"))
    for nhan, khoa, mau in (("NÊN LÀM", "nen_lam", "la"), ("KHÔNG NÊN", "khong_nen", "do"),
                            ("THẬN TRỌNG / ĐIỀU KIỆN", "dieu_kien", "cam"), ("THEO DÕI", "theo_doi", "duong")):
        if not W._rong(gy.get(khoa)):
            L += [_nhan(nhan, mau), ""] + _danh_sach(gy.get(khoa)) + [""]

    so += 1
    L += _muc(so, "Thông tin trích dẫn")
    L += _hop("note", "ĐIỂM NHẤN:", dn.get("thong_tin"))
    bc = tt.get("boi_canh") or {}
    L += _bang(["Mục", "Nội dung"], [
        [("Thiết kế", {"dam": True}), f"**{ten_tk}** — {W._o(tt.get('thiet_ke_mo_ta'))}"],
        [("Lĩnh vực", {"dam": True}), tt.get("linh_vuc")],
        [("Địa điểm", {"dam": True}), bc.get("dia_diem")],
        [("Thời gian", {"dam": True}), bc.get("thoi_gian")],
        [("Đăng ký", {"dam": True}), bc.get("dang_ky")],
        [("Tài trợ", {"dam": True}), bc.get("tai_tro")],
        [("Xung đột lợi ích", {"dam": True}), bc.get("xung_dot_loi_ich")],
        [("Rút bài", {"dam": True}), (nhan_rut or "—") + " (sổ xác minh nguồn của hệ — dòng «Rút bài» đầu ghi chú)"],
    ])

    so += 1
    pico = tt.get("cau_hoi_lam_sang") or {}
    L += _muc(so, "Câu hỏi lâm sàng (PICO)")
    L += _hop("note", "ĐIỂM NHẤN:", dn.get("pico"))
    L += _bang(["Thành phần", "Nội dung"], [
        [("Loại câu hỏi", {"dam": True}), pico.get("loai")],
        [("P — Người bệnh", {"dam": True, "mau": "navy"}), pico.get("P")],
        [("I — Can thiệp / phơi nhiễm", {"dam": True, "mau": "navy"}), pico.get("I")],
        [("C — So sánh", {"dam": True, "mau": "navy"}), pico.get("C")],
        [("O — Kết cục", {"dam": True, "mau": "navy"}), pico.get("O")]])

    so += 1
    if la_guideline:
        L += _muc(so, "Phạm vi và phương pháp xây dựng")
        L += _hop("note", "ĐIỂM NHẤN:", dn.get("phuong_phap"))
        L += [viet(tt.get("phan_tich")), ""]
        dt_ = tt.get("doi_tuong") or {}
        if not W._rong(dt_):
            L += _nhan_dong("Đối tượng áp dụng", dt_.get("dac_diem_nen") or dt_.get("co_mau"), "navy")
        so += 1
        L += _muc(so, "Các khuyến cáo (phân hạng NGUYÊN BẢN của nguồn)")
        L += _hop("note", "ĐIỂM NHẤN:", dn.get("ket_qua"))
        L += _bang(["#", "Khuyến cáo", "Độ mạnh khuyến cáo", "Mức chứng cứ", "Trang"],
                   [[str(i), (kc.get("noi_dung"), {"dam": bool(kc.get("lien_quan_dashboard"))}),
                     (kc.get("luc_khuyen_cao"), {"dam": True, "mau": "navy"}), (kc.get("muc_chung_cu"), {"dam": True}),
                     kc.get("trang")] for i, kc in enumerate(tt.get("khuyen_cao") or [], 1)])
    else:
        dt_ = tt.get("doi_tuong") or {}
        ct = tt.get("can_thiep_so_sanh") or {}
        kc_ = tt.get("ket_cuc") or {}
        L += _muc(so, "Phương pháp")
        L += _hop("note", "ĐIỂM NHẤN:", dn.get("phuong_phap"))
        L += ["#### Đối tượng", ""]
        L += _nhan_dong("Cỡ mẫu", dt_.get("co_mau"), "navy")
        L += [_nhan("Tiêu chuẩn chọn", "la"), ""] + _danh_sach(dt_.get("tieu_chuan_chon")) + [""]
        L += [_nhan("Tiêu chuẩn loại", "do"), ""] + _danh_sach(dt_.get("tieu_chuan_loai")) + [""]
        L += _nhan_dong("Đặc điểm nền", dt_.get("dac_diem_nen"), "navy")
        if not W._rong(ct):
            L += ["#### Can thiệp và so sánh", ""]
            L += _nhan_dong("Can thiệp", ct.get("can_thiep"), "la")
            L += _nhan_dong("So sánh", ct.get("so_sanh"), "duong")
            L += _nhan_dong("Điều trị đi kèm", ct.get("dong_tri_lieu"), "xam")
        L += ["#### Kết cục và theo dõi", ""]
        L += _nhan_dong("Kết cục chính", kc_.get("chinh"), "navy")
        L += [_nhan("Kết cục phụ", "duong"), ""] + _danh_sach(kc_.get("phu")) + [""]
        L += _nhan_dong("Thời gian theo dõi", kc_.get("theo_doi"), "navy")
        L += ["#### Phân tích thống kê", "", viet(tt.get("phan_tich")), ""]

        def dong(h: dict, *, dau: str = "") -> list:
            ten = W._o(h.get("ket_cuc")) + (" (CHÍNH)" if h.get("chinh") else "")
            o = [((dau + " " if dau else "") + ten, {"dam": bool(h.get("chinh"))})]
            o += [W._gia_tri(h, "nhom_can_thiep"), W._gia_tri(h, "nhom_so_sanh"), (W._hieu_ung_ktc(h), {"dam": True}), W._gia_tri(h, "p")]
            # Bảng trong vault tối đa 7 cột: NNT/NNH nằm CÙNG ô với chênh lệch tuyệt đối (bản Word khổ ngang giữ 8 cột)
            td, nnt = W._gia_tri(h, "tuyet_doi"), W._gia_tri(h, "nnt")
            o.append(td if nnt == "—" else ("NNT/NNH %s" % nnt if td == "—" else "%s; NNT/NNH %s" % (td, nnt)))
            return o + [W._o(h.get("trang"))]
        cot_so = [("Tuyệt đối · NNT/NNH" if c == "Tuyệt đối" else c) for c in W.COT_BANG_SO if c != "NNT/NNH"]
        so += 1
        L += _muc(so, "Kết quả")
        L += _hop("success", "ĐIỂM NHẤN:", dn.get("ket_qua"))
        L += _bang(cot_so, [dong(h) for h in tt.get("ket_qua") or []])
        if any(h.get("may_tinh") for h in (tt.get("ket_qua") or []) + (tt.get("tac_hai") or [])):
            L += [_to(thoat("† Số do MÁY tính từ số liệu của bài (cách tính ở mục Phân tích thống kê) — không phải số bài báo "
                            "công bố. Dòng in đậm «(CHÍNH)» = kết cục chính."), "xam", nghieng=True), ""]
        if not W._rong(tt.get("phan_nhom")):
            L += [_nhan("Phân nhóm", "duong"), ""] + _danh_sach(tt.get("phan_nhom")) + [""]
        so += 1
        L += _muc(so, "Tác hại và an toàn")
        L += _hop("danger", "ĐIỂM NHẤN:", dn.get("tac_hai"))
        if tt.get("tac_hai"):
            dau_th = {"bat_loi": "🔴", "loi": "🟢", "tuong_duong": "⚪"}
            L += _bang(cot_so, [dong(h, dau=dau_th.get(str(h.get("danh_gia") or ""), "")) for h in tt["tac_hai"]])
            L += [_to(thoat("🔴 = nhóm can thiệp nhiều tác hại hơn · 🟢 = ít hơn · ⚪ = không khác biệt (bản Word: nền đỏ/xanh lá/xám)."),
                      "xam", nghieng=True), ""]
        if not W._rong(tt.get("tac_hai_ghi_chu")):
            L += [viet(tt.get("tac_hai_ghi_chu")), ""]

    so += 1
    nsl = tt.get("nguy_co_sai_lech") or {}
    cong_cu = str(nsl.get("cong_cu") or "")
    agree = W._do_chat_luong(cong_cu)
    ten_muc = ("Thẩm định chất lượng phương pháp" if W._chuan_cong_cu(cong_cu).startswith("agree") else "Thẩm định nguy cơ sai lệch")
    L += ["### %d. %s — %s" % (so, thoat(ten_muc), thoat(W._o(nsl.get("cong_cu")))), ""]
    L += _hop("note", "ĐIỂM NHẤN:", dn.get("nguy_co_sai_lech"))
    L += _bang(["Miền", "Đánh giá", "Lý do", "Tr."],
               [[(m.get("ten"), {"dam": True}),
                 (W.muc_chuan(cong_cu, str(m.get("danh_gia") or "")),
                  {"dam": True, "mau": W._mau_danh_gia(str(m.get("danh_gia")), agree=agree)}),
                 m.get("ly_do"), m.get("trang")] for m in nsl.get("mien") or []])
    mau_tt = W._mau_danh_gia(W._bo_so_dem_nc_goc(str(nsl.get("tong_the"))), agree=agree) or "navy"
    L += [_nhan("TỔNG THỂ:", mau_tt) + " " + viet(nsl.get("tong_the")), ""]

    so += 1
    so_grade = so
    L += _muc(so, "Mức chắc chắn của chứng cứ (GRADE)")
    L += _hop("note", "ĐIỂM NHẤN:", dn.get("grade"))
    L += _bang(["Kết cục", "Mức chắc chắn", "Lý do hạ / nâng"],
               [[(g.get("ket_cuc"), {"dam": True}), (str(g.get("muc", "")).upper(), {"dam": True, "mau": W.MAU_GRADE.get(g.get("muc"))}),
                 g.get("ly_do")] for g in tt.get("grade_de_xuat") or []])

    so += 1
    ka = tt.get("kha_nang_ap_dung") or {}
    L += _muc(so, "Khả năng áp dụng cho người bệnh ngoại trú Việt Nam")
    L += _hop("note", "ĐIỂM NHẤN:", dn.get("ap_dung_vn"))
    L += _nhan_dong("TƯƠNG ĐỒNG", ka.get("tuong_dong"), "la")
    L += _nhan_dong("KHÁC BIỆT", ka.get("khac_biet"), "cam")
    L += _nhan_dong("TRIỂN KHAI TẠI VIỆT NAM", ka.get("trien_khai_viet_nam"), "duong")

    so += 1
    L += _muc(so, "Điểm mạnh và hạn chế")
    L += _hop("note", "ĐIỂM NHẤN:", dn.get("manh_han_che"))
    L += [_nhan("ĐIỂM MẠNH", "la"), ""] + _danh_sach(tt.get("diem_manh")) + [""]
    L += [_nhan("HẠN CHẾ", "do"), ""] + _danh_sach(tt.get("han_che")) + [""]

    # Lưu ý CUỐI — nơi DUY NHẤT của «cần kiểm chứng», như bản Word (bác sĩ 19/10/2026).
    L += ["### Lưu ý", ""]
    L += ["> [!warning] CẦN BÁC SĨ KIỂM CHỨNG:",
          "> " + thoat("bản tóm tắt do máy (Claude) soạn từ toàn văn PDF. Mức chắc chắn GRADE ở mục %d do máy đánh giá theo phương pháp "
                       "GRADE; phần áp dụng vào thực hành là gợi ý — quyết định cho từng người bệnh thuộc bác sĩ (Cổng A). Dòng «bài là "
                       "nguồn của khuyến cáo trên dashboard» ở mục 2 là trạng thái của dashboard (ứng viên), không phải phê duyệt." % so_grade),
          ""]
    if not W._rong(tt.get("can_xac_nhan")):
        L += [_nhan("ĐIỂM CẦN XÁC NHẬN", "cam"), ""] + _danh_sach(tt.get("can_xac_nhan")) + [""]
    tep = " · ".join(x for x in (lien_ket_tep(ban.pdf, "PDF"), lien_ket_tep(ban.docx, "Word")) if x) or "—"
    L += ["| Nguồn của bản tóm tắt | |", "|---|---|",
          "| Bản đầy đủ (cùng bản gắn trong EndNote) | %s |" % tep,
          "| Dữ liệu đã qua cổng | `%s/%s` · băm %s |" % (TEN_THU_MUC_NGUON, ban.tep_json.name, ban.sha),
          "| Người soạn | %s |" % viet(tt.get("nguoi_soan") or "Claude (máy)"),
          "| Khuôn | phiên bản %s — tools/tom_tat_chung_cu_word.py |" % thoat(str(tt.get("phien_ban_khuon") or W.PHIEN_BAN_KHUON)),
          "", _to("Không chứa thông tin định danh người bệnh.", "xam", nghieng=True)]
    return L


# ───────────────────────────── ghép vào hồ sơ nguồn ─────────────────────────────
def vi_tri_tu_hub(dong_hien_hanh: list[dict]) -> list[str]:
    """Dòng «bài là nguồn của khuyến cáo trên dashboard» từ các dòng HIỆN HÀNH của hồ sơ nguồn — cùng nhãn và trục QUYẾT ĐỊNH của
    dashboard như `vi_tri_khuyen_cao` của bản Word («Áp dụng» trước). Tối đa `TOI_DA_VI_TRI` dòng + một dòng đếm phần còn lại."""
    nhan_dec, nhan_hang = W.NHAN_QUYET_DINH_DASH, W.NHAN_MUC_DASH
    thu_tu = {"apply": 0, "consider": 1, "notyet": 2}
    ds = sorted(dong_hien_hanh, key=lambda r: (thu_tu.get(r.get("dec", ""), 3), r.get("slug", ""), r.get("title", "")))
    ra, da = [], set()
    for r in ds:
        k = (r.get("slug"), r.get("title"))
        if k in da:
            continue
        da.add(k)
        ra.append("**%s** — «%s» · [[%s]] · mức chứng cứ trên dashboard: %s" % (
            thoat(nhan_dec.get(r.get("dec", ""), r.get("dec", "") or "—")), thoat(W._o(r.get("title"))), r.get("slug", ""),
            thoat(nhan_hang.get(r.get("grade", ""), r.get("grade", "") or "—"))))
    if len(ra) > TOI_DA_VI_TRI:
        con = len(ra) - TOI_DA_VI_TRI
        ra = ra[:TOI_DA_VI_TRI] + ["… và %d mục khác — xem bảng «Được trích trong … chủ đề» ở trên" % con]
    return ra


def dau_hub(ban: BanTomTat | None, *, rut: bool, co_ap_dung: bool) -> list[str]:
    """Hộp ngắn ĐẦU hồ sơ nguồn: có bản tóm tắt (kèm kết luận thực hành + liên kết), bị ẩn vì đã rút, hoặc nguồn «Áp dụng» CHƯA có
    bản tóm tắt (để lộ khoảng hở — «không có» không bị im lặng như «ổn»)."""
    if ban is None:
        if co_ap_dung and not rut:
            return ["> [!todo] Chưa có bản tóm tắt chứng cứ tiếng Việt",
                    "> Nguồn này đang đỡ một mục «Áp dụng ngay» nhưng kho `TomTatChungCu` chưa có bản tóm tắt đã qua cổng. Dựng bằng "
                    "`python3 tools/tom_tat_chung_cu_word.py` (đọc toàn văn + kiểm chéo độc lập; tốn token — cần bác sĩ duyệt).", ""]
        return []
    if rut:
        return ["> [!danger] Bản tóm tắt tiếng Việt bị ẨN",
                "> Kho có bản tóm tắt (%s) nhưng nguồn đã rút/quan ngại theo sổ xác minh — không hiển thị để khỏi dùng làm căn cứ." % ban.khoa, ""]
    tep = " · ".join(x for x in (lien_ket_tep(ban.pdf, "mở PDF"), lien_ket_tep(ban.docx, "mở Word")) if x)
    L = ["> [!abstract] %s — có bản đầy đủ" % TEN_MUC,
         "> [[#%s|↓ Đọc ngay trong ghi chú này]]%s · cùng bản gắn trong EndNote" % (TEN_MUC, (" · " + tep) if tep else ""),
         "> **Kết luận cho thực hành:**"]
    L += ["> %d. %s" % (i, viet(x)) for i, x in enumerate([x for x in ban.tt.get("ket_luan_thuc_hanh") or [] if not W._rong(x)], 1)]
    return L + [""]


def phan_hub(ban: BanTomTat, *, vi_tri: list[str] | None = None, nhan_rut: str = "") -> list[str]:
    """Mục `## Tóm tắt chứng cứ tiếng Việt` đầy đủ (gọi khi nguồn CHƯA rút)."""
    tk = str(ban.tt.get("loai_thiet_ke") or "")
    L = ["## %s" % TEN_MUC, "",
         _to(thoat("Trình bày lại NGUYÊN VĂN bản tóm tắt đã qua cổng số liệu và kiểm chéo độc lập (%s) — cùng nội dung bản Word/PDF gắn "
                   "trong EndNote. Thiết kế: %s." % (ban.khoa, W.TEN_THIET_KE.get(tk, tk))), "xam", nghieng=True), ""]
    return L + than_tom_tat(ban, vi_tri=vi_tri, nhan_rut=nhan_rut)
