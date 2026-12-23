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

# KHÔNG `pytest.importorskip("yaml")` ở mức mô-đun (02/12/2026): CI bản sao trần không cài PyYAML nên cả tệp từng bị bỏ
# qua trên cả 3 môi trường — 30 chốt của cột Obsidian không chạy mà vẫn «xanh». PyYAML chỉ cần ở hai bài kiểm RIÊNG về
# tính hợp lệ YAML (gọi `_yaml()` bên trong bài, thiếu gói thì bài đó ⚪, các chốt vẫn chạy).
def _tran(t: str) -> str:
    """Bỏ bí danh liên kết wiki (`[[x|tên]]`, `[[x\\|tên]]` → `[[x]]`): từ 16/12/2026 `xuat_obsidian.gan_ten_lien_ket` gắn tên đọc
    được cho liên kết chủ đề; khẳng định ở đây kiểm ĐÍCH liên kết, tên hiển thị có chốt riêng ở
    `test_obsidian_trinh_bay_khoa_hoc_20261216.py`."""
    return re.sub(r"\[\[([^\[\]|\\\n]+)\\?\|[^\[\]\n]*\]\]", r"[[\1]]", t)


def _yaml():
    return pytest.importorskip("yaml")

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


def phan_tich_khung(khung: str) -> dict:
    """Đọc frontmatter mà `khung_yaml` của công cụ sinh ra — mỗi dòng `khoá: <giá trị JSON>` (chuỗi/danh sách ⇒ JSON,
    bool/int giữ nguyên, đều là JSON hợp lệ) — chỉ bằng thư viện chuẩn để chốt chạy được ở mọi môi trường."""
    ra = {}
    for dong in khung.split("\n"):
        khoa, tach, gia_tri = dong.partition(": ")
        assert tach, "dòng frontmatter sai khuôn `khoá: giá trị`: %r" % dong
        ra[khoa] = json.loads(gia_tri)
    return ra


def doc_fm(duong: Path) -> dict:
    t = duong.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    assert m, "thiếu frontmatter: %s" % duong
    return phan_tich_khung(m.group(1))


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
    d = _yaml().safe_load(re.match(r"---\n(.*?)\n---$", fm, re.S).group(1))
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
    t = (vault / X.THU_MUC_CHU_DE / "A.md").read_text(encoding="utf-8")
    for must in ("Câu hỏi A?", "P: p · I: i · C: c · O: o", "Kết luận thử", "Làm A", "Không B", "Cờ C", "PMID 111",
                 "**GRADE:** Cao", "**Quyết định:** Áp dụng ngay", "Không dùng ở phụ nữ có thai",
                 "**Cơ sở của khuyến cáo:** %s" % (X.VD.CHUAN_MUC["contraindication"][:1].upper() + X.VD.CHUAN_MUC["contraindication"][1:]),
                 "aHR 1,02", "RR = 0,84 (KTC 95% 0,74–0,95)", "Theo dõi gan", "Bối cảnh VN thử", "Tài liệu thử",
                 "Cần bác sĩ kiểm chứng", "[[PMID 111]]"):
        assert must in t, must
    assert "contraindication" not in t, "mã máy không hiện cho người đọc (22/12/2026)"
    assert t.split("---\n", 2)[2].lstrip().startswith("# "), "tiêu đề đứng đầu trang, khung cảnh báo ở ngay dưới"
    fm = doc_fm(vault / X.THU_MUC_CHU_DE / "A.md")
    assert fm["ebm_sinh_tu_dong"] is True and fm["can_bac_si_kiem_chung"] is True and fm["so_muc"] == 1
    assert fm["so_muc_apply"] == 1 and fm["cong_lien_chinh"] == "PASS-ngoai-tuyen"


def test_moi_ghi_chu_co_loi_canh_bao_va_yaml_hop_le(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert rc == 0
    n = 0
    for p in vault.rglob("*.md"):
        if X.THU_MUC_CUA_TOI in p.parts:
            continue
        if p.parent.name == X.TI.THU_MUC_MAU and not p.name.startswith("00 "):
            # mẫu để bác sĩ chèn vào ghi chú CỦA MÌNH: mang dấu «hệ sinh» thì ghi chú riêng bị hiểu là của hệ (23/12/2026)
            assert "ebm_sinh_tu_dong" not in p.read_text(encoding="utf-8"), p
            continue
        n += 1
        assert "Cần bác sĩ kiểm chứng" in p.read_text(encoding="utf-8"), p
        assert doc_fm(p)["ebm_sinh_tu_dong"] is True
    assert n >= 8


def test_phan_tich_khung_thu_vien_chuan_khop_yaml_that_tren_moi_ghi_chu(tmp_path):
    """Bài trông chừng bộ đọc bằng thư viện chuẩn: nơi CÓ PyYAML, kết quả phải GIỐNG HỆT `yaml.safe_load` trên MỌI ghi chú
    sinh ra — để bộ đọc đơn giản không trôi khỏi YAML thật (nơi thiếu PyYAML bài này ⚪, không phải đạt)."""
    yaml = _yaml()
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert rc == 0
    n = 0
    for p in vault.rglob("*.md"):
        if X.THU_MUC_CUA_TOI in p.parts:
            continue
        m = re.match(r"---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S)
        assert m, p
        assert phan_tich_khung(m.group(1)) == yaml.safe_load(m.group(1)), p
        n += 1
    assert n >= 8


def test_hub_lech_decision_dat_canh_nhau(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("apply", "notyet"))
    fm = doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")
    assert fm["lech_decision"] is True and fm["so_chu_de"] == 2 and "ebm/lech" in fm["tags"]
    t = _tran((vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md").read_text(encoding="utf-8"))
    assert "[[A]]" in t and "[[B]]" in t and "[!warning] Khác nhau giữa các bản" in t
    assert "không đổi `decision`" in t and "giữa các chủ đề" in t
    chi = (vault / X.THU_MUC_CHI_MUC / "Lệch giữa các chủ đề.md").read_text(encoding="utf-8")
    assert "[[PMID 111]]" in chi


def test_hub_cung_decision_khong_lech(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("consider", "consider"))
    fm = doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")
    assert fm["lech_decision"] is False and fm["lech_hang"] is False and "ebm/lech" not in fm["tags"]
    assert "Không có nguồn nào lệch" in (vault / X.THU_MUC_CHI_MUC / "Lệch giữa các chủ đề.md").read_text(encoding="utf-8")


def test_na_lan_hang_that_khong_phai_lech_hang(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("consider", "consider", gr_a="na", gr_b="mod"))
    fm = doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")
    assert fm["lech_hang"] is False and fm["khac_co_so_phan_hang"] is True
    t = (vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md").read_text(encoding="utf-8")
    assert "[!info] Khác cơ sở phân hạng" in t and "[!warning]" not in t.split("---", 2)[2]
    assert "không có nghĩa là chứng cứ yếu" in t


def test_hai_hang_that_khac_nhau_la_lech_hang(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("consider", "consider", gr_a="high", gr_b="low"))
    fm = doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")
    assert fm["lech_hang"] is True and fm["lech_decision"] is False


def test_lech_trong_cung_mot_chu_de_noi_dung_dung_pham_vi(tmp_path):
    it1 = muc(pmid="222", title="Mục 1", dec="apply")
    it2 = muc(pmid="222", title="Mục 2", dec="notyet")
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("A", [it1, it2])})
    t = (vault / X.THU_MUC_BANG_CHUNG / "PMID 222.md").read_text(encoding="utf-8")
    assert "giữa các mục trong cùng một chủ đề" in t and doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 222.md")["so_chu_de"] == 1


def test_khong_tu_phan_dinh_decision_hay_grade(tmp_path):
    """Bản sao KHÔNG đổi decision/gradeLevel: giá trị trong ghi chú đúng từng mục của dashboard."""
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid("apply", "notyet", "na", "low"))
    ta = (vault / X.THU_MUC_CHU_DE / "A.md").read_text(encoding="utf-8")
    tb = (vault / X.THU_MUC_CHU_DE / "B.md").read_text(encoding="utf-8")
    assert "**GRADE:** Không phân hạng · **Quyết định:** Áp dụng ngay" in ta
    assert "**GRADE:** Thấp · **Quyết định:** Chưa đủ thay đổi" in tb


def test_hub_doi_khi_khong_co_pmid_va_muc_chi_url(tmp_path):
    it = [muc(doi="10.1000/xyz", title="Chỉ DOI"), muc(title="Chỉ URL", url="https://example.org/x")]
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("A", it)})
    assert (vault / X.THU_MUC_BANG_CHUNG / "DOI 10.1000_xyz.md").exists()
    t = (vault / X.THU_MUC_CHU_DE / "A.md").read_text(encoding="utf-8")
    assert "https://example.org/x" in t and "không có PMID/DOI" in t


def test_ten_hub_trung_khong_lam_sap_luot(tmp_path):
    it = [muc(doi="10.1000/ab#c", title="1"), muc(doi="10.1000/ab^c", title="2")]
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("A", it)})
    assert rc == 0
    ten = sorted(p.name for p in (vault / X.THU_MUC_BANG_CHUNG).glob("*.md"))
    assert len(ten) == 2 and len(set(ten)) == 2
    t = (vault / X.THU_MUC_CHU_DE / "A.md").read_text(encoding="utf-8")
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
    fm = doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")
    assert fm["rut_bai"] == "da-rut" and "ebm/da-rut" in fm["tags"]
    t = (vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md").read_text(encoding="utf-8")
    assert "[!danger] Đã bị rút" in t and "Kiểm ngày 20/11/2026." in t   # chuẩn trình bày 06/12
    cd = (vault / X.THU_MUC_CHU_DE / "A.md").read_text(encoding="utf-8")
    assert "[!danger] Có nguồn đã rút" in cd and doc_fm(vault / X.THU_MUC_CHU_DE / "A.md")["rut_bai_dau_hieu"] == 1
    chi = (vault / X.THU_MUC_CHI_MUC / "Cần kiểm rút bài.md").read_text(encoding="utf-8")
    assert "## Đã rút / có quan ngại (1)" in chi and "[[PMID 111]]" in chi


def test_quan_ngai_khong_bi_goi_la_da_rut(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(
        duong_tinh={("pmid", "111"): "expression_of_concern"}))
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")["rut_bai"] == "quan-ngai"


def test_vang_so_khong_bao_gio_la_sach(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    fm = doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")
    assert fm["rut_bai"] == "chua-kiem-rut-bai"
    for p in vault.rglob("*.md"):
        t = p.read_text(encoding="utf-8")
        assert not re.search(r"chưa bị rút", t, re.I), p
    t = (vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md").read_text(encoding="utf-8")
    assert "**Chưa kiểm** rút bài" in t and "không có nghĩa là bài còn nguyên vẹn" in t


def test_da_kiem_chi_khi_so_co_dau_vet(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(da_kiem={("pmid", "111")}))
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")["rut_bai"] == "da-kiem-con-han"


def test_so_hong_thanh_chua_kiem_toan_bo(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(loi="không đọc được sổ rút bài (thử)"))
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    assert doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")["rut_bai"] == "chua-kiem-rut-bai"
    dau = (vault / X.TEN_TRANG_DAU).read_text(encoding="utf-8")
    # Trang đầu chế độ hồ sơ vấn đề (05/12/2026, vòng 3): cảnh báo là MỘT dòng trích dẫn in đậm — không callout (trình xem chuẩn hiện thô)
    assert "> **Không đọc được nguồn rút bài:** không đọc được sổ rút bài (thử)" in dau and "[!danger]" not in dau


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
    assert (vault / X.THU_MUC_CHU_DE / "Tot.md").exists() and not (vault / X.THU_MUC_CHU_DE / "Hong.md").exists()
    assert not (vault / X.THU_MUC_BANG_CHUNG / "PMID 999.md").exists()
    kx = (vault / X.THU_MUC_CHI_MUC / "Không xuất.md").read_text(encoding="utf-8")
    assert "WebDashboard_EBM_Hong.html" in kx and "cổng liêm chính FAIL" in kx and "lỗi giả lập" in kx


def test_cong_chua_do_duoc_khong_xuat(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("A", [muc(pmid="111")])},
                               ham_cong=lambda d, g: {"ma": None, "loi": [], "ly_do": "quá giờ"})
    assert not (vault / X.THU_MUC_CHU_DE / "A.md").exists()
    assert "**chưa đo được**" in (vault / X.THU_MUC_CHI_MUC / "Không xuất.md").read_text(encoding="utf-8")


def test_gia_mau_cong_cu_va_hong_deu_bi_loai_co_ly_do(tmp_path):
    mau = dash("Mẫu", [muc(pmid="1", population="mock")])
    mau = mau.replace('"Người lớn"', '"dữ liệu mẫu"')
    cong_cu = ("<script>const DATA = " + json.dumps({"meta": {"kind": "cong-cu", "question": "Công cụ"}, "items": []}) + ";</script>")
    d = {"WebDashboard_EBM_Mau.html": mau, "WebDashboard_EBM_CongCu.html": cong_cu, "WebDashboard_EBM_Hong.html": "<html>không có dữ liệu</html>",
         "WebDashboard_EBM_Tot.html": dash("Tốt", [muc(pmid="111")])}
    rc, goc, vault = chay_dung(tmp_path, d)
    assert [p.name for p in (vault / X.THU_MUC_CHU_DE).glob("*.md")] == ["Tot.md"]
    kx = (vault / X.THU_MUC_CHI_MUC / "Không xuất.md").read_text(encoding="utf-8")
    assert "giả/mẫu" in kx and "công cụ hỗ trợ" in kx and "không đọc được khối DATA" in kx


def test_tham_dinh_bai_goc_noi_placeholder_khong_lam_dashboard_thanh_gia():
    """17/12/2026: lời lý giải AMSTAR-2 «số đăng ký PROSPERO trong bài là placeholder 'XXXX'» mô tả BÀI GỐC — dashboard vẫn thật;
    cùng chữ ở phần của dashboard (summary, population…) thì vẫn là giả."""
    that = {"meta": {"question": "Cấp cứu ban đầu"}, "summary": {"conclusion": "Kết luận"},
            "items": [{"id": "ITEM-15", "population": "Người lớn",
                       "critical_appraisal": {"cau": {"2": {"ly_do": "số đăng ký trong Methods là placeholder 'XXXX'"}}}}]}
    assert X.la_mau_gia(that) is False
    gia = {"meta": {"question": "Q"}, "summary": {"conclusion": "placeholder"}, "items": [{"id": "ITEM-01"}]}
    assert X.la_mau_gia(gia) is True
    gia_muc = {"meta": {"question": "Q"}, "items": [{"id": "ITEM-01", "population": "dữ liệu mẫu",
                                                       "critical_appraisal": {"ket_luan": "Tổng thể: nguy cơ thấp"}}]}
    assert X.la_mau_gia(gia_muc) is True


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
    f = vault / X.THU_MUC_CHU_DE / "A.md"
    f.write_text(f.read_text(encoding="utf-8") + "\nGHI CHÚ TAY CỦA BÁC SĨ\n", encoding="utf-8")
    dat_goc(goc, "WebDashboard_EBM_A.html", dash("Chủ đề A đã đổi", [muc(pmid="111", doi="10.1000/aaa", title="Mục A")]))
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert "Chủ đề A đã đổi" in f.read_text(encoding="utf-8") and "ghi chú tay" not in f.read_text(encoding="utf-8").lower()
    baks = list((vault / X.THU_MUC_BAN_SUA_TAY).glob("*.bak"))
    assert len(baks) == 1 and "GHI CHÚ TAY CỦA BÁC SĨ" in baks[0].read_text(encoding="utf-8")


def test_tep_la_trung_ten_khong_bi_de(tmp_path):
    goc = tao_goc(tmp_path, {"WebDashboard_EBM_A.html": dash("A", [muc(pmid="111")])})
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    (vault / X.THU_MUC_CHU_DE).mkdir()
    la = vault / X.THU_MUC_CHU_DE / "A.md"
    la.write_text("TỆP CỦA BÁC SĨ — không phải do hệ sinh\n", encoding="utf-8")
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert la.read_text(encoding="utf-8") == "TỆP CỦA BÁC SĨ — không phải do hệ sinh\n"
    assert X.THU_MUC_CHU_DE + "/A.md" not in X.doc_manifest(vault)["tep"]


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
    b = vault / X.THU_MUC_CHU_DE / "B.md"
    b.write_text(b.read_text(encoding="utf-8") + "\nSỬA TAY\n", encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").unlink()
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert not b.exists()
    assert any("SỬA TAY" in p.read_text(encoding="utf-8") for p in (vault / X.THU_MUC_BAN_SUA_TAY).glob("*.bak"))
    assert X.THU_MUC_CHU_DE + "/B.md" not in X.doc_manifest(vault)["tep"]


def test_xoa_mo_coi_don_thu_muc_rong_nhung_giu_thu_muc_con_tep(tmp_path):
    """Xoá hết tệp của một thư mục ⇒ thư mục rỗng bị dọn (đi ngược lên, không quá gốc vault); thư mục còn tệp lạ/ẩn thì GIỮ."""
    vault = tmp_path / "v"
    a = vault / "01 Chỉ mục" / "Cũ" / "Sâu"
    b = vault / "01 Chỉ mục" / "Còn ghi chú"
    a.mkdir(parents=True)
    b.mkdir(parents=True)
    (a / "x.canvas").write_text("x", encoding="utf-8")
    (b / "y.canvas").write_text("y", encoding="utf-8")
    (b / ".ghi-chu-an").write_text("của tôi", encoding="utf-8")
    mf = {"tep": {"01 Chỉ mục/Cũ/Sâu/x.canvas": X.sha16(b"x"), "01 Chỉ mục/Còn ghi chú/y.canvas": X.sha16(b"y")}}
    kq = X.ghi_ban_sao(vault, {}, mf, ap_dung=False, cho_phep_giam=True, dau_thoi_gian="t")
    assert kq["xoa_thu_muc"] == 0 and a.exists(), "chạy thử ⇒ không xoá gì"
    kq = X.ghi_ban_sao(vault, {}, mf, ap_dung=True, cho_phep_giam=True, dau_thoi_gian="t")
    assert kq["xoa"] == 2 and kq["xoa_thu_muc"] == 2, kq
    assert not (vault / "01 Chỉ mục" / "Cũ").exists(), "thư mục rỗng (cả cấp cha rỗng) phải được dọn"
    assert (b / ".ghi-chu-an").exists(), "thư mục còn tệp (kể cả tệp ẩn) KHÔNG bị xoá"
    assert (vault / "01 Chỉ mục").is_dir() and vault.is_dir(), "không dọn quá thư mục còn nội dung, không bao giờ xoá gốc vault"


def test_don_thu_muc_rong_khong_bao_gio_xoa_goc_vault(tmp_path):
    vault = tmp_path / "v"
    vault.mkdir()
    assert X.don_thu_muc_rong(vault, [vault / "a.md"]) == 0 and vault.is_dir()


def test_van_an_toan_giam_manh_khong_xoa(tmp_path):
    d = {"WebDashboard_EBM_%s.html" % c: dash(c, [muc(pmid=str(i + 1))]) for i, c in enumerate("ABCD")}
    rc, goc, vault = chay_dung(tmp_path, d)
    for c in "BCD":
        (goc / "EBM-Dashboards" / ("WebDashboard_EBM_%s.html" % c)).unlink()   # còn 1/4 < 50%
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert all((vault / X.THU_MUC_CHU_DE / ("%s.md" % c)).exists() for c in "ABCD"), "nghi mất đồng bộ ⇒ KHÔNG xoá"
    X.chay(args(vault, goc, ap_dung=True, im=True, chap_nhan_giam=True), BAY_GIO, cong_ok)
    assert [c for c in "ABCD" if (vault / X.THU_MUC_CHU_DE / ("%s.md" % c)).exists()] == ["A"]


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
        X._trong_vault(tmp_path / "vault", X.THU_MUC_CHU_DE + "/../../ngoai.md")


def test_khoi_tao_khong_de_cau_hinh_da_co(tmp_path):
    vault = tmp_path / "vault"
    (vault / ".obsidian").mkdir(parents=True)
    (vault / ".obsidian" / "graph.json").write_text('{"cua": "bac si"}', encoding="utf-8")
    (vault / X.THU_MUC_CUA_TOI).mkdir()
    (vault / X.THU_MUC_CUA_TOI / "Đọc tôi.md").write_text("của tôi", encoding="utf-8")
    (vault / X.THU_MUC_CUA_TOI / "Bản đồ của tôi.canvas").write_text('{"nodes": [], "edges": []}', encoding="utf-8")
    # Vault ĐÃ khởi tạo đủ (06/12/2026: gồm cả đoạn CSS ẩn thuộc tính của ghi chú hệ sinh — bác sĩ đã tắt nó trong Cài đặt).
    (vault / ".obsidian" / "snippets").mkdir()
    (vault / ".obsidian" / "snippets" / (X.TEN_DOAN_CSS_AN_THUOC_TINH + ".css")).write_text(X.CSS_AN_THUOC_TINH, encoding="utf-8")
    (vault / ".obsidian" / "snippets" / (X.TEN_DOAN_CSS_PHONG + ".css")).write_text(X.CSS_PHONG, encoding="utf-8")
    (vault / ".obsidian" / "appearance.json").write_text('{"enabledCssSnippets": []}', encoding="utf-8")
    assert X.khoi_tao(vault) == []
    assert json.loads((vault / ".obsidian" / "appearance.json").read_text(encoding="utf-8")) == {"enabledCssSnippets": []}
    assert json.loads((vault / ".obsidian" / "graph.json").read_text(encoding="utf-8")) == {"cua": "bac si"}
    assert (vault / X.THU_MUC_CUA_TOI / "Đọc tôi.md").read_text(encoding="utf-8") == "của tôi"
    assert (vault / X.THU_MUC_CUA_TOI / "Bản đồ của tôi.canvas").read_text(encoding="utf-8") == '{"nodes": [], "edges": []}'
    moi = tmp_path / "v2"
    da_tao = X.khoi_tao(moi)
    assert ".obsidian/graph.json" in da_tao and "%s/Bản đồ của tôi.canvas" % X.THU_MUC_CUA_TOI in da_tao
    cau_hinh = json.loads((moi / ".obsidian" / "graph.json").read_text(encoding="utf-8"))
    assert {g["query"] for g in cau_hinh["colorGroups"]} >= {"tag:#ebm/lech", "tag:#ebm/da-rut"}
    assert cau_hinh["search"] == "-tag:#ebm/ban-cu", "đồ thị mặc định ẩn bản cũ của chủ đề"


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


def _chay_buoc_10(tmp_path, *, kiem_thu, khong, rc=0, out="", ton_tai=True, online=False):
    import types
    goi = []
    root = tmp_path / "root"
    if ton_tai:
        (root / "tools").mkdir(parents=True, exist_ok=True)
        for ten in ("xuat_obsidian.py", "trich_dan_nguon.py"):
            (root / "tools" / ten).write_text("", encoding="utf-8")
    ns = {"a": types.SimpleNamespace(khong_obsidian=khong, online=online), "ROOT": root, "py": "PY", "dash": "D.html",
          "_dang_kiem_thu": lambda: kiem_thu, "rc_final": 0,
          "run": lambda lenh, **kw: (goi.append(lenh) or (rc, out))}
    exec(compile(_khoi_buoc_10(), "buoc10", "exec"), ns)
    return goi, ns


def test_buoc_10_phong_nen_khi_binh_thuong_va_khong_doi_rc_final(tmp_path, capsys):
    goi, ns = _chay_buoc_10(tmp_path, kiem_thu=False, khong=False, rc=3, out="⏳ Obsidian: đã phóng\n")
    assert len(goi) == 1 and goi[0][-1] == "--phong-nen" and "xuat_obsidian.py" in str(goi[0][1])
    assert ns["rc_final"] == 0                                       # tiện ích đọc, không phải cổng
    assert "Obsidian" in capsys.readouterr().out


def test_buoc_10_co_mang_thi_tai_trich_dan_truoc_loi_mang_van_phong_nen(tmp_path):
    """22/12/2026: lượt dựng vault không gọi mạng ⇒ bản ghi PubMed của bài mới phải có TRƯỚC khi phóng; tải lỗi (mã 2) không chặn vault."""
    goi, ns = _chay_buoc_10(tmp_path, kiem_thu=False, khong=False, rc=2, online=True)
    assert [Path(x[1]).name for x in goi] == ["trich_dan_nguon.py", "xuat_obsidian.py"]
    assert goi[0][2:] == ["--bo-sung", "--dashboard", "D.html"] and goi[1][-1] == "--phong-nen" and ns["rc_final"] == 0
    assert _chay_buoc_10(tmp_path, kiem_thu=True, khong=False, online=True)[0] == [], "dưới pytest không gọi mạng"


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


# ═════════════════ sơ đồ chứng cứ + chuỗi bản nối tiếp (01/12/2026, yêu cầu «vẽ sơ đồ với chứng cứ khi cập nhật») ═════════════════
def cd_gia(tep, items, cau_hoi="Câu hỏi", updated="2026-10-20"):
    return X.ChuDe(slug=X.slug_chu_de(tep), tep=tep, sha="0123456789abcdef",
                   data={"meta": {"question": cau_hoi, "updated": updated}, "items": items})


def hai_ban_noi_tiep(them=None):
    """Cùng một lát cắt «A» hai ngày. 111 giữ nguyên · 222 bị bỏ · 333 đổi (consider/mod → apply/high) · 444 thêm mới."""
    cu = dash("Câu hỏi A", [muc(pmid="111", title="Giữ", grade="mod", dec="apply"),
                            muc(pmid="222", title="Sẽ bỏ", grade="low", dec="consider"),
                            muc(pmid="333", title="Sẽ đổi", grade="mod", dec="consider")], updated="2026-09-01")
    moi = dash("Câu hỏi A", [muc(pmid="111", title="Giữ", grade="mod", dec="apply"),
                             muc(pmid="333", title="Sẽ đổi", grade="high", dec="apply"),
                             muc(pmid="444", title="Mới thêm", grade="low", dec="notyet")], updated="2026-11-20")
    ra = {"WebDashboard_EBM_A_20260901.html": cu, "WebDashboard_EBM_A_20261120.html": moi}
    ra.update(them or {})
    return ra


def khoi_mm(text):
    return re.findall(r"```mermaid\n(.*?)\n```", text, re.S)


def muc_md(text: str, tieu_de: str) -> str:
    """Thân MỘT mục «## <tieu_de>» của ghi chú (tới mục «## » kế tiếp). Phép đếm sơ đồ của một mục phải khoanh đúng mục đó, không đếm
    cả ghi chú."""
    assert ("## %s\n" % tieu_de) in text, "thiếu mục %r" % tieu_de
    return text.split("## %s\n" % tieu_de, 1)[1].split("\n## ", 1)[0]


def bo_muc_khoang_trong(text: str) -> str:
    """Ghi chú bỏ mục chỗ chưa chắc (lớp 05/12/2026, có phép thử riêng ở test_obsidian_khoang_trong_20261205)."""
    dau = "## %s\n" % X.KT.TEN_MUC
    if dau not in text:
        return text
    truoc, sau = text.split(dau, 1)
    return truoc + ("## " + sau.split("\n## ", 1)[1] if "\n## " in sau else "")


_NHAN_CAM = re.compile(r'["`\\|;#<>\[\]{}]|%%')


def kiem_khoi_mm(khoi: str) -> None:
    """Kiểm CÚ PHÁP Mermaid ở mức dòng: chỉ các dạng ta sinh ra; nhãn không còn ký tự có nghĩa cú pháp; mọi lớp có classDef,
    mọi id trong `class` đã được định nghĩa. (Phân tích bằng mermaid.js thật làm ở bước kiểm trình duyệt.)"""
    dong = khoi.split("\n")
    chi_thi = {X.MM_CHI_THI, X.MM_CHI_THI_NGUON}
    assert dong[0] in chi_thi and dong[1] == "flowchart LR"
    nut, lop_dung, lop_def = set(), set(), set()
    for d in dong[2:]:
        m = re.match(r'^  ([A-Za-z0-9_]+)(\["|\(\[")(.*)("\]|"\]\))$', d)
        if m:
            nut.add(m.group(1))
            ben_trong = m.group(3).replace("<br/>", " ")
            assert not _NHAN_CAM.search(ben_trong), "nhãn còn ký tự cú pháp: %r" % d
            continue
        if re.match(r"^  [A-Za-z0-9_]+ --> [A-Za-z0-9_]+$", d):
            continue
        m = re.match(r"^  class ([A-Za-z0-9_,]+) ([a-z_]+)$", d)
        if m:
            lop_dung.add(m.group(2))
            for i in m.group(1).split(","):
                assert i in nut, "class trỏ tới id chưa định nghĩa: %s" % i
            continue
        m = re.match(r"^  classDef ([a-z_]+) .+$", d)
        if m:
            lop_def.add(m.group(1))
            continue
        raise AssertionError("dòng Mermaid lạ: %r" % d)
    assert lop_dung <= lop_def, "lớp dùng mà chưa có classDef: %s" % (lop_dung - lop_def)


def test_lat_cat_va_ngay_trong_ten():
    assert X.lat_cat("WebDashboard_EBM_A_20261120.html") == "WebDashboard_EBM_A.html"
    assert X.lat_cat("WebDashboard_EBM_A.html") == "WebDashboard_EBM_A.html"
    assert X.lat_cat("WebDashboard_EBM_A_20261120.htm") == "WebDashboard_EBM_A.htm"
    assert X.lat_cat("WebDashboard_EBM_A_20261120_Phu.html") == "WebDashboard_EBM_A_20261120_Phu.html"   # ngày không ở cuối ⇒ không phải bản nối tiếp
    assert X.ngay_trong_ten("WebDashboard_EBM_A_20261120.html") == "20261120"
    assert X.ngay_trong_ten("WebDashboard_EBM_A.html") == ""


def test_chuoi_phien_ban_chi_noi_cung_lat_cat():
    cac = [cd_gia("WebDashboard_EBM_A_20261120.html", []), cd_gia("WebDashboard_EBM_A_20260901.html", []),
           cd_gia("WebDashboard_EBM_A_DacBiet_20261001.html", []), cd_gia("WebDashboard_EBM_B.html", [])]
    pb = X.chuoi_phien_ban(cac)                                           # thứ tự đầu vào xáo trộn: kết quả không phụ thuộc
    a1, a2 = X.slug_chu_de("WebDashboard_EBM_A_20260901.html"), X.slug_chu_de("WebDashboard_EBM_A_20261120.html")
    db, b = X.slug_chu_de("WebDashboard_EBM_A_DacBiet_20261001.html"), X.slug_chu_de("WebDashboard_EBM_B.html")
    assert (pb[a1].thu_tu, pb[a1].tong, pb[a1].hien_hanh, pb[a1].ban_truoc) == (1, 2, False, "")
    assert (pb[a2].thu_tu, pb[a2].tong, pb[a2].hien_hanh, pb[a2].ban_truoc) == (2, 2, True, a1)
    assert pb[a1].ban_hien_hanh == pb[a2].ban_hien_hanh == a2
    assert pb[a1].so_sanh is None and pb[a2].so_sanh is not None
    for s in (db, b):                                                     # lát cắt khác / không ngày ⇒ riêng, KHÔNG dán nhãn «có bản mới hơn»
        assert (pb[s].tong, pb[s].hien_hanh, pb[s].ban_truoc, pb[s].so_sanh) == (1, True, "", None)


def test_so_sanh_ban_them_bo_doi_giu_va_trung_tinh():
    cu = cd_gia("WebDashboard_EBM_A_20260901.html", [muc(pmid="111", grade="mod", dec="apply"), muc(pmid="222", title="Bỏ", grade="low", dec="consider"),
                                                    muc(pmid="333", title="Đổi", grade="mod", dec="consider"), muc(pmid="555", title="NA", grade="na", dec="apply")])
    moi = cd_gia("WebDashboard_EBM_A_20261120.html", [muc(pmid="111", grade="mod", dec="apply"), muc(pmid="333", title="Đổi", grade="high", dec="apply"),
                                                     muc(pmid="444", title="Mới", grade="low", dec="notyet"), muc(pmid="555", title="NA", grade="high", dec="apply")])
    ss = X.so_sanh_ban(cu, moi)
    assert [r["title"] for r in ss["them"]] == ["Mới"] and [r["title"] for r in ss["bo"]] == ["Bỏ"]
    assert [r["title"] for r in ss["doi"]] == ["Đổi"] and ss["doi"][0]["doi_dec"] and ss["doi"][0]["doi_hang"]
    assert ss["giu"] == 2, "111 và 555 giữ nguyên (555: `na` → hạng thật KHÔNG tính là đổi mức chứng cứ)"
    assert (ss["so_cu"], ss["so_moi"], ss["ngay_cu"], ss["ngay_moi"]) == (4, 4, "2026-09-01", "2026-11-20")


def _thay_doi(cu: list, moi: list) -> str:
    """Mục «Thay đổi so với bản trước» của bản mới, dựng qua đúng đường chuỗi phiên bản."""
    cac = [cd_gia("WebDashboard_EBM_A_20260901.html", cu), cd_gia("WebDashboard_EBM_A_20261120.html", moi)]
    return "\n".join(X.thay_doi_so_voi_ban_truoc(X.chuoi_phien_ban(cac)[cac[1].slug], {}))


def test_thay_doi_noi_khuyen_cao_nao_doi_tu_gi_sang_gi_va_vi_sao():
    """Bác sĩ 22/12/2026 (ảnh sơ đồ «+0 nguồn mới» và bảng đếm): «không thể hiểu là đang trình bày gì»."""
    doi = muc(pmid="333", title="Dùng thuốc K", grade="high", dec="apply")
    doi["flag"] = "Thử nghiệm lớn năm 2026 cho kết quả nhất quán, độ chắc chắn tăng lên mức cao."
    t = _thay_doi([muc(pmid="111", title="Giữ", grade="mod", dec="apply"), muc(pmid="222", title="Bỏ thuốc B", grade="low", dec="consider"),
                   muc(pmid="333", title="Dùng thuốc K", grade="mod", dec="consider")],
                  [muc(pmid="111", title="Giữ", grade="mod", dec="apply"), doi, muc(pmid="444", title="Thuốc M mới", grade="low", dec="notyet")])
    assert ("So với bản trước [[A_20260901]] (2026-09-01), bản này đổi quyết định hoặc độ chắc chắn ở 1 nguồn; thêm chứng cứ từ 1 nguồn; "
            "không còn dùng 1 nguồn. Các khuyến cáo khác giữ nguyên.") in t
    d = t.split("### Khuyến cáo đổi quyết định hoặc độ chắc chắn", 1)[1].split("###", 1)[0]
    assert "Dùng thuốc K" in d and "*Đổi:* quyết định từ «Cân nhắc chọn lọc» thành «Áp dụng ngay»; độ chắc chắn từ «Trung bình» thành «Cao»." in d
    assert "*Lý do:* " in d and "Thử nghiệm lớn năm 2026 cho kết quả nhất quán" in d
    them = t.split("### Chứng cứ mới đưa vào", 1)[1].split("###", 1)[0]
    assert "Thuốc M mới" in them and "*Dùng thế nào:* chưa đủ thay đổi; độ chắc chắn: thấp." in them
    bo = t.split("### Nguồn không còn dùng", 1)[1]
    assert "Bỏ thuốc B" in bo and "Bản trước ghi «cân nhắc chọn lọc»." in bo
    assert "Giữ." not in t and "```mermaid" not in t and "| " not in t and not re.search(r"\+\d", t), "không sơ đồ, không bảng đếm, không «+0»"
    assert not re.search(r"\b(nâng|hạ)\b", t, re.I), "chỉ TRÌNH BÀY, không phán nâng/hạ"


def test_thay_doi_khong_doi_gi_thi_mot_cau_va_khong_ghi_ly_do_thi_noi_khong_ghi():
    a = [muc(pmid="111", title="Giữ", grade="mod", dec="apply")]
    t = _thay_doi(a, [muc(pmid="111", title="Giữ", grade="mod", dec="apply")])
    assert "Không khuyến cáo nào đổi so với bản trước [[A_20260901]] (2026-09-01): cùng nguồn, cùng quyết định, cùng độ chắc chắn." in t
    assert "###" not in t and len([d for d in t.split("\n") if d.strip()]) == 2
    b = _thay_doi(a, [muc(pmid="111", title="Giữ", grade="mod", dec="consider", gradeSource="")])
    assert "*Đổi:* quyết định từ «Áp dụng ngay» thành «Cân nhắc chọn lọc»." in b and "độ chắc chắn từ" not in b
    assert "*Lý do:* hồ sơ không ghi; đọc nguồn trước khi đổi cách làm theo bản này." in b, "thiếu lý do thì nói thiếu, không bỏ qua"


@pytest.mark.parametrize("s", ['a"b', "x|y", "[a](b)", "{c}", "a;b", "#tag", "%% bình luận", "%%%%", "<script>", "`x`", "a\\b",
                               "dòng\nmới\r\n", "", None, "x" * 500])
def test_mm_nhan_khong_con_ky_tu_cu_phap(s):
    t = X.mm_nhan(s)
    assert not _NHAN_CAM.search(t) and not re.search(r"[\n\r]", t) and 1 <= len(t) <= 70


def test_so_do_chu_de_hop_le_gioi_han_nhom_va_vien_do_cho_nguon_da_rut(tmp_path, monkeypatch):
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut(
        duong_tinh={("pmid", "11001"): "retracted", ("pmid", "11018"): "expression_of_concern"}))
    muc_nhieu = [muc(pmid=str(11000 + i), title='Mục "%d" [x] | y; #z' % i, grade="high", dec="apply") for i in range(20)]
    muc_nhieu.append(muc(pmid="12000", title="Không rõ hạng", grade="na", dec="notyet"))
    for i, m in enumerate(muc_nhieu):
        m["id"] = "ITEM-%02d" % (i + 40)          # mã KHÁC số thứ tự (32 dashboard thật như vậy): sơ đồ phải gọi bằng mã
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash('Câu "hỏi" [A] | B;', muc_nhieu)})
    t = (vault / X.THU_MUC_CHU_DE / "A.md").read_text(encoding="utf-8")
    kh = khoi_mm(muc_md(t, "Sơ đồ chứng cứ"))
    assert len(kh) == 1 and t.count("```") % 2 == 0 and "## Sơ đồ chứng cứ" in t
    assert khoi_mm(muc_md(t, X.KT.TEN_MUC)) == [], "chỗ chưa chắc trình bày bằng câu hỏi và cách xử trí, không bằng sơ đồ nhãn (22/12/2026)"
    for k in khoi_mm(t):            # MỌI sơ đồ của ghi chú phải hợp cú pháp
        kiem_khoi_mm(k)
    assert "Áp dụng ngay · 20 mục (vẽ 10)" in kh[0], "nhóm quá lớn phải nói rõ chỉ vẽ một phần"
    assert len(re.findall(r'^  i1_\d+\["', kh[0], re.M)) == 10
    assert re.search(r"class [\w,]*i1_2[\w,]* rut", kh[0]) and "⚠ ITEM-41 · " in kh[0], "mục đã rút phải mang lớp viền đỏ"
    assert re.search(r"class [\w,]*i1_19[\w,]* rut", kh[0]) and "⚠ ITEM-58 · " in kh[0], "mục 19 (quan ngại) nằm SAU trần nhưng vẫn phải được vẽ"
    assert "⚠ ITEM-59 · " not in kh[0] and "· 20 mục" in kh[0] and kh[0].count("⚠ ") == 2
    assert re.search(r"class [\w,]*i2_21[\w,]* g_na", kh[0]), "`na` tô xám, không tô như «yếu»"
    assert "Chưa đủ thay đổi · 1 mục" in kh[0]
    assert "Màu = mức chứng cứ" in t
    assert "\n### ITEM-41 — " in t and "\n### 2" not in t and "\n### ITEM-02 " not in t, "tiêu đề mục cũng gọi bằng mã, không bằng số thứ tự"


def test_ban_cu_va_ban_moi_trong_ghi_chu_chu_de(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_ban_noi_tiep())
    cu, moi = (vault / X.THU_MUC_CHU_DE / "A_20260901.md"), (vault / X.THU_MUC_CHU_DE / "A_20261120.md")
    fc, fm = doc_fm(cu), doc_fm(moi)
    assert fc["ban_hien_hanh"] is False and "ebm/ban-cu" in fc["tags"] and (fc["ban_thu"], fc["so_ban_cua_chu_de"]) == (1, 2)
    assert fm["ban_hien_hanh"] is True and "ebm/ban-cu" not in fm["tags"] and fm["ban_truoc"] == "[[A_20260901]]"
    assert fm["ban_hien_hanh_la"] == "[[A_20261120]]" and fm["lat_cat"] == "WebDashboard_EBM_A.html"
    tc, tm = cu.read_text(encoding="utf-8"), moi.read_text(encoding="utf-8")
    assert "[!info] Đã có bản nối tiếp mới hơn" in tc and "[[A_20261120]]" in tc and "## Thay đổi so với bản trước" not in tc
    assert "đã có bản nối tiếp mới hơn" not in tm.lower() and "## Thay đổi so với bản trước" in tm
    assert len(khoi_mm(bo_muc_khoang_trong(tc))) == 1 and len(khoi_mm(bo_muc_khoang_trong(tm))) == 1, "mỗi bản đúng một sơ đồ chứng cứ"
    assert "## %s" % X.KT.TEN_MUC not in tc and "## %s" % X.KT.TEN_MUC in tm, "bản CŨ không mang phần chỗ chưa chắc (chỉ bản hiện hành)"
    for k in khoi_mm(tm):
        kiem_khoi_mm(k)
    sec = muc_md(tm, "Thay đổi so với bản trước")
    assert "[[A_20260901" in sec and "quyết định từ «Cân nhắc chọn lọc» thành «Áp dụng ngay»" in sec and "độ chắc chắn từ «Trung bình» thành «Cao»" in sec
    assert re.search(r"Mới thêm.*Nguồn: \[\[PMID 444\]\]", sec) and re.search(r"Sẽ bỏ.*Nguồn: \[\[PMID 222\]\]", sec), "mỗi thay đổi chỉ ra nguồn, bấm được"
    assert "[[PMID 111]]" not in sec, "khuyến cáo giữ nguyên thì không liệt kê"
    assert khoi_mm(sec) == [] and not re.search(r"\b(nâng|hạ)\b", sec, re.I)
    for t in (tc, tm):
        assert t.count("```") % 2 == 0 and CUNG_CO in t


CUNG_CO = "Cần bác sĩ kiểm chứng"


def test_lat_cat_khac_nhau_khong_dan_nhan_ban_cu(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_ban_noi_tiep({
        "WebDashboard_EBM_A_DacBiet_20261001.html": dash("Câu hỏi A đặc biệt", [muc(pmid="111", title="Giữ", grade="mod", dec="apply")]),
        "WebDashboard_EBM_C.html": dash("Câu hỏi C", [muc(pmid="999", title="Riêng C")])}))
    for ten in ("A_DacBiet_20261001", "C"):
        f = doc_fm(vault / X.THU_MUC_CHU_DE / ("%s.md" % ten))
        t = (vault / X.THU_MUC_CHU_DE / ("%s.md" % ten)).read_text(encoding="utf-8")
        assert f["ban_hien_hanh"] is True and f["so_ban_cua_chu_de"] == 1 and "ebm/ban-cu" not in f["tags"]
        assert "đã có bản nối tiếp mới hơn" not in t.lower() and "## Thay đổi so với bản trước" not in t


def test_hub_lech_chi_tinh_ban_hien_hanh_va_ghi_lich_su(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_ban_noi_tiep())
    p = vault / X.THU_MUC_BANG_CHUNG / "PMID 333.md"
    f, t = doc_fm(p), _tran(p.read_text(encoding="utf-8"))
    assert f["lech_decision"] is False and f["lech_hang"] is False and f["doi_qua_cac_ban"] is True
    assert "ebm/lech" not in f["tags"] and (f["so_ban"], f["so_chu_de"], f["so_chu_de_hien_hanh"]) == (2, 1, 1)
    assert "[!info] Đã đổi qua các bản cập nhật" in t and "Khác nhau giữa các bản" not in t
    assert "Sơ đồ — cùng nguồn" not in t, "một chủ đề hiện hành thì không vẽ sơ đồ so sánh nguồn"
    # 22/12/2026: chỉ còn bản HIỆN HÀNH, mỗi thẻ dẫn thẳng tới khuyến cáo; bản cũ gấp trong khung riêng, không trộn
    than, cu = t.split("> [!note]- Các bản cũ (1)")
    assert ("- **[[Câu hỏi A#Khuyến cáo X]] — Sẽ đổi**\n    - **Chủ đề:** [[A_20261120]]\n    - **Quyết định:** Áp dụng ngay · **Mức chứng cứ:** Cao\n"
            "    - **Cơ sở phân hạng:** GRADE thử\n") in than and "A_20260901" not in than.split("## Được trích", 1)[1]
    assert "> - [[A_20260901]] — Trung bình · Cân nhắc chọn lọc — Sẽ đổi" in cu
    assert "## Được trích trong 1 chủ đề" in t
    lech = (vault / X.THU_MUC_CHI_MUC / "Lệch giữa các chủ đề.md").read_text(encoding="utf-8")
    assert "Không có nguồn nào lệch." in lech, "khác biệt do cập nhật nối tiếp KHÔNG phải «hai chủ đề nói ngược nhau»"
    dau = (vault / "00 Bắt đầu.md").read_text(encoding="utf-8")
    assert re.search(r"\| Nguồn khác nhau giữa các bản hiện hành \| 0 \|", dau)
    assert re.search(r"\| Nguồn chỉ đổi qua các bản cập nhật[^|]*\| 1 \|", dau)


def test_hub_lech_that_giua_hai_lat_cat_hien_hanh_co_so_do_khong_ve_ban_cu(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_ban_noi_tiep({
        "WebDashboard_EBM_B.html": dash("Câu hỏi B", [muc(pmid="333", title="Sẽ đổi", grade="low", dec="notyet")])}))
    p = vault / X.THU_MUC_BANG_CHUNG / "PMID 333.md"
    f, t = doc_fm(p), p.read_text(encoding="utf-8")
    assert f["lech_decision"] is True and f["lech_hang"] is True and "ebm/lech" in f["tags"] and f["doi_qua_cac_ban"] is False
    assert f["so_chu_de"] == 2 and f["so_chu_de_hien_hanh"] == 2 and f["so_ban"] == 3
    kh = khoi_mm(t)
    assert len(kh) == 1
    kiem_khoi_mm(kh[0])
    assert len(re.findall(r'^  t\d+_\d+\["', kh[0], re.M)) == 2, "chỉ vẽ HAI chủ đề hiện hành, không vẽ bản cũ"
    assert "Câu hỏi A<br/>Cao" in kh[0] and "Câu hỏi B<br/>Thấp" in kh[0], "nút ghi TÊN vấn đề và mức chứng cứ, không ghi mã tệp (22/12/2026)"
    assert "A_20260901" not in kh[0]
    assert "giữa các chủ đề" in t
    lech = (vault / X.THU_MUC_CHI_MUC / "Lệch giữa các chủ đề.md").read_text(encoding="utf-8")
    assert "[[PMID 333]]" in lech and "[[PMID 111]]" not in lech


def test_chi_muc_cap_nhat_noi_tiep_va_do_tuoi_chi_lay_ban_hien_hanh(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_ban_noi_tiep({"WebDashboard_EBM_C.html": dash("Câu hỏi C", [muc(pmid="999", title="Riêng C")])}))
    t = _tran((vault / X.THU_MUC_CHI_MUC / "Cập nhật nối tiếp.md").read_text(encoding="utf-8"))
    assert "| [[A_20261120]] | 2 | 20/11/2026 | 1 | 1 | 1 | 1 |" in t
    assert "[[A_20260901]]" not in t and "[[C]]" not in t and "Chủ đề chỉ có **một** bản: 1." in t
    assert doc_fm(vault / X.THU_MUC_CHI_MUC / "Cập nhật nối tiếp.md")["loai"] == "chi-muc-cap-nhat-noi-tiep"
    tuoi = _tran((vault / X.THU_MUC_CHI_MUC / "Độ tươi.md").read_text(encoding="utf-8"))
    assert "[[A_20261120]]" in tuoi and "[[A_20260901]]" not in tuoi, "độ tươi của chủ đề = của bản HIỆN HÀNH"
    dau = (vault / "00 Bắt đầu.md").read_text(encoding="utf-8")
    assert re.search(r"\| Chủ đề \(mỗi chủ đề[^|]*\| 2 \|", dau) and re.search(r"\| Bản dashboard đã xuất[^|]*\| 3 \|", dau)
    # Từ 05/12/2026 trang đầu liệt kê HỒ SƠ VẤN ĐỀ (một trang mỗi chủ đề hiện hành) thay cho danh sách tên ghi chú: bản cũ không lên
    # danh sách, vẫn truy được từ hồ sơ («Các bản trước») và ghi chú chi tiết.
    # Từ vòng 3 (05/12/2026) liên kết của trang đầu + hồ sơ là liên kết Markdown chuẩn, đường dẫn tương đối mã hoá %20.
    phan = dau.split("## Vấn đề lâm sàng theo chuyên khoa")[1].split("## Phụ lục kỹ thuật")[0]
    assert "[Câu hỏi A](00%20Vấn%20đề%20lâm%20sàng/Câu%20hỏi%20A.md)" in phan and "A_20260901" not in phan, \
        "trang đầu chỉ liệt kê bản HIỆN HÀNH"
    hs = (vault / X.VD.THU_MUC / "Câu hỏi A.md").read_text(encoding="utf-8")
    assert "\n- **Hồ sơ chứng cứ đầy đủ:** [Mở hồ sơ chứng cứ đầy đủ của dashboard](../03%20Chủ%20đề/A_20261120.md)\n" in hs
    assert "Các bản trước (1): [bản 01/09/2026](../03%20Chủ%20đề/A_20260901.md)" in hs
    assert len(list((vault / X.VD.THU_MUC).glob("*.md"))) == 2, "một hồ sơ cho MỖI chủ đề hiện hành (A, C) — không cho bản cũ"


def test_chi_muc_cap_nhat_noi_tiep_trong_khi_chua_co(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_dash_chung_pmid())
    t = (vault / X.THU_MUC_CHI_MUC / "Cập nhật nối tiếp.md").read_text(encoding="utf-8")
    assert "Chưa có chủ đề nào có từ 2 bản nối tiếp." in t and "Chủ đề chỉ có **một** bản: 2." in t


def test_trang_dau_huong_dan_cach_dung_tot_nhat(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_ban_noi_tiep())
    t = (vault / "00 Bắt đầu.md").read_text(encoding="utf-8")
    assert "## Cách dùng tốt nhất" in t and "[Cập nhật nối tiếp](01%20Chỉ%20mục/Cập%20nhật%20nối%20tiếp.md)" in t and "-tag:#ebm/ban-cu" in t
    assert "Bản đồ của tôi.canvas" in t and "Ghi chú của tôi" in t and "Obsidian Sync" in t


def test_canvas_khoi_dau_hop_le_va_khong_bi_ghi_de(tmp_path):
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    cv = vault / X.THU_MUC_CUA_TOI / "Bản đồ của tôi.canvas"
    d = json.loads(cv.read_text(encoding="utf-8"))
    ids = [n["id"] for n in d["nodes"]]
    assert len(ids) == len(set(ids)) and all(n["type"] in ("text", "file") for n in d["nodes"])
    for e in d["edges"]:
        assert e["fromNode"] in ids and e["toNode"] in ids
    dich = {n["file"] for n in d["nodes"] if n["type"] == "file"}
    goc = tao_goc(tmp_path, hai_ban_noi_tiep())
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    for f in dich:
        assert (vault / f).exists(), "canvas khởi đầu trỏ tới tệp KHÔNG tồn tại sau khi sinh: %s" % f
    cv.write_text('{"nodes": [], "edges": [], "cua": "bac si"}', encoding="utf-8")
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert json.loads(cv.read_text(encoding="utf-8"))["cua"] == "bac si", "canvas của bác sĩ không bao giờ bị ghi đè"
    assert not any(k.startswith(X.THU_MUC_CUA_TOI) for k in X.doc_manifest(vault)["tep"]), "`Ghi chú của tôi/` không vào manifest"


def test_chuoi_ban_chay_lai_khong_ghi_gi_va_tat_dinh(tmp_path):
    rc, goc, vault = chay_dung(tmp_path, hai_ban_noi_tiep({"WebDashboard_EBM_B.html": dash("Câu hỏi B", [muc(pmid="333", grade="low", dec="notyet")])}))
    truoc = chup_cay(vault)
    X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    assert chup_cay(vault) == truoc
    v2 = tmp_path / "vault2"
    X.khoi_tao(v2)
    X.chay(args(v2, goc, ap_dung=True, im=True), BAY_GIO, cong_ok)
    dung = {k: h for k, (_, h) in chup_cay(vault).items() if not k.startswith((".obsidian", X.THU_MUC_CUA_TOI, ".ebm-manifest"))}
    khac = {k: h for k, (_, h) in chup_cay(v2).items() if not k.startswith((".obsidian", X.THU_MUC_CUA_TOI, ".ebm-manifest"))}
    assert dung == khac, "cùng dữ liệu ⇒ cùng nội dung ở hai vault (không dấu thời gian/thứ tự ngẫu nhiên)"


def test_ba_ban_noi_tiep_so_sanh_tung_cap_lien_ke():
    t0, t1, t2 = ("WebDashboard_EBM_A_20260901.html", "WebDashboard_EBM_A_20261001.html", "WebDashboard_EBM_A_20261120.html")
    cac = [cd_gia(t2, [muc(pmid="111"), muc(pmid="222"), muc(pmid="333", title="Ba")]),
           cd_gia(t0, [muc(pmid="111")]),
           cd_gia(t1, [muc(pmid="111"), muc(pmid="222", title="Hai")])]
    pb = X.chuoi_phien_ban(cac)
    s0, s1, s2 = (X.slug_chu_de(t) for t in (t0, t1, t2))
    assert [pb[s].thu_tu for s in (s0, s1, s2)] == [1, 2, 3] and [pb[s].hien_hanh for s in (s0, s1, s2)] == [False, False, True]
    assert (pb[s1].ban_truoc, pb[s2].ban_truoc) == (s0, s1), "bản trước = bản LIỀN KỀ, không phải bản đầu"
    assert [r["title"] for r in pb[s1].so_sanh["them"]] == ["Hai"] and [r["title"] for r in pb[s2].so_sanh["them"]] == ["Ba"]
    assert pb[s2].so_sanh["ngay_cu"] == "2026-10-01" and pb[s2].so_sanh["so_cu"] == 2


# ───────────────────────────── đồng bộ ba nơi: lượt GHI thật (02/12/2026) ─────────────────────────────
def test_dong_bo_ba_noi_luot_ghi_mang_van_tay_va_phong_nguoc_chi_khi_ap_dung(tmp_path, monkeypatch):
    """Lượt `--ap-dung` thật: trang «Đồng bộ ba nơi» vào vault + manifest mang vân tay ảnh chụp; ảnh chụp đổi ⇒ `--kiem` báo cũ;
    ghi lại ⇒ hồ sơ nguồn mang trạng thái. Phóng ngược (đo lại ảnh chụp cũ) CHỈ sau lượt GHI, không sau chạy thử."""
    if X.DBN is None or X.DC is None:
        pytest.skip("lớp đồng bộ ba nơi không nạp được")
    goi = []
    monkeypatch.setattr(X, "phong_doi_chieu_neu_cu", lambda goc: goi.append(Path(goc)) or False)
    rc, goc, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("Câu hỏi A", [muc(pmid="111", dec="apply")])})
    assert rc == 0 and goi == [goc]
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    assert mf["doi_chieu"] == {"van_tay": None} and X.DUONG_DONG_BO in mf["tep"]
    assert "⚪ Chưa đo được" in (vault / X.DUONG_DONG_BO).read_text(encoding="utf-8")
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    bang = {"hang": [{"id": "PMID 111", "khoa": "pmid:111", "chu_de": ["WebDashboard_EBM_A.html"], "tieu_de": "T", "dat_sao": True,
                      "endnote": "thieu", "so_ban_ghi": 0, "toan_van": None, "sao": "chua_xet", "rut_bai": False, "obsidian": "co",
                      "trang_thai": "thieu_endnote"}], "de_tai": []}
    anh = {"phien_ban": X.DC.PHIEN_BAN, "do_luc": "2026-12-01T11:00:00+07:00", "dau_van": "dv", "he_chung_cu": {"do_duoc": True, "ly_do": ""},
           "endnote": {"bat": True, "do_duoc": True, "ly_do": "", "so_ban_ghi": 10}, "obsidian": {"bat": True, "do_duoc": True, "ly_do": ""},
           "bang": bang, "vet": X.DC.sha16(bang)}
    (goc / "state").mkdir()
    (goc / "state" / X.DC.TEP_ANH_CHUP.name).write_text(json.dumps(anh), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu is True and "đối chiếu" in vi_sao
    assert X.chay(args(vault, goc, im=True), BAY_GIO, cong_ok) == 0 and goi == [goc], "chạy thử: không phóng gì"
    assert X.chay(args(vault, goc, ap_dung=True, im=True), BAY_GIO, cong_ok) == 0 and goi == [goc, goc]
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    assert mf["doi_chieu"] == {"van_tay": X.DC.van_tay_noi_dung(anh)} and X.da_cu(vault, goc, BAY_GIO) == (False, "")
    hub = (vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md").read_text(encoding="utf-8")
    assert doc_fm(vault / X.THU_MUC_BANG_CHUNG / "PMID 111.md")["dong_bo_endnote"] == "thieu_endnote" and "**EndNote:** chưa có" in hub
    trang = _tran((vault / X.DUONG_DONG_BO).read_text(encoding="utf-8"))
    assert "## Cần xử lý (1)" in trang and "| [[PMID 111]] |" in trang and "| [[%s]] |" % X.slug_chu_de("WebDashboard_EBM_A.html") in trang


def test_muc_khong_co_ma_goi_theo_so_va_bo_truong_chi_co_gach(tmp_path):
    a, b = muc(pmid="11001", title="Một"), muc(pmid="11002", title="Hai", monitoring="—", vn="Có ở tuyến huyện")
    a["id"], b["id"] = "", "ITEM-07"
    _, _, vault = chay_dung(tmp_path, {"WebDashboard_EBM_A.html": dash("Câu hỏi", [a, b])})
    t = (vault / X.THU_MUC_CHU_DE / "A.md").read_text(encoding="utf-8")
    assert "\n### Mục 1 — Một" in t and "\n### ITEM-07 — Hai" in t
    assert "Có ở tuyến huyện" in t and not re.search(r"(?m)^- \*\*[^*]+\*\* —\s*$", t), "trường chỉ có «—» không in"
