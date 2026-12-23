"""Chốt 21/12/2026: chốt BH49 không được ghi–xoá lặp lại MỘT tên cố định trong cây OneDrive.

Nhật ký OneDrive 21/12 cho thấy `EBM-Dashboards/.bh49-fixture.html` bị xử lý là tệp «tái chế» (`HandleRecycledFile`) mỗi lượt
chạy chốt hồi quy: tệp vừa xoá còn trong Thùng rác OneDrive thì lượt sau tạo lại đúng tên đó. Đó cũng là cơ chế làm OneDrive tự
ngắt ở vault (audit/nhat-ky/2026-12-21-onedrive-tep-tai-che-so-do-lap-luan.md). Test chạy hàm chốt hai lượt trên một repo tạm
(ngoài OneDrive), thay lệnh gọi cổng bằng hàm giả, và đòi: hai lượt dùng hai tên khác nhau, không sót tệp nháp nào.

ĐÍNH CHÍNH 23/12/2026: «tái chế» không phải cơ chế làm OneDrive tự ngắt (xem `tools/ten_tep_onedrive.py`); luật tên riêng vẫn giữ.
"""
from __future__ import annotations

import importlib.util
import subprocess
import types
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]


def _nap():
    spec = importlib.util.spec_from_file_location("chq_bh49_ten", GOC / "tools" / "chot_hoi_quy_bai_hoc.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_moi_luot_mot_ten_rieng_va_khong_sot_tep_nhap(tmp_path, monkeypatch):
    m = _nap()
    (tmp_path / "EBM-Dashboards").mkdir()
    monkeypatch.setattr(m, "REPO", tmp_path)
    ten: list[str] = []

    def gia(cmd, *a, **k):
        p = Path(cmd[2])
        assert p.is_file() and "ITEM-01" in p.read_text(encoding="utf-8"), "cổng phải được gọi trên tệp nháp đã ghi đủ"
        ten.append(p.name)
        return types.SimpleNamespace(stdout="", returncode=1)

    monkeypatch.setattr(subprocess, "run", gia)
    m.bh49_toan_van_va_rut_bai_theo_dinh_danh()
    m.bh49_toan_van_va_rut_bai_theo_dinh_danh()
    assert len(ten) == 2 and ten[0] != ten[1], ten
    assert all(t.startswith(".bh49-fixture-") and t.endswith(".html") for t in ten), ten
    assert list((tmp_path / "EBM-Dashboards").iterdir()) == []
