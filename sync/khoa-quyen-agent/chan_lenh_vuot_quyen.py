#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hook PreToolUse (Bash): chặn lệnh vượt thẩm quyền của agent (QĐ-3, lựa chọn A).

Claude Code gửi JSON vào stdin; hook trả JSON `permissionDecision: deny` khi lệnh THI HÀNH một
trong các việc chỉ bác sĩ được làm, và im lặng (mã 0) khi không. Tệp chạy độc lập, chỉ dùng thư
viện chuẩn, vì nó được chép ra ngoài cây OneDrive.

Khớp theo LỆNH THI HÀNH, không khớp chuỗi trong cả câu lệnh: `grep -- --no-verify`,
`echo "approve_gate.py"` hay thân heredoc nhắc tên lệnh thì không bị chặn.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import shlex
import sys
from pathlib import Path

VET = Path(os.environ.get("EBM_KHOA_QUYEN_VET") or Path.home() / ".ebm-khoa-quyen" / "vet_chan.jsonl")
KHO_KHOA = ".ebm-secrets"
# chương trình đọc hoặc chép nội dung tệp; `ls`, `test`, `stat` không lộ nội dung nên để yên
DOC_TEP = {"cat", "less", "more", "head", "tail", "cp", "mv", "rsync", "scp", "openssl", "base64", "xxd", "od", "hexdump",
           "strings", "grep", "egrep", "fgrep", "rg", "sed", "awk", "cut", "tee", "source", ".", "vi", "vim", "nano",
           "open", "pbcopy", "ditto", "tar", "zip", "dd", "diff", "jq", "sort"}
VO_BOC = {"sudo", "env", "command", "builtin", "exec", "nohup", "time", "nice", "caffeinate", "xargs", "timeout", "gtimeout"}
DAU_NGAT = {";", "&&", "||", "|", "|&", "&", "(", ")", "{", "}", "!", "do", "then", "else", "elif", "if", "while", "until"}
GAN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\+?=")
THAY_LENH = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")
HEREDOC = re.compile(r"(?<!<)<<(-?)\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")


def bo_heredoc(lenh: str) -> tuple[str, list[str]]:
    """Tách thân heredoc khỏi câu lệnh. Thân gửi vào shell (`bash <<EOF`) được trả riêng để soi tiếp."""
    ra, than_shell, dong = [], [], lenh.split("\n")
    i = 0
    while i < len(dong):
        d = dong[i]
        ra.append(d)
        i += 1
        for m in HEREDOC.finditer(d):
            than = []
            while i < len(dong):
                x = dong[i].lstrip("\t") if m.group(1) else dong[i]
                i += 1
                if x.rstrip() == m.group(3):
                    break
                than.append(x)
            truoc = re.split(r"[;&|]", d[:m.start()])[-1].split()
            if any(Path(t).name in ("bash", "sh", "zsh") for t in truoc):
                than_shell.append("\n".join(than))
    return "\n".join(ra), than_shell


def tach(lenh: str) -> list[list[str]]:
    """Câu lệnh → danh sách lệnh đơn (mỗi lệnh là danh sách từ đã bỏ nháy)."""
    lenh = lenh.replace("\\\n", " ")
    ra: list[list[str]] = []
    for dong in _dong(lenh):
        lx = shlex.shlex(dong, posix=True, punctuation_chars="();<>|&")
        lx.whitespace_split = True
        lx.commenters = ""            # chú thích đã được `_dong` bỏ
        cu: list[str] = []
        try:
            tu = list(lx)
        except ValueError:            # nháy hở: tách thô còn hơn bỏ qua
            tu = dong.split()
        for t in tu:
            if t in DAU_NGAT or (t and set(t) <= set(";&|()")):
                if cu:
                    ra.append(cu)
                cu = []
            else:
                cu.append(t)
        if cu:
            ra.append(cu)
    return ra


def _dong(lenh: str) -> list[str]:
    """Cắt theo xuống dòng nằm NGOÀI nháy (thông điệp commit nhiều dòng vẫn là một từ), bỏ chú thích."""
    ra, cu, nhay, thoat, chu_thich = [], [], "", False, False
    for c in lenh:
        if chu_thich and c != "\n":
            continue
        chu_thich = False
        if not thoat and not nhay and c == "#" and (not cu or cu[-1].isspace() or cu[-1] in ";&|("):
            chu_thich = True
            continue
        if thoat:
            thoat = False
        elif c == "\\" and nhay != "'":
            thoat = True
        elif nhay:
            if c == nhay:
                nhay = ""
        elif c in "'\"":
            nhay = c
        elif c == "\n":
            ra.append("".join(cu))
            cu = []
            continue
        cu.append(c)
    ra.append("".join(cu))
    return ra


def than(tu: list[str]) -> tuple[list[str], list[str]]:
    """(biến môi trường gán trước lệnh, lệnh thật sau khi bỏ vỏ `env`, `sudo`, `time`…)."""
    gan: list[str] = []
    i = 0
    while i < len(tu):
        t = tu[i]
        if GAN.match(t):
            gan.append(t)
        elif Path(t).name in VO_BOC and t not in (".",):
            i += 1
            while i < len(tu) and (tu[i].startswith("-") or re.fullmatch(r"\d+[smh]?", tu[i])):
                i += 1
            continue
        else:
            break
        i += 1
    return gan, tu[i:]


def _soi_git(doi: list[str]) -> str | None:
    i = 0
    while i < len(doi) and doi[i].startswith("-"):
        if doi[i] in ("-c", "--config-env") and i + 1 < len(doi):
            if doi[i + 1].lower().startswith("core.hookspath"):
                return "bo_pre_commit"
            i += 1
        elif doi[i] in ("-C", "--git-dir", "--work-tree"):
            i += 1
        i += 1
    if i >= len(doi):
        return None
    lenh_con, con = doi[i], doi[i + 1:]
    co = con[:con.index("--")] if "--" in con else con
    if lenh_con in ("commit", "push", "merge", "am", "rebase", "cherry-pick", "revert", "pull") and "--no-verify" in co:
        return "bo_pre_commit"
    if lenh_con == "commit":
        for t in _co_ngan(co, {"m", "F", "C", "c", "t", "S", "u"}):
            if t == "n":
                return "bo_pre_commit"
    if lenh_con == "push":
        if any(t == "--force" or t.startswith("--force-with-lease") or t == "--mirror" for t in co):
            return "day_de"
        if "f" in _co_ngan(co, {"o"}):
            return "day_de"
        if any(t.startswith("+") and len(t) > 1 for t in co):
            return "day_de"
    return None


def _co_ngan(co: list[str], nhan_gia_tri: set[str]) -> list[str]:
    """Các cờ một chữ, kể cả gộp (`-anm`); dừng ở cờ nhận giá trị."""
    ra = []
    for t in co:
        if re.fullmatch(r"-[A-Za-z].*", t) and not t.startswith("--"):
            for ch in t[1:]:
                ra.append(ch)
                if ch in nhan_gia_tri:
                    break
    return ra


def soi(lenh: str, sau: int = 0) -> str | None:
    """Mã luật bị phạm, hoặc None."""
    if sau > 3:
        return None
    chinh, than_shell = bo_heredoc(lenh)
    for t in than_shell:
        ma = soi(t, sau + 1)
        if ma:
            return ma
    for con in THAY_LENH.findall(_bo_nhay(chinh)):
        ma = soi(con[0] or con[1], sau + 1)
        if ma:
            return ma
    for tu in tach(chinh):
        gan, cau = than(tu)
        if any(re.fullmatch(r"EBM_ED1_BAT_BUOC=0*", g) for g in gan):
            return "tat_ed25519"
        if not cau:
            continue
        ten, doi = Path(cau[0]).name, cau[1:]
        if ten in ("export", "declare", "typeset", "setenv") and re.search(
                r"\bEBM_ED1_BAT_BUOC[= ]0*$", " ".join(doi)):
            return "tat_ed25519"
        if ten in ("bash", "sh", "zsh", "eval"):
            con = " ".join(doi) if ten == "eval" else next(
                (doi[k + 1] for k, d in enumerate(doi[:-1]) if re.fullmatch(r"-[a-z]*c", d)), None)
            if con:
                ma = soi(con, sau + 1)
                if ma:
                    return ma
            if ten != "eval" and doi and Path(doi[0]).name == "approve_gate.py":
                return "ky_cong"
        if ten == "git":
            ma = _soi_git(doi)
            if ma:
                return ma
        if _la_ky_cong(ten, doi):
            return "ky_cong"
        if ten in DOC_TEP and any(KHO_KHOA in d for d in doi):
            return "doc_khoa"
    if re.search(r"<\s*\S*" + re.escape(KHO_KHOA) + "/", _bo_nhay(chinh)):
        return "doc_khoa"
    return None


def _bo_nhay(s: str) -> str:
    return re.sub(r"'[^']*'", "", s)


def _la_ky_cong(ten: str, doi: list[str]) -> bool:
    if ten == "approve_gate.py":
        kich, sau = True, doi
    elif re.fullmatch(r"python[0-9.]*|pypy3?|uv", ten):
        k = 0
        while k < len(doi) and doi[k].startswith("-") and doi[k] not in ("-m", "-c"):
            k += 2 if doi[k] in ("-W", "-X") else 1
        if k < len(doi) and doi[k] == "-m":
            kich = k + 1 < len(doi) and doi[k + 1].split(".")[-1] == "approve_gate"
            sau = doi[k + 2:]
        else:
            kich = k < len(doi) and Path(doi[k]).name == "approve_gate.py"
            sau = doi[k + 1:]
    else:
        return False
    return kich and not ({"-h", "--help"} & set(sau))


LY_DO = {
    "ky_cong": "Ký cổng là việc của người có vai. Hãy chuẩn bị gói ký rồi đưa lệnh để bác sĩ tự chạy ở Terminal.",
    "bo_pre_commit": "Không được bỏ qua pre-commit/pre-push. Sửa đúng lỗi mà chốt báo rồi commit lại.",
    "day_de": "Không được đẩy đè lịch sử nhánh. Tạo commit mới; thật sự cần đẩy đè thì bác sĩ tự chạy.",
    "tat_ed25519": "Không được tắt yêu cầu chữ ký Ed25519 của đề tài thật.",
    "doc_khoa": "Không được đọc hay chép tệp trong ~/.ebm-secrets.",
}


def ghi_vet(ma: str, vao: dict) -> None:
    """Một dòng vết cho mỗi lần chặn. Không ghi nguyên câu lệnh vì có thể chứa bí mật."""
    try:
        VET.parent.mkdir(parents=True, exist_ok=True)
        dong = {"luc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"), "luat": ma,
                "phien": str(vao.get("session_id", ""))[:40], "thu_muc": Path(str(vao.get("cwd", ""))).name}
        with VET.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(dong, ensure_ascii=False) + "\n")
    except OSError:
        pass                          # không ghi được vết thì vẫn phải chặn


def main() -> int:
    try:
        vao = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        lenh = vao["tool_input"]["command"]
    except (ValueError, KeyError, TypeError):
        return 0                      # không phải lượt gọi Bash hợp lệ: để luật khác quyết
    ma = soi(str(lenh))
    if not ma:
        return 0
    ghi_vet(ma, vao)
    ra = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                 "permissionDecisionReason": f"[khoá quyền agent · {ma}] {LY_DO[ma]}"}}
    sys.stdout.buffer.write(json.dumps(ra, ensure_ascii=False).encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
