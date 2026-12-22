#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TỰ KHỞI ĐỘNG giám sát chứng cứ — thay cho lịch launchd vốn CHƯA BAO GIỜ nổ.

VÌ SAO CÓ (13/08/2026)
======================
Đo trực tiếp bằng `launchctl print`:

    com.medicalebm.weeklysafety    runs = 0   last exit code = (never exited)
    com.medicalebm.monthlyupdate   runs = 0   last exit code = (never exited)

`runs = 0` KHÔNG phải sự cố nhất thời — đó là trạng thái kể từ khi cài (11/07).
`StartCalendarInterval` đòi máy phải ĐANG THỨC đúng 19:00 thứ Bảy; MacBook đóng
nắp thì job không chạy và launchd không bù lại đáng tin. Trên Windows còn tệ hơn:
không có launchd nào cả.

Hệ quả đúng như đã đo: mọi lần chứng cứ được cập nhật đều do bác sĩ CHỦ ĐỘNG hỏi.
Một hệ chỉ động đậy khi được gọi là CÔNG CỤ, không phải hệ agent. Đây là chốt
đóng đúng khoảng trống đó.

CÁCH VÁ: bám theo thói quen THẬT, không bám đồng hồ
====================================================
Bác sĩ mở phiên Claude gần như mỗi ngày. Vậy lấy chính lúc mở phiên làm nhịp:
nếu giám sát đã quá hạn thì PHÓNG NGAY tiến trình thu thập ở NỀN (detached), rồi
trả quyền điều khiển lại tức thì. Không phụ thuộc máy có thức lúc 19:00 hay không,
và chạy giống nhau trên cả macOS lẫn Windows.

RANH GIỚI — đọc trước khi mở rộng file này
===========================================
1. CHỈ phóng được hai script CHỦ SỞ HỮU trong `OWNER` bên dưới. Doctrine đã chốt
   "owner thu thập duy nhất là weekly_safety.sh + monthly_update.sh"; mọi routine
   khác chỉ được dùng candidate queue. Công cụ này KHÔNG tự viết bộ thu thập mới.
2. Hai script đó THU THẬP và BÁO CÁO, không phát hành: bước nối Hub của chúng đã
   fail-closed theo `source_health`, và Cổng A/B vẫn nguyên vẹn. Không có đường
   nào từ đây tới việc đổi `decision`/`gradeLevel` của một mục chứng cứ.
3. Có CÔNG TẮC TẮT: tạo file `.tu-khoi-dong-tat` ở gốc repo là dừng hẳn.
4. Không bao giờ phóng chồng: khoá theo PID, coi là treo sau `HAN_TREO_GIO`.
5. Giãn nhịp phóng lại (CAPA-20261212-01): hai lần TỰ PHÓNG cùng một việc cách nhau
   ít nhất `GIAN_NHIP_GIO` giờ, tối đa `TRAN_PHONG_NGAY` lần/ngày. Bị giãn nhịp thì
   LUÔN in một dòng (kể cả `--im-khi-on`) — không im lặng.

Dùng:
    python3 tools/tu_khoi_dong.py             # xem sẽ làm gì, KHÔNG phóng
    python3 tools/tu_khoi_dong.py --phong     # phóng thật ở nền
    python3 tools/tu_khoi_dong.py --phong --im-khi-on   # cho hook
    python3 tools/tu_khoi_dong.py --tat / --bat         # công tắc

Mã thoát: 0 = không cần làm gì hoặc đã phóng · 1 = quá hạn mà chưa phóng · 2 = lỗi.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
import importlib.util as _ilu_mea  # noqa: E402
_sp_mea = _ilu_mea.spec_from_file_location("_bst_tkd", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst_mea = _ilu_mea.module_from_spec(_sp_mea)
_sp_mea.loader.exec_module(_bst_mea)
PROJ = _bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")
KHOA = REPO / ".tu-khoi-dong.json"
CONG_TAC_TAT = REPO / ".tu-khoi-dong-tat"
NHAT_KY = PROJ / "data/archive/tu_khoi_dong.log"

# CHỈ các script trong allowlist này được phóng. Thêm mục = đổi doctrine — cần bác sĩ
# duyệt (mục 'quy' đã duyệt 15/08/2026 qua LÔ 0/Q3 của kế hoạch kiện toàn).
OWNER = {
    "tuan": {
        "script": PROJ / "scripts/weekly_safety.sh",
        "log": PROJ / "data/archive/launchd_weekly.log",
        # Nhịp TUẦN từ 22/12/2026 (bác sĩ: «An toàn thuốc hằng tuần»; 13/11–22/12 là nhịp tháng, 35 ngày). PHẢI bằng
        # `kiem_do_tuoi_chung_cu.HAN_AN_TOAN_NGAY`: hai số lệch thì hook báo quá hạn mà lưới chạy bù không phóng, hoặc ngược lại.
        "han_ngay": 10,
        "ten": "giám sát an toàn thuốc",
    },
    "thang": {
        "script": PROJ / "scripts/monthly_update.sh",
        "log": PROJ / "data/archive/launchd_monthly.log",
        "han_ngay": 35,          # chu kỳ tháng, nới 5 ngày
        "ten": "cập nhật guideline hằng tháng",
    },
    # CHỦ SỞ HỮU THỨ BA — bác sĩ duyệt Q3 ngày 15/08/2026 (LÔ 0 kế hoạch kiện toàn):
    # quét "chứng cứ bị vượt qua" toàn kho theo QUÝ, canh chỉ số "guideline đang dùng
    # nhưng đã bị thay thế = 0" vốn trước đó không ai canh định kỳ.
    # CHỦ SỞ HỮU THỨ TƯ (15/08/2026, vòng «tự động tốt nhất + trung thực»): nhịp
    # THÁNG của PHA 3 mục 4 — validate ledger · truy nguyên toàn sổ · sức khoẻ sổ
    # nguồn · eval gold set. Trước đây 4 tool này chỉ chạy khi có người gõ ⇒ nhịp
    # tháng chỉ tồn tại trên giấy.
    "thang_liem_chinh": {
        "script": PROJ / "scripts/evidence_integrity_monthly.sh",
        "log": PROJ / "data/archive/evidence_integrity.log",
        "han_ngay": 35,
        "ten": "liêm chính chứng cứ hằng tháng (ledger·truy nguyên·nguồn·eval)",
    },
    "quy": {
        "script": PROJ / "scripts/quarterly_superseded.sh",
        "log": PROJ / "data/archive/quarterly_superseded.log",
        "han_ngay": 92,          # chu kỳ quý, nới 2 ngày
        "ten": "quét chứng cứ bị vượt qua (quý)",
    },
}

HAN_TREO_GIO = 3       # tiến trình chạy quá ngần này giờ thì coi là treo, cho phóng lại

# GIÃN NHỊP PHÓNG LẠI — CAPA-20261212-01 (12/12/2026).
# `qua_han()` coi lượt cuối LỖI/chết giữa chừng là «cần chạy lại NGAY» và không có nhịp lùi nào. Sáng 12/12 lượt tuần
# lỗi ở bước (1)(2) mỗi lần, mà mỗi phiên mở ra lại phóng thêm một lượt: 15 lần «TỰ PHÓNG tuan» từ 06:35 tới 10:11,
# kéo theo 5 email «[EBM Alert]» trùng nội dung. Lỗi tất định không tự hết sau vài phút — phóng lại dồn dập chỉ nhân
# tác dụng phụ (email, tải nguồn, nguy cơ bị chặn IP). Nay đếm các dòng «TỰ PHÓNG <mã>» trong `NHAT_KY`.
GIAN_NHIP_GIO = 6        # hai lần TỰ PHÓNG cùng một việc phải cách nhau ít nhất ngần này giờ
TRAN_PHONG_NGAY = 2      # mỗi việc tự phóng tối đa ngần này lần trong một ngày (giờ máy)
_DONG_TU_PHONG = re.compile(r"^===== (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) : TỰ PHÓNG (\S+) =====\s*$")

# Khoá một lượt CỦA CHÍNH SCRIPT chủ sở hữu (`medical-ebm-automation/scripts/_khoa_mot_luot.sh`, 29/09/2026) — HỢP
# ĐỒNG tên/vị trí với script đó: `$EBM_KHOA_DIR` hoặc `~/.claude/ebm-khoa/<tên script>.khoa/{pid,luc}`, hạn 6 giờ.
KHOA_SCRIPT_HAN_GIAY = 21600


def _khoa_script_dang_giu(ma: str) -> int | None:
    """PID của lượt script chủ sở hữu ĐANG chạy (do bất kỳ ai phóng: tác vụ lịch, chạy tay, hook), hoặc None.

    29/09/2026: `dang_chay()` chỉ biết lượt do CHÍNH hook này phóng. Tác vụ lịch nổ bù lúc 18:31 (máy vừa bật) ⇒ log
    «BẮT ĐẦU chưa KẾT THÚC» ⇒ `qua_han()` coi là lượt đã chết ⇒ 18:33 phóng thêm lượt thứ hai chạy chồng.
    """
    goc = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
    thu_muc = goc / f"{OWNER[ma]['script'].stem}.khoa"
    try:
        pid = int((thu_muc / "pid").read_text(encoding="utf-8").strip())
        luc = int((thu_muc / "luc").read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None
    if dt.datetime.now().timestamp() - luc >= KHOA_SCRIPT_HAN_GIAY or not _con_song(pid):
        return None
    return pid


def _doc_khoa() -> dict:
    try:
        return json.loads(KHOA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _ghi_khoa(d: dict) -> None:
    try:
        KHOA.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def _con_song(pid: int) -> bool:
    """Tiến trình còn chạy không. `os.kill(pid, 0)` không gửi tín hiệu nào,
    chỉ hỏi kernel — an toàn."""
    if sys.platform == "win32":
        try:
            r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"],
                               capture_output=True, text=True, timeout=10, encoding="utf-8", errors="replace")
            return str(pid) in r.stdout
        except Exception:  # noqa: BLE001 — chốt không được làm chết phiên
            return False
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def dang_chay() -> str | None:
    """Tên việc đang chạy dở, hoặc None. Tự dọn khoá mồ côi/treo."""
    k = _doc_khoa()
    pid, viec, luc = k.get("pid"), k.get("viec"), k.get("luc")
    if not pid or not viec:
        return None
    if not _con_song(int(pid)):
        _ghi_khoa({})               # tiến trình đã xong/chết → dọn khoá
        return None
    try:
        bat_dau = dt.datetime.fromisoformat(luc)
        if (dt.datetime.now() - bat_dau).total_seconds() > HAN_TREO_GIO * 3600:
            return None             # treo quá lâu → cho phóng lại
    except (TypeError, ValueError):
        pass
    return viec


def _doc_trang_thai(log: Path) -> tuple[dt.date | None, str]:
    """Dùng LẠI `lan_chay_cuoi()` của `kiem_do_tuoi_chung_cu` — MỘT bản duy nhất.

    Hai công cụ này hỏi cùng một câu ("lượt giám sát cuối ra sao?") nên phải dùng
    chung một câu trả lời; hai bản riêng sẽ phân kỳ đúng như đã xảy ra hôm nay.
    """
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_dotuoi", Path(__file__).resolve().parent / "kiem_do_tuoi_chung_cu.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m.lan_chay_cuoi(log)
    except Exception:  # noqa: BLE001 — chốt không được phép làm chết phiên
        if not (log.exists() and log.stat().st_size > 0):
            return None, ""
        return dt.date.fromtimestamp(log.stat().st_mtime), ""


def qua_han() -> list[tuple[str, int]]:
    """Các việc đã quá hạn, kèm số ngày kể từ lần chạy cuối (-1 = chưa từng chạy).

    VÁ 14/08/2026 — VÁ DỞ DANG CỦA CHÍNH HÔM QUA. `kiem_do_tuoi_chung_cu` đã được
    sửa để đọc KẾT QUẢ lượt chạy thay vì chỉ nhìn `st_mtime`, nhưng hàm này — dùng
    CÙNG tín hiệu cho CÙNG mục đích — thì bị bỏ sót.

    Hậu quả nếu để nguyên: hai script giám sát ghi "BẮT ĐẦU" ngay lúc khởi động, nên
    một lượt **khởi động rồi chết** vẫn làm mtime tươi ⇒ `qua_han()` kết luận "còn
    hạn" ⇒ **KHÔNG phóng lại**. Giám sát hỏng vĩnh viễn mà không bao giờ được thử lại,
    và cũng không ai được báo. Đúng vòng lặp im lặng mà BH19 vừa bịt ở đầu kia.

    Nay: lượt cuối LỖI hoặc CHƯA KHÉP LẠI ⇒ coi như cần chạy lại, bất kể mtime.

    VÁ 22/09/2026 (phản biện vòng 2, review:cong-rut-bai #8) — nhãn `KHONG_CAN_LAP_LAI`
    (0 mục để dò / lượt bị giới hạn cố ý / thiếu công cụ, xem `quarterly_superseded.sh`)
    CỐ Ý KHÔNG rơi vào nhánh "LỖI" — retry ngay không giúp gì vì tình trạng gốc không đổi
    giữa các lần chạy, và trước khi có nhãn này, `quarterly_superseded.sh` gộp cả ba tình
    trạng tất định đó chung với lỗi thật, khiến hàm này phóng lại quét ~326 lời gọi NCBI
    MỖI LẦN MỞ PHIÊN một cách vô ích. Nay xử lý như "PASS" — vẫn chịu ngưỡng `han_ngay`
    ngày bình thường, không được miễn hạn hoàn toàn (một lượt CHUA_DO/MAU cũ vẫn nên được
    thử lại sau khi đủ lâu, phòng khi dữ liệu gốc đã đổi).
    """
    ra: list[tuple[str, int]] = []
    hom_nay = dt.date.today()
    for ma, v in OWNER.items():
        log = v["log"]
        if not log.exists() or log.stat().st_size == 0:
            ra.append((ma, -1))
            continue
        ngay, tt = _doc_trang_thai(log)
        if ngay is None:
            ra.append((ma, -1))
            continue
        cach = (hom_nay - ngay).days
        if tt == "LỖI":
            ra.append((ma, cach))          # lượt cuối hỏng → phải chạy lại
        elif tt == "KHONG_CAN_LAP_LAI":
            if cach > v["han_ngay"]:
                ra.append((ma, cach))      # tất định nhưng đã lâu → thử lại, không ép ngay
        elif tt == "DANG_DO":
            # Có BẮT ĐẦU mà không có KẾT THÚC: đang chạy dở, hoặc đã chết. Khoá PID
            # ở `dang_chay()` lo trường hợp ĐANG chạy; tới đây nghĩa là tiến trình
            # không còn sống ⇒ lượt đó đã chết giữa chừng, cần chạy lại.
            ra.append((ma, cach))
        elif cach > v["han_ngay"]:
            ra.append((ma, cach))
    return ra


def _lan_tu_phong(ma: str) -> list[dt.datetime]:
    """Các mốc TỰ PHÓNG của việc `ma`, đọc từ dòng tiêu đề mà `phong()` ghi vào `NHAT_KY`.

    Không có nhật ký (máy mới) ⇒ danh sách rỗng. Dòng sai khuôn bị bỏ qua."""
    try:
        noi = NHAT_KY.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    ra: list[dt.datetime] = []
    for dong in noi.splitlines():
        m = _DONG_TU_PHONG.match(dong)
        if not m or m.group(2) != ma:
            continue
        try:
            ra.append(dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
        except ValueError:
            continue
    return ra


def ly_do_gian_nhip(ma: str, bay_gio: dt.datetime | None = None) -> str | None:
    """Lý do CHƯA được tự phóng lại `ma` (chuỗi), hoặc None nếu được phóng.

    Hai luật độc lập: trần `TRAN_PHONG_NGAY` lần trong ngày, và khoảng cách tối thiểu `GIAN_NHIP_GIO` giờ từ lần
    gần nhất. Mốc ở TƯƠNG LAI (đồng hồ máy lùi) vẫn tính là «gần» ⇒ giãn nhịp — chiều an toàn."""
    bay_gio = bay_gio or dt.datetime.now()
    lan = _lan_tu_phong(ma)
    hom_nay = [t for t in lan if t.date() == bay_gio.date()]
    if len(hom_nay) >= TRAN_PHONG_NGAY:
        return f"đã tự phóng {len(hom_nay)} lần hôm nay (trần {TRAN_PHONG_NGAY} lần/ngày)"
    if lan:
        gan = max(lan)
        if bay_gio - gan < dt.timedelta(hours=GIAN_NHIP_GIO):
            return f"lần tự phóng gần nhất lúc {gan:%H:%M %d/%m}, chưa đủ {GIAN_NHIP_GIO} giờ"
    return None


def phong(ma: str) -> tuple[bool, str]:
    """Phóng script chủ sở hữu ở NỀN, tách hẳn khỏi phiên Claude.

    Tách tiến trình là bắt buộc: một lượt quét đi mạng có thể mất nhiều phút, mà
    hook SessionStart chỉ có vài chục giây. Chạy đồng bộ sẽ làm treo lúc mở phiên —
    đúng kiểu phiền toái khiến người ta tắt luôn cơ chế tự động.
    """
    v = OWNER[ma]
    sc = v["script"]
    if not sc.exists():
        return False, f"không thấy {sc.relative_to(REPO)}"
    NHAT_KY.parent.mkdir(parents=True, exist_ok=True)
    try:
        f = open(NHAT_KY, "a", encoding="utf-8")
        f.write(f"\n===== {dt.datetime.now():%Y-%m-%d %H:%M:%S} : TỰ PHÓNG {ma} =====\n")
        f.flush()
        kw: dict = {"cwd": str(PROJ), "stdout": f, "stderr": subprocess.STDOUT, "stdin": subprocess.DEVNULL}
        if sys.platform == "win32":
            # CREATE_NEW_PROCESS_GROUP + DETACHED_PROCESS: sống tiếp khi phiên đóng
            kw["creationflags"] = 0x00000200 | 0x00000008
            lenh = ["bash", str(sc)]
        else:
            kw["start_new_session"] = True     # tách session → không chết theo Claude
            lenh = ["bash", str(sc)]
        p = subprocess.Popen(lenh, **kw)  # noqa: S603 — lệnh từ allowlist OWNER, không từ đầu vào
    except (OSError, subprocess.SubprocessError) as e:
        return False, f"không phóng được: {e}"
    _ghi_khoa({"pid": p.pid, "viec": ma, "luc": dt.datetime.now().isoformat(timespec="seconds")})
    return True, f"đã phóng ở nền (pid {p.pid}), ghi vào {NHAT_KY.relative_to(REPO)}"


def _canh_lich_nen() -> None:
    """In cảnh báo khi tác vụ lịch nền LỠ kỳ (dấu vết đầu ra không có) — nối cảm biến `kiem_lich_nen` vào lúc mở phiên.

    Trước đó cảm biến chỉ nằm trong `tu_de_xuat_viec` (chỉ chạy khi có người hỏi «còn gì để làm») nên tuần 14/09 lỡ
    lịch mà lúc mở phiên không ai nói gì. Lỗi của chính cảm biến được nói ra (KHÔNG im lặng) nhưng không bao giờ
    làm hỏng việc phóng giám sát; không kết luận «ổn» khi không đo được.
    """
    cong_cu = REPO / "tools" / "kiem_lich_nen.py"
    if not cong_cu.exists():
        return
    try:
        r = subprocess.run([sys.executable, str(cong_cu), "--im-khi-on"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"⚠ Cảm biến lịch nền KHÔNG chạy được ({type(exc).__name__}) — không biết tác vụ nền có lỡ kỳ không.")
        return
    if r.returncode not in (0, 1):
        print(f"⚠ Cảm biến lịch nền lỗi (mã {r.returncode}) — không biết tác vụ nền có lỡ kỳ không.")
        return
    if (r.stdout or "").strip():
        print(r.stdout.rstrip())


def main() -> int:
    ap = argparse.ArgumentParser(description="Tự khởi động giám sát chứng cứ")
    ap.add_argument("--phong", action="store_true", help="thật sự phóng ở nền")
    ap.add_argument("--im-khi-on", action="store_true", help="chỉ nói khi có việc")
    ap.add_argument("--tat", action="store_true", help="tắt hẳn cơ chế tự khởi động")
    ap.add_argument("--bat", action="store_true", help="bật lại")
    a = ap.parse_args()

    if a.tat:
        CONG_TAC_TAT.write_text("Tắt tự khởi động giám sát. Xoá file này để bật lại.\n",
                                encoding="utf-8")
        print("✓ ĐÃ TẮT tự khởi động. Giám sát chỉ chạy khi bác sĩ gọi tay.")
        return 0
    if a.bat:
        CONG_TAC_TAT.unlink(missing_ok=True)
        print("✓ ĐÃ BẬT lại tự khởi động.")
        return 0
    _canh_lich_nen()  # chỉ ĐỌC, luôn chạy — cảm biến người chết không phụ thuộc công tắc phóng (P2-01)
    if CONG_TAC_TAT.exists():
        if not a.im_khi_on:
            print("⏸ Tự khởi động ĐANG TẮT (có file .tu-khoi-dong-tat).")
        return 0

    đang = dang_chay()
    if đang:
        if not a.im_khi_on:
            print(f"⏳ Đang chạy: {OWNER[đang]['ten']} — chờ xong, không phóng chồng.")
        return 0

    can = qua_han()
    if not can:
        if not a.im_khi_on:
            print("🟢 Giám sát còn hạn — không cần phóng.")
        return 0

    # Chỉ phóng MỘT việc mỗi lượt: hai lượt quét mạng cùng lúc dễ bị nguồn chặn IP,
    # và bản thân việc bị chặn lại tạo báo động giả ở chốt kiểm nguồn.
    # Giãn nhịp (CAPA-20261212-01): việc vừa tự phóng gần đây thì bỏ qua — LUÔN in ra, không im lặng.
    chon: tuple[str, int] | None = None
    for ma_x, cach_x in can:
        ly_do = ly_do_gian_nhip(ma_x)
        if ly_do:
            print(f"⏸ TỰ KHỞI ĐỘNG giãn nhịp: {OWNER[ma_x]['ten']} — {ly_do}; không tự phóng lại. "
                  f"Lượt cuối hỏng thì đọc log rồi chạy tay: bash {OWNER[ma_x]['script'].relative_to(REPO).as_posix()}")
            continue
        chon = (ma_x, cach_x)
        break
    if chon is None:
        return 1
    ma, cach = chon
    ten = OWNER[ma]["ten"]
    mo_ta = "CHƯA TỪNG chạy" if cach < 0 else f"quá hạn {cach} ngày"

    pid_giu = _khoa_script_dang_giu(ma)
    if pid_giu:
        if not a.im_khi_on:
            print(f"⏳ Đang chạy: {ten} (pid {pid_giu}, do tác vụ lịch hoặc nơi khác phóng) — không phóng chồng.")
        return 0

    if not a.phong:
        print(f"▸ {ten}: {mo_ta} → sẽ phóng ở nền (thêm --phong để làm thật).")
        return 1

    ok, tin = phong(ma)
    if a.im_khi_on:
        print("")
    print(f"{'🚀' if ok else '⚠'} TỰ KHỞI ĐỘNG: {ten} ({mo_ta}) — {tin}")
    if ok:
        print("   Chạy ở nền, không chặn phiên. Kết quả vào hàng ỨNG VIÊN;")
        print("   KHÔNG tự phát hành — Cổng A/B vẫn do bác sĩ giữ.")
        print("   Tắt hẳn: python3 tools/tu_khoi_dong.py --tat")
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
