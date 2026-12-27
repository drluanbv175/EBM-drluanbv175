# -*- coding: utf-8 -*-
"""Nút ký một lần: một DONG-Y cho cả gói, đúng thứ tự, không ký ngầm, không ký thay (27/12/2026)."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ky_mot_lan as K  # noqa: E402


class Gia:
    """Bộ đo giả: `con` là những việc còn mở; làm xong thì việc đó biến mất, như công cụ thật."""

    def __init__(self, tmp, con=("ct", "bang", "G1"), cong=None):
        self.con, self.cong, self.study, self.ref = list(con), cong, "de-tai", "PI-01"
        self.yk, self.ra, self.nhat_ky, self.tu_choi, self.lo_them, self.chan = tmp, tmp, [], None, None, ""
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
        return self._lam({"so_khoa.py": "khoa", "approve_gate.py": "ky " + (ds[4] if len(ds) > 4 else "")}.get(ds[0], ds[0]))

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
        return getattr(self, "vuong", []), getattr(self, "xem", []), 26

    def agent_con_viec(self, cong=()):
        return getattr(self, "dang_do", []), getattr(self, "chua_pb", [])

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
    assert goi.viec and d.da_xet == xet and "Điều phối tổng đã thông qua và chịu trách nhiệm" in capsys.readouterr().out
    d.vuong = [("agent", "các cổng còn lệch nhau, cỡ mẫu")]
    n = tra(K.DONG_Y)
    assert K.ky(d, n) == 1 and n.hoi == [] and d.nhat_ky == [] and d.vuong[0] in K.gom(d).cho


def test_doi_chieu_xuyen_cong_chan_dung_cho():
    def truc(muc, cong, nguon, **k):
        return {"ma": "x", "ten": muc + nguon, "muc": muc, "ghi_chu": "", "cong_trach_nhiem": cong, "nguon": [{"cong": nguon}], **k}
    ds = [truc("khop", ["G1"], "G1"), truc("lech_cung", ["G3", "G10"], "G3–G4"), truc("lech_mem", ["G1", "G10"], "G1–G2"),
          truc("lech_mem", ["G3", "G6"], "G3–G6"), truc("lech_cung", ["G6"], "G6"), truc("can_xem", ["G1"], "G1"),
          truc("lech_cung", ["G1"], "G1", vai_giai_quyet="PI"), truc("lech_mem", ["G3"], "G3", cho_khau_mo={"khau": "G1"})]
    d = object.__new__(K.BoDo)
    d.study, ra = "x", json.dumps({"thong_so": ds, "tong": {"khop": 1}})
    d.goi = lambda *_: SimpleNamespace(stdout=ra, stderr="")
    vuong, xem, khop = d.xuyen_cong(K.CONG_HO_SO)
    assert [a for a, _ in vuong] == ["agent", "agent", "chủ nhiệm"] and khop == 1
    assert [x.split(":")[0] for x in xem] == ["lech_memG3–G6", "can_xemG1"]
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
    assert [v.ma for v in goi.viec] == ["ky-G4"] and "dữ liệu thiếu" in " ".join(goi.viec[0].noi_dung)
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


def test_doc_ban_thao_g7_ghi_dung_dau(tmp_path):
    ct = ['mục còn mở: G7-HUMAN-04', 'đặt dau_van_tay_chot="0123456789abcdef"']
    d = Gia(tmp_path, con=(), cong=("G7", "G7.xac_nhan", ct))
    v = K.gom(d).viec[0]
    v.lam()
    assert d.tham_so("G7")["dau_van_tay_chot"] == "0123456789abcdef"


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
    import ban_do_3d_giao_viec as GV
    assert "Bash(*ky_mot_lan*--ky*)" in GV.CAM


def test_ma_nguoi_ky_lay_tu_ho_so(tmp_path):
    assert K.ma_nguoi_ky(tmp_path) is None
    (tmp_path / "_bien-phai-sinh.csv").write_text(
        "ten_bien,nguoi_duyet\na,PI:PI-X-01:2026-01-01:ab\nb,THONG_KE_VIEN:T:2026-01-01:ab\n", encoding="utf-8")
    assert K.ma_nguoi_ky(tmp_path) == "PI-X-01"
