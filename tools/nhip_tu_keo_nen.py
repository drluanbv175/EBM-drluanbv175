#!/usr/bin/env python3
"""NHỊP TỰ KÉO NỀN — cây Mac theo kịp GitHub mỗi 15 phút, không cần mở phiên Claude (21/12/2026).

VÌ SAO CÓ. Bác sĩ: «Đảm bảo hệ thống đồng bộ trên Github, Mac và luôn cập nhật đồng thời» (21/12/2026, chọn «Làm cả gói»).
Đo 21/12: `tu_keo_repo.py` chỉ chạy ĐẦU MỖI PHIÊN Claude trên Mac (qua `tu_sua_chua.py`), nên giữa hai phiên cây Mac tụt sau
GitHub hàng giờ; lịch nền và `tu_khoi_dong` chạy script TỪ cây chính nên chạy luôn mã cũ. Cùng ngày một phiên Mac commit thẳng
lên master mà KHÔNG đẩy (5fc15f1) ⇒ cây lệch hai phía ⇒ mọi lượt kéo bị từ chối ⇒ #851 đã gộp mà không về Mac, chặn bước
chép công cụ hub của sổ Cổng B. Không ai thấy cho tới khi đo tay.

MỖI LƯỢT (launchd, 900 giây):
  1. Khoá tệp ngoài OneDrive (`~/.ebm-logs/tu-keo-nen.lock`) — lượt trước chưa xong thì bỏ lượt này.
  2. Gọi `tu_keo_repo.py --ap-dung` — GIỮ NGUYÊN mọi điều kiện an toàn của nó: chỉ tua nhanh; không đè sửa đổi chưa commit;
     không chạy khi có thao tác git dở, sai nhánh, lệch hai phía; `sync_safety_check.py` 🔴 (OneDrive đồng bộ dở / bản sao
     xung đột) ⇒ không kéo. Công cụ này KHÔNG thêm đường kéo nào khác.
  3. Lệch hai phía (có commit cục bộ chưa đẩy) ⇒ thông báo macOS (chống lặp 6 giờ) — KHÔNG tự đẩy, KHÔNG reset.
  4. Công cụ hub: chỉ khi `dong_bo_cong_cu_hub.py` báo lệch VÀ sổ Cổng B đã dựng mốc xong (`so_cong_b.py kiem` mã 0 🟢) thì
     mới `--ap-dung`. Mốc chưa dựng / chưa đo được ⇒ KHÔNG chép, chỉ ghi lý do: thứ tự «chép công cụ → dựng mốc» là bước bác
     sĩ chạy tay một lần trên Mac có khoá (memory 21/12), nhịp nền không được làm thay hay đảo thứ tự.
  5. Ghi một dòng nhật ký + trạng thái lượt cuối vào `~/.ebm-logs/` (NGOÀI OneDrive — không sinh tệp đồng bộ mỗi 15 phút).

KHÔNG commit · KHÔNG push · KHÔNG stash/reset/checkout · KHÔNG đổi nhánh · KHÔNG sửa nội dung y khoa. Phiên Cloud ⇒ không làm gì.

Dùng:
    python3 tools/nhip_tu_keo_nen.py                      # một lượt (launchd gọi lệnh này)
    python3 tools/nhip_tu_keo_nen.py --trang-thai         # đọc lượt cuối (mã 0 khớp · 1 còn lệch · 2 chưa có lượt nào/cũ > 2 giờ)
    python3 tools/nhip_tu_keo_nen.py --cai-launchd        # CHẠY KHÔ: in plist; thêm --ap-dung để cài; --go-launchd để gỡ
Mã thoát một lượt: 0 = mọi cây khớp GitHub · 1 = còn lệch (xem nhật ký) · 2 = lượt khác đang chạy.
"""
from __future__ import annotations

import argparse
import json
import os
import plistlib
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
NHAN_LAUNCHD = "vn.drluan.ebm-tu-keo-nen"
CHU_KY_GIAY = 900
THU_MUC_NHAT_KY = Path.home() / ".ebm-logs"
KHOANG_THONG_BAO_GIAY = 6 * 3600
TRAN_NHAT_KY_BYTE = 1_000_000
TRANG_THAI_CU_GIAY = 2 * 3600
HAN_LENH_GIAY = 600


def _duong(ten: str, thu_muc: Path | None = None) -> Path:
    return (thu_muc or THU_MUC_NHAT_KY) / ten


def _bay_gio_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _python_venv() -> str:
    """Python của venv `~/.ebm-venv` (có thư viện cho `so_cong_b`/`gate_contract`), không có ⇒ chính trình đang chạy."""
    for p in (Path.home() / ".ebm-venv" / "bin" / "python", Path.home() / ".ebm-venv" / "Scripts" / "python.exe"):
        if p.is_file():
            return str(p)
    return sys.executable


def _chay(lenh: list[str], cwd: Path, han: int = HAN_LENH_GIAY) -> tuple[int, str]:
    """Chạy một lệnh con; trả (mã, stdout+stderr). Không bao giờ ném; lỗi khởi chạy ⇒ mã 99."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_TERMINAL_PROMPT"] = "0"
    env.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        r = subprocess.run(lenh, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=han, env=env, check=False)
        return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()
    except (OSError, subprocess.SubprocessError) as e:
        return 99, f"{type(e).__name__}: {e}"


class KhoaLuot:
    """Khoá độc quyền một lượt (flock POSIX). Nền tảng không có fcntl ⇒ không khoá (chỉ một máy Windows, không launchd)."""

    def __init__(self, tep: Path):
        self.tep, self.fd = tep, None

    def __enter__(self) -> bool:
        try:
            import fcntl
        except ImportError:
            return True
        self.tep.parent.mkdir(parents=True, exist_ok=True)
        self.fd = os.open(self.tep, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            os.close(self.fd)
            self.fd = None
            return False

    def __exit__(self, *_):
        if self.fd is not None:
            os.close(self.fd)   # đóng fd ⇒ nhả flock


def phan_tich_keo(ra: str) -> dict:
    """Đọc đầu ra `tu_keo_repo.py` thành tóm tắt: đã kéo · còn lệch · có commit cục bộ chưa đẩy."""
    dong = [d.strip() for d in ra.splitlines() if d.strip()]
    return {
        "da_keo": [d for d in dong if d.startswith("⬇") and "đã kéo" in d],
        "con_lech": [d for d in dong if d.startswith("🟡") or (d.startswith("⬇") and "đã kéo" not in d)],
        "chua_day": [d for d in dong if "chưa đẩy" in d],
        "chua_kiem": [d for d in dong if d.startswith("⚪")],
    }


def buoc_hub(goc: Path, chay=_chay) -> str:
    """Chép công cụ hub khi (và chỉ khi) bản chạy tụt hậu VÀ sổ Cổng B đã 🟢. Trả một dòng mô tả cho nhật ký."""
    if not (goc / "EBM_MASTER").is_dir():
        return "hub: ⚪ không thấy EBM_MASTER/ — bỏ qua"
    dong_bo = [sys.executable, str(goc / "tools" / "dong_bo_cong_cu_hub.py")]
    ma, ra = chay([*dong_bo, "--im-khi-on"], goc)
    if ma == 0:
        return "hub: 🟢 công cụ khớp nguồn"
    if ma != 1:
        return f"hub: ⚪ không đo được (mã {ma})"
    so_b = goc / "medical-ebm-automation" / "tools" / "so_cong_b.py"
    if not so_b.is_file():
        return "hub: 🟡 công cụ lệch nguồn — chưa chép: không thấy so_cong_b.py để kiểm mốc sổ Cổng B"
    ma_b, _ = chay([_python_venv(), str(so_b), "kiem", "--hub", str(goc / "EBM_MASTER")], so_b.parent.parent)
    if ma_b != 0:
        nhan = {1: "🔴 đỏ", 2: "⚪ chưa đo được / chưa dựng mốc"}.get(ma_b, f"mã {ma_b}")
        return (f"hub: 🟡 công cụ lệch nguồn — CHƯA chép vì sổ Cổng B chưa 🟢 ({nhan}); bước «chép công cụ → dựng mốc» "
                "chạy tay một lần trên Mac có khoá")
    ma, ra = chay([*dong_bo, "--ap-dung"], goc)
    cuoi = ra.splitlines()[-1] if ra else ""
    return f"hub: {'⬇ đã chép công cụ' if ma == 0 else f'🟡 chép chưa xong (mã {ma})'} — {cuoi}"[:300]


def thong_bao_he_thong(noi_dung: str) -> bool:
    if sys.platform != "darwin":
        return False
    loi = noi_dung.replace("\\", " ").replace('"', "'")[:180]
    try:
        subprocess.run(["osascript", "-e", f'display notification "{loi}" with title "EBM — Mac lệch GitHub"'],
                       capture_output=True, timeout=10, check=False)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def doc_trang_thai(thu_muc: Path | None = None) -> dict:
    try:
        return json.loads(_duong("tu-keo-nen.json", thu_muc).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _ghi_nhat_ky(dong: list[str], thu_muc: Path | None = None) -> None:
    tep = _duong("tu-keo-nen.log", thu_muc)
    tep.parent.mkdir(parents=True, exist_ok=True)
    if tep.is_file() and tep.stat().st_size > TRAN_NHAT_KY_BYTE:
        tep.replace(tep.with_suffix(".log.1"))
    with tep.open("a", encoding="utf-8") as f:
        for d in dong:
            f.write(f"{_bay_gio_iso()} {d}\n")


def mot_luot(goc: Path = REPO, thu_muc: Path | None = None, chay=_chay, bao=thong_bao_he_thong,
             moi_truong: dict | None = None) -> int:
    env = os.environ if moi_truong is None else moi_truong
    if str(env.get("CLAUDE_CODE_REMOTE", "")).lower() == "true":
        print("⚪ phiên Cloud — không có cây Mac để kéo.")
        return 0
    with KhoaLuot(_duong("tu-keo-nen.lock", thu_muc)) as duoc:
        if not duoc:
            _ghi_nhat_ky(["⏭ lượt trước chưa xong — bỏ lượt này"], thu_muc)
            return 2
        ma, ra = chay([sys.executable, str(goc / "tools" / "tu_keo_repo.py"), "--ap-dung"], goc)
        tt = phan_tich_keo(ra)
        dong = [f"keo: mã {ma}"] + [f"  {d}" for d in ra.splitlines() if d.strip()]
        st_cu = doc_trang_thai(thu_muc)
        bay_gio = time.time()
        thong_bao_luc = float(st_cu.get("thong_bao_luc") or 0)
        if tt["chua_day"] and bay_gio - thong_bao_luc >= KHOANG_THONG_BAO_GIAY and bao("Có commit trên Mac CHƯA ĐẨY lên GitHub — tự kéo đang dừng. Mở phiên Claude để đưa lên PR."):
                thong_bao_luc = bay_gio
        hub = buoc_hub(goc, chay)
        dong.append(hub)
        _ghi_nhat_ky(dong, thu_muc)
        ket = 0 if ma == 0 and not tt["con_lech"] else 1
        st = {"luc": _bay_gio_iso(), "epoch": bay_gio, "ma": ket, "keo": tt, "hub": hub, "thong_bao_luc": thong_bao_luc}
        tep = _duong("tu-keo-nen.json", thu_muc)
        tep.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
        print("\n".join(dong))
        return ket


def in_trang_thai(thu_muc: Path | None = None, bay_gio: float | None = None) -> int:
    st = doc_trang_thai(thu_muc)
    bay_gio = time.time() if bay_gio is None else bay_gio
    if not st:
        print("⚪ nhịp tự kéo nền: chưa có lượt nào (chưa cài launchd?) — chưa đo được, KHÔNG phải xanh.")
        return 2
    tuoi = bay_gio - float(st.get("epoch") or 0)
    if tuoi > TRANG_THAI_CU_GIAY:
        print(f"⚪ nhịp tự kéo nền: lượt cuối {st.get('luc')} đã cũ {int(tuoi // 60)} phút (launchd dừng? máy ngủ?).")
        return 2
    k = st.get("keo") or {}
    print(f"{'🟢' if st.get('ma') == 0 else '🟡'} nhịp tự kéo nền — lượt cuối {st.get('luc')}")
    for d in (k.get("da_keo") or []) + (k.get("con_lech") or []) + (k.get("chua_kiem") or []):
        print(f"  {d}")
    print(f"  {st.get('hub', '')}")
    return 0 if st.get("ma") == 0 else 1


def tao_plist(python: str, tep: Path) -> bytes:
    return plistlib.dumps({
        "Label": NHAN_LAUNCHD,
        "ProgramArguments": [python, str(tep)],
        "StartInterval": CHU_KY_GIAY,
        "RunAtLoad": True,
        "StandardOutPath": os.devnull,
        "StandardErrorPath": str(_duong("tu-keo-nen.launchd.err")),
        "ProcessType": "Background",
        "LowPriorityIO": True,
    })


def cai_launchd(ap_dung: bool, go: bool) -> int:
    if sys.platform != "darwin":
        print("⚪ --cai-launchd chỉ cho macOS.")
        return 3
    lay_uid = getattr(os, "getuid", None)
    if lay_uid is None:
        print("⚪ Không lấy được uid người dùng — không cài launchd.")
        return 3
    duong = Path.home() / "Library" / "LaunchAgents" / f"{NHAN_LAUNCHD}.plist"
    dich = f"gui/{lay_uid()}"
    if go:
        print(f"{'GỠ' if ap_dung else 'CHẠY KHÔ gỡ'}: launchctl bootout {dich}/{NHAN_LAUNCHD} + xoá {duong}")
        if ap_dung:
            subprocess.run(["launchctl", "bootout", f"{dich}/{NHAN_LAUNCHD}"], capture_output=True, check=False)
            duong.unlink(missing_ok=True)
        return 0
    print(f"{'CÀI' if ap_dung else 'CHẠY KHÔ cài'} agent nền {NHAN_LAUNCHD} (mỗi {CHU_KY_GIAY} giây; chỉ tua nhanh):")
    print(f"  tệp: {duong}\n  python: {sys.executable}\n  tool: {Path(__file__).resolve()}")
    if not ap_dung:
        print("(chạy khô — thêm --ap-dung để cài; gỡ: --go-launchd --ap-dung)")
        return 0
    THU_MUC_NHAT_KY.mkdir(parents=True, exist_ok=True)
    duong.parent.mkdir(parents=True, exist_ok=True)
    duong.write_bytes(tao_plist(sys.executable, Path(__file__).resolve()))
    subprocess.run(["launchctl", "bootout", f"{dich}/{NHAN_LAUNCHD}"], capture_output=True, check=False)
    r = subprocess.run(["launchctl", "bootstrap", dich, str(duong)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", check=False)
    if r.returncode != 0:
        print(f"✗ launchctl bootstrap lỗi (mã {r.returncode}): {(r.stderr or '').strip()[:200]}")
        return 2
    print(f"✓ Đã cài và nạp. Kiểm: launchctl print {dich}/{NHAN_LAUNCHD} · nhật ký {_duong('tu-keo-nen.log')}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Nhịp tự kéo nền: cây Mac theo kịp GitHub mỗi 15 phút (chỉ tua nhanh)")
    ap.add_argument("--trang-thai", action="store_true", help="đọc lượt cuối, không chạy lượt mới")
    ap.add_argument("--cai-launchd", action="store_true", help="in/cài agent launchd (macOS)")
    ap.add_argument("--go-launchd", action="store_true", help="in/gỡ agent launchd")
    ap.add_argument("--ap-dung", action="store_true", help="với --cai-launchd/--go-launchd: làm thật (mặc định chạy khô)")
    a = ap.parse_args(argv)
    if a.cai_launchd or a.go_launchd:
        return cai_launchd(a.ap_dung, a.go_launchd)
    if a.trang_thai:
        return in_trang_thai()
    return mot_luot()


if __name__ == "__main__":
    raise SystemExit(main())
