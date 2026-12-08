# -*- coding: utf-8 -*-
"""PR chạm tệp NGUYÊN TẮC CÓ KHOÁ là PR cần bác sĩ duyệt, không phải «PR hệ thống — máy gộp khi CI xanh» (03/12/2026).

CLAUDE.md §0.5: agent không merge PR mang nội dung y khoa cần duyệt «sổ cái/xác nhận cổng/khoá/nguyên tắc». Bản đầu của
`_VUNG_Y_KHOA_CAN_DUYET` bỏ sót `config/nguyen_tac_cong.json` (KNT-03) và `sync/khoa-nguyen-tac.json` (sổ khoá KNT) — đo
03/12: PR y khoa #495 (đổi ánh xạ NTC-G1-2, chờ bác sĩ duyệt nguyên văn) bị xếp vào «PR hệ thống chờ gộp». Ngoại tuyến.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import tu_de_xuat_viec as T  # noqa: E402


@pytest.mark.parametrize("duong", [
    "config/nguyen_tac_cong.json",          # repo y khoa — KNT-03 (BAM_DA_DUYET)
    "sync/khoa-nguyen-tac.json",            # repo gốc — danh mục + sổ duyệt mọi bộ khoá KNT
    "sync/khoa-dat-chuan-ket-noi.json",     # repo gốc — bản khoá ĐẠT CHUẨN kết nối EndNote · Obsidian (KNT-08, 08/12)
    "sync/nguyen-tac-duyet.json",           # đã có từ 01/12 — giữ
    "exports/btm/study_meta.json",
    "exports/btm/approval_ledger.seal.json",
    "config/gate_ed25519_pubkeys/PI.pub",
])
def test_tep_nguyen_tac_co_khoa_va_vung_cu_deu_can_bac_si(duong):
    assert T.pr_can_bac_si_duyet([{"path": duong}])
    assert T.pr_can_bac_si_duyet([duong])


@pytest.mark.parametrize("duong", [
    "tools/nguyen_tac_cong.py",             # mã công cụ — đổi BAM_DA_DUYET thật thì phải đổi kèm JSON (test băm đỏ)
    "tools/khoa_nguyen_tac.py",
    "tools/nguyen_tac_ket_noi.py",
    "tests/test_nguyen_tac_cong_20261130.py",
    "tools/test_pr_can_duyet_nguyen_tac_khoa_20261203.py",
])
def test_ma_cong_cu_khong_bi_xep_nham(duong):
    """Khớp DƯ theo tiền tố (vd «study_meta.json.bak») là hành vi sẵn có và nghiêng về phía an toàn (về 👤) — không kiểm
    ở đây; chỉ kiểm tệp MÃ/TEST của công cụ nguyên tắc không bị đẩy thành việc bác sĩ."""
    assert not T.pr_can_bac_si_duyet([{"path": duong}])


def test_pr_doi_anh_xa_nguyen_tac_la_viec_bac_si_khong_phai_pr_he_thong():
    """Mô phỏng đúng hình dạng PR #495: mã + test + config/nguyen_tac_cong.json ⇒ dòng 👤, không lọt vào dòng 🤖."""
    pr = [{"number": 495, "createdAt": "2026-12-03T10:00:00Z", "baseRefName": "main", "isDraft": False,
           "statusCheckRollup": [{"conclusion": "SUCCESS"}], "mergeable": "MERGEABLE",
           "files": [{"path": "tools/g1_quality_gate.py"}, {"path": "tests/test_g1_quality_gate.py"},
                     {"path": "config/nguyen_tac_cong.json"}]}]
    viec = T.giac_quan_pr_cho_gop([("y khoa", Path("."))], chay=lambda _l: json.dumps(pr),
                                  bay_gio=T.dt.datetime(2026, 12, 3, 12, tzinfo=T.dt.timezone.utc))
    assert not any(v[1] == "🤖" and "PR hệ thống chờ gộp" in v[2] for v in viec)
    assert any(v[1] == "👤" and "#495" in v[2] for v in viec)
