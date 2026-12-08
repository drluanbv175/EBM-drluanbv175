# -*- coding: utf-8 -*-
"""Test mắt xích 3 của hook Stop (08/12/2026): báo cáo cuối lượt xếp việc cho bác sĩ phải theo NTD-00.

Ca gốc: ba báo cáo liền (08/12/2026 08:49 · 09:26 · ~18:30) đều nhắc «PMID 40905426 (AUA): bác sĩ tự đọc rồi ghi kết luận
thật» dù mục đó `notyet`, cổng PASS, không quyết định nào phụ thuộc. Bác sĩ hỏi: «tại sao vấn những câu hỏi và lặp lại, hệ
thống được xây dựng có được ghi nhớ không». Chữ mẫu dưới đây chép NGUYÊN VĂN khối «Còn cần bác sĩ» của báo cáo 09:26.

Mọi test chạy trên transcript và thư mục bộ nhớ TẠM — không đụng sổ thật.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import nhac_ban_giao_cuoi_luot as nbg  # noqa: E402

PHIEN = "6922b3da-0e03-4d7c-8bae-6b555e743063"

BAO_CAO_LAP = """Tôi đã áp các khuyến nghị đã duyệt vào dashboard nhiễm khuẩn.

**Còn cần bác sĩ**
- **Ghi 4 quyết định vào sổ `quyet-dinh-da-duyet.json`.** Sổ này giúp phát hiện khi một lần sửa sau vô tình lật ngược quyết định. Khuyến nghị: ghi.
- **PMID 40905426 (AUA):** bác sĩ tự đọc rồi ghi kết luận thật.

Cần bác sĩ kiểm chứng."""


@pytest.fixture()
def moi_truong(tmp_path, monkeypatch):
    m = tmp_path / "memory"
    m.mkdir()
    (m / "MEMORY.md").write_text("# Memory Index\n", encoding="utf-8", newline="\n")
    monkeypatch.setenv("EBM_MEMORY_DIR", str(m))
    for bien in ("EBM_KHONG_NHAC_BAN_GIAO", "CLAUDE_CODE_REMOTE", "EBM_KHONG_TU_GHI_NHO"):
        monkeypatch.delenv(bien, raising=False)
    return tmp_path


def _go(noi: str) -> dict:
    return {"type": "user", "message": {"role": "user", "content": noi}}


def _noi(*khoi: dict) -> dict:
    return {"type": "assistant", "message": {"role": "assistant", "content": list(khoi)}}


def _chu(van: str) -> dict:
    return {"type": "text", "text": van}


def _cong_cu(ten: str = "Bash", **vao) -> dict:
    return {"type": "tool_use", "id": "t", "name": ten, "input": vao or {"command": "echo"}}


def _kq() -> dict:
    return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "content": "ok"}]}}


def _transcript(tmp: Path, dong: list[dict]) -> Path:
    tep = tmp / "phien.jsonl"
    with open(tep, "w", encoding="utf-8", newline="\n") as f:
        for d in dong:
            f.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")
    return tep


def _vao(tep: Path, **them) -> dict:
    return {"session_id": PHIEN, "transcript_path": str(tep), "stop_hook_active": False, **them}


# ── tách mục ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_tach_muc_khoi_con_can_bac_si_nguyen_van():
    muc = nbg.muc_viec_bac_si(BAO_CAO_LAP)
    assert len(muc) == 2
    assert muc[1].startswith("**PMID 40905426 (AUA):**")


def test_tach_muc_dong_tieu_de_kem_noi_dung_va_dong_con():
    van = ("- Vẫn chờ lời bác sĩ: nạp hub (Cổng B), #557/#675 phân loại lại G3, và Q4-P2.\n\n"
           "## Còn chờ bác sĩ\n\n1. Gói ký G0\n   chi tiết dòng con TQ-02\n\n2. Gói ký G1 TQ-02\nĐoạn văn sau khối.\n"
           "- mục ngoài khối không tính")
    muc = nbg.muc_viec_bac_si(van)
    assert muc == ["nạp hub (Cổng B), #557/#675 phân loại lại G3, và Q4-P2.", "Gói ký G0 chi tiết dòng con TQ-02",
                   "Gói ký G1 TQ-02"]


@pytest.mark.parametrize("van", [
    "Cần bác sĩ kiểm chứng.",
    "Không còn việc chờ bác sĩ.",
    "Còn cần bác sĩ kiểm chứng trước khi dùng.",
    "Máy đã quyết: ITEM-24 giữ notyet (AUA cấm AI đọc toàn văn; không cổng nào phụ thuộc).",
])
def test_khong_coi_la_viec_cho_bac_si(van):
    assert nbg.muc_viec_bac_si(van) == []
    assert nbg.loi_bao_cao(van) == ""


# ── chặn báo cáo ─────────────────────────────────────────────────────────────────────────────────────────────────────

def test_chan_bao_cao_thieu_ma_tq(moi_truong):
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu("đang làm"), _cong_cu()), _kq(), _noi(_chu(BAO_CAO_LAP))])
    ly_do = nbg.ly_do_chan(_vao(tep))
    assert "NTD-00" in ly_do and "2 mục không gắn mã thẩm quyền TQ-xx" in ly_do and "40905426" in ly_do


def test_cho_dung_khi_moi_muc_co_ma_tq_va_chua_trinh(moi_truong):
    van = "**Còn chờ bác sĩ**\n- Ghi 4 quyết định vào sổ (TQ-04). Lệnh ghi: «Ghi vào sổ».\n\nCần bác sĩ kiểm chứng."
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu(van))])
    assert nbg.ly_do_chan(_vao(tep)) == ""


def test_chan_muc_da_trinh_o_luot_truoc_du_co_ma_tq(moi_truong):
    cu = "**Còn chờ bác sĩ**\n- PMID 40905426 (AUA): bác sĩ tự đọc (TQ-10).\n"
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu(cu)), _go("Gộp đi"), _noi(_cong_cu()), _kq(),
                                   _noi(_chu(cu))])
    ly_do = nbg.ly_do_chan(_vao(tep))
    assert "đã trình ở lượt trước" in ly_do and "TQ-xx:" not in ly_do


def test_muc_da_trinh_co_thong_tin_moi_thi_cho_qua(moi_truong):
    cu = "**Còn chờ bác sĩ**\n- PMID 40905426 (AUA): bác sĩ tự đọc (TQ-10).\n"
    moi = "**Còn chờ bác sĩ**\n- PMID 40905426 (AUA): bác sĩ tự đọc (TQ-10). (mới: AUA vừa cho phép đọc bằng AI)\n"
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu(cu)), _go("Gộp đi"), _noi(_chu(moi))])
    assert nbg.ly_do_chan(_vao(tep)) == ""


def test_chi_xet_chu_sau_lan_goi_cong_cu_cuoi(moi_truong):
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu(BAO_CAO_LAP), _cong_cu()), _kq(),
                                   _noi(_chu("Xong. Máy đã quyết: ITEM-24 giữ notyet."))])
    assert nbg.ly_do_chan(_vao(tep)) == ""


def test_chan_cum_cam_muc_0_10(moi_truong):
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu("Phần của bác sĩ: ký gói G2."))])
    assert "§0.10" in nbg.ly_do_chan(_vao(tep))


def test_last_assistant_message_uu_tien_hon_transcript(moi_truong):
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu("Xong."))])
    assert "TQ-xx" in nbg.ly_do_chan(_vao(tep, last_assistant_message=BAO_CAO_LAP))


def test_khong_lap_vo_han_va_tat_bang_bien(moi_truong, monkeypatch):
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu(BAO_CAO_LAP))])
    assert nbg.ly_do_chan(_vao(tep, stop_hook_active=True)) == ""
    monkeypatch.setenv("EBM_KHONG_NHAC_BAN_GIAO", "1")
    assert nbg.ly_do_chan(_vao(tep)) == ""


def test_chay_ca_tren_cloud_va_khi_khong_co_bo_nho(moi_truong, monkeypatch):
    tep = _transcript(moi_truong, [_go("Làm tiếp"), _noi(_chu(BAO_CAO_LAP))])
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")
    assert "TQ-xx" in nbg.ly_do_chan(_vao(tep))
    monkeypatch.delenv("CLAUDE_CODE_REMOTE")
    monkeypatch.setenv("EBM_MEMORY_DIR", str(moi_truong / "khong-co"))
    assert "TQ-xx" in nbg.ly_do_chan(_vao(tep))
