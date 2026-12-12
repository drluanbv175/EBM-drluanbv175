"""Chốt hồi quy G2 (12/12/2026) — nối ứng viên chứng cứ cho KHOẢNG TRỐNG vào bước chọn thẻ của gói duyệt tháng.

Bác sĩ, nguyên văn: «…với những chứng cứ được cập nhật hãy xây dựng tính tự động,với các khoảng trống cũng phải tự động hoàn
thiện giúp tôi…» và «Ghép G vào». Công cụ `tools/chon_ung_vien_khoang_trong.py` (thuần, không mạng, chỉ in) + bước 1d của
`sync/scheduled-tasks/goi-duyet-tuan-ebm/SKILL.md` + lệnh khai ở `sync/quyen-lich-nen.json`.

Dữ liệu GIẢ hoàn toàn (PMID 9xxxxxxx bịa, tiêu đề «Bài giả»); không gọi mạng (socket bị chặn ở các ca chạy main).
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import socket
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
LENH = "python3 tools/chon_ung_vien_khoang_trong.py"
SKILL = REPO / "sync" / "scheduled-tasks" / "goi-duyet-tuan-ebm" / "SKILL.md"
KHAI = REPO / "sync" / "quyen-lich-nen.json"


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


C = _nap("_g2_chon_uv_kt", "chon_ung_vien_khoang_trong.py")
KT = _nap("obsidian_khoang_trong", "obsidian_khoang_trong.py")
HOM_NAY = dt.date(2026, 12, 12)
SACH = "✓ không phát hiện rút bài (tra 2026-12-05)"


def UV(pmid, rut=SACH, loai="Phân tích gộp", nam=2025, tuyen="tong_quan"):
    return {"pmid": pmid, "rut": rut, "loai": loai, "nam": nam, "tieu_de": "Bài giả %s" % pmid, "tap_chi": "Tạp chí giả",
            "tuyen": tuyen, "khop": ["giả"]}


def NGUON(*uv, do_duoc=True, **kw):
    return dict({"do_duoc": do_duoc, "do_luc": "2026-12-05", "ung_vien": list(uv)}, **kw)


def TEP(ket, do_luc="2026-12-05"):
    return {"phien_ban": 1, "do_luc": do_luc, "ket": ket}


def _pmids(kq, khoa="vao"):
    return [x["pmid"] for x in kq[khoa]]


@pytest.fixture
def cam_mang(monkeypatch):
    """Mọi kết nối mạng ⇒ lỗi + ghi lại (công cụ phải ngoại tuyến)."""
    goi: list = []

    def _cam(*a, **k):
        goi.append(a[1:] if a else k)
        raise OSError("mạng bị cấm trong test G2")

    monkeypatch.setattr(socket.socket, "connect", _cam)
    monkeypatch.setattr(socket, "create_connection", _cam)
    return goi


# ───────────────────────────── luật lọc ─────────────────────────────
def test_sach_vao_chua_kiem_khong_vao_duong_tinh_sang_alerts():
    du = TEP({"PMID:91000001": NGUON(UV("92000001"), UV("92000002", rut="⚠️ chưa kiểm rút bài"),
                                     UV("92000003", rut="🔴 Retraction — notice PMID 92999999; ĐỌC PHÁN QUYẾT trước khi dùng"))})
    kq = C.chon(du, HOM_NAY, {}, set())
    assert kq["do_duoc"] is True
    assert _pmids(kq) == ["92000001"]
    assert [s["pmid"] for s in kq["source_unavailable"]] == ["92000002"]
    assert "chưa kiểm" in kq["source_unavailable"][0]["ly_do"]
    assert [a["pmid"] for a in kq["alerts"]] == ["92000003"]
    assert kq["dem"]["vao"] == 1 and kq["dem"]["alerts"] == 1 and kq["dem"]["source_unavailable"] == 1


@pytest.mark.parametrize("nhan", ["🔴 retracted — notice PMID 1", "Expression of concern (2026)", "bài đã rút năm 2025",
                                  "có quan ngại liêm chính"])
def test_moi_dau_duong_tinh_deu_sang_alerts(nhan):
    kq = C.chon(TEP({"PMID:91000001": NGUON(UV("92000001", rut=nhan))}), HOM_NAY, {}, set())
    assert _pmids(kq) == [] and [a["pmid"] for a in kq["alerts"]] == ["92000001"]


def test_bat_doi_xung_duong_tinh_o_mot_noi_thang_dau_sach_o_noi_khac():
    du = TEP({"PMID:91000001": NGUON(UV("92000001")),
              "PMID:91000002": NGUON(UV("92000001", rut="🔴 expression_of_concern — notice PMID 7"))})
    kq = C.chon(du, HOM_NAY, {}, set())
    assert _pmids(kq) == [] and [a["pmid"] for a in kq["alerts"]] == ["92000001"]


def test_do_duoc_false_va_khoa_nguon_la_thanh_source_unavailable():
    du = TEP({"PMID:91000001": NGUON(do_duoc=False, ly_do="không hỏi được PubMed (Errno 51)"),
              "DOI:10.1/gia": NGUON(UV("92000009")),
              "PMID:91000002": NGUON(UV("92000002"))})
    kq = C.chon(du, HOM_NAY, {}, set())
    su = {s["nguon"]: s for s in kq["source_unavailable"]}
    assert set(su) == {"PMID:91000001", "DOI:10.1/gia"}
    assert "Errno 51" in su["PMID:91000001"]["ly_do"] and su["PMID:91000001"]["pmid"] is None
    assert _pmids(kq) == ["92000002"]                 # ứng viên dưới khoá DOI KHÔNG lọt vào thẻ
    assert kq["dem"]["nguon_do_duoc"] == 1


@pytest.mark.parametrize("pmid", ["", None, "abc", "0123", "1234567890", "12 34"])
def test_khong_co_pmid_hop_le_la_source_unavailable(pmid):
    kq = C.chon(TEP({"PMID:91000001": NGUON(UV(pmid))}), HOM_NAY, {}, set())
    assert _pmids(kq) == [] and len(kq["source_unavailable"]) == 1
    assert "PMID hợp lệ" in kq["source_unavailable"][0]["ly_do"]


@pytest.mark.parametrize("nhan,tt", [
    ("✓ không phát hiện rút bài (tra 2026-11-12)", "sach"),          # đúng 30 ngày — còn hạn
    ("✓ không phát hiện rút bài (tra 2026-11-11)", "qua_han"),       # 31 ngày
    ("✓ không phát hiện rút bài (tra 2026-12-20)", "chua_kiem"),     # tương lai
    ("✓ không phát hiện rút bài", "chua_kiem"),                      # thiếu ngày
    ("✓ ok", "chua_kiem"),
    ("", "chua_kiem"),
    (None, "chua_kiem"),
])
def test_dau_kiem_rut_bai_phai_con_han(nhan, tt):
    assert C.phan_loai_rut(nhan, HOM_NAY)[0] == tt
    kq = C.chon(TEP({"PMID:91000001": NGUON(UV("92000001", rut=nhan))}), HOM_NAY, {}, set())
    assert (_pmids(kq) == ["92000001"]) is (tt == "sach")
    if tt != "sach":
        assert [s["pmid"] for s in kq["source_unavailable"]] == ["92000001"]


def test_da_co_trong_kho_khong_len_the_va_kho_khong_do_duoc_thi_khong_loai():
    du = TEP({"PMID:91000001": NGUON(UV("92000001"), UV("92000002"))})
    kq = C.chon(du, HOM_NAY, {}, {"92000002"})
    assert _pmids(kq) == ["92000001"] and [x["pmid"] for x in kq["da_co_trong_kho"]] == ["92000002"]
    kq2 = C.chon(du, HOM_NAY, {}, None)
    assert _pmids(kq2) == ["92000001", "92000002"] and kq2["kho_do_duoc"] is False


def test_pmid_xuat_hien_nhieu_nguon_gop_mot_dong_nguon_day_du():
    du = TEP({"PMID:91000001": NGUON(UV("92000001")), "PMID:91000002": NGUON(UV("92000001", rut="⚠️ chưa kiểm rút bài"))})
    kq = C.chon(du, HOM_NAY, {}, set())
    assert _pmids(kq) == ["92000001"] and kq["vao"][0]["nguon"] == ["PMID:91000001", "PMID:91000002"]
    assert kq["source_unavailable"] == []


# ───────────────────────────── thứ tự 🔴 → 🟡 → phần còn lại ─────────────────────────────
def test_thu_tu_do_roi_vang_roi_phan_con_lai():
    du = TEP({"PMID:91000001": NGUON(UV("92000001", loai="Guideline", nam=2026)),
              "PMID:91000002": NGUON(UV("92000002", loai="RCT", nam=2019)),
              "PMID:91000003": NGUON(UV("92000003")),
              "PMID:91000004": NGUON(UV("92000004")),
              "PMID:91000005": NGUON(UV("92000005"))})
    pl = {"PMID:91000001": {"loai": ["chua_du"], "nhom": "chua_du", "diem": 9},
          "PMID:91000002": {"loai": ["rut"], "nhom": "rut", "diem": 1},
          "PMID:91000003": {"loai": ["bat_dinh"], "nhom": "bat_dinh", "diem": 9},
          "PMID:91000004": {"loai": ["ap_dung_yeu"], "nhom": "ap_dung_yeu", "diem": 2}}
    kq = C.chon(du, HOM_NAY, pl, set())
    assert _pmids(kq) == ["92000002", "92000004", "92000001", "92000003", "92000005"]
    assert [v["nhom"] for v in kq["vao"]] == ["rut", "ap_dung_yeu", "chua_du", "bat_dinh", "khac"]
    assert [v["hang"] for v in kq["vao"]] == [1, 2, 3, 4, 5]


def test_trong_nhom_diem_roi_loai_bai_roi_nam_roi_pmid():
    du = TEP({"PMID:91000001": NGUON(UV("92000001", loai="RCT", nam=2026), UV("92000002", loai="Guideline", nam=2020),
                                     UV("92000003", loai="Guideline", nam=2024), UV("92000000", loai="Guideline", nam=2024)),
              "PMID:91000002": NGUON(UV("92000009", loai="RCT", nam=2018))})
    pl = {"PMID:91000001": {"loai": ["chua_du"], "nhom": "chua_du", "diem": 4},
          "PMID:91000002": {"loai": ["chua_du"], "nhom": "chua_du", "diem": 8}}
    kq = C.chon(du, HOM_NAY, pl, set())
    assert _pmids(kq) == ["92000009", "92000000", "92000003", "92000002", "92000001"]


def test_loai_theo_nguon_dung_ham_phan_loai_cua_obsidian():
    def M(idx, pmid, dec, grade, rut=False, tieu_de=None):
        return KT.MucVao(slug="A", idx=idx, tieu_de=tieu_de or "Mục giả %d" % idx, dec=dec, grade=grade, khoa=("PMID", pmid),
                         rut=rut)
    cd = KT.ChuDeVao(slug="A", cau_hoi="Câu hỏi giả", muc=(
        M(1, "91000001", "apply", "low"),                  # 🟡
        M(2, "91000002", "consider", "high", rut=True),    # 🔴
        M(3, "91000003", "notyet", "low"),                 # ⛔
        M(4, "91000004", "consider", "vlow"),              # ⚖
        M(5, "91000005", "apply", "high"),                 # ✅ — không phải khoảng trống
        M(6, "91000006", "apply", "low", tieu_de="Thuốc alpha cho tăng huyết áp"),
        M(7, "91000006", "notyet", "high", rut=True, tieu_de="Phẫu thuật beta cho sỏi thận")))
    pl = C.loai_theo_nguon(KT.gom_khoang_trong([cd]))
    assert {k: v["nhom"] for k, v in pl.items()} == {"PMID:91000001": "ap_dung_yeu", "PMID:91000002": "rut",
                                                     "PMID:91000003": "chua_du", "PMID:91000004": "bat_dinh",
                                                     "PMID:91000006": "rut"}
    assert pl["PMID:91000006"]["loai"] == ["rut", "ap_dung_yeu"]       # nhiều khoảng trống cùng nguồn ⇒ loại nặng nhất
    assert set(C.THU_TU_UU_TIEN) == set(KT.THU_TU_LOAI)               # Obsidian thêm loại mới ⇒ đỏ ở đây
    assert C.THU_TU_UU_TIEN[:2] == ("rut", "ap_dung_yeu")


# ───────────────────────────── ⚪ không đo được ─────────────────────────────
@pytest.mark.parametrize("du,mau", [
    (None, "sai khuôn"),
    ({"ket": []}, "sai khuôn"),
    ({"do_luc": "2026-12-05", "ket": {"PMID:1": {"ung_vien": []}}}, "sai khuôn"),
    (TEP({}, do_luc="hỏng"), "không ghi ngày"),
    (TEP({}, do_luc="2026-12-20"), "tương lai"),
    (TEP({}, do_luc="2026-11-11"), "CŨ"),
])
def test_tep_hong_sai_khuon_cu_la_khong_do_duoc(du, mau):
    kq = C.chon(du, HOM_NAY, {}, set())
    assert kq["do_duoc"] is False and mau in kq["ly_do"] and kq["vao"] == []
    assert C.ma_thoat(kq) == 2
    van = "\n".join(C.dinh_dang(kq))
    assert "KHÔNG ĐO ĐƯỢC" in van and "0 ứng viên đủ điều kiện" not in van


def test_tep_rong_nhung_hop_le_la_0_ung_vien_co_canh_bao_chu_khong_phai_het():
    kq = C.chon(TEP({}), HOM_NAY, {}, set())
    assert kq["do_duoc"] is True and kq["vao"] == []
    assert "KHÔNG có nghĩa là không có chứng cứ mới" in "\n".join(C.dinh_dang(kq))


def test_main_tep_thieu_la_trang_khong_phai_0_ung_vien(tmp_path, capsys, monkeypatch, cam_mang):
    monkeypatch.delenv(C.TEN_CO, raising=False)
    ma = C.main(["--goc", str(tmp_path)])
    ra = capsys.readouterr().out
    assert ma == 2 and "⚪ KHÔNG ĐO ĐƯỢC" in ra and "chưa có tệp" in ra
    assert "VÀO danh sách" not in ra and "0 ứng viên đủ" not in ra
    assert cam_mang == []


def test_main_tep_hong_json(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv(C.TEN_CO, raising=False)
    (tmp_path / "state").mkdir()
    (tmp_path / "state" / "khoang-trong-ung-vien.json").write_text("{hỏng", encoding="utf-8")
    assert C.main(["--goc", str(tmp_path)]) == 2
    assert "hỏng" in capsys.readouterr().out


def _ghi_tep_that(goc: Path, ket: dict, tuoi_ngay: int = 2) -> Path:
    ngay = (dt.date.today() - dt.timedelta(days=tuoi_ngay)).isoformat()
    for r in ket.values():
        for u in r.get("ung_vien") or []:
            if u.get("rut") == SACH:
                u["rut"] = "✓ không phát hiện rút bài (tra %s)" % ngay
    p = goc / "state" / "khoang-trong-ung-vien.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(TEP(ket, do_luc=ngay), ensure_ascii=False), encoding="utf-8")
    return p


def test_main_khong_doc_duoc_kho_la_ma_1_chua_phan_loai(tmp_path, capsys, monkeypatch, cam_mang):
    monkeypatch.delenv(C.TEN_CO, raising=False)
    _ghi_tep_that(tmp_path, {"PMID:91000001": NGUON(UV("92000001"))})
    ma = C.main(["--goc", str(tmp_path)])
    ra = capsys.readouterr().out
    assert ma == 1 and "CHƯA PHÂN LOẠI" in ra and "không có EBM-Dashboards" in ra and "PMID 92000001" in ra
    assert cam_mang == []


def test_main_day_du_in_thu_tu_va_ghi_chu_tran(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv(C.TEN_CO, raising=False)
    _ghi_tep_that(tmp_path, {"PMID:91000001": NGUON(UV("92000001")), "PMID:91000002": NGUON(UV("92000002"))})
    pl = {"PMID:91000002": {"loai": ["rut"], "nhom": "rut", "diem": 1},
          "PMID:91000001": {"loai": ["ap_dung_yeu"], "nhom": "ap_dung_yeu", "diem": 9}}
    monkeypatch.setattr(C, "doc_kho", lambda goc, du: (pl, set(), None))
    assert C.main(["--goc", str(tmp_path)]) == 0
    ra = capsys.readouterr().out
    assert ra.index("PMID 92000002") < ra.index("PMID 92000001")
    assert "Trần ≤ 7 thẻ là TỔNG" in ra and "KHÔNG tự chiếm chỗ" in ra and "Cần bác sĩ kiểm chứng" in ra
    assert C.main(["--goc", str(tmp_path), "--json"]) == 0
    js = json.loads(capsys.readouterr().out)
    assert [v["pmid"] for v in js["vao"]] == ["92000002", "92000001"] and "TỔNG" in js["tran_the"]


def test_doc_kho_goc_khong_co_dashboard_tra_ly_do():
    pl, kho, ly_do = C.doc_kho(Path("/khong-co-thu-muc-nay-g2"), TEP({}))
    assert pl is None and kho is None and "EBM-Dashboards" in ly_do


# ───────────────────────────── cờ ─────────────────────────────
@pytest.mark.parametrize("gt,ky_vong", [(None, "bao"), ("", "bao"), ("bao", "bao"), ("1", "bao"), (" BAO ", "bao"),
                                        ("0", "tat"), ("tat", "tat"), ("OFF", "tat"), ("khong", "tat"),
                                        ("ghi", "hong"), ("tắt", "hong"), ("yes please", "hong")])
def test_che_do_co(gt, ky_vong):
    assert C.che_do_co(gt) == ky_vong


def test_co_tat_va_co_hong_khong_liet_ke(tmp_path, capsys, monkeypatch):
    _ghi_tep_that(tmp_path, {"PMID:91000001": NGUON(UV("92000001"))})
    monkeypatch.setattr(C, "doc_kho", lambda goc, du: ({}, set(), None))
    monkeypatch.setenv(C.TEN_CO, "tat")
    assert C.main(["--goc", str(tmp_path)]) == 3
    ra = capsys.readouterr().out
    assert "TẮT" in ra and "92000001" not in ra
    monkeypatch.setenv(C.TEN_CO, "ghi-the")
    assert C.main(["--goc", str(tmp_path)]) == 2
    ra = capsys.readouterr().out
    assert "HỎNG" in ra and "92000001" not in ra
    monkeypatch.setenv(C.TEN_CO, "bao")
    assert C.main(["--goc", str(tmp_path)]) == 0
    assert "PMID 92000001" in capsys.readouterr().out


# ───────────────────────────── thẩm quyền lượt lịch (KN-08) ─────────────────────────────
def test_cong_cu_khong_mang_khong_ghi_tep(tmp_path, capsys, monkeypatch, cam_mang):
    """Lượt KHÔNG người trông: công cụ chỉ đọc + in — không mở mạng, không ghi/xoá tệp nào trong thư mục dữ liệu."""
    monkeypatch.delenv(C.TEN_CO, raising=False)
    _ghi_tep_that(tmp_path, {"PMID:91000001": NGUON(UV("92000001"), UV("92000002", rut="⚠️ chưa kiểm rút bài")),
                             "PMID:91000002": NGUON(do_duoc=False, ly_do="giả")})
    truoc = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    for argv in (["--goc", str(tmp_path)], ["--goc", str(tmp_path), "--json"]):
        assert C.main(argv) in (0, 1)
    capsys.readouterr()
    sau = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    assert sau == truoc
    assert cam_mang == []
    src = (REPO / "tools" / "chon_ung_vien_khoang_trong.py").read_text(encoding="utf-8")
    for cam in ("urllib", "requests", "http.client", "anthropic", "write_text(", "open(", "subprocess"):
        assert cam not in src, cam


def test_skill_buoc_1d_lenh_da_khai_quyen_lich():
    """SKILL quy trình gói duyệt có bước 1d gọi ĐÚNG lệnh đã khai ở sync/quyen-lich-nen.json (lượt lịch không bị cắt ngang),
    trần 7 chung, và lượt lịch KHÔNG gõ lượt tìm có mạng."""
    Q = _nap("_g2_qln", "quyen_lich_nen.py")
    sk = SKILL.read_text(encoding="utf-8")
    dong = [d for d in sk.splitlines() if d.startswith("1d.")]
    assert len(dong) == 1, "SKILL phải có đúng một bước 1d"
    d1 = dong[0]
    assert "`%s`" % LENH in d1
    for can in ("≤7 thẻ TỔNG", "🔴", "🟡", "ALERTS", "SOURCE_UNAVAILABLE", "không viết «0 ứng viên»", "bước 4",
                "EBM_GOI_DUYET_KHOANG_TRONG"):
        assert can in d1, can
    b3 = [d for d in sk.splitlines() if d.startswith("3. Chọn TỐI ĐA 7 thẻ")]
    assert len(b3) == 1 and "1d" in b3[0] and "CÙNG trần 7" in b3[0]
    lenh = Q.lenh_trong_skill(sk)
    assert LENH in lenh
    assert not any(c.startswith("python3 tools/tim_chung_cu_khoang_trong.py") for c in lenh)
    khai = json.loads(KHAI.read_text(encoding="utf-8"))
    tv = khai["tac_vu"]["goi-duyet-tuan-ebm"]
    assert LENH in tv["lenh"] and Q.ly_do_ghep(LENH) is None
    kq = Q.kiem(REPO, nen_tang="__khong_doi_chieu_may__", tac_vu=["cap-nhat-thang-ebm", "goi-duyet-tuan-ebm"])
    assert kq["thieu_khai"] == []


def test_han_dong_bo_voi_cong_cu_nguon():
    T = _nap("_g2_tim_kt", "tim_chung_cu_khoang_trong.py")
    S = _nap("_g2_so_xm", "so_xac_minh_nguon.py")
    assert C.HAN_TEP_NGAY == T.HAN_NGAY
    assert C.HAN_RUT_NGAY == S.HAN_RUT_BAI_NGAY
    assert KT.TEN_TEP_UNG_VIEN == "khoang-trong-ung-vien.json"
