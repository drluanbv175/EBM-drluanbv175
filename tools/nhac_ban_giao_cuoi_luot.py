#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HOOK Stop — nhắc ghi bộ nhớ TRƯỚC khi agent dừng lượt (30/11/2026, mắt xích 2 của bộ tự ghi nhớ).

VÌ SAO CÓ. Luật §0.12 («xong MỖI việc ghi bàn giao 3–5 dòng») và lời dặn bác sĩ đều chỉ là CHỮ: agent quên thì phiên sau
mất. Bác sĩ (30/11/2026) muốn ghi nhớ TỰ ĐỘNG. Hook này là cái chốt cuối lượt: nó chặn agent dừng MỘT lần (Claude Code
đặt `stop_hook_active` cho lần dừng kế tiếp ⇒ không bao giờ lặp vô hạn) khi:
  1. còn mục `[ ]` trong sổ `so-loi-dan-tu-bat.md` do CHÍNH phiên này bắt (bat_loi_dan_bac_si.py) — lời dặn chưa thành
     tệp memory;
  2. lượt này đã GIAO việc (`gh pr create`, `gh pr merge`, `git push`) mà SAU lần giao cuối không có lần ghi nào vào thư
     mục bộ nhớ — bàn giao §0.12 chưa ghi.
Không thuộc hai trường hợp ⇒ im lặng, mã 0, không tốn token.

ĐỌC TRANSCRIPT. Tệp jsonl của phiên có thể vài trăm MB (đo 30/11: 448 MB) ⇒ đọc NGƯỢC từng khối 1 MB từ cuối, chỉ
`json.loads` các dòng có `"type":"assistant"`/`"type":"user"`, dừng ở lượt gõ thật gần nhất (tin `user` dạng chuỗi, bỏ
qua bản tóm tắt nén ngữ cảnh). Trần 64 MB: lượt dài hơn thì chỉ xét phần đã đọc (không bịa phần chưa đọc).

Không chặn: phiên Cloud (`CLAUDE_CODE_REMOTE=true` — bộ nhớ không bền ở đó, repo gốc PUBLIC nên không đưa bộ nhớ vào git);
không thấy thư mục bộ nhớ (⚪); biến EBM_KHONG_NHAC_BAN_GIAO=1. Mọi lỗi ⇒ im lặng, mã 0: hook nhắc không bao giờ được làm
kẹt phiên.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import bat_loi_dan_bac_si as _bld  # noqa: E402  (nạp ngoài try — tên sai vỡ to ở test)

KHOI = 1 << 20
TRAN_DOC = 64 << 20
# «Giao việc» chỉ tính khi `gh pr create|merge` / `git … push` đứng ở VỊ TRÍ LỆNH (đầu lệnh, sau `&&` `||` `;` `|` `(`, xuống
# dòng, `$(`; cho phép tiền tố gán biến `X=y`). Vá 30/11/2026 — lần chạy thật ĐẦU TIÊN chặn nhầm: chính lệnh ghi bàn giao
# vào bộ nhớ (`cat >> memory/… <<'EOF'`) có dòng chữ «đặt `gh pr merge --auto …`» trong thân heredoc ⇒ bị coi là một lần
# giao việc, và không có lần ghi bộ nhớ nào SAU nó. Thân heredoc được bỏ trước khi so (`_bo_heredoc`).
GIAO_VIEC = re.compile(r"(?:^|[;&|(\n]|\$\()\s*(?:[A-Za-z_]\w*=\S*\s+)*"
                       r"(?:gh\s+pr\s+(?:create|merge)\b|git\b(?:(?!\bstash\b)[^\n;&|])*?\bpush\b)")
_HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_]\w*)\1[^\n]*\n.*?\n[ \t]*\2[ \t]*(?=\n|$)", re.S)


def _bo_heredoc(lenh: str) -> str:
    """Bỏ THÂN heredoc (dữ liệu, không phải lệnh) — giữ dòng mở để phần lệnh còn lại vẫn đọc được."""
    return _HEREDOC.sub(lambda m: m.group(0).split("\n", 1)[0], lenh)


def la_giao_viec(lenh: str) -> bool:
    """Lệnh Bash này có GIAO việc (mở/gộp PR, đẩy nhánh) không — chỉ xét phần là lệnh thật."""
    return bool(GIAO_VIEC.search(_bo_heredoc(lenh)))
_CONG_CU_GHI = {"Write", "Edit", "MultiEdit", "NotebookEdit"}


def _dong_nguoc(tep: Path, tran: int = TRAN_DOC):
    """Sinh các dòng (bytes) của tệp từ CUỐI lên, tối đa `tran` byte."""
    with open(tep, "rb") as f:
        f.seek(0, os.SEEK_END)
        vi_tri = f.tell()
        da_doc, du = 0, b""
        while vi_tri > 0 and da_doc < tran:
            buoc = min(KHOI, vi_tri)
            vi_tri -= buoc
            f.seek(vi_tri)
            khoi = f.read(buoc) + du
            da_doc += buoc
            dong = khoi.split(b"\n")
            du = dong[0]
            for d in reversed(dong[1:]):
                if d.strip():
                    yield d
        if vi_tri == 0 and du.strip():
            yield du


def _la_luot_go_that(d: dict) -> bool:
    noi = (d.get("message") or {}).get("content")
    return (d.get("type") == "user" and isinstance(noi, str) and not d.get("isCompactSummary")
            and not d.get("isVisibleInTranscriptOnly") and not d.get("isMeta"))


def cong_cu_luot_cuoi(tep: Path, tran: int = TRAN_DOC) -> list[tuple[str, dict]]:
    """(tên công cụ, input) của LƯỢT CUỐI theo đúng thứ tự gọi."""
    nguoc: list[tuple[str, dict]] = []
    for dong in _dong_nguoc(tep, tran):
        if b'"type":"assistant"' not in dong and b'"type":"user"' not in dong:
            continue
        try:
            d = json.loads(dong)
        except ValueError:
            continue
        if _la_luot_go_that(d):
            break
        if d.get("type") != "assistant":
            continue
        noi = (d.get("message") or {}).get("content")
        if isinstance(noi, list):
            for x in reversed(noi):
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    nguoc.append((str(x.get("name") or ""), x.get("input") if isinstance(x.get("input"), dict) else {}))
    return list(reversed(nguoc))


def _cham_bo_nho(ten: str, vao: dict, thu_muc: Path | None) -> bool:
    """Lần gọi công cụ này có GHI vào thư mục bộ nhớ không (Write/Edit vào memory/, hoặc lệnh Bash nhắm vào đó)."""
    goc = thu_muc.as_posix() if thu_muc is not None else None
    if ten in _CONG_CU_GHI:
        p = str(vao.get("file_path") or vao.get("notebook_path") or "").replace("\\", "/")
        return bool(p) and ((goc is not None and p.startswith(goc + "/")) or ("/.claude/projects/" in p and "/memory/" in p))
    if ten == "Bash":
        lenh = str(vao.get("command") or "").replace("\\", "/")
        return (("/.claude/projects/" in lenh and "/memory" in lenh) or "MEMORY.md" in lenh
                or (goc is not None and goc in lenh)
                or bool(re.search(r"bat_loi_dan_bac_si\.py\b[^\n]*--(?:xong|bo)\b", lenh)))
    return False


def ly_do_chan(du_lieu: dict) -> str:
    """Lời nhắc khi phải chặn dừng; chuỗi rỗng = cho dừng."""
    if not isinstance(du_lieu, dict) or du_lieu.get("stop_hook_active"):
        return ""
    if os.environ.get("EBM_KHONG_NHAC_BAN_GIAO") == "1" or os.environ.get("CLAUDE_CODE_REMOTE") == "true":
        return ""
    thu_muc = _bld.thu_muc_bo_nho()
    if thu_muc is None:
        return ""
    phan: list[str] = []
    phien = str(du_lieu.get("session_id") or "")
    cho = _bld.cho_chuan_hoa(thu_muc, phien) if phien else []
    if cho:
        ds = " · ".join(f"{m['ma']} «{m['trich'][:80]}{'…' if len(m['trich']) > 80 else ''}»" for m in cho[:3])
        phan.append(f"📝 {len(cho)} lời dặn/quyết định của bác sĩ trong phiên này CHƯA chuẩn hoá thành bộ nhớ: {ds}. "
                    "Ghi tệp memory feedback/project + 1 dòng MEMORY.md rồi "
                    "`python3 tools/bat_loi_dan_bac_si.py --xong <mã> --tep <tệp.md>`; không phải lời dặn ⇒ `--bo <mã> --ly-do \"…\"`.")
    tep = Path(str(du_lieu.get("transcript_path") or "")).expanduser()
    if tep.is_file():
        cc = cong_cu_luot_cuoi(tep)
        giao = [i for i, (t, v) in enumerate(cc) if t == "Bash" and la_giao_viec(str(v.get("command") or ""))]
        # Tính TỪ lần giao cuối (kể cả chính nó): `git push && cat >> memory/…` là giao rồi ghi trong cùng một lệnh.
        if giao and not any(_cham_bo_nho(t, v, thu_muc) for t, v in cc[giao[-1]:]):
            phan.append("🧠 Lượt này đã GIAO việc (gh pr create/merge hoặc git push) mà sau đó CHƯA ghi bàn giao bộ nhớ "
                        "(CLAUDE.md §0.12): 3–5 dòng đã làm · còn gì · nguyên văn quyết định bác sĩ · bẫy → tệp chủ đề + "
                        "1 dòng MEMORY.md. Đã ghi đủ ở lượt trước / việc dở chưa đổi gì thì kết thúc lượt.")
    if not phan:
        return ""
    return " ".join(phan) + " (Nhắc MỘT lần — tools/nhac_ban_giao_cuoi_luot.py.)"


def main() -> int:
    try:
        du_lieu = json.loads(sys.stdin.read() or "{}")
        ly_do = ly_do_chan(du_lieu)
        if ly_do:
            print(json.dumps({"decision": "block", "reason": ly_do}, ensure_ascii=False))
    except Exception:  # noqa: BLE001 — hook nhắc tuyệt đối không được làm kẹt phiên
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
