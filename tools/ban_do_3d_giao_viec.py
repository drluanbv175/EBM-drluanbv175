#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ban_do_3d_giao_viec.py — chạy agent THẬT từ bản đồ 3D và canh hồ sơ đổi để đo lại (bác sĩ 27/12/2026: «Trạng thái tự
cập nhật giúp tôi và Giao trực tiếp trong bản đồ 3D»). Dùng bởi `ban_do_3d_nghien_cuu.py --mo`, không chạy riêng.

Ranh giới: agent chạy bằng Claude Code nền với gói đăng ký của máy (bỏ mọi khoá API khỏi môi trường), chế độ quyền `auto`,
không có người trả lời hộp hỏi quyền nên việc nào phải hỏi thì bị từ chối. Lệnh ký, xác nhận cổng, duyệt đặc tả, phát khoá,
gọi API tính tiền và đọc kho khoá bị chặn ở `CAM`, không trông vào lời dặn trong câu giao."""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

CAM = [
    "Bash(*approve_gate*)", "Bash(*ky_mot_lan*--ky*)", "Bash(*xac_nhan_lai_cong*)", "Bash(*chay_sap_g6.py*duyet*)", "Bash(*de_xuat_g0_g1.py*chot*)",
    "Bash(*api_khi_can*)", "Bash(*--goi-api*)", "Bash(*Phat Khoa*)", "Bash(*ebm-secrets*)", "Bash(*--no-verify*)",
    "Bash(*ghi_duyet_the_tuan*)", "Bash(*nguyen_tac_duyet.py*ghi-duyet*)", "Read(~/.ebm-secrets/**)",
]
LOI_NEN = ("Bạn là người duy nhất nói với bác sĩ: các cổng không gặp chủ nhiệm. Agent cổng báo vướng hay hỏi thì bạn xử lý trước, "
           "không chuyển nguyên lời lên. Đang cần bác sĩ trả lời mới làm tiếp được thì mở đầu dòng câu hỏi bằng «CẦN BÁC SĨ TRẢ LỜI:». "
           "Bạn đang được giao việc từ bản đồ 3D của hệ nghiên cứu; bạn CHÍNH LÀ agent được nêu tên, không gọi lại chính mình. "
           "Không có người ngồi trả lời giữa chừng: cần bác sĩ quyết thì dừng, viết câu hỏi rõ ràng ở cuối, bác sĩ sẽ trả lời "
           "tiếp trong cùng cuộc này. Việc bị từ chối quyền thì ghi lại, không tìm đường vòng. Báo cáo cuối bằng tiếng Việt, "
           "ngắn, nêu: đã làm gì, kết quả kiểm, còn gì chờ người. Bác sĩ chỉ thấy câu trả lời CUỐI CÙNG của bạn: nếu hook hay "
           "hệ thống nhắc thêm việc sau khi bạn đã báo cáo thì xử lý xong phải viết lại TRỌN báo cáo, không nói về hook.")
CAN_TRA_LOI = "CẦN BÁC SĨ TRẢ LỜI:"
DIEU_KIEN_XONG = "XONG KHI"  # đầu mục của phiếu giao đủ (phieu.js)
TOI_VONG = 3        # số lần tự giao tiếp khi đo lại vẫn còn việc của agent
TOI_DA = 2          # số việc chạy cùng lúc; mỗi đề tài tối đa một
GIU_SU_KIEN = 600
NOI_BO = {"SubagentHandback", "ToolSearch", "TodoWrite", "SendUserMessage"}  # việc nội bộ, không đáng hiện cho bác sĩ


def dang_hoi(chu: str) -> bool:
    """Agent dừng để hỏi bác sĩ: có một dòng mở đầu bằng CAN_TRA_LOI."""
    return bool(re.search(rf"^\W*{CAN_TRA_LOI}", chu, re.M))


def tep_nhat_ky(goc: Path) -> Path:
    return goc / "state" / "giao-viec-3d.jsonl"


def moi_truong(goc_mt: Dict[str, str]) -> Dict[str, str]:
    """Môi trường sạch: bỏ biến của phiên Claude đang mở máy chủ và mọi khoá API, giữ thư mục cấu hình của bác sĩ."""
    ra = {k: v for k, v in goc_mt.items() if k == "CLAUDE_CONFIG_DIR" or not re.match(r"(CLAUDE|ANTHROPIC|AWS_BEARER)", k)}
    ra["PYTHONUTF8"] = "1"
    return ra


def _ten_viec(ten: str, vao: Dict[str, Any]) -> str:
    """Một câu ngắn cho người đọc về công cụ agent vừa dùng."""
    if vao.get("description"):
        return str(vao["description"])[:140]
    tep = Path(str(vao.get("file_path") or vao.get("path") or "")).name
    nhan = {"Read": "Đọc", "Edit": "Sửa", "Write": "Viết", "NotebookEdit": "Sửa", "Grep": "Tìm trong", "Glob": "Tìm tệp",
            "Bash": "Chạy lệnh", "WebFetch": "Đọc trang mạng", "WebSearch": "Tìm trên mạng", "Skill": "Dùng quy trình"}.get(ten)
    return f"{nhan} {tep}".strip() if nhan else "Dùng công cụ " + ten.split("__")[-1].replace("_", " ")


class PhienDich:
    """Đổi dòng stream-json của Claude Code thành sự kiện cho cảnh: giao · làm · xong · nói. Dòng lạ thì bỏ qua."""

    def __init__(self, chinh: str) -> None:
        self.chinh = chinh
        self.con: Dict[str, str] = {}     # tool_use_id của lượt gọi agent con → tên agent con
        self.nen: set = set()             # lượt chạy nền: kết quả trả ngay KHÔNG phải là xong
        self.phien: Optional[str] = None
        self.ket: Optional[Dict[str, Any]] = None

    def dong(self, tho: str) -> List[Dict[str, Any]]:
        try:
            d = json.loads(tho)
        except ValueError:
            return []
        if not isinstance(d, dict):
            return []
        self.phien = d.get("session_id") or self.phien
        ai = self.con.get(d.get("parent_tool_use_id") or "", self.chinh)
        loai, ra = d.get("type"), []
        if loai == "system" and d.get("subtype") == "task_notification":
            ma = d.get("tool_use_id")
            if ma in self.con and ma in self.nen:
                self.nen.discard(ma)
                ra.append({"loai": "xong", "ai": self.con[ma], "den": self.chinh})
        elif loai in ("assistant", "user"):
            nd = (d.get("message") or {}).get("content")
            for k in nd if isinstance(nd, list) else []:
                if not isinstance(k, dict):
                    continue
                if k.get("type") == "tool_use":
                    vao = k.get("input") if isinstance(k.get("input"), dict) else {}
                    if k.get("name") in ("Agent", "Task"):
                        den = str(vao.get("subagent_type") or "general-purpose")
                        self.con[k["id"]] = den
                        ra.append({"loai": "giao", "ai": ai, "den": den, "chu": str(vao.get("description") or "")[:140]})
                    elif k.get("name") not in NOI_BO and not str(k.get("name")).startswith("mcp__ccd_"):
                        ra.append({"loai": "lam", "ai": ai, "chu": _ten_viec(str(k.get("name")), vao)})
                elif k.get("type") == "text" and loai == "assistant" and str(k.get("text")).strip():
                    ra.append({"loai": "noi", "ai": ai, "chu": str(k["text"]).strip()[:1500]})
                elif k.get("type") == "tool_result" and k.get("tool_use_id") in self.con:
                    ma, tu = k["tool_use_id"], d.get("tool_use_result")
                    if isinstance(tu, dict) and (tu.get("isAsync") or tu.get("status") == "async_launched"):
                        self.nen.add(ma)
                    else:
                        ra.append({"loai": "xong", "ai": self.con[ma], "den": ai})
        elif loai == "result":
            self.ket = {"hong": bool(d.get("is_error")), "van_ban": str(d.get("result") or d.get("subtype") or "")[:30000],
                        "bi_chan": [_ten_viec(str(x.get("tool_name")), x.get("tool_input") or {})
                                    for x in d.get("permission_denials") or [] if isinstance(x, dict)][:12]}
        return ra


class GiaoViec:
    """Giữ các việc đang giao. Mọi việc bị dừng khi máy chủ tắt."""

    def __init__(self, goc: Path, lenh: Optional[List[str]] = None,
                 con_viec: Optional[Callable[[str, str], Optional[List[str]]]] = None) -> None:
        self.goc = goc
        self.con_viec = con_viec or (lambda _s, _c: None)  # (đề tài, cổng được giao) → việc agent còn nợ; None = không đo được
        self.lenh = lenh or [shutil.which("claude") or str(Path.home() / ".local" / "bin" / "claude")]
        self.viec: Dict[str, Dict[str, Any]] = {}
        self.khoa = threading.Lock()

    def giao(self, agent: str, study: str, loi: str, tiep: Optional[str] = None, cong: str = "") -> str:
        """Bắt đầu một việc (hoặc nói tiếp trong việc cũ). Trả mã việc; không nhận được ⇒ ValueError kèm lý do cho bác sĩ."""
        if not isinstance(loi, str) or not 3 <= len(loi.strip()) <= 16000:
            raise ValueError("Lời giao đang trống hoặc quá dài.")
        with self.khoa:
            chay = [v for v in self.viec.values() if not v["xong"]]
            if any(v["study"] == study for v in chay):
                raise ValueError("Đề tài này đang có một việc chạy. Đợi xong hoặc bấm Dừng rồi giao tiếp.")
            if len(chay) >= TOI_DA:
                raise ValueError(f"Đang có {TOI_DA} việc chạy. Đợi một việc xong rồi giao tiếp.")
            # chỉ phiếu có điều kiện xong mới được máy tự giao tiếp; câu hỏi hay việc tự gõ thì trả lời xong là dừng
            phien, tu_tiep = None, bool(study) and DIEU_KIEN_XONG in loi
            if tiep is not None:
                cu = self.viec.get(tiep)
                if not cu or not cu["phien"]:
                    raise ValueError("Không còn cuộc cũ để nói tiếp. Giao thành việc mới.")
                agent, study, phien, cong = cu["agent"], cu["study"], cu["phien"], cu["cong"]
                tu_tiep = cu["tu_tiep"] and dang_hoi(cu["ket"]["van_ban"])  # trả lời câu agent hỏi thì việc cũ đi tiếp
            ma = secrets.token_hex(6)
            v = self.viec[ma] = {"id": ma, "agent": agent, "study": study, "loi": loi.strip(), "phien": phien, "xong": False, "cong": cong, "tu_tiep": tu_tiep,
                                 "bat_dau": time.time(), "su_kien": [], "ket": None, "dung": False, "p": None}
        try:
            v["p"] = self._mo(agent, phien)
        except OSError as e:
            with self.khoa:
                del self.viec[ma]
            raise ValueError("Không tìm thấy Claude Code trên máy này.") from e
        threading.Thread(target=self._theo, args=(v,), daemon=True).start()
        return ma

    def _mo(self, agent: str, phien: Optional[str]) -> "subprocess.Popen[str]":
        ds = [*self.lenh, "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "auto",
              "--permission-prompts", "none", "--agent", agent, "--append-system-prompt", LOI_NEN, "--disallowedTools", *CAM]
        if phien:
            ds += ["--resume", phien]
        return subprocess.Popen(ds, cwd=str(self.goc), env=moi_truong(dict(os.environ)), stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                                errors="replace", start_new_session=os.name != "nt")

    def _bao(self, v: Dict[str, Any], *sk: Dict[str, Any]) -> None:
        with self.khoa:
            for s in sk:
                v["su_kien"].append({**s, "n": (v["su_kien"][-1]["n"] + 1) if v["su_kien"] else 1})
            del v["su_kien"][:-GIU_SU_KIEN]

    def _theo(self, v: Dict[str, Any]) -> None:
        """Chạy tới khi hết việc của agent: xong một vòng thì MÁY đo lại, còn việc và có tiến triển thì giao tiếp cùng cuộc."""
        loi, truoc, het = v["loi"], None, ""
        for vong in range(TOI_VONG + 1):
            try:
                ket = self._mot_vong(v, loi)
            except Exception as e:  # noqa: BLE001 — hỏng giữa chừng phải báo hỏng, không để việc treo mãi
                ket = {"hong": True, "van_ban": f"Agent dừng giữa chừng: {type(e).__name__}", "bi_chan": []}
            if v["dung"] or ket["hong"] or not v["tu_tiep"] or dang_hoi(ket["van_ban"]):
                break
            self._bao(v, {"loai": "lam", "ai": v["agent"], "chu": "Máy đo lại xem còn việc không"})
            try:
                con = self.con_viec(v["study"], v["cong"])
            except Exception:  # noqa: BLE001
                con = None
            if con is None:
                het = "Máy chưa đo lại được phần việc này; không hiểu là đã đạt."
                break
            if not con:
                het = f"Máy đã đo lại: {v['cong'] or 'khâu đang mở'} không còn việc của agent."
                break
            if vong == TOI_VONG or (truoc is not None and not set(truoc) - set(con)):
                het = (f"Máy đã đo lại sau {vong + 1} vòng: còn {len(con)} việc chưa xong"
                       f"{'' if vong == TOI_VONG else ' và vòng vừa rồi không bớt được việc nào'}. Cần xem lại nguyên nhân:\n- " + "\n- ".join(con))
                break
            truoc = con
            loi = ("Máy vừa đo lại hồ sơ, vẫn còn việc của agent. Tìm nguyên nhân gốc và làm tiếp cho xong, không lặp lại cách "
                   "vừa không được, không nới chốt:\n- " + "\n- ".join(con))
            self._bao(v, {"loai": "noi", "ai": v["agent"], "chu": f"Còn {len(con)} việc, máy tự giao tiếp vòng {vong + 2}"})
            with self.khoa:
                if v["dung"]:
                    break
                try:
                    v["p"] = self._mo(v["agent"], v["phien"])
                except OSError:
                    het = "Không mở lại được agent để làm tiếp."
                    break
        if v["dung"]:
            ket = {**ket, "hong": True, "van_ban": "Bác sĩ đã dừng việc này. Phần đã sửa trước đó vẫn còn trên đĩa."}
        elif het:
            ket = {**ket, "van_ban": f"{ket['van_ban']}\n\n{het}", "da_do_lai": het}
        with self.khoa:
            v.update(ket=ket, xong=True, p=None, giay=round(time.time() - v["bat_dau"]))
        self._ghi_nhat_ky(v)

    def _mot_vong(self, v: Dict[str, Any], loi_giao: str) -> Dict[str, Any]:
        p, dich, loi = v["p"], PhienDich(v["agent"]), []
        t = threading.Thread(target=lambda: loi.extend(p.stderr.readlines()[-20:]), daemon=True)
        t.start()
        try:
            p.stdin.write(loi_giao)
            p.stdin.close()
        except OSError:
            pass
        for tho in p.stdout:
            sk = dich.dong(tho)
            with self.khoa:
                v["phien"] = dich.phien or v["phien"]
            self._bao(v, *sk)
        p.wait()
        t.join(2)
        return dich.ket or {"hong": True, "van_ban": "Agent dừng giữa chừng. " + "".join(loi)[-800:].strip(), "bi_chan": []}

    def _ghi_nhat_ky(self, v: Dict[str, Any]) -> None:
        try:
            tep = tep_nhat_ky(self.goc)
            tep.parent.mkdir(parents=True, exist_ok=True)
            with tep.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"luc": datetime.now().astimezone().isoformat(timespec="minutes"),
                                    **{k: v[k] for k in ("agent", "study", "loi", "phien", "giay", "ket")}}, ensure_ascii=False) + "\n")
        except OSError:
            pass

    def xem(self, ma: str, tu: int = 0) -> Optional[Dict[str, Any]]:
        with self.khoa:
            v = self.viec.get(ma)
            return v and {**{k: v[k] for k in ("id", "agent", "study", "loi", "xong", "ket")},
                          "giay": v.get("giay") or round(time.time() - v["bat_dau"]),
                          "su_kien": [s for s in v["su_kien"] if s["n"] > tu]}

    def dang_chay(self) -> List[str]:
        with self.khoa:
            return [k for k, v in self.viec.items() if not v["xong"]]

    def dung(self, ma: str) -> bool:
        """Dừng cả nhóm tiến trình của việc này; chỉ đụng tiến trình do chính bản đồ mở."""
        with self.khoa:
            v = self.viec.get(ma)
            if not v or v["xong"]:
                return False
            v["dung"], p = True, v["p"]
        if not p or p.poll() is not None:  # đang giữa hai vòng: cờ dừng là đủ
            return True
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, timeout=20)
            else:
                os.killpg(p.pid, signal.SIGTERM)
        except (OSError, subprocess.SubprocessError):
            p.terminate()
        return True

    def dung_het(self) -> None:
        for ma in self.dang_chay():
            self.dung(ma)


# ── Canh hồ sơ đổi ───────────────────────────────────────────────────────────────────────────────────────────────────
def dau_ho_so(thu_muc: Path) -> str:
    """Dấu của cả thư mục đề tài: đường dẫn, cỡ, giờ sửa. Không đọc nội dung (OneDrive có thể phải tải về)."""
    h = hashlib.sha256()
    for g, con, tep in os.walk(thu_muc):
        con[:] = sorted(c for c in con if not c.startswith("."))
        for t in sorted(tep):
            if t.startswith((".", "~$")):
                continue
            try:
                s = os.stat(os.path.join(g, t))
            except OSError:
                continue
            h.update(f"{os.path.relpath(os.path.join(g, t), thu_muc)}|{s.st_size}|{s.st_mtime_ns}\n".encode("utf-8", "replace"))
    return h.hexdigest()[:24]


class CanhHoSo:
    """Đo lại một đề tài khi hồ sơ đổi và đã YÊN một lúc, hoặc khi số đo quá cũ. Đo tuần tự từng đề tài cho nhẹ máy."""

    def __init__(self, de_tai: Callable[[], List[str]], thu_muc: Callable[[str], Path], so_do: Callable[[], Dict[str, Any]],
                 do: Callable[[str, str], None], yen: float = 40, cu: float = 6 * 3600, nghi: float = 600) -> None:
        self.de_tai, self.thu_muc, self.so_do, self.do = de_tai, thu_muc, so_do, do
        self.yen, self.cu, self.nghi = yen, cu, nghi
        self.thay: Dict[str, Any] = {}      # đề tài → (dấu đang thấy, thấy từ lúc nào)
        self.lan_do: Dict[str, float] = {}  # chống đo lặp nếu có thứ gì chạm hồ sơ liên tục
        self.dang_do: Optional[str] = None

    def can_do(self, study: str, luc: float) -> Optional[str]:
        """Dấu cần đo lúc này, hoặc None nếu chưa cần."""
        dau = dau_ho_so(self.thu_muc(study))
        cu = self.thay.get(study)
        if cu is None or cu[0] != dau:
            self.thay[study] = (dau, luc if cu else luc - self.yen)  # lần đầu mở bản đồ: không phải đợi yên
        so = self.so_do().get(study) or {}
        if luc - self.lan_do.get(study, -1e12) < self.nghi or luc - self.thay[study][1] < self.yen:
            return None
        try:
            tuoi = luc - datetime.fromisoformat(so["do_luc"]).timestamp()
        except (KeyError, TypeError, ValueError):
            return dau
        return dau if so.get("dau") != dau or tuoi > self.cu else None

    def mot_vong(self) -> None:
        for s in self.de_tai():
            dau = self.can_do(s, time.time())
            if dau:
                self.dang_do, self.lan_do[s] = s, time.time()
                try:
                    self.do(s, dau)
                finally:
                    self.dang_do = None

    def chay(self, dung: threading.Event, nhip: float = 15) -> None:
        while not dung.wait(0.5 if not self.thay else nhip):
            try:
                self.mot_vong()
            except Exception:  # noqa: BLE001 — một lần dò hỏng không được làm chết việc canh
                continue
