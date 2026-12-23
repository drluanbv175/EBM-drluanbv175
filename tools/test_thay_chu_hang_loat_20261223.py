# -*- coding: utf-8 -*-
"""Test công cụ thay chữ hàng loạt có so nghĩa (BH201). Ngoại tuyến, chỉ đụng thư mục tạm."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thay_chu_hang_loat as tc  # noqa: E402


def bang(ten="Bảng RA", **muc) -> str:
    o = {"title": "Thuốc A ở người bệnh RA", "decision": "apply", "gradeLevel": "high", "pmid": "111", "action": "Không dùng khi eGFR <30.",
         "references": ["RA trial. PMID 111"], **muc}
    than = ", ".join("%s:%s" % (k, json.dumps(v, ensure_ascii=False)) for k, v in o.items())
    return ("<html><!-- RA ngoài khối --><script>\nconst DATA = {\n  meta:{title:'" + ten + "', nhatKyBienSoan:[{nguyenVan:'RA cũ'}]},\n"
            "  items:[{id:'ITEM-01', " + than + "}],\n  summary:{conclusion:\"RA \\u003c5 \\\"x\\\"\"}\n};\n/* ▲▲▲ HẾT KHỐI DATA ▲▲▲ */\n</script></html>")


def qt(tim="RA", thay="viêm khớp dạng thấp", **k) -> dict:
    return {"mo_ta": "thử", "quy_tac": [{"ma": "q", "tim": tim, "thay": thay, "ly_do": "cùng nghĩa", **k}]}


def lam(html, soi=None, **k):
    return tc.lam_bang(html, tc.nap_quy_tac(qt(**k)), soi)


# ---------- chỉ sửa chữ trong ô được phép ----------
def test_chi_doi_o_chu_giu_nguyen_moi_thu_khac():
    cu = bang()
    moi, doi, dung = lam(cu)
    assert not dung
    assert {d["o"] for d in doi} == {"title", "meta.title", "summary.conclusion"}
    for giu in ("<!-- RA ngoài khối -->", "nguyenVan:'RA cũ'", '"RA trial. PMID 111"', "\\u003c5 \\\"x\\\""):
        assert giu in moi
    assert "Thuốc A ở người bệnh viêm khớp dạng thấp" in moi


@pytest.mark.parametrize("khoa", ["pmid", "decision", "gradeLevel", "design", "references", "normativeBasis", "id"])
def test_o_cam_khong_khai_duoc_va_khong_cham_toi(khoa):
    with pytest.raises(tc.LoiQuyTac):
        tc.nap_quy_tac(qt(khoa=[khoa]))
    assert not tc.duoc_sua(("items", 0, khoa))


def test_gioi_han_theo_khoa():
    _, doi, _ = lam(bang(action="RA nặng"), khoa=["action"])
    assert [d["o"] for d in doi] == ["action"]


def test_khong_khop_giua_mot_tu_tru_khi_khai():
    assert not lam(bang("Bảng", title="RAS và BRA"), khoa=["title"])[1]
    assert lam(bang(title="RAS và BRA"), khoa=["title"], giua_tu=True)[1]


def test_nhay_don_va_ky_tu_dac_biet_van_doc_lai_duoc():
    moi, doi, dung = lam(bang(), thay="bệnh 'RA' \"thấp\" </script>\\ dòng\nmới", khoa=["title"], khai={"so_sanh": "thẻ HTML, không phải dấu so sánh"})
    assert not dung and len(doi) == 2
    assert "</script>\\" not in moi.split("const DATA")[1].split("HẾT KHỐI")[0]
    assert tc._cong()[1].phan_tich_data_chat(moi)["items"][0]["title"].endswith("bệnh 'RA' \"thấp\" </script>\\ dòng\nmới")


def test_tach_chuoi_bo_qua_chu_thich_va_khoa_co_nhay():
    h = 'const DATA = {"a":"x", /* "RA" { */ b:[ // "RA" }\n \'y\', {c:`z`}], n:-1.5};'
    assert [(h[a:b], d) for a, b, d in tc.chuoi_chu(h)] == [('"x"', ("a",)), ("'y'", ("b", 0)), ("`z`", ("b", 1, "c"))]
    assert h[slice(*tc.khoi(h))].endswith("-1.5}")


# ---------- dấu nghĩa ----------
@pytest.mark.parametrize("cu, moi", [
    ("liều 10 mg", "liều 100 mg"), ("10 mg/ngày", "10 mcg/ngày"), ("eGFR <30", "eGFR >30"), ("không dùng", "dùng"), ("tránh phối hợp", "phối hợp"),
    ("tăng nguy cơ", "giảm nguy cơ"), ("trừ khi có thai", "khi có thai"), ("chỉ khi sốt", "khi sốt"), ("loại IIa", "loại IIb"),
    ("khuyến cáo mạnh", "khuyến cáo yếu"), ("PMID 123456", "PMID 123457"), ("chống chỉ định", "chỉ định"), ("0,85", "0,58"),
])
def test_doi_nghia_thi_thay(cu, moi):
    assert tc.hieu(tc.dau_nghia(cu), tc.dau_nghia(moi))


@pytest.mark.parametrize("cu, moi", [
    ("do not use", "không dùng"), ("without diabetes", "không có đái tháo đường"), ("increased risk", "tăng nguy cơ"), ("Class IIa", "loại IIa"),
    ("only if pregnant", "chỉ nếu có thai"), ("12 weeks", "12 tuần"), ("5 μg", "5 mcg"), ("chỉ số khối cơ thể", "BMI"), ("contraindicated", "chống chỉ định"),
])
def test_dich_cung_nghia_thi_im(cu, moi):
    assert not tc.hieu(tc.dau_nghia(cu), tc.dau_nghia(moi))


def test_quy_tac_doi_chieu_phai_khai():
    b = bang(title="Người bệnh THA")
    assert "chưa khai" in lam(b, tim="THA", thay="tăng huyết áp", khoa=["title"])[2][0]["ly_do"]
    assert not lam(b, tim="THA", thay="tăng huyết áp", khoa=["title"], khai={"chieu": "tên bệnh"})[2]


def test_so_don_vi_dinh_danh_khong_khai_duoc():
    for d in ("so", "don_vi", "dinh_danh"):
        with pytest.raises(tc.LoiQuyTac):
            tc.nap_quy_tac(qt(khai={d: "lý do"}))
    with pytest.raises(tc.LoiQuyTac):
        tc.nap_quy_tac(qt(khai={"chieu": " "}))


def test_chu_dinh_nhau_thanh_so_khac_thi_dung():
    r = lam(bang(title="liều 5x0 mg"), tim="x", thay="", khoa=["title"], giua_tu=True)
    assert any("cả câu đổi khác" in d["ly_do"] for d in r[2])


@pytest.mark.parametrize("cau", ["TÁC DỤNG XẢY RA NHIỀU", "RA NHIỀU HƠN", "nhóm GLP-1 RA tuần một lần", "RA-ILD", "EULAR RA 2024"])
def test_viet_tat_dung_sat_tu_viet_hoa_thi_dung(cau):
    assert any("đứng sát" in d["ly_do"] for d in lam(bang(title=cau))[2])


def test_viet_tat_dung_sat_chi_qua_khi_da_khai_dung_tu_do():
    assert not lam(bang(title="Bệnh RA ở NGƯỜI già, RA. ACR"))[2]
    assert not lam(bang(title="EULAR RA 2024"), canh_da_doc=["EULAR"])[2]
    assert lam(bang(title="GLP-1 RA"), canh_da_doc=["EULAR"])[2]


def test_lap_cum_tu_thi_dung():
    r = lam(bang(title="viêm khớp dạng thấp RA nặng"), khoa=["title"])
    assert any("lặp cụm" in d["ly_do"] for d in r[2])
    assert not lam(bang(title="đau đau RA"), thay="thấp", khoa=["title"])[2]


def test_hai_quy_tac_gianh_mot_cho_thi_dung():
    o = qt()
    o["quy_tac"].append({"ma": "q2", "tim": "bệnh RA", "thay": "bệnh thấp", "ly_do": "x"})
    _, _, dung = tc.lam_bang(bang(), tc.nap_quy_tac(o))
    assert any("cùng nhận một chỗ" in d["ly_do"] for d in dung)


def test_chot_viet_tat_chi_bao_loi_moi():
    def soi(s):
        return [("V1", "x", "đọc lại")] * s.count("dạng thấp")
    assert any(d["ly_do"].startswith("V1") for d in lam(bang(), soi)[2])
    assert not lam(bang(title="viêm khớp dạng thấp, thuốc AB", action="x"), soi, tim="AB", thay="ab")[2]


def test_mau_co_nhom():
    moi, _, dung = lam(bang(title="dùng 5 weeks"), tim=r"(\d+) weeks", thay=r"\1 tuần", mau=True, khoa=["title"])
    assert not dung and "dùng 5 tuần" in moi


# ---------- quy tắc hỏng ----------
@pytest.mark.parametrize("o", [
    {}, {"mo_ta": "x", "quy_tac": []}, {"quy_tac": [{"tim": "a", "thay": "b", "ly_do": "c"}]}, qt(ly_do=""), qt(tim=" "), qt(tim="(", mau=True),
    qt(tim="x*", mau=True, giua_tu=True), qt(la_gi=1), {"mo_ta": "x", "quy_tac": qt()["quy_tac"] * 2},
])
def test_quy_tac_hong_thi_tu_choi(o):
    with pytest.raises(tc.LoiQuyTac):
        tc.nap_quy_tac(o)


# ---------- soát cấu trúc độc lập ----------
def _ct(cu, moi, doi=()):
    pt = tc._cong()[1].phan_tich_data_chat
    return tc.soat_cau_truc(cu, moi, pt(cu), pt, list(doi))


def test_soat_cau_truc_bat_moi_kieu_hong():
    cu = bang()
    assert not _ct(cu, cu)
    assert "ngoài khối" in _ct(cu, cu.replace("ngoài khối", "ngoai khoi"))[0]
    assert "bộ khoá" in _ct(cu, cu.replace("action:", "hanhDong:"))[0]
    assert "đổi ngoài kế hoạch" in _ct(cu, cu.replace("Không dùng", "Dùng"))[0]
    ke = [{"duong": ["items", 0, "decision"]}]
    assert "decision" in _ct(cu, cu.replace('"apply"', '"notyet"'), ke)[0]
    assert "không đọc được" in _ct(cu, cu.replace("}],", "}]"))[0]


# ---------- chạy trọn, ghi, hoàn tác ----------
@pytest.fixture()
def kho(tmp_path, monkeypatch):
    monkeypatch.setattr(tc, "_soat_viet_tat", lambda: None)
    d = tmp_path / "dash"
    d.mkdir()
    for ten, h in (("A_20260101", bang(title="Bản cũ RA")), ("A_20260201", bang()), ("B_20260101", bang("Bảng", title="Không có gì", references=[]))):
        (d / f"WebDashboard_{ten}.html").write_text(h, encoding="utf-8", newline="\n")
    q = tmp_path / "q.json"
    q.write_text(json.dumps(qt(khoa=["title"])), encoding="utf-8")
    return d, q, tmp_path / "luu"


def chay(kho, *them):
    d, q, luu = kho
    return tc.main(["--quy-tac", str(q), "--dash", str(d), "--luu", str(luu), *them])


def _ma(capsys):
    return capsys.readouterr().out.split("--ma ")[1].split()[0]


def test_chay_kho_khong_ghi_roi_ghi_dung_ma_va_hoan_tac(kho, capsys):
    d, _, luu = kho
    truoc = {p.name: p.read_bytes() for p in d.iterdir()}
    assert chay(kho) == 0
    assert {p.name: p.read_bytes() for p in d.iterdir()} == truoc and not luu.exists()
    ma = _ma(capsys)
    assert chay(kho, "--ap-dung") == 3 and chay(kho, "--ap-dung", "--ma", "sai") == 3
    assert {p.name: p.read_bytes() for p in d.iterdir()} == truoc
    assert chay(kho, "--ap-dung", "--ma", ma) == 0
    sau = {p.name: p.read_bytes() for p in d.iterdir()}
    assert sau["WebDashboard_A_20260101.html"] == truoc["WebDashboard_A_20260101.html"], "bản không hiện hành bị sửa"
    assert "viêm khớp dạng thấp".encode() in sau["WebDashboard_A_20260201.html"]
    kho_luu = next(luu.iterdir())
    assert (kho_luu / "WebDashboard_A_20260201.html").read_bytes() == truoc["WebDashboard_A_20260201.html"]
    assert tc.main(["--hoan-tac", str(kho_luu)]) == 0
    assert {p.name: p.read_bytes() for p in d.iterdir()} == truoc


def test_hoan_tac_khong_de_mat_phan_sua_sau(kho, capsys):
    d, _, luu = kho
    chay(kho)
    assert chay(kho, "--ap-dung", "--ma", _ma(capsys)) == 0
    p = d / "WebDashboard_A_20260201.html"
    p.write_text(p.read_text(encoding="utf-8") + " ", encoding="utf-8", newline="\n")
    giu = p.read_bytes()
    assert tc.main(["--hoan-tac", str(next(luu.iterdir()))]) == 3 and p.read_bytes() == giu


def test_mot_cho_lech_thi_khong_bang_nao_duoc_ghi(kho, capsys):
    d, _, luu = kho
    (d / "WebDashboard_B_20260101.html").write_text(bang(title="XẢY RA NHIỀU"), encoding="utf-8", newline="\n")
    truoc = {p.name: p.read_bytes() for p in d.iterdir()}
    assert chay(kho, "--ap-dung", "--ma", "x") == 3
    assert "DỪNG" in capsys.readouterr().out and not luu.exists()
    assert {p.name: p.read_bytes() for p in d.iterdir()} == truoc


def test_bang_doi_giua_chung_thi_dung(kho):
    d, q, luu = kho
    quy_tac = tc.nap_quy_tac(json.loads(q.read_text(encoding="utf-8")))
    p = d / "WebDashboard_A_20260201.html"
    k = tc._mot(p, quy_tac, None)
    p.write_text(p.read_text(encoding="utf-8") + " ", encoding="utf-8", newline="\n")
    with pytest.raises(RuntimeError):
        tc.ghi([k], "x", "m", luu)
    assert not luu.exists()


def test_cong_dat_o_ban_cu_hong_o_ban_moi_thi_dung(kho, tmp_path, monkeypatch, capsys):
    cong = tmp_path / "cong.py"
    cong.write_text("import sys\nt=open(sys.argv[1],encoding='utf-8').read()\nprint('✗ xấu')\nsys.exit(1 if 'dạng thấp' in t else 0)\n", encoding="utf-8")
    that = tc._cong()[1]
    monkeypatch.setattr(tc, "_cong", lambda: (cong, that))
    assert chay(kho) == 3 and "cổng liêm chính" in capsys.readouterr().out
    cong.write_text("import sys\nsys.exit(1)\n", encoding="utf-8")
    assert chay(kho) == 0, "bảng vốn đã không đạt thì không phải do lượt thay"


def test_khong_do_duoc_khong_phai_la_dat(kho, tmp_path, capsys):
    assert tc.main([]) == 2
    assert tc.main(["--quy-tac", str(tmp_path / "khong-co.json")]) == 2
    trong = tmp_path / "trong"
    trong.mkdir()
    assert tc.main(["--quy-tac", str(kho[1]), "--dash", str(trong)]) == 2
    (kho[0] / "WebDashboard_C_20260101.html").write_text("RA không có khối", encoding="utf-8", newline="\n")
    assert chay(kho) == 2


def test_noi_ro_khi_chua_co_chot_viet_tat(kho, capsys, monkeypatch):
    chay(kho)
    assert "CHƯA đo" in capsys.readouterr().out
    monkeypatch.setattr(tc, "_soat_viet_tat", lambda: (lambda s: []))
    chay(kho)
    assert "CHƯA đo" not in capsys.readouterr().out


def test_ke_hoach_ghi_du_moi_cho(kho, tmp_path):
    kh = tmp_path / "kh.json"
    assert chay(kho, "--ke-hoach", str(kh)) == 0
    o = json.loads(kh.read_text(encoding="utf-8"))
    assert [b["ten"] for b in o] == ["WebDashboard_A_20260201.html"] and len(o[0]["doi"]) == 2


def test_loc_nhanh_khong_bo_sot_chu_viet_bang_ma(tmp_path):
    p = tmp_path / "WebDashboard_X_20260101.html"
    p.write_text(bang(title="x").replace('title:"x"', 'title:"dòng\\n\\u005aQ nặng"'), encoding="utf-8", newline="\n")
    assert "ZQ" not in p.read_text(encoding="utf-8")
    k = tc._mot(p, tc.nap_quy_tac(qt(tim="ZQ", thay="bệnh thấp")), None)
    assert [d["sau"] for d in k["doi"]] == ["dòng\nbệnh thấp nặng"]


def test_tep_xuong_dong_kieu_windows_bi_tu_choi(kho, capsys):
    """Tệp CRLF: ghi lại sẽ đổi mọi dòng, nên công cụ dừng và không động tới tệp nào."""
    d, _, _luu = kho
    p = d / "WebDashboard_A_20260201.html"
    p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n") + b"\r\n")
    truoc = {x.name: x.read_bytes() for x in d.iterdir()}
    assert chay(kho) == 2
    assert "xuống dòng kiểu Windows" in capsys.readouterr().out
    assert truoc == {x.name: x.read_bytes() for x in d.iterdir()}
