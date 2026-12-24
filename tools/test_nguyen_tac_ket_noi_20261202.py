"""Nguyên tắc chuẩn mực cho kết nối ngoài — EndNote · Obsidian (02/12/2026).

Bác sĩ 02/12/2026, nguyên văn: «Hãy xây dựng nguyên tắc chuẩn mực cho các kết nối Endnote,Obsidian ,đảm bảo sự tự động
tốt nhất và tuân theo các nguyên tắc của hệ thống». Chốt này đỏ khi: chốt khai không tồn tại / bị skip / chỉ nằm trong
bình luận hay chuỗi · mã BH vắng trong bảng · nguyên tắc ở §6.6 lệch sổ chốt · ô trống · ô CHƯA ĐẠT thiếu trường, sai
thẩm quyền hay đã CŨ (điều kiện thiếu đã được lấp) · công cụ ghi vào đâu đó. Mỗi test dưới đây là một ĐỘT BIẾN có thật.
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nguyen_tac_ket_noi as N  # noqa: E402

REPO = Path(__file__).resolve().parents[1]

TEST_MAU = '''
import pytest


def test_a():
    assert True


class TestLop:
    def test_b(self):
        assert True


@pytest.mark.skipif(False, reason="điều kiện thật, không phải bỏ chốt")
def test_skipif_hop_le():
    pass


@pytest.mark.skip(reason="bỏ")
def test_bi_skip():
    pass


@pytest.mark.xfail
def test_bi_xfail():
    pass


# def test_chi_o_binh_luan(): pass
CHUOI = "def test_chi_trong_chuoi(): pass"
'''

BANG_BH = '''TABLE = [
    ("BH1", "01/12", "mô tả", None),
    # ("BH9", "01/12", "chỉ nằm trong bình luận", None),
]
'''
TQ = {"danh_muc_tham_quyen": [{"ma": "TQ-09", "ten": "Cài đặt hệ thống"}, {"ma": "TQ-11", "ten": "Duyệt nguyên tắc"}]}
CHOT_TOT = ["tools/test_mau.py::test_a", "BH1"]


def _van(ma_ten: list[tuple[str, str]]) -> str:
    dong = "\n".join(f"- **{m} — {t}.** Nội dung nguyên tắc." for m, t in ma_ten)
    return f"# Tầng 2\n\n### 6.5 Khác\nabc\n\n### 6.6 Nguyên tắc kết nối\nGiới thiệu.\n{dong}\n\n## 7. Tầng cuộc gặp\nxyz\n"


def _so(ma: tuple[str, ...] = ("KN-01",), o: dict | None = None) -> dict:
    o = o if o is not None else {"chot": list(CHOT_TOT)}
    return {
        "ket_noi": {"endnote": {"ten": "EndNote"}, "obsidian": {"ten": "Obsidian"}},
        "ma_tran": {m: {"endnote": copy.deepcopy(o), "obsidian": copy.deepcopy(o)} for m in ma},
    }


def _dung(tmp: Path, van: str | None = None, so: dict | None = None, test_src: str = TEST_MAU, tq: dict | None = TQ) -> Path:
    goc = tmp / "repo"
    for d in (".claude/rules", "tools", "sync", "lich"):
        (goc / d).mkdir(parents=True, exist_ok=True)
    (goc / ".claude/rules/chung-cu-chi-tiet.md").write_text(van or _van([("KN-01", "Một")]), encoding="utf-8", newline="\n")
    (goc / "tools/test_mau.py").write_text(test_src, encoding="utf-8", newline="\n")
    (goc / "tools/chot_hoi_quy_bai_hoc.py").write_text(BANG_BH, encoding="utf-8", newline="\n")
    if tq is not None:
        (goc / "sync/nguyen-tac-duyet.json").write_text(json.dumps(tq), encoding="utf-8", newline="\n")
    (goc / "sync/nguyen-tac-ket-noi.json").write_text(json.dumps(so or _so()), encoding="utf-8", newline="\n")
    (goc / "lich/lich.json").write_text('{"tac_vu": []}', encoding="utf-8", newline="\n")
    return goc


def _o(kq: dict, ma: str = "KN-01", kn: str = "endnote") -> dict:
    return next(x for x in kq["o"] if x["ma"] == ma and x["ket_noi"] == kn)


# ───────────────────────────── sổ THẬT của hệ
def test_so_that_khong_do_phu_du_12_nguyen_tac_hai_ket_noi():
    kq = N.danh_gia(REPO)
    assert kq["loi"] == [], kq["loi"]
    assert sorted(kq["tieu_de"]) == [f"KN-{i:02d}" for i in range(1, 13)]
    assert len(kq["o"]) == 24 and all(x["trang_thai"] != N.DO for x in kq["o"])
    assert N.ma_thoat(kq) == 0


def test_o_chua_dat_cua_he_dung_su_that_khong_phai_cau_noi_suong():
    """Mọi ô 🟠 của sổ thật phải có việc chờ thuộc danh mục thẩm quyền VÀ điều kiện thiếu tự kiểm được."""
    kq = N.danh_gia(REPO)
    tq = N.ma_tham_quyen(REPO)
    assert tq, "không đọc được danh mục thẩm quyền"
    for x in kq["o"]:
        if x["trang_thai"] == N.CHUA_DAT:
            assert x["chua_dat"]["cho"] in tq and x["chua_dat"]["viec"] and x["chua_dat"]["ly_do"]


def test_hai_lan_chay_cung_ket_qua_tat_dinh():
    assert N.danh_gia(REPO) == N.danh_gia(REPO)


# ───────────────────────────── chốt phải CÓ THẬT
def test_mau_tot_la_dat(tmp_path):
    kq = N.danh_gia(_dung(tmp_path))
    assert kq["loi"] == [] and kq["dem"][N.DAT] == 2 and _o(kq)["trang_thai"] == N.DAT


@pytest.mark.parametrize("chot,mau_loi", [
    ("tools/test_mau.py::test_khong_co", "không có hàm"),
    ("tools/test_khong_tep.py::test_a", "thiếu tệp"),
    ("tools/test_mau.py::test_bi_skip", "skip"),
    ("tools/test_mau.py::test_bi_xfail", "xfail"),
    ("tools/test_mau.py::test_chi_o_binh_luan", "không có hàm"),
    ("tools/test_mau.py::test_chi_trong_chuoi", "không có hàm"),
    ("BH9", "không có trong bảng"),
    ("BH404", "không có trong bảng"),
    ("test_a", "sai khuôn"),
    ("tests/test_mau.py::test_a", "sai khuôn"),
    ("tools/test_mau.py", "sai khuôn"),
    ("", "sai khuôn"),
])
def test_chot_gia_la_do(tmp_path, chot, mau_loi):
    kq = N.danh_gia(_dung(tmp_path, so=_so(o={"chot": [chot]})))
    o = _o(kq)
    assert o["trang_thai"] == N.DO and any(mau_loi in x for x in o["loi"]), o["loi"]
    assert N.ma_thoat(kq) == 1


def test_ham_trong_lop_duoc_nhan_va_skipif_khong_bi_coi_la_bo_chot(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, so=_so(o={"chot": ["tools/test_mau.py::test_b", "tools/test_mau.py::test_skipif_hop_le"]})))
    assert kq["loi"] == [] and _o(kq)["trang_thai"] == N.DAT


def test_pytestmark_skip_ca_tep_la_chot_gia(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, test_src="import pytest\npytestmark = pytest.mark.skip\ndef test_a():\n    pass\n"))
    assert _o(kq)["trang_thai"] == N.DO and any("pytestmark" in x for x in _o(kq)["loi"])


# ── bỏ qua ĐỘNG (importorskip): ca thật 02/12/2026 — CI bản sao trần thiếu PyYAML làm 30 chốt Obsidian không chạy mà «xanh»
def test_importorskip_cap_mo_dun_la_chot_gia(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, test_src='import pytest\nyaml = pytest.importorskip("yaml")\ndef test_a():\n    pass\n'))
    o = _o(kq)
    assert o["trang_thai"] == N.DO and any("importorskip" in x and "mô-đun" in x for x in o["loi"]), o["loi"]
    assert N.ma_thoat(kq) == 1


def test_skip_cap_mo_dun_allow_module_level_la_chot_gia(tmp_path):
    src = 'import pytest\ntry:\n    import yaml\nexcept ImportError:\n    pytest.skip("thiếu", allow_module_level=True)\ndef test_a():\n    pass\n'
    o = _o(N.danh_gia(_dung(tmp_path, test_src=src)))
    assert o["trang_thai"] == N.DO and any("allow_module_level" in x for x in o["loi"]), o["loi"]


def test_importorskip_qua_ham_tro_giup_cua_chot_la_chot_gia(tmp_path):
    src = ('import pytest\n'
           'def doc():\n    return pytest.importorskip("yaml")\n'
           'def test_a():\n    doc()\n')
    o = _o(N.danh_gia(_dung(tmp_path, test_src=src)))
    assert o["trang_thai"] == N.DO and any("importorskip" in x and "`doc`" in x for x in o["loi"]), o["loi"]


def test_importorskip_qua_fixture_cua_chot_la_chot_gia(tmp_path):
    src = ('import pytest\n'
           '@pytest.fixture\ndef thu_vien():\n    return pytest.importorskip("yaml")\n'
           'def test_a(thu_vien):\n    assert thu_vien\n')
    o = _o(N.danh_gia(_dung(tmp_path, test_src=src)))
    assert o["trang_thai"] == N.DO and any("`thu_vien`" in x for x in o["loi"]), o["loi"]


def test_importorskip_qua_fixture_chi_xin_bang_tham_so_van_bi_bat(tmp_path):
    """Fixture chỉ được XIN qua tham số, thân bài không nhắc tên — đúng kiểu thật; đột biến «bỏ dò tham số» từng lọt."""
    src = ('import pytest\n'
           '@pytest.fixture\ndef thu_vien():\n    return pytest.importorskip("yaml")\n'
           'def test_a(thu_vien):\n    assert True\n')
    o = _o(N.danh_gia(_dung(tmp_path, test_src=src)))
    assert o["trang_thai"] == N.DO and any("`thu_vien`" in x for x in o["loi"]), o["loi"]


def test_ham_tro_giup_goi_vong_tron_khong_treo_va_van_ket_luan_dung(tmp_path):
    """Hai hàm trợ giúp gọi nhau vòng tròn: công cụ phải kết thúc (không lặp vô hạn) — sạch thì ✅, có importorskip thì 🔴."""
    sach = ('def a():\n    return b()\ndef b():\n    return a()\n'
            'def test_a():\n    a()\n')
    assert N.danh_gia(_dung(tmp_path / "s", test_src=sach))["loi"] == []
    ban = ('import pytest\ndef a():\n    return b()\ndef b():\n    pytest.importorskip("yaml")\n    return a()\n'
           'def test_a():\n    a()\n')
    o = _o(N.danh_gia(_dung(tmp_path / "b", test_src=ban)))
    assert o["trang_thai"] == N.DO and any("`b`" in x for x in o["loi"]), o["loi"]


def test_importorskip_bac_cau_hai_tang_van_bi_bat(tmp_path):
    src = ('import pytest\n'
           'def tang2():\n    return pytest.importorskip("yaml")\n'
           'def tang1():\n    return tang2()\n'
           'def test_a():\n    tang1()\n')
    o = _o(N.danh_gia(_dung(tmp_path, test_src=src)))
    assert o["trang_thai"] == N.DO and any("`tang2`" in x for x in o["loi"]), o["loi"]


def test_importorskip_cua_bai_khac_khong_lam_do_chot_sach(tmp_path):
    """Chỉ bài/hàm mà CHỐT thật sự dùng mới tính; bài kiểm RIÊNG cần gói tuỳ chọn trong cùng tệp thì chốt sạch vẫn ✅."""
    src = ('import pytest\n'
           'def test_a():\n    assert True\n'
           'def test_rieng_can_yaml():\n    pytest.importorskip("yaml")\n')
    kq = N.danh_gia(_dung(tmp_path, test_src=src))
    assert kq["loi"] == [] and _o(kq)["trang_thai"] == N.DAT


def test_chuoi_importorskip_trong_chuoi_hay_binh_luan_khong_tinh(tmp_path):
    src = 'import pytest\nCHUOI = "pytest.importorskip(\'yaml\')"\n# pytest.importorskip("yaml")\ndef test_a():\n    pass\n'
    assert N.danh_gia(_dung(tmp_path, test_src=src))["loi"] == []


def test_tep_test_loi_cu_phap_la_do_khong_vang(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, test_src="def test_a(:\n"))
    assert _o(kq)["trang_thai"] == N.DO and any("biên dịch" in x for x in _o(kq)["loi"])


def test_ma_bh_trong_binh_luan_khong_tinh():
    assert "BH1" in N.bang_bh(_dung_nhanh()) and "BH9" not in N.bang_bh(_dung_nhanh())


def _dung_nhanh() -> Path:
    import tempfile
    return _dung(Path(tempfile.mkdtemp(prefix="nkn_")))


# ───────────────────────────── §6.6 ↔ sổ
def test_nguyen_tac_o_van_ban_thieu_trong_so_la_do(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, van=_van([("KN-01", "Một"), ("KN-02", "Hai")])))
    assert any("KN-02" in x and "THIẾU trong sổ" in x for x in kq["loi"]) and N.ma_thoat(kq) == 1


def test_chot_mo_coi_khong_co_o_van_ban_la_do(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, so=_so(ma=("KN-01", "KN-02"))))
    assert any("KN-02" in x and "KHÔNG có ở §6.6" in x for x in kq["loi"])


def test_ma_lap_o_van_ban_la_do(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, van=_van([("KN-01", "Một"), ("KN-01", "Một nữa")])))
    assert any("hơn một lần" in x for x in kq["loi"])


def test_van_ban_khong_co_nguyen_tac_nao_la_do(tmp_path):
    goc = _dung(tmp_path, van="### 6.6 Trống\nchỉ có chữ\n\n## 7. Sau\n")
    kq = N.danh_gia(goc)
    assert any("không có nguyên tắc nào" in x for x in kq["loi"])


def test_muc_6_6_vang_hay_so_hong_la_khong_doc_duoc_ma_2(tmp_path, capsys):
    goc = _dung(tmp_path, van="# Chỉ có tầng 2\n## 7. Sau\n")
    with pytest.raises(N.KhongDocDuoc):
        N.danh_gia(goc)
    assert N.main(["--goc", str(goc)]) == 2
    goc2 = _dung(tmp_path / "b")
    (goc2 / "sync/nguyen-tac-ket-noi.json").write_text("{hỏng", encoding="utf-8")
    assert N.main(["--goc", str(goc2)]) == 2 and "KHÔNG ĐỌC ĐƯỢC" in capsys.readouterr().out


def test_muc_6_6_o_cuoi_tep_khong_co_muc_7_van_doc_duoc(tmp_path):
    goc = _dung(tmp_path, van="### 6.6 Cuối tệp\n- **KN-01 — Một.** x\n")
    assert N.danh_gia(goc)["tieu_de"] == {"KN-01": "Một"}


# ───────────────────────────── ô trống / khai báo
def test_o_trong_la_do(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, so=_so(o={})))
    assert _o(kq)["trang_thai"] == N.DO and any("TRỐNG" in x for x in _o(kq)["loi"])


def test_thieu_mot_ket_noi_trong_hang_la_do(tmp_path):
    so = _so()
    del so["ma_tran"]["KN-01"]["obsidian"]
    kq = N.danh_gia(_dung(tmp_path, so=so))
    assert _o(kq, kn="obsidian")["trang_thai"] == N.DO and _o(kq)["trang_thai"] == N.DAT


def test_ket_noi_la_trong_so_la_do(tmp_path):
    so = _so()
    so["ma_tran"]["KN-01"]["zotero"] = {"chot": list(CHOT_TOT)}
    assert any("kết nối lạ" in x for x in N.danh_gia(_dung(tmp_path, so=so))["loi"])


def test_thieu_khai_bao_ket_noi_la_do(tmp_path):
    so = _so()
    del so["ket_noi"]["obsidian"]
    assert any("thiếu khai báo kết nối `obsidian`" in x for x in N.danh_gia(_dung(tmp_path, so=so))["loi"])


def test_khong_ap_dung_can_ly_do_va_khong_can_chot(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, so=_so(o={"khong_ap_dung": "kết nối này không có phần ghi"})))
    assert kq["loi"] == [] and _o(kq)["trang_thai"] == N.KHONG_AP_DUNG
    kq2 = N.danh_gia(_dung(tmp_path / "b", so=_so(o={"khong_ap_dung": "  "})))
    assert _o(kq2)["trang_thai"] == N.DO


# ───────────────────────────── CHƯA ĐẠT: chỉ khi trung thực và tự kiểm được
CHUA_DAT_TOT = {
    "chot": ["tools/test_mau.py::test_a"],
    "chua_dat": {"ly_do": "thiếu đường làm mới ngoài phiên", "cho": "TQ-09", "viec": "tác vụ lịch nền",
                 "con_thieu": {"khong_co_chuoi": "xuat_obsidian", "trong": ["lich"]}},
}


def test_chua_dat_hop_le_la_cam_khong_do_va_khong_tinh_dat(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, so=_so(o=CHUA_DAT_TOT)))
    assert kq["loi"] == [] and _o(kq)["trang_thai"] == N.CHUA_DAT
    assert kq["dem"][N.CHUA_DAT] == 2 and kq["dem"][N.DAT] == 0 and N.ma_thoat(kq) == 0


@pytest.mark.parametrize("bo", ["ly_do", "cho", "viec", "con_thieu"])
def test_chua_dat_thieu_truong_la_do(tmp_path, bo):
    o = copy.deepcopy(CHUA_DAT_TOT)
    del o["chua_dat"][bo]
    kq = N.danh_gia(_dung(tmp_path, so=_so(o=o)))
    assert _o(kq)["trang_thai"] == N.DO and N.ma_thoat(kq) == 1


def test_chua_dat_viec_cho_ngoai_danh_muc_tham_quyen_la_do(tmp_path):
    o = copy.deepcopy(CHUA_DAT_TOT)
    o["chua_dat"]["cho"] = "TQ-99"
    kq = N.danh_gia(_dung(tmp_path, so=_so(o=o)))
    assert any("không thuộc danh mục thẩm quyền" in x for x in _o(kq)["loi"])


def test_chua_dat_khong_doc_duoc_danh_muc_thi_do_khong_im_lang(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, so=_so(o=CHUA_DAT_TOT), tq=None))
    assert _o(kq)["trang_thai"] == N.DO and any("danh mục thẩm quyền" in x for x in _o(kq)["loi"])


def test_chua_dat_khang_dinh_cu_khi_dieu_kien_thieu_da_duoc_lap(tmp_path):
    """Bác sĩ duyệt tác vụ lịch nền ⇒ chuỗi xuất hiện ⇒ ô khai «chưa đạt» thành khẳng định CŨ ⇒ ĐỎ."""
    goc = _dung(tmp_path, so=_so(o=CHUA_DAT_TOT))
    assert _o(N.danh_gia(goc))["trang_thai"] == N.CHUA_DAT
    (goc / "lich/lich.json").write_text('{"tac_vu": [{"lenh": "python3 tools/xuat_obsidian.py --kiem"}]}', encoding="utf-8")
    o = _o(N.danh_gia(goc))
    assert o["trang_thai"] == N.DO and any("đã CŨ" in x for x in o["loi"])


def test_chua_dat_duong_dan_dieu_kien_khong_do_duoc_la_do(tmp_path):
    o = copy.deepcopy(CHUA_DAT_TOT)
    o["chua_dat"]["con_thieu"]["trong"] = ["thu_muc_doi_ten"]
    kq = N.danh_gia(_dung(tmp_path, so=_so(o=o)))
    assert _o(kq)["trang_thai"] == N.DO and any("không đo được" in x for x in _o(kq)["loi"])


def test_chua_dat_do_ca_thu_muc_de_quy_va_chi_tep_van_ban(tmp_path):
    goc = _dung(tmp_path, so=_so(o=CHUA_DAT_TOT))
    (goc / "lich/sau").mkdir()
    (goc / "lich/sau/anh.png").write_bytes(b"xuat_obsidian")
    assert _o(N.danh_gia(goc))["trang_thai"] == N.CHUA_DAT, "tệp nhị phân không được tính là điều kiện đã lấp"
    (goc / "lich/sau/SKILL.md").write_text("chạy xuat_obsidian mỗi 6 giờ", encoding="utf-8")
    assert _o(N.danh_gia(goc))["trang_thai"] == N.DO


# ───────────────────────────── CHƯA ĐO
def test_chua_do_la_cham_khong_xanh_va_phai_co_ly_do(tmp_path):
    kq = N.danh_gia(_dung(tmp_path, so=_so(o={"chot": list(CHOT_TOT), "chua_do": "Windows chưa đo"})))
    assert _o(kq)["trang_thai"] == N.CHUA_DO and _o(kq)["chua_do"] == "Windows chưa đo"
    assert kq["dem"][N.DAT] == 0 and N.ma_thoat(kq) == 0
    kq2 = N.danh_gia(_dung(tmp_path / "b", so=_so(o={"chot": list(CHOT_TOT), "chua_do": ""})))
    assert _o(kq2)["trang_thai"] == N.DO


def test_chua_dat_thang_chua_do_khi_co_ca_hai(tmp_path):
    o = copy.deepcopy(CHUA_DAT_TOT)
    o["chua_do"] = "Windows chưa đo"
    assert _o(N.danh_gia(_dung(tmp_path, so=_so(o=o))))["trang_thai"] == N.CHUA_DAT


# ───────────────────────────── giao diện dòng lệnh
def test_main_ma_thoat_va_ma_tran_va_tra(tmp_path, capsys):
    goc = _dung(tmp_path)
    assert N.main(["--goc", str(goc)]) == 0
    assert N.main(["ma-tran", "--goc", str(goc)]) == 0 and "KN-01" in capsys.readouterr().out
    assert N.main(["tra", "KN-01", "--goc", str(goc)]) == 0
    ra = capsys.readouterr().out
    assert "Nội dung nguyên tắc" in ra and "tools/test_mau.py::test_a" in ra
    assert N.main(["tra", "KN-77", "--goc", str(goc)]) == 2
    assert N.main(["tra", "--goc", str(goc)]) == 2
    goc2 = _dung(tmp_path / "b", so=_so(o={"chot": ["BH9"]}))
    assert N.main(["--goc", str(goc2)]) == 1 and "ĐỎ" in capsys.readouterr().out


def test_main_json_hop_le(tmp_path, capsys):
    goc = _dung(tmp_path)
    assert N.main(["kiem", "--json", "--goc", str(goc)]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["dem"]["nguyen_tac"] == 1 and d["chay"] is None


def test_in_nhac_cham_khong_phai_dat_va_nhac_bac_si_kiem_chung(tmp_path, capsys):
    goc = _dung(tmp_path, so=_so(o=CHUA_DAT_TOT))
    N.main(["--goc", str(goc)])
    ra = capsys.readouterr().out
    assert "🟠 KN-01/endnote" in ra and "TQ-09" in ra and "KHÔNG phải đã đạt chuẩn" in ra and "Cần bác sĩ kiểm chứng" in ra


def test_cong_cu_chi_doc_khong_ghi_gi(tmp_path):
    goc = _dung(tmp_path, so=_so(o=CHUA_DAT_TOT))

    def anh_chup():
        return {str(p.relative_to(goc)): p.read_bytes() for p in goc.rglob("*") if p.is_file()}
    truoc = anh_chup()
    N.danh_gia(goc)
    N.main(["ma-tran", "--goc", str(goc)])
    N.main(["tra", "KN-01", "--goc", str(goc)])
    assert anh_chup() == truoc


# ───────────────────────────── chạy thật các chốt pytest (`--chay`)
class _Kq:
    def __init__(self, rc: int, out: str = "2 passed in 0.1s") -> None:
        self.returncode, self.stdout, self.stderr = rc, out, ""


def test_chay_khong_dung_duoc_pytest_la_ma_3_khong_phai_dat(tmp_path, monkeypatch):
    goc = _dung(tmp_path)
    monkeypatch.setattr(N, "python_co_pytest", lambda: None)
    ma, ghi = N.chay_chot_test(N.danh_gia(goc), goc)
    assert ma == 3 and "KHÔNG đo được" in ghi
    assert N.main(["--chay", "--goc", str(goc)]) == 3


def test_chay_goi_dung_lenh_khong_de_bytecode_trong_cay_onedrive(tmp_path, monkeypatch):
    goc = _dung(tmp_path)
    # môi trường kín: biến kế thừa từ lệnh chạy pytest sẽ che mất việc công cụ quên tự đặt (đột biến «bỏ cách ly» từng lọt)
    monkeypatch.delenv("PYTHONPYCACHEPREFIX", raising=False)
    monkeypatch.delenv("PYTHONDONTWRITEBYTECODE", raising=False)
    monkeypatch.setattr(N, "python_co_pytest", lambda: "/py")
    goi: dict = {}

    def gia(lenh, **kw):
        goi["lenh"], goi["env"], goi["cwd"] = lenh, kw["env"], kw["cwd"]
        return _Kq(0)
    monkeypatch.setattr(N.subprocess, "run", gia)
    ma, ghi = N.chay_chot_test(N.danh_gia(goc), goc)
    assert ma == 0 and goi["lenh"][:5] == ["/py", "-B", "-m", "pytest", "-q"]
    assert "tools/test_mau.py::test_a" in goi["lenh"] and "BH1" not in goi["lenh"], "BH không chạy bằng pytest"
    assert goi["env"]["PYTHONPYCACHEPREFIX"] and goi["env"]["PYTHONDONTWRITEBYTECODE"] == "1" and goi["cwd"] == str(goc)


def test_chay_goi_pytest_kem_rs_de_thay_chot_bi_bo_qua(tmp_path, monkeypatch):
    goc = _dung(tmp_path)
    monkeypatch.setattr(N, "python_co_pytest", lambda: "/py")
    goi: dict = {}
    monkeypatch.setattr(N.subprocess, "run", lambda lenh, **kw: goi.update(lenh=lenh) or _Kq(0))
    N.chay_chot_test(N.danh_gia(goc), goc)
    assert "-rs" in goi["lenh"]


def test_chay_chot_bi_bo_qua_la_ma_1_khong_phai_dat(tmp_path, monkeypatch):
    """pytest thoát 0 khi chỉ có `skipped` — nhưng chốt không chạy thì KHÔNG đo được, không được báo xanh."""
    goc = _dung(tmp_path)
    monkeypatch.setattr(N, "python_co_pytest", lambda: "/py")
    out = "SKIPPED [1] tools/test_mau.py:3: could not import 'yaml': No module named 'yaml'\n1 passed, 1 skipped in 0.1s"
    monkeypatch.setattr(N.subprocess, "run", lambda lenh, **kw: _Kq(0, out))
    ma, ghi = N.chay_chot_test(N.danh_gia(goc), goc)
    assert ma == 1 and "BỎ QUA" in ghi and "could not import 'yaml'" in ghi and "KHÔNG phải đạt" in ghi
    assert N.main(["--chay", "--goc", str(goc)]) == 1


def test_chay_khong_bo_qua_thi_van_xanh_ma_0(tmp_path, monkeypatch):
    goc = _dung(tmp_path)
    monkeypatch.setattr(N, "python_co_pytest", lambda: "/py")
    monkeypatch.setattr(N.subprocess, "run", lambda lenh, **kw: _Kq(0, "2 passed in 0.1s"))
    assert N.chay_chot_test(N.danh_gia(goc), goc)[0] == 0


def test_chia_lo_giu_du_nodeid_va_khong_vuot_tran():
    ids = [f"tools/test_mau_{i:03d}.py::test_{'x' * (i % 90)}" for i in range(700)]
    lo = N.chia_lo_nodeid(ids, 2_000)
    assert [n for phan in lo for n in phan] == ids, "chia lô không được mất hay đảo chốt"
    assert len(lo) > 1 and all(phan for phan in lo)
    assert all(len(subprocess.list2cmdline(phan)) <= 2_000 for phan in lo)
    assert all(len(subprocess.list2cmdline([*a, b[0]])) + 1 > 2_000 for a, b in zip(lo, lo[1:])), "mỗi lô phải đầy, đừng mở lô thừa"
    dai = "tools/test_mau.py::test_" + "y" * 5_000
    assert N.chia_lo_nodeid([dai, "a::b"], 2_000) == [[dai], ["a::b"]], "một nodeid quá dài vẫn phải được chạy, không bị bỏ"


def test_dong_lenh_that_cua_so_chot_vua_gioi_han_windows():
    """24/12/2026: sổ chốt dài thêm 14 phép thử, CI Windows báo WinError 206 vì dòng lệnh vượt 32.767 ký tự."""
    ids = sorted({c for x in N.danh_gia(REPO)["o"] for c in x.get("chot", []) if N._CHOT_TEST.match(c)})
    dau = [r"C:\hostedtoolcache\windows\Python\3.12.10\x64\python.exe", "-B", "-m", "pytest", "-q", "-rs", "-p", "no:cacheprovider"]
    assert ids and all(len(subprocess.list2cmdline([*dau, *phan])) < 32_000 for phan in N.chia_lo_nodeid(ids))


def test_hai_lo_cung_bo_qua_thi_neu_du_ca_hai(tmp_path, monkeypatch):
    goc = _dung(tmp_path)
    monkeypatch.setattr(N, "python_co_pytest", lambda: "/py")
    monkeypatch.setattr(N, "chia_lo_nodeid", lambda ids: [["a::b"], ["c::d"]])
    hang = [_Kq(0, f"SKIPPED [1] {t}.py:3: thiếu yaml\n1 skipped in 0.1s") for t in ("a", "c")]
    monkeypatch.setattr(N.subprocess, "run", lambda lenh, **kw: hang.pop(0))
    ma, ghi = N.chay_chot_test(N.danh_gia(goc), goc)
    assert ma == 1 and "a.py:3" in ghi and "c.py:3" in ghi


@pytest.mark.parametrize("ket_qua_dau", ["do", "bo_qua"])
def test_lo_dau_hong_thi_ca_luot_hong_du_lo_sau_xanh(tmp_path, monkeypatch, ket_qua_dau):
    goc = _dung(tmp_path)
    monkeypatch.setattr(N, "python_co_pytest", lambda: "/py")
    monkeypatch.setattr(N, "chia_lo_nodeid", lambda ids: [["a::b"], ["c::d"]])
    dau = _Kq(1, "FAILED a::b\n1 failed in 0.1s") if ket_qua_dau == "do" else _Kq(0, "SKIPPED [1] a.py:3: thiếu yaml\n1 skipped in 0.1s")
    hang = [dau, _Kq(0, "1 passed in 0.1s")]
    monkeypatch.setattr(N.subprocess, "run", lambda lenh, **kw: hang.pop(0))
    ma, ghi = N.chay_chot_test(N.danh_gia(goc), goc)
    assert ma == 1 and not hang, "mọi lô đều phải chạy, lô xanh sau không được che lô hỏng trước"
    assert ("1 failed" if ket_qua_dau == "do" else "thiếu yaml") in ghi


def test_chay_ep_thong_dich_vien_khi_co_tham_so_py(tmp_path, monkeypatch):
    goc = _dung(tmp_path)
    monkeypatch.setattr(N, "python_co_pytest", lambda: pytest.fail("không được tự dò khi đã ép py"))
    goi: dict = {}
    monkeypatch.setattr(N.subprocess, "run", lambda lenh, **kw: goi.update(lenh=lenh) or _Kq(0))
    assert N.chay_chot_test(N.danh_gia(goc), goc, py="/py-ep")[0] == 0 and goi["lenh"][0] == "/py-ep"


def test_chay_test_do_thi_ma_1(tmp_path, monkeypatch):
    goc = _dung(tmp_path)
    monkeypatch.setattr(N, "python_co_pytest", lambda: "/py")
    monkeypatch.setattr(N.subprocess, "run", lambda lenh, **kw: _Kq(1, "FAILED tools/test_mau.py::test_a\n1 failed in 0.1s"))
    ma, ghi = N.chay_chot_test(N.danh_gia(goc), goc)
    assert ma == 1 and "failed" in ghi
    assert N.main(["--chay", "--goc", str(goc)]) == 1


def test_chay_khong_che_do_cua_loi_tinh(tmp_path, monkeypatch):
    """Có 🔴 tĩnh thì `--chay` xanh cũng không kéo mã thoát về 0."""
    goc = _dung(tmp_path, so=_so(o={"chot": ["BH9"]}))
    monkeypatch.setattr(N, "python_co_pytest", lambda: "/py")
    monkeypatch.setattr(N.subprocess, "run", lambda lenh, **kw: _Kq(0))
    assert N.main(["--chay", "--goc", str(goc)]) == 1


# ───────────────────────────── nối khoá nguyên tắc (KN-12) và chốt căn chỉnh
def test_bo_ket_noi_nam_trong_so_khoa_va_tro_dung_muc_6_6():
    """KNT-07 phải có trong sổ khoá, trỏ ĐÚNG §6.6 của tầng 2 — bác sĩ duyệt khoá thì đổi chữ §6.6 làm khoá đỏ."""
    import khoa_nguyen_tac as K
    d = K.nap()
    bo = next((b for b in d["bo"] if b["ma"] == "KNT-07"), None)
    assert bo is not None, "chưa có bộ KNT-07 trong sync/khoa-nguyen-tac.json"
    assert bo["loai"] == "khoi" and bo["tep"] == ".claude/rules/chung-cu-chi-tiet.md"
    assert bo["tu"].startswith("### 6.6 ") and bo["den"].startswith("## 7. ")
    noi_dung, loi = K.noi_dung_bo(bo, REPO)
    assert not loi and noi_dung and "KN-01" in noi_dung and "KN-12" in noi_dung
    assert "## 7." not in noi_dung.split("\n", 1)[1], "khối khoá lấn sang mục 7"


def test_chot_can_chinh_goi_bo_ket_noi_va_do_khi_so_hong():
    import verify_claude_code_repo_alignment as V
    kq = V.check_nguyen_tac_ket_noi()
    assert kq["name"] == "nguyen_tac_ket_noi" and kq["status"] == "PASS", kq
    assert kq["dem"]["nguyen_tac"] == 12


def test_chot_can_chinh_duoc_noi_vao_luot_kiem():
    """Công cụ không ai gọi thì không tồn tại: `run_verification` (pre-commit + CI) phải THẬT SỰ gọi chốt này."""
    import verify_claude_code_repo_alignment as V
    assert any(c["name"] == "nguyen_tac_ket_noi" for c in V.run_verification()["checks"])


def test_chot_can_chinh_do_khi_chot_khai_khong_ton_tai(tmp_path):
    import verify_claude_code_repo_alignment as V
    goc = _dung(tmp_path, so=_so(o={"chot": ["BH9"]}))
    kq = V.check_nguyen_tac_ket_noi(goc=goc)
    assert kq["status"] == "FAIL" and any("BH9" in e for e in kq["errors"])


def test_chot_can_chinh_khong_do_khi_chi_con_o_cham(tmp_path):
    import verify_claude_code_repo_alignment as V
    kq = V.check_nguyen_tac_ket_noi(goc=_dung(tmp_path, so=_so(o=CHUA_DAT_TOT)))
    assert kq["status"] == "PASS" and any("CHƯA ĐẠT" in g for g in kq["ghi_chu"]), "🟠 phải được NÓI RA, không im lặng"


def test_chot_can_chinh_do_khi_khong_doc_duoc_so(tmp_path):
    import verify_claude_code_repo_alignment as V
    goc = _dung(tmp_path)
    (goc / "sync/nguyen-tac-ket-noi.json").write_text("{hỏng", encoding="utf-8")
    kq = V.check_nguyen_tac_ket_noi(goc=goc)
    assert kq["status"] == "FAIL" and kq["errors"]


# ───────────────────────────── bài trông chừng MÔI TRƯỜNG ĐANG CHẠY (CI hay máy bác sĩ)
def test_chot_that_cua_he_khong_bi_bo_qua_tren_moi_truong_dang_chay():
    """Chạy THẬT mọi chốt pytest của sổ bằng CHÍNH thông dịch viên đang chạy bộ test — trên CI là môi trường bản sao trần
    (không PyYAML/python-docx…). Chốt nào bị bỏ qua thì đỏ ngay: ca 02/12/2026 cả tệp Obsidian bị bỏ qua trên cả 3 môi
    trường CI mà không ai thấy vì «skipped» không làm CI đỏ. KHÔNG được khai bài này vào sổ chốt (sẽ tự gọi lại chính nó)."""
    kq = N.danh_gia(REPO)
    assert kq["loi"] == [], kq["loi"]
    ma, ghi = N.chay_chot_test(kq, REPO, py=sys.executable)
    assert ma == 0, ghi

