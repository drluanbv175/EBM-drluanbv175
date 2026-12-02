"""NTD-00 — hoàn thiện gói trình bác sĩ (02/12/2026).

Đo 02/12/2026 (`python3 tools/nguyen_tac_duyet.py tat-ca`): 4 dòng 👤 «chưa sẵn sàng quyết», ba trong số đó do lỗi của HỆ:
  1. Gói «cổng G3 BTM đang chặn»: chốt «phần agent hoàn chỉnh» chỉ nhận AGENT_XONG_CHO_NGUOI, trong khi trach-nhiem trả
     DAT_TIEU_CHI 27/27 mã 0 (G3 không có vai ký) — `hoi_dong_cong.ma_thoat_trach_nhiem` coi CẢ HAI là hoàn chỉnh.
  2. Gói «9 thư mục EndNote cần bản nối tiếp» (TQ-08): dòng không nêu LÝ DO phải chạy lẫn PHẠM VI chạy, dù phiếu tháng có đủ.
  3. Gói «2 thư mục chưa có watchlist»: cả hai đề xuất CHƯA SOẠN truy vấn (phần máy chưa xong, NTD-02) mà vẫn trình 👤.
Phép thử dưới đây kiểm HÀNH VI trên dữ liệu giả (không đọc đề tài/phiếu thật, không gọi mạng). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cap_nhat_thang_thu_muc_endnote as cn  # noqa: E402
import nguyen_tac_duyet as N  # noqa: E402

HOM_NAY = dt.date(2026, 12, 2)
VIEC_G3 = ("Cổng G3 · btm-dtd2-ngoai-tru-BVQY175 ĐANG CHẶN — ĐÃ KHOÁ nhưng nay bị chặn: CAPA CAPA-20261202-01 còn mở ở G3 — "
           "bác sĩ quyết cho qua hoặc chờ")
LENH_G3 = "cd medical-ebm-automation && python3 tools/nguyen_tac_cong.py trinh-ky --study btm-dtd2-ngoai-tru-BVQY175 --cong G3"


def _mea(tmp_path: Path) -> Path:
    goc = tmp_path / "mea"
    (goc / "tools").mkdir(parents=True)
    for t in ("hoi_dong_cong.py", "nguyen_tac_cong.py", "approve_gate.py"):
        (goc / "tools" / t).write_text("# gia\n", encoding="utf-8", newline="\n")
    return goc


def _tn(tmp_path, ma: int, kl, so_dat=27):
    def chay(_lenh):
        out = kl if isinstance(kl, str) and kl.startswith("[") else json.dumps(
            {"ket_luan": kl, "so_dat": so_dat, "so_tieu_chi": 27, "trang_thai_song": "PASS_G3_CONFIRMED"})
        return ma, out
    g = N.goi_duyet(VIEC_G3, LENH_G3, "TQ-03", goc_mea=_mea(tmp_path), chay=chay)
    return next(x for x in g["bon_tru"]["danh_gia"] if x["ma"] == "trach_nhiem_cong")


@pytest.mark.parametrize("ma,kl,ket", [
    (0, "DAT_TIEU_CHI", "đạt"),             # G3: không vai ký — mọi tiêu chí đạt LÀ hoàn chỉnh (ca thật 02/12)
    (0, "AGENT_XONG_CHO_NGUOI", "đạt"),
    (1, "AGENT_CON_VIEC", "chưa đạt"),
    (1, "CHO_CONG_TRUOC", "chưa đạt"),
    (1, "DAT_TIEU_CHI", "chưa đo được"),     # mã lệch kết luận ⇒ không đoán bên nào đúng
    (0, "AGENT_CON_VIEC", "chưa đo được"),
    (2, "KHONG_DO_DUOC", "chưa đo được"),
    (0, "[1, 2]", "chưa đo được"),           # JSON không phải đối tượng
])
def test_trach_nhiem_nhan_dung_tap_ma_0(tmp_path, ma, kl, ket):
    assert _tn(tmp_path, ma, kl)["ket"] == ket


def test_trach_nhiem_khop_hop_dong_ma_thoat_cua_hoi_dong_cong():
    """Hợp đồng xuyên repo: tập kết luận «hoàn chỉnh» ở đây = đúng tập mã 0 của `hoi_dong_cong.ma_thoat_trach_nhiem`. Repo y
    khoa vắng (CI gốc) ⇒ bỏ qua có lý do; máy có đủ hai repo thì chạy thật."""
    import importlib.util

    ung = [HERE.parent / "medical-ebm-automation" / "tools" / "hoi_dong_cong.py"]
    try:
        import subprocess
        cay = subprocess.run(["git", "-C", str(HERE.parent), "config", "ebm.cayChinh"], capture_output=True, text=True,
                             timeout=10).stdout.strip()
        if cay:
            ung.append(Path(cay) / "medical-ebm-automation" / "tools" / "hoi_dong_cong.py")
    except (OSError, subprocess.SubprocessError):
        pass
    p = next((x for x in ung if x.is_file()), None)
    if p is None:
        pytest.skip("repo y khoa không có trên máy/CI này — hợp đồng chỉ kiểm được ở máy có đủ hai repo")
    src = p.read_text(encoding="utf-8")
    assert "def ma_thoat_trach_nhiem" in src and "KET_LUAN_TRACH_NHIEM" in src
    sys.path.insert(0, str(p.parent))
    try:
        sp = importlib.util.spec_from_file_location("_hdc_ntd00", p)
        m = importlib.util.module_from_spec(sp)
        sys.modules["_hdc_ntd00"] = m
        sp.loader.exec_module(m)
    finally:
        sys.path.remove(str(p.parent))
    for kl in m.KET_LUAN_TRACH_NHIEM:
        assert (m.ma_thoat_trach_nhiem(kl) == 0) == (kl in N.KET_LUAN_AGENT_XONG), kl


# ───────────────────────── phiếu tháng EndNote: dòng (a) và (b) ─────────────────────────

def _phieu(tmp_path: Path, thu_muc: list, de_xuat=None) -> Path:
    dash = tmp_path / "EBM-Dashboards"
    (dash / "derivatives").mkdir(parents=True)
    cn.tep_phieu(dash, "2026-12")[1].write_text(json.dumps({"thu_muc": thu_muc}), encoding="utf-8", newline="\n")
    if de_xuat is not None:
        (dash / "watchlist.de-xuat.json").write_text(json.dumps(de_xuat, ensure_ascii=False), encoding="utf-8",
                                                     newline="\n")
    return dash


def _a(lat: list[str], uu_tien: bool) -> dict:
    return {"nhom": "a", "uu_tien": uu_tien,
            "lat_cat": [{"khoa": f"EBM_VanDeCuThe_{x}", "ngay": "2026-11-01", "lat": x} for x in lat]}


def test_dong_a_neu_ly_do_va_pham_vi_tu_chinh_phieu(tmp_path):
    dash = _phieu(tmp_path, [_a(["COPD", "COPD_DaBenh"], True), _a(["SuyTim"], True), _a(["LaoKhoa"], False)])
    viec, chet = cn.giac_quan(dash, HOM_NAY)
    assert chet is None
    u, ai, v, lenh = viec[0]
    assert (u, ai) == (2, "👤") and "3 thư mục cần bản nối tiếp (còn 3 chưa làm)" in v
    assert "dashboard CŨ so với chứng cứ mới: 2 có guideline/đồng thuận mới hoặc quá hạn · 1 chỉ có ≥ 5" in v
    assert '--topic "COPD" --online' in lenh and "(+3 chủ đề ở §1.2)" in lenh and "phạm vi 4 chủ đề" in lenh
    # gói TQ-08 dựng từ CHÍNH dòng này phải qua hai tiêu chí trước đây thiếu
    g = N.goi_duyet(v, lenh, "TQ-08", hom_nay=HOM_NAY)
    dg = {x["ma"]: x["ket"] for x in g["bon_tru"]["danh_gia"]}
    assert dg["ly_do_chay"] == "đạt" and dg["pham_vi"] == "đạt", g["bon_tru"]["danh_gia"]
    assert "lý do cần chạy" not in g["bon_tru"]["thong_tin"]["thieu"]


def test_dong_a_thu_muc_da_lam_roi_khoi_dem_va_pham_vi(tmp_path):
    dash = _phieu(tmp_path, [_a(["A"], True), _a(["B"], False)])
    (dash / "WebDashboard_EBM_VanDeCuThe_A_20261120.html").write_text("x", encoding="utf-8", newline="\n")
    v, lenh = cn.giac_quan(dash, HOM_NAY)[0][0][2:]
    assert "còn 1 chưa làm" in v and "0 có guideline" in v and "1 chỉ có" in v
    assert '--topic "B"' in lenh and '"A"' not in lenh and "(+" not in lenh


def _dx(*trang_thai):
    return {cn.KHOA_DE_XUAT: {"chu_de": [
        {"thu_muc": f"T{i}", "trang_thai": t, "queries": None if t == "CHUA_SOAN_TRUY_VAN" else [{"tang": "guideline"}],
         # 02/12/2026: mục «đã soạn» phải kèm số đo sản lượng mới là xong phần máy (NTD-02)
         "san_luong_90_ngay": None if t == "CHUA_SOAN_TRUY_VAN" else {"tong": 50}}
        for i, t in enumerate(trang_thai)]}}


def test_dong_b_chua_soan_truy_van_la_viec_cua_he(tmp_path):
    dash = _phieu(tmp_path, [{"nhom": "b"}, {"nhom": "b"}], _dx("CHUA_SOAN_TRUY_VAN", "CHUA_SOAN_TRUY_VAN"))
    u, ai, v, lenh = cn.giac_quan(dash, HOM_NAY)[0][-1]
    assert ai == "🤖" and "2/2 đề xuất CHƯA soạn truy vấn" in v and "NTD-02" in v
    assert "kiem_san_luong_giam_sat.py" in lenh


def test_dong_b_da_soan_het_thi_trinh_bac_si(tmp_path):
    dash = _phieu(tmp_path, [{"nhom": "b"}], _dx("DA_SOAN"))
    assert cn.giac_quan(dash, HOM_NAY)[0][-1][1] == "👤"


def test_dong_b_mot_muc_chua_soan_van_la_viec_he(tmp_path):
    dash = _phieu(tmp_path, [{"nhom": "b"}, {"nhom": "b"}], _dx("DA_SOAN", "CHUA_SOAN_TRUY_VAN"))
    r = cn.giac_quan(dash, HOM_NAY)[0][-1]
    assert r[1] == "🤖" and "1/2" in r[2]


@pytest.mark.parametrize("de_xuat", [None, "hong", {cn.KHOA_DE_XUAT: {"chu_de": []}}])
def test_dong_b_tep_de_xuat_vang_hong_rong_giu_dong_cu(tmp_path, de_xuat):
    """Không đọc được đề xuất ⇒ giữ dòng 👤 cũ — chốt NTD-00 tự báo gói chưa đủ; không giấu việc thành 🤖 im lặng."""
    dash = _phieu(tmp_path, [{"nhom": "b"}], None if de_xuat == "hong" else de_xuat)
    if de_xuat == "hong":
        (dash / "watchlist.de-xuat.json").write_text("{hỏng", encoding="utf-8", newline="\n")
    r = cn.giac_quan(dash, HOM_NAY)[0][-1]
    assert r[1] == "👤" and "bác sĩ duyệt đề xuất" in r[2]


def test_dong_b_khai_da_soan_ma_khong_co_truy_van_van_la_viec_he(tmp_path):
    """Nhãn trạng thái không đủ: mục khai đã soạn mà `queries` rỗng ⇒ vẫn chưa có gì để bác sĩ duyệt."""
    dx = {cn.KHOA_DE_XUAT: {"chu_de": [{"thu_muc": "T", "trang_thai": "DA_SOAN", "queries": None}]}}
    dash = _phieu(tmp_path, [{"nhom": "b"}], dx)
    assert cn.giac_quan(dash, HOM_NAY)[0][-1][1] == "🤖"
