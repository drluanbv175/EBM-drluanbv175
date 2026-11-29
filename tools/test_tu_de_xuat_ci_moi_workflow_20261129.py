"""Cảm biến CI canh MỌI workflow có run trên nhánh mặc định — 29/11/2026.

Ca thật đo 29/11/2026: cảm biến viết cứng MỘT workflow mỗi repo (`offline-ci.yml`, `kiem-tinh-da-nen.yml`) trong khi
hai repo có 5 workflow. Giả lập 30 kịch bản thiết kế (`gia-lap-16.yml`, lịch hằng đêm) đỏ 5 đêm liền 25→29/11 và giám
sát tuần (`giam-sat-dinh-ky.yml`) đỏ 23/11 — hòm việc không có dòng nào, lỗi chỉ được vá vì phiên khác tình cờ gặp.
Test khoá:
  • đọc khoá `on:` ba dạng (một từ · danh sách · khối), chỉ khoá CẤP MỘT, bỏ chú thích;
  • tự dò thư mục workflow: push/schedule/không rõ ⇒ canh; chỉ PR/chạy tay ⇒ không canh (ghi thông tin);
  • workflow lịch đỏ ⇒ ưu tiên 0 có tên workflow; `timed_out`/`startup_failure` cũng đỏ; `cancelled`/rỗng ⇒ mức nhắc;
    xanh ⇒ không dòng nào;
  • workflow THẬT của repo (đọc từ đĩa) đều nằm trong danh sách canh.
Ngoại tuyến: `doc` giả, thư mục workflow dựng trong thư mục tạm.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_TEP = Path(__file__).resolve().parent / "tu_de_xuat_viec.py"
_sp = importlib.util.spec_from_file_location("tu_de_xuat_viec_ci_moi_workflow", _TEP)
M = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(M)

NHANH = "feat/r1-1-2-design-gap-remediation"

WF_PUSH = """name: offline-ci-hermetic
on:
  push:
    branches: ["**"]
  pull_request:
  workflow_dispatch:
jobs: {}
"""
WF_LICH = """name: gia-lap-16-kich-ban
# chạy mỗi đêm
on:
  # lịch
  schedule:
    - cron: "0 19 * * *"
  workflow_dispatch:
jobs: {}
"""
WF_CHI_PR = """name: chi-pr
"on":
  pull_request:
    branches: [main]
  workflow_dispatch:
jobs: {}
"""
WF_MOT_TU = "name: x\non: push\njobs: {}\n"
WF_DANH_SACH = "name: y\non: [pull_request, workflow_dispatch]  # chỉ PR\njobs: {}\n"
WF_HONG = "name: hong\njobs: {}\n"


def test_doc_khoa_on_ba_dang_chi_lay_cap_mot():
    assert M.kich_hoat_workflow(WF_PUSH) == {"push", "pull_request", "workflow_dispatch"}
    # `branches:` lồng dưới push không phải sự kiện; chú thích trong khối bị bỏ
    assert "branches" not in M.kich_hoat_workflow(WF_PUSH)
    assert M.kich_hoat_workflow(WF_LICH) == {"schedule", "workflow_dispatch"}
    assert M.kich_hoat_workflow(WF_CHI_PR) == {"pull_request", "workflow_dispatch"}
    assert M.kich_hoat_workflow(WF_MOT_TU) == {"push"}
    assert M.kich_hoat_workflow(WF_DANH_SACH) == {"pull_request", "workflow_dispatch"}
    assert M.kich_hoat_workflow(WF_HONG) == set()


def _repo(tmp_path: Path, tep: dict[str, str]) -> Path:
    thu_muc = tmp_path / ".github" / "workflows"
    thu_muc.mkdir(parents=True)
    for ten, nd in tep.items():
        (thu_muc / ten).write_text(nd, encoding="utf-8", newline="\n")
    return tmp_path


def test_tu_do_thu_muc_canh_push_lich_va_khong_ro(tmp_path):
    goc = _repo(tmp_path, {"offline-ci.yml": WF_PUSH, "gia-lap-16.yml": WF_LICH, "chi-pr.yaml": WF_CHI_PR,
                           "mot-tu.yml": WF_MOT_TU, "danh-sach.yml": WF_DANH_SACH, "hong.yml": WF_HONG})
    canh, bo = M.workflow_can_canh(goc)
    assert canh == ["gia-lap-16.yml", "hong.yml", "mot-tu.yml", "offline-ci.yml"]
    assert bo == ["chi-pr.yaml", "danh-sach.yml"]
    assert M.workflow_can_canh(tmp_path / "khong-co") == ([], [])


def _doc_gia(bang: dict[str, str]):
    goi: list[str] = []

    def doc(ten_ci, cwd_ci, wf, co_gh=None):
        goi.append(wf)
        return bang.get(wf, ""), NHANH
    return doc, goi


def test_workflow_lich_do_la_uu_tien_0_co_ten_workflow(tmp_path):
    goc = _repo(tmp_path, {"offline-ci.yml": WF_PUSH, "gia-lap-16.yml": WF_LICH, "chi-pr.yml": WF_CHI_PR})
    doc, goi = _doc_gia({"offline-ci.yml": "success", "gia-lap-16.yml": "failure"})
    M._THONG_TIN.clear()
    ra = M.giac_quan_ci((("y khoa", goc),), co_gh=True, doc=doc)
    assert goi == ["gia-lap-16.yml", "offline-ci.yml"]          # workflow chỉ PR không bị hỏi
    assert len(ra) == 1 and ra[0][0] == 0 and ra[0][1] == "🤖"
    assert "CI repo y khoa · gia-lap-16.yml [feat/r1-1-2-design-gap-remediation] FAILURE" in ra[0][2]
    assert "--workflow gia-lap-16.yml --branch feat/r1-1-2-design-gap-remediation" in ra[0][3]
    assert any("1 workflow chỉ chạy trên PR/chạy tay" in x and "chi-pr.yml" in x for x in M._THONG_TIN)


def test_timed_out_startup_failure_la_do_cancelled_rong_la_nhac(tmp_path):
    goc = _repo(tmp_path, {"a.yml": WF_PUSH, "b.yml": WF_LICH, "c.yml": WF_MOT_TU, "d.yml": WF_HONG})
    doc, _ = _doc_gia({"a.yml": "timed_out", "b.yml": "startup_failure", "c.yml": "cancelled", "d.yml": ""})
    ra = M.giac_quan_ci((("gốc", goc),), co_gh=False, doc=doc)
    theo_wf = {r[3].split("--workflow ")[1].split()[0]: r for r in ra}
    assert theo_wf["a.yml"][0] == 0 and "TIMED_OUT" in theo_wf["a.yml"][2]
    assert theo_wf["b.yml"][0] == 0 and "STARTUP_FAILURE" in theo_wf["b.yml"][2]
    assert theo_wf["c.yml"][0] == 2 and "thấy: cancelled" in theo_wf["c.yml"][2]
    assert theo_wf["d.yml"][0] == 2 and "thấy: rỗng" in theo_wf["d.yml"][2]


def test_moi_workflow_xanh_thi_khong_dong_nao(tmp_path):
    goc = _repo(tmp_path, {"a.yml": WF_PUSH, "b.yml": WF_LICH})
    doc, goi = _doc_gia({"a.yml": "success", "b.yml": "success"})
    assert M.giac_quan_ci((("gốc", goc),), co_gh=True, doc=doc) == [] and goi == ["a.yml", "b.yml"]


def test_workflow_that_cua_su_co_deu_duoc_canh():
    # Đúng các workflow của sự cố 29/11: lịch tuần repo gốc, lịch đêm + đột biến tuần repo y khoa
    can = {M.REPO: {"kiem-tinh-da-nen.yml", "giam-sat-dinh-ky.yml"},
           M._GOC_MEA: {"offline-ci.yml", "gia-lap-16.yml", "dot-bien-dinh-ky.yml"}}
    da_kiem = 0
    for duong, ten in can.items():
        thu_muc = duong / ".github" / "workflows"
        if not thu_muc.is_dir():
            continue                                               # CI đơn-repo: repo y khoa vắng
        canh, bo = M.workflow_can_canh(duong)
        that = sorted(p.name for p in [*thu_muc.glob("*.yml"), *thu_muc.glob("*.yaml")])
        assert sorted(canh + bo) == that                           # không workflow nào rơi khỏi cả hai danh sách
        co_tren_dia = {t for t in ten if (thu_muc / t).exists()}
        assert co_tren_dia <= set(canh), f"{duong.name}: workflow chạy trên nhánh mặc định mà không canh"
        da_kiem += len(co_tren_dia)
    assert da_kiem >= 2                                            # ít nhất hai workflow của repo gốc đã được kiểm
