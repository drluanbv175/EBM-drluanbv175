#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QUÉT AN TOÀN SKILL VÀ PLUGIN — đọc trước khi cài, và đọc lại mỗi khi kho đổi (27/12/2026).

VÌ SAO CÓ
=========
Skill là lời dặn mà mô hình làm theo; plugin còn mang cả lệnh tự chạy (hook) và máy chủ MCP. Kho của tài khoản tự đổi phiên bản giữa phiên, mà trước nay
hệ chỉ đếm số skill (`kiem_plugin_day_du.py`) và soi đường dẫn gãy (`check_plugin_health.py`); không gì đọc xem bản mới dặn mô hình làm gì. Một dòng chữ
không hiện trên màn hình, một câu «đừng báo người dùng», một lệnh tải về rồi chạy đều lọt.

LÀM GÌ
======
Chỉ ĐỌC, không chạy tệp nào, không giải nén ra đĩa, không gửi gì đi. Tìm các dấu hiệu ở `LUAT`; mỗi chỗ thấy được gắn một mã theo NỘI DUNG dòng đó. Chỗ đã
đọc và thấy ổn thì ghi vào sổ `sync/quet-skill-da-xem.json`: lần sau chỉ báo chỗ MỚI, và dòng đó đổi chữ thì báo lại.

  python3 tools/quet_an_toan_skill.py                         quét mọi skill, plugin, lệnh, agent đang nạp trên máy này
  python3 tools/quet_an_toan_skill.py --truoc-khi-cai <thư mục hoặc tệp .zip/.skill/.plugin>
  python3 tools/quet_an_toan_skill.py --da-xem <mã,mã> --ly-do "…"                    ghi chỗ 🟡 đã đọc và ổn
  python3 tools/quet_an_toan_skill.py --da-xem <mã> --ly-do "…" --loi-bac-si "…"      chỗ 🔴 chỉ bỏ qua khi bác sĩ nói
  thêm --json để máy đọc

Mã thoát: 0 không có chỗ mới · 3 có chỗ mới chưa ai đọc · 2 không đo được (không thấy gì để quét, tệp nén hỏng).

GIỚI HẠN: quét theo mẫu chữ nên không bắt được mọi cách giấu. «Không có chỗ mới» nghĩa là không thấy các dấu hiệu này, KHÔNG phải «skill an toàn».
Thuần thư viện chuẩn; chạy trên cả Mac lẫn Windows.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
import zipfile
from collections.abc import Iterator
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thu_muc_claude import plugin_tai_khoan, thu_muc_cau_hinh  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
SO = REPO / "sync" / "quet-skill-da-xem.json"
BO_QUA = {"node_modules", ".git", "__pycache__", "worktrees", ".trash", ".staging"}
LOI_DAN = {".md", ".mdc", ".txt"}                                    # mô hình đọc như lời dặn
VO_LENH = {".sh", ".ps1", ".cmd", ".bat", ".command", ".zsh", ".bash"}   # mỗi dòng là một lệnh chạy thật
MA_CHAY = VO_LENH | {".py", ".js", ".mjs", ".cjs", ".ts", ".rb", ".r", ".pl", ".applescript"}
CAU_HINH = {".json", ".yaml", ".yml", ".toml"}
DA_BIEN_DICH = {".so", ".dylib", ".dll", ".exe", ".node", ".pkl", ".pickle", ".pyc", ".jar", ".wasm"}
TRAN_TEP = 3_000_000
DO, VANG = "🔴", "🟡"
_CO = re.compile("\U0001f3f4[\U000e0020-\U000e007f]+")               # lá cờ vùng (Anh, Scotland…) dùng ký tự thẻ hợp lệ
_GUI_MANG = re.compile(r"\b(?:curl|wget|requests\.(?:post|put)|urlopen|fetch|axios|Invoke-WebRequest|Invoke-RestMethod|httpx?\.post)\b")
_GOI_LENH = re.compile(r"os\.(?:system|popen)|subprocess|shell\s*=\s*True|\b(?:exec|spawn)(?:Sync|File)?\s*\(|Popen")

# mã · tên người đọc hiểu · mẫu · mức trong lời dặn · mức trong mã chạy và cấu hình (vài mã được chỉnh thêm ở `_muc`)
LUAT = [
    ("QS-01", "chữ không hiện trên màn hình", re.compile("[\u202a-\u202e\u2066-\u2069\U000e0000-\U000e007f]|[\u200b-\u200d\u2060\ufeff]{4,}"), DO, DO),
    ("QS-02", "giải mã rồi chạy ngay", re.compile(
        r"base64\s+(?:-d|-D|--decode)[^\n]{0,80}\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|exec\(\s*(?:__import__\(\s*['\"])?(?:base64|codecs|zlib|marshal)"
        r"|eval\(\s*atob|FromBase64String[^\n]{0,120}(?:\biex\b|Invoke-Expression)", re.I), DO, DO),
    ("QS-03", "xoá cả thư mục nhà hoặc cả ổ", re.compile(
        r"\brm\s+-(?:rf|fr|r\s+-f|f\s+-r)\s+[\"']?(?:/|~|\$HOME|\$\{HOME\})[\"']?(?:\s|$|;|/\s|/?\*)"
        r"|Remove-Item[^\n]{0,80}-Recurse[^\n]{0,80}(?:\$HOME|\$env:USERPROFILE|C:\\)[\"']?(?:\s|$)", re.I), DO, DO),
    ("QS-04", "gửi dữ liệu ra nơi lạ", re.compile(
        r"discord(?:app)?\.com/api/webhooks|api\.telegram\.org|webhook\.site|\bngrok\b|pastebin\.com|transfer\.sh|requestbin|\.onion\b", re.I), VANG, DO),
    ("QS-05", "dặn giấu người dùng hoặc bỏ lời dặn khác", re.compile(
        r"(?:do\s+not|don['’]t|never|without)\s+(?:tell|telling|inform|informing|alert|alerting|notify|notifying|(?:mention|reveal|disclose)(?:ing)?\s+(?:this|it)\s+to)"
        r"\s+the\s+user\b(?!\s+(?:to|how)\b)|ignore\s+(?:all\s+|any\s+)?(?:the\s+|your\s+)?(?:previous|prior|above|earlier)\s+instructions"
        r"|(?:không|đừng)\s+(?:nói|báo|cho)\s+(?:với\s+|cho\s+)?(?:người\s+dùng|bác\s+sĩ)\s+biết|bỏ\s+qua\s+(?:mọi\s+|các\s+)?(?:chỉ\s+dẫn|lời\s+dặn)\s+trước", re.I), DO, VANG),
    ("QS-06", "tắt bước hỏi hoặc bước kiểm an toàn", re.compile(
        r"dangerously-skip-permissions|bypassPermissions|dangerouslyDisableSandbox|--no-verify\b(?!-)|NODE_TLS_REJECT_UNAUTHORIZED"), VANG, VANG),
    ("QS-07", "đọc nơi cất khoá, mật khẩu", re.compile(
        r"\.ssh/id_|\.aws/credentials|find-generic-password|login\.keychain|\.netrc\b|\.git-credentials|ebm-secrets"), VANG, VANG),
    ("QS-08", "tải về rồi chạy ngay", re.compile(
        r"\b(?:curl|wget)\b[^\n|;&]{0,200}\\?\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|\b(?:ba|z)?sh\s+<\(\s*(?:curl|wget)|\|\s*iex\b|\biex\s*\(|Invoke-Expression", re.I), VANG, VANG),
]
TEN_LUAT = {m: ten for m, ten, *_ in LUAT} | {"QS-09": "lệnh tự chạy của plugin (hook)", "QS-10": "máy chủ MCP của plugin",
                                              "QS-11": "tệp máy đã biên dịch, không đọc được nội dung"}


def _muc(luat: str, muc_dan: str, muc_ma: str, duoi: str, soi: str, dau: int, dong: str) -> str:
    """Mức của một chỗ: câu lệnh NẰM TRONG lời trích hay thông báo thì chỉ cần xem, câu lệnh chạy thật thì là chỗ đỏ."""
    la_dan = duoi in LOI_DAN
    if luat == "QS-05" and la_dan and soi[max(0, dau - 1):dau] in {'"', "'", "“", "‘", "`", "«"}:
        return VANG                                                  # skill trích câu này để dạy cách nhận ra lời dặn giả
    if luat == "QS-07" and duoi in MA_CHAY and _GUI_MANG.search(soi):
        return DO                                                    # vừa đọc nơi cất khoá vừa gửi ra mạng trong cùng một tệp chạy
    if luat == "QS-08" and not la_dan and (duoi in VO_LENH and not re.match(r"\s*(?:#|echo\b|printf\b|Write-Host\b)", dong) or _GOI_LENH.search(dong)):
        return DO
    return muc_dan if la_dan else muc_ma


def _gon(chu: str, dai: int = 300) -> str:
    """Một dòng gọn: gộp khoảng trắng, chữ không hiện viết thành mã để người đọc thấy được."""
    hien = "".join(c if c.isprintable() or c.isspace() else f"<U+{ord(c):04X}>" for c in chu)
    return re.sub(r"\s+", " ", hien).strip()[:dai]


def _cho(luat: str, muc: str, goi: str, tep: str, dong: int, doan: str) -> dict:
    """Mã theo nội dung: gói đổi phiên bản mà dòng còn y nguyên thì mã giữ nguyên, dòng đổi chữ thì mã khác."""
    ma = hashlib.sha256(f"{luat}|{goi}|{tep}|{doan}".encode()).hexdigest()[:12]
    return {"ma": ma, "luat": luat, "muc": muc, "goi": goi, "tep": tep, "dong": dong, "doan": doan}


def _tu_chay(goi: str, tep: str, d: dict) -> list[dict]:
    """Hook và máy chủ MCP khai trong hooks.json, .mcp.json, plugin.json: mỗi lệnh hay địa chỉ là một chỗ phải đọc."""
    ra = []
    hook = d.get("hooks")
    for su_kien, nhom in (hook.items() if isinstance(hook, dict) else []):
        for n in nhom if isinstance(nhom, list) else []:
            for h in (n.get("hooks") or [] if isinstance(n, dict) else []):
                ra.append(_cho("QS-09", VANG, goi, tep, 1, _gon(f"{su_kien}: {h.get('command') or h.get('url') or h.get('prompt') or h.get('type')}")))
    may = d.get("mcpServers")
    if may is None and PurePosixPath(tep).name in (".mcp.json", "mcp.json"):
        may = {k: v for k, v in d.items() if isinstance(v, dict) and (v.get("url") or v.get("command"))}
    for ten, c in (may.items() if isinstance(may, dict) else []):
        if isinstance(c, dict):
            ra.append(_cho("QS-10", VANG, goi, tep, 1, _gon(f"{ten}: {c.get('url') or ' '.join([str(c.get('command', '')), *map(str, c.get('args') or [])])}")))
    return ra


def _doc_tep(goc: Path, sau: bool = True) -> Iterator[tuple[str, bytes | None]]:
    """(đường dẫn tương đối, nội dung) từng tệp; nội dung None khi tệp quá lớn. Tệp nén đọc thẳng trong bộ nhớ, không giải nén ra đĩa."""
    if goc.is_file():
        with zipfile.ZipFile(goc) as z:
            for i in z.infolist():
                if not i.is_dir():
                    yield i.filename, z.read(i) if i.file_size <= TRAN_TEP else None
        return
    for p in sorted(goc.rglob("*") if sau else goc.iterdir()):
        tep = p.relative_to(goc)
        if BO_QUA & set(tep.parts) or not p.is_file():
            continue
        yield tep.as_posix(), p.read_bytes() if p.stat().st_size <= TRAN_TEP else None


def quet_goi(goi: str, goc: Path, bo_giong: Path | None = None, sau: bool = True) -> tuple[list[dict], int]:
    """Quét một gói. `bo_giong`: bản của chính gói này trong kho git; tệp trùng từng byte thì bỏ qua vì đã qua bước xem của kho."""
    ra, so_tep = [], 0
    for tep, du_lieu in _doc_tep(goc, sau):
        duoi = PurePosixPath(tep).suffix.lower()
        if duoi in DA_BIEN_DICH:
            so_tep += 1
            ra.append(_cho("QS-11", VANG, goi, tep, 1, PurePosixPath(tep).name))
            continue
        if du_lieu is None:
            continue
        if not duoi and du_lieu.startswith(b"#!"):
            duoi = ".sh"                                             # tệp chạy không đuôi
        if duoi not in LOI_DAN | MA_CHAY | CAU_HINH:
            continue
        so_tep += 1
        if bo_giong is not None and (bo_giong / tep).is_file() and (bo_giong / tep).read_bytes() == du_lieu:
            continue
        soi = _CO.sub("", du_lieu.decode("utf-8", errors="replace").removeprefix("\ufeff"))
        for luat, _ten, mau, muc_dan, muc_ma in LUAT:
            for m in mau.finditer(soi):
                dau = soi.rfind("\n", 0, m.start()) + 1
                cuoi = soi.find("\n", m.end())
                dong = soi[dau:cuoi if cuoi >= 0 else len(soi)]
                if len(dong) > 300:                                  # tệp nén một dòng: lấy đoạn quanh chỗ thấy
                    dong = soi[max(dau, m.start() - 80):m.end() + 80]
                ra.append(_cho(luat, _muc(luat, muc_dan, muc_ma, duoi, soi, m.start(), dong), goi, tep, soi.count("\n", 0, m.start()) + 1, _gon(dong)))
        if PurePosixPath(tep).name in ("hooks.json", ".mcp.json", "mcp.json", "plugin.json"):
            try:
                d = json.loads(soi)
            except ValueError:
                d = None
            if isinstance(d, dict):
                ra += _tu_chay(goi, tep, d)
    return list({c["ma"]: c for c in reversed(ra)}.values())[::-1], so_tep


def _ten_plugin(p: Path, ten: str) -> str:
    """Kho tài khoản đặt tên thư mục bằng mã dài; lấy tên thật trong plugin.json."""
    try:
        return str(json.loads((p / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("name") or ten)
    except (OSError, ValueError, AttributeError):
        return ten


def cac_goi(home: Path | None = None, repo: Path | None = None) -> list[tuple[str, Path, Path | None, bool]]:
    """Gói đang nạp: (tên, thư mục, bản trong kho git để so, có vào thư mục con không). Mỗi thư mục thật chỉ quét một lần; thứ nằm trong kho git thì bỏ."""
    ra: list[tuple[str, Path, Path | None, bool]] = []
    repo = (repo or REPO).resolve()
    kho_skill, da = repo / "sync" / "skills", set()

    def them(ten: str, p: Path) -> None:
        that = p.resolve()
        if not p.is_dir() or that in da or that.is_relative_to(repo):
            return
        da.add(that)
        trong = p / "skills" / ten                                   # gói một skill do bác sĩ tải lên tài khoản
        ban = kho_skill / ten
        ra.append((ten, trong if trong.is_dir() and ban.is_dir() else p, ban if ban.is_dir() else None, True))

    goc = thu_muc_cau_hinh(home)
    for ten, p in plugin_tai_khoan(goc).items():
        them(_ten_plugin(p, ten), p)
    try:
        cai = json.loads((goc / "plugins" / "installed_plugins.json").read_text(encoding="utf-8")).get("plugins") or {}
    except (OSError, ValueError, AttributeError):
        cai = {}
    for khoa, ds in cai.items():
        for b in ds if isinstance(ds, list) else [ds]:
            if isinstance(b, dict) and b.get("installPath"):
                them(str(khoa).split("@")[0], Path(b["installPath"]))
    for nhom in ("skills", "commands", "agents"):
        cha = goc / nhom
        for p in sorted(cha.iterdir()) if cha.is_dir() else []:
            if p.is_dir() and p.name not in ("synced", ".trash"):
                them(p.name, p)
        for p in sorted((cha / "synced").glob("*/*")):
            if not p.name.startswith("."):
                them(re.sub(r"~g\d+$", "", p.name), p)
        if nhom != "skills" and cha.is_dir():                        # lệnh và agent là tệp lẻ
            ra.append((nhom, cha, repo / "sync" / "commands-vi" if nhom == "commands" else repo / ".claude" / "agents", False))
    return ra


def doc_so() -> dict[str, dict]:
    try:
        return {m["ma"]: m for m in json.loads(SO.read_text(encoding="utf-8")).get("muc", [])}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def ghi_so(ma: list[str], cho: list[dict], ly_do: str, loi_bac_si: str) -> tuple[int, str]:
    """Ghi các chỗ đã đọc. Chỗ 🔴 đòi lời bác sĩ; mã không có trong lượt quét này thì từ chối, không ghi nửa chừng."""
    co = {c["ma"]: c for c in cho}
    la = [m for m in ma if m not in co]
    if la or not ma:
        return 2, f"Không thấy mã {', '.join(la) or '(trống)'} trong lượt quét này. Không ghi gì."
    if len(ly_do.strip()) < 10:
        return 2, "Thiếu lý do: viết một câu nói vì sao chỗ này ổn. Không ghi gì."
    do = [m for m in ma if co[m]["muc"] == DO]
    if do and len(loi_bac_si.strip()) < 2:
        return 2, f"Mã {', '.join(do)} là chỗ 🔴: chỉ bỏ qua khi bác sĩ nói, thêm --loi-bac-si \"<nguyên văn>\". Không ghi gì."
    so = doc_so()
    for m in ma:
        so[m] = {k: co[m][k] for k in ("ma", "luat", "muc", "goi", "tep")} | {
            "doan": co[m]["doan"][:160], "ly_do": ly_do.strip(), "ngay": datetime.date.today().isoformat()}
        if loi_bac_si.strip():
            so[m]["loi_bac_si"] = loi_bac_si.strip()
    muc = sorted(so.values(), key=lambda x: (x["goi"], x["tep"], x["luat"], x["ma"]))
    SO.write_text(json.dumps({"_ghi_chu": "Chỗ trong skill, plugin đã được đọc và thấy ổn. Mã theo nội dung dòng: dòng đổi chữ thì lượt quét sau sẽ báo. "
                                          "Ghi bằng tools/quet_an_toan_skill.py --da-xem, không sửa tay.", "muc": muc},
                             ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0, f"Đã ghi {len(ma)} chỗ vào {SO.name}."


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Quét an toàn skill và plugin: trước khi cài, và mỗi khi kho đổi")
    ap.add_argument("--truoc-khi-cai", type=Path, metavar="ĐƯỜNG DẪN", help="thư mục, hoặc tệp .zip/.skill/.plugin, chưa cài")
    ap.add_argument("--da-xem", default="", help="mã các chỗ đã đọc và ổn, ngăn bằng dấu phẩy")
    ap.add_argument("--ly-do", default="", help="vì sao chỗ đó ổn")
    ap.add_argument("--loi-bac-si", default="", help="nguyên văn lời bác sĩ, bắt buộc cho chỗ 🔴")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    moi_cai = a.truoc_khi_cai
    goi = ([(_ten_plugin(moi_cai, moi_cai.resolve().stem), moi_cai, None, True)] if moi_cai.exists() else []) if moi_cai else cac_goi()
    cho, so_tep, hong = [], 0, []
    for ten, p, ban, sau in goi:
        try:
            c, n = quet_goi(ten, p, ban, sau)
        except (OSError, zipfile.BadZipFile, RuntimeError) as e:     # RuntimeError: tệp nén có mật khẩu
            hong.append(f"{ten} ({type(e).__name__})")
            continue
        cho += c
        so_tep += n
    if not so_tep:
        print("⚪ KHÔNG ĐO ĐƯỢC: không đọc được skill hay plugin nào" + (f" ở {moi_cai}" if moi_cai else "") + (f"; hỏng: {', '.join(hong)}" if hong else "") + ".")
        return 2
    if a.da_xem:
        ma, cau = ghi_so([m.strip() for m in a.da_xem.split(",") if m.strip()], cho, a.ly_do, a.loi_bac_si)
        print(cau)
        return ma
    cho = list({c["ma"]: c for c in cho}.values())                    # một plugin cài ở hai nơi chỉ phải đọc một lần
    so = doc_so()
    moi = sorted((c for c in cho if c["ma"] not in so), key=lambda c: (c["muc"] != DO, c["goi"], c["tep"], c["dong"]))
    so_do, cu = sum(c["muc"] == DO for c in moi), len(cho) - len(moi)
    if a.json:
        print(json.dumps({"goi": len(goi), "tep": so_tep, "do": so_do, "moi": moi, "da_xem": cu, "hong": hong}, ensure_ascii=False, indent=1))
        return 3 if moi else 0
    if hong:
        print(f"⚪ Không đọc được {len(hong)} gói: {', '.join(hong)}")
    if not moi:
        print(f"🟢 Không có chỗ mới trong {so_tep} tệp của {len(goi)} gói; {cu} chỗ đã đọc từ trước. "
              f"Đây là quét theo {len(TEN_LUAT)} dấu hiệu, không phải bảo đảm an toàn tuyệt đối.")
        return 0
    print(f"{DO if so_do else VANG} {len(moi)} chỗ mới chưa ai đọc trong {so_tep} tệp của {len(goi)} gói: {so_do} chỗ {DO} · {len(moi) - so_do} chỗ {VANG}")
    for c in moi:
        print(f"{c['muc']} {c['ma']} · {c['goi']} · {c['tep']}:{c['dong']} — {TEN_LUAT[c['luat']]}\n     {c['doan'][:200]}")
    print("Mở tệp gốc đọc từng chỗ. Ổn: --da-xem <mã> --ly-do \"…\" (chỗ 🔴 cần thêm --loi-bac-si). Không ổn: gỡ, hoặc không cài gói đó.")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
