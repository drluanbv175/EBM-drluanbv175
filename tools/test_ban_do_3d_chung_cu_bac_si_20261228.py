#!/usr/bin/env python3
"""Hồi quy 28/12/2026 — việc của bác sĩ làm ngay trên bản đồ hệ chứng cứ, và bản đồ tự lên bản mới.
Kho giả dựng tại chỗ; hộp xác nhận luôn là hộp giả: không hiện gì trên màn hình, không gọi Claude."""
from __future__ import annotations

import json
import sys
import threading
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import test_ban_do_3d_chung_cu_20261227 as T  # noqa: E402

goc, may = T.goc, T.may
B, BC = T.B, T.B.BC
GOI = """# Gói duyệt — tuần 2026-W52

## Bảy thẻ
**[W52-01] Tăng huyết áp — Cân nhắc**
Điều gì thay đổi: đích dưới 130/80.

**[W52-02] BPTNMT — Cân nhắc**
Điều gì thay đổi: ICS/LABA.

## Giữ lại
Không phải thẻ.
"""
VIEC = {"ai": "👤", "uu": 1, "loai": "TQ-04", "viec": "8 nghiên cứu ghi khác nhau (3 ngày), xem queue/tuan-2026-W52.md",
        "lenh": "python3 tools/kiem_nhat_quan_lien_bang.py", "goi": {"bon_tru": {"san_sang_quyet": True}}}


@pytest.fixture()
def kho(goc):
    (goc / "queue").mkdir(exist_ok=True)
    for p in (goc / "queue").glob("tuan-*"):
        p.unlink()
    (goc / "state/duyet-the-tuan.jsonl").unlink(missing_ok=True)
    (goc / "queue/tuan-2026-W52.md").write_text(GOI, encoding="utf-8")
    return goc


def _yc(kho, **doi):
    t = {x["ma"]: x for x in BC.the_tuan(kho)["the"]}
    return {"goi": "tuan-2026-W52", "the": [{"ma": "W52-01", "dau": "ap_dung", "ghi_chu": "", "bam": t["W52-01"]["bam"], **doi}]}


def _so(kho, ten="duyet-the-tuan.jsonl"):
    p = kho / "state" / ten
    return [json.loads(d) for d in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def _dl(kho, viec=VIEC):
    hom = json.loads((kho / "state/hom-viec.json").read_text(encoding="utf-8"))
    T._ghi(kho / "state/hom-viec.json", {**hom, "viec": [viec]})
    return [v for k in B.dung_du_lieu(kho, bay_gio=T.BG)["khau"].values() for v in k["viec"]]


# ── Thẻ tuần ──
def test_tach_dung_the_va_khong_lay_phan_sau(kho):
    g = BC.the_tuan(kho)
    assert [t["ma"] for t in g["the"]] == ["W52-01", "W52-02"] and g["khong_tach_duoc"] == []
    assert g["the"][0]["ten"] == "Tăng huyết áp — Cân nhắc" and "ICS" not in g["the"][0]["than"]
    assert "Không phải thẻ" not in g["the"][1]["than"]


def test_the_khong_tach_duoc_thi_noi_ra(kho):
    p = kho / "queue/tuan-2026-W52.md"
    p.write_text(GOI + "\nXem thêm [W52-09] ở cuối.\n", encoding="utf-8")
    assert BC.the_tuan(kho)["khong_tach_duoc"] == ["W52-09"]


def test_ghi_the_khi_nguoi_bam_dong_y(kho):
    hop = []
    assert BC.ghi_the(kho, _yc(kho, ghi_chu="đọc  toàn văn 1 lần"), lambda c: hop.append(c) or True) == 1
    d, = _so(kho)
    assert (d["the"], d["quyet_dinh"], d["ghi_chu"], d["nguoi_quyet"]) == ("W52-01", "ap_dung", "đọc toàn văn 1 lần", "bac_si")
    assert "W52-01: Áp dụng. đọc toàn văn 1 lần" in hop[0] and "Tăng huyết áp" in hop[0], "hộp phải hiện nguyên văn điều sắp ghi"
    assert BC.the_tuan(kho)["the"][0]["quyet"]["quyet_dinh"] == "ap_dung"


def test_khong_bam_thi_khong_ghi(kho):
    with pytest.raises(ValueError, match="Chưa ghi gì"):
        BC.ghi_the(kho, _yc(kho), lambda c: False)
    assert _so(kho) == []


@pytest.mark.parametrize("doi", [{"ma": "W52-09"}, {"dau": "duyet"}, {"bam": "cu"}, {"ghi_chu": "x" * 201}, {"ghi_chu": 5}])
def test_the_la_thi_tu_choi_truoc_khi_hoi(kho, doi):
    with pytest.raises(ValueError):
        BC.ghi_the(kho, _yc(kho, **doi), lambda c: pytest.fail("không được hỏi"))
    assert _so(kho) == []


def test_the_doi_trong_luc_cho_bam_thi_khong_ghi(kho):
    def doi(_c):
        (kho / "queue/tuan-2026-W52.md").write_text(GOI.replace("130/80", "120/80"), encoding="utf-8")
        return True
    with pytest.raises(ValueError, match="đổi trong lúc"):
        BC.ghi_the(kho, _yc(kho), doi)
    assert _so(kho) == []


# ── Trả lời việc ──
def test_tra_loi_vao_so_va_hien_lai_dung_viec(kho):
    v, = _dl(kho)
    assert v["tra_loi"] == "loi" and v["tai_lieu"] == ["queue/tuan-2026-W52.md"] and v["da_tra_loi"] is None
    BC.ghi_loi(kho, {"bam": v["bam"], "loi": " Đồng ý "}, [v], lambda c: "Trả lời: Đồng ý" in c)
    assert _so(kho, BC.SO_LOI)[0]["loi"] == "Đồng ý"
    assert _dl(kho, {**VIEC, "viec": VIEC["viec"].replace("3 ngày", "4 ngày")})[0]["da_tra_loi"]["loi"] == "Đồng ý", "thêm một ngày treo vẫn là việc cũ"
    assert _dl(kho, {**VIEC, "viec": VIEC["viec"].replace("8 nghiên", "9 nghiên")})[0]["da_tra_loi"] is None, "việc đổi nội dung thì lời cũ hết hiệu lực"


@pytest.mark.parametrize("bam,loi,bam_hop", [("la", "Đồng ý", True), (None, "", True), (None, "x" * 1201, True), (None, "Đồng ý chạy --goi-api", True), (None, "Đồng ý", False)])
def test_loi_khong_hop_le_hay_khong_bam_thi_khong_ghi(kho, bam, loi, bam_hop):
    v, = _dl(kho)
    with pytest.raises(ValueError):
        BC.ghi_loi(kho, {"bam": bam or v["bam"], "loi": loi}, [v], lambda c: bam_hop)
    assert _so(kho, BC.SO_LOI) == []


@pytest.mark.parametrize("doi,mong", [({"lenh": "python3 tools/api_khi_can.py --chay --chi cafes"}, "chat"), ({"lenh": "python3 tools/ghi_duyet_the_tuan.py x"}, "the"), ({"ai": "🤖"}, "")])
def test_cach_tra_loi(kho, doi, mong):
    v, = _dl(kho, {**VIEC, **doi})
    assert v["tra_loi"] == mong
    with pytest.raises(ValueError):
        BC.ghi_loi(kho, {"bam": v["bam"], "loi": "Đồng ý"}, [v], lambda c: True)


# ── Tài liệu ──
@pytest.mark.parametrize("la", ["state/hom-viec.json", "state/a.md", "../x.md", "/etc/hosts", "queue/../state/a.md", "queue/.an.md", "queue/khong-co.md", "", None])
def test_chi_doc_tai_lieu_trong_ho_so(kho, la):
    T._ghi(kho / "state/a.md", "kín")
    T._ghi(kho / "queue/.an.md", "kín")
    with pytest.raises(ValueError):
        BC.doc_tep(kho, la)


# ── Máy chủ ──
def test_may_chu_nhan_the_tra_loi_va_doc(kho, may, monkeypatch):
    monkeypatch.setattr(BC.BS, "hoi_nguoi", lambda c: True)
    v, = _dl(kho)
    for duong, than in (("/the-tuan", _yc(kho)), ("/tra-loi", {"bam": v["bam"], "loi": "Đồng ý"})):
        assert T._goi(may, duong, than)[0] == 403, "thiếu mã phiên"
    assert _so(kho) == []
    d = {"X-Ma-Phien": T._ma(may)}
    assert T._goi(may, "/the-tuan", _yc(kho), **d)[0] == 200 and len(_so(kho)) == 1
    assert T._goi(may, "/tra-loi", {"bam": v["bam"], "loi": "Đồng ý"}, **d)[0] == 200 and len(_so(kho, BC.SO_LOI)) == 1
    tt = json.loads(T._goi(may, "/trang-thai", **d)[1])
    assert tt["the_tuan"]["the"][0]["quyet"] and tt["ban"] == B.ban_trang(), "ghi xong thì lần hỏi sau thấy ngay"
    assert json.loads(T._goi(may, "/doc?tep=queue/tuan-2026-W52.md", **d)[1])["ten"].startswith("Gói duyệt")
    assert T._goi(may, "/doc?tep=state/hom-viec.json", **d)[0] == 404
    assert T._goi(may, "/doc?tep=queue/tuan-2026-W52.md")[0] == 403


def test_agent_khong_tu_ghi_duoc_so_loi_bac_si():
    for x in ("Edit(state/duyet-the-tuan.jsonl)", "Edit(state/loi-bac-si-chung-cu.jsonl)", "Bash(*127.0.0.1:*)", "Bash(*osascript*)"):
        assert x in B.GV.CAM


# ── Luôn mới ──
class _May:
    mo_lai = False

    def __init__(self, ranh=True):
        self._r, self.tat = ranh, False

    def ranh(self):
        return self._r

    def shutdown(self):
        self.tat = True


def _canh(day, may, thu):
    """Cho `canh_ma` đọc lần lượt các bản trong `day`, hết dãy thì dừng."""
    dung, con = threading.Event(), list(day)

    def ban():
        if len(con) == 1:
            dung.set()
        return con.pop(0) if len(con) > 1 else con[0]
    B.canh_ma(may, dung, ban, thu, nhip=0)
    return may


def test_ma_doi_thi_mo_lai():
    m = _canh(["a", "a", "b", "b", "b"], _May(), lambda: True)
    assert m.tat and m.mo_lai


@pytest.mark.parametrize("day,ranh,thu", [("aaaa", True, True), ("abcd", True, True), ("abbbb", False, True), ("abbbb", True, False)])
def test_chua_du_dieu_kien_thi_giu_ban_dang_chay(day, ranh, thu):
    """Không đổi · đang kéo dở nên đổi liên tục · đang có việc chạy · bản mới không nạp được."""
    m = _canh(list(day), _May(ranh), lambda: thu)
    assert not m.tat and not m.mo_lai


def test_ma_hong_chi_thu_mot_lan():
    lan = []
    _canh(list("abbbbbb"), _May(), lambda: lan.append(1) and False)
    assert len(lan) == 1


def test_ban_ma_theo_noi_dung_va_ban_that_nap_duoc(may):
    assert B.ban_ma() == B.ban_ma() and B.ma_chay_duoc() and may.ranh()
    assert all((TOOLS / t).is_file() for t in B.MA_NGUON)
