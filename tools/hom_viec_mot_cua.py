#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HÒM VIỆC MỘT CỬA — ≤ 12 dòng việc của bác sĩ lúc mở phiên (HV-02, kiểm toàn diện 02/10/2026).

VÌ SAO CÓ. Đo 02/10: quét 986 sự kiện SessionStart trong nhật ký phiên — chứa «TỰ ĐỀ XUẤT VIỆC» = 0, nhắc cổng/PR = 0. Bảng tự đề xuất
(`tu_de_xuat_viec.py`) chỉ hiện khi có người nhớ mở; tín hiệu thật chìm trong ~7 KB banner đầu phiên. Bảng đầy đủ chạy ~12 giây (gọi
mạng, nhiều công cụ) — quá chậm cho hook đầu phiên. Nên công cụ này:
  • `--doc` (hook dùng): đọc bảng ĐÃ SINH SẴN `state/hom-viec.json`, in ≤ 12 dòng — việc 👤 (thẩm quyền bác sĩ) trước theo ưu tiên,
    rồi 🛎 (máy làm được nhưng chưa ai chạy), 🤖 chỉ đếm một dòng. Nhanh (< 1 giây), không gọi mạng.
  • bảng vắng / cũ hơn 6 giờ / MÃ ĐÃ ĐỔI sau khi sinh bảng ⇒ nói rõ, và với `--lam-moi-nen` phóng một lượt làm mới Ở NỀN
    (tách tiến trình; khoá chống chạy chồng) để lần mở phiên sau có bảng tươi. Không bao giờ chặn phiên, mã thoát 0.
  • MÃ ĐÃ ĐỔI (30/11/2026): `--lam-moi` ghi kèm `dau_head` = HEAD cây chính hai repo LÚC SINH bảng; `--doc` so với HEAD
    hiện tại (git cục bộ, không mạng). Đo thật 30/11: bảng sinh 04:15 vẫn báo «7 PR chờ bác sĩ gộp» tới 15:40, dù cả 7 đã
    gộp lúc 04:28 và cây đã kéo về — hạn cũ 12 giờ chưa tới nên không ai làm mới. Bảng cũ chưa có `dau_head` ⇒ chỉ xét tuổi.
  • `--lam-moi`: chạy `tu_de_xuat_viec.py --gon --json state/hom-viec.json` ngay (tác vụ lịch/gói tuần dùng).
  • CÂY CHÍNH CHẬM (05/12/2026 — kiểm toán hệ nghiên cứu, việc M6): `--doc` đo (git CỤC BỘ, ref của lần fetch gần nhất,
    không mạng) cây chính hai repo có thiếu lượt gộp của `origin/<nhánh chính>` đã nằm đó quá 6 giờ không — tức
    `tu_keo_repo.py` đã có nhiều lượt mà không tua nhanh được (tệp bẩn, sai nhánh, commit cục bộ). Có ⇒ dòng ⚠ ĐẦU hòm:
    hook, hòm việc, Governor đang chạy MÃ CŨ. Đo 05/12: gốc chậm 6, y khoa chậm 15 commit; hòm việc 04/12 18:49 còn báo
    Q5 COPE dù #507 đã gộp 17:14. Không đo được (không remote/ref, cây không phải git) ⇒ không nói gì: `tu_keo_repo` tự báo.

Chỉ ĐỌC và NHẮC — không tự làm việc 👤 nào. Chạy cả Mac lẫn Windows (`sys.executable`, `start_new_session`/`DETACHED_PROCESS`).
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parent.parent
TEP = REPO / "state" / "hom-viec.json"
# Khoá chống chạy chồng là của TỪNG MÁY ⇒ đặt NGOÀI cây OneDrive (cùng chỗ `tu_khoi_dong.py`); để trong `state/`
# thì OneDrive tải lên rồi thấy tệp bị xoá ⇒ hộp «Remove files from OneDrive?» (29/11/2026).
THU_MUC_KHOA = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
KHOA = THU_MUC_KHOA / "hom-viec.khoa"
HAN_GIO = 6                # bằng hạn của chot_hoi_quy_nen.py (HV-01); 12 giờ từng để PR đã gộp nằm trong hòm cả buổi
KHOA_HET_HAN_PHUT = 10
# Trần thời gian một lượt sinh bảng (03/12/2026). Đo 03/12: `tu_de_xuat_viec.py --gon --json` chạy 305 giây trên máy thật
# (nhiều phiên cùng chạy) — trần cũ 300 giây cắt ngang rồi `lam_moi` trả mã 2 IM LẶNG, bảng đứng ở bản cũ cả buổi (hai lần
# trong ngày, lần đầu tưởng «lượt nền không ghi bảng»). Trần phải NHỎ HƠN hạn khoá (`KHOA_HET_HAN_PHUT`): còn chạy mà khoá đã
# hết hạn thì lượt khác chạy chồng. Chốt test giữ quan hệ này.
GIAY_TOI_DA_SINH_BANG = 540
TOI_DA_DONG = 12
# M6 (05/12/2026): lượt gộp trên origin mà cây chính vẫn thiếu sau ngần này giờ ⇒ tự kéo đã lỡ nhiều phiên. Bằng HAN_GIO:
# gộp mới (< 6 giờ) thì phiên sau `tu_keo_repo` còn kịp kéo — không báo để khỏi ồn mỗi lần vừa gộp PR.
CAY_CHAM_GIO = HAN_GIO


def _nap_kcl():
    """`kiem_cay_lam_viec` (NHANH_CHINH · ten_repo — MỘT nơi định nghĩa). Nạp ở mức đầu tệp, ngoài `try`: sai tên phải vỡ to."""
    spec = importlib.util.spec_from_file_location("_hv_kcl", Path(__file__).resolve().parent / "kiem_cay_lam_viec.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_hv_kcl"] = mod
    spec.loader.exec_module(mod)
    return mod


_KCL = _nap_kcl()


def doc(tep: Path | None = None) -> dict | None:
    tep = tep or TEP
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) and isinstance(d.get("viec"), list) else None
    except (OSError, ValueError):
        return None


def tuoi_gio(d: dict, bay_gio: datetime | None = None) -> float | None:
    try:
        return ((bay_gio or datetime.now()) - datetime.fromisoformat(str(d["sinh_luc"]))).total_seconds() / 3600
    except (KeyError, ValueError, TypeError):
        return None


def dau_head(goc: Path | None = None) -> dict[str, str]:
    """HEAD hiện tại của cây chính hai repo (gốc + `medical-ebm-automation/`), dạng {tên: sha}. Chỉ git CỤC BỘ (< 0,1 s,
    không mạng). Repo nào không đọc được thì bỏ khỏi kết quả — không đoán."""
    goc = goc or REPO
    ra: dict[str, str] = {}
    for ten, cay in (("goc", goc), ("y_khoa", goc / "medical-ebm-automation")):
        if not cay.is_dir():
            continue
        try:
            r = subprocess.run(["git", "-C", str(cay), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=5,
                               encoding="utf-8", errors="replace")
        except (OSError, subprocess.SubprocessError):
            continue
        sha = (r.stdout or "").strip()
        if r.returncode == 0 and len(sha) >= 40:
            ra[ten] = sha
    return ra


def _git_cuc_bo(cay: Path, *args: str) -> tuple[int, str]:
    """git CỤC BỘ, trần 5 giây, không bao giờ ném."""
    try:
        r = subprocess.run(["git", "-C", str(cay), *args], capture_output=True, text=True, timeout=5,
                           encoding="utf-8", errors="replace")
        return r.returncode, (r.stdout or "").strip()
    except (OSError, subprocess.SubprocessError):
        return 99, ""


def ten_repo_tu_url(url: str) -> str:
    """Tên repo từ URL remote: https · ssh `git@host:a/b.git` · proxy cục bộ · ĐƯỜNG DẪN tệp, kể cả dấu `\\` của Windows
    (CI Windows 05/12/2026: origin cục bộ `C:\\…\\EBM-drluanbv175.git`, tách theo «/» ra cả đường dẫn ⇒ không nhận repo ⇒
    cảm biến im). Cùng mẫu với `kiem_cay_lam_viec.ten_repo`, thêm `\\`. Không khớp ⇒ «»."""
    m = re.search(r"([\w.-]+?)(?:\.git)?[/\\]?$", url.strip())
    return m.group(1) if m else ""


def do_cay_cham(goc: Path | None = None, bay_gio: datetime | None = None, git=None) -> list[dict]:
    """Mỗi cây chính (gốc, y khoa) thiếu lượt gộp của `origin/<nhánh chính>`: {ten, ref, so_luot, gio_cu_nhat}.

    Lượt gộp = commit trên chuỗi cha-đầu (`--first-parent`) của ref — ngày commit của nó là lúc GỘP (commit gộp hay squash),
    không phải lúc tác giả viết commit con. Chỉ ref cục bộ (lần fetch gần nhất của `tu_keo_repo`) ⇒ có thể báo THIẾU khi
    fetch cũ, không bao giờ báo thừa. Không đo được ⇒ bỏ cây đó (không đoán)."""
    goc = goc or REPO
    git = git or _git_cuc_bo
    luc = (bay_gio or datetime.now()).timestamp()
    ra: list[dict] = []
    for ten, cay in (("gốc", goc), ("y khoa", goc / "medical-ebm-automation")):
        if not cay.is_dir():
            continue
        ma, url = git(cay, "remote", "get-url", "origin")
        if ma != 0 or not url:
            continue
        nhanh = _KCL.NHANH_CHINH.get(ten_repo_tu_url(url))
        if not nhanh:
            continue
        ref = f"origin/{nhanh}"
        ma, dong = git(cay, "log", "--first-parent", "--format=%ct", f"HEAD..{ref}")
        if ma != 0:
            continue
        moc = [int(x) for x in dong.split() if x.isdigit()]
        if moc:
            ra.append({"ten": ten, "ref": ref, "so_luot": len(moc), "gio_cu_nhat": (luc - min(moc)) / 3600})
    return ra


def dong_cay_cham(ds: list[dict], han_gio: float = CAY_CHAM_GIO) -> str | None:
    """Thuần. MỘT dòng ⚠ khi có cây thiếu lượt gộp cũ hơn `han_gio`; ngược lại None."""
    cham = [c for c in ds if c.get("gio_cu_nhat", 0) > han_gio]
    if not cham:
        return None
    phan = " · ".join(f"{c['ten']} thiếu {c['so_luot']} lượt gộp của {c['ref']} (cũ nhất {c['gio_cu_nhat']:.0f} giờ)"
                      for c in cham)
    return (f"⚠ CÂY CHÍNH CHẬM — {phan}: hook, hòm việc, Governor đang chạy MÃ CŨ, tín hiệu dưới có thể đã lỗi thời. "
            "Xem vì sao không tự kéo rồi kéo: python3 tools/tu_keo_repo.py --ap-dung")


def ma_da_doi(d: dict | None, hien: dict[str, str]) -> bool:
    """Thuần. True khi bảng có `dau_head` và ít nhất MỘT repo đo được nay có HEAD khác lúc sinh bảng. Bảng không có
    `dau_head` (sinh trước 30/11/2026) hoặc repo không đo được ⇒ False — không suy «đổi» từ chỗ không đo được."""
    cu = (d or {}).get("dau_head")
    if not isinstance(cu, dict):
        return False
    return any(isinstance(v, str) and bool(hien.get(k)) and hien[k] != v for k, v in cu.items())


def _ghi_dau_head(tep: Path, dau: dict[str, str]) -> None:
    """Thêm `dau_head` vào bảng vừa sinh (ghi nguyên tử, cùng khuôn tệp tạm với `tu_de_xuat_viec.ghi_json`)."""
    d = doc(tep)
    if d is None or not dau:
        return
    d["dau_head"] = dau
    tam = tep.with_name(tep.name + f".tam-{os.getpid()}")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, tep)


def _muc_chua_do(d: dict) -> list:
    """Mục ⚪ «chưa đo được» của bảng (khoá `chua_do`, 14/11/2026). Bảng cũ không có khoá ⇒ []. Khoá có mà sai kiểu (không phải
    danh sách) ⇒ MỘT mục ⚪ nói rõ — bảng hỏng không bao giờ đọc thành «không còn gì chưa đo»."""
    v = d.get("chua_do")
    if v is None:
        return []
    if isinstance(v, list):
        return v
    return [f"khoá chua_do của bảng sai kiểu ({type(v).__name__}) — làm mới: python3 tools/hom_viec_mot_cua.py --lam-moi"]


def gom_chung_cu(viec: list) -> list:
    """Mọi việc chứng cứ của bác sĩ thành MỘT dòng do điều phối tổng trình (bác sĩ 27/12/2026). Gộp hỏng ⇒ in như cũ, không mất việc."""
    try:
        sp = importlib.util.spec_from_file_location("_dieu_phoi_tong_cho_hom", REPO / "tools" / "dieu_phoi_tong_chung_cu.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m.mot_dong_hom(viec)
    except Exception:  # noqa: BLE001 — hòm việc phải in được trong mọi trường hợp
        return viec


def dong_hom(d: dict | None, bay_gio: datetime | None = None, toi_da: int = TOI_DA_DONG,
             doi_ma: bool = False, gom=None) -> list[str]:
    """Các dòng in ra (≤ toi_da). Thuần — không I/O. `doi_ma`: HEAD đã đổi sau khi sinh bảng (xem `ma_da_doi`).
    `gom`: hàm gộp việc trước khi in (`gom_chung_cu`)."""
    if d is None:
        return ["📥 HÒM VIỆC: chưa có bảng (state/hom-viec.json) — đang dựng ở nền; xem ngay: python3 tools/tu_de_xuat_viec.py"]
    viec = [v for v in d["viec"] if isinstance(v, dict)]
    if gom is not None:
        viec = gom(viec)
    bac_si = sorted([v for v in viec if v.get("ai") == "👤"], key=lambda v: v.get("uu", 9))
    chuong = sorted([v for v in viec if v.get("ai") == "🛎"], key=lambda v: v.get("uu", 9))
    may = [v for v in viec if v.get("ai") == "🤖"]
    tuoi = tuoi_gio(d, bay_gio)
    cu = f" · ⚠ bảng cũ {tuoi:.0f} giờ" if tuoi is not None and tuoi > HAN_GIO else ""
    if doi_ma:
        cu += " · ⚠ mã đã đổi sau khi sinh bảng (gộp/kéo mới) — dòng PR/cổng có thể đã cũ, đang làm mới ở nền"
    ra = [f"📥 HÒM VIỆC — {len(bac_si)} việc của bác sĩ · {len(chuong)} chờ người chạy · {len(may)} máy tự lo"
          f" (sinh {str(d.get('sinh_luc', '?'))[:16].replace('T', ' ')}{cu})"]
    cho = toi_da - 2
    for v in (bac_si + chuong)[:cho]:
        bieu = "🔴" if v.get("uu") == 0 else "🟠" if v.get("uu") == 1 else "🟡"
        ra.append(f"  {bieu} {v.get('ai')} {str(v.get('viec', ''))[:150]}")
    con = len(bac_si) + len(chuong) - cho
    chet = d.get("chet") or []
    chua_do = _muc_chua_do(d)
    duoi = []
    if con > 0:
        duoi.append(f"+{con} việc nữa")
    if not bac_si and not chuong:
        # 14/11/2026: «🟢» CHỈ khi không còn mục nào chưa đo được — giác quan chết LẪN mục ⚪ của giác quan còn sống (vd lịch nền
        # «KẾT THÚC không đọc được mã», tác vụ trước mốc dấu vết). Trước đó mục ⚪ không vào bảng ⇒ hòm nói «không có việc».
        n_chua = len(chet) + len(chua_do)
        duoi.append(f"⚪ không có việc đỏ chờ bác sĩ, còn {n_chua} mục chưa đo được" if n_chua
                    else "🟢 không có việc nào chờ bác sĩ")
    if chet:
        duoi.append(f"⚪ {len(chet)} giác quan không đo được")
    if chua_do:
        duoi.append(f"⚪ {len(chua_do)} mục chưa đo được (vd {str(chua_do[0])[:90]})")
    ra.append("  " + " · ".join(duoi + ["đủ lệnh: python3 tools/tu_de_xuat_viec.py"]))
    return ra[:toi_da]


def _khoa_con_hieu_luc(bay_gio: datetime | None = None) -> bool:
    try:
        return ((bay_gio or datetime.now()) - datetime.fromtimestamp(KHOA.stat().st_mtime)) < timedelta(minutes=KHOA_HET_HAN_PHUT)
    except OSError:
        return False


def phong_nen() -> bool:
    """Phóng `--lam-moi` ở NỀN (tách khỏi phiên). Đã có lượt đang chạy (khoá còn hiệu lực) ⇒ không phóng thêm."""
    if _khoa_con_hieu_luc():
        return False
    kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": str(REPO)}
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--lam-moi"], **kw)
        return True
    except OSError:
        return False


def lam_moi(tep: Path | None = None) -> int:
    tep = tep or TEP
    tep.parent.mkdir(parents=True, exist_ok=True)
    KHOA.parent.mkdir(parents=True, exist_ok=True)
    if KHOA.exists() and not _khoa_con_hieu_luc():
        try:
            KHOA.unlink()
        except OSError:
            pass
    try:
        fd = os.open(str(KHOA), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
    except FileExistsError:
        print("⏳ đang có lượt làm mới hòm việc khác — không chạy chồng")
        return 0
    try:
        dau = dau_head()          # đo TRƯỚC khi sinh: mã đổi trong lúc chạy thì lần đọc sau vẫn thấy lệch ⇒ làm mới lại
        r = subprocess.run([sys.executable, str(REPO / "tools" / "tu_de_xuat_viec.py"), "--gon", "--json", str(tep)],
                           cwd=str(REPO), capture_output=True, text=True, timeout=GIAY_TOI_DA_SINH_BANG,
                           encoding="utf-8", errors="replace")
        if r.returncode != 0 or doc(tep) is None:
            # Thất bại phải NÓI RA (03/12/2026): mã 2 im lặng từng để bảng cũ nằm đó mà không ai biết lượt làm mới hỏng.
            duoi = ((r.stderr or r.stdout or "").strip().splitlines() or [""])[-1][:200]
            print(f"❌ làm mới hòm việc thất bại: tu_de_xuat_viec.py mã {r.returncode}"
                  + ("" if r.returncode else " nhưng bảng không đọc được") + (f" — {duoi}" if duoi else ""), file=sys.stderr)
            return 2
        try:
            _ghi_dau_head(tep, dau)
        except OSError:
            pass                  # thiếu dấu HEAD chỉ làm mất cảm biến «mã đã đổi»; bảng vẫn dùng được
        if tep == TEP:
            phong_obsidian()      # trang «Việc đang chờ» của vault đọc bảng này (đường làm mới theo sự kiện, KN-05/KN-07)
            phong_doi_chieu()     # ảnh chụp đối chiếu ba nơi cũ ⇒ đo lại ở nền (điểm kích hoạt GIỮA phiên, 05/12/2026)
            phong_governor()      # có dấu hiệu ở hồ sơ đề tài ⇒ Research Governor rà ở nền (thay tác vụ Chủ nhật, 23/12/2026)
        return 0
    except subprocess.TimeoutExpired:
        print(f"❌ làm mới hòm việc thất bại: tu_de_xuat_viec.py chạy quá {GIAY_TOI_DA_SINH_BANG} giây — bảng giữ bản cũ",
              file=sys.stderr)
        return 2
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"❌ làm mới hòm việc thất bại: {type(exc).__name__}: {exc}"[:300], file=sys.stderr)
        return 2
    finally:
        try:
            KHOA.unlink()
        except OSError:
            pass


def _dang_kiem_thu() -> bool:
    return "pytest" in sys.modules or bool(os.environ.get("PYTEST_CURRENT_TEST"))


def phong_obsidian(spawner=None) -> bool:
    """Bảng vừa sinh ⇒ phóng `xuat_obsidian.py --phong-nen` ở nền (03/12/2026, trang «Việc đang chờ»). Lượt đó tự so vân tay
    (nội dung y hệt trong cùng ngày ⇒ không ghi gì), có khoá, vault chưa bật ⇒ bỏ qua. Không bao giờ ném (KN-09); dưới pytest
    không phóng; tắt bằng EBM_KHONG_LAM_MOI_OBSIDIAN=1 (cùng công tắc với các đường làm mới vault khác)."""
    try:
        if os.environ.get("EBM_KHONG_LAM_MOI_OBSIDIAN") == "1":
            return False
        cong_cu = REPO / "tools" / "xuat_obsidian.py"
        if not cong_cu.is_file():
            return False
        lenh = [sys.executable, str(cong_cu), "--phong-nen", "--im", "--goc-du-lieu", str(REPO)]
        if spawner is not None:
            spawner(lenh)
            return True
        if _dang_kiem_thu():
            return False
        kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": str(REPO)}
        if os.name == "nt":
            kw["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        else:
            kw["start_new_session"] = True
        subprocess.Popen(lenh, **kw)
        return True
    except Exception:  # noqa: BLE001
        return False


def phong_governor(spawner=None) -> bool:
    """Phóng `governor_khi_co_van_de.py --chay` ở nền: công cụ tự xét dấu hiệu, khoá và giờ nghỉ, không có gì mới thì thoát ngay.
    Rà xong nó gọi lại `--lam-moi`; lần đó hết dấu hiệu nên không lặp. Không bao giờ ném; dưới pytest không phóng."""
    try:
        cong_cu = REPO / "tools" / "governor_khi_co_van_de.py"
        if os.environ.get("EBM_KHONG_TU_RA_GOVERNOR") == "1" or not cong_cu.is_file():
            return False
        lenh = [sys.executable, str(cong_cu), "--chay"]
        if spawner is not None:
            spawner(lenh)
            return True
        if _dang_kiem_thu():
            return False
        kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": str(REPO)}
        if os.name == "nt":
            kw["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        else:
            kw["start_new_session"] = True
        subprocess.Popen(lenh, **kw)
        return True
    except Exception:  # noqa: BLE001
        return False


def phong_doi_chieu(can=None, phong=None) -> bool:
    """Bảng vừa sinh ⇒ ảnh chụp đối chiếu ba nơi (`state/doi-chieu-ba-noi.json`) thiếu/≥ 6 giờ/lệch dữ liệu nguồn thì phóng
    `doi_chieu_ba_noi.phong_nen()` (05/12/2026). Sự cố đo thật 05/12: ảnh chụp 11 giờ tuổi trong một phiên dài — điểm kích hoạt
    duy nhất là `tu_sua_chua` lúc MỞ phiên, còn lượt làm mới hòm việc này chạy cả GIỮA phiên (sau mỗi lần `tu_keo_repo` kéo mã
    mới) mà không đo lại. Lượt nền có khoá riêng, tự phóng làm mới vault khi nội dung đổi. Không bao giờ ném (KN-09); dưới pytest
    không phóng; tắt bằng EBM_KHONG_LAM_MOI_OBSIDIAN=1 (cùng công tắc đường làm mới vault). `can`/`phong` (test) thay
    `DC.can_phong_lai`/`DC.phong_nen`."""
    try:
        if os.environ.get("EBM_KHONG_LAM_MOI_OBSIDIAN") == "1":
            return False
        if phong is None and _dang_kiem_thu():
            return False
        if can is None or phong is None:
            import importlib.util as _ilu
            tep = REPO / "tools" / "doi_chieu_ba_noi.py"
            if not tep.is_file():
                return False
            sp = _ilu.spec_from_file_location("_dcbn_hom_viec", tep)
            dc = _ilu.module_from_spec(sp)
            sp.loader.exec_module(dc)
            can = can or dc.can_phong_lai
            phong = phong or dc.phong_nen
        if not can(REPO):
            return False
        return bool(phong())
    except Exception:  # noqa: BLE001
        return False


def dong_bo_nho() -> str | None:
    """MỘT dòng «🧠 việc dở theo bộ nhớ» (29/11/2026 — bác sĩ: «…không bị quên giữa các phiên»).

    Bảng `state/hom-viec.json` chỉ biết việc mà các giác quan đo được; việc dở ghi trong bộ nhớ phiên (PR chờ gộp của phiên
    trước, quyết định treo, «tách phiên») thì không giác quan nào thấy. Đọc MEMORY.md tại chỗ (< 50 ms, không mạng). Lỗi bất kỳ
    ⇒ None: hòm việc không bao giờ chết vì dòng phụ này."""
    try:
        thu_muc = str(Path(__file__).resolve().parent)
        if thu_muc not in sys.path:
            sys.path.insert(0, thu_muc)
        import chi_muc_bo_nho as _cmbn
        return _cmbn.dong_hom_viec()
    except Exception:  # noqa: BLE001
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Hòm việc một cửa — ≤ 12 dòng việc của bác sĩ (đọc bảng sinh sẵn)")
    ap.add_argument("--doc", action="store_true", help="in hòm việc từ state/hom-viec.json (mặc định)")
    ap.add_argument("--lam-moi-nen", action="store_true", help="cùng --doc: bảng vắng/cũ ⇒ phóng lượt làm mới ở nền")
    ap.add_argument("--lam-moi", action="store_true", help="làm mới bảng NGAY (chạy tu_de_xuat_viec.py --json)")
    a = ap.parse_args(argv)
    if a.lam_moi:
        return lam_moi()
    d = doc()
    doi = ma_da_doi(d, dau_head()) if d and isinstance(d.get("dau_head"), dict) else False
    try:
        cham = dong_cay_cham(do_cay_cham())  # M6 — ĐẦU hòm: mọi dòng dưới đọc từ mã đang chạy
    except (OSError, ValueError):
        cham = None
    if cham:
        print(cham)
    for dong in dong_hom(d, doi_ma=doi, gom=gom_chung_cu):
        print(dong)
    bo_nho = dong_bo_nho()
    if bo_nho:
        print(bo_nho)
    tuoi = tuoi_gio(d) if d else None
    if a.lam_moi_nen and (d is None or tuoi is None or tuoi > HAN_GIO or doi):
        phong_nen()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
