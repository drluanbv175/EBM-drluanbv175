#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_all.py — ĐỒNG BỘ TÍCH LUỸ mọi Web Dashboard EBM vào sổ cái EBM_MASTER, KHÔNG trùng lặp.

Một lệnh duy nhất:
  1. Quét tất cả thư mục nguồn (project EBM-Dashboards + WEB_DASHBOARDS của hub).
  2. Chép dashboard vào WEB_DASHBOARDS/ để hub tự chứa (ghi đè cùng tên — không nhân bản).
  3. Nạp (ingest) toàn bộ vào EBM_MASTER.json — ingest_dashboard.py tự BACKUP và CHỐNG TRÙNG
     theo (pmid|doi|title), kể cả trùng trong cùng một lượt.
  4. Sinh lại DANH_MUC.html + EBM_WEBAPP.html.

IDEMPOTENT: chạy lại bao nhiêu lần cũng chỉ THÊM thẻ MỚI, không nhân đôi.
DI ĐỘNG: chỉ dùng đường dẫn TƯƠNG ĐỐI (suy từ vị trí file này) → chạy được trên cả macOS và Windows
miễn là toàn bộ nằm trong OneDrive (OneDrive lo việc đồng bộ file Mac↔Windows).

Chạy (trong thư mục EBM_MASTER/):
    macOS:    python3 tools/sync_all.py
    Windows:  py tools\\sync_all.py     (hoặc python tools\\sync_all.py)
"""
import os
import re
import sys
import glob
import json
import shutil
import subprocess
import datetime

import contextlib

from ledger_ids import assert_unique

HERE = os.path.dirname(os.path.abspath(__file__))          # .../EBM_MASTER/tools
HUB = os.path.dirname(HERE)                                 # .../EBM_MASTER


def configure_utf8_stdio():
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    os.environ.setdefault("PYTHONUTF8", "1")
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def _warn_if_other_host_wrote_recently(recent_s=120):
    """THÊM 2026-07-21 (vòng lặp kiểm tra-hoàn thiện vòng 5, phát hiện MEDIUM):
    cơ chế flock() bên dưới chỉ là khóa nhân-cục-bộ (advisory lock) của MỘT máy
    — Windows không có fcntl (rơi vào except, bỏ qua khóa hoàn toàn) và ngay cả
    2 máy Mac cũng KHÔNG bao giờ 'thấy' flock của nhau qua OneDrive (client đồng
    bộ-sao-chép bất đồng bộ, không phải hệ thống file mạng có khóa phân tán như
    NFSv4/SMB — mỗi máy có bản sao CỤC BỘ riêng của .ledger.lock trên đĩa cục
    bộ của nó). Tên hàm 'ledger_lock' và thông điệp cũ ('đang bị bộ ghi khác
    giữ') CÓ THỂ khiến bác sĩ hiểu lầm rằng chạy đồng thời 2 máy (Mac hằng ngày
    + Windows, đúng quy trình mô tả ở CLAUDE.md) đã an toàn — KHÔNG đúng. Đây
    là giới hạn kiến trúc có sẵn, không phải lỗi mới; hàm này CHỈ thêm một lớp
    CẢNH BÁO best-effort (không chặn, không thay thế khóa phân tán thật): ghi
    dấu hostname+giờ vào .ledger_owner.json mỗi lần acquire, và nếu thấy dấu
    của MỘT HOSTNAME KHÁC ghi trong vài phút gần đây, in cảnh báo rõ ràng."""
    import socket
    from datetime import datetime, timezone
    stamp_path = os.path.join(HUB, ".ledger_owner.json")
    this_host = socket.gethostname()
    now = datetime.now(timezone.utc)
    try:
        prev = json.loads(open(stamp_path, encoding="utf-8").read())
        prev_host = prev.get("hostname")
        prev_at = datetime.fromisoformat(prev.get("written_at_utc", ""))
        age_s = (now - prev_at).total_seconds()
        if prev_host and prev_host != this_host and 0 <= age_s <= recent_s:
            print(
                "⚠ CẢNH BÁO ĐỒNG BỘ ĐA MÁY: phát hiện máy khác ('%s') vừa ghi sổ cái "
                "cách đây %.0fs — flock() KHÔNG bảo vệ được giữa 2 máy qua OneDrive "
                "(chỉ khóa cục bộ 1 máy). Nếu 2 máy đang chạy sync_all.py GẦN NHƯ ĐỒNG "
                "THỜI, đợi OneDrive đồng bộ xong (biểu tượng xanh) trước khi tiếp tục "
                "trên máy này để tránh mất dữ liệu/tạo conflict-copy." % (prev_host, age_s)
            )
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        pass
    try:
        with open(stamp_path, "w", encoding="utf-8") as fh:
            json.dump({"hostname": this_host, "written_at_utc": now.isoformat()}, fh)
    except OSError:
        pass


@contextlib.contextmanager
def ledger_lock(timeout_s=180):
    """KHÓA GHI SỔ CÁI (chống đua-ghi EBM_MASTER.json giữa nhiều bộ ghi chạy gần nhau,
    vd launchd weekly_safety T7 19:00 vs uptodate T7 19:30) — CHỈ bảo vệ đua-ghi
    TRONG CÙNG MỘT MÁY. Best-effort:
    - Unix (Mac): flock độc quyền, CHỜ tối đa timeout_s rồi vẫn chạy (không treo vô hạn).
    - Windows / thiếu fcntl: bỏ qua khóa hoàn toàn.
    GIỚI HẠN THẬT (ghi rõ 2026-07-21, vòng lặp kiểm tra-hoàn thiện vòng 5 — KHÔNG
    phải lỗi mới, là đặc điểm kiến trúc từ đầu): flock() là khóa NHÂN-CỤC-BỘ —
    KHÔNG bảo vệ được khi 2 MÁY (kể cả 2 Mac) cùng ghi EBM_MASTER.json gần như
    đồng thời qua thư mục OneDrive đồng bộ (OneDrive sao chép bất đồng bộ, không
    phải hệ thống file mạng có khóa phân tán) — đúng quy trình "Mac hằng ngày +
    Windows" mà CLAUDE.md mô tả là cách dùng bình thường. Lớp bảo vệ DUY NHẤT cho
    kịch bản 2 máy là kỷ luật vận hành (không chạy sync_all.py đồng thời 2 máy) +
    lớp cảnh báo best-effort _warn_if_other_host_wrote_recently() dưới đây (heuristic,
    KHÔNG phải khóa phân tán thật — không chặn, chỉ cảnh báo).
    Vá 2026-06-16 (chống race sổ cái)."""
    _warn_if_other_host_wrote_recently()
    lockpath = os.path.join(HUB, ".ledger.lock")
    f = None
    try:
        import fcntl
        import time
        f = open(lockpath, "w")
        # chờ có giới hạn: thử non-blocking, ngủ ngắn, tối đa timeout_s
        waited = 0.0
        while True:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if waited >= timeout_s:
                    print("⚠ Sổ cái đang bị bộ ghi khác giữ > %ss (CÙNG máy) — chạy tiếp (ingest vẫn append-only + backup)." % timeout_s)
                    break
                time.sleep(2)
                waited += 2
    except Exception:
        f = None  # không có fcntl (Windows) → bỏ qua khóa
    try:
        yield
    finally:
        if f is not None:
            try:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_UN)
            except Exception:
                pass
            f.close()
ONEDRIVE = os.path.dirname(os.path.dirname(HUB))            # gốc OneDrive (EBM_MASTER → "Cập nhật…" → gốc)
WEBD = os.path.join(HUB, "WEB_DASHBOARDS")

# Thư mục nguồn chứa dashboard (TƯƠNG ĐỐI, di động). Thêm dòng nếu có nguồn mới.
SOURCES = [
    os.path.join(ONEDRIVE, "Claude AI", "EBM-Dashboards"),  # nơi skill cowork xuất dashboard
    WEBD,                                                    # bản đã nằm trong hub
]

SKIP_NAMES = {"evidence-library.html"}
STAGING = os.path.join(ONEDRIVE, "Claude AI", "EBM-Dashboards")  # vùng staging chuẩn của hub


def has_data(path):
    """Chỉ nhận file là Web Dashboard EBM (có khối DATA ingest được).
    Chuẩn: có 'const DATA' + marker 'HẾT KHỐI DATA'. Dự phòng (dashboard cũ/biến thể THIẾU marker):
    chấp nhận nếu có 'const DATA' + ≥1 item (id) + định danh truy nguyên (pmid/doi) — ingest tự cân ngoặc."""
    try:
        t = open(path, encoding="utf-8").read()
    except Exception:
        return False
    if "const DATA" not in t:
        return False
    if "HẾT KHỐI DATA" in t:
        return True
    return bool(re.search(r"\{\s*id\s*:\s*['\"]", t)) and ("pmid" in t or "doi" in t)


def _passes_offline_gate(path, online=False):
    """Cổng liêm chính: mỗi item có pmid/doi + gradeLevel + decision + disclaimer.
    online=True → thêm --online (xác minh PMID thật qua PubMed, chậm hơn — dùng
    `sync_all.py --online`). Trả True CHỈ khi verify_dashboard.py thực sự chạy và
    PASS. KHÔNG tìm thấy verify_dashboard.py hoặc subprocess lỗi → False (fail-
    closed): audit 2026-07-11 — bản cũ coi lỗi/thiếu tool là PASS ("để khỏi mất
    dữ liệu"), nhưng trả False ở đây KHÔNG làm mất gì — file lạ chỉ bị BỎ QUA,
    giữ nguyên tại chỗ để rà tay (xem nhánh gọi ở harvest()), không hề xoá.
    Môi trường thiếu/hỏng tool mà coi là PASS mới là thứ có thể để lọt dashboard
    chưa kiểm vào sổ cái trung tâm."""
    vd = os.path.join(STAGING, "tools", "verify_dashboard.py")
    if not os.path.exists(vd):
        return False
    cmd = [sys.executable or "python3", vd, path]
    if online:
        cmd.append("--online")
    try:
        r = subprocess.run(cmd, capture_output=True)
        return r.returncode == 0
    except Exception:
        return False


def _nap_dedupe():
    """Nạp dedupe.py CẠNH tệp này — dùng CHUNG danh tính (bộ PMID/chủ đề) và ngày phiên bản với bước
    loại trùng, để GOM và loại trùng không bao giờ hiểu «cùng một cập nhật» theo hai cách. Lỗi ⇒ None."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_dedupe_cua_sync_all", os.path.join(HERE, "dedupe.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def _chi_muc_danh_tinh(staging, dd):
    """{danh tính: ngày phiên bản LỚN NHẤT} của mọi dashboard đang có trong staging."""
    ra = {}
    for fn in os.listdir(staging):
        if fn.startswith("WebDashboard_EBM_") and fn.endswith(".html"):
            idv = dd.identity(os.path.join(staging, fn))
            if idv:
                ra[idv] = max(ra.get(idv, -1), dd.ngay_phien_ban(fn))
    return ra


def ly_do_khong_gom(p, chi_muc, dd, staging=None, hub=None):
    """Lý do KHÔNG gom ứng viên `p` về staging; chuỗi rỗng = được gom.

    Vá 30/11/2026 — ca thật: bước loại trùng dời Orlistat_20260612 khỏi EBM-Dashboards/ (đã có bản nối
    tiếp 20261020 cùng bộ PMID). Lượt sync kế tiếp, GOM chỉ hỏi «tên này có trong staging chưa» ⇒ thấy
    trống ⇒ chép lại bản CŨ 32 KB từ hub cũ (tháng 6) ⇒ mtime mới ⇒ loại trùng giữ bản cũ, dời bản nối
    tiếp mang quyết định bác sĩ đã duyệt (cảnh báo FDA, normativeBasis drug-label). Nay không gom khi:
      (a) tên đó từng bị loại trùng khỏi staging (có trong BACKUPS/duplicates_*) — đã có phiên bản thay;
      (b) staging đã có dashboard CÙNG danh tính với ngày phiên bản KHÔNG CŨ HƠN;
      (c) không nạp được dedupe.py để so danh tính ⇒ fail-closed (file để nguyên tại chỗ, không mất gì)."""
    staging = STAGING if staging is None else staging
    hub = HUB if hub is None else hub
    b = os.path.basename(p)
    goc, duoi = os.path.splitext(b)
    mau = glob.escape(os.path.basename(staging) + "__" + goc)
    for q in sorted(glob.glob(os.path.join(glob.escape(hub), "BACKUPS", "duplicates_*"))):
        qe = glob.escape(q)
        if glob.glob(os.path.join(qe, mau + duoi)) or glob.glob(os.path.join(qe, mau + ".lan*" + duoi)):
            return "đã bị loại trùng khỏi staging trước đây (%s) — có phiên bản thay cùng bộ nguồn" % (
                os.path.basename(q))
    if dd is None or chi_muc is None:
        return "không nạp được dedupe.py để so danh tính — không gom (fail-closed, file để nguyên tại chỗ)"
    idv = dd.identity(p)
    if idv and idv in chi_muc and chi_muc[idv] >= dd.ngay_phien_ban(b):
        return "staging đã có dashboard cùng bộ nguồn với phiên bản không cũ hơn"
    return ""


def harvest(online=False):
    """GOM dashboard mà bên Cowork (Claude app) / Downloads / hub CŨ tạo ở NƠI KHÁC về EBM-Dashboards/ (staging).

    Vì sao cần: phiên Cowork chạy trong sandbox riêng (đường dẫn ngẫu nhiên) → skill ghi dashboard vào
    outputs/ của sandbox, KHÔNG vào hub OneDrive. Lệnh sync chạy từ thư mục OneDrive nên ĐỌC ĐƯỢC các nơi đó
    → kéo về 1 chỗ duy nhất. Chỉ gom file QUA được cổng liêm chính offline (có pmid/doi + grade + decision +
    disclaimer); file lỗi để NGUYÊN tại chỗ và cảnh báo (không làm mất, không nạp mù). Cross-platform Mac/Windows.
    Bỏ qua bản _DarkAnalyst (skin phụ — dedupe lo)."""
    if not os.path.isdir(STAGING):
        return 0
    home = os.path.expanduser("~")
    appdata = os.environ.get("APPDATA", os.path.join(home, "AppData", "Roaming"))

    # 1) Cowork (Claude app) — quét ĐỆ QUY mọi phiên (Mac + Windows). Dùng os.walk để bắt cả file nằm
    #    TRỰC TIẾP trong outputs/ lẫn outputs/<thư-mục-con>/ (glob '**' bỏ sót file ở ngay outputs/).
    candidates = []
    for base in (os.path.join(home, "Library", "Application Support", "Claude", "local-agent-mode-sessions"),
                 os.path.join(appdata, "Claude", "local-agent-mode-sessions")):
        if not os.path.isdir(base):
            continue
        for r, _d, fs in os.walk(base):
            if "outputs" not in r.split(os.sep):          # chỉ lấy sản phẩm trong outputs/
                continue
            for fn in fs:
                if fn.startswith("WebDashboard_EBM_") and fn.endswith(".html"):
                    candidates.append(os.path.join(r, fn))
    # 2) Downloads + 3) Hub CŨ đã dời 2026-06-11 (best-effort)
    candidates += glob.glob(os.path.join(home, "Downloads", "WebDashboard_EBM_*.html"))
    candidates += glob.glob(os.path.join(home, "Cập nhật hướng dẫn điều trị", "EBM_MASTER",
                                          "WEB_DASHBOARDS", "WebDashboard_EBM_*.html"))

    existing = {b.lower() for b in os.listdir(STAGING) if b.lower().endswith(".html")}
    dd = _nap_dedupe()
    chi_muc = _chi_muc_danh_tinh(STAGING, dd) if dd is not None else None
    brought = flagged = bo_qua = 0
    for p in sorted(set(candidates)):
        b = os.path.basename(p)
        if "DarkAnalyst" in b or b.lower() in existing or not has_data(p):
            continue
        ly_do = ly_do_khong_gom(p, chi_muc, dd)
        if ly_do:
            bo_qua += 1
            print("   ⏭ không gom %s — %s" % (b, ly_do))
            continue
        if not _passes_offline_gate(p, online=online):
            flagged += 1
            print("   ⚠ BỎ QUA (chưa qua cổng liêm chính, để nguyên tại chỗ để rà): %s" % b)
            continue
        try:
            shutil.copy(p, os.path.join(STAGING, b))
            existing.add(b.lower())
            idv = dd.identity(p)
            if idv:   # ứng viên sau cùng bộ nguồn trong CÙNG lượt cũng phải so với bản vừa gom
                chi_muc[idv] = max(chi_muc.get(idv, -1), dd.ngay_phien_ban(b))
            brought += 1
            print("   ⤵ gom về hub: %s" % b)
        except Exception as e:
            print("   ⚠ không gom được %s (%s)" % (b, e))
    if brought:
        print("Đã GOM %d dashboard từ Cowork/Downloads/hub-cũ về EBM-Dashboards/ (đã qua cổng liêm chính)." % brought)
    else:
        print("Không có dashboard lạ ngoài hệ thống (đã thống nhất lưu trữ).")
    if bo_qua:
        print("⏭ %d dashboard ngoài hệ thống KHÔNG gom vì staging đã có phiên bản thay (để nguyên tại chỗ)." % bo_qua)
    if flagged:
        print("⚠ %d file chưa qua cổng — chưa nạp; bác sĩ rà lại nguồn." % flagged)
    return brought


def collect():
    """Gom dashboard từ mọi nguồn, KHỬ TRÙNG theo tên file (ưu tiên nguồn đầu).
    Bỏ qua biến thể *_DarkAnalyst (cùng dữ liệu với bản Evidence Workbench → ingest sẽ dedup nhưng
    bỏ qua cho gọn)."""
    seen, files = set(), []
    for d in SOURCES:
        if not os.path.isdir(d):
            continue
        for p in sorted(glob.glob(os.path.join(d, "*.html"))):
            b = os.path.basename(p)
            if b in SKIP_NAMES or "DarkAnalyst" in b:
                continue
            if b in seen or not has_data(p):
                continue
            seen.add(b)
            files.append(p)
    return files


def _run(online=False):
    today = datetime.date.today().isoformat()
    os.makedirs(WEBD, exist_ok=True)
    # GOM trước: kéo mọi dashboard Cowork/Downloads/hub-cũ tạo ở nơi khác về staging hub (thống nhất lưu trữ)
    harvest(online=online)
    # Tự động loại trùng (file dashboard cùng bộ nguồn + library) → giữ 1 bản chuẩn/chủ đề.
    # Vá 2026-07-11 (vòng 8): trước đây KHÔNG kiểm mã thoát — nếu dedupe.py crash (vd
    # library.json hỏng giữa chừng do OneDrive sync), lỗi bị nuốt âm thầm và pipeline vẫn
    # chạy tiếp như thể bước loại-trùng-file đã xong. Không chặn hẳn sync (best-effort, giống
    # build_library.py bên dưới) nhưng PHẢI báo để bác sĩ biết bước này đã bị bỏ qua.
    try:
        r = subprocess.run([sys.executable or "python3", os.path.join(HERE, "dedupe.py"), "--today", today], cwd=HUB)
        if r.returncode != 0:
            print("  ⚠ dedupe.py trả mã lỗi %s — bỏ qua loại-trùng-file, sync tiếp tục." % r.returncode)
    except Exception as exc:  # noqa: BLE001
        print("  ⚠ Bỏ qua loại-trùng-file (%s) — sync tiếp tục." % exc)
    files = collect()
    if not files:
        print("Không tìm thấy dashboard nguồn nào (có khối DATA). Kiểm tra lại SOURCES.")
        return 1

    # Chép vào WEB_DASHBOARDS để hub tự chứa (idempotent: cùng tên → ghi đè, không nhân bản)
    copied = 0
    for p in files:
        dst = os.path.join(WEBD, os.path.basename(p))
        if os.path.abspath(p) != os.path.abspath(dst):
            shutil.copy(p, dst)
            copied += 1

    py = sys.executable or "python3"
    print("Quét %d dashboard từ %d nguồn; chép %d vào WEB_DASHBOARDS/." %
          (len(files), len([d for d in SOURCES if os.path.isdir(d)]), copied))

    # THÊM 2026-07-21 (vòng lặp kiểm tra-hoàn thiện vòng 4, phát hiện LOW):
    # tiến trình NÀY đã giữ ledger_lock() (xem main() dưới) suốt toàn bộ
    # subprocess.run() bên dưới — báo cho 3 script con biết ĐỪNG tự khóa lại
    # (chúng có cơ chế tự khóa riêng khi chạy TRỰC TIẾP, không qua sync_all.py)
    # để tránh deadlock: con đợi khóa cha đang giữ, cha đợi con chạy xong.
    child_env = dict(os.environ)
    child_env["EBM_MASTER_LEDGER_LOCK_HELD"] = "1"

    # Nạp tất cả (tự backup + chống trùng pmid|doi|title, kể cả trong cùng lượt)
    r = subprocess.run(
        [py, os.path.join(HERE, "ingest_dashboard.py")] + files + ["--today", today],
        cwd=HUB, env=child_env,
    )
    if r.returncode != 0:
        print("⚠ ingest_dashboard.py trả mã lỗi %s — dừng, KHÔNG sinh lại danh mục." % r.returncode)
        return r.returncode

    # Bắc cầu chứng cứ từ hệ Dashboard Master (hub cũ) vào sổ cái thống nhất (dedup doi|pmid|topic)
    # SỬA 2026-07-22 (vòng lặp kiểm tra-hoàn thiện vòng 9, phát hiện HIGH): trước đây KHÔNG
    # gán biến kết quả/kiểm mã thoát — khác MỌI subprocess khác trong hàm này (dedupe.py,
    # ingest_dashboard.py, integrity_guard.py, build_antifacts.py bên dưới đều kiểm). Kết hợp
    # với JSONDecodeError/AssertionError không bắt ở bridge_master_ledger.py, một crash ở đó
    # từng hoàn toàn không được phát hiện — pipeline tiếp tục chạy như thể bước bắc cầu đã xong.
    r = subprocess.run(
        [py, os.path.join(HERE, "bridge_master_ledger.py"), "--today", today],
        cwd=HUB, env=child_env,
    )
    if r.returncode != 0:
        print("⚠ bridge_master_ledger.py trả mã lỗi %s — bước bắc cầu Dashboard Master có thể "
              "đã thất bại/dở dang. Kiểm tra sổ cái trước khi tin tưởng kết quả." % r.returncode)

    # CỔNG LIÊM CHÍNH SỔ CÁI: bổ sung references từ source.* và cách ly thẻ thiếu truy nguyên
    # trước khi sinh hub. Không bịa nguồn; thẻ không còn PMID/DOI/URL/references sẽ không được "apply".
    # online=True (`sync_all.py --online`) → xác minh PMID THẬT qua PubMed (chậm hơn — mỗi PMID
    # duy nhất 1 request; mặc định TẮT để giữ "một lệnh nhanh" hằng ngày như tài liệu mô tả).
    ig_cmd = [
        py,
        os.path.join(HERE, "integrity_guard.py"),
        "--fix",
        "--quarantine-untraceable",
        "--strict",
        "--today",
        today,
    ]
    if online:
        ig_cmd.append("--online")
    r = subprocess.run(ig_cmd, cwd=HUB, env=child_env)
    if r.returncode != 0:
        print("⛔ DỪNG sinh danh mục — integrity_guard.py chưa PASS.")
        return r.returncode
    if not online:
        print("  ℹ Chưa xác minh PMID online (mặc định tắt để nhanh). "
              "Chạy 'python3 tools/sync_all.py --online' định kỳ để xác minh PMID thật qua PubMed.")

    # CỔNG LIÊM CHÍNH ID (chống lỗi seq cũ tái phát) + cảnh báo thẻ thiếu truy nguyên
    try:
        led = json.load(open(os.path.join(HUB, "EBM_MASTER.json"), encoding="utf-8"))
        lc = led.get("evidence_cards", [])
        assert_unique(lc)
        miss = [c.get("id") for c in lc
                if not (
                    c.get("source", {}).get("pmid")
                    or c.get("source", {}).get("doi")
                    or c.get("source", {}).get("url")
                    or c.get("references")
                )]
        if miss:
            print("⚠ %d thẻ THIẾU PMID/DOI/URL/references — đã bị integrity_guard cách ly: %s%s" %
                  (len(miss), ", ".join(miss[:8]), " …" if len(miss) > 8 else ""))
    except AssertionError as e:
        print("⛔ DỪNG sinh danh mục — %s. Chạy: python3 tools/fix_duplicate_ids.py" % e)
        return 1
    except json.JSONDecodeError as e:
        # SỬA 2026-07-22 (vòng lặp kiểm tra-hoàn thiện vòng 9, phát hiện MEDIUM): khối này
        # trước đây CHỈ bắt AssertionError — JSON hỏng/ghi dở (sau khi 3 subprocess vừa ghi
        # vào EBM_MASTER.json) sẽ crash sync_all.py bằng traceback thô ở giai đoạn CUỐI pipeline,
        # khác hẳn phần còn lại của file vốn xử lý JSONDecodeError rất cẩn thận (vd dòng
        # dedupe.py/ingest_dashboard.py phía trên).
        print("⛔ DỪNG sinh danh mục — EBM_MASTER.json hỏng/ghi dở sau khi ghi (%s). "
              "Phục hồi từ bản backup gần nhất trong EBM_MASTER/BACKUPS/ rồi chạy lại." % e)
        return 1

    # Tự động gán chuyên khoa cho thẻ mới ingest còn "specialty" rỗng (best-effort, không
    # chặn sync nếu lỗi — trước đây phải chạy tay ebm_complete_upgrade.py một lần, tồn đọng
    # tái sinh mỗi lượt ingest mới; vá 2026-07-05 sau kiểm định đối kháng phát hiện 7→20 thẻ).
    try:
        subprocess.run([py, os.path.join(HERE, "auto_specialty.py")], cwd=HUB)
    except Exception as exc:  # noqa: BLE001
        print("  ⚠ Bỏ qua tự động gán chuyên khoa (%s) — chạy tay sau: python3 tools/auto_specialty.py" % exc)

    # Sinh lại danh mục + webapp + bản đồ liên kết.
    # Fail-closed: các generator là sản phẩm bác sĩ mở trực tiếp, nên không được
    # in "đồng bộ hoàn tất" nếu một bước cuối bị traceback.
    for generator in ("gen_catalog_html.py", "gen_webapp_html.py", "gen_links_html.py"):
        r = subprocess.run([py, os.path.join(HERE, generator)], cwd=HUB)
        if r.returncode != 0:
            print("⛔ DỪNG sync_all — %s trả mã lỗi %s." % (generator, r.returncode))
            return r.returncode
    for ten in ("DANH_MUC.html", "EBM_WEBAPP.html", "EBM_LIENKET.html"):
        try:
            chuan_trang_trung_tam(os.path.join(HUB, ten))
        except Exception as exc:  # noqa: BLE001 — trang vẫn đủ nội dung, chỉ thiếu bước số mũ
            print("  ⚠ %s chưa qua bước chuẩn hoá số mũ (%s)." % (ten, exc))

    # Làm giàu THƯ VIỆN chứng cứ (EBM-Dashboards/library.json) TRƯỚC khi dựng Antifacts → mọi
    # dashboard tích lũy ĐẦY ĐỦ badge (Áp dụng/Cân nhắc/PMID), không chỉ tiêu đề. Idempotent;
    # PYTHONUTF8 để chạy được cả trên Windows (console cp1252). Lỗi bước này KHÔNG chặn sync.
    bl = os.path.join(STAGING, "tools", "build_library.py")
    if os.path.exists(bl):
        try:
            subprocess.run([py, bl, "add", "WebDashboard_*.html"], cwd=STAGING,
                           env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print("  ⚠ Bỏ qua làm giàu library.json (%s) — Antifacts vẫn dựng từ dữ liệu hiện có." % exc)

    # Sinh lại "Antifacts" — hub EBM theo CHUYÊN KHOA (cập nhật + thang điểm + công cụ NC).
    # Đọc trực tiếp EBM-Dashboards/ vừa đồng bộ → mọi cập nhật mới tự xuất hiện. Chỉ dùng stdlib.
    antifacts = os.path.join(ONEDRIVE, "Claude AI", "tools", "build_antifacts.py")
    has_antifacts = os.path.exists(antifacts)
    if has_antifacts:
        # Vá 2026-07-11 (vòng 8): trước đây KHÔNG kiểm mã thoát — crash bị nuốt âm thầm,
        # pipeline vẫn in "ĐỒNG BỘ TÍCH LUỸ HOÀN TẤT" dù Antifacts.html không được cập nhật.
        try:
            r = subprocess.run([py, antifacts])
            if r.returncode != 0:
                print("  ⚠ build_antifacts.py trả mã lỗi %s — Antifacts.html CÓ THỂ CHƯA cập nhật." % r.returncode)
        except Exception as exc:  # noqa: BLE001
            print("  ⚠ Bỏ qua dựng Antifacts (%s) — chạy tay sau: python3 tools/build_antifacts.py" % exc)
    else:
        print("  (bỏ qua Antifacts — không thấy tools/build_antifacts.py)")

    # Sinh BỘ NGUỒN NotebookLM (Markdown trung thành) từ WEB_DASHBOARDS — TÍCH LUỸ, lọc dashboard
    # giả/mẫu. CHỈ sinh file .md ở máy (EBM_MASTER/NOTEBOOKLM_SOURCES/) để bác sĩ tự KÉO-THẢ vào
    # NotebookLM. KHÔNG đẩy lên Google Drive. Lỗi bước này KHÔNG chặn sync.
    nlm = os.path.join(HERE, "notebooklm_export.py")
    if os.path.exists(nlm):
        try:
            subprocess.run([py, nlm], cwd=HUB,
                           env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print("  ⚠ Bỏ qua sinh nguồn NotebookLM (%s)." % exc)

    print("\n✓ ĐỒNG BỘ TÍCH LUỸ HOÀN TẤT (idempotent, không trùng lặp).")
    print("  Mở: EBM_LIENKET.html (liên kết · tra nhanh)  ·  DANH_MUC.html  ·  EBM_WEBAPP.html")
    if has_antifacts:
        print("  Mở: Antifacts.html (trung tâm EBM theo chuyên khoa — cập nhật + thang điểm)")
    print("  NotebookLM: bộ nguồn .md ở EBM_MASTER/NOTEBOOKLM_SOURCES/ — kéo-thả thẳng vào NotebookLM.")
    return 0


_CHUOI_JSON = re.compile(r'"(?:[^"\\]|\\.)*"')
# Tên bài của PubMed mang sẵn thẻ; trang thoát ký tự nên bác sĩ đọc thấy «35<sup>0</sup> weeks», «<i>Clostridioides difficile</i>». Số trong <sup>
# thành ký tự mũ, thẻ còn lại bỏ đi và giữ chữ. Phần HTML chỉ đụng thẻ đã thoát ký tự: «<i>» thật ở đó là định dạng của trang.
_THE_TEN_BAI = re.compile(r"(?:&lt;|<)(?:sup(?:&gt;|>)([0-9+−-]{1,4})(?:&lt;|<)\\?/sup|\\?/?(?:i|su[bp]|scp))(?:&gt;|>)")
_THE_DA_THOAT = re.compile(_THE_TEN_BAI.pattern.replace("(?:&lt;|<)", "&lt;").replace("(?:&gt;|>)", "&gt;"))
_NANG = str.maketrans("0123456789+-−", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻")


def _bo_the_ten_bai(s, mau):
    return mau.sub(lambda m: (m[1] or "").translate(_NANG), s)


def chuan_trang_trung_tam(duong):
    """Ba trang trung tâm (DANH_MUC, EBM_WEBAPP, EBM_LIENKET) lấy chữ thẳng từ sổ cái: ký hiệu viết dính («I2», «×109/L», «mm3») hiện
    thành số mũ thật, thẻ lẫn trong tên bài thì bỏ, kèm phông cho số mũ (bác sĩ 27/12/2026). Sổ cái KHÔNG đổi. Trong <script> chỉ sửa chuỗi
    dữ liệu, không đụng mã."""
    import importlib.util  # noqa: PLC0415
    f = os.path.join(ONEDRIVE, "Claude AI", "sync", "skills", "cap-nhat-chung-cu-y-khoa", "tools", "trinh_bay_chuan.py")
    sp = importlib.util.spec_from_file_location("trinh_bay_chuan_sync_all", f)
    tbc = importlib.util.module_from_spec(sp)
    sys.modules["trinh_bay_chuan_sync_all"] = tbc
    sp.loader.exec_module(tbc)
    with open(duong, encoding="utf-8") as fh:
        cu = fh.read()
    phan = re.split(r"(<script\b[^>]*>.*?</script>)", cu, flags=re.S | re.I)
    moi = "".join(_CHUOI_JSON.sub(lambda m: tbc.chuan_ky_hieu(_bo_the_ten_bai(m[0], _THE_TEN_BAI)), x) if i % 2
                  else tbc.chuan_ky_hieu(_bo_the_ten_bai(x, _THE_DA_THOAT)) for i, x in enumerate(phan))
    moi = tbc.gan_phong_so_mu(moi)
    if moi != cu:
        with open(duong + ".tam", "w", encoding="utf-8") as fh:
            fh.write(moi)
        os.replace(duong + ".tam", duong)
    return moi != cu


def main():
    configure_utf8_stdio()
    online = "--online" in sys.argv[1:]

    # Toàn bộ ghi sổ cái nằm trong KHÓA → serial hoá với bộ ghi khác (launchd weekly_safety…)
    with ledger_lock():
        return _run(online=online)


if __name__ == "__main__":
    sys.exit(main())
