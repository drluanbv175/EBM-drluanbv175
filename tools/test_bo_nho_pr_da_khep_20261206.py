# -*- coding: utf-8 -*-
"""Dòng việc dở ghi PR «chờ» mà PR ĐÃ KHÉP phải lộ ra (06/12/2026). Ngoại tuyến; bộ nhớ và ảnh chụp giả trong tmp_path.

Bác sĩ (06/12/2026): «…có sự ghi nhớ giữa các phiên». Đo thật cùng ngày: 16/19 tham chiếu PR «chờ CI/chờ gộp» trong việc dở
của MEMORY.md thực ra ĐÃ GỘP ⇒ phiên sau đọc việc treo giả. Chốt: (1) trích đúng PR còn ghi chờ (tiền tố gốc/yk, bỏ PR kèm
«ĐÃ GỘP»); (2) ảnh chụp vắng/cũ/thiếu/tương lai ⇒ None (⚪, không kết luận); (3) dòng mà MỌI PR chờ đều không mở ⇒ cờ, còn
một PR mở ⇒ không cờ, tiền tố repo được tôn trọng; (4) `do()` + dòng 🧠 hòm việc + CLI `--viec-do` nêu cờ, và nói ⚪ khi
chưa đối chiếu; (5) giác quan PR của tu_de_xuat_viec ghi ảnh chụp đủ hai repo khi được chỉ định, KHÔNG BAO GIỜ ghi từ dữ liệu
giả vào state/ thật, cờ «du» False khi danh sách chạm trần. Không tự sửa nội dung bộ nhớ. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))


def _nap(ten: str):
    spec = importlib.util.spec_from_file_location(ten, HERE / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CM = _nap("chi_muc_bo_nho")
LUC = datetime(2026, 12, 6, 17, 0, tzinfo=timezone.utc)


def _anh(tmp_path: Path, goc: list[int], yk: list[int], *, luc: datetime = LUC, du_goc: bool = True,
         du_yk: bool = True, ten: str = "anh.json") -> Path:
    p = tmp_path / ten
    p.write_text(json.dumps({"luc": luc.isoformat(), "repo": {"goc": {"mo": goc, "du": du_goc},
                                                               "yk": {"mo": yk, "du": du_yk}}}), encoding="utf-8")
    return p


# ---------- (1) trích PR còn ghi chờ ----------

@pytest.mark.parametrize("mo_ta,ky_vong", [
    ("PR yk #534 (e96946d8, vá TREND 22/22) + gốc #641 (df3693ab); chờ CI rồi gộp", [("yk", 534), ("goc", 641)]),
    ("#623 ĐÃ GỘP, vault 0 gãy; K04 lộ BH187 → #624 tự gộp; chờ duyệt K07", [(None, 624)]),
    ("bước 1–4 XONG; #496 #597 #499 #602 ĐÃ GỘP (P-13); còn CAPA BTM chờ bác sĩ", []),
    ("CAPA phương án A; #496 + #597 (P-13) ĐÃ GỘP 04/12; chờ ký", []),
    ("EFA/CFA C1a 21/11 — PR y khoa #384 chờ gộp; psych phải chạy tuần tự", [("yk", 384)]),
    ("Bộ vàng — PR #441; chờ duyệt/gắn nhãn", [(None, 441)]),
    ("KN-01…KN-12; #555–#559 + #562 ĐÃ GỘP, ma trận 24/24", []),
    ("#465 + gốc #553 (lúc ghi chờ CI)", [(None, 465), ("goc", 553)]),
    ("PR gốc #593 chờ «Gộp» (lúc ghi) rồi áp vault", [("goc", 593)]),
    ("nợ 9 hạn 20/12; (A) đã duyệt; #460 BANIN; an toàn thuốc ≤10 ngày", []),
])
def test_tham_chieu_pr_cho(mo_ta, ky_vong):
    assert CM.tham_chieu_pr_cho(mo_ta) == ky_vong


# ---------- (2) ảnh chụp ----------

def test_anh_chup_vang_cu_thieu_tuong_lai_deu_la_none(tmp_path):
    assert CM.doc_anh_chup_pr(tmp_path / "khong-co.json", LUC) is None
    p = _anh(tmp_path, [1], [2])
    assert CM.doc_anh_chup_pr(p, LUC + timedelta(hours=23)) == {"goc": {1}, "yk": {2}}
    assert CM.doc_anh_chup_pr(p, LUC + timedelta(hours=25)) is None, "cũ hơn 24 giờ ⇒ không kết luận"
    assert CM.doc_anh_chup_pr(p, LUC - timedelta(hours=1)) is None, "đồng hồ lùi / ảnh tương lai ⇒ không kết luận"
    assert CM.doc_anh_chup_pr(_anh(tmp_path, [1], [2], du_yk=False, ten="b.json"), LUC) is None, "chạm trần ⇒ không đủ"
    (tmp_path / "c.json").write_text(json.dumps({"luc": LUC.isoformat(), "repo": {"goc": {"mo": [], "du": True}}}),
                                     encoding="utf-8")
    assert CM.doc_anh_chup_pr(tmp_path / "c.json", LUC) is None, "thiếu repo y khoa"
    (tmp_path / "d.json").write_text("{hỏng", encoding="utf-8")
    assert CM.doc_anh_chup_pr(tmp_path / "d.json", LUC) is None


# ---------- (3) phán khép ----------

def test_pr_da_khep_ton_trong_repo_va_mot_pr_mo_la_khong_co():
    mo = {"goc": {641}, "yk": {441, 999}}
    assert CM.pr_da_khep("PR yk #534 + gốc #700; chờ CI", mo) == ["#534 (y khoa)", "#700 (gốc)"]
    assert CM.pr_da_khep("PR yk #534 + gốc #641; chờ CI", mo) is None, "còn gốc #641 mở ⇒ dòng vẫn dở thật"
    assert CM.pr_da_khep("gốc #441 chờ gộp", mo) == ["#441 (gốc)"], "tiền tố gốc ⇒ chỉ xét gốc (441 mở ở y khoa không tính)"
    assert CM.pr_da_khep("PR #441; chờ duyệt", mo) is None, "không tiền tố ⇒ mở ở repo nào cũng là còn mở"
    assert CM.pr_da_khep("chờ duyệt K07 A/B", mo) is None, "không có PR chờ ⇒ không phán"
    assert CM.pr_da_khep("PR #123 chờ gộp", None) is None, "không có ảnh chụp ⇒ không phán"


# ---------- (4) do() + hòm việc + CLI ----------

CHI_MUC = """# Memory Index

## Dự án (mới nhất trước)
- [Việc đã gộp mà ghi chờ](project-a-2026-12-05.md) — PR yk #534 + gốc #641; chờ CI rồi gộp
- [Việc dở thật](project-b-2026-12-05.md) — PR gốc #655 chờ CI rồi gộp
- [Chờ người](project-c-2026-12-04.md) — chờ bác sĩ duyệt K07
"""


def _bo_nho(tmp_path: Path) -> Path:
    d = tmp_path / "memory"
    d.mkdir()
    (d / "MEMORY.md").write_text(CHI_MUC, encoding="utf-8")
    for t in ("project-a-2026-12-05.md", "project-b-2026-12-05.md", "project-c-2026-12-04.md"):
        (d / t).write_text("---\nname: x\ntype: project\n---\nx\n", encoding="utf-8")
    return d


def test_do_hom_viec_va_cli_neu_co_khi_co_anh_chup(tmp_path, monkeypatch, capsys):
    d = _bo_nho(tmp_path)
    anh = _anh(tmp_path, [655], [], luc=datetime.now(timezone.utc))
    kq = CM.do(d, anh_chup=anh)
    co = {m["tieu"]: m["pr_khep"] for m in kq["viec_do"]}
    assert co == {"Việc đã gộp mà ghi chờ": ["#534 (y khoa)", "#641 (gốc)"], "Việc dở thật": None, "Chờ người": None}
    monkeypatch.setattr(CM, "ANH_CHUP_PR", anh)
    dong = CM.dong_hom_viec(d)
    assert "⟳ 1 dòng việc dở ghi PR «chờ» mà PR ĐÃ KHÉP" in dong and "Việc đã gộp mà ghi chờ" in dong
    monkeypatch.setenv("EBM_MEMORY_DIR", str(d))
    assert CM.main(["--viec-do"]) == 0
    ra = capsys.readouterr().out
    assert "⟳ PR dòng còn ghi chờ ĐÃ KHÉP: #534 (y khoa), #641 (gốc)" in ra and "⟳ 1 dòng trỏ PR đã khép" in ra
    assert CM.main(["--viec-do", "--json"]) == 0
    js = json.loads(capsys.readouterr().out)
    assert js[0]["pr_khep"] == ["#534 (y khoa)", "#641 (gốc)"] and js[1]["pr_khep"] is None
    assert (d / "MEMORY.md").read_text(encoding="utf-8") == CHI_MUC, "KHÔNG tự sửa nội dung bộ nhớ"


def test_khong_co_anh_chup_thi_noi_chua_doi_chieu_khong_gan_co(tmp_path, monkeypatch, capsys):
    d = _bo_nho(tmp_path)
    monkeypatch.setattr(CM, "ANH_CHUP_PR", tmp_path / "khong-co.json")
    assert all(m["pr_khep"] is None for m in CM.do(d)["viec_do"])
    assert "⟳" not in CM.dong_hom_viec(d)
    monkeypatch.setenv("EBM_MEMORY_DIR", str(d))
    CM.main(["--viec-do"])
    assert "⚪ chưa đối chiếu PR" in capsys.readouterr().out


# ---------- (5) phía ghi: giác quan PR của tu_de_xuat_viec ----------

def _pr(so: int, nhap: bool = False) -> dict:
    return {"number": so, "createdAt": "2026-12-06T10:00:00Z", "baseRefName": "master", "isDraft": nhap,
            "statusCheckRollup": [{"conclusion": "SUCCESS"}], "mergeable": "MERGEABLE", "files": [{"path": "tools/x.py"}]}


def test_giac_quan_pr_ghi_anh_chup_khi_chi_dinh_va_khong_ghi_tu_du_lieu_gia(tmp_path, monkeypatch):
    import tu_de_xuat_viec as T
    that = tmp_path / "state-that" / "pr-mo-anh-chup.json"
    monkeypatch.setattr(T, "ANH_CHUP_PR", that)
    tra = {"goc": [_pr(655), _pr(656, nhap=True)], "yk": [_pr(542)]}
    lan = []

    def chay(lenh):
        lan.append(lenh)
        return json.dumps(tra["goc"] if len(lan) == 1 else tra["yk"])

    T.giac_quan_pr_cho_gop([("gốc", Path(".")), ("y khoa", Path("."))], chay=chay, bay_gio=LUC)
    assert not that.exists(), "dữ liệu giả (chay ≠ None) không bao giờ lọt vào state/ thật"
    assert str(T._TRAN_PR_LIST) in lan[0], "giới hạn danh sách đi cùng hằng dùng để phán «du»"

    ra = tmp_path / "anh.json"
    lan.clear()
    T.giac_quan_pr_cho_gop([("gốc", Path(".")), ("y khoa", Path("."))], chay=chay, bay_gio=LUC, anh_chup=ra)
    d = json.loads(ra.read_text(encoding="utf-8"))
    assert d["repo"] == {"goc": {"mo": [655, 656], "du": True}, "yk": {"mo": [542], "du": True}}, "PR nháp vẫn là PR mở"
    assert CM.doc_anh_chup_pr(ra, LUC) == {"goc": {655, 656}, "yk": {542}}, "hai công cụ nói cùng một khuôn"
    assert not ra.with_suffix(".json.tmp").exists()

    tra["yk"] = [_pr(i) for i in range(T._TRAN_PR_LIST)]
    lan.clear()
    T.giac_quan_pr_cho_gop([("gốc", Path(".")), ("y khoa", Path("."))], chay=chay, bay_gio=LUC, anh_chup=ra)
    assert json.loads(ra.read_text(encoding="utf-8"))["repo"]["yk"]["du"] is False
    assert CM.doc_anh_chup_pr(ra, LUC) is None, "chạm trần ⇒ không chắc đủ ⇒ không kết luận"


def test_chi_mot_repo_thi_khong_ghi_anh_chup(tmp_path):
    import tu_de_xuat_viec as T
    ra = tmp_path / "anh.json"
    T.giac_quan_pr_cho_gop([("gốc", Path("."))], chay=lambda _l: json.dumps([_pr(1)]), bay_gio=LUC, anh_chup=ra)
    assert not ra.exists()
    assert T.ghi_anh_chup_pr_mo({"goc": [1]}, {"goc": True}, LUC, ra) is False
