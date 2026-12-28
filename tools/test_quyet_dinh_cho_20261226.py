"""Quyết định chờ bác sĩ phải hiện ở hòm việc, đúng thứ tự (26/12/2026).

Ba lỗi đo được trên bảng thật 26/12/2026:
  1. «chủ nhiệm xác nhận lại G1» của một đề tài sắp nộp Hội đồng bị dán «[NTD-01 ngoài danh mục thẩm quyền — hệ làm]», xếp thứ
     49/52: giác quan governor sinh dòng 👤 mà không khai mã thẩm quyền, `phan_loai` dò chữ không ra. Dò tĩnh cả bộ công cụ: 16 chỗ
     khác cùng lỗi, trong đó có «tài liệu tham khảo của đề tài bị rút bài»;
  2. năm quyết định đã soạn đủ gói trong `audit/` không hiện ở dòng nào — không cảm biến nào đo một câu hỏi nằm trong tệp .md;
  3. bảng mời nộp hồ sơ G2 và ký G4 của một đề tài còn điểm sửa phải quyết TRƯỚC khi nộp.

Fixture giả, ngoại tuyến; không đọc sổ thật, không chứa nội dung đề tài thật. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ast
import datetime as dt
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import nguyen_tac_duyet as N  # noqa: E402
import quyet_dinh_cho as Q  # noqa: E402

C1A, BTM = N.BI_DANH_DE_TAI["C1a"], N.BI_DANH_DE_TAI["BTM"]
HOM_NAY = dt.date(2026, 12, 26)
BAY_GIO = dt.datetime(2026, 12, 7, 9, 0, tzinfo=dt.timezone.utc)


@pytest.fixture
def tdx():
    sp = importlib.util.spec_from_file_location("_tdx_quyet_dinh_cho", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_quyet_dinh_cho"] = m
    sp.loader.exec_module(m)
    m._GIAC_QUAN_CHET.clear()
    m._CHUA_DO.clear()
    return m


def _muc(ma="GL-01", **kw) -> dict:
    m = {"ma": ma, "de_tai": BTM, "cau_hoi": "Câu hỏi giả lập: chọn phương án nào?", "tham_quyen": "TQ-04",
         "goi": "audit/GOI-GIA-LAP.md", "khuyen_nghi": "phương án một", "lenh_ghi": "máy áp phương án đã chọn rồi kiểm lại"}
    m.update(kw)
    return m


def _so(tmp_path: Path, *muc) -> Path:
    tep = tmp_path / "state" / "quyet-dinh-cho.json"
    Q.ghi(list(muc), tep)
    return tep


def _luot(ma: str, **st) -> dict:
    dt_ = {"study": ma, "vo_khoa": [], "viec_he": [], "cho_nguoi": [], "goi_ky": [], "khong_do": [], "cong_chan_bao": [], **st}
    return {"schema": "ebm.governor_luot/1", "luc": "2026-12-06T11:40:00+00:00", "de_tai": [dt_], "khong_do_chung": [],
            "viec_he_chung": []}


def _mea(tmp_path: Path, kq: dict) -> Path:
    goc = tmp_path / "mea"
    (goc / "state" / "governor").mkdir(parents=True)
    (goc / "state" / "governor" / "luot-gan-nhat.json").write_text(json.dumps(kq, ensure_ascii=False), encoding="utf-8")
    return goc


# ───────────────────────── 1. dòng governor «chờ người» khai đúng thẩm quyền, đúng ưu tiên ─────────────────────────
G1_XN = {"nguon": "hoi_dong_cong", "mo_ta": "G1 G1-HUMAN-08: Có vai trò, thời điểm rà phương pháp và xác nhận gắn đúng nội dung",
         "lenh": "python3 tools/xac_nhan_lai_cong.py --study x --gate G1", "vai": "PI"}
CT_CHO = {"nguon": "nhat_quan_xuyen_cong", "mo_ta": "cần xem: ma trận MT: ma trận đạt; còn cảnh báo MT-08 ×2 (MT-08 = công thức "
          "biến phái sinh chờ thống kê viên/PI duyệt)", "lenh": "python3 tools/nhat_quan_xuyen_cong.py --study x"}


@pytest.mark.parametrize("muc, mong", [
    (G1_XN, "TQ-01"),
    ({"nguon": "hoi_dong_cong", "mo_ta": "G2 G2-HUMAN-01: phê duyệt đạo đức"}, "TQ-02"),
    ({"nguon": "hoi_dong_cong", "mo_ta": "G10 G10-HUMAN-02: PI khoá gói"}, "TQ-02"),
    ({"nguon": "hoi_dong_cong", "mo_ta": "không nêu cổng"}, None),
    ({"nguon": "nhat_quan_xuyen_cong", "mo_ta": "lech_mem: Kết cục chính: lệch", "vai": "PI"}, "TQ-01"),
    (CT_CHO, None),
    ({"nguon": "rut_bai_sau_phat_hanh", "mo_ta": "gói G10 ĐÃ PHÁT HÀNH có trích dẫn bị rút", "vai": "PI"}, "TQ-06"),
    ({"nguon": "ma_tran_8nt", "mo_ta": "triệu tập Hội đồng Khoa học máy (Batch API, tính phí)", "vai": "PI"}, "TQ-08"),
    ({"nguon": "nguon_moi", "mo_ta": "x"}, None),
    ({"nguon": "hoi_dong_cong", "mo_ta": "G1 x", "tham_quyen": ["TQ-05"]}, "TQ-05"),
    ({"nguon": "hoi_dong_cong", "mo_ta": "G1 x", "tham_quyen": "TQ-05"}, "TQ-05"),
])
def test_tham_quyen_theo_nguon_cua_phep_do(tdx, muc, mong):
    assert tdx.tham_quyen_muc_governor(muc) == mong


def test_xac_nhan_g1_la_viec_bac_si_uu_tien_1_moi_tham_quyen_mot_dong(tmp_path, tdx):
    """Đúng ca 26/12/2026: hai mục chờ người thuộc hai loại thẩm quyền ⇒ hai dòng, cả hai qua `chuan_hoa` vẫn là 👤."""
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, _luot(BTM, cho_nguoi=[G1_XN, CT_CHO])), bay_gio=BAY_GIO)
    assert [(v[0], v[1]) for v in viec] == [(1, "👤"), (3, "👤")]
    assert viec[0][4] == {"tham_quyen": ["TQ-01"]} and "1 việc chờ người có thẩm quyền (PI) — đầu tiên: G1 G1-HUMAN-08" in viec[0][2]
    assert viec[0][3] == G1_XN["lenh"] and len(viec[1]) == 4 and "công thức" in viec[1][2]
    ra, bc = N.chuan_hoa(viec, hom_nay=HOM_NAY, goc_mea=tmp_path / "mea", chay=lambda ds: (1, ""))
    assert bc["ngoai_danh_muc"] == [] and [r[4]["loai"] for r in ra if r[1] == "👤"] == ["TQ-01", "TQ-04"]


def test_goi_da_phat_hanh_trich_bai_bi_rut_la_uu_tien_an_toan(tmp_path, tdx):
    muc = {"nguon": "rut_bai_sau_phat_hanh", "mo_ta": "gói G10 ĐÃ PHÁT HÀNH có trích dẫn bị rút/bày tỏ quan ngại — 1 bài", "vai": "PI"}
    viec = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, _luot(BTM, cho_nguoi=[CT_CHO, muc])), bay_gio=BAY_GIO)
    assert sorted((v[0], v[1]) for v in viec) == [(0, "👤"), (3, "👤")]


def test_bo_cong_cung_khop_doctrine(tdx):
    """CLAUDE.md §1 kê sáu cổng cứng (chốt `verify_hard_gate_count_consistency` so doctrine với gate_contract của repo y khoa)."""
    m = re.search(r"dừng ở 6 cổng cứng \((.*?)\) \+ nơi cần", (HERE.parent / "CLAUDE.md").read_text(encoding="utf-8"), re.S)
    assert m and set(re.findall(r"G(?:10|\d)\b", m.group(1))) == tdx.CONG_CUNG_NGHIEN_CUU


# ───────────────────────── phòng tái diễn: mọi dòng 👤 viết trong mã phải thuộc danh mục ─────────────────────────
def _chu(nut: ast.AST) -> str:
    return " ".join(x.value for x in ast.walk(nut) if isinstance(x, ast.Constant) and isinstance(x.value, str))


def _dong_bac_si(goc: Path):
    """(vị trí, chữ cố định của mô tả, chữ cố định của lệnh, mã khai | None) của mọi bộ (ưu tiên, "👤", mô tả, lệnh, …) trong tools/."""
    for p in sorted(goc.glob("*.py")):
        if p.name.startswith("test_"):
            continue
        for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if not (isinstance(n, ast.Tuple) and len(n.elts) >= 4 and isinstance(n.elts[1], ast.Constant) and n.elts[1].value == "👤"):
                continue
            khai = None
            if len(n.elts) > 4:
                khai = re.findall(r"TQ-\d\d", _chu(n.elts[4])) or "động"      # `*_khai_bao_nguon(x)`, biến: nguồn khai lúc chạy
            elif isinstance(n.elts[2], ast.Name) and isinstance(n.elts[3], ast.Name):
                khai = "bọc"                                                  # main() bọc nhãn cho dòng giác quan đã sinh sẵn
            yield f"{p.name}:{n.lineno}", _chu(n.elts[2]), _chu(n.elts[3]), khai


def test_moi_dong_bac_si_trong_ma_thuoc_danh_muc_tham_quyen():
    """Dòng 👤 không khai mã và chữ không khớp danh mục ⇒ `chuan_hoa` dán «hệ làm», bác sĩ không bao giờ thấy. Dòng mới phải khai
    `{"tham_quyen": ["TQ-xx"]}` ở phần tử thứ 5, hoặc không phải việc của bác sĩ thì ghi 🤖/🛎."""
    ds = list(_dong_bac_si(HERE))
    assert len(ds) > 60, "phép dò không thấy dòng nào — hỏng phép thử"
    danh_muc = set(N._ten_tq())
    sai = [f"{o}: «{mo_ta[:90]}»" for o, mo_ta, lenh, khai in ds
           if (khai is None and N.phan_loai(mo_ta, lenh) is None) or (isinstance(khai, list) and not (len(khai) == 1 and khai[0] in danh_muc))]
    assert sai == []


def test_phep_do_tinh_bat_duoc_dong_quen_khai(tmp_path):
    (tmp_path / "gia.py").write_text('ra = [(1, "👤", f"{n} việc giả lập không có từ khoá nào", "lenh")]\n'
                                     'rb = [(1, "👤", "việc giả lập", "lenh", {"tham_quyen": ["TQ-04"]})]\n'
                                     'rc = [(1, "🤖", "việc giả lập", "lenh")]\n', encoding="utf-8")
    ds = list(_dong_bac_si(tmp_path))
    assert [(x[0], x[3]) for x in ds] == [("gia.py:1", None), ("gia.py:2", ["TQ-04"])] and N.phan_loai(ds[0][1], ds[0][2]) is None


# ───────────────────────── 2. sổ quyết định: khuôn, đọc, thứ tự, ưu tiên ─────────────────────────
@pytest.mark.parametrize("doi, chu", [
    ({"ma": "chữ thường"}, "mã"),
    ({"tham_quyen": "TQ-99"}, "ngoài danh mục"),
    ({"cau_hoi": "Không phải câu hỏi."}, "câu hỏi"),
    ({"cau_hoi": "English only?"}, "câu hỏi"),
    ({"cau_hoi": "Đồng ý " + "rất dài " * 60 + "?"}, "câu hỏi"),
    ({"truoc_cong": "G11"}, "truoc_cong"),
    ({"cham_khau": []}, "cham_khau"),
    ({"cham_khau": ["G1", "SAP"]}, "cham_khau"),
    ({"de_tai": "he-thong", "truoc_cong": "G2"}, "không gắn cổng"),
    ({"han": "31/12/2026"}, "hạn"),
    ({"lua_chon": ["Đồng ý", "Hoãn"]}, "lựa chọn"),
    ({"lua_chon": "Đồng ý, hoãn, không"}, "lựa chọn"),
    ({"trang_thai": "xong"}, "trạng thái"),
    ({"trang_thai": "da_quyet"}, "nguyên văn"),
    ({"trang_thai": "da_quyet", "quyet": {"loi": "  "}}, "nguyên văn"),
    ({"goi": ""}, "goi"),
    ({"lenh_ghi": None}, "lenh_ghi"),
])
def test_muc_sai_khuon_bi_tu_choi(doi, chu):
    loi = Q.loi_muc(_muc(**doi))
    assert loi and any(chu in x for x in loi)


def test_muc_dung_khuon():
    assert Q.loi_muc(_muc()) == [] and Q.loi_muc(_muc(truoc_cong="G3", cham_khau=["G1", "G3"], han="2026-12-31")) == []
    assert Q.loi_muc(_muc(de_tai="he-thong")) == [] and Q.loi_muc("x") != []
    lc = ["Phương án một", "Hoãn", "Không, giữ cách cũ"]
    assert Q.loi_muc(_muc(lua_chon=lc)) == [] and Q.dong_hom([_muc(lua_chon=lc)], HOM_NAY)[0][4]["goi"]["lua_chon"] == lc


def test_doc_so_vang_la_rong_so_hong_la_khong_doc_duoc(tmp_path):
    assert Q.doc(tmp_path / "khong-co.json") == ([], None)
    tep = tmp_path / "so.json"
    for noi_dung, chu in [("{hỏng", "không đọc được"), ("[]", "sai khuôn"), ('{"schema": "khac", "muc": []}', "sai khuôn"),
                          (json.dumps({"schema": Q.SCHEMA, "muc": [_muc(han="mai")]}), "mục 1 sai khuôn"),
                          (json.dumps({"schema": Q.SCHEMA, "muc": [_muc(), _muc()]}), "trùng mã GL-01")]:
        tep.write_text(noi_dung, encoding="utf-8")
        muc, loi = Q.doc(tep)
        assert muc == [] and loi and chu in loi


@pytest.mark.parametrize("doi, uu", [
    ({}, 3),
    ({"han": "2027-01-15"}, 2),
    ({"han": "2027-01-03"}, 2),     # 8 ngày
    ({"han": "2027-01-02"}, 1),     # 7 ngày — ngưỡng NTD-07
    ({"han": "2026-12-20"}, 1),     # quá hạn tự leo ưu tiên
    ({"truoc_cong": "G2"}, 1),      # chặn tiến độ đề tài
])
def test_uu_tien_theo_ntd07(doi, uu):
    assert Q.uu_tien(_muc(**doi), HOM_NAY) == uu


def test_thu_tu_theo_cong_roi_toi_han():
    muc = [_muc("KHONG-GI"), _muc("HAN-GAN", han="2026-12-31"), _muc("G10-X", truoc_cong="G10"), _muc("G3-SAU", truoc_cong="G3"),
           _muc("G3-TRUOC", truoc_cong="G3", han="2027-01-10"), _muc("DA-QUYET", trang_thai="da_quyet", quyet={"loi": "ừ"})]
    assert [m["ma"] for m in Q.dang_cho(muc)] == ["G3-TRUOC", "G3-SAU", "G10-X", "HAN-GAN", "KHONG-GI"]


def test_moi_de_tai_mot_dong_mang_goi_cua_cau_dau():
    muc = [_muc("GL-A", truoc_cong="G5", han="2026-12-30", cham_khau=["G4", "G5"], can_cu="đã chạy khô"),
           _muc("GL-B"), _muc("GL-C", de_tai=C1A, truoc_cong="G4"), _muc("GL-D", de_tai="he-thong", tham_quyen="TQ-09", han="2027-02-01")]
    ra = Q.dong_hom(muc, HOM_NAY)
    assert [(x[0], x[1], x[4]["tham_quyen"]) for x in ra] == [(1, "👤", ["TQ-04"]), (1, "👤", ["TQ-04"]), (2, "👤", ["TQ-09"])]
    btm, c1a, ht = (x[2] for x in ra)
    assert btm.startswith("BTM: 2 quyết định chờ bác sĩ, hạn 30/12/2026, trước G5 — Câu hỏi giả lập: chọn phương án nào")
    assert btm.endswith(" [chạm G4, G5] · tiếp theo: GL-B") and N.han_tu_dong(btm, HOM_NAY)[1] == 4
    assert c1a.startswith("C1a: 1 quyết định chờ bác sĩ, trước G4 — ") and "tiếp theo" not in c1a and ht.startswith("Hệ thống: 1 ")
    goi = ra[0][4]["goi"]
    assert goi["can_cu"] == "gói audit/GOI-GIA-LAP.md · đã chạy khô" and goi["khuyen_nghi"] == "ĐỀ XUẤT: phương án một"
    assert goi["lenh_ghi"] == "máy áp phương án đã chọn rồi kiểm lại" and "lua_chon" not in goi
    assert BTM in ra[0][3]


def test_han_cua_cau_sau_neu_dich_danh_va_qua_han_noi_ro():
    ra = Q.dong_hom([_muc("DAU", truoc_cong="G2"), _muc("SAU", han="2026-12-20")], HOM_NAY)
    assert len(ra) == 1 and ", hạn 20/12/2026 (SAU) — ĐÃ QUÁ HẠN, trước G2" in ra[0][2]


def test_dong_quyet_dinh_qua_chuan_hoa_van_la_viec_bac_si_va_dat_kiem_hom(tmp_path):
    goi = tmp_path / "goc" / "audit"
    goi.mkdir(parents=True)
    (goi / "GOI-GIA-LAP.md").write_text("# gói\n", encoding="utf-8")
    ra, bc = N.chuan_hoa(Q.dong_hom([_muc(han="2026-12-31", can_cu="đã chạy khô", cau_hoi="3 mục giả lập: chọn phương án nào?")], HOM_NAY),
                         hom_nay=HOM_NAY, repo=tmp_path / "goc", goc_mea=tmp_path / "goc", chay=lambda ds: (1, ""))
    nguoi = [r for r in ra if r[1] == "👤"]
    assert bc["ngoai_danh_muc"] == [] and len(nguoi) == 1 and nguoi[0][4]["loai"] == "TQ-04"
    assert nguoi[0][4]["goi"]["han"].startswith("31/12/2026 (còn 5 ngày")
    bang = {"sinh_luc": dt.datetime(2026, 12, 26, 9).isoformat(), "chet": [], "chua_do": [],
            "viec": [{"uu": u, "ai": a, "viec": v, "lenh": lenh, **(g[0] if g else {})} for u, a, v, lenh, *g in ra]}
    assert N.kiem_hom(bang, set(N._ten_tq()), dt.datetime(2026, 12, 26, 10))["do"] == []


# ───────────────────────── 3. dòng mời ký đợi quyết định đứng trước cổng ─────────────────────────
def _dong_moi_ky(tmp_path, tdx) -> list:
    """Dòng do CHÍNH hai hàm sinh dòng của hòm việc tạo ra — đổi khuôn câu ở đó thì phép thử này đỏ."""
    goi = [{"gate": g, "vai": v, "ba_truc": {"ket": "DAT"}, "chuan_khoa": {"ket": "DAT"}} for g, v in (("G2", ["IRB"]), ("G4", ["PI"]))]
    mea = _mea(tmp_path, _luot(C1A, goi_ky=goi, cho_nguoi=[{"nguon": "hoi_dong_cong", "mo_ta": "G2 G2-HUMAN-01: nộp", "vai": "PI"}]))
    ds = tdx.giac_quan_governor_nghien_cuu(mea, bay_gio=BAY_GIO) + [tdx.viec_cong_cung_c1a("6", ("G2", None), mea)]
    assert [(v[0], v[1]) for v in ds] == [(1, "👤"), (2, "👤"), (2, "👤"), (1, "👤")]
    return ds


def test_con_cau_truoc_cong_thi_loi_moi_ky_gop_thanh_mot_dong_cho_toi_luot(tmp_path, tdx):
    ds = _dong_moi_ky(tmp_path, tdx)
    ra = Q.hoan_dong_ky(ds, [_muc("GL-TRUOC", de_tai=C1A, truoc_cong="G2")])
    assert [(r[0], r[1]) for r in ra] == [(3, "🤖")], "một dòng cho cả đề tài, không lặp lại từng cổng"
    assert "⏳ G2, G4 chưa tới lượt xác thực" in ra[0][2] and "còn 1 quyết định phải chốt trước: GL-TRUOC" in ra[0][2] and C1A in ra[0][3]


@pytest.mark.parametrize("muc", [
    [], [_muc("KHAC", truoc_cong="G2")], [_muc("SAU", de_tai=C1A, truoc_cong="G8")], [_muc("KHONG-GAN", de_tai=C1A)],
    [_muc("XONG", de_tai=C1A, truoc_cong="G2", trang_thai="da_quyet", quyet={"loi": "đồng ý"})],
], ids=["rong", "de-tai-khac", "cong-sau", "khong-gan-cong", "da-quyet"])
def test_khong_con_cau_nao_dung_truoc_thi_giu_nguyen_dong(tmp_path, tdx, muc):
    ds = _dong_moi_ky(tmp_path, tdx)
    assert Q.hoan_dong_ky(ds, muc) == ds


def test_cau_truoc_g3_khong_hoan_viec_xac_nhan_g1_nhung_hoan_goi_ky_g4(tmp_path, tdx):
    ds = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, _luot(BTM, cho_nguoi=[G1_XN], goi_ky=[
        {"gate": "G4", "vai": "PI", "ba_truc": {"ket": "DAT"}}])), bay_gio=BAY_GIO)
    ra = Q.hoan_dong_ky(ds, [_muc("TRUOC-G3", truoc_cong="G3")])
    assert ra[0] == ds[0] and ra[1][1] == "🤖" and "⏳ G4 chưa tới lượt" in ra[1][2]
    cua_may = [(1, "🤖", ds[1][2], ds[1][3])]
    assert Q.hoan_dong_ky(cua_may, [_muc("TRUOC-G3", truoc_cong="G3")]) == cua_may, "chỉ dòng của bác sĩ mới đợi quyết định"


# ───────────────────────── 3b. các cổng không gặp chủ nhiệm: mỗi đề tài một dòng do điều phối tổng trình (27/12/2026) ──────────────
def _hop_le(tmp_path, ra: list) -> list[dict]:
    """Dòng qua đúng khâu chuẩn hoá của hòm việc rồi qua bộ kiểm bảng; trả các dòng 👤 kèm gói duyệt."""
    for t in ("tools/ky_mot_lan.py", "Xac Thuc Thong Qua.command"):
        (tmp_path / "goc" / t).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "goc" / t).write_text("x", encoding="utf-8")
    ra, bc = N.chuan_hoa(ra, hom_nay=HOM_NAY, repo=tmp_path / "goc", goc_mea=tmp_path / "goc", chay=lambda ds: (1, ""))
    bang = {"sinh_luc": dt.datetime(2026, 12, 26, 9).isoformat(), "chet": [], "chua_do": [],
            "viec": [{"uu": u, "ai": a, "viec": v, "lenh": lenh, **(g[0] if g else {})} for u, a, v, lenh, *g in ra]}
    assert bc["ngoai_danh_muc"] == [] and N.kiem_hom(bang, set(N._ten_tq()), dt.datetime(2026, 12, 26, 10))["do"] == []
    return [v for v in bang["viec"] if v["ai"] == "👤"]


def _goi_nop(tmp_path) -> None:
    d = tmp_path / "mea" / "exports" / C1A / "ho_so_hdd" / "ban_nop_20261226"
    d.mkdir(parents=True)
    (d / "Quyen-2_gia-lap.pdf").write_bytes(b"x")


def test_chot_xong_quyet_dinh_thi_con_mot_loi_moi_va_g2_khong_doi_ky(tmp_path, tdx):
    _goi_nop(tmp_path)
    ds = _dong_moi_ky(tmp_path, tdx)
    dau, cuoi = (1, "🤖", "dòng đầu", "a"), (3, "👤", "Hệ thống: 1 quyết định chờ bác sĩ — hoãn hay không?", "b")
    ra = Q.gop_moi_ky([dau, *ds, cuoi])
    assert len(ra) == 3 and ra[0] == dau and ra[2] == cuoi, "bốn lời mời thành một dòng tại chỗ, dòng khác giữ nguyên"
    uu, ai, viec, lenh, khai = ra[1]
    assert (uu, ai) == (1, "👤") and viec.startswith("C1a: điều phối tổng giao một bộ hồ sơ nộp Hội đồng Đạo đức (G2), không cần ký")
    assert lenh.startswith(f"python3 tools/ky_mot_lan.py --study {C1A}") and khai["tham_quyen"] == ["TQ-02"]
    assert not re.search(r"--ky\b|approve_gate|trinh-ky|--gate", lenh), "lệnh ở hòm việc chỉ để xem"
    assert "Quyen-2_gia-lap.pdf (⚠ chưa đối chiếu được" in lenh, "giữ đường dẫn hồ sơ và cảnh báo của nó"


def test_goi_thiet_ke_la_mot_dong_xac_thuc_giu_dung_tham_quyen(tmp_path, tdx):
    goi = [{"gate": "G4", "vai": "PI", "ba_truc": {"ket": "DAT"}}]
    ds = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, _luot(BTM, goi_ky=goi, cho_nguoi=[G1_XN])), bay_gio=BAY_GIO)
    assert [r[1] for r in ds] == ["👤", "👤"]
    (moi,) = _hop_le(tmp_path, Q.gop_moi_ky(ds[::-1]))
    assert "MỘT gói để chủ nhiệm xác thực một lần, đang ở G1" in moi["viec"] and "G4" not in moi["viec"], "bước hiện tại là cổng thấp nhất"
    assert moi["loai"] == "TQ-01" and moi["uu"] == min(r[0] for r in ds) and moi["goi"]["lenh_ghi"] == Q.NUT_XAC_THUC
    assert moi["lenh"] == f"python3 tools/ky_mot_lan.py --study {BTM}"


def test_hai_de_tai_hai_dong_va_g8_khong_moi_chu_nhiem_ky(tmp_path, tdx):
    a = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path / "a", _luot(BTM, cho_nguoi=[G1_XN])), bay_gio=BAY_GIO)
    b = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path / "b", _luot(C1A, goi_ky=[
        {"gate": "G8", "vai": "INDEPENDENT_PEER_REVIEWER", "ba_truc": {"ket": "DAT"}}])), bay_gio=BAY_GIO)
    ra = Q.gop_moi_ky(a + b)
    assert [r[2].split(":")[0] for r in ra] == ["BTM", "C1a"] and "chủ nhiệm không ký phần này" in ra[1][2]


@pytest.mark.parametrize("ho_so,nguoi,lenh", [
    ("xem medical-ebm-automation/exports/x/Quyen-2_a.pdf (⚠ khác bản hiện hành)", "👤", "ky_mot_lan.py"),
    ("chưa có gói nộp — dựng: cd medical-ebm-automation && python3 tools/ho_so_hdd_bvqy175.py dung", "🤖", "ho_so_hdd_bvqy175.py dung"),
], ids=["co-goi-nop", "chua-dung-goi-nop"])
def test_ho_so_nop_giu_duong_dan_va_canh_bao_chua_co_thi_la_viec_cua_he(ho_so, nguoi, lenh):
    dong = (1, "👤", "C1a: 0/6 cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật", ho_so + " · đo lại: cd x")
    (r,) = Q.gop_moi_ky([dong])
    assert r[1] == nguoi and lenh in r[3] and "đo lại" not in r[3] and (nguoi == "🤖" or r[3].endswith(ho_so))


def test_g0_cho_chot_cung_vao_goi_cua_dieu_phoi_tong(tmp_path, tdx):
    dong = tdx.viec_g0_c1a(("G0", None), tmp_path / "mea", tmp_path)
    assert dong[1] == "👤"
    (r,) = Q.gop_moi_ky([dong])
    assert "đang ở G0" in r[2] and "ky_mot_lan.py" in r[3]


@pytest.mark.parametrize("cong,nguoi", [("G1", "🤖"), ("G2", "🤖"), ("G4", "🤖"), ("G8", "👤")])
def test_chua_tham_dinh_bay_buoc_thi_la_viec_cua_dieu_phoi_tong(tmp_path, tdx, cong, nguoi):
    """Bác sĩ 27/12/2026: điều phối tổng thẩm định bảy bước trước rồi mới trình. G8 là việc của người phản biện, không phải gói để trình."""
    ds = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, _luot(BTM, goi_ky=[
        {"gate": cong, "vai": "INDEPENDENT_PEER_REVIEWER" if cong == "G8" else "PI", "ba_truc": {"ket": "DAT"}}])), bay_gio=BAY_GIO)
    (r,) = Q.gop_moi_ky(ds, lambda ma: ma != BTM)
    assert r[1] == nguoi and ("thẩm định bảy bước" in r[2]) is (nguoi == "🤖") and (r[3].endswith("--cho-tham-dinh")) is (nguoi == "🤖")
    assert Q.gop_moi_ky(ds, lambda _ma: True) == Q.gop_moi_ky(ds) and Q.gop_moi_ky(ds)[0][1] == "👤"


def test_hom_viec_noi_day_gop_ca_khi_so_quyet_dinh_hong(tmp_path, tdx):
    _goi_nop(tmp_path)
    ds = _dong_moi_ky(tmp_path, tdx)
    tdx._GOC_MEA = tmp_path / "mea"
    cat, hong = tmp_path / "mea" / "exports" / C1A / "tham_dinh", tmp_path / "hong.json"
    cat.mkdir(parents=True)
    (cat / "20261226-100000_viec_giao_ab_cd.json").write_text("{}", encoding="utf-8")
    hong.write_text("{", encoding="utf-8")
    assert [r[1] for r in tdx.them_quyet_dinh_cho(ds, _so(tmp_path), HOM_NAY)] == ["🤖"], "phiếu của việc khác không tính là đã thẩm định gói"
    assert [r[1] for r in tdx.them_quyet_dinh_cho(ds, hong, HOM_NAY)] == ["🤖"] and len(tdx._GIAC_QUAN_CHET) == 1
    (cat / "20261226-100000_goi_xac_thuc_c1a_cd.json").write_text("{}", encoding="utf-8")
    assert [r[1] for r in tdx.them_quyet_dinh_cho(ds, _so(tmp_path), HOM_NAY)] == ["👤"]
    assert [r[1] for r in tdx.them_quyet_dinh_cho(ds, hong, HOM_NAY)] == ["👤"]


# ───────────────────────── 4. dòng mời trả tiền đọc lại đề cương đợi khi đề cương còn sắp đổi ─────────────────────────
def _dong_moi_chi(tmp_path, tdx, monkeypatch, ma=C1A) -> list:
    """Đủ năm dòng mời chi, do CHÍNH hai cảm biến của hòm việc tạo ra — đổi khuôn câu ở đó thì phép thử này đỏ."""
    goc = tmp_path / "mea_api"
    (goc / "tools").mkdir(parents=True)
    bc = [{"ten": t, "tep_bao_cao": "x.md", "cu": True, "ly_do": "đề cương đổi"} for t in ("kiểm trích dẫn giả lập", "phản biện giả lập")]
    (goc / "tools" / "duyet_kiem_may_api.py").write_text(
        f"def tinh_trang_tat_ca(goc):\n    return [{{'study': {ma!r}, 'bao_cao': {bc!r}}}]\n", encoding="utf-8", newline="\n")
    monkeypatch.setattr(tdx, "_chinh_sach_api_khi_can", lambda: {"tu_chay": {"de_cuong": False, "cafes": False}})
    ds = tdx.giac_quan_kiem_may_api(goc)
    nop = f"DE_CUONG_NOP_HOI_DONG_{ma}.md"
    for i, ban in enumerate((None, f"sha256 {'0' * 64}  {nop}\n", "bản không ghi vân tay\n")):
        d = tmp_path / f"kho{i}" / "exports" / ma
        d.mkdir(parents=True)
        for ten, chu in (("study_meta.json", "{}"), ("G10_checkpoint.json", "{}"), (nop, "# Đề cương giả lập\n")):
            (d / ten).write_text(chu, encoding="utf-8", newline="\n")
        if ban:
            (d / f"PHAN_BIEN_DE_CUONG_NOP_20261204_{ma}.md").write_text("# Bình duyệt\n" + ban, encoding="utf-8", newline="\n")
        ds += [(uu, "🛎", dong, lenh) for uu, dong, lenh in tdx.giac_quan_binh_duyet_doc_lap(d.parent)]
    assert [(v[0], v[1]) for v in ds] == [(2, "👤"), (2, "👤"), (1, "🛎"), (1, "🛎"), (2, "🛎")]
    return ds


@pytest.mark.parametrize("muc,capa,ly_do", [
    ([_muc("GL-DOI", de_tai=C1A, truoc_cong="G2", cham_khau=["G1"])], None, "GL-DOI"),
    ([_muc("GL-DOI", de_tai=C1A, cham_khau=["G1"])], lambda ma: None, "GL-DOI"),
    ([], lambda ma: ["CAPA-20260101-01"] if ma == C1A else [], "CAPA-20260101-01"),
], ids=["quyet-dinh-mo-khau", "capa-khong-do-duoc", "capa-mo"])
def test_de_cuong_con_sap_doi_thi_khong_moi_tra_tien_doc_lai(tmp_path, tdx, monkeypatch, muc, capa, ly_do):
    ds = _dong_moi_chi(tmp_path, tdx, monkeypatch)
    dau, cuoi = (1, "🤖", "dòng đầu", "a"), (3, "👤", "dòng cuối", "b")
    ra = Q.hoan_dong_chi_api([dau, *ds, cuoi], muc, capa)
    assert len(ra) == 3 and ra[0] == dau and ra[2] == cuoi, "gộp MỘT dòng tại chỗ, không đụng dòng khác"
    uu, ai, dong, lenh = ra[1]
    assert (uu, ai) == (3, "🤖") and dong.startswith("C1a: ⏳ chưa tới lượt") and f"sắp đổi theo {ly_do};" in dong and C1A in lenh
    assert "(kiểm trích dẫn giả lập; phản biện giả lập; bình duyệt độc lập)" in dong


@pytest.mark.parametrize("muc,capa", [
    ([], None), ([], lambda ma: []), ([], lambda ma: None),
    ([_muc("KHONG-MO-KHAU", de_tai=C1A, truoc_cong="G2")], None), ([_muc("DE-TAI-KHAC", cham_khau=["G1"])], None),
    ([_muc("XONG", de_tai=C1A, cham_khau=["G1"], trang_thai="da_quyet", quyet={"loi": "đồng ý"})], None),
], ids=["rong", "het-capa", "capa-khong-do-duoc", "khong-mo-khau", "de-tai-khac", "da-quyet"])
def test_de_cuong_khong_con_cho_gi_thi_giu_nguyen_dong_moi_chi(tmp_path, tdx, monkeypatch, muc, capa):
    ds = _dong_moi_chi(tmp_path, tdx, monkeypatch)
    assert Q.hoan_dong_chi_api(ds, muc, capa) == ds


HDKH = {"nguon": "hoi_dong_khoa_hoc", "mo_ta": "4 mục phiếu Hội đồng Khoa học ⚪ (HDKH:1, HDKH:2): chưa có biên bản còn hiệu lực",
        "lenh": "python3 tools/hoi_dong_khoa_hoc.py uoc-tinh --study x", "vai": "PI"}


def test_moi_hop_hoi_dong_khoa_hoc_cung_doi_khi_do_la_viec_duy_nhat(tmp_path, tdx):
    """Dòng do cảm biến governor sinh ra. Nhóm còn việc khác của bác sĩ thì giữ nguyên dòng, không che việc đó."""
    cho = [_muc("GL-DOI", de_tai=C1A, cham_khau=["G1"])]
    mot = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path / "a", _luot(C1A, cho_nguoi=[HDKH])), bay_gio=BAY_GIO)
    assert len(mot) == 1 and mot[0][1] == "👤"
    ra = Q.hoan_dong_chi_api(mot, cho)
    assert len(ra) == 1 and ra[0][1] == "🤖" and "(Hội đồng Khoa học)" in ra[0][2] and "GL-DOI" in ra[0][2]
    assert Q.hoan_dong_chi_api(mot, []) == mot, "không còn gì chờ thì dòng mời hiện nguyên"
    hai = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path / "b", _luot(C1A, cho_nguoi=[HDKH, {**HDKH, "mo_ta": "việc khác"}])), bay_gio=BAY_GIO)
    assert any("2 việc chờ người" in r[2] for r in hai) and Q.hoan_dong_chi_api(hai, cho) == hai


def test_dong_cua_may_noi_ve_binh_duyet_khong_bi_gop(tmp_path, tdx, monkeypatch):
    ds = [(uu, "🤖", dong, lenh) for uu, _, dong, lenh in _dong_moi_chi(tmp_path, tdx, monkeypatch)]
    assert Q.hoan_dong_chi_api(ds, [_muc(de_tai=C1A, cham_khau=["G1"])]) == ds


LECH_DT = {"nguon": "nhat_quan_xuyen_cong", "mo_ta": "lech_mem: SAP ↔ đặc tả phân tích G6 (đủ phân tích, neo vào SAP, đúng phiên "
           "bản): 3 lỗi: GL_mot: thiếu nhóm tham chiếu", "lenh": "python3 tools/nhat_quan_xuyen_cong.py --study x"}


def _dong_viec_he(tmp_path, tdx, *viec) -> list:
    """Dòng việc hệ do CHÍNH cảm biến governor sinh — đổi khuôn câu ở đó thì các phép thử dưới đây đỏ."""
    ds = tdx.giac_quan_governor_nghien_cuu(_mea(tmp_path, _luot(C1A, viec_he=list(viec))), bay_gio=BAY_GIO)
    assert len(ds) == 1 and ds[0][1] == "🤖" and f"hệ còn {len(viec)} việc" in ds[0][2]
    return ds


@pytest.mark.parametrize("muc,hoan", [
    ([_muc("GL-DOI", de_tai=C1A, cham_khau=["G1"])], True), ([_muc("GL-SAP", de_tai=C1A, cham_khau=["G4", "G6"])], True),
    ([_muc("GL-SAU", de_tai=C1A, cham_khau=["G5"])], False), ([_muc("KHONG-MO-KHAU", de_tai=C1A, truoc_cong="G2")], False),
    ([_muc("DE-TAI-KHAC", cham_khau=["G1"])], False), ([], False),
    ([_muc("XONG", de_tai=C1A, cham_khau=["G1"], trang_thai="da_quyet", quyet={"loi": "đồng ý"})], False),
], ids=["mo-khau-truoc", "mo-chinh-g4", "khau-sau-g4", "khong-mo-khau", "de-tai-khac", "rong", "da-quyet"])
def test_khop_dac_ta_g6_doi_khi_ke_hoach_phan_tich_con_sap_doi(tmp_path, tdx, muc, hoan):
    ds = _dong_viec_he(tmp_path, tdx, LECH_DT)
    dau, cuoi = (1, "🤖", "dòng đầu", "a"), (3, "👤", "dòng cuối", "b")
    ra = Q.hoan_dong_dac_ta([dau, *ds, cuoi], muc)
    assert len(ra) == 3 and ra[0] == dau and ra[2] == cuoi, "không đụng dòng khác"
    if not hoan:
        assert ra[1] == ds[0], "không còn gì chờ, hay quyết định không đổi kế hoạch phân tích, thì vẫn là việc của hệ"
        return
    uu, ai, dong, lenh = ra[1]
    assert (uu, ai) == (3, "🤖") and dong.startswith("C1a: ⏳ chưa tới lượt") and f"sắp đổi theo {muc[0]['ma']};" in dong and C1A in lenh


def test_he_con_viec_khac_thi_khong_giau_dong(tmp_path, tdx):
    cho = [_muc("GL-DOI", de_tai=C1A, cham_khau=["G1"])]
    for i, viec in enumerate(([LECH_DT, {**LECH_DT, "mo_ta": "neo băm: vết có dòng mới"}], [{**LECH_DT, "mo_ta": "neo băm: vết có dòng mới"}])):
        ds = _dong_viec_he(tmp_path / str(i), tdx, *viec)
        assert Q.hoan_dong_dac_ta(ds, cho) == ds


def test_hom_viec_noi_day_hoan_dac_ta(tmp_path, tdx):
    ds = _dong_viec_he(tmp_path, tdx, LECH_DT)
    ra = tdx.them_quyet_dinh_cho(ds, _so(tmp_path, _muc("GL-DOI", de_tai=C1A, truoc_cong="G2", cham_khau=["G1"])), HOM_NAY)
    assert [r[1] for r in ra] == ["👤", "🤖"] and "⏳ chưa tới lượt chỉnh đặc tả" in ra[1][2] and tdx._GIAC_QUAN_CHET == []


def test_hom_viec_noi_day_capa_mo_cua_de_tai(tmp_path, tdx, monkeypatch):
    ds = _dong_moi_chi(tmp_path, tdx, monkeypatch)
    qms = tmp_path / "mea2" / "exports" / C1A / "qms" / "CAPA"
    qms.mkdir(parents=True)
    monkeypatch.setattr(tdx, "_GOC_MEA", tmp_path / "mea2")
    phieu = qms / "CAPA-20260101-01.json"
    for trang_thai, so_dong in (("DANG_KHAC_PHUC", 1), ("DONG", 5)):
        phieu.write_text(json.dumps({"ma": phieu.stem, "trang_thai": trang_thai}), encoding="utf-8", newline="\n")
        ra = tdx.them_quyet_dinh_cho(ds, _so(tmp_path), HOM_NAY)
        assert len(ra) == so_dong and (phieu.stem in ra[0][2]) == (so_dong == 1)
    assert tdx._GIAC_QUAN_CHET == []


# ───────────────────────── nối dây vào hòm việc ─────────────────────────
def test_them_vao_dau_bang_va_hoan_dong_ky(tmp_path, tdx):
    ds = _dong_moi_ky(tmp_path, tdx)
    tep = _so(tmp_path, _muc("GL-TRUOC", de_tai=C1A, truoc_cong="G2"))
    ra = tdx.them_quyet_dinh_cho(ds, tep, HOM_NAY)
    assert ra[0][1] == "👤" and ra[0][2].startswith("C1a: 1 quyết định chờ bác sĩ") and [r[1] for r in ra[1:]] == ["🤖"]
    assert tdx._GIAC_QUAN_CHET == []


def test_chua_co_so_thi_bang_giu_nguyen_so_hong_thi_giac_quan_chet(tmp_path, tdx):
    ds = [(2, "🤖", "x", "y")]
    assert tdx.them_quyet_dinh_cho(ds, tmp_path / "khong-co.json", HOM_NAY) == ds and tdx._GIAC_QUAN_CHET == []
    hong = tmp_path / "hong.json"
    hong.write_text("{", encoding="utf-8")
    assert tdx.them_quyet_dinh_cho(ds, hong, HOM_NAY) == ds
    assert len(tdx._GIAC_QUAN_CHET) == 1 and "quyết định chờ bác sĩ" in tdx._GIAC_QUAN_CHET[0]


def test_cong_cu_vang_la_giac_quan_chet_khong_danh_roi_viec(tmp_path, tdx, monkeypatch):
    monkeypatch.setattr(tdx, "REPO", tmp_path)
    ds = [(2, "🤖", "x", "y")]
    assert tdx.them_quyet_dinh_cho(ds, None, HOM_NAY) == ds and len(tdx._GIAC_QUAN_CHET) == 1


def test_main_them_quyet_dinh_truoc_khi_ap_nguyen_tac_duyet():
    than = [x.strip() for x in (HERE / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines() if not x.strip().startswith("#")]
    assert than[than.index("de_xuat = ap_nguyen_tac_duyet(de_xuat)") - 1] == "de_xuat = them_quyet_dinh_cho(de_xuat)"


# ───────────────────────── dòng lệnh ─────────────────────────
@pytest.fixture
def cay(tmp_path, monkeypatch):
    (tmp_path / "audit").mkdir()
    (tmp_path / "audit" / "GOI-GIA-LAP.md").write_text("# gói giả lập\n", encoding="utf-8", newline="\n")
    monkeypatch.setattr(Q, "cay_chinh", lambda: tmp_path)
    return tmp_path


def _them(cay: Path, muc, *co) -> int:
    vao = cay / "vao.json"
    vao.write_text(json.dumps(muc, ensure_ascii=False), encoding="utf-8")
    return Q.main(["them", "--tu-tep", str(vao), *co])


def test_them_chay_kho_mac_dinh_khong_ghi(cay, capsys):
    assert _them(cay, _muc()) == 0 and "chạy khô" in capsys.readouterr().out and not Q.tep_so().exists()
    assert _them(cay, [_muc(), _muc("GL-02")], "--ghi") == 0
    muc, loi = Q.doc()
    assert loi is None and [(m["ma"], m["trang_thai"]) for m in muc] == [("GL-01", "cho"), ("GL-02", "cho")] and muc[0]["ghi_luc"]


@pytest.mark.parametrize("muc, chu", [
    ([_muc(goi="audit/KHONG-CO.md")], "không thấy gói"),
    ([_muc(goi="/etc/hosts")], "không thấy gói"),
    ([_muc(goi="audit/../audit/GOI-GIA-LAP.md")], "không thấy gói"),
    ([_muc(), _muc()], "mã đã có trong sổ"),
    ([_muc(), _muc("GL-02", tham_quyen="TQ-00")], "ngoài danh mục"),
    ([_muc(trang_thai="da_quyet", quyet={"loi": "ừ"})], "trạng thái chờ"),
], ids=["goi-vang", "tuyet-doi", "di-nguoc", "trung", "mot-muc-sai", "da-quyet"])
def test_them_co_mot_muc_sai_thi_khong_ghi_muc_nao(cay, capsys, muc, chu):
    assert _them(cay, muc, "--ghi") == 1 and chu in capsys.readouterr().out and not Q.tep_so().exists()


def test_xong_chep_nguyen_van_loi_bac_si_va_bam_goi_khong_ghi_de(cay, capsys):
    _them(cay, [_muc(), _muc("GL-02")], "--ghi")
    assert Q.main(["xong", "GL-01", "--loi", "  "]) == 1 and "nguyên văn" in capsys.readouterr().out
    assert Q.main(["xong", "GL-01", "--loi", "Đồng ý phương án một"]) == 0 and "máy áp phương án đã chọn" in capsys.readouterr().out
    m = Q.doc()[0][0]
    assert (m["trang_thai"], m["quyet"]["loi"]) == ("da_quyet", "Đồng ý phương án một")
    assert m["quyet"]["bam_goi"] == hashlib.sha256((cay / "audit" / "GOI-GIA-LAP.md").read_bytes()).hexdigest()
    assert Q.main(["xong", "GL-01", "--loi", "đổi ý"]) == 1 and Q.doc()[0][0]["quyet"]["loi"] == "Đồng ý phương án một"
    assert Q.main(["bo", "GL-02", "--ly-do", "không còn cần"]) == 0 and Q.main(["bo", "LA", "--ly-do", "x"]) == 1
    assert Q.dang_cho(Q.doc()[0]) == [] and len(Q.doc()[0]) == 2, "mục đã đóng giữ lại trong sổ"


def test_ghi_loi_nhieu_cau_mot_lan_mot_cau_sai_thi_khong_ghi_cau_nao(cay):
    """28/12/2026: bác sĩ trả lời ngay trên bản đồ 3D, nhiều câu một lượt; ghi nửa chừng thì sổ lệch với điều bác sĩ vừa bấm đồng ý."""
    _them(cay, [_muc(), _muc("GL-02")], "--ghi")
    tep = Q.tep_so()
    truoc = tep.read_bytes()
    for xau in ({"GL-01": "Chọn A", "LA": "Chọn B"}, {"GL-01": "Chọn A", "GL-02": "  "}):
        with pytest.raises(ValueError):
            Q.ghi_loi_bac_si(xau, "ban-do-3d", tep, cay)
        assert tep.read_bytes() == truoc
    ra = Q.ghi_loi_bac_si({"GL-01": " Chọn A, vì rẻ hơn. ", "GL-02": "Hoãn"}, "ban-do-3d", tep, cay)
    assert [m["ma"] for m in ra] == ["GL-01", "GL-02"] and Q.dang_cho(Q.doc()[0]) == []
    q = Q.doc()[0][0]["quyet"]
    assert (q["loi"], q["nguon"]) == ("Chọn A, vì rẻ hơn.", "ban-do-3d") and dt.datetime.fromisoformat(q["luc"]).tzinfo
    assert q["bam_goi"] == Q.bam_goi("audit/GOI-GIA-LAP.md", cay) == hashlib.sha256((cay / "audit" / "GOI-GIA-LAP.md").read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="không còn chờ"):  # đã quyết thì không ghi đè: đổi ý là một mục mới
        Q.ghi_loi_bac_si({"GL-01": "Đổi ý"}, "ban-do-3d", tep, cay)
    tep.write_text("{", encoding="utf-8")
    with pytest.raises(Q.SoHong):
        Q.ghi_loi_bac_si({"GL-01": "A"}, "ban-do-3d", tep, cay)
    assert tep.read_text(encoding="utf-8") == "{", "sổ hỏng không bị ghi đè"


def test_moc_thanh_cau_doc_duoc():
    """Trước đó nơi hiện tự ghép «Cần » vào trước mốc, nên câu chỉ có hạn đọc thành «Cần hạn 15/01/2027»."""
    assert Q.moc_chu(_muc(truoc_cong="G2"), HOM_NAY) == "Cần trước G2"
    assert Q.moc_chu(_muc(han="2027-01-15"), HOM_NAY).startswith("Hạn 15/01/2027")
    assert Q.moc_chu(_muc(truoc_cong="G2", han="2027-01-15"), HOM_NAY).startswith("Cần trước G2, hạn 15/01/2027")
    assert Q.moc_chu(_muc(), HOM_NAY) == ""


def test_ds_va_kiem(cay, capsys):
    _them(cay, [_muc(han="2099-01-01"), _muc("GL-02", de_tai=C1A)], "--ghi")
    capsys.readouterr()
    assert Q.main(["ds", "--de-tai", C1A, "--json"]) == 0
    assert [m["ma"] for m in json.loads(capsys.readouterr().out)] == ["GL-02"]
    assert Q.main(["ds"]) == 0 and "2 quyết định chờ bác sĩ" in capsys.readouterr().out
    assert Q.main(["kiem"]) == 0 and "🟢" in capsys.readouterr().out
    (cay / "audit" / "GOI-GIA-LAP.md").unlink()
    assert Q.main(["kiem"]) == 1 and "không thấy gói" in capsys.readouterr().out


def test_kiem_qua_han_la_do_so_hong_la_khong_doc_duoc(cay, capsys):
    _them(cay, _muc(han="2020-01-01"), "--ghi")
    assert Q.main(["kiem"]) == 1 and "quá hạn" in capsys.readouterr().out
    Q.tep_so().write_text("{", encoding="utf-8")
    assert Q.main(["kiem"]) == 2 and Q.main(["ds"]) == 2 and _them(cay, _muc("GL-09"), "--ghi") == 2
    assert Q.tep_so().read_text(encoding="utf-8") == "{", "sổ hỏng không bị ghi đè"


def test_cay_chinh_lay_tu_git_config_khong_khai_thi_cay_nay(tmp_path, monkeypatch):
    kq = {"ma": 0, "ra": str(tmp_path)}
    monkeypatch.setattr(Q.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, kq["ma"], kq["ra"], ""))
    assert Q.cay_chinh() == tmp_path and Q.tep_so() == tmp_path / "state" / "quyet-dinh-cho.json"
    for ma, ra in ((1, ""), (0, str(tmp_path / "khong-co")), (0, "tuong/doi")):
        kq.update(ma=ma, ra=ra)
        assert Q.cay_chinh() == Q.REPO


def test_so_nam_ngoai_git():
    """Câu hỏi có thể mang nội dung đề tài; repo gốc công khai ⇒ sổ phải bị git bỏ qua."""
    r = subprocess.run(["git", "-C", str(HERE.parent), "check-ignore", "-q", "state/quyet-dinh-cho.json"], check=False)
    assert r.returncode == 0
