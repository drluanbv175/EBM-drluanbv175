"""Kiểm nhóm A (12/12/2026, bác sĩ: «Làm cả A đến F») — MÁY CHỦ GHI VAULT + bản xung đột OneDrive.

Vault Obsidian nằm trong OneDrive (bác sĩ khai 02/12/2026) mà khoá chống chạy song song của `xuat_obsidian.py` chỉ là khoá cục bộ
từng máy ⇒ chỉ máy chủ khai ở `.ebm-vault-may-chu.json` được ghi; máy khác hạ xuống chạy khô và báo; bản xung đột OneDrive chỉ
được LIỆT KÊ (không xoá, không đổi tên). Giả lập HAI máy bằng `EBM_TEN_MAY`/`EBM_MA_MAY`; vault «dùng chung» bằng cách vá
`vault_dung_chung`. Dữ liệu giả hoàn toàn, không mạng, mọi thư mục dưới tmp_path.

Chạy: python3 -B -m pytest -p no:cacheprovider tools/test_vault_may_chu_xung_dot_20261212.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


MC = _nap("_obsidian_may_chu_t", "obsidian_may_chu.py")
X = _nap("_xuat_obsidian_mc_t", "xuat_obsidian.py")
TD = _nap("_tdxv_mc_t", "tu_de_xuat_viec.py")

BAY_GIO = dt.datetime(2026, 12, 12, 9, 0, 0)
LOI = "Làm cả A đến F"
MAY_A = {"EBM_TEN_MAY": "Máy A", "EBM_MA_MAY": "aaaaaaaaaaaaaaaa"}
MAY_B = {"EBM_TEN_MAY": "Máy B", "EBM_MA_MAY": "bbbbbbbbbbbbbbbb"}

FAKE_CONG = "import sys\nsys.exit(0)\n"


def _dash(cau_hoi: str, pmid: str) -> str:
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": cau_hoi, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": "2026-12-01"},
            "summary": {"conclusion": "Kết luận thử", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": [{"id": "X", "title": "Mục thử", "source": "Nguồn", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
                       "population": "Người lớn", "gradeSource": "GRADE", "gradeLevel": "mod", "decision": "consider",
                       "action": "Hành động", "references": ["TL"], "pmid": pmid}]}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


def _cong_ok(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    monkeypatch.setattr(X, "vault_dung_chung", lambda v: True)      # giả lập vault nằm trong OneDrive (nhiều máy cùng thấy)
    monkeypatch.delenv(MC.BIEN_CO, raising=False)
    monkeypatch.delenv(MC.BIEN_TEN_MAY_KHAC, raising=False)
    monkeypatch.setattr(TD, "_GIAC_QUAN_CHET", [])


def _may(monkeypatch, may: dict) -> None:
    for k, v in may.items():
        monkeypatch.setenv(k, v)


def _goc(tmp_path: Path) -> Path:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True, exist_ok=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG, encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A.html").write_text(_dash("Chủ đề A", "111"), encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").write_text(_dash("Chủ đề B", "222"), encoding="utf-8")
    return goc


def _args(vault: Path, goc: Path, **kw):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def _chup(thu_muc: Path) -> dict:
    ra = {}
    for d, _, fs in os.walk(thu_muc):
        for f in fs:
            p = Path(d) / f
            ra[str(p.relative_to(thu_muc))] = (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
    return ra


def _vault(tmp_path: Path) -> Path:
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    return vault


def _khai(vault: Path, may: dict, loi: str = LOI) -> None:
    rc, tb = MC.khai(vault, loi, True, dt.date(2026, 12, 12), ten=may["EBM_TEN_MAY"], ma=may["EBM_MA_MAY"])
    assert rc == 0, tb


# ── phán quyết thuần ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_xet_hai_may_chi_may_chu_duoc_ghi(tmp_path):
    vault = _vault(tmp_path)
    _khai(vault, MAY_A)
    a = MC.xet(vault, True, env={}, ten=MAY_A["EBM_TEN_MAY"], ma=MAY_A["EBM_MA_MAY"])
    b = MC.xet(vault, True, env={}, ten=MAY_B["EBM_TEN_MAY"], ma=MAY_B["EBM_MA_MAY"])
    assert (a.trang_thai, a.duoc_ghi, a.chan) == ("may_chu", True, False)
    assert (b.trang_thai, b.duoc_ghi, b.chan) == ("may_la", False, False)
    assert "Máy A" in b.thong_diep and "chạy khô" in b.thong_diep
    c = MC.xet(vault, True, env={MC.BIEN_CO: "chan"}, ten=MAY_B["EBM_TEN_MAY"], ma=MAY_B["EBM_MA_MAY"])
    assert (c.trang_thai, c.duoc_ghi, c.chan) == ("may_la", False, True)


def test_ma_may_thang_ten_may_va_ten_la_du_phong(tmp_path):
    vault = _vault(tmp_path)
    _khai(vault, MAY_A)
    # đổi tên máy nhưng cùng mã phần cứng ⇒ vẫn là máy chủ; trùng tên mà khác mã ⇒ máy lạ
    assert MC.xet(vault, True, env={}, ten="Tên mới", ma=MAY_A["EBM_MA_MAY"]).trang_thai == "may_chu"
    assert MC.xet(vault, True, env={}, ten="Máy A", ma="cccccccccccccccc").trang_thai == "may_la"
    # không đo được mã máy ⇒ so theo tên (NFC, không phân biệt hoa)
    assert MC.xet(vault, True, env={}, ten="máy a", ma="").trang_thai == "may_chu"


def test_khong_co_tep_danh_dau_giu_hanh_vi_cu_kem_canh_bao(tmp_path):
    vault = _vault(tmp_path)
    kq = MC.xet(vault, True, env={}, ten="Máy B", ma="b")
    assert (kq.trang_thai, kq.duoc_ghi, kq.chan) == ("chua_khai", True, False)
    assert "CHƯA khai" in kq.thong_diep
    # vault cục bộ (không dùng chung) ⇒ không cần máy chủ, không cảnh báo
    kq2 = MC.xet(vault, False, env={}, ten="Máy B", ma="b")
    assert (kq2.trang_thai, kq2.duoc_ghi, kq2.thong_diep) == ("khong_can", True, "")
    # chế độ chặn: vault dùng chung mà chưa khai ⇒ không ghi
    kq3 = MC.xet(vault, True, env={MC.BIEN_CO: "chan"}, ten="Máy B", ma="b")
    assert (kq3.duoc_ghi, kq3.chan) == (False, True)


def test_co_tat_va_co_hong(tmp_path):
    vault = _vault(tmp_path)
    _khai(vault, MAY_A)
    assert MC.xet(vault, True, env={MC.BIEN_CO: "tat"}, ten="Máy B", ma="b").duoc_ghi is True
    kq = MC.xet(vault, True, env={MC.BIEN_CO: "CHANNN"}, ten="Máy B", ma="b")
    assert kq.che_do == "bao" and "không hợp lệ" in kq.loi_co and kq.duoc_ghi is False


@pytest.mark.parametrize("noi_dung", ["{không phải json", json.dumps({"schema": "khac"}),
                                      json.dumps({"schema": MC.SCHEMA, "ten_may": "A"}),            # thiếu lời bác sĩ
                                      json.dumps({"schema": MC.SCHEMA, "loi_bac_si": LOI})])       # thiếu tên lẫn mã
def test_tep_danh_dau_hong_thi_khong_ghi(tmp_path, noi_dung):
    vault = _vault(tmp_path)
    (vault / MC.TEN_TEP).write_text(noi_dung, encoding="utf-8")
    kq = MC.xet(vault, True, env={}, ten="Máy A", ma="a")
    assert (kq.trang_thai, kq.duoc_ghi, kq.chan) == ("hong", False, True)


def test_khai_chay_kho_mac_dinh_doi_loi_va_tu_choi_may_chu_khac(tmp_path):
    vault = _vault(tmp_path)
    rc, tb = MC.khai(vault, "", True, ten="Máy A", ma="a")
    assert rc == 2 and not (vault / MC.TEN_TEP).exists()
    rc, tb = MC.khai(vault, LOI, False, ten="Máy A", ma="a")
    assert rc == 0 and "CHẠY KHÔ" in tb and not (vault / MC.TEN_TEP).exists()
    _khai(vault, MAY_A)
    d = json.loads((vault / MC.TEN_TEP).read_text(encoding="utf-8"))
    assert d["loi_bac_si"] == LOI and d["ten_may"] == "Máy A" and d["schema"] == MC.SCHEMA
    truoc = (vault / MC.TEN_TEP).read_bytes()
    rc, tb = MC.khai(vault, LOI, True, ten="Máy B", ma=MAY_B["EBM_MA_MAY"])
    assert rc == 3 and "máy chủ KHÁC" in tb and (vault / MC.TEN_TEP).read_bytes() == truoc


# ── tích hợp: giả lập 2 máy trên cùng vault ─────────────────────────────────────────────────────────────────────────────
def test_may_la_khong_ghi_mot_byte_may_chu_ghi(tmp_path, monkeypatch):
    goc = _goc(tmp_path)
    vault = _vault(tmp_path)
    _khai(vault, MAY_A)
    truoc = _chup(vault)
    _may(monkeypatch, MAY_B)
    rc = X.chay(_args(vault, goc, ap_dung=True, im=True), BAY_GIO, _cong_ok)
    assert rc == 0 and _chup(vault) == truoc, "máy lạ (chế độ báo) phải chạy khô: không ghi gì vào vault"
    assert not (vault / X.TEN_MANIFEST).exists()
    monkeypatch.setenv(MC.BIEN_CO, "chan")
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), BAY_GIO, _cong_ok) == 3
    assert _chup(vault) == truoc
    # máy lạ: --phong-nen không phóng lượt nền, --kiem không báo «cũ», --khoi-tao không tạo gì
    monkeypatch.delenv(MC.BIEN_CO)
    phong = []
    monkeypatch.setattr(X, "phong_nen", lambda *a, **k: phong.append(a) or True)
    assert X.chay(_args(vault, goc, phong_nen=True, im=True), BAY_GIO, _cong_ok) == 0 and phong == []
    assert X.chay(_args(vault, goc, kiem=True, im=True), BAY_GIO, _cong_ok) == 0
    # máy lạ: --khoi-tao trên vault mới (chỉ có tệp đánh dấu) không tạo gì
    v2 = tmp_path / "vault2"
    v2.mkdir()
    _khai(v2, MAY_A)
    truoc2 = _chup(v2)
    assert X.chay(_args(v2, goc, khoi_tao=True, im=True), BAY_GIO, _cong_ok) == 0
    assert _chup(v2) == truoc2
    # máy chủ: ghi bình thường
    _may(monkeypatch, MAY_A)
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), BAY_GIO, _cong_ok) == 0
    assert (vault / X.TEN_MANIFEST).exists()
    assert (vault / MC.TEN_TEP).read_text(encoding="utf-8")         # tệp đánh dấu còn nguyên, không thuộc manifest
    assert MC.TEN_TEP not in (X.doc_manifest(vault).get("tep") or {})


def test_khong_tep_danh_dau_van_ghi_nhu_cu(tmp_path, monkeypatch, capsys):
    goc = _goc(tmp_path)
    vault = _vault(tmp_path)
    _may(monkeypatch, MAY_B)
    assert X.chay(_args(vault, goc, ap_dung=True), BAY_GIO, _cong_ok) == 0
    assert (vault / X.TEN_MANIFEST).exists()
    assert "CHƯA khai máy chủ" in capsys.readouterr().out


# ── bản xung đột OneDrive ───────────────────────────────────────────────────────────────────────────────────────────────
def _cay_xung_dot(vault: Path) -> None:
    (vault / ".obsidian").mkdir(exist_ok=True)
    (vault / ".obsidian" / "workspace.json").write_text("{}", encoding="utf-8")
    (vault / ".obsidian" / "workspace-Máy B.json").write_text("{}", encoding="utf-8")           # kiểu OneDrive Mac
    tm = vault / "Ghi chú của tôi"
    tm.mkdir(exist_ok=True)
    (tm / "Ý tưởng.md").write_text("gốc", encoding="utf-8")
    (tm / "Ý tưởng 2.md").write_text("bản 2", encoding="utf-8")
    (tm / "Ý tưởng (1).md").write_text("bản 1", encoding="utf-8")
    (tm / "Giai đoạn 2.md").write_text("không có gốc ⇒ không phải xung đột", encoding="utf-8")
    (vault / "_ban-sua-tay").mkdir(exist_ok=True)
    (vault / "_ban-sua-tay" / "x.md").write_text("x", encoding="utf-8")
    (vault / "_ban-sua-tay" / "x 2.md").write_text("x", encoding="utf-8")                     # thư mục bỏ qua


def test_quet_xung_dot_liet_ke_dung_va_khong_dung_toi_tep(tmp_path):
    vault = tmp_path / "v"
    vault.mkdir()
    _cay_xung_dot(vault)
    truoc = _chup(vault)
    xd = MC.quet_xung_dot(vault, MC.ten_may_biet(None, env={MC.BIEN_TEN_MAY_KHAC: "Máy B"}, ten="Máy A"))
    assert [(x["rel"], x["goc"], x["kieu"]) for x in xd] == [
        (".obsidian/workspace-Máy B.json", ".obsidian/workspace.json", "may"),
        ("Ghi chú của tôi/Ý tưởng (1).md", "Ghi chú của tôi/Ý tưởng.md", "ngoac"),
        ("Ghi chú của tôi/Ý tưởng 2.md", "Ghi chú của tôi/Ý tưởng.md", "so"),
    ]
    assert _chup(vault) == truoc, "quét chỉ ĐỌC tên tệp"
    # tệp thuộc manifest không bao giờ là bản xung đột
    xd2 = MC.quet_xung_dot(vault, ["Máy B"], {"Ghi chú của tôi/Ý tưởng 2.md"})
    assert "Ghi chú của tôi/Ý tưởng 2.md" not in [x["rel"] for x in xd2]


def test_ten_tep_nfd_cua_onedrive_van_nhan_dung(tmp_path):
    import unicodedata
    vault = tmp_path / "v"
    (vault / ".obsidian").mkdir(parents=True)
    (vault / ".obsidian" / "workspace.json").write_text("{}", encoding="utf-8")
    (vault / ".obsidian" / unicodedata.normalize("NFD", "workspace-Dr Luân.json")).write_text("{}", encoding="utf-8")
    xd = MC.quet_xung_dot(vault, ["Dr Luân"])
    assert len(xd) == 1 and xd[0]["kieu"] == "may"


def test_xung_dot_duoc_liet_ke_o_khong_xuat_khong_bi_xoa_va_chay_lai_khong_doi(tmp_path, monkeypatch):
    goc = _goc(tmp_path)
    vault = _vault(tmp_path)
    _khai(vault, MAY_A)
    _may(monkeypatch, MAY_A)
    monkeypatch.setenv(MC.BIEN_TEN_MAY_KHAC, "Máy B")
    _cay_xung_dot(vault)
    noi_dung_xd = {p: (vault / p).read_bytes() for p in (".obsidian/workspace-Máy B.json", "Ghi chú của tôi/Ý tưởng 2.md",
                                                          "Ghi chú của tôi/Ý tưởng (1).md")}
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), BAY_GIO, _cong_ok) == 0
    # 23/12/2026: OneDrive trên Mac nhầm «Không xuất.md» với «Khoảng trống và đề xuất nghiên cứu.md» ⇒ vault MỚI trong OneDrive chỉ nhận
    # một tệp ở lượt đầu, tệp kia chờ đủ `CHO_TACH_GIO` giờ rồi lượt sau tạo.
    khong_xuat = vault / X.THU_MUC_CHI_MUC / "Không xuất.md"
    assert not khong_xuat.exists() and (vault / X.THU_MUC_CHI_MUC / "Khoảng trống và đề xuất nghiên cứu.md").exists()
    sau = BAY_GIO + dt.timedelta(hours=X.CHO_TACH_GIO)
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), sau, _cong_ok) == 0
    trang = khong_xuat.read_text(encoding="utf-8")
    assert "Bản xung đột OneDrive" in trang
    for p in noi_dung_xd:
        assert "`%s`" % p in trang
        assert (vault / p).read_bytes() == noi_dung_xd[p], "bản xung đột KHÔNG bị xoá/đổi"
    # chạy lại cùng đầu vào ⇒ 0 tệp đổi (KN-11)
    truoc = _chup(vault)
    assert X.chay(_args(vault, goc, ap_dung=True, im=True), sau, _cong_ok) == 0
    assert _chup(vault) == truoc


def test_khong_quet_duoc_thi_noi_ra_khong_phai_khong_co():
    L = "\n".join(MC.dong_chi_muc(None))
    assert "⚪" in L and "KHÔNG có nghĩa là không có" in L
    assert "Không thấy bản xung đột nào" in "\n".join(MC.dong_chi_muc([]))


# ── hòm việc ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_hom_viec_bao_xung_dot_may_la_va_chua_khai(tmp_path, monkeypatch):
    goc = _goc(tmp_path)
    vault = _vault(tmp_path)
    _may(monkeypatch, MAY_B)
    monkeypatch.setattr(TD, "vault_da_dang_ky_trong_obsidian", lambda v: True)
    rows = TD.giac_quan_obsidian(vault, goc, BAY_GIO, xuat=X)
    assert any("CHƯA khai máy chủ" in r[2] and r[1] == "👤" for r in rows)
    _khai(vault, MAY_A)
    monkeypatch.setenv(MC.BIEN_TEN_MAY_KHAC, "Máy A")
    _cay_xung_dot(vault)
    rows = TD.giac_quan_obsidian(vault, goc, BAY_GIO, xuat=X)
    assert any("KHÔNG phải máy chủ" in r[2] for r in rows)
    assert any("bản xung đột OneDrive" in r[2] and r[4 - 1].startswith("python3 tools/obsidian_may_chu.py kiem") for r in rows)
    assert not any("bản sao cũ" in r[2] or "CHƯA sinh bản sao" in r[2] for r in rows), "máy lạ không xếp việc làm mới vault"
    (vault / MC.TEN_TEP).write_text("{hỏng", encoding="utf-8")
    rows = TD.giac_quan_obsidian(vault, goc, BAY_GIO, xuat=X)
    assert any(r[0] == 1 and "HỎNG" in r[2] for r in rows)
    assert TD._GIAC_QUAN_CHET == []
