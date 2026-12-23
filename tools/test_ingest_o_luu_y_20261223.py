# -*- coding: utf-8 -*-
"""Hồi quy cầu nạp sổ cái hub — ô «Lưu ý» (`flag`) phải vào thẻ, mục cuối không nhận nhầm phần chung (23/12/2026).

Lỗi thật: cầu nạp chỉ đọc `safety`, trong khi nhiều dashboard ghi ngoại lệ/chống chỉ định vào `flag`; chạy thử
trên bản sao cho thấy 161/164 mục «Áp dụng» sắp nạp mất hẳn phần này. Chạy nguồn chuẩn
sync/ebm-master-tools/ trên sổ cái TẠM — không đụng EBM_MASTER thật. Dữ liệu giả, không PII.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NGUON = REPO / "sync" / "ebm-master-tools"
LAT = "WebDashboard_EBM_VanDeCuThe_ThuOLuuY"
LUU_Y = "Không dùng khi mức lọc cầu thận dưới 30; ngoại lệ: người từ 85 tuổi"


def _nap(ten: str):
    sys.path.insert(0, str(NGUON))
    spec = importlib.util.spec_from_file_location("o_luu_y_" + ten, NGUON / (ten + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _muc(ma: str, tieu_de: str, **them) -> dict:
    return {"id": ma, "title": tieu_de, "decision": "consider", "gradeLevel": "moderate", "gradeSource": "GRADE thử",
            "pmid": "9" + ma[-2:], "doi": "10.9/" + ma.lower(), "org": "Hội thử", "design": "Guideline",
            "action": "Làm " + tieu_de, "monitoring": "Theo dõi", **them}


def _dashboard(thu_muc: Path, ngay: str, cac_muc, sau_items: str = "") -> Path:
    p = thu_muc / ("%s_%s.html" % (LAT, ngay))
    than = ",\n".join("{ " + ", ".join("%s: %s" % (k, json.dumps(v, ensure_ascii=False)) for k, v in m.items()) + " }"
                      for m in cac_muc)
    p.write_text("<script>\nconst DATA = {\n  meta: { question: \"Câu hỏi thử\", updated: \"2026-01-01\" },\n"
                 "  items: [\n%s\n  ]%s\n};\n// HẾT KHỐI DATA\n</script>\n" % (than, sau_items), encoding="utf-8")
    return p


def _hub(tmp: Path) -> Path:
    hub = tmp / "hub"
    hub.mkdir()
    (hub / "EBM_MASTER.json").write_text(json.dumps(
        {"meta": {"counts": {}}, "evidence_cards": [], "quarantined_cards": []}), encoding="utf-8")
    return hub


def _chay(hub: Path, *args) -> subprocess.CompletedProcess:
    env = dict(os.environ, EBM_MASTER_LEDGER_LOCK_HELD="1", PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, "-B", str(NGUON / "ingest_dashboard.py"), *map(str, args), "--hub", str(hub),
                           "--today", "2026-03-15"],
                          capture_output=True, text=True, encoding="utf-8", env=env, cwd=str(hub), timeout=120)


def _the(hub: Path) -> dict:
    return {c["topic"]: c for c in json.loads((hub / "EBM_MASTER.json").read_text(encoding="utf-8"))["evidence_cards"]}


def test_o_luu_y_vao_the_va_khong_tron_vao_o_an_toan(tmp_path):
    hub = _hub(tmp_path)
    r = _chay(hub, _dashboard(tmp_path, "20260101", [
        _muc("ITEM-01", "Mục chỉ có lưu ý", flag=LUU_Y),
        _muc("ITEM-02", "Mục có cả hai", flag="Dữ liệu Việt Nam", safety="Chuyển viện khi khó thở"),
        _muc("ITEM-03", "Mục không có gì"),
    ]))
    assert r.returncode == 0, r.stdout + r.stderr
    the = _the(hub)
    assert the["Mục chỉ có lưu ý"]["practice"]["flag"] == LUU_Y
    assert the["Mục chỉ có lưu ý"]["practice"]["safety"] == ""
    assert the["Mục có cả hai"]["practice"]["flag"] == "Dữ liệu Việt Nam"
    assert the["Mục có cả hai"]["practice"]["safety"] == "Chuyển viện khi khó thở"
    assert the["Mục không có gì"]["practice"]["flag"] == ""


def test_khoa_co_duoi_flag_khong_bi_doc_nham(tmp_path):
    m = _nap("ingest_dashboard")
    p = _dashboard(tmp_path, "20260101", [_muc("ITEM-01", "Mục A", redflag="không phải ô lưu ý", flag=LUU_Y),
                                          _muc("ITEM-02", "Mục B", redflag="không phải ô lưu ý")])
    assert [x["flag"] for x in m.parse_dashboard(str(p))[2]] == [LUU_Y, ""]


def test_muc_cuoi_khong_nhan_khoa_cua_phan_chung(tmp_path):
    """Phần chung sau `items` có `safety`/`flag` riêng — không được gán cho mục cuối; ngoặc nhọn trong chuỗi không làm cắt sớm."""
    m = _nap("ingest_dashboard")
    p = _dashboard(tmp_path, "20260101", [_muc("ITEM-01", "Mục A"), _muc("ITEM-02", "Mục cuối có } trong chuỗi", vn="Ở Việt Nam")],
                   sau_items=",\n  workflow: { safety: \"Đã chạy lớp phủ an toàn thuốc\", flag: \"Lưu ý chung\" }")
    cuoi = m.parse_dashboard(str(p))[2][-1]
    assert (cuoi["safety"], cuoi["flag"]) == ("", "")
    assert cuoi["vn"] == "Ở Việt Nam"


def test_noi_tiep_bu_o_luu_y_cho_the_nap_truoc_ban_va(tmp_path):
    """Thẻ nạp bằng cầu cũ không có khoá practice.flag: bản nối tiếp phải bù được, không coi là xung đột."""
    hub = _hub(tmp_path)
    v1 = _dashboard(tmp_path, "20260101", [_muc("ITEM-01", "Mục A", flag=LUU_Y)])
    assert _chay(hub, v1).returncode == 0
    so = json.loads((hub / "EBM_MASTER.json").read_text(encoding="utf-8"))
    del so["evidence_cards"][0]["practice"]["flag"]
    (hub / "EBM_MASTER.json").write_text(json.dumps(so, ensure_ascii=False), encoding="utf-8")
    v2 = _dashboard(tmp_path, "20260201", [_muc("ITEM-01", "Mục A", flag=LUU_Y)])
    r = _chay(hub, v2, "--noi-tiep", "--ap-dung")
    assert r.returncode == 0, r.stdout + r.stderr
    assert _the(hub)["Mục A"]["practice"]["flag"] == LUU_Y


def test_quet_pii_bao_gom_o_luu_y():
    m = _nap("ingest_dashboard")
    assert not m._card_pii_warnings({"practice": {"flag": LUU_Y}})
    assert m._card_pii_warnings({"practice": {"flag": "Gọi 0912345678 để hẹn"}}), "ô lưu ý phải qua quét PII như các ô khác"


def test_trang_lien_ket_hien_o_luu_y(tmp_path):
    g = _nap("gen_links_html")
    hub = _hub(tmp_path)
    assert _chay(hub, _dashboard(tmp_path, "20260101", [_muc("ITEM-01", "Mục A", flag=LUU_Y)])).returncode == 0
    ra, cwd = tmp_path / "ra.html", os.getcwd()
    os.chdir(tmp_path)          # không có WEB_DASHBOARDS ở đây ⇒ trang chỉ đọc được từ thẻ
    try:
        g.build(str(hub / "EBM_MASTER.json"), str(ra))
    finally:
        os.chdir(cwd)
    html = ra.read_text(encoding="utf-8")
    assert '"flag": "%s"' % LUU_Y in html
    assert "${c.flag?" in html and "⚠ Lưu ý</h4>" in html
