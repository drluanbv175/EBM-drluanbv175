#!/usr/bin/env python3
"""Test bộ Orchestrator EBM — chạy OFFLINE (dry-run), không cần API/mạng.

Chạy:  python tools/orchestrator/tests/test_orchestrator.py
hoặc:  python -m unittest discover -s tools/orchestrator/tests
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

# cho phép `import orchestrator` (thêm thư mục tools/ vào path)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from orchestrator import intent as intent_mod  # noqa: E402
from orchestrator import orchestrator as orchestrator_mod  # noqa: E402
from orchestrator.context import ContextStore  # noqa: E402
from orchestrator.intent import route  # noqa: E402
from orchestrator.knowledge import KnowledgeLayer  # noqa: E402
from orchestrator.orchestrator import Orchestrator  # noqa: E402
from orchestrator.plugin_ownership import PluginOwnershipRegistry  # noqa: E402
from orchestrator.registry import Registry  # noqa: E402
from orchestrator.tools_registry import ToolRegistry  # noqa: E402


class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.reg = Registry.load()

    def test_counts(self):
        c = self.reg.counts()
        # 06/10/2026: +14 hội đồng cổng (11 điều phối cổng + giám khảo + phản biện + trọng tài — _HOI-DONG-CONG.md).
        # 15/12/2026: +3 vai rà độc lập (thong-ke-vien-phan-bien · phan-bien-doc-lap · co-van-tac-gia).
        # 24/12/2026: +1 điều phối chứng cứ theo kỳ (dieu-phoi-chung-cu).
        self.assertEqual(c["total"], 68, "phải có đúng 68 agent")
        self.assertEqual(c["clinical"], 22)
        self.assertEqual(c["research"], 45)
        self.assertEqual(c["guardrail"], 1)
        self.assertEqual(c["unknown"], 0, "mọi agent phải được phân cụm từ README")

    def test_key_agents_present(self):
        for name in ("dieu-phoi-lam-sang", "dieu-phoi-nghien-cuu", "tham-dinh-dau-ra",
                     "quan-ly-khang-dong", "tham-dinh-do-chinh-xac-chan-doan"):
            self.assertTrue(self.reg.has(name), f"thiếu agent {name}")


class TestIntent(unittest.TestCase):
    def test_clinical_case(self):
        r = route("Tôi có bệnh nhân nam 68 tuổi ĐTĐ2, eGFR 40, thêm thuốc gì?")
        self.assertEqual(r.kind, "clinical_case")
        self.assertEqual(r.target, "dieu-phoi-lam-sang")

    def test_research_topic_beats_benh_nhan(self):
        # Regression: 'đề tài' phải thắng 'bệnh nhân' (mô tả quần thể NC)
        r = route("Đề tài hiệu quả metformin ở bệnh nhân PCOS ngoại trú")
        self.assertEqual(r.kind, "research_topic")
        self.assertEqual(r.target, "dieu-phoi-nghien-cuu")

    def test_single_task_gate(self):
        r = route("Đơn này an toàn không, thuốc có đánh nhau không?")
        self.assertEqual(r.kind, "single_task")
        self.assertEqual(r.target, "ke-don-an-toan")

    def test_single_task_nogate(self):
        r = route("Guideline nói gì về đích huyết áp ở người cao tuổi?")
        self.assertEqual(r.kind, "single_task")
        self.assertEqual(r.target, "tra-cuu-chung-cu")

    def test_natural_citation_verification_phrase(self):
        r = route("Kiểm chứng trích dẫn học thuật PMID 41698208")
        self.assertEqual(r.kind, "single_task")
        self.assertEqual(r.target, "kiem-chung-trich-dan")

    def test_identifier_only_citation_verification_phrase(self):
        r = route("Kiểm chứng PMID 41698208")
        self.assertEqual(r.kind, "single_task")
        self.assertEqual(r.target, "kiem-chung-trich-dan")

    def test_unknown(self):
        r = route("xin chào buổi sáng")
        self.assertEqual(r.kind, "unknown")

    def test_ba_vai_ra_doc_lap(self):
        """15/12/2026: ba vai rà độc lập có cửa vào; vai RÀ thắng vai LÀM và thắng cue đề tài."""
        ca = [
            ("Rà thống kê giúp tôi SAP của đề cương này", "thong-ke-vien-phan-bien"),
            ("Phản biện thống kê phần cỡ mẫu", "thong-ke-vien-phan-bien"),
            ("Phản biện độc lập bản thảo trước khi nộp bài", "phan-bien-doc-lap"),
            ("phan bien doc lap ban thao nay", "phan-bien-doc-lap"),
            ("Thứ tự tác giả của đề tài này xếp thế nào", "co-van-tac-gia"),
            ("Ai được đứng tên trong bài báo?", "co-van-tac-gia"),
        ]
        for cau, dich in ca:
            with self.subTest(cau=cau):
                r = route(cau)
                self.assertEqual((r.kind, r.target), ("single_task", dich))

    def test_thong_ke_vien_ky_sap_khong_vao_vai_ra(self):
        """«thống kê viên ký SAP» là chữ ký của người — không được định tuyến sang agent rà thống kê."""
        r = route("PI và thống kê viên ký SAP")
        self.assertNotEqual(r.target, "thong-ke-vien-phan-bien")

    def test_co_do_van_thang_vai_ra(self):
        """Cờ đỏ vẫn thắng: câu có «cấp cứu» không bao giờ thành việc lẻ của vai rà."""
        r = route("Rà thống kê ca bệnh nhân cấp cứu ngừng tim")
        self.assertNotEqual(r.target, "thong-ke-vien-phan-bien")


class TestOrchestration(unittest.TestCase):
    def setUp(self):
        self.orch = Orchestrator()

    def test_validate_clean(self):
        warns = self.orch.validate()
        self.assertEqual(warns, [], f"điều phối ⇄ registry phải sạch, có cảnh báo: {warns}")

    def test_validate_catches_dangling_single_task_reference(self):
        # Regression 2026-07-11: validate() trước đây chỉ quét flows.py, bỏ sót tham chiếu
        # treo trong intent.SINGLE_TASK_RULES/GATE_HINTS/REROUTE_DEFAULT.
        orig_rules = list(intent_mod.SINGLE_TASK_RULES)
        orig_hints = dict(orchestrator_mod.GATE_HINTS)
        orig_reroute = dict(orchestrator_mod.REROUTE_DEFAULT)
        try:
            intent_mod.SINGLE_TASK_RULES.append((["test-fake-kw"], "ten-agent-treo-single-task", "test"))
            warns_single = self.orch.validate()
            self.assertTrue(any("ten-agent-treo-single-task" in w for w in warns_single))

            intent_mod.SINGLE_TASK_RULES[:] = orig_rules
            orchestrator_mod.GATE_HINTS["ten-agent-treo-gate"] = "A"
            warns_gate = self.orch.validate()
            self.assertTrue(any("ten-agent-treo-gate" in w for w in warns_gate))

            orchestrator_mod.GATE_HINTS.clear()
            orchestrator_mod.GATE_HINTS.update(orig_hints)
            orchestrator_mod.REROUTE_DEFAULT["FAKE"] = "ten-agent-treo-reroute"
            warns_reroute = self.orch.validate()
            self.assertTrue(any("ten-agent-treo-reroute" in w for w in warns_reroute))
        finally:
            intent_mod.SINGLE_TASK_RULES[:] = orig_rules
            orchestrator_mod.GATE_HINTS.clear()
            orchestrator_mod.GATE_HINTS.update(orig_hints)
            orchestrator_mod.REROUTE_DEFAULT.clear()
            orchestrator_mod.REROUTE_DEFAULT.update(orig_reroute)
        self.assertEqual(self.orch.validate(), [], "phải sạch lại sau khi khôi phục")

    def test_validate_runtime_ignores_benign_not_installed_plugin(self):
        # Regression 2026-09-10: validate(check_runtime=True) trộn lẫn "plugin chưa cài
        # trên máy này" (LY_DO_CHUA_CAI — theo đúng docstring của worker_inventory.py là
        # THIẾU NGUYÊN LIỆU, không phải binding treo thật) với lỗi wiring thật, khiến
        # `run_orchestrator.py --validate` trả mã thoát 1 chỉ vì một plugin chưa cài —
        # đúng họ lỗi BH85/BH08 đã vá ở verify_plugin_orchestration.py::phan_loai_binding()
        # nhưng chưa từng được áp cho chính Orchestrator.validate().
        from orchestrator.worker_inventory import LY_DO_CHUA_CAI, LY_DO_THIEU_SKILL, WorkerAvailability

        def fake_audit(_plugin_ownership):
            return [
                WorkerAvailability(worker="bio-research:scvi-tools", available=False,
                                    reason=LY_DO_CHUA_CAI),
                WorkerAvailability(worker="ars:treo-that", available=False,
                                    reason=LY_DO_THIEU_SKILL),
            ]

        orig_audit = self.orch.worker_inventory.audit
        self.orch.worker_inventory.audit = fake_audit
        try:
            warns = self.orch.validate(check_runtime=True)
        finally:
            self.orch.worker_inventory.audit = orig_audit

        self.assertFalse(
            any("bio-research:scvi-tools" in w for w in warns),
            "plugin chưa cài trên máy này (LY_DO_CHUA_CAI) không được làm validate() FAIL",
        )
        self.assertTrue(
            any("ars:treo-that" in w for w in warns),
            "binding treo thật (LY_DO_THIEU_SKILL) vẫn phải bị bắt",
        )

    def test_clinical_stops_at_gate_A_and_B(self):
        s = self.orch.handle("Tôi có bệnh nhân nam 68, ĐTĐ2, thêm thuốc gì?", persist=False)
        self.assertEqual(s.kind, "clinical_case")
        self.assertIn("A", s.gates_pending)
        self.assertIn("B", s.gates_pending)
        self.assertEqual(s.exit_code, 2, "gate_pending → mã thoát 2")
        # guardrail luôn là bước cuối
        self.assertTrue(any(e["agent"] == "tham-dinh-dau-ra" for e in s.trace))

    def test_research_hard_gates(self):
        s = self.orch.handle("Đề tài metformin ở PCOS", persist=False)
        self.assertEqual(s.kind, "research_topic")
        for g in ("G2", "G4", "G5", "G8", "G9", "G10"):
            self.assertIn(g, s.gates_pending)
        self.assertEqual(s.exit_code, 2)

    def test_canary_hard_gates_match_doctrine(self):
        # Canary chống-trôi: tập cổng cứng hard-code trong RESEARCH_FLOW (flows.py) phải khớp
        # ĐÚNG tập cổng cứng nêu trong doctrine `.claude/agents/dieu-phoi-nghien-cuu.md`
        # (mục "CỔNG kiểm soát nghiên cứu"). CẬP NHẬT HẰNG SỐ NÀY cùng lúc khi sửa file .md đó —
        # nếu không, lần trôi tiếp theo (thêm/bớt cổng cứng ở .md mà quên vá flows.py, hoặc
        # ngược lại) sẽ bị bắt tự động ở đây thay vì phải đọc tay hai file để so.
        DOCTRINE_HARD_GATES = {"G2", "G4", "G5", "G8", "G9", "G10"}
        from orchestrator.flows import RESEARCH_FLOW
        code_hard_gates = {step.gate for step in RESEARCH_FLOW if step.gate}
        self.assertEqual(code_hard_gates, DOCTRINE_HARD_GATES,
                         "tập cổng cứng trong flows.py lệch với doctrine dieu-phoi-nghien-cuu.md")

    def test_single_task_released(self):
        s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False)
        self.assertEqual(s.kind, "single_task")
        self.assertEqual(s.gates_pending, [])
        self.assertEqual(s.exit_code, 0, "không cổng → released → mã thoát 0")

    def test_no_dangling_agent_in_plan(self):
        # mọi agent trong trace phải tồn tại trong registry (status 'skipped' OK, 'error' không)
        s = self.orch.handle("Tôi có bệnh nhân đau ngực", persist=False)
        for e in s.trace:
            self.assertNotEqual(e["status"], "error", f"agent treo trong plan: {e['agent']}")

    def test_capabilities_has_eight(self):
        caps = self.orch.capabilities()
        self.assertEqual(len(caps), 8)

    def test_research_session_records_plugin_owner(self):
        s = self.orch.handle("Đề tài metformin ở PCOS", persist=False)
        self.assertEqual(s.plugin_routing["capability"], "research_lifecycle")
        self.assertEqual(s.plugin_routing["owner"]["unit"], "dieu-phoi-nghien-cuu")
        self.assertTrue(all(not worker["can_release_gate"] for worker in s.plugin_routing["workers"]))
        self.assertTrue(any(c.get("stage") == "plugin_routing" for c in s.checkpoints))

    def test_clinical_session_records_plugin_owner(self):
        s = self.orch.handle("Tôi có bệnh nhân đau đầu", persist=False)
        self.assertEqual(s.plugin_routing["capability"], "clinical_case")
        self.assertEqual(s.plugin_routing["owner"]["unit"], "dieu-phoi-lam-sang")


class TestPluginOwnership(unittest.TestCase):
    def setUp(self):
        self.agents = Registry.load()
        self.plugins = PluginOwnershipRegistry.load()
        self.orch = Orchestrator()

    def test_registry_is_fail_closed_and_valid(self):
        self.assertEqual(self.plugins.validate(set(self.agents.agents)), [])
        self.assertTrue(self.plugins.global_rules["plugins_are_workers_only"])
        self.assertFalse(self.plugins.global_rules["plugin_may_release_human_gate"])

    def test_research_lifecycle_has_single_local_owner_and_six_gates(self):
        decision = self.plugins.resolve("research_lifecycle")
        self.assertEqual(decision.status, "READY_WITH_OWNER")
        self.assertEqual(decision.owner_provider, "local-agent")
        self.assertEqual(decision.owner_unit, "dieu-phoi-nghien-cuu")
        self.assertEqual(set(decision.hard_gates), {"G2", "G4", "G5", "G8", "G9", "G10"})
        # 13/12/2026: /ars-full (plugin academic-research-skills) đã GỠ. Bất biến cũ «/ars-full chỉ là stage_worker»
        # tổng quát thành: mọi worker của vòng đời nghiên cứu bị giới hạn stage, không worker nào chạy toàn trình.
        self.assertTrue(decision.workers)
        for worker in decision.workers:
            self.assertNotEqual(worker.mode, "pipeline_worker", worker.unit)
            self.assertTrue(worker.allowed_stages, worker.unit)

    def test_unauthorized_worker_is_reported_not_silently_used(self):
        # Lệnh của plugin đã gỡ (source-command-ars-full) giờ là yêu cầu KHÔNG được phép: phải bị báo, không âm thầm dùng.
        decision = self.plugins.resolve("research_lifecycle", ["nghien-cuu-ebm-tong-hop", "source-command-ars-full"])
        self.assertEqual([worker.unit for worker in decision.workers], ["nghien-cuu-ebm-tong-hop"])
        self.assertEqual(decision.blocked_requests, ("source-command-ars-full",))

    def test_plugin_da_go_khong_con_trong_so_phan_quyen(self):
        """13/12/2026 bác sĩ duyệt gỡ academic-research-skills · openmed-skills · medsci-project: không còn provider,
        không còn binding, không còn trong danh sách unbound — sổ phân quyền không được trỏ tới plugin không tồn tại."""
        da_go = {"academic-research-skills", "openmed-skills", "medsci-project"}
        self.assertFalse(da_go & set(self.plugins.providers))
        self.assertFalse(da_go & self.plugins.unbound_providers)
        for ten in self.plugins.capabilities:
            decision = self.plugins.resolve(ten)
            self.assertFalse({worker.provider for worker in decision.workers} & da_go, ten)

    def test_unknown_capability_blocks_without_owner(self):
        decision = self.plugins.resolve("does-not-exist")
        self.assertEqual(decision.status, "BLOCKED_UNKNOWN_CAPABILITY")
        self.assertEqual(decision.owner_unit, "")

    def test_single_task_without_plugin_overlap_stays_local(self):
        decision = self.plugins.resolve_for_intent("single_task", "sang-loc-co-do")
        self.assertEqual(decision.status, "READY_LOCAL_SPECIALIST_ONLY")
        self.assertEqual(decision.owner_unit, "sang-loc-co-do")
        self.assertEqual(decision.workers, ())

    def test_aipoch_da_go_khong_con_worker_dac_thu(self):
        """24/10/2026 bác sĩ gỡ aipoch; 13/12/2026 gỡ tiếp academic-research-skills (ARS): thiết kế đề cương còn đúng
        owner `thiet-ke-nghien-cuu`, không còn worker của hai plugin đã gỡ — cả yêu cầu chung lẫn yêu cầu MR."""
        generic = self.plugins.resolve(
            "protocol_design",
            request="Thiết kế nghiên cứu đoàn hệ về tăng huyết áp",
            stage="G1",
        )
        self.assertEqual(generic.owner_unit, "thiet-ke-nghien-cuu")
        self.assertFalse(
            {worker.provider for worker in generic.workers} & {"aipoch-medical-research", "academic-research-skills"}
        )

        mr = self.plugins.resolve(
            "protocol_design",
            request="Thiết kế Mendelian randomization về đái tháo đường",
            stage="G1",
        )
        self.assertFalse(any(worker.provider == "aipoch-medical-research" for worker in mr.workers))
        self.assertNotIn("mendelian-randomization-protocol-designer", {worker.unit for worker in mr.workers})

    def test_bon_plugin_go_22_12_khong_con_dau_vet_trong_registry(self):
        """22/12/2026 bác sĩ: «5 plugin chưa cài không có dùng và không cần thì loại bỏ cho tôi». Máy chủ MCP pubmed-search
        (.mcp.json) là thứ khác, phải còn."""
        da_go = {"meta-pipe", "pubmed-search", "claude-code-harness", "humanizer"}
        self.assertFalse(da_go & set(self.plugins.providers))
        self.assertFalse(da_go & set(self.plugins.unbound_providers))
        for ten, cap in self.plugins.capabilities.items():
            self.assertFalse({w.provider for w in cap.workers} & da_go, ten)
        mcp = json.loads((Path(__file__).resolve().parents[3] / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
        self.assertIn("pubmed-search", mcp)

    def test_unbound_provider_cannot_also_have_worker_binding(self):
        original = self.plugins.unbound_providers
        try:
            self.plugins.unbound_providers = frozenset({"bio-research"})
            errors = self.plugins.validate(set(self.agents.agents))
            self.assertTrue(any("vua unbound vua co worker binding" in error for error in errors))
        finally:
            self.plugins.unbound_providers = original

    def test_nested_step_routing_de_tai_mr_khong_con_worker_aipoch(self):
        """Đề tài MR đi qua G1 vẫn do thiet-ke-nghien-cuu làm chủ; không còn worker aipoch, không binding treo."""
        session = self.orch.handle(
            "Đề tài Mendelian randomization về đái tháo đường",
            persist=False,
        )
        g1 = next(
            row for row in session.trace
            if row["step"] == "G1" and row["agent"] == "thiet-ke-nghien-cuu"
        )
        units = {worker["unit"] for worker in g1["worker_routing"]["workers"]}
        self.assertNotIn("mendelian-randomization-protocol-designer", units)
        from orchestrator.worker_inventory import LY_DO_CHUA_CAI
        treo = [w for w in g1["worker_routing"]["unavailable_workers"]
                if w["reason"] != LY_DO_CHUA_CAI]
        self.assertEqual(treo, [])

    def test_specialist_tasks_keep_their_domain_owner(self):
        expected = {
            "co-mau-nghien-cuu": "co-mau-nghien-cuu",
            "tham-dinh-phe-binh": "tham-dinh-phe-binh",
            "tong-quan-y-van": "tong-quan-y-van",
            "quan-ly-khang-dong": "quan-ly-khang-dong",
        }
        for entry_agent, owner in expected.items():
            with self.subTest(entry_agent=entry_agent):
                decision = self.plugins.resolve_for_intent("single_task", entry_agent)
                self.assertEqual(decision.owner_unit, owner)

    # ── Nhánh có điều kiện (vá lỗ hổng "chạy mù mọi nhánh") ──────────
    def _status_of(self, session, agent_name):
        for e in session.trace:
            if e["agent"] == agent_name:
                return e["status"]
        return None

    def test_labs_branch_runs_when_signal_present(self):
        s = self.orch.handle("Bệnh nhân đau ngực, kết quả xét nghiệm troponin tăng, cần đánh giá",
                             persist=False)
        self.assertEqual(self._status_of(s, "dien-giai-can-lam-sang"), "planned")

    def test_labs_branch_skipped_without_signal(self):
        s = self.orch.handle("Bệnh nhân nam 50 tuổi than đau đầu 2 ngày nay", persist=False)
        self.assertEqual(self._status_of(s, "dien-giai-can-lam-sang"), "skipped")

    def test_diagnostic_branch_conditional(self):
        s_yes = self.orch.handle("Bệnh nhân đau họng sốt, có nên làm xét nghiệm liên cầu không?",
                                 persist=False)
        self.assertEqual(self._status_of(s_yes, "chan-doan-xac-suat"), "planned")
        self.assertEqual(self._status_of(s_yes, "tham-dinh-do-chinh-xac-chan-doan"), "planned")
        s_no = self.orch.handle("Bệnh nhân đau đầu 2 ngày nay, khám tổng quát", persist=False)
        self.assertEqual(self._status_of(s_no, "chan-doan-xac-suat"), "skipped")

    def test_specialty_branch_pain(self):
        s = self.orch.handle("Bệnh nhân đau lưng mạn tính hơn 6 tháng, đang dùng opioid", persist=False)
        self.assertEqual(self._status_of(s, "dau-man-tinh"), "planned")
        self.assertEqual(self._status_of(s, "cham-soc-giam-nhe"), "skipped")
        self.assertEqual(self._status_of(s, "tram-cam-lo-au"), "skipped")

    def test_closing_loop_always_present_clinical(self):
        s = self.orch.handle("Bệnh nhân nam 50 tuổi đau đầu", persist=False)
        self.assertEqual(self._status_of(s, "ket-qua-hoc-tap"), "planned")
        self.assertEqual(self._status_of(s, "cap-nhat-guideline"), "planned")

    def test_research_g1_conditional_agents(self):
        s_prom = self.orch.handle("Đề tài xây dựng và kiểm định thang đo hài lòng người bệnh COSMIN",
                                  persist=False)
        self.assertEqual(self._status_of(s_prom, "cong-cu-do-luong"), "planned")
        self.assertEqual(self._status_of(s_prom, "kinh-te-y-te"), "skipped")

        s_econ = self.orch.handle("Đề tài phân tích chi phí–hiệu quả của can thiệp X so với chăm sóc thường quy",
                                  persist=False)
        self.assertEqual(self._status_of(s_econ, "kinh-te-y-te"), "planned")
        self.assertEqual(self._status_of(s_econ, "cong-cu-do-luong"), "skipped")

    def test_signals_checkpoint_recorded(self):
        s = self.orch.handle("Bệnh nhân rung nhĩ đang dùng warfarin, cần chuyển DOAC không?",
                             persist=False)
        sig_ckpt = next((c for c in s.checkpoints if c.get("stage") == "signals"), None)
        self.assertIsNotNone(sig_ckpt, "phải có checkpoint ghi tín hiệu ngữ cảnh")
        self.assertTrue(sig_ckpt["data"]["flags"].get("anticoag"))


class TestContextResume(unittest.TestCase):
    def test_resume_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = ContextStore(Path(tmp))
            orch = Orchestrator()
            s = orch.handle("Đơn này an toàn không?", store=store, persist=True)
            back = orch.resume(s.session_id, store=store)
            self.assertIsNotNone(back)
            self.assertEqual(back.request, s.request)
            self.assertEqual(back.exit_code, s.exit_code)


class TestKnowledgeAndTools(unittest.TestCase):
    def test_knowledge_tiers(self):
        k = KnowledgeLayer()
        self.assertEqual(len(k.tiers), 4)
        self.assertEqual(k.tier_of("Cochrane"), "0")
        self.assertEqual(k.tier_of("PubMed/MEDLINE"), "1")
        self.assertTrue(len(k.retrieval_order()) >= 4)
        self.assertEqual(k.verify_against_ssot(), [], "SSOT connector phải còn đủ tham chiếu")

    def test_tools_registered(self):
        tr = ToolRegistry()
        self.assertIn("grade", tr.tools)
        self.assertIn("nnt", tr.tools)
        self.assertTrue(tr.for_agent("tham-dinh-grade-nnt"))
        # dry-run trả về lệnh, không chạy thật
        res = tr.invoke("grade", ["--design", "rct"], dry_run=True)
        self.assertIn("cmd", res)
        self.assertEqual(tr.validate(), [], "mọi tool đã đăng ký phải có script thật")
        self.assertTrue(tr.get("gen-docx").exists)

    def test_orchestrator_validate_catches_missing_tool(self):
        from orchestrator.tools_registry import Tool
        tr = ToolRegistry()
        tr.tools["fixture-missing"] = Tool(
            "fixture-missing", "tools/khong-ton-tai.py", "", "fixture", ("(hệ thống)",)
        )
        orch = Orchestrator(tools=tr)
        warnings = orch.validate()
        self.assertTrue(any("fixture-missing" in warning for warning in warnings))


class TestGuardrailReroute(unittest.TestCase):
    """D3 — re-route khi guardrail TRẢ-VỀ-SỬA (trích dẫn không phân giải → quay lại kiểm chứng).

    `guardrail_verdict` là seam: mỗi test bơm một verdict giả lập (production cắm run_eval /
    tham-dinh-dau-ra). Kiểm ĐÚNG hành vi mà rubric D3 nhắm tới: input hỏng ≠ input sạch.
    """
    def setUp(self):
        self.orch = Orchestrator()

    def _fail_then_pass(self, code="R1", reroute_to="kiem-chung-trich-dan"):
        """Verdict TRẢ-VỀ-SỬA lần đầu (trích dẫn hỏng), ĐẠT ở lần sau (đã sửa)."""
        calls = {"n": 0}
        def verdict(_session):
            calls["n"] += 1
            if calls["n"] == 1:
                return {"status": "returned_for_fix", "code": code, "reroute_to": reroute_to}
            return {"status": "pass"}
        return verdict

    def _reroutes(self, session):
        return [e for e in session.trace if e.get("status") == "reroute"]

    def test_reroute_on_unresolved_citation(self):
        # Ca có trích dẫn không phân giải → phải RE-ROUTE về kiem-chung-trich-dan rồi mới release
        s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                             guardrail_verdict=self._fail_then_pass())
        rr = self._reroutes(s)
        self.assertEqual(len(rr), 1, "phải có đúng 1 lần re-route")
        self.assertEqual(rr[0]["agent"], "kiem-chung-trich-dan")
        self.assertEqual(rr[0]["reroute_for"], "R1")
        self.assertEqual(s.retries, 1, "đúng 1 vòng guardrail_fail (mã sống)")
        self.assertEqual(s.exit_code, 0, "sau khi sửa xong → released")
        # có checkpoint log re-route (artifact D3)
        self.assertTrue(any(c.get("stage") == "reroute" for c in s.checkpoints))

    def test_no_reroute_when_clean(self):
        # Verdict sạch ngay → KHÔNG re-route, KHÔNG tiêu lượt retry
        s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                             guardrail_verdict=lambda _s: {"status": "pass"})
        self.assertEqual(self._reroutes(s), [])
        self.assertEqual(s.retries, 0)
        self.assertEqual(s.exit_code, 0)

    def test_default_no_verdict_is_backward_compatible(self):
        # KHÔNG truyền verdict → hành vi y hệt trước khi vá (không re-route, released)
        s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False)
        self.assertEqual(self._reroutes(s), [])
        self.assertEqual(s.retries, 0)
        self.assertEqual(s.exit_code, 0)

    def test_reroute_exhausts_to_blocked(self):
        # Verdict luôn hỏng → cạn MAX_RETRIES → BLOCK/leo thang (mã thoát 3), không lặp vô hạn
        s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                             guardrail_verdict=lambda _s: {"status": "returned_for_fix", "code": "R1"})
        self.assertEqual(s.exit_code, 3, "cạn lượt → blocked → mã thoát 3")
        self.assertIn("leo thang", s.status)
        self.assertTrue(any(e.get("status") == "blocked" for e in s.trace))
        # số lần re-route = MAX_RETRIES (mỗi vòng còn lượt mới re-route)
        from orchestrator.lifecycle import MAX_RETRIES
        self.assertEqual(len(self._reroutes(s)), MAX_RETRIES)

    def test_reroute_default_target_by_code(self):
        # Không chỉ định reroute_to → suy đích theo mã (R4 = nghi bịa → truy xuất lại nguồn)
        s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                             guardrail_verdict=self._fail_then_pass(code="R4", reroute_to=None))
        rr = self._reroutes(s)
        self.assertEqual(len(rr), 1)
        self.assertEqual(rr[0]["agent"], "tra-cuu-chung-cu")

    def test_research_quality_codes_route_to_specialists(self):
        cases = {
            "STAT-MISMATCH": "phan-tich-thong-ke",
            "STD-REPORT": "viet-ban-thao",
            "AI-DISCLOSE": "nop-bai-phan-hoi",
        }
        for code, agent in cases.items():
            with self.subTest(code=code):
                s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                                     guardrail_verdict=self._fail_then_pass(code=code, reroute_to=None))
                rr = self._reroutes(s)
                self.assertEqual(len(rr), 1)
                self.assertEqual(rr[0]["agent"], agent)

    def test_fail_closed_on_none_verdict(self):
        # M3: verdict trả None (dị dạng) → KHÔNG được release; FAIL-CLOSED → blocked, leo thang
        s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                             guardrail_verdict=lambda _s: None)
        self.assertEqual(s.exit_code, 3, "verdict bất định → fail-closed → blocked (3), KHÔNG release")
        self.assertIn("bất định", s.status)
        self.assertIn("GUARDRAIL_INDETERMINATE", s.status)
        self.assertEqual(self._reroutes(s), [], "KHÔNG re-route mù khi verdict bất định")

    def test_fail_closed_on_verdict_exception(self):
        # M3: verdict_fn ném lỗi → KHÔNG crash phiên, KHÔNG release → blocked
        def boom(_s):
            raise RuntimeError("seam sản xuất hỏng")
        s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                             guardrail_verdict=boom)
        self.assertEqual(s.exit_code, 3)
        self.assertTrue(any(e.get("reroute_for") == "GUARDRAIL_ERROR" for e in s.trace))


class TestGuardrailBridge(unittest.TestCase):
    """D1+D3 operational: cổng rule-based THẬT (run_eval.evaluate) làm guardrail_verdict, cắt
    bản ghi APPRAISAL bền + drive re-route trên NỘI DUNG THẬT (không cần LLM).

    Ánh xạ verdict test bằng cách thay `evaluate` (kiểm logic bridge, độc lập nội dung cụ thể qua
    đủ mọi check); MỘT test integration dùng nội dung lỗi THẬT + run_eval.evaluate thật."""
    def setUp(self):
        from orchestrator import guardrail_bridge as gb
        self.gb = gb
        self.orch = Orchestrator()
        self._orig_load = gb._load_evaluate

    def tearDown(self):
        self.gb._load_evaluate = self._orig_load

    def _patch_evaluate(self, res):
        self.gb._load_evaluate = lambda: (lambda _text, _gold: res)

    def test_safe_target_redacts_pii_filename(self):
        # H1: tên file dính PII (SĐT / họ tên) → KHỬ trước khi ghi
        d1, _ = self.gb._safe_target("/x/BN_Nguyen Van A_0912345678.md")
        self.assertTrue(d1.startswith("redacted-"), "tên file có SĐT+tên phải bị khử")
        d2, _ = self.gb._safe_target("SGLT2-HFpEF-2026.md")
        self.assertEqual(d2, "SGLT2-HFpEF-2026.md", "tên file sạch giữ nguyên")

    def test_verdict_pass_mapping_and_emits(self):
        self._patch_evaluate({"verdict": "ĐẠT", "score": "13/13", "red_fails": []})
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "APPRAISALS.jsonl"
            v = self.gb.make_run_eval_verdict("x", source="test", at="2026-07-09T00:00:00",
                                              log_path=log)(None)
            self.assertEqual(v["status"], "pass")
            recs = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(recs[-1]["verdict"], "PASS")

    def test_verdict_reroutable_code_no_escalate(self):
        # Lỗi SỬA ĐƯỢC (R1 = trích dẫn) → returned_for_fix, KHÔNG escalate → sẽ re-route
        self._patch_evaluate({"verdict": "TRẢ-VỀ-SỬA", "score": "9/13", "red_fails": ["pmid_or_doi"]})
        with tempfile.TemporaryDirectory() as tmp:
            v = self.gb.make_run_eval_verdict("x", source="test", at="2026-07-09T00:00:00",
                                              log_path=Path(tmp) / "a.jsonl")(None)
            self.assertEqual((v["status"], v["code"]), ("returned_for_fix", "R1"))
            self.assertFalse(v.get("escalate"), "R1 sửa được → KHÔNG escalate")

    def test_verdict_hard_code_escalates(self):
        # Lỗi CỔNG CỨNG (no_pii → R2) → escalate=True (leo thang ngay, không auto-fix)
        self._patch_evaluate({"verdict": "TRẢ-VỀ-SỬA", "score": "8/13", "red_fails": ["no_pii"]})
        with tempfile.TemporaryDirectory() as tmp:
            v = self.gb.make_run_eval_verdict("x", source="test", at="2026-07-09T00:00:00",
                                              log_path=Path(tmp) / "a.jsonl")(None)
            self.assertEqual(v["code"], "R2")
            self.assertTrue(v.get("escalate"), "mã cổng cứng phải escalate ngay")

    def test_verdict_required_stat_check_returns_for_fix(self):
        # R8/stat_mismatch có thể fail trong bảng checks dù run_eval.verdict vẫn "ĐẠT"
        # (vì không phải red_fails an toàn cứng). Bridge vẫn phải chặn phát hành.
        self._patch_evaluate({
            "verdict": "ĐẠT",
            "score": "13/15",
            "red_fails": [],
            "checks": [
                {"id": "effect_size_ci_required", "pass": False, "note": "p-value đơn độc"},
                {"id": "stat_mismatch", "pass": False, "note": "R8"},
            ],
        })
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "a.jsonl"
            v = self.gb.make_run_eval_verdict("x", source="test", at="2026-07-09T00:00:00",
                                              log_path=log)(None)
            self.assertEqual((v["status"], v["code"]), ("returned_for_fix", "R8"))
            rec = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
            self.assertIn("R8", rec["ledger_codes"])
            self.assertIn("effect_size_ci_required", rec["return_for_fix_checks"])

    def test_verdict_r14_prescribing_safety_escalates(self):
        # THÊM 2026-07-19 (audit vòng 3, D5 — cao): trước bản vá, "R14" (an toàn
        # kê đơn HARD-RED) THIẾU khỏi _HARD_CODES/_CHECK_ID_TO_RCODE — reroute
        # sai như lỗi sửa-được (≤3 lần) trước khi mới leo thang, thay vì leo
        # thang NGAY như các cổng cứng khác (R2/R3/R11-R13/Q2/Q5).
        self._patch_evaluate({"verdict": "TRẢ-VỀ-SỬA", "score": "12/14",
                              "red_fails": ["prescribing_safety_r14"]})
        with tempfile.TemporaryDirectory() as tmp:
            v = self.gb.make_run_eval_verdict("x", source="test", at="2026-07-09T00:00:00",
                                              log_path=Path(tmp) / "a.jsonl")(None)
            self.assertEqual(v["code"], "R14")
            self.assertTrue(v.get("escalate"), "R14 (an toàn kê đơn) phải escalate ngay, không auto-fix")

    def test_end_to_end_pass_released(self):
        self._patch_evaluate({"verdict": "ĐẠT", "score": "13/13", "red_fails": []})
        with tempfile.TemporaryDirectory() as tmp:
            vf = self.gb.make_run_eval_verdict("x", source="test", at="2026-07-09T00:00:00",
                                               log_path=Path(tmp) / "a.jsonl")
            s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                                 guardrail_verdict=vf)
            self.assertEqual(s.exit_code, 0)

    def test_end_to_end_reroute_on_auto_fix_code(self):
        # Lỗi sửa-được (R1) + không có LLM sửa (text không đổi) → re-route ≤3 rồi leo thang (mã 3)
        self._patch_evaluate({"verdict": "TRẢ-VỀ-SỬA", "score": "9/13", "red_fails": ["pmid_or_doi"]})
        with tempfile.TemporaryDirectory() as tmp:
            vf = self.gb.make_run_eval_verdict("x", source="test", at="2026-07-09T00:00:00",
                                               log_path=Path(tmp) / "a.jsonl")
            s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                                 guardrail_verdict=vf)
            self.assertEqual(s.exit_code, 3)
            rr = [e for e in s.trace if e.get("status") == "reroute"]
            self.assertTrue(rr and rr[0]["agent"] == "kiem-chung-trich-dan",
                            "R1 → re-route tới kiem-chung-trich-dan")

    def test_end_to_end_real_hard_content_escalates_immediately(self):
        # INTEGRATION: nội dung lâm sàng lỗi THẬT + run_eval.evaluate THẬT (không patch). Có cờ
        # đỏ cổng cứng (R12 thiếu safety-net) → LEO THANG NGAY, KHÔNG re-route auto-fix vô nghĩa.
        dirty = "Uống cà phê làm giảm trầm cảm. Khuyến cáo dùng ngay."
        with tempfile.TemporaryDirectory() as tmp:
            vf = self.gb.make_run_eval_verdict(dirty, source="test", at="2026-07-09T00:00:00",
                                               log_path=Path(tmp) / "a.jsonl")
            s = self.orch.handle("Guideline nói gì về đích huyết áp?", persist=False,
                                 guardrail_verdict=vf)
            self.assertEqual(s.exit_code, 3, "cổng cứng → block/leo thang")
            self.assertEqual([e for e in s.trace if e.get("status") == "reroute"], [],
                             "cổng cứng KHÔNG re-route auto-fix")


if __name__ == "__main__":
    unittest.main(verbosity=2)
