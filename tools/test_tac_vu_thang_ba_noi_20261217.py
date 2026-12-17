# -*- coding: utf-8 -*-
"""Chốt tác vụ tháng ĐỒNG BỘ BA NƠI — hệ ↔ EndNote ↔ Obsidian (17/12/2026).

Bác sĩ (17/12/2026, nguyên văn): «Đảm bảo tác vụ đồng bộ hệ thống với Endnote,Obsidian».

Đo trước bản vá (17/12/2026 06:50): SKILL tác vụ tháng `cap-nhat-thang-ebm` không có bước nào chạm Obsidian, và không đo EndNote
(chỉ in lệnh ghi EndNote cho phiên có người). Bản sao Obsidian chỉ được làm mới bởi `tu_sua_chua` lúc MỞ phiên — trước khi lượt
tháng chạy — nên báo cáo tháng không nói được ba nơi có khớp nhau không. Các chốt dưới khoá: bước 6c nằm SAU bước 6/6b và TRƯỚC
báo cáo 7; đủ ba lệnh theo đúng thứ tự (làm mới Obsidian → sức khoẻ EndNote → đối chiếu ba nơi); mọi lệnh đã khai quyền cho tác
vụ; không lệnh nào GHI EndNote (ranh giới bác sĩ duyệt 28/10/2026, chốt BH173); báo cáo có khối (f) BA NƠI giữ ⚪ cho «không đo
được»; mỗi công cụ được gọi có thật trong repo và nhận đúng cờ khai.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "sync" / "scheduled-tasks" / "cap-nhat-thang-ebm" / "SKILL.md"
QUYEN = ROOT / "sync" / "quyen-lich-nen.json"
LOI_BAC_SI = "Đảm bảo tác vụ đồng bộ hệ thống với Endnote,Obsidian"
LENH_BA_NOI = (
    "python3 tools/xuat_obsidian.py --phong-nen",
    "python3 tools/endnote_suc_khoe.py",
    "python3 tools/doi_chieu_ba_noi.py --ghi",
)
CO_GHI_ENDNOTE = ("--ghi-endnote", "--ap-dung", "nap_endnote", "gan_tag_endnote", "dien_pmid_endnote")


def _dong():
    return SKILL.read_text(encoding="utf-8").splitlines()


def _khoi_buoc(ma: str) -> str:
    """Văn bản của một bước (từ dòng mở đầu «<ma>. » tới dòng mở đầu bước kế)."""
    dong = _dong()
    dau = [i for i, x in enumerate(dong) if x.startswith(ma + ". ")]
    assert len(dau) == 1, "SKILL phải có đúng một dòng mở đầu bước %s (thấy %d)" % (ma, len(dau))
    ra = [dong[dau[0]]]
    for x in dong[dau[0] + 1:]:
        if re.match(r"^\d+[a-z]?\. ", x) or x.startswith("RÀNG BUỘC"):
            break
        ra.append(x)
    return "\n".join(ra)


def _vi_tri(ma: str) -> int:
    return next(i for i, x in enumerate(_dong()) if x.startswith(ma + ". "))


def test_loi_bac_si_nguyen_van_trong_buoc_6c():
    khoi = _khoi_buoc("6c").replace("\n", " ")
    assert LOI_BAC_SI.replace(" ", "") in re.sub(r"\s+", "", khoi), "bước 6c phải chép NGUYÊN VĂN lời bác sĩ 17/12/2026"


def test_buoc_6c_sau_buoc_6_va_6b_truoc_bao_cao():
    assert _vi_tri("6") < _vi_tri("6b") < _vi_tri("6c") < _vi_tri("7"), \
        "đồng bộ ba nơi phải chạy SAU phiếu thư mục EndNote (6) và API khi cần (6b), TRƯỚC báo cáo (7)"


def test_du_ba_lenh_dung_thu_tu():
    khoi = _khoi_buoc("6c")
    vt = []
    for lenh in LENH_BA_NOI:
        assert ("`" + lenh + "`") in khoi, "bước 6c thiếu lệnh: " + lenh
        vt.append(khoi.index("`" + lenh + "`"))
    assert vt == sorted(vt), "thứ tự phải là làm mới Obsidian → sức khoẻ EndNote → đối chiếu ba nơi"


def test_moi_lenh_da_khai_quyen_cho_tac_vu():
    lenh = json.loads(QUYEN.read_text(encoding="utf-8"))["tac_vu"]["cap-nhat-thang-ebm"]["lenh"]
    for x in LENH_BA_NOI:
        assert x in lenh, "chưa khai quyền lượt lịch cho: " + x


def test_khong_lenh_nao_ghi_endnote():
    for x in LENH_BA_NOI:
        for co in CO_GHI_ENDNOTE:
            assert co not in x, "lượt lịch không được GHI EndNote (BH173): %s chứa %s" % (x, co)
    khoi = _khoi_buoc("6c")
    assert "KHÔNG GHI EndNote" in khoi and "BH173" in khoi, "bước 6c phải nêu ranh giới không ghi EndNote"


def test_khong_do_duoc_giu_trang_khong_doc_thanh_dong_bo():
    khoi = _khoi_buoc("6c")
    assert "⚪" in khoi and "KHÔNG đếm là" in khoi and "KHÔNG đọc thành" in khoi, \
        "EndNote không đo được phải giữ ⚪, không đếm thiếu, không đọc thành đồng bộ"


def test_bao_cao_co_khoi_f_ba_noi():
    khoi7 = _khoi_buoc("7")
    assert "(f) BA NƠI" in khoi7, "báo cáo bước 7 phải có khối (f) BA NƠI"
    sau_f = khoi7[khoi7.index("(f) BA NƠI"):]
    for can in ("doi_chieu_ba_noi.py", "endnote_suc_khoe.py", "⛔", "⚪"):
        assert can in sau_f, "khối (f) thiếu: " + can


def test_cong_cu_co_that_va_nhan_dung_co():
    """Lệnh trong SKILL phải chạy được: tệp có thật và cờ khai có trong argparse của công cụ."""
    for x in LENH_BA_NOI:
        phan = x.split()
        tep = ROOT / phan[1]
        assert tep.is_file(), "không có công cụ: " + phan[1]
        van = tep.read_text(encoding="utf-8")
        for co in phan[2:]:
            assert ('"%s"' % co) in van, "%s không khai cờ %s" % (phan[1], co)
