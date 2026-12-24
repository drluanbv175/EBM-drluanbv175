#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""`kiem_chung_cu_vuot_qua.py --file`: tệp không có, không đọc được hay không có khối DATA thì phải nói ra và trả mã 2 (24/12/2026).

Ca thật: chạy từ gốc repo với `--file WebDashboard_….html` thiếu tên thư mục. Lượt đọc hỏng bị bỏ qua, màn hình in «Dò 0 PMID», mã 0.
Người chạy tưởng đã dò. Ngoại tuyến, không PII."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
_sp = importlib.util.spec_from_file_location("_kcv_tep_1224", GOC / "tools" / "kiem_chung_cu_vuot_qua.py")
kcv = importlib.util.module_from_spec(_sp)
sys.modules["_kcv_tep_1224"] = kcv
_sp.loader.exec_module(kcv)

TEN = "WebDashboard_EBM_VanDeCuThe_ThuNghiem_20261224.html"
BANG = ('<script>\nconst DATA = {\n  items: [\n    { id: "ITEM-01", title: "A", decision: "apply", pmid: "11111111", dateVersion: "01/2020" }\n'
        '  ]\n};\n/* HẾT KHỐI DATA */\n</script>\n')


@pytest.fixture()
def kho(tmp_path, monkeypatch):
    if kcv._bst_kcvq.duong_cong_cu_pipeline("verify_dashboard.py", GOC) is None:
        pytest.skip("không có verify_dashboard.py: CHƯA KIỂM, không phải ĐẠT")
    d = tmp_path / "EBM-Dashboards"
    d.mkdir()
    monkeypatch.setattr(kcv, "DASH", d)
    monkeypatch.setattr(kcv, "_goi", lambda url, cho=25: {"linksets": [{"linksetdbs": []}]})
    monkeypatch.setattr(kcv.time, "sleep", lambda s: None)
    monkeypatch.chdir(tmp_path)
    return d


def _chay(monkeypatch, capsys, tmp_path, ten):
    man = tmp_path / "m.json"
    monkeypatch.setattr(sys, "argv", ["kiem_chung_cu_vuot_qua.py", "--file", ten, "--json-ra", str(man)])
    ma = kcv.main()
    return ma, capsys.readouterr().out, json.loads(man.read_text(encoding="utf-8"))


def test_tep_khong_co_thi_noi_ra_va_ma_2(kho, monkeypatch, capsys, tmp_path):
    ma, chu, man = _chay(monkeypatch, capsys, tmp_path, "WebDashboard_KhongCo.html")
    assert (ma, man["ket_luan"]) == (2, "KHONG_CO_TEP")
    assert "WebDashboard_KhongCo.html" in chu and "CHƯA dò gì" in chu
    assert "Dò 0 PMID" not in chu and "🟢" not in chu


def test_thieu_ten_thu_muc_van_tim_ra_bang(kho, monkeypatch, capsys, tmp_path):
    (kho / TEN).write_text(BANG, encoding="utf-8")
    ma, chu, man = _chay(monkeypatch, capsys, tmp_path, TEN)
    assert (ma, man["ket_luan"], man["so_pmid_do"]) == (0, "SACH", 1), chu


def test_duong_dan_da_go_dung_truoc_bang_cung_ten_trong_kho(kho, tmp_path):
    (kho / TEN).write_text(BANG, encoding="utf-8")
    (tmp_path / TEN).write_text(BANG, encoding="utf-8")
    assert kcv.chon_tep(str(tmp_path / TEN)) == tmp_path / TEN


def test_tep_khong_co_khoi_data_thi_khong_noi_nhu_da_do(kho, monkeypatch, capsys, tmp_path):
    (kho / TEN).write_text("<p>trang khác</p>", encoding="utf-8")
    ma, chu, man = _chay(monkeypatch, capsys, tmp_path, TEN)
    assert (ma, man["ket_luan"]) == (2, "KHONG_CO_DU_LIEU")
    assert "không có khối DATA" in chu


def test_tep_khong_doc_duoc_thi_noi_ra(kho, monkeypatch, capsys, tmp_path):
    (kho / TEN).write_text(BANG, encoding="utf-8")
    that = Path.read_text

    def hong(self, *a, **k):
        if self.name == TEN:
            raise OSError("đĩa bận")
        return that(self, *a, **k)
    monkeypatch.setattr(Path, "read_text", hong)
    ma, chu, man = _chay(monkeypatch, capsys, tmp_path, TEN)
    assert (ma, man["ket_luan"]) == (2, "KHONG_DOC_DUOC_TEP")
    assert "đĩa bận" in chu


def test_quet_ca_kho_van_bo_qua_tep_la(kho, monkeypatch, capsys, tmp_path):
    (kho / TEN).write_text(BANG, encoding="utf-8")
    (kho / "WebDashboard_Rong.html").write_text("<p></p>", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["kiem_chung_cu_vuot_qua.py"])
    assert kcv.main() == 0
    assert "Dò 1 PMID" in capsys.readouterr().out
