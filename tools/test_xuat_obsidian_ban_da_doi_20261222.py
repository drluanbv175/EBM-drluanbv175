"""Bộ dọn trùng của hub dời bản dashboard cũ sang BACKUPS thì vault Obsidian vẫn giữ đủ lịch sử (22/12/2026).

Đo thật: `EBM_MASTER/tools/dedupe.py` dời 276/605 dashboard ⇒ chủ đề xuất còn 327/603 (54%), VỪA TRÊN chốt chống xoá hàng loạt (50%), nên
lượt ghi kế xoá 276 ghi chú trong vault nằm ở OneDrive và 112 trang vấn đề mất ngày «danh mục nguồn đổi lần gần nhất».

Dữ liệu giả hoàn toàn, không mạng, không đụng vault thật.
Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_xuat_obsidian_ban_da_doi_20261222.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("test_xuat_obsidian_nen", REPO / "tools" / "test_xuat_obsidian_20261201.py")
N = importlib.util.module_from_spec(_spec)
sys.modules["test_xuat_obsidian_nen"] = N
_spec.loader.exec_module(N)
X = N.X
moi_truong = N.moi_truong          # khoá nền + sổ rút bài hermetic, áp cho mọi bài ở tệp này

CU, GIUA, MOI = ("WebDashboard_EBM_A_%s.html" % d for d in ("20261001", "20261101", "20261201"))
DOT = "duplicates_20261222"


def ba_ban() -> dict[str, str]:
    """Ba bản nối tiếp: danh mục nguồn đổi ở bản giữa, bản mới giữ nguyên danh mục."""
    return {CU: N.dash("Câu hỏi A", [N.muc(pmid="111")], updated="2026-10-01"),
            GIUA: N.dash("Câu hỏi A", [N.muc(pmid="111"), N.muc(pmid="222")], updated="2026-11-01"),
            MOI: N.dash("Câu hỏi A", [N.muc(pmid="111"), N.muc(pmid="222")], updated="2026-12-01")}


def doi(goc: Path, ten: str, dot: str = DOT, thanh: str = "") -> Path:
    """Dời một dashboard đúng cách `dedupe.py` làm."""
    dich = goc / "EBM_MASTER" / "BACKUPS" / dot
    dich.mkdir(parents=True, exist_ok=True)
    return (goc / "EBM-Dashboards" / ten).rename(dich / (thanh or "EBM-Dashboards__" + ten))


def cac_ghi_chu(vault: Path) -> dict[str, str]:
    return {p.relative_to(vault).as_posix(): p.read_text(encoding="utf-8") for p in sorted(vault.rglob("*.md"))}


def test_doi_ban_cu_thi_vault_khong_mat_khong_doi_ghi_chu_nao(tmp_path):
    rc, goc, vault = N.chay_dung(tmp_path, ba_ban())
    assert rc == 0
    truoc = cac_ghi_chu(vault)
    assert sum(k.startswith(X.THU_MUC_CHU_DE + "/") for k in truoc) >= 3
    doi(goc, CU)
    doi(goc, GIUA)
    assert X.da_cu(vault, goc, N.BAY_GIO) == (False, ""), "dời tệp không đổi nội dung ⇒ vault không cũ"
    assert X.chay(N.args(vault, goc, ap_dung=True, im=True), N.BAY_GIO, N.cong_ok) == 0
    assert cac_ghi_chu(vault) == truoc


def test_ban_da_doi_giu_ket_qua_cong_lan_do_cuoi_ke_ca_khi_qua_han_va_cong_doi(tmp_path):
    rc, goc, vault = N.chay_dung(tmp_path, ba_ban())
    truoc = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))["nguon"]
    doi(goc, CU)
    sau_do = N.BAY_GIO + dt.timedelta(days=X.HAN_CONG_NGAY + 3)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(N.FAKE_CONG + "# bản cổng mới\n", encoding="utf-8")
    da_do = []

    def cong_do_neu_o_backups(duong, goc_):
        da_do.append(Path(duong).name)
        return {"ma": 1, "loi": ["thiếu chữ ký rút bài cạnh tệp"], "ly_do": ""} if "duplicates_" in str(duong) else N.cong_ok(duong, goc_)

    duoc, khong, nguon = X.thu_thap(goc, truoc, sau_do, cong_do_neu_o_backups)
    assert sorted(da_do) == [GIUA, MOI], "bản còn ở kho đo lại, bản lịch sử thì không"
    assert not khong and len(duoc) == 3
    for khoa in ("cong_ma", "cong_luc", "verify_sha", "sha"):
        assert nguon[CU][khoa] == truoc[CU][khoa], "ngày đo và bản cổng phải là của lần đo thật"
    assert nguon[MOI]["verify_sha"] != truoc[MOI]["verify_sha"]


def test_da_cu_khong_coi_ban_lich_su_la_het_han_nhung_van_canh_ban_con_trong_kho(tmp_path):
    rc, goc, vault = N.chay_dung(tmp_path, ba_ban())
    doi(goc, CU)
    sau_do = N.BAY_GIO + dt.timedelta(days=X.HAN_CONG_NGAY + 3)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(N.FAKE_CONG + "# bản cổng mới\n", encoding="utf-8")
    assert X.da_cu(vault, goc, sau_do) == (True, "cổng liêm chính đã đổi")
    assert X.chay(N.args(vault, goc, ap_dung=True, im=True), sau_do, N.cong_ok) == 0
    assert X.da_cu(vault, goc, sau_do) == (False, ""), "bản lịch sử mang dấu cổng cũ, đo quá hạn: không làm vault cũ mãi"
    cu, vi_sao = X.da_cu(vault, goc, sau_do + dt.timedelta(days=X.HAN_CONG_NGAY + 1))
    assert cu is True, "bản còn trong kho hết hạn thì vẫn phải đo lại"


def test_noi_dung_ban_da_doi_bi_sua_thi_phai_do_cong_lai(tmp_path):
    rc, goc, vault = N.chay_dung(tmp_path, ba_ban())
    nguon = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))["nguon"]
    p = doi(goc, CU)
    p.write_text(N.dash("Câu hỏi A đã sửa", [N.muc(pmid="111")], updated="2026-10-01"), encoding="utf-8")
    assert X.da_cu(vault, goc, N.BAY_GIO)[0] is True
    da_do = []
    X.thu_thap(goc, nguon, N.BAY_GIO, lambda d, g: da_do.append(Path(d).name) or N.cong_ok(d, g))
    assert da_do == ["EBM-Dashboards__" + CU]


@pytest.mark.parametrize("dot,thanh,ly_do", [
    ("duplicates_20261221", "", "đợt dời trước mốc đã rời vault từ lâu"),
    ("duplicates_cu", "", "thư mục không mang ngày"),
    (DOT, "EBM-Dashboards__" + CU.replace(".html", ".lan2.html"), "bản chép lần hai"),
    (DOT, "EBM_MASTER__" + CU, "không phải tệp từ EBM-Dashboards"),
])
def test_tep_ngoai_luat_khong_vao(tmp_path, dot, thanh, ly_do):
    goc = N.tao_goc(tmp_path, ba_ban())
    doi(goc, CU, dot, thanh)
    assert set(X.tep_dashboard(goc)) == {GIUA, MOI}, ly_do


def test_ban_da_doi_khong_bao_gio_thanh_ban_hien_hanh(tmp_path):
    """Chỉ lấy lại bản có bản MỚI HƠN cùng lát cắt còn trong kho: dời bản mới nhất, hoặc dời cả lát cắt, thì không dựng lại."""
    goc = N.tao_goc(tmp_path, {**ba_ban(), "WebDashboard_EBM_B_20261001.html": N.dash("Câu hỏi B", [N.muc(pmid="333")])})
    doi(goc, MOI)
    doi(goc, "WebDashboard_EBM_B_20261001.html")
    assert set(X.tep_dashboard(goc)) == {CU, GIUA}


def test_ban_trong_kho_thang_ban_trung_ten_o_backups(tmp_path):
    goc = N.tao_goc(tmp_path, ba_ban())
    p = doi(goc, CU)
    assert X.tep_dashboard(goc)[CU] == p and X.la_ban_da_doi(p)
    N.dat_goc(goc, CU, ba_ban()[CU])
    assert X.tep_dashboard(goc)[CU] == goc / "EBM-Dashboards" / CU and not X.la_ban_da_doi(X.tep_dashboard(goc)[CU])
    assert list(X.tep_dashboard(goc)) == [CU, GIUA, MOI], "thứ tự theo tên, không theo nơi chứa"
