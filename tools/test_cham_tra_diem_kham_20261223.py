# -*- coding: utf-8 -*-
"""Bộ chấm tra điểm khám trên sổ thật và đường báo ra hòm việc (23/12/2026). Ngoại tuyến, thẻ giả, mọi thư mục dưới tmp_path.

Sự cố gốc: bộ vàng trên sổ thật đỏ một câu mà không nơi nào báo, vì CI không có sổ nên tự bỏ qua; và bộ vàng chỉ hỏi «trong ba thẻ có thẻ nào liên quan
không» nên 79/80 câu đạt trong khi thẻ đứng đầu chỉ đúng một nửa. Ba điều phải giữ: phép chấm nhìn THẺ ĐẦU · tụt thì hòm việc có dòng · không đo được
không bao giờ thành «đạt»."""
from __future__ import annotations

import ast
import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import cham_tra_diem_kham as ch  # noqa: E402

LAO = "Lao và lao tiềm ẩn — sàng lọc, điều trị"
CAU = {"q": "lao tiềm ẩn điều trị thế nào", "dashboard": "(?i)lao", "the": "3HP"}


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, TOOLS / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


TD = _nap("_tdxv_cham", "tu_de_xuat_viec.py")


def the(i: int, topic: str, rec: str = "", dash: str = LAO, **k) -> dict:
    return {"id": "T%d" % i, "topic": topic, "recommendation": rec or topic, "decision": "apply", "provenance": "from_dashboard_master", "verification_status": "đã xác minh",
            "date_added": "2026-01-01", "source": {"title": dash, "pmid": str(100 + i)}, "gradeLevel": "mod", **k}


DUNG, SAI = the(1, "Lao tiềm ẩn: phác đồ 3HP là lựa chọn ưu tiên"), the(2, "Sàng lọc lao tiềm ẩn bằng IGRA trước thuốc sinh học")


# ── phép chấm nhìn thẻ đầu ────────────────────────────────────────────────────────────────────────────────────────────
def test_the_dau_dung_moi_la_dung():
    assert ch.ket_cuc(CAU, [dict(DUNG, _dung_y=True), SAI], [DUNG, SAI]) == "dung"
    assert ch.ket_cuc(CAU, [dict(SAI, _dung_y=True), DUNG], [DUNG, SAI]) == "sai_im_lang", "thẻ đúng đứng thứ hai không cứu được thẻ đầu sai"


def test_noi_ro_chua_co_khac_sai_im_lang():
    assert ch.ket_cuc(CAU, [dict(SAI, _dung_y=False)], [SAI]) == "noi_ro_khong_co"
    assert ch.ket_cuc(CAU, [], [SAI]) == "noi_ro_khong_co"
    assert ch.ket_cuc(CAU, [dict(SAI, _dung_y=False)], [DUNG, SAI]) == "co_ma_noi_chua_co", "sổ có thẻ đúng mà nói chưa có là một lỗi khác, phải đếm riêng"
    assert ch.ket_cuc(CAU, [dict(SAI, _dung_y=True, _chu_de_rieng=False)], [SAI]) == "noi_ro_khong_co", "thẻ lấy từ chủ đề khác cũng đã được nói ra trên màn hình"


def test_dung_ca_dashboard_lan_noi_dung():
    lac = the(3, "Phác đồ 3HP rút gọn", dash="Gút — điều trị")
    assert ch.ket_cuc(CAU, [dict(lac, _dung_y=True)], [lac]) == "sai_im_lang"


def test_viet_tat_cua_the_khong_lam_the_dung_thanh_lac_de():
    c = the(4, "HFrEF: bốn nhóm thuốc nền", dash="Tim mạch — tổng hợp")
    cau = {"q": "suy tim điều trị", "ky_vong": "trung", "the_phai_chua_mot_trong": ["suy tim"]}
    assert ch.loi_vang(cau, [c]) == []
    assert ch.loi_vang(cau, [the(5, "Gút: hạ acid uric", "Dùng thận trọng khi suy tim", dash="Gút — điều trị")]), "chữ chỉ nằm ở khuyến cáo không được tính là đúng đề"
    assert ch.loi_vang(cau, []) and ch.loi_vang({"q": "x", "ky_vong": "chua_giam_sat"}, [c])


# ── mốc ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
MOC = {"moc": {"tong": 200, "dung": 160, "sai_im_lang": 4}}


def _kq(dung=160, sai=4, dat=80):
    return {"vang": {"dat": dat, "tong": 80}, "the_dau": {"tong": 200, "dung": dung, "sai_im_lang": sai}}


def test_dat_moc_thi_im_va_tut_thi_noi_ly_do():
    assert ch.tut(_kq(), MOC) == []
    assert ch.tut(_kq(dung=151, sai=6), MOC) == [], "sổ đổi thì vài câu đổi chỗ, chưa gọi là tụt"
    assert "bộ vàng còn 79/80" in ch.tut(_kq(dat=79), MOC)[0]
    assert "sai mà không nói" in ch.tut(_kq(sai=7), MOC)[0]
    assert "chỉ đúng 149/200" in ch.tut(_kq(dung=149), MOC)[0]


def test_bo_cau_trong_kho_hop_le():
    d = json.loads(ch.BO_THE_DAU.read_text(encoding="utf-8"))
    cau = d["cau_hoi"]
    assert len({c["q"] for c in cau}) == len(cau) == d["moc"]["tong"] == sum(d["moc"][k] for k in ch.KET_CUC)
    assert {c["bo"] for c in cau} == set(d["nguon_goc"])
    assert d["trang_thai"] == "MAY_SOAN_CHUA_QUA_BAC_SI", "chỉ lời bác sĩ mới đổi được trạng thái này"
    assert not {c["q"] for c in cau} & {c["q"] for c in json.loads(ch.BO_VANG.read_text(encoding="utf-8"))["cau_hoi"] if "bac_si_duyet" not in c and c.get("moi")}
    for c in cau:
        assert c["dashboard"] and c["the"], c["q"]


# ── chạy trọn bằng dòng lệnh trên một gốc giả ─────────────────────────────────────────────────────────────────────────
@pytest.fixture
def goc(tmp_path, monkeypatch):
    (tmp_path / "EBM_MASTER").mkdir()
    (tmp_path / "tools").mkdir()
    q = tmp_path / "quality" / "eval" / "tra-diem-kham"
    q.mkdir(parents=True)
    dem = [the(10 + i, "%s: thuốc khởi trị" % b, dash="%s — điều trị" % b) for i, b in enumerate(("Gút", "COPD", "Hen", "Loãng xương", "Zona", "Vảy nến", "Glôcôm", "Trầm cảm"))]
    (tmp_path / "EBM_MASTER" / "EBM_MASTER.json").write_text(json.dumps({"evidence_cards": [DUNG, SAI, *dem]}, ensure_ascii=False), encoding="utf-8")
    (q / "bo-vang.json").write_text(json.dumps({"cau_hoi": [{"q": "lao tiềm ẩn", "ky_vong": "trung", "the_phai_chua_mot_trong": ["lao"]}]}, ensure_ascii=False), encoding="utf-8")
    (q / "thu-the-dau.json").write_text(json.dumps({"cau_hoi": [CAU], "moc": {"tong": 1, "dung": 1, "noi_ro_khong_co": 0, "co_ma_noi_chua_co": 0, "sai_im_lang": 0}}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(ch, "GOC", tmp_path)
    monkeypatch.setattr(ch, "BO_VANG", q / "bo-vang.json")
    monkeypatch.setattr(ch, "BO_THE_DAU", q / "thu-the-dau.json")
    monkeypatch.setattr(ch, "_van_tay", lambda goc=tmp_path, _g=ch._van_tay: _g(goc))
    return tmp_path


def test_do_ghi_roi_kiem(goc, capsys):
    assert ch.main(["--kiem"]) == 1, "chưa có ảnh chụp thì phải chấm"
    assert ch.main(["--ghi"]) == 0
    anh = ch.doc_anh(goc / "state")
    assert anh["duoi_moc"] == [] and anh["the_dau"]["dung"] == 1 and anh["vang"]["dat"] == 1
    assert ch.main(["--kiem"]) == 0
    so = goc / "EBM_MASTER" / "EBM_MASTER.json"
    so.write_text(so.read_text(encoding="utf-8") + " ", encoding="utf-8")
    assert ch.main(["--kiem"]) == 1, "sổ đổi thì ảnh chụp hết giá trị"


def test_nhan_chua_co_loi_duyet_khong_duoc_in_la_da_duyet(goc, capsys):
    """Bản đầu in «Bộ vàng (bác sĩ đã duyệt): 80/80» trong khi sáu câu còn chờ duyệt."""
    cau = [{"q": "lao tiềm ẩn", "ky_vong": "trung", "the_phai_chua_mot_trong": ["lao"], "bac_si_duyet": True},
           {"q": "lao tiềm ẩn chờ duyệt", "ky_vong": "trung", "the_phai_chua_mot_trong": ["lao"], "bac_si_duyet": False},
           {"q": "lao tiềm ẩn thiếu khoá", "ky_vong": "trung", "the_phai_chua_mot_trong": ["lao"]}]
    ch.BO_VANG.write_text(json.dumps({"cau_hoi": cau}, ensure_ascii=False), encoding="utf-8")
    ch.main(["--ghi"])
    ra = capsys.readouterr().out
    assert "bác sĩ đã duyệt nhãn của 1 câu" in ra
    assert "Nhãn chờ bác sĩ duyệt: lao tiềm ẩn chờ duyệt · lao tiềm ẩn thiếu khoá" in ra
    assert ch.doc_anh(goc / "state")["vang"]["chua_duyet"] == ["lao tiềm ẩn chờ duyệt", "lao tiềm ẩn thiếu khoá"]
    ch.BO_VANG.write_text(json.dumps({"cau_hoi": cau[:1]}, ensure_ascii=False), encoding="utf-8")
    ch.main([])
    assert "chờ bác sĩ duyệt" not in capsys.readouterr().out


def test_tut_tren_so_that_thi_ma_1_va_ghi_ly_do(goc, capsys):
    so = goc / "EBM_MASTER" / "EBM_MASTER.json"
    d = json.loads(so.read_text(encoding="utf-8"))
    d["evidence_cards"] = d["evidence_cards"][1:]          # mất thẻ đúng: công cụ không còn trả lời được
    so.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    assert ch.main(["--ghi"]) == 1
    assert ch.doc_anh(goc / "state")["duoi_moc"]
    assert "DƯỚI MỐC" in capsys.readouterr().out


def test_khong_co_so_la_chua_do_khong_phai_dat(goc, capsys):
    (goc / "EBM_MASTER" / "EBM_MASTER.json").unlink()
    assert ch.main([]) == 3
    assert ch.main(["--ghi"]) == 3
    assert not (goc / "state" / ch.ANH).exists()
    assert ch.main(["--kiem"]) == 0, "máy không có sổ thì tự sửa chữa không có việc gì để làm"
    assert "CHƯA ĐO ĐƯỢC" in capsys.readouterr().out


def test_anh_chup_hong_hay_sai_khuon_la_chua_co(tmp_path):
    (tmp_path / ch.ANH).write_text("{", encoding="utf-8")
    assert ch.doc_anh(tmp_path) is None
    (tmp_path / ch.ANH).write_text('{"schema": "khac/1"}', encoding="utf-8")
    assert ch.doc_anh(tmp_path) is None


def test_khong_phong_nen_duoi_pytest(monkeypatch):
    monkeypatch.setattr(ch.subprocess, "Popen", lambda *a, **k: pytest.fail("phóng tiến trình thật"))
    assert ch.phong_nen() is False


# ── hòm việc ──────────────────────────────────────────────────────────────────────────────────────────────────────────
GIO = dt.datetime(2026, 12, 23, 12, 0, tzinfo=dt.timezone(dt.timedelta(hours=7)))


def _anh(duoi=(), gio_truoc=1, van_tay="a"):
    return {"schema": ch.SCHEMA, "do_luc": (GIO - dt.timedelta(hours=gio_truoc)).isoformat(), "van_tay": van_tay, "duoi_moc": list(duoi)}


def test_giac_quan_tut_thi_len_uu_tien_1():
    r = TD.giac_quan_cham_tra_diem_kham(_anh(["bộ vàng còn 79/80 câu đạt"]), "a", GIO)
    assert [x[0] for x in r] == [1] and "79/80" in r[0][2]


def test_giac_quan_im_khi_dat_va_khi_vua_doi_so():
    assert TD.giac_quan_cham_tra_diem_kham(_anh(), "a", GIO) == []
    assert TD.giac_quan_cham_tra_diem_kham(_anh(gio_truoc=47), "b", GIO) == [], "lượt nền của phiên kế tiếp sẽ chấm lại"


def test_giac_quan_bao_khi_cu_hoac_chua_cham():
    assert "chưa chấm lại" in TD.giac_quan_cham_tra_diem_kham(_anh(gio_truoc=49), "b", GIO)[0][2]
    assert TD.giac_quan_cham_tra_diem_kham(_anh(gio_truoc=500), "a", GIO) == [], "sổ không đổi thì ảnh cũ vẫn đúng"
    assert "chưa được chấm" in TD.giac_quan_cham_tra_diem_kham(None, "a", GIO)[0][2]


def test_giac_quan_may_khong_co_so_la_khong_do_duoc(tmp_path, monkeypatch):
    chet = []
    monkeypatch.setattr(TD, "_ghi_chet", lambda lenh, ly_do: chet.append(ly_do))
    monkeypatch.setattr(TD, "REPO", tmp_path)
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "cham_tra_diem_kham.py").write_bytes((TOOLS / "cham_tra_diem_kham.py").read_bytes())
    assert TD.giac_quan_cham_tra_diem_kham() == []
    assert len(chet) == 1 and "không có sổ" in chet[0]


def test_duoc_goi_that_su():
    """Không ai gọi thì không tồn tại: `main` của hòm việc gọi giác quan, tự sửa chữa có mục phóng lượt chấm."""
    cay = ast.parse((TOOLS / "tu_de_xuat_viec.py").read_text(encoding="utf-8"))
    chinh = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    assert any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "giac_quan_cham_tra_diem_kham" for n in ast.walk(chinh))
    viec = _nap("_tsc_cham", "tu_sua_chua.py").VIEC_MAY
    muc = [v for v in viec if "tools/cham_tra_diem_kham.py" in v[1]]
    assert len(muc) == 1 and muc[0][1][-1] == "--kiem" and muc[0][2][-1] == "--phong-nen" and muc[0][3] is False
