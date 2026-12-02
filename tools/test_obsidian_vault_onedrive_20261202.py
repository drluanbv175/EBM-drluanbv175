"""Vault Obsidian trong OneDrive — ngoại lệ CÓ ĐIỀU KIỆN của rào `vault_hop_le` (02/12/2026).

Bác sĩ chọn đặt vault ở `OneDrive/Obsidian Vault` dù biết nguy cơ (OneDrive từng bật hộp «Remove», vault sinh lại hàng nghìn tệp).
Rào KHÔNG được bỏ: mặc định vẫn từ chối; chỉ thư mục bác sĩ tự khai ở `~/.ebm-obsidian-vault.json` (kèm chữ duyệt) mới được miễn,
và chỉ với cây OneDrive. Bộ test này khoá từng điều kiện của ngoại lệ — thiếu một điều kiện là phải bị từ chối.
"""
from __future__ import annotations

import importlib.util
import json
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


X = _nap("xuat_obsidian_od_dut", "xuat_obsidian.py")
LOI_DUYET = "Chuyển vault vào OneDrive/Obsidian Vault, chuyển ngay bất chấp tình trạng OneDrive"


@pytest.fixture
def mt(tmp_path, monkeypatch):
    """Máy giả: ~ = tmp/nha; OneDrive = tmp/OneDrive-Personal; repo/cây dữ liệu = OneDrive-Personal/Claude AI."""
    nha = tmp_path / "nha"
    nha.mkdir()
    od = tmp_path / "OneDrive-Personal"
    goc = od / "Claude AI"
    goc.mkdir(parents=True)
    monkeypatch.delenv("EBM_OBSIDIAN_VAULT", raising=False)
    monkeypatch.setattr(Path, "home", lambda: nha)
    return type("MT", (), {"nha": nha, "od": od, "goc": goc, "vault": od / "Obsidian Vault", "tmp": tmp_path})


def khai(nha: Path, **kw) -> None:
    d = {"vault": "", "cho_phep_onedrive": True, "duyet": LOI_DUYET, "ngay": "2026-12-02"}
    d.update(kw)
    (nha / X.TEN_TEP_KHAI_VAULT).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def hop_le(mt, vault=None, **kw):
    return X.vault_hop_le(vault or mt.vault, mt.goc, home=mt.nha)


# ───────────────────────────── mặc định vẫn đóng ─────────────────────────────
def test_khong_khai_thi_van_tu_choi_vault_trong_onedrive(mt):
    ok, ly_do = hop_le(mt)
    assert ok is False and "onedrive" in ly_do.lower()


def test_khai_dung_thi_cho_vault_trong_onedrive(mt):
    khai(mt.nha, vault=str(mt.vault))
    assert hop_le(mt) == (True, "")


def test_khai_chi_ap_cho_dung_thu_muc_da_khai(mt):
    khai(mt.nha, vault=str(mt.vault))
    ok, ly_do = hop_le(mt, mt.od / "Thu muc khac")
    assert ok is False and "onedrive" in ly_do.lower()
    ok2, _ = hop_le(mt, mt.vault / "con")          # thư mục con của vault đã khai KHÔNG được miễn lây
    assert ok2 is False


@pytest.mark.parametrize("khai_sai", [
    {"cho_phep_onedrive": False},
    {"cho_phep_onedrive": "true"},                  # chuỗi không phải true thật
    {"cho_phep_onedrive": 1},
    {"cho_phep_onedrive": None},
    {"duyet": ""},
    {"duyet": "   "},
    {"duyet": None},
])
def test_khai_thieu_dieu_kien_thi_van_tu_choi(mt, khai_sai):
    khai(mt.nha, vault=str(mt.vault), **khai_sai)
    assert hop_le(mt)[0] is False


def test_khai_thieu_truong_duyet_hoac_hong_thi_van_tu_choi(mt):
    (mt.nha / X.TEN_TEP_KHAI_VAULT).write_text(json.dumps({"vault": str(mt.vault), "cho_phep_onedrive": True}), encoding="utf-8")
    assert hop_le(mt)[0] is False
    for van in ("không phải JSON {", "[]", "null", '{"vault": 5}', '{"vault": ""}'):
        (mt.nha / X.TEN_TEP_KHAI_VAULT).write_text(van, encoding="utf-8")
        assert X.doc_khai_vault(mt.nha) is None
        assert hop_le(mt)[0] is False


def test_khai_o_may_khac_khong_co_tac_dung(mt):
    nha_khac = mt.tmp / "nha-khac"
    nha_khac.mkdir()
    khai(nha_khac, vault=str(mt.vault))
    assert hop_le(mt)[0] is False, "lời khai nằm ở ~ của máy khác (tham số home) không được tính"
    assert X.vault_hop_le(mt.vault, mt.goc, home=nha_khac) == (True, ""), "tham số home phải quyết định nơi đọc lời khai"


# ───────────────────────────── các rào còn lại không bị nới ─────────────────────────────
@pytest.mark.parametrize("ten_cay", ["Dropbox", "iCloud Drive", "Google Drive", "Mobile Documents", "GoogleDrive"])
def test_khai_khong_mien_cay_dong_bo_khac(mt, ten_cay):
    v = mt.tmp / ten_cay / "Obsidian Vault"
    khai(mt.nha, vault=str(v))
    ok, ly_do = hop_le(mt, v)
    assert ok is False and "đồng bộ" in ly_do


def test_khai_khong_mien_vault_lan_cay_khac_trong_duong_dan_onedrive(mt):
    v = mt.od / "Dropbox" / "Obsidian Vault"       # đường dẫn OneDrive nhưng lồng cây Dropbox
    khai(mt.nha, vault=str(v))
    assert hop_le(mt, v)[0] is False


@pytest.mark.parametrize("ten", ["Documents", "Desktop"])
def test_khai_khong_mien_documents_desktop(mt, ten):
    v = mt.nha / ten / "OneDrive-Personal" / "Obsidian Vault"
    khai(mt.nha, vault=str(v))
    ok, ly_do = hop_le(mt, v)
    assert ok is False and ten in ly_do


def test_khai_khong_mien_vault_long_voi_repo_hoac_cay_du_lieu(mt):
    for v in (mt.goc / "vault", mt.goc, mt.od):    # trong · trùng · là cha của cây dữ liệu
        khai(mt.nha, vault=str(v))
        ok, ly_do = hop_le(mt, v)
        assert ok is False and "lồng" in ly_do, v


def test_vault_ngoai_cay_dong_bo_luon_hop_le_khong_can_khai(mt):
    assert hop_le(mt, mt.tmp / "Obsidian-EBM") == (True, "")


# ───────────────────────────── chọn vault mặc định ─────────────────────────────
def test_vault_mac_dinh_thu_tu_env_roi_khai_roi_obsidian_ebm(mt, monkeypatch):
    assert X.vault_mac_dinh(mt.nha) == mt.nha / "Obsidian-EBM"
    khai(mt.nha, vault=str(mt.vault))
    assert X.vault_mac_dinh(mt.nha) == mt.vault
    monkeypatch.setenv("EBM_OBSIDIAN_VAULT", str(mt.tmp / "tu-env"))
    assert X.vault_mac_dinh(mt.nha) == mt.tmp / "tu-env"


def test_vault_mac_dinh_bo_qua_khai_hong(mt):
    (mt.nha / X.TEN_TEP_KHAI_VAULT).write_text("{hỏng", encoding="utf-8")
    assert X.vault_mac_dinh(mt.nha) == mt.nha / "Obsidian-EBM"


def test_cong_cu_chi_doc_tep_khai_khong_tu_tao_va_khong_sua(mt):
    X.vault_hop_le(mt.vault, mt.goc, home=mt.nha)
    X.vault_mac_dinh(mt.nha)
    assert not (mt.nha / X.TEN_TEP_KHAI_VAULT).exists(), "công cụ không được tự tạo lời khai của bác sĩ"
    khai(mt.nha, vault=str(mt.vault))
    truoc = (mt.nha / X.TEN_TEP_KHAI_VAULT).read_bytes()
    X.vault_hop_le(mt.vault, mt.goc, home=mt.nha)
    X.vault_mac_dinh(mt.nha)
    assert (mt.nha / X.TEN_TEP_KHAI_VAULT).read_bytes() == truoc


# ───────────────────────────── đầu-cuối qua điều phối ─────────────────────────────
def chay(mt, *tham_so):
    a = X.lap_parser().parse_args(["--goc-du-lieu", str(mt.goc), *tham_so])
    return X.chay(a)


def test_dau_cuoi_khong_khai_thi_ma_2_khong_tao_gi(mt, capsys):
    rc = chay(mt, "--vault", str(mt.vault), "--khoi-tao")
    err = capsys.readouterr().err
    assert rc == 2 and not mt.vault.exists()
    assert "Vault không hợp lệ" in err and X.TEN_TEP_KHAI_VAULT in err, "thông báo phải chỉ cách khai"


def test_dau_cuoi_khai_dung_thi_khoi_tao_trong_onedrive(mt):
    khai(mt.nha, vault=str(mt.vault))
    assert chay(mt, "--khoi-tao") == 0, "không --vault: phải lấy vault từ lời khai"
    assert (mt.vault / ".obsidian").is_dir()


def test_dau_cuoi_kiem_khong_co_vault_thi_khong_phan_nan_khi_chua_khai(mt):
    rc = chay(mt, "--kiem", "--im")
    assert rc == 0, "chưa bật Obsidian (không có vault) ≠ lỗi"
