#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ĐỐI CHIẾU BA NƠI — hệ chứng cứ / nghiên cứu  ↔  EndNote  ↔  Obsidian (02/12/2026).

Bác sĩ giao 02/12/2026: «Kết nối sao thể hiện đồng bộ các trích dẫn áp dụng trong thực hành lâm sàng trong Endnote giúp tôi một cách
tốt nhất; Xây dựng cơ chế đồng bộ tự động giữa hệ thống nghiên cứu y khoa và cập nhật chứng cứ với Endnote và Obsidian.»

ĐO TRƯỚC KHI LÀM (02/12/2026): đường GHI đã đủ — bước ⑧ nạp EndNote, bước ⑩ làm mới Obsidian, `gan_tag_endnote.py` gắn thẻ
«★ Áp dụng – tin cậy cao» (289 bản ghi, thiếu 0). Cái THIẾU là chỗ SO: không giác quan nào hỏi «nguồn chính của mục ÁP DỤNG trong
dashboard hiện hành có THẬT trong EndNote không, có toàn văn không, có bị gắn ‘đã rút’ không» — nên một nguồn không nạp được (không
lấy được metadata → «KHÔNG nhập bản ghi đó») chỉ rơi im lặng. Công cụ này là chỗ so ấy.

Ba nơi, mỗi nơi một câu hỏi, chỉ ĐỌC:
  • Hệ chứng cứ: nguồn chính (PMID/DOI) của mục `decision = apply` trong BẢN HIỆN HÀNH của dashboard — «bản hiện hành» là
    ngữ cảnh `ban_cu = False`. KHÔNG dùng `tang_uu_tien` (nó lùi về bản cũ khi chỉ còn bản cũ ⇒ đếm cả mục Áp dụng của bản đã bị thay
    thế; đo 02/12: 2/6 nguồn «thiếu» là loại ấy). Luật ★ lấy nguyên từ `gan_tag_endnote.dat_ap_dung_tin_cay`.
  • EndNote: có bản ghi (kể cả trong thùng rác) · có tệp đính kèm · thẻ ★ · thẻ «⛔ Đã rút bài». Chỉ đọc `sdb.eni` (không AppleScript).
  • Obsidian: có hồ sơ nguồn `04 Bằng chứng/<PMID n>` theo manifest của bản sao. Vault chưa bật ⇒ «chưa bật» (không phải lỗi).
  • Đề tài nghiên cứu G0–G10: tài liệu tham khảo của từng đề tài thật có trong EndNote không.

Ranh giới (KN-01…KN-12, §6.6 tầng 2):
  1. CHỈ ĐỌC EndNote/Obsidian/dashboard; KHÔNG ghi thư viện, vault, sổ cái; chỉ ghi MỘT ảnh chụp cục bộ `state/doi-chieu-ba-noi.json`
     (nằm ngoài git) — và chỉ khi nội dung đổi hoặc ảnh chụp ≥ 6 giờ (chạy lại không đổi gì).
  2. KHÔNG phán `decision`/`gradeLevel`; «không đạt ★» là KẾT QUẢ CỦA LUẬT ĐÃ DUYỆT, không phải lỗi đồng bộ.
  3. Rút bài bất đối xứng: dấu «đã rút» ở bất kỳ bản ghi còn sống nào là dương tính ⇒ nêu ngay (🔴); KHÔNG BAO GIỜ suy «chưa bị rút».
  4. Không đo được ≠ ổn ≠ lỗi: EndNote không đọc được ⇒ mọi dòng ở trạng thái «khong_do_duoc», không đếm là thiếu.
  5. Việc GHI (nạp bản ghi thiếu, gắn thẻ) vẫn qua công cụ có cổng (`nap_endnote_chu_de.py`, `gan_tag_endnote.py`), chạy khô trước,
     chỉ trong phiên có người; công cụ này chỉ XẾP việc 🛎 cho hòm việc.

Lệnh:  `python3 tools/doi_chieu_ba_noi.py`            in bảng đối chiếu (không ghi gì)
       `... --ghi`                                    ghi ảnh chụp (hòm việc + trang Obsidian đọc từ đây)
       `... --kiem`                                   mã 1 khi ảnh chụp thiếu/cũ/lệch dữ liệu (cho `tu_sua_chua`); mã 0 khi chưa bật
       `... --phong-nen`                              phóng `--ghi` ở nền (khoá ngoài OneDrive, nhường CPU)
       `... --json`                                   in ảnh chụp dạng JSON
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TEP_ANH_CHUP = REPO / "state" / "doi-chieu-ba-noi.json"
LENH_XEM_DOI_CHIEU = "python3 tools/doi_chieu_ba_noi.py"
# Nguồn chỉ khớp qua DOI ⇒ công cụ xét từng bản ghi (03/12/2026): chỉ điền PMID vào Accession Number TRỐNG; mã khác (WoS) giữ nguyên
LENH_DIEN_PMID = "python3 tools/dien_pmid_endnote.py"
THU_MUC_KHOA = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
TEP_KHOA = THU_MUC_KHOA / "doi-chieu-ba-noi.khoa"

PHIEN_BAN = 1
HAN_ANH_CHUP_GIO = 6          # quá hạn này ⇒ `--kiem` báo cũ và lượt ghi làm mới dù nội dung không đổi
HAN_KHOA_GIAY = 600           # khoá nền quá hạn này coi như lượt chết

# Thứ tự = mức nghiêm trọng giảm dần; một nguồn chỉ mang MỘT trạng thái (cái nặng nhất).
TRANG_THAI = ("khong_do_duoc", "rut_bai_con_apply", "thieu_endnote", "chi_trong_thung_rac", "thieu_toan_van",
              "thieu_sao", "thieu_obsidian", "dong_bo")


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


def sha16(x) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


# ───────────────────────────── LÕI THUẦN (không đọc đĩa/mạng) ─────────────────────────────
def nhan_dinh_danh(khoa: str) -> str:
    """`pmid:123` → «PMID 123»; `doi:10.x/y` → «DOI 10.x/y» (đúng tên hồ sơ nguồn của vault)."""
    loai, _, gia_tri = str(khoa).partition(":")
    return "%s %s" % (loai.upper(), gia_tri)


def dinh_danh_tra(khoa: str) -> str:
    """Chuỗi đưa cho `endnote_suc_khoe.tra_dinh_danh`: PMID trần hoặc DOI trần."""
    return str(khoa).partition(":")[2]


def _ban_ghi_song(ban_ghi: list[dict]) -> list[dict]:
    return [b for b in ban_ghi if not b.get("thung_rac")]


TOI_DA_TEP = 6          # đường dẫn tệp đính kèm tối đa giữ cho MỘT nguồn (đo 03/12/2026: tối đa 2 tệp/bản ghi)
TOI_DA_REC = 5


def _o_pmid_trong(b: dict) -> bool:
    """Accession Number của bản ghi còn TRỐNG (chỗ `dien_pmid_endnote` được điền)? Cảm biến cũ không có khoá `acc` ⇒ coi như
    trống (không biết là mã WoS thì vẫn nêu việc như trước — không im)."""
    return not str(b.get("acc") or "").strip()


def mo_endnote(song: list[dict]) -> dict:
    """Lối MỞ từ vault (03/12/2026): số bản ghi EndNote còn sống + đường dẫn TƯƠNG ĐỐI của tệp đính kèm CÒN trên đĩa (theo thứ tự
    bản ghi rồi `file_pos`), số tệp đính kèm mất. Thuần — `tep`/`tep_mat` do `doc_endnote` đã kiểm trên đĩa."""
    rec: list[int] = []
    tep: list[str] = []
    tom: list[str] = []
    mat = 0
    for b in sorted(song, key=lambda x: int(x.get("rec") or 0)):
        r = int(b.get("rec") or 0)
        if r and r not in rec:
            rec.append(r)
        for ds, nguon in ((tep, b.get("tep")), (tom, b.get("tom_tat_pdf"))):
            for p in nguon or []:
                if str(p) not in ds:
                    ds.append(str(p))
        mat += int(b.get("tep_mat") or 0)
    return {"rec": rec[:TOI_DA_REC], "tep": tep[:TOI_DA_TEP], "tom_tat_pdf": tom[:TOI_DA_TEP], "tep_mat": mat}


def mo_nhanh_ngoai_ap_dung(nguon: dict[str, str], ap_dung: dict, endnote: dict) -> dict[str, dict]:
    """Lối MỞ cho MỌI hồ sơ nguồn NGOÀI mục Áp dụng (03/12/2026, bác sĩ «Làm 1,2 và 3»): {khoá: {rec, tep?, tom_tat_pdf?, tep_mat?}}
    chỉ cho nguồn có bản ghi EndNote CÒN SỐNG (khoá rỗng bị bỏ cho ảnh chụp gọn). `nguon` = {khoá: DOI phụ} (`nguon_moi_ho_so`).
    Khớp PMID rồi DOI phụ, một bản ghi đếm một lần — cùng luật `phan_loai_nguon`. Không có bản ghi ⇒ không có khoá (nguồn ngoài Áp dụng
    không bắt buộc có trong EndNote — không phải «thiếu»). EndNote không đo được ⇒ {} (vault không in gì, không đoán). Thuần."""
    if not endnote.get("do_duoc"):
        return {}
    theo_id = endnote.get("ban_ghi") or {}
    ra: dict[str, dict] = {}
    for khoa, doi_phu in sorted(nguon.items()):
        if khoa in ap_dung:
            continue                      # nguồn Áp dụng đã mang lối mở trong hàng đối chiếu của nó
        bg = list(theo_id.get(dinh_danh_tra(khoa)) or [])
        da_co = {b.get("rec") for b in bg}
        doi_phu = str(doi_phu or "").strip()
        if doi_phu:
            bg += [b for b in theo_id.get(doi_phu) or [] if b.get("rec") not in da_co]
        mo = mo_endnote(_ban_ghi_song(bg))
        if mo["rec"]:
            ra[khoa] = {k: v for k, v in mo.items() if v}
    return ra


def phan_loai_nguon(muc: dict, endnote: dict, vault: dict, *, tag_ap_dung: str, tag_rut_bai: str) -> dict:
    """Một nguồn chính của mục Áp dụng → hàng đối chiếu. `muc` = {khoa, chu_de, tieu_de, dat_sao, ten_vault}.
    `endnote` = {do_duoc, ban_ghi: {id: [{rec, thung_rac, so_tep}]}, tag: {rec: [tên]}}; `vault` = {bat, do_duoc, nguon: set|None}.
    `muc["doi_phu"]` (nguồn khoá PMID có DOI) là định danh PHỤ: nguồn có mặt khi BẤT KỲ định danh nào khớp — cùng luật với TLTK
    đề tài và `nap_endnote_de_tai.ma_ban_ghi` (PMID rồi DOI). Đo 03/12/2026: cả 4 nguồn «thiếu EndNote» (29368949, 35687369,
    38033089, 39255973) đều nằm trong EndNote (bản ghi 5809/6336/5217/5204 chỉ mang DOI, Accession Number trống) — báo đỏ giả."""
    theo_id = endnote.get("ban_ghi") or {}
    ban_ghi_chinh = list(theo_id.get(dinh_danh_tra(muc["khoa"])) or [])
    doi_phu = str(muc.get("doi_phu") or "").strip()
    da_co = {b.get("rec") for b in ban_ghi_chinh}
    # cùng một bản ghi thấy qua cả PMID lẫn DOI chỉ đếm MỘT lần (`so_ban_ghi` là số bản ghi thật, >1 nghĩa là bản trùng)
    ban_ghi = ban_ghi_chinh + ([b for b in theo_id.get(doi_phu) or [] if b.get("rec") not in da_co] if doi_phu else [])
    song = _ban_ghi_song(ban_ghi)
    if not endnote.get("do_duoc"):
        en = "khong_do"
    elif not ban_ghi:
        en = "thieu"
    elif not song:
        en = "thung_rac"
    else:
        en = "co"
    the: set[str] = set()
    for b in song:
        the |= set((endnote.get("tag") or {}).get(str(b["rec"]), ()) or ())
    toan_van = any(int(b.get("so_tep") or 0) > 0 for b in song) if en == "co" else None
    if en != "co":
        sao = "chua_xet"
    elif tag_ap_dung in the:
        sao = "co"
    elif muc.get("dat_sao"):
        sao = "thieu"
    else:
        sao = "khong_dat"
    rut = en == "co" and tag_rut_bai in the
    if not vault.get("bat"):
        ob = "chua_bat"
    elif not vault.get("do_duoc") or vault.get("nguon") is None:
        ob = "khong_do"
    else:
        ob = "co" if muc.get("ten_vault") in vault["nguon"] else "thieu"
    if en == "khong_do":
        tt = "khong_do_duoc"
    elif rut:
        tt = "rut_bai_con_apply"
    elif en == "thieu":
        tt = "thieu_endnote"
    elif en == "thung_rac":
        tt = "chi_trong_thung_rac"
    elif toan_van is False:
        tt = "thieu_toan_van"
    elif sao == "thieu":
        tt = "thieu_sao"
    elif ob == "thieu":
        tt = "thieu_obsidian"
    else:
        tt = "dong_bo"
    chi_doi = en == "co" and not _ban_ghi_song(ban_ghi_chinh)
    return {"id": nhan_dinh_danh(muc["khoa"]), "khoa": muc["khoa"], "chu_de": list(muc.get("chu_de") or [])[:3],
            "tieu_de": str(muc.get("tieu_de") or "")[:140], "dat_sao": bool(muc.get("dat_sao")), "endnote": en,
            "so_ban_ghi": len(song), "toan_van": toan_van, "sao": sao, "rut_bai": rut, "obsidian": ob, "trang_thai": tt,
            # có trong EndNote nhưng chỉ qua DOI (Accession Number không mang PMID: trống, hay mã nguồn nhập như WoS) — nói ra
            "khop_dinh_danh_phu": chi_doi,
            # …và CHỈ khi ô Accession Number còn TRỐNG mới là việc (điền PMID); mã WoS giữ nguyên — không nhắc mãi (03/12/2026)
            "can_dien_pmid": chi_doi and any(_o_pmid_trong(b) for b in song),
            **mo_endnote(song)}


def la_chi_doi(i: str) -> bool:
    """Định danh TLTK là DOI (TLTK không có PMID) — định danh chính luôn là PMID khi có (`doc_de_tai`)."""
    return bool(i) and not str(i).strip().isdigit()


def phan_loai_rw(ids: list[str], rw: dict | None) -> dict:
    """Rút bài cho TLTK CHỈ có DOI theo nền Retraction Watch NGOẠI TUYẾN (05/12/2026). Biên nhận A12 của đề tài chỉ phủ PMID ⇒ trang
    đề tài ghi «chưa kiểm ở đây» cho BTM 11/62, C1a 13/56 TLTK dù nền RW có chỉ mục DOI. Luật BẤT ĐỐI XỨNG (doctrine §6.4):
    «rut»/«eoc» là tín hiệu dương — nhận ngay; KHÔNG thấy phán quyết = «chua_thay» (chưa thấy trong danh mục ngày tải), KHÔNG BAO GIỜ
    «chưa bị rút» (bài mới chưa vào danh mục; bài được phục hồi chỉ mục trả «không biết»). Chỉ lưu NGÀY TẢI nền (không lưu tuổi —
    tuổi đổi mỗi lần đo sẽ làm vault ghi lại vô ích); bên trình bày tự tính quá hạn. Nền không nạp được ⇒ do_duoc False + lý do."""
    if not isinstance(rw, dict):
        return {"do_duoc": False, "ly_do": "chưa tra nền Retraction Watch", "ngay_nen": "", "ket_qua": {}}
    if not rw.get("do_duoc"):
        return {"do_duoc": False, "ly_do": str(rw.get("ly_do") or "không nạp được nền Retraction Watch"), "ngay_nen": "",
                "ket_qua": {}}
    theo = rw.get("ket") or {}
    kq = {}
    for i in ids:
        if not la_chi_doi(i):
            continue
        v = theo.get(i)
        st = str((v or {}).get("status") or "")
        kq[i] = {"ket": "rut" if st == "retracted" else ("eoc" if st == "expression_of_concern" else "chua_thay"),
                 **({"ngay_rut": str(v.get("retraction_date") or "")[:10]} if st == "retracted" and v.get("retraction_date") else {})}
    return {"do_duoc": True, "ly_do": "", "ngay_nen": str(rw.get("ngay_nen") or "")[:10], "ket_qua": kq}


def phan_loai_de_tai(de_tai: dict, endnote: dict, *, tag_rut_bai: str, rw: dict | None = None) -> dict:
    """Một đề tài: bao nhiêu tài liệu tham khảo có trong EndNote. Không đo được EndNote HAY không đọc được danh mục TLTK
    (`do_duoc` False) ⇒ các số là None (không đếm là thiếu, không bao giờ «0 · thiếu 0»)."""
    ids = list(de_tai.get("tltk") or [])
    bi_danh = de_tai.get("bi_danh") or {}
    so_theo_id = de_tai.get("so_theo_id") or {}
    ra = {"ma": de_tai["ma"], "so_tltk": len(ids), "khong_dinh_danh": int(de_tai.get("khong_dinh_danh") or 0),
          "nguon_danh_muc": str(de_tai.get("nguon") or ""), "danh_muc_do_duoc": de_tai.get("do_duoc", True) is not False,
          "ly_do_danh_muc": str(de_tai.get("ly_do") or ""), "lenh_nap": str(de_tai.get("lenh_nap") or LENH_XEM_DOI_CHIEU),
          "co_trong_endnote": None, "chi_thung_rac": None, "co_toan_van": None, "thieu": [], "rut_bai": [],
          "khop_dinh_danh_phu": [], "can_dien_pmid": [], "chi_tiet": []}
    if ra["danh_muc_do_duoc"]:
        ra["rw_chi_doi"] = phan_loai_rw(ids, rw)          # không phụ thuộc EndNote — nền RW là tệp trên đĩa của repo y khoa
    if not ra["danh_muc_do_duoc"] or not endnote.get("do_duoc"):
        ra["nhom"] = phan_loai_nhom(de_tai, endnote, set(), {})
        return ra
    co = rac = tv = 0
    rec_tltk: set[int] = set()                 # MỌI bản ghi khớp một TLTK hiện hành (sống lẫn thùng rác) — không bao giờ «thừa»
    song_theo_id: dict[str, set[int]] = {}     # TLTK → bản ghi sống (để biết TLTK nào nằm NGOÀI nhóm đề tài)
    for i in ids:
        # Một TLTK mang cả PMID lẫn DOI có mặt khi BẤT KỲ định danh nào khớp bản ghi (cùng luật `nap_endnote_de_tai.ma_ban_ghi`:
        # PMID rồi DOI). Đo 03/12/2026: TLTK 36 của C1a nằm trong EndNote (bản ghi chỉ mang DOI, Accession Number trống) mà bị báo
        # «thiếu» vì chỉ tra PMID — báo đỏ giả, lệch với công cụ nạp («đã có 56»).
        theo_id = endnote.get("ban_ghi") or {}
        bg_chinh = list(theo_id.get(i) or [])
        bg = bg_chinh + [b for a in bi_danh.get(i) or [] for b in theo_id.get(a) or []]   # đếm theo TLTK: trùng bản ghi vô hại
        song = _ban_ghi_song(bg)
        rec_tltk |= {int(b["rec"]) for b in bg if str(b.get("rec", "")).isdigit()}
        so = {"so": str(so_theo_id[i])} if so_theo_id.get(i) else {}
        if song:
            co += 1
            song_theo_id[i] = {int(b["rec"]) for b in song if str(b.get("rec", "")).isdigit()}
            mo = mo_endnote(song)
            tv += 1 if mo["tep"] else 0
            # mỗi TLTK một dòng «mở» cho ghi chú đề tài trong vault: bản ghi EndNote + tệp toàn văn (03/12/2026); 05/12/2026 thêm
            # [n] · tác giả đầu · năm · tiêu đề ĐỌC từ bản ghi EndNote (bảng TLTK không còn chỉ DOI/PMID trần)
            ra["chi_tiet"].append({"id": i, "trang_thai": "co", **so, **mo_ta_ban_ghi(song[0]), **mo})
            if not _ban_ghi_song(bg_chinh):
                ra["khop_dinh_danh_phu"].append(i)   # có trong EndNote nhưng bản ghi thiếu PMID — nói ra, không im
                if any(_o_pmid_trong(b) for b in song):
                    ra["can_dien_pmid"].append(i)    # chỉ ô Accession Number TRỐNG mới là việc; mã WoS giữ nguyên
            the: set[str] = set()
            for b in song:
                the |= set((endnote.get("tag") or {}).get(str(b["rec"]), ()) or ())
            if tag_rut_bai in the:
                ra["rut_bai"].append(i)
        elif bg:
            rac += 1
            ra["chi_tiet"].append({"id": i, "trang_thai": "thung_rac", **so, "rec": [], "tep": [], "tom_tat_pdf": [], "tep_mat": 0})
        else:
            ra["thieu"].append(i)
            ra["chi_tiet"].append({"id": i, "trang_thai": "thieu", **so, "rec": [], "tep": [], "tom_tat_pdf": [], "tep_mat": 0})
    ra.update(co_trong_endnote=co, chi_thung_rac=rac, co_toan_van=tv)
    ra["nhom"] = phan_loai_nhom(de_tai, endnote, rec_tltk, song_theo_id)
    return ra


def mo_ta_ban_ghi(b: dict) -> dict:
    """Tác giả đầu · năm · tiêu đề · tạp chí của MỘT bản ghi EndNote (đọc `tra_dinh_danh`) — chỉ trình bày, không dùng để khớp.
    Tạp chí (05/12/2026) chỉ ghi khi có — ảnh chụp/cảm biến cũ không có khoá này."""
    return {"tac_gia": str(b.get("tac_gia") or "")[:80], "nam": str(b.get("nam") or "")[:8],
            "tieu_de": str(b.get("tieu_de") or "")[:160], **({"tap_chi": str(b["tap_chi"])[:120]} if b.get("tap_chi") else {})}


TOI_DA_THUA = 40          # bản ghi «thừa» giữ trong ảnh chụp cho MỘT nhóm (đo 05/12/2026: C1a 11, BTM 1)


def phan_loai_nhom(de_tai: dict, endnote: dict, rec_tltk: set[int], song_theo_id: dict[str, set[int]]) -> dict:
    """Nhóm EndNote của đề tài ↔ danh mục TLTK HIỆN HÀNH (05/12/2026). Đo thật 05/12: nhóm C1a (group 135) 70 bản ghi = 59 TLTK
    + 11 bản ghi của TLTK ĐÃ THAY (03/12, đổi 10 TLTK sang nguồn toàn văn mở + bỏ Thach) mà không giác quan nào thấy — người mở
    nhóm trong EndNote đọc cả bài đã bị loại. Thuần, chỉ đọc.

    `thua` = bản ghi trong nhóm KHÔNG khớp định danh TLTK hiện hành nào và không phải bản ghi của TLTK KHÔNG định danh (sách, văn
    bản quy phạm — lấy recNum từ biên nhận nạp `ENDNOTE_TLTK_<mã>.json → khong_dinh_danh.ids`). `thieu_khoi_nhom` = TLTK có bản ghi
    sống mà không bản ghi nào nằm trong nhóm. Không đọc được nhóm ⇒ `do_duoc` False + lý do (KHÔNG BAO GIỜ «0 thừa» giả). Hai nhóm
    trở lên cùng tên ⇒ KHÔNG gộp thành viên (cùng luật `endnote_suc_khoe.nhom_theo_ten`), báo trùng tên. Hệ KHÔNG tự dời/xoá: dời
    bản ghi thừa sang nhóm «… · TLTK đã thay» chỉ khi bác sĩ duyệt, phiên có người (KN-08)."""
    ten = str(de_tai.get("nhom_endnote") or "")
    ra = {"ten": ten, "nguon_ten": str(de_tai.get("nhom_nguon") or ""), "do_duoc": False, "ly_do": "", "co_nhom": None,
          "group_id": [], "so_ban_ghi": None, "so_thua": None, "thua": [], "thieu_khoi_nhom": []}
    if not ten:
        ra["ly_do"] = "không xác định được tên nhóm EndNote của đề tài"
        return ra
    if not endnote.get("do_duoc"):
        ra["ly_do"] = str(endnote.get("ly_do") or "không đọc được EndNote")
        return ra
    if de_tai.get("do_duoc", True) is False:
        ra["ly_do"] = "không đọc được danh mục TLTK — không xét được bản ghi thừa"
        return ra
    theo_ten = endnote.get("nhom_de_tai")
    if not isinstance(theo_ten, dict) or ten not in theo_ten:
        ra["ly_do"] = str(endnote.get("nhom_de_tai_loi") or "chưa đọc nhóm EndNote của đề tài")
        return ra
    ds = theo_ten[ten] or []
    ra["group_id"] = [n.get("group_id") for n in ds]
    if not ds:
        ra.update(do_duoc=True, co_nhom=False, so_ban_ghi=0, so_thua=0, thieu_khoi_nhom=sorted(song_theo_id))
        return ra
    if len(ds) >= 2:
        ra["ly_do"] = ("%d nhóm cùng tên «%s» (group_id %s) — không gộp thành viên; gộp nhóm trùng tên chỉ khi bác sĩ duyệt"
                       % (len(ds), ten, ", ".join(str(g) for g in ra["group_id"])))
        return ra
    n = ds[0]
    if n.get("loi") or n.get("rec") is None:
        ra["ly_do"] = str(n.get("loi") or "không giải được thành viên nhóm")
        return ra
    rec_nhom = {int(r) for r in n["rec"]}
    khong_dd = {int(r) for r in de_tai.get("rec_khong_dinh_danh") or [] if str(r).isdigit()}
    thua = [b for b in n.get("ban_ghi") or [] if not b.get("khong_con_hang")
            and int(b["rec"]) not in rec_tltk and int(b["rec"]) not in khong_dd]
    thua.sort(key=lambda b: int(b["rec"]))
    ra.update(do_duoc=True, co_nhom=True, so_ban_ghi=len(rec_nhom), so_thua=len(thua),
              thua=[{"rec": int(b["rec"]), "so_tep": int(b.get("so_tep") or 0), "thung_rac": bool(b.get("thung_rac")),
                     **mo_ta_ban_ghi(b)} for b in thua[:TOI_DA_THUA]],
              thieu_khoi_nhom=sorted(i for i, r in song_theo_id.items() if r and not (r & rec_nhom)))
    return ra


def doi_chieu(ap_dung: dict[str, dict], de_tai: list[dict], endnote: dict, vault: dict, *, tag_ap_dung: str, tag_rut_bai: str,
              nguon_khac: dict[str, str] | None = None, rw: dict | None = None) -> dict:
    """Ba nơi → một bảng. Thuần và tất định (không giờ chạy): cùng đầu vào ⇒ cùng đầu ra. `nguon_khac` = mọi hồ sơ nguồn của dashboard
    ({khoá: DOI phụ}); có thì bảng thêm `mo_nhanh` (lối mở EndNote cho hồ sơ ngoài Áp dụng — `mo_nhanh_ngoai_ap_dung`)."""
    hang = [phan_loai_nguon(m, endnote, vault, tag_ap_dung=tag_ap_dung, tag_rut_bai=tag_rut_bai)
            for _, m in sorted(ap_dung.items())]
    dem = {t: 0 for t in TRANG_THAI}
    for h in hang:
        dem[h["trang_thai"]] += 1
    phu = {"khong_dat_sao": sum(1 for h in hang if h["sao"] == "khong_dat"),
           "co_sao": sum(1 for h in hang if h["sao"] == "co"),
           "co_trong_endnote": sum(1 for h in hang if h["endnote"] == "co"),
           "co_trong_obsidian": sum(1 for h in hang if h["obsidian"] == "co")}
    # nguồn thiếu EndNote gom theo dashboard để hòm việc chỉ đúng lệnh nạp
    theo_dash: dict[str, list[str]] = {}
    for h in hang:
        if h["trang_thai"] == "thieu_endnote":
            for d in h["chu_de"][:1]:
                theo_dash.setdefault(d, []).append(h["id"])
    ra = {"tong": len(hang), "dem": dem, "phu": phu, "thieu_endnote_theo_dashboard": {k: v for k, v in sorted(theo_dash.items())},
          "khop_dinh_danh_phu": [h["id"] for h in hang if h.get("khop_dinh_danh_phu")],
          "can_dien_pmid": [h["id"] for h in hang if h.get("can_dien_pmid")],
          "hang": [h for h in hang if h["trang_thai"] != "dong_bo"] + [h for h in hang if h["trang_thai"] == "dong_bo"],
          "de_tai": [phan_loai_de_tai(d, endnote, tag_rut_bai=tag_rut_bai, rw=rw) for d in sorted(de_tai, key=lambda x: x["ma"])]}
    if nguon_khac is not None:
        ra["mo_nhanh"] = mo_nhanh_ngoai_ap_dung(nguon_khac, ap_dung, endnote)
    return ra


# ───────────────────────────── ĐỌC DỮ LIỆU THẬT (chỉ đọc) ─────────────────────────────
def nguon_ap_dung_hien_hanh(ds: dict, ttw, gt, ten_vault) -> dict[str, dict]:
    """{khoá: {khoa, chu_de, tieu_de, dat_sao, ten_vault}} cho nguồn chính của mục apply Ở BẢN HIỆN HÀNH.
    `ds` = `ttw.ngu_canh_dashboard()`. Bản cũ (`ban_cu`) không tính — xem docstring đầu tệp."""
    ra: dict[str, dict] = {}
    for khoa in ds:
        loai, _, gia_tri = khoa.partition(":")
        if loai not in ("pmid", "doi") or not gia_tri:
            continue
        ngu_canh = ttw._ngu_canh_cua(ds, gia_tri if loai == "pmid" else None, gia_tri if loai == "doi" else None)
        hien_hanh = [x for x in ngu_canh if not x.get("ban_cu") and x.get("vai") == "muc"
                     and str(x.get("decision") or "").strip().lower() == "apply"]
        if not hien_hanh:
            continue
        chu_de = sorted({str(x.get("dashboard") or "") for x in hien_hanh if x.get("dashboard")})
        v = ds.get(khoa)
        # nguồn khoá PMID mang kèm DOI (đo 03/12/2026: 2827/2936 khoá PMID có DOI) ⇒ DOI là định danh phụ khi tra EndNote
        doi_phu = str(v.get("doi") or "").strip() if loai == "pmid" and isinstance(v, dict) else ""
        ra[khoa] = {"khoa": khoa, "chu_de": chu_de, "tieu_de": str(hien_hanh[0].get("tieu_de_muc") or ""),
                    "dat_sao": bool(gt.dat_ap_dung_tin_cay(ngu_canh)), "ten_vault": ten_vault(loai.upper(), gia_tri),
                    "doi_phu": doi_phu}
    return ra


def tep_an_toan(rel) -> bool:
    """Đường dẫn TƯƠNG ĐỐI của tệp đính kèm EndNote (tệp chép vào `<thư viện>.Data/PDF/`): không `..`, không ổ đĩa, không thành
    phần rỗng — khác thế thì không dựng liên kết (không trỏ ra ngoài thư mục PDF của thư viện)."""
    s = str(rel or "").replace("\\", "/")
    phan = s.split("/")
    return bool(s) and not s.startswith("/") and ".." not in phan and ":" not in phan[0] and all(phan)


def la_tuyet_doi(p) -> bool:
    """EndNote lưu HAI kiểu tệp đính kèm (đo 03/12/2026, `file_res`): tệp CHÉP vào thư viện ghi đường dẫn tương đối
    («9972781639/PMID-10023943.pdf»); tệp LIÊN KẾT ghi đường dẫn tuyệt đối (bản tóm tắt tiếng Việt `…/TomTatChungCu/PMID-n_TomTatChungCu.pdf`)."""
    s = str(p or "")
    return s.startswith("/") or (len(s) > 2 and s[0].isalpha() and s[1] == ":" and s[2] in "\\/")


def duong_tep(p, thu_muc_pdf) -> Path | None:
    """Đường dẫn THẬT trên đĩa của một tệp đính kèm; đường dẫn tương đối không an toàn ⇒ None."""
    s = str(p or "")
    if not s:
        return None
    if la_tuyet_doi(s):
        return Path(s)
    return Path(thu_muc_pdf) / s.replace("\\", "/") if tep_an_toan(s) else None


DAU_TOM_TAT = "_TomTatChungCu"          # đuôi tên PDF tóm tắt chứng cứ tiếng Việt (`tom_tat_chung_cu_word.py pdf-hoa`)


def la_tom_tat(p) -> bool:
    """PDF bản TÓM TẮT tiếng Việt của hệ (không phải toàn văn bài báo) — không bao giờ tính là «có toàn văn»."""
    ten = str(p or "").replace("\\", "/").rsplit("/", 1)[-1]
    return ten.rsplit(".", 1)[0].endswith(DAU_TOM_TAT)


def _con_tren_dia(p: Path | None) -> bool:
    try:
        return p is not None and p.is_file()
    except (OSError, ValueError):
        return False


def kiem_tep_tren_dia(ban_ghi: dict[str, list[dict]], thu_muc_pdf: Path) -> None:
    """Tách tệp đính kèm CÒN trên đĩa thành `tep` (toàn văn) và `tom_tat_pdf` (bản tóm tắt tiếng Việt); `tep_mat` đếm tệp mất;
    `so_tep` = số tệp TOÀN VĂN còn (03/12/2026). Một dòng `file_res` mà tệp đã mất, hay chỉ có PDF tóm tắt, KHÔNG được tính là
    «có toàn văn» (xanh giả)."""
    for ds in ban_ghi.values():
        for b in ds:
            if "tep" not in b:
                continue
            con = [p for p in b["tep"] if _con_tren_dia(duong_tep(p, thu_muc_pdf))]
            b["tep_mat"] = len(b["tep"]) - len(con)
            b["tom_tat_pdf"] = [p for p in con if la_tom_tat(p)]
            b["tep"] = [p for p in con if not la_tom_tat(p)]
            b["so_tep"] = len(b["tep"])


def doc_nhom_de_tai(thu_vien: Path | None, ten_nhom: list[str], sk) -> dict:
    """Nhóm EndNote của các đề tài (05/12/2026) ⇒ {"nhom_de_tai": {tên: [nhóm kèm bản ghi]}} trên MỘT bản sao tạm (chỉ đọc). Đọc
    nhóm hỏng ⇒ {"nhom_de_tai_loi": lý do} — chỉ cảm biến nhóm «không đo được», phần còn lại của ảnh chụp không hỏng theo."""
    if thu_vien is None or not ten_nhom:
        return {}
    try:
        return {"nhom_de_tai": sk.nhom_theo_ten_ds(Path(thu_vien), sorted(set(ten_nhom)))}
    except Exception as e:  # noqa: BLE001 — cảm biến nhóm hỏng ⇒ «không đo được», không im lặng
        return {"nhom_de_tai_loi": "không đọc được nhóm EndNote — %s: %s" % (type(e).__name__, str(e)[:120])}


def doc_endnote(thu_vien: Path | None, ids: list[str], sk, gt) -> dict:
    """Đọc `sdb.eni` chỉ-đọc. Không khai/không đọc được ⇒ {do_duoc: False, ly_do}. KHÔNG BAO GIỜ coi «không đọc được» là «thiếu»."""
    if thu_vien is None:
        return {"bat": False, "do_duoc": False, "ly_do": "chưa khai thư viện EndNote (~/.ebm-endnote.json)"}
    try:
        if not Path(thu_vien).is_file():
            return {"bat": True, "do_duoc": False, "ly_do": "tệp thư viện .enl vắng (OneDrive chưa tải về?)"}
        ban_ghi = sk.tra_dinh_danh(Path(thu_vien), ids, tac_gia=True)     # tác giả đầu cho bảng TLTK của vault (05/12/2026)
        thu_muc_pdf = Path(thu_vien).with_suffix(".Data") / "PDF"
        kiem_tep_tren_dia(ban_ghi, thu_muc_pdf)
        kn = sk._ket_noi(Path(thu_vien))
        try:
            _ten_tag, tag_theo_rec = gt.doc_tag(kn)
        finally:
            kn.close()
        dem = sk.dem_ban_ghi(Path(thu_vien))
    except Exception as e:  # noqa: BLE001 — cảm biến hỏng phải LỘ RA thành «không đo được», không im lặng
        return {"bat": True, "do_duoc": False, "ly_do": "%s: %s" % (type(e).__name__, str(e)[:160])}
    return {"bat": True, "do_duoc": True, "ly_do": "", "ban_ghi": ban_ghi,
            "tag": {str(r): sorted(t) for r, t in tag_theo_rec.items()},
            "so_ban_ghi": int((dem or {}).get("trong_thu_vien") or 0),
            # thư mục gốc của tệp đính kèm — vault dựng liên kết «mở toàn văn» từ đây + đường dẫn tương đối của từng nguồn
            "thu_muc_pdf": str(thu_muc_pdf)}


def doc_vault(X, vault: Path | None = None) -> dict:
    """Hồ sơ nguồn có trong bản sao Obsidian (theo manifest). Chưa sinh/chưa bật ⇒ bat False."""
    try:
        v = Path(vault) if vault else X.vault_mac_dinh()
        mf = X.doc_manifest(v)
    except Exception as e:  # noqa: BLE001
        return {"bat": True, "do_duoc": False, "ly_do": "%s: %s" % (type(e).__name__, str(e)[:120]), "nguon": None}
    if not mf:
        return {"bat": False, "do_duoc": False, "ly_do": "chưa có bản sao Obsidian", "nguon": None}
    tien_to = X.THU_MUC_BANG_CHUNG + "/"
    nguon = {Path(r).stem for r in (mf.get("tep") or {}) if r.startswith(tien_to)}
    # một bài một hồ sơ (22/12/2026): mục chỉ ghi DOI mà bài đã có hồ sơ PMID ⇒ hồ sơ của nó là hồ sơ PMID, không phải «thiếu»
    nguon |= set(X.ho_so_da_gop(mf)) if hasattr(X, "ho_so_da_gop") else set()
    return {"bat": True, "do_duoc": True, "ly_do": "", "nguon": nguon}


def doc_rw(goc: Path, dois: list[str], nap_chi_muc=None) -> dict:
    """Tra nền Retraction Watch ngoại tuyến (CÙNG chỉ mục engine `kiem_rut_bai_endnote.nap_chi_muc` dùng) cho các DOI. Không gọi mạng,
    không ghi gì. Không nạp được ⇒ {do_duoc: False, ly_do}. `nap_chi_muc` (test) thay bộ nạp thật."""
    try:
        if nap_chi_muc is None:
            krbe = _nap("_krbe_dcbn", "kiem_rut_bai_endnote.py")
            chi_muc, ly_do, _tuoi = krbe.nap_chi_muc(Path(goc))
        else:
            chi_muc, ly_do, _tuoi = nap_chi_muc()
        if chi_muc is None:
            return {"do_duoc": False, "ly_do": str(ly_do or "không nạp được nền Retraction Watch")}
        moc = chi_muc.tai_ve_luc() if hasattr(chi_muc, "tai_ve_luc") else None
        ket = {}
        for d in dois:
            v = chi_muc.tra_doi(d)
            if v:
                ket[d] = {"status": v.get("status"), "retraction_date": v.get("retraction_date")}
        return {"do_duoc": True, "ly_do": "", "ngay_nen": moc.date().isoformat() if moc else "", "ket": ket}
    except Exception as e:  # noqa: BLE001 — cảm biến hỏng ⇒ «không đo được», không im lặng
        return {"do_duoc": False, "ly_do": "%s: %s" % (type(e).__name__, str(e)[:120])}


def lenh_nap_de_tai(ma: str, nguon: str) -> str:
    """Lệnh nạp TLTK thiếu vào EndNote — ĐÚNG công cụ đọc cùng danh mục với bộ đối chiếu (chạy khô mặc định): đề cương nộp ⇒
    `nap_endnote_de_tai.py --study`; DANH_MUC_TRICH_DAN ⇒ `nap_endnote_chu_de.py --de-tai`; nguồn khác ⇒ chỉ xem lại."""
    if nguon.startswith("DE_CUONG_NOP_HOI_DONG_"):
        return "python3 tools/nap_endnote_de_tai.py --study %s" % ma
    if nguon.startswith("DANH_MUC_TRICH_DAN_"):
        return "python3 tools/nap_endnote_chu_de.py --de-tai %s" % ma
    return LENH_XEM_DOI_CHIEU


TIEN_TO_NHOM_DE_TAI = "NC · "       # cùng `nap_endnote_de_tai.TIEN_TO_NHOM`


def so_rec_ma(ma) -> int | None:
    """`<RecordID database="1" recNum="7475" />` hoặc «7475» → 7475 (cùng luật `endnote_suc_khoe.so_rec`; không dùng re — công cụ
    chỉ nhập thư viện chuẩn tối thiểu). Không đọc được ⇒ None."""
    t = str(ma or "").strip()
    if t.isdigit():
        return int(t)
    i = t.find('recNum="')
    if i < 0:
        return None
    so = t[i + 8:].split('"', 1)[0]
    return int(so) if so.isdigit() else None


def doc_bien_nhan_nhom(thu_muc: Path, ma: str, nhom_ghi_nho: dict | None = None) -> dict:
    """Nhóm EndNote của đề tài + recNum của TLTK KHÔNG định danh — ĐỌC biên nhận nạp `ENDNOTE_TLTK_<mã>.json` (do
    `nap_endnote_de_tai.py --ap-dung` ghi). Tên nhóm: biên nhận → nhóm ghi nhớ (`~/.ebm-endnote.json → nhom_theo_chu_de`, khoá
    «DE-TAI_<mã>», CÙNG thứ tự công cụ nạp) → «NC · <mã>». Thiếu/hỏng biên nhận ⇒ rec rỗng (không đoán). Chỉ đọc."""
    bn = None
    try:
        bn = json.loads((thu_muc / ("ENDNOTE_TLTK_%s.json" % ma)).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        bn = None
    bn = bn if isinstance(bn, dict) else {}
    rec: list[int] = []
    kdd = bn.get("khong_dinh_danh")
    for v in ((kdd.get("ids") if isinstance(kdd, dict) else None) or {}).values():
        r = so_rec_ma(v)
        if r is not None and r not in rec:
            rec.append(r)
    ten = str(bn.get("nhom") or "").strip()
    nguon = "bien_nhan" if ten else ""
    if not ten:
        ten = str((nhom_ghi_nho or {}).get("DE-TAI_%s" % ma) or "").strip()
        nguon = "ghi_nho" if ten else ""
    if not ten:
        ten, nguon = TIEN_TO_NHOM_DE_TAI + ma, "mac_dinh"
    return {"nhom_endnote": ten, "nhom_nguon": nguon, "rec_khong_dinh_danh": sorted(rec)}


def nhom_ghi_nho_endnote(tep: Path | None = None) -> dict:
    """{khoá chủ đề: tên nhóm} đã ghi nhớ trong `~/.ebm-endnote.json` (chỉ đọc). Lỗi/vắng ⇒ {}."""
    try:
        d = json.loads((tep or (Path.home() / ".ebm-endnote.json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    v = d.get("nhom_theo_chu_de") if isinstance(d, dict) else None
    return {str(k): str(x) for k, x in v.items()} if isinstance(v, dict) else {}


def doc_de_tai(goc: Path, NC, nhom_ghi_nho: dict | None = None) -> list[dict]:
    """Đề tài thật + định danh tài liệu tham khảo (PMID trần, hoặc DOI khi không có PMID) theo `NC.doc_danh_muc_tltk` — CÙNG
    danh mục vault trình bày và công cụ nạp EndNote đọc. `bi_danh` = {định danh chính: [định danh phụ]} (TLTK có cả PMID lẫn
    DOI ⇒ DOI là phụ) để phép đếm khớp BẤT KỲ định danh nào. Không đọc được danh mục ⇒ `do_duoc=False` + lý do: KHÔNG BAO GIỜ
    «0 TLTK · thiếu 0» (xanh giả — đo 03/12/2026: C1a 60 TLTK bị báo 0 vì bộ đối chiếu bỏ `study_meta` và không đọc đề cương).
    Không có repo y khoa ⇒ []."""
    goc_y = NC.tim_goc_y_khoa(goc)
    if not goc_y:
        return []
    ra = []
    for ma in NC.liet_ke_de_tai(goc_y):
        dm = NC.doc_danh_muc_tltk(goc_y / "exports" / ma)
        ids: list[str] = []
        bi_danh: dict[str, list[str]] = {}
        so_theo_id: dict[str, str] = {}
        for r in dm.get("tham_khao") or []:
            p = str(r.get("pmid") or "").strip()
            d = str(r.get("doi") or "").strip()
            i = p or d
            if i and i not in ids:
                ids.append(i)
                if str(r.get("so") or "").strip():
                    so_theo_id[i] = str(r["so"]).strip()
            if p and d and d not in bi_danh.setdefault(p, []):
                bi_danh[p].append(d)
        nguon = str(dm.get("nguon") or "")
        canh_bao = [str(c) for c in dm.get("canh_bao") or []]
        ra.append({"ma": ma, "tltk": ids, "bi_danh": bi_danh, "nguon": nguon, "khong_dinh_danh": int(dm.get("khong_dinh_danh") or 0),
                   "so_theo_id": so_theo_id, **doc_bien_nhan_nhom(goc_y / "exports" / ma, ma, nhom_ghi_nho),
                   "do_duoc": bool(nguon), "lenh_nap": lenh_nap_de_tai(ma, nguon),
                   "ly_do": "; ".join(canh_bao) if nguon else "; ".join(canh_bao + [
                       "không đọc được danh mục TLTK (mục TLTK của đề cương nộp, DANH_MUC_TRICH_DAN, study_meta.pmids)"])})
    return ra


def nguon_moi_ho_so(ds: dict) -> dict[str, str]:
    """{khoá: DOI phụ} cho MỌI nguồn khoá PMID/DOI của dashboard (`ttw.ngu_canh_dashboard()`) — mỗi khoá là một hồ sơ nguồn của
    vault. DOI phụ: nguồn khoá PMID mang kèm DOI (cùng luật `nguon_ap_dung_hien_hanh`); khoá DOI ⇒ "". Thuần."""
    ra: dict[str, str] = {}
    for khoa, v in ds.items():
        loai, _, gia_tri = str(khoa).partition(":")
        if loai not in ("pmid", "doi") or not gia_tri:
            continue
        ra[khoa] = str(v.get("doi") or "").strip() if loai == "pmid" and isinstance(v, dict) else ""
    return ra


def ids_can_tra(ap_dung: dict, de_tai: list[dict], nguon_khac: dict[str, str] | None = None) -> list[str]:
    """Mọi định danh phải tra trong EndNote: nguồn Áp dụng + TLTK đề tài + định danh PHỤ (DOI của nguồn Áp dụng/TLTK có cả
    PMID) — thiếu định danh phụ thì bản ghi chỉ mang DOI không bao giờ được thấy. `nguon_khac`: mọi hồ sơ nguồn (lối «Mở nhanh»)."""
    ids = [dinh_danh_tra(k) for k in ap_dung] + [i for d in de_tai for i in d.get("tltk") or []] + \
        [a for d in de_tai for v in (d.get("bi_danh") or {}).values() for a in v] + \
        [str(m.get("doi_phu") or "").strip() for m in ap_dung.values() if str(m.get("doi_phu") or "").strip()] + \
        [x for k, d in (nguon_khac or {}).items() for x in (dinh_danh_tra(k), str(d or "").strip()) if x]
    return sorted(set(ids))


def dau_van(goc: Path, thu_vien: Path | None) -> str:
    """Vân tay RẺ của dữ liệu nguồn: tên+cỡ dashboard và cỡ+mtime `sdb.eni`. Đổi ⇒ ảnh chụp lệch ⇒ `--kiem` báo cũ."""
    dash = sorted((p.name, p.stat().st_size) for p in (goc / "EBM-Dashboards").glob("WebDashboard_*.html"))
    sd = None
    if thu_vien is not None:
        try:
            p = Path(thu_vien).with_suffix(".Data") / "sdb" / "sdb.eni"
            st = p.stat()
            sd = (st.st_size, int(st.st_mtime))
        except OSError:
            sd = None
    return sha16({"dash": dash, "sdb": sd})


def chup(goc: Path | None = None, thu_vien: Path | None = ..., vault: Path | None = None,
         bay_gio: dt.datetime | None = None, *, doc_nguon=None) -> dict:
    """Đo ba nơi và trả ảnh chụp. `doc_nguon` (test) thay cho đọc dữ liệu thật: trả (ap_dung, de_tai, endnote, vault) hoặc thêm phần
    tử thứ năm `nguon_khac` (mọi hồ sơ nguồn — lối «Mở nhanh») và thứ sáu `rw` (nền Retraction Watch — `doc_rw`)."""
    goc = Path(goc) if goc else REPO
    bay_gio = bay_gio or dt.datetime.now().astimezone()
    gt = _nap("_gt_dcbn", "gan_tag_endnote.py")
    sk = _nap("_sk_dcbn", "endnote_suc_khoe.py")
    if thu_vien is ...:
        thu_vien = sk.thu_vien_cau_hinh()
    # Vân tay dữ liệu nguồn lấy TRƯỚC khi đo: EndNote/dashboard đổi giữa lúc đo ⇒ vân tay lệch ⇒ lượt sau (hoặc lượt đo lại của
    # `ghi_theo_su_kien`) thấy ngay, không bị che bởi vân tay lấy sau khi đo.
    dv = dau_van(goc, thu_vien)
    if doc_nguon is not None:
        kq = tuple(doc_nguon())
        ap_dung, de_tai, endnote, vt = kq[:4]
        nguon = kq[4] if len(kq) > 4 else None
        rw = kq[5] if len(kq) > 5 else None
        he = {"do_duoc": True, "ly_do": ""}
    else:
        ttw = _nap("_ttw_dcbn", "tom_tat_chung_cu_word.py")
        X = _nap("_x_dcbn", "xuat_obsidian.py")
        NC = _nap("_nc_dcbn", "obsidian_nghien_cuu.py")
        ds = ttw.ngu_canh_dashboard()
        ap_dung = nguon_ap_dung_hien_hanh(ds, ttw, gt, lambda loai, gt_: X.ten_hub(loai, gt_)) if ds else {}
        de_tai = doc_de_tai(goc, NC, nhom_ghi_nho_endnote())
        # mọi hồ sơ nguồn của vault (không chỉ Áp dụng) — lối «Mở nhanh» toàn văn từ vault (03/12/2026); cảm biến đọc một lượt
        nguon = nguon_moi_ho_so(ds) if ds else {}
        endnote = doc_endnote(thu_vien, ids_can_tra(ap_dung, de_tai, nguon), sk, gt)
        if endnote.get("do_duoc"):
            endnote.update(doc_nhom_de_tai(thu_vien, [d["nhom_endnote"] for d in de_tai if d.get("nhom_endnote")], sk))
        vt = doc_vault(X, vault)
        rw = doc_rw(goc, sorted({i for d in de_tai for i in d.get("tltk") or [] if la_chi_doi(i)}))
        # KHÔNG thấy dashboard ⇒ «0 nguồn Áp dụng» là KHÔNG ĐO ĐƯỢC, tuyệt đối không phải «đồng bộ hết» (xanh giả)
        he = {"do_duoc": bool(ds), "ly_do": "" if ds else "không thấy dashboard nào (EBM-Dashboards vắng) — không xét được mục Áp dụng"}
    bang = doi_chieu(ap_dung, de_tai, endnote, vt, tag_ap_dung=gt.TAG_AP_DUNG, tag_rut_bai=gt.TAG_RUT_BAI, nguon_khac=nguon, rw=rw)
    return {"phien_ban": PHIEN_BAN, "do_luc": bay_gio.isoformat(timespec="seconds"),
            "dau_van": dv,
            "he_chung_cu": he,
            "endnote": {"bat": bool(endnote.get("bat")), "do_duoc": bool(endnote.get("do_duoc")), "ly_do": endnote.get("ly_do", ""),
                        "so_ban_ghi": endnote.get("so_ban_ghi"),
                        **({"thu_muc_pdf": str(endnote["thu_muc_pdf"])} if endnote.get("thu_muc_pdf") else {})},
            "obsidian": {"bat": bool(vt.get("bat")), "do_duoc": bool(vt.get("do_duoc")), "ly_do": vt.get("ly_do", "")},
            "bang": bang, "vet": sha16(bang)}


# ───────────────────────────── ảnh chụp: đọc · ghi · độ tươi ─────────────────────────────
def doc_anh_chup(tep: Path | None = None) -> dict | None:
    try:
        d = json.loads((tep or TEP_ANH_CHUP).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get("phien_ban") == PHIEN_BAN and isinstance(d.get("bang"), dict) else None


def tuoi_gio(anh: dict, bay_gio: dt.datetime | None = None) -> float | None:
    """Tuổi ảnh chụp (giờ); không đọc được thời điểm ⇒ None (KHÔNG coi là mới)."""
    try:
        luc = dt.datetime.fromisoformat(str(anh.get("do_luc")))
    except ValueError:
        return None
    bay_gio = bay_gio or dt.datetime.now().astimezone()
    # hai đầu cùng có múi giờ (không múi giờ = giờ địa phương) — trừ «naive − aware» sẽ ném TypeError
    luc = luc if luc.tzinfo is not None else luc.astimezone()
    bay_gio = bay_gio if bay_gio.tzinfo is not None else bay_gio.astimezone()
    return max(0.0, (bay_gio - luc).total_seconds() / 3600)


def can_lam_moi(anh: dict | None, dau_van_nay: str, bay_gio: dt.datetime | None = None) -> tuple[bool, str]:
    """(cần làm mới?, vì sao). Thiếu ảnh · đã cũ · dữ liệu nguồn đổi. Rẻ: không đo lại gì."""
    if anh is None:
        return True, "chưa có ảnh chụp đối chiếu ba nơi"
    t = tuoi_gio(anh, bay_gio)
    if t is None:
        return True, "ảnh chụp không đọc được thời điểm đo"
    if t >= HAN_ANH_CHUP_GIO:
        return True, "ảnh chụp %.0f giờ tuổi (hạn %d)" % (t, HAN_ANH_CHUP_GIO)
    if anh.get("dau_van") != dau_van_nay:
        return True, "dashboard hoặc thư viện EndNote đã đổi từ lần đo"
    return False, ""


def ghi_anh_chup(anh: dict, tep: Path | None = None, bay_gio: dt.datetime | None = None) -> bool:
    """Ghi nguyên tử, CHỈ khi nội dung đổi (`vet`/dữ liệu nguồn) hoặc ảnh cũ ≥ hạn. True nếu đã ghi."""
    tep = tep or TEP_ANH_CHUP
    cu = doc_anh_chup(tep)
    if cu is not None and not (anh.get("he_chung_cu") or {}).get("do_duoc") and (cu.get("he_chung_cu") or {}).get("do_duoc"):
        return False           # lượt này không thấy dashboard: GIỮ ảnh đo được lần trước (tuổi của nó vẫn hiện ra), không ghi đè bằng «trống»
    if cu is not None and cu.get("vet") == anh.get("vet") and cu.get("dau_van") == anh.get("dau_van") \
            and cu.get("endnote") == anh.get("endnote") and cu.get("obsidian") == anh.get("obsidian") \
            and cu.get("he_chung_cu") == anh.get("he_chung_cu"):
        t = tuoi_gio(cu, bay_gio)
        if t is not None and t < HAN_ANH_CHUP_GIO:
            return False
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_name("." + tep.name + ".tmp")
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(anh, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    os.replace(tam, tep)
    return True


# ───────────────────────────── khoá nền ─────────────────────────────
def khoa_dang_chay(tep: Path | None = None, bay_gio: float | None = None) -> bool:
    tep = tep or TEP_KHOA
    try:
        return (bay_gio if bay_gio is not None else time.time()) - tep.stat().st_mtime < HAN_KHOA_GIAY
    except OSError:
        return False


def lay_khoa(tep: Path | None = None) -> bool:
    tep = tep or TEP_KHOA
    tep.parent.mkdir(parents=True, exist_ok=True)
    if tep.exists() and not khoa_dang_chay(tep):
        try:
            tep.unlink()
        except OSError:
            pass
    try:
        fd = os.open(str(tep), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(str(os.getpid()))
    return True


def nha_khoa(tep: Path | None = None) -> None:
    try:
        (tep or TEP_KHOA).unlink()
    except OSError:
        pass


def _tach(lenh: list[str]) -> None:
    """Chạy `lenh` ở tiến trình NỀN tách hẳn, nhường CPU. Ném OSError khi không tạo được tiến trình."""
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(REPO)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000
    else:
        kw["start_new_session"] = True
        kw["preexec_fn"] = lambda: os.nice(10)
    subprocess.Popen(lenh, **kw)


def phong_nen(spawner=None, tep_khoa: Path | None = None) -> bool:
    """Phóng `--ghi --trong-nen` ở nền (hook chỉ có 60 giây). True nếu đã phóng; lượt khác đang chạy ⇒ False."""
    tep_khoa = tep_khoa or TEP_KHOA
    if not lay_khoa(tep_khoa):
        return False
    lenh = [sys.executable, str(Path(__file__).resolve()), "--ghi", "--im", "--trong-nen"]
    if spawner is not None:
        spawner(lenh)
        return True
    try:
        _tach(lenh)
    except OSError:
        nha_khoa(tep_khoa)
        return False
    return True


# ───────────────────────────── chuỗi sự kiện EndNote → ảnh chụp → vault (02/12/2026) ─────────────────────────────
# Bác sĩ 02/12/2026: «…đảm bảo tự động đồng bộ với hệ thống và với Endnote». Ba đường kích hoạt, không đường nào cần người nhớ:
#   ① nhả khoá ghi EndNote (`khoa_ghi_endnote._phong_doi_chieu`) ⇒ `--phong-nen` ⇒ đo + ghi ảnh chụp;
#   ② ảnh chụp có NỘI DUNG mới ⇒ `phong_obsidian()` ⇒ `xuat_obsidian.py --phong-nen` (trang «Đồng bộ ba nơi» + thuộc tính hồ sơ nguồn);
#   ③ lượt làm mới vault (dashboard/sổ rút bài đổi) thấy ảnh chụp cũ ⇒ `can_phong_lai()` ⇒ `phong_nen()`.
# Không lặp vô tận: ② chỉ phóng khi vân tay NỘI DUNG đổi; ③ chỉ phóng khi ảnh chụp thiếu/cũ/lệch dữ liệu nguồn — sau một lượt ① cả hai
# đều tắt. Mọi phóng nuốt lỗi (KN-09), không chạy dưới pytest, không gọi mạng/API, không ghi EndNote.
def van_tay_noi_dung(anh: dict | None) -> str | None:
    """Vân tay phần ảnh chụp vault TRÌNH BÀY — KHÔNG gồm giờ đo và cột Obsidian (vault tự biết hồ sơ nào có khi dựng). Cùng nội dung ⇒
    cùng vân tay ⇒ lượt làm mới 6 giờ một lần không làm vault ghi lại. Không có ảnh chụp ⇒ None."""
    if not anh:
        return None
    b = anh.get("bang") or {}
    hang = []
    for h in b.get("hang") or []:
        tt = h.get("trang_thai")
        hang.append([h.get("id"), h.get("khoa"), "dong_bo" if tt == "thieu_obsidian" else tt, h.get("endnote"), h.get("so_ban_ghi"),
                     h.get("toan_van"), h.get("sao"), h.get("rut_bai"), h.get("dat_sao"), h.get("chu_de"), h.get("tieu_de"),
                     # lối mở từ vault (bản ghi, tệp toàn văn) cũng là phần TRÌNH BÀY: gắn PDF mới ⇒ vault phải làm mới
                     h.get("rec"), h.get("tep"), h.get("tom_tat_pdf"), h.get("tep_mat"), h.get("can_dien_pmid")])
    return sha16({"he": anh.get("he_chung_cu"), "endnote": anh.get("endnote"), "hang": sorted(hang, key=str),
                  # lối mở của mọi hồ sơ ngoài Áp dụng (03/12/2026) — gắn/mất PDF ở đó cũng phải làm mới vault
                  "de_tai": b.get("de_tai"), "mo_nhanh": b.get("mo_nhanh")})


def _dang_kiem_thu() -> bool:
    return "pytest" in sys.modules or bool(os.environ.get("PYTEST_CURRENT_TEST"))


def phong_obsidian(spawner=None) -> bool:
    """Phóng `xuat_obsidian.py --phong-nen` ở nền: nó tự so vân tay (tươi thì không làm gì), có khoá, vault chưa bật thì bỏ qua.
    Không bao giờ ném; dưới pytest không phóng; tắt bằng EBM_KHONG_LAM_MOI_OBSIDIAN=1 (cùng công tắc với sổ rút bài)."""
    try:
        if os.environ.get("EBM_KHONG_LAM_MOI_OBSIDIAN") == "1":
            return False
        cong_cu = REPO / "tools" / "xuat_obsidian.py"
        if not cong_cu.is_file():
            return False
        lenh = [sys.executable, str(cong_cu), "--phong-nen", "--im", "--goc-du-lieu", str(REPO)]
        if spawner is not None:
            spawner(lenh)
            return True
        if _dang_kiem_thu():
            return False
        _tach(lenh)
        return True
    except Exception:  # noqa: BLE001
        return False


def can_phong_lai(goc: Path | None = None, bay_gio: dt.datetime | None = None, thu_vien: Path | None = ...) -> bool:
    """Ảnh chụp của cây dữ liệu `goc` cần đo lại? (thiếu · ≥ hạn · dashboard/EndNote đổi). Chưa khai EndNote VÀ chưa từng đo ⇒
    False (chưa bật ≠ hỏng). Nhanh: không đo gì, chỉ so vân tay."""
    goc = Path(goc) if goc else REPO
    if thu_vien is ...:
        thu_vien = _nap("_sk_dcbn", "endnote_suc_khoe.py").thu_vien_cau_hinh()
    anh = doc_anh_chup(goc / "state" / TEP_ANH_CHUP.name)
    if anh is None and thu_vien is None:
        return False
    return can_lam_moi(anh, dau_van(goc, thu_vien), bay_gio)[0]


def ghi_theo_su_kien(tep: Path, bay_gio: dt.datetime, *, chup_fn, dau_van_fn, phong_fn) -> dict:
    """Đo → ghi ảnh chụp; dữ liệu nguồn đổi TRONG lúc đo ⇒ đo lại đúng MỘT lần; nội dung trình bày đổi ⇒ phóng làm mới vault.
    `chup_fn()` trả ảnh chụp; `dau_van_fn()` vân tay dữ liệu nguồn HIỆN TẠI; `phong_fn()` phóng làm mới vault."""
    vt_cu = van_tay_noi_dung(doc_anh_chup(tep))
    anh = chup_fn()
    da_ghi = ghi_anh_chup(anh, tep, bay_gio)
    do_lai = dau_van_fn() != anh.get("dau_van")
    if do_lai:
        anh = chup_fn()
        da_ghi = ghi_anh_chup(anh, tep, bay_gio) or da_ghi
    moi = da_ghi and van_tay_noi_dung(doc_anh_chup(tep)) != vt_cu
    return {"anh": anh, "da_ghi": da_ghi, "do_lai": do_lai, "phong": bool(moi and phong_fn())}


# ───────────────────────────── trình bày + CLI ─────────────────────────────
NHAN = {"khong_do_duoc": "không đo được", "rut_bai_con_apply": "🔴 gắn «đã rút» mà còn Áp dụng",
        "thieu_endnote": "chưa có trong EndNote", "chi_trong_thung_rac": "chỉ còn trong thùng rác EndNote",
        "thieu_toan_van": "có trong EndNote, chưa có toàn văn", "thieu_sao": "đạt luật ★ mà chưa gắn thẻ",
        "thieu_obsidian": "chưa có hồ sơ trong Obsidian", "dong_bo": "đồng bộ"}


def _in_khop_phu(b: dict, dau: str, ra=print) -> None:
    """Nguồn khớp qua DOI: CHỈ ô Accession Number trống mới là việc (chỉ lệnh điền); mã khác (Web of Science) là ĐÚNG, nói một
    lần, không chỉ lệnh — đo 03/12/2026: 3 bản ghi WoS bị nhắc «xét điền PMID» mãi dù công cụ không bao giờ ghi vào đó.
    Ảnh chụp cũ không có `can_dien_pmid` ⇒ mọi nguồn khớp phụ vẫn coi là việc (như trước)."""
    phu = list(b.get("khop_dinh_danh_phu") or [])
    if not phu:
        return
    can = list(b["can_dien_pmid"]) if isinstance(b.get("can_dien_pmid"), list) else phu
    khac = [i for i in phu if i not in can]
    if can:
        ra("%s, Accession Number TRỐNG: %s ⇒ điền: %s (chạy khô; chỉ điền ô trống)" % (
            dau, ", ".join(can[:8]) + (" …" if len(can) > 8 else ""), LENH_DIEN_PMID))
    if khac:
        ra("%s, Accession Number mang mã khác (vd Web of Science) — khớp qua DOI là đúng, không cần làm gì: %s" % (
            dau, ", ".join(khac[:8]) + (" …" if len(khac) > 8 else "")))


def in_bang(anh: dict, ra=print) -> None:
    b, en, ob = anh["bang"], anh["endnote"], anh["obsidian"]
    ra("ĐỐI CHIẾU BA NƠI — đo lúc %s" % anh["do_luc"].replace("T", " "))
    he = anh.get("he_chung_cu") or {}
    if not he.get("do_duoc"):
        ra("Hệ chứng cứ: KHÔNG ĐO ĐƯỢC — %s (không đếm là «đồng bộ»)" % he.get("ly_do", ""))
    else:
        ra("Hệ chứng cứ: %d nguồn chính của mục «Áp dụng» (bản hiện hành)" % b["tong"])
    if not en["do_duoc"]:
        ra("EndNote: KHÔNG ĐO ĐƯỢC — %s (không đếm là «thiếu»)" % en["ly_do"])
    else:
        ra("EndNote (%s bản ghi): %d/%d nguồn có · ★ %d · không đạt ★ theo luật đã duyệt %d (không phải lỗi)"
           % (en.get("so_ban_ghi") or "?", b["phu"]["co_trong_endnote"], b["tong"], b["phu"]["co_sao"], b["phu"]["khong_dat_sao"]))
    if not ob["bat"]:
        ra("Obsidian: chưa bật (%s)" % ob["ly_do"])
    elif not ob["do_duoc"]:
        ra("Obsidian: KHÔNG ĐO ĐƯỢC — %s" % ob["ly_do"])
    else:
        ra("Obsidian: %d/%d nguồn có hồ sơ" % (b["phu"]["co_trong_obsidian"], b["tong"]))
    ra("Trạng thái: " + " · ".join("%s %d" % (NHAN[t], n) for t, n in b["dem"].items() if n))
    for h in b["hang"]:
        if h["trang_thai"] != "dong_bo":
            ra("  - %s [%s] %s — %s" % (h["id"], NHAN[h["trang_thai"]], h["tieu_de"][:70], ", ".join(h["chu_de"][:1])))
    _in_khop_phu(b, "  nguồn có trong EndNote qua DOI", ra)
    mat = [h["id"] for h in b["hang"] if int(h.get("tep_mat") or 0)]
    if mat:
        ra("  ⚠ tệp đính kèm EndNote KHÔNG còn trên đĩa (không tính là có toàn văn): %s" % ", ".join(mat[:8]))
    for d in b["de_tai"]:
        kdd = (" (+%d không định danh)" % d["khong_dinh_danh"]) if d.get("khong_dinh_danh") else ""
        if d.get("danh_muc_do_duoc") is False:
            ra("Đề tài %s: danh mục TLTK KHÔNG ĐO ĐƯỢC — %s" % (d["ma"], d.get("ly_do_danh_muc") or "không rõ"))
        elif d["co_trong_endnote"] is None:
            ra("Đề tài %s: %d TLTK có PMID/DOI%s — EndNote không đo được" % (d["ma"], d["so_tltk"], kdd))
        else:
            ra("Đề tài %s: %d TLTK có PMID/DOI%s%s · có trong EndNote %d%s · thùng rác %d · thiếu %d" % (
                d["ma"], d["so_tltk"], kdd, (" [%s]" % d["nguon_danh_muc"]) if d.get("nguon_danh_muc") else "",
                d["co_trong_endnote"], (" (toàn văn %d)" % d["co_toan_van"]) if d.get("co_toan_van") is not None else "",
                d["chi_thung_rac"], len(d["thieu"])))
            if d["thieu"]:
                ra("  thiếu: %s ⇒ %s (chạy khô trước)" % (", ".join(d["thieu"][:8]) + (" …" if len(d["thieu"]) > 8 else ""),
                                                        d.get("lenh_nap") or LENH_XEM_DOI_CHIEU))
            _in_khop_phu(d, "  có trong EndNote qua DOI", ra)
        if d.get("danh_muc_do_duoc") is not False and d.get("ly_do_danh_muc"):
            ra("  ⚠ %s" % d["ly_do_danh_muc"])
        dong = dong_nhom(d.get("nhom"))
        if dong:
            ra("  " + dong)
    ra("Cần bác sĩ kiểm chứng.")


def dong_nhom(n: dict | None) -> str:
    """MỘT dòng về nhóm EndNote của đề tài (dùng chung cho bảng CLI và vault). Ảnh chụp cũ chưa có khoá ⇒ ""."""
    if not isinstance(n, dict):
        return ""
    ten = "«%s»" % n.get("ten", "")
    if not n.get("do_duoc"):
        return "⚪ Nhóm EndNote %s: không đo được — %s" % (ten, n.get("ly_do") or "không rõ")
    if n.get("co_nhom") is False:
        return "🟡 Nhóm EndNote %s: CHƯA có trong thư viện (%d TLTK có bản ghi nằm ngoài nhóm)" % (
            ten, len(n.get("thieu_khoi_nhom") or []))
    phan = ["%d bản ghi" % int(n.get("so_ban_ghi") or 0)]
    if n.get("so_thua"):
        phan.append("%d KHÔNG còn là TLTK hiện hành (rec %s%s)" % (
            n["so_thua"], ", ".join(str(b["rec"]) for b in (n.get("thua") or [])[:12]),
            " …" if int(n["so_thua"]) > 12 else ""))
    if n.get("thieu_khoi_nhom"):
        phan.append("%d TLTK nằm ngoài nhóm (%s)" % (len(n["thieu_khoi_nhom"]), ", ".join(n["thieu_khoi_nhom"][:6])))
    dau = "🟡" if (n.get("so_thua") or n.get("thieu_khoi_nhom")) else "🟢"
    return "%s Nhóm EndNote %s: %s" % (dau, ten, " · ".join(phan))


def so_tung_van_de(anh: dict, bay_gio: dt.datetime) -> None:
    """Lập sổ độ phủ TỪNG VẤN ĐỀ ngay sau khi đối chiếu (23/12/2026): lượt tuần và lượt tháng gõ cùng một lệnh nên cùng một phép đo.
    Sổ hỏng không làm hỏng phép đối chiếu: in ⚪ và đi tiếp. Gốc dữ liệu lấy theo chỗ ghi ảnh chụp."""
    try:
        _nap("_sdp_dcbn", "so_do_phu_van_de.py").chay(TEP_ANH_CHUP.parents[1], bay_gio, anh, ghi=True)
    except Exception as e:  # noqa: BLE001
        print("TỪNG VẤN ĐỀ: ⚪ KHÔNG ĐO ĐƯỢC — %s: %s" % (type(e).__name__, str(e)[:160]))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đối chiếu ba nơi: hệ chứng cứ/nghiên cứu ↔ EndNote ↔ Obsidian (chỉ đọc)")
    ap.add_argument("--ghi", action="store_true", help="ghi ảnh chụp state/doi-chieu-ba-noi.json (chỉ khi đổi hoặc ≥ 6 giờ)")
    ap.add_argument("--kiem", action="store_true", help="mã 1 khi ảnh chụp thiếu/cũ/lệch dữ liệu; mã 0 khi chưa bật")
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ghi ở nền")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--im", action="store_true", help="không in bảng")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    bay_gio = dt.datetime.now().astimezone()
    try:
        if a.phong_nen:
            print("đã phóng ở nền" if phong_nen() else "không phóng (lượt khác đang chạy hoặc không tạo được khoá)")
            return 0
        if a.kiem:
            sk = _nap("_sk_dcbn", "endnote_suc_khoe.py")
            tv = sk.thu_vien_cau_hinh()
            anh = doc_anh_chup()
            if anh is None and tv is None:
                return 0                     # chưa bật EndNote và chưa từng đo ⇒ im lặng (không phải lỗi)
            cu, ly_do = can_lam_moi(anh, dau_van(REPO, tv), bay_gio)
            if cu:
                print("ảnh chụp đối chiếu ba nơi cần làm mới: %s" % ly_do)
            return 1 if cu else 0
        if a.ghi:
            sk = _nap("_sk_dcbn", "endnote_suc_khoe.py")
            kq = ghi_theo_su_kien(TEP_ANH_CHUP, bay_gio, chup_fn=lambda: chup(bay_gio=bay_gio),
                                  dau_van_fn=lambda: dau_van(REPO, sk.thu_vien_cau_hinh()), phong_fn=phong_obsidian)
            anh, da_ghi = kq["anh"], kq["da_ghi"]
            if not a.im:
                print("đã ghi %s" % TEP_ANH_CHUP if da_ghi else "không đổi — giữ ảnh chụp cũ")
                if kq["do_lai"]:
                    print("  (dữ liệu đổi trong lúc đo — đã đo lại một lần)")
                if kq["phong"]:
                    print("  nội dung đổi — đã phóng làm mới Obsidian ở nền")
        else:
            anh = chup(bay_gio=bay_gio)
        if a.json:
            print(json.dumps(anh, ensure_ascii=False, indent=1))
        elif not a.im:
            in_bang(anh)
            if a.ghi and not a.trong_nen:
                so_tung_van_de(anh, bay_gio)
        return 0
    finally:
        if a.trong_nen:
            nha_khoa()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
