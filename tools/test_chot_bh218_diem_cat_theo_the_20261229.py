"""Chốt BH218 (29/12/2026): thẻ đã duyệt đổi điểm cắt mà bộ tính thang điểm chưa đổi thì đỏ.

Repo y khoa và sổ cái đều nằm ngoài git của repo này, nên CI không chạy được phép so thật. Ở đây dùng công cụ so GIẢ để kiểm
đường đi của chốt: thiếu cái gì thì nói đúng cái đó, lệch thì nêu mã thẻ, và «không có thẻ để so» không bao giờ là khớp.
Phép so thật có bài kiểm riêng ở repo y khoa: tests/test_doi_chieu_thang_diem_the_20261229.py.
"""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
CONG_CU = '''
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import risk_score_calc


def doi_chieu(the):
    if the is None:
        return {{"ma": {ma_vang}, "do": ["bộ tính lệch sổ"] if {ma_vang} == 1 else [], "bang": []}}
    do = [f"COPD: thẻ {{t['id']}} ghi khác" for t in the if t["recommendation"].endswith({cau_lech!r})]
    return {{"ma": 1 if do else 0, "do": do, "bang": [{{"co_the_ghi": {co_the}}}, {{"co_the_ghi": False}}]}}
'''


@pytest.fixture(scope="module")
def chot():
    spec = importlib.util.spec_from_file_location("_chot_bh218", TOOLS / "chot_hoi_quy_bai_hoc.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    yield m
    sys.modules.pop(spec.name, None)


@pytest.fixture
def cay(tmp_path, monkeypatch, chot):
    """Dựng cây có hai repo và sổ cái giả rồi gọi chốt; trả (đạt, lời, xếp loại)."""
    goc = tmp_path / "goc"
    (goc / "tools").mkdir(parents=True)
    for ten in ("ban_sao_tran.py", "nhan_dien_may.py"):
        shutil.copy(TOOLS / ten, goc / "tools" / ten)
    monkeypatch.setattr(chot, "REPO", goc)

    def goi(cong_cu=True, so_cai=True, cau="nhóm E từ 1 đợt", ma_vang=2, cau_lech="đợt cấp trung bình trở lên.", co_the=True):
        mea = goc / "medical-ebm-automation" / "tools"
        if cong_cu is not None:
            mea.mkdir(parents=True)
            (mea / "risk_score_calc.py").write_text("", encoding="utf-8")
        if cong_cu:
            ma = CONG_CU.format(ma_vang=ma_vang, cau_lech=cau_lech, co_the=co_the)
            (mea / "doi_chieu_thang_diem_the.py").write_text(ma, encoding="utf-8")
        if so_cai:
            (goc / "EBM_MASTER").mkdir()
            the = {"evidence_cards": [{"id": "EVID-2026-0080", "decision": "apply", "recommendation": cau}]}
            (goc / "EBM_MASTER" / "EBM_MASTER.json").write_text(json.dumps(the), encoding="utf-8")
        ok, loi = chot.bh218_the_doi_diem_cat_thi_bo_tinh_doi_theo()
        return ok, loi, chot.phan_loai("BH218", ok, chot.ban_sao_git_tran(), loi)
    return goi


def test_khop_thi_dat_va_khong_de_lai_dau_vet(cay):
    duong, cu = list(sys.path), sys.modules.get("risk_score_calc")
    ok, loi, loai = cay()
    assert ok and loai == "dat" and "1 điểm cắt có thẻ" in loi and "1 điểm cắt chưa có thẻ" in loi, loi
    assert sys.path == duong and sys.modules.get("risk_score_calc") is cu, "chốt để lại đường nạp hoặc mô-đun của repo y khoa"


def test_the_that_ghi_khac_thi_do_neu_ma_the(cay):
    ok, loi, loai = cay(cau="nhóm E từ 3 đợt cấp trung bình trở lên.")
    assert not ok and loai == "tai_phat" and "EVID-2026-0080" in loi and "trình bác sĩ" in loi, loi


def test_cong_cu_khong_bat_duoc_the_gia_thi_do(cay):
    ok, loi, loai = cay(cau_lech="không câu nào giống")
    assert not ok and loai == "tai_phat" and "không bị nêu tên" in loi, loi


def test_vang_the_ma_bao_khop_thi_do(cay):
    ok, loi, loai = cay(ma_vang=0)
    assert not ok and loai == "tai_phat" and "vẫn báo khớp" in loi, loi


def test_khong_diem_cat_nao_doc_duoc_thi_do(cay):
    ok, loi, loai = cay(co_the=False)
    assert not ok and loai == "tai_phat" and "đang rỗng" in loi, loi


def test_vang_so_cai_la_chua_do_duoc_khong_phai_dat(cay):
    ok, loi, loai = cay(so_cai=False)
    assert not ok and loai == "ngoai_pham_vi" and "EBM_MASTER" in loi and "medical-ebm-automation" not in loi, loi


def test_vang_so_cai_ma_bo_tinh_lech_so_thang_diem_thi_van_do(cay):
    ok, loi, loai = cay(so_cai=False, ma_vang=1)
    assert not ok and loai == "tai_phat" and "bộ tính lệch sổ" in loi, loi


def test_repo_y_khoa_chua_co_cong_cu_thi_do_con_vang_repo_thi_ngoai_pham_vi(cay):
    ok, loi, loai = cay(cong_cu=False)
    assert not ok and loai == "tai_phat" and "cập nhật repo y khoa trước" in loi, loi


def test_vang_ca_repo_y_khoa_la_ngoai_pham_vi(cay):
    ok, loi, loai = cay(cong_cu=None)
    assert not ok and loai == "ngoai_pham_vi" and "medical-ebm-automation" in loi, loi


def test_chot_nam_trong_bang_chay(chot):
    dong = [x for x in chot.BAI_HOC if x[0] == "BH218"]
    assert len(dong) == 1 and dong[0][3] is chot.bh218_the_doi_diem_cat_thi_bo_tinh_doi_theo
