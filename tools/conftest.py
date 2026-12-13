# -*- coding: utf-8 -*-
"""conftest — cho bộ test tools/ chạy được cả trên BẢN SAO GIT TRẦN (cloud/CI).

VÌ SAO CÓ (28/08/2026): đo trên bản clone git KHÔNG có cây OneDrive cho 23 test
fail + 4 module không thu thập được — soi từng cái thì TẤT CẢ đều vì nguyên liệu
nằm ngoài git (medical-ebm-automation/ · EBM-Dashboards/ · EBM_MASTER/), hoặc vì
một test viết riêng cho filesystem KHÔNG phân biệt hoa-thường (APFS/NTFS) chạy
trên Linux. Không cái nào là lỗi mã — nhưng 27 dòng đỏ giả là đúng «bức tường đỏ
giả» mà BH08/BH82 cảnh báo: nó che mất fail THẬT nếu một ngày có.

Quy ước (cùng họ ⚪ «bỏ qua CÓ KHAI BÁO» của chot_hoi_quy_bai_hoc/BH82):
  • CHỈ can thiệp khi bản sao trần (cả 3 gốc dữ liệu vắng mặt) — trên máy bác sĩ
    (còn ≥1 gốc) file này KHÔNG đổi gì, test thiếu file vẫn đỏ như trước.
  • Skip phải NÓI RÕ lý do (`pytest -rs` đọc được), không im lặng.
  • Danh sách khai báo TƯỜNG MINH theo tên module/tên test — không suy đoán từ
    thông điệp lỗi (đúng cách _CAN_NGUYEN_LIEU_NGOAI_REPO đã làm).
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import socket
import tempfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap_ban_sao_tran():
    """Nạp tools/ban_sao_tran.py theo đường dẫn file (không phụ thuộc sys.path) —
    MỘT chỗ nạp dùng chung cho cả `_ban_sao_tran()` lẫn `_co_repo_y_khoa()`."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "_bst_conftest", Path(__file__).resolve().parent / "ban_sao_tran.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ban_sao_tran() -> bool:
    """Uỷ quyền cho định nghĩa DUY NHẤT ở tools/ban_sao_tran.py (vòng 4 — trong một
    PR năm bản sao của phép thử này đã phân kỳ thành hai ngữ nghĩa; hết nhân bản).

    VÒNG 5 (09/09/2026): định nghĩa này nay CLOUD-AWARE — trên cloud chỉ đòi
    EBM-Dashboards/EBM_MASTER vắng, KHÔNG còn đòi medical-ebm-automation vắng (xem
    docstring ban_sao_tran.py). Vì vậy nó KHÔNG còn dùng được cho _MODULE_CAN_REPO_Y_KHOA
    ngay dưới — nhóm đó cần biết ĐÚNG một điều: medical-ebm-automation có import được
    hay không, bất kể cloud hay không. Dùng hàm này CHO _TEST_CAN_ONEDRIVE (nguyên
    liệu chỉ sống trong OneDrive) và làm MỘT nửa điều kiện của _TEST_CAN_REPO_Y_KHOA."""
    return _nap_ban_sao_tran().ban_sao_git_tran(REPO)


def _co_repo_y_khoa(repo: Path = REPO) -> bool:
    """medical-ebm-automation/ có mặt ở vị trí LỒNG (`repo/…`, máy thật) HOẶC ANH EM
    (`repo.parent/…`, phiên Cloud dựng các repo cạnh nhau) — dò qua
    ban_sao_tran.duong_goc(), KHÔNG tự ghép đường dẫn (VÁ 26/09/2026, cùng họ bản vá
    17/09 ở tools/verify_claude_code_repo_alignment.py::_thieu_medical_ebm_automation)."""
    return _nap_ban_sao_tran().duong_goc("medical-ebm-automation", repo) is not None


def _thieu_medical_ebm_automation(repo: Path = REPO) -> bool:
    """Kiểm TRỰC TIẾP, không qua ban_sao_git_tran(): 4 module dưới đây import thẳng
    mã của medical-ebm-automation/ NGAY LÚC THU THẬP — câu hỏi thật của chúng là
    "medical-ebm-automation/ có import được không", KHÔNG phải "đây có phải bản sao
    trần không". Hai câu hỏi từng trùng nhau (bản sao trần cũ đòi CẢ BA gốc vắng,
    nên medical-ebm-automation vắng ⇒ bản sao trần), nhưng tách nhau kể từ khi
    ban_sao_git_tran() học cách CLOUD-AWARE (vòng 5): trên cloud với kiến trúc lồng
    nhau đúng, medical-ebm-automation CÓ MẶT mà ban_sao_git_tran() vẫn trả True (vì
    chỉ còn đòi EBM-Dashboards/EBM_MASTER vắng) — nếu vẫn uỷ quyền cho nó, 4 module
    này bị SKIP OAN dù nhập được thật, đúng như đã đo bằng --collect-only sau khi
    vá ban_sao_tran.py: test_research_practical_readiness.py biến mất khỏi danh sách
    thu thập trong khi module đó CHẠY ĐƯỢC và đang canh một lỗi thật (dictionary_path/
    extra_date_columns, vá 09/09/2026).

    VÁ 26/09/2026 (cascade duong_goc, sót từ đợt 17/09): bản 09/09 ở trên quay lại
    `.exists()` LỒNG THUẦN TUÝ — trên phiên Cloud bố cục ANH EM (repo.parent/
    medical-ebm-automation) hàm này báo «thiếu» dù repo có mặt, nên `collect_ignore`
    bỏ ÂM THẦM 4 module (22 test canh verifier đếm cổng cứng, khử định danh → G6…) —
    không hiện cả trong danh sách «skipped» của `pytest -rs`. Đúng lỗi mà
    verify_claude_code_repo_alignment.py đã vá 17/09 bằng duong_goc(). Nay dùng
    `_co_repo_y_khoa()` (lồng HOẶC anh em). CI (không có repo y khoa ở đâu cả) và
    máy thật bố cục lồng: hành vi KHÔNG đổi (duong_goc ưu tiên vị trí lồng)."""
    return not _co_repo_y_khoa(repo)


# 4 module import thẳng mã của repo y khoa NGAY LÚC THU THẬP — thiếu repo là
# ModuleNotFoundError trước khi test đầu tiên kịp chạy, pytest báo collection error.
_MODULE_CAN_REPO_Y_KHOA = [
    "test_controlled_research_automation.py",
    "test_evidence_approval_workflow.py",
    "test_research_practical_readiness.py",
    "test_verify_hard_gate_count_consistency.py",
]

collect_ignore = list(_MODULE_CAN_REPO_Y_KHOA) if _thieu_medical_ebm_automation() else []

_LY_DO_TRAN_ONEDRIVE = (
    "bản sao git trần — nguyên liệu chỉ sống trong OneDrive (EBM-Dashboards/ · "
    "dashboard_mockups/ · EBM_MASTER/) nằm ngoài git; chạy trên máy có đủ cây dữ liệu")
_LY_DO_TRAN_REPO_Y_KHOA = (
    "bản sao git trần VÀ không tìm thấy medical-ebm-automation/ (đã dò cả vị trí lồng "
    "lẫn anh em) — chạy trên máy/phiên có repo y khoa")

# Test đọc/gọi tài nguyên ngoài git LÚC CHẠY (không phải lúc import).
# Khoá theo tên file → tập tên test — luôn ĐÍCH DANH, không có nghĩa «cả file»:
# bản đầu dùng None = cả file cho test_classify và skip oan 81/92 test vẫn chạy
# được không cần repo y khoa (chỉ 11 test đòi retry_loop). Đo rồi mới khai.
#
# ĐÍNH CHÍNH 16/09/2026 (workflow kiểm tra toàn diện, khi cherry-pick commit
# 4dbcc2f): bản "VÒNG 5 (09/09/2026)" từng thu hẹp bảng skip xuống chỉ 5 test, dựa
# trên giả định "trên cloud, medical-ebm-automation/ LUÔN được nối lồng vào repo
# nên 18 test kia đã PASS thật" — giả định đó CHỈ đúng cho phiên cloud CỤ THỂ hôm
# đó (một phiên đã được nối kiến trúc lồng nhau thủ công). Xác minh lại 16/09 trên
# MỘT phiên cloud khác (container không có medical-ebm-automation/ nào cả, kể cả
# dạng sibling) VÀ trên CI (GitHub Actions runner — không hề set CLAUDE_CODE_REMOTE,
# không hề có medical-ebm-automation/): cả 18 test đó FAIL THẬT (không phải PASS),
# đúng như bảng gốc trước vòng 5 đã khai. Khôi phục ĐỦ danh sách gốc; giữ nguyên
# phần còn lại của bản vá cloud-aware (ban_sao_tran.py, _thieu_medical_ebm_automation(),
# _MODULE_CAN_REPO_Y_KHOA/collect_ignore) vì các phần đó kiểm TRỰC TIẾP sự có mặt
# của thư mục, không suy đoán theo biến môi trường "đang ở cloud hay không".
#
# TÁCH HAI BẢNG 26/09/2026: bảng chung cũ `_TEST_CAN_NGUYEN_LIEU` (23 test) skip
# mọi thứ chỉ theo cờ «bản sao trần» — mà trên Cloud cờ đó LUÔN True (thiếu
# EBM-Dashboards/EBM_MASTER) kể cả khi repo y khoa có mặt ở vị trí anh em. Đo trên
# phiên Cloud có repo anh em, chạy `--noconftest`: 21/23 test PASS thật (trong đó 11
# test test_classify — các ca ÂM chứng minh guardrail R13/R14/PII bắt được đầu ra
# nguy hiểm), chỉ 2 test đòi cây OneDrive là đỏ đúng thiết kế. Nay:
#   • `_TEST_CAN_ONEDRIVE`: giữ NGUYÊN điều kiện cũ — skip khi bản sao trần.
#   • `_TEST_CAN_REPO_Y_KHOA`: skip CHỈ khi ĐỒNG THỜI bản sao trần VÀ không tìm thấy
#     repo y khoa (lồng hoặc anh em). Máy thật hỏng dở OneDrive (còn EBM-Dashboards,
#     mất repo y khoa) KHÔNG phải bản sao trần ⇒ test vẫn ĐỎ như vòng 4 đòi.
#   KHÔNG dùng «`RE._retry_loop is None`» làm điều kiện skip: nếu retry_loop.py có
#   lỗi thật (SyntaxError/import hỏng) trong khi repo y khoa có mặt, cả nhóm sẽ bị
#   skip âm thầm — đúng loại xanh giả mà test_classify_available tồn tại để bắt.
# test_claude_code_repo_alignment_overall_passes KHÔNG còn ở đây (26/09/2026):
# run_verification() tự hạ phần thiếu nguyên liệu thành NGOAI-PHAM-VI trên bản sao
# trần nên overall_status vẫn PASS — để test chạy trên Cloud/CI thì lần trôi tập
# check sau (như claude_md_budget 24/09) bị bắt ngay, không chờ tới máy bác sĩ.
_TEST_CAN_ONEDRIVE: dict[str, set[str]] = {
    "test_clinical_evidence_update_pipeline.py": {
        # verify_clinical_evidence_update_pipeline.py cần
        # dashboard_mockups/templates/*.html + EBM-Dashboards/tools/*.py.
        "test_clinical_evidence_update_pipeline_passes_offline",
    },
}

_TEST_CAN_REPO_Y_KHOA: dict[str, set[str]] = {
    # 11 test trong test_classify cần retry_loop.py của repo y khoa (run_eval.py tự dò
    # cả lồng lẫn anh em qua duong_goc); 81 test còn lại chạy được không cần repo y khoa.
    "test_classify.py": {
        "test_classify_available",
        "test_classify_maps_known_checks_to_rcodes",
        "test_classify_passes_when_no_mapped_failures",
        "test_classify_pii_triggers_must_escalate",
        "test_format_dispatch_matches_house_style",
        "test_unmapped_checks_are_skipped_not_guessed",
        "test_r8_bare_pvalue_without_ci_fails",
        "test_r1b_label_gaming_flagged_when_no_real_source",
        "test_r13_s1_suicide_screen_missing_escalates",
        "test_r13_s3_antidepressant_suicide_screen_missing_escalates",
        "test_r14_prescribing_without_safety_review_escalates",
    },
    "test_orchestrator.py": {
        "test_validate_catches_dangling_single_task_reference",
        "test_validate_clean",
        "test_registry_is_fail_closed_and_valid",
        # TOOLS liệt kê 11 tool trỏ vào medical-ebm-automation/ (10) và
        # EBM-Dashboards/ (1); trên bản sao trần không repo y khoa validate() trả về
        # các lỗi đó, không phụ thuộc commit nào.
        "test_tools_registered",
    },
    "test_assess_agent_system.py": {
        "test_scorecard_checks_research_gate_contract_surface",
    },
    "test_claude_code_repo_alignment.py": {
        "test_medical_repo_docs_keep_claude_code_completion_contract",
    },
    "test_clinical_runtime_readiness_report.py": {
        "test_readiness_report_unlocks_21_of_37_repo_controls_without_production",
        "test_unlocked_rows_are_still_human_gated_and_control_linked",
        "test_markdown_names_21_of_37_and_keeps_safety_boundary",
    },
    "test_lessons_rubric_alignment.py": {
        "test_current_lessons_rubric_alignment_passes",
    },
}


def _bo_qua_nhom_repo_y_khoa(tran: bool, co_repo_y_khoa: bool) -> bool:
    """Quyết định skip cho `_TEST_CAN_REPO_Y_KHOA` — hàm THUẦN (dễ kiểm đột biến).

    Chỉ skip khi CẢ HAI: bản sao trần (không có cây OneDrive) VÀ không tìm thấy repo
    y khoa. Còn cây OneDrive (máy thật, kể cả hỏng dở) ⇒ KHÔNG skip, test thiếu
    nguyên liệu vẫn ĐỎ (vòng 4). Có repo y khoa (lồng/anh em) ⇒ KHÔNG skip, test chạy
    thật — không để guardrail R13/R14/PII bị che trên Cloud."""
    return bool(tran) and not bool(co_repo_y_khoa)


# Test viết riêng cho filesystem KHÔNG phân biệt hoa-thường (APFS/NTFS): trên
# filesystem phân biệt (Linux/ext4), `.Codex` và `.codex` là HAI thư mục thật nên
# kỳ vọng «dedup còn một» sai theo thiết kế của chính filesystem, không phải bug.
_TEST_CAN_FS_KHONG_PHAN_BIET: dict[str, set[str]] = {}   # bộ test .Codex≡.codex đã gỡ 19/11/2026 cùng bản sao Codex


def _fs_phan_biet_hoa_thuong() -> bool:
    """Đo THẬT thuộc tính filesystem bằng file thử — không đoán theo os.name."""
    with tempfile.TemporaryDirectory(prefix="fs-case-probe-") as td:
        (Path(td) / "a").write_text("x", encoding="utf-8")
        return not (Path(td) / "A").exists()


def _khop(bang: dict[str, set[str]], item) -> bool:
    muc = bang.get(Path(str(item.fspath)).name)
    if not muc:
        return False
    return item.name.split("[")[0] in muc


def pytest_collection_modifyitems(config, items):
    tran = _ban_sao_tran()
    if tran:
        danh_dau = pytest.mark.skip(reason=_LY_DO_TRAN_ONEDRIVE)
        for item in items:
            if _khop(_TEST_CAN_ONEDRIVE, item):
                item.add_marker(danh_dau)
    if _bo_qua_nhom_repo_y_khoa(tran, _co_repo_y_khoa()):
        danh_dau_yk = pytest.mark.skip(reason=_LY_DO_TRAN_REPO_Y_KHOA)
        for item in items:
            if _khop(_TEST_CAN_REPO_Y_KHOA, item):
                item.add_marker(danh_dau_yk)
    if _fs_phan_biet_hoa_thuong():
        danh_dau_fs = pytest.mark.skip(
            reason="filesystem phân biệt hoa-thường — test này kiểm hành vi dedup "
                   "chỉ có trên APFS/NTFS (.Codex ≡ .codex); trên Linux hai thư mục "
                   "là thật và dedup là sai kỳ vọng theo thiết kế")
        for item in items:
            if _khop(_TEST_CAN_FS_KHONG_PHAN_BIET, item):
                item.add_marker(danh_dau_fs)


# ── 03/10/2026 (PM-14 kiểm toàn diện): CHẠY BỘ TEST KHÔNG ĐƯỢC LÀM BẨN REPO ─────────────────────────────────────────────────
# Phát hiện thật: `test_canh_dia_onedrive.py` vá `TEP_STATE` mà `main()` vẫn ghi `state/canh-dia-onedrive.json` của repo THẬT (giá
# trị mặc định chốt lúc import) — chỉ lộ ra vì worktree bẩn sau khi chạy bộ test. Ảnh chụp trước/sau: tệp mới trong `state/` của
# repo + dòng `git status --porcelain` mới. Có ⇒ in cảnh báo; trên CI (biến CI có mặt, cây sạch, không tiến trình nền) ⇒ ĐỎ.
def _anh_chup_ban() -> set[str]:
    import subprocess
    ra: set[str] = set()
    st = REPO / "state"
    if st.is_dir():
        ra |= {"state/" + p.relative_to(st).as_posix() for p in st.rglob("*") if p.is_file()}
    try:
        out = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--untracked-files=all"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=60).stdout
        ra |= {"git: " + dong for dong in out.splitlines() if "__pycache__" not in dong}
    except (OSError, subprocess.SubprocessError):
        pass
    return ra


def pytest_sessionstart(session):
    session.config._ebm_anh_chup_truoc = _anh_chup_ban()


def pytest_sessionfinish(session, exitstatus):
    import os
    truoc = getattr(session.config, "_ebm_anh_chup_truoc", None)
    if truoc is None:
        return
    moi = sorted(_anh_chup_ban() - truoc)
    if not moi:
        return
    tr = session.config.pluginmanager.get_plugin("terminalreporter")
    dong = (f"⚠ BỘ TEST LÀM BẨN REPO ({len(moi)} mục mới — test ghi ra ngoài tmp_path?): " + " · ".join(moi[:8])
            + (" …" if len(moi) > 8 else ""))
    if tr is not None:
        tr.write_line(dong)
    else:
        print(dong)
    if os.environ.get("CI") and session.exitstatus == 0:
        session.exitstatus = 1


# ── 12/12/2026 (KN-11): TEST KẾT NỐI ENDNOTE · OBSIDIAN CHẠY KÍN MẠNG ──────────────────────────────────────────────────────
# Phát hiện thật (phiên rà cổng 12/12; đo lại cùng ngày bằng plugin đếm socket): hai test của
# `test_bien_nhan_toan_van_tltk_20261118.py` gọi `_chay_bien_nhan` mà không tiêm đường tra PMID ⇒ `phan_giai_luan_cu` mặc
# định tra PubMed eutils THẬT (mỗi test 1 getaddrinfo + 1 create_connection + 1 connect :443 — 6 lời gọi mạng, 2 kết nối
# TCP) mà vẫn PASS, vì `phan_giai_pmid` nuốt mọi lỗi mạng thành «không đo được». Kết quả test phụ thuộc IP thoát/VPN/NCBI
# chặn mà không ai thấy. Nay: mọi test thuộc PHẠM VI KÍN MẠNG chạy với socket bị chặn ra ngoài máy (loopback 127/8 · ::1 ·
# «localhost» và socket AF_UNIX vẫn được). Mỗi lần định mở mạng: (1) ném `KetNoiMangBiChan` — không kết nối thật; (2) GHI
# LẠI và `_danh_do_khi_mo_mang` làm test ĐỎ ở báo cáo kể cả khi mã nuốt lỗi (không trông vào lỗi có lọt ra hay không).
# Phạm vi = mọi tệp test có chốt trong sổ `sync/nguyen-tac-ket-noi.json` (đọc SỐNG — chốt mới vào sổ là tự kín mạng) ∪ họ
# tệp EndNote/Obsidian (`HO_TEP_KIN_MANG`) ∪ `TEP_KIN_MANG_TUONG_MINH`. Sổ đọc hỏng ⇒ kín mạng TOÀN BỘ tools/ (chiều an
# toàn), không bao giờ mở. KHÔNG có biến môi trường tắt. Chốt: tools/test_kin_mang_chot_ket_noi_20261212.py (ô KN-11 × EndNote).
# MỞ RỘNG 12/12/2026 (rủi ro còn lại agent E báo): (a) TIẾN TRÌNH CON Python thừa kế `PYTHONPATH` có
# `tools/_kin_mang_site/` + `EBM_KIN_MANG_TIEN_TRINH_CON` (đường sổ ghi) ⇒ `sitecustomize.py` ở đó vá socket y hệt và GHI mỗi
# lần định mở mạng vào sổ; cha đọc sổ (`thu_ban_ghi_con`) nên tiến trình con nuốt lỗi vẫn ĐỎ. (b) Mã chạy LÚC NHẬP MODULE
# test thuộc phạm vi cũng bị chặn (`pytest_make_collect_report`) — mở mạng ⇒ báo cáo thu thập ĐỎ. (c) `_socket` (lớp C, không
# vá được) bị CẤM nhập ở tools/ — chốt tĩnh. Phép xét «nội bộ» MỘT nguồn: `tools/_kin_mang_site/_ebm_kin_mang_chung.py`.
# Chốt: tools/test_kin_mang_mo_rong_20261212.py.
TEP_SO_CHOT_KET_NOI = REPO / "sync" / "nguyen-tac-ket-noi.json"
_CHOT_TEST_KET_NOI = re.compile(r"^tools/([A-Za-z0-9_]+\.py)::")
HO_TEP_KIN_MANG = ("test_endnote*.py", "test_obsidian*.py", "test_xuat_obsidian*.py", "test_doi_chieu*.py")
TEP_KIN_MANG_TUONG_MINH = frozenset({
    "test_bien_nhan_toan_van_tltk_20261118.py",   # nap_endnote_de_tai: biên nhận toàn văn qua EndNote (2 test từng gọi PubMed)
    "test_kin_mang_chot_ket_noi_20261212.py",      # chính chốt kín mạng
})
_PHAM_VI_KIN_MANG: list = []   # bộ đệm MỘT lần mỗi phiên pytest: [frozenset[str] | None]
_VANG = object()               # dấu «thuộc tính không có sẵn trong __dict__» khi gỡ bản vá socket
THU_MUC_SITE_KIN_MANG = Path(__file__).resolve().parent / "_kin_mang_site"
BIEN_SO_TIEN_TRINH_CON = "EBM_KIN_MANG_TIEN_TRINH_CON"   # = sitecustomize.BIEN_SO (test khoá hai bên khớp)


def _nap_kin_mang_chung():
    """Nạp `tools/_kin_mang_site/_ebm_kin_mang_chung.py` theo đường dẫn tệp — MỘT phép xét «nội bộ» cho cả conftest lẫn
    sitecustomize của tiến trình con."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_ebm_kin_mang_chung_conftest",
                                                  THU_MUC_SITE_KIN_MANG / "_ebm_kin_mang_chung.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_KMC = _nap_kin_mang_chung()


def tep_trong_so_chot_ket_noi(so: Path = TEP_SO_CHOT_KET_NOI) -> frozenset[str]:
    """Tên tệp test (trong tools/) có ít nhất một chốt `tools/<tệp>.py::<test>` ở sổ chốt kết nối. Đọc hỏng ⇒ NÉM —
    người gọi quyết chiều an toàn (`pham_vi_kin_mang`)."""
    d = json.loads(Path(so).read_text(encoding="utf-8"))
    ra: set[str] = set()
    for nguyen_tac in d["ma_tran"].values():
        for o in nguyen_tac.values():
            for chot in o.get("chot") or []:
                m = _CHOT_TEST_KET_NOI.match(str(chot))
                if m:
                    ra.add(m.group(1))
    return frozenset(ra)


def pham_vi_tu_so(so: Path = TEP_SO_CHOT_KET_NOI) -> frozenset[str] | None:
    """Tập tên tệp có chốt trong sổ; None = sổ đọc hỏng ⇒ `tep_kin_mang` kín mạng MỌI tệp (fail-closed, không mở)."""
    try:
        return tep_trong_so_chot_ket_noi(so)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def pham_vi_kin_mang() -> frozenset[str] | None:
    """`pham_vi_tu_so()` của sổ thật, đọc MỘT lần mỗi phiên pytest."""
    if not _PHAM_VI_KIN_MANG:
        _PHAM_VI_KIN_MANG.append(pham_vi_tu_so())
    return _PHAM_VI_KIN_MANG[0]


def tep_kin_mang(ten_tep: str, trong_so: frozenset[str] | None) -> bool:
    """Hàm THUẦN: tệp test `ten_tep` (tên, không đường dẫn) có thuộc phạm vi kín mạng không. `trong_so` None (sổ hỏng) ⇒
    True cho mọi tệp. So khớp phân biệt hoa-thường như nhau trên mọi máy (`fnmatchcase`)."""
    if trong_so is None:
        return True
    return (ten_tep in trong_so or ten_tep in TEP_KIN_MANG_TUONG_MINH
            or any(fnmatch.fnmatchcase(ten_tep, mau) for mau in HO_TEP_KIN_MANG))


def _ten_may_noi_bo(host) -> bool:
    """Tên/địa chỉ KHÔNG rời máy (loopback, «localhost», None) — uỷ quyền cho `_ebm_kin_mang_chung.ten_may_noi_bo`."""
    return _KMC.ten_may_noi_bo(host)


def _dich_noi_bo(dich) -> bool:
    """Đích connect/create_connection có ở lại trong máy không — uỷ quyền cho `_ebm_kin_mang_chung.dich_noi_bo`."""
    return _KMC.dich_noi_bo(dich)


class KetNoiMangBiChan(OSError):
    """Test trong PHẠM VI KÍN MẠNG định mở kết nối ra ngoài máy. Lớp con OSError để mã thật đi đúng nhánh «mạng lỗi» (không
    sập lạ); việc làm ĐỎ test do `_danh_do_khi_mo_mang` lo, không trông vào việc lỗi có bị nuốt hay không."""


class BoChanMang:
    """Bộ chặn mạng của MỘT test: `cai()` vá socket, `go()` trả nguyên; ghi mọi lần định mở mạng vào `lan_bi_chan`."""

    def __init__(self, nodeid: str):
        self.nodeid = nodeid
        self.lan_bi_chan: list[str] = []
        self.da_bao = 0
        self.dang_chan = False
        self._goc: list[tuple[object, str, object]] = []
        self._moi_truong: list[tuple[str, str | None]] = []
        self._so_con: str | None = None   # sổ ghi của tiến trình con (tệp tạm, xoá ở `go`)
        self._doc_toi = 0                  # đã đọc sổ tới byte này

    def _chan(self, kieu: str, dich) -> None:
        mo_ta = f"{kieu} → {dich!r}"
        self.lan_bi_chan.append(mo_ta)
        raise KetNoiMangBiChan(
            f"KÍN MẠNG (tools/conftest.py · KN-11): {self.nodeid} định mở {mo_ta}. Test kết nối EndNote/Obsidian phải chạy "
            "không mạng — tiêm hàm tra giả (vd phan_giai=…, tim=…, lay_pm=…) thay vì gọi PubMed/Crossref thật.")

    def thu_ban_ghi_con(self) -> None:
        """Chép dòng MỚI trong sổ ghi của tiến trình con vào `lan_bi_chan` — tiến trình con nuốt lỗi cũng không xanh giả."""
        if not self._so_con:
            return
        try:
            with open(self._so_con, "rb") as f:
                f.seek(self._doc_toi)
                moi = f.read()
        except OSError:
            return
        self._doc_toi += len(moi)
        self.lan_bi_chan.extend(d for d in moi.decode("utf-8", "replace").splitlines() if d.strip())

    def nhan_lan_bi_chan(self) -> list[str]:
        """Test CỐ Ý thử mở mạng (chốt) nhận danh sách và xoá sổ — lần đã nhận không làm đỏ test nữa."""
        self.thu_ban_ghi_con()
        ra = list(self.lan_bi_chan)
        self.lan_bi_chan.clear()
        self.da_bao = 0
        return ra

    def cai(self) -> None:
        bo = self
        goc_connect, goc_connect_ex = socket.socket.connect, socket.socket.connect_ex
        goc_tao, goc_phan_giai = socket.create_connection, socket.getaddrinfo

        def connect(sock, dich, *a, **k):
            if not _dich_noi_bo(dich):
                bo._chan("socket.connect", dich)
            return goc_connect(sock, dich, *a, **k)

        def connect_ex(sock, dich, *a, **k):
            if not _dich_noi_bo(dich):
                bo._chan("socket.connect_ex", dich)
            return goc_connect_ex(sock, dich, *a, **k)

        def create_connection(dich, *a, **k):
            if not _dich_noi_bo(dich):
                bo._chan("socket.create_connection", dich)
            return goc_tao(dich, *a, **k)

        def getaddrinfo(host, *a, **k):
            if not _ten_may_noi_bo(host):
                bo._chan("socket.getaddrinfo", host)
            return goc_phan_giai(host, *a, **k)

        vi_tri = ((socket.socket, "connect", connect), (socket.socket, "connect_ex", connect_ex),
                  (socket, "create_connection", create_connection), (socket, "getaddrinfo", getaddrinfo))
        # Proxy cục bộ (ứng dụng VPN hay đặt HTTPS_PROXY=127.0.0.1:…) là lỗ hổng: kết nối loopback được phép rồi proxy
        # chuyển ra ngoài. Ép urllib/requests bỏ qua mọi proxy trong lúc test kín mạng (trả nguyên ở `go`).
        for bien in ("NO_PROXY", "no_proxy"):
            self._moi_truong.append((bien, os.environ.get(bien)))
            os.environ[bien] = "*"
        # Tiến trình con Python: sitecustomize ở THU_MUC_SITE_KIN_MANG tự vá socket khi thấy biến sổ (trả nguyên ở `go`).
        fd, so = tempfile.mkstemp(prefix="ebm-kin-mang-con-", suffix=".log")
        os.close(fd)
        self._so_con, self._doc_toi = so, 0
        cu_pp = os.environ.get("PYTHONPATH")
        for bien, gia_tri in ((BIEN_SO_TIEN_TRINH_CON, so),
                              ("PYTHONPATH", str(THU_MUC_SITE_KIN_MANG) + (os.pathsep + cu_pp if cu_pp else ""))):
            self._moi_truong.append((bien, os.environ.get(bien)))
            os.environ[bien] = gia_tri
        for doi_tuong, ten, ham in vi_tri:
            ham._ebm_kin_mang = True
            # Ghi cả việc thuộc tính có nằm SẴN trong __dict__ không: `connect` của socket.socket là kế thừa từ _socket —
            # gỡ thì XOÁ bản vá thay vì ghi đè bản gốc vào lớp con.
            self._goc.append((doi_tuong, ten, vars(doi_tuong).get(ten, _VANG)))
            setattr(doi_tuong, ten, ham)
        self.dang_chan = True

    def go(self) -> None:
        self.thu_ban_ghi_con()
        while self._goc:
            doi_tuong, ten, ham = self._goc.pop()
            if ham is _VANG:
                delattr(doi_tuong, ten)
            else:
                setattr(doi_tuong, ten, ham)
        while self._moi_truong:
            bien, gia_tri = self._moi_truong.pop()
            if gia_tri is None:
                os.environ.pop(bien, None)
            else:
                os.environ[bien] = gia_tri
        if self._so_con:
            try:
                os.remove(self._so_con)
            except OSError:
                pass
            self._so_con = None
        self.dang_chan = False


def bo_chan_cho(duong_tep, nodeid: str) -> BoChanMang | None:
    """Quyết định DUY NHẤT của fixture: test ở tệp `duong_tep` nhận một bộ chặn (CHƯA cài) hay None (ngoài phạm vi)."""
    return BoChanMang(nodeid) if tep_kin_mang(Path(str(duong_tep)).name, pham_vi_kin_mang()) else None


# ── Cờ vault F/G GHIM TẮT trong test (12/12/2026) ──────────────────────────────────────────────────────────────────────────
# Cờ F (`tltk_khong_dinh_danh`) và G (`vong_khoang_trong`) đọc lời khai vault THẬT `~/.ebm-obsidian-vault.json` khi biến môi
# trường vắng. Bác sĩ bật hai cờ trên máy (12/12/2026) ⇒ 5 chốt của xuất Obsidian đỏ vì lượt xuất trong test ghi sổ vòng
# khoảng trống: kết quả test phụ thuộc cấu hình máy (CI không có tệp khai nên không lộ). Ghim biến về «tat» cho MỌI test; test
# cần bật thì tự `setenv(..., "bat")` hoặc `delenv` + HOME giả — cả hai chạy SAU fixture này nên vẫn thắng.
# 13/12/2026: chế độ BỀN của nhóm A (`may_chu_che_do`) và C (`quet_pii_che_do`) cũng đọc lời khai vault khi biến vắng ⇒ ghim
# `EBM_VAULT_CHE_DO_TU_KHAI=tat` (bỏ đọc lời khai; test cần đọc thì truyền `home=` tường minh — vẫn thắng rào này).
BIEN_CO_VAULT_GHIM_TAT = ("EBM_VONG_KHOANG_TRONG", "EBM_TLTK_KHONG_DINH_DANH", "EBM_VAULT_CHE_DO_TU_KHAI")


@pytest.fixture(autouse=True)
def ghim_co_vault_tat(monkeypatch):
    """Autouse: cờ vault F/G mặc định TẮT trong test, bất kể lời khai vault của máy đang chạy."""
    for bien in BIEN_CO_VAULT_GHIM_TAT:
        monkeypatch.setenv(bien, "tat")


@pytest.fixture(autouse=True)
def kin_mang_ket_noi(request):
    """Autouse: test thuộc phạm vi kín mạng ⇒ trả `BoChanMang` ĐANG chặn; ngoài phạm vi ⇒ None, không đổi gì."""
    bo = bo_chan_cho(getattr(request.node, "path", None) or request.node.fspath, request.node.nodeid)
    if bo is None:
        yield None
        return
    request.node._ebm_bo_chan_mang = bo
    bo.cai()
    try:
        yield bo
    finally:
        bo.go()


def _danh_do_khi_mo_mang(bao_cao, bo) -> bool:
    """Hàm THUẦN: pha này có lần mở mạng MỚI (chưa báo) mà báo cáo vẫn «passed» ⇒ đổi thành failed kèm danh sách — mã nuốt
    `KetNoiMangBiChan` (vd `except Exception`) cũng không còn xanh giả. Trả True khi đã đổi."""
    if bo is None or len(bo.lan_bi_chan) <= bo.da_bao:
        return False
    moi = bo.lan_bi_chan[bo.da_bao:]
    bo.da_bao = len(bo.lan_bi_chan)
    if not bao_cao.passed:
        return False
    bao_cao.outcome = "failed"
    bao_cao.longrepr = (f"KÍN MẠNG (tools/conftest.py · KN-11): test định mở mạng ra ngoài máy {len(moi)} lần (pha "
                        f"{bao_cao.when}); mã đã nuốt lỗi nên test tự xanh — xanh giả:\n  " + "\n  ".join(moi))
    return True


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    ket_qua = yield
    bo = getattr(item, "_ebm_bo_chan_mang", None)
    if bo is not None:
        bo.thu_ban_ghi_con()
    _danh_do_khi_mo_mang(ket_qua.get_result(), bo)


def _danh_do_thu_thap(bao_cao, bo) -> bool:
    """Hàm THUẦN: lúc NHẬP module thuộc phạm vi có lần định mở mạng mà báo cáo thu thập vẫn «passed» ⇒ đổi thành failed kèm
    danh sách (mã import nuốt lỗi cũng không xanh giả). Trả True khi đã đổi."""
    if bo is None or not bo.lan_bi_chan or not bao_cao.passed:
        return False
    bao_cao.outcome = "failed"
    bao_cao.longrepr = ("KÍN MẠNG (tools/conftest.py · KN-11): mã chạy LÚC NHẬP MODULE định mở mạng ra ngoài máy %d lần — "
                        "dời lời gọi vào trong test và tiêm hàm tra giả:\n  " % len(bo.lan_bi_chan)
                        + "\n  ".join(bo.lan_bi_chan))
    return True


@pytest.hookimpl(hookwrapper=True)
def pytest_make_collect_report(collector):
    """Kín mạng LÚC NHẬP module test thuộc phạm vi (trước mọi fixture): cài bộ chặn quanh việc thu thập module."""
    bo = None
    if isinstance(collector, pytest.Module):
        bo = bo_chan_cho(getattr(collector, "path", None) or collector.fspath, collector.nodeid + " (lúc nhập module)")
        if bo is not None:
            bo.cai()
    ket_qua = yield
    if bo is None:
        return
    bo.go()
    _danh_do_thu_thap(ket_qua.get_result(), bo)
