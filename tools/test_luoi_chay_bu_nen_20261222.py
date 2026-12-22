"""Lưới chạy bù gắn vào nhịp nền 15 phút (22/12/2026). Ngoại tuyến, không phóng tiến trình thật.

Vì sao có: kỳ giám sát bị lỡ chỉ được chạy bù khi có người mở phiên TRONG thư mục dự án (hook SessionStart). Nay nhịp nền sẵn
có hỏi thay — mặc định TẮT, chỉ bật khi có lời duyệt của bác sĩ (TQ-09).
"""
from __future__ import annotations

import datetime as dt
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


N = _load(_TOOLS / "nhip_tu_keo_nen.py", "nhip_tu_keo_nen_bu_20261222")
KHOP = "🟢 goc (master): khớp GitHub\n🟢 y-khoa (feat/x): khớp GitHub"
PHONG = ("🔴 LỊCH NỀN CÓ KỲ KHÔNG NỔ ĐÚNG HẸN\n\n🚀 TỰ KHỞI ĐỘNG: cập nhật guideline hằng tháng (quá hạn 40 ngày) — đã phóng ở nền\n"
         "   Chạy ở nền, không chặn phiên.")
GIAN = "⏸ TỰ KHỞI ĐỘNG giãn nhịp: quét quý — đã tự phóng 2 lần hôm nay; không tự phóng lại."
T0 = 1_797_900_000.0


class Chay:
    """Thay `_chay`: ghi mọi lệnh, trả kết quả theo tên công cụ."""

    def __init__(self, keo=(0, KHOP), an_toan=0, luoi=(0, "")):
        self.goi: list[list[str]] = []
        self.kq = {"tu_keo_repo.py": keo, "sync_safety_check.py": (an_toan, ""), "tu_khoi_dong.py": luoi}

    def __call__(self, lenh, cwd, han=0):
        self.goi.append([str(x) for x in lenh])
        return self.kq[Path(lenh[1]).name]

    def ten(self) -> list[str]:
        return [Path(l[1]).name for l in self.goi]


def _goc(tmp_path: Path, cau_hinh="bat", **them) -> Path:
    goc = tmp_path / "goc"
    (goc / "sync").mkdir(parents=True)
    if cau_hinh is not None:
        d = {"bat": cau_hinh == "bat", "chu_ky_gio": 6, "duyet": {"loi": "Bật lưới chạy bù"}, **them}
        noi = d if cau_hinh in ("bat", "tat") else cau_hinh
        (goc / N.TEP_CHAY_BU).write_text(noi if isinstance(noi, str) else json.dumps(noi, ensure_ascii=False), encoding="utf-8")
    return goc


def test_bat_va_cay_khop_thi_goi_luoi_dung_lenh(tmp_path):
    c = Chay(luoi=(0, PHONG))
    kq = N.buoc_chay_bu(_goc(tmp_path), True, {}, T0, c)
    assert c.ten() == ["sync_safety_check.py", "tu_khoi_dong.py"]
    assert c.goi[1][2:] == ["--phong", "--im-khi-on"]
    assert kq["trang_thai"] == "da_phong" and kq["luc"] == T0
    assert "🚀 TỰ KHỞI ĐỘNG" in kq["dong"] and "LỊCH NỀN" not in kq["dong"]


@pytest.mark.parametrize("cau_hinh", [None, "tat"])
def test_chua_bat_thi_khong_goi_gi(tmp_path, cau_hinh):
    c = Chay()
    assert N.buoc_chay_bu(_goc(tmp_path, cau_hinh), True, {}, T0, c)["trang_thai"] == "chua_bat"
    assert c.goi == []


@pytest.mark.parametrize("noi", ["{hỏng", "[]", '{"bat": "true"}', '{"bat": 1}'])
def test_cau_hinh_hong_noi_la_hong_va_khong_goi(tmp_path, noi):
    c = Chay()
    kq = N.buoc_chay_bu(_goc(tmp_path, noi), True, {}, T0, c)
    assert kq["trang_thai"] == "cau_hinh_hong" and "hỏng" in kq["dong"] and c.goi == []


@pytest.mark.parametrize("duyet", [None, {}, {"loi": "  "}, "có"])
def test_bat_ma_thieu_loi_duyet_thi_coi_nhu_tat(tmp_path, duyet):
    c = Chay()
    kq = N.buoc_chay_bu(_goc(tmp_path, duyet=duyet), True, {}, T0, c)
    assert kq["trang_thai"] == "cau_hinh_hong" and "lời duyệt" in kq["dong"] and c.goi == []


def test_tat_khan_thang_moi_cau_hinh(tmp_path):
    c = Chay()
    assert N.buoc_chay_bu(_goc(tmp_path), True, {}, T0, c, {"EBM_KHONG_CHAY_BU_NEN": "1"})["trang_thai"] == "tat_khan"
    assert c.goi == []


def test_nhuong_khi_cay_chua_khop_hoac_dong_bo_do_va_khong_doi_moc(tmp_path):
    goc = _goc(tmp_path)
    cu = {"luc": T0 - 7 * 3600}
    c = Chay()
    kq = N.buoc_chay_bu(goc, False, cu, T0, c)
    assert kq["trang_thai"] == "nhuong" and c.goi == [] and kq["luc"] == cu["luc"]
    for ma in (2, 99):
        c = Chay(an_toan=ma)
        kq = N.buoc_chay_bu(goc, True, cu, T0, c)
        assert kq["trang_thai"] == "nhuong" and "tu_khoi_dong.py" not in c.ten() and kq["luc"] == cu["luc"]
    c = Chay(an_toan=1)                                       # 🟡 (phiên khác vừa ghi) không chặn — như hook đầu phiên
    assert N.buoc_chay_bu(goc, True, cu, T0, c)["trang_thai"] == "khong_can"


def test_hoi_mot_lan_moi_chu_ky(tmp_path):
    goc = _goc(tmp_path)
    c = Chay()
    kq = N.buoc_chay_bu(goc, True, {"luc": T0 - 6 * 3600 + 1}, T0, c)
    assert kq["trang_thai"] == "giu" and c.goi == [] and kq["luc"] == T0 - 6 * 3600 + 1
    assert N.buoc_chay_bu(goc, True, {"luc": T0 - 6 * 3600}, T0, c)["trang_thai"] == "khong_can"


@pytest.mark.parametrize("ck,mong", [(1, 1), (48, 48), (0, 6), (49, 6), (True, 6), ("3", 6), (None, 6)])
def test_chu_ky_ngoai_khoang_ve_mac_dinh(tmp_path, ck, mong):
    assert N.doc_cau_hinh_chay_bu(_goc(tmp_path, chu_ky_gio=ck))["chu_ky_gio"] == mong


def test_ba_ket_qua_cua_luoi_khong_lan_nhau(tmp_path):
    goc = _goc(tmp_path)
    assert "không có việc quá hạn" in N.buoc_chay_bu(goc, True, {}, T0, Chay(luoi=(0, "🔴 LỊCH NỀN…")))["dong"]
    kq = N.buoc_chay_bu(goc, True, {}, T0, Chay(luoi=(1, GIAN)))
    assert kq["trang_thai"] == "qua_han_chua_phong" and "giãn nhịp" in kq["dong"]
    kq = N.buoc_chay_bu(goc, True, {}, T0, Chay(luoi=(2, "⚠ TỰ KHỞI ĐỘNG: x — không phóng được")))
    assert kq["trang_thai"] == "loi" and "mã 2" in kq["dong"] and "không phóng được" in kq["dong"]


def test_mot_luot_noi_day_ghi_trang_thai_va_khong_doi_ma_thoat(tmp_path, capsys):
    goc, log = _goc(tmp_path), tmp_path / "log"
    c = Chay(luoi=(2, ""))
    assert N.mot_luot(goc, log, c, lambda _: True, {}) == 0          # lưới lỗi không làm hỏng nhịp kéo
    st = N.doc_trang_thai(log)
    assert st["chay_bu"]["trang_thai"] == "loi"
    assert "chạy bù:" in (log / "tu-keo-nen.log").read_text(encoding="utf-8")
    c2 = Chay()
    N.mot_luot(goc, log, c2, lambda _: True, {})                     # lượt kế 15 phút sau: mốc được giữ qua tệp trạng thái
    assert c2.ten() == ["tu_keo_repo.py"] and N.doc_trang_thai(log)["chay_bu"]["trang_thai"] == "giu"
    capsys.readouterr()
    N.in_trang_thai(log)
    assert "chạy bù:" in capsys.readouterr().out


@pytest.mark.parametrize("keo", [(1, KHOP), (0, "🟡 goc: lạc hậu 2 commit — không tự kéo"), (0, "⚪ goc: chưa kiểm được (mạng)")])
def test_mot_luot_cay_khong_chac_khop_thi_nhuong(tmp_path, keo):
    c = Chay(keo=keo)
    N.mot_luot(_goc(tmp_path), tmp_path / "log", c, lambda _: True, {})
    assert c.ten() == ["tu_keo_repo.py"]
    assert N.doc_trang_thai(tmp_path / "log")["chay_bu"]["trang_thai"] == "nhuong"


def test_cau_hinh_trong_repo_hop_le_va_bat_thi_phai_co_loi_bac_si():
    d = json.loads((_TOOLS.parent / N.TEP_CHAY_BU).read_text(encoding="utf-8"))
    ch = N.doc_cau_hinh_chay_bu(_TOOLS.parent)
    assert ch["loi"] is None and ch["bat"] == d["bat"]
    if d["bat"]:
        assert d["duyet"]["loi"].strip() and d["duyet"]["loai_tham_quyen"] == "TQ-09"


def test_han_luot_an_toan_thuoc_theo_nhip_tuan_mot_con_so():
    """Bác sĩ 22/12/2026: «An toàn thuốc hằng tuần» ⇒ một chu kỳ tuần + 3 ngày ân hạn; ba nơi cùng một con số."""
    att = _load(_TOOLS / "an_toan_thuoc_tuan.py", "an_toan_thuoc_tuan_bu_20261222")
    tkd = _load(_TOOLS / "tu_khoi_dong.py", "tu_khoi_dong_bu_20261222")
    dotuoi = _load(_TOOLS / "kiem_do_tuoi_chung_cu.py", "kiem_do_tuoi_bu_20261222")
    assert tkd.OWNER["tuan"]["han_ngay"] == dotuoi.HAN_AN_TOAN_NGAY == att.HAN_NGAY == 10


def test_luot_an_toan_thuoc_chi_bi_phong_khi_qua_mot_ky_tuan(tmp_path, monkeypatch):
    tkd = _load(_TOOLS / "tu_khoi_dong.py", "tu_khoi_dong_bu2_20261222")
    log = tmp_path / "tuan.log"
    log.write_text("x", encoding="utf-8")
    monkeypatch.setattr(tkd, "OWNER", {"tuan": {**tkd.OWNER["tuan"], "log": log}})
    for cach, mong in ((7, []), (10, []), (11, [("tuan", 11)])):
        ngay = dt.date.today() - dt.timedelta(days=cach)
        monkeypatch.setattr(tkd, "_doc_trang_thai", lambda _log, n=ngay: (n, "PASS"))
        assert tkd.qua_han() == mong


def test_tep_bu_sau_han_noi_ro_khong_can_chay_lai(tmp_path):
    kln = _load(_TOOLS / "kiem_lich_nen.py", "kiem_lich_nen_bu_20261222")
    so = {"cua_so_ngay": 21, "tac_vu": [{"id": "thu", "cron": "45 18 * * 1", "tu_ngay": "2026-09-21", "grace_gio": 30,
                                         "dau_vet": {"loai": "file-ngay", "path": "ra/bao-cao-{ngay}.md"}}]}
    (tmp_path / "ra").mkdir()
    (tmp_path / "ra" / "bao-cao-2026-09-24.md").write_text("x", encoding="utf-8", newline="\n")   # kỳ 21/09, hạn hết 23/09
    ph = {p["ky"][:10]: p for p in kln.kiem(dt.datetime(2026, 9, 30, 12), so, tmp_path)["phat_hien"]}
    assert ph["2026-09-21"]["muc"] == "tre" and "KHÔNG cần «Run now» lại" in ph["2026-09-21"]["thong_diep"]
    assert ph["2026-09-28"]["muc"] == "lo" and "KHÔNG cần" not in ph["2026-09-28"]["thong_diep"]
