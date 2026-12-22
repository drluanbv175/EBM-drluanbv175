#!/usr/bin/env python3
"""Kiem fail-closed quyen so huu giua agent, runtime va plugin worker."""

from __future__ import annotations

import argparse
import ast
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

# Windows: stdout mặc định cp1252 giết print() tiếng Việt — ép UTF-8 (chốt BH55/R4)
import sys as _sys_r4
for _s_r4 in (_sys_r4.stdout, _sys_r4.stderr):
    try:
        _s_r4.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from orchestrator import duong_that  # noqa: E402
from orchestrator.flows import RESEARCH_FLOW  # noqa: E402
from orchestrator.plugin_ownership import PluginOwnershipRegistry  # noqa: E402
from orchestrator.registry import Registry  # noqa: E402
from orchestrator.tools_registry import ToolRegistry  # noqa: E402
from orchestrator.worker_inventory import (  # noqa: E402
    LY_DO_CHUA_CAI,
    WorkerAvailability,
    WorkerInventory,
)

CONTRACT_MARKER = "_PLUGIN-ROUTING-CONTRACT.md"
REGISTRY_MARKER = "plugin_ownership_registry.json"
CANONICAL_GATES = {"G2", "G4", "G5", "G8", "G9", "G10"}
ROUTER_SOURCE = ROOT / "sync/skills/plugin-router-chatgpt"


def loi_catalog_router(khai: set[str] | None, catalog: dict) -> list[str]:
    """Đối chiếu catalog router với bộ PLUGIN_IDS đã đọc được.

    ``None`` = KHÔNG ĐỌC ĐƯỢC khai báo ⇒ lỗi. Bộ RỖNG là khai báo hợp lệ từ 22/12/2026 (bốn plugin cuối đã gỡ theo bác sĩ);
    khi đó catalog phải rỗng đúng như vậy."""
    if khai is None:
        return ["catalog router: khong doc duoc PLUGIN_IDS cua build_catalog.py"]
    co = {str(item.get("plugin_id")) for item in catalog.get("plugins", [])}
    dem: dict[str, int] = {}
    for skill in catalog.get("skills", []):
        dem[str(skill.get("plugin_id"))] = dem.get(str(skill.get("plugin_id")), 0) + 1
    loi: list[str] = []
    if co != khai:
        loi.append(f"catalog router lech PLUGIN_IDS: thieu {sorted(khai - co)} · thua {sorted(co - khai)}")
    rong = sorted(pid for pid in khai if dem.get(pid, 0) == 0)
    if rong:
        loi.append(f"catalog router bat thuong: plugin khong co skill nao: {rong}")
    la = sorted(pid for pid in dem if pid not in khai)
    if la:
        loi.append(f"catalog router bat thuong: skill thuoc plugin ngoai PLUGIN_IDS: {la}")
    return loi


def _plugin_ids_router(build_catalog: Path) -> set[str] | None:
    """Đọc hằng `PLUGIN_IDS` của build_catalog.py bằng ast (không chạy mã); không đọc được ⇒ None."""
    try:
        cay = ast.parse(build_catalog.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return None
    for nut in cay.body:
        if isinstance(nut, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PLUGIN_IDS" for t in nut.targets):
            try:
                gia_tri = ast.literal_eval(nut.value)
            except ValueError:
                return None
            return {str(x) for x in gia_tri}
    return None
ROUTER_ZIP = ROOT / "CHATGPT_SKILLS/dist/plugin-router-chatgpt.zip"
ROUTER_ZIP_REL = "CHATGPT_SKILLS/dist/plugin-router-chatgpt.zip"


def cac_goc_worktree_git(root: Path) -> list[Path]:
    """Danh sách đường dẫn GỐC của MỌI git worktree thuộc CÙNG repo với `root`
    (kể cả chính `root`) — dùng `git worktree list --porcelain` để không phụ
    thuộc định dạng in-cho-người-đọc của `git worktree list` thường.

    VÌ SAO CÓ (12/09/2026): symlink runtime máy-toàn-cục
    (`~/.claude/skills/plugin-router-chatgpt`) và gói ZIP build cục bộ
    (`CHATGPT_SKILLS/dist/...zip`, gitignored) thuộc về ĐÚNG MỘT nơi vật lý
    trên đĩa — nơi bác sĩ thật sự làm việc hằng ngày. Khi công cụ này chạy từ
    một `git worktree add` PHỤ (một checkout KHÁC của CÙNG repo, ví dụ phiên
    làm việc tạm thời), `ROOT` tính theo `__file__` trỏ vào worktree phụ đó —
    khác hẳn nơi symlink/ZIP thật đang trỏ tới — nên so sánh path TUYỆT ĐỐI
    với `ROOT` báo lỗi giả dù cấu hình máy hoàn toàn đúng.

    Trả về `[root]` khi lệnh git thất bại (không phải repo git, hoặc `git`
    không có trong PATH) — an toàn: một repo bình thường (một checkout duy
    nhất, không dùng worktree) vẫn cho đúng kết quả như trước khi có hàm này."""
    try:
        ra = subprocess.run(
            ["git", "worktree", "list", "--porcelain"],
            cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10, check=True,
        )
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return [root]
    goc = [
        Path(dong[len("worktree "):])
        for dong in ra.stdout.splitlines()
        if dong.startswith("worktree ")
    ]
    # B1 (24/11/2026): `.git` dời ra `~/.ebm-git/<tên>.git` ⇒ git in DÒNG ĐẦU là chính thư mục `.git` bên ngoài
    # (git suy cây chính bằng cách bỏ đuôi `/.git` của common dir). Cây làm việc chính thật khai ở `ebm.cayChinh`.
    if goc and not (goc[0] / ".git").exists():
        chinh = _cay_chinh_khai_bao(root)
        if chinh is not None:
            goc[0] = chinh
    return goc or [root]


def _cay_chinh_khai_bao(root: Path) -> Path | None:
    """Cây làm việc chính khai trong config `ebm.cayChinh` (chỉ có khi `.git` đã dời ra ngoài cây); không có ⇒ None."""
    try:
        r = subprocess.run(["git", "config", "--get", "ebm.cayChinh"], cwd=root, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    cay = Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None
    return cay if cay is not None and cay.is_dir() else None


def kiem_router_runtime_va_zip(
    root: Path,
    router_zip: Path,
    router_zip_rel: str,
    goc_worktree: list[Path],
    thu_muc_runtime: tuple[Path, ...] | None = None,
) -> tuple[list[str], list[str]]:
    """Kiểm HAI thứ máy-toàn-cục của router ChatGPT: symlink runtime
    (`~/.claude/skills/plugin-router-chatgpt`) và gói
    ZIP phân phối (`CHATGPT_SKILLS/dist/plugin-router-chatgpt.zip`, gitignored).
    Tách khỏi `verify()` để test được ĐỘC LẬP, không cần dựng toàn bộ registry
    agent/plugin của repo — chỉ cần một `root` + danh sách `goc_worktree` giả.

    Trả về `(errors, worktree_phu)`. `errors` là lỗi cấu hình THẬT (symlink
    trỏ ra ngoài MỌI worktree của repo, hoặc gói ZIP vắng mặt ở MỌI nơi).
    `worktree_phu` là quan sát KHÔNG PHẢI lỗi — riêng gói ZIP vì nó là artifact
    cục bộ (gitignored) nên không nhân bản được sang worktree phụ; xem
    `cac_goc_worktree_git` để biết vì sao đây là bẫy KHÁC với «bản sao trần»
    (BH82) dù triệu chứng bề ngoài giống nhau."""
    if thu_muc_runtime is None:
        from thu_muc_claude import thu_muc_cau_hinh
        thu_muc_runtime = (thu_muc_cau_hinh() / "skills",)

    errors: list[str] = []
    worktree_phu: list[str] = []

    nguon_router_hop_le = {
        (goc / "sync/skills/plugin-router-chatgpt").resolve() for goc in goc_worktree
    }
    for runtime in thu_muc_runtime:
        target = runtime / "plugin-router-chatgpt"
        if not target.exists():
            errors.append(f"router runtime khong ton tai/liên ket gay: {target}")
        elif target.resolve() not in nguon_router_hop_le:
            errors.append(f"router runtime tro sai nguon: {target} -> {target.resolve()}")

    if not router_zip.is_file():
        # Gói ZIP là artifact CỤC BỘ (gitignored, tự sinh bằng
        # scripts/build_catalog.py) — KHÔNG đi qua git nên không được nhân
        # bản sang worktree phụ. Nếu một worktree KHÁC của CÙNG repo đã build
        # hợp lệ, đây không phải lỗi cấu hình router, chỉ là worktree NÀY
        # chưa từng build tại chỗ — ghi thông tin thay vì FAIL.
        da_build_o_worktree_khac = any(
            (goc / router_zip_rel).is_file() for goc in goc_worktree if goc != root
        )
        if da_build_o_worktree_khac:
            worktree_phu.append(
                f"gói ZIP router chưa build ở worktree này (đã có ở worktree "
                f"khác của cùng repo): {router_zip_rel}")
        else:
            errors.append(f"thieu goi router ChatGPT: {router_zip.relative_to(root)}")

    return errors, worktree_phu


def _hien_thi(path: Path) -> str:
    """Đường dẫn ngắn để in — tương đối ROOT nếu trong cây, tuyệt đối nếu là
    sibling (medical-ebm-automation qua duong_that() có thể nằm ngoài ROOT)."""
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _contains(path: Path, markers: tuple[str, ...]) -> list[str]:
    if not path.exists():
        return [f"thieu file {_hien_thi(path)}"]
    text = path.read_text(encoding="utf-8", errors="ignore")
    return [
        f"{_hien_thi(path)} thieu marker {marker}"
        for marker in markers
        if marker not in text
    ]


def ban_sao_tran() -> bool:
    """True CHỈ khi bản sao git trần — định nghĩa DUY NHẤT ở tools/ban_sao_tran.py.

    SỬA 28/08 vòng 4 (bình duyệt đối kháng bắt được): bản đầu chỉ kiểm MỘT gốc
    (medical-ebm-automation/) — trên máy thật còn EBM-Dashboards/EBM_MASTER mà
    thiếu riêng repo y khoa (sự cố OneDrive đã gặp), hook lặng lẽ PASS = fail-open.
    Nay đòi cả BA gốc vắng mặt, cùng ngữ nghĩa với bộ chốt bài học/conftest."""
    import importlib.util
    duong = Path(__file__).resolve().parent / "ban_sao_tran.py"
    spec = importlib.util.spec_from_file_location("_bst_plugin_orch", duong)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ban_sao_git_tran(ROOT)


def loi_ngoai_pham_vi_tran(error: str) -> bool:
    """Lỗi CHỈ vì nguyên liệu nằm trong repo y khoa (đường dẫn/binding trỏ sang đó)."""
    return ("medical-ebm-automation" in error
            or error.startswith("thieu production tool binding"))


def phan_loai_binding(item: WorkerAvailability) -> str:
    """'dat' | 'chua_cai' | 'loi' — tách «thiếu nguyên liệu» khỏi «binding treo» (BH08/BH85).

    Plugin không cài trên máy NÀY là chuyện sổ khai sync/plugin-manifest.json (can_o_may)
    đã dự liệu và lane ⑤ của dong_bo_tat_ca đối chiếu; cổng này KHÔNG đoán lại ý định
    máy, chỉ ghi ⚪ có khai báo. Provider có mặt mà thiếu đúng skill đã khai mới là lỗi.
    """
    if item.available:
        return "dat"
    if item.reason == LY_DO_CHUA_CAI:
        return "chua_cai"
    return "loi"


def verify() -> dict[str, Any]:
    errors: list[str] = []
    checks: list[str] = []
    worktree_phu: list[str] = []

    agents = Registry.load()
    plugins = PluginOwnershipRegistry.load()
    errors.extend(plugins.validate(set(agents.agents)))
    if not errors:
        checks.append("registry schema + owner/provider + runtime")

    research = plugins.resolve("research_lifecycle")
    if research.owner_unit != "dieu-phoi-nghien-cuu":
        errors.append("research_lifecycle khong do dieu-phoi-nghien-cuu so huu")
    if set(research.hard_gates) != CANONICAL_GATES:
        errors.append("research_lifecycle khong du 6 cong cung canonical")
    # 13/12/2026: plugin academic-research-skills (/ars-full) đã GỠ khỏi hệ (bác sĩ: «Đồng ý bỏ cả ba và xoá sạch…»).
    # Bất biến cũ «/ars-full chỉ là stage_worker» tổng quát thành: KHÔNG worker nào của vòng đời nghiên cứu được chạy
    # toàn trình (pipeline_worker) hay không giới hạn stage — chỉ dieu-phoi-nghien-cuu đi trọn G0–G10.
    toan_trinh = [worker.unit for worker in research.workers
                  if worker.mode == "pipeline_worker" or not worker.allowed_stages]
    if toan_trinh:
        errors.append("research_lifecycle co worker toan trinh/khong gioi han stage: " + ", ".join(toan_trinh))
    else:
        checks.append("research owner + moi worker gioi han stage + 6 cong cung")

    clinical = plugins.resolve("clinical_case")
    if clinical.owner_unit != "dieu-phoi-lam-sang":
        errors.append("clinical_case khong do dieu-phoi-lam-sang so huu")
    if set(clinical.hard_gates) != {"A", "B"}:
        errors.append("clinical_case khong dung tai ca hai cong A/B")
    else:
        checks.append("clinical owner + cong A/B")

    code_gates = {step.gate for step in RESEARCH_FLOW if step.gate}
    if code_gates != CANONICAL_GATES:
        errors.append(f"RESEARCH_FLOW gate drift: {sorted(code_gates)}")
    else:
        checks.append("RESEARCH_FLOW G0-G10 khop canonical")

    tools = ToolRegistry()
    for tool_id in ("research-pipeline", "g10-assemble"):
        tool = tools.get(tool_id)
        if tool is None or not tool.exists:
            errors.append(f"thieu production tool binding: {tool_id}")
    if not any(error.startswith("thieu production tool binding") for error in errors):
        checks.append("production runtime bindings")

    source_contracts = {
        ROOT / "AGENTS.md": (CONTRACT_MARKER, REGISTRY_MARKER, "verify_plugin_orchestration.py"),
        ROOT / "CLAUDE.md": (CONTRACT_MARKER, REGISTRY_MARKER, "verify_plugin_orchestration.py"),
        ROOT / ".claude/agents/dieu-phoi-nghien-cuu.md": (CONTRACT_MARKER, REGISTRY_MARKER),
        ROOT / ".claude/agents/dieu-phoi-lam-sang.md": (CONTRACT_MARKER, REGISTRY_MARKER),
        ROOT / ".claude/agents/tham-dinh-dau-ra.md": (CONTRACT_MARKER, "G2/G4/G5/G8/G9/G10"),
        ROOT / ".githooks/pre-commit": ("verify_plugin_orchestration.py",),
        duong_that("medical-ebm-automation/CLAUDE.md"): (CONTRACT_MARKER, REGISTRY_MARKER),
        duong_that("medical-ebm-automation/.claude/agents/dieu-phoi-nghien-cuu.md"): (CONTRACT_MARKER,),
        duong_that("medical-ebm-automation/.claude/agents/dieu-phoi-lam-sang.md"): (CONTRACT_MARKER,),
        duong_that("medical-ebm-automation/.claude/agents/tham-dinh-dau-ra.md"): (CONTRACT_MARKER,),
        duong_that("medical-ebm-automation/.claude/agents/_PLUGIN-ROUTING-CONTRACT.md"): (
            "HỢP ĐỒNG ĐIỀU PHỐI PLUGIN",
        ),
    }
    before = len(errors)
    for path, markers in source_contracts.items():
        errors.extend(_contains(path, markers))
    if len(errors) == before:
        checks.append("doctrine Claude Code source + pre-commit")

    # (Kiểm «mirror Codex có plugin contract» đã GỠ 19/11/2026 cùng bản sao agent Codex.)

    unknown = plugins.resolve("capability-khong-ton-tai")
    unauthorized = plugins.resolve("research_lifecycle", ["plugin-khong-allowlist"])
    if not unknown.status.startswith("BLOCKED"):
        errors.append("unknown capability khong fail-closed")
    if unauthorized.blocked_requests != ("plugin-khong-allowlist",):
        errors.append("worker ngoai allowlist khong bi bao blocked")
    if not errors:
        checks.append("unknown capability + worker ngoai allowlist fail-closed")

    # Worker binding phải trỏ tới skill CÓ THẬT. Registry chỉ nói quyền; nếu không
    # kiểm runtime, một binding treo vẫn PASS và owner có thể tưởng plugin đã chạy.
    inventory = WorkerInventory()
    chua_cai: list[str] = []
    missing_workers: list[WorkerAvailability] = []
    for item in inventory.audit(plugins):
        loai = phan_loai_binding(item)
        if loai == "chua_cai":
            chua_cai.append(f"worker binding chua kiem duoc: {item.worker} — {item.reason}")
        elif loai == "loi":
            missing_workers.append(item)
    for item in missing_workers:
        errors.append(f"worker binding khong kha dung: {item.worker} — {item.reason}")
    if not missing_workers and not chua_cai:
        checks.append("mọi worker binding có SKILL.md thật trong đúng provider")
    elif not missing_workers:
        checks.append(f"worker binding: {len(chua_cai)} thuộc plugin chưa cài trên máy này (⚪), "
                      "còn lại có SKILL.md thật")

    # Router là cửa vào tự động cho ChatGPT/Codex. Kiểm nguồn canonical, liên kết hai
    # runtime và gói phân phối; symlink gãy không được phép bị báo như đã đồng bộ.
    router_files = (
        ROUTER_SOURCE / "SKILL.md",
        ROUTER_SOURCE / "agents/openai.yaml",
        ROUTER_SOURCE / "references/governance.md",
        ROUTER_SOURCE / "references/plugin-catalog.json",
        ROUTER_SOURCE / "scripts/build_catalog.py",
        ROUTER_SOURCE / "scripts/route_skill.py",
    )
    missing_router = [path for path in router_files if not path.is_file()]
    for path in missing_router:
        errors.append(f"router thieu file: {path.relative_to(ROOT)}")

    # Chấp nhận symlink trỏ vào `sync/skills/plugin-router-chatgpt` của BẤT KỲ
    # worktree nào thuộc CÙNG repo — không chỉ đúng ROOT của lần chạy này (xem
    # docstring `cac_goc_worktree_git`). Với repo không dùng worktree, danh
    # sách chỉ có [ROOT] nên hành vi giữ nguyên như trước khi vá.
    goc_worktree = cac_goc_worktree_git(ROOT)
    router_errors, router_worktree_phu = kiem_router_runtime_va_zip(
        ROOT, ROUTER_ZIP, ROUTER_ZIP_REL, goc_worktree)
    errors.extend(router_errors)
    worktree_phu.extend(router_worktree_phu)

    if ROUTER_ZIP.is_file() and not missing_router:
        source_files = [
            path
            for path in ROUTER_SOURCE.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
        ]
        newest_source = max(path.stat().st_mtime for path in source_files)
        if ROUTER_ZIP.stat().st_mtime < newest_source:
            errors.append("goi plugin-router-chatgpt.zip cu hon nguon canonical")
        try:
            with zipfile.ZipFile(ROUTER_ZIP) as archive:
                bad = archive.testzip()
                names = set(archive.namelist())
            if bad:
                errors.append(f"goi router ZIP hong tai: {bad}")
            if "plugin-router-chatgpt/SKILL.md" not in names:
                errors.append("goi router ZIP thieu SKILL.md o thu muc goc")
        except (OSError, zipfile.BadZipFile) as exc:
            errors.append(f"khong doc duoc goi router ZIP: {exc}")

    catalog_path = ROUTER_SOURCE / "references/plugin-catalog.json"
    if catalog_path.is_file():
        try:
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            # 13/12/2026: ngưỡng cứng cũ «≥ 100 skill» giả định 7–9 plugin; gỡ ARS/openmed/medsci (bác sĩ: «Đồng ý bỏ cả
            # ba và xoá sạch để giải phóng dung lượng») còn 4 plugin · 50 skill hợp lệ. Thay con số đoán bằng bất biến
            # cấu trúc: catalog phủ ĐÚNG bộ PLUGIN_IDS của build_catalog.py và MỖI plugin có ≥ 1 skill — catalog bị cắt
            # cụt (thiếu plugin, plugin rỗng, lệch danh sách khai) vẫn đỏ.
            khai = _plugin_ids_router(ROUTER_SOURCE / "scripts/build_catalog.py")
            errors.extend(loi_catalog_router(khai, catalog))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"catalog router JSON khong hop le: {exc}")

    if not missing_router and not any("router" in error or "catalog" in error for error in errors):
        checks.append("router canonical + runtime links + catalog + ZIP")

    # Trên bản sao trần, các lỗi CHỈ vì nguyên liệu nằm trong repo y khoa được tách
    # sang «ngoài phạm vi» — vẫn IN RA đầy đủ, không đếm FAIL (BH82/BH08). Máy có
    # repo y khoa: ngoai_pham_vi luôn rỗng, hành vi cũ giữ nguyên.
    ngoai_pham_vi: list[str] = []
    if ban_sao_tran():
        ngoai_pham_vi = [e for e in errors if loi_ngoai_pham_vi_tran(e)]
        errors = [e for e in errors if not loi_ngoai_pham_vi_tran(e)]
    return {
        "status": "PASS" if not errors else "FAIL",
        "policy_id": plugins.policy_id,
        "summary": plugins.summary(),
        "checks": checks,
        "errors": errors,
        "ngoai_pham_vi": ngoai_pham_vi,
        "chua_cai": chua_cai,
        "worktree_phu": worktree_phu,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiem quyen so huu plugin EBM")
    parser.add_argument("--json", action="store_true", help="In JSON may doc")
    args = parser.parse_args()
    report = verify()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"PLUGIN_ORCHESTRATION: {report['status']}")
        print(f"- policy: {report['policy_id']}")
        for check in report["checks"]:
            print(f"- PASS {check}")
        for error in report["errors"]:
            print(f"- FAIL {error}")
        for muc in report.get("ngoai_pham_vi", []):
            print(f"- ⚪ NGOAI-PHAM-VI (ban sao tran) {muc}")
        if report.get("ngoai_pham_vi"):
            print("  ⚪ KHONG phai dat — phan nay chi kiem duoc tren may co du hai repo.")
        for muc in report.get("chua_cai", []):
            print(f"- ⚪ CHUA-CAI-TREN-MAY-NAY {muc}")
        if report.get("chua_cai"):
            print("  ⚪ KHONG phai dat — plugin cai theo tung may; y dinh o sync/plugin-manifest.json,"
                  " doi chieu bang tools/dong_bo_plugin_claude_codex.py (lane 5).")
        for muc in report.get("worktree_phu", []):
            print(f"- ⚪ WORKTREE-PHU {muc}")
        if report.get("worktree_phu"):
            print("  ⚪ KHONG phai loi cau hinh — day la artifact CUC BO (gitignored) o mot")
            print("     worktree KHAC cua CUNG repo; dung build lai hay tro lai symlink tu day.")
        print("Cần bác sĩ kiểm chứng.")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
