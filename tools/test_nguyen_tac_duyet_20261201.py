"""Nguyên tắc duyệt (NTD-00 cốt lõi + 15 NTD) — bác sĩ duyệt nguyên văn 01/12/2026.

Lỗi thật đo cùng ngày: dòng 👤 ở hòm việc chỉ có 4 trường (không lựa chọn/khuyến nghị/hệ quả/hạn); PR do Claude mở bị ghi
«chờ bác sĩ gộp» trái lời dặn 24/10; cổng chặn vì «hệ còn việc» vẫn trình 👤; công thức PhieuHopLe (C1a) đổi ở #417 nên
lời duyệt HẾT HIỆU LỰC mà hòm việc không có dòng nào. Phép thử dưới đây kiểm HÀNH VI trên dữ liệu giả (không đọc đề tài
thật, không gọi mạng); riêng `sync/nguyen-tac-duyet.json` là tệp thật — nó là nguồn sự thật đã được duyệt.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import nguyen_tac_duyet as N  # noqa: E402

# Bằng chứng mở được THẬT trong repo (NTD-00 «đủ thông tin»: fixture phải là căn cứ hợp lệ, không phải chuỗi tuỳ ý).
LENH_THAT = "python3 tools/bo_vang_kiem_ngu_nghia.py phieu"
NV00 = ("Nguyên tắc quan trọng nhất để duyệt đúng là: đủ thông tin + tiêu chí rõ ràng + đánh giá khách quan + xem xét "
        "tác động.Nên phải quyết trước tất cả các bước trên cho tôi một cách tốt nhất")


def _chay_xong(lenh):
    """Thay `hoi_dong_cong.py trach-nhiem` thật (ngoại tuyến, không đọc đề tài thật)."""
    return 0, json.dumps({"ket_luan": "AGENT_XONG_CHO_NGUOI", "so_dat": 18, "so_tieu_chi": 18, "trang_thai_song": "X"})


@pytest.fixture(scope="module")
def cau_hinh():
    return N.nap()


@pytest.fixture
def tdx():
    sp = importlib.util.spec_from_file_location("_tdx_ntd", HERE / "tu_de_xuat_viec.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["_tdx_ntd"] = m
    sp.loader.exec_module(m)
    m._GIAC_QUAN_CHET.clear()
    m._THONG_TIN.clear()
    return m


# ───────────────────────── bản đã duyệt: băm · chuỗi sổ · nguyên văn · phạm vi ─────────────────────────
def test_ban_that_khop_loi_duyet_cua_bac_si(cau_hinh):
    assert N.kiem_ban_duyet(cau_hinh) == []
    assert cau_hinh["so_duyet"][0]["loi_nguyen_van"]["Q1 — duyệt bộ 15 NTD"] == "Duyệt nguyên văn (Recommended)"
    assert cau_hinh["so_duyet"][-1]["loi_nguyen_van"] == {"NTD-00": NV00}, "bản ghi 2 = lời bác sĩ về NTD-00, nguyên văn"
    assert cau_hinh["nguyen_tac"][0]["ma"] == "NTD-00" and cau_hinh["nguyen_tac"][0]["nguyen_van_bac_si"] == NV00
    assert len(cau_hinh["nguyen_tac"]) == 16 and len(cau_hinh["danh_muc_tham_quyen"]) == 15


def test_sua_noi_dung_nguyen_tac_ma_khong_duyet_lai_la_do(cau_hinh):
    d = copy.deepcopy(cau_hinh)
    d["nguyen_tac"][2]["noi_dung"] += " (sửa lén)"
    assert any("ĐÃ ĐỔI so với bản bác sĩ duyệt" in x for x in N.kiem_ban_duyet(d))
    d = copy.deepcopy(cau_hinh)
    d["danh_muc_tham_quyen"].pop()
    assert any("ĐÃ ĐỔI" in x for x in N.kiem_ban_duyet(d))


def test_so_duyet_bi_sua_hoac_gay_chuoi_la_do(cau_hinh):
    d = copy.deepcopy(cau_hinh)
    d["so_duyet"][0]["pham_vi"] = "rộng hơn"                      # sửa bản ghi sau khi ghi
    assert any("băm bản ghi lệch" in x for x in N.kiem_ban_duyet(d))
    d = copy.deepcopy(cau_hinh)
    d["so_duyet"][0]["truoc"] = "x"
    assert any("chuỗi băm gãy" in x for x in N.kiem_ban_duyet(d))
    assert N.kiem_ban_duyet({**cau_hinh, "so_duyet": []}) == ["sổ duyệt rỗng — bộ nguyên tắc chưa có lời duyệt nào của "
                                                              "bác sĩ"]


def _ban_ghi(d, **sua):
    bg = {**d["so_duyet"][0], **sua}
    bg["bam_ban_ghi"] = N.bam_ban_ghi(bg)
    return {**d, "so_duyet": [bg]}


def test_ban_ghi_thieu_nguyen_van_pham_vi_hoac_sai_vai(cau_hinh):
    assert any("NTD-09" in x for x in N.kiem_ban_duyet(_ban_ghi(cau_hinh, loi_nguyen_van={"Q1": " "})))
    assert any("NTD-10" in x for x in N.kiem_ban_duyet(_ban_ghi(cau_hinh, pham_vi="")))
    assert any("vai không phải BAC_SI" in x for x in N.kiem_ban_duyet(_ban_ghi(cau_hinh, vai="AGENT")))


def test_moi_ntd_co_chot_may_va_khop_dung_ma(cau_hinh):
    co, chua = N.phu(cau_hinh)
    assert chua == [] and len(co) == 16
    assert set(N.CHOT_THEO_NTD) == {x["ma"] for x in cau_hinh["nguyen_tac"]}
    assert set(N.KHUON_GOI) == {x["ma"] for x in cau_hinh["danh_muc_tham_quyen"]}, "mỗi loại thẩm quyền có khuôn gói"
    assert set(N.CHUAN_BON_TRU) == set(N.KHUON_GOI), "mỗi loại thẩm quyền có bộ chuẩn bốn trụ (NTD-00)"


# ───────────────────────── NTD-01: phân loại vào danh mục ĐÓNG ─────────────────────────
@pytest.mark.parametrize("viec,lenh,loai", [
    ("C1a: 0/6 cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật", "xem HO-SO", "TQ-02"),
    ("Cổng G2 · c1a ĐANG CHẶN: sổ khoá: x — bác sĩ quyết cho qua hoặc chờ", "trinh-ky", "TQ-03"),
    ("Nhóm EndNote «x» còn 2/2 bản ghi chờ bác sĩ chuyển vào thùng rác", "bấm đúp", "TQ-10"),
    ("5 bản hiện hành NỢ provenance gói mới (≈ 0,5–0,8 triệu token/chủ đề)", "ops/orchestrator.py", "TQ-08"),
    ("Kiểm máy API c1a: báo cáo đã CŨ — CHỜ BÁC SĨ DUYỆT gọi", "api_khi_can.py", "TQ-08"),
    ("7/7 thẻ gói tuan-2026-W46 chưa ghi quyết định của bác sĩ (22 ngày)", "ghi_duyet_the_tuan.py", "TQ-04"),
    ("3 mục 'apply' có nguồn tổng hợp MỚI HƠN — bản đặt-cạnh sẵn", "mở", "TQ-04"),
    ("c1a: công thức biến phái sinh PhieuHopLe đã ĐỔI sau khi duyệt", "bien_phai_sinh.py kiem", "TQ-04"),
    ("CÓ nguồn rút-bỏ-hẳn đang được trích — xử lý trước", "x", "TQ-06"),
    ("Bộ vàng kiểm chéo ngữ nghĩa: 40 mục thật chưa có nhãn", "phieu", "TQ-13"),
    ("3/3 bộ canh nền CHƯA cài agent launchd", "x", "TQ-09"),
    ("21 skill của bác sĩ trên TÀI KHOẢN claude.ai đã CŨ hơn repo", "x", "TQ-10"),
    ("1 PR mang nội dung y khoa cần bác sĩ duyệt (sổ cái…): #9", "nêu SỐ PR", "TQ-12"),
    ("1/8 thẻ gói tuan-2026-W46 chỉ có TÓM TẮT (không có bản OA) — bác sĩ tự vượt chặn/đăng nhập",
     "doc_toan_van_co_nguoi.py", "TQ-10"),
])
def test_phan_loai_dong_bac_si_vao_dung_loai(viec, lenh, loai):
    assert N.phan_loai(viec, lenh) == loai


@pytest.mark.parametrize("viec", ["9/14 bài tổng thuật quá 90 ngày — rà nguồn mới hơn", "2 PR chờ gộp — y khoa: #1 #2"])
def test_viec_ngoai_danh_muc_khong_phai_viec_bac_si(viec):
    assert N.phan_loai(viec, "x") is None


def test_chuan_hoa_ngoai_danh_muc_va_he_con_viec_chuyen_may_con_lai_kem_goi():
    vao = [(2, "👤", "9/14 bài tổng thuật quá 90 ngày — rà nguồn", "x"),
           (2, "👤", "Cổng G0 · gl ĐANG CHẶN: hệ còn việc: G0-AUTO-00 — sửa", "y"),
           (2, "👤", "Bộ vàng: 40 mục chưa có nhãn (hạn 05/12/2026)", LENH_THAT),
           (1, "🤖", "máy việc", "w")]
    ra, bc = N.chuan_hoa(vao, hom_nay=dt.date(2026, 12, 1))
    assert [r[1] for r in ra] == ["🤖", "🤖", "👤", "🤖"]
    assert ra[0][2].startswith("[NTD-01") and ra[1][2].startswith("[NTD-02")
    assert len(bc["ngoai_danh_muc"]) == 1 and len(bc["he_con_viec"]) == 1
    goi = ra[2][4]["goi"]
    assert ra[2][4]["loai"] == "TQ-13" and all(goi[t] for t in N.THANH_PHAN_GOI)
    assert any("Hoãn" in x for x in goi["lua_chon"]) and any(x.startswith("Không") for x in goi["lua_chon"])
    assert goi["han"].startswith("05/12/2026 (còn 4 ngày") and goi["can_cu"] == f"đo lại bằng: {LENH_THAT}"
    assert goi["bon_tru"]["san_sang_quyet"], goi["bon_tru"]["con_thieu"]
    assert ra[3] == (1, "🤖", "máy việc", "w"), "dòng của máy giữ nguyên"


def test_giac_quan_nguon_ghi_de_thanh_phan_goi():
    ra, _ = N.chuan_hoa([(1, "👤", "s: công thức biến phái sinh X đã ĐỔI sau khi duyệt", "k",
                          {"goi": {"lenh_ghi": "LỆNH RIÊNG", "khong_phai_thanh_phan": "bỏ"}})])
    assert ra[0][4]["goi"]["lenh_ghi"] == "LỆNH RIÊNG" and "khong_phai_thanh_phan" not in ra[0][4]["goi"]


def test_lenh_ghi_tq04_theo_viec_cu_the():
    g = N.goi_duyet("7/7 thẻ gói tuan-2026-W46 chưa ghi quyết định", "x", "TQ-04")
    assert "ghi_duyet_the_tuan.py" in g["lenh_ghi"]
    g = N.goi_duyet("3 mục 'apply' có nguồn MỚI HƠN", "mở tệp đặt cạnh", "TQ-04")
    assert g["lenh_ghi"].endswith("mở tệp đặt cạnh")


@pytest.mark.parametrize("viec,mong", [("hạn 21/12/2026, còn 20 ngày", 20), ("còn 3 ngày", 3), ("không hạn", None)])
def test_han_tu_dong(viec, mong):
    assert N.han_tu_dong(viec, dt.date(2026, 12, 1))[1] == mong


# ───────────────────────── kiểm bảng hòm việc ─────────────────────────
def _dong(viec="Bộ vàng: 40 mục chưa có nhãn", uu=3, loai="TQ-13", **sua):
    ra, _ = N.chuan_hoa([(uu, "👤", viec, LENH_THAT)], hom_nay=dt.date(2026, 12, 1), chay=_chay_xong)
    d = {"uu": uu, "ai": "👤", "viec": viec, "lenh": LENH_THAT, **(ra[0][4] if len(ra[0]) > 4 else {})}
    d["loai"] = loai
    d.update(sua)
    return d


def _bang(*viec, sinh="2026-12-01T08:00:00", **sua):
    return {"sinh_luc": sinh, "chet": [], "chua_do": [], "viec": list(viec), **sua}


BAY_GIO = dt.datetime(2026, 12, 1, 9)
MA_TQ = {f"TQ-{i:02d}" for i in range(1, 16)}


def test_bang_sach_khong_do():
    kq = N.kiem_hom(_bang(_dong()), MA_TQ, BAY_GIO)
    assert kq == {"do": [], "xam": []}


@pytest.mark.parametrize("bang,ma", [
    (_bang(_dong(loai="TQ-99")), "NTD-01"),
    (_bang(_dong(viec="Cổng G0 ĐANG CHẶN: hệ còn việc: sửa")), "NTD-02"),
    (_bang(_dong(goi={"cau_hoi": "x"})), "NTD-03"),
    (_bang({**_dong(), "goi": {**_dong()["goi"], "lua_chon": ["Ký"]}}), "NTD-03"),
    ({"sinh_luc": "2026-12-01T08:00:00", "viec": [_dong()]}, "NTD-04"),
    (_bang(_dong(), _dong(viec="Bộ vàng: 41 mục chưa có nhãn")), "NTD-05"),
    (_bang(_dong(viec="CÓ nguồn rút-bỏ-hẳn đang được trích", uu=2, loai="TQ-06")), "NTD-06"),
    (_bang(_dong(viec="Bộ vàng: nợ (hạn 05/12/2026)", uu=2)), "NTD-07"),
    (_bang(_dong(uu=7)), "NTD-07"),
    (_bang(_dong(viec="Gold set: 40 items unlabeled")), "NTD-08"),
    (_bang(_dong(viec="Bộ vàng: " + "chưa có nhãn " * 60)), "NTD-08"),
    (_bang(_dong(), sinh="2026-11-29T08:00:00"), "NTD-13"),
])
def test_moi_vi_pham_bi_bat_dung_nguyen_tac(bang, ma):
    kq = N.kiem_hom(bang, MA_TQ, BAY_GIO)
    assert any(x.startswith(ma) for x in kq["do"]), kq


def test_bang_sinh_truoc_ntd_la_chua_do_khong_phai_xanh():
    cu = {"uu": 2, "ai": "👤", "viec": "Bộ vàng: 40 mục chưa có nhãn", "lenh": "x"}
    kq = N.kiem_hom(_bang(cu), MA_TQ, BAY_GIO)
    assert kq["do"] == [] and any("chưa có «loai»" in x for x in kq["xam"])


def test_dong_ky_khong_tro_lenh_ky_chay_thay():
    ky = _dong(viec="C1a: hồ sơ G2 chờ ký", uu=1, loai="TQ-02")
    assert N.kiem_lenh_ky(_bang(ky)) == []
    assert N.kiem_lenh_ky(_bang({**ky, "lenh": "python3 tools/approve_gate.py --study c1a --gate G2"}))


def test_chot_hoc_tu_quyet_dinh_co_mat_tren_dong_thi_hanh(tmp_path):
    assert N.kiem_hoc() == []
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "tu_de_xuat_viec.py").write_text("# kiem_quyet_dinh_da_duyet.py\n", encoding="utf-8",
                                                           newline="\n")
    loi = N.kiem_hoc(tmp_path)
    assert len(loi) == 2, "chỉ có trong chú thích ⇒ vẫn ĐỎ (khớp dòng thi hành)"


# ───────────────────────── NTD-11: lời duyệt công thức hết hiệu lực ─────────────────────────
def _mea(tmp_path, *de_tai):
    goc = tmp_path / "mea"
    (goc / "tools").mkdir(parents=True)
    (goc / "tools" / "bien_phai_sinh.py").write_text("", encoding="utf-8", newline="\n")
    for st, loai in de_tai:
        d = goc / "exports" / st
        d.mkdir(parents=True)
        (d / "_bien-phai-sinh.csv").write_text("ten_bien\n", encoding="utf-8", newline="\n")
        (d / "study_meta.json").write_text(json.dumps({"study_kind": loai}), encoding="utf-8", newline="\n")
    return goc


def _bdm_g5(da_khoa):
    """Đầu ra giả `buoc_dang_mo.py --json` với trạng thái khoá của G5 (G0, G1 đã khoá)."""
    return (1, json.dumps({"cong": [{"gate": "G0", "da_khoa": True}, {"gate": "G1", "da_khoa": True},
                                    {"gate": "G5", "da_khoa": da_khoa, "ly_do_khoa": "giả"}]}))


def _chay_gia(theo_de_tai, bdm=None):
    """Bộ chạy giả: `bien_phai_sinh.py kiem` theo đề tài; `buoc_dang_mo.py` mặc định G5 ĐÃ khoá (tới lượt duyệt)."""
    bdm = bdm if bdm is not None else _bdm_g5(True)

    def chay(lenh):
        if any(str(x).endswith("buoc_dang_mo.py") for x in lenh):
            return bdm
        st = lenh[lenh.index("--study") + 1]
        v = theo_de_tai[st]
        return (0, json.dumps(v)) if isinstance(v, dict) else v
    return chay


def test_cong_thuc_het_hieu_luc_chi_de_tai_that(tmp_path):
    goc = _mea(tmp_path, ("that", "real"), ("gia-lap-x", "real"), ("tong-hop", "synthetic_test"))
    bien = {"bien": [{"ten": "PhieuHopLe", "trang_thai": ["HET_HIEU_LUC"]}, {"ten": "A", "trang_thai": ["DA_DUYET"]}]}
    het, khong_do = N.cong_thuc_het_hieu_luc(goc, _chay_gia({"that": bien}))
    assert het == [("that", "PhieuHopLe")] and khong_do == []


def test_cong_thuc_khong_do_duoc_khong_bao_gio_la_khong_co_gi(tmp_path):
    goc = _mea(tmp_path, ("that", "real"))
    het, khong_do = N.cong_thuc_het_hieu_luc(goc, _chay_gia({"that": (0, "không phải json")}))
    assert het == [] and khong_do == ["that: JSONDecodeError"]
    het, khong_do = N.cong_thuc_het_hieu_luc(tmp_path / "khong-co")
    assert khong_do == ["repo y khoa chưa có tools/bien_phai_sinh.py"]


def test_giac_quan_het_hieu_luc_ra_viec_bac_si_kem_lenh_duyet_dung_de_tai(tmp_path):
    goc = _mea(tmp_path, ("c1a", "real"))
    viec, chet = N.giac_quan_loi_duyet_het_hieu_luc(
        goc_mea=goc, chay=_chay_gia({"c1a": {"bien": [{"ten": "PhieuHopLe", "trang_thai": ["HET_HIEU_LUC"]}]}}))
    assert chet == [] and len(viec) == 1 and viec[0][:2] == (1, "👤")
    ra, _ = N.chuan_hoa(viec)
    goi = ra[0][4]["goi"]
    assert ra[0][4]["loai"] == "TQ-04" and "bien_phai_sinh.py duyet --study c1a" in goi["lenh_ghi"]
    assert "--bien PhieuHopLe" in goi["lenh_ghi"] and "log -p" in goi["can_cu"]


_HET = {"bien": [{"ten": "PhieuHopLe", "trang_thai": ["HET_HIEU_LUC"]}]}


def test_giac_quan_g5_chua_khoa_la_chua_toi_luot_khong_trinh(tmp_path):
    """03/12/2026: công thức chỉ dùng ở G6 — C1a (G2, G4 chưa ký, G5 chưa khoá) từng hiện 🟠👤 «duyệt lại PhieuHopLe»
    trước khâu trước. G5 chưa khoá ⇒ không trình, không ghi «không đo được»."""
    goc = _mea(tmp_path, ("c1a", "real"))
    viec, chet = N.giac_quan_loi_duyet_het_hieu_luc(goc_mea=goc, chay=_chay_gia({"c1a": _HET}, _bdm_g5(False)))
    assert viec == [] and chet == []


@pytest.mark.parametrize("bdm", [_bdm_g5(None), (0, "không phải json"), (3, "{}"),
                                 (0, json.dumps({"cong": [{"gate": "G0", "da_khoa": True}]}))])
def test_giac_quan_khong_do_duoc_g5_van_trinh_kem_ly_do(tmp_path, bdm):
    goc = _mea(tmp_path, ("c1a", "real"))
    viec, chet = N.giac_quan_loi_duyet_het_hieu_luc(goc_mea=goc, chay=_chay_gia({"c1a": _HET}, bdm))
    assert len(viec) == 1 and viec[0][1] == "👤"
    assert len(chet) == 1 and "không đo được G5" in chet[0] and "vẫn trình" in chet[0]


def test_cong_da_khoa_thieu_cong_cu(tmp_path):
    assert N.cong_da_khoa(tmp_path, "x", "G5") == (None, "repo y khoa chưa có tools/buoc_dang_mo.py")


def test_giac_quan_bao_nguyen_tac_bi_sua(tmp_path, cau_hinh):
    d = copy.deepcopy(cau_hinh)
    d["nguyen_tac"][0]["ten"] = "khác"
    p = tmp_path / "nt.json"
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8", newline="\n")
    viec, _ = N.giac_quan_loi_duyet_het_hieu_luc(p, goc_mea=tmp_path / "khong-co")
    assert viec and viec[0][1] == "👤" and N.phan_loai(viec[0][2], viec[0][3]) == "TQ-11"


# ───────────────────────── sửa tại nguồn ở tu_de_xuat_viec.py ─────────────────────────
def _mea_cong(tmp_path, ds, ma=3):
    goc = tmp_path / "mea2"
    (goc / "tools").mkdir(parents=True)
    (goc / "tools" / "nguyen_tac_cong.py").write_text(
        f"import sys\nprint({json.dumps(ds, ensure_ascii=False)!r})\nsys.exit({ma})\n", encoding="utf-8", newline="\n")
    return goc


def test_cong_chan_phan_he_chua_xong_la_viec_may_van_thong_bao(tmp_path, tdx):
    ds = [{"study": "gl", "gate": "G0", "vi_tri": "KHAU_CAN_HOAN_THIEN", "trang_thai": "CHUA_DUOC_TRINH",
           "ly_do_chan": ["hệ còn việc: G0-AUTO-00 — sửa", "cổng tiền đề chưa đạt: G5-AUTO-05 — G2",
                          "nguyên tắc NTC-G0-1 «x» chưa đo được (y) — hệ xây/chạy phép đo trước khi trình"],
           "da_khoa": False},
          {"study": "c1a", "gate": "G2", "vi_tri": "CHO_KY", "trang_thai": "CHUA_DUOC_TRINH",
           "ly_do_chan": ["hệ còn việc: a", "sổ khoá: tệp đã khoá bị sửa"], "da_khoa": False}]
    viec = tdx.giac_quan_cong_chan(_mea_cong(tmp_path, ds))
    assert [v[1] for v in viec] == ["🤖", "👤"]
    assert "ĐANG CHẶN" in viec[0][2] and "quyền cho qua vẫn là của bác sĩ" in viec[0][2], "vẫn THÔNG BÁO cổng chặn"
    assert "QUYỀN CỦA BÁC SĨ" in viec[1][2] and "hệ làm tiếp" not in viec[1][2] and "hệ còn việc" in viec[1][2]


def _pr(so, ci="xanh", files=()):
    roll = {"xanh": [{"conclusion": "SUCCESS"}], "do": [{"conclusion": "FAILURE"}]}[ci]
    return {"number": so, "createdAt": "2026-12-01T00:00:00Z", "baseRefName": "master", "isDraft": False,
            "statusCheckRollup": roll, "files": [{"path": f} for f in files]}


def test_pr_he_thong_may_gop_pr_y_khoa_bac_si_duyet(tdx, monkeypatch):
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
    monkeypatch.setattr(tdx, "_owner_repo_tu_remote", lambda d: "chu/repo")
    prs = [_pr(1, files=["tools/x.py"]), _pr(2, files=["exports/c1a/approval_ledger.json"]),
           _pr(3, files=["exports/c1a/study_meta.json"])]
    lenh_da_goi = []

    def chay(lenh):
        lenh_da_goi.append(lenh)
        return json.dumps(prs)

    ra = tdx.giac_quan_pr_cho_gop([("gốc", Path("."))], chay=chay,
                                  bay_gio=dt.datetime(2026, 12, 1, 2, tzinfo=dt.timezone.utc))
    assert "files" in lenh_da_goi[0][lenh_da_goi[0].index("--json") + 1].split(","), "phải hỏi gh danh sách tệp đổi"
    assert [r[1] for r in ra] == ["🤖", "👤"]
    assert "1 PR hệ thống chờ gộp (ngoài #2, #3)" in ra[0][2] and "gh pr merge" in ra[0][3]
    assert "2 PR mang nội dung y khoa" in ra[1][2] and N.phan_loai(ra[1][2], ra[1][3]) == "TQ-12"
    ra = tdx.giac_quan_pr_cho_gop([("gốc", Path("."))], chay=lambda lenh: json.dumps([_pr(4, files=["a.py"])]))
    assert [r[1] for r in ra] == ["🤖"], "không PR y khoa ⇒ không dòng 👤"
    assert tdx.pr_can_bac_si_duyet([{"path": "config/gate_ed25519_pubkeys/PI.pub"}])
    assert not tdx.pr_can_bac_si_duyet([{"path": "tools/approval_ledger_doc.py"}])


def test_ghi_json_chep_loai_va_goi(tmp_path, tdx):
    ra, _ = N.chuan_hoa([(3, "👤", "Bộ vàng: 40 mục chưa có nhãn", LENH_THAT), (2, "🤖", "máy", "y")])
    p = tmp_path / "hom.json"
    tdx.ghi_json(ra, [], p, 3, [])
    viec = json.loads(p.read_text(encoding="utf-8"))["viec"]
    assert viec[0]["loai"] == "TQ-13" and set(viec[0]["goi"]) == set(N.THANH_PHAN_GOI) | {"bon_tru"}
    assert set(viec[0]["goi"]["bon_tru"]) == set(N.THANH_PHAN_BON_TRU)
    assert "loai" not in viec[1]
    assert N.kiem_hom(json.loads(p.read_text(encoding="utf-8")), MA_TQ)["do"] == []


def test_ap_nguyen_tac_duyet_cong_cu_hong_la_giac_quan_chet_khong_danh_roi_viec(tdx, monkeypatch, tmp_path):
    monkeypatch.setattr(tdx, "REPO", tmp_path)                       # không có tools/nguyen_tac_duyet.py
    vao = [(2, "👤", "x", "y")]
    assert tdx.ap_nguyen_tac_duyet(vao) == vao
    assert any("nguyên tắc duyệt" in x for x in tdx._GIAC_QUAN_CHET)


def test_main_goi_ap_nguyen_tac_duyet_tren_dong_thi_hanh():
    than = [x.strip() for x in (HERE / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines()
            if not x.strip().startswith("#")]
    i = than.index("de_xuat = ap_nguyen_tac_duyet(de_xuat)")
    assert than[i + 1] == "if a.json:", "chuẩn hoá phải chạy TRƯỚC khi ghi bảng"


# ───────────────────────── NTD-00: bốn trụ duyệt đúng — hệ quyết trước (bác sĩ 01/12/2026) ─────────────────────────
def test_ntd00_phai_neo_nguyen_van_bac_si(cau_hinh):
    d = copy.deepcopy(cau_hinh)
    d["nguyen_tac"][0]["nguyen_van_bac_si"] = "diễn giải của máy"
    assert any("NTD-00 không neo nguyên văn" in x for x in N.kiem_ban_duyet(d))
    d = copy.deepcopy(cau_hinh)
    d["nguyen_tac"] = d["nguyen_tac"][1:]                                      # bỏ NTD-00
    assert any("NTD-00..15" in x for x in N.kiem_ban_duyet(d))


def test_moi_loai_tham_quyen_co_bo_chuan_bon_tru_du(monkeypatch):
    ma = sorted(MA_TQ)
    assert N.kiem_chuan_bon_tru(ma) == []
    for ten, sua in [("thiếu loại", lambda c: c.pop("TQ-15")),
                     ("tiêu chí không có phép đo", lambda c: c["TQ-08"].__setitem__("tieu_chi", ["khong_co_phep_do"])),
                     ("thiếu chiều tác động", lambda c: c["TQ-02"]["tac_dong"].__setitem__("chi_phi", ""))]:
        c = copy.deepcopy(N.CHUAN_BON_TRU)
        sua(c)
        monkeypatch.setattr(N, "CHUAN_BON_TRU", c)
        assert N.kiem_chuan_bon_tru(ma), ten
        monkeypatch.undo()


def test_goi_du_bon_tru_khi_du_thong_tin_va_danh_gia():
    ra, bc = N.chuan_hoa([(3, "👤", "Bộ vàng kiểm chéo ngữ nghĩa: 40 mục thật chưa có nhãn", LENH_THAT)],
                         hom_nay=dt.date(2026, 12, 1))
    assert len(ra) == 1 and bc["chua_san_sang"] == []
    bt = ra[0][4]["goi"]["bon_tru"]
    assert N.kiem_bon_tru(bt) == [] and bt["san_sang_quyet"] is True and bt["thong_tin"]["thieu"] == []
    assert set(bt["tac_dong"]) == set(N.TRU_TAC_DONG) and all(bt["tac_dong"].values())
    assert all(d["ket"] in N.KET_HOP_LE and d["can_cu"] for d in bt["danh_gia"])
    assert [d["ma"] for d in bt["danh_gia"]][:3] == ["tham_quyen", "may_xong", "can_cu"]


def test_goi_chua_du_tru_giu_tham_quyen_va_sinh_dong_may_hoan_thien():
    ra, bc = N.chuan_hoa([(2, "👤", "Bộ vàng: 40 mục chưa có nhãn", "x")], hom_nay=dt.date(2026, 12, 1))
    assert [r[1] for r in ra] == ["👤", "🤖"], "thẩm quyền KHÔNG đổi — chỉ thêm dòng 🤖 hoàn thiện"
    bt = ra[0][4]["goi"]["bon_tru"]
    assert bt["san_sang_quyet"] is False and "căn cứ đo lại: tệp hoặc lệnh" in bt["thong_tin"]["thieu"]
    assert ra[1][2].startswith(N.NHAN_HOAN_THIEN) and "thiếu thông tin" in ra[1][2] and ra[1][0] == 2
    assert len(bc["chua_san_sang"]) == 1


@pytest.mark.parametrize("lenh,ket,doan", [
    ("xem exports/.../HO-SO-KHOI-DONG-2026-08-15.md", "chưa đạt", "rút gọn"),
    ("mở exports/<C1a>/HUONG_DAN.md", "chưa đạt", "rút gọn/khuôn"),
    ("mở tools/khong_co_that_20261201.py", "chưa đạt", "không thấy tệp"),
    ("bấm đúp «Chuyen Nhom Vao Thung Rac.command» ở gốc repo", "đạt", "Chuyen Nhom Vao Thung Rac.command"),
    (LENH_THAT, "đạt", "bo_vang_kiem_ngu_nghia.py"),
    ("nêu số trong chat", "chưa đo được", "không nêu tệp"),
])
def test_can_cu_phai_mo_duoc(lenh, ket, doan, tmp_path):
    g = N.goi_duyet("Nhóm EndNote «x» còn 2 bản ghi chờ chuyển vào thùng rác", lenh, "TQ-10", goc_mea=tmp_path)
    d = next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "can_cu")
    assert d["ket"] == ket and doan in d["can_cu"], d


def _mea_co_cong_cu(tmp_path, *ten):
    """Gốc y khoa giả có đúng các công cụ ghi — phép thử KHÔNG phụ thuộc repo y khoa thật (CI bản sao trần)."""
    goc = tmp_path / "mea-cc"
    (goc / "tools").mkdir(parents=True)
    for t in ten:
        (goc / "tools" / t).write_text("# gia\n", encoding="utf-8", newline="\n")
    return goc


def test_trach_nhiem_cong_la_phep_do_khach_quan(tmp_path):
    goi_lenh = []
    goc = _mea_co_cong_cu(tmp_path, "approve_gate.py")

    def chay(kl):
        def _f(lenh):
            goi_lenh.append(lenh)
            # mã thoát THẬT của trach-nhiem theo kết luận (0 hoàn chỉnh · 1 còn việc) — fixture không được trả mã sai
            return (0 if kl in N.KET_LUAN_AGENT_XONG else 1), json.dumps({"ket_luan": kl, "so_dat": 9, "so_tieu_chi": 18,
                                                                           "trang_thai_song": "X"})
        return _f
    viec = "C1a: 0/6 cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật"
    g = N.goi_duyet(viec, LENH_THAT, "TQ-02", goc_mea=goc, chay=chay("AGENT_XONG_CHO_NGUOI"))
    d = next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "trach_nhiem_cong")
    assert d["ket"] == "đạt" and g["bon_tru"]["san_sang_quyet"]
    assert goi_lenh[0][-6:] == ["trach-nhiem", "--study", "hai-long-benh-nhan-C1a-BVQY175", "--gate", "G2", "--json"]
    g = N.goi_duyet(viec, LENH_THAT, "TQ-02", goc_mea=goc, chay=chay("AGENT_CON_VIEC"))
    assert not g["bon_tru"]["san_sang_quyet"], "phần agent chưa xong ⇒ chưa được trình ký (NTD-02)"

    def hong(_lenh):
        raise OSError("không chạy được")
    g = N.goi_duyet(viec, LENH_THAT, "TQ-02", chay=hong)
    d = next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "trach_nhiem_cong")
    assert d["ket"] == "chưa đo được" and not g["bon_tru"]["san_sang_quyet"], "đo hỏng KHÔNG BAO GIỜ là đạt"


def test_phep_danh_gia_hong_la_chua_do_duoc(monkeypatch):
    def no(_ctx):
        raise RuntimeError("hỏng")
    tc = dict(N.TIEU_CHI)
    tc["nhan_doc_lap"] = (tc["nhan_doc_lap"][0], no, True)
    monkeypatch.setattr(N, "TIEU_CHI", tc)
    g = N.goi_duyet("Bộ vàng: 40 mục chưa có nhãn", LENH_THAT, "TQ-13")
    d = next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "nhan_doc_lap")
    assert d["ket"] == "chưa đo được" and "RuntimeError" in d["can_cu"] and not g["bon_tru"]["san_sang_quyet"]


def test_danh_gia_cua_giac_quan_nguon_duoc_dung():
    viec = "1 PR mang nội dung y khoa cần bác sĩ duyệt (sổ cái/xác nhận cổng/khoá/nguyên tắc): #9"
    lenh = "gh pr view <số> --json files,statusCheckRollup,mergeable"
    g = N.goi_duyet(viec, lenh, "TQ-12")
    assert next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "ci_pr")["ket"] == "chưa đo được"
    g = N.goi_duyet(viec, lenh, "TQ-12", ghi_de={"danh_gia": [{"ma": "ci_pr", "ket": "đạt", "can_cu": "#9 CI xanh"}]})
    assert g["bon_tru"]["san_sang_quyet"], g["bon_tru"]["con_thieu"]
    g = N.goi_duyet(viec, lenh, "TQ-12", ghi_de={"danh_gia": [{"ma": "ci_pr", "ket": "chưa đạt", "can_cu": "#9 CI do"}]})
    assert not g["bon_tru"]["san_sang_quyet"], "CI đỏ là việc của hệ ⇒ chưa trình"
    for thieu_can_cu in ({"ma": "ci_pr", "ket": "đạt"}, {"ma": "ci_pr", "ket": "đạt", "can_cu": ""}):
        g = N.goi_duyet(viec, lenh, "TQ-12", ghi_de={"danh_gia": [thieu_can_cu]})
        d = next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "ci_pr")
        assert d["ket"] == "chưa đo được" and not g["bon_tru"]["san_sang_quyet"], "«đạt» không căn cứ ⇒ không nhận"


def test_tac_dong_dien_han_va_chi_phi_tu_dong_viec():
    viec = ("Agent an toàn đã ĐỔI kể từ lượt đo CAFÉ-S: CHỜ BÁC SĨ DUYỆT gọi Claude API (~3 USD) — hạn 21/12/2026, "
            "chủ đề cafes")
    g = N.goi_duyet(viec, "python3 tools/api_khi_can.py --chay --chi cafes", "TQ-08", hom_nay=dt.date(2026, 12, 1))
    td = g["bon_tru"]["tac_dong"]
    assert "3 USD" in td["chi_phi"] and "21/12/2026" in td["tien_do"] and "KHÔNG hoàn" in td["chi_phi"]
    assert g["bon_tru"]["san_sang_quyet"], g["bon_tru"]["con_thieu"]
    g = N.goi_duyet("Kiểm máy API c1a: báo cáo đã CŨ — CHỜ BÁC SĨ DUYỆT", "python3 tools/api_khi_can.py --chay "
                    "--chi de_cuong", "TQ-08")
    assert "ước tính chi phí" in g["bon_tru"]["thong_tin"]["thieu"], "không nêu chi phí ⇒ thiếu thông tin, không bịa số"


def test_kiem_hom_bon_tru():
    tot = _dong()
    assert N.kiem_hom(_bang(tot), MA_TQ, BAY_GIO)["do"] == []
    goi = {k: v for k, v in tot["goi"].items() if k != "bon_tru"}
    assert any(x.startswith("NTD-00") for x in N.kiem_hom(_bang({**tot, "goi": goi}), MA_TQ, BAY_GIO)["do"])
    ra, _ = N.chuan_hoa([(3, "👤", "Bộ vàng: 40 mục chưa có nhãn", "x")], hom_nay=dt.date(2026, 12, 1))
    bac_si = {"uu": 3, "ai": "👤", "viec": ra[0][2], "lenh": "x", **ra[0][4]}
    may = {"uu": 3, "ai": "🤖", "viec": ra[1][2], "lenh": ra[1][3]}
    kq = N.kiem_hom(_bang(bac_si, may), MA_TQ, BAY_GIO)
    assert kq["do"] == [] and any("hệ đang hoàn thiện" in x for x in kq["xam"]), kq
    kq = N.kiem_hom(_bang(bac_si), MA_TQ, BAY_GIO)
    assert any("KHÔNG có dòng 🤖 hoàn thiện" in x for x in kq["do"]), kq
    gian = copy.deepcopy(bac_si)
    gian["goi"]["bon_tru"]["san_sang_quyet"] = True                          # tự nhận sẵn sàng khi còn thiếu
    assert any("không khớp" in x for x in N.kiem_hom(_bang(gian), MA_TQ, BAY_GIO)["do"])


def test_pr_y_khoa_mang_danh_gia_ci(tdx, monkeypatch):
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
    monkeypatch.setattr(tdx, "_owner_repo_tu_remote", lambda d: "chu/repo")
    lenh_da_goi = []

    def chay(prs):
        def _f(lenh):
            lenh_da_goi.append(lenh)
            return json.dumps(prs)
        return _f
    do = {**_pr(2, ci="do", files=["exports/c1a/study_meta.json"]), "mergeable": "MERGEABLE"}
    ra = tdx.giac_quan_pr_cho_gop([("gốc", Path("."))], chay=chay([do]))
    assert "mergeable" in lenh_da_goi[0][lenh_da_goi[0].index("--json") + 1].split(",")
    dg = ra[-1][4]["goi"]["danh_gia"][0]
    assert ra[-1][1] == "👤" and dg["ma"] == "ci_pr" and dg["ket"] == "chưa đạt" and "study_meta.json" in dg["can_cu"]
    xanh = {**_pr(2, ci="xanh", files=["exports/c1a/study_meta.json"]), "mergeable": "MERGEABLE"}
    ra = tdx.giac_quan_pr_cho_gop([("gốc", Path("."))], chay=chay([xanh]))
    assert ra[-1][4]["goi"]["danh_gia"][0]["ket"] == "đạt"
    out, _ = N.chuan_hoa(ra)
    assert out[-1][1] == "👤" and out[-1][4]["goi"]["bon_tru"]["san_sang_quyet"], out[-1][4]["goi"]["bon_tru"]


def test_dong_c1a_tro_goi_irb_day_du_tren_dong_thi_hanh():
    than = [x for x in (HERE / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines()
            if not x.lstrip().startswith("#")]
    assert not any("exports/.../HO-SO-KHOI-DONG" in x for x in than), "căn cứ rút gọn không mở được (NTD-00)"
    assert any("HO-SO-NOP-IRB-G2_2026-10-03/" in x for x in than)


def test_vang_repo_y_khoa_la_chua_do_duoc_khong_phai_chua_dat(tmp_path):
    """Bản sao trần (CI/Cloud một repo): công cụ ghi/tệp căn cứ nằm ở repo y khoa vắng mặt ⇒ «chưa đo được»
    (không báo đỏ giả), và cũng KHÔNG BAO GIỜ «đạt» (không báo xanh giả) — CLAUDE.md §0.2."""
    viec = "C1a: 0/6 cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật"
    vang = tmp_path / "khong-co-repo-y-khoa"
    g = N.goi_duyet(viec, LENH_THAT, "TQ-02", goc_mea=vang,
                    chay=lambda _l: (0, json.dumps({"ket_luan": "AGENT_XONG_CHO_NGUOI"})))
    d = next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "cong_cu_ghi")
    assert d["ket"] == "chưa đo được" and "approve_gate.py" in d["can_cu"], d
    assert not g["bon_tru"]["san_sang_quyet"]
    g = N.goi_duyet("x", "mở tools/khong_co_that_20261201.py", "TQ-10", goc_mea=vang)
    d = next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "can_cu")
    assert d["ket"] == "chưa đo được" and "khong_co_that_20261201.py" in d["can_cu"], d
    g = N.goi_duyet("x", "xem exports/.../HO-SO.md và tools/khong_co_that_20261201.py", "TQ-10", goc_mea=vang)
    d = next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "can_cu")
    assert d["ket"] == "chưa đạt", "đường dẫn rút gọn là lỗi thật, vắng repo cũng không che được"
