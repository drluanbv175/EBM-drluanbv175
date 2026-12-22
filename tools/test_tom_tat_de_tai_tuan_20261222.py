"""Chốt của `tools/tom_tat_de_tai_tuan.py` (22/12/2026) — cổng kẹt, thiếu gì, hạn gần; dữ liệu giả, không cần repo y khoa."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tom_tat_de_tai_tuan as T

GOC = Path(__file__).resolve().parent.parent
NAY = dt.datetime.now(T.GIO_VN).date()
MA = "de-tai-thu"


def _ngay(n: int) -> str:
    return T.vn(NAY + dt.timedelta(days=n))


def _luot(**doi) -> dict:
    st = {"study": MA, "khau_ht_cho_cong_truoc": [], "vo_khoa": [], "viec_he": [], "cho_toi_luot": [], "cho_nguoi": [],
          "goi_ky": [], "cong_chan_bao": [], "khong_do": [],
          "vi_tri": {"G0": "DA_KHOA", "G1": "KHOA_NGOAI_THU_TU", "G2": "CHO_KY", "G3": "DA_KHOA", "G4": "CHO_KY",
                     "G5": "KHAU_CAN_HOAN_THIEN", "G6": "CHUA_LAM_TIEP", "G7": "CHUA_TOI_LUOT", "G8": "CHUA_TOI_LUOT",
                     "G9": "CHUA_TOI_LUOT", "G10": "CHUA_TOI_LUOT"}}
    st.update(doi)
    return st


def _dung(tmp: Path, st: dict | None = None, capa: list | None = None, tien_do: object = "mac-dinh", luc: str | None = None):
    repo = tmp / T.TEN_REPO_Y_KHOA
    (repo / "state" / "governor").mkdir(parents=True)
    luc = luc or dt.datetime.now(dt.timezone.utc).isoformat()
    (repo / "state" / "governor" / "luot-gan-nhat.json").write_text(json.dumps(
        {"schema": T.SCHEMA_GOVERNOR, "luc": luc, "de_tai": [st or _luot()]}, ensure_ascii=False), encoding="utf-8")
    dt_dir = repo / "exports" / MA
    (dt_dir / "qms" / "CAPA").mkdir(parents=True)
    for c in capa or []:
        (dt_dir / "qms" / "CAPA" / f"{c['ma']}.json").write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
    if tien_do == "mac-dinh":
        tien_do = {"schema": T.SCHEMA_TIEN_DO, "cap_nhat": _ngay(-1), "giai_doan": [], "viec": []}
    if tien_do is not None:
        (dt_dir / "tien_do").mkdir()
        (dt_dir / "tien_do" / f"TIEN_DO_{MA}.json").write_text(json.dumps(tien_do, ensure_ascii=False), encoding="utf-8")
    return repo


def _tom(repo: Path) -> dict:
    luot, _, _ = T.doc_luot(repo, NAY)
    return T.tom_tat_de_tai(luot["de_tai"][0], repo, NAY)


def _hang(kq: dict, g: str) -> dict:
    return next(h for h in kq["cong"] if h["cong"] == g)


def test_cong_ket_gom_cho_ky_va_dang_hoan_thien_khong_gom_cho_luot(tmp_path):
    kq = _tom(_dung(tmp_path))
    assert kq["ket"] == ["G2", "G4", "G5"]
    assert [h["cong"] for h in kq["cong"]] == [f"G{i}" for i in range(10)]
    assert _hang(kq, "G0")["trang_thai"] == "đã khoá" and "xác nhận lại" in _hang(kq, "G1")["trang_thai"]


def test_vo_khoa_la_ket_du_vi_tri_dang_cho(tmp_path):
    st = _luot(vo_khoa=[{"nguon": "chuan_khoa", "mo_ta": "G6: khoá không đạt chuẩn"}])
    kq = _tom(_dung(tmp_path, st))
    assert "G6" in kq["ket"] and "vỡ khoá" in _hang(kq, "G6")["trang_thai"]
    assert _hang(kq, "G6")["thieu"] == ["khoá không đạt chuẩn"]


def test_cong_mo_lai_theo_capa_la_ket(tmp_path):
    capa = [{"ma": "CAPA-1", "trang_thai": "DANG_KHAC_PHUC", "han_xu_ly": "2099-01-31", "pham_vi": {"cong": ["G6", "G7"]},
             "van_de": {"mo_ta": "x"}}]
    st = _luot(viec_he=[{"nguon": "so_khoa", "mo_ta": "G6: đang mở có kiểm soát"}])
    kq = _tom(_dung(tmp_path, st, capa))
    assert "G6" in kq["ket"] and "CAPA" in _hang(kq, "G6")["trang_thai"]
    assert "G7" not in kq["ket"], "cổng chưa tới lượt không thành kẹt chỉ vì CAPA nhắc tên"


def test_thieu_gi_cua_cong_ket_neu_ten_viec_va_chu_ky(tmp_path):
    st = _luot(goi_ky=[{"gate": "G4", "vai": ["STATISTICIAN", "PI"]}], khau_ht_cho_cong_truoc=["G2", "G4"],
               viec_he=[{"nguon": "hoi_dong_cong", "mo_ta": "G4: soát lại bảng giả"}], cho_toi_luot=[
        {"nguon": "hoi_dong_cong", "mo_ta": "G5 G5-AUTO-04: Hồ sơ vận hành — chưa tới lượt: chờ G2"},
        {"nguon": "ma_tran_8nt", "mo_ta": "TN-KQ-01 (1 ô): chưa có dữ liệu — chưa tới lượt: thuộc G6 (chưa khoá)"},
        {"nguon": "hop_dong_sap", "mo_ta": "SAP đã đổi sau khi lập hợp đồng — chưa tới lượt: G4 chưa làm"}])
    kq = _tom(_dung(tmp_path, st))
    assert _hang(kq, "G5")["thieu"] == ["G5-AUTO-04: Hồ sơ vận hành"]
    assert "chờ G2, G4 khoá trước" in _hang(kq, "G5")["trang_thai"]
    assert _hang(kq, "G4")["thieu"] == ["chữ ký STATISTICIAN/PI (gói ký đã sẵn)", "soát lại bảng giả",
                                       "SAP đã đổi sau khi lập hợp đồng"]
    assert _hang(kq, "G6")["thieu"] == ["1 mục làm khi tới lượt"]


def test_han_doc_tu_so_tien_do_va_capa_sap_theo_ngay(tmp_path):
    td = {"schema": T.SCHEMA_TIEN_DO, "cap_nhat": _ngay(-1),
          "giai_doan": [{"ten": "Hồ sơ (G2, G4)", "den": _ngay(-3)}, {"ten": "Ký G2", "den": _ngay(50)},
                        {"ten": "Câu hỏi (G0)", "den": _ngay(-60)}],
          "viec": [{"id": "2", "ten": "Sắp tới", "ai": "may", "han": _ngay(30), "trang_thai": "chua"},
                   {"id": "1", "ten": "Quá hạn", "ai": "may", "han": _ngay(-3), "trang_thai": "cho_bs"},
                   {"id": "3", "ten": "Còn xa", "ai": "bs", "han": _ngay(31), "trang_thai": "chua"},
                   {"id": "4", "ten": "Đã xong", "ai": "bs", "han": _ngay(-9), "trang_thai": "xong"}]}
    capa = [{"ma": "CAPA-1", "trang_thai": "MO", "han_xu_ly": (NAY + dt.timedelta(days=5)).isoformat(),
             "pham_vi": {"cong": ["G5"]}, "van_de": {"mo_ta": "sửa"}},
            {"ma": "CAPA-0", "trang_thai": "DONG", "han_xu_ly": NAY.isoformat(), "pham_vi": {}, "van_de": {}}]
    kq = _tom(_dung(tmp_path, capa=capa, tien_do=td))
    assert [h["viec"].split(" ")[0] for h in kq["han_gan"]] == ["1", "CAPA-1", "2"]
    assert kq["han_gan"][0]["ai"] == "chờ bác sĩ quyết"
    assert kq["han_ke_tiep"]["viec"].startswith("3 ")
    assert _hang(kq, "G2")["han"] == NAY - dt.timedelta(days=3)
    assert _hang(kq, "G0")["han"] is None, "cổng đã khoá thì hạn giai đoạn không còn là việc"
    assert kq["khong_do"] == [] and kq["chua_biet_han"] == []


def test_khong_co_so_tien_do_noi_ra_nhung_khong_bao_luot_hong(tmp_path, capsys):
    repo = _dung(tmp_path, tien_do=None)
    kq = _tom(repo)
    assert kq["khong_do"] == [] and "chưa có tệp" in kq["chua_biet_han"][0]
    assert T.main(["--goc", str(tmp_path)]) == 1
    assert "⚪ Hạn chưa chắc" in capsys.readouterr().out


def test_so_tien_do_lau_khong_cap_nhat_thi_noi_ra(tmp_path):
    td = {"schema": T.SCHEMA_TIEN_DO, "cap_nhat": _ngay(-T.SO_TIEN_DO_CU_NGAY - 1), "giai_doan": [], "viec": []}
    assert "có thể đã xong" in _tom(_dung(tmp_path, tien_do=td))["chua_biet_han"][0]


@pytest.mark.parametrize("hong", ["vang", "json", "schema", "rong"])
def test_luot_vang_hong_rong_la_ma_2_khong_bao_gio_khong_ket(tmp_path, capsys, hong):
    repo = _dung(tmp_path)
    p = repo / "state" / "governor" / "luot-gan-nhat.json"
    if hong == "vang":
        p.unlink()
    else:
        p.write_text({"json": "{", "schema": json.dumps(
            {"schema": "khac", "luc": "2026-12-22T00:00:00+00:00", "de_tai": [_luot()]}), "rong": json.dumps(
            {"schema": T.SCHEMA_GOVERNOR, "luc": "2026-12-22T00:00:00+00:00", "de_tai": []})}[hong], encoding="utf-8")
    assert T.main(["--goc", str(tmp_path)]) == 2
    assert "KHÔNG ĐO ĐƯỢC" in capsys.readouterr().out


def test_luot_cu_qua_8_ngay_la_ma_2_va_noi_so_cu(tmp_path, capsys):
    luc = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=T.TOI_DA_TUOI_NGAY + 1)).isoformat()
    _dung(tmp_path, luc=luc)
    assert T.main(["--goc", str(tmp_path)]) == 2
    assert "bảng dưới là số cũ" in capsys.readouterr().out


def test_vi_tri_la_va_capa_hong_la_khong_do_duoc(tmp_path):
    st = _luot()
    st["vi_tri"]["G7"] = "MOI_LA"
    repo = _dung(tmp_path, st)
    (repo / "exports" / MA / "qms" / "CAPA" / "CAPA-9.json").write_text("{", encoding="utf-8")
    kq = _tom(repo)
    assert "⚪" in _hang(kq, "G7")["trang_thai"] and "G7" not in kq["ket"]
    assert any("CAPA-9.json" in k for k in kq["khong_do"]) and any("MOI_LA" in k for k in kq["khong_do"])
    assert T.ma_thoat([kq], None) == 2


def test_moi_cong_khoa_khong_han_la_ma_0(tmp_path):
    st = _luot(vi_tri={f"G{i}": "DA_KHOA" for i in range(11)})
    _dung(tmp_path, st)
    assert T.main(["--goc", str(tmp_path)]) == 0


def test_chi_doc_khong_doi_tep_nao(tmp_path):
    repo = _dung(tmp_path)

    def bam() -> dict:
        return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in repo.rglob("*") if p.is_file()}
    truoc = bam()
    T.main(["--goc", str(tmp_path)])
    assert bam() == truoc
    ma = (GOC / "tools" / "tom_tat_de_tai_tuan.py").read_text(encoding="utf-8")
    assert not re.search(r"write_text|write_bytes|open\(|subprocess|urllib|requests", ma)


def test_ngay_sai_khong_doan():
    assert T.doc_ngay("31/02/2027") is None and T.doc_ngay("tháng 3") is None and T.doc_ngay(None) is None
    assert T.doc_ngay("2027-01-31T00:00") == dt.date(2027, 1, 31) and T.doc_ngay("6/11/2026") == dt.date(2026, 11, 6)


def test_luot_tuan_goi_cong_cu_va_da_khai_quyen():
    lenh = "python3 tools/tom_tat_de_tai_tuan.py"
    skill = (GOC / "sync" / "scheduled-tasks" / "ebm-governor-nghien-cuu-tuan" / "SKILL.md").read_text(encoding="utf-8")
    khai = json.loads((GOC / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))
    assert f"`{lenh}`" in skill
    assert skill.index("luot --ghi") < skill.index(f"`{lenh}`") < skill.index("4. BÁO CÁO MỘT TRANG")
    assert lenh in khai["tac_vu"]["ebm-governor-nghien-cuu-tuan"]["lenh"]
