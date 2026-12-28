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
from typing import Any, Callable, Dict, List, Optional, Tuple

CAM = [
    "Bash(*approve_gate*)", "Bash(*ky_mot_lan*--ky*)", "Bash(*xac_nhan_lai_cong*)", "Bash(*chay_sap_g6.py*duyet*)", "Bash(*de_xuat_g0_g1.py*chot*)",
    "Bash(*api_khi_can*)", "Bash(*--goi-api*)", "Bash(*Phat Khoa*)", "Bash(*ebm-secrets*)", "Bash(*--no-verify*)",
    "Bash(*ghi_duyet_the_tuan*)", "Bash(*nguyen_tac_duyet.py*ghi-duyet*)", "Bash(*quyet_dinh_cho.py*xong*)", "Read(~/.ebm-secrets/**)",
    # máy chủ bản đồ và hộp xác nhận là của bác sĩ: agent không tự gọi, không tự bấm (28/12/2026)
    "Bash(*127.0.0.1:*)", "Bash(*localhost:*)", "Bash(*osascript*)", "Bash(*ghi_loi_bac_si*)", "Bash(*ghi_tra_loi*)",
]
LOI_NEN = ("Bạn là người duy nhất nói với bác sĩ: các cổng không gặp chủ nhiệm. Agent cổng báo vướng hay hỏi thì bạn xử lý trước, "
           "không chuyển nguyên lời lên. Đang cần bác sĩ trả lời mới làm tiếp được thì mở đầu dòng câu hỏi bằng «CẦN BÁC SĨ TRẢ LỜI:». "
           "Giao việc cho agent cổng, soạn phần kế tiếp, nhờ MỘT agent kiểm độc lập là việc của bạn: làm luôn, không xin phép. "
           "Gói đã sẵn sàng thì nhắc bác sĩ bấm «Xác thực» ngay trên bản đồ 3D, không bảo bác sĩ chạy lệnh hay tự sửa tệp hồ sơ. Gọi người đọc là «bác sĩ». "
           "Bạn đang được giao việc từ bản đồ 3D của hệ nghiên cứu; bạn CHÍNH LÀ agent được nêu tên, không gọi lại chính mình. "
           "Không có người ngồi trả lời giữa chừng: cần bác sĩ quyết thì dừng, viết câu hỏi rõ ràng ở cuối, bác sĩ sẽ trả lời "
           "tiếp trong cùng cuộc này. Việc bị từ chối quyền thì ghi lại, không tìm đường vòng. Báo cáo cuối bằng tiếng Việt, "
           "ngắn, nêu: đã làm gì, kết quả kiểm, còn gì chờ người. Bác sĩ chỉ thấy câu trả lời CUỐI CÙNG của bạn: nếu hook hay "
           "hệ thống nhắc thêm việc sau khi bạn đã báo cáo thì xử lý xong phải viết lại TRỌN báo cáo, không nói về hook.")
CAN_TRA_LOI = "CẦN BÁC SĨ TRẢ LỜI:"
DIEU_KIEN_XONG = "XONG KHI"  # đầu mục của phiếu giao đủ (phieu.js)
KHONG_TRA_LOI = "Agent kết thúc mà không viết câu trả lời nào."
TOI_VONG = 3        # số lần tự giao tiếp khi đo lại vẫn còn việc của agent
TOI_DA = 2          # số việc chạy cùng lúc; mỗi đề tài tối đa một
GIU_SU_KIEN = 600
NOI_BO = {"SubagentHandback", "ToolSearch", "TodoWrite", "SendUserMessage"}  # việc nội bộ, không đáng hiện cho bác sĩ


def loi_tham_dinh(ma: str, study: str, day_du: bool) -> str:
    """Đoạn nối vào lời giao. Bác sĩ 27/12/2026: điều phối tổng kết luận hay khuyến nghị gì cũng phải thẩm định độc lập bảy bước trước.
    Mã việc gắn phiếu vào ĐÚNG việc này; máy đọc lại phiếu trước khi đưa câu trả lời cho bác sĩ."""
    muc = ("mức day_du: so các phương án, gồm hoãn hoặc không làm, và MỘT agent chưa tham gia soạn (tham-dinh-dau-ra; việc thống kê thì "
           "thong-ke-vien-phan-bien) thử bác bỏ. Bác sĩ đã yêu cầu lượt kiểm này, không phải hỏi chi phí" if day_du else
           "mức gon nếu là câu trả lời nhỏ, đảo ngược được; còn lại dùng mức day_du, có MỘT agent chưa tham gia soạn thử bác bỏ")
    return ("\n\nTHẨM ĐỊNH TRƯỚC KHI NÓI KẾT LUẬN, KHUYẾN NGHỊ HAY CÂU HỎI KÈM KHUYẾN NGHỊ\n"
            f"- Mã việc này: {ma}. Làm trong medical-ebm-automation, khi đã có kết quả cuối: «python3 tools/tham_dinh_ket_luan.py mau» lấy "
            f"khuôn, điền loại viec_giao, mã {ma}, rồi «python3 tools/tham_dinh_ket_luan.py ghi --tep <tệp>{f' --study {study}' if study else ''}».\n"
            f"- Dùng {muc}.\n- Máy đọc lại phiếu rồi mới đưa câu trả lời cho bác sĩ. Bước chưa làm được thì khai đúng như thế, không điền cho có.\n"
            "- Câu trả lời và phiếu viết cho bác sĩ đọc: kết luận trước, lời thường, đọc một mình vẫn hiểu. Không chép mã trạng thái của máy, mã "
            "tiêu chí hay câu lệnh; tên tệp chỉ ghi khi bác sĩ cần mở.")


def ma_viec() -> str:
    """Mã 12 ký tự không có dãy số dài: 2% mã ngẫu nhiên có 9 đến 12 chữ số liền nhau, bộ lọc định danh đọc là số căn cước rồi chặn phiếu."""
    while re.search(r"\d{8}", ma := secrets.token_hex(6)):
        pass
    return ma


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


#: Công cụ của hệ nghiên cứu → việc nó làm, nói cho bác sĩ. Agent thật 27/12/2026 không ghi chú lệnh nên trang chỉ hiện «Chạy lệnh» bảy lần liền.
VIEC_CUA_CONG_CU = (
    (r"buoc_dang_mo", "xem khâu đang mở"), (r"hoi_dong_cong", "đo phần việc của agent ở các cổng"), (r"nhat_quan_xuyen_cong", "đối chiếu giữa các cổng"),
    (r"de_xuat_g0_g1", "soạn và chấm thử đề xuất G0, G1"), (r"tham_dinh_ket_luan", "lập phiếu thẩm định bảy bước"),
    (r"ky_mot_lan", "xem gói chờ xác thực"), (r"chay_xuyen_suot", "xem chuỗi việc của đề tài"), (r"check_citation_retraction", "kiểm rút bài"),
    (r"kiem_chi_tiet_he_nghien_cuu", "soát chi tiết hồ sơ"), (r"g(\d+)_quality_gate", r"chấm cổng G\1"), (r"run_g(\d+)_\w+", r"dựng hồ sơ G\1"))
_CHAY_PY = re.compile(r"""(?:python[\d.]*|\$\{?\w+\}?)["']?\s+(?:-[A-Za-z]+\s+)*["']?(?:[^\s"';|&]*/)?(\w+)\.py\b""")
_CHI_DOC = re.compile(r"(?:cd|ls|cat|sed -n|head|tail|grep|rg|find|wc|echo|pwd|jq|sort|uniq|cut|true)\b")


def _ten_lenh(lenh: str) -> str:
    """Lệnh không kèm ghi chú: gọi tên việc theo công cụ thật sự được chạy; chỉ xem tệp thì nói là đọc."""
    viet = [Path(x).name for x in re.findall(r"""\bcat\s*>>?\s*["']?([^\s"'<]+)["']?\s*<<""", lenh)]
    lenh = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\1\s*$", "", lenh, flags=re.S | re.M)  # chữ trong khối nhập không phải là lệnh đã chạy
    viec: List[str] = [f"viết {x}" for x in viet]
    for ma in _CHAY_PY.findall(lenh):
        nhan = next((re.sub(mau, chu, ma) for mau, chu in VIEC_CUA_CONG_CU if re.fullmatch(mau, ma)), f"chạy công cụ {ma}")
        if nhan not in viec:
            viec.append(nhan)
    if viec:
        return ", ".join(viec[:3])[:1].upper() + ", ".join(viec[:3])[1:]
    manh = [x.strip() for x in re.split(r"&&|\|\||[;|\n]", re.sub(r"\d?>&?\S*", "", lenh)) if x.strip()]
    return "Đọc hồ sơ" if manh and all(_CHI_DOC.match(x) or re.fullmatch(r"\w+=\S*", x) for x in manh) else "Chạy lệnh"


def _ten_viec(ten: str, vao: Dict[str, Any]) -> str:
    """Một câu ngắn cho người đọc về công cụ agent vừa dùng."""
    if vao.get("description"):
        return str(vao["description"])[:140]
    if ten == "Bash":
        return _ten_lenh(str(vao.get("command") or ""))
    if ten == "SendMessage":
        return f"Nhắn agent làm tiếp: {vao.get('summary') or 'việc đang dở'}"[:140]
    tep = Path(str(vao.get("file_path") or vao.get("path") or "")).name
    nhan = {"Read": "Đọc", "Edit": "Sửa", "Write": "Viết", "NotebookEdit": "Sửa", "Grep": "Tìm trong", "Glob": "Tìm tệp",
            "WebFetch": "Đọc trang mạng", "WebSearch": "Tìm trên mạng", "Skill": "Dùng quy trình"}.get(ten)
    return f"{nhan} {tep}".strip() if nhan else "Dùng công cụ " + ten.split("__")[-1].replace("_", " ")


class PhienDich:
    """Đổi dòng stream-json của Claude Code thành sự kiện cho cảnh: giao · làm · xong · nói. Dòng lạ thì bỏ qua."""

    def __init__(self, chinh: str, con: Optional[Dict[str, str]] = None) -> None:
        self.chinh = chinh
        self.con = {} if con is None else con  # tool_use_id của lượt gọi agent con → tên agent con; giữ qua các vòng của một việc
        self.nen: set = set()             # lượt chạy nền: kết quả trả ngay KHÔNG phải là xong
        self.nhan: Dict[str, Tuple[str, str]] = {}  # lượt nhắn cho agent đã gọi trước đó → (ai nhắn, nhắn gì)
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
        if loai == "system" and d.get("subtype") == "task_started" and d.get("tool_use_id") in self.nhan:
            # agent đã báo cáo rồi được gọi làm tiếp: đây chính là lượt «sửa rồi soát lại», không hiện thì vòng làm việc bị đứt khúc
            ma = d["tool_use_id"]
            (tu_ai, chu), self.con[ma] = self.nhan.pop(ma), str(d.get("subagent_type") or "general-purpose")
            if d.get("is_backgrounded") is not False:
                self.nen.add(ma)
            ra.append({"loai": "giao", "ai": tu_ai, "den": self.con[ma], "chu": chu, "lai": True})
        elif loai == "system" and d.get("subtype") == "task_notification":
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
                        if k.get("name") == "SendMessage":
                            self.nhan[str(k.get("id"))] = (ai, str(vao.get("summary") or "")[:140])
                        ra.append({"loai": "lam", "ai": ai, "chu": _ten_viec(str(k.get("name")), vao)})
                elif k.get("type") == "text" and loai == "assistant" and str(k.get("text")).strip():
                    ra.append({"loai": "noi", "ai": ai, "chu": str(k["text"]).strip()[:1500]})
                elif k.get("type") == "tool_result" and k.get("tool_use_id") in self.con:
                    ma, tu = k["tool_use_id"], d.get("tool_use_result")
                    if ma in self.nen or isinstance(tu, dict) and (tu.get("isAsync") or tu.get("status") == "async_launched"):
                        self.nen.add(ma)
                    else:
                        ra.append({"loai": "xong", "ai": self.con[ma], "den": ai})
        elif loai == "result":
            # một lượt chạy có thể có nhiều dòng kết thúc (agent chạy nền báo về sau); dòng rỗng không được xoá câu trả lời đã có
            chu, hong, cu = str(d.get("result") or "").strip(), bool(d.get("is_error")), self.ket or {}
            chan = [_ten_viec(str(x.get("tool_name")), x.get("tool_input") or {}) for x in d.get("permission_denials") or [] if isinstance(x, dict)]
            self.ket = {**({"hong": hong, "van_ban": chu[:30000] or (f"Agent dừng vì lỗi ({d.get('subtype')})." if hong else KHONG_TRA_LOI)}
                           if chu or hong or not cu else cu), "bi_chan": list(dict.fromkeys([*cu.get("bi_chan", []), *chan]))[:12]}
        return ra


class GiaoViec:
    """Giữ các việc đang giao. Mọi việc bị dừng khi máy chủ tắt."""

    def __init__(self, goc: Path, lenh: Optional[List[str]] = None,
                 con_viec: Optional[Callable[[str, str], Optional[List[str]]]] = None,
                 phieu: Optional[Callable[[str, str], Optional[Dict[str, Any]]]] = None) -> None:
        self.goc = goc
        self.con_viec = con_viec or (lambda _s, _c: None)  # (đề tài, cổng được giao) → việc agent còn nợ; None = không đo được
        # (đề tài, mã việc) → phiếu thẩm định bảy bước của hệ NGHIÊN CỨU. Bản đồ hệ chứng cứ dùng chung lớp này mà có luật và sổ bảy bước
        # riêng: không truyền bộ đọc thì không chèn lời dặn, không đòi phiếu.
        self.phieu = phieu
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
            phien, con, tu_tiep = None, {}, bool(study) and DIEU_KIEN_XONG in loi
            day_du = DIEU_KIEN_XONG in loi
            if tiep is not None:
                cu = self.viec.get(tiep) or self._tu_nhat_ky(tiep)
                if not cu or not cu["phien"]:
                    raise ValueError("Không còn cuộc cũ để nói tiếp. Giao thành việc mới.")
                agent, study, phien, cong, con = cu["agent"], cu["study"], cu["phien"], cu["cong"], cu["con"]
                hoi = dang_hoi(cu["ket"]["van_ban"])  # trả lời câu agent hỏi thì việc cũ đi tiếp
                tu_tiep, day_du = cu["tu_tiep"] and hoi, cu["day_du"] and hoi
            ma = ma_viec()
            v = self.viec[ma] = {"id": ma, "agent": agent, "study": study, "loi": loi.strip(), "phien": phien, "xong": False, "cong": cong, "tu_tiep": tu_tiep,
                                 "day_du": day_du, "da_goi": set(), "con": con, "bat_dau": time.time(), "su_kien": [], "ket": None, "dung": False, "p": None}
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

    def _doc_phieu(self, v: Dict[str, Any], tu: float) -> Dict[str, Any]:
        """Phiếu bảy bước của ĐÚNG việc này, soạn trong ĐÚNG vòng vừa rồi (`tu`): kết luận mới thì phải thẩm định mới. Người kiểm độc
        lập ghi trong phiếu mà nhật ký việc này không thấy được gọi lần nào ⇒ không tính. `sua_duoc` False là máy không đọc được phiếu."""
        try:
            k = self.phieu(v["study"], v["id"])
            thieu = list(k["thieu"])
            if k["dat"]:
                luc = datetime.fromisoformat(k["luc_cat"]).timestamp()
                if luc < int(tu):
                    thieu.append("phiếu có từ trước lượt làm vừa rồi; kết luận đã đổi thì thẩm định lại")
                if v["day_du"] and k["muc"] != "day_du":
                    thieu.append("việc này cần phiếu mức day_du: so phương án và có người kiểm độc lập")
                if k["muc"] == "day_du" and k["nguoi_kiem"] not in v["da_goi"]:
                    thieu.append(f"phiếu ghi {k['nguoi_kiem']} đã kiểm, nhưng trong việc này agent đó chưa được gọi lần nào")
        except Exception:  # noqa: BLE001 — không đọc được thì nói không đọc được, không coi là đã thẩm định
            return {"dat": False, "sua_duoc": False, "doc": [], "thieu": ["máy chưa đọc được phiếu thẩm định, không hiểu là đã thẩm định"]}
        return {"dat": not thieu, "sua_duoc": True, "doc": [] if thieu else list(k["doc"]), "thieu": thieu}

    def _theo(self, v: Dict[str, Any]) -> None:
        """Chạy tới khi hết việc của agent VÀ kết luận đã được thẩm định: xong một vòng thì MÁY đo lại, còn việc và có tiến triển thì
        giao tiếp cùng cuộc. Chỉ thiếu phiếu thẩm định thì trả về đúng một lần; vẫn thiếu thì bác sĩ thấy câu trả lời kèm cảnh báo."""
        dan = loi_tham_dinh(v["id"], v["study"], v["day_du"]) if self.phieu else ""
        loi, truoc, nhac, vong, het = v["loi"] + dan, None, False, 0, ""
        while True:
            vong, tu, con, phieu, het = vong + 1, time.time(), [], None, ""
            try:
                ket = self._mot_vong(v, loi)
            except Exception as e:  # noqa: BLE001 — hỏng giữa chừng phải báo hỏng, không để việc treo mãi
                ket = {"hong": True, "van_ban": f"Agent dừng giữa chừng: {type(e).__name__}", "bi_chan": []}
            if v["dung"] or ket["hong"]:
                break
            if v["tu_tiep"] and not dang_hoi(ket["van_ban"]):
                self._bao(v, {"loai": "lam", "ai": v["agent"], "chu": "Máy đo lại xem còn việc không"})
                try:
                    con = self.con_viec(v["study"], v["cong"])
                except Exception:  # noqa: BLE001
                    con = None
                het = ("Máy chưa đo lại được phần việc này; không hiểu là đã đạt." if con is None else "" if con else
                       f"Máy đã đo lại: {v['cong'] or 'khâu đang mở'} không còn việc của agent.")
            phieu = self._doc_phieu(v, tu) if self.phieu else None
            if con and (vong > TOI_VONG or (truoc is not None and not set(truoc) - set(con))):
                het = (f"Máy đã đo lại sau {vong} vòng: còn {len(con)} việc chưa xong"
                       f"{'' if vong > TOI_VONG else ' và vòng vừa rồi không bớt được việc nào'}. Cần xem lại nguyên nhân:\n- " + "\n- ".join(con))
                break
            if con:
                truoc, bao = con, f"Còn {len(con)} việc, máy tự giao tiếp vòng {vong + 1}"
                loi = ("Máy vừa đo lại hồ sơ, vẫn còn việc của agent. Tìm nguyên nhân gốc và làm tiếp cho xong, không lặp lại cách "
                       "vừa không được, không nới chốt. Kết luận mới thì soạn phiếu thẩm định mới:\n- " + "\n- ".join(con))
            elif phieu and phieu["sua_duoc"] and phieu["thieu"] and not nhac:
                nhac, bao = True, "Kết luận chưa thẩm định đủ bảy bước, máy trả về làm tiếp"
                loi = ("Chưa đưa câu trả lời này cho bác sĩ được, vì kết luận chưa thẩm định đủ bảy bước:\n- " + "\n- ".join(phieu["thieu"])
                       + "\nLàm thật phần còn thiếu, ghi lại phiếu, sửa kết luận nếu thẩm định cho thấy khác, rồi viết lại TRỌN báo cáo." + dan)
            else:
                break
            self._bao(v, {"loai": "noi", "ai": v["agent"], "chu": bao})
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
        else:
            if phieu:
                ket = {**ket, "tham_dinh": {k: phieu[k] for k in ("dat", "doc", "thieu")}}
            if het:
                ket = {**ket, "van_ban": f"{ket['van_ban']}\n\n{het}", "da_do_lai": het}
        with self.khoa:
            v.update(ket=ket, xong=True, p=None, giay=round(time.time() - v["bat_dau"]))
        self._ghi_nhat_ky(v)

    def _mot_vong(self, v: Dict[str, Any], loi_giao: str) -> Dict[str, Any]:
        p, dich, loi = v["p"], PhienDich(v["agent"], v["con"]), []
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
                v["da_goi"].update(x["den"] for x in sk if x["loai"] == "giao")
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
                                    **{k: v[k] for k in ("id", "agent", "study", "cong", "tu_tiep", "day_du", "loi", "phien", "giay", "ket")}},
                                   ensure_ascii=False) + "\n")
        except OSError:
            pass

    def _doc_nhat_ky(self) -> List[Dict[str, Any]]:
        """Các việc đã xong, cũ trước. Dòng hỏng thì bỏ qua; bản ghi trước 28/12/2026 không có mã nên không mở lại được."""
        try:
            dong = tep_nhat_ky(self.goc).read_text(encoding="utf-8").splitlines()
        except OSError:
            return []
        ra = []
        for x in dong:
            try:
                d = json.loads(x)
            except ValueError:
                continue
            if isinstance(d, dict) and d.get("id") and isinstance(d.get("ket"), dict):
                ra.append(d)
        return ra

    def _tu_nhat_ky(self, ma: str) -> Optional[Dict[str, Any]]:
        """Việc của lần mở bản đồ trước: đủ để đọc lại kết quả và nói tiếp trong đúng cuộc cũ."""
        d = next((x for x in reversed(self._doc_nhat_ky()) if x["id"] == ma), None)
        return d and {"cong": "", "tu_tiep": False, "day_du": False, "phien": None, **d, "xong": True, "con": {}, "su_kien": []}

    def cho_tra_loi(self, ngay: float = 7) -> Dict[str, str]:
        """Đề tài → mã việc gần nhất đang dừng để hỏi bác sĩ. Sau đó đã giao việc khác, hoặc quá `ngay` ngày, thì không nhắc nữa."""
        cuoi: Dict[str, Dict[str, Any]] = {str(x.get("study") or ""): x for x in self._doc_nhat_ky()}  # việc sau đè việc trước
        with self.khoa:
            chay = {v["study"] for v in self.viec.values() if not v["xong"]}
        ra = {}
        for s, x in cuoi.items():
            try:
                tuoi = time.time() - datetime.fromisoformat(x["luc"]).timestamp()
            except (KeyError, TypeError, ValueError):
                continue
            if s not in chay and tuoi <= ngay * 86400 and not x["ket"].get("hong") and dang_hoi(str(x["ket"].get("van_ban") or "")):
                ra[s] = x["id"]
        return ra

    def lich_su(self, study: str, so: int = 12) -> List[Dict[str, Any]]:
        """Việc đã giao của một đề tài, mới trước. Lời giao chỉ trả phần đầu: trang chỉ cần đủ để gọi tên việc."""
        cho = set(self.cho_tra_loi().values())
        ra = [x for x in reversed(self._doc_nhat_ky()) if x.get("study") == study][:so]
        return [{"id": x["id"], "luc": x.get("luc"), "cong": x.get("cong") or "", "loi": str(x.get("loi") or "")[:1200], "giay": x.get("giay"),
                 "hong": bool(x["ket"].get("hong")), "hoi": x["id"] in cho} for x in ra]

    def xem(self, ma: str, tu: int = 0) -> Optional[Dict[str, Any]]:
        with self.khoa:
            v = self.viec.get(ma)
        v = v or self._tu_nhat_ky(ma)
        with self.khoa:
            return v and {**{k: v[k] for k in ("id", "agent", "study", "cong", "loi", "xong", "ket")},
                          "giay": v["giay"] if v.get("giay") is not None else round(time.time() - v.get("bat_dau", time.time())),
                          "su_kien": [s for s in v["su_kien"] if s["n"] > tu]}

    def dang_lam(self, study: str) -> bool:
        """Có agent đang làm ở đề tài này: hồ sơ còn đổi, chưa phải lúc xác thực."""
        with self.khoa:
            return any(v["study"] == study and not v["xong"] for v in self.viec.values())

    def theo_de_tai(self) -> Dict[str, str]:
        """Đề tài → mã việc đang chạy: hai đề tài có thể cùng có việc, trang chỉ diễn việc của đúng đề tài đang xem."""
        with self.khoa:
            return {v["study"]: k for k, v in self.viec.items() if not v["xong"]}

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
                 do: Callable[[str, str], None], yen: float = 40, cu: float = 6 * 3600, nghi: float = 600,
                 dau: Optional[Callable[[str], str]] = None, dang_ghi: Callable[[str], bool] = lambda _s: False) -> None:
        self.de_tai, self.thu_muc, self.so_do, self.do = de_tai, thu_muc, so_do, do
        self.dang_ghi = dang_ghi  # đề tài đang được ghi lời xác thực: đo giữa chừng vừa tranh máy vừa ra số đo dở
        self.dau = dau or (lambda s: dau_ho_so(thu_muc(s)))
        self.yen, self.cu, self.nghi = yen, cu, nghi
        self.thay: Dict[str, Any] = {}      # đề tài → (dấu đang thấy, thấy từ lúc nào)
        self.lan_do: Dict[str, float] = {}  # chống đo lặp nếu có thứ gì chạm hồ sơ liên tục
        self.sat: Dict[str, float] = {}     # đề tài → tới lúc nào thì hồ sơ đổi là đo ngay khi yên, không đợi đủ `nghi`
        self.dang_do: Optional[str] = None

    def theo_sat(self, study: str, trong: float = 3600) -> None:
        """Bác sĩ vừa trả lời hoặc vừa mở cửa sổ xác thực: kết quả phải lên bản đồ sớm, không đợi mười phút."""
        self.sat[study] = time.time() + trong

    def vua_ghi_xong(self, study: str) -> None:
        """Lần xác thực trên bản đồ vừa xong: biết chắc hồ sơ đã yên nên lượt dò kế tiếp đo ngay, và trang thôi mời xác thực gói cũ."""
        self.theo_sat(study)
        self.lan_do.pop(study, None)
        self.thay[study] = (self.dau(study), time.time() - self.yen)

    def da_doi(self, study: str) -> bool:
        """Hồ sơ đã khác bản của lần đo đang hiện: gói trong lần đo đó không còn đúng để mời xác thực."""
        return study in self.thay and (self.so_do().get(study) or {}).get("dau") != self.thay[study][0]

    def can_do(self, study: str, luc: float) -> Optional[str]:
        """Dấu cần đo lúc này, hoặc None nếu chưa cần."""
        if self.dang_ghi(study):
            return None
        dau = self.dau(study)
        cu = self.thay.get(study)
        if cu is None or cu[0] != dau:
            self.thay[study] = (dau, luc if cu else luc - self.yen)  # lần đầu mở bản đồ: không phải đợi yên
        so = self.so_do().get(study) or {}
        nghi = min(self.nghi, 60) if luc < self.sat.get(study, 0) else self.nghi
        if luc - self.lan_do.get(study, -1e12) < nghi or luc - self.thay[study][1] < self.yen:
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
