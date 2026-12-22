#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""An toàn thuốc hằng tuần tới được chỗ bác sĩ đọc + lượt tuần khai đủ (22/12/2026).

Bác sĩ: «An toàn thuốc hằng tuần: FDA, EMA, MHRA, Bộ Y tế; chỉ báo thuốc dùng ở ngoại trú» · «Gói duyệt chứng cứ hằng tuần: tối đa
7 thẻ đã kiểm PMID/DOI và rút bài, dừng ở CANDIDATE chờ bác sĩ duyệt». Trước đó báo cáo thuốc nằm trong repo y khoa mà Hòm thư và
hòm việc không đọc; sổ kỳ vọng nói vắng gói tuần là «đúng thiết kế»."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

_TOOLS = Path(__file__).resolve().parent
_GOC = _TOOLS.parent
sys.path.insert(0, str(_TOOLS))


def _nap(ten: str):
    sp = importlib.util.spec_from_file_location(f"{ten}_attt1222", _TOOLS / f"{ten}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


AT = _nap("an_toan_thuoc_tuan")
HOM_NAY = dt.date(2026, 12, 29)


def _mau(**doi) -> dict:
    return {"schema": "an-toan-thuoc-tuan/1", "tao_luc": "2026-12-28T12:00:00+00:00", "da_bao": [], "so_ngay": 15, "co_live": True,
            "bao_cao": "data/reports/an-toan-thuoc_2026-12-28.md",
            "ngoai_tru": [{"ngay": "2026-12-20", "tieu_de": "Metformin <mới>", "co_quan": "MHRA", "thu_hoi": False,
                           "nguon": "https://www.gov.uk/a?x=1&y=2"},
                          {"ngay": None, "tieu_de": "Thu hồi lô losartan", "co_quan": "Bộ Y tế VN", "thu_hoi": True, "nguon": "javascript:x"}],
            "chua_ro": [{"tieu_de": "z"}], "so_benh_vien": 3, "so_tron_thuoc": 1, "nguon_hong": [], **doi}


def _ghi(tmp_path: Path, d) -> Path:
    tep = tmp_path / AT.TEN_TEP
    tep.write_text(d if isinstance(d, str) else json.dumps(d, ensure_ascii=False), encoding="utf-8", newline="\n")
    return tep


def test_khoi_hom_thu_tach_cach_dung_va_thu_hoi(tmp_path):
    d, ly_do = AT.doc(_ghi(tmp_path, _mau()))
    assert ly_do == ""
    ra = AT.khoi_html(d, ly_do, HOM_NAY)
    i, j = ra.index("Cảnh báo về cách dùng (1)"), ra.index("Thu hồi, lỗi chất lượng, hàng giả (1)")
    assert i < ra.index("Metformin &lt;mới&gt;") < j < ra.index("Thu hồi lô losartan")
    assert "href='https://www.gov.uk/a?x=1&amp;y=2'" in ra and "javascript" not in ra     # chỉ liên kết http(s)
    assert "20/12/2026" in ra and "chưa rõ ngày" in ra and "Cần bác sĩ kiểm chứng" in ra
    assert "href='medical-ebm-automation/data/reports/an-toan-thuoc_2026-12-28.md'" in ra
    assert "🟠" not in ra and "🔴" not in ra and "1 mục chưa phân loại" in ra


@pytest.mark.parametrize("noi_dung, chu", [(None, "chưa có"), ("{hỏng", "không đọc được"), ("[]", "sai khuôn"),
                                           (json.dumps(_mau(schema="khác/1")), "sai khuôn"),
                                           (json.dumps(_mau(nguon_hong="MHRA")), "sai khuôn"),
                                           (json.dumps(_mau(ngoai_tru=[{"tieu_de": "x"}])), "không đọc được")])
def test_khong_do_duoc_la_trang_khong_phai_khong_co_canh_bao(tmp_path, noi_dung, chu):
    d, ly_do = AT.doc(_ghi(tmp_path, noi_dung) if noi_dung else tmp_path / "vang.json")
    assert d is None and chu in ly_do
    ra = AT.khoi_html(d, ly_do, HOM_NAY)
    assert "⚪" in ra and "Không có nghĩa là không có cảnh báo" in ra
    v, tt, chua = AT.viec(d, ly_do, HOM_NAY)
    assert v == [] and tt == [] and len(chua) == 1 and "không phải «không có cảnh báo»" in chua[0]
    assert AT.doc(None) == (None, "chưa có")                                               # máy không có repo y khoa


def test_nguon_hong_qua_han_va_khong_du_lieu_that(tmp_path):
    d, _ = AT.doc(_ghi(tmp_path, _mau(nguon_hong=["EMA"], co_live=False)))
    ra = AT.khoi_html(d, "", HOM_NAY + dt.timedelta(days=10))
    assert "Chưa đọc được: EMA" in ra and "🔴 Lượt này không có dữ liệu thật" in ra and "Báo cáo đã 11 ngày" in ra
    v, tt, chua = AT.viec(d, "", HOM_NAY + dt.timedelta(days=10))
    assert [(x[0], x[1]) for x in v] == [(0, "🛎"), (1, "🛎"), (1, "🛎")] and chua == []
    assert "11 ngày" in v[1][2] and "EMA" in v[2][2] and v[1][3] == AT.LENH_CHAY_BU
    # đúng 10 ngày: còn trong hạn, nguồn khoẻ ⇒ chỉ một dòng thông tin
    d2, _ = AT.doc(_ghi(tmp_path, _mau()))
    v2, tt2, _c = AT.viec(d2, "", HOM_NAY + dt.timedelta(days=9))
    assert v2 == [] and "2 mục thuốc ngoại trú" in tt2[0]


def test_tuoi_tinh_theo_ngay_viet_nam(tmp_path):
    d, _ = AT.doc(_ghi(tmp_path, _mau(tao_luc="2026-12-28T18:30:00+00:00")))                # 01:30 ngày 29/12 giờ Việt Nam
    assert AT.tuoi_ngay(d, HOM_NAY) == 0
    d, _ = AT.doc(_ghi(tmp_path, _mau(tao_luc="2026-12-28T18:30:00")))                      # không múi giờ ⇒ coi là UTC
    assert AT.tuoi_ngay(d, HOM_NAY) == 0


def test_hom_thu_that_su_dat_khoi_sau_goi_tuan(tmp_path):
    H = _nap("dung_hom_thu")
    (tmp_path / "medical-ebm-automation" / "data" / "reports").mkdir(parents=True)
    _ghi(tmp_path / "medical-ebm-automation" / "data" / "reports", _mau())
    assert "Metformin" in H.khoi_an_toan_thuoc(HOM_NAY, tmp_path)
    ma = (_TOOLS / "dung_hom_thu.py").read_text(encoding="utf-8")
    than = ma[ma.index("def main()"):]
    assert "\n    khoi.append(khoi_an_toan_thuoc(hom_nay.date()))\n" in than
    assert than.index("render_goi_tuan(") < than.index("khoi.append(khoi_an_toan_thuoc(") < than.index("── II.")


def test_giac_quan_hom_viec_doc_ba_trang_thai(tmp_path):
    T = _nap("tu_de_xuat_viec")
    ra = T.giac_quan_an_toan_thuoc_tuan(_ghi(tmp_path, _mau(nguon_hong=["MHRA"])), HOM_NAY)
    assert len(ra) == 1 and "MHRA" in ra[0][2] and any("An toàn thuốc tuần" in x for x in T._THONG_TIN) and T._CHUA_DO == []
    assert T.giac_quan_an_toan_thuoc_tuan(tmp_path / "vang.json", HOM_NAY) == [] and "an toàn thuốc tuần" in T._CHUA_DO[-1]
    ma = (_TOOLS / "tu_de_xuat_viec.py").read_text(encoding="utf-8")
    assert "\n    de_xuat += giac_quan_an_toan_thuoc_tuan()\n" in ma[ma.index("\ndef main()"):]


# ── lượt tuần khai đủ: SKILL · quyền · sổ kỳ vọng · tác vụ tháng ─────────────────────────────────────────────────────────────

_SKILL = (_GOC / "sync/scheduled-tasks/goi-duyet-tuan-ebm/SKILL.md").read_text(encoding="utf-8")


def test_skill_tuan_tien_kiem_truoc_roi_an_toan_thuoc_roi_goi():
    q = json.loads((_GOC / "sync/quyen-lich-nen.json").read_text(encoding="utf-8"))["tac_vu"]
    tien_kiem = "python3 tools/quyen_lich_nen.py --tac-vu cap-nhat-thang-ebm,goi-duyet-tuan-ebm"
    thuoc = "bash medical-ebm-automation/scripts/weekly_safety.sh"
    vi_tri = [_SKILL.index(s) for s in (f"`{tien_kiem}`", "DỪNG LƯỢT NGAY", f"`{thuoc}`", "\nQUY TRÌNH (mẫu chuẩn")]
    assert vi_tri == sorted(vi_tri)
    for lenh in (tien_kiem, thuoc, "python3 tools/sync_safety_check.py"):
        assert lenh in q["goi-duyet-tuan-ebm"]["lenh"], lenh
        assert lenh in q["cap-nhat-thang-ebm"]["lenh"], lenh          # máy đã áp quyền tháng thì không phải áp thêm
    for chu in ("FDA, EMA, MHRA, Bộ Y tế", "tối đa 7 thẻ đã kiểm PMID/DOI và rút bài", "KHÔNG gợi ý đổi thuốc hay liều",
                "chưa quá 28 ngày", "an_toan_thuoc_tuan_moi_nhat.json"):
        assert chu in _SKILL, chu


def test_so_ky_vong_canh_goi_tuan_tu_28_12(tmp_path):
    K = _nap("kiem_lich_nen")
    so = json.loads((_GOC / "sync/lich-nen-ky-vong.json").read_text(encoding="utf-8"))
    muc = [t for t in so["tac_vu"] if t["id"] == "goi-duyet-tuan-ebm"]
    assert len(muc) == 1 and muc[0]["cron"] == "30 18 * * 1" and muc[0]["tu_ngay"] == "2026-12-28"
    so_mot = {"cua_so_ngay": 21, "tac_vu": muc}
    (tmp_path / "queue").mkdir()                                                              # có thư mục, chưa có gói W53
    ket = K.kiem(dt.datetime(2026, 12, 30, 12), so_mot, tmp_path)
    assert [p["ky"][:10] for p in ket["phat_hien"]] == ["2026-12-28"]                         # kỳ trước 28/12 không bị tính là lỡ


def test_tac_vu_thang_khong_dung_goi_thu_hai():
    thang = (_GOC / "sync/scheduled-tasks/cap-nhat-thang-ebm/SKILL.md").read_text(encoding="utf-8")
    i = thang.index("5. GÓI DUYỆT CHỨNG CỨ")
    doan = thang[i:i + 900]
    assert "KHÔNG dựng gói thứ hai" in doan and "hôm nay là thứ Hai" in doan and "bỏ\n   qua phần A–B" in doan
