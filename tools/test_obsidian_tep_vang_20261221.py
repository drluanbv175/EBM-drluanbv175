"""Chốt «tệp VẮNG không tự tạo lại» của `tools/xuat_obsidian.py` (21/12/2026).

Bác sĩ 21/12/2026, nguyên văn: «Hệ thống cập nhật chứng cứ cho thực hành lâm sàng với Obsidian bị lỗi phần lập bẩn đồ chỉ dẫn khiến
Onedrive lỗõi đồng bộ nên phải đưa ra ngoài.Hãy kiểm tra và chỉnh sửa lại» — rồi chỉ rõ «sơ đồ lập luận».

Đo thật (nhật ký SyncEngine giải mã bằng khoá cục bộ): bác sĩ dời «01 Chỉ mục/Sơ đồ lập luận» ra iCloud; lượt nền của bộ sinh thấy
176 tệp trong manifest vắng trên đĩa nên TẠO LẠI y hệt, đúng đường dẫn vừa xoá ⇒ OneDrive đi nhánh `HandleRecycledFile` cho cả 176
tệp (1.169 lượt qua 5 lần khởi động), sinh hai `FileAddition` cùng tên ⇒ `FoundSameNamesUnderFolder` ⇒ `disconnectDrive` ⇒ ứng dụng
tự tắt 4 lần trong 6 phút. Luật mới: tệp hệ đã sinh mà nay vắng KHÔNG được tự tạo lại; chỉ tạo lại khi có `--tao-lai-tep-vang`.

Dữ liệu giả hoàn toàn, không mạng, không đụng dữ liệu thật; khoá nền đặt vào thư mục tạm.
Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_obsidian_tep_vang_20261221.py

ĐÍNH CHÍNH 23/12/2026: tạo lại tệp vừa xoá không phải nguyên nhân làm OneDrive tự ngắt; nguyên nhân là hai tên tiếng Việt mà macOS không
xếp được thứ tự (`tools/ten_tep_onedrive.py`). Luật kiểm ở tệp này vẫn giữ vì tôn trọng việc bác sĩ đã dời hoặc xoá tệp.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("xuat_obsidian_tep_vang", REPO / "tools" / "xuat_obsidian.py")
X = importlib.util.module_from_spec(_spec)
sys.modules["xuat_obsidian_tep_vang"] = X
_spec.loader.exec_module(X)

BAY_GIO = dt.datetime(2026, 12, 21, 8, 0, 0)
SO_DO = "01 Chỉ mục/Sơ đồ lập luận/Tiên lượng loãng xương · sơ đồ.canvas"

FAKE_CONG = "import sys\nsys.exit(0)\n"


def muc(pmid, title="Mục thử", dec="consider"):
    return {"id": "X", "title": title, "source": "Nguồn thử", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
            "population": "Người lớn", "gradeSource": "GRADE thử", "gradeLevel": "mod", "decision": dec,
            "action": "Hành động thử", "references": ["Tài liệu thử"], "pmid": pmid}


def dash(question, items, ket_luan="Kết luận thử"):
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": question, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": "2026-10-20"},
            "summary": {"conclusion": ket_luan, "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": items}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


def tao_goc(tmp_path: Path) -> Path:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG, encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A.html").write_text(dash("Chủ đề A", [muc("111", "Mục A", "apply")]), encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").write_text(dash("Chủ đề B", [muc("222", "Mục B")]), encoding="utf-8")
    return goc


def cong_ok(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


def args(vault, goc, **kw):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())


@pytest.fixture
def da_sinh(tmp_path):
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 0
    return vault, goc


def _rel_chu_de(ten="B"):
    return "%s/%s.md" % (X.THU_MUC_CHU_DE, ten)


# ───────────────────────────── hàm ghi (đơn vị) ─────────────────────────────
def test_tep_trong_manifest_ma_vang_tren_dia_khong_bi_tao_lai_va_van_thuoc_he(tmp_path):
    vault = tmp_path / "v"
    vault.mkdir()
    mf = {"tep": {SO_DO: X.sha16("bản cũ")}}
    for ap_dung in (False, True):
        kq = X.ghi_ban_sao(vault, {SO_DO: "bản mới"}, mf, ap_dung=ap_dung, cho_phep_giam=True, dau_thoi_gian="t")
        assert kq["vang"] == [SO_DO] and kq["moi"] == 0 and kq["tao_lai"] == [], kq
        assert not (vault / SO_DO).exists(), "tệp bác sĩ/OneDrive đã dời đi bị bộ sinh TẠO LẠI (ap_dung=%s)" % ap_dung
        assert not (vault / "01 Chỉ mục").exists(), "không được dựng lại cả thư mục cha của tệp vắng"
        assert kq["tep_moi"] == {SO_DO: X.sha16("bản cũ")}, "manifest phải GIỮ băm cũ (hệ vẫn nhận tệp khi được đặt lại)"
        assert kq["xoa"] == 0 and kq["loi"] == []


def test_tao_lai_tep_vang_chi_khi_bac_si_yeu_cau(tmp_path):
    vault = tmp_path / "v"
    vault.mkdir()
    mf = {"tep": {SO_DO: X.sha16("bản cũ")}}
    kq = X.ghi_ban_sao(vault, {SO_DO: "bản mới"}, mf, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t", tao_lai_vang=True)
    assert kq["vang"] == [] and kq["tao_lai"] == [SO_DO] and kq["moi"] == 1, kq
    assert (vault / SO_DO).read_text(encoding="utf-8") == "bản mới"
    assert kq["tep_moi"] == {SO_DO: X.sha16("bản mới")}


def test_tep_moi_that_su_chua_tung_sinh_van_duoc_tao(tmp_path):
    """Hồi quy: tệp CHƯA có trong manifest (vấn đề mới, vault mới) vẫn được tạo như cũ — luật chỉ chặn tệp đã sinh rồi bị dời/xoá."""
    vault = tmp_path / "v"
    vault.mkdir()
    kq = X.ghi_ban_sao(vault, {SO_DO: "x"}, {"tep": {}}, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t")
    assert kq["moi"] == 1 and kq["vang"] == [] and kq["tao_lai"] == [] and (vault / SO_DO).exists()


def test_tep_vang_ma_het_duoc_sinh_thi_roi_khoi_manifest_khong_loi(tmp_path):
    vault = tmp_path / "v"
    vault.mkdir()
    kq = X.ghi_ban_sao(vault, {}, {"tep": {SO_DO: "0" * 16}}, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t")
    assert kq["tep_moi"] == {} and kq["vang"] == [] and kq["xoa"] == 0 and kq["loi"] == []


def test_dat_lai_dung_ban_cu_thi_he_nhan_lai_va_cap_nhat_binh_thuong(tmp_path):
    vault = tmp_path / "v"
    (vault / SO_DO).parent.mkdir(parents=True)
    (vault / SO_DO).write_text("bản cũ", encoding="utf-8")          # bác sĩ chép trả lại từ iCloud
    kq = X.ghi_ban_sao(vault, {SO_DO: "bản mới"}, {"tep": {SO_DO: X.sha16("bản cũ")}}, ap_dung=True, cho_phep_giam=True,
                       dau_thoi_gian="t")
    assert kq["vang"] == [] and kq["doi"] == 1 and kq["sua_tay_da_luu"] == 0
    assert (vault / SO_DO).read_text(encoding="utf-8") == "bản mới"


def test_nhom_theo_thu_muc():
    ds = ["01 Chỉ mục/Sơ đồ lập luận/a.canvas", "01 Chỉ mục/Sơ đồ lập luận/b.canvas", "03 Chủ đề/c.md", "00 Bắt đầu.md"]
    assert X.nhom_theo_thu_muc(ds) == "01 Chỉ mục/Sơ đồ lập luận (2) · (gốc vault) (1) · 03 Chủ đề (1)"
    assert X.nhom_theo_thu_muc(ds, toi_da=1) == "01 Chỉ mục/Sơ đồ lập luận (2) · … và 2 thư mục nữa"


# ───────────────────────────── OneDrive đổi tên tệp hệ vừa ghi (25/12/2026) ─────────────────────────────
# Windows cấm «:» trong tên tệp nên ở đó OneDrive dùng dấu khác; khuôn `R_THOI_DIEM` nhận cả hai dạng.
DOI_TEN = " (2026-12-25 16-16-33 +0000)" if os.name == "nt" else " (2026-12-25 16:16:33 +0000)"


def _doi_ten(vault: Path, rel: str, noi_dung: str) -> Path:
    p = vault / (rel + DOI_TEN)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(noi_dung, encoding="utf-8")
    return p


def test_onedrive_doi_ten_tep_vua_ghi_thi_tao_lai(tmp_path):
    vault = tmp_path / "v"
    p = _doi_ten(vault, SO_DO, "bản cũ")
    mf = {"tep": {SO_DO: X.sha16("bản cũ")}}
    thu = X.ghi_ban_sao(vault, {SO_DO: "bản mới"}, mf, ap_dung=False, cho_phep_giam=True, dau_thoi_gian="t")
    assert thu["doi_ten"] == {SO_DO: SO_DO + DOI_TEN} and not (vault / SO_DO).exists(), "chạy thử không được ghi"
    kq = X.ghi_ban_sao(vault, {SO_DO: "bản mới"}, mf, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t")
    assert kq["vang"] == [] and kq["tao_lai"] == [] and kq["moi"] == 1 and kq["doi_ten_da_dung"] == [SO_DO + DOI_TEN], kq
    assert (vault / SO_DO).read_text(encoding="utf-8") == "bản mới"
    assert p.read_text(encoding="utf-8") == "bản cũ", "không được đụng bản OneDrive đổi tên"


def test_ban_doi_ten_khong_phai_ban_he_ghi_lan_cuoi_thi_van_ton_trong_viec_xoa(tmp_path):
    """Bản xung đột cũ (nội dung khác bản ghi cuối) không chứng minh gì: trang vắng có thể do bác sĩ xoá."""
    vault = tmp_path / "v"
    _doi_ten(vault, SO_DO, "bản rất cũ")
    kq = X.ghi_ban_sao(vault, {SO_DO: "bản mới"}, {"tep": {SO_DO: X.sha16("bản cũ")}}, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t")
    assert kq["vang"] == [SO_DO] and kq["doi_ten"] == {} and not (vault / SO_DO).exists()


def test_ban_doi_ten_cua_tep_khac_khong_lam_bang_chung(tmp_path):
    vault = tmp_path / "v"
    _doi_ten(vault, SO_DO.replace("loãng xương", "gút"), "bản cũ")
    (vault / (SO_DO.replace(".canvas", " 2.canvas"))).write_text("bản cũ", encoding="utf-8")      # bản sao đánh số: khuôn khác
    kq = X.ghi_ban_sao(vault, {SO_DO: "bản mới"}, {"tep": {SO_DO: X.sha16("bản cũ")}}, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t")
    assert kq["vang"] == [SO_DO] and kq["doi_ten"] == {}


def test_moi_ban_doi_ten_chi_dung_mot_lan(da_sinh, capsys):
    """Trọn lượt: tạo lại một lần; sau đó bác sĩ xoá trang thì hệ KHÔNG tạo lại nữa dù bản đổi tên còn nằm đó."""
    vault, goc = da_sinh
    rel = _rel_chu_de()
    p = vault / rel
    ban = p.read_bytes()
    p.rename(vault / (rel + DOI_TEN))
    capsys.readouterr()
    assert X.chay(args(vault, goc, ap_dung=True, im=False), BAY_GIO, cong_ok) == 0
    assert p.read_bytes() == ban and "↻ 1 tệp bị OneDrive đổi tên" in capsys.readouterr().out
    mf = X.doc_manifest(vault)
    assert "vang" not in mf and mf["doi_ten_da_dung"] == [rel + DOI_TEN]
    p.unlink()                                                          # lần này là bác sĩ xoá
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 0
    assert not p.exists() and X.doc_manifest(vault)["vang"] == [rel]
    (vault / (rel + DOI_TEN)).unlink()                                  # bản đổi tên đã dọn ⇒ sổ không giữ khoá rác
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 0
    assert "doi_ten_da_dung" not in X.doc_manifest(vault)


# ───────────────────────────── trọn lượt `chay` (điểm nối) ─────────────────────────────
def test_luot_sinh_that_khong_tao_lai_tep_bac_si_da_doi_ra_ngoai(da_sinh, capsys):
    vault, goc = da_sinh
    rel = _rel_chu_de()
    p = vault / rel
    h_cu = X.doc_manifest(vault)["tep"][rel]
    p.unlink()                                                          # bác sĩ dời ra ngoài vault
    # dashboard B đổi nội dung ⇒ lượt nền thật sự chạy và có bản mới cho B — vẫn KHÔNG được tạo lại
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").write_text(dash("Chủ đề B", [muc("222", "Mục B")], "Kết luận MỚI"),
                                                                     encoding="utf-8")
    assert X.da_cu(vault, goc, BAY_GIO)[0]
    capsys.readouterr()
    assert X.chay(args(vault, goc, ap_dung=True, im=False), BAY_GIO, cong_ok) == 0
    ra = capsys.readouterr().out
    assert not p.exists(), "lượt sinh tạo lại tệp bác sĩ đã dời ra ngoài"
    mf = X.doc_manifest(vault)
    assert mf["tep"][rel] == h_cu and mf["vang"] == [rel], mf.get("vang")
    assert "vắng 1 (không tạo lại)" in ra and "⏸ 1 tệp" in ra and "--tao-lai-tep-vang" in ra, ra
    # chạy lại: không ghi gì, manifest y nguyên (KN-11)
    truoc = (vault / X.TEN_MANIFEST).read_bytes()
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 0
    assert (vault / X.TEN_MANIFEST).read_bytes() == truoc and not p.exists()


def test_luot_sinh_voi_co_tao_lai_tep_vang(da_sinh, capsys):
    vault, goc = da_sinh
    rel = _rel_chu_de()
    p = vault / rel
    ban = p.read_bytes()
    p.unlink()
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 0
    assert not p.exists()
    capsys.readouterr()
    assert X.chay(args(vault, goc, ap_dung=True, im=False, tao_lai_tep_vang=True), BAY_GIO, cong_ok) == 0
    assert p.read_bytes() == ban
    assert "vang" not in X.doc_manifest(vault)
    assert "↻ 1 tệp vắng đã được TẠO LẠI" in capsys.readouterr().out


def test_doi_khoa_ten_cu_chi_bo_khoa_khi_tep_con_nam_sau_ten_cu(tmp_path):
    """Thư mục tên cũ là liên kết tượng trưng (hệ không đổi tên nó): tệp CÒN sau tên cũ ⇒ không phải «vắng» ⇒ bỏ khoá để ghi mới
    ở tên mới; tệp không còn ở đâu cả (bác sĩ đã xoá) ⇒ giữ khoá ở tên mới ⇒ là «vắng», KHÔNG tạo lại."""
    vault = tmp_path / "vault"
    vault.mkdir()
    that = tmp_path / "noi-khac"
    that.mkdir()
    (that / "A.md").write_text("a\n", encoding="utf-8")
    try:
        os.symlink(that, vault / "Chủ đề", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("máy này không tạo được liên kết tượng trưng")
    (that / "C.md").write_text("c\n", encoding="utf-8")
    (vault / X.THU_MUC_CHU_DE).mkdir()
    (vault / X.THU_MUC_CHU_DE / "C.md").write_text("c\n", encoding="utf-8")   # tên mới đã có tệp ⇒ hệ vẫn nhận là của mình
    mf, ke_hoach = X.doi_ten_thu_muc(vault, {"tep": {"Chủ đề/A.md": "h1", "Chủ đề/B.md": "h2", "Chủ đề/C.md": "h3"}}, True)
    assert ke_hoach == [] and (vault / "Chủ đề").is_symlink()
    assert "%s/A.md" % X.THU_MUC_CHU_DE not in mf["tep"]
    assert mf["tep"]["%s/B.md" % X.THU_MUC_CHU_DE] == "h2"
    assert mf["tep"]["%s/C.md" % X.THU_MUC_CHU_DE] == "h3"
    assert not any(k.startswith("Chủ đề/") for k in mf["tep"])

def test_co_dong_lenh_ton_tai_va_mac_dinh_tat():
    assert X.lap_parser().parse_args([]).tao_lai_tep_vang is False
    assert X.lap_parser().parse_args(["--tao-lai-tep-vang"]).tao_lai_tep_vang is True
