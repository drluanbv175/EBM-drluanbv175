# -*- coding: utf-8 -*-
"""Test bộ TỰ GHI NHỚ (30/11/2026): bắt lời dặn (bat_loi_dan_bac_si) · nhắc cuối lượt (nhac_ban_giao_cuoi_luot) · dòng hòm việc.

Mọi test chạy trên thư mục bộ nhớ TẠM (EBM_MEMORY_DIR) — không bao giờ đụng sổ thật. Câu mẫu lấy từ lượt gõ THẬT của bác sĩ.
"""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import bat_loi_dan_bac_si as bld  # noqa: E402
import chi_muc_bo_nho  # noqa: E402
import nhac_ban_giao_cuoi_luot as nbg  # noqa: E402
import nhac_dinh_tuyen  # noqa: E402

PHIEN = "c60c7f1e-c361-4aab-a277-8b4d8807d737"


@pytest.fixture()
def bo_nho(tmp_path, monkeypatch):
    m = tmp_path / "memory"
    m.mkdir()
    (m / "MEMORY.md").write_text("# Memory Index\n## Feedback & cách làm việc\n", encoding="utf-8")
    monkeypatch.setenv("EBM_MEMORY_DIR", str(m))
    monkeypatch.delenv("EBM_KHONG_TU_GHI_NHO", raising=False)
    monkeypatch.delenv("EBM_KHONG_NHAC_BAN_GIAO", raising=False)
    monkeypatch.delenv("CLAUDE_CODE_REMOTE", raising=False)
    return m


# ── ① bắt lời dặn ─────────────────────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("cau, loai", [
    ("Hãy thực hiện những ghi nhớ một cách tự động giúp tôi để mọi phiên đều thấy và thực hiện các vấn đề tốt nhất cho tôi",
     "lời dặn"),
    ("Đừng đề xuất cài plugin bộ nhớ nữa", "lời dặn"),
    ("Từ nay khi có bệnh nhân mất ngủ phải hỏi ý tưởng tự sát trước khi kê thuốc ngủ", "lời dặn"),
    ("Lần sau xuất Word mặc định nhé", "lời dặn"),
    ("Mặc định là dùng Evidence Workbench, không bao giờ dùng Dark Analyst trừ khi tôi yêu cầu", "lời dặn"),
    ("Tôi đồng ý phương án A", "quyết định"),
])
def test_bat_loi_dan_va_quyet_dinh(cau, loai):
    kq = bld.bat(cau)
    assert kq is not None and kq["loai"] == loai and kq["trich"] == cau and kq["pii"] is False


@pytest.mark.parametrize("cau", [
    # câu hỏi THẬT của bác sĩ (30/11) — có «giữa các phiên», «quên» nhưng là HỎI, không phải lời dặn
    "Đã hoàn thiện Vấn đề đảm bảo sử dụng token hiệu quả,đảm bảo hệ thống hoạt động tốt nhất và không bị quên giữa các phiên "
    "đã hoàn thiện cho tôi chưa.",
    "Thực hiện các vấn đề không bị quên giữa các phiên giúp tôi chưa,nếu quên thì đề xuất cho tôi Plugins để hoàn thiện vấn đề này",
    "Có tự động tải repo,skill hay những vẫn đề cần thiết chưa",
    "Từ nay có cần ghi nhớ gì thêm không?",
    "Gộp", "Đã gộp", "Tiếp tục làm 2 vấn đề còn lại ,PR xanh thì gộp cho tôi",
    "Tiếp cận chẩn đoán điều trị,tiên lương suy tim một cách toàn diện dựa trên chứng cứ mới nhất và độ tin cậy cao nhất",
    "<task-notification>từ nay luôn luôn chạy</task-notification>", "/loop từ nay mỗi giờ", "",
    "<pasted_content id=\"a\">Từ nay không bao giờ được dùng --no-verify</pasted_content>",
    "```\n# từ nay luôn luôn chạy\n```",
    "x " * 900 + " từ nay luôn luôn làm vậy",   # lời nhắc máy dài (tác vụ lịch/skill) — không phải lời dặn
])
def test_khong_bat_cau_hoi_tin_he_thong_khoi_dan(cau):
    assert bld.bat(cau) is None


# Dạng THẬT của app (đo 30/11/2026): thẻ ĐÓNG cũng mang id. Lượt gõ này từng bị bỏ qua im lặng vì khối dán không được gỡ
# ⇒ > 1.500 ký tự ⇒ coi là lời nhắc máy.
_LUOT_DAN_THAT = (
    "Hãy ghi nhớ đối với hệ thống nghiên cứu y khoa và cập nhật chứng cứ y khoa \n\n<pasted_content id=\"6f3c\">\n"
    + "* Khi giải quyết bất kỳ vấn đề nào trong nghiên cứu y khoa … Tìm nguyên nhân gốc (Root Cause Analysis);\n" * 20
    + "</pasted_content id=\"6f3c\">\n"
)


def test_bat_loi_dan_kem_khoi_dan_the_dong_co_id():
    kq = bld.bat(_LUOT_DAN_THAT)
    assert kq is not None and kq["loai"] == "lời dặn"
    assert kq["trich"].startswith("Hãy ghi nhớ đối với hệ thống nghiên cứu y khoa")
    assert "Root Cause" not in kq["trich"]                     # khối dán KHÔNG chép
    assert "[+ khối dán" in kq["trich"]                         # nhưng đánh dấu để agent đọc


@pytest.mark.parametrize("dong", ["</pasted_content>", "</pasted_content id=\"6f3c\">"])
def test_chi_co_khoi_dan_thi_khong_bat(dong):
    assert bld.bat(f"<pasted_content id=\"6f3c\">Từ nay không bao giờ được dùng --no-verify{dong}") is None


def test_luot_go_dai_chi_chep_cau_khop_va_cat_tran():
    van = "Tôi đã đọc báo cáo hôm qua về hệ thống. " * 12 + "Từ nay luôn luôn báo số token trước khi chạy agent."
    kq = bld.bat(van)
    assert kq is not None and kq["trich"] == "Từ nay luôn luôn báo số token trước khi chạy agent."
    dai = bld.bat("Từ nay " + "rất " * 400 + "kỹ.")
    assert dai is None or len(dai["trich"]) <= bld.TRAN_TRICH


@pytest.mark.parametrize("cau", [
    "Tôi có bệnh nhân nam 65 tuổi đau ngực, từ nay nhớ hỏi tiền sử",
    "Gửi kết quả qua 0912345678 từ nay",  # bimat-mien: số điện thoại GIẢ dựng sẵn để thử luật chặn PII
    "Bà nữ sinh năm 1950, lần sau nhớ đo lại",
])
def test_ca_cu_the_hoac_pii_khong_chep_nguyen_van(bo_nho, cau):
    assert bld.bat(cau)["pii"] is True
    ctx = bld.xu_ly_hook({"prompt": cau, "session_id": PHIEN})
    assert "KHÔNG chép" in ctx
    assert not (bo_nho / bld.TEN_SO).exists()


def test_hook_ghi_so_mot_lan_va_nhac_chuan_hoa(bo_nho):
    cau = "Đừng đề xuất cài plugin bộ nhớ nữa"
    ctx = bld.xu_ly_hook({"prompt": cau, "session_id": PHIEN})
    assert "TỰ GHI NHỚ (LD-" in ctx and "--xong" in ctx and "--bo" in ctx
    ds = bld.doc_so(bo_nho)
    assert len(ds) == 1 and ds[0]["tt"] == " " and ds[0]["trich"] == cau and ds[0]["phien"] == PHIEN[:8]
    bld.xu_ly_hook({"prompt": cau, "session_id": "phien-khac"})      # gõ lại y hệt ⇒ không nối bản thứ hai
    assert len(bld.doc_so(bo_nho)) == 1
    noi = (bo_nho / bld.TEN_SO).read_text(encoding="utf-8")
    assert noi.startswith("---\nname: so-loi-dan-tu-bat\n") and "type: feedback" in noi


def test_hook_im_lang_khi_khong_co_loi_dan_va_khi_tat(bo_nho, monkeypatch):
    assert bld.xu_ly_hook({"prompt": "Gộp", "session_id": PHIEN}) == ""
    monkeypatch.setenv("EBM_KHONG_TU_GHI_NHO", "1")
    assert bld.xu_ly_hook({"prompt": "Đừng đề xuất cài plugin bộ nhớ nữa", "session_id": PHIEN}) == ""
    assert not (bo_nho / bld.TEN_SO).exists()


def test_duoi_pytest_khong_co_ebm_memory_dir_thi_khong_ghi_so_that(monkeypatch):
    monkeypatch.delenv("EBM_MEMORY_DIR", raising=False)
    monkeypatch.setattr(bld._cmbn, "tim_thu_muc", lambda *a, **k: pytest.fail("không được dò bộ nhớ THẬT dưới pytest"))
    assert bld.thu_muc_bo_nho() is None
    assert "không thấy thư mục bộ nhớ" in bld.xu_ly_hook({"prompt": "Đừng đề xuất cài plugin bộ nhớ nữa"})


def test_cli_xong_bo_liet_ke(bo_nho, capsys):
    bld.xu_ly_hook({"prompt": "Đừng đề xuất cài plugin bộ nhớ nữa", "session_id": PHIEN})
    bld.xu_ly_hook({"prompt": "Tôi đồng ý phương án A", "session_id": PHIEN})
    ma1, ma2 = (m["ma"] for m in bld.doc_so(bo_nho))
    assert bld.main(["--xong", ma1, "--tep", "feedback-chua-co.md"]) == 1       # tệp memory phải có thật trước
    (bo_nho / "feedback-plugin.md").write_text("x", encoding="utf-8")
    assert bld.main(["--xong", ma1, "--tep", "feedback-plugin.md"]) == 0
    assert bld.main(["--bo", ma2, "--ly-do", "duyệt một lần"]) == 0
    assert bld.main(["--bo", "LD-20990101-0000-ffff", "--ly-do", "x"]) == 1
    ds = {m["ma"]: m for m in bld.doc_so(bo_nho)}
    assert ds[ma1]["tt"] == "x" and "feedback-plugin.md" in ds[ma1]["duoi"]
    assert ds[ma2]["tt"] == "-" and "duyệt một lần" in ds[ma2]["duoi"]
    assert ds[ma1]["trich"] == "Đừng đề xuất cài plugin bộ nhớ nữa"     # đánh dấu không làm hỏng nguyên văn
    capsys.readouterr()
    assert bld.main(["--liet-ke"]) == 0 and "🟢" in capsys.readouterr().out
    assert bld.main(["--liet-ke", "--tat-ca"]) == 0 and ma1 in capsys.readouterr().out


def test_dong_hom_viec_bao_loi_dan_chua_chuan_hoa(bo_nho):
    assert "📝" not in (chi_muc_bo_nho.dong_hom_viec(bo_nho) or "")
    bld.xu_ly_hook({"prompt": "Lần sau xuất Word mặc định nhé", "session_id": PHIEN})
    dong = chi_muc_bo_nho.dong_hom_viec(bo_nho)
    assert "📝 1 lời dặn tự bắt CHƯA chuẩn hoá" in dong and "Lần sau xuất Word" in dong


# ── hook UserPromptSubmit: chung tiến trình với nhắc định tuyến ─────────────────────────────────────────────────────

def _chay_main_nhac(monkeypatch, capsys, du_lieu: dict) -> str:
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(du_lieu, ensure_ascii=False)))
    assert nhac_dinh_tuyen.main() == 0
    return capsys.readouterr().out


def test_hook_dinh_tuyen_kem_ghi_nho(bo_nho, monkeypatch, capsys):
    ra = _chay_main_nhac(monkeypatch, capsys, {"prompt": "Đừng đề xuất cài plugin bộ nhớ nữa", "session_id": PHIEN})
    assert "TỰ GHI NHỚ" in json.loads(ra)["hookSpecificOutput"]["additionalContext"]
    ra = _chay_main_nhac(monkeypatch, capsys, {"prompt": "Tiếp cận chẩn đoán điều trị suy tim toàn diện dựa trên chứng cứ "
                                                         "mới nhất và độ tin cậy cao nhất"})
    ctx = json.loads(ra)["hookSpecificOutput"]["additionalContext"]
    assert "cap-nhat-chung-cu-y-khoa" in ctx and "TỰ GHI NHỚ" not in ctx
    assert _chay_main_nhac(monkeypatch, capsys, {"prompt": "Gộp"}) == ""


def test_ghi_nho_hong_khong_lam_mat_nhac_dinh_tuyen(bo_nho, monkeypatch, capsys):
    def _hong(_):
        raise RuntimeError("sổ hỏng")
    monkeypatch.setattr(bld, "xu_ly_hook", _hong)
    ra = _chay_main_nhac(monkeypatch, capsys, {"prompt": "Tiếp cận chẩn đoán điều trị suy tim toàn diện dựa trên chứng cứ "
                                                         "mới nhất và độ tin cậy cao nhất"})
    assert "cap-nhat-chung-cu-y-khoa" in json.loads(ra)["hookSpecificOutput"]["additionalContext"]


def test_lenh_userpromptsubmit_khai_trong_settings_chay_ra_ghi_nho(bo_nho):
    """Chạy ĐÚNG lệnh đã khai (BH41): khai sai đường dẫn thì bộ ghi nhớ câm mà không ai biết."""
    cfg = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))
    lenh = [h["command"] for m in cfg["hooks"]["UserPromptSubmit"] for h in m["hooks"]]
    assert len(lenh) == 1 and "nhac_dinh_tuyen.py" in lenh[0]
    bash = shutil.which("bash")
    if bash is None:
        pytest.skip("máy không có bash — Claude Code chạy hook bằng bash")
    r = subprocess.run([bash, "-c", lenh[0]], input=json.dumps({"prompt": "Lần sau xuất Word mặc định nhé",
                                                                "session_id": PHIEN}).encode("utf-8"),
                       capture_output=True, timeout=30, env={**os.environ, "CLAUDE_PROJECT_DIR": str(REPO)})
    assert r.returncode == 0 and "TỰ GHI NHỚ" in r.stdout.decode("utf-8")
    assert len(bld.doc_so(bo_nho)) == 1


# ── ② hook Stop ───────────────────────────────────────────────────────────────────────────────────────────────────────

def _go(noi: str, **them) -> dict:
    return {"type": "user", "message": {"role": "user", "content": noi}, **them}


def _cong_cu(ten: str, **vao) -> dict:
    return {"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "text", "text": "…"}, {"type": "tool_use", "id": "t", "name": ten, "input": vao}]}}


def _ket_qua() -> dict:
    return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "content": "ok"}]}}


def _transcript(tmp_path: Path, dong: list[dict]) -> Path:
    tep = tmp_path / "phien.jsonl"
    with open(tep, "w", encoding="utf-8", newline="\n") as f:
        for d in dong:
            f.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")
    return tep


def _vao(tep: Path, **them) -> dict:
    return {"session_id": PHIEN, "transcript_path": str(tep), "stop_hook_active": False, **them}


def test_stop_chan_khi_giao_viec_ma_chua_ghi_bo_nho(bo_nho, tmp_path):
    tep = _transcript(tmp_path, [_go("Gộp"), _cong_cu("Bash", command="git -C \"/a b/c\" push -u origin x && gh pr create --fill"),
                                 _ket_qua()])
    assert "§0.12" in nbg.ly_do_chan(_vao(tep))


@pytest.mark.parametrize("ghi", [
    # Đường dẫn dựng từ Path.home() (BH06/BH55: không ghi cứng thư mục người dùng của một máy); Windows ra «\\» — hook tự chuẩn hoá.
    _cong_cu("Write", file_path=str(Path.home() / ".claude" / "projects" / "-p" / "memory" / "project-a.md"), content="x"),
    _cong_cu("Edit", file_path=str(Path.home() / ".claude" / "projects" / "-p" / "memory" / "MEMORY.md"), old_string="a",
             new_string="b"),
    _cong_cu("Bash", command="python3 tools/bat_loi_dan_bac_si.py --xong LD-20261130-1632-ab12 --tep feedback-x.md"),
    _cong_cu("Bash", command="cat >> \"$HOME/.claude/projects/-p/memory/project-a.md\" <<'EOF'\nx\nEOF"),
])
def test_stop_cho_dung_khi_da_ghi_bo_nho_sau_lan_giao(bo_nho, tmp_path, ghi):
    tep = _transcript(tmp_path, [_go("Gộp"), _cong_cu("Bash", command="gh pr merge 533 --squash"), _ket_qua(), ghi, _ket_qua()])
    assert nbg.ly_do_chan(_vao(tep)) == ""


def _luu_may_chu(ten: str, ket_qua, ma: str = "bn", **vao) -> list[dict]:
    """Một lần gọi công cụ bộ nhớ trên máy chủ kèm KẾT QUẢ của nó, đúng dạng transcript thật (đo 26/12/2026)."""
    return [{"type": "assistant", "message": {"role": "assistant", "content": [
                {"type": "tool_use", "id": ma, "name": f"mcp__memory__{ten}", "input": {"path": "/repos/x/project_a.md", **vao}}]}},
            {"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": ma, "content": ket_qua}]}}]


_DA_LUU_THAT = "Saved. The note's version is now 4d222ba8d57a: pass it as if_version to change the note again."


# Ca THẬT 26/12/2026: phiên ghi bàn giao bằng `memory_append` sau mỗi lần gộp PR mà hook vẫn nhắc, ba lần liền.
@pytest.mark.parametrize("ten", ["memory_write", "memory_append", "memory_str_replace"])
@pytest.mark.parametrize("ket_qua", [_DA_LUU_THAT, [{"type": "text", "text": _DA_LUU_THAT}]])
def test_stop_nhan_lan_ghi_bang_bo_nho_may_chu(bo_nho, tmp_path, ten, ket_qua):
    tep = _transcript(tmp_path, [_go("Gộp"), _cong_cu("Bash", command="gh pr merge 991 --squash"), _ket_qua(),
                                 *_luu_may_chu(ten, ket_qua, content="- 991 ĐÃ GỘP")])
    assert nbg.ly_do_chan(_vao(tep)) == ""


@pytest.mark.parametrize("dong_sau", [
    _luu_may_chu("memory_append", "Not saved: the note has changed since you read it.", content="x"),      # xung đột phiên bản
    _luu_may_chu("memory_append", _DA_LUU_THAT, content="x")[:1],                                            # không thấy kết quả
    _luu_may_chu("memory_append", _DA_LUU_THAT, content="Trả lời bằng bảng", store="chat"),                 # mời lưu vào claude.ai
    _luu_may_chu("memory_read", _DA_LUU_THAT), _luu_may_chu("memory_list", _DA_LUU_THAT),                    # chỉ đọc
    [*_luu_may_chu("memory_append", "Not saved.", ma="a", content="x"), *_luu_may_chu("memory_read", _DA_LUU_THAT, ma="b")],
])
def test_stop_van_nhac_khi_bo_nho_may_chu_chua_luu(bo_nho, tmp_path, dong_sau):
    tep = _transcript(tmp_path, [_go("Gộp"), _cong_cu("Bash", command="gh pr merge 991 --squash"), _ket_qua(), *dong_sau])
    assert "§0.12" in nbg.ly_do_chan(_vao(tep))


def test_stop_luu_may_chu_TRUOC_lan_giao_cuoi_khong_tinh(bo_nho, tmp_path):
    tep = _transcript(tmp_path, [_go("Làm tiếp"), *_luu_may_chu("memory_append", _DA_LUU_THAT, content="x"),
                                 _cong_cu("Bash", command="git push origin b"), _ket_qua()])
    ly_do = nbg.ly_do_chan(_vao(tep))
    assert "§0.12" in ly_do and "memory_append" in ly_do


def test_stop_ghi_bo_nho_TRUOC_lan_giao_cuoi_khong_tinh(bo_nho, tmp_path):
    tep = _transcript(tmp_path, [_go("Làm tiếp"),
                                 _cong_cu("Write", file_path=str(bo_nho / "project-a.md"), content="x"),
                                 _cong_cu("Bash", command="gh pr merge 533 --squash")])
    assert "§0.12" in nbg.ly_do_chan(_vao(tep))


def test_stop_chi_xet_luot_cuoi_va_bo_qua_ban_tom_tat_nen(bo_nho, tmp_path):
    cu = _transcript(tmp_path, [_go("cũ"), _cong_cu("Bash", command="git push"), _go("Còn gì?"),
                                _cong_cu("Bash", command="git status")])
    assert nbg.ly_do_chan(_vao(cu)) == ""                  # giao ở lượt TRƯỚC — lượt này không giao
    nen = _transcript(tmp_path, [_go("Gộp"), _cong_cu("Bash", command="gh pr merge 1"),
                                 _go("Tóm tắt phiên trước…", isCompactSummary=True), _cong_cu("Bash", command="git status")])
    assert "§0.12" in nbg.ly_do_chan(_vao(nen))            # nén ngữ cảnh giữa lượt không xoá lần giao trước nó


@pytest.mark.parametrize("lenh", ["git stash push -m tam", "git status && git log -1", "echo gh pr list",
                                  'echo "nhớ git push sau khi test xanh"', "grep -n 'gh pr merge' tools/x.py",
                                  # heredoc ghi tệp THƯỜNG (không phải bộ nhớ) có dòng lệnh mẫu ⇒ là dữ liệu, không phải giao việc
                                  "cat > huong-dan.md <<'EOF'\nCách gộp:\ngh pr merge 12 --squash\ngit push origin x\nEOF"])
def test_stop_lenh_khong_phai_giao_viec(bo_nho, tmp_path, lenh):
    tep = _transcript(tmp_path, [_go("Làm"), _cong_cu("Bash", command=lenh)])
    assert nbg.ly_do_chan(_vao(tep)) == ""


# Ca THẬT 30/11/2026 (lần chạy thật đầu tiên): lệnh ghi bàn giao vào bộ nhớ có chữ «gh pr merge» trong thân heredoc
# ⇒ bản đầu coi nó là lần giao việc cuối, không thấy lần ghi bộ nhớ nào SAU nó ⇒ chặn nhầm.
_GHI_BAN_GIAO_HEREDOC = ("M=$HOME/.claude/projects/-p/memory && cat >> $M/project-a.md <<'EOF'\n"
                         "- 16:57: #533 ĐÃ GỘP (đặt `gh pr merge --auto --squash --match-head-commit`)\n"
                         "gh pr merge 533 --squash\ngit push origin x\nEOF")


@pytest.mark.parametrize("dong_giua", [
    [_cong_cu("Bash", command=_GHI_BAN_GIAO_HEREDOC)],                                          # chỉ ghi bàn giao
    [_cong_cu("Bash", command="gh pr merge 533 --auto --squash"), _cong_cu("Bash", command=_GHI_BAN_GIAO_HEREDOC)],
    [_cong_cu("Bash", command="git push -u origin x && cat >> \"$HOME/.claude/projects/-p/memory/project-a.md\" <<'EOF'\nx\nEOF")],
])
def test_stop_khong_chan_nham_lenh_ghi_bo_nho_nhac_chu_gh_pr(bo_nho, tmp_path, dong_giua):
    tep = _transcript(tmp_path, [_go("<task-notification>xong</task-notification>"), *dong_giua])
    assert nbg.ly_do_chan(_vao(tep)) == ""


def test_stop_heredoc_ghi_tep_roi_push_that_van_la_giao_viec(bo_nho, tmp_path):
    tep = _transcript(tmp_path, [_go("Đẩy"), _cong_cu("Bash", command="cat <<EOF > ghi-chu.txt\ngit push\nEOF\ngit push origin b")])
    assert "§0.12" in nbg.ly_do_chan(_vao(tep))


def test_stop_khong_lap_vo_han_va_tat_tren_cloud(bo_nho, tmp_path, monkeypatch):
    tep = _transcript(tmp_path, [_go("Gộp"), _cong_cu("Bash", command="gh pr merge 1")])
    assert nbg.ly_do_chan(_vao(tep, stop_hook_active=True)) == ""
    monkeypatch.setenv("CLAUDE_CODE_REMOTE", "true")
    assert nbg.ly_do_chan(_vao(tep)) == ""


def test_stop_nhac_loi_dan_chua_chuan_hoa_cua_dung_phien(bo_nho, tmp_path):
    tep = _transcript(tmp_path, [_go("Đừng đề xuất cài plugin bộ nhớ nữa")])
    bld.xu_ly_hook({"prompt": "Đừng đề xuất cài plugin bộ nhớ nữa", "session_id": PHIEN})
    ly_do = nbg.ly_do_chan(_vao(tep))
    assert "📝 1 lời dặn" in ly_do and "--xong" in ly_do
    assert nbg.ly_do_chan(_vao(tep, session_id="phien-khac-0000")) == ""    # mục của phiên khác ⇒ hòm việc lo, không chặn
    ma = bld.doc_so(bo_nho)[0]["ma"]
    assert bld.main(["--bo", ma, "--ly-do", "thử"]) == 0
    assert nbg.ly_do_chan(_vao(tep)) == ""


def test_stop_doc_nguoc_qua_ranh_gioi_khoi(bo_nho, tmp_path, monkeypatch):
    monkeypatch.setattr(nbg, "KHOI", 97)                   # khối nhỏ ⇒ mỗi dòng bị cắt qua nhiều khối
    dong = [_go("cũ")] + [_cong_cu("Bash", command=f"echo {'đ' * 50} {i}") for i in range(30)]
    dong += [_go("Gộp"), _cong_cu("Bash", command="gh pr merge 9"), _cong_cu("Bash", command="echo xong")]
    tep = _transcript(tmp_path, dong)
    cc = nbg.cong_cu_luot_cuoi(tep)
    assert [v["command"] for _, v in cc] == ["gh pr merge 9", "echo xong"]
    assert "§0.12" in nbg.ly_do_chan(_vao(tep))


def test_stop_khong_bao_gio_lam_ket_phien(bo_nho, tmp_path):
    for rac in (b"khong phai json", b"", b"[1]", json.dumps({"transcript_path": "/khong/co/tep.jsonl"}).encode()):
        r = subprocess.run([sys.executable, str(REPO / "tools" / "nhac_ban_giao_cuoi_luot.py")], input=rac,
                           capture_output=True, timeout=30)
        assert r.returncode == 0 and r.stdout == b""


def test_lenh_stop_khai_trong_settings_chay_that(bo_nho, tmp_path):
    cfg = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))
    lenh = [h["command"] for m in cfg["hooks"]["Stop"] for h in m["hooks"]]
    assert len(lenh) == 1 and "nhac_ban_giao_cuoi_luot.py" in lenh[0]
    bash = shutil.which("bash")
    if bash is None:
        pytest.skip("máy không có bash — Claude Code chạy hook bằng bash")
    tep = _transcript(tmp_path, [_go("Gộp"), _cong_cu("Bash", command="gh pr merge 1")])
    r = subprocess.run([bash, "-c", lenh[0]], input=json.dumps(_vao(tep)).encode("utf-8"), capture_output=True, timeout=30,
                       env={**os.environ, "CLAUDE_PROJECT_DIR": str(REPO)})
    ra = json.loads(r.stdout.decode("utf-8"))
    assert r.returncode == 0 and ra["decision"] == "block" and "§0.12" in ra["reason"]
