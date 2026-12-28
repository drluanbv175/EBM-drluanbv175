# -*- coding: utf-8 -*-
"""Nút ký một lần: một DONG-Y cho cả gói, đúng thứ tự, không ký ngầm, không ký thay (27/12/2026).

Bộ đo ở đây là giả. Chỗ nối với công cụ thật của repo y khoa do `thu_nut_tron_vong.py` thử, chạy tay."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hop_hoi_may as HH  # noqa: E402
import ky_mot_lan as K  # noqa: E402
import phieu_ban_do as PB  # noqa: E402


class Gia:
    """Bộ đo giả: `con` là những việc còn mở; làm xong thì việc đó biến mất, như công cụ thật."""

    def __init__(self, tmp, con=("ct", "bang", "G1"), cong=None):
        self.con, self.cong, self.study, self.ref = list(con), cong, "de-tai", "PI-01"
        self.yk, self.ra, self.nhat_ky, self.tu_choi, self.lo_them, self.chan, self.hoi = tmp, tmp, [], None, None, "", None
        (tmp / "study_meta.json").write_text('{"gate_params": {"G4": {"reviewed_by_role": "[CẦN]"}}}\n', encoding="utf-8")

    def _lam(self, ten):
        self.nhat_ky.append(ten)
        if self.tu_choi == ten:
            return 1
        if ten in self.con:
            self.con.remove(ten)
        if self.lo_them and ten == "khoa":
            self.con.append(self.lo_them)
            self.lo_them = None
        return 0

    def lenh(self, *ds):
        if "REJECTED" in ds:
            self.lenh_thu_hoi = [*getattr(self, "lenh_thu_hoi", []), ds]
            ma = self._lam("thu hồi " + ds[4])
            self.cu = [b for b in self.cu if ma or b["gate_id"] != ds[4]]
            return ma
        if self.hoi and ds[0] in ("trinh_ky_cong.py", "de_xuat_g0_g1.py") and self._hoi_nhu_cong_cu(ds[0]):
            return 1
        return self._lam({"so_khoa.py": "khoa", "approve_gate.py": "ky " + (ds[4] if len(ds) > 4 else "")}.get(ds[0], ds[0]))

    def _hoi_nhu_cong_cu(self, ten):
        """Hỏi lần lượt từng câu như công cụ thật, rồi xin lời cuối; trả 1 khi không được trả lời."""
        o_hoi, cuoi = (self.o_g2(), "\n  Gõ đúng chữ  KY THAT  để ký (mọi thứ khác = huỷ): ") if ten.startswith("trinh") else (
            self.o_chot(), "\nTôi (chủ nhiệm) đã đọc phiếu và chốt G0 + G1. Gõ DONG-Y để ghi: ")
        self.nhan = {}
        for o in o_hoi:
            if o.get("khi") and self.nhan.get(o["khi"][0]) != o["khi"][1]:
                continue
            ds = "".join(f"\n    {i}) {c[0]}" for i, c in enumerate(o.get("chon") or [], 1)) if o.get("chon") and not o["hoi"][0].isdigit() else ""
            cau = f"  {o['hoi']}{ds}" + ("\n  Chọn số: " if ds else "\n   gõ «dung» hoặc «sai»: " if o.get("chon") else ": ")
            tl = self.hoi(cau, False)
            if tl is None:
                return 1
            self.nhan[o["khoa"]] = o["chon"][int(tl) - 1][0] if ds else tl
        return 0 if self.hoi(cuoi, False) in ("KY THAT", "DONG-Y") else 1

    def o_g2(self):
        return PB.o_g2(getattr(self, "thiet_ke", "cross_sectional"))

    def o_chot(self):
        return PB.o_chot(getattr(self, "cau_chot", [("G0 · Khả thi", "Phòng khám có đủ 200 người mỗi tháng")]), ["WHO ICTRP"])

    def phe_duyet_cu(self):
        return getattr(self, "cu", [])

    def lenh_lang(self, *ds):
        self.lenh_ct = ds
        return self._lam("ct")

    def lang(self, ham):
        return ham()

    def cong_thuc(self):
        return {"egfr": {"nhan": "eGFR", "cong_thuc": "a + b"}} if "ct" in self.con else {}

    def goi_bang(self):
        return {"tep": "bang.md", "xong": None if "bang" in self.con else "đã duyệt", "chan": None}

    def in_goi_bang(self, _g):
        return ["đổi 1 biến"]

    def duyet_bang(self):
        return self._lam("bang")

    def goi_cong(self, g):
        if g not in self.con:
            return {"trang_thai": "PASS"}
        return {"trang_thai": "REVIEW", "san_sang": True, "dau_cu": "aa", "dau_moi": getattr(self, "dau", "bb"),
                "tai_lieu": [{"path": "x.md", "sha256": "12" * 32}]}

    def xac_nhan(self, g):
        return self._lam(g)

    def can_khoa(self):
        return ["G1: khoá v2"] if self.nhat_ky and self.nhat_ky[-1] in ("ct", "bang", "G1") or "khoa" in self.con else []

    def xuyen_cong(self, cong):
        self.da_xet = cong
        return getattr(self, "vuong", []), getattr(self, "xem", []), getattr(self, "khop", 26)

    def agent_con_viec(self, cong=()):
        return getattr(self, "dang_do", []), getattr(self, "chua_pb", [])

    def tham_dinh(self, dau):
        """Phiếu của điều phối tổng: mặc định có phiếu đúng dấu; `phieu` là tập dấu đã thẩm định, None là gói nào cũng có."""
        co = getattr(self, "phieu", None) is None or dau in self.phieu
        return (["Kết luận: gói đủ điều kiện", "Khuyến nghị: thông qua"], []) if co else ([], ["chưa có phiếu thẩm định bảy bước"])

    def cho_quyet(self):
        return getattr(self, "cau", [])

    def chua_khoa_duoc(self, goi):
        self.da_thu = [v.ma for v in goi.viec]
        return getattr(self, "khong_khoa", [])

    def ho_so_g2(self):
        return ["G2_A3.md [ab]"]

    def doc_cong(self, g, tep_ky):
        return [f"chữ ký gắn vào {tep_ky}"], [f"{g}.docx [ab]"]

    def dau_ban_thao(self):
        return "0123456789abcdef"

    def chot_dau(self):
        return getattr(self, "dau_tien", None)

    def lan_dau(self, _g, _loi):
        return getattr(self, "g3_moi", None)

    def chan_khoa(self):
        return self.chan

    def truoc_chua_khoa(self, _g):
        return getattr(self, "truoc", [])

    def buoc_cong(self):
        g, ma, ct = self.cong or ("G10", "XONG", [])
        ds = [{"gate": x, "da_khoa": x != g or ma == "XONG", "h": ct} for x in ("G2", "G4", "G5", "G7", "G8", "G9", "G10")]
        ctx = SimpleNamespace(lenh_ky=lambda x: [f"approve_gate.py --artifact exports/de-tai/{x}.md --reviewer-role PI"],
                              tep=lambda t: Path(t.format(study="de-tai")))
        return ctx, {"cong": ds}, lambda *_: SimpleNamespace(ma=ma, loai="nguoi", viec="đọc và xác nhận", chi_tiet=ct)

    tham_so = K.BoDo.tham_so
    ghi_tham_so = K.BoDo.ghi_tham_so


def tra(*ds):
    ds = list(ds)
    hoi = []

    def nhap(c):
        hoi.append(c)
        return ds.pop(0) if ds else ""
    nhap.hoi = hoi
    return nhap


def test_bon_viec_mot_lan_go_dung_thu_tu(tmp_path):
    d, n = Gia(tmp_path), tra(K.DONG_Y)
    assert K.ky(d, n) == 0
    assert d.nhat_ky == ["ct", "bang", "G1", "khoa"]
    assert len(n.hoi) == 1
    assert d.lenh_ct[d.lenh_ct.index("--tham-chieu") + 1] == "PI-01" and "--ap-dung" in d.lenh_ct


@pytest.mark.parametrize("cau", ["", "dong-y", "co", "DONG Y"])
def test_khong_go_dung_thi_khong_ghi(tmp_path, cau):
    d = Gia(tmp_path)
    assert K.ky(d, tra(cau)) == 1 and d.nhat_ky == []


def test_noi_dung_doi_trong_luc_doc_thi_khong_ghi(tmp_path):
    d = Gia(tmp_path)

    def nhap(_c):
        d.dau = "cc"
        return K.DONG_Y
    assert K.ky(d, nhap) == 1 and d.nhat_ky == []


def test_chua_du_dieu_kien_khoa_thi_khong_hoi(tmp_path):
    d, n = Gia(tmp_path), tra(K.DONG_Y)
    d.chan = "OneDrive chưa xanh"
    assert K.ky(d, n) == 1 and n.hoi == [] and d.nhat_ky == []


def test_tu_choi_giua_chung_thi_dung_va_chay_lai_di_tiep(tmp_path):
    d = Gia(tmp_path)
    d.tu_choi = "bang"
    assert K.ky(d, tra(K.DONG_Y)) == 1 and d.nhat_ky == ["ct", "bang"]
    d.tu_choi, d.nhat_ky = None, []
    assert K.ky(d, tra(K.DONG_Y)) == 0 and d.nhat_ky == ["bang", "G1", "khoa"]


def test_he_chua_lam_xong_thi_khong_moi_bac_si(tmp_path):
    d, n = Gia(tmp_path), tra(K.DONG_Y)
    d.dang_do = ["G2, hồ sơ nộp Hội đồng Đạo đức: chưa hoàn thiện"]
    assert K.ky(d, n) == 1 and n.hoi == [] and d.nhat_ky == []
    assert ("agent", d.dang_do[0]) in K.gom(d).cho


@pytest.mark.parametrize("cong,xet", [(None, K.CONG_HO_SO), (("G9", "G9.ky", []), ("G9",)), (("G4", "G4.x", ["G4-HUMAN-01"]), ("G4",))])
def test_moi_goi_phai_qua_dieu_phoi_tong(tmp_path, capsys, cong, xet):
    d = Gia(tmp_path, con=() if cong else ("G1",), cong=cong)
    goi = K.gom(d)
    K.in_goi("x", goi)
    ra = capsys.readouterr().out
    assert goi.viec and d.da_xet == xet and "Điều phối tổng đã thông qua và chịu trách nhiệm" in ra and "26 điểm đối chiếu giữa các cổng khớp" in ra
    d.khop = 0
    assert "chưa có điểm nào giữa các cổng xác nhận được là khớp" in K.gom(d).thong_qua, "đề tài mới: không viết «0 điểm khớp»"
    d.vuong = [("agent", "các cổng còn lệch nhau, cỡ mẫu")]
    n = tra(K.DONG_Y)
    assert K.ky(d, n) == 1 and n.hoi == [] and d.nhat_ky == [] and d.vuong[0] in K.gom(d).cho


@pytest.mark.parametrize("cong", [None, ("G9", "G9.ky", []), ("G2", "G2.ky", [])])
def test_chua_tham_dinh_bay_buoc_thi_dieu_phoi_tong_khong_trinh(tmp_path, capsys, cong):
    """Bác sĩ 27/12/2026: điều phối tổng kết luận hay khuyến nghị gì cũng phải thẩm định độc lập trước."""
    d = Gia(tmp_path, con=() if cong else ("G1",), cong=cong)
    d.phieu = set()
    goi = K.gom(d)
    assert not goi.viec and not goi.thong_qua and [ai for ai, _ in goi.cho] == ["agent"] and "thẩm định bảy bước" in goi.cho[0][1]
    n = tra(K.DONG_Y)
    assert K.ky(d, n) == 1 and d.nhat_ky == [] and not [c for c in n.hoi if K.DONG_Y in c]
    d.chua_pb = ["G1-T4"]
    goi = K.gom(d)
    cho = goi.cho_tham_dinh
    assert cho["loai"] == "goi_xac_thuc" and cho["ma"] == "de-tai" and cho["viec"][0]["noi_dung"] and "G1-T4" in cho["luu_y"][0]
    capsys.readouterr()
    K.in_goi("x", goi)
    assert "Lưu ý trước khi xác thực" not in capsys.readouterr().out, "chưa có gì để xác thực thì không nhắc bác sĩ lưu ý"
    d.phieu = {cho["dau"]}                      # thẩm định đúng gói này ⇒ trình được, và chủ nhiệm đọc được phiếu
    goi = K.gom(d)
    K.in_goi("x", goi)
    ra = capsys.readouterr().out
    assert ("Lưu ý trước khi xác thực: G1-T4" if goi.viec else "Lưu ý: G1-T4") in ra
    assert "Thẩm định của điều phối tổng" in ra and "Kết luận: gói đủ điều kiện" in ra
    assert bool(goi.viec) is (cong is None or cong[0] != "G2") and goi.nhap_g2 is bool(cong and cong[0] == "G2")


@pytest.mark.parametrize("cong,thu", [(None, ["ct", "bang", "G1"]), (("G9", "G9.ky", []), ["G9"]), (("G2", "G2.ky", []), ["G2"])])
def test_xac_thuc_xong_ma_van_khong_khoa_duoc_thi_khong_moi(tmp_path, cong, thu):
    """Luật có sẵn «gói ký chỉ trình khi chuẩn khoá đạt»: nút này từng không đo, bác sĩ có thể gõ đồng ý rồi máy từ chối khoá ngay sau đó."""
    d, n = Gia(tmp_path, con=() if cong else ("ct", "bang", "G1"), cong=cong), tra(K.DONG_Y)
    d.khong_khoa = ["G3, cỡ mẫu và bộ biến số: xác thực xong vẫn chưa khoá được, thiếu toàn văn"]
    goi = K.gom(d)
    assert not goi.viec and not goi.cho_tham_dinh and ("agent", d.khong_khoa[0]) in goi.cho, "còn việc của hệ, chưa tới lượt thẩm định gói"
    assert [x.split("-")[-1] for x in d.da_thu] == [{"ct": "thuc", "bang": "bien"}.get(x, x) for x in thu]
    assert K.ky(d, n) == 1 and d.nhat_ky == [] and not [c for c in n.hoi if K.DONG_Y in c]


def _bo_thu(tmp_path, tu_choi=(), song=K.CONG_THIET_KE, ket="DAT", ly=("[ba_truc] tiêu chí người của G1 chưa xác nhận",)):
    """BoDo thật, chỉ thay công cụ của repo y khoa: hồ sơ thật nằm ở `goc`, mọi thao tác thử phải rơi vào bản sao."""
    goc = tmp_path / "exports" / "x"
    goc.mkdir(parents=True)
    (goc / "study_meta.json").write_text('{"gate_params": {}}\n', encoding="utf-8", newline="\n")
    d, vet = object.__new__(K.BoDo), []
    d.study, d.ra, d.yk, d.ref, d._khoa = "x", goc, tmp_path, None, {}

    def chep(ra, study, tam):
        dich = tam / "exports" / study
        dich.mkdir(parents=True)
        (dich / "study_meta.json").write_bytes((ra / "study_meta.json").read_bytes())
        return dich

    def lam(ten, ma=0):
        def f(*a, **k):
            vet.append((ten, *[x for x in a if isinstance(x, (str, Path, list))]))
            return ma
        return f
    d.XNL = SimpleNamespace(_chep_tam=chep, xac_nhan=lam("xac"))
    d.BB = SimpleNamespace(duyet_bang=lam("bang"))
    d.BPS = SimpleNamespace(_study_dir="gốc", main=lambda ds: vet.append(("ct", d.BPS._study_dir("x"), ds)) or 0)
    d.SK = SimpleNamespace(chup=lambda q, ra, s, tn, **k: vet.append(("chup", q, ra, k)) or {
        "viec": [], "tu_choi": list(tu_choi), "khoa_song": {g: True for g in song}}, doc_so=lambda _q: {"cong": {"G4": {"mo_boi_capa": "CAPA-1"}}})
    d.CK = SimpleNamespace(danh_gia=lambda s, g, ra, **k: vet.append(("do", g, ra, k)) or {"ket": ket, "do": list(ly) if ket != "DAT" or g not in song else [],
                                                                                           "chua_do": []})
    return d, vet


def _goi_thiet_ke(d):
    return K.Goi([K.Viec("cong-thuc", "Công thức", ["a"], lambda: 1, thu=lambda ra: d.thu_cong_thuc(ra, ["egfr", "bmi"])),
                  K.Viec("bang-bien", "Bảng", ["b"], lambda: 1, thu=lambda ra: d.thu_bang(ra)),
                  K.Viec("xac-nhan-G3", "G3", ["c"], lambda: 1, thu=lambda ra: d.thu_xac_nhan(ra, "G3", {"a": True}))])


def test_lam_thu_tron_goi_tren_ban_sao_dung_thu_tu_roi_moi_ket_luan(tmp_path):
    d, vet = _bo_thu(tmp_path)
    truoc = (d.ra / "study_meta.json").read_bytes()
    assert d.chua_khoa_duoc(_goi_thiet_ke(d)) == []
    assert [v[0] for v in vet] == ["ct", "bang", "xac", "chup"]
    tam = vet[3][2]
    assert tam != d.ra and vet[0][1] == tam and vet[1][1] == tam and vet[2][1:] == ("x", "G3", tam.parents[1]) and vet[3][1] == tam / "qms"
    assert "ghi" not in vet[3][3] and "--ap-dung" in vet[0][2] and "egfr,bmi" in vet[0][2]
    assert (d.ra / "study_meta.json").read_bytes() == truoc and not tam.exists() and d.BPS._study_dir == "gốc"
    d.chua_khoa_duoc(_goi_thiet_ke(d))
    assert len(vet) == 4, "gói không đổi thì không đo lại"
    khac = _goi_thiet_ke(d)
    khac.viec[0].noi_dung = ["a đã đổi"]
    d.chua_khoa_duoc(khac)
    assert len(vet) == 8, "gói đổi thì phải thử lại"


def test_khoa_bi_tu_choi_hoac_im_lang_khong_khoa_deu_phai_noi_ra(tmp_path):
    d, _ = _bo_thu(tmp_path, tu_choi=[("G1", "CHUA_DO: thiếu toàn văn")], song=("G0", "G1"), ket="CHUA_DAT")
    ra = d.chua_khoa_duoc(_goi_thiet_ke(d))
    assert len(ra) == 2 and ra[0].startswith("G1, thiết kế") and "thiếu toàn văn" in ra[0]
    assert ra[1].startswith("G3, ") and "tiêu chí người" in ra[1], "không bị từ chối mà cũng không khoá thì vẫn phải nêu lý do"


def test_buoc_lam_thu_bi_tu_choi_thi_dung_o_do_va_khong_do_duoc_thi_noi_khong_do_duoc(tmp_path):
    d, vet = _bo_thu(tmp_path)
    d.BB.duyet_bang = lambda *_a, **_k: print("bảng cũ so với bộ biến") or 1
    ra = d.chua_khoa_duoc(_goi_thiet_ke(d))
    assert len(ra) == 1 and ra[0].startswith("Bảng: làm thử") and "bảng cũ so với bộ biến" in ra[0] and [v[0] for v in vet] == ["ct"]
    d, _ = _bo_thu(tmp_path / "b")
    d.SK.chup = lambda *_a, **_k: 1 / 0
    with pytest.raises(K.KhongDoDuoc, match="thử bước khoá"):
        d.chua_khoa_duoc(_goi_thiet_ke(d))


def test_cong_ky_so_cai_do_chuan_khoa_nhu_goi_sap_trinh(tmp_path):
    d, vet = _bo_thu(tmp_path)
    goi = K.Goi([K.Viec("ky-G4", "Ký G4", ["x"], lambda: 1)])
    assert d.chua_khoa_duoc(goi) == [] and vet == [("do", "G4", d.ra, {"capa_mo": "CAPA-1", "truoc_ky": True})]
    d, _ = _bo_thu(tmp_path / "b", ket="CHUA_DO", ly=("[trich_dan] chưa kiểm rút bài",))
    ra = d.chua_khoa_duoc(goi)
    assert len(ra) == 1 and ra[0].startswith("G4, kế hoạch phân tích thống kê: chưa đủ chuẩn") and "rút bài" in ra[0]
    d, vet = _bo_thu(tmp_path / "c", ket="CHUA_DO", ly=("x",))
    assert d.chua_khoa_duoc(K.Goi([K.Viec(K.THU_HOI, "Đóng", ["x"], lambda: 1)])) == [] and not vet, "thu hồi không khoá cổng nào nên không đo chuẩn khoá"


def test_hoi_phieu_cua_dung_dau_goi():
    d, hoi = object.__new__(K.BoDo), []
    d.study = "x"
    d.TD = SimpleNamespace(hieu_luc=lambda *a, **k: hoi.append((a, k)) or (None, ["cũ"]), cho_nguoi=lambda p: [p])
    assert d.tham_dinh("ab12") == ([], ["cũ"]) and hoi == [(("x", "goi_xac_thuc"), {"dau": "ab12"})]
    d.TD.hieu_luc = lambda *_a, **_k: ("phiếu", [])
    assert d.tham_dinh("ab12") == (["phiếu"], [])


def test_goi_doi_sau_khi_tham_dinh_thi_phai_tham_dinh_lai(tmp_path):
    d = Gia(tmp_path, con=("G1",))
    d.phieu = set()
    d.phieu = {K.gom(d).cho_tham_dinh["dau"]}
    assert K.gom(d).viec
    d.dau = "noi-dung-khac"
    assert not K.gom(d).viec


def _cu(g="G4", **them):
    return {"gate_id": g, "approval_id": f"{g.lower()}aa", "gio_vn": "19/11/2026 04:08", "tep_ky": f"{g}.md", "cong_cung_truoc_chua_duyet": ["G2"],
            "song_lai_neu_khoi_phuc": True, "ngoai_thu_tu": True, **them}


def test_phe_duyet_cu_dong_trong_cung_mot_lan_xac_thuc(tmp_path, capsys):
    """28/12/2026: đồng ý đóng hai phê duyệt cũ xong, bác sĩ còn phải tự chạy hai lệnh ký rời ở cửa sổ dòng lệnh."""
    d, n = Gia(tmp_path, con=("G1",)), tra(K.DONG_Y)
    d.cu = [_cu(), _cu("G10", cong_cung_truoc_chua_duyet=["G2", "G5", "G9"])]
    assert K.ky(d, n) == 0 and len(n.hoi) == 1, "một lần gõ cho cả gói"
    assert d.nhat_ky == ["G1", "thu hồi G4", "thu hồi G10", "khoa"]
    ds = d.lenh_thu_hoi[0]
    assert ds[:2] == ("approve_gate.py", "--study") and {**dict(zip(ds[1::2], ds[2::2]))} == {
        "--study": "de-tai", "--gate": "G4", "--artifact": "exports/de-tai/G4.md", "--reviewer-role": "PI", "--reviewer-ref": "PI-01",
        "--decision": "REJECTED", "--scope": "Thu hồi phê duyệt G4 g4aa (19/11/2026 04:08) ghi khi chưa tới lượt; tới lượt thì ký lại"}
    ra = capsys.readouterr().out
    for x in ("Đóng hẳn 2 phê duyệt cũ đã hết hiệu lực", "G4, kế hoạch phân tích thống kê: phê duyệt lúc 04:08 ngày 19/11/2026, khi G2 chưa khoá (bản ghi g4aa)",
              "khi G2, G5 và G9 chưa khoá", "không cổng nào mở ra"):
        assert x in ra, x


def test_chi_con_phe_duyet_cu_thi_van_trinh_nhung_khong_bay_buoc_khoa(tmp_path):
    d = Gia(tmp_path, con=())
    d.cu = [_cu()]
    goi = K.gom(d)
    assert [v.ma for v in goi.viec] == [K.THU_HOI] and goi.thong_qua, "phải qua điều phối tổng như mọi gói"
    d.phieu = set()
    assert not K.gom(d).viec and K.gom(d).cho_tham_dinh["viec"][0]["ten"].startswith("Đóng hẳn 1 ")
    d.phieu = None
    dau = goi.dau()
    d.cu = [_cu(approval_id="khac")]
    assert K.gom(d).dau() != dau, "phiếu thẩm định và lời đồng ý gắn vào đúng bản ghi"


def test_lenh_thu_hoi_bi_tu_choi_thi_dung_ngay(tmp_path):
    d = Gia(tmp_path, con=("G1",))
    d.cu, d.tu_choi = [_cu(), _cu("G10")], "thu hồi G4"
    assert K.ky(d, tra(K.DONG_Y)) == 1 and d.nhat_ky == ["G1", "thu hồi G4"] and len(d.cu) == 2


def test_phe_duyet_cua_vai_khac_thi_chu_nhiem_khong_thu_hoi_thay(tmp_path):
    d = Gia(tmp_path, con=())
    d.cu = [_cu("G8"), _cu("G5")]
    goi = K.gom(d)
    assert goi.viec[0].ten.startswith("Đóng hẳn 1 ") and "G8" not in " ".join(goi.viec[0].noi_dung)
    assert [(ai, x[:2]) for ai, x in goi.cho] == [("người đã phê duyệt", "G8")]


def test_he_con_viec_thi_chua_do_phe_duyet_cu(tmp_path):
    d = Gia(tmp_path, con=())
    d.goi_bang = lambda: {"tep": "bang.md", "xong": None, "chan": "còn ô trống"}
    d.phe_duyet_cu = lambda: pytest.fail("agent còn việc thì chưa tới lượt")
    assert not K.gom(d).viec


@pytest.mark.parametrize("ra,mong", [
    ({"do_duoc": True, "ban_ghi": [_cu("G4"), _cu("G5", song_lai_neu_khoi_phuc=False), _cu("G9", song_lai_neu_khoi_phuc=None),
                                   _cu("G10", ngoai_thu_tu=False)]}, ["G4"]),
    ({"do_duoc": False, "ly_do_khong_do_duoc": ["máy này chưa có khoá xác minh"], "ban_ghi": []}, "chưa có khoá xác minh"), (None, "hỏng"),
])
def test_do_phe_duyet_cu_chi_lay_ban_con_ngu_va_ky_trai_thu_tu(tmp_path, ra, mong):
    """Phê duyệt đúng lượt mà tài liệu đổi sau đó thì xác thực lại là đủ; chỉ bản ghi khi chưa tới lượt mới phải thu hồi."""
    goi = []
    d = SimpleNamespace(ra=tmp_path, study="x", goi=lambda *ds: goi.append(ds) or SimpleNamespace(stdout=json.dumps(ra) if ra else "hỏng", stderr=""))
    assert K.BoDo.phe_duyet_cu(d) == [] and not goi, "chưa có sổ cái thì khỏi đo"
    (tmp_path / "approval_ledger.json").write_text("[]", encoding="utf-8")
    if isinstance(mong, list):
        assert [b["gate_id"] for b in K.BoDo.phe_duyet_cu(d)] == mong and goi == [("giai_trinh_so_cai.py", "do", "--study", "x", "--json")]
    else:
        with pytest.raises(K.KhongDoDuoc, match=mong):
            K.BoDo.phe_duyet_cu(d)


def _cau(ma="XN-1", truoc="G1", de_tai="de-tai", **them):
    return {"ma": ma, "de_tai": de_tai, "cau_hoi": f"Khoa trả lời câu {ma} thế nào?", "tham_quyen": "TQ-01", "goi": f"audit/GOI-{ma}.md",
            "khuyen_nghi": "ĐỀ XUẤT: A: hỏi một lần", "lenh_ghi": "máy ghi rồi làm tiếp", "truoc_cong": truoc,
            "lua_chon": ["A: hỏi", "B: hoãn", "C: không hỏi"], **them}


@pytest.mark.parametrize("cong,truoc", [(None, "G1"), (None, "G3"), (("G2", "G2.ky", []), "G2"), (("G9", "G9.ky", []), "G4")])
def test_con_cau_bac_si_phai_quyet_truoc_thi_chua_moi_va_neu_dung_cau(tmp_path, capsys, cong, truoc):
    """28/12/2026: hồ sơ còn câu bác sĩ phải quyết trước mà nút ghi «chờ agent», và có phiếu thẩm định là mời khoá luôn."""
    d = Gia(tmp_path, con=() if cong else ("ct", "bang", "G1"), cong=cong or ("G2", "G2.ky", []))
    d.cau = [_cau(truoc=truoc, han="2099-12-30")]
    goi = K.gom(d)
    assert not goi.viec and not goi.cho_tham_dinh, "câu trả lời còn có thể đổi gói, nên cũng chưa tới lượt thẩm định"
    assert [ai for ai, _ in goi.cho] == [K.BAC_SI] and "XN-1" in goi.cho[0][1], "gói thiết kế bị giữ thì không xét tiếp cổng sau"
    assert goi.nhap_g2 is (cong is not None and cong[0] == "G2")
    K.in_goi("x", goi, nguoi=True)
    ra = capsys.readouterr().out
    for x in ("Điều phối tổng cần bác sĩ trả lời 1 câu:", "Khoa trả lời câu XN-1 thế nào?", "A: hỏi", "C: không hỏi", "Khuyến nghị A: hỏi một lần",
              f"Cần trước {truoc}, hạn 30/12/2099 (còn ", "căn cứ: audit/GOI-XN-1.md", "Trả lời ngay trên bản đồ 3D, hoặc trong khung chat"):
        assert x in ra, x
    assert "chưa phải làm gì" not in ra and "Chờ bác sĩ:" not in ra
    assert K.ky(d, lambda c: "" if "Gõ CO" in c else pytest.fail("còn câu phải quyết trước mà vẫn hỏi xác thực")) == 1 and not d.nhat_ky


def test_cau_cho_cong_sau_thi_khong_giu_goi_nhung_van_noi_ra(tmp_path, capsys):
    d = Gia(tmp_path)
    d.cau = [_cau(truoc="G4"), _cau("XN-2", truoc=None)]
    goi = K.gom(d)
    assert len(goi.viec) == 4 and not goi.cho
    K.in_goi("x", goi)
    ra = capsys.readouterr().out
    assert "Ngoài gói này, điều phối tổng còn cần bác sĩ trả lời 2 câu:" in ra and "\n   căn cứ: audit/GOI-XN-2.md" in ra
    d.dang_do = ["G1: chưa hoàn thiện (G1-AUTO-01)"]
    K.in_goi("x", K.gom(d), nguoi=True)
    ra = capsys.readouterr().out
    assert "\nĐiều phối tổng cần bác sĩ trả lời 2 câu:" in ra and "Hệ còn làm tiếp: G1." in ra


def test_doc_dung_cau_cua_de_tai_va_so_hong_thi_noi_khong_do_duoc(tmp_path):
    d = object.__new__(K.BoDo)
    d.yk, d.study, so = tmp_path / "medical-ebm-automation", "de-tai", tmp_path / "state" / "quyet-dinh-cho.json"
    assert d.cho_quyet() == [], "chưa ai ghi sổ là chưa có câu nào"
    so.parent.mkdir()
    muc = [_cau("SAU", "G4"), _cau("KHAC", de_tai="de-tai-khac"), _cau(), _cau("XONG", trang_thai="da_quyet", quyet={"loi": "A"})]
    so.write_text(json.dumps({"schema": "ebm.quyet_dinh_cho/1", "muc": muc}), encoding="utf-8")
    assert [m["ma"] for m in d.cho_quyet()] == ["XN-1", "SAU"]
    so.write_text("{", encoding="utf-8")
    with pytest.raises(K.KhongDoDuoc, match="sổ quyết định"):
        d.cho_quyet()


def test_bam_nut_ma_khong_de_tai_nao_co_goi_thi_khong_hoi_chon(tmp_path, monkeypatch, capsys):
    ds = {}
    for t, con in (("cho-cau", ("G1",)), ("co-goi", ("G1",))):
        (tmp_path / t).mkdir()
        ds[t] = Gia(tmp_path / t, con=con)
        ds[t].study = t
    ds["cho-cau"].cau = [_cau(de_tai="cho-cau")]
    monkeypatch.delenv("CLAUDECODE", raising=False)
    monkeypatch.setattr(K, "de_tai_that", lambda _y: list(ds))
    monkeypatch.setattr(K, "BoDo", lambda _y, s, _r: ds[s])
    go = iter(["1\n", K.DONG_Y + "\n"])
    monkeypatch.setattr(K.sys, "stdin", SimpleNamespace(isatty=lambda: True, readline=lambda: next(go)))
    monkeypatch.setattr(K.sys.stdout, "isatty", lambda: True, raising=False)
    assert K.main(["--yk", str(tmp_path), "--ky"]) == 0
    assert "Xác thực đề tài nào?\n  1. co-goi\nGõ số" in capsys.readouterr().out and "khoa" in ds["co-goi"].nhat_ky and not ds["cho-cau"].nhat_ky
    monkeypatch.setattr(K, "de_tai_that", lambda _y: ["cho-cau"])
    assert K.main(["--yk", str(tmp_path), "--ky"]) == 1, "không có gói thì không hỏi gì thêm"
    assert "Lúc này chưa đề tài nào có gói để xác thực." in capsys.readouterr().out


def test_de_tai_moi_chot_lan_dau_ngay_o_nut(tmp_path):
    phieu = tmp_path / "PHIEU_CHOT_G0_G1_x.md"
    phieu.write_text("phiếu", encoding="utf-8")
    d = Gia(tmp_path)
    d.dau_tien = ("agent", "G0: agent dieu-phoi-g0 soạn đủ đề xuất", phieu)
    goi = K.gom(d)
    assert not goi.viec and goi.cho == [("agent", "G0: agent dieu-phoi-g0 soạn đủ đề xuất")]  # chưa chốt thì chưa xét thiết kế
    assert not goi.o_hoi
    d.dau_tien = ("chủ nhiệm", "G0: đọc phiếu rồi chốt", phieu)
    d.khong_khoa = ["G0: thiếu toàn văn"]  # chốt câu hỏi chưa phải là khoá cổng: chuẩn khoá để dành cho lúc khoá
    goi = K.gom(d)
    assert [v.ma for v in goi.viec] == ["chot-dau"] and goi.viec[0].tu_hoi and [o["khoa"] for o in goi.o_hoi] == ["cau_1", "tra_1"]
    assert goi.viec[0].doc == [f"exports/de-tai/{phieu.name} [{K._bam_tep(phieu)}]"], "đường dẫn tuyệt đối thì bản đồ không mở được phiếu"
    phieu.write_text("phiếu đã sửa một chữ", encoding="utf-8")
    assert K.gom(d).dau() != goi.dau(), "phiếu chốt đổi thì gói khác đi, phải thẩm định lại"
    d.phieu = set()
    assert not K.gom(d).viec and not K.gom(d).o_hoi and K.gom(d).cho_tham_dinh["dau"], "phiếu chốt cũng phải qua điều phối tổng"
    d.phieu = None
    n = tra("")
    assert K.ky(d, n) == 1 and d.nhat_ky == [] and "Gõ CO" in n.hoi[0]

    def lenh(*ds):
        assert ds == ("de_xuat_g0_g1.py", "chot", "--study", "de-tai")
        d.nhat_ky.append("chot")
        d.dau_tien = None
        return 0
    d.lenh, d.con = lenh, []
    n = tra("CO")
    assert K.ky(d, n) == 0 and d.nhat_ky == ["chot"] and len(n.hoi) == 1  # công cụ gốc tự xin DONG-Y, nút không hỏi hai lần


@pytest.mark.parametrize("ts,buoc,mong", [
    ({"G0": {"dau_van_tay_chot": "a"}, "G1": {"dau_van_tay_chot": "b"}}, None, None),
    ({}, SimpleNamespace(loai="nguoi", viec="đọc phiếu"), ("chủ nhiệm", "G0: đọc phiếu")),
    ({"G0": {"dau_van_tay_chot": "a"}}, SimpleNamespace(loai="agent", viec="soạn"), ("agent", "G1: soạn")),
    ({}, SimpleNamespace(loai="may", viec="in phiếu"), ("agent", "G0: in phiếu")),
    ({}, None, ("agent", "G0: chưa dựng được nền bằng chứng"))])
def test_do_buoc_chot_lan_dau(tmp_path, ts, buoc, mong):
    d = object.__new__(K.BoDo)
    d.ra, d.tham_so, d.buoc_cong = tmp_path, lambda g: ts.get(g, {}), lambda: (None, {}, None)
    d.CXS = SimpleNamespace(buoc_de_xuat=lambda _c, _g: buoc)
    kq = d.chot_dau()
    assert kq is None if mong is None else (kq[0] == mong[0] and kq[1].startswith(mong[1]))


def _g3_gia(tmp_path, con):
    """XNL giả: chấm trên BẢN SAO; `con` là tiêu chí còn thiếu sau khi đã ghi các lời đồng ý."""
    (tmp_path / "study_meta.json").write_text('{"gate_params": {"G3": {"hypothesis_confirmed": true}}}\n', encoding="utf-8")
    d = object.__new__(K.BoDo)
    d.ra, d.study, d.yk, d.da_cham = tmp_path, "x", tmp_path, []

    def chep(ra, study, tam):
        (tam / study).mkdir()
        (tam / study / "study_meta.json").write_bytes((ra / "study_meta.json").read_bytes())
        return tam / study

    def cham(_g, _s, ra, _goc):
        d.da_cham.append(json.loads((ra / "study_meta.json").read_text(encoding="utf-8"))["gate_params"]["G3"])
        return {"human_criteria": [{"id": x, "label": "nhãn", "status": "REVIEW"} for x in con], "automatic_criteria": [{"id": "A", "status": "PASS"}]}
    d.XNL = SimpleNamespace(_chep_tam=chep, KhongDoDuoc=K.KhongDoDuoc, _thoi_diem_bay_gio=lambda: "t", ghi_xac_nhan=lambda *_: b"", cham=cham,
                            dung_goi=lambda *_: {"dau_moi": "bb", "dau_cu": None, "trang_thai": "REVIEW", "tai_lieu": [{"path": "A4.md", "sha256": "12" * 32}]})
    return d


def test_g3_lan_dau_cham_thu_tren_ban_sao(tmp_path):
    d = _g3_gia(tmp_path, [])
    truoc = (tmp_path / "study_meta.json").read_bytes()
    k = d.lan_dau("G3", K.LOI_G3)
    assert k["san_sang"] and set(k["them"]) == {x for x, _ in K.LOI_G3} - {"hypothesis_confirmed"} | {"reviewed_by_role"}
    assert d.da_cham[0]["effect_source_confirmed"] is True and (tmp_path / "study_meta.json").read_bytes() == truoc
    k = _g3_gia(tmp_path, ["G3-HUMAN-04"]).lan_dau("G3", K.LOI_G3)
    assert not k["san_sang"] and "G3-HUMAN-04" in k["du_kien_ly_do"]
    d.tham_so = lambda _g: {**{x: True for x, _ in K.LOI_G3}, "reviewed_by_role": "PI"}
    assert d.lan_dau("G3", K.LOI_G3) is None


def test_g3_lan_dau_chu_nhiem_doc_tung_loi_roi_moi_ghi(tmp_path):
    d = Gia(tmp_path, con=("G3",))
    d.g3_moi = {"trang_thai": "REVIEW", "san_sang": True, "dau_moi": "bb", "dau_cu": None, "tai_lieu": [{"path": "A4.md", "sha256": "12" * 32}],
                "them": {"assumptions_confirmed": True, "reviewed_by_role": "PI"}}
    v = K.gom(d).viec[0]
    assert v.ma == "xac-nhan-G3" and "giả định phụ" in v.noi_dung[0] and "lần đầu" in v.noi_dung[1] and len(v.noi_dung) == 2
    cu = (tmp_path / "study_meta.json").read_bytes()
    d.tu_choi = "G3"
    assert v.lam() == 1 and (tmp_path / "study_meta.json").read_bytes() == cu
    d.tu_choi = None
    assert v.lam() == 0 and d.tham_so("G3") == {"assumptions_confirmed": True, "reviewed_by_role": "PI"}


def test_lenh_cho_tham_dinh_in_dau_cua_goi(tmp_path, monkeypatch, capsys):
    d = Gia(tmp_path, con=("G1",))
    d.phieu = set()
    monkeypatch.setattr(K, "de_tai_that", lambda _y: ["de-tai"])
    monkeypatch.setattr(K, "BoDo", lambda *_: d)
    assert K.main(["--study", "de-tai", "--yk", str(tmp_path), "--cho-tham-dinh"]) == 0
    k = json.loads(capsys.readouterr().out)
    assert k["dau"] and k["viec"][0]["ten"].startswith("Xác nhận G1") and k["thieu"]
    d.phieu = None
    assert K.main(["--study", "de-tai", "--yk", str(tmp_path), "--cho-tham-dinh"]) == 0
    assert "khong_can" in json.loads(capsys.readouterr().out)
    d.cau = [_cau()]
    assert K.main(["--study", "de-tai", "--yk", str(tmp_path), "--cho-tham-dinh"]) == 0
    k = json.loads(capsys.readouterr().out)
    assert k["cho_quyet"][0]["ma"] == "XN-1" and "dau" not in k
    import ban_do_3d_nghien_cuu as B
    monkeypatch.setattr(B, "_chay_json", lambda *_: k)
    assert B.trang_thai_goi(B._xem_goi(tmp_path, "de-tai")) == "cho_quyet", "bản đồ phải hiểu đúng lời của nút"


def test_ban_do_hien_dung_goi_ma_nut_se_in(tmp_path, monkeypatch, capsys):
    """28/12/2026: bác sĩ đọc gói trên bản đồ rồi mới mở nút; hai nơi khác nhau một dòng là đọc nhầm thứ mình xác thực."""
    d = Gia(tmp_path, con=("G1",))
    monkeypatch.setattr(K, "de_tai_that", lambda _y: ["de-tai"])
    monkeypatch.setattr(K, "BoDo", lambda *_: d)
    K.main(["--study", "de-tai", "--yk", str(tmp_path), "--cho-tham-dinh"])
    goi = json.loads(capsys.readouterr().out)["goi"]
    K.main(["--study", "de-tai", "--yk", str(tmp_path)])
    in_ra = capsys.readouterr().out
    that = K.gom(d)
    assert goi["tham_dinh"] and goi["thong_qua"] and any(v["noi_dung"] for v in goi["viec"])
    assert [(v["ten"], v["noi_dung"], v["doc"]) for v in goi["viec"]] == [(v.ten, v.noi_dung, v.doc) for v in that.viec]
    dong = [x for v in goi["viec"] for x in (v["ten"], *v["noi_dung"], *v["doc"])] + goi["tham_dinh"] + goi["luu_y"] + [goi["thong_qua"]]
    assert all(x in in_ra for x in dong) and in_ra.count("\n1. ") == 1
    thu = K.Goi(viec=[K.Viec("Việc", ["nội dung"], ["a.md"], lambda: 0)], luu_y=["lưu ý"], cho=[("agent", "x"), ("hệ", "y"), (K.BAC_SI, "z"), ("Hội đồng", "nộp")])
    ra = K.goi_cho_doc(thu)
    assert ra["luu_y"] == [] and ra["cho"] == [["Hội đồng", "nộp"]], "chưa thông qua thì lưu ý chưa phải điều trình bác sĩ"


def test_doi_chieu_xuyen_cong_chan_dung_cho():
    def truc(muc, cong, nguon, **k):
        return {"ma": "x", "ten": muc + nguon, "muc": muc, "ghi_chu": "", "cong_trach_nhiem": cong, "nguon": [{"cong": nguon}], **k}
    ds = [truc("khop", ["G1"], "G1"), truc("lech_cung", ["G3", "G10"], "G3–G4"), truc("lech_mem", ["G1", "G10"], "G1–G2"),
          truc("lech_mem", ["G3", "G6"], "G3–G6"), truc("lech_cung", ["G6"], "G6"), truc("can_xem", ["G1"], "G1"),
          truc("lech_cung", ["G1"], "G1", vai_giai_quyet="PI"), truc("lech_mem", ["G3"], "G3", cho_khau_mo={"khau": "G1"}),
          truc("chua_du", ["G0"], "A"), truc("chua_du", ["G3"], "B"), truc("chua_du", ["G6"], "C")]
    d = object.__new__(K.BoDo)
    d.study, ra = "x", json.dumps({"thong_so": ds, "tong": {"khop": 1}})
    d.goi = lambda *_: SimpleNamespace(stdout=ra, stderr="")
    vuong, xem, khop = d.xuyen_cong(K.CONG_HO_SO)
    assert [a for a, _ in vuong] == ["agent", "agent", "chủ nhiệm"] and khop == 1
    assert [x.split(":")[0] for x in xem[:-1]] == ["lech_memG3–G6", "can_xemG1"]
    assert xem[-1] == "2 điểm chưa đối chiếu được vì mới có một nơi ghi, không phải là đã khớp (chua_duA; chua_duB)", "đề tài mới: gom một dòng"
    ra = json.dumps({"tong": {"khop": 0}, "thong_so": [truc("lech_mem", ["G4", "G6"], "G4–G6", ma=m, khau_xu_ly=k)
                                                       for m, k in (("agent G4 sửa", "G4"), ("tới lượt G6", None))]})
    vuong, xem, _ = d.xuyen_cong(("G4",))
    assert len(vuong) == len(xem) == 1 and vuong[0][0] == "agent", "đặc tả còn lỗi thì G4 sửa trước khi mời ký"
    ra = "hỏng"
    with pytest.raises(K.KhongDoDuoc):
        d.xuyen_cong(K.CONG_HO_SO)


def test_san_pham_chua_phan_bien_phai_noi_truoc_khi_xac_thuc(tmp_path, capsys):
    d = Gia(tmp_path)
    d.chua_pb = ["G1-T4"]
    K.in_goi("x", K.gom(d))
    assert "G1-T4: chưa có phản biện độc lập" in capsys.readouterr().out


@pytest.mark.parametrize("ra,mong", [
    ({g: "AGENT_XONG_CHO_NGUOI" for g in K.CONG_HO_SO}, 0), ({"G2": "AGENT_CON_VIEC"}, 1),
    ({"G1": "CHUA_PHAN_CONG"}, None), ({"G3": None}, None)])
def test_do_phan_viec_cua_agent(ra, mong):
    d = object.__new__(K.BoDo)
    d.study = "x"

    def goi(*ds):
        k = ra.get(ds[5], "DAT_TIEU_CHI")
        return SimpleNamespace(stdout=json.dumps({"ket_luan": k, "agent_con_viec": [{"id": "G2-AUTO-09"}], "chat_luong_chua_bao_dam": ["G1-T4"]}) if k else "hỏng", stderr="")
    d.goi = goi
    if mong is None:
        with pytest.raises(K.KhongDoDuoc):
            d.agent_con_viec()
    else:
        con, pb = d.agent_con_viec()
        assert set(pb) == {"G1-T4"}
        assert len(con) == mong and all("hồ sơ nộp Hội đồng" in x and "G2-AUTO-09" in x for x in con)


def test_khoa_bi_tu_choi_van_duoc_moi_lai(tmp_path):
    d = Gia(tmp_path, con=("khoa",))
    assert [v.ma for v in K.gom(d).viec] == ["khoa"]


def test_viec_moi_lo_ra_phai_hoi_lai(tmp_path):
    d, n = Gia(tmp_path), tra(K.DONG_Y, "")
    d.lo_them = "G3"
    assert K.ky(d, n) == 1 and len(n.hoi) == 2 and "G3" not in d.nhat_ky


def test_con_viec_cua_agent_thi_khong_xet_cong_sau(tmp_path):
    d = Gia(tmp_path, con=(), cong=("G4", "G4.ky", []))
    d.goi_cong = lambda g: {"trang_thai": "REVIEW", "san_sang": False, "du_kien_ly_do": "thiếu nguồn"}
    goi = K.gom(d)
    assert not goi.viec and {ai for ai, _ in goi.cho} == {"agent"}


def test_cong_truoc_chua_khoa_thi_khong_moi_ky(tmp_path):
    d = Gia(tmp_path, con=(), cong=("G4", "G4.ky", []))
    d.truoc = ["G2"]
    goi = K.gom(d)
    assert not goi.viec and "chờ G2" in goi.cho[0][1]


def test_g4_ghi_co_roi_ky_tu_choi_thi_hoan_nguyen(tmp_path):
    d = Gia(tmp_path, con=("G4",), cong=("G4", "G4.xac_nhan", ["mục còn mở: G4-HUMAN-04, G4-HUMAN-08"]))
    goi = K.gom(d)
    assert [v.ma for v in goi.viec] == ["ky-G4", "khoa"] and "dữ liệu thiếu" in " ".join(goi.viec[0].noi_dung)
    cu = (tmp_path / "study_meta.json").read_bytes()
    d.tu_choi = "G4"
    assert goi.viec[0].lam() == 1 and (tmp_path / "study_meta.json").read_bytes() == cu
    d.tu_choi = None
    assert goi.viec[0].lam() == 0 and d.nhat_ky[-1] == "ky G4"
    g4 = json.loads((tmp_path / "study_meta.json").read_text(encoding="utf-8"))["gate_params"]["G4"]
    assert g4["epv_vif_reviewed"] is True and g4["reviewed_by_role"] == "PI"


@pytest.mark.parametrize("g,muc", [("G9", "mục còn mở: G9-HUMAN-01"), ("G7", 'mục còn mở: G7-HUMAN-02, G7-HUMAN-04; dau_van_tay_chot="0123456789abcdef"')])
def test_loi_khai_cua_nguoi_khong_dien_thay(tmp_path, g, muc):
    goi = K.gom(Gia(tmp_path, con=(), cong=(g, f"{g}.xac_nhan", [muc])))
    assert not goi.viec and goi.cho[0][0] == "chủ nhiệm"


def test_g2_g8_khong_bao_gio_ky_thay(tmp_path):
    for g in ("G2", "G8"):
        goi = K.gom(Gia(tmp_path, con=(), cong=(g, f"{g}.ky", [])))
        assert not goi.viec and goi.cho and goi.nhap_g2 is (g == "G2")
        assert g != "G2" or "hồ sơ đã đủ để nộp, không cần ký" in goi.cho[0][1]


def test_g8_con_viec_cua_agent_thi_khong_goi_nguoi_phan_bien(tmp_path, capsys):
    d = Gia(tmp_path, con=(), cong=("G8", "G8.sua", ["thiếu hồ sơ"]))
    goc = d.buoc_cong
    d.buoc_cong = lambda: (*goc()[:2], lambda *_: print("chú thích của máy") or SimpleNamespace(
        ma="G8.sua", loai="agent", viec="G8 chưa đạt chuẩn", chi_tiet=["thiếu hồ sơ"]))
    goi = K.gom(d)
    assert goi.cho == [("agent", "G8, phản biện độc lập: chưa đạt chuẩn (thiếu hồ sơ)")]
    assert capsys.readouterr().out == "", "chú thích của công cụ gốc không lọt vào màn hình người đọc"
    goi.thong_qua, goi.luu_y = "Điều phối tổng đã thông qua", ["còn một điểm"]
    K.in_goi("x", goi)
    assert "\n  Lưu ý: còn một điểm" in capsys.readouterr().out
    goi.viec = [K.Viec("a", "b", [], lambda: 0)]
    K.in_goi("x", goi)
    assert "\n  Lưu ý trước khi xác thực: còn một điểm" in capsys.readouterr().out


def test_doc_ban_thao_g7_ghi_dung_dau(tmp_path):
    d = Gia(tmp_path, con=(), cong=GOI_KY[-1])
    v = K.gom(d).viec[0]
    v.lam()
    assert d.tham_so("G7")["dau_van_tay_chot"] == "0123456789abcdef"


GOI_KY = [("G4", "G4.ky", []), ("G5", "G5.ky", ["mục cần xác nhận: G5-HUMAN-01"]), ("G9", "G9.ky", []), ("G10", "G10.ky", []),
          ("G7", "G7.xac_nhan", ["mục cần xác nhận: G7-HUMAN-04, G7-HUMAN-05"])]


@pytest.mark.parametrize("cong", GOI_KY, ids=[x[0] for x in GOI_KY])
def test_xac_thuc_va_khoa_so_la_mot_lan(tmp_path, cong):
    """Bác sĩ 27/12/2026: hệ ký cổng nhiều quá, chỉ xác thực để thông qua. Ký xong mà hỏi thêm lần nữa chỉ để khoá sổ là hai lần."""
    d, n = Gia(tmp_path, con=(), cong=cong), tra(K.DONG_Y)
    goc = d._lam

    def lam(ten):  # như công cụ thật: ghi chữ ký xong thì sổ khoá mới có việc; khoá xong thì cổng hết mở
        ma = goc(ten)
        if ten == "khoa":
            d.con, d.cong = [], None
        elif ten.startswith(("ky ", "g7_")):
            d.con = ["khoa"]
        return ma
    d._lam = lam
    assert K.ky(d, n) == 0 and len(n.hoi) == 1 and d.nhat_ky[-1] == "khoa", (n.hoi, d.nhat_ky)


def test_nhap_xong_quyet_dinh_cua_hoi_dong_thi_khoa_so_luon(tmp_path):
    d, n = Gia(tmp_path, con=(), cong=("G2", "G2.ky", [])), tra("CO")
    goc = d._lam

    def lam(ten):
        ma = goc(ten)
        d.con = ["khoa"] if ten == "trinh_ky_cong.py" else []
        d.cong = None if ten == "khoa" else d.cong
        return ma
    d._lam = lam
    assert K.ky(d, n) == 0 and d.nhat_ky == ["trinh_ky_cong.py", "khoa"] and len(n.hoi) == 1, (n.hoi, d.nhat_ky)


def test_ky_xong_ma_khoa_so_bi_tu_choi_thi_noi_ro(tmp_path, capsys):
    d = Gia(tmp_path, con=(), cong=GOI_KY[1])
    d.tu_choi = "khoa"
    assert K.ky(d, tra(K.DONG_Y)) == 1 and d.nhat_ky == ["ky G5", "khoa"]
    assert "Đã ghi xong 1 việc trước đó" in capsys.readouterr().out


@pytest.mark.parametrize("cong", GOI_KY, ids=[x[0] for x in GOI_KY])
def test_goi_xac_thuc_noi_bang_loi_thuong(tmp_path, cong):
    """Chạy thử trên đề tài giả lập: nút từng bảo chủ nhiệm «đọc» một dòng lệnh máy và liệt kê mã tiêu chí."""
    van = "\n".join(x for v in K.gom(Gia(tmp_path, con=(), cong=cong)).viec for x in (v.ten, *v.noi_dung, *v.doc))
    assert not re.search(r"approve_gate|--artifact|HUMAN-|<MÃ|\bKý\b", van), van
    assert f"{cong[0]}.docx" in van and "\ntôi " in van


def test_bac_si_bam_nut_thi_viec_cua_may_chi_neu_ten(tmp_path, capsys):
    """Dòng chờ từng in «cổng cứng ở mức CHUA_CHAY — chưa READY để ký — sinh bằng tools/run_g5_auto.py» cho chủ nhiệm đọc."""
    goi = K.Goi(cho=[("agent", "G5, khoá dữ liệu: cổng cứng ở mức CHUA_CHAY (sinh bằng tools/run_g5_auto.py)"), ("hệ", "G7, bản thảo: chờ G6 khoá trước"),
                     ("agent", "điều phối tổng phải thẩm định bảy bước cho gói này rồi mới trình (thiếu phiếu)"), ("người phản biện", "G8: chưa có nhận xét")])
    K.in_goi("x", goi, nguoi=True)
    ra = capsys.readouterr().out
    assert "Hệ còn làm tiếp, bác sĩ chưa phải làm gì: G5, khoá dữ liệu; G7, bản thảo; điều phối tổng phải thẩm định bảy bước" in ra
    assert "tools/" not in ra and "CHUA_CHAY" not in ra and "Chờ người phản biện: G8: chưa có nhận xét" in ra
    K.in_goi("x", goi)
    ra = capsys.readouterr().out
    assert "Chờ agent: G5, khoá dữ liệu: cổng cứng ở mức CHUA_CHAY (sinh bằng tools/run_g5_auto.py)" in ra and "chưa phải làm gì" not in ra, (
        "lượt xem của agent phải giữ lý do để biết sửa gì")
    d = Gia(tmp_path, con=(), cong=GOI_KY[1])
    d.truoc = ["G4"]
    assert K.ky(d, tra()) == 1 and "bác sĩ chưa phải làm gì: G5, khoá dữ liệu.\n" in capsys.readouterr().out


def test_nut_tu_lam_buoc_ke_nen_khong_bao_bac_si_go_lenh(capsys):
    d = object.__new__(K.BoDo)
    assert d.lang(lambda: print("rác\n✅ Đã xác nhận lại lúc 10:00. Bước kế: `python3 tools/so_khoa.py kiem`.") or 0) == 0
    assert capsys.readouterr().out.strip() == "✅ Đã xác nhận lại lúc 10:00."
    assert d.lang(lambda: print("⛔ Từ chối. Bước kế: `python3 x`") or 1) == 1
    assert "Bước kế: `python3 x`" in capsys.readouterr().out, "bị từ chối thì giữ nguyên lời công cụ gốc"


def test_may_do_lau_thi_noi_truoc_va_xong_thi_noi_da_thong_qua(tmp_path, monkeypatch, capsys):
    d = Gia(tmp_path, con=("G1",))
    monkeypatch.delenv("CLAUDECODE", raising=False)
    monkeypatch.setattr(K, "de_tai_that", lambda _y: ["de-tai"])
    monkeypatch.setattr(K, "BoDo", lambda *_: d)
    go = iter(["1\n", K.DONG_Y + "\n"])  # bấm đúp nút: xem mọi đề tài, chọn một, rồi đồng ý
    monkeypatch.setattr(K.sys, "stdin", SimpleNamespace(isatty=lambda: True, readline=lambda: next(go)))
    monkeypatch.setattr(K.sys.stdout, "isatty", lambda: True, raising=False)
    do_that = K.gom
    monkeypatch.setattr(K, "gom", lambda x: print("[đo]") or do_that(x))
    assert K.main(["--yk", str(tmp_path), "--ky"]) == 0
    xem, ky = (re.findall(r"Đang kiểm de-tai|\[đo\]|══ de-tai|Đã nhận lời đồng ý|── 1/2|✅ Đã thông qua cả 2 mục", x)
               for x in capsys.readouterr().out.split("Xác thực đề tài nào?"))
    assert xem == ["Đang kiểm de-tai", "[đo]", "══ de-tai"]
    assert ky == [*xem, "Đã nhận lời đồng ý", "[đo]", "── 1/2", "✅ Đã thông qua cả 2 mục", "[đo]", "══ de-tai"], "lần đo nào cũng báo trước"


def test_loi_xac_nhan_doc_duoc_sau_chu_toi():
    for x in (*(c for _, c in K.LOI_G3 + K.LOI_G4), *K.LOI_KY.values()):
        assert x.startswith(("đã ", "đồng ý ", "xác nhận ")), f"«tôi {x}» không thành câu"


def test_tai_lieu_phai_doc_truoc_khi_xac_thuc(tmp_path, monkeypatch):
    for t in ("G5_A6_x.md", "G5_A6_x.docx", "G5_A7_y.md", "G5_checkpoint.json", "DATA_LOCK_memo.md"):
        (tmp_path / t).write_text(t, encoding="utf-8")
    monkeypatch.setitem(sys.modules, "dung_goi_ky", SimpleNamespace(
        tai_lieu_cong=lambda ra, _s, g: [{"tep": p.name} for p in sorted(ra.glob(f"{g}_*"))]))
    d = SimpleNamespace(ra=tmp_path, yk=tmp_path, study="x")
    with pytest.raises(K.KhongDoDuoc):  # chưa có biên bản khoá thì không mời xác thực với con số trống
        K.BoDo.doc_cong(d, "G5", "G5_checkpoint.json")
    (tmp_path / "DATA_LOCK_manifest.json").write_text(json.dumps(
        {"row_count": 428, "column_count": 8, "lock_date": "2026-12-27", "query_log": {"open_queries": []}}), encoding="utf-8")
    biet, doc = K.BoDo.doc_cong(d, "G5", "G5_checkpoint.json")
    assert biet[0] == "bộ dữ liệu có 428 dòng, 8 biến, khoá ngày 27/12/2026, còn 0 câu hỏi dữ liệu chưa trả lời"
    assert "G5_checkpoint.json" in biet[1] and [x.split(" [")[0] for x in doc] == ["DATA_LOCK_memo.md", "G5_A6_x.docx", "G5_A7_y.md"]
    (tmp_path / "G5_checkpoint.json").write_text("đổi", encoding="utf-8")
    (tmp_path / "G5_A6_x.docx").write_text("đổi", encoding="utf-8")
    sau = K.BoDo.doc_cong(d, "G5", "G5_checkpoint.json")
    assert sau[0][1] != biet[1] and sau[1][1] != doc[1], "tệp đổi thì dấu gói phải đổi, lời đồng ý cũ hết hiệu lực"
    with pytest.raises(K.KhongDoDuoc):
        K.BoDo.doc_cong(d, "G10", "G10_checkpoint.json")
    (tmp_path / "G10_RELEASE_READINESS.json").write_text(json.dumps({"release": {
        "purpose": "JOURNAL_SUBMISSION", "package_version": "1.0", "target_system_or_recipient_ref": "TAP-CHI-01"}}), encoding="utf-8")
    with pytest.raises(K.KhongDoDuoc):  # chưa kê tệp trong gói thì không mời phát hành «đúng các tệp trong gói này»
        K.BoDo.doc_cong(d, "G10", "G10_checkpoint.json")
    (tmp_path / "G10_checkpoint.json").write_text(json.dumps({"release_manifest": {"files": {"a": {}, "b": {}}}}), encoding="utf-8")
    assert K.BoDo.doc_cong(d, "G10", "G10_checkpoint.json")[0][0] == (
        "gói phiên bản 1.0, mục đích: nộp tạp chí, nơi nhận: TAP-CHI-01; gồm 2 tệp, kê đủ trong G10_checkpoint.json")


def test_dau_ban_thao_lay_tu_bo_cham_song(tmp_path, monkeypatch):
    """Nút từng dò dấu trong câu chữ của bước G7; dữ liệu thật không có câu ấy nên bác sĩ đọc xong vẫn không xác nhận được."""
    tra_ve, goi_voi = {"dau_ban_thao": "0123456789abcdef"}, []
    monkeypatch.setitem(sys.modules, "g7_quality_gate", SimpleNamespace(
        evaluate_study=lambda st, ra, *, write=True, repo_root=None: goi_voi.append((st, ra, write)) or tra_ve))
    d = SimpleNamespace(ra=tmp_path, study="x")
    assert K.BoDo.dau_ban_thao(d) == "0123456789abcdef"
    assert goi_voi == [("x", tmp_path, False)], "xem gói thì không được ghi vào hồ sơ đề tài"
    for hong in ({}, {"dau_ban_thao": None}, {"dau_ban_thao": "không đọc được"}):
        tra_ve = hong
        with pytest.raises(K.KhongDoDuoc):
            K.BoDo.dau_ban_thao(d)


def test_agent_khong_ky_duoc(monkeypatch, capsys):
    monkeypatch.setenv("CLAUDECODE", "1")
    monkeypatch.setattr(K.sys, "stdin", SimpleNamespace(isatty=lambda: True))
    monkeypatch.setattr(K.sys, "stdout", SimpleNamespace(isatty=lambda: True, write=lambda _s: 0, flush=lambda: None))
    assert K.main(["--study", "x", "--ky"]) == 3
    assert "agent không ký thay" in capsys.readouterr().err  # đủ terminal mà vẫn từ chối: chính CLAUDECODE chặn
    monkeypatch.delenv("CLAUDECODE")
    monkeypatch.setattr(K.sys, "stdin", SimpleNamespace(isatty=lambda: False))
    assert K.main(["--study", "x", "--ky"]) == 3
    assert "agent không ký thay" in capsys.readouterr().err


def test_ban_do_3d_cam_agent_goi_nut_ky():
    import fnmatch

    import ban_do_3d_giao_viec as GV
    assert "Bash(*ky_mot_lan*--ky*)" in GV.CAM
    assert fnmatch.fnmatch("python3 tools/ky_mot_lan.py --study x --ky-tren-ban-do g.json", "*ky_mot_lan*--ky*"), "đường gọi từ bản đồ cũng nằm trong lệnh cấm agent"


# ── Xác thực ngay trên bản đồ 3D (28/12/2026) ──
def _tren_ban_do(d, tra_loi, da_doc=None, truoc=lambda: None):
    """Chạy một lần xác thực từ bản đồ với hộp giả. Trả (mã, các câu đã hỏi, các bước đã báo)."""
    hoi, buoc, ds = [], [], list(tra_loi)
    da_doc = da_doc or {**json.loads(json.dumps(K.goi_cho_doc(K.gom(d)))), "ten": "Đề tài mẫu"}
    truoc()

    def hop(cau, che):
        hoi.append((cau, che))
        return ds.pop(0) if ds else None
    ma = K.ky_tren_ban_do(d, da_doc, hop, lambda b, **k: buoc.append({"b": b, **k}))
    return ma, hoi, buoc


def test_xac_thuc_tren_ban_do_mot_hop_roi_ghi_du_dung_thu_tu(tmp_path):
    d = Gia(tmp_path)
    ma, hoi, buoc = _tren_ban_do(d, [K.DONG_Y])
    assert ma == 0 and d.nhat_ky == ["ct", "bang", "G1", "khoa"], "cùng thứ tự với nút ở cửa sổ"
    assert len(hoi) == 1 and hoi[0][1] is False and "4 mục của đề tài «Đề tài mẫu»" in hoi[0][0] and "\n4. " in hoi[0][0] and K.DONG_Y in hoi[0][0]
    assert [(b["b"], b.get("i")) for b in buoc] == [("san_sang", None), ("hoi", None), ("kiem", None), ("ghi", 1), ("ghi", 2), ("ghi", 3), ("ghi", 4), ("xong", None)]
    assert [b["ten"] for b in buoc if b["b"] == "ghi"] == [v["ten"] for v in K.goi_cho_doc(K.gom(Gia(tmp_path)))["viec"]]


@pytest.mark.parametrize("chu,dat", [("DONG-Y", True), (" dong-y ", True), ("Đồng ý", True), ("ĐỒNG-Ý", True), ("dong y", True), ("", False), ("co", False), ("ok", False),
                                     ("DONG", False), ("không đồng ý", False), ("DONG-Y?", False), ("dong-y dong-y", False), ("D", False)])
def test_chu_nao_la_loi_dong_y(chu, dat):
    assert K.la_dong_y(chu) is dat


@pytest.mark.parametrize("tra_loi,so_hop", [([None], 1), (["co", None], 2), (["", "co", "khong"], 3)])
def test_dong_hop_hay_go_sai_thi_khong_ghi_gi(tmp_path, tra_loi, so_hop):
    d = Gia(tmp_path)
    ma, hoi, buoc = _tren_ban_do(d, tra_loi)
    assert ma == 1 and d.nhat_ky == [] and len(hoi) == so_hop and [b["b"] for b in buoc] == ["san_sang", "hoi", "thoi"] and "chưa ghi gì" in buoc[-1]["chu"]


def test_go_nham_mot_lan_thi_duoc_go_lai(tmp_path):
    d = Gia(tmp_path)
    ma, hoi, _ = _tren_ban_do(d, ["DONH-Y", K.DONG_Y])
    assert ma == 0 and len(hoi) == 2 and hoi[1][0].startswith("Chữ vừa gõ chưa phải DONG-Y") and d.nhat_ky[-1] == "khoa"


def test_ho_so_khac_ban_da_doc_thi_khong_ghi_du_da_go_dong_y(tmp_path):
    """Máy đo lại SAU lời đồng ý: agent sửa hồ sơ trong lúc bác sĩ đang đọc thì lời ấy không dành cho bản mới."""
    d = Gia(tmp_path)
    ma, _, buoc = _tren_ban_do(d, [K.DONG_Y], truoc=lambda: setattr(d, "dau", "cc"))
    assert ma == 1 and d.nhat_ky == [] and [b["b"] for b in buoc] == ["san_sang", "hoi", "kiem", "da_doi"]


@pytest.mark.parametrize("sua", [lambda g: g["viec"][0]["noi_dung"].append("thêm"), lambda g: g["viec"].pop(), lambda g: g["viec"][0].update(ma="khac"),
                                 lambda g: g["viec"][2]["doc"].append("la.md"), lambda g: g["viec"].reverse()])
def test_ban_hien_tren_trang_sai_mot_chu_la_khong_ghi(tmp_path, sua):
    d = Gia(tmp_path)
    g = json.loads(json.dumps(K.goi_cho_doc(K.gom(d))))
    assert K.dau_da_doc(g["viec"]) == K.gom(d).dau() == g["dau"]
    sua(g)
    ma, _, buoc = _tren_ban_do(d, [K.DONG_Y], g)
    assert ma == 1 and d.nhat_ky == [] and buoc[-1]["b"] == "da_doi"


@pytest.mark.parametrize("luc,so_hop", [(1, 0), (2, 1)])
def test_may_chua_ghi_khoa_duoc_thi_khong_hoi_uong_cong_va_khong_ghi(tmp_path, capsys, luc, so_hop):
    """Đo trước khi hỏi, đo lại sau lời đồng ý. Lý do kỹ thuật nằm ở lời của công cụ, không đổ vào câu nói với bác sĩ."""
    d, lan = Gia(tmp_path), []
    d.chan_khoa = lambda: lan.append(1) or ("🔴 cây làm việc lạc hậu" if len(lan) == luc else "")
    ma, hoi, buoc = _tren_ban_do(d, [K.DONG_Y])
    assert ma == 1 and d.nhat_ky == [] and len(hoi) == so_hop and buoc[-1]["b"] == "chua_khoa_duoc"
    assert "lạc hậu" not in buoc[-1]["chu"] and "cây làm việc lạc hậu" in capsys.readouterr().out


def test_cong_cu_goc_tu_choi_thi_dung_dung_muc_va_noi_ten_muc(tmp_path):
    d = Gia(tmp_path)
    ma, _, buoc = _tren_ban_do(d, [K.DONG_Y], truoc=lambda: setattr(d, "tu_choi", "G1"))
    assert ma == 1 and d.nhat_ky == ["ct", "bang", "G1"] and buoc[-1]["b"] == "tu_choi" and buoc[-1]["i"] == 3 and buoc[-1]["ten"].startswith("Xác nhận G1")


def test_viec_moi_lo_ra_thi_khong_hoi_noi_tiep(tmp_path):
    """Gói kế tiếp phải hiện trên bản đồ để đọc trước đã; hỏi nối tiếp là bắt đồng ý điều chưa đọc."""
    d = Gia(tmp_path)
    d.lo_them = "G3"
    ma, hoi, buoc = _tren_ban_do(d, [K.DONG_Y, K.DONG_Y])
    assert ma == 0 and len(hoi) == 1 and "G3" in d.con and buoc[-1]["b"] == "xong"


def test_khong_co_goi_thi_khong_hoi_va_chua_co_ma_thi_hoi_ma_truoc(tmp_path):
    d = Gia(tmp_path)
    assert _tren_ban_do(d, [K.DONG_Y], {"viec": []})[1:] == ([], [{"b": "khong_co", "chu": "Không có gói nào để xác thực."}])
    d.ref = None
    ma, hoi, _ = _tren_ban_do(d, ["Nguyễn Văn A", K.DONG_Y])
    assert ma == 1 and len(hoi) == 1 and "Không ghi họ tên" in hoi[0][0] and d.nhat_ky == []
    d.ref = None
    assert _tren_ban_do(d, ["PI-01", K.DONG_Y])[0] == 0 and d.ref == "PI-01"


QD = {"nguoi_ky": "Chủ tịch Hội đồng", "hoi_dong": "Hội đồng A", "so": "12/QĐ-A", "ngay": "2026-12-01", "loai": "APPROVED", "de_cuong": "v1.1", "han": PB.KHONG_HAN,
      "icf": PB.CO_ICF, "icf_ban": "v1.0", "tuyen": "RETROSPECTIVE_SECONDARY_DATA"}


def _phieu(d, dien, **doi):
    """Gói có phiếu như trang gửi xuống: đúng bản đang hiện, kèm các ô bác sĩ đã điền."""
    return {**json.loads(json.dumps(K.goi_cho_doc(K.gom(d)))), "ten": "Đề tài mẫu", "dien": dien, **doi}


@pytest.mark.parametrize("tu_choi,ket,ma", [(None, "xong", 0), ("trinh_ky_cong.py", "tu_choi", 1), ("khoa", "tu_choi", 1)])
def test_nhap_quyet_dinh_hoi_dong_bang_phieu_chi_con_mot_hop(tmp_path, tu_choi, ket, ma):
    """Trước đây mười mấy hộp nối nhau. Nay công cụ gốc vẫn hỏi đủ, phiếu trả lời; người chỉ gõ một lời, ở hộp kê đủ những gì đã nhận."""
    d = Gia(tmp_path, con=(), cong=("G2", "G2.ky", []))
    d.tu_choi = tu_choi
    ra, hoi, buoc = _tren_ban_do(d, ["ký thật"], _phieu(d, QD))
    assert (ra, buoc[-1]["b"], len(hoi)) == (ma, ket, 1) and d.hoi is None
    assert all(x in hoi[0][0] for x in ("Đề tài mẫu", "12/QĐ-A", "01/12/2026", "Hội đồng A", "Chấp thuận", "v1.1", "gõ KY THAT")), hoi[0][0]
    assert d.nhan == {**QD, "pham_vi": ""}, "công cụ gốc nhận đúng từng ô"
    assert d.nhat_ky == (["trinh_ky_cong.py"] if tu_choi == "trinh_ky_cong.py" else ["trinh_ky_cong.py", "khoa"])
    assert (buoc[0]["phieu"], len(buoc[0]["muc"])) == ("g2", 2) and [b["b"] for b in buoc][:4] == ["san_sang", "kiem", "hoi", "ghi"]
    assert tu_choi != "khoa" or "Đã ghi quyết định" in buoc[-1]["chu"]


def test_chot_de_tai_moi_bang_phieu(tmp_path):
    phieu = tmp_path / "PHIEU_CHOT_G0_G1_x.md"
    phieu.write_text("phiếu", encoding="utf-8")
    d = Gia(tmp_path, con=())
    d.dau_tien = ("chủ nhiệm", "G0: đọc phiếu rồi chốt", phieu)
    dien = {"cau_1": "dung", "tra_1": "2026-12-20"}
    ra, hoi, buoc = _tren_ban_do(d, ["Đồng ý"], _phieu(d, dien))
    assert ra == 0 and d.nhat_ky == ["de_xuat_g0_g1.py"] and len(hoi) == 1 and [b["b"] for b in buoc] == ["san_sang", "kiem", "hoi", "ghi", "xong"]
    assert d.nhan == dien and "20/12/2026" in hoi[0][0] and "gõ DONG-Y" in hoi[0][0] and buoc[0]["phieu"] == "chot"
    d.nhat_ky.clear()
    g = _phieu(d, dien)
    phieu.write_text("phiếu soạn lại", encoding="utf-8")
    ra, hoi, buoc = _tren_ban_do(d, ["DONG-Y"], g)
    assert ra == 1 and not hoi and buoc[-1]["b"] == "da_doi" and d.nhat_ky == [], "phiếu đã soạn lại thì lời đồng ý không dành cho bản mới"


@pytest.mark.parametrize("dien,chu", [({}, "Người ký"), (None, "Tải lại"), ({**QD, "ngay": "2999-01-01"}, "tương lai"), ({**QD, "den": "2027-01-01"}, "không còn dùng")])
def test_phieu_sai_thi_khong_goi_cong_cu(tmp_path, dien, chu):
    d = Gia(tmp_path, con=(), cong=("G2", "G2.ky", []))
    ra, hoi, buoc = _tren_ban_do(d, ["KY THAT"], _phieu(d, dien))
    assert ra == 1 and not hoi and d.nhat_ky == [] and buoc[-1]["b"] == "phieu_sai" and chu in buoc[-1]["chu"] and "Chưa ghi gì" in buoc[-1]["chu"]


@pytest.mark.parametrize("tra_loi", [[None], ["dong y"] * 3])
def test_dong_hop_cua_phieu_hay_go_sai_loi_thi_khong_ghi(tmp_path, tra_loi):
    d = Gia(tmp_path, con=(), cong=("G2", "G2.ky", []))
    ra, hoi, buoc = _tren_ban_do(d, tra_loi, _phieu(d, QD))
    assert ra == 1 and len(hoi) == len(tra_loi) and d.nhat_ky == [] and buoc[-1]["b"] == "thoi" and "chưa ghi gì" in buoc[-1]["chu"]


def test_cau_hoi_doi_tu_luc_doc_thi_khong_ghi(tmp_path):
    """Thiết kế hay câu hỏi đổi sau khi bác sĩ mở phiếu: chữ đã điền dành cho câu cũ, không gán sang câu mới."""
    d = Gia(tmp_path, con=(), cong=("G2", "G2.ky", []))
    g = _phieu(d, QD)
    d.thiet_ke = "sr_ma"
    ra, hoi, buoc = _tren_ban_do(d, ["KY THAT"], g)
    assert ra == 1 and not hoi and d.nhat_ky == [] and buoc[-1]["b"] == "da_doi"
    d.thiet_ke, d.cong = "cross_sectional", None
    assert _tren_ban_do(d, ["KY THAT"], g)[2][-1]["b"] == "da_doi", "hồ sơ không còn chờ quyết định của Hội đồng"


@pytest.mark.parametrize("ten", ["Đề tài mẫu", "Tên đề tài rất dài " * 20])
def test_hop_cuoi_khong_bao_gio_dai_qua_mot_hop(tmp_path, ten):
    """Hộp của máy chỉ hiện phần cuối của lời quá dài: người bấm sẽ đồng ý với phần đầu mà không thấy. Phiếu dài tới đâu thì `loi_phieu` cũng chặn trước mức ấy."""
    o = [{"khoa": f"o{i}", "nhan": f"Ô {i}", "hoi": f"Ô {i}"} for i in range(40)]  # «Ô 1» là phần đầu của «Ô 10»: phải khớp ô dài hơn
    dai = next(n for n in range(200, 0, -1) if not PB.loi_phieu(o, {x["khoa"]: "x" * n for x in o}))
    d, hoi = {x["khoa"]: "x" * dai for x in o}, []
    tl = PB.TraLoi(o, d, lambda c, che: hoi.append(c), lambda *_a, **_k: None, ten if len(ten) <= 170 else ten[:170], {"i": 1, "n": 2, "ten": K.GHI_G2})
    for x in o:
        assert tl(f"{x['hoi']}: ", False) == "x" * dai
    assert tl("Gõ đúng chữ  KY THAT  để ký: ", False) is None and 900 < len(hoi[0]) <= HH.TRAN_CHU and "o39" not in hoi[0] and "Ô 39" in hoi[0]


@pytest.mark.parametrize("doi,chu", [({"so": " 12/QĐ-A"}, "ký tự lạ"), ({"so": "12\x07"}, "ký tự lạ"), ({"so": "x" * 201}, "dài quá 200 chữ"), ({"ngay": "01/12/2026"}, "một ngày hợp lệ"),
                                     ({"han": PB.CO_HAN, "den": "2026-12-01"}, "đã qua"), ({"han": PB.CO_HAN, "den": "2026-12-28"}, "")])
def test_luat_cua_tung_o(doi, chu):
    ra = PB.loi_phieu(PB.o_g2("cross_sectional"), {**QD, **doi}, "2026-12-28")
    assert (chu in ra) if chu else ra == "", ra


def test_tong_quan_tim_y_van_truoc_ngay_dang_ky_thi_chan():
    o, d = PB.o_g2("sr_ma"), {**QD, "noi_dk": "PROSPERO", "ma_dk": "CRD1", "ngay_dk": "2026-11-20"}
    assert "đứng trước ô «Ngày đăng ký»" in PB.loi_phieu(o, {**d, "ngay_tim": "2026-11-19"}, "2026-12-28")
    assert PB.loi_phieu(o, {**d, "ngay_tim": "2026-11-20"}, "2026-12-28") == ""


def _tra_loi(dien, o=None, go=("chữ người gõ", K.DONG_Y, PB.KY_THAT)):
    hoi, con = [], list(go)
    return PB.TraLoi(o or PB.o_g2("cross_sectional"), dien, lambda c, che: (hoi.append((c, che)), con.pop(0))[1], lambda *_a, **_k: None, "x", {"i": 1, "n": 1, "ten": "x"}), hoi


def test_cong_cu_hoi_lai_mot_o_thi_hoi_nguoi_khong_tra_lai_y_cu():
    """Công cụ hỏi lại nghĩa là nó không nhận chữ ấy: đưa lại y cũ thì vòng hỏi không bao giờ dừng."""
    tl, hoi = _tra_loi(QD)
    assert tl("SỐ quyết định: ", False) == "12/QĐ-A" and not hoi
    assert tl("SỐ quyết định: ", False) == "chữ người gõ" and len(hoi) == 1


def test_danh_sach_cua_cong_cu_khong_co_lua_chon_ay_thi_hoi_nguoi():
    tl, hoi = _tra_loi(QD)
    assert tl("Loại quyết định:\n  1) EXEMPT\n  2) APPROVED\nChọn số: ", False) == "2" and not hoi
    tl, hoi = _tra_loi(QD)
    assert tl("Loại quyết định:\n  1) EXEMPT\n  2) WAIVER\nChọn số: ", False) == "chữ người gõ" and len(hoi) == 1


def test_hop_khong_lap_lai_chu_vua_dua_vao():
    """Cửa sổ lệnh nhắc lại chữ vừa gõ ở đầu câu sau; hộp chỉ được hiện đúng câu công cụ hỏi."""
    tl, hoi = _tra_loi(QD)
    assert tl("SỐ quyết định: ", False) == "12/QĐ-A"
    tl("12/QĐ-A\n  Câu chưa có ô nào: ", False)
    assert hoi == [("Câu chưa có ô nào:", False)]


def test_o_da_dien_ma_cong_cu_khong_hoi_thi_hop_cuoi_noi_ro():
    tl, hoi = _tra_loi(QD, go=[PB.KY_THAT])
    for cau in ("Người ký: ", "Tên/mã Hội đồng: "):
        tl(cau, False)
    assert tl("Gõ đúng chữ  KY THAT  để ký: ", False) == PB.KY_THAT
    assert "Công cụ không dùng tới: Số quyết định, Ngày phê duyệt" in hoi[0][0]


def test_phieu_hoi_dong_lay_phien_ban_tu_ho_so_va_van_ban_khac_thi_chua_ghi():
    """Bộ chấm G2 so phiên bản từng chữ, nên phiếu cho chọn đúng chữ hồ sơ đang ghi; chọn «khác» thì không bao giờ tới được công cụ ký."""
    o = PB.o_g2("cross_sectional", {"de_cuong": "1.0 ", "icf_ban": "1.0"})
    d = {**QD, "de_cuong": "1.0", "icf_ban": "1.0"}
    assert PB.loi_phieu(o, d, "2026-12-28") == "" and "chưa chọn đúng" in PB.loi_phieu(o, {**d, "de_cuong": "v1.0"}, "2026-12-28")
    for k in ("de_cuong", "icf_ban"):
        assert "sửa hồ sơ cho khớp" in PB.loi_phieu(o, {**d, k: PB.KHAC}, "2026-12-28")
    tl = PB.TraLoi(o, d, lambda *_a: None, lambda *_a, **_k: None, "x", {"i": 1, "n": 1, "ten": "x"})
    assert tl("Phiên bản đề cương được duyệt (vd v1.1): ", False) == "1.0" and tl.nhan["de_cuong"][1].startswith("1.0, ")
    mien = {x["khoa"]: x for x in PB.o_g2("cross_sectional", {"de_cuong": "1.0", "icf": "miễn"})}
    assert [c[0] for c in mien["icf"]["chon"]] == [PB.MIEN_ICF, PB.KHAC] and "goi_y" in mien["icf_ban"], "hồ sơ xin miễn mà Hội đồng không cho miễn cũng là văn bản khác hồ sơ"
    assert PB.o_g2("rct") == PB.o_g2("rct", {"de_cuong": "", "icf_ban": None}), "chưa biết hồ sơ ghi gì thì vẫn là ô gõ"


def test_chu_cua_de_xuat_chep_duoi_cau_hoi_gon_va_khong_mat_nghia():
    assert PB.chu_ghi("a<br>b <br/> c") == "a\nb\nc" and len(PB.chu_ghi("từ " * 900)) <= PB.TRAN_GHI + 1 and PB.chu_ghi("từ " * 900).endswith("từ…")
    o = PB.o_chot([("G0 · Khả thi", "A?"), ("G1 · Thời gian", "B?")], ["COMET", "Nơi khác"], {"A?": "đủ", "B?": " ", "COMET": "chưa có"})
    assert [x.get("ghi") for x in o] == ["đủ", None, "chưa có", None] and "bộ kết cục cốt lõi" in o[2]["goi_y"] and o[3]["goi_y"] == ""


def _yk():
    try:
        return K.tim_yk()
    except K.KhongDoDuoc:
        return None


@pytest.mark.skipif(os.name == "nt" or _yk() is None, reason="cần repo y khoa cạnh repo này và cửa sổ lệnh giả")
@pytest.mark.parametrize("thiet_ke,them", [("cross_sectional", {}), ("sr_ma", {"noi_dk": "PROSPERO", "ma_dk": "CRD1", "ngay_dk": "2026-11-20", "ngay_tim": "2026-11-21"}),
                                           ("rct", {"tuyen": PB.TUYEN_MOI, "noi_dk": "OSF Registries", "ma_dk": "abcde", "ngay_dk": "2026-11-20", "han": PB.CO_HAN, "den": "2099-12-01"})])
def test_cong_cu_ky_that_hoi_cau_nao_phieu_cung_co_o(tmp_path, thiet_ke, them):
    """Chạy đúng phần phỏng vấn của công cụ ký ở repo y khoa trong cửa sổ lệnh giả: công cụ đổi câu hỏi thì bài này đỏ, thay vì bác sĩ gặp lại chuỗi hộp."""
    (tmp_path / "G2_checkpoint.json").write_text(json.dumps({"design_code": thiet_ke}), encoding="utf-8")
    (tmp_path / "chay.py").write_text(f"""import json, sys
from pathlib import Path
sys.path.insert(0, {str(_yk() / "tools")!r})
import trinh_ky_cong as T
kq = T.phong_van_g2(Path({str(tmp_path)!r}))
if input("\\n  Gõ đúng chữ  KY THAT  để ký (mọi thứ khác = huỷ): ").strip() != "KY THAT": sys.exit(1)
Path({str(tmp_path / "kq.json")!r}).write_text(json.dumps(kq, ensure_ascii=False), encoding="utf-8")
""", encoding="utf-8")
    o, dien, hop = PB.o_g2(thiet_ke), {**QD, **them}, []
    assert PB.loi_phieu(o, dien, "2026-12-28") == ""
    tl = PB.TraLoi(o, dien, lambda c, che: hop.append(c) or "ký thật", lambda *_a, **_k: None, "Đề tài mẫu", {"i": 1, "n": 2, "ten": K.GHI_G2})
    assert HH.chay_hoi_qua_hop([sys.executable, "-B", str(tmp_path / "chay.py")], tmp_path, tl, lambda _x: None) == 0
    kq = json.loads((tmp_path / "kq.json").read_text(encoding="utf-8"))
    assert len(hop) == 1 and "Công cụ không dùng tới" not in hop[0], "mọi câu đều có ô; chỉ còn lời đồng ý cuối"
    assert (kq["g2_approval_number"], kq["g2_ethics_decision"], kq["g2_protocol_version"], kq["g2_recruitment_mode"]) == (dien["so"], dien["loai"], dien["de_cuong"], dien["tuyen"])
    assert [kq.get(k) for k in ("g2_valid_until", "g2_first_search_date", "g2_registration_id")] == [them.get(k) for k in ("den", "ngay_tim", "ma_dk")]


@pytest.mark.skipif(_yk() is None, reason="cần repo y khoa cạnh repo này")
def test_o_cua_phieu_chep_dung_dieu_ho_so_dang_ghi(tmp_path):
    """Phiếu hỏi «đúng thực tế không» thì phải cho thấy đang hỏi điều gì; phiên bản thì lấy đúng chữ mà bộ chấm G2 đem so (tập dượt 28/12/2026)."""
    ra = tmp_path / "exports" / "x"
    ra.mkdir(parents=True)
    dx = {"G0": {"a": {"gia_tri": "đủ 220 người", "bac_si_kiem": "Đủ người không?"}, "b": {"gia_tri": "trong 6 tháng", "bac_si_kiem": "Đủ người không?"},
                 "c": {"gia_tri": "máy tự kiểm được"}, "bo_ket_cuc_cot_loi": {"gia_tri": {"ket_qua": "chua_co"}}},
          "G1": {"design": {"gia_tri": "cross_sectional", "bac_si_kiem": "Làm thiết kế này được không?"}}}
    (ra / "chay.py").write_text(f"""import json, sys
from pathlib import Path
sys.path[:0] = [{str(Path(K.__file__).parent)!r}, {str(_yk() / "tools")!r}]
import de_xuat_g0_g1 as DX, ky_mot_lan as K
ra, kq = Path({str(ra)!r}), []
d = K.BoDo.__new__(K.BoDo)
d.yk, d.study, d.ra = ra.parents[1], "x", ra
(ra / DX.TEP.format(study="x")).write_text(json.dumps({dx!r}), encoding="utf-8")
DX.cong_can_chot = lambda *_a: ["G0", "G1"]
for g2 in ({{"protocol_version": "1.0", "icf_version": "1.2"}}, {{"protocol_version": "1.0", "icf_version": "1.2", "icf_waiver_requested": True}}, {{}}):
    (ra / "study_meta.json").write_text(json.dumps({{"gate_params": {{"G2": g2}}}}), encoding="utf-8")
    kq.append({{o["khoa"]: [c[0] for c in o.get("chon") or []] for o in d.o_g2()}})
kq.append([[o["nhan"], o.get("ghi")] for o in d.o_chot()])
DX.cong_can_chot = lambda *_a: ["G1"]
kq.append([o["nhan"] for o in d.o_chot()])
print(json.dumps(kq))
""", encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", str(ra / "chay.py")], capture_output=True, text=True, encoding="utf-8", cwd=tmp_path)
    assert r.returncode == 0, r.stderr[-900:]
    thuong, mien, trong, chot, chi_g1 = json.loads(r.stdout.splitlines()[-1])
    assert (thuong["de_cuong"], thuong["icf_ban"], thuong["icf"]) == (["1.0", PB.KHAC], ["1.2", PB.KHAC], [PB.CO_ICF, PB.MIEN_ICF])
    assert (mien["icf"], mien["icf_ban"]) == ([PB.MIEN_ICF, PB.KHAC], []), "hồ sơ xin miễn thì không bắt chọn một phiên bản phiếu đồng thuận"
    assert (trong["de_cuong"], trong["icf_ban"]) == ([], []), "hồ sơ chưa ghi phiên bản thì để ô gõ, không bịa lựa chọn"
    assert chot[0] == ["Đủ người không?", "đủ 220 người\ntrong 6 tháng"] and chot[1][0] == "Làm thiết kế này được không?" and chot[1][1] not in ("cross_sectional", None)
    assert [x[0] for x in chot[2:]] == ["Ngày bác sĩ tự tra WHO ICTRP", "Ngày bác sĩ tự tra COMET"] and chot[2][1] is None and chot[3][1], "nơi tra COMET thì nói đề xuất đang ghi gì"
    assert chi_g1 == ["Làm thiết kế này được không?"], "chỉ chốt lại đề cương thì không hỏi lại ngày tra của câu hỏi nghiên cứu"


def _dong_su_kien(chu):
    return [json.loads(x[len(K.DAU_BAO):]) for x in chu.splitlines() if x.startswith(K.DAU_BAO)]


def test_noi_voi_hop_that_bao_tung_buoc_va_may_khong_co_hop_thi_ma_rieng(tmp_path, monkeypatch, capsys):
    d, lenh_that = Gia(tmp_path), K.BoDo.lenh
    monkeypatch.setattr(K, "BoDo", lambda *_: d)
    monkeypatch.setattr(K, "de_tai_that", lambda _y: ["de-tai"])
    tep = tmp_path / "goi.json"
    tep.write_text(json.dumps({**K.goi_cho_doc(K.gom(d)), "ten": "Đề tài mẫu"}, ensure_ascii=False), encoding="utf-8")
    lenh = ["--study", "de-tai", "--yk", str(tmp_path), "--ky-tren-ban-do", str(tep)]
    monkeypatch.delenv("CLAUDECODE", raising=False)

    def khong_hop(*_a, **_k):
        raise K.HH.KhongCoHop("màn hình đang khoá")
    monkeypatch.setattr(K.HH, "go", khong_hop)
    assert K.main(lenh) == K.MA_KHONG_HOP and d.nhat_ky == []
    assert [x["b"] for x in _dong_su_kien(capsys.readouterr().out)] == ["san_sang", "hoi", "hop", "khong_hop"]
    nut = []
    monkeypatch.setattr(K.HH, "go", lambda cau, dong_y, **k: nut.append((dong_y, k["che"])) or K.DONG_Y)
    monkeypatch.setattr(K.HH, "chay_hoi_qua_hop", lambda lenh, cwd, hoi, in_ra: in_ra("đã khoá\n") or d.nhat_ky.append(Path(lenh[2]).name) or 0)
    d.lenh = lambda *ds: lenh_that(d, *ds)
    assert K.main(lenh) == 0 and nut == [("Xác thực", False)] and d.nhat_ky[-1] == "so_khoa.py", "công cụ gốc chạy qua hộp, không đòi cửa sổ lệnh"
    ra = capsys.readouterr().out
    assert [x["b"] for x in _dong_su_kien(ra)] == ["san_sang", "hoi", "hop", "hop_xong", "kiem", "ghi", "ghi", "ghi", "ghi", "xong"]
    assert not [x for x in ra.splitlines() if K.DAU_BAO in x and not x.startswith(K.DAU_BAO)], "dòng máy đọc luôn đứng riêng, không dính vào chữ của công cụ"


def test_khong_do_lai_duoc_thi_noi_khong_do_duoc(tmp_path, monkeypatch, capsys):
    d = Gia(tmp_path)
    tep = tmp_path / "goi.json"
    tep.write_text(json.dumps(K.goi_cho_doc(K.gom(d))), encoding="utf-8")
    monkeypatch.setattr(K, "BoDo", lambda *_: d)
    monkeypatch.setattr(K, "de_tai_that", lambda _y: ["de-tai"])
    monkeypatch.delenv("CLAUDECODE", raising=False)
    monkeypatch.setattr(K.HH, "go", lambda *_a, **_k: K.DONG_Y)

    def hong(_d):
        raise K.KhongDoDuoc("tệp đang bận")
    monkeypatch.setattr(K, "gom", hong)
    assert K.main(["--study", "de-tai", "--yk", str(tmp_path), "--ky-tren-ban-do", str(tep)]) == 2 and d.nhat_ky == []
    assert _dong_su_kien(capsys.readouterr().out)[-1]["b"] == "khong_do"


@pytest.mark.parametrize("them,moi_truong", [([], "1"), (["--ky"], None)])
def test_phien_claude_hay_lenh_lan_lon_thi_tu_choi_truoc_khi_hien_hop(tmp_path, monkeypatch, them, moi_truong):
    monkeypatch.setenv("CLAUDECODE", "1") if moi_truong else monkeypatch.delenv("CLAUDECODE", raising=False)
    monkeypatch.setattr(K.HH, "go", lambda *_a, **_k: pytest.fail("đã hiện hộp"))
    monkeypatch.setattr(K, "de_tai_that", lambda _y: pytest.fail("đã đọc hồ sơ"))
    assert K.main(["--study", "de-tai", "--ky-tren-ban-do", str(tmp_path / "g.json"), *them]) == 3
    monkeypatch.delenv("CLAUDECODE", raising=False)
    assert K.main(["--ky-tren-ban-do", str(tmp_path / "g.json")]) == 3, "thiếu đề tài"


def test_ma_nguoi_ky_lay_tu_ho_so(tmp_path):
    assert K.ma_nguoi_ky(tmp_path) is None
    (tmp_path / "_bien-phai-sinh.csv").write_text(
        "ten_bien,nguoi_duyet\na,PI:PI-X-01:2026-01-01:ab\nb,THONG_KE_VIEN:T:2026-01-01:ab\n", encoding="utf-8")
    so = [{"reviewer_role": "STATISTICIAN", "reviewer_identity_reference": "TKV-01"}, {"reviewer_role": "PI", "reviewer_identity_reference": "PI-Y-01"},
          *[{"reviewer_role": "PI", "reviewer_identity_reference": "Ho Ten That"}] * 2]
    (tmp_path / "approval_ledger.json").write_text(json.dumps(so), encoding="utf-8")
    assert K.ma_nguoi_ky(tmp_path) == "PI-X-01"
    (tmp_path / "_bien-phai-sinh.csv").unlink()
    assert K.ma_nguoi_ky(tmp_path) == "PI-Y-01", "chưa có công thức nào được duyệt thì lấy ở sổ cái, không bắt chủ nhiệm gõ lại"
    (tmp_path / "approval_ledger.json").write_text("{", encoding="utf-8")
    assert K.ma_nguoi_ky(tmp_path) is None
