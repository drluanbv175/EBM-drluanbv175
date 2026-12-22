# -*- coding: utf-8 -*-
"""CỔNG CHỜ ENDNOTE RẢNH trước lệnh ghi (15/12/2026, BH191).

Số đo của phiên chính (15/12/2026): lượt nạp nối 24 chủ đề KHÔNG chờ gặp hộp thoại modal «Database error. Please verify that
no other user has this library open simultaneously with write access…» 2 lần trong 4 chủ đề (05:38:56, 07:51) — lệnh nhập hụt
0/1. Ngay trước lần 07:51, phép tra thùng rác (`doc_thung_rac`, sqlite `mode=ro`) báo «database is locked»: EndNote còn giữ
khoá ghi việc của chủ đề trước (gắn PDF, Abstract, đánh chỉ mục PDF vào pdb.eni) khi lệnh nhập kế tiếp phát ra. Vòng có cổng
chờ: 20/20 chủ đề, 24 bài, 0 lỗi (hai lần chờ 168 s và 163 s).

Các chốt khoá:
  ① `do_ranh`: có sdb.nal ⇒ bận; sdb.eni HAY pdb.eni đổi < 45 giây ⇒ bận; sdb.eni bị khoá ghi ⇒ bận; đủ ba ⇒ rảnh; thiếu
     pdb.eni không chặn; không đo được (thiếu sdb.eni, lỗi sqlite khác) ⇒ ném, KHÔNG BAO GIỜ là rảnh;
  ② `cho_ranh` (đồng hồ + ngủ tiêm được — không ngủ thật): chờ tới khi rảnh rồi trả số giây đã chờ; quá trần ⇒ `EndNoteChuaRanh`
     (bỏ lượt); không đo được kéo dài ⇒ tới trần bỏ lượt; thiếu sdb.eni ⇒ bỏ lượt ngay; tiến trình chờ ra stderr (MCP);
  ③ `EndNoteMac`: lệnh nhập qua cổng ĐỦ ba điều kiện TRƯỚC `import`; cổng ném ⇒ không gửi `import`; đăng nhóm/gắn tệp/ghi trường
     qua cổng nhẹ (không đòi yên 45 giây); show/highlight không qua cổng; EndNote giả không đo thư viện thật;
  ④ lượt nạp nhiều chủ đề: một chủ đề quá trần ⇒ bỏ CẢ lượt (chủ đề sau không gọi ghi), mã thoát 2, PDF vừa đặt được dọn.

Ngoại tuyến; thư viện giả trong tmp_path (sqlite thật để đo khoá); không chạm EndNote thật.
"""
from __future__ import annotations

import importlib.util
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


SK = _nap("_sk_cr1215", "endnote_suc_khoe.py")
N = _nap("_nec_cr1215", "nap_endnote_chu_de.py")

GOC = 1_797_300_000.0  # giờ tường giả (15/12/2026)


class DongHo:
    """Đồng hồ giả: `ngu` đẩy cả đồng hồ đếm trần lẫn giờ tường (so mtime); `moi_buoc` chạy sau mỗi lần ngủ."""

    def __init__(self, moi_buoc=None):
        self.t, self.ngu_ds, self.moi_buoc = 0.0, [], moi_buoc

    def dong_ho(self):
        return self.t

    def bay_gio(self):
        return GOC + self.t

    def ngu(self, s):
        assert s > 0, "ngủ 0 giây — vòng chờ quay rỗng"
        self.ngu_ds.append(s)
        self.t += s
        if self.moi_buoc:
            self.moi_buoc(self)


def _thu_vien(tmp_path: Path, *, pdb: bool = True) -> Path:
    tv = tmp_path / "Thu vien.enl"  # có dấu cách như thư viện thật («My EndNote Library.enl»)
    tv.write_text("", encoding="utf-8")
    thu_muc = tv.with_suffix(".Data") / "sdb"
    thu_muc.mkdir(parents=True)
    kn = sqlite3.connect(thu_muc / "sdb.eni")
    kn.execute("CREATE TABLE refs (id INTEGER PRIMARY KEY, trash_state INTEGER, accession_number TEXT, "
               "electronic_resource_number TEXT)")
    kn.execute("INSERT INTO refs VALUES (1, 0, '12345678', '10.1/x')")
    kn.commit()
    kn.close()
    if pdb:
        (thu_muc / "pdb.eni").write_bytes(b"\0" * 16)
    _dat_tuoi(tv, 600)
    return tv


def _dat_tuoi(tv: Path, giay: float, *, chi: str | None = None) -> None:
    """Đặt mtime sdb.eni / pdb.eni = GOC − giay (giờ tường giả)."""
    for ten in ("sdb.eni", "pdb.eni"):
        p = SK.sdb(tv).with_name(ten)
        if p.exists() and (chi is None or chi == ten):
            os.utime(p, (GOC - giay, GOC - giay))


# ── ① do_ranh ──────────────────────────────────────────────────────────────────────────────────────────────────────


def test_ranh_khi_du_ba_dieu_kien(tmp_path):
    tv = _thu_vien(tmp_path)
    assert SK.do_ranh(tv, bay_gio=GOC) is None


def test_co_sdb_nal_la_ban(tmp_path):
    tv = _thu_vien(tmp_path)
    SK.tep_nhat_ky(tv).write_bytes(b"")  # có tệp là đang ghi — kể cả header đã xoá
    ly = SK.do_ranh(tv, bay_gio=GOC)
    assert ly and "sdb.nal" in ly
    assert SK.do_ranh(tv, yen_giay=0, bay_gio=GOC), "cổng nhẹ (yen_giay=0) vẫn phải chờ giao dịch đóng"


@pytest.mark.parametrize("ten", ["sdb.eni", "pdb.eni"])
def test_mtime_moi_la_ban(tmp_path, ten):
    tv = _thu_vien(tmp_path)
    _dat_tuoi(tv, 10, chi=ten)
    ly = SK.do_ranh(tv, bay_gio=GOC)
    assert ly and ten in ly and "45" in ly
    _dat_tuoi(tv, 46, chi=ten)
    assert SK.do_ranh(tv, bay_gio=GOC) is None
    _dat_tuoi(tv, 10, chi=ten)
    assert SK.do_ranh(tv, yen_giay=0, bay_gio=GOC) is None, "yen_giay=0 bỏ điều kiện yên"


def test_mtime_tuong_lai_la_ban(tmp_path):
    tv = _thu_vien(tmp_path)
    _dat_tuoi(tv, -30, chi="sdb.eni")  # lệch đồng hồ: chưa chứng minh được yên ⇒ bận
    assert SK.do_ranh(tv, bay_gio=GOC)


def test_thieu_pdb_khong_chan(tmp_path):
    tv = _thu_vien(tmp_path, pdb=False)
    assert SK.do_ranh(tv, bay_gio=GOC) is None


class KhoaNgoai:
    """EndNote giả ở TIẾN TRÌNH KHÁC giữ khoá ghi — như thật: F_GETLK không thấy khoá của chính tiến trình đang hỏi."""
    MA = ("import sqlite3, sys\n"
          "k = sqlite3.connect(sys.argv[1], isolation_level=None)\n"
          "k.execute('BEGIN EXCLUSIVE'); print('giu', flush=True)\n"
          "sys.stdin.readline(); k.execute('ROLLBACK'); k.close(); print('nha', flush=True)\n")

    def __init__(self, csdl: Path):
        self.p = subprocess.Popen([sys.executable, "-c", self.MA, str(csdl)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, encoding="utf-8", errors="replace")
        assert self.p.stdout.readline().strip() == "giu"
        self.dang_giu = True

    def nha(self):
        if self.dang_giu:
            self.dang_giu = False
            self.p.communicate("\n", timeout=30)


def test_bi_khoa_ghi_la_ban(tmp_path):
    tv = _thu_vien(tmp_path)
    khac = KhoaNgoai(SK.sdb(tv))  # EndNote đang giữ khoá ghi
    try:
        ly = SK.do_ranh(tv, bay_gio=GOC)
        assert ly and "khoá ghi" in ly and "locked" in ly
    finally:
        khac.nha()
    assert SK.do_ranh(tv, bay_gio=GOC) is None


def test_khong_do_duoc_thi_nem_khong_bao_gio_ranh(tmp_path):
    tv = _thu_vien(tmp_path)
    with pytest.raises(OSError):
        SK.do_ranh(tmp_path / "khong-co.enl", bay_gio=GOC)
    kn = sqlite3.connect(SK.sdb(tv))
    kn.execute("DROP TABLE refs")  # lược đồ khác ⇒ không đo được
    kn.commit()
    kn.close()
    _dat_tuoi(tv, 600)
    with pytest.raises(sqlite3.Error):
        SK.do_ranh(tv, bay_gio=GOC)


# ── ② cho_ranh ─────────────────────────────────────────────────────────────────────────────────────────────────────


def _cho(tv, dh, **kw):
    dong: list[str] = []
    kq = SK.cho_ranh(tv, dong_ho=dh.dong_ho, bay_gio=dh.bay_gio, ngu=dh.ngu, bao=dong.append, **kw)
    return kq, dong


def test_ranh_ngay_khong_ngu(tmp_path):
    tv = _thu_vien(tmp_path)
    dh = DongHo()
    kq, dong = _cho(tv, dh)
    assert kq == 0 and dh.ngu_ds == [] and dong == []


def test_cho_sdb_nal_roi_ghi(tmp_path):
    tv = _thu_vien(tmp_path)
    nal = SK.tep_nhat_ky(tv)
    nal.write_bytes(b"x")

    def xong(dh):
        if dh.t >= 30:
            nal.unlink(missing_ok=True)
    dh = DongHo(xong)
    kq, dong = _cho(tv, dh, buoc=10)
    assert kq == 30 and dh.ngu_ds == [10, 10, 10]
    assert dong[0].startswith("⏳") and "sdb.nal" in dong[0] and dong[-1].startswith("✓")


def test_cho_mtime_yen_45_giay(tmp_path):
    tv = _thu_vien(tmp_path)
    _dat_tuoi(tv, 5, chi="pdb.eni")  # EndNote vừa đánh chỉ mục PDF của chủ đề trước
    dh = DongHo()
    kq, _ = _cho(tv, dh, buoc=10)
    assert kq == 40 and sum(dh.ngu_ds) == 40  # 5 + 40 = 45 giây yên


def test_cho_khoa_ghi_nha(tmp_path):
    tv = _thu_vien(tmp_path)
    khac = KhoaNgoai(SK.sdb(tv))

    def nha(dh):
        if dh.t >= 20:
            khac.nha()
    dh = DongHo(nha)
    try:
        kq, dong = _cho(tv, dh, buoc=10)
    finally:
        khac.nha()
    assert kq == 20 and "khoá ghi" in dong[0]


def test_qua_tran_bo_luot_khong_ghi(tmp_path):
    tv = _thu_vien(tmp_path)
    SK.tep_nhat_ky(tv).write_bytes(b"x")  # giao dịch không bao giờ đóng
    dh = DongHo()
    with pytest.raises(SK.EndNoteChuaRanh) as e:
        _cho(tv, dh, tran_giay=900, buoc=10, ly_do="nhập trích dẫn mới")
    assert sum(dh.ngu_ds) == 900 and max(dh.ngu_ds) <= 10, "chờ đúng tới trần, không quá"
    assert isinstance(e.value, RuntimeError) and "⚪" in str(e.value) and "KHÔNG ghi" in str(e.value)
    assert "sdb.nal" in e.value.ly_do_ban and e.value.cho_giay == 900


def test_khong_do_duoc_keo_dai_toi_tran(tmp_path):
    tv = _thu_vien(tmp_path)
    kn = sqlite3.connect(SK.sdb(tv))
    kn.execute("DROP TABLE refs")
    kn.commit()
    kn.close()
    _dat_tuoi(tv, 600)
    dh = DongHo()
    with pytest.raises(SK.EndNoteChuaRanh) as e:
        _cho(tv, dh, tran_giay=60, buoc=10)
    assert "không đo được" in e.value.ly_do_ban and sum(dh.ngu_ds) == 60


def test_thieu_sdb_bo_luot_ngay(tmp_path):
    dh = DongHo()
    with pytest.raises(SK.EndNoteChuaRanh):
        _cho(tmp_path / "khong-co.enl", dh)
    assert dh.ngu_ds == []


def test_bao_mac_dinh_ra_stderr(tmp_path, capsys):
    tv = _thu_vien(tmp_path)
    SK.tep_nhat_ky(tv).write_bytes(b"x")
    dh = DongHo(lambda d: SK.tep_nhat_ky(tv).unlink(missing_ok=True))
    SK.cho_ranh(tv, dong_ho=dh.dong_ho, bay_gio=dh.bay_gio, ngu=dh.ngu)
    ra = capsys.readouterr()
    assert ra.out == "" and "⏳" in ra.err  # máy chủ MCP dùng stdout làm kênh giao thức


def test_tran_nhap_khong_vuot_han_khoa_ghi():
    kg = _nap("_kg_cr1215", "khoa_ghi_endnote.py")
    assert SK.TRAN_CHO_NHAP <= kg.HAN_KHOA, "chờ lâu hơn hạn khoá ⇒ tiến trình khác coi khoá là treo và ghi chen"
    assert SK.YEN_GIAY_RANH == 45 and SK.TRAN_CHO_NHAP == 15 * 60


# ── ③ EndNoteMac ───────────────────────────────────────────────────────────────────────────────────────────────────


class Ca:
    """EndNoteMac đóng vai backend THẬT (cửa `la_backend_that` mở) trên thư viện giả; `_chay` ghi lại lệnh, cổng chờ ghi lại
    tham số — thứ tự sự kiện nằm chung một danh sách `sk`. `nem=True` ⇒ cổng chờ ném `EndNoteChuaRanh` (quá trần)."""

    def __init__(self, tv: Path):
        self.sk: list = []
        self.nem = False
        en = object.__new__(N.EndNoteMac)
        en.ung_dung, en.thu_vien, en.ten, en._csdl = "EndNote 2025", tv, tv.name, "1"
        en._chay = self.chay
        self.en = en

    def chay(self, than, *doi_so, **kw):
        self.sk.append(("chay", than))
        if "set US to character id 31" in than:  # doc_truong: mọi bản ghi đọc được, trường rỗng
            return "".join(f"{r}\x1f\x1e" for r in doi_so[1:])
        if 'set field "File Attachments"' in than:
            return doi_so[1]
        if "set field f of record r" in than:
            return "\x1e".join(doi_so[2::2]) + "\x1e"
        return ""

    def cong(self, thu_vien, **kw):
        self.sk.append(("cong", kw))
        if self.nem:
            raise N._sk().EndNoteChuaRanh("có sdb.nal", 900, 900, kw.get("ly_do", ""))
        return 0.0


@pytest.fixture
def ca(tmp_path, monkeypatch):
    c = Ca(_thu_vien(tmp_path))
    monkeypatch.setattr(N, "la_backend_that", lambda e: True)
    monkeypatch.setattr(N._sk(), "cho_ranh", c.cong)
    return c


def test_nhap_qua_cong_du_ba_dieu_kien_truoc_import(ca, tmp_path):
    en, sk = ca.en, ca.sk
    en.nhap(tmp_path / "nhap.xml")
    loai = [k for k, _ in sk]
    assert loai == ["cong", "chay"] and "import x into document" in sk[1][1]
    kw = sk[0][1]
    assert kw["yen_giay"] == SK.YEN_GIAY_RANH and kw["tran_giay"] == SK.TRAN_CHO_NHAP


def test_nhap_cong_nem_thi_khong_gui_import(ca, tmp_path):
    en, sk = ca.en, ca.sk
    ca.nem = True
    with pytest.raises(N._sk().EndNoteChuaRanh):
        en.nhap(tmp_path / "nhap.xml")
    assert not any(k == "chay" for k, _ in sk), "quá trần mà vẫn gửi lệnh nhập"


def test_ghi_khac_qua_cong_nhe(ca):
    en, sk = ca.en, ca.sk
    en.gan_tep("r1", "internal-pdf://a.pdf")
    assert en.ghi_truong([("r1", "abc"), ("r2", "def")], "Abstract") == {"r1": "", "r2": ""}
    cong = [kw for k, kw in sk if k == "cong"]
    assert len(cong) == 2 and all(kw["yen_giay"] == 0 and kw["tran_giay"] == SK.TRAN_CHO_GHI for kw in cong)
    assert sk[0][0] == "cong" and sk[1][0] == "chay", "cổng phải chạy TRƯỚC lệnh ghi"


def test_moi_lenh_ghi_qua_cong_ngay_truoc_lenh_ghi(ca, tmp_path):
    """Cùng hợp đồng với «mọi lệnh ghi qua khoá» (test_endnote_ket_noi_20261019): nhập · đăng nhóm · gắn tệp · thêm tệp · ghi
    trường — mỗi lệnh AppleScript GHI có đúng một lần cổng chờ ngay trước nó (lệnh đọc xen giữa không tính)."""
    en, sk = ca.en, ca.sk
    en.nhom_theo_ten = lambda ten: []  # tên nhóm mới ⇒ được post
    en.nhap(tmp_path / "nhap.xml")
    en.dang_vao_nhom(['<RecordID database="1" recNum="1" />'], "EBM · a")
    en.gan_tep("r1", "internal-pdf://1/a.pdf")
    en.them_tep("r1", "internal-pdf://1/b.pdf")
    en.ghi_truong([("r1", "x")], "Notes")
    ghi = ("import x into", "post records", "set field")
    chuoi = [k if k == "cong" else "GHI" for k, v in sk if k == "cong" or any(g in v for g in ghi)]
    assert chuoi == ["cong", "GHI"] * 5, chuoi
    assert [kw["yen_giay"] for k, kw in sk if k == "cong"] == [SK.YEN_GIAY_RANH, 0, 0, 0, 0]


def test_ghi_truong_qua_tran_tra_ly_do_tung_ban_ghi(ca):
    en, sk = ca.en, ca.sk
    ca.nem = True
    kq = en.ghi_truong([("r1", "abc"), ("r2", "def")], "Abstract")
    assert set(kq) == {"r1", "r2"} and all("⚪" in v or "bỏ qua" in v for v in kq.values())
    assert not any(k == "chay" for k, _ in sk)


def test_gan_tep_qua_tran_khong_ghi(ca):
    en, sk = ca.en, ca.sk
    ca.nem = True
    with pytest.raises(RuntimeError):
        en.gan_tep("r1", "internal-pdf://a.pdf")
    assert not any(k == "chay" for k, _ in sk)


def test_hien_ban_ghi_khong_qua_cong(ca, monkeypatch):
    en, sk = ca.en, ca.sk
    monkeypatch.setattr(N, "nap_khoa_ghi", lambda: None)
    en.hien_ban_ghi([1, 2])
    assert [k for k, _ in sk] == ["chay"]


def test_endnote_gia_khong_do_thu_vien_that(tmp_path, monkeypatch):
    goi = []
    monkeypatch.setattr(N._sk(), "cho_ranh", lambda *a, **k: goi.append(a))
    en = object.__new__(N.EndNoteMac)
    en.ung_dung, en.thu_vien, en.ten = "EndNote 2025", tmp_path / "x.enl", "x.enl"
    en._chay = lambda *a, **k: ""  # EndNote giả: cửa `la_backend_that` đóng
    en.nhap(tmp_path / "nhap.xml")
    assert goi == []


def test_cua_la_backend_that_dong_voi_en_gia_goc(tmp_path):
    # Phòng thủ: KHÔNG có monkeypatch, EndNote vá `_chay` bị coi là GIẢ — chính vì vậy các test ③ phải mở cửa tường minh.
    c = Ca(_thu_vien(tmp_path))
    assert N.la_backend_that(c.en) is False


# ── ④ lượt nạp nhiều chủ đề ───────────────────────────────────────────────────────────────────────────────────────


def test_nap_nhieu_qua_tran_bo_ca_luot(tmp_path, monkeypatch, capsys):
    goi: list[str] = []

    def nap_chu_de(f, **kw):
        goi.append(f.name)
        raise N._sk().EndNoteChuaRanh("sdb.eni vừa đổi 3 giây trước", 900, 900, "nhập trích dẫn mới")
    monkeypatch.setattr(N, "nap_chu_de", nap_chu_de)
    files = [tmp_path / f"ChuDe{c}_20261215.html" for c in "ABC"]
    kq = N.nap_nhieu(files, endnote=object(), ap_dung=True, kho=None, doc_data=lambda p: {}, cau_hinh=tmp_path / "ch.json",
                     loai_tru={"doi": {}, "pmid": {}})
    assert len(goi) == 1, "chủ đề sau vẫn gọi ghi khi EndNote chưa rảnh"
    assert len(kq) == 3 and all(b.get("chua_ranh") and b.get("loi") for b in kq)
    assert N.ma_thoat_nap(kq) == N.MA_KHONG_CHAY
    dong = capsys.readouterr().out.splitlines()
    assert len(dong) == 3 and all(d.startswith("⚪") for d in dong), "bỏ lượt vì chưa rảnh phải là ⚪, không phải ✗"


def test_nap_chu_de_qua_tran_don_pdf_vua_dat(tmp_path, monkeypatch):
    """Cổng ném ở lệnh nhập ⇒ PDF vừa đặt vào .Data/PDF bị dọn (không mồ côi), không bài nào vào thư viện."""
    tv = _thu_vien(tmp_path)
    kho = tmp_path / "kho"
    kho.mkdir()
    (kho / "PMID-12345679_UPW.pdf").write_bytes(b"%PDF-1.4\n" + b"x" * 2048)

    class EnGia:
        thu_vien = tv

        def tim_khop(self, gia_tri, truong):
            return {}

        def thung_rac(self):
            return {"doi": set(), "pmid": set()}

        def nhap(self, tep):
            raise N._sk().EndNoteChuaRanh("có sdb.nal", 900, 900, "nhập trích dẫn mới")

    data = {"meta": {"question": "Chủ đề thử"}, "items": [{"id": "ITEM-1", "pmid": "12345679"}]}
    meta = {"12345679": {"pmid": "12345679", "tieu_de": "T", "nam": "2026", "tac_gia": ["A B"], "tap_chi": "J",
                         "nguon_meta": "PubMed"}}
    with pytest.raises(N._sk().EndNoteChuaRanh):
        N.nap_chu_de(tmp_path / "ChuDe_20261215.html", endnote=EnGia(), ap_dung=True, kho=kho,
                     doc_data=lambda p: data, lay_pm=lambda pm: {p: meta[p] for p in pm if p in meta},
                     loai_tru={"doi": {}, "pmid": {}})
    pdf_dir = tv.with_suffix(".Data") / "PDF"
    assert not pdf_dir.exists() or not any(pdf_dir.rglob("*.pdf")), "PDF mồ côi sau khi bỏ lượt"
