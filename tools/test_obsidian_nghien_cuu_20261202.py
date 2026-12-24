"""Kiểm lớp «Nghiên cứu» của bản sao Obsidian — `tools/obsidian_nghien_cuu.py` + chỗ nối ở `tools/xuat_obsidian.py` (02/12/2026).

Bác sĩ (02/12/2026): «Kết nối Obsidian với hệ thống nghiên cứu y khoa và cập nhật chứng cứ y khoa đã đạt trạng thái hoàn
thiện tốt nhất». Mỗi nhóm test bám MỘT ranh giới trong docstring của mô-đun (A chỉ đọc · B không ký/không phán ·
C không PII · D rút bài bất đối xứng · E đề tài giả · F không có repo y khoa) hoặc MỘT nguyên tắc KN của §6.6.

Dữ liệu giả hoàn toàn: repo y khoa giả có `buoc_dang_mo.py` giả (chạy qua TIẾN TRÌNH CON THẬT — đúng đường đo của
sản phẩm), không mạng, không đụng dữ liệu thật.

Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_obsidian_nghien_cuu_20261202.py
"""
from __future__ import annotations

import ast
import datetime as dt
import hashlib
import importlib.util
import inspect
import json
import os
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _tran(t: str) -> str:
    """Bỏ bí danh liên kết wiki (`[[x|tên]]`, `[[x\\|tên]]` → `[[x]]`): từ 16/12/2026 `xuat_obsidian.gan_ten_lien_ket` gắn tên đọc
    được cho liên kết chủ đề; khẳng định ở đây kiểm ĐÍCH liên kết, tên hiển thị có chốt riêng ở
    `test_obsidian_trinh_bay_khoa_hoc_20261216.py`."""
    return re.sub(r"\[\[([^\[\]|\\\n]+)\\?\|[^\[\]\n]*\]\]", r"[[\1]]", t)


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_nc_dut", "xuat_obsidian.py")
NC = _nap("obsidian_nghien_cuu_dut", "obsidian_nghien_cuu.py")

HOM_NAY = dt.date(2026, 12, 2)
BAY_GIO = dt.datetime(2026, 12, 2, 12, 0, 0)
MA = "de-tai-thu-A"
TEN_NGUOI = "NGUYEN-VAN-RIENG-TU"       # chuỗi canh PII: không được lọt vào vault

FAKE_CONG = "import sys\nsys.exit(0)\n"

# Công cụ đo GIẢ: in JSON lấy từ `exports/<mã>/_do_gia.json`; mã thoát 1 như công cụ thật khi còn khâu mở.
FAKE_BUOC_DANG_MO = '''import json, sys
from pathlib import Path
a = sys.argv
ma = a[a.index("--study") + 1]
goc = Path(a[a.index("--goc") + 1])
p = goc / "exports" / ma / "_do_gia.json"
txt = p.read_text(encoding="utf-8")
if txt.startswith("RAW:"):
    print(txt[4:]); sys.exit(1)
print("↪ dòng tiền tố không phải JSON (như công cụ thật in cảnh báo)")
print(txt)
sys.exit(1)
'''


def cong_mau(gate, vi_tri, muc="PASS", cung=False, da_khoa=False, khong_do=False, hoan_thien=None):
    return {"gate": gate, "cung": cung, "muc": muc, "status": muc + "_X", "nguon": "song", "da_khoa": da_khoa,
            "ly_do_khoa": "lý do hệ thống", "khong_do": khong_do, "vi_tri": vi_tri, "ghi_chu": None, "hoan_thien": hoan_thien}


def do_mau(**kw) -> dict:
    cong = [cong_mau("G0", "DA_KHOA", da_khoa=True),
            cong_mau("G1", "DA_KHOA", da_khoa=True),
            cong_mau("G2", "CHO_KY", "READY", cung=True, hoan_thien={"vai": ["IRB"], "cho_cong_chua_khoa": []}),
            cong_mau("G3", "KHOA_NGOAI_THU_TU", da_khoa=True),
            cong_mau("G4", "CHO_KY", "READY", cung=True, hoan_thien={"vai": ["STATISTICIAN"]}),
            cong_mau("G5", "KHAU_CAN_HOAN_THIEN", "DRAFT", cung=True, hoan_thien={"vai": ["DATA_MANAGER"], "cho_cong_chua_khoa": ["G2", "G4"]}),
            cong_mau("G6", "CHUA_LAM_TIEP", "BLOCKED"),
            cong_mau("G7", "CHUA_TOI_LUOT", "CHUA_CHAY"),
            cong_mau("G8", "CHUA_TOI_LUOT", "CHUA_CHAY", cung=True),
            cong_mau("G9", "CHUA_TOI_LUOT", "CHUA_CHAY", cung=True),
            cong_mau("G10", "CHUA_LAM_TIEP", "BLOCKED", cung=True)]
    d = {"schema": "buoc_dang_mo/v1", "study": MA, "khau_dang_mo": "G2", "ket_luan": "Khâu đang mở: G2 (kết luận thử).",
         "cong": cong,
         "danh_sach_khoa": [{"thu_tu": 1, "gate": "G2", "loai": "ky", "vai": ["IRB"], "status": "READY", "muc_ky": ["G2-HUMAN-01"],
                             "cach_khoa": "chữ ký pháp lý của vai IRB qua tools/approve_gate.py — agent không ký"}]}
    d.update(kw)
    return d


def tao_y_khoa(goc: Path, ma: str = MA, pmids=("111", "999"), do: dict | str | None = None, bien_nhan: dict | None = None,
               meta_them: dict | None = None, ngay_bien_nhan="2026-11-22T21:00:00+00:00") -> Path:
    """Repo y khoa giả cạnh `goc` (đúng bố cục OneDrive cây chung: `goc/medical-ebm-automation`)."""
    y = goc / "medical-ebm-automation"
    (y / "tools").mkdir(parents=True, exist_ok=True)
    (y / "tools" / "buoc_dang_mo.py").write_text(FAKE_BUOC_DANG_MO, encoding="utf-8")
    e = y / "exports" / ma
    e.mkdir(parents=True, exist_ok=True)
    meta = {"title": "Đề tài thử A", "topic": "Chủ đề thử", "administrative": {"pi": TEN_NGUOI}, "ho_so_don_vi": {"don_vi": TEN_NGUOI}}
    meta.update(meta_them or {})
    (e / "study_meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    (e / ("DANH_MUC_TRICH_DAN_%s.json" % ma)).write_text(json.dumps(
        {"schema": "de_tai/danh_muc_trich_dan/v1", "study": ma, "trich_dan": [{"pmid": p, "doi": None, "id": "T%s" % p} for p in pmids]},
        ensure_ascii=False), encoding="utf-8")
    (e / "approval_ledger.json").write_text(json.dumps([{"gate_id": "G0", "reviewer_role": "PI", "reviewer_identity_reference": TEN_NGUOI,
                                                         "approver_signature": "v2:shared:abc"}]), encoding="utf-8")
    if bien_nhan is not None:
        (e / "A12_RETRACTION_RECEIPT.json").write_text(json.dumps(
            {"study": ma, "checked_at_utc": ngay_bien_nhan, "pmids_checked": list(bien_nhan),
             "results": {p: {"status": s, "sources_tried": ["pubmed"], "source": "pubmed"} for p, s in bien_nhan.items()},
             "receipt_signature": "v4:shared:xxx"}), encoding="utf-8")
    dat_do(y, ma, do if do is not None else do_mau())
    return y


def dat_do(y: Path, ma: str, do) -> None:
    (y / "exports" / ma / "_do_gia.json").write_text(do if isinstance(do, str) else json.dumps(do, ensure_ascii=False), encoding="utf-8")


def muc(pmid, title="Mục thử", grade="mod", dec="consider"):
    return {"id": "X", "title": title, "source": "Nguồn thử", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
            "population": "Người lớn", "gradeSource": "GRADE thử", "gradeLevel": grade, "decision": dec,
            "action": "Hành động thử", "references": ["Tài liệu thử"], "pmid": pmid}


def dash(question, items):
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": question, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": "2026-10-20"},
            "summary": {"conclusion": "Kết luận thử", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": items}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


def tao_goc(tmp_path: Path, goc: Path | None = None) -> Path:
    goc = goc or (tmp_path / "goc")
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True, exist_ok=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG, encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A.html").write_text(dash("Chủ đề A", [muc("111", "Mục A")]), encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").write_text(dash("Chủ đề B", [muc("111", "Mục B"), muc("222", "Mục B2")]), encoding="utf-8")
    return goc


def cong_ok(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


def args(vault, goc, **kw):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    # công cụ đo giả chạy bằng python hiện hành, không đụng venv thật của máy
    monkeypatch.setattr(NC, "VENV_PY", tmp_path / "khong-co-venv" / "python")
    monkeypatch.setattr(X.NC, "VENV_PY", tmp_path / "khong-co-venv" / "python")


def chay_xong(tmp_path, goc=None, vault=None, **kw):
    goc = tao_goc(tmp_path, goc)
    vault = vault or (tmp_path / "vault")
    if not vault.is_dir():
        X.khoi_tao(vault)
    rc = X.chay(args(vault, goc, ap_dung=True, im=True, **kw), BAY_GIO, cong_ok)
    return rc, goc, vault


def doc(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def chup(thu_muc: Path) -> dict:
    ra = {}
    for d, _, fs in os.walk(thu_muc):
        for f in fs:
            p = Path(d) / f
            ra[str(p.relative_to(thu_muc))] = (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
    return ra


def doc_fm(van: str) -> dict:
    m = re.match(r"---\n(.*?)\n---\n", van, re.S)
    assert m
    ra = {}
    for dong in m.group(1).split("\n"):
        k, tach, v = dong.partition(": ")
        assert tach
        ra[k] = json.loads(v)
    return ra


# ───────────────────────────── tiện ích: khớp công cụ chính ─────────────────────────────
def test_tien_ich_khop_xuat_obsidian():
    mau = ['x [[a]] y', "dòng\nhai | ba", None, 'có "nháy" và \\ gạch']
    for s in mau:
        assert NC._esc(s) == X.esc_md(s) and NC._o(s) == X.o_bang(s)
    tr = {"a": True, "b": 3, "c": 'chuỗi "q"', "d": ["x/y", "z"]}
    assert NC._khung_yaml(tr) == X.khung_yaml(tr)
    for s in ("de-tai-A", "a/b", "x:y", "Đề tài"):
        assert NC.ten_tep(s) == X.lam_sach_ten_tep(s) or not set('\\/:*?"<>|#^[]') & set(s)


def test_khoa_hub_cua_tham_khao_cung_chuan_hoa_voi_ho_so_nguon():
    assert X.khoa_cua_tham_khao({"pmid": "40500141", "doi": ""}) == ("PMID", "40500141")
    assert X.khoa_cua_tham_khao({"pmid": "", "doi": "10.1000/ABC"}) == X.khoa_hub("", X.chuan_doi("10.1000/ABC"))
    assert X.khoa_cua_tham_khao({"pmid": "", "doi": ""}) is None


# ───────────────────────────── đọc đề tài ─────────────────────────────
def test_liet_ke_bo_an_thu_muc_thieu_meta_va_de_tai_gia(tmp_path):
    y = tao_y_khoa(tmp_path)
    ex = y / "exports"
    (ex / ".claude").mkdir()
    (ex / "_luu-tru").mkdir()
    (ex / "_luu-tru" / "study_meta.json").write_text("{}", encoding="utf-8")
    (ex / "khong-meta").mkdir()
    (ex / "gia-lap").mkdir()
    (ex / "gia-lap" / "study_meta.json").write_text(json.dumps({"study_kind": "synthetic_test"}), encoding="utf-8")
    (ex / "chi-co-g0").mkdir()
    (ex / "chi-co-g0" / "G0_checkpoint.json").write_text("{}", encoding="utf-8")
    assert NC.liet_ke_de_tai(y) == ["chi-co-g0", MA]


def test_dau_van_tay_doi_theo_so_cai_va_bo_qua_ban_sao_luu(tmp_path):
    y = tao_y_khoa(tmp_path)
    e = y / "exports" / MA
    a = NC.dau_van_tay(e)
    assert a == NC.dau_van_tay(e) and a
    (e / "approval_ledger.json.lock").write_text("x", encoding="utf-8")
    (e / "study_meta.json.bak-2026").write_text("x", encoding="utf-8")
    (e / ".an").write_text("x", encoding="utf-8")
    (e / "study_meta.json.truoc-sua").write_text("x", encoding="utf-8")
    assert NC.dau_van_tay(e) == a, "tệp .lock/.bak/ẩn/.truoc- không được làm đổi dấu vân tay"
    (e / "approval_ledger.json").write_text("[]", encoding="utf-8")
    assert NC.dau_van_tay(e) != a, "đổi sổ cái phải đổi dấu vân tay"
    (e / "approval_ledger.json").write_text("AAAA", encoding="utf-8")
    b1 = NC.dau_van_tay(e)
    (e / "approval_ledger.json").write_text("BBBB", encoding="utf-8")
    assert NC.dau_van_tay(e) != b1, "đổi nội dung CÙNG cỡ tệp vẫn phải đổi dấu vân tay (không chỉ so tên + cỡ)"


def test_doc_tham_khao_uu_tien_danh_muc_roi_study_meta(tmp_path):
    y = tao_y_khoa(tmp_path, pmids=("111", "111", "abc222", "999"))
    e = y / "exports" / MA
    ds, nguon = NC.doc_tham_khao(e, {"pmids": ["5"]})
    assert [r["pmid"] for r in ds] == ["111", "222", "999"] and nguon.startswith("DANH_MUC_TRICH_DAN_")
    (e / ("DANH_MUC_TRICH_DAN_%s.json" % MA)).unlink()
    ds, nguon = NC.doc_tham_khao(e, {"pmids": ["5", 6, "5"]})
    assert [r["pmid"] for r in ds] == ["5", "6"] and "pmids" in nguon
    ds, nguon = NC.doc_tham_khao(e, {})
    assert ds == [] and nguon == ""


def test_doc_tham_khao_doi_khong_pmid_van_giu():
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        e = Path(t) / "x"
        e.mkdir()
        (e / "DANH_MUC_TRICH_DAN_x.json").write_text(json.dumps({"trich_dan": [{"pmid": None, "doi": "10.1/Z"}, {"pmid": None, "doi": "10.1/z"}]}), encoding="utf-8")
        ds, _ = NC.doc_tham_khao(e, {})
        assert len(ds) == 1 and ds[0]["doi"] == "10.1/Z"


# ───────────────────────────── đo bằng công cụ chính thức ─────────────────────────────
def chay_gia(ma_thoat, van):
    return lambda lenh, cwd, env, tmo: (ma_thoat, van)


def test_do_trang_thai_ma_thoat_1_van_hop_le_va_chiu_dong_tien_to(tmp_path):
    y = tao_y_khoa(tmp_path)
    van = "↪ cảnh báo thiếu thư viện\n" + json.dumps(do_mau())
    kq = NC.do_trang_thai(y, MA, chay_gia(1, van))
    assert kq["ok"] and kq["du_lieu"]["khau_dang_mo"] == "G2"


@pytest.mark.parametrize("van", ["", "không phải json", '{"schema": "khac/v1", "cong": []}', '{"schema": "buoc_dang_mo/v1"}',
                                 '{"schema": "buoc_dang_mo/v1", "cong": "x"}'])
def test_do_trang_thai_dau_ra_sai_luoc_do_khong_phai_do_duoc(tmp_path, van):
    kq = NC.do_trang_thai(tmp_path, MA, chay_gia(0, van))
    assert kq["ok"] is False and "lược đồ" in kq["loi"]


def test_do_trang_thai_het_gio_va_loi_he_dieu_hanh_thanh_loi_co_dinh(tmp_path):
    import subprocess

    def het_gio(*a):
        raise subprocess.TimeoutExpired("x", 1)

    def hong(*a):
        raise OSError("đường dẫn riêng tư /Users/ai-do")

    k1 = NC.do_trang_thai(tmp_path, MA, het_gio)
    k2 = NC.do_trang_thai(tmp_path, MA, hong)
    assert not k1["ok"] and "hết thời gian" in k1["loi"]
    assert not k2["ok"] and "/Users" not in k2["loi"], "lỗi không được chép nguyên văn ngoại lệ (đường dẫn riêng tư)"


def test_tien_trinh_do_dat_env_khong_ghi_bytecode_va_goi_dung_lenh_chi_doc(tmp_path, monkeypatch):
    """Ranh giới A: tiến trình con KHÔNG rải `__pycache__` vào cây OneDrive; lệnh chỉ có --study/--json/--goc (không cờ ghi)."""
    # Bỏ hai biến khỏi môi trường của chính phiên test: nếu không, giá trị thừa hưởng (vd chạy `python -B`) che mất việc
    # hàm KHÔNG tự đặt chúng — đột biến bỏ dòng đặt env từng lọt vì lẽ đó.
    monkeypatch.delenv("PYTHONDONTWRITEBYTECODE", raising=False)
    monkeypatch.delenv("PYTHONUTF8", raising=False)
    thay = {}

    def chay(lenh, cwd, env, tmo):
        thay.update(lenh=lenh, cwd=cwd, env=env, tmo=tmo)
        return 1, json.dumps(do_mau())

    y = tao_y_khoa(tmp_path)
    assert NC.do_trang_thai(y, MA, chay)["ok"]
    assert thay["env"]["PYTHONDONTWRITEBYTECODE"] == "1" and thay["env"]["PYTHONUTF8"] == "1"
    assert thay["lenh"][2:] == ["--study", MA, "--json", "--goc", str(y)] and thay["lenh"][1].endswith("buoc_dang_mo.py")
    assert thay["cwd"] == str(y) and 0 < thay["tmo"] <= 300
    assert not [x for x in thay["lenh"] if x in ("--ap-dung", "--ghi", "--ky", "--write")]


def test_doc_de_tai_do_hong_van_co_danh_sach_tham_khao(tmp_path):
    y = tao_y_khoa(tmp_path, do="RAW:rác không phải JSON")
    d = NC.doc_de_tai(y, MA)
    assert d.do_duoc is False and d.loi and not d.cong
    assert [r["pmid"] for r in d.tham_khao] == ["111", "999"]


def test_doc_de_tai_chi_giu_truong_can_thiet_khong_chep_ghi_chu_tu_do(tmp_path):
    do = do_mau()
    do["cong"][2]["ghi_chu"] = "GHI-CHU-TU-DO-CO-THE-CHUA-TEN"
    do["cong"][2]["ly_do_khoa"] = "LY-DO-TU-DO"
    y = tao_y_khoa(tmp_path, do=do)
    d = NC.doc_de_tai(y, MA)
    assert d.do_duoc and len(d.cong) == 11
    assert "ghi_chu" not in d.cong[2] and "ly_do_khoa" not in d.cong[2]
    assert d.cong[2]["vai_can"] == ["IRB"]
    assert d.goi_ky[0]["vai"] == ["IRB"]


# ───────────────────────────── phân loại: không xanh giả ─────────────────────────────
def test_phan_loai_da_khoa_doi_ca_vi_tri_lan_da_khoa():
    assert NC.phan_loai(cong_mau("G0", "DA_KHOA", da_khoa=True))[1] == "✅"
    nhan = NC.phan_loai(cong_mau("G0", "DA_KHOA", da_khoa=False))
    assert nhan[1] == "❔" and "không xác nhận" in nhan[2], "vi_tri=DA_KHOA mà da_khoa≠true thì KHÔNG được vẽ xanh"


def test_phan_loai_khong_do_la_trang_khong_phai_xanh_va_gia_tri_la_hien_nguyen():
    assert NC.phan_loai(cong_mau("G1", "DA_KHOA", da_khoa=True, khong_do=True))[1] == "⚪"
    bt, nhan = NC.phan_loai(cong_mau("G1", "GIA_TRI_MOI_LA"))[1:]
    assert bt == "❔" and nhan == "GIA_TRI_MOI_LA"


def test_ve_so_do_11_nut_cong_cung_luc_giac_va_mau_theo_vi_tri(tmp_path):
    y = tao_y_khoa(tmp_path)
    s = NC.ve_so_do(NC.doc_de_tai(y, MA))
    for g in NC.CAC_CONG:
        assert re.search(r"^\s+%s(\[|\{\{)" % g, s, re.M), g
    assert 'G2{{"G2 ✍️"}}' in s and 'G0["G0 ✅"]' in s
    assert "class G0,G1 khoa" in s and "G10 chan" in s.replace("class G6,G10 chan", "G10 chan")
    assert s.count("```") == 2 and "%%%" not in s


# ───────────────────────────── rút bài bất đối xứng ─────────────────────────────
def de_tai_bn(bien_nhan: dict, luc="2026-11-22T21:00:00+00:00", pmids=("111",)):
    d = NC.DeTai(ma=MA, tham_khao=[{"pmid": p, "doi": ""} for p in pmids])
    d.bien_nhan = {p: {"status": s, "source": "pubmed"} for p, s in bien_nhan.items()}
    d.bien_nhan_luc = luc
    return d


def test_bien_nhan_ok_con_han_la_da_kiem_nhung_noi_ro_chua_xac_minh_chu_ky():
    nhan, duong = NC.nhan_rut_bien_nhan(de_tai_bn({"111": "ok"}), {"pmid": "111"}, HOM_NAY)
    assert not duong and nhan.startswith("đã kiểm theo biên nhận A12") and "không xác minh ở đây" in nhan


def test_bien_nhan_ok_qua_han_30_ngay_khong_con_la_da_kiem():
    d = de_tai_bn({"111": "ok"}, luc="2026-10-01T00:00:00+00:00")
    nhan, duong = NC.nhan_rut_bien_nhan(d, {"pmid": "111"}, HOM_NAY)
    assert not duong and "đã quá hạn 30 ngày" in nhan and not nhan.startswith("đã kiểm")


def test_bien_nhan_duong_tinh_nen_ngay_ke_ca_khi_qua_han():
    d = de_tai_bn({"111": "retracted"}, luc="2025-01-01T00:00:00+00:00")
    nhan, duong = NC.nhan_rut_bien_nhan(d, {"pmid": "111"}, HOM_NAY)
    assert duong and "CẦN XEM" in nhan


@pytest.mark.parametrize("st", ["", "unknown", "error", "timeout"])
def test_bien_nhan_trang_thai_la_khong_ket_luan_duoc(st):
    nhan, duong = NC.nhan_rut_bien_nhan(de_tai_bn({"111": st}), {"pmid": "111"}, HOM_NAY)
    assert not duong and "không kết luận được" in nhan and "đã kiểm" not in nhan


def test_bien_nhan_ok_ma_khong_co_nguon_khong_duoc_tinh_la_da_kiem():
    d = de_tai_bn({"111": "ok"})
    d.bien_nhan["111"]["source"] = ""
    nhan, _ = NC.nhan_rut_bien_nhan(d, {"pmid": "111"}, HOM_NAY)
    assert "không kết luận được" in nhan


def test_khong_nhac_toi_nguon_thi_khong_co_nhan_va_khong_bao_gio_chua_bi_rut():
    d = de_tai_bn({"111": "ok"}, pmids=("111", "555"))
    assert NC.nhan_rut_bien_nhan(d, {"pmid": "555"}, HOM_NAY) == ("", False)
    van = NC.render_de_tai(d, HOM_NAY, lambda r: {"ten": None, "rut_ma": "", "rut_nhan": "chưa kiểm ở đây", "rut_duong": False, "chu_de": []})
    assert "chưa bị rút" not in van.lower()


def test_tra_hop_nhat_duong_tinh_tu_bat_ky_nguon_nao_la_nhan():
    d = de_tai_bn({"111": "retracted", "222": "ok", "333": "ok"}, pmids=("111", "222", "333"))

    def tra(r):
        if r["pmid"] == "222":
            return {"ten": "PMID 222", "rut_ma": "da-rut", "rut_nhan": "ĐÃ BỊ RÚT", "rut_duong": True, "chu_de": []}
        if r["pmid"] == "333":
            return {"ten": "PMID 333", "rut_ma": "da-kiem-con-han", "rut_nhan": "Đã kiểm rút bài (còn hạn trong sổ)", "rut_duong": False, "chu_de": []}
        return {"ten": "PMID 111", "rut_ma": "chua-kiem-rut-bai", "rut_nhan": "CHƯA KIỂM rút bài", "rut_duong": False, "chu_de": []}

    kq = {r["pmid"]: t for r, t in NC.tra_hop_nhat(d, tra, HOM_NAY)}
    assert kq["111"]["rut_duong"] and "CẦN XEM" in kq["111"]["rut_nhan"], "biên nhận dương, vault chưa kiểm ⇒ dương"
    assert kq["222"]["rut_duong"] and kq["222"]["rut_nhan"] == "ĐÃ BỊ RÚT", "vault dương, biên nhận ok ⇒ vault thắng"
    assert kq["333"]["rut_nhan"].startswith("Đã kiểm rút bài (còn hạn"), "vault đã kiểm còn hạn ⇒ giữ nhãn vault"


# ───────────────────────────── dựng ghi chú ─────────────────────────────
def tra_trong(r):
    return {"ten": None, "rut_ma": "", "rut_nhan": "chưa kiểm ở đây", "rut_duong": False, "chu_de": []}


def test_ghi_chu_do_duoc_co_bang_11_cong_khong_noi_da_ky_va_chi_ghi_vai(tmp_path):
    d = NC.doc_de_tai(tao_y_khoa(tmp_path), MA)
    van = NC.render_de_tai(d, HOM_NAY, tra_trong)
    hang = [l for l in van.split("\n") if re.match(r"\| G\d+ \|", l)]
    assert len(hang) == 11
    assert "KHÔNG ký, KHÔNG mở cổng" in van and "Cần bác sĩ kiểm chứng" in van
    assert "vai: Hội đồng Đạo đức" in van and "thống kê viên" in van and "STATISTICIAN" not in van
    assert "đã ký" not in van.lower()
    assert TEN_NGUOI not in van


def test_ghi_chu_khong_do_duoc_noi_ro_khong_phai_on_cung_khong_phai_loi(tmp_path):
    d = NC.doc_de_tai(tao_y_khoa(tmp_path, do="RAW:hỏng"), MA)
    van = NC.render_de_tai(d, HOM_NAY, tra_trong)
    assert "⚪ Không đo được trạng thái cổng lượt này" in van
    assert "Không có nghĩa là ổn, cũng không có nghĩa là lỗi" in van
    assert not [l for l in van.split("\n") if re.match(r"\| G\d+ \|", l)], "không đo được thì KHÔNG được bịa bảng cổng"
    assert "```mermaid" not in van
    assert doc_fm(van)["do_duoc"] is False


def test_ghi_chu_khung_do_khi_dang_trich_nguon_da_rut(tmp_path):
    d = NC.doc_de_tai(tao_y_khoa(tmp_path), MA)

    def tra(r):
        if r["pmid"] == "111":
            return {"ten": "PMID 111", "rut_ma": "da-rut", "rut_nhan": "ĐÃ BỊ RÚT", "rut_duong": True, "chu_de": ["A"]}
        return tra_trong(r)

    van = NC.render_de_tai(d, HOM_NAY, tra)
    assert "[!danger] Đề tài đang trích 1 nguồn" in van and "> - [[PMID 111]]: ĐÃ BỊ RÚT" in van
    fm = doc_fm(van)
    assert fm["tltk_da_rut_hoac_quan_ngai"] == 1 and "ebm/da-rut" in fm["tags"]


def test_ghi_chu_tat_dinh_va_chu_de_lien_quan_xep_theo_so_nguon_chung(tmp_path):
    d = NC.doc_de_tai(tao_y_khoa(tmp_path, pmids=("1", "2", "3")), MA)

    def tra(r):
        cd = {"1": ["Y", "X"], "2": ["X"], "3": []}[r["pmid"]]
        return {"ten": "PMID " + r["pmid"], "rut_ma": "chua-kiem-rut-bai", "rut_nhan": "CHƯA KIỂM rút bài", "rut_duong": False, "chu_de": cd}

    a, b = NC.render_de_tai(d, HOM_NAY, tra), NC.render_de_tai(d, HOM_NAY, tra)
    assert a == b
    assert a.index("[[X]] | 2") < a.index("[[Y]] | 1"), "chủ đề chung nhiều nguồn hơn phải đứng trước"
    assert "**3/3** nguồn có hồ sơ" in a


def test_chi_muc_bang_de_tai_x_cong_va_viec_cho_ky(tmp_path):
    ds = [NC.doc_de_tai(tao_y_khoa(tmp_path), MA)]
    van = NC.render_chi_muc(ds, HOM_NAY, tra_trong)
    bang = van.split("| Cổng | [[%s]] |\n" % MA, 1)[1].split("\n\n", 1)[0].splitlines()[1:]
    o = dict([x.strip() for x in d.strip("|").split("|")] for d in bang)
    assert list(o) == ["Khâu đang mở", *NC.CAC_CONG, "Tài liệu có hồ sơ", "Nguồn đã rút"] and o["Khâu đang mở"] == "G2"
    assert [o[g].split(" ")[0] for g in NC.CAC_CONG] == ["✅", "✅", "✍️", "🟡", "✍️", "🛠", "⏸", "▫️", "▫️", "▫️", "⏸"]
    assert all(len(o[g].split(" ", 1)) == 2 for g in NC.CAC_CONG), "biểu tượng phải kèm chữ, không bắt người đọc tra chú giải"
    assert "| [[%s]] | G2 | Hội đồng Đạo đức |" % MA in van
    assert "Máy KHÔNG ký thay" in van
    rong = NC.render_chi_muc([], HOM_NAY, tra_trong)
    assert "Không thấy đề tài thật nào" in rong


def test_chi_muc_nhieu_de_tai_chia_bang_ba_cot(tmp_path):
    """Mỗi đề tài một cột: quá ba đề tài thì sang bảng kế, không kéo bảng rộng ra."""
    d = NC.doc_de_tai(tao_y_khoa(tmp_path), MA)
    van = NC.render_chi_muc([d] * 4, HOM_NAY, tra_trong)
    dau = [x for x in van.splitlines() if x.startswith("| Cổng |")]
    assert [x.count("[[") for x in dau] == [3, 1] and van.count("| G10 |") == 2


# ───────────────────────────── độ cũ + manifest ─────────────────────────────
def man_tu(y: Path, do_duoc=True, thu_luc=None) -> dict:
    ra = {}
    for ma in NC.liet_ke_de_tai(y):
        ra[ma] = {"fp": NC.dau_van_tay(y / "exports" / ma), "do_duoc": do_duoc, "khoa": []}
        if thu_luc:
            ra[ma]["thu_luc"] = thu_luc
    return ra


def test_da_cu_khong_co_repo_y_khoa_khong_tinh_la_cu(tmp_path):
    assert NC.da_cu(tmp_path / "goc", {"a": {}}, BAY_GIO) == (False, "")


def test_da_cu_theo_danh_sach_va_dau_van_tay(tmp_path):
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc)
    assert NC.da_cu(goc, man_tu(y), BAY_GIO) == (False, "")
    cu, vi = NC.da_cu(goc, {}, BAY_GIO)
    assert cu and "danh sách đề tài" in vi
    (y / "exports" / MA / "approval_ledger.json").write_text("[]", encoding="utf-8")
    cu, vi = NC.da_cu(goc, man_tu(y) | {MA: {"fp": "khac", "do_duoc": True}}, BAY_GIO)
    assert cu and MA in vi


def test_da_cu_thu_lai_sau_1_gio_chi_khi_may_du_dieu_kien(tmp_path, monkeypatch):
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc)
    truoc_1h = (BAY_GIO - dt.timedelta(minutes=30)).isoformat()
    truoc_2h = (BAY_GIO - dt.timedelta(hours=2)).isoformat()
    venv = tmp_path / "venv-py"
    venv.write_text("", encoding="utf-8")
    monkeypatch.setattr(NC, "VENV_PY", venv)
    assert NC.da_cu(goc, man_tu(y, False, truoc_1h), BAY_GIO) == (False, ""), "mới thử 30 phút trước ⇒ chưa thử lại"
    cu, vi = NC.da_cu(goc, man_tu(y, False, truoc_2h), BAY_GIO)
    assert cu and "thử lại" in vi
    monkeypatch.setattr(NC, "VENV_PY", tmp_path / "khong-co")
    assert NC.da_cu(goc, man_tu(y, False, truoc_2h), BAY_GIO) == (False, ""), "máy không đủ điều kiện đo thì đừng báo cũ mãi"


def test_muc_manifest_khong_dau_thoi_gian_khi_do_duoc():
    d1 = NC.DeTai(ma="a", do_duoc=True, dau_van_tay="f", tham_khao=[{"pmid": "2", "doi": ""}, {"pmid": "1", "doi": ""}, {"pmid": "", "doi": ""}])
    d2 = NC.DeTai(ma="b", do_duoc=False, dau_van_tay="g")
    m = NC.muc_manifest([d1, d2], X.khoa_cua_tham_khao, BAY_GIO)
    assert m["a"] == {"fp": "f", "do_duoc": True, "khoa": [["PMID", "1"], ["PMID", "2"]]}
    assert m["b"]["do_duoc"] is False and m["b"]["thu_luc"] == BAY_GIO.isoformat()


# ───────────────────────────── tích hợp qua `X.chay` ─────────────────────────────
def test_chay_sinh_lop_nghien_cuu_va_noi_hai_chieu(tmp_path):
    goc = tmp_path / "goc"
    tao_y_khoa(goc, bien_nhan={"111": "ok", "999": "ok"})
    rc, goc, vault = chay_xong(tmp_path, goc)
    assert rc == 0
    gc = vault / NC.THU_MUC / (MA + ".md")
    assert gc.is_file() and (vault / X.THU_MUC_CHI_MUC / "Đề tài nghiên cứu.md").is_file()
    van = doc(gc)
    assert "[[PMID 111]]" in van and "chưa có hồ sơ trong vault" in van, "111 có hồ sơ, 999 thì không"
    assert re.search(r"\[\[(A|B)\]\] \| 1", _tran(van))
    hub = doc(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")
    assert "## Đề tài nghiên cứu trích nguồn này" in hub and "[[%s]]" % MA in hub
    assert "Đề tài nghiên cứu trích nguồn" not in doc(vault / X.THU_MUC_BANG_CHUNG / "PMID 222.md")
    dau = doc(vault / X.TEN_TRANG_DAU)
    assert X.lien_trang_dau("Đề tài nghiên cứu", X.NC.DUONG_CHI_MUC) in dau and "Đề tài nghiên cứu (hệ G0–G10) đã soi" in dau


def test_chay_lai_khong_doi_gi_ke_ca_manifest(tmp_path):
    goc = tmp_path / "goc"
    tao_y_khoa(goc, bien_nhan={"111": "ok"})
    rc, goc, vault = chay_xong(tmp_path, goc)
    truoc = chup(vault)
    rc2, *_ = chay_xong(tmp_path, goc, vault)
    assert rc2 == 0 and chup(vault) == truoc, "KN-11: chạy lại không được chạm tệp nào (kể cả manifest)"


def test_manifest_ghi_de_tai_khong_dau_thoi_gian_va_khoa_hub(tmp_path):
    goc = tmp_path / "goc"
    tao_y_khoa(goc)
    rc, goc, vault = chay_xong(tmp_path, goc)
    m = X.doc_manifest(vault)
    assert m["de_tai"][MA]["do_duoc"] is True and "thu_luc" not in m["de_tai"][MA]
    assert ["PMID", "111"] in m["de_tai"][MA]["khoa"]


def test_kiem_cu_khi_so_cai_cua_de_tai_doi_roi_het_cu_sau_khi_sinh_lai(tmp_path):
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc)
    rc, goc, vault = chay_xong(tmp_path, goc)
    cu, _ = X.da_cu(vault, goc, BAY_GIO)
    assert cu is False
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO, cong_ok) == 0
    (y / "exports" / MA / "approval_ledger.json").write_text(json.dumps([{"gate_id": "G2"}]), encoding="utf-8")
    cu, vi = X.da_cu(vault, goc, BAY_GIO)
    assert cu and vi.startswith("lớp nghiên cứu:") and MA in vi
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO, cong_ok) == 1
    chay_xong(tmp_path, goc, vault)
    assert X.da_cu(vault, goc, BAY_GIO)[0] is False


def test_de_tai_moi_xuat_hien_thi_cu(tmp_path):
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc)
    rc, goc, vault = chay_xong(tmp_path, goc)
    tao_y_khoa(goc, ma="de-tai-thu-B")
    cu, vi = X.da_cu(vault, goc, BAY_GIO)
    assert cu and "danh sách đề tài" in vi


def test_khong_co_repo_y_khoa_giu_nguyen_lop_cu_khong_xoa_khong_bia(tmp_path):
    import shutil
    goc = tmp_path / "goc"
    tao_y_khoa(goc, bien_nhan={"111": "ok"})
    rc, goc, vault = chay_xong(tmp_path, goc)
    gc = vault / NC.THU_MUC / (MA + ".md")
    chi = vault / X.THU_MUC_CHI_MUC / "Đề tài nghiên cứu.md"
    truoc = {p: doc(p) for p in (gc, chi, vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")}
    dau_truoc = doc(vault / X.TEN_TRANG_DAU)
    de_tai_cu = X.doc_manifest(vault)["de_tai"]
    shutil.rmtree(goc / "medical-ebm-automation")
    assert X.da_cu(vault, goc, BAY_GIO)[0] is False, "không đo được ≠ cũ"
    rc2, *_ = chay_xong(tmp_path, goc, vault)
    assert rc2 == 0
    for p, van in truoc.items():
        assert p.is_file() and doc(p) == van, "lớp nghiên cứu phải được GIỮ NGUYÊN khi không đo được: %s" % p.name
    assert X.doc_manifest(vault)["de_tai"] == de_tai_cu
    dau = doc(vault / X.TEN_TRANG_DAU)
    # Lớp cũ giữ nguyên, trang chỉ mục KHÔNG được sinh lại ở lượt này ⇒ trang đầu giữ `[[…]]` (không đoán đường dẫn — Obsidian vẫn
    # phân giải theo tên); `VD.doi_lien_ket` chỉ đổi liên kết tới tệp CÓ trong lượt sinh.
    assert "⚪ lượt này không đo được" in dau and "[[Đề tài nghiên cứu]]" in dau, "trang đầu phải NÓI không đo được, không lặng lẽ bỏ dòng"
    assert "đã soi" in dau_truoc and "đã soi" not in dau


def test_khong_co_repo_y_khoa_ghi_chu_de_tai_bi_sua_tay_thi_luu_ban_sua_khong_giu_nhu_nguyen(tmp_path):
    """Giữ lớp khi không đo được CHỈ áp cho tệp còn nguyên băm; tệp bác sĩ đã sửa tay theo luật chung (lưu `.bak` rồi mới đổi),
    không được «giữ nguyên» rồi ghi băm bản sửa vào manifest như thể máy sinh ra (lần sau sẽ ghi đè mất bản sửa, không `.bak`)."""
    import shutil
    goc = tmp_path / "goc"
    tao_y_khoa(goc)
    rc, goc, vault = chay_xong(tmp_path, goc)
    gc = vault / NC.THU_MUC / (MA + ".md")
    gc.write_text(doc(gc) + "\nBÁC SĨ VIẾT THÊM\n", encoding="utf-8")
    shutil.rmtree(goc / "medical-ebm-automation")
    rc2, *_ = chay_xong(tmp_path, goc, vault)
    assert rc2 == 0
    assert any("BÁC SĨ VIẾT THÊM" in doc(p) for p in (vault / X.THU_MUC_BAN_SUA_TAY).rglob("*.bak")), "bản sửa tay phải được lưu"
    assert not gc.exists() or "bác sĩ viết thêm" not in doc(gc).lower()


def test_lien_quan_chi_lay_chu_de_hien_hanh_khong_lay_ban_cu():
    """Bảng «chủ đề liên quan» của ghi chú đề tài chỉ nêu chủ đề HIỆN HÀNH chung nguồn; bản cũ đã được thay là lịch sử."""
    h = X.HoSoHub("PMID", "111", pmid="111", dong=[
        {"slug": "chu-de-hien-hanh", "title": "t", "cur": True, "lc": "a"},
        {"slug": "chu-de-ban-cu", "title": "t", "cur": False, "lc": "a"},
    ], rut="chua-kiem-rut-bai")
    tra = X.lap_tra({("PMID", "111"): h}, {("PMID", "111"): "PMID 111"})
    kq = tra({"pmid": "111"})
    assert kq["chu_de"] == ["chu-de-hien-hanh"], "chủ đề của bản cũ không được lẫn vào"


def test_tra_tltk_co_ca_pmid_lan_doi_tim_ho_so_khoa_doi_khi_khong_co_khoa_pmid():
    """Mục chứng cứ chỉ ghi DOI ⇒ hồ sơ nguồn khoá DOI; TLTK đề tài mang cả PMID lẫn DOI vẫn phải thấy hồ sơ (cùng luật đối
    chiếu EndNote: khớp BẤT KỲ định danh nào), không báo «chưa có hồ sơ» oan. Có khoá PMID thì khoá PMID thắng."""
    kd = X.khoa_hub("", X.chuan_doi("10.7759/cureus.77345"))
    h = X.HoSoHub("DOI", kd[1], doi=kd[1], dong=[{"slug": "cd", "title": "t", "cur": True, "lc": "a"}], rut="chua-kiem-rut-bai")
    tra = X.lap_tra({kd: h}, {kd: "DOI hồ sơ"})
    kq = tra({"pmid": "39944421", "doi": "10.7759/CUREUS.77345"})
    assert kq["ten"] == "DOI hồ sơ" and kq["chu_de"] == ["cd"]
    assert tra({"pmid": "39944421", "doi": ""})["ten"] is None
    hp = X.HoSoHub("PMID", "39944421", pmid="39944421", dong=[], rut="chua-kiem-rut-bai")
    tra2 = X.lap_tra({kd: h, ("PMID", "39944421"): hp}, {kd: "DOI hồ sơ", ("PMID", "39944421"): "PMID hồ sơ"})
    assert tra2({"pmid": "39944421", "doi": "10.7759/cureus.77345"})["ten"] == "PMID hồ sơ"


def test_trich_theo_hub_ghi_ca_khoa_phu_doi_cho_lien_ket_nguoc():
    d = NC.DeTai(ma="DT", tieu_de="t", tham_khao=[{"pmid": "39944421", "doi": "10.7759/cureus.77345"}, {"pmid": "", "doi": "10.1234/y"}])
    t = X.trich_theo_hub([d], None)
    assert t[("PMID", "39944421")] == ["DT"] and t[X.khoa_hub("", X.chuan_doi("10.7759/cureus.77345"))] == ["DT"]
    assert t[X.khoa_hub("", X.chuan_doi("10.1234/y"))] == ["DT"] and len(t) == 3


def test_khong_co_repo_y_khoa_tu_dau_thi_khong_sinh_lop_va_manifest_khong_co_de_tai(tmp_path):
    rc, goc, vault = chay_xong(tmp_path)
    assert rc == 0
    assert not (vault / NC.THU_MUC).exists() and not (vault / X.THU_MUC_CHI_MUC / "Đề tài nghiên cứu.md").exists()
    assert "de_tai" not in X.doc_manifest(vault)
    assert "[[Đề tài nghiên cứu]]" not in doc(vault / X.TEN_TRANG_DAU)


def test_cong_cu_do_hong_thi_ghi_khong_do_duoc_va_manifest_nho_lan_thu(tmp_path):
    goc = tmp_path / "goc"
    tao_y_khoa(goc, do="RAW:hỏng")
    rc, goc, vault = chay_xong(tmp_path, goc)
    assert rc == 0
    van = doc(vault / NC.THU_MUC / (MA + ".md"))
    assert "⚪ Không đo được" in van and "```mermaid" not in van
    r = X.doc_manifest(vault)["de_tai"][MA]
    assert r["do_duoc"] is False and r["thu_luc"] == BAY_GIO.replace(microsecond=0).isoformat()
    assert "⚪" in doc(vault / X.THU_MUC_CHI_MUC / "Đề tài nghiên cứu.md")


def test_nguon_da_rut_o_vault_thanh_khung_do_dau_ghi_chu_de_tai(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(
        duong_tinh={("pmid", "111"): "retracted"}, ghi={("pmid", "111"): "Kiểm ngày 2026-11-20."}))
    goc = tmp_path / "goc"
    tao_y_khoa(goc)
    rc, goc, vault = chay_xong(tmp_path, goc)
    van = doc(vault / NC.THU_MUC / (MA + ".md"))
    assert "[!danger] Đề tài đang trích 1 nguồn" in van and "ebm/da-rut" in doc_fm(van)["tags"]
    assert "🔴 1" in doc(vault / X.THU_MUC_CHI_MUC / "Đề tài nghiên cứu.md")


def test_bien_nhan_a12_duong_tinh_cho_nguon_ngoai_vault_van_thanh_khung_do(tmp_path):
    goc = tmp_path / "goc"
    tao_y_khoa(goc, bien_nhan={"999": "retracted", "111": "ok"})
    rc, goc, vault = chay_xong(tmp_path, goc)
    van = doc(vault / NC.THU_MUC / (MA + ".md"))
    assert "[!danger] Đề tài đang trích 1 nguồn" in van and "PMID 999" in van and "**Cần xem**" in van


def test_mot_chieu_khong_ghi_gi_vao_repo_y_khoa(tmp_path):
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc, bien_nhan={"111": "ok"})
    truoc = chup(y)
    chay_xong(tmp_path, goc)
    sau = chup(y)
    assert sau == truoc, "ranh giới A: lượt sinh KHÔNG được thêm/sửa/xoá tệp nào trong repo y khoa (kể cả __pycache__)"


def test_khong_pii_khong_ten_nguoi_khong_chu_ky_khong_du_lieu_tho(tmp_path):
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc, bien_nhan={"111": "ok"})
    (y / "data").mkdir()
    (y / "data" / "phieu_khao_sat.csv").write_text("ho_ten,sdt\n%s,SDT-CANARY-GIA\n" % TEN_NGUOI, encoding="utf-8")
    rc, goc, vault = chay_xong(tmp_path, goc)
    for p in vault.rglob("*"):
        if p.is_file() and p.suffix in (".md", ".json", ".canvas"):
            t = doc(p)
            assert TEN_NGUOI not in t, "PII lọt vào %s" % p.relative_to(vault)
            assert "approver_signature" not in t and "v2:shared" not in t and "receipt_signature" not in t and "v4:shared" not in t
            assert "SDT-CANARY-GIA" not in t


def test_de_tai_gia_khong_duoc_soi_vao_vault(tmp_path):
    goc = tmp_path / "goc"
    tao_y_khoa(goc, meta_them={"study_kind": "synthetic_test"})
    rc, goc, vault = chay_xong(tmp_path, goc)
    assert not (vault / NC.THU_MUC / (MA + ".md")).exists()
    assert "so_de_tai: 0" in doc(vault / X.THU_MUC_CHI_MUC / "Đề tài nghiên cứu.md")


def test_chay_thu_khong_ghi_vault_va_khong_ghi_manifest(tmp_path):
    goc = tao_goc(tmp_path)
    tao_y_khoa(goc)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    truoc = chup(vault)
    assert X.chay(args(vault, goc, im=True), BAY_GIO, cong_ok) == 0
    assert chup(vault) == truoc


def test_nghien_cuu_cua_vault_khong_dong_vao_ghi_chu_cua_toi(tmp_path):
    goc = tmp_path / "goc"
    tao_y_khoa(goc)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    cua_toi = vault / "Ghi chú của tôi" / "ghi-chu.md"
    cua_toi.write_text("của bác sĩ", encoding="utf-8")
    chay_xong(tmp_path, goc, vault)
    assert doc(cua_toi) == "của bác sĩ"


def test_ghi_chu_de_tai_bi_sua_tay_thi_luu_ban_sua_roi_moi_ghi_de(tmp_path):
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc)
    rc, goc, vault = chay_xong(tmp_path, goc)
    gc = vault / NC.THU_MUC / (MA + ".md")
    gc.write_text(doc(gc) + "\nBÁC SĨ VIẾT THÊM\n", encoding="utf-8")
    (y / "exports" / MA / "approval_ledger.json").write_text("[]", encoding="utf-8")      # buộc sinh lại
    chay_xong(tmp_path, goc, vault)
    assert "bác sĩ viết thêm" not in doc(gc).lower()
    assert any("BÁC SĨ VIẾT THÊM" in doc(p) for p in (vault / X.THU_MUC_BAN_SUA_TAY).rglob("*.bak"))


def test_mermaid_cua_ghi_chu_de_tai_khong_dung_chi_thi_init_va_khong_ba_dau_phan_tram(tmp_path):
    goc = tmp_path / "goc"
    tao_y_khoa(goc)
    rc, goc, vault = chay_xong(tmp_path, goc)
    van = doc(vault / NC.THU_MUC / (MA + ".md"))
    khoi = re.findall(r"```mermaid\n(.*?)\n```", van, re.S)
    assert len(khoi) == 1 and khoi[0].startswith("flowchart LR") and "%%%" not in khoi[0]


# ───────────────────────────── KN-05: nối dây thật ─────────────────────────────
def _nguon_ham(mod, ten: str) -> str:
    return inspect.getsource(getattr(mod, ten))


def test_noi_day_chay_chinh_goi_thu_thap_va_giu_lop_va_ghi_manifest():
    src = _nguon_ham(X, "_chay_chinh")
    assert "NC.thu_thap(goc)" in src and "_giu_lop_nghien_cuu(" in src and "NC.muc_manifest(" in src
    ast.parse(inspect.getsource(X._chay_chinh))


def test_noi_day_da_cu_goi_lop_nghien_cuu_va_dung_ban_sao_nhan_lop():
    assert "NC.da_cu(" in _nguon_ham(X, "da_cu")
    assert "NC.dung_lop(" in _nguon_ham(X, "dung_ban_sao") and "trich_theo_hub(" in _nguon_ham(X, "dung_ban_sao")
    assert "de_tai_trich" in _nguon_ham(X, "render_hub")


def test_nap_that_bai_thi_tat_lop_va_khong_lam_sap_phan_chung_cu(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "NC", None)
    goc = tmp_path / "goc"
    tao_y_khoa(goc)
    rc, goc, vault = chay_xong(tmp_path, goc)
    assert rc == 0 and (vault / X.THU_MUC_CHU_DE).is_dir()
    assert not (vault / NC.THU_MUC).exists()
    assert X.da_cu(vault, goc, BAY_GIO)[0] is False


def test_mo_dun_nghien_cuu_co_du_8_ranh_gioi_trong_docstring():
    d = NC.__doc__
    for nhan in ("A. CHỈ ĐỌC", "B. KHÔNG KÝ", "C. KHÔNG PII", "D. BẤT ĐỐI XỨNG", "E. ĐỀ TÀI GIẢ", "F. Không có repo y khoa"):
        assert nhan in d, nhan


# ───────────────────────────── đồ thị cho vault mới ─────────────────────────────
def test_cau_hinh_do_thi_co_nhom_mau_de_tai():
    assert any(g["query"] == "tag:#ebm/de-tai" for g in X.CAU_HINH_DO_THI["colorGroups"])


# ───────────── danh mục TLTK: đề cương nộp là nguồn chuẩn (03/12/2026 — C1a 60 TLTK bị báo 9/0) ─────────────
DE_CUONG_MAU = """# Đề cương thử

## 1. Đặt vấn đề

Nội dung có trích dẫn [1, 2].

## 18. TÀI LIỆU THAM KHẢO

1. Tác giả A. Bài một. Tạp chí. 2020;1(1):1-2. PMID: 11111111.
2. Tác giả B. Bài hai. Tạp chí Việt. 2021;2(2):3-4. doi:10.51298/VMJ.v1i1.99.
3. Bộ Y tế. Thông tư 01/2020/TT-BYT. Hà Nội: Bộ Y tế; 2020.

## Phụ lục
"""


def _de_cuong(e: Path, than: str) -> None:
    (e / (NC.TEP_DE_CUONG % e.name)).write_text(than, encoding="utf-8")


def test_danh_muc_tltk_uu_tien_de_cuong_nop_dem_rieng_tai_lieu_khong_dinh_danh(tmp_path):
    e = tao_y_khoa(tmp_path, pmids=("222",)) / "exports" / MA
    _de_cuong(e, DE_CUONG_MAU)
    d = NC.doc_danh_muc_tltk(e, {"pmids": ["5"]})
    assert [(r["pmid"], r["doi"]) for r in d["tham_khao"]] == [("11111111", ""), ("", "10.51298/vmj.v1i1.99")], \
        "đề cương thắng DANH_MUC và study_meta; DOI chuẩn hoá đúng bộ đọc của công cụ nạp EndNote"
    assert d["khong_dinh_danh"] == 1 and d["nguon"] == "%s (mục TÀI LIỆU THAM KHẢO)" % (NC.TEP_DE_CUONG % MA)
    assert d["canh_bao"] == [] and NC.doc_tham_khao(e, {}) == (d["tham_khao"], d["nguon"])


def test_danh_muc_tltk_de_cuong_hong_hay_rong_thi_lui_nguon_va_noi_ra(tmp_path):
    e = tao_y_khoa(tmp_path, pmids=("222",)) / "exports" / MA
    _de_cuong(e, "# Đề cương\n\nKhông có mục tài liệu.\n")
    d = NC.doc_danh_muc_tltk(e)
    assert d["nguon"] == "DANH_MUC_TRICH_DAN_%s.json" % MA and [r["pmid"] for r in d["tham_khao"]] == ["222"]
    assert len(d["canh_bao"]) == 1 and "ValueError" in d["canh_bao"][0] and "lùi nguồn" in d["canh_bao"][0]
    _de_cuong(e, "# Đề cương\n\n## TÀI LIỆU THAM KHẢO\n\n## Phụ lục\n")
    d = NC.doc_danh_muc_tltk(e)
    assert d["nguon"].startswith("DANH_MUC_") and len(d["canh_bao"]) == 1 and "rỗng" in d["canh_bao"][0]


def test_danh_muc_tltk_meta_none_tu_doc_study_meta_meta_rong_thi_khong(tmp_path):
    e = tao_y_khoa(tmp_path, meta_them={"pmids": ["7", "8"]}) / "exports" / MA
    (e / ("DANH_MUC_TRICH_DAN_%s.json" % MA)).unlink()
    d = NC.doc_danh_muc_tltk(e)
    assert [r["pmid"] for r in d["tham_khao"]] == ["7", "8"] and d["nguon"] == "study_meta.json (pmids)"
    rong = NC.doc_danh_muc_tltk(e, {})
    assert rong["nguon"] == "" and rong["tham_khao"] == [] and rong["khong_dinh_danh"] == 0


def test_ghi_chu_de_tai_neu_tai_lieu_khong_dinh_danh_va_canh_bao_lui_nguon(tmp_path):
    y = tao_y_khoa(tmp_path, pmids=("1",))
    _de_cuong(y / "exports" / MA, DE_CUONG_MAU)
    d = NC.doc_de_tai(y, MA)
    assert d.khong_dinh_danh == 1 and len(d.tham_khao) == 2 and d.nguon_tham_khao.startswith("DE_CUONG_NOP_HOI_DONG_")
    van = NC.render_de_tai(d, HOM_NAY, tra_trong)
    assert "Ngoài ra **1** tài liệu tham khảo không có PMID/DOI" in van and "## Tài liệu tham khảo của đề tài (2)" in van
    nen = van.count("> [!warning]")
    d.canh_bao_tham_khao = ["đề cương nộp hỏng"]
    van = NC.render_de_tai(d, HOM_NAY, tra_trong)
    assert "> [!warning] đề cương nộp hỏng" in van and van.count("> [!warning]") == nen + 1
    d.khong_dinh_danh, d.tham_khao = 0, []
    assert "Không đọc được danh mục tài liệu tham khảo có định danh" in NC.render_de_tai(d, HOM_NAY, tra_trong)


# ───────────────────── thư mục TẠM của bộ test/canary trong exports/ (21/12/2026) ─────────────────────
# Bộ test repo y khoa (PYTEST-BLOCK-*, TEST-VONG15-*…) và canary (CANARY-WIRING-*, ZZCANARY-*) tạo đề tài TẠM trong
# `exports/` thật rồi tự dọn. Không lọc ⇒ lượt nền đúng lúc đó sinh `02 Nghiên cứu/<mã>.md`, lượt sau xoá, lần test kế
# tạo lại đúng tên ⇒ OneDrive `HandleRecycledFile` ⇒ tự ngắt (đo 21/12: 25 ghi chú PYTEST-*/TEST-* bị xoá lúc 13:37).
TEN_TAM = ["PYTEST-BLOCK-_with_effect_size_passes", "TEST-VONG15-NI-CLI", "CANARY-WIRING-NC-G2-123-20261221T0600Z-1",
           "ZZCANARY-CAT-NGANG-MO-TA", "pytest-chu-thuong"]


def test_liet_ke_bo_thu_muc_tam_cua_bo_test_va_canary(tmp_path):
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc)
    for ten in TEN_TAM:
        tao_y_khoa(goc, ma=ten)          # đủ study_meta + sổ cái như đề tài thật, KHÔNG mang study_kind
    for ten in ("hai-long-test-C1a", "contest-ngoai-tru"):   # chữ «test» KHÔNG ở đầu ⇒ vẫn là đề tài thật
        tao_y_khoa(goc, ma=ten)
    assert NC.liet_ke_de_tai(y) == ["contest-ngoai-tru", MA, "hai-long-test-C1a"]
    for ten in TEN_TAM:
        assert NC.la_de_tai_thu(ten), ten
    assert not NC.la_de_tai_thu(MA) and not NC.la_de_tai_thu("btm-dtd2-ngoai-tru-BVQY175")


def test_thu_muc_tam_xuat_hien_roi_bien_mat_khong_lam_vault_cu(tmp_path):
    """Test chạy giữa hai lượt nền: thư mục tạm có/không KHÔNG đổi danh sách ⇒ không sinh rồi xoá ghi chú."""
    goc = tmp_path / "goc"
    y = tao_y_khoa(goc)
    man = man_tu(y)
    tao_y_khoa(goc, ma="PYTEST-G2-ARTIFACT-GUARD")
    assert NC.da_cu(goc, man, BAY_GIO) == (False, "")
    ds = NC.thu_thap(goc, ham_do=lambda goc_y, ma: {"loi": "không đo trong test"})
    assert [d.ma for d in ds] == [MA]
