"""Kiểm `tools/xuat_obsidian.py` — bản sao ĐỌC MỘT CHIỀU của kho chứng cứ sang Obsidian (01/12/2026).

Mỗi nhóm test bám MỘT ranh giới an toàn trong docstring của công cụ (một chiều, không tự phán, rút bài bất đối xứng,
chỉ dashboard qua cổng, vault ngoài cây đồng bộ, không mất dữ liệu bác sĩ). Dữ liệu giả hoàn toàn, không mạng, không đụng
dữ liệu thật; khoá nền đặt vào thư mục tạm qua EBM_KHOA_DIR.

Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_xuat_obsidian_20261201.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("xuat_obsidian_dut", REPO / "tools" / "xuat_obsidian.py")
X = importlib.util.module_from_spec(_spec)
sys.modules["xuat_obsidian_dut"] = X
_spec.loader.exec_module(X)

HOM_NAY = dt.date(2026, 12, 1)
BAY_GIO = dt.datetime(2026, 12, 1, 12, 0, 0)


# ───────────────────────────── dữ liệu giả ─────────────────────────────
def muc(pmid=None, doi=None, title="Mục thử", grade="mod", dec="consider", **kw):
    it = {"id": "X", "title": title, "source": "Nguồn thử", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
          "population": "Người lớn", "gradeSource": "GRADE thử", "gradeLevel": grade, "decision": dec,
          "action": "Hành động thử", "references": ["Tài liệu thử"]}
    if pmid:
        it["pmid"] = pmid
    if doi:
        it["doi"] = doi
    it.update(kw)
    return it


def dash(question, items, updated="2026-10-20", eyebrow="Tim mạch · thử"):
    data = {"meta": {"eyebrow": eyebrow, "question": question, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": updated},
            "summary": {"conclusion": "Kết luận thử", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": items}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


FAKE_CONG = ("import sys\n"
             "t = open(sys.argv[1], encoding='utf-8').read()\n"
             "if 'GATE_FAIL' in t:\n    print('  ✗ lỗi giả lập'); sys.exit(1)\n"
             "sys.exit(0)\n")


def tao_goc(tmp_path: Path, dashboards: dict[str, str]) -> Path:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True, exist_ok=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG, encoding="utf-8")
    for ten, html in dashboards.items():
        (goc / "EBM-Dashboards" / ten).write_text(html, encoding="utf-8")
    return goc


def dat_goc(goc: Path, ten: str, html: str) -> None:
    (goc / "EBM-Dashboards" / ten).write_text(html, encoding="utf-8")


def ban_that(ten: str):
    """Nạp BẢN KHÔNG bị monkeypatch của công cụ (autouse fixture vá `X`); đăng ký sys.modules cho dataclass."""
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / "xuat_obsidian.py")
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


def cong_ok(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


def cong_theo_noi_dung(duong, goc):
    return X.chay_cong(duong, goc)


def args(vault, goc, **kw):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    """Khoá nền vào thư mục tạm; sổ rút bài rỗng (hermetic) trừ khi test tự đặt."""
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    # vault_hop_le dùng REPO/Documents/Desktop của máy thật — tmp_path nằm ngoài nên không cần chỉnh


def chay_dung(tmp_path, dashboards, **kw):
    goc = tao_goc(tmp_path, dashboards)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    ham = kw.pop("ham_cong", cong_ok)
    rc = X.chay(args(vault, goc, ap_dung=True, im=True, **kw), BAY_GIO, ham)
    return rc, goc, vault


def doc_fm(duong: Path) -> dict:
    t = duong.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    assert m, "thiếu frontmatter: %s" % duong
    return yaml.safe_load(m.group(1))


def chup_cay(thu_muc: Path) -> dict:
    ra = {}
    for d, _, fs in os.walk(thu_muc):
        for f in fs:
            p = Path(d) / f
            ra[str(p.relative_to(thu_muc))] = (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
    return ra


def hai_dash_chung_pmid(dec_a="apply", dec_b="notyet", gr_a="mod", gr_b="mod"):
    return {"WebDashboard_EBM_A.html": dash("Chủ đề A", [muc(pmid="111", doi="10.1000/aaa", title="Mục A", grade=gr_a, dec=dec_a)]),
            "WebDashboard_EBM_B.html": dash("Chủ đề B", [muc(pmid="111", doi="10.1000/aaa", title="Mục B", grade=gr_b, dec=dec_b)])}


# ───────────────────────────── tiện ích thuần ─────────────────────────────
def test_lam_sach_ten_tep():
    assert X.lam_sach_ten_tep('a/b:c*d?"e<f>g|h#i^j[k]l') == "abcdefghijkl"
    assert X.lam_sach_ten_tep("con") == "_con" and X.lam_sach_ten_tep("LPT1") == "_LPT1"
    assert X.lam_sach_ten_tep("tên có chấm. ") == "tên có chấm"
    assert X.lam_sach_ten_tep("") == "khong-ten" and X.lam_sach_ten_tep("///") == "khong-ten"
    assert len(X.lam_sach_ten_tep("x" * 500)) <= 90
    assert X.lam_sach_ten_tep("e\u0301") == "\u00e9"            # NFC


def test_chuan_pmid_doi():
    assert X.chuan_pmid("PMID: 123") == "123" and X.chuan_pmid(" 40500141 ") == "40500141"
    assert X.chuan_pmid("abc") == "" and X.chuan_pmid(None) == "" and X.chuan_pmid("1234567890") == ""
    assert X.chuan_doi("https://doi.org/10.1056/EVIDoa2500254") == "10.1056/evidoa2500254"
    assert X.chuan_doi("doi: 10.1000/ABC") == "10.1000/abc" and X.chuan_doi("khong-phai-doi") == ""


def test_esc_md_va_o_bang():
    assert "[[" not in X.esc_md("a [[b]] c") and "]]" not in X.esc_md("a [[b]] c")
    assert "|" not in X.o_bang("a|b\nc") and "\n" not in X.o_bang("a|b\nc")


def test_khung_yaml_chiu_chuoi_xau():
    xau = 'có "nháy" và : dấu hai chấm\ndòng hai — ‘unicode’ \\ gạch'
    fm = X.khung_yaml({"a": xau, "b": True, "c": 3, "d": ["x: y", "z"]})
    d = yaml.safe_load(re.match(r"---\n(.*?)\n---$", fm, re.S).group(1))
    assert d["a"] == xau and d["b"] is True and d["c"] == 3 and d["d"] == ["x: y", "z"]


def test_vault_hop_le(tmp_path):
    nha = tmp_path / "home"
    nha.mkdir()
    ok, _ = X.vault_hop_le(nha / "Obsidian-EBM", None, nha)
    assert ok
    for xau in (nha / "Library" / "CloudStorage" / "OneDrive-Personal" / "v", nha / "OneDrive" / "v",
                nha / "Library" / "Mobile Documents" / "x", nha / "Dropbox" / "v", nha / "Documents" / "Obsidian Vault",
                nha / "Desktop" / "v", REPO / "vault"):
        ok, ly = X.vault_hop_le(xau, None, nha)
        assert not ok and ly, str(xau)


# ───────────────────────────── nội dung ghi chú ─────────────────────────────
def test_chu_de_trung_thanh_va_co_loi_canh_bao(tmp_path):
    it = muc(pmid="111", title="Mục A", grade="high", dec="apply", safety="Không dùng ở phụ nữ có thai",
             normativeBasis="contraindication", effectText="aHR 1,02 (0,57–1,82)", flag="Lưu ý thử",
             effect={"measure": "RR", "hr": 0.84, "ci": "0.74–0.95"}, monitoring="Theo dõi gan", vn="Bối cảnh VN thử")
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("Câu hỏi A?", [it])})
    assert rc == 0
    t = (vault / "Chủ đề" / "A.md").read_text(encoding="utf-8")
    for must in ("Câu hỏi A?", "P: p · I: i · C: c · O: o", "Kết luận thử", "Làm A", "Không B", "Cờ C", "PMID 111",
                 "GRADE: Cao", "Quyết định: Áp dụng ngay", "Không dùng ở phụ nữ có thai", "contraindication",
                 "aHR 1,02", "RR = 0.84 (95% CI 0.74–0.95)", "Theo dõi gan", "Bối cảnh VN thử", "Tài liệu thử",
                 "Cần bác sĩ kiểm chứng", "[[PMID 111]]"):
        assert must in t, must
    fm = doc_fm(vault / "Chủ đề" / "A.md")
    assert fm["ebm_sinh_tu_dong"] is True and fm["can_bac_si_kiem_chung"] is True and fm["so_muc"] == 1
    assert fm["so_muc_apply"] == 1 and fm["cong_lien_chinh"] == "PASS-ngoai-tuyen"


def test_moi_ghi_chu_co_loi_canh_bao_va_yaml_hop_le(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert rc == 0
    n = 0
    for p in vault.rglob("*.md"):
        if X.THU_MUC_CUA_TOI in p.parts:
            continue
        n += 1
        assert "Cần bác sĩ kiểm chứng" in p.read_text(encoding="utf-8"), p
        assert doc_fm(p)["ebm_sinh_tu_dong"] is True
    assert n >= 8


def test_hub_lech_decision_dat_canh_nhau(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("apply", "notyet"))
    fm = doc_fm(vault / "Bằng chứng" / "PMID 111.md")
    assert fm["lech_decision"] is True and fm["so_chu_de"] == 2 and "ebm/lech" in fm["tags"]
    t = (vault / "Bằng chứng" / "PMID 111.md").read_text(encoding="utf-8")
    assert "[[A]]" in t and "[[B]]" in t and "[!warning] Khác nhau giữa các bản" in t
    assert "không đổi `decision`" in t and "giữa các chủ đề" in t
    chi = (vault / "Chỉ mục" / "Lệch giữa các chủ đề.md").read_text(encoding="utf-8")
    assert "[[PMID 111]]" in chi


def test_hub_cung_decision_khong_lech(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("consider", "consider"))
    fm = doc_fm(vault / "Bằng chứng" / "PMID 111.md")
    assert fm["lech_decision"] is False and fm["lech_hang"] is False and "ebm/lech" not in fm["tags"]
    assert "Không có nguồn nào lệch" in (vault / "Chỉ mục" / "Lệch giữa các chủ đề.md").read_text(encoding="utf-8")


def test_na_lan_hang_that_khong_phai_lech_hang(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("consider", "consider", gr_a="na", gr_b="mod"))
    fm = doc_fm(vault / "Bằng chứng" / "PMID 111.md")
    assert fm["lech_hang"] is False and fm["khac_co_so_phan_hang"] is True
    t = (vault / "Bằng chứng" / "PMID 111.md").read_text(encoding="utf-8")
    assert "[!info] Khác cơ sở phân hạng" in t and "[!warning]" not in t.split("---", 2)[2]
    assert "không có nghĩa là chứng cứ yếu" in t


def test_hai_hang_that_khac_nhau_la_lech_hang(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("consider", "consider", gr_a="high", gr_b="low"))
    fm = doc_fm(vault / "Bằng chứng" / "PMID 111.md")
    assert fm["lech_hang"] is True and fm["lech_decision"] is False


def test_lech_trong_cung_mot_chu_de_noi_dung_dung_pham_vi(tmp_path):
    it1 = muc(pmid="222", title="Mục 1", dec="apply")
    it2 = muc(pmid="222", title="Mục 2", dec="notyet")
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("A", [it1, it2])})
    t = (vault / "Bằng chứng" / "PMID 222.md").read_text(encoding="utf-8")
    assert "giữa các mục trong cùng một chủ đề" in t and doc_fm(vault / "Bằng chứng" / "PMID 222.md")["so_chu_de"] == 1


def test_khong_tu_phan_dinh_decision_hay_grade(tmp_path):
    """Bản sao KHÔNG đổi decision/gradeLevel: giá trị trong ghi chú đúng từng mục của dashboard."""
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("apply", "notyet", "na", "low"))
    ta = (vault / "Chủ đề" / "A.md").read_text(encoding="utf-8")
    tb = (vault / "Chủ đề" / "B.md").read_text(encoding="utf-8")
    assert "GRADE: Không phân hạng · Quyết định: Áp dụng ngay" in ta
    assert "GRADE: Thấp · Quyết định: Chưa đủ thay đổi" in tb


def test_hub_doi_khi_khong_co_pmid_va_muc_chi_url(tmp_path):
    it = [muc(doi="10.1000/xyz", title="Chỉ DOI"), muc(title="Chỉ URL", url="https://example.org/x")]
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("A", it)})
    assert (vault / "Bằng chứng" / "DOI 10.1000_xyz.md").exists()
    t = (vault / "Chủ đề" / "A.md").read_text(encoding="utf-8")
    assert "https://example.org/x" in t and "không có PMID/DOI" in t


def test_ten_hub_trung_khong_lam_sap_luot(tmp_path):
    it = [muc(doi="10.1000/ab#c", title="1"), muc(doi="10.1000/ab^c", title="2")]
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("A", it)})
    assert rc == 0
    ten = sorted(p.name for p in (vault / "Bằng chứng").glob("*.md"))
    assert len(ten) == 2 and len(set(ten)) == 2
    t = (vault / "Chủ đề" / "A.md").read_text(encoding="utf-8")
    lk = set(re.findall(r"hồ sơ: \[\[([^\]]+)\]\]", t))
    assert lk == {n[:-3] for n in ten}


def test_ten_tep_hop_le_moi_he_dieu_hanh(tmp_path):
    it = [muc(doi="10.1000/a:b*c?d", title="1"), muc(pmid="333", title="2")]
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_Con.html": dash("A", it), "WebDashboard_EBM_Nul.html": dash("B", it)})
    for p in vault.rglob("*"):
        assert not re.search(r'[\\:*?"<>|\x00-\x1f]', p.name), p.name
        assert not p.name.endswith((".", " ")) or p.name.startswith("."), p.name


def test_tat_dinh_khong_co_dau_thoi_gian(tmp_path):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    duoc, khong, _ = X.thu_thap(goc, {}, BAY_GIO, cong_ok)
    a = X.dung_ban_sao(duoc, khong, X.NguonRut(), HOM_NAY)
    b = X.dung_ban_sao(duoc, khong, X.NguonRut(), HOM_NAY)
    assert a == b
    assert X.TEN_TRANG_DAU in a


# ───────────────────────────── rút bài bất đối xứng ─────────────────────────────
def test_duong_tinh_rut_bai_neu_ngay(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(
        duong_tinh={("pmid", "111"): "retracted"}, ghi={("pmid", "111"): "Kiểm ngày 2026-11-20."}))
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("consider", "consider"))
    fm = doc_fm(vault / "Bằng chứng" / "PMID 111.md")
    assert fm["rut_bai"] == "da-rut" and "ebm/da-rut" in fm["tags"]
    t = (vault / "Bằng chứng" / "PMID 111.md").read_text(encoding="utf-8")
    assert "[!danger] ĐÃ BỊ RÚT" in t and "Kiểm ngày 2026-11-20." in t
    cd = (vault / "Chủ đề" / "A.md").read_text(encoding="utf-8")
    assert "[!danger] CÓ NGUỒN ĐÃ RÚT" in cd and doc_fm(vault / "Chủ đề" / "A.md")["rut_bai_dau_hieu"] == 1
    chi = (vault / "Chỉ mục" / "Cần kiểm rút bài.md").read_text(encoding="utf-8")
    assert "## Đã rút / có quan ngại (1)" in chi and "[[PMID 111]]" in chi


def test_quan_ngai_khong_bi_goi_la_da_rut(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(
        duong_tinh={("pmid", "111"): "expression_of_concern"}))
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert doc_fm(vault / "Bằng chứng" / "PMID 111.md")["rut_bai"] == "quan-ngai"


def test_vang_so_khong_bao_gio_la_sach(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    fm = doc_fm(vault / "Bằng chứng" / "PMID 111.md")
    assert fm["rut_bai"] == "chua-kiem-rut-bai"
    for p in vault.rglob("*.md"):
        t = p.read_text(encoding="utf-8")
        assert not re.search(r"chưa bị rút", t, re.I), p
    t = (vault / "Bằng chứng" / "PMID 111.md").read_text(encoding="utf-8")
    assert "CHƯA KIỂM rút bài" in t and "không có nghĩa là bài còn nguyên vẹn" in t


def test_da_kiem_chi_khi_so_co_dau_vet(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(da_kiem={("pmid", "111")}))
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert doc_fm(vault / "Bằng chứng" / "PMID 111.md")["rut_bai"] == "da-kiem-con-han"


def test_so_hong_thanh_chua_kiem_toan_bo(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(loi="không đọc được sổ rút bài (thử)"))
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert doc_fm(vault / "Bằng chứng" / "PMID 111.md")["rut_bai"] == "chua-kiem-rut-bai"
    dau = (vault / X.TEN_TRANG_DAU).read_text(encoding="utf-8")
    assert "[!danger] Không đọc được nguồn rút bài" in dau and "không đọc được sổ rút bài (thử)" in dau


def test_nap_nguon_rut_that_voi_so_tam(tmp_path):
    """Dùng CHÍNH hàm của sổ xác minh nguồn: dương tính → nêu; còn hạn → đã kiểm; quá hạn/vắng → chưa kiểm."""
    goc = tao_goc(tmp_path, {})
    hom = dt.date.today().isoformat()
    cu = (dt.date.today() - dt.timedelta(days=90)).isoformat()
    muc_so = {
        "pmid:111": {"loai": "pmid", "gia_tri": "111", "xac_minh_luc": hom, "kiem_rut_luc": hom, "ghi_chu_rut": "ok", "cac_dashboard": []},
        "pmid:222": {"loai": "pmid", "gia_tri": "222", "xac_minh_luc": hom, "kiem_rut_luc": hom, "da_rut": True,
                     "ghi_chu_rut": "retracted", "nguon_xac_minh": "crossref", "cac_dashboard": []},
        "pmid:333": {"loai": "pmid", "gia_tri": "333", "xac_minh_luc": hom, "kiem_rut_luc": cu, "ghi_chu_rut": "ok", "cac_dashboard": []},
    }
    (goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json").write_text(json.dumps({"phien_ban": 1, "muc": muc_so}), encoding="utf-8")
    X2 = ban_that("xo_that")                                     # bản KHÔNG bị monkeypatch
    kq = X2.nap_nguon_rut(["111", "222", "333", "444"], goc, dung_rw=False)
    assert not kq.loi
    assert kq.tra("111", "")[0] == "da-kiem-con-han"
    assert kq.tra("222", "")[0] == "da-rut" and "crossref" in kq.tra("222", "")[1]
    assert kq.tra("333", "")[0] == "chua-kiem-rut-bai"           # quá hạn kiểm rút bài
    assert kq.tra("444", "")[0] == "chua-kiem-rut-bai"           # vắng sổ ≠ sạch


def test_nap_nguon_rut_so_hong_khong_tro_ve_xanh(tmp_path):
    goc = tao_goc(tmp_path, {})
    (goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json").write_text("{khong phai json", encoding="utf-8")
    X2 = ban_that("xo_that2")
    kq = X2.nap_nguon_rut(["111"], goc, dung_rw=False)
    assert kq.loi and kq.tra("111", "")[0] == "chua-kiem-rut-bai"


# ───────────────────────────── chỉ dashboard qua cổng ─────────────────────────────
def test_cong_fail_khong_xuat_va_duoc_liet_ke(tmp_path):
    d = {"WebDashboard_EBM_Tot.html": dash("Tốt", [muc(pmid="111")]),
         "WebDashboard_EBM_Hong.html": dash("Hỏng GATE_FAIL", [muc(pmid="999")])}
    rc, goc, vault = chay_dung(tmp_path, d, ham_cong=cong_theo_noi_dung)
    assert (vault / "Chủ đề" / "Tot.md").exists() and not (vault / "Chủ đề" / "Hong.md").exists()
    assert not (vault / "Bằng chứng" / "PMID 999.md").exists()
    kx = (vault / "Chỉ mục" / "Không xuất.md").read_text(encoding="utf-8")
    assert "WebDashboard_EBM_Hong.html" in kx and "cổng liêm chính FAIL" in kx and "lỗi giả lập" in kx


def test_cong_chua_do_duoc_khong_xuat(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("A", [muc(pmid="111")])},
                               ham_cong=lambda d, g: {"ma": None, "loi": [], "ly_do": "quá giờ"})
    assert not (vault / "Chủ đề" / "A.md").exists()
    assert "CHƯA ĐO ĐƯỢC" in (vault / "Chỉ mục" / "Không xuất.md").read_text(encoding="utf-8")


def test_gia_mau_cong_cu_va_hong_deu_bi_loai_co_ly_do(tmp_path):
    mau = dash("Mẫu", [muc(pmid="1", population="mock")])
    mau = mau.replace('"Người lớn"', '"dữ liệu mẫu"')
    cong_cu = ("<script>const DATA = " + json.dumps({"meta": {"kind": "cong-cu", "question": "Công cụ"}, "items": []}) + ";</script>")
    d = {"WebDashboard_EBM_Mau.html": mau, "WebDashboard_EBM_CongCu.html": cong_cu, "WebDashboard_EBM_Hong.html": "<html>không có dữ liệu</html>",
         "WebDashboard_EBM_Tot.html": dash("Tốt", [muc(pmid="111")])}
    rc, goc, vault = chay_dung(tmp_path, d)
    assert [p.name for p in (vault / "Chủ đề").glob("*.md")] == ["Tot.md"]
    kx = (vault / "Chỉ mục" / "Không xuất.md").read_text(encoding="utf-8")
    assert "giả/mẫu" in kx and "công cụ hỗ trợ" in kx and "không đọc được khối DATA" in kx


def test_chay_cong_that_qua_tien_trinh_con(tmp_path):
    goc = tao_goc(tmp_path, {"WebDashboard_EBM_A.html": dash("A", [muc(pmid="1")]),
                             "WebDashboard_EBM_B.html": dash("B GATE_FAIL", [muc(pmid="2")])})
    assert X.chay_cong(goc / "EBM-Dashboards" / "WebDashboard_EBM_A.html", goc)["ma"] == 0
    kq = X.chay_cong(goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html", goc)
    assert kq["ma"] == 1 and kq["loi"]
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").unlink()
    assert X.chay_cong(goc / "EBM-Dashboards" / "WebDashboard_EBM_A.html", goc)["ma"] is None


def test_cong_cache_theo_bam_va_het_han(tmp_path):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    goi = []

    def dem(duong, g):
        goi.append(duong.name)
        return {"ma": 0, "loi": [], "ly_do": ""}

    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, dem)
    assert sorted(goi) == ["WebDashboard_EBM_A.html", "WebDashboard_EBM_B.html"]
    goi.clear()
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, dem)
    assert goi == []                                               # còn hạn, cùng băm ⇒ không chạy lại cổng
    dat_goc(goc, "WebDashboard_EBM_A.html", dash("Chủ đề A đổi", [muc(pmid="111", doi="10.1000/aaa")]))
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, dem)
    assert goi == ["WebDashboard_EBM_A.html"]                      # chỉ dashboard đổi
    goi.clear()
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO + dt.timedelta(days=X.HAN_CONG_NGAY + 1), dem)
    assert sorted(goi) == ["WebDashboard_EBM_A.html", "WebDashboard_EBM_B.html"]   # quá hạn ⇒ chạy lại hết
    goi.clear()
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG + "# đổi cổng\n", encoding="utf-8")
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO + dt.timedelta(days=X.HAN_CONG_NGAY + 1), dem)
    assert len(goi) == 2                                           # cổng đổi ⇒ chạy lại


# ───────────────────────────── ghi vault an toàn ─────────────────────────────
def test_chay_lai_khong_ghi_gi_va_manifest_khop(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    truoc = chup_cay(vault)
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    sau = chup_cay(vault)
    assert truoc == sau, "chạy lại không đổi gì thì KHÔNG được ghi lại tệp nào (mtime giữ nguyên)"
    mf = X.doc_manifest(vault)
    for rel, h in mf["tep"].items():
        assert X.sha16((vault / rel).read_bytes()) == h


def test_chay_thu_khong_ghi_vault(tmp_path):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    truoc = chup_cay(vault)
    X.chay(args(vault, goc, im=True), BAY_GIO, cong_ok)            # không --ap-dung
    assert chup_cay(vault) == truoc


def test_khong_ghi_ngoai_vault_va_khong_dong_toi_nguon(tmp_path):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    truoc_goc = chup_cay(goc)
    truoc_ngoai = {k for k in chup_cay(tmp_path) if not k.startswith(("vault", "khoa"))}
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert chup_cay(goc) == truoc_goc, "công cụ KHÔNG được ghi vào cây dữ liệu/dashboard/sổ"
    assert {k for k in chup_cay(tmp_path) if not k.startswith(("vault", "khoa"))} == truoc_ngoai


def test_sua_tay_duoc_sao_luu_roi_moi_ghi_de(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    f = vault / "Chủ đề" / "A.md"
    f.write_text(f.read_text(encoding="utf-8") + "\nGHI CHÚ TAY CỦA BÁC SĨ\n", encoding="utf-8")
    dat_goc(goc, "WebDashboard_EBM_A.html", dash("Chủ đề A đã đổi", [muc(pmid="111", doi="10.1000/aaa", title="Mục A")]))
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert "Chủ đề A đã đổi" in f.read_text(encoding="utf-8") and "GHI CHÚ TAY" not in f.read_text(encoding="utf-8")
    baks = list((vault / X.THU_MUC_BAN_SUA_TAY).glob("*.bak"))
    assert len(baks) == 1 and "GHI CHÚ TAY CỦA BÁC SĨ" in baks[0].read_text(encoding="utf-8")


def test_tep_la_trung_ten_khong_bi_de(tmp_path):
    goc = tao_goc(tmp_path, {"WebDashboard_EBM_A.html": dash("A", [muc(pmid="111")])})
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    (vault / "Chủ đề").mkdir()
    la = vault / "Chủ đề" / "A.md"
    la.write_text("TỆP CỦA BÁC SĨ — không phải do hệ sinh\n", encoding="utf-8")
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert la.read_text(encoding="utf-8") == "TỆP CỦA BÁC SĨ — không phải do hệ sinh\n"
    assert "Chủ đề/A.md" not in X.doc_manifest(vault)["tep"]


def test_ghi_chu_cua_toi_va_tep_ngoai_khong_bao_gio_bi_dung(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    cua_toi = vault / X.THU_MUC_CUA_TOI / "ghi chú của tôi.md"
    cua_toi.write_text("Tôi tự viết [[PMID 111]]\n", encoding="utf-8")
    ngoai = vault / "Sổ tay riêng" / "x.md"
    ngoai.parent.mkdir()
    ngoai.write_text("của tôi\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").unlink()              # sinh ra mồ côi
    X.chay(args(vault, goc, ap_dung=True, im=True, chap_nhan_giam=True), BAY_GIO, cong_ok)
    assert cua_toi.read_text(encoding="utf-8") == "Tôi tự viết [[PMID 111]]\n"
    assert ngoai.read_text(encoding="utf-8") == "của tôi\n"
    assert (vault / X.THU_MUC_CUA_TOI / "Đọc tôi.md").exists()


def test_mo_coi_chi_xoa_khi_thuoc_manifest_va_sua_tay_duoc_luu(tmp_path):
    d = hai_dash_chung_pmid()
    d["WebDashboard_EBM_C.html"] = dash("C", [muc(pmid="333")])
    d["WebDashboard_EBM_D.html"] = dash("D", [muc(pmid="444")])
    rc, goc, vault = chay_dung(tmp_path, d)
    b = vault / "Chủ đề" / "B.md"
    b.write_text(b.read_text(encoding="utf-8") + "\nSỬA TAY\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").unlink()
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert not b.exists()
    assert any("SỬA TAY" in p.read_text(encoding="utf-8") for p in (vault / X.THU_MUC_BAN_SUA_TAY).glob("*.bak"))
    assert "Chủ đề/B.md" not in X.doc_manifest(vault)["tep"]


def test_van_an_toan_giam_manh_khong_xoa(tmp_path):
    d = {"WebDashboard_EBM_%s.html" % c: dash(c, [muc(pmid=str(i + 1))]) for i, c in enumerate("ABCD")}
    rc, goc, vault = chay_dung(tmp_path, d)
    for c in "BCD":
        (goc / "EBM-Dashboards" / ("WebDashboard_EBM_%s.html" % c)).unlink()   # còn 1/4 < 50%
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert all((vault / "Chủ đề" / ("%s.md" % c)).exists() for c in "ABCD"), "nghi mất đồng bộ ⇒ KHÔNG xoá"
    X.chay(args(vault, goc, ap_dung=True, im=True, chap_nhan_giam=True), BAY_GIO, cong_ok)
    assert [c for c in "ABCD" if (vault / "Chủ đề" / ("%s.md" % c)).exists()] == ["A"]


def test_thieu_cong_hoac_dashboard_thi_khong_xuat_va_khong_xoa(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    truoc = chup_cay(vault)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").unlink()
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 3
    for p in (goc / "EBM-Dashboards").glob("WebDashboard_*.html"):
        p.unlink()
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG, encoding="utf-8")
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 3
    assert chup_cay(vault) == truoc


def test_vault_trong_cay_dong_bo_bi_tu_choi_va_khong_tao_gi(tmp_path):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    xau = tmp_path / "OneDrive" / "vault"
    assert X.chay(args(xau, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 2
    assert not xau.exists()
    assert X.chay(args(xau, goc, khoi_tao=True, im=True), BAY_GIO, cong_ok) == 2
    assert not xau.exists()
    assert X.chay(args(xau, goc, kiem=True, im=True), BAY_GIO, cong_ok) == 0     # --kiem chỉ bỏ qua êm


def test_trong_vault_chan_thoat_khoi_vault(tmp_path):
    with pytest.raises(ValueError):
        X._trong_vault(tmp_path / "vault", "../ngoai.md")
    with pytest.raises(ValueError):
        X._trong_vault(tmp_path / "vault", "Chủ đề/../../ngoai.md")


def test_khoi_tao_khong_de_cau_hinh_da_co(tmp_path):
    vault = tmp_path / "vault"
    (vault / ".obsidian").mkdir(parents=True)
    (vault / ".obsidian" / "graph.json").write_text('{"cua": "bac si"}', encoding="utf-8")
    (vault / X.THU_MUC_CUA_TOI).mkdir()
    (vault / X.THU_MUC_CUA_TOI / "Đọc tôi.md").write_text("của tôi", encoding="utf-8")
    assert X.khoi_tao(vault) == []
    assert json.loads((vault / ".obsidian" / "graph.json").read_text(encoding="utf-8")) == {"cua": "bac si"}
    assert (vault / X.THU_MUC_CUA_TOI / "Đọc tôi.md").read_text(encoding="utf-8") == "của tôi"
    moi = tmp_path / "v2"
    assert ".obsidian/graph.json" in X.khoi_tao(moi)
    cau_hinh = json.loads((moi / ".obsidian" / "graph.json").read_text(encoding="utf-8"))
    assert {g["query"] for g in cau_hinh["colorGroups"]} >= {"tag:#ebm/lech", "tag:#ebm/da-rut"}


# ───────────────────────────── kiểm cũ + nền ─────────────────────────────
def test_kiem_chua_bat_va_cu_moi(tmp_path):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    vault = tmp_path / "vault"
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 0            # chưa có vault ⇒ chưa bật
    X.khoi_tao(vault)
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 1            # có vault, chưa sinh ⇒ cũ
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 0            # mới
    dat_goc(goc, "WebDashboard_EBM_A.html", dash("đổi", [muc(pmid="111")]))
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 1            # dashboard đổi
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 0
    (goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json").write_text('{"phien_ban": 1, "muc": {}}', encoding="utf-8")
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 1            # sổ rút bài đổi ⇒ cũ
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 0
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO + dt.timedelta(days=X.HAN_CONG_NGAY + 1)) == 1   # cổng quá hạn


def test_kiem_khuon_doi_thi_cu(tmp_path, monkeypatch):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    monkeypatch.setattr(X, "PHIEN_BAN_KHUON", X.PHIEN_BAN_KHUON + 1)
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 1


def test_phong_nen_co_khoa_va_nha_khoa(tmp_path):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    da_phong = []
    assert X.phong_nen(vault, goc, spawner=lambda lenh: da_phong.append(lenh)) is True
    assert da_phong and "--ap-dung" in da_phong[0] and "--trong-nen" in da_phong[0] and X.TEP_KHOA.exists()
    assert X.phong_nen(vault, goc, spawner=lambda lenh: da_phong.append(lenh)) is False        # khoá còn hiệu lực
    assert X.chay(args(vault, goc, kiem=True, im=True), BAY_GIO) == 0                          # cũ nhưng đang chạy nền
    a = args(vault, goc, ap_dung=True, im=True, trong_nen=True)
    assert X.chay(a, BAY_GIO, cong_ok) == 0
    assert not X.TEP_KHOA.exists(), "lượt nền phải nhả khoá khi xong"


def test_luot_nen_nha_khoa_ca_khi_thoat_som(tmp_path):
    goc = tao_goc(tmp_path, {})                                                   # không có dashboard ⇒ thoát sớm mã 3
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    X.TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
    X.TEP_KHOA.write_text("1", encoding="utf-8")
    assert X.chay(args(vault, goc, ap_dung=True, im=True, trong_nen=True), BAY_GIO, cong_ok) == 3
    assert not X.TEP_KHOA.exists()


def test_phong_nen_khong_phong_khi_con_moi_hoac_chua_bat(tmp_path):
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    vault = tmp_path / "vault"
    a = args(vault, goc, phong_nen=True, im=True)
    assert X.chay(a, BAY_GIO) == 0 and not X.TEP_KHOA.exists()                      # chưa bật ⇒ không làm gì


def test_khoa_nen_ngoai_cay_onedrive(tmp_path):
    nha = tmp_path / "nha"
    nha.mkdir()
    env = {k: v for k, v in os.environ.items() if k != "EBM_KHOA_DIR"}
    env.update({"HOME": str(nha), "USERPROFILE": str(nha)})
    code = ("import importlib.util,sys;"
            "s=importlib.util.spec_from_file_location('x',r'%s');m=importlib.util.module_from_spec(s);sys.modules['x']=m;s.loader.exec_module(m);"
            "print(m.TEP_KHOA)" % (REPO / "tools" / "xuat_obsidian.py"))
    out = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, env=env, encoding="utf-8").stdout.strip()
    assert Path(out) == nha / ".claude" / "ebm-khoa" / "obsidian-ban-sao.khoa"
    assert REPO not in Path(out).parents


def test_nguon_khoa_la_mot_dong_dung_thu_muc_khoa():
    van = (REPO / "tools" / "xuat_obsidian.py").read_text(encoding="utf-8")
    dong = [ln for ln in van.splitlines() if re.match(r"\s*TEP_KHOA\s*=", ln)]
    assert len(dong) == 1 and "THU_MUC_KHOA" in dong[0] and "state" not in dong[0]


def test_ghi_nguyen_tu_newline_lf(tmp_path):
    X.ghi_nguyen_tu(tmp_path / "a" / "b.md", "một\nhai\n")
    assert (tmp_path / "a" / "b.md").read_bytes() == "một\nhai\n".encode("utf-8")
    assert not list((tmp_path / "a").glob(".*.tmp"))


# ───────────────────────────── điểm nối vào dây chuyền ─────────────────────────────
def _nap(ten: str):
    s = importlib.util.spec_from_file_location(ten + "_dut", REPO / "tools" / (ten + ".py"))
    m = importlib.util.module_from_spec(s)
    sys.modules[ten + "_dut"] = m
    s.loader.exec_module(m)
    return m


def test_tu_sua_chua_co_muc_obsidian_kiem_nhanh_va_sua_o_nen():
    ts = _nap("tu_sua_chua")
    muc_ = [v for v in ts.VIEC_MAY if any("xuat_obsidian.py" in str(x) for x in v[1])]
    assert len(muc_) == 1
    nhan, kiem, sua, cloud = muc_[0]
    assert "--kiem" in kiem and "--ap-dung" not in kiem             # kiểm chỉ so băm, không bao giờ ghi
    assert sua and "--phong-nen" in sua and "--ap-dung" not in sua  # sửa = phóng NỀN, không chạy nặng trong hook 60 giây
    assert cloud is False                                           # container cloud không có vault của bác sĩ


def test_kiem_khi_vault_chua_bat_thoat_0_im_lang(tmp_path):
    """Đúng lệnh mà tu_sua_chua chạy: máy không dùng Obsidian không bao giờ bị nhắc, không có đầu ra."""
    goc = tao_goc(tmp_path, hai_dash_chung_pmid())
    r = subprocess.run([sys.executable, "-B", str(REPO / "tools" / "xuat_obsidian.py"), "--kiem", "--im",
                        "--vault", str(tmp_path / "chua-co"), "--goc-du-lieu", str(goc)],
                       capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, EBM_KHOA_DIR=str(tmp_path / "khoa")))
    assert r.returncode == 0 and r.stdout.strip() == ""


def _khoi_buoc_10() -> str:
    """Lấy ĐÚNG khối mã thi hành của bước ⑩ trong xuat_goi_cap_nhat.main (không phải bản chép lại)."""
    van = (REPO / "tools" / "xuat_goi_cap_nhat.py").read_text(encoding="utf-8")
    i = van.rindex("\n", 0, van.index('print("⑩ Bản sao Obsidian…")')) + 1   # đầu DÒNG chứa lệnh (giữ nguyên thụt lề)
    j = van.index("# VÁ 13/08/2026", i)
    dong = [ln for ln in van[i:j].splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    return "\n".join(ln[4:] for ln in dong)


def _chay_buoc_10(tmp_path, *, kiem_thu, khong, rc=0, out="", ton_tai=True):
    import types
    goi = []
    root = tmp_path / "root"
    if ton_tai:
        (root / "tools").mkdir(parents=True, exist_ok=True)
        (root / "tools" / "xuat_obsidian.py").write_text("", encoding="utf-8")
    ns = {"a": types.SimpleNamespace(khong_obsidian=khong), "ROOT": root, "py": "PY",
          "_dang_kiem_thu": lambda: kiem_thu, "rc_final": 0,
          "run": lambda lenh, **kw: (goi.append(lenh) or (rc, out))}
    exec(compile(_khoi_buoc_10(), "buoc10", "exec"), ns)
    return goi, ns


def test_buoc_10_phong_nen_khi_binh_thuong_va_khong_doi_rc_final(tmp_path, capsys):
    goi, ns = _chay_buoc_10(tmp_path, kiem_thu=False, khong=False, rc=3, out="⏳ Obsidian: đã phóng\n")
    assert len(goi) == 1 and goi[0][-1] == "--phong-nen" and "xuat_obsidian.py" in str(goi[0][1])
    assert ns["rc_final"] == 0                                       # tiện ích đọc, không phải cổng
    assert "Obsidian" in capsys.readouterr().out


def test_buoc_10_khong_phong_duoi_pytest_hoac_khi_tat_hoac_thieu_cong_cu(tmp_path):
    assert _chay_buoc_10(tmp_path, kiem_thu=True, khong=False)[0] == []
    assert _chay_buoc_10(tmp_path, kiem_thu=False, khong=True)[0] == []
    assert _chay_buoc_10(tmp_path / "x", kiem_thu=False, khong=False, ton_tai=False)[0] == []


def test_buoc_10_nam_sau_buoc_9_va_truoc_tieu_de_tom_tat():
    van = (REPO / "tools" / "xuat_goi_cap_nhat.py").read_text(encoding="utf-8")
    assert van.index('print("⑨ Tóm tắt') < van.index('print("⑩ Bản sao Obsidian') < van.index("tom_tat_bo_nam(result)")
    assert "--khong-obsidian" in van


def test_cua_vao_router_obsidian_ve_dung_chu_va_khong_cuop_ca_lam_sang():
    it = _nap_goi_intent()
    for cau in ("Mở Obsidian xem bản sao kho chứng cứ", "làm mới bản sao Obsidian", "Kết nối Obsidian giúp tôi"):
        r = it.route(cau)
        assert (r.kind, r.target) == ("cong_cu", "tools/xuat_obsidian.py"), (cau, r.kind, r.target)
    # bất đối xứng an toàn: câu có CA lâm sàng vẫn vào nhạc trưởng lâm sàng dù nhắc Obsidian
    r = it.route("Bệnh nhân nam 62 tuổi đau ngực, ghi vào Obsidian giúp tôi")
    assert r.kind == "clinical_case"
    assert (REPO / "tools" / "xuat_obsidian.py").is_file()


def _nap_goi_intent():
    s = importlib.util.spec_from_file_location("intent_obs_dut", REPO / "tools" / "orchestrator" / "intent.py")
    m = importlib.util.module_from_spec(s)
    sys.modules["intent_obs_dut"] = m
    s.loader.exec_module(m)
    return m
