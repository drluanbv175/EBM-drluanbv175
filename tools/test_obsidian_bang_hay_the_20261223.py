"""Chốt «bảng hay thẻ» của vault Obsidian (23/12/2026).

Bác sĩ 23/12/2026, kèm ảnh một bảng bảy cột mỗi cột vài chữ: «Trình bày trong Obsidian không phù hợp chút nào;Hãy kiểm tra toàn diện đảm
bảo cách trình bày phù hợp nhất,khoa học nhất». Ước tính trên vault thật trước khi sửa: 7.655 trên 15.227 bảng quá khổ đọc.

Mỗi chốt kiểm HÀNH VI của `obsidian_trinh_bay.py` và của cửa ra `xuat_obsidian.dung_ban_sao`:
  • phép đo «quá khổ» khớp chiều cao hàng đo trong Obsidian 1.15.1 (khổ đọc 700 px);
  • đổi bảng thành thẻ không rơi chữ nào, không gãy liên kết nào, chạy lần hai không đổi gì;
  • bảng vừa khổ, khối mã, phần đầu YAML giữ nguyên từng byte;
  • cả bản sao sinh từ dữ liệu giả không còn bảng quá khổ; cảnh báo nguồn rút đứng TRƯỚC mức chứng cứ trong thẻ khuyến cáo.
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


T = _nap("obsidian_trinh_bay_test_1223", "obsidian_trinh_bay.py")
CAU = "Ở người bệnh cao tuổi có bệnh thận mạn, thuốc làm giảm nhập viện vì suy tim nhưng làm tăng kali máu, nên phải kiểm tra lại sau bốn tuần"


def _bang(dau, hang):
    return "\n".join(["| " + " | ".join(dau) + " |", "|" + "---|" * len(dau)] + ["| " + " | ".join(h) + " |" for h in hang])


def _tu(s: str) -> list:
    """Các chữ người đọc thấy, bỏ dấu Markdown; đích của liên kết cũng tính để bắt liên kết bị rơi."""
    return sorted(re.findall(r"[^\W_]+", s))


# ───────────────────────────── phép đo ─────────────────────────────
@pytest.mark.parametrize("dau,hang,xau", [
    (["Năm", "Mức chứng cứ", "Số khuyến cáo"], [["2025", "Cao", "12"], ["2026", "Thấp", "3"]], False),
    (["Chủ đề", "Ngày"], [["[[A_B_C_20261222|Suy tim: khởi trị nhanh]]", "22/12/2026"]], False),
    (["#", "Câu hỏi", "Đã biết gì", "Vì sao chưa chắc", "Hiện nên làm gì"], [["1", CAU, CAU, CAU, CAU]], True),
    (["Mục", "Nội dung"], [["Hiệu quả", " ".join([CAU] * 6)]], True),
    (["A", "B", "C"], [], False),
])
def test_qua_kho_theo_cach_doc(dau, hang, xau):
    assert T.qua_kho(dau, hang) is xau


def test_tu_dai_khong_ngat_duoc_thi_tran_ngang():
    ma = "WebDashboard" * 5
    assert T.so_dong_hang(["Mã", "Tệp"], [[ma, ma]])[1] is True and T.qua_kho(["Mã", "Tệp"], [[ma, ma]])
    assert T.so_dong_hang(["Mã", "Tệp"], [["[[%s|Suy tim]]" % ma, "Gút"]])[1] is False, "liên kết tính theo chữ hiển thị"


def test_cot_co_be_ngang_toi_thieu_nen_nhieu_cot_bieu_tuong_van_tran():
    """Ma trận đề tài × cổng mười lăm cột, mỗi ô một biểu tượng: đo 981 px trên khổ đọc 700 px dù chữ rất ít."""
    dau = ["Đề tài", "Khâu"] + ["G%d" % i for i in range(11)] + ["Hồ sơ", "Rút"]
    assert T.so_dong_hang(dau, [["C1a", "G2"] + ["✅"] * 11 + ["9/9", "—"]])[1] is True
    assert T.so_dong_hang(["Cổng", "C1a", "BTM"], [["G%d" % i, "✅ đã khoá", "⏸ chưa làm"] for i in range(11)])[1] is False


def test_duong_dan_khong_ngat_o_gach_cheo_va_lenh_rong_hon_chu():
    dd, chu = "tools/" * 11, "b" * 22                          # 66 chữ không ngắt được + 22 = vừa khít bảng hai cột
    assert T.KHO_DOC - 2 * T.LE_O == 88, "đổi khổ đọc thì chỉnh lại số chữ của phép thử"
    assert T.so_dong_hang(["Lệnh", "Tên"], [[dd, chu]])[1] is False and T.so_dong_hang(["Lệnh", "Tên"], [[dd + "x", chu]])[1] is True
    assert T.so_dong_hang(["Lệnh", "Tên"], [["`%s`" % dd, chu]])[1] is True, "chữ lệnh có lề riêng nên rộng hơn"
    assert T.so_dong_hang(["Lệnh", "Tên"], [[dd.replace("/", "-") + "x", chu]])[1] is False, "ngắt được sau gạch nối"


def test_vai_hang_ca_biet_cao_khong_keo_ca_bang_dai():
    cao, thap = [" ".join([CAU] * 3), "Cao", "2025"], ["Suy tim", "Cao", "2025"]
    dau = ["Vấn đề", "Mức", "Năm"]
    n = T.so_dong_hang(dau, [cao])[0][0]
    assert T.DONG_TOI_DA < n <= T.DONG_CAM, "hàng thử phải nằm giữa hai ngưỡng (đang %d dòng)" % n
    assert not T.qua_kho(dau, [cao] + [thap] * 19) and T.qua_kho(dau, [cao] + [thap] * 5)


# ───────────────────────────── đổi bảng thành thẻ ─────────────────────────────
def test_doi_bang_giu_du_chu_lien_ket_va_chay_lai_khong_doi():
    dau = ["#", "Câu hỏi", "Đã biết gì", "Mức", "Năm", "Đọc tiếp"]
    hang = [[str(i), "Thuốc %d có giúp không?" % i, "• %s. %s<br>• Ý thứ hai của hàng %d" % (CAU, CAU, i), "Thấp", "2025",
             "[[Chu_De_%d\\|Chủ đề %d]], [PMID %d](https://pubmed.ncbi.nlm.nih.gov/%d/)" % (i, i, 100 + i, 100 + i)] for i in range(1, 4)]
    goc = "# Trang\n\nMở đầu.\n" + _bang(dau, hang) + "\n\n## Phần sau\nCuối trang.\n"
    moi = T.doi_bang_qua_kho(goc)
    assert "|---" not in moi and T.so_bang_qua_kho(moi) == 0 and T.so_bang_qua_kho(goc) == 1
    for i, h in enumerate(hang, 1):
        khoi = moi[moi.index("%d. **Thuốc %d" % (i, i)):].split("\n\n")[0]
        assert not set(_tu(" ".join(h).replace("<br>", " "))) - set(_tu(khoi)), "rơi chữ ở hàng %d" % i
        assert "[[Chu_De_%d|Chủ đề %d]]" % (i, i) in khoi, "«\\|» để lại ngoài bảng thì liên kết gãy"
        assert "    - **Đã biết gì:**\n        - Ở người bệnh" in khoi and "\n        - Ý thứ hai của hàng %d" % i in khoi, "gạch «•» giả thành ý con thật"
        assert "    - **Mức:** Thấp · **Năm:** 2025" in khoi, "các ô ngắn gom một dòng"
    assert moi.startswith("# Trang\n\nMở đầu.\n\n1. **") and moi.endswith("\n\n## Phần sau\nCuối trang.\n")
    assert T.doi_bang_qua_kho(moi) == moi, "luỹ đẳng"


def test_bang_vua_kho_khoi_ma_va_yaml_giu_nguyen_tung_byte():
    xau = _bang(["A", "B", "C", "D"], [[CAU] * 4])
    assert T.qua_kho(["A", "B", "C", "D"], [[CAU] * 4])
    for s in ("---\nmo_ta: |\n%s\n---\n# T\n" % xau, "```\n%s\n```\n" % xau, "~~~md\n```\n%s\n~~~\n" % xau,
              "# T\n\n%s\n" % _bang(["Năm", "Mức"], [["2025", "Cao"]]), "Không có bảng nào.\n"):
        assert T.doi_bang_qua_kho(s) == s
    ca_hai = "```\n%s\n```\n\n%s\n" % (xau, xau)
    assert T.doi_bang_qua_kho(ca_hai).startswith("```\n%s\n```\n\n- **" % xau)


def test_danh_so_tu_100_van_thut_du_va_cot_ma_ghep_ten():
    L = T.bang_thanh_the(["#", "Câu hỏi", "Đã biết gì"], [["9", "Hỏi?", CAU], ["100", "Hỏi khác?", CAU]])
    assert "9. **Hỏi?**" in L and "100. **Hỏi khác?**" in L
    k = L.index("100. **Hỏi khác?**")
    assert L[k + 1].startswith("     - **Đã biết gì:** "), "«100. » rộng 5 ký tự: ý con thụt ít hơn thì rơi ra ngoài mục"
    M = T.bang_thanh_the(["Mã", "Phép kiểm", "Kết quả"], [["B1", "Nguồn rút", CAU], ["", "Trùng nguồn", CAU]])
    assert "- **B1 · Nguồn rút**" in M and "- **Trùng nguồn**" in M


def test_bang_hai_cot_noi_dung_lay_cot_trai_lam_nhan():
    L = T.bang_thanh_the(["Mục", "Nội dung"], [["Hiệu quả", CAU], ["**Theo dõi**", "• a<br>• b"], ["Chưa ghi", ""]])
    assert L == ["- **Hiệu quả:** " + CAU, "- **Theo dõi:**", "    - a", "    - b", "- **Chưa ghi**", ""]


def test_danh_sach_danh_so_khong_co_hai_dau_dong():
    """«1. bài», «2. bài» trong một ý là danh sách đánh số, không phải gạch đầu dòng ôm con số («• 1.»)."""
    assert T.dong_nhan("Tài liệu tham khảo", "1. Bài một<br>2. Bài hai") == ["- **Tài liệu tham khảo:**", "    1. Bài một", "    2. Bài hai"]
    assert T.dong_nhan("Hiệu quả", "Giảm 20%<br>NNT 25") == ["- **Hiệu quả:**", "    - Giảm 20%", "    - NNT 25"]


def test_cau_trich_khong_bi_be_doi(ban_sao):
    """Câu trích «…» có dấu chấm bên trong ở lại một ý; dấu mở không khép thì giữ cách tách."""
    X, _a = ban_sao
    tach = ["BSR: «Người nghi SLE nên được chuyển tuyến.", "Người nghi mạnh nên được ưu tiên (1C)», đồng thuận 96%.", "Chẩn đoán muộn tăng tử vong."]
    gop = "BSR: «Người nghi SLE nên được chuyển tuyến. Người nghi mạnh nên được ưu tiên (1C)», đồng thuận 96%."
    assert T.noi_trich(tach) == [gop, tach[2]] and T.noi_trich([gop, tach[2]]) == [gop, tach[2]]
    assert T.noi_trich(["«We recommend exercise", "(strong)» và hết."]) == ["«We recommend exercise · (strong)» và hết."]
    assert T.noi_trich(["Mở «không khép.", "Ý hai.", "Ý ba."]) == ["Mở «không khép.", "Ý hai.", "Ý ba."] and T.noi_trich(None) == []
    assert X.VD._o_doan(tach).count("<br>") == 1 and X.VD._o_doan([gop]) .startswith("BSR: «")
    assert [d[:6] for d in X._dong_truong("Hiệu quả", tach)] == ["- **Hi", "    - ", "    - "]
    assert X._dong_truong("Hiệu quả", tach[:2]) == ["- **Hiệu quả:** " + gop] and X._dong_truong("Hiệu quả", []) == []


def test_doc_y_doc_nguoc_dung_the():
    L = T.the("Tên", [("Lợi ích", CAU), ("Tác hại", "• a<br>• b"), ("", T.cap_ngan([("Mức", "Cao"), ("Năm", "2025")])), ("Trống", "")], so=3)
    assert L[0] == "3. **Tên**" and L[-1] == "" and "Trống" not in "\n".join(L)
    assert T.doc_y(L) == {"Lợi ích": CAU, "Tác hại": "a<br>b", "Mức": "Cao", "Năm": "2025"}
    assert T.doc_y("**Quyết định:** Áp dụng · **Mức:** Cao") == {"Quyết định": "Áp dụng", "Mức": "Cao"}


# ───────────────────────────── cửa ra của cả bản sao ─────────────────────────────
@pytest.fixture(scope="module")
def ban_sao():
    d = _nap("test_db3_du_lieu_1223", "test_dong_bo_ba_noi_vault_20261202.py")
    kho = d._kho()
    for c in kho:
        for it in getattr(c, "muc", None) or []:
            if hasattr(it, "effectText"):
                it.effectText = " ".join([CAU] * 4)
    return d.X, d.X.dung_ban_sao(kho, [], d.X.NguonRut(), d.HOM_NAY)


def test_ca_ban_sao_khong_con_bang_qua_kho(ban_sao):
    X, a = ban_sao
    md = {k: v for k, v in a.items() if k.endswith(".md")}
    assert len(md) > 10
    assert {k: X.TBO.so_bang_qua_kho(v) for k, v in md.items() if X.TBO.so_bang_qua_kho(v)} == {}


def test_cua_ra_chan_ca_bo_sinh_viet_sau_nay(ban_sao, monkeypatch):
    """Một bộ sinh mới quên luật vẫn phải bị cửa ra đổi: chèn bảng quá khổ vào một trang rồi dựng lại."""
    X, _a = ban_sao
    d = sys.modules["test_db3_du_lieu_1223"]
    goc = X.TBC.chuan_hoa_md
    monkeypatch.setattr(X.TBC, "chuan_hoa_md", lambda s: goc(s) + "\n\n" + _bang(["A", "B", "C", "D"], [[CAU] * 4]) + "\n")
    b = X.dung_ban_sao(d._kho(), [], X.NguonRut(), d.HOM_NAY)
    md = [v for k, v in b.items() if k.endswith(".md")]
    assert sum("- **%s**" % CAU in v or "**A:**" in v or ("- **" + CAU[:30]) in v for v in md) > 10
    assert not any(X.TBO.so_bang_qua_kho(v) for v in md)


# ── trang nguồn (PMID): cột «\\#» và cột in đậm cả ô (đo trên vault thử 23/12/2026: 6.753 thẻ tên «1», «2»…; 5.723 ý đậm cả khối) ──────

def test_cot_so_thu_tu_viet_thoat_dau_thang_van_la_cot_so():
    hang = [["%d" % i, "**%s**" % ("khuyến cáo số %d nói một câu dài về cách xử trí " % i * 6).strip(), "**Không phân hạng**", "4"] for i in (1, 2, 3)]
    t = "\n".join(T.bang_thanh_the(["\\#", "Khuyến cáo", "Mức chứng cứ", "Trang"], hang))
    assert re.findall(r"(?m)^(\d)\. (.{13})", t) == [("1", "khuyến cáo số"), ("2", "khuyến cáo số"), ("3", "khuyến cáo số")], "tên thẻ là khuyến cáo"
    assert "- **1**" not in t and "**Không phân hạng**" not in t and "**Mức chứng cứ:** Không phân hạng" in t


def test_chi_bo_dam_khi_ca_cot_dam_giu_cho_nhan():
    dai = "câu dài kể đủ cách làm và lý do cho người khám đọc " * 5
    mau = '<span style="color:var(--text-accent)">**mạnh**</span>'
    t = "\n".join(T.bang_thanh_the(["Việc", "Độ mạnh", "Lưu ý"], [["A", mau, "**Không dùng** khi suy gan. " + dai], ["B", mau, dai]]))
    assert '<span style="color:var(--text-accent)">mạnh</span>' in t, "cả cột đậm ⇒ chữ thường, màu giữ nguyên"
    assert "**Không dùng** khi suy gan" in t, "chỗ nhấn trong câu giữ nguyên"
    t = "\n".join(T.bang_thanh_the(["Việc", "Độ mạnh", "Lưu ý"], [["A", "**mạnh**", dai], ["B", "yếu", dai]]))
    assert "**mạnh**" in t, "chỉ một hàng đậm ⇒ đó là chỗ nhấn, giữ"


def test_o_gach_ngang_la_o_trong_khong_thanh_mot_dong():
    dai = "ghi chú dài kể đủ vì sao phải xem lại khuyến cáo này trước khi dùng cho người bệnh " * 5
    t = "\n".join(T.bang_thanh_the(["Khuyến cáo", "Ứng viên", "Ghi chú"], [["A", "—", dai], ["B", "PMID 1", dai]]))
    assert t.count("**Ứng viên:**") == 1 and "PMID 1" in t


# ── mã trạng thái của công cụ ⇒ tiếng Việt (trang đề tài, việc đang chờ) ─────────────────────────────

@pytest.mark.parametrize("vao,ra", [
    ("| G1 | mềm | DRAFT | DRAFT_READY_NEEDS_HUMAN_REVIEW | chờ |", "| G1 | mềm | bản nháp | bản nháp đủ, chờ người duyệt | chờ |"),
    ("| G0 | mềm | PASS | PASS_G0_CONFIRMED | ✅ |", "| G0 | mềm | đạt | đạt, đã xác nhận | ✅ |"),
    ("| G7 | mềm | CHUA_CHAY | — | ▫️ |", "| G7 | mềm | chưa chạy | — | ▫️ |"),
    ("| CAPA-1 | DONG | chinh | 01/01/2027 |", "| CAPA-1 | đã đóng | chính | 01/01/2027 |"),
    ("- kết luận lượt: `VO_KHOA`", "- kết luận lượt: vỡ khoá"),
    ("chưa đạt · CHO_DONG_CAPA — [ba_truc] CAPA CAPA-20261203-01 (chinh, DANG_KHAC_PHUC)",
     "chưa đạt · đã khoá lại, chờ đóng CAPA — (ba trục) CAPA CAPA-20261203-01 (mức chính, đang khắc phục)"),
    ("CAPA đang mở: CAPA-20261221-01 DANG_KHAC_PHUC nho hạn 2027-03-21 — Bảng", "CAPA đang mở: CAPA-20261221-01 đang khắc phục mức nhỏ, hạn 21/03/2027 — Bảng"),
    ("- chua_du: Alpha chỉ có một nơi ghi", "- Chưa đủ để so: Alpha chỉ có một nơi ghi"),
])
def test_ma_trang_thai_thanh_tieng_viet(vao, ra):
    assert T.doc_ma(vao) == ra and T.doc_ma(ra) == ra


@pytest.mark.parametrize("chu", [
    "chạy `python3 tools/chuan_khoa.py kiem-toan --study CHO_NGUOI`", "[[DE_CUONG_CHO_NGUOI]] và [x](a/CHO_NGUOI.md)", "MA_LA_CHUA_KHAI",
    "---\ntrang_thai: VO_KHOA\n---", "```\nVO_KHOA\n```", "đề tài DONG băng một phần, đường tools/CHO_NGUOI/x", "PASS là đạt",
    "biến phan_loai nhận chinh, nho", "- khoá `chua_du: x`",
])
def test_ma_trong_lenh_lien_ket_yaml_va_ma_la_giu_nguyen(chu):
    assert T.doc_ma(chu) == chu


def test_ten_dai_bo_dam_ca_khoi_giu_cho_nhan():
    cau = " ".join([CAU] * 3)
    assert T.the("**%s**" % cau, [])[0] == "- " + cau, "một đoạn dài in đậm từ đầu tới cuối thì không còn chỗ nào được nhấn"
    assert T.the("**Không dùng** " + cau, [])[0].startswith("- **Không dùng** "), "đậm vài cụm là chỗ nhấn, giữ"


def test_cua_ra_doi_ma_o_trang_de_tai_va_viec_dang_cho(ban_sao):
    """Hàm `doc_ma` đúng mà không ai gọi thì trang vẫn hiện mã: kiểm qua `dung_ban_sao`."""
    X, _a = ban_sao
    if X.NC is None:
        pytest.skip("lớp nghiên cứu không nạp được")
    d = sys.modules["test_db3_du_lieu_1223"]
    cong = [{"gate": "G0", "cung": False, "muc": "PASS", "status": "PASS", "vi_tri": "DA_KHOA", "da_khoa": True},
            {"gate": "G1", "cung": False, "muc": "DRAFT", "status": "DRAFT_NEEDS_HUMAN_COMPLETION", "vi_tri": "DANG_MO"}]
    ky = [{"thu_tu": 1, "gate": "G4", "loai": "ký", "vai": ["STATISTICIAN", "PI"], "cach_khoa": "ký số"},
          {"thu_tu": 2, "gate": "G2", "loai": "ký", "vai": ["IRB", "VAI_LA"], "cach_khoa": "ký số"}]
    a = X.dung_ban_sao(d._kho(), [], X.NguonRut(), d.HOM_NAY, de_tai=[X.NC.DeTai(ma="DT-THU", do_duoc=True, cong=cong, goi_ky=ky)])
    t = "\n".join(v for k, v in a.items() if k.startswith(X.NC.THU_MUC + "/") and "DT-THU" in v)
    assert "bản nháp, chờ người bổ sung" in t and "DRAFT_NEEDS_HUMAN_COMPLETION" not in t
    assert "| G0 | mềm | đạt | — |" in t, "Trạng thái trùng Mức thì không in hai lần"
    for ten, chu in (("trang đề tài", t), ("trang chỉ mục", a[X.NC.DUONG_CHI_MUC])):
        assert "thống kê viên, chủ nhiệm đề tài" in chu and "STATISTICIAN" not in chu, ten
        assert "Hội đồng Đạo đức, VAI_LA" in chu, "%s: vai lạ giữ nguyên mã, không đoán" % ten
    X.NC.render_chi_muc, goc = (lambda *a_, **k_: "---\nx: 1\n---\n\nCHO_DONG_CAPA\n"), X.NC.render_chi_muc
    try:
        a = X.dung_ban_sao(d._kho(), [], X.NguonRut(), d.HOM_NAY, de_tai=[X.NC.DeTai(ma="DT-THU", do_duoc=True, cong=cong)])
    finally:
        X.NC.render_chi_muc = goc
    assert "chờ đóng CAPA" in a[X.NC.DUONG_CHI_MUC], "trang chỉ mục đề tài cũng qua `doc_ma`"
