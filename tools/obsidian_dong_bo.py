#!/usr/bin/env python3
"""Trang «Đồng bộ ba nơi» của vault Obsidian + thuộc tính `dong_bo_endnote` của hồ sơ nguồn (02/12/2026).

Vì sao có (bác sĩ 02/12/2026: «Tiếp tục nâng cấp và hoàn thiện, đảm bảo tự động đồng bộ với hệ thống và với Endnote»): đối chiếu
ba nơi (`tools/doi_chieu_ba_noi.py`: nguồn chính của mục «Áp dụng» ↔ EndNote ↔ Obsidian) chỉ in ra dòng lệnh và hòm việc — mở
vault không thấy nguồn nào chưa có trong EndNote, chưa có toàn văn, chưa gắn ★, hay đã bị gắn «đã rút» mà còn «Áp dụng».

Mô-đun này CHỈ TRÌNH BÀY ảnh chụp `state/doi-chieu-ba-noi.json` (bên gọi đọc và đưa vào):
- Hàm THUẦN, tất định; không đọc EndNote, không đo lại, không ghi gì. Không nhập mô-đun nào của hệ.
- Cột Obsidian lấy theo CHÍNH lượt dựng vault đang chạy (`ten_cua`), không theo ảnh chụp: ảnh chụp đo vault TRƯỚC lượt này.
- Không đo được ≠ đồng bộ ≠ lỗi: không có ảnh chụp / EndNote không đọc được ⇒ ⚪ nói rõ, không bao giờ hiện «đồng bộ».
- Rút bài bất đối xứng: «⛔ đã rút» trên bản ghi EndNote còn sống là dương tính ⇒ 🔴 đứng đầu; KHÔNG suy «chưa bị rút».
- Không phán `decision`/`gradeLevel`; «không đạt ★» là kết quả của luật đã duyệt, không phải lỗi đồng bộ.
- Việc GHI (nạp bản ghi thiếu, gắn thẻ) vẫn qua công cụ có cổng, chạy khô trước, phiên có người — trang chỉ chỉ đường.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

from urllib.parse import quote

TEN_TRANG = "Đồng bộ ba nơi"
LENH_XEM = "python3 tools/doi_chieu_ba_noi.py"
LENH_GHI = "python3 tools/doi_chieu_ba_noi.py --ghi"
TOI_DA_HANG = 200        # dòng «Cần xử lý» tối đa (đo 02/12/2026: vài chục) — cắt thì nói rõ

# Trạng thái cần bác sĩ/phiên có người xử lý (theo mức nặng giảm dần) — trùng thứ tự `doi_chieu_ba_noi.TRANG_THAI`.
CAN_XU_LY = ("rut_bai_con_apply", "thieu_endnote", "chi_trong_thung_rac", "thieu_toan_van", "thieu_sao", "thieu_obsidian")
EN = {"co": "có", "thieu": "**chưa có**", "thung_rac": "chỉ trong thùng rác", "khong_do": "⚪"}
SAO = {"co": "★", "thieu": "**thiếu ★**", "khong_dat": "không đạt luật ★", "chua_xet": "—"}
TT_VN = {"co": "có", "chua-co": "chưa có", "khong-do-duoc": "⚪"}


TRANG_THAI_BIET = CAN_XU_LY + ("dong_bo", "khong_do_duoc")


def _o(s) -> str:
    """Ô bảng an toàn: bỏ xuống dòng và ký tự cột."""
    return str(s if s is not None else "").replace("\n", " ").replace("|", "／").strip()


def _so(x) -> int:
    """Số nguyên từ ảnh chụp; hỏng/thiếu ⇒ 0 (ảnh chụp là dữ liệu NGOÀI — không được làm sập lượt dựng vault, KN-09)."""
    try:
        return int(x or 0)
    except (TypeError, ValueError):
        return 0


def hang_hien(anh: dict | None, ten_cua) -> list[dict]:
    """Các hàng của ảnh chụp với cột Obsidian tính LẠI theo lượt dựng này. `ten_cua(khoa) -> tên hồ sơ | None`.
    Hàng hỏng (không phải dict) bị bỏ; trạng thái lạ/thiếu ⇒ «khong_do_duoc» (không đoán là đồng bộ)."""
    if not anh:
        return []
    bang = anh.get("bang") if isinstance(anh.get("bang"), dict) else {}
    hang_tho = bang.get("hang") if isinstance(bang.get("hang"), list) else []
    ra = []
    for h in hang_tho:
        if not isinstance(h, dict):
            continue
        h = dict(h)
        if h.get("trang_thai") not in TRANG_THAI_BIET:
            h["trang_thai"] = "khong_do_duoc"
        ten = ten_cua(h.get("khoa"))
        h["ten_vault"] = ten
        h["obsidian"] = "co" if ten else "thieu"
        if h.get("trang_thai") in ("dong_bo", "thieu_obsidian"):
            h["trang_thai"] = "dong_bo" if ten else "thieu_obsidian"
        ra.append(h)
    return ra


CHUA_DO = "chua_do"      # nguồn «Áp dụng» có ở vault nhưng ảnh chụp không có hàng của nó (chưa đo/ảnh chụp cũ hơn dashboard)


def dong_hub(hang: dict | None, nhan: dict) -> str:
    """Một dòng trạng thái EndNote cho hồ sơ nguồn «Áp dụng». KHÔNG in giờ đo (đổi mỗi lần đo ⇒ ~140 tệp ghi lại vô ích); giờ đo ở
    trang «Đồng bộ ba nơi». `hang` None ⇒ ⚪ chưa đo (không phải «đồng bộ»)."""
    if not hang:
        return "**EndNote:** ⚪ chưa đo cho nguồn này (ảnh chụp đối chiếu chưa có hoặc cũ hơn dashboard) — [[%s]]" % TEN_TRANG
    tt = hang.get("trang_thai")
    if tt == "khong_do_duoc":
        return "**EndNote:** ⚪ không đo được lúc đo gần nhất — KHÔNG có nghĩa là đồng bộ · [[%s]]" % TEN_TRANG
    tv = hang.get("toan_van")
    phan = ["%s%s" % (EN.get(hang.get("endnote"), "?").replace("**", ""),
                      (" (%d bản ghi)" % _so(hang.get("so_ban_ghi"))) if hang.get("endnote") == "co" and _so(hang.get("so_ban_ghi")) > 1
                      else "")]
    if tv is not None:
        phan.append("toàn văn " + ("có" if tv else "chưa có"))
    if hang.get("sao") in ("co", "thieu", "khong_dat"):
        phan.append(SAO[hang["sao"]].replace("**", ""))
    dau = {"rut_bai_con_apply": "", "dong_bo": "✅ "}.get(tt, "🟠 ")      # nhãn «rút bài» tự mang 🔴 — không in hai lần
    return "**EndNote:** %s · %s%s — [[%s]]" % (" · ".join(phan), dau, nhan.get(tt, tt), TEN_TRANG)


# ───────── Lối MỞ từ vault sang EndNote (03/12/2026, bác sĩ: «Việc kết nối Endnote và Obsidian tiếp tục nâng cấp tốt nhất») ─────────
# Đo trước khi làm: hồ sơ nguồn chỉ ghi «EndNote: có · toàn văn có» — biết là có mà không mở được; muốn đọc toàn văn phải sang
# EndNote tìm tay. Nay ảnh chụp đối chiếu mang số bản ghi + đường dẫn tệp đính kèm CÒN trên đĩa ⇒ vault dựng liên kết `file://`
# (Obsidian mở bằng ứng dụng mặc định của máy). Chỉ ĐỌC: không chép PDF vào vault (KN-01, không toàn văn NXB trong vault).
def _tuyet_doi(s: str) -> bool:
    return s.startswith("/") or (len(s) > 2 and s[0].isalpha() and s[1] == ":" and s[2] == "/")


def url_tep(goc_pdf, p) -> str | None:
    """`file://` của MỘT tệp đính kèm: đường dẫn tuyệt đối (tệp LIÊN KẾT) giữ nguyên; tương đối (tệp CHÉP vào thư viện) ghép vào
    `goc_pdf` (`<thư viện>.Data/PDF`). Tương đối có `..`/ổ đĩa/thành phần rỗng, hay thiếu gốc tuyệt đối ⇒ None (không đoán).
    Mã hoá phần trăm (khoảng trắng, ngoặc, chữ Việt) để liên kết Markdown không gãy. Thuần — không đọc đĩa."""
    s = str(p or "").replace("\\", "/")
    if not s:
        return None
    if _tuyet_doi(s):
        duong = s
    else:
        phan = s.split("/")
        g = str(goc_pdf or "").replace("\\", "/").rstrip("/")
        if not all(phan) or ":" in phan[0] or not g or not _tuyet_doi(g):
            return None
        duong = g + "/" + s
    if ".." in duong.split("/"):  # chặn cả tuyệt đối lẫn tương đối (một chỗ kiểm duy nhất)
        return None
    return "file://" + quote(duong if duong.startswith("/") else "/" + duong, safe="/:")


def _lien_ket_tep(goc_pdf, tep, tom_tat, rut_gon: bool = False) -> list[str]:
    """[«[📄 Toàn văn](…)», «[🇻🇳 Tóm tắt tiếng Việt (PDF)](…)»] — tệp không dựng được URL thì bỏ (không in liên kết gãy)."""
    ra = []
    tv = [u for u in (url_tep(goc_pdf, p) for p in (tep or [])) if u]
    for i, u in enumerate(tv):
        ra.append("[📄 %s%s](%s)" % ("toàn văn" if rut_gon else "Toàn văn", (" %d" % (i + 1)) if len(tv) > 1 else "", u))
    for u in [u for u in (url_tep(goc_pdf, p) for p in (tom_tat or [])) if u][:1]:
        ra.append("[🇻🇳 %s](%s)" % ("tóm tắt" if rut_gon else "Tóm tắt tiếng Việt (PDF)", u))
    return ra


def _so_ban_ghi(rec) -> str:
    ds = [str(int(r)) for r in (rec or []) if str(r).strip().isdigit()]
    return ", ".join("#" + r for r in ds)


def dong_mo(hang: dict | None, goc_pdf) -> str | None:
    """Dòng «Mở nhanh» của hồ sơ nguồn: toàn văn + bản tóm tắt tiếng Việt (PDF) đã gắn trong EndNote + số bản ghi. Không có hàng /
    không có trong EndNote / ảnh chụp cũ chưa có số bản ghi ⇒ None (không in dòng — dòng «EndNote:» đã nói trạng thái)."""
    if not hang or hang.get("endnote") != "co" or not _so_ban_ghi(hang.get("rec")):
        return None
    phan = _lien_ket_tep(goc_pdf, hang.get("tep"), hang.get("tom_tat_pdf"))
    if not [p for p in phan if p.startswith("[📄")]:
        # có tệp mà không dựng được liên kết (thiếu gốc thư mục PDF / đường dẫn lạ) ≠ chưa gắn toàn văn — nói đúng cái nào
        phan.append("toàn văn có trong EndNote (không dựng được liên kết)" if hang.get("tep") else "chưa gắn toàn văn trong EndNote")
    phan.append("bản ghi EndNote %s (trường Record Number)" % _so_ban_ghi(hang.get("rec")))
    if _so(hang.get("tep_mat")):
        phan.append("⚠ %d tệp đính kèm không còn trên đĩa" % _so(hang.get("tep_mat")))
    return "**Mở nhanh:** " + " · ".join(phan)


def mo_nhanh_theo_hub(anh: dict | None, khoa_hub_cua) -> dict:
    """{khoá hồ sơ vault: hàng mở} từ `bang.mo_nhanh` của ảnh chụp (lối mở EndNote cho hồ sơ NGOÀI Áp dụng, 03/12/2026) — hàng dạng
    `dong_mo` đọc được (`endnote: co`). Một hồ sơ có cả khoá PMID lẫn DOI trong ảnh chụp ⇒ lấy khoá PMID (nó đã gồm bản ghi tra qua
    DOI phụ). Ảnh chụp cũ chưa có khoá / mục hỏng ⇒ bỏ qua (hồ sơ không in dòng — không đoán). Thuần."""
    bang = (anh or {}).get("bang")
    mn = bang.get("mo_nhanh") if isinstance(bang, dict) else None
    if not isinstance(mn, dict):
        return {}
    ra: dict = {}
    for khoa in sorted(mn, key=lambda x: (not str(x).startswith("pmid:"), str(x))):
        k = khoa_hub_cua(khoa)
        if k is not None and k not in ra and isinstance(mn[khoa], dict):
            ra[k] = {**mn[khoa], "endnote": "co"}
    return ra


def o_endnote_tltk(ct: dict | None, goc_pdf) -> str:
    """Ô «EndNote» của MỘT tài liệu tham khảo trong ghi chú đề tài (`chi_tiet` của ảnh chụp). Không có dòng ⇒ ⚪ (chưa đo — không
    phải «chưa có»)."""
    if not isinstance(ct, dict):
        return "⚪"
    tt = ct.get("trang_thai")
    if tt == "thieu":
        return "**chưa có**"
    if tt == "thung_rac":
        return "chỉ trong thùng rác"
    if tt != "co":
        return "⚪"
    phan = [_so_ban_ghi(ct.get("rec")) or "có"] + _lien_ket_tep(goc_pdf, ct.get("tep"), ct.get("tom_tat_pdf"), rut_gon=True)
    if not [p for p in phan if p.startswith("[📄")]:
        phan.append("có toàn văn (không dựng được liên kết)" if ct.get("tep") else "**chưa có toàn văn**")
    return " · ".join(phan)


def endnote_de_tai(anh: dict | None, ma: str):
    """(ô(r) → chuỗi, dòng tóm tắt) cho ghi chú đề tài `ma` từ ảnh chụp; EndNote/danh mục không đo được hay ảnh chụp chưa có
    `chi_tiet` (bản cũ) ⇒ None — ghi chú giữ bảng như trước, không cột ⚪ hàng loạt."""
    if not anh or not (anh.get("endnote") or {}).get("do_duoc"):
        return None
    d = next((x for x in ((anh.get("bang") or {}).get("de_tai") or []) if isinstance(x, dict) and x.get("ma") == ma), None)
    if not d or d.get("co_trong_endnote") is None or not isinstance(d.get("chi_tiet"), list):
        return None
    goc = (anh.get("endnote") or {}).get("thu_muc_pdf")
    theo_id = {str(c.get("id")): c for c in d["chi_tiet"] if isinstance(c, dict)}

    def o(r: dict) -> str:
        k = str(r.get("pmid") or "").strip() or str(r.get("doi") or "").strip()
        return o_endnote_tltk(theo_id.get(k), goc)

    co, tv = _so(d.get("co_trong_endnote")), _so(d.get("co_toan_van"))
    # KHÔNG in giờ đo (đổi mỗi lần đo ⇒ ghi chú ghi lại vô ích); giờ đo ở trang «Đồng bộ ba nơi»
    dong = ("**EndNote:** %d/%d tài liệu có bản ghi · có toàn văn %d · chưa có toàn văn %d · chưa có bản ghi %d%s — bấm 📄 để mở "
            "toàn văn ngay từ đây; giờ đo ở [[%s]]." % (
                co, _so(d.get("so_tltk")), tv, co - tv, len(d.get("thieu") or []),
                (" · chỉ trong thùng rác %d" % _so(d.get("chi_thung_rac"))) if _so(d.get("chi_thung_rac")) else "", TEN_TRANG))
    return o, dong


def bo_sung_de_tai(anh: dict | None, ma: str) -> dict | None:
    """Phần BỔ SUNG cho ghi chú đề tài `ma` từ ảnh chụp đối chiếu ba nơi (05/12/2026) — dữ liệu thô, bên trình bày
    (`obsidian_nghien_cuu`) tự dựng chữ: `mo_ta` {định danh TLTK: {so, tac_gia, nam, tieu_de[, tap_chi]}} (đọc từ bản ghi EndNote —
    N5; `tap_chi` chỉ có khi ảnh chụp có, 05/12/2026),
    `nhom` (nhóm EndNote của đề tài ↔ danh mục TLTK hiện hành — N1), `rw` (rút bài TLTK chỉ-DOI theo nền Retraction Watch — N4).
    Ảnh chụp cũ chưa có khoá nào ⇒ khoá đó vắng (không ⚪ hàng loạt); không có đề tài/ảnh chụp ⇒ None."""
    if not anh:
        return None
    d = next((x for x in ((anh.get("bang") or {}).get("de_tai") or []) if isinstance(x, dict) and x.get("ma") == ma), None)
    if not d:
        return None
    ra: dict = {}
    if (anh.get("endnote") or {}).get("do_duoc") and isinstance(d.get("chi_tiet"), list):
        mo = {str(c.get("id")): {**{k: str(c.get(k) or "") for k in ("so", "tac_gia", "nam", "tieu_de")},
                                 **({"tap_chi": str(c["tap_chi"])} if c.get("tap_chi") else {})}
              for c in d["chi_tiet"] if isinstance(c, dict) and (c.get("tieu_de") or c.get("so"))}
        if mo:
            ra["mo_ta"] = mo
    if isinstance(d.get("nhom"), dict):
        ra["nhom"] = d["nhom"]
    if isinstance(d.get("rw_chi_doi"), dict):
        ra["rw"] = d["rw_chi_doi"]
    return ra or None


def thuoc_tinh(anh: dict | None, ten_cua) -> dict:
    """Thuộc tính YAML của trang (bên gọi bọc khung YAML)."""
    if not anh:
        return {"do_duoc": False}
    hang = hang_hien(anh, ten_cua)
    en = anh.get("endnote") or {}
    return {"do_duoc": True, "do_luc": str(anh.get("do_luc") or ""), "endnote_do_duoc": bool(en.get("do_duoc")),
            "tong_ap_dung": len(hang), "dong_bo": sum(1 for h in hang if h["trang_thai"] == "dong_bo"),
            "can_xu_ly": sum(1 for h in hang if h["trang_thai"] in CAN_XU_LY)}


def _cach_lam_moi() -> list[str]:
    return ["## Tự làm mới thế nào", "",
            "- **Sau mỗi lần hệ GHI EndNote** (nạp bản ghi, gắn thẻ, gắn tệp — lúc khoá ghi được nhả): đối chiếu chạy NỀN, nội dung đổi thì "
            "trang này và thuộc tính `dong_bo_endnote` của hồ sơ nguồn tự làm mới.",
            "- **Đầu mỗi phiên Claude**, và **khi bản sao này làm mới** vì dashboard/sổ rút bài đổi mà ảnh chụp đã cũ (quá 6 giờ hoặc dữ liệu "
            "nguồn đổi).",
            "- **Sửa TAY trong EndNote** (không qua hệ) được bắt ở lần kích hoạt kế tiếp — chậm nhất đầu phiên sau; hòm việc canh ảnh chụp cũ.",
            "- Lệnh tay: `%s` (xem, không ghi) · `%s` (ghi ảnh chụp, tự làm mới trang này)." % (LENH_XEM, LENH_GHI),
            "- Bảng sống: «Bảng canh nguồn» → khung nhìn «Áp dụng — chưa đồng bộ EndNote».", ""]


def trang(anh: dict | None, ten_cua, tom_tat_cua, slug_cua, nhan: dict, loi: str = "") -> list[str]:
    """Thân trang (không gồm khung YAML và chân trang). `tom_tat_cua(khoa) -> "co"|"chua-co"|"khong-do-duoc"`;
    `slug_cua(tên tệp dashboard) -> slug ghi chú chủ đề | None`; `nhan`: nhãn trạng thái (`doi_chieu_ba_noi.NHAN`);
    `loi`: ảnh chụp có mà trình bày hỏng (bên gọi đã bắt lỗi, gọi lại với `anh=None`) — nói rõ thay vì im lặng."""
    L = ["# %s" % TEN_TRANG,
         "*Nguồn chính của mục «Áp dụng ngay» trong bản HIỆN HÀNH của các dashboard: có thật trong EndNote, có toàn văn, gắn ★, không bị "
         "gắn «đã rút», có hồ sơ ở đây, có bản tóm tắt tiếng Việt chưa. Sinh tự động một chiều từ ảnh chụp đối chiếu "
         "(`state/doi-chieu-ba-noi.json`); việc GHI (nạp bản ghi thiếu, gắn thẻ) do bác sĩ chạy qua công cụ có cổng, chạy khô trước. "
         "Cần bác sĩ kiểm chứng.*", ""]
    if not anh:
        L.extend(["> [!warning] ⚪ CHƯA ĐO ĐƯỢC",
                  ("> Ảnh chụp đối chiếu ba nơi HỎNG (%s) — KHÔNG có nghĩa là đã đồng bộ. Đo lại: `%s`." % (_o(loi)[:160], LENH_GHI)) if loi else
                  ("> Máy này chưa có ảnh chụp đối chiếu ba nơi — KHÔNG có nghĩa là đã đồng bộ. Ảnh chụp tự sinh ở lần hệ ghi EndNote kế tiếp "
                   "hoặc đầu phiên sau; chạy tay: `%s`." % LENH_GHI), ""])
        L.extend(_cach_lam_moi())
        return L
    hang = hang_hien(anh, ten_cua)
    he, en = anh.get("he_chung_cu") or {}, anh.get("endnote") or {}
    L.extend(["> [!info] Kết quả đo lúc %s" % str(anh.get("do_luc") or "?").replace("T", " "),
              "> Tự làm mới sau mỗi lần hệ ghi EndNote, đầu mỗi phiên, và khi dashboard đổi; ảnh chụp quá 6 giờ coi là cũ.", ""])
    if not he.get("do_duoc"):
        L.extend(["> [!warning] ⚪ Hệ chứng cứ: KHÔNG ĐO ĐƯỢC", "> %s — «0 nguồn» ở đây KHÔNG phải «đồng bộ hết»." % _o(he.get("ly_do")), ""])
    if not en.get("do_duoc"):
        L.extend(["> [!warning] ⚪ EndNote: KHÔNG ĐO ĐƯỢC",
                  "> %s — mọi nguồn ghi «không đo được», không đếm là thiếu." % _o(en.get("ly_do") or "không đọc được thư viện"), ""])
    co_en = sum(1 for h in hang if h.get("endnote") == "co")
    tt_vn = [tom_tat_cua(h.get("khoa")) for h in hang]
    dem: dict[str, int] = {}
    for h in hang:
        dem[h["trang_thai"]] = dem.get(h["trang_thai"], 0) + 1
    L.extend(["## Tổng quan", "", "| Nơi | Kết quả |", "|---|---|",
              "| Hệ chứng cứ | %d nguồn «Áp dụng» (bản hiện hành) |" % len(hang),
              ("| EndNote (%s bản ghi) | %d/%d có · toàn văn %d · ★ %d · không đạt ★ theo luật đã duyệt %d (không phải lỗi) |" % (
                  en.get("so_ban_ghi") or "?", co_en, len(hang), sum(1 for h in hang if h.get("toan_van")),
                  sum(1 for h in hang if h.get("sao") == "co"), sum(1 for h in hang if h.get("sao") == "khong_dat")))
              if en.get("do_duoc") else "| EndNote | ⚪ không đo được |",
              "| Obsidian (lượt này) | %d/%d có hồ sơ nguồn |" % (sum(1 for h in hang if h["ten_vault"]), len(hang)),
              ("| Tóm tắt tiếng Việt | %d có · %d chưa có |" % (tt_vn.count("co"), tt_vn.count("chua-co")))
              if "khong-do-duoc" not in tt_vn else "| Tóm tắt tiếng Việt | ⚪ không đo được kho (không phải «chưa có») |",
              "| Trạng thái | %s |" % (" · ".join("%s %d" % (nhan.get(t, t), n) for t, n in sorted(
                  dem.items(), key=lambda x: (CAN_XU_LY.index(x[0]) if x[0] in CAN_XU_LY else len(CAN_XU_LY), x[0]))) or "—"), ""])
    can = sorted((h for h in hang if h["trang_thai"] in CAN_XU_LY),
                 key=lambda h: (CAN_XU_LY.index(h["trang_thai"]), str(h.get("id"))))
    L.extend(["## Cần xử lý (%d)" % len(can), ""])
    if not can:
        L.append("Không có — mọi nguồn «Áp dụng» đã có trong EndNote, có toàn văn, đạt luật ★ thì đã gắn ★, có hồ sơ ở đây."
                 if en.get("do_duoc") and he.get("do_duoc") else "⚪ Không xét được (xem cảnh báo trên) — KHÔNG có nghĩa là đồng bộ.")
        L.append("")
    else:
        L.extend(["*🔴 đứng đầu: bản ghi EndNote còn sống gắn «⛔ Đã rút bài» mà dashboard còn «Áp dụng» — đọc lại nguồn. Nạp bản ghi thiếu: "
                  "`python3 tools/nap_endnote_chu_de.py <dashboard>` (chạy khô trước); gắn ★: `python3 tools/gan_tag_endnote.py` (chạy khô "
                  "trước).*", "",
                  "| Nguồn | Trạng thái | EndNote | Toàn văn | ★ | Tóm tắt tiếng Việt | Chủ đề |", "|---|---|---|---|---|---|---|"])
        for h in can[:TOI_DA_HANG]:
            cds = []
            for d in (h.get("chu_de") or [])[:2]:
                s = slug_cua(d)
                cds.append("[[%s]]" % s if s else _o(d))
            tv = h.get("toan_van")
            L.append("| %s | %s | %s | %s | %s | %s | %s |" % (
                ("[[%s]]" % h["ten_vault"]) if h["ten_vault"] else _o(h.get("id")),
                _o(nhan.get(h["trang_thai"], h["trang_thai"])),           # nhãn «rút bài» tự mang 🔴
                EN.get(h.get("endnote"), "?") + ((" (%d)" % _so(h.get("so_ban_ghi"))) if h.get("endnote") == "co" and _so(h.get("so_ban_ghi")) > 1
                                                 else ""),
                "—" if tv is None else ("có" if tv else "**chưa**"), SAO.get(h.get("sao"), "?"),
                TT_VN.get(tom_tat_cua(h.get("khoa")), "?"), ", ".join(cds) or "—"))
        if len(can) > TOI_DA_HANG:
            L.extend(["", "… và %d nguồn khác — đủ danh sách: `%s`." % (len(can) - TOI_DA_HANG, LENH_XEM)])
        L.append("")
    de_tai = (anh.get("bang") or {}).get("de_tai") or []
    if de_tai:
        L.extend(["## Đề tài nghiên cứu ↔ EndNote", "",
                  "| Đề tài | Tài liệu tham khảo | Có trong EndNote | Chỉ trong thùng rác | Thiếu | Gắn «đã rút» |", "|---|---|---|---|---|---|"])
        ghi_chu: list[str] = []
        for d in de_tai:
            kdd = _so(d.get("khong_dinh_danh"))
            so = "%d%s" % (_so(d.get("so_tltk")), (" (+%d không định danh)" % kdd) if kdd else "")
            if d.get("danh_muc_do_duoc") is False:            # không đọc được danh mục ⇒ ⚪, KHÔNG BAO GIỜ «0 · thiếu 0»
                L.append("| %s | ⚪ không đọc được danh mục | ⚪ | ⚪ | ⚪ | ⚪ |" % _o(d.get("ma")))
            elif d.get("co_trong_endnote") is None:
                L.append("| %s | %s | ⚪ | ⚪ | ⚪ | ⚪ |" % (_o(d.get("ma")), so))
            else:
                L.append("| %s | %s | %d | %d | %d | %s |" % (_o(d.get("ma")), so, d["co_trong_endnote"],
                                                         int(d.get("chi_thung_rac") or 0), len(d.get("thieu") or []),
                                                         ("🔴 %d" % len(d["rut_bai"])) if d.get("rut_bai") else "—"))
            nguon = str(d.get("nguon_danh_muc") or "")
            if d.get("danh_muc_do_duoc") is False:
                ghi_chu.append("%s: %s" % (d.get("ma"), d.get("ly_do_danh_muc") or "không rõ lý do"))
            elif nguon:
                ghi_chu.append("%s: danh mục từ `%s`%s%s" % (
                    d.get("ma"), nguon, ("; ⚠ " + str(d["ly_do_danh_muc"])) if d.get("ly_do_danh_muc") else "",
                    ("; thiếu ⇒ `%s` (chạy khô trước)" % d["lenh_nap"]) if d.get("thieu") and d.get("lenh_nap") else ""))
        if ghi_chu:
            L.append("")
            L.extend("- %s" % _o(g) for g in ghi_chu)
            if any(_so(d.get("khong_dinh_danh")) for d in de_tai):
                L.append("- *Tài liệu không định danh (sách, văn bản quy phạm) không đối chiếu được theo PMID/DOI — tìm trong nhóm "
                         "EndNote của đề tài.*")
        L.append("")
    L.extend(_cach_lam_moi())
    return L
