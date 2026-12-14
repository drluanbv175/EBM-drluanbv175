"""Chốt hồi quy 13/12/2026 — nhãn rút bài của ứng viên khoảng trống.

Sự cố đo thật: lượt `tim_chung_cu_khoang_trong.py --lam-lai --ghi` (734 nguồn, 1.730 ứng viên) gọi CLI rút bài MỘT lần với trần
240 giây; tra trọn 1.594 PMID mất 704 giây (1.592 ok) ⇒ tiến trình bị cắt, 1.724/1.730 ứng viên mang «⚠️ chưa kiểm rút bài»,
`hang_cho_ban_noi_tiep.py --ghi` ra 0 phiếu (trước đó 579). Hai lỗi chồng: (1) một lô duy nhất ⇒ quá trần là mất tất;
(2) `gan_rut_bai` coi «chưa kiểm» là đã có nhãn ⇒ không bao giờ tra lại. Các chốt dưới đây khoá: chia lô + trần mỗi lô + dừng sớm
khi nguồn sập; tra lại «chưa kiểm»; `--kiem-rut` tra lại mà không tìm lại PubMed, giữ `do_luc`; `tinh_trang` báo «cũ» khi còn
«chưa kiểm» để lượt nền tự tra lại; hàng chờ chỉ lệnh sửa. Không gọi mạng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


DC = _nap("_dccm_rut_lo_20261213", "dat_canh_chung_cu_moi.py")
KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
T = _nap("_tim_kt_rut_lo_20261213", "tim_chung_cu_khoang_trong.py")
H = _nap("_hang_cho_rut_lo_20261213", "hang_cho_ban_noi_tiep.py")

CHUA = "⚠️ chưa kiểm rút bài"


def _pm(n: int) -> list[str]:
    return [str(10_000_000 + i) for i in range(n)]


def _goi_ok(ghi: list):
    def goi(lo):
        ghi.append(list(lo))
        return {p: {"status": "ok"} for p in lo}
    return goi


# ───────────────────────────── _tra_rut_bai theo lô ─────────────────────────────
def test_chia_lo_dung_kich_thuoc_va_moi_pmid_co_phan_quyet():
    ghi: list = []
    nhan = DC._tra_rut_bai(_pm(120), goi=_goi_ok(ghi), lo=50)
    assert [len(x) for x in ghi] == [50, 50, 20]
    assert all(v.startswith("✓ không phát hiện rút bài") for v in nhan.values()) and len(nhan) == 120


def test_lo_mac_dinh_50_va_tran_moi_lo():
    assert DC.LO_RUT_BAI == 50 and DC.TRAN_GIAY_LO_RUT == 240 and DC.DUNG_SAU_LO_HONG == 2
    ghi: list = []
    DC._tra_rut_bai(_pm(101), goi=_goi_ok(ghi))
    assert [len(x) for x in ghi] == [50, 50, 1]


def test_mot_lo_qua_tran_chi_mat_dung_lo_do():
    goi_lan = []

    def goi(lo):
        goi_lan.append(lo)
        if len(goi_lan) == 2:
            raise subprocess.TimeoutExpired("cli", 240)
        return {p: {"status": "ok"} for p in lo}

    pm = _pm(150)
    nhan = DC._tra_rut_bai(pm, goi=goi, lo=50)
    assert len(goi_lan) == 3
    assert all(nhan[p] == CHUA for p in pm[50:100])
    assert all(nhan[p].startswith("✓") for p in pm[:50] + pm[100:])


def test_hai_lo_lien_hong_thi_dung_som():
    goi_lan = []

    def goi(lo):
        goi_lan.append(lo)
        raise subprocess.TimeoutExpired("cli", 240)

    nhan = DC._tra_rut_bai(_pm(500), goi=goi, lo=50)
    assert len(goi_lan) == 2, "nguồn sập thì dừng sau 2 lô, không treo 10 lô × 240 giây"
    assert set(nhan.values()) == {CHUA}


def test_lo_khong_phan_quyet_nao_tinh_la_hong_va_lo_tot_xen_giua_dat_lai():
    goi_lan = []

    def goi(lo):
        goi_lan.append(lo)
        if len(goi_lan) % 2:  # lô 1, 3: trả JSON rỗng (không phán quyết) — lô 2, 4: ok
            return {}
        return {p: {"status": "ok"} for p in lo}

    nhan = DC._tra_rut_bai(_pm(200), goi=goi, lo=50)
    assert len(goi_lan) == 4, "lô tốt xen giữa phải đặt lại bộ đếm hỏng liền"
    assert sum(v.startswith("✓") for v in nhan.values()) == 100


def test_trang_thai_la_va_pmid_la_khong_thanh_ok():
    def goi(lo):
        return {lo[0]: {"status": "unknown"}, lo[1]: {"status": "retracted", "nature": "Retraction", "notice_pmid": "42"},
                lo[2]: {"status": "expression_of_concern"}, "99999999": {"status": "ok"}}

    pm = _pm(3)
    nhan = DC._tra_rut_bai(pm, goi=goi, lo=50)
    assert nhan[pm[0]] == CHUA
    assert nhan[pm[1]].startswith("🔴 Retraction — notice PMID 42")
    assert nhan[pm[2]].startswith("🔴 expression_of_concern")
    assert "99999999" not in nhan


def test_thieu_cli_tra_ve_chua_kiem_khong_goi_lai(tmp_path, monkeypatch):
    goi_lan = []

    def goi(lo):
        goi_lan.append(lo)
        raise FileNotFoundError("cli")

    nhan = DC._tra_rut_bai(_pm(300), goi=goi, lo=50)
    assert len(goi_lan) == 1 and set(nhan.values()) == {CHUA}


def test_goi_cli_that_chia_lo_va_dat_tran_moi_lo(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    cli = repo / "medical-ebm-automation" / "tools" / "check_citation_retraction.py"
    cli.parent.mkdir(parents=True)
    cli.write_text("", encoding="utf-8")
    monkeypatch.setattr(DC, "REPO", repo)
    goi: list = []

    class _Kq:
        def __init__(self, lenh):
            ds = lenh[lenh.index("--pmids") + 1].split(",")
            self.stdout = json.dumps({p: {"status": "ok"} for p in ds})

    def _run(lenh, **kw):
        goi.append((lenh, kw.get("timeout")))
        return _Kq(lenh)

    monkeypatch.setattr(DC.subprocess, "run", _run)
    nhan = DC._tra_rut_bai(_pm(120))
    assert len(goi) == 3 and {t for _, t in goi} == {240}
    assert [len(lenh[lenh.index("--pmids") + 1].split(",")) for lenh, _ in goi] == [50, 50, 20]
    assert all(v.startswith("✓") for v in nhan.values())


# ───────────────────────────── gan_rut_bai tra lại «chưa kiểm» ─────────────────────────────
def test_gan_rut_bai_tra_lai_chua_kiem_giu_nhan_da_co():
    ket = {"PMID:1": {"do_duoc": True, "ung_vien": [
        {"pmid": "1", "rut": "✓ không phát hiện rút bài (tra 2026-12-01)"},
        {"pmid": "2", "rut": CHUA},
        {"pmid": "3"},
        {"pmid": "4", "rut": "🔴 retracted — notice PMID 9; ĐỌC PHÁN QUYẾT trước khi dùng"}]}}
    hoi = []

    def ham(pmids):
        hoi.append(list(pmids))
        return {p: "✓ mới" for p in pmids}

    T.gan_rut_bai(ket, ham_rut=ham)
    assert hoi == [["2", "3"]]
    assert [u["rut"] for u in ket["PMID:1"]["ung_vien"]] == [
        "✓ không phát hiện rút bài (tra 2026-12-01)", "✓ mới", "✓ mới",
        "🔴 retracted — notice PMID 9; ĐỌC PHÁN QUYẾT trước khi dùng"]
    assert T.dem_chua_kiem(ket) == 0


def test_dem_chua_kiem():
    ket = {"a": {"ung_vien": [{"pmid": "1", "rut": CHUA}, {"pmid": "2"}, {"pmid": "3", "rut": "✓"}]}, "b": {"ung_vien": None}}
    assert T.dem_chua_kiem(ket) == 2


# ───────────────────────────── tinh_trang ─────────────────────────────
def _tep(du_lieu: dict) -> dict:
    return json.loads(json.dumps(du_lieu))


def test_tinh_trang_con_chua_kiem_la_cu_de_luot_nen_tra_lai():
    hom_nay = dt.date(2026, 12, 13)
    tep = {"do_luc": "2026-12-13", "ket": {"PMID:1": {"do_duoc": True, "ung_vien": [{"pmid": "2", "rut": CHUA}]}}}
    cu_qua, mo_ta = T.tinh_trang(_tep(tep), hom_nay)
    assert cu_qua and "1 ứng viên «chưa kiểm rút bài»" in mo_ta and mo_ta.endswith("⇒ tra lại rút bài")
    tep["ket"]["PMID:1"]["ung_vien"][0]["rut"] = "✓ không phát hiện rút bài (tra 2026-12-13)"
    cu_qua, mo_ta = T.tinh_trang(_tep(tep), hom_nay)
    assert not cu_qua and "chưa kiểm" not in mo_ta


# ───────────────────────────── main --kiem-rut ─────────────────────────────
def _goc_co_tep(tmp_path, ket: dict, do_luc: str = "2026-12-01") -> Path:
    goc = tmp_path / "goc"
    (goc / "state").mkdir(parents=True)
    (goc / "state" / KT.TEN_TEP_UNG_VIEN).write_text(json.dumps({"phien_ban": 1, "do_luc": do_luc, "ket": ket}),
                                                     encoding="utf-8")
    return goc


def _doc(goc: Path) -> dict:
    return json.loads((goc / "state" / KT.TEN_TEP_UNG_VIEN).read_text(encoding="utf-8"))


def _gan_gia(monkeypatch, nhan_cho=lambda p: "✓ không phát hiện rút bài (tra 2026-12-13)"):
    goc_ham = T.gan_rut_bai
    hoi: list = []

    def gan(ket, ham_rut=None, goc=None):
        def ham(pmids):
            hoi.append(list(pmids))
            return {p: nhan_cho(p) for p in pmids}
        return goc_ham(ket, ham_rut=ham)

    monkeypatch.setattr(T, "gan_rut_bai", gan)
    return hoi


def test_kiem_rut_ghi_doi_nhan_giu_ngay_tim_va_go_khoa(tmp_path, monkeypatch):
    khoa = tmp_path / "khoa"
    monkeypatch.setattr(T, "TEP_KHOA", khoa)
    goc = _goc_co_tep(tmp_path, {"PMID:1": {"do_duoc": True, "do_luc": "2026-12-01",
                                            "ung_vien": [{"pmid": "7", "rut": CHUA}, {"pmid": "8", "rut": "✓ cũ"}]}})
    monkeypatch.setattr(T, "khoang_trong_hien_hanh", lambda *a: (_ for _ in ()).throw(AssertionError("không được tìm lại")))
    hoi = _gan_gia(monkeypatch)
    assert T.main(["--kiem-rut", "--ghi", "--goc", str(goc)]) == 0
    du = _doc(goc)
    assert hoi == [["7"]]
    assert [u["rut"] for u in du["ket"]["PMID:1"]["ung_vien"]] == ["✓ không phát hiện rút bài (tra 2026-12-13)", "✓ cũ"]
    assert du["do_luc"] == "2026-12-01", "không tìm lại thì không đổi ngày tìm (che tín hiệu «cũ»)"
    assert du["rut_tra_lai_luc"] == dt.date.today().isoformat()
    assert not khoa.exists()


def test_kiem_rut_chay_thu_khong_ghi_va_ma_2_khi_con_chua_kiem(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "TEP_KHOA", tmp_path / "khoa")
    goc = _goc_co_tep(tmp_path, {"PMID:1": {"do_duoc": True, "ung_vien": [{"pmid": "7", "rut": CHUA}]}})
    _gan_gia(monkeypatch, nhan_cho=lambda p: None)
    truoc = (goc / "state" / KT.TEN_TEP_UNG_VIEN).read_text(encoding="utf-8")
    assert T.main(["--kiem-rut", "--goc", str(goc)]) == 2
    assert (goc / "state" / KT.TEN_TEP_UNG_VIEN).read_text(encoding="utf-8") == truoc


def test_kiem_rut_khong_chay_chong_luot_nen(tmp_path, monkeypatch):
    khoa = tmp_path / "khoa"
    khoa.write_text("123", encoding="utf-8")
    monkeypatch.setattr(T, "TEP_KHOA", khoa)
    goc = _goc_co_tep(tmp_path, {"PMID:1": {"do_duoc": True, "ung_vien": [{"pmid": "7", "rut": CHUA}]}})
    hoi = _gan_gia(monkeypatch)
    assert T.main(["--kiem-rut", "--ghi", "--goc", str(goc)]) == 0
    assert hoi == [] and khoa.exists(), "khoá của lượt nền phải còn nguyên"
    assert _doc(goc)["ket"]["PMID:1"]["ung_vien"][0]["rut"] == CHUA


def test_kiem_rut_chua_co_tep_ma_3(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "TEP_KHOA", tmp_path / "khoa")
    goc = tmp_path / "goc"
    (goc / "state").mkdir(parents=True)
    assert T.main(["--kiem-rut", "--goc", str(goc)]) == 3


def test_luot_khong_co_nguon_de_tim_van_tra_lai_chua_kiem(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "TEP_KHOA", tmp_path / "khoa")
    goc = _goc_co_tep(tmp_path, {"PMID:1": {"do_duoc": True, "ung_vien": [{"pmid": "7", "rut": CHUA}]}})
    monkeypatch.setattr(T, "khoang_trong_hien_hanh", lambda goc_, cu_: ([object()], None))
    monkeypatch.setattr(T, "chon_nguon", lambda *a, **k: ([], 0))
    hoi = _gan_gia(monkeypatch)
    assert T.main(["--ghi", "--goc", str(goc)]) == 0
    assert hoi == [["7"]] and _doc(goc)["ket"]["PMID:1"]["ung_vien"][0]["rut"].startswith("✓")


def test_luot_tim_co_ghi_tra_lai_ca_chua_kiem_cua_luot_truoc(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "TEP_KHOA", tmp_path / "khoa")
    goc = _goc_co_tep(tmp_path, {"PMID:9": {"do_duoc": True, "do_luc": "2026-12-01",
                                            "ung_vien": [{"pmid": "7", "rut": CHUA}]}})
    monkeypatch.setattr(T, "khoang_trong_hien_hanh", lambda goc_, cu_: ([object()], None))
    monkeypatch.setattr(T, "chon_nguon", lambda *a, **k: (["111"], 0))
    monkeypatch.setattr(T, "tim", lambda pmids, **k: ({"PMID:111": {"do_duoc": True, "ung_vien": [{"pmid": "5"}]}}, 1))
    hoi = _gan_gia(monkeypatch)
    assert T.main(["--ghi", "--goc", str(goc)]) == 0
    du = _doc(goc)
    assert ["5"] in hoi and ["7"] in hoi
    assert du["ket"]["PMID:9"]["ung_vien"][0]["rut"].startswith("✓")
    assert du["ket"]["PMID:111"]["ung_vien"][0]["rut"].startswith("✓")


# ───────────────────────────── hàng chờ chỉ lệnh sửa ─────────────────────────────
def _hc(chua_ro: int) -> dict:
    dem = {"khoang_trong": 3, "khoang_trong_co_ung_vien": 0, "chua_tim": 0, "khong_hoi_duoc": 0, "khong_ro_nam_nguon": 0,
           "khong_phai_sr_ma_guideline": 0, "khong_moi_hon": 0, "chua_ro_rut_bai": chua_ro}
    return {"dem": dem, "nguon_ung_vien": {"do_luc": "2026-12-13"}, "tong_uoc_tinh_token": {"nhan": "0"}, "so_phieu": 0,
            "tran_ngan_sach": None, "toan_van": {}, "phieu": []}


def test_hang_cho_chi_lenh_tra_lai_khi_con_chua_ro_rut_bai(capsys):
    H.in_bao_cao(_hc(1258), "chạy khô", 3)
    ra = capsys.readouterr().out
    assert "1258 ứng viên «chưa kiểm rút bài» bị loại khỏi phiếu" in ra
    assert "python3 tools/tim_chung_cu_khoang_trong.py --kiem-rut --ghi" in ra
    H.in_bao_cao(_hc(0), "chạy khô", 3)
    assert "--kiem-rut" not in capsys.readouterr().out


# 14/12/2026 — ứng viên mang tín hiệu DƯƠNG («🔴 expression_of_concern», PMID 39233046) bị đếm vào «chưa rõ rút bài» và kèm
# lệnh --kiem-rut thừa. Tín hiệu dương là kết luận: đếm riêng, không gợi ý tra lại, vẫn loại khỏi phiếu.
def test_tin_hieu_rut_duong_dem_rieng_khong_phai_chua_kiem():
    rec = {"nam_goc": 2020, "ung_vien": [
        {"pmid": "1", "loai": "Phân tích gộp", "nam": 2025, "rut": "🔴 expression_of_concern — notice PMID ?"},
        {"pmid": "2", "loai": "Phân tích gộp", "nam": 2025, "rut": "⚠️ chưa kiểm rút bài"},
        {"pmid": "3", "loai": "Phân tích gộp", "nam": 2025, "rut": "✓ chưa thấy tín hiệu rút"}]}
    ds, dem = H.ung_vien_du_dieu_kien(rec)
    assert [x["pmid"] for x in ds] == ["3"]
    assert dem["co_tin_hieu_rut"] == 1 and dem["chua_ro_rut_bai"] == 1


def test_hang_cho_khong_goi_y_tra_lai_khi_chi_con_tin_hieu_duong(capsys):
    hc = _hc(0)
    hc["dem"]["co_tin_hieu_rut"] = 1
    H.in_bao_cao(hc, "chạy khô", 3)
    ra = capsys.readouterr().out
    assert "🔴 có tín hiệu rút bài/EoC 1" in ra and "--kiem-rut" not in ra
