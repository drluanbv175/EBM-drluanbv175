# -*- coding: utf-8 -*-
"""Hồi quy 29/11/2026 — tệp khoá của công cụ nền KHÔNG được nằm trong cây OneDrive.

Lỗi gốc đo thật: `state/chot-hoi-quy-nen.khoa` và `state/hom-viec.khoa` (khoá chống chạy chồng, sống vài phút rồi bị xoá)
nằm trong thư mục OneDrive. OneDrive kịp tải lên bản cloud rồi thấy tệp biến mất trên máy ⇒ ghi vào sổ SafeDelete ⇒ menu hiện
«Remove files from OneDrive? You recently deleted 2 files…» ở MỖI phiên mới, bác sĩ phải bấm tay. Khoá là của từng máy, nên đặt
ngoài OneDrive (`$EBM_KHOA_DIR` hoặc `~/.claude/ebm-khoa/`, cùng chỗ `tu_khoi_dong.py`).

Kiểm HÀNH VI trên mã sống: nạp từng công cụ trong tiến trình con sạch với HOME giả ⇒ đường dẫn khoá phải nằm ngoài REPO;
rồi chạy đường lấy-khoá thật và đo xem tệp `.khoa` xuất hiện ở đâu. Ngoại tuyến, không đụng home thật.
"""
from __future__ import annotations

import importlib.util as _ilu
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent

# (tệp công cụ, tên hằng số giữ đường dẫn khoá, tên tệp khoá)
CONG_CU = [
    ("chot_hoi_quy_nen.py", "TEP_KHOA", "chot-hoi-quy-nen.khoa"),
    ("hom_viec_mot_cua.py", "KHOA", "hom-viec.khoa"),
    ("canh_dung_luong_may.py", "TEP_KHOA", "canh-dung-luong-may.khoa"),
    ("day_do_song_cloud.py", "TEP_KHOA", "day-do-song-cloud.khoa"),   # 16/12/2026: đẩy đo sống ở nền
]

_DO = (
    "import importlib.util as u, json, sys;"
    "sp = u.spec_from_file_location('m', sys.argv[1]); m = u.module_from_spec(sp); sys.modules['m'] = m; sp.loader.exec_module(m);"
    "print(json.dumps(str(getattr(m, sys.argv[2]))))"
)


def _do_duong_dan_khoa(tep: str, hang: str, env_them: dict[str, str], bo: tuple[str, ...] = ()) -> Path:
    """Nạp công cụ trong tiến trình con sạch (đường dẫn khoá tính lúc import) rồi trả đường dẫn khoá."""
    env = {k: v for k, v in os.environ.items() if k not in bo}
    env.update(env_them)
    r = subprocess.run([sys.executable, "-c", _DO, str(TOOLS / tep), hang], capture_output=True, text=True,
                       env=env, cwd=str(REPO), timeout=60, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-800:]
    return Path(json.loads(r.stdout.strip().splitlines()[-1]))


def _trong(con: Path, cha: Path) -> bool:
    try:
        con.resolve().relative_to(cha.resolve())
        return True
    except ValueError:
        return False


@pytest.mark.parametrize("tep,hang,ten", CONG_CU)
def test_mac_dinh_khoa_nam_ngoai_cay_repo(tep, hang, ten, tmp_path):
    """Không đặt biến môi trường ⇒ khoá ở `~/.claude/ebm-khoa/` của HOME (giả), KHÔNG ở trong repo/OneDrive."""
    home = tmp_path / "home"
    home.mkdir()
    duong = _do_duong_dan_khoa(tep, hang, {"HOME": str(home), "USERPROFILE": str(home)}, bo=("EBM_KHOA_DIR",))
    assert duong == home / ".claude" / "ebm-khoa" / ten
    assert not _trong(duong, REPO), f"{tep}: khoá {duong} nằm TRONG cây repo (OneDrive) ⇒ hộp «Remove» tái phát"


@pytest.mark.parametrize("tep,hang,ten", CONG_CU)
def test_bien_moi_truong_ghi_de(tep, hang, ten, tmp_path):
    """`$EBM_KHOA_DIR` thắng mặc định (cùng quy ước với `tu_khoi_dong.py`)."""
    k = tmp_path / "khoa-rieng"
    duong = _do_duong_dan_khoa(tep, hang, {"EBM_KHOA_DIR": str(k)})
    assert duong == k / ten


def _nap_moi(ten_mod: str, tep: str, k: Path, monkeypatch):
    """Nạp bản mới của công cụ với `$EBM_KHOA_DIR` trỏ tới thư mục tạm."""
    monkeypatch.setenv("EBM_KHOA_DIR", str(k))
    sp = _ilu.spec_from_file_location(ten_mod, TOOLS / tep)
    m = _ilu.module_from_spec(sp)
    monkeypatch.setitem(sys.modules, ten_mod, m)
    sp.loader.exec_module(m)
    return m


def _khoa_trong(thu_muc: Path) -> list[str]:
    return sorted(p.name for p in thu_muc.rglob("*.khoa")) if thu_muc.exists() else []


def test_chot_hoi_quy_nen_lay_khoa_ngoai_state(tmp_path, monkeypatch):
    k, st = tmp_path / "k", tmp_path / "state"
    m = _nap_moi("_t_khoa_chot", "chot_hoi_quy_nen.py", k, monkeypatch)
    monkeypatch.setattr(m, "THU_MUC_STATE", st)
    assert m._lay_khoa() is True
    assert _khoa_trong(k) == ["chot-hoi-quy-nen.khoa"], "khoá phải được tạo ở thư mục khoá riêng của máy"
    assert _khoa_trong(st) == [], "KHÔNG được có tệp .khoa trong `state/` (cây OneDrive)"
    assert m._lay_khoa() is False, "khoá còn hạn ⇒ lượt thứ hai không được chạy chồng"


def test_hom_viec_lam_moi_khoa_ngoai_state(tmp_path, monkeypatch):
    k, st = tmp_path / "k", tmp_path / "state"
    m = _nap_moi("_t_khoa_hv", "hom_viec_mot_cua.py", k, monkeypatch)
    tep = st / "hv.json"
    thay: list[list[str]] = []

    class _Xong:
        returncode = 0

    def _chay_gia(*a, **kw):
        # Đang ở GIỮA lượt làm mới: khoá phải có mặt ở thư mục riêng, và không có ở `state/`.
        thay.append(_khoa_trong(k) + ["|"] + _khoa_trong(st))
        tep.write_text(json.dumps({"sinh_luc": "2026-11-29T00:00:00", "chet": [], "viec": []}), encoding="utf-8")
        return _Xong()

    monkeypatch.setattr(m.subprocess, "run", _chay_gia)
    # 30/11/2026: lam_moi còn đọc HEAD (git) để ghi `dau_head` — chặn ở đây vì phép thử này chỉ về CHỖ ĐẶT KHOÁ, và
    # `_chay_gia` giả lập DUY NHẤT lời gọi tu_de_xuat_viec (không để git chạy trên repo thật trong phép thử).
    monkeypatch.setattr(m, "dau_head", lambda goc=None: {})
    assert m.lam_moi(tep) == 0
    assert thay == [["hom-viec.khoa", "|"]], f"khoá ở sai chỗ giữa lượt chạy: {thay}"
    assert _khoa_trong(k) == [] and _khoa_trong(st) == [], "xong phải nhả khoá, không để lại tệp nào"


def test_canh_dung_luong_may_phong_nen_khoa_ngoai_state(tmp_path, monkeypatch):
    k = tmp_path / "k"
    m = _nap_moi("_t_khoa_cdl", "canh_dung_luong_may.py", k, monkeypatch)
    lenh: list[list[str]] = []
    assert m.phong_luot_nen(spawner=lenh.append) is True
    assert _khoa_trong(k) == ["canh-dung-luong-may.khoa"]
    assert not _trong(m.TEP_KHOA, REPO), "khoá nằm trong repo ⇒ OneDrive lại tải lên rồi thấy bị xoá"
    assert m.phong_luot_nen(spawner=lenh.append) is False and len(lenh) == 1


def test_khong_con_tep_khoa_nao_ghi_vao_state_cua_repo():
    """Quét NGUỒN: không công cụ nào được khai khoá dưới `REPO / "state"` (chặn người sau lặp lại lỗi)."""
    for tep, hang, _ten in CONG_CU:
        dong = [d for d in (TOOLS / tep).read_text(encoding="utf-8").splitlines()
                if d.lstrip().startswith(f"{hang} =") and not d.lstrip().startswith("#")]
        assert len(dong) == 1, f"{tep}: phải có đúng một dòng khai `{hang} =`"
        assert "THU_MUC_KHOA" in dong[0] and "state" not in dong[0], f"{tep}: khoá không được khai trong state/: {dong[0].strip()}"
