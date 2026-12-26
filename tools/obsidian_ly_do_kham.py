#!/usr/bin/env python3
"""LỐI VÀO THEO LÝ DO KHÁM trong vault Obsidian (23/12/2026).

Vì sao có. Trang đầu của vault xếp theo chuyên khoa và tên bệnh, nhưng người bệnh vào phòng khám với một lý do («sốt», «đau lưng»), chưa có
tên bệnh. Lớp này thêm hai thứ (mẫu «Ba dòng sau khám» ở `obsidian_tien_ich.py`):

1. Mỗi lý do khám một trang: dấu hiệu nguy hiểm cần loại trước, rồi nghĩ tới bệnh nào thì mở thẻ nào.
2. Trang «Vấn đề chưa có hồ sơ»: hệ chưa trả lời được gì, sẽ làm theo thứ tự nào. Vấn đề nào có hồ sơ rồi thì tự rời danh sách.

Luật:
- Trang CHỈ ĐƯỜNG. Dấu hiệu nguy hiểm chỉ lấy ở ngân hàng `clinical_runtime/safety_net_templates.json`, khối còn chờ bác sĩ
  chuẩn y (`de_xuat`) thì không lấy; lý do khám chưa có khối thì nói thẳng là chưa có, không tự viết.
- Dữ liệu nối ở `sync/ly-do-kham.json`. Khoá không có trong vault và cũng không khai «chưa có» ⇒ `khoa_la`, không âm thầm bỏ qua.
- Hàm thuần: cùng đầu vào cho cùng đầu ra, không đọc ghi tệp. Không đổi quyết định hay mức chắc chắn.
"""
from __future__ import annotations

import json
import re
from collections import Counter

TRAN_BANG_HINH = 3            # số bảng hình ảnh gợi ở một lý do khám; liệt kê cả sáu bảng cho «đau lưng» thì không còn là chỉ đường
PHIEN_BAN = 2                 # đổi bố cục trang ⇒ tăng số này (manifest `ly_do_kham.phien_ban`): lượt nền tự dựng lại
THU_MUC = "00 Lý do khám"
TEN_TRANG = "00 Tìm theo lý do khám"
TEN_CHUA_CO = "Vấn đề chưa có hồ sơ"
KHOA_CHUNG = "LyDoKhamNgoaiTru_TiepCanChanDoanDieuTri"      # bảng chung về tiếp cận triệu chứng; các mục của nó nối theo TIÊU ĐỀ
THU_TU_DOT = ("Đang làm", "Ưu tiên 1", "Ưu tiên 2", "Ưu tiên 3")
_RE_NGAY = re.compile(r"_?\d{8}$")
_RE_GHI_NOI_BO = re.compile(r"\s*\(vòng \d+[^()]*\)")     # ghi chú của lượt rà soát nằm lẫn trong chữ cho bác sĩ đọc


def khoa_cua(slug: str) -> str:
    return _RE_NGAY.sub("", str(slug))


def doc_du_lieu(chu: str) -> dict | None:
    """Dữ liệu nối đã kiểm khuôn; hỏng hoặc sai khuôn ⇒ None (lớp TẮT, lượt sinh vẫn chạy)."""
    try:
        d = json.loads(chu)
        for r in d["ly_do"]:
            if not (r["ma"] and r["ten"] and isinstance(r["van_de"], list) and all(v["nghi"] and v["khoa"] for v in r["van_de"])):
                return None
            re.compile(r.get("muc_chung") or "")
        for c in d["chua_co"]:
            if not (c["ma"] and c["ten"] and c["nhan_ra"] and c["dot"] in THU_TU_DOT):
                return None
        return d
    except (ValueError, KeyError, TypeError, re.error):
        return None


def co_do_duyet(ngan_hang: dict | None, ma: str) -> dict | None:
    """Khối cờ đỏ cho bác sĩ của một hội chứng — chỉ khi có nguồn và KHÔNG còn chờ bác sĩ chuẩn y; còn lại ⇒ None."""
    h = ((ngan_hang or {}).get("hoi_chung") or {}).get(ma) if ma else None
    cd = (h or {}).get("co_do_cho_bac_si") or {}
    return cd if (h or {}).get("trang_thai") == "co-nguon" and cd.get("tieu_chi") and not cd.get("de_xuat") else None


def con_thieu(dl: dict, khoa_co) -> list:
    """Các vấn đề khai «chưa có» mà vault vẫn chưa có hồ sơ nào mang tên tương ứng."""
    co = tuple(khoa_co)
    return [c for c in dl["chua_co"] if not any(k.startswith(tuple(c["nhan_ra"])) for k in co)]


def khoa_la(dl: dict, khoa_co) -> list:
    """Khoá dashboard khai trong dữ liệu nối mà vault không có, và mã «chưa có» trỏ vào chỗ trống ⇒ dữ liệu nối đã lạc hậu."""
    co, ma = set(khoa_co), {c["ma"] for c in dl["chua_co"]}
    return sorted({v["khoa"] for r in dl["ly_do"] for v in r["van_de"]} - co) + sorted(
        {t for r in dl["ly_do"] for t in r.get("chua_co") or ()} - ma)


def _dau_thuong(chu: str) -> str:
    """Chữ đầu viết thường khi đứng giữa câu; phần còn lại giữ nguyên để không làm hỏng tên viết hoa như GRADE."""
    return chu[:1].lower() + chu[1:]


def _dau_trang(ten: str, ve: str) -> list:
    return ["# " + ten, "", "**Cần bác sĩ kiểm chứng** · " + ve, ""]


def _phan_co_do(cd: dict | None, vd) -> list:
    L = ["## Dấu hiệu nguy hiểm cần loại trước", ""]
    if cd is None:
        return L + ["Chưa có danh sách riêng cho lý do khám này. Đọc phần «Cờ đỏ / chuyển tuyến» ở đầu mỗi thẻ khám bên dưới; chưa có danh sách "
                    "không có nghĩa là không có dấu hiệu nguy hiểm.", ""]
    L += [vd._o(_RE_GHI_NOI_BO.sub("", cd["muc_dich"])), ""] if cd.get("muc_dich") else []
    L += ["%d. %s" % (i, vd._o(t["mo_ta"])) for i, t in enumerate(cd["tieu_chi"], 1)] + [""]
    ng = cd.get("nguon") or {}
    ds = ng if isinstance(ng, list) else [ng]
    chu = [vd._o(n.get("ten")) + (" (%s)" % vd.lien_md("PMID " + str(n["pmid"]), vd.url_pubmed(n["pmid"])) if n.get("pmid") else "")
           for n in ds if n.get("ten")]
    L += ["**Nguồn:** " + "; ".join(chu) + ".", ""] if chu else []
    L += ["**Giới hạn:** " + vd._o(cd["gioi_han_nguyen_van_cua_nguon"]), ""] if cd.get("gioi_han_nguyen_van_cua_nguon") else []
    return L


def _trang_ly_do(r: dict, theo_khoa: dict, ten: dict, ten_the: dict, thieu: dict, cd: dict | None, vd) -> list:
    L = _dau_trang(r["ten"], "[[%s|Mọi lý do khám]]" % TEN_TRANG)
    L += ["Trang này chỉ đường tới hồ sơ hệ đang có, không phải danh sách chẩn đoán đầy đủ.", ""]
    L += _phan_co_do(cd, vd)
    co = [(v["nghi"], theo_khoa[v["khoa"]]) for v in r["van_de"] if v["khoa"] in theo_khoa]
    L += ["## Nghĩ tới bệnh nào thì mở trang nào", ""]
    if co:
        L += ["| Nghĩ tới | Lúc đang khám | Cần đọc kỹ | Hình ảnh | Cập nhật |", "|---|---|---|---|---|"]
        for nghi, v in co:
            the = "[[%s\\|thẻ khám]]" % ten_the[v.slug] if v.slug in ten_the else "—"
            hinh = (vd.HA.neo_van_de(ten[v.slug], "%d hình" % len(v.hinh), bang=True) if v.hinh else "chính là trang này" if vd.HA.la_bang(v.slug)
                    else "không cần" if v.hinh_khong else "—")
            L.append("| %s | %s | [[%s\\|trang đầy đủ]] | %s | %s |" % (vd._o_bang(nghi), the, ten[v.slug], hinh, vd.ngay_vn(v.cap_nhat)))
        L.append("")
        # Bảng ghi thẳng trong lý do khám đứng trước, rồi tới bảng được nhiều bệnh ở trên dùng nhất. Bảng chỉ một bệnh dùng thì bệnh đó đã dẫn tới rồi.
        dem = Counter(t for _n, v in co for t in dict.fromkeys(t for t, _m in v.hinh))
        bang = list(dict.fromkeys([ten[v.slug] for _n, v in co if vd.HA.la_bang(v.slug)]
                                  + [t for t, n in sorted(dem.items(), key=lambda x: (-x[1], x[0])) if n > 1 or len(dem) == 1]))[:TRAN_BANG_HINH]
        if bang:
            L += ["**Khi nào chụp, chọn kỹ thuật nào:** " + " · ".join("[[%s]]" % t for t in bang)
                  + ". Tìm theo triệu chứng khác: [[%s]]." % vd.HA.TEN_TRANG, ""]
    else:
        L += ["Hệ chưa có hồ sơ nào cho lý do khám này.", ""]
    chung = theo_khoa.get(KHOA_CHUNG)
    mau = re.compile(r["muc_chung"], re.I) if r.get("muc_chung") else None
    muc = [m for m in chung.muc if mau.search(m.tieu_de)] if chung is not None and mau else []
    if muc:
        L += ["## Hỏi, khám và chọn xét nghiệm", ""]
        L += ["- [[%s#%s|%s]] %s *%s; mức chắc chắn: %s.*" % (
            ten[chung.slug], vd.tieu_de_the(m), vd.ma_hien(m), vd._o(m.tieu_de).rstrip(".") + ".", vd.DEC.get(m.dec, vd._o(m.dec)),
            _dau_thuong(vd.GRADE.get(m.grade, vd._o(m.grade))) or "chưa ghi") for m in muc] + [""]
    cho = [thieu[t] for t in r.get("chua_co") or () if t in thieu]
    if cho:
        L += ["## Hệ chưa có hồ sơ riêng", ""] + ["- %s (%s)" % (vd._o(c["ten"]), c["dot"].lower()) for c in cho]
        L += ["", "Gặp các vấn đề này thì tra hướng dẫn ngoài hệ. Danh sách đủ: [[%s]]." % TEN_CHUA_CO, ""]
    return L


def _trang_tong(dl: dict, theo_khoa: dict, thieu: dict, ngan_hang, vd) -> list:
    L = _dau_trang("Tìm theo lý do khám", "[[00 Bắt đầu|Về trang đầu]]")
    L += ["Người bệnh nói gì thì mở trang đó. Mỗi trang cho dấu hiệu nguy hiểm cần loại trước, rồi các bệnh cần nghĩ tới kèm thẻ khám.", "",
          "Tìm nhanh: bấm ⌘O (Windows: Ctrl+O) rồi gõ triệu chứng, ví dụ «sốt», «đau lưng».", "",
          "| Lý do khám | Hồ sơ có sẵn | Danh sách dấu hiệu nguy hiểm riêng | Vấn đề còn thiếu |", "|---|---|---|---|"]
    for r in dl["ly_do"]:
        L.append("| [[%s\\|%s]] | %d | %s | %s |" % (
            ten_trang(r), vd._o_bang(r["ten"]), sum(v["khoa"] in theo_khoa for v in r["van_de"]),
            "có" if co_do_duyet(ngan_hang, r.get("co_do", "")) else "chưa có",
            sum(t in thieu for t in r.get("chua_co") or ()) or "—"))
    return L + ["", "Vấn đề hệ chưa trả lời được: [[%s]]." % TEN_CHUA_CO, ""]


def _trang_chua_co(dl: dict, thieu: list, vd) -> list:
    cho = {}
    for r in dl["ly_do"]:
        for t in r.get("chua_co") or ():
            cho.setdefault(t, []).append(r)
    L = _dau_trang(TEN_CHUA_CO, "[[%s|Tìm theo lý do khám]]" % TEN_TRANG)
    L += ["Hệ chưa có hồ sơ cho %d vấn đề dưới đây. Gặp các vấn đề này thì tra hướng dẫn ngoài hệ; hệ không trả lời thay bằng suy đoán." % len(thieu), "",
          "Danh sách lập từ lượt rà 172 vấn đề khám ngoại trú ngày 23/12/2026. Vấn đề nào có hồ sơ thì tự rời danh sách ở lần cập nhật kế tiếp. "
          "Hệ làm theo thứ tự từ trên xuống; chưa hẹn ngày cho từng vấn đề.", ""]
    for dot in THU_TU_DOT:
        ds = [c for c in thieu if c["dot"] == dot]
        if ds:
            L += ["## %s (%d)" % (dot, len(ds)), "", "| Vấn đề | Chuyên khoa | Hay gặp ở lý do khám |", "|---|---|---|"]
            L += ["| %s | %s | %s |" % (vd._o_bang(c["ten"]), vd._o_bang(c.get("chuyen_khoa")) or "—",
                                        ", ".join("[[%s\\|%s]]" % (ten_trang(r), vd._o_bang(r["ten"])) for r in cho.get(c["ma"], ())) or "—")
                  for c in ds] + [""]
    return L


def ten_trang(r: dict) -> str:
    """Tên ghi chú của một lý do khám — có tiền tố để không trùng tên ghi chú nào khác trong vault."""
    return "Lý do khám · " + str(r["ten"]).replace("/", "-")


def ten_co_dinh(dl: dict) -> set:
    """Tên mọi ghi chú của lớp — trang vấn đề không được lấy trùng, vì liên kết Obsidian phân giải theo tên."""
    return {TEN_TRANG, TEN_CHUA_CO} | {ten_trang(r) for r in dl["ly_do"]}


def tien_to(thu_muc_chi_muc: str) -> tuple:
    """Tiền tố đường dẫn các ghi chú của lớp — cửa ra đổi `[[…]]` thành liên kết Markdown chuẩn ở đúng những ghi chú này."""
    return THU_MUC + "/", "%s/%s.md" % (thu_muc_chi_muc, TEN_CHUA_CO)


def tep(dl: dict, van_de: list, ten: dict, ten_the: dict, ngan_hang: dict | None, vd, khung_yaml, thu_muc_chi_muc: str, khuon: int) -> dict:
    """{đường dẫn: văn bản} của lớp. `van_de`, `ten`, `ten_the` như lớp thẻ khám; liên kết viết dạng `[[…]]`, lượt sinh đổi sang Markdown chuẩn."""
    theo_khoa = {khoa_cua(v.slug): v for v in van_de}
    ds_thieu = con_thieu(dl, theo_khoa)
    thieu = {c["ma"]: c for c in ds_thieu}
    goc = {"ebm_sinh_tu_dong": True, "ebm_khuon": khuon, "ebm_ly_do_kham": PHIEN_BAN}
    ve = ["---", "*Hệ chỉ đề xuất, bác sĩ quyết định cho từng người bệnh.* [[00 Bắt đầu|Về trang đầu]]"]

    def ra(yaml: dict, than: list) -> str:
        return "\n".join([khung_yaml({**goc, **yaml}), ""] + than + ve).rstrip() + "\n"

    kq = {"%s/%s.md" % (THU_MUC, TEN_TRANG): ra({"loai": "chi-muc", "aliases": ["triệu chứng", "lý do khám"], "tags": ["ebm/chi-muc"]},
                                               _trang_tong(dl, theo_khoa, thieu, ngan_hang, vd)),
          "%s/%s.md" % (thu_muc_chi_muc, TEN_CHUA_CO): ra({"loai": "chi-muc", "so_van_de": len(ds_thieu), "aliases": ["chưa giám sát"],
                                                          "tags": ["ebm/chi-muc"]}, _trang_chua_co(dl, ds_thieu, vd))}
    for r in dl["ly_do"]:
        kq["%s/%s.md" % (THU_MUC, ten_trang(r))] = ra(
            {"loai": "ly-do-kham", "aliases": [r["ten"]] + list(r.get("ten_khac") or ()), "tags": ["ebm/ly-do-kham"]},
            _trang_ly_do(r, theo_khoa, ten, ten_the, thieu, co_do_duyet(ngan_hang, r.get("co_do", "")), vd))
    return kq
