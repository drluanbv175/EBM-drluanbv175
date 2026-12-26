# -*- coding: utf-8 -*-
"""BH194 — sổ tra điểm khám chậm hơn dashboard phải NÓI RA, chỉ dẫn đường, không in nội dung chưa duyệt."""
import json
import os
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "tools"))
import ban_moi_chua_vao_so as bm  # noqa: E402
import tra_diem_kham as tdk  # noqa: E402

DENGUE = "WebDashboard_EBM_VanDeCuThe_SotXuatHuyetDengue_NgoaiTru_%s.html"
TIM = "WebDashboard_EBM_VanDeCuThe_SuyTim_TongHop_%s.html"
BI_MAT = "Truyền dịch tinh thể theo phác đồ bí mật"


def _dash(dash: Path, ten: str, cau_hoi: str, muc: list[dict]) -> Path:
    dash.mkdir(parents=True, exist_ok=True)
    f = dash / ten
    f.write_text("<html><script>const DATA = %s;</script></html>" % json.dumps(
        {"meta": {"question": cau_hoi}, "items": muc}, ensure_ascii=False), encoding="utf-8")
    return f


def _muc(ma, tieu_de, qd="consider", muc="mod", lam="Cách làm."):
    return {"id": ma, "title": tieu_de, "decision": qd, "gradeLevel": muc, "action": lam, "pico": {"P": "Người lớn", "I": "", "O": ""}}


def _the(ma, tieu_de, tu_ban, qd="apply", muc="mod", lam="Cách làm."):
    return {"id": ma, "topic": tieu_de, "pico_question": tieu_de, "pico": {"population": "Người lớn"}, "recommendation": lam, "decision": qd,
            "gradeLevel": muc, "source": {"title": "Chủ đề", "pmid": "1"}, "provenance": "from_doctor_master",
            "verification_status": "đã xác minh", "date_added": "2026-06-01", "history": [{"change": "nạp từ dashboard %s" % tu_ban}]}


@pytest.fixture
def kho(tmp_path):
    """Sổ có thẻ suy tim bản 01/06 + 12 thẻ nền; dashboard: suy tim bản 17/12 (đã hạ một mục) và Dengue chưa từng nạp."""
    d = tmp_path / "EBM-Dashboards"
    _dash(d, TIM % "20260601", "Suy tim — tiếp cận", [_muc("ITEM-01", "Suy tim dùng SGLT2i", "apply")])
    _dash(d, TIM % "20261217", "Suy tim — tiếp cận", [_muc("ITEM-01", "Suy tim dùng SGLT2i", "consider"), _muc("ITEM-02", "Suy tim dùng digoxin", "apply")])
    _dash(d, DENGUE % "20261222", "Sốt xuất huyết Dengue ở người lớn ngoại trú: khi nào nhập viện",
          [_muc("ITEM-07", "Sốt xuất huyết Dengue: dấu hiệu cảnh báo cần nhập viện", "apply", "na", BI_MAT)])
    the = [_the("EVID-1", "Suy tim dùng SGLT2i", TIM % "20260601")]
    the += [_the("EVID-%d" % i, "Chủ đề nền số %d về %s" % (i, x), "WebDashboard_EBM_VanDeCuThe_Nen_20260101.html")
            for i, x in enumerate("viêm gan B|gút|hen|loãng xương|mất ngủ|động kinh|đau lưng|béo phì|thiếu máu|sỏi thận|viêm da|trĩ".split("|"), 10)]
    return tmp_path, the


def _tim(kho, cau, **k):
    goc, the = kho
    return bm.tim(cau, the, goc=goc, state=goc / "state", phong=lambda s: False, **k)


def test_dan_toi_ban_moi_chua_vao_so_ma_khong_lo_noi_dung(kho):
    kq = _tim(kho, "sốt xuất huyết dengue khi nào nhập viện")
    assert kq["do_duoc"] and [b["ten"] for b in kq["ban"]] == [DENGUE % "20261222"] and kq["ban"][0]["ma"] == ["ITEM-07"]
    van_ban = "\n".join(bm.dong_ban_moi(kq))
    assert "🆕" in van_ban and "22/12/2026" in van_ban and "ITEM-07" in van_ban and DENGUE % "20261222" in van_ban
    # N4: khuyến cáo, quyết định, mức chứng cứ và tiêu đề mục chưa duyệt không được hiện lúc đang khám
    for cam in (BI_MAT, "dấu hiệu cảnh báo cần", "apply", "APPLY", "Áp dụng"):
        assert cam not in van_ban
    assert "chưa thấy bằng chứng qua cổng" in van_ban


def test_cau_lac_de_thi_im(kho):
    assert _tim(kho, "ung thư tuyến tiền liệt")["ban"] == []


def test_muc_le_o_chu_de_khac_khong_dan_sai(kho):
    """«gãy xương đùi trẻ em» từng dẫn sang tiên lượng động kinh chỉ vì một mục nhắc gãy xương."""
    goc, the = kho
    _dash(goc / "EBM-Dashboards", "WebDashboard_EBM_VanDeCuThe_TienLuongDongKinh_20261218.html", "Tiên lượng động kinh ở người lớn",
          [_muc("ITEM-03", "Gãy xương đùi trẻ em sau cơn co giật")])
    assert _tim((goc, the), "gãy xương đùi trẻ em")["ban"] == []


def test_ten_chu_de_chi_trung_mot_phan_cau_hoi_thi_khong_dan(kho):
    """Chỉ trúng TÊN chủ đề (không mục nào khớp) thì tên phải mang đủ từ của câu hỏi. Ca đo trên kho thật: «suy thượng thận cấp» trúng
    tên bản orlistat vì cùng có «tổn thương», «thận», «cấp»."""
    goc, the = kho
    ten = "Orlistat kê đơn: nguy cơ tổn thương thận cấp và sỏi thận do oxalat"
    _dash(goc / "EBM-Dashboards", "WebDashboard_EBM_VanDeCuThe_Orlistat_20261222.html", ten, [_muc("ITEM-01", "Bổ sung vitamin tan trong dầu")])
    assert [b["chu_de"] for b in _tim((goc, the), "orlistat tổn thương thận cấp")["ban"]] == [ten]
    assert _tim((goc, the), "suy thượng thận cấp")["ban"] == []


def test_trung_ten_chu_de_du_khong_muc_nao_khop_va_viet_tat_o_ten(kho):
    goc, the = kho
    _dash(goc / "EBM-Dashboards", "WebDashboard_EBM_VanDeCuThe_THA_Kho_20261222.html", "THA khó kiểm soát ở người ĐTĐ típ 2",
          [_muc("ITEM-01", "Spironolacton là thuốc thứ tư")])
    kq = _tim((goc, the), "tăng huyết áp khó kiểm soát")
    assert [b["ten"] for b in kq["ban"]] == ["WebDashboard_EBM_VanDeCuThe_THA_Kho_20261222.html"] and kq["ban"][0]["ma"] == []


def test_muc_da_co_trong_so_va_ban_da_nap_thi_khong_bao(kho):
    goc, the = kho
    assert _tim(kho, "suy tim digoxin")["ban"][0]["ma"] == ["ITEM-02"]
    the = the + [_the("EVID-99", "Suy tim dùng DIGOXIN.", TIM % "20260601")]           # khác hoa/thường, dấu câu vẫn là mục đó
    assert _tim((goc, the), "suy tim digoxin")["ban"] == []
    da_nap = [dict(c, history=[{"change": "cập nhật tại chỗ theo phiên bản nối tiếp %s — x" % (DENGUE % "20261222")}]) for c in the[:1]] + the[1:]
    assert _tim((goc, da_nap), "sốt xuất huyết dengue nhập viện")["ban"] == []


def test_co_the_cu_khi_ban_hien_hanh_doi_quyet_dinh(kho):
    goc, the = kho
    cm = _tim(kho, "x")["chi_muc"]
    k = bm.co_the_cu(the[0], cm, bm.ngay_trong_so(the))
    assert k == {"ten": TIM % "20261217", "ngay": "20261217", "ma": "ITEM-01", "doi": ["quyet_dinh"]}
    dong = bm.dong_the_cu(k)
    assert "🟠" in dong and "QUYẾT ĐỊNH" in dong and "17/12/2026" in dong and "consider" not in dong.lower() and "cân nhắc" not in dong.lower()
    assert bm.co_the_cu(the[1], cm, bm.ngay_trong_so(the)) is None
    assert bm.co_the_cu(dict(the[0], decision="consider"), cm, bm.ngay_trong_so(the)) is None       # giống hệt ⇒ không cờ


def test_nhieu_tep_doi_thi_khong_im_lang(kho, monkeypatch):
    goc, the = kho
    goi = []
    monkeypatch.setattr(bm, "TRAN_DOC_NGAY", 1)
    kq = bm.tim("dengue", the, goc=goc, state=goc / "state", phong=lambda s: goi.append(s) or True)
    assert kq["do_duoc"] is False and kq["chua_lap"] == 2 and goi == [goc / "state"]
    assert "⚪" in bm.dong_ban_moi(kq)[0] and "không phải «không có»" in bm.dong_ban_moi(kq)[0]
    assert not (goc / "state" / bm.TEN_CHI_MUC).exists()                               # chỉ mục thiếu không được ghi như đủ


def test_chi_muc_do_dang_khong_ghi_de_chi_muc_cu(kho, monkeypatch):
    goc, _ = kho
    _tim(kho, "dengue")
    truoc = (goc / "state" / bm.TEN_CHI_MUC).read_bytes()
    for i, f in enumerate(sorted((goc / "EBM-Dashboards").glob("*.html")), 1):
        os.utime(f, ns=(i, i))
    monkeypatch.setattr(bm, "TRAN_DOC_NGAY", 1)
    assert _tim(kho, "dengue")["chua_lap"] == 2
    assert (goc / "state" / bm.TEN_CHI_MUC).read_bytes() == truoc


def test_dashboard_vua_sua_van_dan_duong_nhung_khong_ket_luan_da_doi(kho, monkeypatch):
    """Nhiều dashboard cùng được sửa: mục của lần đọc trước vẫn dẫn tới đúng bản, nhưng không được dùng để nói «quyết định đã đổi»."""
    goc, the = kho
    _tim(kho, "x")
    for i, f in enumerate(sorted((goc / "EBM-Dashboards").glob("*.html")), 1):
        os.utime(f, ns=(i, i))
    monkeypatch.setattr(bm, "TRAN_DOC_NGAY", 1)
    kq = _tim(kho, "sốt xuất huyết dengue khi nào nhập viện")
    assert [b["ten"] for b in kq["ban"]] == [DENGUE % "20261222"] and kq["chua_lap"] == 2 and kq["ban"][0]["cong"] == "chua_co"
    assert bm.co_the_cu(the[0], kq["chi_muc"], bm.ngay_trong_so(the)) is None


def test_dashboard_hong_van_bao_o_trang(kho):
    goc, _ = kho
    (goc / "EBM-Dashboards" / (DENGUE % "20261222")).write_text("<html>hỏng</html>", encoding="utf-8")
    kq = _tim(kho, "dengue")
    assert kq["do_duoc"] and kq["ban"] == [] and kq["chua_lap"] == 1 and "⚪ 1 dashboard" in bm.dong_ban_moi(kq)[0]


def test_chi_muc_tang_dan_va_che_do_chi_doc(kho, monkeypatch):
    goc, the = kho
    _tim(kho, "dengue", ghi=False)
    assert not (goc / "state").exists()                                                 # MCP/kiểm thử: không ghi gì
    _tim(kho, "dengue")
    doc = []
    goc_ham = bm._doc_mot
    monkeypatch.setattr(bm, "_doc_mot", lambda f: doc.append(f.name) or goc_ham(f))
    _tim(kho, "dengue")
    assert doc == []
    f = _dash(goc / "EBM-Dashboards", DENGUE % "20261222", "Sốt xuất huyết Dengue", [_muc("ITEM-09", "Sốt xuất huyết Dengue: vắc xin")])
    os.utime(f, ns=(1, 1))
    assert _tim(kho, "dengue vắc xin")["ban"][0]["ma"] == ["ITEM-09"] and doc == [f.name]


def test_chi_muc_hong_khong_lam_mat_cau_tra_loi(kho, monkeypatch, capsys):
    goc, the = kho
    monkeypatch.setattr(tdk, "GOC", goc)
    monkeypatch.setattr(tdk, "STATE", goc / "state")
    monkeypatch.setattr(bm, "lam_moi", lambda *a, **k: 1 / 0)
    kq = tdk._ban_moi("suy tim", the)
    assert kq["do_duoc"] is False and "ZeroDivisionError" in kq["ly_do"]
    tdk.in_quick_view("suy tim", the[:1], set(), 0.1, "khop", ghi=False, ban_moi=kq)
    ra = capsys.readouterr().out
    assert "Suy tim dùng SGLT2i" in ra and "⚪ Chưa biết có bản mới" in ra


def test_main_noi_day_ca_hai_loai_bao(kho, monkeypatch, capsys):
    goc, the = kho
    (goc / "EBM_MASTER").mkdir()
    (goc / "EBM_MASTER" / "EBM_MASTER.json").write_text(json.dumps({"evidence_cards": the}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(tdk, "GOC", goc)
    monkeypatch.setattr(tdk, "STATE", goc / "state")
    monkeypatch.setattr(tdk, "LEDGER", goc / "EBM_MASTER" / "EBM_MASTER.json")
    monkeypatch.setattr(tdk, "dung_tra_rut_bai", lambda: (None, ["thử"]))
    monkeypatch.setattr(sys, "argv", ["x", "suy tim SGLT2i"])
    assert tdk.main() == 0
    ra = capsys.readouterr().out
    assert ra.index("[APPLY] Suy tim dùng SGLT2i") < ra.index("🟠 BẢN HIỆN HÀNH 17/12/2026") < ra.index("Khuyến cáo:")
    monkeypatch.setattr(sys, "argv", ["x", "sốt xuất huyết dengue nhập viện"])
    assert tdk.main() == 0
    ra = capsys.readouterr().out
    assert "CHƯA ĐƯỢC GIÁM SÁT" in ra and ra.index("🆕") < ra.index("Tra tay")
    assert BI_MAT not in ra


def test_luat_ban_hien_hanh_va_ten_nguon_khop_nguon_goc(tmp_path):
    import tham_dinh_trong_phien as td
    d = tmp_path / "EBM-Dashboards"
    for ten in (TIM % "20260601", TIM % "20261217", DENGUE % "20261222", "WebDashboard_EBM_Uptodate_20260607.html", "WebDashboard_khongngay.html"):
        _dash(d, ten, "x", [])
    assert bm.ban_hien_hanh(d) == td.ban_hien_hanh(d) and len(bm.ban_hien_hanh(d)) == 3
    sys.path.insert(0, str(GOC / "sync" / "ebm-master-tools"))
    import ingest_dashboard as ing
    for doi in ("nạp từ dashboard %s" % (TIM % "20260601"), "cập nhật tại chỗ theo phiên bản nối tiếp %s — 3 trường" % (TIM % "20261217"),
                "đối chiếu trùng với %s" % (TIM % "20261217")):
        the = {"history": [{"change": doi}]}
        assert {m.group(2) for m in map(bm._TEN.fullmatch, ing.card_dashboard_names(the)) if m} == set(bm.ngay_trong_so([the]).values())


def test_giac_quan_hom_viec():
    import tu_de_xuat_viec as v
    so = {"ban": 178, "chua_tung_nap": 61, "so_con_ban_cu": 117, "muc_chua_vao_so": 1234, "ap_dung_chua_vao_so": 76,
          "the_khac_quyet_dinh": 67, "the_ap_dung_da_ha": ["a", "b"]}
    (uu, nhan, mo_ta, lenh, khai), = v.giac_quan_so_tra_cham(lambda: so)
    assert (uu, nhan, khai) == (1, "👤", {"tham_quyen": ["TQ-04"]}) and "2 thẻ còn ghi «Áp dụng»" in mo_ta and "--do-phu" in lenh
    assert v.giac_quan_so_tra_cham(lambda: dict(so, ap_dung_chua_vao_so=0, the_khac_quyet_dinh=0, the_ap_dung_da_ha=[])) == []
    truoc = len(v._GIAC_QUAN_CHET)
    assert v.giac_quan_so_tra_cham(lambda: dict(so, ban=0)) == [] and len(v._GIAC_QUAN_CHET) == truoc + 1


def test_gop_cum_duong_nhanh_giu_nguyen_ket_qua():
    assert tdk._tach("Thiếu máu cục bộ cơ tim, phù hợp") == ["thieumaucucbo", "co", "tim", "phuhop"]
    assert tdk._tach("thiếu máu thiếu sắt") == ["thieu", "mau", "thieu", "sat"] and tdk._tach("hen phế quản") == ["hen", "phe", "quan"]
