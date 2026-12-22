#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt CAPA-20261202-02 (repo y khoa) — gói «kiểm đề cương khi đổi» của `tools/api_khi_can.py` bỏ quên LỚP TOÀN VĂN.

A12 (`kiem_noi_dung_trich_dan.py`) so câu khẳng định với TIÊU ĐỀ + ABSTRACT, nên mọi chi tiết chỉ có ở phương pháp/bảng
của toàn văn đều thành cờ. Phân xử bằng toàn văn ngày 02/12/2026: cờ A12 đúng 2/33 (BTM) và 0/24 (C1a). Lớp toàn văn
(`kiem_trich_dan_toan_van.py`, lượt 21/11 gỡ 8/12 cặp BTM) không nằm trong gói duyệt chi ⇒ không chạy («Toàn văn đã giải
quyết 0»). Vá: mỗi việc A12 kéo theo việc lớp toàn văn cùng đề tài, chạy SAU khi A12 ghi báo cáo mới (A12 còn chờ
Batch/lỗi ⇒ hoãn, không chi); A12 còn hiệu lực, còn mục chưa phân xử mà lớp toàn văn KHẲNG ĐỊNH chưa chạy cho đúng lượt
⇒ cũng cần; không khẳng định được ⇒ không thêm việc.

NGOẠI TUYẾN: công cụ y khoa là hàm giả tiêm vào; báo cáo ở tmp_path."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _nap(ten: str, duong: Path):
    if str(duong.parent) not in sys.path:
        sys.path.insert(0, str(duong.parent))
    sp = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


@pytest.fixture
def akc(tmp_path, monkeypatch):
    m = _nap(f"_akc_tv_{tmp_path.name}", HERE / "api_khi_can.py")
    monkeypatch.setattr(m, "SO", tmp_path / "so.json")
    return m


def _mea(tmp_path: Path, tt) -> Path:
    goc = tmp_path / "mea"
    (goc / "tools").mkdir(parents=True)
    (goc / "tools" / "duyet_kiem_may_api.py").write_text(
        f"def tinh_trang_tat_ca(goc):\n    return {tt!r}\n", encoding="utf-8", newline="\n")
    for ten in ("kiem_noi_dung_trich_dan.py", "phan_bien_may_de_cuong.py", "kiem_trich_dan_toan_van.py",
                "kiem_tong_quan_g0_api.py"):
        (goc / "tools" / ten).write_text("# giả\n", encoding="utf-8", newline="\n")
    return goc


def _json(goc: Path, study: str, ten: str, d) -> Path:
    tep = goc / "exports" / study / "kiem_may_api" / ten.format(study=study)
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(json.dumps(d) if not isinstance(d, str) else d, encoding="utf-8", newline="\n")
    return tep


def _a12(cu, chua):
    return {"loai": "A12", "ten": "A12", "cu": cu, "ly_do": "x", "chua_duyet": chua}


def _cap(can):
    return [(x["study"], x["loai"], x.get("sau_a12")) for x in can]


# ════════════════ phát hiện việc ════════════════
def test_a12_cu_keo_theo_lop_toan_van_chay_sau(tmp_path, akc):
    tt = [{"study": "btm", "bao_cao": [_a12(True, 33), {"loai": "PHAN_BIEN", "ten": "PB", "cu": True, "ly_do": "x"}]}]
    can, ly = akc.can_de_cuong(_mea(tmp_path, tt))
    assert ly == ""
    assert _cap(can) == [("btm", "A12", None), ("btm", "PHAN_BIEN", None), ("btm", "A12_TOAN_VAN", True)]
    assert "abstract" in can[-1]["ly_do"]


def test_chi_phan_bien_cu_thi_khong_co_lop_toan_van(tmp_path, akc):
    tt = [{"study": "btm", "bao_cao": [{"loai": "PHAN_BIEN", "ten": "PB", "cu": True, "ly_do": "x"}]}]
    can, _ = akc.can_de_cuong(_mea(tmp_path, tt))
    assert _cap(can) == [("btm", "PHAN_BIEN", None)]


def test_a12_hien_hanh_con_muc_chua_phan_xu_ma_toan_van_lech_luot(tmp_path, akc):
    goc = _mea(tmp_path, [{"study": "c1a", "bao_cao": [_a12(False, 5)]}])
    _json(goc, "c1a", "A12_KIEM_NOI_DUNG_{study}.json", {"luc": "2026-12-02T19:58:05"})
    _json(goc, "c1a", "A12_TOAN_VAN_{study}.json", {"a12_luc": "2026-11-21T09:13:12", "usd": 0.23})
    can, _ = akc.can_de_cuong(goc)
    assert _cap(can) == [("c1a", "A12_TOAN_VAN", False)]
    assert "5 mục chưa phân xử" in can[0]["ly_do"]


def test_a12_hien_hanh_chua_co_bao_cao_toan_van_la_khang_dinh_chua_chay(tmp_path, akc):
    goc = _mea(tmp_path, [{"study": "c1a", "bao_cao": [_a12(False, 2)]}])
    _json(goc, "c1a", "A12_KIEM_NOI_DUNG_{study}.json", {"luc": "2026-12-02T19:58:05"})
    can, _ = akc.can_de_cuong(goc)
    assert _cap(can) == [("c1a", "A12_TOAN_VAN", False)]


def test_moi_muc_da_phan_xu_thi_khong_chi_tien_cho_lop_toan_van(tmp_path, akc):
    goc = _mea(tmp_path, [{"study": "c1a", "bao_cao": [_a12(False, 0)]}])
    _json(goc, "c1a", "A12_KIEM_NOI_DUNG_{study}.json", {"luc": "2026-12-02T19:58:05"})
    can, _ = akc.can_de_cuong(goc)
    assert can == []


def test_toan_van_dung_luot_a12_thi_khong_can(tmp_path, akc):
    goc = _mea(tmp_path, [{"study": "c1a", "bao_cao": [_a12(False, 4)]}])
    _json(goc, "c1a", "A12_KIEM_NOI_DUNG_{study}.json", {"luc": "2026-12-02T19:58:05"})
    _json(goc, "c1a", "A12_TOAN_VAN_{study}.json", {"a12_luc": "2026-12-02T19:58:05", "usd": 0.2})
    can, _ = akc.can_de_cuong(goc)
    assert can == []


@pytest.mark.parametrize("a12", [None, "{hỏng", {"khong_co_luc": 1}])
def test_khong_khang_dinh_duoc_thi_khong_them_viec(tmp_path, akc, a12):
    goc = _mea(tmp_path, [{"study": "c1a", "bao_cao": [_a12(False, 4)]}])
    if a12 is not None:
        _json(goc, "c1a", "A12_KIEM_NOI_DUNG_{study}.json", a12)
    can, _ = akc.can_de_cuong(goc)
    assert can == [] and akc.toan_van_khop_luot_a12(goc, "c1a") is None


def test_a12_khong_khang_dinh_cu_thi_khong_them_lop_toan_van(tmp_path, akc):
    goc = _mea(tmp_path, [{"study": "c1a", "bao_cao": [_a12(None, 4)]}])
    _json(goc, "c1a", "A12_KIEM_NOI_DUNG_{study}.json", {"luc": "2026-12-02T19:58:05"})
    can, _ = akc.can_de_cuong(goc)
    assert can == []


# ════════════════ ước chi phí ════════════════
def test_uoc_lop_toan_van_theo_usd_that_cua_bao_cao_json(tmp_path, akc):
    goc = tmp_path / "mea"
    _json(goc, "btm", "A12_TOAN_VAN_{study}.json", {"usd": 1.10})
    assert akc.chi_phi_bao_cao(goc / "exports" / "btm" / "kiem_may_api" / "A12_TOAN_VAN_btm.json") == 1.10
    assert akc.uoc_de_cuong_mot({"study": "btm", "loai": "A12_TOAN_VAN"}, goc) == 1.32
    _json(goc, "c1a", "A12_TOAN_VAN_{study}.json", {"usd": 0.23})             # đo thật 21/11 ⇒ sàn thắng
    assert akc.uoc_de_cuong_mot({"study": "c1a", "loai": "A12_TOAN_VAN"}, goc) == akc.SAN_UOC_DE_CUONG["A12_TOAN_VAN"]
    assert akc.uoc_de_cuong_mot({"study": "moi", "loai": "A12_TOAN_VAN"}, goc) == akc.SAN_UOC_DE_CUONG["A12_TOAN_VAN"]


@pytest.mark.parametrize("noi_dung", ["{hỏng", json.dumps({"usd": "0.2"}), json.dumps({"usd": True}),
                                      json.dumps({"usd": -1}), json.dumps([1])])
def test_usd_json_khong_hop_le_la_khong_co_chi_phi(tmp_path, akc, noi_dung):
    tep = _json(tmp_path, "btm", "A12_TOAN_VAN_{study}.json", noi_dung)
    assert akc.chi_phi_bao_cao(tep) is None


def test_xet_cong_uoc_lop_toan_van_vao_goi_duyet(tmp_path, akc, monkeypatch):
    goc = _mea(tmp_path, [{"study": "btm", "bao_cao": [_a12(True, 33)]}])
    r = akc.xet({"tu_chay": {"de_cuong": False}}, ("de_cuong",), goc_mea=goc)["de_cuong"]
    assert [x["loai"] for x in r["can"]] == ["A12", "A12_TOAN_VAN"]
    assert r["uoc_usd"] == pytest.approx(akc.SAN_UOC_DE_CUONG["A12"] + akc.SAN_UOC_DE_CUONG["A12_TOAN_VAN"])


# ════════════════ chạy ════════════════
CAN = [{"study": "btm", "loai": "A12", "uoc_usd": 0.35},
       {"study": "btm", "loai": "A12_TOAN_VAN", "sau_a12": True, "uoc_usd": 0.30}]


def test_lop_toan_van_chay_sau_a12_dung_lenh(tmp_path, akc):
    lenh_da = []

    def chay(lenh, cwd, timeout):
        lenh_da.append(lenh)
        return 1, "có cặp cần xem"
    r = akc.chay_de_cuong([dict(x) for x in CAN], tmp_path, chay)
    assert [Path(lenh[1]).name for lenh in lenh_da] == ["kiem_noi_dung_trich_dan.py", "kiem_trich_dan_toan_van.py"]
    assert lenh_da[1][2:] == ["--study", "btm", "--goi-api"]          # lớp toàn văn không có Batch
    assert r["da_chay"] == 2 and r["hoan"] == [] and r["con_lai"] == 0


@pytest.mark.parametrize("ma_a12, duoi", [(4, "đã nộp batch, đang chờ"), (2, "lỗi mạng"),
                                          (1, 'Traceback (most recent call last):\n  File "x.py", line 3')])
def test_a12_chua_ghi_bao_cao_moi_thi_hoan_lop_toan_van_khong_chi(tmp_path, akc, ma_a12, duoi):
    lenh_da = []

    def chay(lenh, cwd, timeout):
        lenh_da.append(lenh)
        return ma_a12, duoi
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "kiem_noi_dung_trich_dan.py").write_text('"--batch" "--chi-lay"\n', encoding="utf-8")
    r = akc.chay_de_cuong([dict(x) for x in CAN], tmp_path, chay)
    assert all(Path(lenh[1]).name != "kiem_trich_dan_toan_van.py" for lenh in lenh_da)
    assert [h["loai"] for h in r["hoan"]] == ["A12_TOAN_VAN"] and r["con_lai"] == 0
    assert r["chi_usd"] == pytest.approx(0.35)                          # lớp toàn văn hoãn không tính chi
    assert "hoãn 1 lớp toàn văn" in akc._tom_tat(r)


def test_lop_toan_van_doc_lap_chay_khong_can_a12(tmp_path, akc):
    lenh_da = []

    def chay(lenh, cwd, timeout):
        lenh_da.append(lenh)
        return 0, ""
    r = akc.chay_de_cuong([{"study": "c1a", "loai": "A12_TOAN_VAN", "sau_a12": False, "uoc_usd": 0.30}], tmp_path,
                          chay)
    assert [Path(lenh[1]).name for lenh in lenh_da] == ["kiem_trich_dan_toan_van.py"] and r["da_chay"] == 1


def test_lop_toan_van_ma_2_la_khong_kiem_duoc_hien_ra(tmp_path, akc):
    r = akc.chay_de_cuong([{"study": "c1a", "loai": "A12_TOAN_VAN", "sau_a12": False, "uoc_usd": 0.30}], tmp_path,
                          lambda lenh, cwd, timeout: (2, "không có toàn văn nào"))
    k = r["chi_tiet"][0]
    assert not k["ok"] and r["ket_qua"] == "loi" and "không kiểm được" in k["ghi_chu"]


def test_tran_duyet_tinh_ca_lop_toan_van(tmp_path, akc):
    lenh_da = []

    def chay(lenh, cwd, timeout):
        lenh_da.append(lenh)
        return 1, ""
    r = akc.chay_de_cuong([dict(x) for x in CAN], tmp_path, chay, tran_usd=0.50)
    assert len(lenh_da) == 1 and "vượt trần" in r["dung"] and r["con_lai"] == 1


# ════════════════ kiểm tổng quan G0-T3/T4 (bác sĩ duyệt 6 việc gồm G0, gói từng không nhận diện) ════════════════
def test_bao_cao_g0_cu_duoc_nhan_dien_va_uoc_theo_chi_phi_that(tmp_path, akc):
    goc = _mea(tmp_path, [{"study": "btm", "bao_cao": [{"loai": "G0", "ten": "kiểm tổng quan tài liệu G0-T3/T4",
                                                        "cu": True, "ly_do": "G0_TONG_HOP đã đổi"}]}])
    tep = goc / "exports" / "btm" / "kiem_may_api" / "G0_KIEM_TONG_QUAN_btm.md"
    tep.parent.mkdir(parents=True)
    tep.write_text("# Kiểm tổng quan tài liệu G0 bằng máy — btm\n\n- Lúc 2026-11-18T19:27:25 · model `claude-sonnet-5-5` "
                   "· 15 lượt gọi (0 lỗi) · ~136,137 token vào + ~16,246 token ra ≈ 3.50 USD (claude-sonnet-5-5, gọi "
                   "trực tiếp)\n", encoding="utf-8", newline="\n")
    r = akc.xet({"tu_chay": {"de_cuong": False}}, ("de_cuong",), goc_mea=goc)["de_cuong"]
    assert [(x["study"], x["loai"]) for x in r["can"]] == [("btm", "G0")]
    assert r["can"][0]["uoc_usd"] == pytest.approx(4.20)                   # 3,50 × 1,2 > sàn
    assert akc.uoc_de_cuong_mot({"study": "c1a", "loai": "G0"}, goc) == akc.SAN_UOC_DE_CUONG["G0"]


def test_chay_g0_dung_cong_cu_khong_batch(tmp_path, akc):
    lenh_da = []

    def chay(lenh, cwd, timeout):
        lenh_da.append(lenh)
        return 1, ""
    r = akc.chay_de_cuong([{"study": "btm", "loai": "G0", "uoc_usd": 0.52}], tmp_path, chay)
    assert Path(lenh_da[0][1]).name == "kiem_tong_quan_g0_api.py" and lenh_da[0][2:] == ["--study", "btm", "--goi-api"]
    assert r["da_chay"] == 1 and r["so_loi"] == 0


# ════════════════ A12 kiểm HẾT đoạn khi đã duyệt chi (16/12/2026) ════════════════
def test_a12_duyet_chi_kiem_het_doan_khong_tran_200(tmp_path, akc):
    """Lượt duyệt chi 16/12/2026: A12 dùng trần mặc định `--toi-da 200` ⇒ bỏ C201–C202 của đề cương BTM (202 đoạn).
    Khi bác sĩ đã duyệt chi, lệnh A12 phải mang `--toi-da 0` (kiểm hết); công cụ khác không nhận cờ này."""
    lenh_da = []

    def chay(lenh, cwd, timeout):
        lenh_da.append(lenh)
        return 1, "có cặp cần xem"
    akc.chay_de_cuong([dict(x) for x in CAN] + [{"study": "btm", "loai": "PHAN_BIEN", "uoc_usd": 0.4}], tmp_path, chay)
    a12 = [lenh for lenh in lenh_da if Path(lenh[1]).name == "kiem_noi_dung_trich_dan.py"]
    assert len(a12) == 1
    i = a12[0].index("--toi-da")
    assert a12[0][i + 1] == "0" and a12[0][-1] in ("--goi-api", "--batch")
    khac = [lenh for lenh in lenh_da if Path(lenh[1]).name != "kiem_noi_dung_trich_dan.py"]
    assert khac and all("--toi-da" not in lenh for lenh in khac)
