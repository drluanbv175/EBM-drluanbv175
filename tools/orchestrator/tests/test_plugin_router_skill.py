#!/usr/bin/env python3
"""Hồi quy cho skill nhạc trưởng ChatGPT/Codex."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ROUTER = ROOT / "sync/skills/plugin-router-chatgpt"


def load_router_module():
    path = ROUTER / "scripts/route_skill.py"
    spec = importlib.util.spec_from_file_location("_router_skill_test", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def load_catalog_module():
    path = ROUTER / "scripts/build_catalog.py"
    module_name = "_router_catalog_test"
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class TestPluginRouterSkill(unittest.TestCase):
    def test_router_source_is_complete(self):
        for relative in (
            "SKILL.md",
            "agents/openai.yaml",
            "references/governance.md",
            "references/plugin-catalog.md",
            "references/plugin-catalog.json",
            "scripts/build_catalog.py",
            "scripts/route_skill.py",
        ):
            self.assertTrue((ROUTER / relative).is_file(), f"thiếu {relative}")

    def test_catalog_has_all_plugin_families(self):
        """13/12/2026 gỡ ARS/openmed/medsci (bác sĩ duyệt) còn 4 plugin · 50 skill hợp lệ — ngưỡng đoán cũ «≥ 100 skill»
        thay bằng bất biến cấu trúc: catalog phủ ĐÚNG PLUGIN_IDS, mỗi plugin ≥ 1 skill, không skill ngoài PLUGIN_IDS."""
        data = json.loads((ROUTER / "references/plugin-catalog.json").read_text(encoding="utf-8"))
        khai = set(load_catalog_module().PLUGIN_IDS)
        self.assertEqual(len(data["plugins"]), len(khai))
        self.assertEqual({plugin["plugin_id"] for plugin in data["plugins"]}, khai)
        dem: dict[str, int] = {}
        for skill in data["skills"]:
            dem[skill["plugin_id"]] = dem.get(skill["plugin_id"], 0) + 1
        self.assertEqual(set(dem), khai)
        self.assertTrue(all(dem[plugin_id] >= 1 for plugin_id in khai))
        for da_go in ("academic-research-skills@academic-research-skills", "openmed-skills@openmed-skills",
                      "medsci-project@medsci-skills", "humanizer@humanizer", "meta-pipe@meta-pipe",
                      "pubmed-search@pubmed-search", "claude-code-harness@claude-code-harness-marketplace"):
            self.assertNotIn(da_go, khai)

    def test_mendelian_request_khong_con_tro_toi_aipoch_da_go(self):
        """24/10/2026 bác sĩ gỡ aipoch: catalog không còn plugin đó, router không được xếp nó lên."""
        module = load_router_module()
        data = json.loads((ROUTER / "references/plugin-catalog.json").read_text(encoding="utf-8"))
        ranked = module.rank(
            "Thiết kế nghiên cứu Mendelian randomization về đái tháo đường",
            data,
            5,
        )
        self.assertFalse(any(r["plugin"] == "aipoch-medical-research" for r in ranked))
        self.assertNotIn("aipoch-medical-research", {p.get("id", p.get("name", "")) if isinstance(p, dict) else p
                                                       for p in data["plugins"]})

    def test_catalog_reads_claude_code_cache(self):
        """05/09/2026 (tầng ba) → 19/11/2026 (nguồn DUY NHẤT, hai tầng Codex đã gỡ): đọc thẳng cache Claude Code.
        Trước 05/09 hai tầng Codex đều RuntimeError trên máy không có Codex nên build_catalog.py không tự làm mới được, và
        catalog bị lệch thật (đo được: academic-research-skills 17→4,
        pubmed-search 31→10 — hai lần cắt tỉa thật chưa từng tới catalog)."""
        module = load_catalog_module()
        # Bộ thật RỖNG từ 22/12/2026 ⇒ dùng bộ giả hai plugin, nếu không phép thử này xanh rỗng.
        module.PLUGIN_IDS = ("mau-a@kho-a", "mau-b@kho-b")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            installed_path = root / "installed_plugins.json"
            cache_root = root / "claude-cache"
            payload = {"version": 1, "plugins": {}}
            for plugin_id in module.PLUGIN_IDS:
                name, marketplace = plugin_id.split("@", 1)
                version = "9.9.9"
                install_path = cache_root / marketplace / name / version
                install_path.mkdir(parents=True)
                (install_path / "SKILL.md").write_text(
                    f"---\nname: {name}-mau\ndescription: mau\n---\n", encoding="utf-8"
                )
                payload["plugins"][plugin_id] = [
                    {"scope": "user", "installPath": str(install_path), "version": version}
                ]
            installed_path.write_text(json.dumps(payload), encoding="utf-8")

            records = module.read_claude_code_cache_plugins(installed_path)

            # PHẢI kiểm is_dir() TRONG khi thư mục tạm còn sống — kiểm sau khi
            # TemporaryDirectory đã dọn sẽ luôn False bất kể hàm đúng hay sai.
            self.assertTrue(all(record.source_path.is_dir() for record in records))

        self.assertEqual({record.plugin_id for record in records}, set(module.PLUGIN_IDS))
        self.assertEqual(len(records), len(module.PLUGIN_IDS))

    def test_khong_khai_plugin_nao_thi_khong_can_cache(self):
        """22/12/2026: bộ rỗng ⇒ không đọc installed_plugins.json (máy vắng cache vẫn dựng được catalog rỗng, mã 0);
        có khai mà cache vắng thì vẫn phải lỗi."""
        module = load_catalog_module()

        def cam_doc(installed_path=None):
            raise RuntimeError("không được đọc cache khi không khai plugin")

        module.read_claude_code_cache_plugins = cam_doc
        module.PLUGIN_IDS = ()
        self.assertEqual(module.load_plugin_records(), [])
        module.PLUGIN_IDS = ("mau-a@kho-a",)
        with self.assertRaises(RuntimeError):
            module.load_plugin_records()


if __name__ == "__main__":
    unittest.main()
