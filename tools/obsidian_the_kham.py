#!/usr/bin/env python3
"""THẺ KHÁM NHANH trong vault Obsidian — mỗi vấn đề lâm sàng một thẻ đọc gọn trong một màn hình (23/12/2026).

Vì sao có: bác sĩ duyệt mục «Thẻ khám nhanh một màn hình cho mỗi vấn đề: việc nên làm, không nên, cờ đỏ, liên kết tới chứng cứ».
Trang vấn đề đầy đủ trả lời tám câu hỏi, dài nhiều màn hình; lúc người bệnh đang ngồi trước mặt chỉ cần ba câu: có dấu hiệu nguy hiểm
không, hôm nay làm gì, tránh gì.

Luật dựng thẻ:
- Chữ lấy NGUYÊN VĂN ba danh sách `redFlags`, `doNow`, `dontDo` của dashboard đã qua cổng; không viết lại, không cắt giữa ý, không xếp lại thứ tự.
- Cờ đỏ LUÔN đủ ý và đứng đầu. Việc nên làm và không nên chỉ hiện các ý đầu vừa một màn hình; mọi ý còn lại nằm ở phần «Các ý còn lại»
  ngay dưới, và phần trên ghi rõ còn bao nhiêu ý ⇒ không ý nào biến mất.
- Mã khuyến cáo trong câu bấm được, tới đúng thẻ chứng cứ ở trang đầy đủ; cuối thẻ có bảng khuyến cáo đang áp dụng ngay kèm mức chắc chắn.
- Các dòng «Cần đọc trước» của trang vấn đề (nguồn đã rút, có quan ngại, đã có bản mới hơn) phải có mặt trên thẻ.
- Bản tin tuần và cảnh báo an toàn thuốc không phải một vấn đề khám ⇒ không có thẻ. Hồ sơ không có cả ba danh sách ⇒ không có thẻ.
- Không đổi quyết định hay mức chắc chắn. Hàm thuần: cùng đầu vào cho cùng đầu ra, không đọc ghi tệp.
"""
from __future__ import annotations

import re
from urllib.parse import unquote

PHIEN_BAN = 3                 # đổi bố cục hoặc cách đặt tên thẻ ⇒ tăng số này (manifest `the_kham.phien_ban`): lượt nền tự dựng lại
THU_MUC = "00 Thẻ khám nhanh"
HAU_TO = " · thẻ khám"
NGAN_SACH_CHU = 400           # số chữ của ba danh sách trên màn hình đầu. Đo 23/12/2026 trên 175 thẻ dựng như cửa sổ Obsidian của bác sĩ
                              # (cỡ chữ 14, cao 845 px): có `CSS` dưới đây thì 167 thẻ vừa một màn hình; không có CSS, 260 chữ chỉ 18 thẻ vừa
SAN_VIEC = 110                # cờ đỏ dài tới đâu, việc nên làm và không nên vẫn có chừng này chữ
TY_LE_NEN = 0.6               # phần của việc nên làm trong số chữ còn lại
TOI_THIEU = {"nen": 3, "khong": 2}
TIEU_DE = {"co_do": "Cờ đỏ / chuyển tuyến", "nen": "Nên làm hiện nay", "khong": "Không nên / giới hạn"}
TIEU_DE_CON_LAI = "Các ý còn lại"
TIEU_DE_CHUNG_CU = "Khuyến cáo đang áp dụng ngay"
TIEU_DE_HINH = "Hình ảnh của vấn đề này"      # sau bảng khuyến cáo ⇒ không tính vào màn hình đầu; dòng đầu thẻ có lối tắt «Xem hình ảnh»
LOP_CSS = "ebm-the-kham"      # thuộc tính `cssclasses` của thẻ
# Cột chữ 700 px mặc định bỏ trống nửa màn hình rộng, tiêu đề và khoảng cách lớn đẩy phần «Không nên» xuống dưới ⇒ chỉ RIÊNG thẻ khám dùng
# cột rộng hơn và khoảng cách gọn hơn. Màn hình hẹp (điện thoại) không đổi vì chiều rộng là mức TỐI ĐA.
CSS = ("/* Thẻ khám nhanh: cột chữ rộng hơn, tiêu đề và khoảng cách gọn để ba phần đầu nằm trong một màn hình. */\n"
       ".%s { --file-line-width: 1040px; --h1-size: 1.35em; --h2-size: 1.15em; --h3-size: 1.05em; --heading-spacing: 1rem; --p-spacing: 0.5rem; }\n"
       % LOP_CSS)
_RE_LIEN = re.compile(r"\[([^\[\]]*)\]\([^)]*\)|\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]")
_RE_NEO_TRANG = re.compile(r"\[([^\[\]]*)\]\(#([^)\s]+)\)")


def so_chu(s: str) -> int:
    """Số chữ (tách theo khoảng trắng) mà người đọc thấy — đích của liên kết không tính."""
    return len(_RE_LIEN.sub(lambda m: m[1] if m[1] is not None else m[2], str(s)).split())


def ten_the(ten_trang: str) -> str:
    return ten_trang + HAU_TO


def co_the(v, vd) -> bool:
    """Vấn đề này có thẻ khám không. `vd` = mô-đun `obsidian_van_de`."""
    return v.chuyen_khoa not in (vd.BAN_TIN, vd.CANH_BAO_THUOC) and any(any(ds or ()) for ds in (v.co_do, v.nen_lam, v.khong_nen))


def _lay_dau(ds: list, ngan_sach: float, toi_thieu: int) -> int:
    """Số ý ĐẦU danh sách hiện trên màn hình đầu: luôn ≥ `toi_thieu`, thêm ý kế khi còn vừa số chữ. Không bao giờ để lại đúng một ý ngắn
    (≤ 20 chữ) ở phần dưới — hiện luôn cho gọn."""
    dung = n = 0
    for x in ds:
        c = so_chu(x)
        if n >= toi_thieu and dung + c > ngan_sach:
            break
        dung, n = dung + c, n + 1
    return len(ds) if len(ds) - n == 1 and so_chu(ds[n]) <= 20 else n


def chia(co_do: list, nen: list, khong: list) -> tuple:
    """(số ý nên làm, số ý không nên) hiện ở màn hình đầu. Chỗ một danh sách không dùng hết thì nhường danh sách kia."""
    con = max(NGAN_SACH_CHU - sum(so_chu(x) for x in co_do), SAN_VIEC)
    tong_nen, tong_khong = sum(so_chu(x) for x in nen), sum(so_chu(x) for x in khong)
    ns_khong = max(con * (1 - TY_LE_NEN), con - tong_nen)
    ns_nen = max(con * TY_LE_NEN, con - tong_khong)
    return _lay_dau(nen, ns_nen, TOI_THIEU["nen"]), _lay_dau(khong, ns_khong, TOI_THIEU["khong"])


def _danh_sach(ds: list, bat_dau: int = 1) -> list:
    return ["%d. %s" % (i, x) for i, x in enumerate(ds, bat_dau)]


def the(v, ten_trang: str, vd, bd=None, ten_trang_dau: str = "00 Bắt đầu") -> list:
    """Thân thẻ khám của một vấn đề (không gồm khung YAML). Liên kết viết dạng `[[…]]`, lượt sinh đổi sang liên kết Markdown chuẩn."""
    tbc = vd.TBC

    def ra_trang(t: str) -> str:
        """Neo «#…» trong chữ là neo của TRANG VẤN ĐỀ ⇒ trỏ sang trang đó."""
        return _RE_NEO_TRANG.sub(lambda m: "[[%s#%s|%s]]" % (ten_trang, unquote(m[2]), m[1]), t)

    def y(ds) -> list:
        return [ra_trang(vd.gan_lien_ma(tbc.md_nhan_manh(vd._o(x), vd._o), v.muc, v.slug, bd)) for x in ds or () if vd._o(x)]

    co_do, nen, khong = y(v.co_do), y(v.nen_lam), y(v.khong_nen)
    n_nen, n_khong = chia(co_do, nen, khong)
    L = ["# %s%s" % (vd.ten_day_du(v, ten_trang), HAU_TO), ""]
    ap_dung = [t for k, t in v.pico if k == "P" and vd._o(t)]
    ngay = vd.ngay_vn(v.cap_nhat)
    L += [" · ".join(["**%s**" % vd.CUNG_CO_KIEM_CHUNG] + (["**Cập nhật:** %s" % ngay] if ngay else [])
                     + ["[[%s|Mở trang đầy đủ]]" % ten_trang] + ([vd.HA.neo_van_de(ten_trang, "Xem hình ảnh")] if v.hinh else [])), ""]
    if ap_dung:
        L += ["**Áp dụng cho:** %s" % vd._o(ap_dung[0]), ""]
    L += [ra_trang(x) for x in vd.canh_bao_dau(v, gon=True)]
    L += ["## " + TIEU_DE["co_do"], ""] + (_danh_sach(co_do) or ["Hồ sơ chưa ghi cờ đỏ; không có nghĩa là không có dấu hiệu nguy hiểm."]) + [""]
    neo_con = vd.lien_md("phần dưới", vd.neo(TIEU_DE_CON_LAI))
    for khoa, ds, n in (("nen", nen, n_nen), ("khong", khong, n_khong)):
        L += ["## " + TIEU_DE[khoa], ""] + (_danh_sach(ds[:n]) or ["Hồ sơ chưa ghi mục này."]) + [""]
        if len(ds) > n:
            L += ["*Còn %d ý, đọc tiếp ở* %s." % (len(ds) - n, neo_con), ""]
    if len(nen) > n_nen or len(khong) > n_khong:
        L += ["## " + TIEU_DE_CON_LAI, ""]
        for khoa, ds, n in (("nen", nen, n_nen), ("khong", khong, n_khong)):
            if len(ds) > n:
                L += ["### %s (tiếp)" % TIEU_DE[khoa], ""] + _danh_sach(ds[n:], n + 1) + [""]
    ap = [m for m in v.muc if m.dec == "apply"]
    L += ["## " + TIEU_DE_CHUNG_CU, ""]
    if ap:
        L += ["| Khuyến cáo | %s |" % vd.NHAN_GRADE, "|---|---|"]
        for m in ap:
            ghi = (" — **nguồn đã rút**" if m.rut == "da-rut" else " — **nguồn có quan ngại**" if m.rut == "quan-ngai" else
                   " — *nguồn đã có bản mới hơn*" if m.ban_moi else "")
            L.append("| [[%s#%s\\|%s]] %s%s | %s |" % (ten_trang, vd.tieu_de_the(m), vd.ma_hien(m), vd._o_bang(m.tieu_de) or "(không tiêu đề)", ghi,
                                                     vd.GRADE.get(m.grade, vd._o_bang(m.grade)) + vd.dau_hang(m)))
        dung = "".join(vd.dau_hang(m) for m in ap)
        if dung:
            L += ["", " ".join("%s %s." % (d, vd.CHU_DAU[d][:1].upper() + vd.CHU_DAU[d][1:]) for d in (vd.DAU_NGUOI_SOAN, vd.DAU_TOM_TAT)
                               if d in dung)]
    else:
        L.append("Trang này không có khuyến cáo nào ở mức áp dụng ngay; các khuyến cáo cần cân nhắc nằm ở [[%s#%s|trang đầy đủ]]." % (
            ten_trang, vd.MUC[4]))
    if v.hinh:
        L += ["", "## " + TIEU_DE_HINH, ""] + ["- [[%s#%s|%s]]" % (t, vd.tieu_de_the(m), vd.TBO.bo_thoat_o(vd._o_bang(m.tieu_de)).replace("**", ""))
                                              for t, m in v.hinh]
    L += ["", "---", "*Chữ lấy nguyên văn từ hồ sơ chứng cứ đã qua kiểm tra nguồn; hệ chỉ đề xuất, bác sĩ quyết định cho từng người bệnh.* "
          "[[%s|Về trang đầu]]" % ten_trang_dau]
    return L


def bi_danh(v, vd) -> list:
    """Bí danh của thẻ: mỗi tên gọi khác của bệnh kèm «thẻ khám» ⇒ gõ «AF» ra trang đầy đủ rồi tới thẻ, gõ «AF thẻ» ra thẳng thẻ."""
    ds = [vd._o(x) + HAU_TO for x in v.ten_goi if vd._o(x)]
    return [x for x in dict.fromkeys(ds) if len(x) <= vd.TRAN_BI_DANH]


def truong_yaml(v, khuon: int, vd) -> dict:
    return {"ebm_sinh_tu_dong": True, "ebm_khuon": khuon, "ebm_the_kham": PHIEN_BAN, "loai": "the-kham", "chuyen_khoa": v.chuyen_khoa,
            "chu_de": v.slug, "cap_nhat": vd._o(v.cap_nhat), "aliases": bi_danh(v, vd), "cssclasses": [LOP_CSS], "tags": ["ebm/the-kham"]}


def chu_man_hinh_dau(than: list) -> int:
    """Số chữ phần đọc trước «Các ý còn lại»/bảng khuyến cáo — phép đo «một màn hình»."""
    dung = 0
    for d in than:
        if d.startswith("## ") and d[3:] in (TIEU_DE_CON_LAI, TIEU_DE_CHUNG_CU):
            break
        dung += so_chu(d)
    return dung
