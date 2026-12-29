"""Tác vụ tuần bảo trì, vá lỗi hệ nghiên cứu (28/12/2026, BH217).

Bác sĩ duyệt 28/12/2026: «thêm tác vụ tuần». Bốn điều phải đúng thì tác vụ mới đáng tin: phép đo không báo sạch khi không đo được; lịch GitHub bị tắt
hay lỡ kỳ phải lộ ra ở cả tác vụ lẫn hòm việc; tác vụ không tự gộp PR chạm cách chấm của cổng; lời dặn trong SKILL khớp công cụ. Mọi phép thử ở đây
chạy ngoại tuyến, không đụng GitHub, không đụng hồ sơ thật. Hàm không tham số được chốt BH217 gọi lại.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import shlex
import sys
import tempfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import bao_tri_he_nghien_cuu as B  # noqa: E402
import quyen_lich_nen as Q  # noqa: E402
import tu_de_xuat_viec as T  # noqa: E402

TAC_VU = "bao-tri-va-loi-he-nghien-cuu-tuan"
SKILL = REPO / "sync" / "scheduled-tasks" / TAC_VU / "SKILL.md"
BAY_GIO = dt.datetime(2026, 12, 29, 11, 30)          # thứ Ba, giờ UTC
SHA = "a" * 40


def _loi(ham, *a, **k) -> str:
    """Lời của KhongDo mà `ham` ném; không ném thì phép thử đỏ."""
    try:
        kq = ham(*a, **k)
    except B.KhongDo as e:
        return str(e)
    raise AssertionError(f"đáng lẽ «không đo được» mà trả {kq!r}")


# ── Lịch chạy ở GitHub ────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _cay(d: str, cron: str = "0 20 * * 0") -> Path:
    wf = Path(d) / ".github" / "workflows"
    wf.mkdir(parents=True)
    (wf / "tuan.yml").write_text(f"on:\n  schedule:\n    # - cron: \"1 1 1 1 1\"\n    - cron: \"{cron}\"   # ghi chú\njobs: {{}}\n", encoding="utf-8")
    (wf / "khac.yml").write_text("on: push\njobs: {}\n", encoding="utf-8")
    return Path(d)


def _gh(state="active", luot=("2026-12-27T23:24:29Z",), tao="2026-10-01T00:00:00Z", day="2026-12-29T01:00:00Z", ten="tuan.yml"):
    """`gh` giả cho một kho: ba địa chỉ mà phép đo lịch hỏi."""
    def chay(lenh, *_a):
        d = lenh[2]
        if "/workflows" in d:
            tra = {"workflows": [{"path": f".github/workflows/{ten}", "state": state, "created_at": tao}]}
        elif "/actions/runs" in d:
            tra = {"workflow_runs": [{"path": f".github/workflows/{ten}@refs/heads/x", "created_at": x} for x in luot]}
        else:
            tra = {"pushed_at": day}
        return 0, json.dumps(tra), ""
    return chay


def _lich(chay, bay_gio=BAY_GIO, cron="0 20 * * 0"):
    with tempfile.TemporaryDirectory() as d:
        return B.do_lich_github(B.Kho("yk", "y khoa", _cay(d, cron), "chu/kho", "n"), bay_gio, chay)


def test_lich_con_bat_va_dung_ky_thi_khong_co_viec():
    assert _lich(_gh()) == []


def test_github_tat_lich_vi_kho_im_thi_tu_bat_lai_du_luot_cuoi_van_xanh():
    v = _lich(_gh(state="disabled_inactivity"))
    assert [(x["nhom"], x["uu"], x["lenh"]) for x in v] == [("loi", 0, "gh workflow enable tuan.yml --repo chu/kho")]


def test_nguoi_tat_lich_bang_tay_thi_hoi_bac_si():
    assert [x["nhom"] for x in _lich(_gh(state="disabled_manually"))] == ["bac_si"]


def test_lo_ky_thi_neu_nhung_cho_github_tre_36_gio():
    cu = _gh(luot=("2026-12-20T22:59:02Z",))
    assert [x["ma"] for x in _lich(cu)] == ["LICH-LO-yk-tuan.yml"]                      # kỳ 27/12 20:00 UTC đã qua 39,5 giờ
    assert _lich(cu, dt.datetime(2026, 12, 29, 7, 59)) == []                            # mới qua 35 giờ 59 phút: GitHub có thể còn chạy trễ
    assert [x["ma"] for x in _lich(_gh(luot=()))] == ["LICH-LO-yk-tuan.yml"]            # chưa thấy lượt nào
    assert _lich(_gh(luot=(), tao="2026-12-28T00:00:00Z")) == []                        # lịch vừa thêm, chưa tới kỳ phải có
    assert _lich(_gh(luot=("2026-12-27T23:24:29Z", "2026-12-20T22:59:02Z"))) == []      # xét lượt mới nhất, không xét lượt cũ còn trong danh sách


def test_kho_im_gan_60_ngay_thi_canh_som():
    assert _lich(_gh(day="2026-11-15T12:00:00Z")) == []                                 # 43 ngày
    v = _lich(_gh(day="2026-11-14T11:00:00Z"))                                          # 45 ngày
    assert [x["ma"] for x in v] == ["KHO-IM-yk"] and "60 ngày" in v[0]["mo_ta"]


def test_khong_hoi_duoc_github_thi_khong_do_duoc():
    assert "error connecting" in _loi(_lich, lambda *_a: (1, "", "error connecting to api.github.com"))
    assert "JSON" in _loi(_lich, lambda *_a: (0, "<html>", ""))
    assert "không liệt kê tuan.yml" in _loi(_lich, _gh(ten="ten-khac.yml"))
    assert "không đọc được lịch" in _loi(_lich, _gh(), cron="@daily x x x x")


def _giac_quan(do):
    chet = len(T._GIAC_QUAN_CHET)
    ra = T.giac_quan_lich_github((("goc", "gốc", REPO),), do=do)
    moi = T._GIAC_QUAN_CHET[chet:]
    del T._GIAC_QUAN_CHET[chet:]
    return ra, moi


def test_hom_viec_noi_ra_khi_lich_tat_va_khong_im_khi_khong_do_duoc():
    def tat(k, _luc):
        return [B._viec("LICH-TAT", "loi", 0, f"GitHub đã tắt lịch ở kho {k.ten}", "gh workflow enable x"), B._viec("T", "bac_si", 0, "lịch tắt tay", "gh workflow enable y")]

    def hong(_k, _luc):
        raise B.KhongDo("mạng hỏng")
    may, that = T.la_phien_cloud, T.la_phien_cloud
    try:
        T.la_phien_cloud = lambda: False
        ra, chet = _giac_quan(tat)
        assert [(x[0], x[1]) for x in ra] == [(0, "🤖"), (0, "👤")] and not chet
        assert ra[1][4]["tham_quyen"] == ["TQ-09"] and ra[1][4]["goi"]["cau_hoi"].endswith("?")
        assert _giac_quan(lambda _k, _l: []) == ([], [])
        ra, chet = _giac_quan(hong)
        assert ra == [] and len(chet) == 1 and "mạng hỏng" in chet[0]
        T.la_phien_cloud = may = lambda: True
        ra, chet = _giac_quan(tat)
        assert ra == [] and len(chet) == 1
    finally:
        T.la_phien_cloud = that
    assert may()
    dong = [d for d in (REPO / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines() if d.strip().startswith("de_xuat += giac_quan_lich_github(")]
    assert len(dong) == 1, "bảng việc không gọi cảm biến lịch GitHub"


# ── Thư viện, PR ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────

YK = B.Kho("yk", "y khoa", Path("."), "chu/kho", "chinh")


def test_canh_bao_thu_vien_co_ban_va_thi_nang_chua_co_thi_chi_bao():
    def cb(so, muc, va):
        return {"number": so, "security_advisory": {"severity": muc}, "dependency": {"package": {"name": "goi"}, "manifest_path": "r.txt"},
                "security_vulnerability": {"first_patched_version": va and {"identifier": va}}}
    v = B.do_thu_vien(YK, lambda *_a: (0, json.dumps([cb(1, "high", "2.0"), cb(2, "medium", "3.1"), cb(3, "critical", None)]), ""))
    assert [(x["nhom"], x["uu"]) for x in v] == [("loi", 0), ("loi", 1), ("tin", 3)] and "nâng lên 2.0" in v[0]["mo_ta"]
    assert _loi(B.do_thu_vien, YK, lambda *_a: (1, "", "HTTP 403: Dependabot alerts are disabled"))


def test_chi_dung_toi_pr_cua_tac_vu_va_cua_dependabot():
    def pr(so, nhanh, ci="SUCCESS", nhap=False):
        return {"number": so, "title": "t", "headRefName": nhanh, "isDraft": nhap, "statusCheckRollup": [{"name": "ci-ok", "conclusion": ci}]}
    ds = [pr(1, "bao-tri/20270105-a"), pr(2, "bao-tri/20270105-b", "FAILURE"), pr(3, "dependabot/pip/x"), pr(4, "fix/phien-khac", "FAILURE"),
          pr(5, "bao-tri/20270105-c", nhap=True), pr(6, "bao-tri/20270105-d", "")]
    v = {x["ma"]: x["nhom"] for x in B.do_pr(YK, T._trang_thai_ci_pr, lambda *_a: (0, json.dumps(ds), ""))}
    assert v == {"PR-yk-1": "thuong_le", "PR-yk-2": "loi", "PR-yk-3": "thuong_le", "PR-yk-5": "tin", "PR-yk-6": "tin"}
    assert _loi(B.do_pr, YK, T._trang_thai_ci_pr, lambda *_a: (1, "", "gh: not logged in"))


# ── Bản khoá ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _khoa(**doi) -> dict:
    ten = ("lop_he", "tieu_chuan", "nguyen_tac", "capa_he", "dot_bien", "agent", "git", "ci", "nam_truc")
    return {"dieu_kien": {t: {"tt": doi.get(t, "xanh"), "chi_tiet": [f"lời của {t}"]} for t in ten},
            "thay_doi": {"tt": doi.get("thay_doi", "xanh"), "chi_tiet": ["tệp a.py đổi"]}}


def test_ban_khoa_neu_dung_dieu_kien_hong():
    def ma(**doi):
        return [(x["ma"], x["nhom"], x["uu"]) for x in B.viec_khoa(_khoa(**doi))]
    assert ma() == []
    assert ma(lop_he="do", nam_truc="do") == [("KHOA-lop_he", "loi", 0)]                # trục chỉ phản chiếu thì không nêu hai lần
    assert ma(nam_truc="do") == [("KHOA-nam_truc", "loi", 0)]
    assert ma(lop_he="chua_do") == [("KHOA-lop_he", "loi", 1)]
    assert ma(ci="chua_do") == [("KHOA-ci", "tin", 3)] and ma(ci="do") == [("KHOA-ci", "loi", 0)]
    assert ma(thay_doi="do") == [("KHOA-thay_doi", "loi", 0)] and ma(thay_doi="chua_do")
    assert "chưa khớp GitHub" in _loi(B.viec_khoa, _khoa(git="do"))
    d = _khoa()
    d["dieu_kien"].pop("ci")
    assert "8 điều kiện" in _loi(B.viec_khoa, d)
    assert "không đọc được kết quả" in _loi(B.do_khoa, YK, lambda *_a: (3, "", "Traceback\nValueError: x"))


# ── Rà chuẩn ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

NGAY = dt.date(2027, 1, 5)


def _so(*ngay: str) -> dict:
    return {"cap_nhat": "2026-12-22", "han_ra_soat_ngay": 365, "chuan": [
        {"ma": f"C{i}", "ten": f"Chuẩn {i}", "phien_ban": "bản 1", "nguon": "https://vi-du.invalid/x", "ngay_ra_soat": n, "can_cu_ra_soat": "cũ"} for i, n in enumerate(ngay, 1)]}


def _ra(ket="con-hieu-luc", ngay="2027-01-05") -> dict:
    return {"ngay": ngay, "ket": ket, "can_cu": "trang A ghi bản 1, sửa lần cuối 2026", "nguon": "https://vi-du.invalid/a"}


def test_ba_chuan_ra_lau_nhat_khong_lap_lai_chuan_vua_ra():
    so = _so("2026-12-10", "2026-12-03", "2026-12-06", "2026-12-04", "2026-12-23")
    assert [c["ma"] for c in B.chuan_ke(so, {}, NGAY)] == ["C2", "C4", "C3"]
    assert [c["ma"] for c in B.chuan_ke(so, {"C2": _ra(), "C4": _ra("co-ban-moi")}, NGAY)] == ["C3", "C1", "C5"]
    moi, cu = _ra("khong-doc-duoc", "2026-12-20"), _ra("khong-doc-duoc", "2026-12-08")
    assert "C2" not in [c["ma"] for c in B.chuan_ke(so, {"C2": moi}, NGAY)] and "C2" in [c["ma"] for c in B.chuan_ke(so, {"C2": cu}, NGAY)]
    assert "C2" not in [c["ma"] for c in B.chuan_ke(so, {"C2": _ra(ngay="2026-12-04")}, NGAY)]  # đã rà, chờ gộp lâu mấy cũng không rà lại
    so["chuan"][1]["ngay_ra_soat"] = "2027-01-05"                                       # PR đã gộp: sổ có ngày mới ⇒ mục trong lô hết chờ
    assert B.lo_chuan(so, {"C2": _ra()}) == {}


def _do_chuan(so: dict, lo: dict) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as d:
        yk, goc = Path(d) / "yk", Path(d) / "goc"
        B._ghi_json(yk / B.SO_CHUAN, so)
        B._ghi_json(goc / B.TEP_LO_CHUAN, lo)
        return {x["ma"]: x["nhom"] for x in B.do_chuan(yk._replace(cay=yk) if hasattr(yk, "_replace") else YK._replace(cay=yk), goc, NGAY)}


def test_lo_du_muoi_hai_thi_mo_pr_ban_moi_va_qua_han_thi_neu():
    so = _so(*["2026-12-10"] * 14)
    v = _do_chuan(so, {f"C{i}": _ra() for i in range(1, 12)})
    assert "CHUAN-DU-LO" not in v and [m for m in v if v[m] == "thuong_le"] == ["CHUAN-C12", "CHUAN-C13", "CHUAN-C14"]
    v = _do_chuan(so, {f"C{i}": _ra() for i in range(1, 13)})
    assert v["CHUAN-DU-LO"] == "thuong_le"
    assert _do_chuan(so, {"C1": _ra("co-ban-moi")})["CHUAN-MOI-C1"] == "bac_si"
    assert _do_chuan(_so("2026-01-05", "2026-12-10"), {}).get("CHUAN-QUA-HAN") is None  # đúng 365 ngày: còn hạn
    assert _do_chuan(_so("2026-01-04", "2026-12-10"), {})["CHUAN-QUA-HAN"] == "loi"
    with tempfile.TemporaryDirectory() as d:
        assert _loi(B.do_chuan, YK._replace(cay=Path(d)), Path(d), NGAY)


def test_ghi_ket_qua_ra_phai_co_bang_chung_da_doc():
    with tempfile.TemporaryDirectory() as d:
        so = _so("2026-12-10")
        for ma, can_cu, nguon in (("KHONG-CO", "trang A ghi bản 1 năm 2026", "https://vi-du.invalid/a"), ("C1", "vẫn đúng", "https://vi-du.invalid/a"),
                                  ("C1", "trang A ghi bản 1 năm 2026", "vi-du.invalid"), ("C1", "trang A ghi bản 1 năm 2026", "http://vi-du.invalid/a")):
            try:
                B.ghi_chuan(Path(d), so, ma, "con-hieu-luc", can_cu, nguon, NGAY)
            except ValueError:
                continue
            raise AssertionError(f"nhận kết quả rà không có bằng chứng: {ma} · {can_cu} · {nguon}")
        assert "1 mục" in B.ghi_chuan(Path(d), so, "C1", "con-hieu-luc", "trang A ghi bản 1 năm 2026", "https://vi-du.invalid/a", NGAY)
        assert json.loads((Path(d) / B.TEP_LO_CHUAN).read_text(encoding="utf-8"))["C1"]["ngay"] == "2027-01-05"


DAI = "<p>" + "Đoạn văn của trang, đủ dài để không bị coi là trang rỗng. " * 8 + "</p>"
C_ICH = {"ma": "ICH-X", "ten": "ICH X", "phien_ban": "Bản 2025", "nguon": "https://ich.org/x.pdf"}


def test_doc_chuan_in_dung_dong_phien_ban_cua_trang_web():
    trang = f"<title>E6 GCP</title><script>var y='2099'</script><h1>E6</h1>{'<li>mục</li>' * 3}" + "".join(f"<li>Mục {i}</li>" for i in range(12)) + \
        f"{DAI}<p>Adopted on <b>16 June 2026</b></p><p>Điều này không nói gì</p><p>{'Câu dẫn rất dài. ' * 20}Bản rời chỉ để tới hết 2026.</p>"
    goi = []

    def tai_gia(u):
        goi.append(u)
        return trang.encode(), "text/html", "Mon, 28 Dec 2026"

    ra = B.doc_chuan({**C_ICH, "trang_theo_doi": "https://ich.org/e6/"}, None, tai_gia)
    assert goi == ["https://ich.org/e6/"], "có trang theo dõi thì không đọc tệp cố định"
    assert "Bản rời chỉ để tới hết 2026." in ra, "đoạn dài phải lấy đúng câu, không cắt cụt trước câu cần đọc"
    assert "Adopted on 16 June 2026" in ra and "máy chủ khai sửa lần cuối: Mon, 28 Dec 2026" in ra
    assert not [d for d in ra if "2099" in d or "không nói gì" in d], ra
    B.doc_chuan(C_ICH, "https://khac.org/", tai_gia)
    assert goi[-1] == "https://khac.org/"


def test_doc_chuan_trang_rong_hay_chan_may_la_khong_doc_duoc():
    assert "trình duyệt" in _loi(B.chu_cua_trang, b"<html><div id=app></div></html>", "text/html")
    chan = f"<p>Just a moment...</p>{DAI}".encode()
    assert "trình duyệt" in _loi(B.chu_cua_trang, chan, "text/html")
    assert "trình duyệt" in _loi(B.chu_cua_trang, f"<p>Đang tải dữ liệu...</p>{DAI}".encode(), "text/html")
    assert B.chu_cua_trang(DAI.encode(), "text/html")


def test_doc_chuan_trang_tra_loi_hay_mat_mang_khong_thanh_da_doc():
    that = B.urllib.request.urlopen
    try:
        for loi, chu in ((B.urllib.error.HTTPError("https://x.org/", 403, "Forbidden", None, None), "403"), (B.urllib.error.URLError("hết giờ"), "hết giờ")):
            def hong(yc, timeout, loi=loi):
                assert "ebm-standards-check" in yc.get_header("User-agent") and "Mozilla" not in yc.get_header("User-agent")
                raise loi
            B.urllib.request.urlopen = hong
            assert chu in _loi(B.tai, "https://x.org/")
    finally:
        B.urllib.request.urlopen = that


def _pdf(*dong: str) -> bytes:
    """PDF thật một trang, phông Helvetica; `^{…}` là chữ in nhỏ nhô lên, đúng cách nhà xuất bản in số mũ và số chú thích."""
    lenh = "BT 72 760 Td 14 TL"
    for d in dong:
        for i, x in enumerate(re.split(r"\^\{(.*?)\}", d)):
            lenh += f" /F1 {6.5 if i % 2 else 10} Tf {4 if i % 2 else 0} Ts ({x}) Tj" if x else ""
        lenh += " 0 Ts T*"
    vat = ["<</Type/Catalog/Pages 2 0 R>>", "<</Type/Pages/Kids[3 0 R]/Count 1>>",
           "<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Resources<</Font<</F1 4 0 R>>>>/Contents 5 0 R>>",
           "<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>", f"<</Length {len(lenh) + 3}>>stream\n{lenh} ET\nendstream"]
    ra, vi_tri = "%PDF-1.4\n", []
    for i, v in enumerate(vat, 1):
        vi_tri.append(len(ra))
        ra += f"{i} 0 obj\n{v}\nendobj\n"
    bang = "".join(f"{v:010d} 00000 n \n" for v in vi_tri)
    return f"{ra}xref\n0 6\n0000000000 65535 f \n{bang}trailer<</Size 6/Root 1 0 R>>\nstartxref\n{len(ra)}\n%%EOF".encode("latin-1")


@pytest.mark.skipif(B.subprocess.run([B._venv(), "-c", "import pypdf"], capture_output=True).returncode != 0, reason="máy/lane này không có pypdf")
def test_doc_chuan_tu_pdf_giu_so_mu_va_nam_co_so_chu_thich():
    """Đi trọn đường thật: tiến trình con mở PDF bằng `so_mu`. Rút chữ thường ra «109/L», «20193» — năm dính số chú thích thì mẫu năm bỏ sót."""
    than = _pdf(*[f"Line {i} of the front matter of the guideline" for i in range(12)],
                "Platelets below 50 x 10^{9}/L in the trial", "ICH E9 2019^{3} the statistical principles")
    ra = B.doc_chuan(C_ICH, None, lambda _u: (than, "application/pdf", ""))
    assert "ICH E9 2019³ the statistical principles" in ra, ra
    assert "Platelets below 50 x 10⁹/L in the trial" in B.chu_cua_trang(than, "application/pdf")


def test_doc_chuan_tu_trang_web_giu_so_mu_va_nam_co_so_chu_thich():
    trang = DAI + "".join(f"<li>Mục {i}</li>" for i in range(12)) + "<p>ICH E9 2019<sup>3</sup> principles</p><p>50 × 10<sup>9</sup>/L</p>"
    ra = B.doc_chuan(C_ICH, None, lambda _u: (trang.encode(), "text/html", ""))
    assert "ICH E9 2019³ principles" in ra and "50 × 10⁹/L" in B.chu_cua_trang(trang.encode(), "text/html"), ra


def test_doc_chuan_noi_ro_pdf_chi_la_mot_phien_ban():
    that = B.chu_cua_trang
    try:
        B.chu_cua_trang = lambda *_a: ["PDF 3 trang", "Step 4"]
        ra = B.doc_chuan(C_ICH, None, lambda _u: (b"%PDF-1.7", "application/pdf", ""))
    finally:
        B.chu_cua_trang = that
    assert "không cho biết đã có bản mới" in ra[0] and "Step 4" in ra


def test_doc_chuan_theo_doi_lay_ban_sua_tu_crossref_va_pubmed():
    cr = {"message": {"title": ["<i>CONSORT</i>\n 2025"], "container-title": ["BMJ &amp; Co"], "published": {"date-parts": [[2025, 4, 14]]},
                      "updated-by": [{"type": "correction", "DOI": "10.1/x"}]}}
    xml = ('<PubmedArticleSet><PubmedArticle><CommentsCorrectionsList><CommentsCorrections RefType="ErratumIn"><RefSource>BMJ. 2025</RefSource>'
           '<PMID>7</PMID></CommentsCorrections><CommentsCorrections RefType="CommentIn"><RefSource>thư</RefSource></CommentsCorrections>'
           "</CommentsCorrectionsList></PubmedArticle></PubmedArticleSet>")

    def tai_gia(ids):
        def f(u):
            return (json.dumps(cr) if "crossref" in u else json.dumps({"esearchresult": {"idlist": ids}}) if "esearch" in u else xml).encode(), "", ""
        return f

    ra = " | ".join(B.doc_doi("10.1136/bmj-2024-081123", tai_gia(["40228833"])))
    assert "CONSORT 2025 · BMJ & Co · 2025-4-14" in ra and "correction → 10.1/x" in ra and "ErratumIn: BMJ. 2025 (PMID 7)" in ra and "thư" not in ra
    assert "không kết luận được từ PubMed" in B.doc_doi("10.1/y", tai_gia([]))[-1], "không thấy bản ghi không phải là «không có bản sửa»"


def test_tim_ban_moi_chi_neu_bai_tu_nhan_la_ban_moi():
    dcm = B._nap("do_chuan_moi")
    c = {"ma": "ROBINS-I-2016", "ten": "ROBINS-I — công cụ nguy cơ sai lệch", "phien_ban": "ROBINS-I (2016)"}
    cau = []

    def goi(duong, ts):
        cau.append(ts.get("term"))
        tua = {"1": "ROBINS-I V2: a tool for risk of bias", "2": "Use of ROBINS-I in a review of statins", "3": "Quality appraised with PRISMA 2020 and ROBINS-I",
               "4": "Applying the ROBINS-I 2016 tool", "5": "ROBINS-I 2027 tool", "6": "Revised guidance for ROBINS-I: a new tool"}
        return {"esearchresult": {"idlist": list(tua)}} if "esearch" in duong else {"result": {i: {"title": x} for i, x in tua.items()}}

    ra = B.ban_moi_tren_pubmed(c, dcm, goi)
    assert cau[0] == '"ROBINS-I"[ti] AND 2017:3000[dp]' and re.findall(r"PMID (\d)", ra) == ["1", "5", "6"], ra
    assert "--url" in B.ban_moi_tren_pubmed({**c, "phien_ban": "(2030)"}, dcm, lambda d, ts: {"esearchresult": {"idlist": []}})
    assert "trang của nhóm soạn" in B.ban_moi_tren_pubmed({**c, "ten": "Nguyên tắc chung"}, dcm, goi)

    def hong(*_a):
        raise OSError("mất mạng")
    assert "PubMed" in _loi(B.ban_moi_tren_pubmed, c, dcm, hong)


def test_chep_lo_vao_so_chi_doi_ngay_va_can_cu_trong_cay_rieng():
    with tempfile.TemporaryDirectory() as d:
        cay, so = Path(d), _so("2026-12-10", "2026-12-10", "2026-12-10")
        B._ghi_json(cay / B.SO_CHUAN, so)
        lo = {"C1": _ra(), "C2": _ra("co-ban-moi"), "C3": _ra("khong-doc-duoc")}
        (cay / ".git").mkdir()
        try:
            B.ap_chuan(cay, lo)
        except ValueError as e:
            assert "cây chính" in str(e)
        else:
            raise AssertionError("sửa thẳng sổ ở cây chính")
        (cay / ".git").rmdir()
        (cay / ".git").write_text("gitdir: x\n", encoding="utf-8")
        assert B.ap_chuan(cay, lo) == ["C1"]
        sau = json.loads((cay / B.SO_CHUAN).read_text(encoding="utf-8"))
        assert sau["chuan"][0]["ngay_ra_soat"] == "2027-01-05" and sau["chuan"][1:] == so["chuan"][1:] and B.chi_doi_ngay_ra(so, sau)
        assert B.ap_chuan(cay, lo) == []
        (cay / B.SO_CHUAN).write_text(json.dumps(so, ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            B.ap_chuan(cay, lo)
        except ValueError:
            return
        raise AssertionError("khuôn lưu đã đổi mà vẫn chép, làm đổi cả tệp")


# ── Hồ sơ kho riêng ───────────────────────────────────────────────────────────────────────────────────────────────────────────────

DOI = "🟡 52/283 tệp trên đĩa đã đổi, chưa chụp vào kho riêng:\n      exports/x\n"


def test_ho_so_doi_sau_ban_nhap_thi_luu_mat_thi_hoi_bac_si():
    def ma(m, van):
        return {x["ma"]: (x["nhom"], x["mo_ta"].split()[0]) for x in B.viec_ho_so(m, van)}
    assert ma(0, "🟢") == {}
    assert ma(1, DOI) == {"HO-SO-CHUA-LUU": ("thuong_le", "52")}
    nhap = "      bản nháp gần nhất: 3ce719e9 lúc 26/12/2026 18:15, "
    assert ma(1, DOI + nhap + "đĩa đã đổi thêm 27 tệp") == {"HO-SO-CHUA-LUU": ("thuong_le", "27")}
    assert ma(1, DOI + nhap + "trùng đĩa") == {}                                        # đã lưu bản nháp, đang chờ duyệt: không phải việc
    assert ma(1, DOI + nhap + "trùng đĩa · CHƯA đẩy lên GitHub") == {"HO-SO-CHUA-DAY": ("thuong_le", "kho")}
    assert ma(1, "🔴 3/283 tệp có trong kho riêng mà MẤT trên đĩa:")["HO-SO-MAT"][0] == "bac_si"
    assert ma(1, "🔴 kho CÔNG KHAI đang theo dõi 2 tệp hồ sơ đề tài thật:")["HO-SO-LO"][0] == "bac_si"
    assert "không nhận ra" in _loi(B.viec_ho_so, 1, "lời mới chưa ai dạy")
    assert "không đo được kho riêng" in _loi(B.viec_ho_so, 2, "⚪ không đo được kho riêng: x")


def test_loi_in_cua_kho_rieng_con_dung_nhu_cong_cu_nay_doc():
    """Hai kho, một hợp đồng bằng lời: đổi câu in ở `ho_so_rieng.py` thì phép đo thành ⚪; ở máy có kho y khoa thì đỏ ngay tại đây."""
    p = REPO / "medical-ebm-automation" / "tools" / "ho_so_rieng.py"
    if not p.is_file():
        return
    van = p.read_text(encoding="utf-8")
    for cau in ("🔴 kho CÔNG KHAI đang theo dõi {", "tệp có trong kho riêng mà MẤT", "gói của kho gốc MẤT", "tệp trên đĩa đã đổi", "bản nháp gần nhất: {",
                "đĩa đã đổi thêm {", "trùng đĩa", "gói của kho gốc đã đổi", "chưa đẩy", "CHƯA đẩy"):
        assert cau in van, f"ho_so_rieng.py không còn in «{cau}»"


# ── Việc lượt trước để lại ────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_lay_viec_con_lai_cua_luot_truoc_va_bao_cao_thang_chua_ai_nhan():
    with tempfile.TemporaryDirectory() as d:
        goc = Path(d)
        assert B.do_ban_giao(goc) == []
        for p, van in ((B.THU_MUC_BAO_CAO / "2027-01-05.md", "- [ ] việc cũ đã xong ở tuần sau"), (B.THU_MUC_BAO_CAO / "2027-01-12.md", "| bảng |\n- [ ] lỗi A — dừng ở b\n- [x] xong\n"),
                       (B.THU_MUC_BAO_CAO / "goi-x-20270112.md", "- [ ] không phải báo cáo"), (B.THU_MUC_BAO_CAO_THANG / "2027-01.md", "## 🛎 Việc sửa")):
            (goc / p).parent.mkdir(parents=True, exist_ok=True)
            (goc / p).write_text(van, encoding="utf-8")
        assert [(x["ma"], x["mo_ta"][:5]) for x in B.do_ban_giao(goc)] == [("BAN-GIAO-1", "lỗi A"), ("KIEM-THANG", "báo c")]
        with (goc / B.THU_MUC_BAO_CAO / "2027-01-12.md").open("a", encoding="utf-8") as f:
            f.write("Đã nhận việc từ báo cáo kiểm tháng 2027-01.\n")
        assert [x["ma"] for x in B.do_ban_giao(goc)] == ["BAN-GIAO-1"]


# ── PR nào được tự gộp ────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _pr(tep=("tools/bieu_do_chung.py",), **doi) -> dict:
    return {"number": 9, "state": "OPEN", "isDraft": False, "baseRefName": "chinh", "headRefName": "bao-tri/20270105-a", "headRefOid": SHA, "mergeable": "MERGEABLE",
            "changedFiles": len(tep), "files": [{"path": t, "additions": 5, "deletions": 1} for t in tep], "statusCheckRollup": [{"name": "ci-ok", "conclusion": "SUCCESS"}], **doi}


def _xet(pr: dict, doc_so=None, k=YK, cham=("tools/g3_quality_gate.py", "config/nguyen_tac_cong.json")):
    return B.xet_gop(k, pr, T._trang_thai_ci_pr, T.pr_can_bac_si_duyet, set(cham), doc_so)


def test_pr_sach_cua_tac_vu_thi_duoc_gop():
    assert _xet(_pr()) == (0, [])
    assert _xet(_pr(headRefName="dependabot/pip/a")) == (0, [])


def test_pr_khong_du_dieu_kien_thi_khong_gop():
    for doi, y in ((dict(headRefName="fix/cua-phien-khac"), "không phải của tác vụ"), (dict(state="MERGED"), "đã đóng"), (dict(isDraft=True), "bản nháp"),
                   (dict(baseRefName="nhanh-khac"), "không phải nhánh chính"), (dict(mergeable="CONFLICTING"), "xung đột"),
                   (dict(statusCheckRollup=[{"name": "ci-ok", "conclusion": "SUCCESS"}, {"name": "x", "conclusion": "FAILURE"}]), "đỏ")):
        ma, ly_do = _xet(_pr(**doi))
        assert ma == 1 and y in "; ".join(ly_do), (doi, ly_do)
    for tep, y in (("tools/g3_quality_gate.py", "cách chấm"), ("config/nguyen_tac_cong.json", "cách chấm"), ("sync/nguyen-tac-duyet.json", "nguyên tắc đã duyệt"), ("exports/x/study_meta.json", "nguyên tắc đã duyệt"), ("exports/x/a.md", "ngoài phạm vi"),
                   (".github/workflows/a.yml", "ngoài phạm vi"), ("config/khoa_he_thong/v4.tsv", "ngoài phạm vi"), ("sync/quyen-lich-nen.json", "ngoài phạm vi"),
                   ("config/research_governor.json", "ngoài phạm vi"), (".claude/hooks/a.sh", "ngoài phạm vi"), (".githooks/pre-commit", "ngoài phạm vi"),
                   ("CLAUDE.md", "ngoài phạm vi"), ("chronic/AGENTS.md", "ngoài phạm vi"), (".claude/rules/a.md", "ngoài phạm vi"), ("tools/khoa_he_thong.py", "ngoài phạm vi"),
                   ("tools/kiem_chung_he_thong.py", "ngoài phạm vi"), ("sync/skills/a/tools/verify_dashboard.py", "ngoài phạm vi")):
        ma, ly_do = _xet(_pr(("tools/bieu_do_chung.py", tep)))
        assert ma == 1 and y in "; ".join(ly_do), (tep, ly_do)
    for tep in ("config/khoa_he_thong/thay_doi/20270105-a.json", ".claude/agents/thiet-ke-nghien-cuu.md", "tools/khoa_he_thong_phu.py"):
        assert _xet(_pr((tep,))) == (0, []), tep
    for tep in ("tests/test_a.py", "config/dot_bien/a.json", "tools/test_b.py", "tools/chot_hoi_quy_bai_hoc.py"):
        assert "bớt phép thử" in "; ".join(_xet({**_pr(), "files": [{"path": tep, "additions": 1, "deletions": 9}]})[1]), tep


def test_tac_vu_khong_tu_noi_quyen_va_rao_cua_chinh_no():
    """Tự sửa rào rồi tự gộp thì rào không còn nghĩa: lời dặn, quyền, công cụ xét gộp của tác vụ đều phải qua bác sĩ."""
    for tep in (f"sync/scheduled-tasks/{TAC_VU}/SKILL.md", "sync/quyen-lich-nen.json", "sync/lich-nen-ky-vong.json", "tools/bao_tri_he_nghien_cuu.py", "tools/quyen_lich_nen.py"):
        ma, ly_do = _xet(_pr((tep,)))
        assert ma == 1 and "ngoài phạm vi" in ly_do[0], tep


def test_chua_biet_thi_chua_gop():
    for doi in (dict(mergeable="UNKNOWN"), dict(statusCheckRollup=[]), dict(statusCheckRollup=[{"name": "ruff", "conclusion": "SUCCESS"}]), dict(changedFiles=140), dict(files=[], changedFiles=0),
                dict(statusCheckRollup=[{"name": "ci-ok", "conclusion": "SUCCESS"}, {"name": "x", "status": "IN_PROGRESS"}])):
        assert _xet(_pr(**doi))[0] == 2, doi


def _o(*ds) -> list[dict]:
    return [{"name": ten, "conclusion": ket} for ten, ket in ds]


#: Ô kiểm thật của PR y khoa 807 lúc 20:46 ngày 28/12/2026: `ci-ok` xanh, GitHub cho gộp, mà giả lập và đột biến bị huỷ sau 14 giây.
O_LUC_NHAP = (("ci-ok", "SUCCESS"), ("gia-lap-ok", "SKIPPED"), ("gia-lap (${{ matrix.kb }})", "SKIPPED"), ("dot-bien", "SKIPPED"))
O_BI_HUY = (("gia-lap-ok", "FAILURE"), ("dot-bien", "FAILURE"), ("gia-lap (rct)", "CANCELLED"), ("dot-bien mảnh 1", "CANCELLED"))


def test_luot_kiem_cua_luc_con_nhap_khong_duoc_tinh_la_xanh():
    tt = T._trang_thai_ci_pr
    assert tt(_o(*O_LUC_NHAP, *O_BI_HUY)) == "do"
    assert tt(_o(*O_LUC_NHAP)) == "thieu", "lượt đầy đủ bị huỷ mà không để lại ô nào"
    assert [tt(_o(("ci-ok", "SUCCESS"), (ten, "SKIPPED"))) for ten in T._O_KIEM_NANG] == ["thieu", "thieu"]
    assert tt(_o(*O_LUC_NHAP, ("gia-lap-ok", "SUCCESS"))) == "thieu", "mới chạy lại một trong hai"
    assert tt(_o(*O_LUC_NHAP, ("gia-lap-ok", "SUCCESS"), ("dot-bien", "SUCCESS"))) == "xanh", "đã chạy lại đủ thì ô cũ không giữ nhầm"
    assert tt(_o(("ci-ok", "SUCCESS"), ("phát lại CI sau đổi base", "SKIPPED"))) == "xanh", "PR không cần lượt nặng, hoặc của kho gốc"
    ma, ly_do = _xet(_pr(statusCheckRollup=_o(*O_LUC_NHAP)))
    assert ma == 2 and "còn nháp" in "; ".join(ly_do)
    pr = {"number": 7, "title": "t", "headRefName": "bao-tri/20270105-a", "isDraft": False, "statusCheckRollup": _o(*O_LUC_NHAP)}
    (v,) = B.do_pr(YK, tt, lambda *_a: (0, json.dumps([pr]), ""))
    assert v["nhom"] == "tin" and "chưa chạy trên bản này" in v["mo_ta"]


def test_hai_o_kiem_nang_van_chi_bo_qua_vi_ban_nhap():
    """Kho y khoa đổi tên ô hay thêm lý do bỏ qua thì luật trên đọc sai mà không ai biết."""
    thu_muc = REPO / "medical-ebm-automation" / ".github" / "workflows"
    if not thu_muc.is_dir():
        return
    van = "\n".join(p.read_text(encoding="utf-8") for p in sorted(thu_muc.glob("*.yml")))
    for ten in T._O_KIEM_NANG:
        khoi = re.search(rf"^    name: {ten}\n(?:    #.*\n)*    if: (.+)$", van, re.M)
        assert khoi and khoi.group(1) == "${{ always() && (github.event_name != 'pull_request' || !github.event.pull_request.draft) }}", ten


def test_so_quy_chuan_chi_duoc_doi_ngay_ra():
    cu = _so("2026-12-10", "2026-12-10")
    ngay, ban = json.loads(json.dumps(cu)), json.loads(json.dumps(cu))
    ngay["chuan"][0].update(ngay_ra_soat="2027-01-05", can_cu_ra_soat="mới")
    ngay["cap_nhat"] = "2027-01-05"
    ban["chuan"][0]["phien_ban"] = "bản 2"
    pr = _pr((B.SO_CHUAN.as_posix(),))
    assert _xet(pr, lambda ref: cu if ref == "chinh" else ngay) == (0, [])
    ma, ly_do = _xet(pr, lambda ref: cu if ref == "chinh" else ban)
    assert ma == 1 and "sổ quy chuẩn" in ly_do[0]


def test_tep_cach_cham_gom_ca_mo_dun_ma_cong_goi_thang():
    with tempfile.TemporaryDirectory() as d:
        t, c = Path(d) / "tools", Path(d) / "config"
        t.mkdir()
        c.mkdir()
        for i in range(11):
            (t / f"g{i}_quality_gate.py").write_text("from luat_chung import x\nimport json\n", encoding="utf-8")
        for ten, van in (("gate_contract", 'P = "config/hop_dong.json"\n'), ("approve_gate", "from tools import soi_chu\n"), ("luat_chung", 'import gian_tiep\nQ = "nguong.json"\n'),
                         ("soi_chu", ""), ("gian_tiep", ""), ("khong_lien_quan", "")):
            (t / f"{ten}.py").write_text(van, encoding="utf-8")
        for ten in ("hop_dong.json", "nguong.json", "khac.json"):
            (c / ten).write_text("{}", encoding="utf-8")
        cham = B.tep_cach_cham(Path(d))
        assert {"tools/luat_chung.py", "tools/soi_chu.py", "tools/gate_contract.py", "tools/g10_quality_gate.py", "config/hop_dong.json", "config/nguong.json"} <= cham
        assert not cham & {"tools/khong_lien_quan.py", "tools/gian_tiep.py", "config/khac.json"}
        (t / "g4_quality_gate.py").unlink()
        assert "12/13" in _loi(B.tep_cach_cham, Path(d))


# ── Ghép và mã thoát ──────────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_phep_do_hong_khong_bao_gio_thanh_sach():
    def hong():
        raise B.KhongDo("mạng")

    def vang():
        raise ZeroDivisionError("x")
    kq = B.ghep([("a", lambda: []), ("b", hong), ("c", vang), ("d", lambda: [B._viec("D", "tin", 3, "x")]), ("e", lambda: [B._viec("E", "loi", 1, "x"), B._viec("F", "loi", 0, "x")])])
    assert kq["sach"] == ["a", "d"] and len(kq["khong_do"]) == 2 and "ZeroDivisionError" in kq["khong_do"][1] and [x["ma"] for x in kq["viec"]] == ["F", "E", "D"]
    assert B.ma_thoat(kq) == 2
    for nhom, ma in (("loi", 1), ("bac_si", 1), ("thuong_le", 0), ("tin", 0)):
        assert B.ma_thoat({"khong_do": [], "viec": [B._viec("X", nhom, 0, "x")]}) == ma


def test_ci_dung_cam_bien_cua_hom_viec():
    class Gia:
        def __init__(self, dong):
            self.dong = dong

        def giac_quan_ci(self, _kho):
            return self.dong
    assert B.do_ci([YK], Gia([])) == []
    assert [(x["nhom"], x["uu"]) for x in B.do_ci([YK], Gia([(0, "🤖", "CI đỏ", "gh run list")]))] == [("loi", 0)]
    assert "chưa có" in _loi(B.do_ci, [YK], Gia([(2, "🤖", "phán quyết chưa có", "x")]))


# ── SKILL khớp công cụ và sổ quyền ────────────────────────────────────────────────────────────────────────────────────────────────

def test_skill_noi_cach_lam_cho_moi_ma_viec_cong_cu_sinh_ra():
    sk = SKILL.read_text(encoding="utf-8")
    dau = {re.match(r"[A-Z]+(?:-[A-Z]+)*", m)[0] for m in re.findall(r'_viec\(\s*f?"([A-Z][A-Z-]+)', (REPO / "tools" / "bao_tri_he_nghien_cuu.py").read_text(encoding="utf-8"))}
    assert len(dau) >= 15, dau
    chung = {"LICH-TAT-TAY": "👤", "CHUAN-MOI": "co-ban-moi", "HO-SO-LO": "👤", "HO-SO-MAT": "👤", "HO-SO-CHUA-LUU": "`HO-SO-…`", "HO-SO-CHUA-DAY": "`HO-SO-…`"}
    thieu = sorted(m for m in dau if f"`{m}" not in sk and chung.get(m, "\0") not in sk)
    assert not thieu, f"SKILL không nói làm gì với: {thieu}"
    assert f"tối đa {'ba' if B.TOI_DA_LOI == 3 else B.TOI_DA_LOI}" in sk


def test_lenh_trong_skill_dung_cu_phap_cong_cu():
    """Mỗi lệnh của công cụ này trong SKILL phải phân tích được: sai một cờ thì lượt lịch hỏng giữa chừng."""
    lenh = [c for c in Q.lenh_trong_skill(SKILL.read_text(encoding="utf-8")) if "bao_tri_he_nghien_cuu.py" in c]
    assert len(lenh) == 5, lenh
    goi = {}
    that = {t: getattr(B, t) for t in ("lenh_do", "lenh_xet_gop", "ghi_chuan", "ap_chuan", "doc_chuan", "hai_kho", "_doc_json")}
    try:
        B.lenh_do = lambda a: goi.setdefault("do", 0)
        B.lenh_xet_gop = lambda a: goi.setdefault("xet-gop", 0)
        B.ghi_chuan = lambda *a: goi.setdefault("ghi-chuan", "ghi")
        B.ap_chuan = lambda *a: goi.setdefault("ap-chuan", ["C1"])
        B.doc_chuan = lambda *a: goi.setdefault("doc-chuan", ["dòng"])
        B.hai_kho, B._doc_json = (lambda _g: (YK, YK)), (lambda *_a: {"chuan": [{**C_ICH, "ma": "X"}]})
        for c in lenh:
            c = c.replace("<goc|yk>", "yk").replace("<PR>", "9").replace("<con-hieu-luc|co-ban-moi|khong-doc-duoc>", "con-hieu-luc")
            assert B.main(shlex.split(re.sub(r"<[^<>]*>", "X", c))[2:]) == 0, c
    finally:
        for t, h in that.items():
            setattr(B, t, h)
    assert set(goi) == {"do", "xet-gop", "doc-chuan", "ghi-chuan", "ap-chuan"}


def test_lenh_sua_khong_bao_gio_vao_danh_sach_cho_phep_san():
    khai = json.loads((REPO / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))
    tv = khai["tac_vu"][TAC_VU]
    quy_tac = set(Q.quy_tac_may(khai, REPO))
    assert tv["che_do"] == "auto" and len(tv["lenh_auto"]) > 10
    assert not [c for c in tv["lenh_auto"] if f"Bash({c})" in quy_tac]
    sua = re.compile(r"\b(?:commit|push|merge|worktree|workflow enable|pr create|pr ready|chup|them-thay-doi|ap-chuan)\b")
    assert not [c for c in tv["lenh"] if sua.search(c)], "lệnh sửa khai nhầm chỗ, --ap-dung sẽ chép vào allow của mọi phiên"


def test_ky_dau_tien_va_dau_vet_khai_trong_so_lich():
    ky = {t["id"]: t for t in json.loads((REPO / "sync" / "lich-nen-ky-vong.json").read_text(encoding="utf-8"))["tac_vu"]}[TAC_VU]
    assert ky["cron"] == "30 18 * * 2" and dt.date.fromisoformat(ky["tu_ngay"]).weekday() == 1 and ky["dau_vet"]["tu_ngay"] == ky["tu_ngay"]
    assert ky["dau_vet"]["ghi_boi"] == "tools/ghi_dau_vet_lich.py" and ky["dau_vet"]["path"].startswith("state/")
