# -*- coding: utf-8 -*-
"""Hồi quy cầu nạp sổ cái hub — bản sao lưu trước khi ghi KHÔNG BAO GIỜ bị ghi đè (05/12/2026).

Ca thật 05/12/2026 (K07 nhóm A, bác sĩ duyệt): 8 lệnh `ingest_dashboard.py … --noi-tiep --ap-dung --today 2026-12-05` chạy
tuần tự. Tên sao lưu chỉ gồm ngày + nhãn («EBM_MASTER_20261205_pre-noi-tiep.json») nên mỗi lần ghi ĐÈ bản trước: chỉ còn
trạng thái trước lần ghi CUỐI, mất trạng thái trước cả loạt — đường đảo ngược của Cổng B bị hỏng âm thầm. (Trạng thái trước
loạt được cứu nhờ một bản chép tay ở thư mục tạm.)

Chạy NGUỒN CHUẨN sync/ebm-master-tools/ingest_dashboard.py trên sổ cái TẠM (--hub) — không đụng EBM_MASTER thật.
Dashboard giả tối thiểu, không PII.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INGEST = REPO / "sync" / "ebm-master-tools" / "ingest_dashboard.py"

LAT = "WebDashboard_EBM_VanDeCuThe_ThuSaoLuu"
NGAY = "2026-02-02"


def _item(local_id, title, doi, pmid):
    return {"id": local_id, "title": title, "decision": "consider", "gradeLevel": "moderate",
            "gradeSource": "GRADE thử", "pmid": pmid, "doi": doi, "org": "Hội thử", "design": "Guideline",
            "effectText": "", "vn": "", "action": "Hành động " + local_id, "monitoring": "", "safety": ""}


def _dashboard(thu_muc: Path, ten: str, items) -> Path:
    parts = ["{ " + ", ".join("%s: %s" % (k, json.dumps(v, ensure_ascii=False)) for k, v in it.items()) + " }"
             for it in items]
    html = ("<html><body><script>\nconst DATA = {\n  meta: { question: \"Câu hỏi thử sao lưu\", updated: \"2026-01-01\" },\n"
            "  items: [\n%s\n  ]\n};\n// HẾT KHỐI DATA\n</script></body></html>\n" % ",\n".join(parts))
    p = thu_muc / ten
    p.write_text(html, encoding="utf-8")
    return p


def _hub(tmp: Path) -> Path:
    hub = tmp / "hub"
    hub.mkdir()
    (hub / "EBM_MASTER.json").write_text(json.dumps(
        {"meta": {"counts": {}}, "evidence_cards": [], "quarantined_cards": []}), encoding="utf-8")
    return hub


def _chay(hub: Path, *args) -> subprocess.CompletedProcess:
    env = dict(os.environ, EBM_MASTER_LEDGER_LOCK_HELD="1", PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-B", str(INGEST), *map(str, args), "--hub", str(hub), "--today", NGAY],
                       capture_output=True, text=True, encoding="utf-8", env=env, cwd=str(hub), timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    return r


def test_nap_thuong_hai_lan_cung_ngay_giu_ca_hai_ban_sao_luu(tmp_path):
    hub = _hub(tmp_path)
    so_0 = (hub / "EBM_MASTER.json").read_bytes()
    _chay(hub, _dashboard(tmp_path, LAT + "A_20260101.html", [_item("ITEM-01", "Mục A", "10.1/a", "1001")]))
    so_1 = (hub / "EBM_MASTER.json").read_bytes()
    r = _chay(hub, _dashboard(tmp_path, LAT + "B_20260101.html", [_item("ITEM-01", "Mục B", "10.1/b", "1002")]))
    bl = hub / "BACKUPS"
    assert sorted(p.name for p in bl.iterdir()) == ["EBM_MASTER_20260202_pre-ingest-2.json", "EBM_MASTER_20260202_pre-ingest.json"]
    assert (bl / "EBM_MASTER_20260202_pre-ingest.json").read_bytes() == so_0, "bản sao lưu lần 1 phải còn nguyên trạng thái TRƯỚC loạt"
    assert (bl / "EBM_MASTER_20260202_pre-ingest-2.json").read_bytes() == so_1
    assert "BACKUPS/EBM_MASTER_20260202_pre-ingest-2.json" in r.stdout, "in tên tệp sao lưu để người chạy biết đường đảo ngược"


def test_noi_tiep_ap_dung_lien_tiep_khong_de_ban_truoc_loat(tmp_path):
    """Đúng đường ca thật: chuỗi --noi-tiep --ap-dung cùng ngày."""
    hub = _hub(tmp_path)
    _chay(hub, _dashboard(tmp_path, LAT + "_20260101.html", [_item("ITEM-01", "Mục A", "10.1/a", "1001")]))
    so_truoc_loat = (hub / "EBM_MASTER.json").read_bytes()
    _chay(hub, _dashboard(tmp_path, LAT + "_20260201.html", [_item("ITEM-01", "Mục A sửa", "10.1/a", "1001")]),
          "--noi-tiep", "--ap-dung")
    so_giua = (hub / "EBM_MASTER.json").read_bytes()
    _chay(hub, _dashboard(tmp_path, LAT + "_20260202.html", [_item("ITEM-01", "Mục A sửa lần 2", "10.1/a", "1001")]),
          "--noi-tiep", "--ap-dung")
    bl = hub / "BACKUPS"
    assert (bl / "EBM_MASTER_20260202_pre-noi-tiep.json").read_bytes() == so_truoc_loat
    assert (bl / "EBM_MASTER_20260202_pre-noi-tiep-2.json").read_bytes() == so_giua


def test_ten_sao_luu_khong_de_dem_tiep_khi_da_co_nhieu_ban(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(INGEST.parent))  # cầu nạp import mô-đun cùng thư mục (ledger_ids)
    spec = importlib.util.spec_from_file_location("ingest_thu_sao_luu", INGEST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    bl = tmp_path / "BACKUPS"
    bl.mkdir()
    goc = Path(mod.ten_sao_luu_khong_de(str(bl), "20260202", "pre-ingest"))
    assert goc.name == "EBM_MASTER_20260202_pre-ingest.json"
    for ten in ("EBM_MASTER_20260202_pre-ingest.json", "EBM_MASTER_20260202_pre-ingest-2.json"):
        (bl / ten).write_text("{}", encoding="utf-8")
    assert Path(mod.ten_sao_luu_khong_de(str(bl), "20260202", "pre-ingest")).name == "EBM_MASTER_20260202_pre-ingest-3.json"
    assert Path(mod.ten_sao_luu_khong_de(str(bl), "20260202", "pre-noi-tiep")).name == "EBM_MASTER_20260202_pre-noi-tiep.json", \
        "nhãn khác không đếm chung"
