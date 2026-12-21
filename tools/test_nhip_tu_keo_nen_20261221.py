"""nhip_tu_keo_nen.py — nhịp tự kéo nền 15 phút trên Mac (21/12/2026). Ngoại tuyến.

Bác sĩ: «Đảm bảo hệ thống đồng bộ trên Github, Mac và luôn cập nhật đồng thời» (chọn «Làm cả gói»). Mọi lệnh con được thay bằng
hàm giả ghi lại lời gọi: kiểm rằng công cụ CHỈ gọi `tu_keo_repo.py --ap-dung` để kéo, và chỉ chép công cụ hub khi sổ Cổng B 🟢.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

_TOOLS = Path(__file__).resolve().parent


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


N = _load(_TOOLS / "nhip_tu_keo_nen.py", "nhip_tu_keo_nen_20261221")

RA_KHOP = "🟢 ebm-drluanbv175 (master): khớp GitHub\n🟢 medical-ebm-automation (feat/x): khớp GitHub"
RA_LECH = ("🟡 ebm-drluanbv175 (master): lạc hậu 4 commit — không tự kéo: có 1 commit cục bộ chưa đẩy — lệch hai phía, "
           "không tự gộp\n⬇ medical-ebm-automation (feat/x): đã kéo 2 commit (9464aaa1→1a38a9cb)")


class GiaChay:
    """Thay `_chay`: trả mã theo tên công cụ, ghi lại mọi lệnh."""

    def __init__(self, keo=(0, RA_KHOP), hub_kiem=0, so_b=0, hub_ap_dung=0):
        self.goi: list[list[str]] = []
        self.keo, self.hub_kiem, self.so_b, self.hub_ap_dung = keo, hub_kiem, so_b, hub_ap_dung

    def __call__(self, lenh, cwd, han=0):
        self.goi.append(list(lenh))
        ten = Path(lenh[1]).name
        if ten == "tu_keo_repo.py":
            return self.keo
        if ten == "dong_bo_cong_cu_hub.py":
            return (self.hub_ap_dung, "✓ đã chép 1 tệp") if "--ap-dung" in lenh else (self.hub_kiem, "lệch")
        if ten == "so_cong_b.py":
            return self.so_b, ""
        raise AssertionError(f"lệnh lạ: {lenh}")

    def co(self, ten: str, co_ap_dung: bool) -> bool:
        return any(Path(l[1]).name == ten and (("--ap-dung" in l) == co_ap_dung) for l in self.goi)


def _goc(tmp_path: Path, co_hub: bool = True) -> Path:
    goc = tmp_path / "goc"
    (goc / "tools").mkdir(parents=True)
    if co_hub:
        (goc / "EBM_MASTER").mkdir()
        (goc / "medical-ebm-automation" / "tools").mkdir(parents=True)
        (goc / "medical-ebm-automation" / "tools" / "so_cong_b.py").write_text("", encoding="utf-8")
    return goc


def test_keo_chi_qua_tu_keo_repo_ap_dung(tmp_path):
    gc = GiaChay()
    assert N.mot_luot(_goc(tmp_path), tmp_path / "log", gc, lambda _: True, {}) == 0
    keo = [l for l in gc.goi if Path(l[1]).name == "tu_keo_repo.py"]
    assert len(keo) == 1 and keo[0][2:] == ["--ap-dung"]
    assert not any(l[0] == "git" for l in gc.goi)                     # không tự gọi git: mọi rào an toàn nằm ở tu_keo_repo


def test_phien_cloud_khong_lam_gi(tmp_path):
    gc = GiaChay()
    assert N.mot_luot(_goc(tmp_path), tmp_path / "log", gc, lambda _: True, {"CLAUDE_CODE_REMOTE": "true"}) == 0
    assert gc.goi == []


def test_hub_lech_so_b_chua_xanh_thi_khong_chep(tmp_path):
    for ma_b in (1, 2, 3):
        gc = GiaChay(hub_kiem=1, so_b=ma_b)
        dong = N.buoc_hub(_goc(tmp_path / str(ma_b)), gc)
        assert "CHƯA chép" in dong
        assert not gc.co("dong_bo_cong_cu_hub.py", True)


def test_hub_lech_so_b_xanh_thi_chep(tmp_path):
    gc = GiaChay(hub_kiem=1, so_b=0)
    assert "đã chép" in N.buoc_hub(_goc(tmp_path), gc)
    assert gc.co("dong_bo_cong_cu_hub.py", True)


def test_hub_khop_khong_kiem_so_b(tmp_path):
    gc = GiaChay(hub_kiem=0)
    assert "khớp" in N.buoc_hub(_goc(tmp_path), gc)
    assert not any(Path(l[1]).name == "so_cong_b.py" for l in gc.goi)


def test_khong_thay_so_cong_b_thi_khong_chep(tmp_path):
    goc = _goc(tmp_path)
    (goc / "medical-ebm-automation" / "tools" / "so_cong_b.py").unlink()
    gc = GiaChay(hub_kiem=1)
    assert "chưa chép" in N.buoc_hub(goc, gc)
    assert not gc.co("dong_bo_cong_cu_hub.py", True)


def test_lech_hai_phia_bao_mot_lan_trong_6_gio(tmp_path):
    bao: list[str] = []
    gc = GiaChay(keo=(1, RA_LECH))
    log = tmp_path / "log"
    assert N.mot_luot(_goc(tmp_path), log, gc, lambda s: bao.append(s) or True, {}) == 1
    assert N.mot_luot(_goc(tmp_path / "b"), log, gc, lambda s: bao.append(s) or True, {}) == 1
    assert len(bao) == 1 and "CHƯA ĐẨY" in bao[0]
    st = json.loads((log / "tu-keo-nen.json").read_text(encoding="utf-8"))
    assert st["ma"] == 1 and len(st["keo"]["chua_day"]) == 1 and len(st["keo"]["da_keo"]) == 1
    assert "lệch hai phía" in (log / "tu-keo-nen.log").read_text(encoding="utf-8")


@pytest.mark.skipif(sys.platform == "win32", reason="khoá lượt dùng flock POSIX; Windows không chạy launchd")
def test_luot_dang_chay_thi_bo_qua(tmp_path):
    log = tmp_path / "log"
    with N.KhoaLuot(log / "tu-keo-nen.lock") as duoc:
        assert duoc
        gc = GiaChay()
        assert N.mot_luot(_goc(tmp_path), log, gc, lambda _: True, {}) == 2
        assert gc.goi == []


def test_trang_thai_chua_co_hoac_cu_khong_bao_xanh(tmp_path, capsys):
    log = tmp_path / "log"
    assert N.in_trang_thai(log) == 2
    N.mot_luot(_goc(tmp_path), log, GiaChay(), lambda _: True, {})
    assert N.in_trang_thai(log) == 0
    st = N.doc_trang_thai(log)
    assert N.in_trang_thai(log, bay_gio=st["epoch"] + N.TRANG_THAI_CU_GIAY + 1) == 2


def test_plist_chu_ky_15_phut_va_khong_ghi_vao_onedrive():
    import plistlib
    d = plistlib.loads(N.tao_plist("/usr/bin/python3", Path("/x/tools/nhip_tu_keo_nen.py")))
    assert d["StartInterval"] == 900 and d["Label"] == "vn.drluan.ebm-tu-keo-nen"
    assert "OneDrive" not in d["StandardErrorPath"]
    assert "OneDrive" not in str(N.THU_MUC_NHAT_KY)
