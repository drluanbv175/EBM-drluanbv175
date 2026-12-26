# -*- coding: utf-8 -*-
"""Trang có tên đặt sẵn phải mang đúng tên đó ở Obsidian và Antifacts (26/12/2026). Ngoại tuyến, dữ liệu tổng hợp, không PII.

Ca thật: bác sĩ báo «Đo chức năng hô hấp» không thấy trong hệ thống và Obsidian. Trang có thật, nhưng máy đặt tên theo câu hỏi thành «Ở phòng khám
ngoại trú, đo chức năng hô hấp cho ai…», đứng cuối danh sách 240 trang."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import test_obsidian_the_kham_20261223 as TT  # noqa: E402

X, TI = TT.X, TT.TI
TEN, CAU = "Đo chức năng hô hấp", "Câu hỏi A"


def _nap(ten: str, duong: Path):
    spec = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


BA = _nap("_t_ba_ten_trang", TOOLS / "build_antifacts.py")


def test_tep_that_khai_dung_va_khong_trung_ten():
    chu = (TOOLS.parent / "sync" / TI.TEN_TEP_TEN_GOI).read_text(encoding="utf-8")
    bang = TI.doc_ten_trang(chu)
    assert bang["DoChucNangHoHap_NgoaiTru"] == TEN
    assert len({TI.khoa_ten(x) for x in bang.values()}) == len(bang), "hai trang cùng tên"
    goi = {TI.khoa_ten(x): k for k, ds in TI.doc_ten_goi(chu).items() for x in ds}
    assert all(goi.get(TI.khoa_ten(x), k) == k for k, x in bang.items()), "tên trang này là tên gọi khác của trang kia"
    assert TI.doc_ten_trang("{hỏng") == TI.doc_ten_trang("[]") == TI.doc_ten_trang("{}") == {}


def test_vault_dat_ten_trang_va_giu_cau_hoi(tmp_path, monkeypatch):
    goc, vault, chay = TT._vault_hai_ban(tmp_path, monkeypatch)
    assert (vault / X.VD.THU_MUC / (CAU + ".md")).exists()
    monkeypatch.setattr(X, "doc_chu_ten_goi", lambda: json.dumps({"ten_goi": {"A": ["AF"]}, "ten_trang": {"A": TEN}}))
    monkeypatch.setattr(X, "doc_cay_chuyen_khoa", lambda goc: {
        "do_duoc": True, "do_luc": "2026-12-01", "chuyen_khoa": [{"uuid": "S1", "ten": "Hô hấp", "nhom": ["U1"]}],
        "nhom": [{"group_id": 1, "uuid": "U1", "ten": "EBM · " + CAU, "rec": [1]}],
        "ban_ghi": {"1": ["111", "10.1000/aaa", "2026", False]}})
    assert chay() == 0
    trang = vault / X.VD.THU_MUC / (TEN + ".md")
    assert trang.exists() and not (vault / X.VD.THU_MUC / (CAU + ".md")).exists(), "trang đổi tên, không để lại bản tên cũ"
    chu = trang.read_text(encoding="utf-8")
    assert "# " + TEN in chu and CAU in chu, "câu hỏi đầy đủ vẫn nằm trong trang"
    assert "[%s](" % TEN in (vault / X.TEN_TRANG_DAU).read_text(encoding="utf-8")
    ck = next(p for p in vault.rglob("Chuyên khoa · Hô hấp.md")).read_text(encoding="utf-8")
    assert "### 5.1 " + TEN in ck and "«EBM · %s»" % CAU in ck, "trang chuyên khoa gọi tên đặt sẵn, vẫn chỉ đúng tên nhóm EndNote"
    assert not (vault / X.DUONG_HINH_ANH).exists(), "tên đặt sẵn của chủ đề thường không sinh trang hình ảnh"


@pytest.mark.parametrize("ten,mong", [
    ("EBM · Ở phòng khám ngoại trú, đo chức năng hô hấp cho ai, đo…", TEN),
    ("EBM · Ở phòng khám ngoại trú, đo chức năng hô hấp cho ai, đo thế nào", TEN),
    ("EBM · Ở phòng khám ngoại trú, tìm thiểu cơ ở ai…", ""),
    ("EBM · Ở phòng khám…", ""),
    ("EBM · Hen", "")])
def test_trang_chuyen_khoa_goi_dung_ten(ten, mong):
    class CD:
        slug = "DoChucNangHoHap_NgoaiTru_20261225"
        data = {"meta": {"question": "Ở phòng khám ngoại trú, đo chức năng hô hấp cho ai, đo thế nào"}}
    cay = {"nhom": [{"group_id": 1, "ten": ten}], "chuyen_khoa": []}
    x = X.gan_ten_doc(cay, [CD], {"DoChucNangHoHap_NgoaiTru": TEN})["nhom"][0]
    assert x["ten_doc"] == mong and x["ten"] == ten, "tên nhóm thật trong EndNote giữ nguyên"
    assert X.CK.ten_hien(x) == (mong or ten[len("EBM · "):])
    assert "ten_doc" not in cay["nhom"][0] and X.gan_ten_doc(cay, [CD], None) is cay


def test_antifacts_mot_dong_mot_ten_ban_moi_nhat(tmp_path, monkeypatch):
    for n in ("DoChucNangHoHap_NgoaiTru_20261225", "DoChucNangHoHap_NgoaiTru_20270110", "Khac_20261225"):
        (tmp_path / ("WebDashboard_EBM_VanDeCuThe_%s.html" % n)).write_text("<html></html>", encoding="utf-8")
    monkeypatch.setattr(BA, "DASH_DIR", tmp_path)
    monkeypatch.setattr(BA, "LIBRARY_JSON", tmp_path / "khong-co.json")
    monkeypatch.setattr(BA, "load_exclusions", lambda: set())
    ra = [u for u in BA.load_updates() if "DoChucNang" in u["file"]]
    assert [(u["title"], u["file"][-13:-5]) for u in ra] == [(TEN, "20270110")]
    assert len(BA.load_updates()) == 2, "chủ đề không có tên đặt sẵn vẫn hiện"
