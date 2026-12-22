# -*- coding: utf-8 -*-
"""Nối dây ba giác quan không ai gọi (21/12/2026, QĐ-4 — bác sĩ: «Duyệt theo khuyến nghị»).

Kiểm: giác quan trùng lặp EndNote và giác quan kho tóm tắt ↔ vault trong hòm việc (tách CHƯA BẬT / CHẾT / CÓ VIỆC theo KN-06);
`doi_chieu_tom_tat_vault --ghi` ghi đúng tệp trạng thái; hòm việc GỌI hai giác quan ở dòng thi hành; tác vụ kiểm tháng gọi
và khai quyền hai lệnh đo. Không đọc thư viện/vault thật — mọi đầu vào là bản giả.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, GOC / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


tdx = _nap("_tdx_noi_day", "tu_de_xuat_viec.py")
dct = _nap("_dct_noi_day", "doi_chieu_tom_tat_vault.py")
etl = _nap("_etl_noi_day", "endnote_trung_lap.py")


def _chet_moi(fn):
    """Chạy `fn` và trả (kết quả, các dòng giác quan chết MỚI ghi trong lúc chạy)."""
    truoc = len(tdx._GIAC_QUAN_CHET)
    kq = fn()
    return kq, list(tdx._GIAC_QUAN_CHET)[truoc:]


# ── Trùng lặp EndNote ────────────────────────────────────────────────────────────────────────────────────────────────────────
def _kq_trung(cum_nhom=(), cum_pdf=()):
    return {"nhom_trung_thanh_vien": list(cum_nhom), "pdf": {"cum": list(cum_pdf), "khong_do_duoc": {}}, "ma": 1}


def test_trung_lap_chua_khai_thu_vien_im_lang_khong_chet():
    kq, chet = _chet_moi(lambda: tdx.giac_quan_endnote_trung_lap(do_fn=lambda: (None, "chưa khai", True)))
    assert kq == [] and chet == []


def test_trung_lap_khai_ma_khong_doc_duoc_la_giac_quan_chet():
    kq, chet = _chet_moi(lambda: tdx.giac_quan_endnote_trung_lap(do_fn=lambda: (None, "tệp .enl vắng", False)))
    assert kq == [] and len(chet) == 1 and "trùng lặp thư viện EndNote" in chet[0]


def test_trung_lap_cam_bien_no_la_giac_quan_chet():
    def no():
        raise RuntimeError("hỏng")
    kq, chet = _chet_moi(lambda: tdx.giac_quan_endnote_trung_lap(do_fn=no))
    assert kq == [] and len(chet) == 1 and "RuntimeError" in chet[0]


def test_trung_lap_sach_khong_dong():
    kq, chet = _chet_moi(lambda: tdx.giac_quan_endnote_trung_lap(do_fn=lambda: (_kq_trung(), "", False)))
    assert kq == [] and chet == []


def test_trung_lap_pdf_mot_dong_gop_dem_dung():
    cum = [{"bam": "a", "kich_thuoc": 1048576, "so_tep": 2, "rec": [1]},
           {"bam": "b", "kich_thuoc": 2097152, "so_tep": 2, "rec": [2]},
           {"bam": "c", "kich_thuoc": 1048576, "so_tep": 2, "rec": [3, 4]}]
    kq = tdx.giac_quan_endnote_trung_lap(do_fn=lambda: (_kq_trung(cum_pdf=cum), "", False))
    assert len(kq) == 1
    uu, nhan, mo_ta, lenh, khai = kq[0]
    assert (uu, nhan) == (3, "👤") and khai == {"tham_quyen": "TQ-15"}
    assert "2 bản ghi gắn hai bản PDF giống hệt" in mo_ta and "1 PDF gắn vào ≥ 2 bản ghi" in mo_ta
    assert "≈ 4 MB" in mo_ta and "hệ không gỡ" in mo_ta
    assert lenh == "python3 tools/endnote_trung_lap.py"


def test_trung_lap_nhom_khac_ten_cung_ban_ghi_uu_tien_2():
    cum = [{"so_ban_ghi": 5, "nhom": [{"group_id": 7}, {"group_id": 9}]}]
    kq = tdx.giac_quan_endnote_trung_lap(do_fn=lambda: (_kq_trung(cum_nhom=cum), "", False))
    assert len(kq) == 1 and kq[0][0] == 2 and kq[0][1] == "👤" and "#7=#9" in kq[0][2]


def test_trung_lap_tep_mo_coi_chi_thanh_dong_khi_vuot_nguong():
    """22/12/2026: 464 tệp (562 MB) mồ côi trong thư viện thật không giác quan nào thấy. Dưới ngưỡng, hoặc không đo được ⇒ không dòng."""
    def do(mc):
        kq = _kq_trung()
        kq["pdf"]["mo_coi"] = mc
        return tdx.giac_quan_endnote_trung_lap(do_fn=lambda: (kq, "", False))
    nguong = tdx.NGUONG_MO_COI_MB * 1048576
    assert do({"so": 9, "byte": nguong - 1}) == [] and do(None) == []
    dong = do({"so": 464, "byte": nguong})
    assert len(dong) == 1 and dong[0][:2] == (3, "👤") and dong[0][4] == {"tham_quyen": "TQ-15"}
    assert "464 tệp PDF" in dong[0][2] and "hệ không tự xoá" in dong[0][2]
    ntd = _nap("_ntd_mo_coi", "nguyen_tac_duyet.py")
    ra, _ = ntd.chuan_hoa(dong, hom_nay=dt.date(2026, 12, 22))
    assert [x[1] for x in ra] == ["👤"] and ra[0][4]["goi"]["bon_tru"]["san_sang_quyet"] is True, ra


def test_trung_lap_ban_ghi_cung_ma_thanh_mot_dong_san_sang_quyet():
    """22/12/2026: 21 cặp bản ghi trùng do Sync không giác quan nào báo. Một dòng gộp, khai TQ-15, không sinh dòng 🤖 kèm."""
    kq = _kq_trung()
    kq["ban_ghi_trung"] = [[8101, 8103], [9921, 9950], [9922, 9951], [9923, 9952]]
    dong = tdx.giac_quan_endnote_trung_lap(do_fn=lambda: (kq, "", False))
    assert len(dong) == 1 and dong[0][:2] == (2, "👤") and dong[0][4] == {"tham_quyen": "TQ-15"}, dong
    assert "4 bài có ≥ 2 bản ghi" in dong[0][2] and "#8101=#8103" in dong[0][2] and "…" in dong[0][2] and "hệ không xoá" in dong[0][2]
    ra, _ = _nap("_ntd_ban_ghi_trung", "nguyen_tac_duyet.py").chuan_hoa(dong, hom_nay=dt.date(2026, 12, 22))
    assert [x[1] for x in ra] == ["👤"] and ra[0][4]["goi"]["bon_tru"]["san_sang_quyet"] is True, ra


def test_trung_lap_dong_nguoi_qua_ntd00_san_sang_quyet():
    """22/12/2026: hai dòng 👤 của giác quan này là GỠ DỮ LIỆU — khai TQ-15 và đủ bốn trụ NTD-00 (không sinh dòng 🤖
    «hoàn thiện gói duyệt» kèm theo). Lỗi đo trên hòm việc thật: dò chữ xếp vào TQ-10 rồi đòi «thao tác chỉ người làm»."""
    ntd = _nap("_ntd_noi_day", "nguyen_tac_duyet.py")
    cum_pdf = [{"bam": "a", "kich_thuoc": 1048576, "so_tep": 2, "rec": [1]}]
    cum_nhom = [{"so_ban_ghi": 5, "nhom": [{"group_id": 7}, {"group_id": 9}]}]
    dong = tdx.giac_quan_endnote_trung_lap(do_fn=lambda: (_kq_trung(cum_pdf=cum_pdf, cum_nhom=cum_nhom), "", False))
    assert len(dong) == 2
    ra, bc = ntd.chuan_hoa(dong, hom_nay=dt.date(2026, 12, 22))
    nguoi = [x for x in ra if x[1] == "👤"]
    assert len(nguoi) == 2 and not [x for x in ra if x[1] == "🤖"]
    for x in nguoi:
        assert x[4]["loai"] == "TQ-15", x[4]["loai"]
        bt = x[4]["goi"]["bon_tru"]
        assert bt["san_sang_quyet"] is True, bt["con_thieu"]
        assert ntd.kiem_bon_tru(bt) == []


def test_nhom_trung_ten_dong_nguoi_qua_ntd00_san_sang_quyet():
    """22/12/2026: dòng 👤 «nhóm cùng tên — gộp tay» của giác quan EndNote cũ cùng lỗi với dòng PDF trùng: dò chữ xếp
    TQ-10 rồi NTD-00 sinh dòng 🤖 «hoàn thiện gói duyệt» mãi. Gộp = xoá nhóm thừa ⇒ khai TQ-15, nêu thao tác người và
    khả năng khôi phục ⇒ đủ bốn trụ, không còn dòng 🤖."""
    ntd = _nap("_ntd_noi_day_nhom", "nguyen_tac_duyet.py")
    kq = {"do_duoc": True, "nhom_trung_ten": [{"ten": "EBM · Chủ đề X", "so_nhom": 2,
                                               "nhom": [{"group_id": 223, "so_ban_ghi": 38},
                                                        {"group_id": 229, "so_ban_ghi": 0}]}]}
    dong = [x for x in tdx.giac_quan_endnote(lambda: kq) if "nhóm cùng tên" in x[2]]
    assert len(dong) == 1 and dong[0][1] == "👤" and "(38 + 0 bài)" in dong[0][2]
    assert dong[0][4] == {"tham_quyen": "TQ-15"}
    assert "bác sĩ gộp tay" in dong[0][2] and "Groups › Delete Group" in dong[0][2] \
        and "không xoá bản ghi" in dong[0][2], "dòng phải nói người làm gì và xoá nhóm không mất bản ghi"
    ra, _bc = ntd.chuan_hoa(dong, hom_nay=dt.date(2026, 12, 22))
    assert not [x for x in ra if x[1] == "🤖"], [x[2] for x in ra if x[1] == "🤖"]
    nguoi = [x for x in ra if x[1] == "👤"]
    assert len(nguoi) == 1 and nguoi[0][4]["loai"] == "TQ-15"
    bt = nguoi[0][4]["goi"]["bon_tru"]
    assert bt["san_sang_quyet"] is True and ntd.kiem_bon_tru(bt) == [], bt["con_thieu"]

def test_do_theo_cau_hinh_chua_khai_tra_co_chua_khai(monkeypatch):
    class SkGia:
        @staticmethod
        def thu_vien_cau_hinh():
            return None
    monkeypatch.setattr(etl, "_nap", lambda ten, tep: SkGia)
    kq, loi, chua_khai = etl.do_theo_cau_hinh()
    assert kq is None and chua_khai is True and "chưa khai" in loi


def test_do_theo_cau_hinh_tep_vang_khong_phai_chua_khai(monkeypatch, tmp_path):
    class SkGia:
        @staticmethod
        def thu_vien_cau_hinh():
            return tmp_path / "khong-co.enl"
    monkeypatch.setattr(etl, "_nap", lambda ten, tep: SkGia)
    kq, loi, chua_khai = etl.do_theo_cau_hinh()
    assert kq is None and chua_khai is False and "vắng" in loi


# ── Kho tóm tắt ↔ vault ─────────────────────────────────────────────────────────────────────────────────────────────────────
BAY_GIO = dt.datetime(2026, 12, 21, 20, 0, tzinfo=dt.timezone(dt.timedelta(hours=7)))


def _bg(**k):
    d = {"luc": "2026-12-20T09:00+07:00", "do_duoc": True, "ma": 0, "ho_so_khong_nhan": 0, "muc_chinh_thieu_ho_so": 0,
         "ho_so_khong_ban": 0, "thieu_ve": 0, "hong": 0, "loi_cong": 0}
    d.update(k)
    return d


def _tv(bg, vault_co=True):
    return _chet_moi(lambda: tdx.giac_quan_tom_tat_vault(doc=lambda: bg, bay_gio=BAY_GIO, vault_co=vault_co))


def test_tom_tat_vault_chua_bat_obsidian_im_lang():
    kq, chet = _tv(None, vault_co=False)
    assert kq == [] and chet == []


def test_tom_tat_vault_chua_co_luot_do_la_chet():
    kq, chet = _tv(None)
    assert kq == [] and len(chet) == 1 and "chưa có lượt đo" in chet[0]


def test_tom_tat_vault_cu_qua_han_la_chet_khong_phai_khop():
    kq, chet = _tv(_bg(luc="2026-11-01T09:00+07:00"))
    assert kq == [] and len(chet) == 1 and "50 ngày" in chet[0]


def test_tom_tat_vault_vua_trong_han_khong_chet():
    kq, chet = _tv(_bg(luc="2026-11-12T09:00+07:00"))
    assert kq == [] and chet == []


def test_tom_tat_vault_luot_khong_do_duoc_la_chet():
    kq, chet = _tv(_bg(do_duoc=False, ma=2, loi="vault chưa có manifest"))
    assert kq == [] and len(chet) == 1 and "manifest" in chet[0]


def test_tom_tat_vault_thieu_moc_gio_la_chet():
    kq, chet = _tv(_bg(luc=None))
    assert kq == [] and len(chet) == 1 and "mốc giờ" in chet[0]


def test_tom_tat_vault_lech_ra_mot_dong_may_lam():
    kq, chet = _tv(_bg(ma=1, ho_so_khong_ban=2, thieu_ve=1))
    assert chet == [] and len(kq) == 1
    uu, nhan, mo_ta, lenh = kq[0]
    assert (uu, nhan) == (2, "🛎")
    assert "2 hồ sơ ghi «có bản» mà kho không có" in mo_ta and "1 cặp Word/PDF thiếu một vế" in mo_ta
    assert lenh == "python3 tools/doi_chieu_tom_tat_vault.py --ghi"


def test_ghi_trang_thai_va_ban_ghi(tmp_path):
    th = {"ma": 1, "so_ban": 10, "so_ho_so_co": 9, "bang": {"ho_so_khong_nhan": 1, "muc_chinh_thieu_ho_so": 0},
          "ho_so_khong_ban": ["x"], "cap": {"thieu_ve": []}, "hong": [], "loi_cong": [], "so_ho_so_doi_thua": 1}
    tep = dct.ghi_trang_thai(dct.ban_ghi_trang_thai(th, "", "2026-12-21T20:00+07:00"), tmp_path / "s" / "t.json")
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["do_duoc"] is True and d["ma"] == 1 and d["ho_so_khong_nhan"] == 1 and d["ho_so_khong_ban"] == 1
    assert not (tmp_path / "s" / "t.json.tam").exists()
    hong = dct.ban_ghi_trang_thai(None, "kho tóm tắt: vắng", "2026-12-21T20:00+07:00")
    assert hong["do_duoc"] is False and hong["ma"] == 2
    assert dct.TEP_TRANG_THAI == GOC / "state" / "doi-chieu-tom-tat-vault.json"


# ── Dây nối: hòm việc gọi, tác vụ tháng gọi + khai quyền ───────────────────────────────────────────────────────────────────
def _dong_thi_hanh(tep: Path) -> str:
    """Bỏ dòng chú thích để chốt khớp DÒNG THI HÀNH, không khớp chữ trong comment (CLAUDE.md §0.8)."""
    return "\n".join(l for l in tep.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#"))


def test_hom_viec_goi_hai_giac_quan_o_dong_thi_hanh():
    s = _dong_thi_hanh(GOC / "tools" / "tu_de_xuat_viec.py")
    assert re.search(r"^\s*de_xuat \+= giac_quan_endnote_trung_lap\(\)\s*$", s, re.M)
    assert re.search(r"^\s*de_xuat \+= giac_quan_tom_tat_vault\(\)\s*$", s, re.M)


def test_tac_vu_thang_goi_va_khai_quyen_hai_lenh():
    skill = (GOC / "sync" / "scheduled-tasks" / "kiem-tra-hoan-thien-he-thong-thang" / "SKILL.md").read_text(encoding="utf-8")
    quyen = json.loads((GOC / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))
    lenh = quyen["tac_vu"]["kiem-tra-hoan-thien-he-thong-thang"]["lenh"]
    for l in ("python3 tools/verify_dashboard_xss_hardening.py", "python3 tools/doi_chieu_tom_tat_vault.py --ghi"):
        assert f"`{l}`" in skill
        assert l in lenh
