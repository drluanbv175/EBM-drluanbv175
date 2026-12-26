#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HOOK Stop — nhắc ghi bộ nhớ TRƯỚC khi agent dừng lượt (30/11/2026, mắt xích 2 của bộ tự ghi nhớ).

VÌ SAO CÓ. Luật §0.12 («xong MỖI việc ghi bàn giao 3–5 dòng») và lời dặn bác sĩ đều chỉ là CHỮ: agent quên thì phiên sau
mất. Bác sĩ (30/11/2026) muốn ghi nhớ TỰ ĐỘNG. Hook này là cái chốt cuối lượt: nó chặn agent dừng MỘT lần (Claude Code
đặt `stop_hook_active` cho lần dừng kế tiếp ⇒ không bao giờ lặp vô hạn) khi:
  1. còn mục `[ ]` trong sổ `so-loi-dan-tu-bat.md` do CHÍNH phiên này bắt (bat_loi_dan_bac_si.py) — lời dặn chưa thành
     tệp memory;
  2. lượt này đã GIAO việc (`gh pr create`, `gh pr merge`, `git push`) mà SAU lần giao cuối không có lần ghi nào vào bộ nhớ
     — bàn giao §0.12 chưa ghi. «Ghi» gồm tệp trong thư mục bộ nhớ ở máy VÀ công cụ bộ nhớ trên máy chủ (`_GHI_MAY_CHU`).
  3. (08/12/2026) BÁO CÁO cuối lượt xếp việc cho bác sĩ trái NTD-00 — dưới tiêu đề «Còn cần/chờ bác sĩ» (kể cả dòng
     «- Vẫn chờ lời bác sĩ: …») có mục KHÔNG gắn mã thẩm quyền `TQ-01…TQ-15` (`sync/nguyen-tac-duyet.json`), hoặc mục ĐÃ
     trình ở lượt trước mà không ghi «(mới: …)», hoặc dùng cụm §0.10 cấm («phần của bác sĩ»…). Ca gốc 08/12: ba báo cáo
     liền nhắc «PMID 40905426: bác sĩ tự đọc» dù mục đó `notyet`, cổng PASS, không quyết định nào phụ thuộc — bác sĩ hỏi
     «tại sao vẫn những câu hỏi lặp lại, hệ thống được xây dựng có được ghi nhớ không». Luật có trong bộ nhớ nhưng chỉ là
     CHỮ; `nguyen_tac_duyet.py kiem-hom` kiểm dòng 👤 của hòm việc, KHÔNG kiểm báo cáo trong chat ⇒ chốt này.
Không thuộc các trường hợp trên ⇒ im lặng, mã 0, không tốn token.

ĐỌC TRANSCRIPT. Tệp jsonl của phiên có thể vài trăm MB (đo 30/11: 448 MB) ⇒ đọc NGƯỢC từng khối 1 MB từ cuối, chỉ
`json.loads` các dòng có `"type":"assistant"`/`"type":"user"`, dừng ở lượt gõ thật gần nhất (tin `user` dạng chuỗi, bỏ
qua bản tóm tắt nén ngữ cảnh). Trần 64 MB: lượt dài hơn thì chỉ xét phần đã đọc (không bịa phần chưa đọc).

Không chặn mắt xích 1–2: phiên Cloud (`CLAUDE_CODE_REMOTE=true` — bộ nhớ không bền ở đó, repo gốc PUBLIC nên không đưa bộ
nhớ vào git); không thấy thư mục bộ nhớ (⚪). Mắt xích 3 chạy cả ở Cloud (báo cáo lặp việc ở đâu cũng là lỗi). Tắt tất cả:
biến EBM_KHONG_NHAC_BAN_GIAO=1. Mọi lỗi ⇒ im lặng, mã 0: hook nhắc không bao giờ được làm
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
# Bộ nhớ trên MÁY CHỦ (vá 26/12/2026): từ 24/12 phiên ghi bàn giao bằng các công cụ này, không tệp nào ở máy đổi ⇒ bản cũ không
# thấy và nhắc oan ở mỗi lần dừng. Chỉ kể lần ĐÃ LƯU: kết quả thật mở đầu bằng «Saved»; «Not saved», xung đột phiên bản, lỗi,
# hay lời mời thêm vào tuỳ chọn claude.ai (đối số `store`) đều chưa lưu gì vào bộ nhớ của dự án.
_GHI_MAY_CHU = {"mcp__memory__memory_write", "mcp__memory__memory_append", "mcp__memory__memory_str_replace"}
_DA_LUU = "Saved"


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
    """(tên công cụ, input) của LƯỢT CUỐI theo đúng thứ tự gọi; lần lưu bộ nhớ máy chủ KHÔNG thành thì không kể."""
    nguoc: list[tuple[str, dict]] = []
    ket_qua: dict[str, str] = {}        # đọc ngược nên kết quả đến TRƯỚC lần gọi của nó; chỉ giữ vài chữ đầu
    for dong in _dong_nguoc(tep, tran):
        if b'"type":"assistant"' not in dong and b'"type":"user"' not in dong:
            continue
        try:
            d = json.loads(dong)
        except ValueError:
            continue
        if _la_luot_go_that(d):
            break
        noi = (d.get("message") or {}).get("content")
        for x in reversed(noi) if isinstance(noi, list) else ():
            if not isinstance(x, dict):
                continue
            if x.get("type") == "tool_result":
                chu = x.get("content")
                ket_qua[str(x.get("tool_use_id"))] = (chu if isinstance(chu, str) else " ".join(_van_ban(chu)))[:40]
            elif x.get("type") == "tool_use" and d.get("type") == "assistant":
                ten = str(x.get("name") or "")
                if ten in _GHI_MAY_CHU and not ket_qua.get(str(x.get("id")), "").lstrip().startswith(_DA_LUU):
                    continue
                nguoc.append((ten, x.get("input") if isinstance(x.get("input"), dict) else {}))
    return list(reversed(nguoc))


def _cham_bo_nho(ten: str, vao: dict, thu_muc: Path | None) -> bool:
    """Lần gọi này có GHI vào bộ nhớ không (công cụ bộ nhớ máy chủ, Write/Edit vào memory/, hoặc lệnh Bash nhắm vào đó)."""
    if ten in _GHI_MAY_CHU:
        return not vao.get("store")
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


# ── Mắt xích 3: báo cáo xếp việc cho bác sĩ (NTD-00 · §0.10) ───────────────────────────────────────────────────────────
# Tiêu đề: «Còn cần bác sĩ», «Còn chờ bác sĩ», «Vẫn chờ lời bác sĩ: …» — có thể đứng sau «#», «**», hoặc là một dòng mục «- ».
TIEU_DE_VIEC_BS = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?(?:#{1,6}[ \t]*)?(?:\*\*|__)?[ \t]*(?:còn|vẫn)[ \t]+(?:cần|chờ|đợi)"
                             r"[ \t]+(?:lời[ \t]+)?bác[ \t]+sĩ\b(?P<duoi>.*)$", re.I)
_MUC = re.compile(r"^(?:[-*+]|\d+[.)])[ \t]+(?P<noi>\S.*)$")
MA_TQ = re.compile(r"\bTQ-(?:0[1-9]|1[0-5])\b")
CUM_CAM = re.compile(r"phần của bác sĩ|việc còn lại cho người|máy không làm thay được", re.I)
MOI = re.compile(r"\(\s*mới\s*:", re.I)
TRAN_LAP = 16 << 20


def muc_viec_bac_si(van: str) -> list[str]:
    """Các MỤC một báo cáo xếp cho bác sĩ: chữ đứng liền sau tiêu đề «Còn cần/chờ bác sĩ» trên cùng dòng, và mọi dòng mục
    cấp 1 ngay dưới tiêu đề (dòng con thụt lề gộp vào mục trước; một dòng trống giữa hai mục không cắt khối)."""
    ra: list[str] = []
    dong = van.splitlines()
    i = 0
    while i < len(dong):
        m = TIEU_DE_VIEC_BS.match(dong[i])
        if not m or re.match(r"[\s*_:]*kiểm\s+chứng", m.group("duoi"), re.I):
            i += 1
            continue
        duoi = re.sub(r"^[\s*_:：.—–-]+|[\s*_]+$", "", m.group("duoi"))
        if re.search(r"\w", duoi):
            ra.append(duoi)
        j = i + 1
        while j < len(dong) and not dong[j].strip():
            j += 1
        while j < len(dong):
            d = dong[j]
            mm = _MUC.match(d)
            if mm and not TIEU_DE_VIEC_BS.match(d):
                ra.append(mm.group("noi").strip())
            elif d[:1] in (" ", "\t") and d.strip() and ra:
                ra[-1] += " " + d.strip()
            elif not d.strip() and j + 1 < len(dong) and (_MUC.match(dong[j + 1]) or dong[j + 1][:1] in (" ", "\t")):
                pass
            else:
                break
            j += 1
        i = max(j, i + 1)
    return ra


def _khoa(muc: str) -> str:
    """Khoá so trùng một mục: bỏ phần «(mới: …)» rồi chuẩn hoá — cùng việc nhắc lại kèm tin mới vẫn khớp khoá cũ."""
    muc = re.sub(r"\(\s*mới\s*:[^)]*\)", " ", muc, flags=re.I)
    return re.sub(r"[\W_]+", " ", muc.lower()).strip()[:80]


def _van_ban(noi) -> list[str]:
    return [str(x.get("text") or "") for x in noi if isinstance(x, dict) and x.get("type") == "text"] \
        if isinstance(noi, list) else []


def bao_cao_va_da_trinh(tep: Path, tran: int = TRAN_LAP) -> tuple[str, set[str]]:
    """(chữ báo cáo CUỐI lượt — phần text sau lần gọi công cụ cuối, khoá các mục «việc cho bác sĩ» đã trình ở các lượt TRƯỚC)."""
    cuoi: list[str] = []
    xong_cuoi = False
    qua_ranh = False
    da: set[str] = set()
    for dong in _dong_nguoc(tep, tran):
        if b'"type":"assistant"' not in dong and b'"type":"user"' not in dong:
            continue
        try:
            d = json.loads(dong)
        except ValueError:
            continue
        if _la_luot_go_that(d):
            qua_ranh = True
            xong_cuoi = True
            continue
        if d.get("type") != "assistant":
            continue
        noi = (d.get("message") or {}).get("content")
        if qua_ranh:
            for v in _van_ban(noi):
                da.update(_khoa(m) for m in muc_viec_bac_si(v))
            continue
        if xong_cuoi or not isinstance(noi, list):
            continue
        for x in reversed(noi):
            if isinstance(x, dict) and x.get("type") == "tool_use":
                xong_cuoi = True
                break
            if isinstance(x, dict) and x.get("type") == "text":
                cuoi.insert(0, str(x.get("text") or ""))
    return "\n".join(cuoi), da


def loi_bao_cao(van: str, da_trinh: set[str] | None = None) -> str:
    """Lời nhắc khi báo cáo cuối lượt xếp việc cho bác sĩ trái NTD-00/§0.10; chuỗi rỗng = đạt."""
    if not van.strip():
        return ""
    muc = muc_viec_bac_si(van)
    thieu = [m for m in muc if not MA_TQ.search(m)]
    lap = [m for m in muc if da_trinh and _khoa(m) in da_trinh and not MOI.search(m)]
    cam = sorted({c.lower() for c in CUM_CAM.findall(van)})
    if not (thieu or lap or cam):
        return ""
    def _ds(xs: list[str]) -> str:
        return " · ".join(f"«{x[:70]}{'…' if len(x) > 70 else ''}»" for x in xs[:3])
    phan = []
    if thieu:
        phan.append(f"{len(thieu)} mục không gắn mã thẩm quyền TQ-xx: {_ds(thieu)}")
    if lap:
        phan.append(f"{len(lap)} mục đã trình ở lượt trước mà không có thông tin mới: {_ds(lap)}")
    if cam:
        phan.append("dùng cụm §0.10 cấm: " + ", ".join(f"«{c}»" for c in cam))
    return ("🧭 Báo cáo cuối lượt xếp việc cho bác sĩ trái NTD-00 (sync/nguyen-tac-duyet.json) — " + "; ".join(phan) + ". "
            "Đo gốc trước: có cổng/quyết định nào ĐANG phụ thuộc mục đó không. Không thuộc 15 loại TQ hoặc không có gì phụ "
            "thuộc ⇒ máy quyết và báo «máy đã quyết: …»; thuộc TQ ⇒ ghi mã TQ-xx ở chính dòng đó; đã trình rồi ⇒ không nhắc "
            "lại, trừ khi có thông tin mới (ghi «(mới: …)»). Sửa báo cáo rồi kết thúc lượt.")


def ly_do_chan(du_lieu: dict) -> str:
    """Lời nhắc khi phải chặn dừng; chuỗi rỗng = cho dừng."""
    if not isinstance(du_lieu, dict) or du_lieu.get("stop_hook_active"):
        return ""
    if os.environ.get("EBM_KHONG_NHAC_BAN_GIAO") == "1":
        return ""
    phan: list[str] = []
    tep = Path(str(du_lieu.get("transcript_path") or "")).expanduser()
    van, da_trinh = bao_cao_va_da_trinh(tep) if tep.is_file() else ("", set())
    cuoi = du_lieu.get("last_assistant_message")
    loi = loi_bao_cao(cuoi if isinstance(cuoi, str) and cuoi.strip() else van, da_trinh)
    if loi:
        phan.append(loi)
    thu_muc = _bld.thu_muc_bo_nho() if os.environ.get("CLAUDE_CODE_REMOTE") != "true" else None
    if thu_muc is None:
        return (" ".join(phan) + " (Nhắc MỘT lần — tools/nhac_ban_giao_cuoi_luot.py.)") if phan else ""
    phien = str(du_lieu.get("session_id") or "")
    cho = _bld.cho_chuan_hoa(thu_muc, phien) if phien else []
    if cho:
        ds = " · ".join(f"{m['ma']} «{m['trich'][:80]}{'…' if len(m['trich']) > 80 else ''}»" for m in cho[:3])
        phan.append(f"📝 {len(cho)} lời dặn/quyết định của bác sĩ trong phiên này CHƯA chuẩn hoá thành bộ nhớ: {ds}. "
                    "Ghi tệp memory feedback/project + 1 dòng MEMORY.md rồi "
                    "`python3 tools/bat_loi_dan_bac_si.py --xong <mã> --tep <tệp.md>`; không phải lời dặn ⇒ `--bo <mã> --ly-do \"…\"`.")
    if tep.is_file():
        cc = cong_cu_luot_cuoi(tep)
        giao = [i for i, (t, v) in enumerate(cc) if t == "Bash" and la_giao_viec(str(v.get("command") or ""))]
        # Tính TỪ lần giao cuối (kể cả chính nó): `git push && cat >> memory/…` là giao rồi ghi trong cùng một lệnh.
        if giao and not any(_cham_bo_nho(t, v, thu_muc) for t, v in cc[giao[-1]:]):
            phan.append("🧠 Lượt này đã GIAO việc (gh pr create/merge hoặc git push) mà sau đó CHƯA ghi bàn giao bộ nhớ "
                        "(CLAUDE.md §0.12): 3–5 dòng đã làm · còn gì · nguyên văn quyết định bác sĩ · bẫy → tệp chủ đề + "
                        "1 dòng MEMORY.md, hoặc công cụ `memory_append`/`memory_write` khi phiên dùng bộ nhớ trên máy chủ. "
                        "Đã ghi đủ ở lượt trước / việc dở chưa đổi gì thì kết thúc lượt.")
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
