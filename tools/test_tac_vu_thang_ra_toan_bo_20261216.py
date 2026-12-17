# -*- coding: utf-8 -*-
"""Chốt tác vụ tháng RÀ TOÀN BỘ → LẤP → CÒN LẠI (16/12/2026).

Bác sĩ (16/12/2026, nguyên văn): «Tác vụ cập nhật EBM theo tháng,hãy đảm bảo việc cập nhật sẽ rà lại toàn bộ các vấn đề,khoảng
trống sau đó hoàn thiện vá tất cả các khoảng trống và cập nhật các chứng cứ mới nhất áp dụng cho thực hành lâm sàng».

Trước bản vá: lượt tháng không có bước rà nào chạy TRƯỚC khi lấp (bảng tự đề xuất chỉ chạy trong gói duyệt, đặt-cạnh chỉ top 12
trong khi đo 16/12 có 23 mục chưa xét), bước 4c chỉ tìm 180 nguồn/tháng (khoảng 860 nguồn khoảng trống ⇒ 4–5 tháng mới phủ), bước
6 quét 3 chủ đề, và báo cáo không có khối «còn lại» theo từng nhóm ⇒ «vá tất cả» không kiểm được. Các chốt dưới khoá: bước 1b nằm
TRƯỚC bước thu thập, đủ bốn lệnh rà, mọi lệnh đã khai quyền; 4c phủ được cả sổ; bước 6 dùng trần công cụ; báo cáo (e) có đủ ba
khối và tám nhóm «còn lại»; ranh giới lượt lịch giữ nguyên (không dựng bản nối tiếp, không làn Chrome, không ghi EndNote).
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "sync" / "scheduled-tasks" / "cap-nhat-thang-ebm" / "SKILL.md"
GOI = ROOT / "sync" / "scheduled-tasks" / "goi-duyet-tuan-ebm" / "SKILL.md"
QUYEN = ROOT / "sync" / "quyen-lich-nen.json"
LOI_BAC_SI = ("rà lại toàn bộ các vấn đề,khoảng trống sau đó hoàn thiện vá tất cả các khoảng trống và cập nhật các chứng cứ "
              "mới nhất áp dụng cho thực hành lâm")
LENH_RA = ("python3 tools/tu_de_xuat_viec.py", "python3 tools/vong_khoang_trong.py", "python3 tools/lan_chrome.py hang-cho",
           "python3 tools/dat_canh_chung_cu_moi.py --top 100")
SO_NGUON_KHOANG_TRONG_DO_16_12 = 860


def _dong():
    return SKILL.read_text(encoding="utf-8").splitlines()


def _quyen():
    d = json.loads(QUYEN.read_text(encoding="utf-8"))["tac_vu"]
    return d["cap-nhat-thang-ebm"], d["goi-duyet-tuan-ebm"]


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


def test_loi_bac_si_nguyen_van_trong_skill():
    van = SKILL.read_text(encoding="utf-8").replace("\n", "")
    assert LOI_BAC_SI.replace(" ", "") in van.replace(" ", ""), "mục tiêu lượt phải chép NGUYÊN VĂN lời bác sĩ 16/12/2026"


def test_buoc_1b_ra_toan_bo_dung_cho_truoc_thu_thap():
    dong = _dong()
    vt = {}
    for ma in ("1", "1b", "2", "4c", "5", "6", "7"):
        khop = [i for i, x in enumerate(dong) if x.startswith(ma + ". ")]
        assert len(khop) == 1, ma
        vt[ma] = khop[0]
    assert vt["1"] < vt["1b"] < vt["2"] < vt["4c"] < vt["5"] < vt["6"] < vt["7"], "rà (1b) phải chạy TRƯỚC thu thập và lấp: %s" % vt
    khoi = _khoi_buoc("1b")
    for x in LENH_RA:
        assert "`%s`" % x in khoi, "bước 1b thiếu lệnh rà %r" % x
    assert "run_in_background: true" in khoi, "đặt-cạnh ≈ 15–20 phút phải chạy nền"
    assert "KHÔNG bao giờ đọc phần thiếu thành «không có vấn đề»" in khoi


def test_moi_lenh_ra_da_khai_quyen_dung_mot_lan():
    thang, goi = _quyen()
    for x in LENH_RA:
        assert thang["lenh"].count(x) == 1, "lệnh rà %r phải khai đúng một lần ở khoá tác vụ tháng (thấy %d)" % (
            x, thang["lenh"].count(x))
    assert goi["lenh"].count("python3 tools/dat_canh_chung_cu_moi.py --top 100") == 1, "quy trình gói duyệt dùng cùng lệnh"
    tat_ca = thang["lenh"] + goi["lenh"]
    assert "python3 tools/dat_canh_chung_cu_moi.py --top 12" not in tat_ca, "đặt-cạnh top 12 bỏ sót mục chưa xét"


def test_goi_duyet_dung_lai_dau_ra_buoc_1b_khong_chay_hai_lan():
    van = GOI.read_text(encoding="utf-8")
    assert "`python3 tools/dat_canh_chung_cu_moi.py --top 100`" in van
    assert "KHÔNG chạy lần hai" in van and "bước 1b" in van


def test_4c_phu_ca_so_khoang_trong():
    dong = [x for x in _dong() if x.startswith("4c. ")]
    m = re.search(r"--top (\d+)`", dong[0])
    assert m and int(m.group(1)) >= SO_NGUON_KHOANG_TRONG_DO_16_12, "4c phải phủ được mọi nguồn khoảng trống trong một lượt"
    thang, _ = _quyen()
    assert "python3 tools/tim_chung_cu_khoang_trong.py --phong-ngay --top %s" % m.group(1) in thang["lenh"]
    assert "Sổ vượt 1000 nguồn" in _khoi_buoc("4c"), "phải nói rõ khi sổ vượt trần, không gọi là «đã tìm hết»"


def test_buoc_6_dung_tran_cong_cu():
    nguon = (ROOT / "tools" / "cap_nhat_thang_thu_muc_endnote.py").read_text(encoding="utf-8")
    tran = int(re.search(r"^TRAN_QUET = (\d+)", nguon, re.M).group(1))
    khoi = _khoi_buoc("6")
    assert "`python3 tools/cap_nhat_thang_thu_muc_endnote.py --quet --toi-da %d --hoan-thien --ghi`" % tran in khoi
    assert "run_in_background: true" in khoi


def test_bao_cao_e_du_ba_khoi_va_tam_nhom_con_lai():
    khoi = _khoi_buoc("7")
    assert "(e) RÀ → LẤP → CÒN LẠI" in khoi
    for nhan in ("· RÀ:", "· ĐÃ LẤP/CẬP NHẬT", "· CÒN LẠI"):
        assert nhan in khoi, "báo cáo (e) thiếu khối %r" % nhan
    for nhom in ("(i)", "(ii)", "(iii)", "(iv)", "(v)", "(vi)", "(vii)", "(viii)"):
        assert nhom in khoi, "khối CÒN LẠI thiếu nhóm %s" % nhom
    for ma in ("TQ-08", "TQ-10"):
        assert ma in khoi
    assert "Nhóm bằng 0 vẫn ghi «0»" in khoi
    assert "KHÔNG đếm trước" in khoi, "lượt nền 4c chưa xong thì không được đếm kết quả"


def test_ranh_gioi_luot_lich_giu_nguyen():
    van = SKILL.read_text(encoding="utf-8")
    assert "KHÔNG tự mở agent, Workflow hay làn Chrome" in van
    assert "Lượt lịch KHÔNG dựng bản nối tiếp dù hàng chờ đầy" in van
    thang, _ = _quyen()
    for x in thang["lenh"]:
        for cam in ("--ghi-endnote", "ghi_vuot_qua_da_xet", "ap_dung_de_xuat_watchlist", "--goi-api", "lan_chrome.py mo",
                    "lan_chrome.py nhan"):
            assert cam not in x, "lượt lịch tháng khai lệnh vượt thẩm quyền: %r chứa %r" % (x, cam)
