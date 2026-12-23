"""Chốt khoá ghi kho Obsidian và bản lưu «sửa tay» (`tools/xuat_obsidian.py`, tối 23/12/2026).

Bác sĩ 23/12/2026: «lại gặp lỗi đồng bộ». Đo thật: lượt nền bắt đầu 19:35 chạy 2 giờ vì máy nặng, khoá tính theo tuổi hết hạn sau 20 phút, lượt
21:27 chen vào. Mỗi bên thấy tệp bên kia ghi là «bác sĩ sửa tay» ⇒ 1.447 bản lưu mới tên tiếng Việt trong một thư mục ⇒ OneDrive nhầm
hai tên là một và ngừng đồng bộ.

Dữ liệu giả, thư mục tạm, không mạng, không đụng OneDrive.
Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_obsidian_khoa_ghi_chong_20261223.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_khoa_chong", "xuat_obsidian.py")
T = _nap("ten_tep_onedrive_khoa_chong", "ten_tep_onedrive.py")
BAY_GIO = dt.datetime(2026, 12, 23, 21, 30)
KHAC = "99999-luotkhac"


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())


def _cong(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


@pytest.fixture
def kho(tmp_path):
    goc, vault = tmp_path / "goc", tmp_path / "vault"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
    X.khoi_tao(vault)

    def dat(hoi):
        muc = {"id": "ITEM-01", "title": "Mục", "source": "Nguồn", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT", "population": "Người lớn",
               "gradeSource": "GRADE", "gradeLevel": "mod", "decision": "consider", "action": "Làm", "references": ["TL"], "pmid": "111"}
        d = {"meta": {"eyebrow": "Thử", "question": hoi, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"}, "updated": "2026-12-20"},
             "summary": {"conclusion": "Kết luận", "doNow": ["A"], "dontDo": ["B"], "redFlags": ["C"]}, "items": [muc]}
        (goc / "EBM-Dashboards" / "WebDashboard_EBM_VanDeCuThe_Thu_20261220.html").write_text(
            "<html><script>const DATA = " + json.dumps(d, ensure_ascii=False) + ";</script></html>", encoding="utf-8")

    def chay(cong=_cong, **kw):
        a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
        a.ap_dung, a.im = True, True
        for k, v in kw.items():
            setattr(a, k, v)
        return X.chay(a, BAY_GIO, cong)
    dat("Câu hỏi một")
    return vault, dat, chay


def _chup(vault):
    return {str(p.relative_to(vault)): p.read_bytes() for p in vault.rglob("*") if p.is_file()}


# ───────────────────────────── khoá ─────────────────────────────
def test_luot_chay_lau_khong_mat_khoa(monkeypatch):
    monkeypatch.setattr(X, "NHIP_KHOA_GIAY", 0.02)
    assert X.lay_khoa()
    with X.giu_nhip_khoa():
        cu = time.time() - X.HAN_KHOA_GIAY - 60
        os.utime(X.TEP_KHOA, (cu, cu))
        han = time.time() + 5
        while not X.khoa_dang_chay() and time.time() < han:
            time.sleep(0.01)
        assert X.khoa_dang_chay() and not X.lay_khoa(), "lượt đang chạy thì lượt khác không lấy được khoá, dù đã quá 20 phút"
    # lượt chết thật (không còn nhịp) thì khoá cũ vẫn lấy lại được
    time.sleep(0.05)
    os.utime(X.TEP_KHOA, (cu, cu))
    assert X.lay_khoa()


def test_nhip_khong_cham_khoa_cua_luot_khac(monkeypatch):
    monkeypatch.setattr(X, "NHIP_KHOA_GIAY", 0.02)
    X.TEP_KHOA.parent.mkdir(parents=True)
    X.TEP_KHOA.write_text(KHAC, encoding="utf-8")
    os.utime(X.TEP_KHOA, (1, 1))
    with X.giu_nhip_khoa():
        time.sleep(0.15)
    assert X.TEP_KHOA.stat().st_mtime == 1


def test_khong_go_khoa_cua_luot_khac():
    X.TEP_KHOA.parent.mkdir(parents=True)
    X.TEP_KHOA.write_text(KHAC, encoding="utf-8")
    X.nha_khoa()
    assert X.TEP_KHOA.read_text(encoding="utf-8") == KHAC
    X.nhan_khoa()
    X.nha_khoa()
    assert not X.TEP_KHOA.exists()


def test_phong_nen_khong_de_khoa_vua_co_nguoi_lay(tmp_path, monkeypatch):
    """Hai hook cùng lúc: bên kia lấy khoá đúng lúc bên này vừa thấy «chưa ai chạy»."""
    X.TEP_KHOA.parent.mkdir(parents=True)
    X.TEP_KHOA.write_text(KHAC, encoding="utf-8")
    monkeypatch.setattr(X, "khoa_dang_chay", lambda *a, **k: X.TEP_KHOA.stat().st_size > 0 and sys._getframe(1).f_code.co_name != "phong_nen")
    da_phong = []
    assert X.phong_nen(tmp_path, tmp_path, spawner=da_phong.append) is False
    assert da_phong == [] and X.TEP_KHOA.read_text(encoding="utf-8") == KHAC


@pytest.mark.parametrize("trong_nen", [True, False])
def test_mat_khoa_giua_chung_thi_khong_ghi(kho, trong_nen):
    vault, dat, chay = kho
    assert chay() == 0
    dat("Câu hỏi hai")
    truoc = _chup(vault)

    def cong_cham(duong, goc):
        X.TEP_KHOA.write_text(KHAC, encoding="utf-8")        # lượt khác chen vào trong lúc lượt này đang tính
        return _cong(duong, goc)
    assert chay(cong_cham, trong_nen=trong_nen) == 3
    assert _chup(vault) == truoc, "không một tệp nào của vault được đổi"
    assert X.TEP_KHOA.read_text(encoding="utf-8") == KHAC, "khoá của lượt kia còn nguyên"
    X.TEP_KHOA.unlink()
    assert chay(trong_nen=trong_nen) == 0 and _chup(vault) != truoc and not (vault / X.THU_MUC_BAN_SUA_TAY).exists()


def test_ban_ghi_vault_doi_giua_chung_thi_khong_ghi(kho):
    vault, dat, chay = kho
    assert chay() == 0
    dat("Câu hỏi hai")

    def cong_cham(duong, goc):
        p = vault / X.TEN_MANIFEST
        p.write_text(json.dumps(dict(json.loads(p.read_text(encoding="utf-8")), tao_luc="2026-12-23T22:00:00")), encoding="utf-8")
        return _cong(duong, goc)
    trang = {k: v for k, v in _chup(vault).items() if k != X.TEN_MANIFEST}
    assert chay(cong_cham) == 3
    assert {k: v for k, v in _chup(vault).items() if k != X.TEN_MANIFEST} == trang


# ───────────────────────────── bản lưu «sửa tay» ─────────────────────────────
TEN = ["00 Vấn đề lâm sàng/%s.md" % t for t in (
    "Thuốc điều trị ĐTĐ típ 2 & béo phì", "Thừa cân — béo phì và bệnh đồng mắc", "Tiên lượng — Người loãng xương", "Tiên lượng — Người lớn viêm phổi")]


def test_ten_ban_luu_khong_dau_va_khong_de_nhau():
    ds = [X.ten_ban_luu(t, "20261223-212723") for t in TEN]
    assert all(t.isascii() and t.endswith(".20261223-212723.bak") and "/" not in t for t in ds)
    assert ds[0].startswith("00 Van de lam sang__Thuoc dieu tri DTD tip 2 & beo phi.md.")
    assert T.cap_de_nham([t.replace("/", "__") for t in TEN]) and T.cap_de_nham(ds) == []
    assert X.ten_ban_luu("Bệnh.md", "x") != X.ten_ban_luu("Bênh.md", "x")
    assert len(X.ten_ban_luu("ấ" * 400 + ".md", "x")) < 200


def test_ca_loat_ban_luu_de_ngoai_onedrive(tmp_path, monkeypatch):
    bong = tmp_path / "bong"
    n = X.TRAN_BAN_SUA_TAY + 5
    cu = {"t%02d.md" % i: "bác sĩ sửa %d\n" % i for i in range(n)}
    man = {"tep": {k: "bam-cu" for k in cu}}

    def luot(vault):
        vault.mkdir()
        for k, v in cu.items():
            (vault / k).write_text(v, encoding="utf-8")
        kq = X.ghi_ban_sao(vault, {k: "mới\n" for k in cu}, man, True, False, "20261223-213000", bay_gio=BAY_GIO, tranh_nham_ten=False)
        assert kq["sua_tay_da_luu"] == n and not kq["loi"]
        return [p.read_text(encoding="utf-8") for p in (vault / X.THU_MUC_BAN_SUA_TAY).glob("*.bak")]
    monkeypatch.setenv("EBM_OBSIDIAN_BONG", str(bong))
    trong = luot(tmp_path / "v1")
    ngoai = [p.read_text(encoding="utf-8") for p in (bong / "ban-sua-tay").rglob("*.bak")]
    assert len(trong) == X.TRAN_BAN_SUA_TAY and len(ngoai) == 5 and sorted(trong + ngoai) == sorted(cu.values()), "không mất bản nào"
    monkeypatch.delenv("EBM_OBSIDIAN_BONG")
    assert len(luot(tmp_path / "v2")) == n, "vault không đồng bộ thì mọi bản lưu ở trong vault"


def test_tep_mo_coi_bi_sua_cung_theo_luat_ban_luu(tmp_path):
    (tmp_path / "Thuốc cũ.md").write_text("bác sĩ thêm\n", encoding="utf-8")
    kq = X.ghi_ban_sao(tmp_path, {}, {"tep": {"Thuốc cũ.md": "bam-cu"}}, True, True, "20261223-213000", bay_gio=BAY_GIO, tranh_nham_ten=False)
    luu = list((tmp_path / X.THU_MUC_BAN_SUA_TAY).iterdir())
    assert kq["xoa"] == kq["sua_tay_da_luu"] == 1 and len(luu) == 1 and luu[0].name.isascii() and "bác sĩ thêm" in luu[0].read_text(encoding="utf-8")
