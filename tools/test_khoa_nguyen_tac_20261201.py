"""Khoá chốt nguyên tắc — chỉ bác sĩ được đổi (01/12/2026).

Bác sĩ 01/12/2026, nguyên văn: «Nguyên tắc của hệ thống,của các cổng,của các Agent được hoàn thiện và khóa chốt các nguyên
tắc và chỉ tôi mới có quyền thay đổi và chỉnh sửa.» Chốt này đỏ khi: bộ ĐÃ duyệt bị sửa; nguyên văn lời bác sĩ bị sửa ở
nơi áp dụng; sổ duyệt gãy chuỗi. Bộ chưa duyệt ⇒ ⚪, không bao giờ tính là đã khoá.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import khoa_nguyen_tac as K  # noqa: E402
import verify_claude_code_repo_alignment as V  # noqa: E402

LOI_BS = "Duyệt nguyên văn và khoá bộ luật vận hành này."


def _repo(tmp: Path) -> tuple[Path, Path]:
    """Repo giả: CLAUDE.md có §0, một tệp áp dụng lời bác sĩ, một công cụ có hằng, sổ khoá chưa có bản ghi."""
    (tmp / "tools").mkdir()
    (tmp / "sync").mkdir()
    (tmp / "CLAUDE.md").write_text("# X\n## 0. Luật cốt lõi\n1. Luật một.\n2. Luật hai.\n## 1. Điều phối\nkhác\n",
                                   encoding="utf-8", newline="\n")
    (tmp / "ap.md").write_text("Lời dặn: «Mỗi quyết định phải dựa trên\n   bằng chứng; và được kiểm: chứng.»\n",
                               encoding="utf-8", newline="\n")
    (tmp / "tools" / "cong_cu.py").write_text('BLOCK = "khối guardrail A"\n', encoding="utf-8", newline="\n")
    d = {"phien_ban": "t", "so_duyet": [], "bo": [
        {"ma": "KNT-01", "ten": "lời bác sĩ", "loai": "loi_bac_si", "muc": [
            {"ma": "KNT-01.1", "ten": "tổng", "ngay": "01/12/2026",
             "nguyen_van": "Mỗi quyết định phải dựa trên bằng chứng;và được kiểm :chứng.", "ap_tai": ["ap.md"]}]},
        {"ma": "KNT-04", "ten": "luật §0", "loai": "khoi", "tep": "CLAUDE.md", "tu": "## 0. Luật", "den": "## 1. Điều"},
        {"ma": "KNT-05", "ten": "guardrail", "loai": "hang_python", "tep": "tools/cong_cu.py", "hang": "BLOCK"},
    ]}
    tep = tmp / "sync" / "khoa-nguyen-tac.json"
    tep.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return tmp, tep


def _tt(tep: Path, goc: Path) -> dict[str, str]:
    return {x["ma"]: x["trang_thai"] for x in K.danh_gia(K.nap(tep), goc)["bo"]}


def test_so_that_cua_he_khong_do_va_loi_bac_si_da_khoa():
    kq = K.danh_gia(K.nap(K.TEP_SO), K.REPO)
    assert not kq["co_do"], [(x["ma"], x["ghi_chu"]) for x in kq["bo"] if x["trang_thai"] in K.DO] + kq["loi_so"]
    tt = {x["ma"]: x["trang_thai"] for x in kq["bo"]}
    assert tt["KNT-01"] == K.KHOA and tt["KNT-02"] == K.KHOA
    # 02/12/2026 bác sĩ duyệt nguyên văn KNT-04/05/06 («Duyệt nguyên văn cả hai nhóm (Recommended)») rồi KNT-07 («duyệt KNT-07»)
    # ⇒ 🔒. Quy tắc «bộ chưa có lời duyệt của bác sĩ thì vẫn ⚪, không tự thành 🔒» được gác ở test fixture bên dưới.
    assert {tt["KNT-04"], tt["KNT-05"], tt["KNT-06"], tt["KNT-07"]} == {K.KHOA}
    so = K.nap(K.TEP_SO)["so_duyet"]
    bg = next(b for b in so if set(b.get("pham_vi") or []) == {"KNT-04", "KNT-05", "KNT-06"})
    assert bg["vai"] == "BAC_SI" and bg["loi_nguyen_van"] == "Duyệt nguyên văn cả hai nhóm (Recommended)"
    b7 = next(b for b in so if set(b.get("pham_vi") or []) == {"KNT-07"})
    assert b7["vai"] == "BAC_SI" and b7["loi_nguyen_van"] == "duyệt KNT-07" and b7["ngay"] == "2026-12-02"
    assert tt["KNT-03"] in (K.KHOA, K.KDD)  # KDD khi bản sao không có repo y khoa (CI) — nói ra, không xanh giả


def test_lenh_khoa_cua_bac_si_nam_trong_so_nguyen_van():
    d = K.nap(K.TEP_SO)
    bg = d["so_duyet"][0]
    nv = next(m["nguyen_van"] for m in d["bo"][0]["muc"] if m["ma"] == "KNT-01.9")
    assert bg["loi_nguyen_van"] == nv and "chỉ tôi mới có quyền thay đổi" in nv and bg["vai"] == "BAC_SI"


def test_chua_duyet_la_chua_khoa_va_co_goi_tam_thanh_phan(tmp_path):
    goc, tep = _repo(tmp_path)
    assert _tt(tep, goc) == {"KNT-01": K.CHUA, "KNT-04": K.CHUA, "KNT-05": K.CHUA}
    kq = K.danh_gia(K.nap(tep), goc)
    assert not kq["co_do"]
    goi = K.goi_duyet(K.nap(tep), kq)
    assert [g["ma"] for g in goi] == ["KNT-01", "KNT-04", "KNT-05"]
    for g in goi:  # NTD-03: đủ 8 thành phần, lựa chọn luôn có hoãn/không
        assert {"cau_hoi", "can_cu", "lua_chon", "khuyen_nghi", "he_qua", "dao_nguoc", "han", "lenh_ghi"} <= set(g)
        assert any("Hoãn" in x for x in g["lua_chon"]) and any(x.startswith("Không") for x in g["lua_chon"])


def test_duyet_roi_sua_mot_chu_la_do_tra_ve_la_khoa(tmp_path):
    goc, tep = _repo(tmp_path)
    ma, _ = K.ghi_duyet(tep, LOI_BS, ["KNT-04", "KNT-05"], True, goc, ngay="2026-12-01")
    assert ma == 0 and _tt(tep, goc)["KNT-04"] == K.KHOA and _tt(tep, goc)["KNT-05"] == K.KHOA
    goc_cl = (goc / "CLAUDE.md").read_text(encoding="utf-8")
    (goc / "CLAUDE.md").write_text(goc_cl.replace("Luật hai.", "Luật hai sửa."), encoding="utf-8", newline="\n")
    assert _tt(tep, goc)["KNT-04"] == K.DOI
    (goc / "CLAUDE.md").write_text(goc_cl, encoding="utf-8", newline="\n")
    assert _tt(tep, goc)["KNT-04"] == K.KHOA
    # ngoài khối khoá thì sửa tự do
    (goc / "CLAUDE.md").write_text(goc_cl.replace("khác", "khác nữa"), encoding="utf-8", newline="\n")
    assert _tt(tep, goc)["KNT-04"] == K.KHOA
    (goc / "tools" / "cong_cu.py").write_text('BLOCK = "khối guardrail B"\n', encoding="utf-8", newline="\n")
    assert _tt(tep, goc)["KNT-05"] == K.DOI


def test_nguyen_van_loi_bac_si_bi_sua_o_noi_ap_dung_la_do(tmp_path):
    goc, tep = _repo(tmp_path)
    K.ghi_duyet(tep, LOI_BS, ["KNT-01"], True, goc, ngay="2026-12-01")
    # nơi áp dụng gói dòng + dấu cách quanh dấu câu khác lời gõ ⇒ vẫn đúng nguyên văn
    assert _tt(tep, goc)["KNT-01"] == K.KHOA
    (goc / "ap.md").write_text("Lời dặn: «Mỗi quyết định nên dựa trên bằng chứng; và được kiểm: chứng.»\n",
                               encoding="utf-8", newline="\n")
    assert _tt(tep, goc)["KNT-01"] == K.LECH


def test_sua_loi_bac_si_trong_so_la_do(tmp_path):
    goc, tep = _repo(tmp_path)
    K.ghi_duyet(tep, LOI_BS, ["KNT-01"], True, goc, ngay="2026-12-01")
    d = K.nap(tep)
    d["bo"][0]["muc"][0]["nguyen_van"] = "Mỗi quyết định nên dựa trên bằng chứng;và được kiểm :chứng."
    tep.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8", newline="\n")
    assert _tt(tep, goc)["KNT-01"] == K.DOI


def test_so_duyet_bi_sua_tay_la_do(tmp_path):
    goc, tep = _repo(tmp_path)
    K.ghi_duyet(tep, LOI_BS, ["KNT-04"], True, goc, ngay="2026-12-01")
    K.ghi_duyet(tep, "Duyệt lại sau khi sửa luật hai.", ["KNT-05"], True, goc, ngay="2026-12-02")
    d = K.nap(tep)
    assert d["so_duyet"][1]["truoc"] == d["so_duyet"][0]["bam_ban_ghi"]
    d["so_duyet"][0]["loi_nguyen_van"] = "lời khác"
    tep.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8", newline="\n")
    kq = K.danh_gia(K.nap(tep), goc)
    assert kq["co_do"] and any("băm bản ghi lệch" in e for e in kq["loi_so"])


@pytest.mark.parametrize("loi, bo, mong", [
    ("", ["KNT-04"], "NGUYÊN VĂN"),
    ("approve all", ["KNT-04"], "NGUYÊN VĂN"),  # không có dấu tiếng Việt ⇒ không phải lời bác sĩ
    (LOI_BS, ["KNT-99"], "không có bộ"),
])
def test_ghi_duyet_tu_choi(tmp_path, loi, bo, mong):
    goc, tep = _repo(tmp_path)
    truoc = tep.read_text(encoding="utf-8")
    ma, td = K.ghi_duyet(tep, loi, bo, True, goc)
    assert ma != 0 and mong in td and tep.read_text(encoding="utf-8") == truoc


def test_bo_chu_dau_tieng_viet_phu_moi_chu_viet_hai_dau():
    """Ca thật 02/12/2026: «duyệt KNT-07» (chỉ có «ệ») bị từ chối oan vì bộ chữ cũ thiếu 60 chữ hai dấu (ệ ộ ậ ế ự…)."""
    ca = [chr(c) for c in range(0x1EA0, 0x1EFA) if chr(c).isalpha()]
    ca += list("ăâđêôơưĂÂĐÊÔƠƯ")
    thieu = [c for c in ca if not K.co_dau_tieng_viet(c)]
    assert thieu == [], "".join(thieu)
    assert len(ca) == 90 + 14, "khối U+1EA0–U+1EF9 có 90 chữ + 14 chữ một dấu ăâđêôơư hoa/thường"


@pytest.mark.parametrize("loi", [
    "duyệt KNT-07",                                  # ca thật: chỉ có «ệ»
    "Gộp nhé bác sĩ nói",                            # chỉ có «ộ»
    "Đồng ý khoá nguyên tắc",
])
def test_loi_tieng_viet_that_duoc_nhan_va_luu_nguyen_van(tmp_path, loi):
    goc, tep = _repo(tmp_path)
    ma, td = K.ghi_duyet(tep, loi, ["KNT-04"], True, goc, ngay="2026-12-02")
    assert ma == 0, td
    assert K.nap(tep)["so_duyet"][-1]["loi_nguyen_van"] == loi.strip(), "phải lưu NGUYÊN VĂN, không chuẩn hoá"


def test_loi_dang_to_hop_nfd_van_duoc_nhan_va_luu_nguyen_van(tmp_path):
    """Bàn phím/ứng dụng có thể đưa chữ Việt dạng TỔ HỢP (e + mũ + chấm dưới): không còn chữ dựng sẵn nào, chỉ NFC mới nhận ra."""
    import unicodedata
    loi = unicodedata.normalize("NFD", "duyệt KNT-07")
    assert loi != "duyệt KNT-07" and not K.DAU_TIENG_VIET.search(loi), "bài này phải thật sự không còn chữ dựng sẵn"
    goc, tep = _repo(tmp_path)
    ma, td = K.ghi_duyet(tep, loi, ["KNT-04"], True, goc, ngay="2026-12-02")
    assert ma == 0, td
    assert K.nap(tep)["so_duyet"][-1]["loi_nguyen_van"] == loi, "lưu đúng từng byte bác sĩ gửi, không chuẩn hoá"


@pytest.mark.parametrize("loi", ["duyet KNT-07", "approve KNT-07 now", "ok ok ok ok ok ok"])
def test_loi_khong_dau_tieng_viet_van_bi_tu_choi(tmp_path, loi):
    goc, tep = _repo(tmp_path)
    truoc = tep.read_text(encoding="utf-8")
    ma, td = K.ghi_duyet(tep, loi, ["KNT-04"], True, goc)
    assert ma == 2 and "NGUYÊN VĂN" in td and tep.read_text(encoding="utf-8") == truoc


def test_ghi_duyet_chay_kho_mac_dinh_khong_ghi(tmp_path):
    goc, tep = _repo(tmp_path)
    truoc = tep.read_text(encoding="utf-8")
    ma, td = K.ghi_duyet(tep, LOI_BS, ["KNT-04"], False, goc)
    assert ma == 0 and "CHẠY KHÔ" in td and tep.read_text(encoding="utf-8") == truoc


def test_moc_khong_duy_nhat_la_khong_do_duoc_khong_do_gia(tmp_path):
    goc, tep = _repo(tmp_path)
    K.ghi_duyet(tep, LOI_BS, ["KNT-04"], True, goc, ngay="2026-12-01")
    cl = (goc / "CLAUDE.md").read_text(encoding="utf-8")
    (goc / "CLAUDE.md").write_text(cl + "## 0. Luật cốt lõi (bản trùng)\n", encoding="utf-8", newline="\n")
    assert _tt(tep, goc)["KNT-04"] == K.KDD


def test_uy_quyen_khong_ghi_duyet_o_day(tmp_path):
    goc, tep = _repo(tmp_path)
    d = K.nap(tep)
    d["bo"].append({"ma": "KNT-02", "ten": "ntd", "loai": "uy_quyen", "kiem": "nguyen_tac_duyet"})
    tep.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8", newline="\n")
    ma, td = K.ghi_duyet(tep, LOI_BS, ["KNT-02"], True, goc)
    assert ma != 0 and "ủy quyền" in td
    assert _tt(tep, goc)["KNT-02"] == K.KDD  # repo giả không có công cụ khoá riêng ⇒ nói ra, không xanh


def test_chot_can_chinh_chan_commit_khi_nguyen_tac_da_duyet_bi_sua(tmp_path):
    goc, tep = _repo(tmp_path)
    assert V.check_khoa_nguyen_tac(tep, goc)["status"] == "PASS"
    K.ghi_duyet(tep, LOI_BS, ["KNT-04"], True, goc, ngay="2026-12-01")
    (goc / "CLAUDE.md").write_text((goc / "CLAUDE.md").read_text(encoding="utf-8").replace("Luật một.", "Luật 1."),
                                   encoding="utf-8", newline="\n")
    r = V.check_khoa_nguyen_tac(tep, goc)
    assert r["status"] == "FAIL" and any("KNT-04 DOI_SAU_DUYET" in e for e in r["errors"])


def test_chot_can_chinh_duoc_noi_vao_luot_kiem():
    assert any(c["name"] == "khoa_nguyen_tac" for c in V.run_verification()["checks"])


def test_chuoi_truoc_bi_cat_noi_la_do(tmp_path):
    goc, tep = _repo(tmp_path)
    K.ghi_duyet(tep, LOI_BS, ["KNT-04"], True, goc, ngay="2026-12-01")
    K.ghi_duyet(tep, "Duyệt lại sau khi sửa luật hai.", ["KNT-05"], True, goc, ngay="2026-12-02")
    d = K.nap(tep)
    bg = d["so_duyet"][1]
    bg["truoc"] = ""  # chèn bản ghi như thể đứng đầu chuỗi, rồi băm lại cho khớp chính nó
    bg["bam_ban_ghi"] = K.bam_ban_ghi(bg)
    tep.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8", newline="\n")
    kq = K.danh_gia(K.nap(tep), goc)
    assert kq["co_do"] and any("chuỗi băm gãy" in e for e in kq["loi_so"])


def test_giac_quan_hom_viec_do_truoc_du_thao_gop_mot_dong():
    import nguyen_tac_duyet as N
    import tu_de_xuat_viec as T
    kq = {"loi_so": [], "bo": [
        {"ma": "KNT-04", "ten_ngan": "luật §0", "trang_thai": K.DOI},
        {"ma": "KNT-05", "ten_ngan": "guardrail", "trang_thai": K.CHUA},
        {"ma": "KNT-06", "ten_ngan": "rubric", "trang_thai": K.CHUA},
        {"ma": "KNT-01", "ten_ngan": "lời bác sĩ", "trang_thai": K.KHOA}]}
    ra = T.giac_quan_khoa_nguyen_tac(lambda: kq)
    assert [r[0] for r in ra] == [0, 2] and all(r[1] == "👤" for r in ra)
    assert "KNT-04" in ra[0][2] and "KNT-05" in ra[1][2] and "KNT-06" in ra[1][2] and "KNT-01" not in ra[1][2]
    assert N.phan_loai(ra[1][2]) == "TQ-11"  # đúng loại thẩm quyền ⇒ hòm việc gắn gói TQ-11


def test_giac_quan_hong_la_giac_quan_chet_khong_phai_on():
    import tu_de_xuat_viec as T

    def hong():
        raise OSError("mất sổ")
    truoc = len(T._GIAC_QUAN_CHET)
    assert T.giac_quan_khoa_nguyen_tac(hong) == []
    assert len(T._GIAC_QUAN_CHET) == truoc + 1 and "khoá nguyên tắc" in T._GIAC_QUAN_CHET[-1]
    del T._GIAC_QUAN_CHET[truoc:]


def test_hang_python_do_nguon_khong_do_pyc_cu(tmp_path):
    """CI #551: bộ nạp importlib dùng lại .pyc khi nguồn đổi cùng giây, cùng kích thước ⇒ KHOÁ giả. Tái hiện tất
    định: biên dịch .pyc, sửa nguồn giữ nguyên độ dài, trả mtime về như cũ — phép đo vẫn phải thấy hằng MỚI."""
    import importlib.util
    import os
    import py_compile

    p = tmp_path / "m.py"
    p.write_text('BLOCK = "khối A"\n', encoding="utf-8", newline="\n")
    st = p.stat()
    py_compile.compile(str(p), cfile=importlib.util.cache_from_source(str(p)), doraise=True,
                       invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
    p.write_text('BLOCK = "khối B"\n', encoding="utf-8", newline="\n")
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert K._hang_python(tmp_path, "m.py", "BLOCK") == "khối B"
    assert K._nap_mo_dun(p, "_knt_thu").BLOCK == "khối B"
