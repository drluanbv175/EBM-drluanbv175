# -*- coding: utf-8 -*-
"""Chốt lượt lịch tháng tìm ứng viên khoảng trống chạy NỀN 180 nguồn (12/12/2026, nhóm G3).

Bác sĩ duyệt «Nâng và mở PR G3» (12/12/2026). Đo thật 12/12: 3 nguồn chạy thử mất 45 giây (≈ 9 giây/nguồn kể cả kiểm rút
bài) ⇒ 180 nguồn ≈ 27 phút, vượt trần 10 phút của một lệnh trong lượt lịch. Vì vậy bước 4c `--phong-ngay --top 180` phóng
một lượt `--ghi` ở nền rồi trả ngay. Các chốt dưới khoá: `--top` đi tới lượt con, khoá chống phóng chồng, phóng hỏng ⇒ ⚪ mã 2
(không đọc thành «không có ứng viên»), tiến trình cha không gọi mạng, lượt nền tự gia hạn khoá, và SKILL không chạy tìm
tiền cảnh. Toàn bộ không mạng, không tiến trình thật. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
SKILL = ROOT / "sync" / "scheduled-tasks" / "cap-nhat-thang-ebm" / "SKILL.md"
QUYEN = ROOT / "sync" / "quyen-lich-nen.json"
LENH_4C = "python3 tools/tim_chung_cu_khoang_trong.py --phong-ngay --top 1000"


def _nap():
    ten = "_tim_kt_phong_ngay_20261212"
    spec = importlib.util.spec_from_file_location(ten, TOOLS / "tim_chung_cu_khoang_trong.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


T = _nap()


@pytest.fixture
def khoa(tmp_path, monkeypatch):
    p = tmp_path / "khoa" / "tim.khoa"
    monkeypatch.setattr(T, "TEP_KHOA", p)
    return p


def _cam_mang(monkeypatch):
    def _no(*a, **k):
        raise AssertionError("tiến trình cha của --phong-ngay không được tìm/gọi mạng")
    for ten in ("tim", "thong_tin_nguon", "tim_mot_nguon", "gan_rut_bai", "khoang_trong_hien_hanh"):
        monkeypatch.setattr(T, ten, _no)


def test_phong_nen_truyen_top_vao_luot_con(tmp_path, khoa):
    lenh = []
    assert T.phong_nen(tmp_path, spawner=lenh.append, top=180) is True
    assert lenh[0][2:] == ["--ghi", "--top", "180", "--trong-nen", "--goc", str(tmp_path)]
    khoa.unlink()
    assert T.phong_nen(tmp_path, spawner=lenh.append) is True
    assert "--top" not in lenh[1], "không truyền top ⇒ lượt con giữ mặc định (đường --phong-nen của tu_sua_chua không đổi)"


def test_phong_ngay_tra_ngay_khong_mang(tmp_path, khoa, monkeypatch, capsys):
    _cam_mang(monkeypatch)
    goi = []
    monkeypatch.setattr(T, "phong_nen", lambda goc, spawner=None, top=None: goi.append((goc, top)) or True)
    assert T.main(["--phong-ngay", "--top", "180", "--goc", str(tmp_path)]) == 0
    assert goi == [(tmp_path.resolve(), 180)]
    ra = capsys.readouterr().out
    assert "tệp hiện có" in ra and "chưa có lượt tìm ứng viên" in ra and "⏳ Đã phóng lượt tìm ứng viên 180 nguồn" in ra


def test_phong_ngay_khong_phong_chong_khi_khoa_con_hieu_luc(tmp_path, khoa, monkeypatch, capsys):
    _cam_mang(monkeypatch)
    khoa.parent.mkdir(parents=True)
    khoa.write_text("1", encoding="utf-8")
    goi = []
    monkeypatch.setattr(T, "phong_nen", lambda *a, **k: goi.append(a) or True)
    assert T.main(["--phong-ngay", "--top", "180", "--goc", str(tmp_path)]) == 0
    assert goi == [], "khoá còn hiệu lực ⇒ không phóng chồng"
    assert "đang chạy ở nền" in capsys.readouterr().out


def test_phong_ngay_hong_la_trang_ma_2(tmp_path, khoa, monkeypatch, capsys):
    _cam_mang(monkeypatch)
    monkeypatch.setattr(T, "phong_nen", lambda *a, **k: False)
    assert T.main(["--phong-ngay", "--top", "180", "--goc", str(tmp_path)]) == 2
    loi = capsys.readouterr().err
    assert loi.startswith("⚪") and "KHÔNG phóng được" in loi


def test_luot_nen_tu_gia_han_khoa_sau_moi_nguon(tmp_path, khoa, monkeypatch):
    khoa.parent.mkdir(parents=True)
    khoa.write_text("1", encoding="utf-8")
    cu = time.time() - 3000
    os.utime(khoa, (cu, cu))
    monkeypatch.setattr(T, "khoang_trong_hien_hanh", lambda goc, cu_: ([object()], None))
    monkeypatch.setattr(T, "chon_nguon", lambda *a, **k: (["111", "222"], 0))
    monkeypatch.setattr(T, "gan_rut_bai", lambda *a, **k: None)
    thay = []

    def _tim(pmids, in_ra=print, **k):
        for p in pmids:
            in_ra("  nguồn %s" % p)
            thay.append(khoa.stat().st_mtime)
        return {}, len(pmids)

    monkeypatch.setattr(T, "tim", _tim)
    assert T.main(["--trong-nen", "--goc", str(tmp_path)]) == 0
    assert len(thay) == 2 and all(m > cu + 2000 for m in thay), "lượt nền phải gia hạn khoá sau mỗi nguồn"
    assert not khoa.exists(), "lượt nền xong thì gỡ khoá"


def test_skill_4c_phong_nen_khong_tim_tien_canh():
    dong = [x for x in SKILL.read_text(encoding="utf-8").splitlines() if x.startswith("4c. ")]
    assert len(dong) == 1 and dong[0].startswith("4c. `%s`" % LENH_4C)
    lenh = json.loads(QUYEN.read_text(encoding="utf-8"))["tac_vu"]["cap-nhat-thang-ebm"]["lenh"]
    tim = [x for x in lenh if "tim_chung_cu_khoang_trong.py" in x]
    assert tim == [LENH_4C], "lượt lịch tháng chỉ được khai lệnh phóng nền (180 nguồn tiền cảnh vượt trần 10 phút): %s" % tim
