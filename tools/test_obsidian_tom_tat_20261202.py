"""Chốt lớp «Tóm tắt chứng cứ tiếng Việt» của vault Obsidian (tools/obsidian_tom_tat.py + nối vào xuat_obsidian.py) — 02/12/2026.

Bác sĩ 02/12/2026: «Trích dẫn áp dụng cho thực hành lâm sàng đã có bản toàn văn tiếng việt một cách chi tiết chưa được đồng bộ
đúng». Đo cùng ngày: 294/311 nguồn «Áp dụng» có bản tóm tắt gắn đúng EndNote nhưng 0/311 hiện trong vault.

Chốt HÀNH VI (không khớp chuỗi mã nguồn):
- ĐỦ CHỮ: mọi lá dữ liệu bản Word in ra đều có trong bản Markdown, sau cùng quy ước `trinh_bay_vi` (và, khi có python-docx, so
  thẳng từng đoạn/ô của bản Word dựng từ CÙNG dữ liệu);
- ĐÚNG THỨ TỰ mục như bản Word (RCT 11 mục; nguyên tắc 10 mục) và số mục GRADE trong lời «CẦN BÁC SĨ KIỂM CHỨNG»;
- CHỮ AN TOÀN: `[[`, `#tag`, `$`, `%%`, `<b>`, `|`, `==`, `~~` trong dữ liệu không thành liên kết/tag/công thức/HTML/vỡ bảng;
- bài ĐÃ RÚT/QUAN NGẠI ⇒ ẩn nội dung; kho không đo được ⇒ «khong-do-duoc», không phải «chưa có»;
- lần trước có tóm tắt mà lượt này không đọc được kho ⇒ KHÔNG ghi (khỏi xoá tóm tắt khỏi vault);
- kho đổi ⇒ `--kiem` báo cũ; không đo được ⇒ không báo cũ.
"""
from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("xuat_obsidian_tt_dut", REPO / "tools" / "xuat_obsidian.py")
X = importlib.util.module_from_spec(_spec)
sys.modules["xuat_obsidian_tt_dut"] = X
_spec.loader.exec_module(X)
T = X.TT
W = T.W

HOM_NAY = dt.date(2026, 12, 2)
BAY_GIO = dt.datetime(2026, 12, 2, 12, 0, 0)


# ───────────────────────────── dữ liệu giả ─────────────────────────────
def tt_rct(pmid="111") -> dict:
    return {
        "phien_ban_khuon": 2, "khoa": "PMID-%s" % pmid, "pmid": pmid, "doi": "10.1000/thu.%s" % pmid,
        "loai_thiet_ke": "rct", "thiet_ke_mo_ta": "Thử nghiệm ngẫu nhiên mù đôi đa trung tâm",
        "linh_vuc": "Tim mạch — suy tim",
        "cau_hoi_lam_sang": {"loai": "điều trị", "P": "Suy tim EF ≤ 35%", "I": "Thuốc A 10 mg", "C": "Giả dược", "O": "Tử vong"},
        "ket_luan_thuc_hanh": ["Thêm thuốc A giảm [!tử vong!] với HR 0.66 (0.54–0.81)", "[+Lợi ích rõ+] ở người **NYHA III–IV**"],
        "boi_canh": {"dia_diem": "18 quốc gia", "thoi_gian": "1995–1998", "dang_ky": "không khai", "tai_tro": "Hãng X",
                     "xung_dot_loi_ich": "Có — tác giả nhận phí"},
        "doi_tuong": {"tieu_chuan_chon": ["NYHA III–IV", "EF ≤ 35%"], "tieu_chuan_loai": ["Nhịp tim < 60"], "co_mau": "2647",
                      "dac_diem_nen": "Tuổi trung bình 61; 80% nam"},
        "can_thiep_so_sanh": {"can_thiep": "Thuốc A 1.25→10 mg/ngày", "so_sanh": "Giả dược", "dong_tri_lieu": "Lợi tiểu + ACEi"},
        "ket_cuc": {"chinh": "Tử vong mọi nguyên nhân", "phu": ["Nhập viện", "Đột tử"], "theo_doi": "1.3 năm"},
        "phan_tich": "Theo ý định điều trị; mô hình Cox; [ngoài bài: số liệu từ bảng phụ]",
        "ket_qua": [{"ket_cuc": "Tử vong mọi nguyên nhân", "chinh": True, "nhom_can_thiep": "156/1327 (11.8%)",
                     "nhom_so_sanh": "228/1320 (17.3%)", "hieu_ung": "HR 0.66", "ktc95": "0.54–0.81", "p": "<0.0001",
                     "tuyet_doi": "ARR 5.5%", "nnt": "18", "may_tinh": ["tuyet_doi", "nnt"], "trang": 3},
                    {"ket_cuc": "Đột tử", "chinh": False, "nhom_can_thiep": "48", "nhom_so_sanh": "83", "hieu_ung": "HR 0.56",
                     "ktc95": "0.39–0.80", "p": "0.0011", "tuyet_doi": "", "nnt": "", "may_tinh": [], "trang": 4}],
        "tac_hai": [{"ket_cuc": "Nhịp chậm phải nhập viện", "chinh": False, "nhom_can_thiep": "14", "nhom_so_sanh": "2",
                     "hieu_ung": "", "ktc95": "", "p": "", "tuyet_doi": "", "nnt": "", "may_tinh": [], "trang": 5,
                     "danh_gia": "bat_loi"}],
        "tac_hai_ghi_chu": "Ngừng thuốc 15% mỗi nhóm",
        "phan_nhom": ["Lợi ích đồng nhất theo tuổi (p tương tác 0.4)"],
        "khuyen_cao": [],
        "nguy_co_sai_lech": {"cong_cu": "RoB 2", "mien": [
            {"ten": "Quy trình ngẫu nhiên hoá", "danh_gia": "thấp", "ly_do": "Phân bổ tập trung", "trang": 2},
            {"ten": "Thiếu dữ liệu kết cục", "danh_gia": "một số lo ngại", "ly_do": "Không nêu số mất theo dõi", "trang": 3}],
            "tong_the": "nguy cơ thấp"},
        "grade_de_xuat": [{"ket_cuc": "Tử vong mọi nguyên nhân", "muc": "cao", "ly_do": "Không hạ miền nào"}],
        "kha_nang_ap_dung": {"tuong_dong": "Người bệnh HFrEF ngoại trú", "khac_biet": "Quần thể trẻ hơn",
                             "trien_khai_viet_nam": "Thuốc có trong danh mục BHYT"},
        "goi_y_ap_dung": {"nen_lam": ["Khởi 1.25 mg, tăng dần"], "khong_nen": ["Không dùng khi NYHA IV mất bù"],
                          "dieu_kien": ["Nhịp tim ≥ 60"], "theo_doi": ["Mạch, huyết áp mỗi 2 tuần"]},
        "diem_manh": ["Mù đôi, kết cục cứng"], "han_che": ["Dừng sớm"],
        "diem_nhan": {"thong_tin": "RCT CIBIS-II", "pico": "Thuốc A so với giả dược", "phuong_phap": "Phân bổ tập trung",
                      "ket_qua": "Giảm tử vong 34%", "tac_hai": "Nhịp chậm nhiều hơn", "nguy_co_sai_lech": "Thấp 4/5 miền",
                      "grade": "Cao cho tử vong", "ap_dung_vn": "Khớp người bệnh ngoại trú", "goi_y": "Khởi liều thấp",
                      "manh_han_che": "Mạnh: mù đôi; hạn chế: dừng sớm"},
        "can_xac_nhan": ["[CẦN bác sĩ xác nhận giá thuốc BHYT]"],
        "nguoi_soan": "Claude (máy) — đề xuất, chưa qua bác sĩ",
        "trich_nguyen_van": ["câu tiếng Anh không in (bản Word cũng không in)"],
    }


def tt_guideline(pmid="333") -> dict:
    t = tt_rct(pmid)
    t.update({"loai_thiet_ke": "guideline", "thiet_ke_mo_ta": "Hướng dẫn thực hành của hội X",
              "phan_tich": "GRADE; hội đồng 20 chuyên gia", "doi_tuong": {"dac_diem_nen": "Người lớn ngoại trú"},
              "khuyen_cao": [{"noi_dung": "Nên dùng thuốc A cho HFrEF", "luc_khuyen_cao": "Strong Recommendation",
                              "muc_chung_cu": "Quality of evidence: high", "trang": 7, "lien_quan_dashboard": True},
                             {"noi_dung": "Cân nhắc thuốc B", "luc_khuyen_cao": "Weak", "muc_chung_cu": "Low", "trang": 8}],
              "nguy_co_sai_lech": {"cong_cu": "AGREE II", "mien": [{"ten": "Tính chặt chẽ", "danh_gia": "cao", "ly_do": "Tốt",
                                                                    "trang": 1}], "tong_the": "chất lượng cao"}})
    for k in ("ket_qua", "tac_hai", "tac_hai_ghi_chu", "phan_nhom", "can_thiep_so_sanh", "ket_cuc"):
        t.pop(k, None)
    return t


def ban(tt: dict, tmp: Path | None = None, pdf: bool = False) -> "T.BanTomTat":
    p = (tmp or Path("/khong-co")) / ("%s.json" % tt["khoa"])
    return T.BanTomTat(khoa=tt["khoa"], tt=tt, tep_json=p, sha="0123456789abcdef",
                       pdf=(tmp / (tt["khoa"] + "_TomTatChungCu.pdf")) if (pdf and tmp) else None)


def tron(lines: list[str]) -> str:
    return re.sub(r"\s+", " ", T.van_ban_tron("\n".join(lines)))


def la_word_in(tt: dict) -> list[str]:
    """Đặc tả ĐỘC LẬP: các lá dữ liệu mà bản Word (`dung_word`) in ra, theo từng loại thiết kế."""
    gl = tt["loai_thiet_ke"] in ("guideline", "nhan_thuoc")
    la = list(tt["ket_luan_thuc_hanh"])
    for k in ("nen_lam", "khong_nen", "dieu_kien", "theo_doi"):
        la += tt["goi_y_ap_dung"].get(k) or []
    dn = tt["diem_nhan"]
    la += [dn[k] for k in ("goi_y", "thong_tin", "pico", "phuong_phap", "ket_qua", "nguy_co_sai_lech", "grade", "ap_dung_vn",
                           "manh_han_che")] + ([] if gl else [dn["tac_hai"]])
    la += [tt["thiet_ke_mo_ta"], tt["linh_vuc"]] + [tt["boi_canh"][k] for k in ("dia_diem", "thoi_gian", "dang_ky", "tai_tro",
                                                                                 "xung_dot_loi_ich")]
    la += [tt["cau_hoi_lam_sang"][k] for k in ("loai", "P", "I", "C", "O")]
    la += [tt["phan_tich"]]
    if gl:
        la += [tt["doi_tuong"]["dac_diem_nen"]]
        for kc in tt["khuyen_cao"]:
            la += [kc["noi_dung"], kc["luc_khuyen_cao"], kc["muc_chung_cu"]]
    else:
        d = tt["doi_tuong"]
        la += [d["co_mau"], d["dac_diem_nen"]] + d["tieu_chuan_chon"] + d["tieu_chuan_loai"]
        la += list(tt["can_thiep_so_sanh"].values()) + [tt["ket_cuc"]["chinh"], tt["ket_cuc"]["theo_doi"]] + tt["ket_cuc"]["phu"]
        for h in tt["ket_qua"] + tt["tac_hai"]:
            la += [h[k] for k in ("ket_cuc", "nhom_can_thiep", "nhom_so_sanh", "hieu_ung", "ktc95", "p", "tuyet_doi", "nnt") if h[k]]
        la += [tt["tac_hai_ghi_chu"]] + tt["phan_nhom"]
    for m in tt["nguy_co_sai_lech"]["mien"]:
        la += [m["ten"], m["ly_do"]]
    la += [tt["nguy_co_sai_lech"]["tong_the"]]
    for g in tt["grade_de_xuat"]:
        la += [g["ket_cuc"], g["ly_do"]]
    la += list(tt["kha_nang_ap_dung"].values()) + tt["diem_manh"] + tt["han_che"] + tt["can_xac_nhan"] + [tt["nguoi_soan"]]
    return la


# ───────────────────────────── đủ chữ · đúng thứ tự ─────────────────────────────
@pytest.mark.parametrize("ham", [tt_rct, tt_guideline])
def test_moi_la_word_in_ra_deu_co_trong_markdown(ham):
    tt = ham()
    chu = tron(T.than_tom_tat(ban(tt), vi_tri=None, nhan_rut="chưa kiểm"))
    thieu = [x for x in la_word_in(tt) if re.sub(r"\s+", " ", T.chu_word(x)) not in chu]
    assert not thieu, "bản Markdown làm rơi chữ của bản tóm tắt: %s" % thieu[:5]


def test_bang_so_trong_vault_toi_da_7_cot_va_van_du_nnt():
    """22/12/2026: bảng kết quả 8 cột không vừa cột đọc của Obsidian (280 bảng ở vault thử) ⇒ NNT/NNH nằm cùng ô với chênh lệch tuyệt đối."""
    v = "\n".join(T.than_tom_tat(ban(tt_rct()), vi_tri=None, nhan_rut="chưa kiểm"))
    hang = [re.split(r"(?<!\\)\|", x)[1:-1] for x in v.splitlines() if x.startswith("|")]
    assert hang and max(map(len, hang)) <= 7
    assert "Tuyệt đối · NNT/NNH" in v and any("ARR 5,5%" in x and "NNT/NNH 18" in x for h in hang for x in h)


def test_trinh_bay_tieng_viet_nhu_ban_word():
    """Số thập phân dấu phẩy («HR 0,66»), nghìn dấu chấm; chữ «0.66» kiểu Anh không còn ở chữ đọc được."""
    chu = tron(T.than_tom_tat(ban(tt_rct())))
    assert "HR 0,66 (0,54–0,81)" in chu and "HR 0.66" not in chu


def _tieu_de(lines: list[str]) -> list[str]:
    return [T.van_ban_tron(x[4:]) for x in lines if x.startswith("### ")]


def test_thu_tu_muc_rct_dung_11_muc_nhu_ban_word():
    td = _tieu_de(T.than_tom_tat(ban(tt_rct())))
    assert td == ["1. Kết luận cho thực hành", "2. Áp dụng nhanh tại phòng khám", "3. Thông tin trích dẫn",
                  "4. Câu hỏi lâm sàng (PICO)", "5. Phương pháp", "6. Kết quả", "7. Tác hại và an toàn",
                  "8. Thẩm định nguy cơ sai lệch — RoB 2", "9. Mức chắc chắn của chứng cứ (GRADE)",
                  "10. Khả năng áp dụng cho người bệnh ngoại trú Việt Nam", "11. Điểm mạnh và hạn chế", "Lưu ý"]
    assert "GRADE ở mục 9 do máy" in tron(T.than_tom_tat(ban(tt_rct())))


def test_thu_tu_muc_nguyen_tac_10_muc_agree_la_chat_luong_phuong_phap():
    td = _tieu_de(T.than_tom_tat(ban(tt_guideline())))
    assert td[4:6] == ["5. Phạm vi và phương pháp xây dựng", "6. Các khuyến cáo (phân hạng NGUYÊN BẢN của nguồn)"]
    assert td[6] == "7. Thẩm định chất lượng phương pháp — AGREE II" and td[7] == "8. Mức chắc chắn của chứng cứ (GRADE)"
    assert len(td) == 11 and td[-1] == "Lưu ý"
    assert "GRADE ở mục 8 do máy" in tron(T.than_tom_tat(ban(tt_guideline())))


def test_so_voi_ban_word_dung_tu_cung_du_lieu():
    """So thẳng bản Word thật (python-docx) dựng từ CÙNG dữ liệu: mọi đoạn/ô (trừ phần lấy từ ngữ cảnh EndNote/dashboard) có trong
    Markdown, và tiêu đề mục khớp từng chữ, đúng thứ tự."""
    pytest.importorskip("docx")
    for tt in (tt_rct(), tt_guideline()):
        nc = {"ban_ghi": {"tieu_de": "Bài thử", "tac_gia": "A", "tap_chi": "J", "nam": "1999", "pmid": tt["pmid"], "rec": 1},
              "pdf": {"tep": "x.pdf", "so_trang": 3, "sha256": "ab" * 32},
              "rut_bai": {"trang_thai": "khong_thay_rut", "luc": "2026-11-08", "nguon": "pubmed"}}
        doc = W.dung_word(copy.deepcopy(tt), nc)
        md = T.than_tom_tat(ban(tt))
        chu = tron(md)
        tieu_word = [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]
        assert tieu_word == _tieu_de(md)[:-1], "tiêu đề mục lệch bản Word"
        doan = [p.text for p in doc.paragraphs[5:]]
        for t in doc.tables:
            for r in t.rows:
                for c in r.cells:
                    doan.extend(p.text for p in c.paragraphs)
        bo = re.compile(r"^(Nguồn của bản tóm tắt|Tệp toàn văn|x\.pdf|Bản ghi EndNote|recNum|Người soạn$|Ngày dựng|\d{2}/\d{2}/\d{4}|"
                        r"Khuôn$|phiên bản|Không thấy thông báo rút|Không chứa thông tin|† Số do MÁY|Nền đỏ =|Lưu ý$)")
        thieu = []
        for x in doan:
            x = re.sub(r"\s+", " ", x).strip()
            x = re.sub(r"^(ĐIỂM NHẤN( CHO THỰC HÀNH)?|CẦN BÁC SĨ KIỂM CHỨNG):\s*", "", x)
            x = re.sub(r"^(•|\d+\.)\s+", "", x)
            if x and x != "—" and not bo.match(x) and x not in chu:
                thieu.append(x)
        assert not thieu, "%s: chữ bản Word không có trong Markdown: %s" % (tt["khoa"], thieu[:5])


# ───────────────────────────── chữ an toàn · dấu nhấn ─────────────────────────────
NGUY_HIEM = "Xem [[Giả mạo]] #ESC $5 và $10 %%ẩn%% <b>đậm</b> a|b ==sáng== ~~gạch~~ x*y_z `mã` \\ cuối"


def test_chu_du_lieu_khong_thanh_lien_ket_tag_cong_thuc_html():
    md = T.viet(NGUY_HIEM)
    assert "[[" not in md.replace("\\[\\[", "") and "<b>" not in md and "#ESC" not in md.replace("\\#ESC", "")
    assert "$5" not in md.replace("\\$5", "") and "%%" not in md and "==" not in md and "~~" not in md
    assert "|" not in md.replace("\\|", "")
    assert T.van_ban_tron(md) == W.trinh_bay_vi(NGUY_HIEM), "đọc ra phải giữ NGUYÊN từng ký tự"


def test_o_bang_co_gach_dung_khong_vo_bang():
    tt = tt_rct()
    tt["boi_canh"]["tai_tro"] = "Hãng A | Hãng B"
    dong = next(x for x in T.than_tom_tat(ban(tt)) if x.startswith("| ") and "Tài trợ" in x)
    assert len(re.findall(r"(?<!\\)\|", dong)) == 3, "gạch đứng trong dữ liệu tách thêm cột: %s" % dong
    assert "Hãng A \\| Hãng B" in dong


def test_dau_nhan_mau_nhu_ban_word():
    md = T.viet("A [!nguy hiểm!] B [+lợi+] C [CẦN tra giá] D [ngoài bài: số X] E **đậm**")
    assert '<span style="color:var(--color-red)">**nguy hiểm**</span>' in md
    assert '<span style="color:var(--color-green)">**lợi**</span>' in md
    assert '<span style="color:var(--color-orange)">**\\[CẦN tra giá\\]**</span>' in md
    assert '<span style="color:var(--text-muted)">*\\[ngoài bài: số X\\]*</span>' in md
    assert " E **đậm**" in md
    assert T.van_ban_tron(md) == "A nguy hiểm B lợi C [CẦN tra giá] D [ngoài bài: số X] E đậm"


def test_tac_hai_gan_dau_theo_danh_gia_va_ket_cuc_chinh_in_dam():
    md = "\n".join(T.than_tom_tat(ban(tt_rct())))
    assert "🔴 Nhịp chậm phải nhập viện" in T.van_ban_tron(md)
    assert "**Tử vong mọi nguyên nhân (CHÍNH)**" in md
    assert "11,8% †" not in md and "ARR 5,5% †" in T.van_ban_tron(md), "dấu † chỉ ở trường máy tính"


# ───────────────────────────── kho ─────────────────────────────
def tao_kho(tmp: Path, ds: list[dict], pdf_cho=()) -> Path:
    tm = tmp / "TomTatChungCu"
    (tm / "_nguon").mkdir(parents=True, exist_ok=True)
    for tt in ds:
        (tm / "_nguon" / ("%s.json" % tt["khoa"])).write_text(json.dumps(tt, ensure_ascii=False), encoding="utf-8")
    for k in pdf_cho:
        (tm / ("%s_TomTatChungCu.pdf" % k)).write_bytes(b"%PDF-1.4 thu")
    return tm


def test_nap_kho_uu_tien_khoa_pmid_bao_trung_va_hong(tmp_path):
    rec = tt_rct("111")
    rec["khoa"] = "REC-5"
    doi_only = tt_rct("")
    doi_only.update({"khoa": "REC-6", "pmid": "", "doi": "10.1000/CHI.DOI"})
    tm = tao_kho(tmp_path, [tt_rct("111"), rec, doi_only], pdf_cho=["PMID-111"])
    (tm / "_nguon" / "PMID-9.json").write_text("{hỏng", encoding="utf-8")
    kho = T.nap_kho(tm)
    assert kho.do_duoc and kho.so_tep == 4
    assert kho.tra("111", "").khoa == "PMID-111" and kho.tra("111", "").pdf is not None
    assert any("trùng định danh 111" in x for x in kho.trung)
    assert kho.tra("", "10.1000/chi.doi").khoa == "REC-6", "DOI so không phân biệt hoa thường"
    assert any(x.startswith("PMID-9.json") for x in kho.hong)
    assert kho.tra("999", "") is None


def test_nap_kho_khong_do_duoc_khac_kho_rong(tmp_path):
    assert not T.nap_kho(None).do_duoc
    k = T.nap_kho(tmp_path / "khong-co")
    assert not k.do_duoc and "không thấy" in k.loi


def test_van_tay_doi_khi_json_doi_hoac_them_pdf_none_khi_khong_do_duoc(tmp_path):
    tm = tao_kho(tmp_path, [tt_rct("111")])
    a = T.van_tay(tm)
    assert a and a == T.van_tay(tm)
    p = tm / "_nguon" / "PMID-111.json"
    p.write_text(p.read_text(encoding="utf-8") + " ", encoding="utf-8")
    b = T.van_tay(tm)
    assert b != a
    (tm / "PMID-111_TomTatChungCu.pdf").write_bytes(b"x")
    assert T.van_tay(tm) != b
    assert T.van_tay(None) is None and T.van_tay(tmp_path / "khong-co") is None


def test_thu_muc_mac_dinh_duoi_pytest_khong_doc_thu_vien_that(monkeypatch, tmp_path):
    monkeypatch.delenv(T.BIEN_THU_MUC, raising=False)
    assert T.thu_muc_mac_dinh() is None
    monkeypatch.setenv(T.BIEN_THU_MUC, "")
    assert T.thu_muc_mac_dinh() is None
    monkeypatch.setenv(T.BIEN_THU_MUC, str(tmp_path))
    assert T.thu_muc_mac_dinh() == tmp_path


# ───────────────────────────── nối vào hồ sơ nguồn ─────────────────────────────
def hub(pmid="111", dec="apply", rut="chua-kiem-rut-bai"):
    h = X.HoSoHub(loai="PMID", gia_tri=pmid, pmid=pmid, doi="", rut=rut)
    h.dong = [{"slug": "A", "title": "Mục A", "source": "S", "year": "2026", "grade": "high", "dec": dec, "grade_source": "GRADE",
               "lc": "A", "cur": True, "q": "Câu hỏi A"}]
    return h


def fm(van: str) -> dict:
    dau = van.split("\n---\n", 1)[0].split("---\n", 1)[1]
    return {d.split(": ", 1)[0]: json.loads(d.split(": ", 1)[1]) for d in dau.splitlines() if ": " in d}


def test_hub_co_tom_tat_day_du_va_hop_dau_trang(tmp_path):
    kho = T.nap_kho(tao_kho(tmp_path, [tt_rct("111")], pdf_cho=["PMID-111"]))
    van = X.render_hub(hub(), kho_tom_tat=kho)
    assert fm(van)["tom_tat_tieng_viet"] == "co" and fm(van)["co_ap_dung"] is True
    assert "ebm/tom-tat-tieng-viet" in fm(van)["tags"]
    assert "> [!abstract] Tóm tắt chứng cứ tiếng Việt — có bản đầy đủ" in van
    assert "[[#Tóm tắt chứng cứ tiếng Việt|" in van and "\n## Tóm tắt chứng cứ tiếng Việt\n" in van
    assert "](file://" in van and "PMID-111_TomTatChungCu.pdf" in van
    assert van.index("> [!abstract]") < van.index("## Được trích trong") < van.index("\n## Tóm tắt chứng cứ tiếng Việt\n")
    assert "**ÁP DỤNG** — «Mục A» · [[A]] · mức chứng cứ trên dashboard: cao" in van, "dòng «bài là nguồn của khuyến cáo»"


def test_hub_da_rut_an_noi_dung_tom_tat(tmp_path):
    kho = T.nap_kho(tao_kho(tmp_path, [tt_rct("111")]))
    for rut in ("da-rut", "quan-ngai"):
        van = X.render_hub(hub(rut=rut), kho_tom_tat=kho)
        assert "Bản tóm tắt tiếng Việt bị ẨN" in van and "\n## Tóm tắt chứng cứ tiếng Việt\n" not in van
        assert "Lợi ích rõ" not in van and "Khởi 1" not in van, "nội dung tóm tắt của bài đã rút lọt ra"


def test_hub_ap_dung_chua_co_tom_tat_lo_khoang_ho_con_khong_ap_dung_thi_im(tmp_path):
    kho = T.nap_kho(tao_kho(tmp_path, [tt_rct("999")]))
    van = X.render_hub(hub("111", "apply"), kho_tom_tat=kho)
    assert fm(van)["tom_tat_tieng_viet"] == "chua-co" and "[!todo] Chưa có bản tóm tắt chứng cứ tiếng Việt" in van
    van2 = X.render_hub(hub("111", "consider"), kho_tom_tat=kho)
    assert fm(van2)["tom_tat_tieng_viet"] == "chua-co" and "[!todo]" not in van2


def test_hub_kho_khong_do_duoc_khong_goi_la_chua_co():
    for kho in (None, T.KhoTomTat()):
        van = X.render_hub(hub(), kho_tom_tat=kho)
        assert fm(van)["tom_tat_tieng_viet"] == "khong-do-duoc"
        assert "[!todo]" not in van and "Tóm tắt chứng cứ tiếng Việt" not in van


# ───────────────────────────── lượt sinh thật ─────────────────────────────
def muc(pmid, dec):
    return {"id": "X", "title": "Mục %s" % pmid, "source": "Nguồn", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
            "population": "Người lớn", "gradeSource": "GRADE", "gradeLevel": "high", "decision": dec, "action": "Hành động",
            "references": ["TL"], "pmid": pmid}


def dash(items):
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": "Câu hỏi", "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": "2026-11-20"},
            "summary": {"conclusion": "KL", "doNow": ["A"], "dontDo": ["B"], "redFlags": ["C"]}, "items": items}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


def cong_ok(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


def args(vault, goc, **kw):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


@pytest.fixture
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_A_20261120.html").write_text(
        dash([muc("111", "apply"), muc("222", "apply"), muc("333", "consider")]), encoding="utf-8")
    tm = tao_kho(tmp_path / "endnote", [tt_rct("111"), tt_guideline("333")], pdf_cho=["PMID-111"])
    monkeypatch.setenv(T.BIEN_THU_MUC, str(tm))
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    return goc, vault, tm


def test_luot_sinh_dua_tom_tat_vao_vault_va_ghi_manifest(moi_truong, capsys):
    goc, vault, tm = moi_truong
    assert X.chay(args(vault, goc, ap_dung=True), BAY_GIO, cong_ok) == 0
    bc = vault / X.THU_MUC_BANG_CHUNG
    a, b, c = ((bc / ("PMID %s.md" % p)).read_text(encoding="utf-8") for p in ("111", "222", "333"))
    assert "\n## Tóm tắt chứng cứ tiếng Việt\n" in a and fm(a)["tom_tat_tieng_viet"] == "co"
    assert "[!todo] Chưa có bản tóm tắt" in b and fm(b)["tom_tat_tieng_viet"] == "chua-co"
    assert "6. Các khuyến cáo (phân hạng nguyên bản của nguồn)" in c   # qua cửa ra chuẩn 06/12
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    assert mf["tom_tat"] == {"van_tay": T.van_tay(tm), "so": 2}
    out = capsys.readouterr().out
    assert "Tóm tắt tiếng Việt: 2 hồ sơ nguồn có bản đầy đủ · 1 nguồn «Áp dụng» CHƯA có" in out
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")


def test_kho_doi_thi_kiem_bao_cu_khong_do_duoc_thi_khong(moi_truong, monkeypatch):
    goc, vault, tm = moi_truong
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    (tm / "PMID-333_TomTatChungCu.pdf").write_bytes(b"%PDF moi")
    cu, ly_do = X.da_cu(vault, goc, BAY_GIO)
    assert cu and "tóm tắt chứng cứ tiếng Việt" in ly_do
    monkeypatch.setenv(T.BIEN_THU_MUC, "")
    assert X.da_cu(vault, goc, BAY_GIO) == (False, ""), "không đo được kho ≠ kho đổi"


def test_lan_truoc_co_tom_tat_ma_kho_khong_doc_duoc_thi_khong_ghi(moi_truong, monkeypatch, capsys):
    goc, vault, tm = moi_truong
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    p = vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md"
    truoc = p.read_bytes()
    monkeypatch.setenv(T.BIEN_THU_MUC, str(tm.parent / "khong-co"))
    (goc / "EBM-Dashboards" / "WebDashboard_A_20261120.html").write_text(
        dash([muc("111", "apply"), muc("222", "consider"), muc("333", "consider")]), encoding="utf-8")
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 3
    assert p.read_bytes() == truoc, "kho không đọc được mà vẫn ghi ⇒ tóm tắt bị xoá khỏi vault"
    assert "KHÔNG ghi để khỏi xoá tóm tắt" in capsys.readouterr().err


def test_dem_tom_tat_dem_tren_ho_so_vua_dung(tmp_path):
    kho = T.nap_kho(tao_kho(tmp_path, [tt_rct("111"), tt_rct("444")]))
    ban_moi = {X.THU_MUC_BANG_CHUNG + "/PMID 111.md": X.render_hub(hub("111"), kho_tom_tat=kho),
               X.THU_MUC_BANG_CHUNG + "/PMID 444.md": X.render_hub(hub("444", rut="da-rut"), kho_tom_tat=kho),
               X.THU_MUC_BANG_CHUNG + "/PMID 222.md": X.render_hub(hub("222"), kho_tom_tat=kho),
               X.THU_MUC_BANG_CHUNG + "/PMID 555.md": X.render_hub(hub("555", "consider"), kho_tom_tat=kho),
               X.THU_MUC_CHU_DE + "/A.md": 'x\ntom_tat_tieng_viet: "co"\n'}
    assert X.dem_tom_tat(ban_moi) == {"co": 2, "hien": 1, "ap_dung_chua_co": 1}
