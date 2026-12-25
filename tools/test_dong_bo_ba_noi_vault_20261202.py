"""Test chuỗi tự đồng bộ EndNote ↔ hệ ↔ Obsidian (02/12/2026).

Bác sĩ 02/12/2026: «Tiếp tục nâng cấp và hoàn thiện, đảm bảo tự động đồng bộ với hệ thống và với Endnote».
Kiểm HÀNH VI của ba mắt xích, ngoại tuyến, không đụng EndNote/vault thật:
  ① `khoa_ghi_endnote`: nhả khoá ghi THẬT ⇒ phóng `doi_chieu_ba_noi.py --phong-nen` (rào env/pytest/khoá tạm, nuốt lỗi);
  ② `doi_chieu_ba_noi.ghi_theo_su_kien`: ảnh chụp có NỘI DUNG mới ⇒ phóng làm mới vault; đo lại đúng một lần khi dữ liệu đổi giữa lúc đo;
  ③ `xuat_obsidian`: trang «Đồng bộ ba nơi» + thuộc tính `dong_bo_endnote` + `da_cu` theo vân tay + phóng ngược khi ảnh chụp cũ.
Không đo được ≠ đồng bộ ≠ lỗi: ảnh chụp vắng/EndNote không đọc được ⇒ ⚪, không bao giờ «đồng bộ».
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _tran(t: str) -> str:
    """Bỏ bí danh liên kết wiki (`[[x|tên]]`, `[[x\\|tên]]` → `[[x]]`): từ 16/12/2026 `xuat_obsidian.gan_ten_lien_ket` gắn tên đọc
    được cho liên kết chủ đề; khẳng định ở đây kiểm ĐÍCH liên kết, tên hiển thị có chốt riêng ở
    `test_obsidian_trinh_bay_khoa_hoc_20261216.py`."""
    return re.sub(r"\[\[([^\[\]|\\\n]+)\\?\|[^\[\]\n]*\]\]", r"[[\1]]", t)


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_dong_bo_dut", "xuat_obsidian.py")
DBN = _nap("obsidian_dong_bo_dut", "obsidian_dong_bo.py")
DC = _nap("doi_chieu_ba_noi_dong_bo_dut", "doi_chieu_ba_noi.py")
K = _nap("khoa_ghi_endnote_dong_bo_dut", "khoa_ghi_endnote.py")
HOM_NAY = dt.date(2026, 12, 2)
TZ = dt.timezone(dt.timedelta(hours=7))
BAY_GIO = dt.datetime(2026, 12, 2, 12, 0, 0, tzinfo=TZ)
TAG_AP, TAG_RUT = "★ Áp dụng", "⛔ Đã rút bài"
DASH_TIM = "WebDashboard_Tim_20261101.html"


# ───────────────────────────── dữ liệu giả ─────────────────────────────
def _chu_de(slug, tep, items):
    return X.ChuDe(slug=slug, tep=tep, sha="s" + slug, data={"meta": {"question": "Câu hỏi " + slug, "updated": "2026-11-01"},
                                                            "summary": {}, "items": items})


def _muc(pmid, dec="consider", grade="mod"):
    return {"title": "Mục " + pmid, "pmid": pmid, "decision": dec, "gradeLevel": grade, "source": "S"}


def _kho():
    return [_chu_de("Tim_20261101", DASH_TIM, [_muc("101", "apply"), _muc("102")]),
            _chu_de("Than_20261101", "WebDashboard_Than_20261101.html", [_muc("103", "apply"), _muc("102")])]


def _hang(khoa, tt, en="co", toan_van=True, sao="co", chu_de=(DASH_TIM,), so_ban_ghi=1):
    return {"id": DC.nhan_dinh_danh(khoa), "khoa": khoa, "chu_de": list(chu_de), "tieu_de": "T", "dat_sao": sao != "khong_dat",
            "endnote": en, "so_ban_ghi": so_ban_ghi, "toan_van": toan_van, "sao": sao, "rut_bai": tt == "rut_bai_con_apply",
            "obsidian": "co", "trang_thai": tt}


def _anh(hang, de_tai=None, en_do=True, he_do=True, do_luc="2026-12-02T11:00:00+07:00", dau_van="dv"):
    bang = {"hang": hang, "de_tai": de_tai or []}
    return {"phien_ban": DC.PHIEN_BAN, "do_luc": do_luc, "dau_van": dau_van,
            "he_chung_cu": {"do_duoc": he_do, "ly_do": "" if he_do else "không thấy dashboard"},
            "endnote": {"bat": True, "do_duoc": en_do, "ly_do": "" if en_do else "tệp .enl vắng", "so_ban_ghi": 1234 if en_do else None},
            "obsidian": {"bat": True, "do_duoc": True, "ly_do": ""}, "bang": bang, "vet": DC.sha16(bang)}   # `vet` thật như `chup()`


def _anh_that_tu_doi_chieu():
    """Ảnh chụp sinh bằng CHÍNH lõi `doi_chieu` (hợp đồng nhà sản xuất → bên trình bày): 101 có đủ EndNote/toàn văn/★ nhưng vault lần
    đo trước chưa có hồ sơ; 103 chưa có trong EndNote; 555 bị gắn «đã rút» (không có hồ sơ ở vault)."""
    ap = {"pmid:101": {"khoa": "pmid:101", "chu_de": [DASH_TIM], "tieu_de": "Mục 101", "dat_sao": True, "ten_vault": "PMID 101"},
          "pmid:103": {"khoa": "pmid:103", "chu_de": ["WebDashboard_Than_20261101.html"], "tieu_de": "Mục 103", "dat_sao": True,
                       "ten_vault": "PMID 103"},
          "pmid:555": {"khoa": "pmid:555", "chu_de": ["WebDashboard_Cu_20250101.html"], "tieu_de": "Mục 555", "dat_sao": True,
                       "ten_vault": "PMID 555"}}
    en = {"do_duoc": True, "ban_ghi": {"101": [{"rec": 5, "thung_rac": False, "so_tep": 1}],
                                       "555": [{"rec": 9, "thung_rac": False, "so_tep": 1}]},
          "tag": {"5": [TAG_AP], "9": [TAG_AP, TAG_RUT]}}
    bang = DC.doi_chieu(ap, [{"ma": "DT-1", "tltk": ["101", "777"]}], en, {"bat": True, "do_duoc": True, "nguon": set()},
                        tag_ap_dung=TAG_AP, tag_rut_bai=TAG_RUT)
    a = _anh([], do_luc="2026-12-02T11:00:00+07:00")
    a["bang"], a["vet"] = bang, DC.sha16(bang)
    return a


def _fm(van: str) -> str:
    return van.split("\n---\n", 1)[0]


HUB_101 = "%s/PMID 101.md" % X.THU_MUC_BANG_CHUNG
HUB_102 = "%s/PMID 102.md" % X.THU_MUC_BANG_CHUNG
HUB_103 = "%s/PMID 103.md" % X.THU_MUC_BANG_CHUNG


# ───────────────────────────── ① nhả khoá ghi EndNote ⇒ phóng đối chiếu ─────────────────────────────
def test_phong_doi_chieu_dung_lenh_va_ba_rao(monkeypatch):
    monkeypatch.delenv("EBM_KHONG_DOI_CHIEU_SAU_GHI", raising=False)
    goi = []
    assert K._phong_doi_chieu(spawner=goi.append, bo_qua=lambda: False) is True
    assert len(goi) == 1 and goi[0][0] == sys.executable and goi[0][-1] == "--phong-nen"
    assert Path(goi[0][1]).name == "doi_chieu_ba_noi.py" and Path(goi[0][1]).is_file()
    # rào 1: công tắc tắt
    monkeypatch.setenv("EBM_KHONG_DOI_CHIEU_SAU_GHI", "1")
    assert K._phong_doi_chieu(spawner=goi.append, bo_qua=lambda: False) is False
    monkeypatch.delenv("EBM_KHONG_DOI_CHIEU_SAU_GHI")
    # rào 2: dưới pytest / ngoài macOS (mặc định `_bo_qua`) ⇒ không phóng, kể cả có spawner
    assert K._phong_doi_chieu(spawner=goi.append) is False
    assert len(goi) == 1


def test_phong_doi_chieu_nuot_loi_khong_lam_hong_luot_ghi():
    def no(_lenh):
        raise OSError("không tạo được tiến trình")
    assert K._phong_doi_chieu(spawner=no, bo_qua=lambda: False) is False

    def bo_qua_no():
        raise RuntimeError("cảm biến hỏng")
    assert K._phong_doi_chieu(spawner=list().append, bo_qua=bo_qua_no) is False


def _ghi_khoa_cua_minh(tep: Path, pid: int | None = None):
    tep.write_text(json.dumps({"pid": pid or os.getpid(), "luc_epoch": 0, "ly_do": "thử"}), encoding="utf-8")


def test_tha_khoa_that_moi_phong_khoa_tam_hay_khoa_nguoi_khac_thi_khong(monkeypatch, tmp_path):
    that = tmp_path / "khoa-that.json"
    monkeypatch.setattr(K, "_TEP_KHOA_THAT", that)
    phong = []
    monkeypatch.setattr(K, "_phong_doi_chieu", lambda: phong.append(1) or True)
    _ghi_khoa_cua_minh(that)
    K._tha_khoa(that)
    assert not that.exists() and phong == [1], "nhả khoá ghi THẬT ⇒ phóng đúng một lần"
    tam = tmp_path / "khoa-tam.json"
    _ghi_khoa_cua_minh(tam)
    K._tha_khoa(tam)
    assert not tam.exists() and phong == [1], "khoá tạm (chốt hồi quy/test) ⇒ KHÔNG phóng"
    _ghi_khoa_cua_minh(that, pid=os.getpid() + 1)
    K._tha_khoa(that)
    assert that.exists() and phong == [1], "khoá của tiến trình khác ⇒ không nhả, không phóng"


def test_pham_vi_ghi_co_lenh_ghi_that_moi_phong_chay_kho_thi_khong(monkeypatch, tmp_path):
    that = tmp_path / "khoa-that.json"
    monkeypatch.setattr(K, "_TEP_KHOA_THAT", that)
    phong = []
    monkeypatch.setattr(K, "_phong_doi_chieu", lambda: phong.append(1) or True)
    with K.pham_vi_ghi():
        pass                                                     # chạy khô: không lệnh ghi nào
    assert phong == [] and not that.exists()
    with K.pham_vi_ghi():
        K.cho_phep_ghi_loi("EndNote", "nạp bản ghi", tep=that, dang_dung=lambda: False, thong_bao=lambda _s: None)
        K.cho_phep_ghi_loi("EndNote", "gắn thẻ", tep=that, dang_dung=lambda: False, thong_bao=lambda _s: None)
        assert that.exists() and phong == [], "giữa khối: còn giữ khoá, chưa phóng"
    assert not that.exists() and phong == [1], "hết khối có lệnh ghi ⇒ nhả khoá + phóng ĐÚNG MỘT lần"


# ───────────────────────────── ② ảnh chụp ⇒ làm mới vault ─────────────────────────────
def test_van_tay_noi_dung_bo_qua_gio_do_va_cot_obsidian():
    a = _anh([_hang("pmid:1", "dong_bo")], do_luc="2026-12-02T01:00:00+07:00")
    b = _anh([_hang("pmid:1", "thieu_obsidian")], do_luc="2026-12-02T09:00:00+07:00")
    b["obsidian"] = {"bat": True, "do_duoc": False, "ly_do": "khác"}
    b["bang"]["hang"][0]["obsidian"] = "thieu"
    assert DC.van_tay_noi_dung(a) == DC.van_tay_noi_dung(b), "giờ đo/cột Obsidian không làm vault ghi lại"
    c = _anh([_hang("pmid:1", "thieu_endnote", en="thieu", toan_van=None, sao="chua_xet")])
    assert DC.van_tay_noi_dung(a) != DC.van_tay_noi_dung(c)
    d = _anh([_hang("pmid:1", "dong_bo")], en_do=False)
    assert DC.van_tay_noi_dung(a) != DC.van_tay_noi_dung(d), "EndNote đo được → không đo được là nội dung khác"
    assert DC.van_tay_noi_dung(None) is None


def test_ghi_theo_su_kien_phong_khi_noi_dung_moi_khong_phong_khi_chi_do_lai(tmp_path):
    tep = tmp_path / "state" / "doi-chieu-ba-noi.json"
    chup, phong = [], []
    anh = [_anh([_hang("pmid:1", "thieu_endnote", en="thieu", toan_van=None, sao="chua_xet")])]

    def chup_fn():
        chup.append(1)
        return json.loads(json.dumps(anh[0]))

    kw = dict(chup_fn=chup_fn, dau_van_fn=lambda: "dv", phong_fn=lambda: phong.append(1) or True)
    kq = DC.ghi_theo_su_kien(tep, BAY_GIO, **kw)
    assert kq["da_ghi"] and not kq["do_lai"] and kq["phong"] and phong == [1] and chup == [1]
    kq = DC.ghi_theo_su_kien(tep, BAY_GIO, **kw)
    assert not kq["da_ghi"] and not kq["phong"] and phong == [1], "cùng nội dung, còn tươi ⇒ không ghi, không phóng"
    anh[0]["do_luc"] = "2026-12-02T20:00:00+07:00"
    kq = DC.ghi_theo_su_kien(tep, BAY_GIO + dt.timedelta(hours=8), **kw)
    assert kq["da_ghi"] and not kq["phong"] and phong == [1], "quá hạn ⇒ ghi lại ảnh chụp nhưng nội dung y hệt ⇒ vault KHÔNG làm mới"
    anh[0] = _anh([_hang("pmid:1", "dong_bo")], do_luc="2026-12-02T21:00:00+07:00")
    kq = DC.ghi_theo_su_kien(tep, BAY_GIO + dt.timedelta(hours=9), **kw)
    assert kq["da_ghi"] and kq["phong"] and phong == [1, 1], "bác sĩ vừa nạp bản ghi ⇒ nội dung mới ⇒ phóng làm mới vault"


def test_ghi_theo_su_kien_do_lai_dung_mot_lan_khi_du_lieu_doi_giua_luc_do(tmp_path):
    tep = tmp_path / "anh.json"
    chup = []

    def chup_fn():
        chup.append(1)
        return _anh([_hang("pmid:1", "dong_bo")], dau_van="cu" if len(chup) == 1 else "moi")

    kq = DC.ghi_theo_su_kien(tep, BAY_GIO, chup_fn=chup_fn, dau_van_fn=lambda: "moi", phong_fn=lambda: False)
    assert kq["do_lai"] and len(chup) == 2 and DC.doc_anh_chup(tep)["dau_van"] == "moi"
    assert kq["phong"] is False, "phong_fn trả False ⇒ báo đúng là chưa phóng"


def test_can_phong_lai_chua_bat_khong_bao_cu_co_anh_tuoi_thi_khong(tmp_path):
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards").mkdir(parents=True)
    tv = tmp_path / "EndNote" / "Thu vien.enl"
    assert DC.can_phong_lai(goc, BAY_GIO, thu_vien=None) is False, "chưa khai EndNote + chưa từng đo ⇒ chưa bật, không phải cũ"
    assert DC.can_phong_lai(goc, BAY_GIO, thu_vien=tv) is True, "đã khai EndNote mà chưa có ảnh chụp ⇒ cần đo"
    (goc / "state").mkdir()
    a = _anh([], do_luc=BAY_GIO.isoformat(), dau_van=DC.dau_van(goc, tv))
    (goc / "state" / DC.TEP_ANH_CHUP.name).write_text(json.dumps(a), encoding="utf-8")
    assert DC.can_phong_lai(goc, BAY_GIO + dt.timedelta(hours=1), thu_vien=tv) is False
    assert DC.can_phong_lai(goc, BAY_GIO + dt.timedelta(hours=DC.HAN_ANH_CHUP_GIO), thu_vien=tv) is True
    (goc / "EBM-Dashboards" / "WebDashboard_Moi.html").write_text("x", encoding="utf-8")
    assert DC.can_phong_lai(goc, BAY_GIO + dt.timedelta(hours=1), thu_vien=tv) is True, "dashboard mới ⇒ ảnh chụp lệch"


def test_phong_obsidian_lenh_dung_rao_cong_tac_va_pytest(monkeypatch):
    monkeypatch.delenv("EBM_KHONG_LAM_MOI_OBSIDIAN", raising=False)
    goi = []
    assert DC.phong_obsidian(spawner=goi.append) is True
    assert Path(goi[0][1]).name == "xuat_obsidian.py" and "--phong-nen" in goi[0] and goi[0][goi[0].index("--goc-du-lieu") + 1] == str(DC.REPO)
    assert DC.phong_obsidian() is False, "dưới pytest không phóng tiến trình thật"
    monkeypatch.setenv("EBM_KHONG_LAM_MOI_OBSIDIAN", "1")
    assert DC.phong_obsidian(spawner=goi.append) is False and len(goi) == 1


# ───────────────────────────── ③ trình bày ở vault ─────────────────────────────
def test_trang_khong_co_anh_chup_la_chua_do_duoc_khong_bao_gio_dong_bo():
    L = "\n".join(DBN.trang(None, lambda k: None, lambda k: "co", lambda d: None, DC.NHAN))
    assert "⚪ CHƯA ĐO ĐƯỢC" in L and "KHÔNG có nghĩa là đã đồng bộ" in L
    assert "## Cần xử lý" not in L and "Không có — mọi nguồn" not in L
    assert DBN.thuoc_tinh(None, lambda k: None) == {"do_duoc": False}


def test_trang_xep_rut_bai_dau_tien_tinh_lai_cot_obsidian_va_lien_ket_chu_de():
    hang = [_hang("pmid:3", "thieu_endnote", en="thieu", toan_van=None, sao="chua_xet"),
            _hang("pmid:1", "thieu_obsidian"),                       # vault lượt này CÓ hồ sơ ⇒ đồng bộ
            _hang("pmid:2", "thieu_obsidian"),                       # vault lượt này KHÔNG có ⇒ còn thiếu
            _hang("pmid:4", "rut_bai_con_apply", so_ban_ghi=2),
            _hang("pmid:5", "thieu_toan_van", toan_van=False, chu_de=("WebDashboard_La.html",))]
    anh = _anh(hang)
    goc = json.dumps(anh, sort_keys=True)
    ten = {"pmid:1": "PMID 1", "pmid:4": "PMID 4", "pmid:5": "PMID 5"}
    L = DBN.trang(anh, ten.get, lambda k: "chua-co", lambda d: "Tim_20261101" if d == DASH_TIM else None, DC.NHAN)
    van = "\n".join(L)
    assert json.dumps(anh, sort_keys=True) == goc, "chỉ trình bày — không sửa ảnh chụp đầu vào"
    can = van.split("## Cần xử lý (4)", 1)[1].split("\n## ", 1)[0]
    dong = [d for d in can.splitlines() if d.startswith("| ") and not d.startswith("| Nguồn")]
    assert [d.split(" | ")[0] for d in dong] == ["| [[PMID 4]]", "| PMID 3", "| [[PMID 5]]", "| PMID 2"]
    assert "🔴 " in dong[0] and "(2)" in dong[0], "rút bài lên đầu, có dấu đỏ, đếm bản ghi trùng"
    assert "[[Tim_20261101]]" in dong[1] and "WebDashboard_La.html" in dong[2] and "[[WebDashboard_La" not in dong[2]
    assert "**chưa**" in dong[2], "toàn văn chưa có ⇒ nói rõ"
    assert "PMID 1" not in can, "hồ sơ có ở vault lượt này ⇒ đồng bộ, không nằm trong «Cần xử lý»"
    tt = DBN.thuoc_tinh(anh, ten.get)
    assert tt["tong_ap_dung"] == 5 and tt["dong_bo"] == 1 and tt["can_xu_ly"] == 4 and tt["endnote_do_duoc"] is True


def test_trang_endnote_khong_do_duoc_va_kho_tom_tat_khong_do_duoc_deu_noi_ro():
    anh = _anh([_hang("pmid:1", "khong_do_duoc", en="khong_do", toan_van=None, sao="chua_xet")], en_do=False)
    van = "\n".join(DBN.trang(anh, lambda k: "PMID 1", lambda k: "khong-do-duoc", lambda d: None, DC.NHAN))
    assert "⚪ EndNote: KHÔNG ĐO ĐƯỢC" in van and "| EndNote | ⚪ không đo được |" in van
    assert "## Cần xử lý (0)" in van and "⚪ Không xét được" in van and "Không có — mọi nguồn" not in van
    assert "⚪ không đo được kho (không phải «chưa có»)" in van


def test_trang_he_chung_cu_khong_do_duoc_thi_khong_noi_dong_bo_het():
    anh = _anh([], he_do=False)
    van = "\n".join(DBN.trang(anh, lambda k: None, lambda k: "co", lambda d: None, DC.NHAN))
    assert "⚪ Hệ chứng cứ: KHÔNG ĐO ĐƯỢC" in van and "⚪ Không xét được" in van and "Không có — mọi nguồn" not in van
    du = "\n".join(DBN.trang(_anh([]), lambda k: None, lambda k: "co", lambda d: None, DC.NHAN))
    assert "Không có — mọi nguồn «Áp dụng» đã có trong EndNote" in du and "KHÔNG ĐO ĐƯỢC" not in du


def test_trang_cat_tran_noi_ro_va_bang_de_tai(monkeypatch):
    monkeypatch.setattr(DBN, "TOI_DA_HANG", 1)
    de_tai = [{"ma": "DT-1", "so_tltk": 3, "co_trong_endnote": 2, "chi_thung_rac": 0, "thieu": ["9"], "rut_bai": ["8"]},
              {"ma": "DT-2", "so_tltk": 4, "co_trong_endnote": None, "chi_thung_rac": None, "thieu": [], "rut_bai": []}]
    anh = _anh([_hang("pmid:1", "thieu_sao", sao="thieu"), _hang("pmid:2", "thieu_sao", sao="thieu")], de_tai=de_tai)
    van = "\n".join(DBN.trang(anh, lambda k: None, lambda k: "co", lambda d: None, DC.NHAN))
    assert "… và 1 nguồn khác" in van and DBN.LENH_XEM in van
    can = van.split("## Cần xử lý (2)", 1)[1].split("\n## ", 1)[0]
    assert [d.split(" | ")[0] for d in can.splitlines() if d.startswith("| ") and not d.startswith("| Nguồn")] == ["| PMID 1"], \
        "trần cắt ĐÚNG số hàng in ra"
    assert "| DT-1 | 3 | 2 | 0 | 1 | 🔴 1 |" in van and "| DT-2 | 4 | ⚪ | ⚪ | ⚪ | ⚪ |" in van


def test_dong_hub_cac_trang_thai():
    assert "⚪ chưa đo" in DBN.dong_hub(None, DC.NHAN)
    assert "⚪ không đo được" in DBN.dong_hub(_hang("pmid:1", "khong_do_duoc", en="khong_do", toan_van=None, sao="chua_xet"), DC.NHAN)
    ok = DBN.dong_hub(_hang("pmid:1", "dong_bo"), DC.NHAN)
    assert ok.startswith("**EndNote:** có · toàn văn có · ★ · ✅ ") and "[[Đồng bộ ba nơi]]" in ok
    assert "🔴" not in ok and "🟠" not in ok
    rut = DBN.dong_hub(_hang("pmid:1", "rut_bai_con_apply", so_ban_ghi=2), DC.NHAN)
    assert "· " + DC.NHAN["rut_bai_con_apply"] + " —" in rut and "(2 bản ghi)" in rut
    assert rut.count("🔴") == 1 and "✅" not in rut and "🟠" not in rut, "rút bài: đúng một dấu đỏ (từ nhãn), không xanh/cam"
    thieu = DBN.dong_hub(_hang("pmid:1", "thieu_endnote", en="thieu", toan_van=None, sao="chua_xet"), DC.NHAN)
    assert "chưa có" in thieu and "toàn văn" not in thieu and "🟠" in thieu and "**" not in thieu.split("**EndNote:**", 1)[1]
    hong = DBN.dong_hub(dict(_hang("pmid:1", "thieu_sao", sao="thieu"), so_ban_ghi="x"), DC.NHAN)
    assert "bản ghi)" not in hong and "thiếu ★" in hong, "số bản ghi hỏng không làm sập hồ sơ nguồn"
    assert "**" not in hong.split("**EndNote:**", 1)[1], "ô ★ in đậm ở bảng — trong dòng hồ sơ thì bỏ đậm (không lồng **)"


def test_dung_ban_sao_tu_anh_chup_that_cua_doi_chieu():
    """Đi trọn hợp đồng: lõi `doi_chieu` sinh ảnh chụp → `dung_ban_sao` trình bày (trang + thuộc tính + dòng ở hồ sơ nguồn)."""
    anh = _anh_that_tu_doi_chieu()
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=anh)
    assert a == X.dung_ban_sao(list(reversed(_kho())), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=anh), "tất định"
    f101, f103 = _fm(a[HUB_101]), _fm(a[HUB_103])
    assert '\ndong_bo_endnote: "dong_bo"' in f101, "ảnh chụp đo vault cũ (thiếu hồ sơ) — lượt này có ⇒ đồng bộ"
    assert '\ndong_bo_endnote: "thieu_endnote"' in f103
    assert "dong_bo_endnote" not in _fm(a[HUB_102]), "nguồn không «Áp dụng» không mang thuộc tính đồng bộ"
    assert "**EndNote:** có · toàn văn có · ★ · ✅ " in a[HUB_101] and "**EndNote:** chưa có" in a[HUB_103]
    trang = a[X.DUONG_DONG_BO]
    assert trang.startswith("---\n") and '\nloai: "chi-muc-dong-bo"' in _fm(trang) and "\ndo_duoc: true" in _fm(trang)
    can = _tran(trang.split("## Cần xử lý (", 1)[1].split("\n## ", 1)[0])
    assert can.startswith("2)") and can.index("PMID 555") < can.index("[[PMID 103]]"), "đã rút đứng trước thiếu EndNote"
    assert "[[Than_20261101]]" in can and "[[PMID 555]]" not in can, "PMID 555 không có hồ sơ ⇒ không bịa liên kết"
    assert "| DT-1 | 2 | 1 | 0 | 1 | — |" in trang
    assert X.lien_trang_dau("Đồng bộ ba nơi", X.DUONG_DONG_BO) in a[X.TEN_TRANG_DAU]
    assert "Áp dụng — chưa đồng bộ EndNote" in a["%s/%s" % (X.THU_MUC_CHI_MUC, X.BS.TEN_BANG_NGUON)]


def test_dung_ban_sao_khong_co_anh_chup_thi_chua_do_khong_phai_dong_bo():
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY)
    assert '\ndong_bo_endnote: "chua_do"' in _fm(a[HUB_101]) and "⚪ chưa đo" in a[HUB_101]
    assert "dong_bo_endnote" not in _fm(a[HUB_102])
    assert "⚪ Chưa đo được" in a[X.DUONG_DONG_BO] and "\ndo_duoc: false" in _fm(a[X.DUONG_DONG_BO])


def test_rut_bai_trong_endnote_gan_the_tren_ho_so_nguon():
    anh = _anh([_hang("pmid:101", "rut_bai_con_apply"), _hang("pmid:102", "thieu_sao", sao="thieu")])
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=anh)
    f = _fm(a[HUB_101])
    assert '"ebm/endnote-rut-bai"' in f and '\ndong_bo_endnote: "rut_bai_con_apply"' in f and "🔴" in a[HUB_101]
    assert '"ebm/endnote-rut-bai"' not in _fm(a[HUB_102])
    assert '\ndong_bo_endnote: "thieu_sao"' in _fm(a[HUB_102]), \
        "ảnh chụp có hàng ⇒ hiện trạng thái kể cả khi vault không đếm nguồn là «Áp dụng» (hai định nghĩa có thể lệch nhau)"


def test_ho_so_chi_co_doi_va_chu_de_ghi_bang_duong_dan():
    ds = [_chu_de("Tim_20261101", DASH_TIM, [{"title": "Mục DOI", "doi": "10.1000/abc", "decision": "apply", "gradeLevel": "mod",
                                              "source": "S"}])]
    anh = _anh([_hang("doi:10.1000/ABC", "thieu_toan_van", toan_van=False, chu_de=("EBM-Dashboards/" + DASH_TIM,))])
    a = X.dung_ban_sao(ds, [], X.NguonRut(), HOM_NAY, anh_doi_chieu=anh)
    hub = a["%s/DOI 10.1000_abc.md" % X.THU_MUC_BANG_CHUNG]
    assert '\ndong_bo_endnote: "thieu_toan_van"' in _fm(hub), "DOI viết hoa trong ảnh chụp vẫn khớp hồ sơ (cùng chuẩn hoá)"
    can = _tran(a[X.DUONG_DONG_BO].split("## Cần xử lý (1)", 1)[1])
    assert "[[DOI 10.1000_abc]]" in can and "[[Tim_20261101]]" in can, "chủ đề ghi bằng đường dẫn vẫn nối đúng ghi chú"


def test_khong_nap_duoc_doi_chieu_thi_ho_so_khong_mang_dong_endnote(monkeypatch):
    """DBN nạp được nhưng DC hỏng ⇒ `co_dong_bo` tắt: không thuộc tính, không dòng EndNote, không sập vì thiếu `DC.NHAN`."""
    monkeypatch.setattr(X, "DC", None)
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=_anh([_hang("pmid:101", "dong_bo")]))
    assert X.DUONG_DONG_BO not in a
    assert not any("dong_bo_endnote" in v or "**EndNote:**" in v for v in a.values())


def test_khong_nap_duoc_lop_dong_bo_thi_khong_co_gi_nua_voi(monkeypatch):
    monkeypatch.setattr(X, "DBN", None)
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=_anh([_hang("pmid:101", "dong_bo")]))
    assert X.DUONG_DONG_BO not in a and "Đồng bộ ba nơi]" not in a[X.TEN_TRANG_DAU]   # «X]» bắt cả [[X]] lẫn [X](…)
    assert not any("dong_bo_endnote" in v or "**EndNote:**" in v for v in a.values())


def test_khung_nhin_bases_dong_bo_chi_loc_trang_thai_can_xu_ly():
    bs = X.BS
    van = bs.bang_canh_nguon("04 Bằng chứng", co_dong_bo=True)
    khoi = van.split("Áp dụng — chưa đồng bộ EndNote", 1)[1].split("- type:", 1)[0]
    for t in bs.DONG_BO_CAN_XU_LY:
        assert t in khoi
    assert "khong_do_duoc" not in khoi and "chua_do" not in khoi and '== "dong_bo"' not in khoi, "không đo được ≠ chưa đồng bộ"
    assert khoi.split("order:", 1)[1].split()[:6] == ["-", "file.name", "-", "note.tac_gia_nam", "-", "note.dong_bo_endnote"], \
        "trạng thái ngay sau tên nguồn (mã + tác giả, năm)"
    assert set(bs.DONG_BO_CAN_XU_LY) == set(DBN.CAN_XU_LY) - {"thieu_obsidian"}, "hai danh sách trạng thái phải khớp"
    assert 'displayName: "Đồng bộ EndNote"' in van
    lech = van.split('name: "Lệch quyết định"', 1)[1].split("- type:", 1)[0]
    assert "note.dong_bo_endnote" in lech, "các khung nhìn khác của bảng nguồn cũng thấy cột đồng bộ"
    khong = bs.bang_canh_nguon("04 Bằng chứng")
    assert "dong_bo_endnote" not in khong and "chưa đồng bộ EndNote" not in khong


def _vault_moi(tmp_path, goc, **ghi_de):
    vault = tmp_path / "vault"
    vault.mkdir()
    mf = {"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tao_luc": "2026-12-02T10:00:00", "nguon": {}, "so_rut_sha": "",
          "tep": dict({rel: X.sha16(van) for rel, van in X.khung_nhin_bases().items()},
                      **{X.DUONG_BAN_DO_TRANG: "0" * 16, X.DUONG_DONG_BO: "0" * 16},
                      **({X.DUONG_THAY_DOI: "0" * 16} if X.TD is not None else {}),
                      **({X.DUONG_VIEC_CHO: "0" * 16} if X.VC is not None else {}),
                      # trang «Bản đồ vấn đề và khoảng trống» + «Khoảng trống và đề xuất nghiên cứu» (05/12/2026): thiếu trang ⇒ «cũ», cùng lý do
                      **({X.DUONG_KHOANG_TRONG: "0" * 16, X.DUONG_DE_XUAT: "0" * 16} if X.KT is not None else {}))}
    if X.VC is not None:                               # trang «Việc đang chờ» (03/12/2026) khớp hai bản chụp hiện tại của `goc`
        mf["viec_cho"] = {"van_tay": X.van_tay_viec_cho(goc)}
    if X.DCC is not None:                              # trang «Dòng chảy chứng cứ» có sẵn, khớp sổ cái/gói triển khai (05/12/2026)
        mf["tep"][X.DUONG_DONG_CHAY] = "0" * 16
        mf["dong_chay"] = {"van_tay": X.van_tay_dong_chay(goc)}
    if X.VD is not None:                               # lớp «Hồ sơ vấn đề lâm sàng» có sẵn, đúng khuôn hiện hành (05/12/2026)
        mf["van_de"] = {"phien_ban": X.VD.PHIEN_BAN}
    if X.KN is not None:                               # trang «Bản đồ kết nối chứng cứ» có sẵn (20/12/2026): cùng lý do
        mf["tep"][X.DUONG_KET_NOI_TRANG] = "0" * 16
        mf["ket_noi"] = {"phien_ban": X.KN.PHIEN_BAN}   # bố cục sơ đồ lập luận hiện hành (22/12/2026)
        mf["the_kham"], mf["ten_goi"] = {"phien_ban": X.TK.PHIEN_BAN}, X.sha16(X.doc_chu_ten_goi())   # thẻ khám nhanh, tên gọi khác (23/12/2026)
        mf["ly_do_kham"] = X.dau_ly_do_kham(X.doc_ly_do_kham())   # tìm theo lý do khám (23/12/2026)
        mf["hinh_anh"] = X.sha16(X.doc_chu_hinh_anh()) if X.doc_chu_hinh_anh() else ""   # bảng nối hình ảnh (25/12/2026)
    mf.update(ghi_de)
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    return vault


def test_da_cu_theo_van_tay_doi_chieu_va_trang_dong_bo(tmp_path):
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards").mkdir(parents=True)
    bg = dt.datetime(2026, 12, 2, 11, 0, 0)
    vault = _vault_moi(tmp_path, goc)
    assert X.da_cu(vault, goc, bg) == (False, ""), "chưa từng có ảnh chụp, manifest cũng không ⇒ không cũ"
    (goc / "state").mkdir()
    anh = _anh([_hang("pmid:1", "thieu_endnote", en="thieu", toan_van=None, sao="chua_xet")])
    (goc / "state" / DC.TEP_ANH_CHUP.name).write_text(json.dumps(anh), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, bg)
    assert cu and "đối chiếu" in vi_sao
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    mf["doi_chieu"] = {"van_tay": DC.van_tay_noi_dung(anh)}
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    assert X.da_cu(vault, goc, bg) == (False, "")
    anh["do_luc"] = "2026-12-02T23:00:00+07:00"                 # đo lại, kết quả y hệt
    (goc / "state" / DC.TEP_ANH_CHUP.name).write_text(json.dumps(anh), encoding="utf-8")
    assert X.da_cu(vault, goc, bg) == (False, ""), "chỉ đổi giờ đo ⇒ vault KHÔNG làm mới"
    del mf["tep"][X.DUONG_DONG_BO]
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, bg)
    assert cu is True and "trang đồng bộ ba nơi chưa có" in vi_sao


def test_phong_doi_chieu_neu_cu_chi_o_cay_chinh_va_nuot_loi(tmp_path):
    goi = []
    assert X.phong_doi_chieu_neu_cu(tmp_path, phong=lambda: goi.append(1) or True, can=lambda g: True) is False, "worktree/cây khác"
    assert X.phong_doi_chieu_neu_cu(X.DC.REPO, phong=lambda: goi.append(1) or True, can=lambda g: False) is False
    assert X.phong_doi_chieu_neu_cu(X.DC.REPO, phong=lambda: goi.append(1) or True, can=lambda g: True) is True and goi == [1]

    def no(_g):
        raise RuntimeError("hỏng")
    assert X.phong_doi_chieu_neu_cu(X.DC.REPO, phong=lambda: True, can=no) is False
    assert X.phong_doi_chieu_neu_cu(X.DC.REPO) is False, "dưới pytest không phóng thật"


def test_anh_chup_hong_khong_lam_sap_luot_dung(tmp_path):
    anh = _anh([{"khoa": None}, {"khoa": "pmid:101", "so_ban_ghi": "x"}, {}, "không phải dict"])
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=anh)
    assert X.DUONG_DONG_BO in a
    assert '\ndong_bo_endnote: "khong_do_duoc"' in _fm(a[HUB_101]), "hàng thiếu trạng thái ⇒ không đo được, KHÔNG đoán là đồng bộ"
    hong = _anh([_hang("pmid:101", "dong_bo")])
    hong["he_chung_cu"] = "chuỗi lạ"                            # trình bày ném lỗi ⇒ trang nói «HỎNG», lượt dựng vẫn xong
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, anh_doi_chieu=hong)
    t = a[X.DUONG_DONG_BO]
    assert "**hỏng**" in t and "\nanh_chup_hong: true" in _fm(t) and "\ndo_duoc: false" in _fm(t)
    (tmp_path / "state").mkdir()
    (tmp_path / "state" / DC.TEP_ANH_CHUP.name).write_text("{ không phải json", encoding="utf-8")
    assert X.doc_anh_doi_chieu(tmp_path) is None and X.van_tay_doi_chieu(tmp_path) is None


# ───────────── bảng đề tài: danh mục không đọc được ⇒ ⚪, nguồn danh mục + TLTK không định danh nói rõ (03/12/2026) ─────────────
def _trang_de_tai(de_tai) -> str:
    return "\n".join(DBN.trang(_anh([_hang("pmid:1", "dong_bo")], de_tai=de_tai), lambda k: None, lambda k: "co", lambda d: None, DC.NHAN))


def test_trang_de_tai_khong_doc_duoc_danh_muc_la_trang_khong_phai_0_thieu_0():
    van = _trang_de_tai([{"ma": "C1", "so_tltk": 0, "danh_muc_do_duoc": False, "ly_do_danh_muc": "không đọc được danh mục TLTK (X)",
                          "co_trong_endnote": None, "chi_thung_rac": None, "thieu": [], "rut_bai": []}])
    assert "| C1 | ⚪ không đọc được danh mục | ⚪ | ⚪ | ⚪ | ⚪ |" in van and "| C1 | 0 |" not in van
    assert "- C1: không đọc được danh mục TLTK (X)" in van and "không định danh (sách" not in van


def test_trang_de_tai_ghi_nguon_khong_dinh_danh_canh_bao_va_lenh_nap_khi_thieu():
    nguon = "DE_CUONG_NOP_HOI_DONG_C1.md (mục TÀI LIỆU THAM KHẢO)"
    van = _trang_de_tai([
        {"ma": "C1", "so_tltk": 57, "khong_dinh_danh": 3, "nguon_danh_muc": nguon, "danh_muc_do_duoc": True, "ly_do_danh_muc": "",
         "lenh_nap": "python3 tools/nap_endnote_de_tai.py --study C1", "co_trong_endnote": 55, "chi_thung_rac": 0,
         "thieu": ["1", "2"], "rut_bai": []},
        {"ma": "B2", "so_tltk": 4, "khong_dinh_danh": 0, "nguon_danh_muc": "DANH_MUC_TRICH_DAN_B2.json", "danh_muc_do_duoc": True,
         "ly_do_danh_muc": "đề cương hỏng — đã lùi nguồn", "lenh_nap": "x", "co_trong_endnote": 4, "chi_thung_rac": 0, "thieu": [],
         "rut_bai": []}])
    assert "| C1 | 57 (+3 không định danh) | 55 | 0 | 2 | — |" in van and "| B2 | 4 | 4 | 0 | 0 | — |" in van
    assert "- C1: danh mục từ `%s`; thiếu ⇒ `python3 tools/nap_endnote_de_tai.py --study C1` (chạy khô trước)" % nguon in van
    assert "- B2: danh mục từ `DANH_MUC_TRICH_DAN_B2.json`; ⚠ đề cương hỏng — đã lùi nguồn" in van and "`x`" not in van
    assert "không định danh (sách, văn bản quy phạm) không đối chiếu được" in van


def test_trang_de_tai_so_hong_trong_anh_chup_khong_lam_sap_luot_dung():
    van = _trang_de_tai([{"ma": "C1", "so_tltk": "abc", "khong_dinh_danh": "xyz", "co_trong_endnote": None, "thieu": []}])
    assert "| C1 | 0 | ⚪ | ⚪ | ⚪ | ⚪ |" in van
