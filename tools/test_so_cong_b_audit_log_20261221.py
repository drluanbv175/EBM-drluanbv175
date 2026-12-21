"""Sổ cái Cổng B (F9, 21/12/2026): audit_log.append ghi qua so_cong_b.noi_them; manage_ledger đổi decision/duyệt/loại
thẻ để lại sự kiện trong AUDIT_LOG.jsonl.

Hub giả trong tmp_path. so_cong_b THẬT nằm ở repo y khoa (CI repo gốc không kéo repo anh em) — các test đường ủy quyền
dùng một so_cong_b GIẢ trỏ bằng EBM_SO_CONG_B_TOOLS; test đầu-cuối với so_cong_b thật chỉ chạy khi có repo y khoa cạnh
repo gốc (skip CÓ KHAI BÁO). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
NGUON = GOC / "sync" / "ebm-master-tools"
# EBM_TEST_SO_CONG_B_THAT: thư mục tools/ của repo y khoa ở chỗ khác (worktree) — chỉ để chạy test đầu-cuối.
SO_CONG_B_THAT = (Path(os.environ["EBM_TEST_SO_CONG_B_THAT"]) if os.environ.get("EBM_TEST_SO_CONG_B_THAT")
                  else GOC / "medical-ebm-automation" / "tools") / "so_cong_b.py"

SO_GIA = '''
import json, os
def noi_them(hub, ban_ghi):
    rec = dict(ban_ghi, gate_id="GIA")
    with open(os.path.join(hub, "AUDIT_LOG.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\\n")
    return {"ghi": True, "chuoi": True, "niem_phong": True, "canh_bao": ""}
'''


def _nap_audit_log():
    spec = importlib.util.spec_from_file_location("_audit_log_test_cong_b", NGUON / "audit_log.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _dong(hub: Path) -> list[dict]:
    return [json.loads(x) for x in (hub / "AUDIT_LOG.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


@pytest.fixture()
def hub(tmp_path):
    h = tmp_path / "EBM_MASTER"
    h.mkdir()
    (h / "AUDIT_LOG.jsonl").write_text(json.dumps({"log_id": "AL-2026-000007", "event_type": "DASHBOARD_INGEST"})
                                       + "\n", encoding="utf-8")
    return h


def test_append_uy_quyen_so_cong_b(hub, tmp_path, monkeypatch):
    (tmp_path / "yk").mkdir()
    (tmp_path / "yk" / "so_cong_b.py").write_text(SO_GIA, encoding="utf-8")
    monkeypatch.setenv("EBM_SO_CONG_B_TOOLS", str(tmp_path / "yk"))
    kq = _nap_audit_log().append(str(hub), event_type="CONG_B_QUYET_DINH", actor="t", description="d")
    assert kq and kq["chuoi"]
    cuoi = _dong(hub)[-1]
    assert cuoi["gate_id"] == "GIA" and cuoi["log_id"].endswith("-000008") and cuoi["event_type"] == "CONG_B_QUYET_DINH"


def test_thieu_so_cong_b_van_ghi_kieu_cu_kem_canh_bao(hub, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("EBM_SO_CONG_B_TOOLS", str(tmp_path / "khong-co"))
    assert _nap_audit_log().append(str(hub), event_type="DASHBOARD_INGEST", actor="t", description="d") is None
    assert "KHÔNG chuỗi băm" in capsys.readouterr().out
    cuoi = _dong(hub)[-1]
    assert cuoi["event_type"] == "DASHBOARD_INGEST" and "gate_id" not in cuoi


def _hub_the(hub: Path) -> None:
    (hub / "tools").mkdir()
    for ten in ("manage_ledger.py", "audit_log.py"):
        (hub / "tools" / ten).write_bytes((NGUON / ten).read_bytes())
    the = [{"id": "EVID-001", "topic": "Chủ đề một", "decision": "consider", "verification_status": "chưa xác minh"},
           {"id": "EVID-002", "topic": "Chủ đề hai", "decision": "notyet", "verification_status": "chưa xác minh"}]
    (hub / "EBM_MASTER.json").write_text(json.dumps({"meta": {"counts": {}}, "evidence_cards": the},
                                                    ensure_ascii=False), encoding="utf-8")


def _manage(hub: Path, env: dict, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(hub / "tools" / "manage_ledger.py"), *args], cwd=hub,
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)


def test_manage_ledger_ghi_su_kien_cong_b(hub, tmp_path):
    _hub_the(hub)
    env = dict(os.environ, EBM_MASTER_HUB_DIR=str(hub), EBM_SO_CONG_B_TOOLS=str(tmp_path / "khong-co"),
               PYTHONIOENCODING="utf-8")
    r = _manage(hub, env, "apply", "EVID-001")
    assert r.returncode == 0, r.stdout + r.stderr
    ev = _dong(hub)[-1]
    assert ev["event_type"] == "CONG_B_QUYET_DINH" and "EVID-001" in ev["description"]
    assert "consider → apply" in ev["description"]
    r = _manage(hub, env, "approve", "EVID-001", "EVID-002")
    assert r.returncode == 0, r.stdout + r.stderr
    ev = _dong(hub)[-1]
    assert ev["event_type"] == "CONG_B_DUYET" and "EVID-001" in ev["description"] and "EVID-002" in ev["description"]
    data = json.loads((hub / "EBM_MASTER.json").read_text(encoding="utf-8"))
    assert all(c["verification_status"] == "đã xác minh" for c in data["evidence_cards"])   # cả hai ID, không chỉ ID đầu
    r = _manage(hub, env, "drop", "EVID-002", "nhiễu")
    assert r.returncode == 0, r.stdout + r.stderr
    ev = _dong(hub)[-1]
    assert ev["event_type"] == "LEDGER_DROP" and "EVID-002" in ev["description"] and "nhiễu" in ev["description"]
    r = _manage(hub, env, "show", "EVID-001")                                   # đọc thì không ghi sổ
    assert r.returncode == 0 and _dong(hub)[-1] == ev


DAU_CUOI = r"""
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("al", sys.argv[1]); al = importlib.util.module_from_spec(spec)
spec.loader.exec_module(al)
hub = sys.argv[2]; sb = al._nap_so_cong_b(); kq = {"truoc": sb.kiem(hub)["ma"], "moc": sb.dung_moc(hub, ap_dung=True)["ok"]}
r = al.append(hub, event_type="CONG_B_QUYET_DINH", actor="t", description="EVID-001: consider -> apply")
kq.update(chuoi=r["chuoi"], niem_phong=r["niem_phong"], sau=sb.kiem(hub)["muc"])
with open(hub + "/AUDIT_LOG.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"log_id": "AL-2026-999999", "event_type": "CONG_B_QUYET_DINH"}) + "\n")
kq["sua_tay"] = sb.kiem(hub)["muc"]
print(json.dumps(kq))
"""


@pytest.mark.skipif(not SO_CONG_B_THAT.is_file(),
                    reason="không có repo y khoa medical-ebm-automation cạnh repo gốc (CI repo gốc không kéo repo anh "
                           "em) — đường đầu-cuối với so_cong_b thật được phủ bởi tests/test_so_cong_b_chuoi_bam_20261221.py "
                           "của repo y khoa")
def test_dau_cuoi_so_cong_b_that(hub, tmp_path):
    """Tiến trình con (không chèn tools/ của repo y khoa vào sys.path của phiên pytest repo gốc); khoá ký GIẢ —
    gate_contract chỉ nhận EBM_GATE_KEY_PATH khi thấy PYTEST_CURRENT_TEST (tiến trình con kế thừa)."""
    khoa = tmp_path / "khoa-gia" / "gate_approval_key"
    khoa.parent.mkdir()
    khoa.write_text("a" * 64, encoding="utf-8")
    env = dict(os.environ, EBM_GATE_KEY_PATH=str(khoa), EBM_SO_CONG_B_TOOLS=str(SO_CONG_B_THAT.parent),
               PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-c", DAU_CUOI, str(NGUON / "audit_log.py"), str(hub)], capture_output=True,
                       text=True, encoding="utf-8", env=env, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    kq = json.loads(r.stdout.strip().splitlines()[-1])
    assert kq == {"truoc": ["CHUA_CO_MOC"], "moc": True, "chuoi": True, "niem_phong": True, "sau": "xanh",
                  "sua_tay": "do"}, kq
