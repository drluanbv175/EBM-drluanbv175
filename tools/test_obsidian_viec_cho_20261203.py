"""Trang «Việc đang chờ» — gương MỘT CHIỀU của hòm việc + Research Governor trong vault Obsidian (03/12/2026).

Bác sĩ (nguyên văn, 03/12/2026): «Làm A,B mở CAPA cho P1;Tiếp tục nâng cấp» — A = trang đọc một chiều «Việc đang chờ».

Chốt:
① đọc hai bản chụp CHỈ ĐỌC: vắng/hỏng/sai khuôn ⇒ ⚪ có lý do, không bao giờ thành «không còn việc» (KN-02, §0.2);
② trình bày: 🔴 vỡ khoá đứng đầu, gói ký theo ĐÚNG thứ tự, 👤 xếp theo mức ưu tiên (ổn định), ⏳ tách khỏi việc hôm nay, chữ trong
  dữ liệu không phá liên kết/bảng, giờ governor đổi sang giờ Việt Nam;
③ vân tay mức NGÀY: cùng nội dung trong cùng ngày ⇒ không ghi lại; sang ngày/đổi nội dung ⇒ làm mới; lý do ⚪ không vào vân tay;
④ nối vào `xuat_obsidian`: trang được dựng (cả khi không đưa bản chụp ⇒ ⚪), trang đầu có liên kết, thuộc tính khối Bases có THẬT
  trong khung YAML, `da_cu` báo cũ khi thiếu trang/vân tay lệch, mô-đun không nạp được ⇒ tắt trang mà lượt sinh vẫn chạy;
⑤ đường làm mới theo sự kiện: hòm việc sinh bảng xong ⇒ phóng `xuat_obsidian.py --phong-nen` (chỉ bảng chuẩn, có công tắc tắt).
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


VC = _nap("obsidian_viec_cho_dut", "obsidian_viec_cho.py")
X = _nap("xuat_obsidian_viec_cho_dut", "xuat_obsidian.py")
HV = _nap("hom_viec_mot_cua_viec_cho_dut", "hom_viec_mot_cua.py")
CHI_MUC = "01 Chỉ mục"


def viec(ai="👤", uu=2, ten="việc", lenh="python3 tools/x.py", loai="TQ-02", khuyen=None):
    v = {"ai": ai, "uu": uu, "viec": ten, "lenh": lenh, "loai": loai}
    if khuyen:
        v["goi"] = {"khuyen_nghi": khuyen}
    return v


def hom(viec_ds=None, sinh_luc="2026-12-03T16:31:35", chet=None, chua_do=None) -> dict:
    return {"sinh_luc": sinh_luc, "viec": viec_ds if viec_ds is not None else [], "chet": chet or [], "chua_do": chua_do or []}


def de_tai(ma="DT-A", **kw) -> dict:
    t = {"study": ma, "khau_dang_mo": "G2", "da_khoa": ["G0", "G1"], "ket_luan": "CHO_NGUOI", "goi_ky": [], "cho_nguoi": [],
         "cong_chan_bao": [], "cho_toi_luot": [], "vo_khoa": [], "viec_he": [], "khong_do": []}
    t.update(kw)
    return t


def gov(ds=None, luc="2026-12-03T09:14:00+00:00", **kw) -> dict:
    d = {"schema": VC.SCHEMA_GOVERNOR, "luc": luc, "de_tai": ds if ds is not None else [de_tai()], "khong_do_chung": [],
         "viec_he_chung": []}
    d.update(kw)
    return d


def ng(du_lieu, ten="x.json", loi=None):
    return VC.Nguon(ten, du_lieu, loi)


def trang(hv, gv, **kw) -> str:
    return "\n".join(VC.dung_trang(hv, gv, thu_muc_chi_muc=CHI_MUC, **kw))


def _ghi(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False), encoding="utf-8", newline="\n")


# ───────────────────────────── ① đọc ─────────────────────────────
def test_doc_hom_viec_vang_hong_sai_khuon_deu_khong_do_duoc(tmp_path):
    assert VC.doc_hom_viec(tmp_path) == VC.Nguon("state/hom-viec.json", None, "chưa có tệp")
    _ghi(tmp_path / "state" / "hom-viec.json", "{ khong phai json")
    assert VC.doc_hom_viec(tmp_path).loi.startswith("không đọc được")
    _ghi(tmp_path / "state" / "hom-viec.json", [1, 2])
    assert "không phải đối tượng" in VC.doc_hom_viec(tmp_path).loi
    _ghi(tmp_path / "state" / "hom-viec.json", {"sinh_luc": "2026-12-03T10:00:00", "viec": "x"})
    assert "`viec`" in VC.doc_hom_viec(tmp_path).loi
    _ghi(tmp_path / "state" / "hom-viec.json", {"sinh_luc": "hôm qua", "viec": []})
    assert "`sinh_luc`" in VC.doc_hom_viec(tmp_path).loi
    _ghi(tmp_path / "state" / "hom-viec.json", hom([viec()]))
    n = VC.doc_hom_viec(tmp_path)
    assert n.loi is None and n.du_lieu["viec"][0]["viec"] == "việc"


def test_doc_governor_tim_repo_y_khoa_va_kiem_khuon(tmp_path):
    goc = tmp_path / "goc"
    goc.mkdir()
    assert VC.doc_governor(goc).loi == "không thấy repo y khoa trên máy này"
    gy = goc / "medical-ebm-automation"
    (gy / "tools").mkdir(parents=True)
    assert VC.doc_governor(goc).loi == "chưa có tệp"
    tep = gy / "state" / "governor" / "luot-gan-nhat.json"
    _ghi(tep, gov(schema="khac/1"))
    assert "schema" in VC.doc_governor(goc).loi
    _ghi(tep, gov(luc="không phải giờ"))
    assert "`luc`" in VC.doc_governor(goc).loi
    _ghi(tep, gov(ds=[1]))
    assert "`de_tai`" in VC.doc_governor(goc).loi
    _ghi(tep, gov())
    n = VC.doc_governor(goc)
    assert n.loi is None and n.ten == "medical-ebm-automation/state/governor/luot-gan-nhat.json"
    # worktree: repo y khoa là ANH EM của thư mục dữ liệu
    wt = tmp_path / "wt"
    wt.mkdir()
    assert VC.tim_goc_y_khoa(wt) is None
    (tmp_path / "medical-ebm-automation" / "tools").mkdir(parents=True)
    assert VC.tim_goc_y_khoa(wt) == tmp_path / "medical-ebm-automation"


def test_khong_do_duoc_khong_bao_gio_thanh_khong_con_viec():
    hv, gv = ng(None, "state/hom-viec.json", "chưa có tệp"), ng(None, "g.json", "không thấy repo y khoa trên máy này")
    t = trang(hv, gv)
    assert "⚪ Không đọc được hòm việc (chưa có tệp) — mục này **không** có nghĩa là không còn việc" in t
    assert "⚪ Không đọc được lượt governor (không thấy repo y khoa trên máy này) — mục này **không** có nghĩa là không có gói ký" in t
    for cau in ("Không có việc 👤 trong bản chụp này", "Không có gói ký đang trình", "Không có việc chờ tới lượt",
                "Không có mục nào không đo được", "✅ đọc được"):
        assert cau not in t, cau
    d = VC.dem(hv, gv)
    assert set(d.values()) == {None}, "không đo được ⇒ số là None, KHÔNG phải 0"
    assert VC.ngay_do(hv, VC.KHOA_LUC_HOM_VIEC) is None


def test_governor_khong_co_de_tai_la_khong_do_duoc_khong_phai_khong_co_goi_ky():
    t = trang(ng(hom()), ng(gov(ds=[])))
    assert "⚪ Lượt governor không có đề tài nào — không phải «không có gói ký»" in t


# ───────────────────────────── ② trình bày ─────────────────────────────
def test_goi_ky_theo_dung_thu_tu_va_khong_ky_thay():
    g = de_tai("DT-C1a", goi_ky=[
        {"thu_tu": 2, "gate": "G4", "vai": ["STATISTICIAN", "PI"], "status": "READY_FOR_SIGNATURE",
         "ba_truc": {"ket": "DAT", "trang_thai": "DUOC_TRINH"}},
        {"thu_tu": 1, "gate": "G2", "vai": ["IRB"], "status": "READY_FOR_IRB_SUBMISSION",
         "ba_truc": {"ket": "DAT", "trang_thai": "DUOC_TRINH"}}])
    t = trang(ng(hom()), ng(gov([g])))
    h1 = t.index("| 1 | G2 | IRB | `READY_FOR_IRB_SUBMISSION` | DUOC_TRINH (DAT) |")
    h2 = t.index("| 2 | G4 | STATISTICIAN, PI | `READY_FOR_SIGNATURE` | DUOC_TRINH (DAT) |")
    assert h1 < h2, "gói ký phải theo thứ tự `thu_tu`, không theo thứ tự trong tệp"
    assert "trang này không ký, không «cho qua»" in t
    assert "- Khâu đang mở: **G2** · đã khoá: G0, G1 · kết luận lượt: `CHO_NGUOI`" in t


def test_vo_khoa_luon_dung_dau_truoc_goi_ky():
    g = de_tai("DT-A", vo_khoa=[{"nguon": "so_khoa", "mo_ta": "G1 khoá bị phá", "lenh": "python3 tools/so_khoa.py kiem"}])
    t = trang(ng(hom()), ng(gov([g])))
    assert "## 🔴 Vỡ khoá — cần xử trí trước mọi việc khác" in t
    assert t.index("🔴 Vỡ khoá") < t.index("## 1. Gói ký")
    assert "- `DT-A` · G1 khoá bị phá — đo lại: `python3 tools/so_khoa.py kiem`" in t
    assert "Vỡ khoá" not in trang(ng(hom()), ng(gov())), "không vỡ khoá ⇒ không có mục 🔴"


def test_viec_bac_si_xep_theo_uu_tien_on_dinh_va_bieu_tuong():
    ds = [viec(uu=2, ten="B vàng"), viec(uu=0, ten="A đỏ"), viec(uu=2, ten="C vàng"), viec(uu=1, ten="D cam"),
          viec(ai="🛎", uu=0, ten="E chuông"), viec(ai="🤖", ten="F máy")]
    t = trang(ng(hom(ds)), ng(gov()))
    muc2 = t[t.index("## 2."):t.index("## 3.")]
    thu_tu = [muc2.index(s) for s in ("🔴 A đỏ", "🟠 D cam", "🟡 B vàng", "🟡 C vàng")]
    assert thu_tu == sorted(thu_tu), "uu 0 → 1 → 2; cùng mức giữ thứ tự gốc"
    assert "E chuông" not in muc2 and "F máy" not in muc2, "mục 2 chỉ có việc 👤"
    muc5 = t[t.index("## 5."):t.index("## 6.")]
    assert "🛎 máy làm được nhưng chưa ai chạy: **1** · 🤖 máy tự lo: **1**." in muc5 and "- 🛎 E chuông" in muc5


def test_khuyen_nghi_va_lenh_do_lai_kem_viec():
    t = trang(ng(hom([viec(ten="Ký G2", khuyen="ký khi gói ký được trình", lenh="cd y && python3 tools/a.py --gate G2")])),
              ng(gov()))
    assert "- 🟡 Ký G2 · `TQ-02`\n  - Khuyến nghị của hệ: ký khi gói ký được trình\n  - Đo lại/xem: `cd y && python3 tools/a.py --gate G2`" in t


def test_cho_toi_luot_tach_khoi_viec_nguoi_co_vai_va_cong_chan():
    g = de_tai("DT-A",
               cho_nguoi=[{"nguon": "hoi_dong_cong", "mo_ta": "G2 thiếu xác nhận", "lenh": "l1", "vai": "PI"}],
               cong_chan_bao=[{"nguon": "nguyen_tac_cong", "mo_ta": "G3 đang chặn", "lenh": "l2"}],
               cho_toi_luot=[{"nguon": "hoi_dong_cong", "mo_ta": "G5 việc quản trị dữ liệu", "lenh": "l3", "vai": "DATA_MANAGER"}])
    t = trang(ng(hom()), ng(gov([g])))
    muc3, muc4 = t[t.index("## 3."):t.index("## 4.")], t[t.index("## 4."):t.index("## 5.")]
    assert "- **[PI]** G2 thiếu xác nhận — đo lại: `l1`" in muc3
    assert "- 🔔 cổng chặn — bác sĩ quyết mở/cho qua · G3 đang chặn — đo lại: `l2`" in muc3
    assert "G5 việc quản trị dữ liệu" not in muc3
    assert "### `DT-A` (1)" in muc4 and "- **[DATA_MANAGER]** G5 việc quản trị dữ liệu — đo lại: `l3`" in muc4


def test_chu_trong_du_lieu_khong_pha_lien_ket_bang_hay_khoi_ma():
    ds = [viec(ten="xem [[Trang lạ]] | cột\nxuống dòng", lenh="echo `rm` | x")]
    g = de_tai("DT-A", goi_ky=[{"thu_tu": 1, "gate": "G2", "vai": ["IRB|X"], "status": "A|B", "ba_truc": {}}])
    t = trang(ng(hom(ds)), ng(gov([g])))
    assert "[[Trang lạ]]" not in t and "xem [Trang lạ] ¦ cột xuống dòng" in t
    assert "`echo 'rm' ¦ x`" in t, "dấu «`» trong lệnh không được đóng khối mã sớm; «|» không phá bảng"
    dong_bang = [d for d in t.splitlines() if d.startswith("| 1 | G2 |")]
    assert dong_bang and dong_bang[0].count("|") == 6


def test_cat_dong_dai_co_dau_lung_nhung_khong_cat_lenh():
    dai, lenh = "x" * (VC.TOI_DA_KY_TU + 50), "python3 tools/a.py " + "y" * 700
    t = trang(ng(hom([viec(ten=dai, lenh=lenh)])), ng(gov()))
    assert ("x" * (VC.TOI_DA_KY_TU - 1) + "…") in t and dai not in t
    assert "`%s`" % lenh in t, "lệnh đo lại phải chạy được ⇒ không cắt"


def test_gio_governor_doi_sang_gio_viet_nam_ke_ca_qua_nua_dem():
    hv, gv = ng(hom(sinh_luc="2026-12-03T16:31:35")), ng(gov(luc="2026-12-02T18:30:00+00:00"))
    t = trang(hv, gv)
    assert "| 03/12/2026 16:31 | ✅ đọc được |" in t, "hòm việc không múi giờ ⇒ ghi nguyên giờ máy"
    assert "| 03/12/2026 01:30 (giờ Việt Nam) | ✅ đọc được |" in t
    assert VC.ngay_do(gv, VC.KHOA_LUC_GOVERNOR) == "2026-12-03", "18:30 UTC ngày 02 = 01:30 ngày 03 giờ Việt Nam"
    assert VC.ngay_do(hv, VC.KHOA_LUC_HOM_VIEC) == "2026-12-03"


def test_khong_do_gom_ca_hai_nguon():
    g = de_tai("DT-A", khong_do=[{"nguon": "buoc_dang_mo", "mo_ta": "không đo được khâu đang mở (mã 2)", "lenh": ""}])
    t = trang(ng(hom(chet=["giác quan X chết"], chua_do=["mục Y"])),
              ng(gov([g], khong_do_chung=[{"nguon": "list_studies", "mo_ta": "không liệt kê được đề tài"}])))
    muc6 = t[t.index("## 6."):]
    for s in ("- Hòm việc · giác quan: giác quan X chết", "- Hòm việc · mục: mục Y",
              "- `DT-A` · không đo được khâu đang mở (mã 2)", "- không liệt kê được đề tài"):
        assert s in muc6, s
    assert VC.dem(ng(hom(chet=["a"], chua_do=["b"])), ng(gov([g])))["so_khong_do"] == 3


def test_lien_ket_de_tai_chi_khi_ben_goi_cho_ten_ghi_chu():
    t = trang(ng(hom()), ng(gov([de_tai("DT-A"), de_tai("DT-B")])), ten_ghi_chu_de_tai=lambda ma: ma if ma == "DT-A" else None)
    assert "### [[DT-A]]" in t and "### `DT-B`" in t


# ───────────────────────────── ③ vân tay ─────────────────────────────
def test_van_tay_muc_ngay_va_khong_phu_thuoc_ly_do_khong_do_duoc():
    def vt(hv, gv):
        return VC.van_tay(hv, gv, thu_muc_chi_muc=CHI_MUC)
    goc = vt(ng(hom([viec()], sinh_luc="2026-12-03T08:00:00")), ng(gov(luc="2026-12-03T01:00:00+00:00")))
    assert vt(ng(hom([viec()], sinh_luc="2026-12-03T16:31:00")), ng(gov(luc="2026-12-03T09:14:00+00:00"))) == goc, \
        "đo lại cùng ngày, nội dung y hệt ⇒ cùng vân tay (vault không ghi lại mỗi lần mở phiên)"
    assert vt(ng(hom([viec()], sinh_luc="2026-12-04T08:00:00")), ng(gov(luc="2026-12-03T01:00:00+00:00"))) != goc, "sang ngày mới"
    assert vt(ng(hom([viec(ten="khác")], sinh_luc="2026-12-03T08:00:00")), ng(gov(luc="2026-12-03T01:00:00+00:00"))) != goc
    a = vt(ng(None, "state/hom-viec.json", "chưa có tệp"), ng(None, "g", "không thấy repo y khoa trên máy này"))
    b = vt(ng(None, "state/hom-viec.json", "không đọc được (OSError)"), ng(None, "g", "chưa có tệp"))
    assert a == b, "đổi lý do «không đo được» không phải dữ liệu mới"
    assert a != vt(ng(hom()), ng(None, "g", "chưa có tệp")), "đọc được ↔ không đọc được ⇒ làm mới"


def test_trang_tat_dinh():
    hv, gv = ng(hom([viec(), viec(uu=0, ten="z")])), ng(gov([de_tai("DT-A", cho_nguoi=[{"mo_ta": "m", "vai": "PI"}])]))
    assert trang(hv, gv) == trang(hv, gv)


# ───────────────────────────── ④ nối vào xuat_obsidian ─────────────────────────────
def _cd(ten_tep):
    return X.ChuDe(slug=X.slug_chu_de(ten_tep), tep=ten_tep, sha="s", data={"meta": {"question": "Câu hỏi"}, "summary": {}, "items": []})


def test_dung_ban_sao_co_trang_lien_ket_o_trang_dau_va_thuoc_tinh_cho_bases():
    hv, gv = ng(hom([viec(uu=1, ten="Ký G2")])), ng(gov([de_tai("DT-THU")]))
    de = [X.NC.DeTai(ma="DT-THU", do_duoc=True)] if X.NC is not None else None
    a = X.dung_ban_sao([_cd("WebDashboard_EBM_A_20261101.html")], [], X.NguonRut(), dt.date(2026, 12, 3), de_tai=de,
                       viec_cho=(hv, gv))
    t = a[X.DUONG_VIEC_CHO]
    assert X.DUONG_VIEC_CHO == "%s/Việc đang chờ.md" % X.THU_MUC_CHI_MUC
    assert X.lien_trang_dau("Việc đang chờ", X.DUONG_VIEC_CHO) in a[X.TEN_TRANG_DAU]
    assert t.startswith("---\n") and "\n# Việc đang chờ\n" in t and "- 🟠 Ký G2 · `TQ-02`" in t
    dau = t.split("\n---\n", 1)[0]
    for k in ('loai: "%s"' % VC.LOAI, "do_duoc_hom_viec: true", 'do_ngay_hom_viec: "2026-12-03"', "do_duoc_governor: true",
              'do_ngay_governor: "2026-12-03"', "so_viec_bac_si: 1", "so_goi_ky: 0"):
        assert "\n" + k in dau, k
    # mọi thuộc tính khối Bases đọc phải CÓ THẬT trong khung YAML (đổi tên khoá một bên là bảng hỏng âm thầm)
    khoi = "\n".join(VC.khoi_bases(X.THU_MUC_CHI_MUC))
    for khoa in ("do_ngay_hom_viec", "do_ngay_governor"):
        assert "date(%s)" % khoa in khoi and "\n%s:" % khoa in dau
    assert 'loai == "%s"' % VC.LOAI in khoi and 'file.inFolder("%s")' % X.THU_MUC_CHI_MUC in khoi
    if X.NC is not None:
        assert "### [[DT-THU]]" in t, "đề tài đo được lượt này ⇒ có liên kết sang ghi chú đề tài"
    assert t.rstrip().endswith("*") and X.CUNG_CO_KIEM_CHUNG in t


def test_khong_dua_ban_chup_thi_trang_van_co_va_noi_khong_do_duoc():
    a = X.dung_ban_sao([_cd("WebDashboard_EBM_A_20261101.html")], [], X.NguonRut(), dt.date(2026, 12, 3))
    t = a[X.DUONG_VIEC_CHO]
    assert "do_duoc_hom_viec: false" in t and "do_ngay_hom_viec: null" in t and "so_viec_bac_si: null" in t
    assert "không được đưa vào lượt dựng" in t and "✅ đọc được" not in t


def test_lop_nghien_cuu_khong_do_duoc_thi_khong_dat_lien_ket_de_tai():
    a = X.dung_ban_sao([_cd("WebDashboard_EBM_A_20261101.html")], [], X.NguonRut(), dt.date(2026, 12, 3), de_tai=None,
                       viec_cho=(ng(hom()), ng(gov([de_tai("DT-THU")]))))
    assert "### `DT-THU`" in a[X.DUONG_VIEC_CHO] and "[[DT-THU]]" not in a[X.DUONG_VIEC_CHO]


def test_khong_nap_duoc_mo_dun_thi_tat_trang_luot_sinh_van_chay(monkeypatch):
    monkeypatch.setattr(X, "VC", None)
    a = X.dung_ban_sao([_cd("WebDashboard_EBM_A_20261101.html")], [], X.NguonRut(), dt.date(2026, 12, 3))
    assert X.DUONG_VIEC_CHO not in a and "Việc đang chờ]" not in a[X.TEN_TRANG_DAU]   # «X]» bắt cả [[X]] lẫn [X](…)
    assert "%s/A_20261101.md" % X.THU_MUC_CHU_DE in a
    assert X.doc_viec_cho(Path("/khong-co")) == (None, None) and X.van_tay_viec_cho(Path("/khong-co")) is None


def _vault_tuoi(tmp_path, goc):
    vault = tmp_path / "vault"
    vault.mkdir()
    tep = {rel: X.sha16(van) for rel, van in X.khung_nhin_bases().items()}
    # … và trang «Bản đồ vấn đề và khoảng trống» + «Khoảng trống và đề xuất nghiên cứu» (05/12/2026): thiếu trang ⇒ «cũ», cùng lý do
    for rel, co in ((X.DUONG_BAN_DO_TRANG, X.BD), (X.DUONG_DONG_BO, X.DBN), (X.DUONG_THAY_DOI, X.TD),
                    (X.DUONG_KHOANG_TRONG, X.KT), (X.DUONG_DE_XUAT, X.KT)):
        if co is not None:
            tep[rel] = "0" * 16
    mf = {"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tao_luc": "2026-12-03T10:00:00", "nguon": {}, "so_rut_sha": "", "tep": tep}
    if X.DCC is not None:                              # trang «Dòng chảy chứng cứ» có sẵn, khớp sổ cái/gói triển khai (05/12/2026)
        mf["tep"][X.DUONG_DONG_CHAY] = "0" * 16
        mf["dong_chay"] = {"van_tay": X.van_tay_dong_chay(goc)}
    if X.VD is not None:                               # lớp «Hồ sơ vấn đề lâm sàng» có sẵn, đúng khuôn hiện hành (05/12/2026)
        mf["van_de"] = {"phien_ban": X.VD.PHIEN_BAN}
        mf["ket_noi"] = {"phien_ban": X.KN.PHIEN_BAN}
        mf["the_kham"], mf["ten_goi"] = {"phien_ban": X.TK.PHIEN_BAN}, X.sha16(X.doc_chu_ten_goi())   # thẻ khám nhanh, tên gọi khác (23/12/2026)
        mf["ly_do_kham"] = X.dau_ly_do_kham(X.doc_ly_do_kham())   # tìm theo lý do khám (23/12/2026)
        mf["hinh_anh"] = X.sha16(X.doc_chu_hinh_anh()) if X.doc_chu_hinh_anh() else ""   # bảng nối hình ảnh (25/12/2026)
    if X.KN is not None:                               # trang «Bản đồ kết nối chứng cứ» có sẵn (20/12/2026): cùng lý do
        mf["tep"][X.DUONG_KET_NOI_TRANG] = "0" * 16
    return vault, mf


def _ghi_mf(vault, mf):
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8", newline="\n")


def test_da_cu_thieu_trang_hoac_van_tay_lech_la_cu(tmp_path):
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards").mkdir(parents=True)
    bg = dt.datetime(2026, 12, 3, 11, 0, 0)
    vault, mf = _vault_tuoi(tmp_path, goc)
    _ghi_mf(vault, mf)
    cu, vi = X.da_cu(vault, goc, bg)
    assert cu is True and "trang việc đang chờ chưa có" in vi
    mf["tep"][X.DUONG_VIEC_CHO] = "0" * 16
    mf["viec_cho"] = {"van_tay": X.van_tay_viec_cho(goc)}
    _ghi_mf(vault, mf)
    assert X.da_cu(vault, goc, bg) == (False, "")
    _ghi(goc / "state" / "hom-viec.json", hom([viec(ten="việc mới")]))       # hòm việc vừa sinh có việc mới
    cu, vi = X.da_cu(vault, goc, bg)
    assert cu is True and "việc đang chờ (hòm việc/Research Governor) đã đổi" in vi
    mf["viec_cho"] = {"van_tay": X.van_tay_viec_cho(goc)}
    _ghi_mf(vault, mf)
    assert X.da_cu(vault, goc, bg) == (False, "")
    _ghi(goc / "state" / "hom-viec.json", hom([viec(ten="việc mới")], sinh_luc="2026-12-03T20:00:00"))
    assert X.da_cu(vault, goc, bg) == (False, ""), "đo lại cùng ngày, nội dung y hệt ⇒ không cũ"


def test_main_ghi_van_tay_vao_manifest_va_chay_lai_khong_doi(tmp_path, monkeypatch):
    """Lượt `--ap-dung` thật trên cây giả: trang có trong vault, vân tay vào manifest, `da_cu` sau đó = tươi; chạy lại 0 tệp đổi."""
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text("# cổng giả\n", encoding="utf-8", newline="\n")
    data = {"meta": {"question": "Chủ đề A", "updated": "2026-10-20"},
            "summary": {"conclusion": "k", "doNow": [], "dontDo": [], "redFlags": []}, "items": []}
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A_20261101.html").write_text(
        "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>", encoding="utf-8", newline="\n")
    _ghi(goc / "state" / "hom-viec.json", hom([viec(uu=1, ten="Ký G2")]))
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    bg = dt.datetime(2026, 12, 3, 12, 0, 0)

    def cong_ok(duong, goc_):
        return {"ma": 0, "loi": [], "ly_do": ""}

    def chay():
        a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc), "--ap-dung", "--im"])
        return X.chay(a, bg, cong_ok)

    assert chay() == 0
    t = (vault / X.DUONG_VIEC_CHO).read_text(encoding="utf-8")
    assert "- 🟠 Ký G2 · `TQ-02`" in t and "⚪ không đo được" in t, "governor vắng (cây giả không có repo y khoa) ⇒ ⚪"
    assert X.doc_manifest(vault)["viec_cho"]["van_tay"] == X.van_tay_viec_cho(goc)
    assert X.da_cu(vault, goc, bg)[1] != "việc đang chờ (hòm việc/Research Governor) đã đổi hoặc sang ngày đo mới"
    truoc = {p: p.read_bytes() for p in vault.rglob("*") if p.is_file()}
    assert chay() == 0
    assert {p: p.read_bytes() for p in vault.rglob("*") if p.is_file()} == truoc, "chạy lại không đổi tệp nào (KN-11)"


# ───────────────────────────── ⑤ đường làm mới theo sự kiện ─────────────────────────────
def test_hom_viec_phong_obsidian_dung_lenh_va_cong_tac(monkeypatch):
    goi: list = []
    monkeypatch.delenv("EBM_KHONG_LAM_MOI_OBSIDIAN", raising=False)
    assert HV.phong_obsidian(spawner=goi.append) is True
    lenh = goi[0]
    assert lenh[0] == sys.executable and lenh[1].endswith("xuat_obsidian.py")
    assert lenh[2:] == ["--phong-nen", "--im", "--goc-du-lieu", str(HV.REPO)]
    assert HV.phong_obsidian() is False, "dưới pytest không bao giờ phóng tiến trình thật"
    monkeypatch.setenv("EBM_KHONG_LAM_MOI_OBSIDIAN", "1")
    assert HV.phong_obsidian(spawner=goi.append) is False and len(goi) == 1


@pytest.mark.parametrize("tep_chuan", [True, False])
def test_lam_moi_xong_moi_phong_obsidian_va_chi_cho_bang_chuan(tmp_path, monkeypatch, tep_chuan):
    tep = tmp_path / "state" / "hom-viec.json"
    monkeypatch.setattr(HV, "TEP", tep if tep_chuan else tmp_path / "khac.json")
    monkeypatch.setattr(HV, "KHOA", tmp_path / "khoa" / "hom-viec.khoa")
    monkeypatch.setattr(HV, "dau_head", lambda: {})
    monkeypatch.setattr(HV, "_ghi_dau_head", lambda *_a: None)
    phong: list = []
    monkeypatch.setattr(HV, "phong_obsidian", lambda: phong.append(1) or True)

    def chay_gia(lenh, **_kw):
        _ghi(Path(lenh[-1]), hom([viec()]))
        return subprocess.CompletedProcess(lenh, 0, "", "")

    monkeypatch.setattr(HV.subprocess, "run", chay_gia)
    assert HV.lam_moi(tep) == 0
    assert phong == ([1] if tep_chuan else []), "chỉ bảng CHUẨN (state/hom-viec.json) mới kích vault"


def test_lam_moi_that_bai_thi_khong_phong_obsidian(tmp_path, monkeypatch):
    tep = tmp_path / "state" / "hom-viec.json"
    monkeypatch.setattr(HV, "TEP", tep)
    monkeypatch.setattr(HV, "KHOA", tmp_path / "khoa" / "hom-viec.khoa")
    monkeypatch.setattr(HV, "dau_head", lambda: {})
    phong: list = []
    monkeypatch.setattr(HV, "phong_obsidian", lambda: phong.append(1) or True)
    monkeypatch.setattr(HV.subprocess, "run", lambda lenh, **_kw: subprocess.CompletedProcess(lenh, 1, "", "lỗi"))
    assert HV.lam_moi(tep) == 2 and phong == []
