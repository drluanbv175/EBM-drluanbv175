#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CẢM BIẾN NGƯỜI CHẾT cho lịch nền — mỗi KỲ lịch phải để lại dấu vết đầu ra (T2-01/T2-04, 20/09/2026).

Vì sao có (đo 20/09/2026): 3/4 tác vụ nền bị XOÁ khỏi bộ lập lịch từ 07/09 và kỳ thứ Hai 14/09 không nổ, nhưng
mọi cảm biến đều im: `giac_quan_lich_nen` chỉ so «ngày PASS cuối» trong log thu thập — lượt chạy TAY 16/09 làm PASS
cuối mới hơn kỳ lỡ nên kỳ lỡ vô hình; `kiem_do_tuoi_chung_cu` in «🟢 còn hoạt động» theo tuổi dashboard; ESD05 chấm
PASS chỉ vì tệp `SKILL.md` tồn tại (tệp vẫn còn sau khi tác vụ bị xoá). Phải kiểm toán tay mới thấy.

Nguyên tắc: (1) tính THEO TỪNG KỲ — dựng danh sách lần nổ kỳ vọng từ cron rồi tìm dấu vết ĐỦ GẦN kỳ đó; một lượt chạy
tay chen giữa KHÔNG xoá dấu vết «kỳ không nổ đúng hẹn»; (2) dấu vết đọc THỜI ĐIỂM GHI TRONG NỘI DUNG (dòng KẾT THÚC,
tên tệp theo tuần ISO), không dùng mtime (OneDrive/chạy tay làm mtime tươi giả); (3) thiếu nguyên liệu (bản sao git
trần: không có log/queue) ⇒ ⚪ không đo được, KHÔNG đỏ (BH08); (4) CHỈ ĐO và BÁO — không tự tạo/xoá tác vụ.

Sổ khai kỳ vọng: `sync/lich-nen-ky-vong.json` (đi qua git). Python không gọi được MCP `scheduled-tasks`, nên đây là
đo GIÁN TIẾP qua đầu ra; muốn biết chắc trạng thái bộ lập lịch, phiên Claude gọi `list_scheduled_tasks`.

Mức: 🔴 (0) kỳ gần nhất LỠ hẳn (không dấu vết) · 🟠 (1) chỉ có lượt trễ/chạy bù ngoài hạn (lịch không nổ đúng hẹn), hoặc lượt
  trong hạn KHÔNG TRỌN (mã KẾT THÚC ngoài `MA_TRON`, 14/11/2026)
· 🟡 (2) kỳ cũ hơn đã lỡ nhưng kỳ sau đã chạy lại (còn trong cửa sổ) — chỉ in khi chạy KHÔNG cờ; `--im-khi-on` (hook)
  im lặng với mức này vì không còn việc gì để làm (02/10/2026, HV-08).
Mã thoát: 0 = mọi kỳ đến hạn đều có dấu vết đúng hẹn (hoặc KHÔNG đo được kỳ nào — tiêu đề ⚪) · 1 = có 🔴/🟠.

26/09/2026 (#35): khi KHÔNG tác vụ nào đo được (ok == 0), tiêu đề là ⚪ «không đo được», không
còn «🟢 Mọi kỳ … đúng hẹn (0 tác vụ có dấu vết)» — đúng mà rỗng, xanh giả. CỐ Ý KHÔNG dò log ở
repo y khoa ANH EM: bộ lập lịch chỉ sống trên Mac (bố cục lồng), log ở bản anh em trên Cloud chỉ
chứa lượt chạy tay ⇒ đọc nó sẽ báo «kỳ không nổ đúng hẹn» cho nhầm máy (đỏ giả). Mã thoát giữ 0:
`tu_khoi_dong._canh_lich_nen` coi mọi mã ngoài {0,1} là «cảm biến lỗi».

14/11/2026 (đính chính PR #339): tác vụ khai `dau_vet.tu_ngay` (mốc từ đó lượt lịch PHẢI ghi log — vd lệnh
`tools/ghi_dau_vet_lich.py` mới có trong SKILL từ kỳ đó) ⇒ (a) kỳ TRƯỚC mốc không xét bằng log (không đỏ giả cho kỳ chưa có
lệnh ghi dấu vết); (b) máy CÓ bản chạy của tác vụ (`~/.claude/scheduled-tasks/<id>/`, ghi đè bằng `EBM_TAC_VU_LICH_DIR`)
mà KHÔNG có tệp log ⇒ coi là CHƯA có dấu vết nào ⇒ kỳ từ mốc trở đi ra 🔴 lỡ. Trước đó trường hợp này in «⚪ không đọc
được log (bản sao trần/máy khác)» — nhãn sai trên chính máy chạy lịch, và đứng ⚪ mãi nếu lệnh ghi dấu vết ĐẦU TIÊN đã bị
cắt (chưa áp quyền): đúng kiểu gãy âm thầm. Máy KHÔNG có bản chạy (Cloud, bản sao trần, máy không chạy lịch) vẫn ⚪.

14/11/2026 (đọc MÃ của dòng KẾT THÚC): trước đó mọi dòng KẾT THÚC trong hạn đều tính kỳ «đúng hẹn», không đọc «(mã N)» ⇒ một
lượt dừng giữa chừng mà vẫn ghi «KẾT THÚC … (mã 2)» (dừng ở bước 0 tiền kiểm, mảng không đo được, nguồn giả) hiện xanh. Nay
mỗi dòng KẾT THÚC được phân xử theo hợp đồng mã CHUNG của các bộ ghi log lịch nền (`MA_TRON`, xem chú thích ở đó):
  · mã thuộc `MA_TRON` (0 sạch · 1 trọn lượt, có việc cho bác sĩ) hoặc «tổng thể=PASS» ⇒ lượt TRỌN, kỳ đúng hẹn;
  · mã khác (2 …) hoặc «tổng thể=CÓ BƯỚC LỖI» ⇒ 🟠 «lượt KHÔNG TRỌN (mã N)» — không đếm là đúng hẹn (kỳ cũ hơn: 🟡);
  · KẾT THÚC trong hạn mà KHÔNG đọc được mã (không «(mã N)», không «tổng thể=…» đã biết) ⇒ ⚪ không đo được — không phải
    đúng hẹn, cũng không phải lỡ. Cố ý KHÔNG coi mã 1 là «không trọn»: cả `ghi_dau_vet_lich --ma 1` lẫn `chu_trinh_chung_cu`
    mã 1 là lượt đi HẾT và có việc cho bác sĩ (log thật: kỳ rút bài 04/11 mã 1) — gọi đó là không trọn là 🟠 giả mỗi kỳ có việc.

16/12/2026 (THƯ MỤC LÀM VIỆC của tác vụ trong app): lượt Governor tuần 13/12 dừng ở bước 1 vì `git` báo «Unable to read
current working directory: Operation not permitted». Gốc: tác vụ `ebm-governor-nghien-cuu-tuan` là tác vụ DUY NHẤT có thư
mục làm việc `…/Claude AI/medical-ebm-automation` (mọi tác vụ khác ở gốc «Claude AI»), trái với SKILL («THƯ MỤC LÀM VIỆC =
gốc»). Hệ quả đo được ở cả hai lượt 06/12 và 13/12: lệnh tương đối của SKILL báo «No such file», `cd` về gốc bị trả lại,
danh sách quyền khai ở `.claude/settings.local.json` của GỐC không áp cho phiên mở ở thư mục con ⇒ lượt tự chế đường dẫn
(`../tools/…`, đường tuyệt đối) ngoài hợp đồng quyền; 13/12 lệnh tự chế gặp lỗi quyền đọc thư mục của git. Cảm biến này đọc
sổ cấu hình tác vụ của app (`claude-code-sessions/*/*/scheduled-tasks.json`, ghi đè bằng `EBM_CAU_HINH_LICH_APP`) và báo 🟠
khi thư mục làm việc của một tác vụ đã khai lệch `thu_muc_lam_viec` (mặc định «.» = gốc repo) — TRƯỚC kỳ kế, không đợi lượt
hỏng. Không đọc được sổ app (Cloud/Windows chưa có app/định dạng lạ) ⇒ bỏ qua im lặng: đây là kiểm thêm, không phải dấu vết
kỳ. Công cụ MCP `update_scheduled_task` không đổi được thư mục — chỉ người đổi ở trang tác vụ (Edit → Folder).

16/12/2026 (TÁC VỤ ĐÃ KHAI MÀ CHƯA TẠO trên máy chạy lịch): `ebm-governor-tu-thi-cong` (YC-12, bác sĩ duyệt 12/12, kỳ đầu
13/12) chưa từng được tạo trong app, nhưng cảm biến in «⚪ máy này không có bản chạy … Cloud/bản sao trần/máy không chạy lịch»
— nhãn sai trên chính máy đang chạy 7 tác vụ lịch, và đứng ⚪ mãi (đúng kiểu gãy âm thầm của 14/11, chỉ khác là bản chạy
cũng vắng). Sổ khai ghi rõ «chưa bật thì cảm biến báo kỳ lỡ». Nay: không log, không bản chạy của tác vụ, NHƯNG máy có bản
chạy (hoặc mục trong sổ app) của ít nhất MỘT tác vụ ANH EM đã khai trong cùng sổ ⇒ đây là máy chạy lịch của hệ ⇒ kỳ từ mốc
ra 🔴 mức «thieu_tac_vu» (chưa tạo/đã bị xoá; máy KHÔNG tự tạo — TQ-09). Không tác vụ anh em nào có mặt (Cloud, bản sao
trần, máy chỉ chạy tác vụ ngoài sổ) ⇒ vẫn ⚪ như cũ.

16/12/2026 (LƯỢT KHÔNG TRỌN ĐÃ BÙ): kỳ 13/12 của Governor tuần không trọn (mã 2, sai thư mục làm việc) rồi được bù bằng lượt
TRỌN 16/12 06:43 (mã 1) — thông điệp 🟠 chỉ nói «có lượt TRỄ», nên người đọc (và gợi ý «Run now … để bù» bên dưới) tưởng còn phải
bù. Mức GIỮ NGUYÊN 🟠 có chủ ý (khoá ở test 14/11 `test_khong_tron_trong_han_roi_chay_tre_van_cam_va_noi_ca_hai`): lượt bù có
thể là chạy tay, chưa chứng minh đường lịch tự chạy trọn — chỉ kỳ kế trọn ĐÚNG HẸN mới xoá. Nay thông điệp nói rõ lượt bù đã
TRỌN, KHÔNG cần «Run now» lại, và mức tự hết khi nào.

21/12/2026 (VÙNG MÙ — tác vụ BẬT trong app mà không ai canh): bản kiểm 21/12 đếm 29 thư mục bản chạy và chỉ 5 tác vụ trong sổ kỳ
vọng, rồi kết luận «24 tác vụ không cảm biến». Đo sống bằng `list_scheduled_tasks`: app chỉ có 8 tác vụ (6 bật định kỳ) — thư mục
bản chạy còn lại là xác tác vụ đã xoá, đếm chúng là đếm sai tập hợp. Nhưng vùng mù THẬT vẫn có: `ebm-thu-moi-hoi-thao-tuan` (bác sĩ
lập 14/12) đang bật, KHÔNG có trong sổ kỳ vọng, KHÔNG có nguồn git — lượt 21/12 «stopped» giữa chừng mà không cảm biến nào báo.
Nay đọc sổ app (cùng tệp với kiểm thư mục làm việc) lấy tác vụ BẬT ĐỊNH KỲ: chưa khai trong sổ kỳ vọng (và không nằm trong
`khong_canh` kèm lý do) ⇒ 🟠 «vung_mu»; không có `sync/scheduled-tasks/<id>/SKILL.md` ⇒ 🟠 «thieu_nguon_git» (app từng xoá cả loạt
tác vụ — mất là mất hẳn). Tác vụ một lần hoặc đang tắt không xét. Sổ app không đọc được ⇒ im lặng như kiểm thư mục (kiểm thêm).

22/12/2026 (CANH THEO SỔ LƯỢT CỦA APP — bác sĩ: «báo khi có tác vụ lịch lỡ kỳ hoặc chạy không trọn, cho mọi tác vụ đang bật chứ
không chỉ 5 tác vụ đã khai»): «vung_mu» chỉ nói «chưa ai canh», chưa CANH. App ghi mỗi lượt lịch thành một phiên
(`claude-code-sessions/*/*/local_*.json`, khoá `scheduledTaskId`) nên lỡ kỳ và dừng giữa chừng đo được cho MỌI tác vụ bật, khai hay
chưa — `kiem_luot_app`. Đo trên 68 lượt thật: `completedTurns` vắng ⇔ trạng thái «stopped» của `list_task_runs`. Ba điểm:
  · tác vụ CHƯA khai (hoặc khai `khong-co`): xét từng kỳ như trên — không lượt ⇒ lỡ, lượt sau hạn ⇒ trễ, mọi lượt trong hạn đều bị
    dừng ⇒ không trọn;
  · tác vụ ĐÃ khai: đầu ra vẫn là thước đo chính; sổ lượt chỉ thêm điều đầu ra không thấy được — phiên bị dừng SAU khi dấu vết đã
    ghi (log tháng do script ở bước 3 ghi, các bước sau có thể chưa chạy). Không báo hai lần cho một kỳ;
  · tệp SKILL.md mà app trỏ tới KHÔNG có trên đĩa ⇒ 🔴 «mat_tep» TRƯỚC kỳ kế. Đúng gốc của kỳ 20/12: đổi thư mục cấu hình lúc 16:42,
    cả ba tác vụ Chủ nhật «start_failed · task_file_missing» lúc 18:30–20:30, chỉ được bù trưa hôm sau.
Sổ app không đọc được ⇒ im lặng; cron không đọc được ⇒ ⚪ (không bao giờ thành «đúng hẹn»).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

GOC = Path(__file__).resolve().parents[1]
SO_KHAI = GOC / "sync" / "lich-nen-ky-vong.json"


def _tap(f: str, lo: int, hi: int) -> set[int]:
    """Tập giá trị của một trường cron: `*`, số, danh sách, khoảng `a-b`, bước `*/n` · `a-b/n`. Ngoài khuôn/ngoài miền ⇒ ValueError
    (bên gọi phải nói «không đọc được», không đoán)."""
    ra: set[int] = set()
    for phan in f.split(","):
        khoang, co_buoc, buoc = phan.partition("/")
        n = int(buoc) if co_buoc else 1
        if khoang == "*":
            dau, cuoi = lo, hi
        elif "-" in khoang:
            dau, cuoi = (int(x) for x in khoang.split("-"))
        else:
            dau = int(khoang)
            cuoi = hi if co_buoc else dau
        if n < 1 or not lo <= dau <= cuoi <= hi:
            raise ValueError(f"trường cron «{f}» ngoài miền {lo}–{hi}")
        ra.update(range(dau, cuoi + 1, n))
    return ra


def cac_ky(cron: str, tu: dt.date, den: dt.date) -> list[dt.datetime]:
    """Các lần nổ kỳ vọng của `cron` (5 trường; khuôn mỗi trường ở `_tap`) trong [tu, den], tăng dần. dow: 0/7=CN, 1=T2."""
    ph, gio, dom, thang, dow = cron.split()
    gio_phut = [(g, p) for g in sorted(_tap(gio, 0, 23)) for p in sorted(_tap(ph, 0, 59))]
    s_dom, s_thang = _tap(dom, 1, 31), _tap(thang, 1, 12)
    s_dow = {x % 7 for x in _tap(dow, 0, 7)}
    ra: list[dt.datetime] = []
    d = tu
    while d <= den:
        thu_cron = (d.weekday() + 1) % 7  # T2=1 … CN=0
        ok_dom, ok_dow = d.day in s_dom, thu_cron in s_dow
        # cron chuẩn: cả dom lẫn dow bị hạn chế ⇒ khớp MỘT trong hai; ngược lại phải khớp cả hai (phần `*` luôn đúng)
        ngay_ok = (ok_dom or ok_dow) if (dom[0] != "*" and dow[0] != "*") else (ok_dom and ok_dow)
        if d.month in s_thang and ngay_ok:
            ra.extend(dt.datetime(d.year, d.month, d.day, g, p) for g, p in gio_phut)
        d += dt.timedelta(days=1)
    return ra


def _moc(duong: Path, nhan: str) -> list[dt.datetime] | None:
    """Thời điểm các dòng `===== YYYY-MM-DD HH:MM:SS : <nhan> …` trong log; None = không đọc được."""
    try:
        van = duong.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    return [dt.datetime.strptime(f"{a} {b}", "%Y-%m-%d %H:%M:%S")
            for a, b in re.findall(r"=+ (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2}) : " + re.escape(nhan), van)]


def _ket_thuc(duong: Path) -> list[dt.datetime] | None:
    """Thời điểm các dòng `===== YYYY-MM-DD HH:MM:SS : KẾT THÚC …` trong log; None = không đọc được."""
    return _moc(duong, "KẾT THÚC")


# Hợp đồng mã KẾT THÚC CHUNG của các bộ ghi log lịch nền (14/11/2026) — sửa ở đây thì phải sửa cùng các bộ ghi:
#   · tools/ghi_dau_vet_lich.py --ma: 0 mọi mảng sạch · 1 có việc cho bác sĩ/việc sửa cho phiên có người · 2 có mảng KHÔNG đo
#     được/không chạy được;
#   · tools/chu_trinh_chung_cu.py --ghi-log: 0 mọi chốt đạt · 1 có việc cần bác sĩ làm · 2 nền tảng không đáng tin;
#   · script launchd (monthly_update.sh, quarterly_*.sh…): «tổng thể=PASS» · «tổng thể=CÓ BƯỚC LỖI».
# Mã 0 và 1 đều là lượt ĐI HẾT (1 chỉ nói có việc cho người) ⇒ trọn; mã khác là lượt không cho ra phép đo trọn vẹn.
MA_TRON = frozenset({0, 1})
_DONG_KET_THUC = re.compile(r"=+ (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2}) : KẾT THÚC([^\n]*)")
_MA_SO = re.compile(r"\(mã (-?\d+)\)")
_TONG_THE = re.compile(r"tổng thể=(PASS|CÓ BƯỚC LỖI)(?![^\s=])")


def phan_xu_ket_thuc(phan_sau: str) -> tuple[bool | None, str]:
    """(trọn?, nhãn) của MỘT dòng KẾT THÚC từ phần chữ đứng SAU «KẾT THÚC». trọn = None ⇒ không đọc được mã (⚪).

    «(mã N)» thắng «tổng thể=…» khi dòng có cả hai. Mã lạ ngoài hợp đồng (vd 3, 75) là KHÔNG trọn — lượt không tự nhận là xong."""
    m = _MA_SO.search(phan_sau)
    if m:
        n = int(m.group(1))
        return n in MA_TRON, f"mã {n}"
    m = _TONG_THE.search(phan_sau)
    if m:
        return m.group(1) == "PASS", f"tổng thể={m.group(1)}"
    return None, "không đọc được mã"


def _ket_thuc_co_ma(duong: Path) -> list[tuple[dt.datetime, bool | None, str]] | None:
    """[(thời điểm, trọn?, nhãn)] của mọi dòng KẾT THÚC trong log (`phan_xu_ket_thuc`); None = không đọc được tệp."""
    try:
        van = duong.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    return [(dt.datetime.strptime(f"{a} {b}", "%Y-%m-%d %H:%M:%S"), *phan_xu_ket_thuc(sau))
            for a, b, sau in _DONG_KET_THUC.findall(van)]


def thu_muc_ban_chay() -> Path:
    """Thư mục bản chạy tác vụ lịch của app — CÙNG quy ước với `tools/dong_bo_tac_vu_lich.py`."""
    return Path(os.environ.get("EBM_TAC_VU_LICH_DIR") or (Path.home() / ".claude" / "scheduled-tasks"))


def tep_cau_hinh_lich_app() -> list[Path]:
    """Sổ cấu hình tác vụ lịch của ứng dụng Claude (mỗi tài khoản/tổ chức một tệp). Ghi đè bằng `EBM_CAU_HINH_LICH_APP`
    (nhiều đường dẫn cách nhau bởi `os.pathsep`; chuỗi rỗng = không có sổ nào — dùng cho test)."""
    ghi_de = os.environ.get("EBM_CAU_HINH_LICH_APP")
    if ghi_de is not None:
        return [Path(x) for x in ghi_de.split(os.pathsep) if x]
    if sys.platform == "darwin":
        goc_app = Path.home() / "Library" / "Application Support" / "Claude"
    elif os.name == "nt":
        goc_app = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming")) / "Claude"
    else:
        return []
    try:
        return sorted(goc_app.glob("claude-code-sessions/*/*/scheduled-tasks.json"))
    except OSError:
        return []


def thu_muc_tac_vu_app(cac_tep: list[Path] | None = None) -> dict[str, set[str]]:
    """{mã tác vụ: {thư mục làm việc}} đọc từ sổ cấu hình của app. Tệp hỏng/không đọc được ⇒ bỏ qua tệp đó (kiểm thêm,
    không phải dấu vết kỳ — xem docstring mô-đun 16/12/2026)."""
    ra: dict[str, set[str]] = {}
    for tep in (tep_cau_hinh_lich_app() if cac_tep is None else cac_tep):
        try:
            du_lieu = json.loads(tep.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        ds = du_lieu.get("scheduledTasks") if isinstance(du_lieu, dict) else du_lieu
        for tv in ds if isinstance(ds, list) else []:
            if isinstance(tv, dict) and isinstance(tv.get("id"), str) and isinstance(tv.get("cwd"), str) and tv["cwd"]:
                ra.setdefault(tv["id"], set()).add(tv["cwd"])
    return ra


def tac_vu_app(cac_tep: list[Path] | None = None) -> dict[str, dict]:
    """{mã tác vụ: {"bat": bool, "cron": str | None}} đọc từ sổ cấu hình của app (21/12/2026, vùng mù). Một mã xuất hiện ở
    nhiều tệp (nhiều tài khoản) ⇒ BẬT nếu bật ở bất kỳ tệp nào. Tệp hỏng ⇒ bỏ qua tệp đó (kiểm thêm, không phải dấu vết kỳ)."""
    ra: dict[str, dict] = {}
    for tep in (tep_cau_hinh_lich_app() if cac_tep is None else cac_tep):
        try:
            du_lieu = json.loads(tep.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        ds = du_lieu.get("scheduledTasks") if isinstance(du_lieu, dict) else du_lieu
        for tv in ds if isinstance(ds, list) else []:
            if not (isinstance(tv, dict) and isinstance(tv.get("id"), str) and tv["id"]):
                continue
            cron = tv.get("cronExpression") if isinstance(tv.get("cronExpression"), str) and tv["cronExpression"].strip() else None
            cu = ra.setdefault(tv["id"], {"bat": False, "cron": None})
            if tv.get("enabled") is True:
                cu["bat"] = True
            cu["cron"] = cu["cron"] or cron
    return ra


def vung_mu(so_khai: dict, tac_vu: dict[str, dict], goc: Path) -> list[dict]:
    """Phát hiện 🟠 cho tác vụ BẬT ĐỊNH KỲ trong app mà (a) không có trong sổ kỳ vọng / `khong_canh` ⇒ «vung_mu»; (b) không có
    nguồn git `sync/scheduled-tasks/<id>/SKILL.md` ⇒ «thieu_nguon_git». Thuần đọc (21/12/2026)."""
    khai = {t.get("id") for t in so_khai.get("tac_vu", []) if isinstance(t, dict)}
    khong_canh = so_khai.get("khong_canh") if isinstance(so_khai.get("khong_canh"), dict) else {}
    ra: list[dict] = []
    for ma, tt in sorted(tac_vu.items()):
        if not (tt.get("bat") and tt.get("cron")):
            continue
        if ma not in khai and ma not in khong_canh:
            ra.append({"id": ma, "ky": "", "muc": "vung_mu", "uu": 1,
                       "thong_diep": f"«{ma}» đang BẬT trong app (cron {tt['cron']}) nhưng KHÔNG có trong "
                                     "sync/lich-nen-ky-vong.json ⇒ chỉ canh được theo sổ lượt của app (lỡ kỳ, dừng giữa chừng), "
                                     "CHƯA canh đầu ra của lượt. Sửa: khai tác vụ "
                                     "+ dấu vết đầu ra vào sổ kỳ vọng (hoặc vào «khong_canh» kèm lý do) qua PR"})
        if not (goc / "sync" / "scheduled-tasks" / ma / "SKILL.md").is_file():
            ra.append({"id": ma, "ky": "", "muc": "thieu_nguon_git", "uu": 1,
                       "thong_diep": f"«{ma}» đang BẬT trong app nhưng không có sync/scheduled-tasks/{ma}/SKILL.md trong git ⇒ app "
                                     "xoá tác vụ là mất hẳn quy trình. Sửa: chép SKILL.md bản chạy vào sync/scheduled-tasks/"
                                     f"{ma}/ qua PR (lần duy nhất chép ngược; từ đó git là nguồn)"})
    return ra


def _luc(ms) -> dt.datetime | None:
    """Mốc mili-giây của app → giờ máy (cron của app cũng theo giờ máy); kiểu lạ/ngoài miền ⇒ None."""
    if isinstance(ms, bool) or not isinstance(ms, (int, float)):
        return None
    try:
        return dt.datetime.fromtimestamp(ms / 1000)
    except (OverflowError, OSError, ValueError):
        return None


def so_luot_app(cac_tep: list[Path] | None = None) -> dict[str, dict]:
    """Sổ LƯỢT của app cho mọi tác vụ BẬT ĐỊNH KỲ (22/12/2026): {mã: {"cron", "tao", "tep": [đường dẫn SKILL], "bo_qua": [(lúc, lý do)],
    "luot": [{"luc", "cuoi", "xong"}]}}. «xong» = phiên đã đi hết ít nhất một lượt trả lời (`completedTurns` ≥ 1). Một mã ở nhiều tài
    khoản ⇒ gộp lượt, chỉ lấy cấu hình của mục đang bật. Tệp hỏng ⇒ bỏ qua tệp đó. Không trả nội dung/tiêu đề phiên. Thuần đọc."""
    ra: dict[str, dict] = {}
    cac_tep = tep_cau_hinh_lich_app() if cac_tep is None else cac_tep
    for tep in cac_tep:
        try:
            du_lieu = json.loads(tep.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(du_lieu, dict):
            continue
        for tv in du_lieu.get("scheduledTasks") or []:
            if not (isinstance(tv, dict) and isinstance(tv.get("id"), str) and tv.get("enabled") is True
                    and isinstance(tv.get("cronExpression"), str) and tv["cronExpression"].strip()):
                continue
            muc = ra.setdefault(tv["id"], {"cron": tv["cronExpression"], "tao": None, "tep": [], "bo_qua": [], "luot": []})
            tao = _luc(tv.get("createdAt"))
            muc["tao"] = min((x for x in (muc["tao"], tao) if x), default=None)
            if isinstance(tv.get("filePath"), str) and tv["filePath"]:
                muc["tep"].append(tv["filePath"])
            for khoa in ("recordedSkips", "recordedPlaceSkips"):
                so = du_lieu.get(khoa)
                for b in (so.get(tv["id"]) or [] if isinstance(so, dict) else []):
                    if isinstance(b, dict) and (luc := _luc(b.get("at"))):
                        muc["bo_qua"].append((luc, " · ".join(str(b[k]) for k in ("reason", "detail") if b.get(k)) or "không rõ lý do"))
    if not ra:
        return ra
    for thu_muc in sorted({t.parent for t in cac_tep}):
        for tep in sorted(thu_muc.glob("local_*.json")):
            try:
                van = tep.read_text(encoding="utf-8")
                # Sổ phiên hàng trăm tệp, chỉ vài chục là lượt lịch: lọc chuỗi trước khi phân tích JSON (đo 22/12: 50 MB trong 0,15 giây).
                phien = json.loads(van) if '"scheduledTaskId"' in van else None
            except (OSError, ValueError):
                continue
            if not isinstance(phien, dict) or phien.get("scheduledTaskId") not in ra or not (luc := _luc(phien.get("createdAt"))):
                continue
            so_luot = phien.get("completedTurns")
            ra[phien["scheduledTaskId"]]["luot"].append({
                "luc": luc, "cuoi": _luc(phien.get("lastActivityAt")) or luc,
                "xong": isinstance(so_luot, int) and not isinstance(so_luot, bool) and so_luot >= 1})
    for muc in ra.values():
        muc["luot"].sort(key=lambda x: x["luc"])
    return ra


# Phiên lịch chưa xong mà còn hoạt động trong khoảng này ⇒ coi là ĐANG chạy, chưa phân xử (lượt tháng nghỉ chờ lệnh nền dài).
DANG_CHAY = dt.timedelta(hours=2)
# Lý do app ghi cho kỳ không khởi động được — diễn giải những lý do đã gặp thật; lý do khác in nguyên mã.
_LY_DO_APP = {"start_failed · task_file_missing": "app không thấy tệp SKILL.md của tác vụ lúc đến giờ"}


def kiem_luot_app(so_khai: dict, so_luot: dict[str, dict], bay_gio: dt.datetime, da_bao: set[tuple[str, str]],
                  dau_vet_luc: dict[str, list[dt.datetime]]) -> tuple[list[dict], list[str], int]:
    """(phát hiện, dòng ⚪, số tác vụ có kỳ đã xét) từ sổ lượt của app — xem docstring mô-đun 22/12/2026. Thuần.

    `da_bao`: {(mã, kỳ)} cảm biến đầu ra đã báo ⇒ không báo lại. `dau_vet_luc`: {mã: thời điểm các dấu vết} của tác vụ đã khai —
    dấu vết ghi SAU khi phiên bị dừng nghĩa là đầu ra đã được bù."""
    phat_hien: list[dict] = []
    khong_do: list[str] = []
    da_xet = 0
    khai = {t["id"]: t for t in so_khai.get("tac_vu", []) if isinstance(t, dict) and t.get("id")}
    tu = bay_gio - dt.timedelta(days=int(so_khai.get("cua_so_ngay", 21)))
    for ma, tt in sorted(so_luot.items()):
        mat = [t for t in tt["tep"] if not Path(t).is_file()]
        if mat:
            phat_hien.append({"id": ma, "ky": "", "muc": "mat_tep", "uu": 0,
                              "thong_diep": f"«{ma}» đang BẬT nhưng tệp quy trình app trỏ tới KHÔNG có trên đĩa ({mat[0]}) ⇒ kỳ kế sẽ "
                                            "không khởi động được (như cả ba tác vụ Chủ nhật 20/12/2026). Sửa: "
                                            "python3 tools/dong_bo_tac_vu_lich.py --ap-dung, rồi kiểm lại thư mục cấu hình của app"})
        tv = khai.get(ma, {})
        dv = tv.get("dau_vet") or {}
        co_dau_vet = dv.get("loai") not in (None, "khong-co")
        grace = dt.timedelta(hours=int(tv.get("grace_gio", 30)))
        try:
            # Lùi 400 ngày để tác vụ THÁNG luôn có kỳ kế khi tính hạn trễ; cửa sổ xét vẫn là `cua_so_ngay`.
            tat_ca = cac_ky(tt["cron"], tu.date(), bay_gio.date() + dt.timedelta(days=400))
        except ValueError:
            khong_do.append(f"{ma}: không đọc được lịch «{tt['cron']}» của app — không canh được kỳ theo sổ lượt")
            continue
        moc = max(tu, tt["tao"]) if tt["tao"] else tu
        den_han = [s for s in tat_ca if s > moc and s + grace <= bay_gio]
        if not den_han:
            continue
        da_xet += 1
        for s in den_han:
            ky = s.strftime("%Y-%m-%d %H:%M")
            if (ma, ky) in da_bao:
                continue
            ky_ke = next((x for x in tat_ca if x > s), s + dt.timedelta(days=400))
            han = s + grace
            trong_ky = [x for x in tt["luot"] if s <= x["luc"] < max(ky_ke, han)]
            trong_han = [x for x in trong_ky if x["luc"] <= han]
            if any(x["xong"] for x in trong_han) or any(bay_gio - x["cuoi"] < DANG_CHAY for x in trong_ky if not x["xong"]):
                continue
            bu = next((x for x in trong_ky if x["xong"]), None)
            ly_do = next((_LY_DO_APP.get(ld, ld) for luc, ld in tt["bo_qua"] if s <= luc <= han), "")
            duoi = f"; app ghi lý do: {ly_do}" if ly_do else ""
            gan_nhat = s == den_han[-1]
            if trong_han:
                x = trong_han[-1]
                if co_dau_vet and dv.get("ghi_boi"):
                    continue  # dấu vết do CHÍNH phiên ghi ở lệnh cuối lượt: có KẾT THÚC trọn nghĩa là phiên đã đi hết quy trình
                bu_dau_ra = any(x["cuoi"] < e < ky_ke for e in dau_vet_luc.get(ma, ()))
                muc, uu = "khong_tron", 1 if gan_nhat and not bu_dau_ra else 2
                mo_ta = (f"phiên {x['luc']:%d/%m %H:%M} bị DỪNG giữa chừng (hoạt động cuối {x['cuoi']:%d/%m %H:%M}), chưa đi hết một "
                         "lượt nào")
                if bu_dau_ra:
                    mo_ta += "; đầu ra của kỳ đã được bù sau đó: KHÔNG cần «Run now» lại"
                elif bu:
                    mo_ta += f"; lượt bù {bu['luc']:%d/%m %H:%M} đã chạy hết: KHÔNG cần «Run now» lại"
                elif co_dau_vet:
                    mo_ta += " — dấu vết đầu ra có mặt, nhưng các bước SAU dấu vết có thể chưa chạy"
            elif co_dau_vet:
                continue  # đầu ra đúng hẹn mà không có phiên lịch: lượt chạy bằng đường khác (lưới, chạy tay) — không phải lỡ
            elif bu:
                muc, uu = "tre", 1 if gan_nhat else 2
                mo_ta = (f"lượt chạy TRỄ {bu['luc']:%d/%m %H:%M} (ngoài hạn {int(grace.total_seconds() // 3600)}h) và đã đi hết: KHÔNG "
                         "cần «Run now» lại")
            else:
                muc, uu = "lo", 0 if gan_nhat else 2
                mo_ta = "KHÔNG có phiên nào chạy cho kỳ này"
            phat_hien.append({"id": ma, "ky": ky, "muc": muc, "uu": uu,
                              "thong_diep": f"«{ma}» kỳ {s:%d/%m/%Y %H:%M}: {mo_ta}{duoi} (theo sổ lượt của app)"})
    return phat_hien, khong_do, da_xet


def _anh_em_co_mat(so_khai: dict, ma: str, ban_chay: Path, cau_hinh_app: dict[str, set[str]]) -> list[str]:
    """Mã các tác vụ ANH EM (khai trong cùng sổ kỳ vọng, khác `ma`) có bản chạy trên máy này hoặc có mục trong sổ app —
    bằng chứng máy này là máy chạy lịch của hệ (16/12/2026). Tác vụ ngoài sổ không tính: máy chỉ chạy việc riêng thì vẫn ⚪."""
    ra = []
    for t in so_khai.get("tac_vu", []):
        mt = t.get("id") if isinstance(t, dict) else None
        if not isinstance(mt, str) or not mt or mt == ma:
            continue
        try:
            co_ban_chay = (ban_chay / mt).is_dir()
        except OSError:
            co_ban_chay = False
        if co_ban_chay or mt in cau_hinh_app:
            ra.append(mt)
    return ra


def goc_cay_chinh(goc: Path) -> Path:
    """Gốc mà tác vụ lịch PHẢI chạy: cây làm việc CHÍNH (`git config --local ebm.cayChinh`, .git ngoài cây B1) — chạy từ
    worktree ở ~/.ebm-worktrees thì `goc` là worktree, so với nó sẽ báo lệch giả cho MỌI tác vụ. Không có khoá/không phải
    repo/thư mục không tồn tại ⇒ chính `goc`. `--local` để không đọc nhầm cấu hình toàn cục khi `goc` không phải repo."""
    try:
        r = subprocess.run(["git", "-C", str(goc), "config", "--local", "--get", "ebm.cayChinh"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=10, check=False)
    except (OSError, subprocess.SubprocessError):
        return goc
    v = (r.stdout or "").strip()
    return Path(v) if r.returncode == 0 and v and Path(v).is_dir() else goc


def _chuan_duong(p: str | Path) -> str:
    """So đường dẫn: tuyệt đối thật + NFC (tên «Luân» đi qua Mac có thể ở dạng NFD) + hoa/thường theo hệ điều hành."""
    try:
        thuc = os.path.realpath(str(p))
    except OSError:
        thuc = os.path.abspath(str(p))
    return os.path.normcase(unicodedata.normalize("NFC", thuc)).rstrip("/\\")


def kiem(hom_nay: dt.datetime | None = None, so_khai: dict | None = None, goc: Path = GOC,
         ban_chay: Path | None = None, cau_hinh_app: dict[str, set[str]] | None = None,
         tac_vu_trong_app: dict[str, dict] | None = None, so_luot: dict[str, dict] | None = None) -> dict:
    """Trả {'phat_hien': [{id, ky, muc, uu, thong_diep}], 'khong_do_duoc': [...], 'ok': n}. Thuần đọc.

    `ban_chay`: thư mục bản chạy tác vụ lịch (mặc định `thu_muc_ban_chay()`) — chỉ dùng cho tác vụ khai `dau_vet.tu_ngay`,
    để phân biệt «máy chạy lịch mà chưa có log» (🔴 từ mốc) với «máy không chạy lịch» (⚪).
    `cau_hinh_app`: {mã tác vụ: {thư mục làm việc}} (mặc định: đọc sổ app qua `thu_muc_tac_vu_app()` khi đo sổ khai thật,
    rỗng khi `so_khai` được truyền vào) — tác vụ có thư mục
    làm việc lệch `thu_muc_lam_viec` khai trong sổ kỳ vọng (mặc định «.» = gốc) ⇒ 🟠 «sai_thu_muc» (16/12/2026).
    `tac_vu_trong_app`: {mã: {"bat", "cron"}} (mặc định: `tac_vu_app()` khi đo sổ khai thật, rỗng khi `so_khai` truyền vào) — tác vụ
    BẬT định kỳ chưa khai/không có nguồn git ⇒ 🟠 «vung_mu»/«thieu_nguon_git» (21/12/2026).
    `so_luot`: sổ lượt của app (mặc định: `so_luot_app()` khi đo sổ khai thật, rỗng khi `so_khai` truyền vào) — canh lỡ kỳ/dừng giữa
    chừng cho MỌI tác vụ bật, kể cả chưa khai (22/12/2026)."""
    bay_gio = hom_nay or dt.datetime.now()
    ban_chay = ban_chay if ban_chay is not None else thu_muc_ban_chay()
    doc_so_that = so_khai is None
    if so_khai is None:
        try:
            so_khai = json.loads(SO_KHAI.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {"phat_hien": [], "khong_do_duoc": ["thiếu/hỏng sync/lich-nen-ky-vong.json — không có gì để đối chiếu"],
                    "ok": 0}
    cua_so = dt.timedelta(days=int(so_khai.get("cua_so_ngay", 21)))
    ra: dict = {"phat_hien": [], "khong_do_duoc": [], "ok": 0}
    # Sổ app chỉ đọc khi đo trên SỔ KHAI THẬT (so_khai=None): sổ khai truyền vào là ngữ cảnh tổng hợp (test, chốt bài học)
    # — đọc sổ app thật của máy vào đó sẽ trộn tác vụ thật vào phép thử (không kín).
    if cau_hinh_app is None:
        cau_hinh_app = thu_muc_tac_vu_app() if doc_so_that else {}
    if tac_vu_trong_app is None:
        tac_vu_trong_app = tac_vu_app() if doc_so_that else {}
    if so_luot is None:
        so_luot = so_luot_app() if doc_so_that else {}
    dau_vet_luc: dict[str, list[dt.datetime]] = {}
    ra["phat_hien"].extend(vung_mu(so_khai, tac_vu_trong_app, goc))
    # Khoá ⓘ chỉ thêm khi có giá trị — giữ nguyên hình dạng kết quả cho mọi bên so khớp nguyên dict (BH173, test 14/11).
    if tac_vu_trong_app:
        ra["so_app"] = {"tong": len(tac_vu_trong_app),
                        "bat_dinh_ky": sum(1 for t in tac_vu_trong_app.values() if t.get("bat") and t.get("cron"))}
    goc_lich = goc_cay_chinh(goc) if cau_hinh_app else goc
    for tv in so_khai.get("tac_vu", []):
        # 16/12/2026: thư mục làm việc của tác vụ trong app phải đúng thư mục SKILL giả định — xét TRƯỚC kỳ (kể cả khi
        # chưa kỳ nào đến hạn), vì lệch thư mục làm hỏng mọi lượt SAU, không chỉ kỳ đã qua.
        mong = goc_lich / tv.get("thu_muc_lam_viec", ".")
        for cwd in sorted(cau_hinh_app.get(tv["id"], ())):
            if _chuan_duong(cwd) != _chuan_duong(mong):
                ra["phat_hien"].append({
                    "id": tv["id"], "ky": "", "muc": "sai_thu_muc", "uu": 1,
                    "thong_diep": f"«{tv['id']}»: thư mục làm việc trong app là «{cwd}», khác thư mục SKILL giả định "
                                  f"«{mong.resolve()}» ⇒ lệnh tương đối của SKILL hỏng, quyền khai ở .claude/settings.local.json "
                                  "của gốc không áp, lượt tự chế đường dẫn ngoài hợp đồng quyền (lượt Governor 13/12/2026 dừng vì "
                                  "vậy). Sửa: trang tác vụ trong app → Edit → Folder = thư mục SKILL giả định (công cụ MCP không "
                                  "đổi được thư mục)"})
        dv = tv.get("dau_vet", {})
        loai = dv.get("loai")
        tu = max(dt.date.fromisoformat(tv["tu_ngay"]), (bay_gio - cua_so).date())
        grace = dt.timedelta(hours=int(tv.get("grace_gio", 30)))
        cac = [s for s in cac_ky(tv["cron"], tu, bay_gio.date()) if s + grace <= bay_gio]
        if not cac:
            continue
        if loai == "khong-co" or loai is None:
            ra["khong_do_duoc"].append(f"{tv['id']}: chưa khai dấu vết máy-đọc-được — không canh được")
            continue
        # 14/11/2026: mốc dấu vết — kỳ trước mốc chưa có lệnh ghi log trong SKILL ⇒ không xét bằng log (không đỏ giả).
        moc_dv = dt.date.fromisoformat(dv["tu_ngay"]) if dv.get("tu_ngay") else None
        if moc_dv is not None:
            cac = [s for s in cac if s.date() >= moc_dv]
            if not cac:
                ra["khong_do_duoc"].append(f"{tv['id']}: dấu vết log chỉ có từ kỳ {moc_dv:%d/%m/%Y} — kỳ trước mốc không "
                                           "canh được bằng log (chưa phải lỡ, cũng chưa phải đúng hẹn)")
                continue
        log_vang_may_chay = False
        anh_em: list[str] = []  # 16/12/2026: tác vụ ANH EM đã khai có mặt trên máy khi chính tác vụ này vắng bản chạy
        ket: list[dt.datetime] | None = None
        ket_ma: list[tuple[dt.datetime, bool | None, str]] = []
        bat_dau: list[dt.datetime] = []
        if loai == "log-ket-thuc":
            ket_ma_doc = _ket_thuc_co_ma(goc / dv["path"])
            ket = None if ket_ma_doc is None else [e for e, _t, _n in ket_ma_doc]
            ket_ma = ket_ma_doc or []
            # 14/11/2026: dòng BẮT ĐẦU (tools/ghi_dau_vet_lich.py --bat-dau, script launchd) mà thiếu KẾT THÚC trong hạn = lượt
            # đã NỔ nhưng chết/bị cắt ngang giữa chừng (lệnh đòi duyệt quyền ⇒ lượt vẫn «succeeded») — nói rõ thay vì «không
            # có dấu vết», để người đọc tìm đúng gốc (tools/quyen_lich_nen.py) chứ không đi tìm tác vụ bị xoá.
            bat_dau = _moc(goc / dv["path"], "BẮT ĐẦU") or []
            if ket is None:
                if moc_dv is not None and (ban_chay / tv["id"]).is_dir():
                    # Máy CHẠY tác vụ này (có bản chạy) mà không có log từ mốc ⇒ lượt chưa từng ghi được dấu vết — kể cả
                    # khi lệnh ghi dấu vết ĐẦU TIÊN bị cắt vì chưa áp quyền. Đó là kỳ lỡ (🔴), không phải «không đo được».
                    ket, log_vang_may_chay = [], True
                elif moc_dv is not None and (anh_em := _anh_em_co_mat(so_khai, tv["id"], ban_chay, cau_hinh_app)):
                    # 16/12/2026: máy CHẠY lịch của hệ (tác vụ anh em đã khai có bản chạy/mục sổ app) mà tác vụ này vắng
                    # cả bản chạy lẫn log ⇒ chưa tạo/đã bị xoá trong app — kỳ lỡ (🔴), không phải «máy không chạy lịch».
                    ket, log_vang_may_chay = [], True
                elif moc_dv is not None:
                    ra["khong_do_duoc"].append(f"{tv['id']}: máy này không có bản chạy của tác vụ ({ban_chay}/{tv['id']}) "
                                               f"và không có {dv['path']} — Cloud/bản sao trần/máy không chạy lịch")
                    continue
                else:
                    ra["khong_do_duoc"].append(f"{tv['id']}: không đọc được {dv['path']} (bản sao trần/máy khác)")
                    continue
        elif loai in ("file-tuan-iso", "file-ngay", "file-thang"):
            if not (goc / Path(dv["path"]).parent).exists():
                ra["khong_do_duoc"].append(f"{tv['id']}: thư mục {Path(dv['path']).parent}/ vắng mặt (bản sao trần)")
                continue
            if loai == "file-ngay":
                # 02/10/2026 (F4): tác vụ để lại tệp MANG NGÀY CHẠY trong tên (vd surveillance/to-chuc-<YYYY-MM-DD>.md). Ngày đọc
                # từ TÊN tệp, không từ mtime (nguyên tắc 2).
                mau = Path(dv["path"]).name
                truoc, _, sau = mau.partition("{ngay}")
                ket = []
                for f in (goc / Path(dv["path"]).parent).glob(truoc + "*" + sau):
                    try:
                        ket.append(dt.datetime.combine(dt.date.fromisoformat(f.name[len(truoc):len(f.name) - len(sau)]),
                                                       dt.time(23, 59)))
                    except ValueError:
                        continue
        else:
            ra["khong_do_duoc"].append(f"{tv['id']}: loại dấu vết «{loai}» không hỗ trợ")
            continue
        dau_vet_luc[tv["id"]] = list(ket or ())
        thieu: list[tuple[dt.datetime, str, str]] = []  # (kỳ, mức, mô tả)
        khong_ro: list[str] = []  # kỳ có KẾT THÚC trong hạn mà không đọc được mã ⇒ ⚪ (không đúng hẹn, không lỡ)
        for i, s in enumerate(cac):
            ky_sau = cac_ky(tv["cron"], s.date() + dt.timedelta(days=1), s.date() + dt.timedelta(days=400))
            han_tre = ky_sau[0] if ky_sau else s + dt.timedelta(days=400)
            if loai in ("log-ket-thuc", "file-ngay"):
                # file-ngay chỉ biết NGÀY (gán 23:59): đúng hẹn = tệp mang ngày từ ngày của kỳ tới ngày hết hạn.
                if loai == "file-ngay":
                    dung_han = [e for e in ket if s.date() <= e.date() <= (s + grace).date()]
                    tre = [e for e in ket if (s + grace).date() < e.date() < han_tre.date()]
                    if dung_han:
                        continue
                    thieu.append((s, "tre" if tre else "lo",
                                  # 22/12/2026: tệp đã có ⇒ đầu ra của kỳ đã được bù — chỉ đổi LỜI, không đổi mức (như `bu` ở dưới).
                                  f"có tệp TRỄ ngày {tre[0]:%d/%m} (ngoài hạn {tv.get('grace_gio', 30)}h) — lịch không nổ đúng "
                                  "hẹn; đầu ra của kỳ ĐÃ được bù: KHÔNG cần «Run now» lại"
                                  if tre else f"không có tệp {Path(dv['path']).name.replace('{ngay}', '<ngày>')} trong hạn"))
                    continue
                # 14/11/2026: chỉ lượt TRỌN (mã thuộc MA_TRON / «tổng thể=PASS») mới làm kỳ đúng hẹn — xem docstring mô-đun.
                trong_han = [(e, tron, nhan) for e, tron, nhan in ket_ma if s <= e <= s + grace]
                tre = [e for e in ket if s + grace < e < han_tre]
                if any(tron for _e, tron, _n in trong_han):
                    continue
                khong_tron = [(e, nhan) for e, tron, nhan in trong_han if tron is False]
                # 16/12/2026: lượt TRỌN sau hạn, trước kỳ kế (đã bù) — chỉ đổi LỜI, không đổi mức (xem docstring mô-đun).
                bu = [(e, nhan) for e, tron, nhan in ket_ma if s + grace < e < han_tre and tron]
                if khong_tron:
                    e0, nhan0 = khong_tron[-1]
                    thieu.append((s, "khong_tron",
                                  f"lượt KHÔNG TRỌN ({nhan0}) — có KẾT THÚC {e0:%d/%m %H:%M} trong hạn nhưng mã báo lượt không đi "
                                  "hết (dừng ở bước 0 tiền kiểm / mảng không đo được / nền tảng không đáng tin) — không tính là "
                                  "đúng hẹn; đọc báo cáo của lượt đó"
                                  + (f"; có lượt TRỄ {tre[0]:%d/%m %H:%M} sau hạn" if tre else "")
                                  + (f" — lượt bù {bu[0][0]:%d/%m %H:%M} đã TRỌN ({bu[0][1]}): KHÔNG cần «Run now» lại; mức "
                                     "này tự hết khi kỳ kế chạy trọn ĐÚNG HẸN (lượt bù có thể là chạy tay, chưa chứng minh "
                                     "đường lịch tự chạy)" if bu else "")))
                    continue
                if trong_han:
                    e0, _t0, nhan0 = trong_han[-1]
                    khong_ro.append(f"{tv['id']}: kỳ {s:%d/%m/%Y %H:%M} có KẾT THÚC {e0:%d/%m %H:%M} trong hạn nhưng "
                                    f"{nhan0} (không có «(mã N)»/«tổng thể=…») — không tính đúng hẹn, cũng không phải lỡ")
                    continue
                cat = [b for b in bat_dau if s <= b <= s + grace]
                if anh_em and not tre and not cat:
                    thieu.append((s, "thieu_tac_vu",
                                  f"máy này chạy lịch của hệ (có bản chạy/mục sổ app của tác vụ anh em đã khai: "
                                  f"{', '.join(anh_em[:3])}{' …' if len(anh_em) > 3 else ''}) nhưng KHÔNG có bản chạy của "
                                  f"«{tv['id']}» ({ban_chay}/{tv['id']}) lẫn {dv['path']} — tác vụ CHƯA được tạo trong app hoặc "
                                  "đã bị xoá. Máy KHÔNG tự tạo (TQ-09): tạo trong app theo sync/scheduled-tasks/"
                                  f"{tv['id']}/SKILL.md, thư mục làm việc = gốc repo (xem _ghi_chu của tác vụ trong "
                                  "sync/lich-nen-ky-vong.json)"))
                    continue
                thieu.append((s, "tre" if tre else "lo",
                              f"có lượt chạy TRỄ {tre[0]:%d/%m %H:%M} (ngoài hạn {tv.get('grace_gio', 30)}h) — lịch không nổ "
                              "đúng hẹn, lượt sau là chạy tay/bù" if tre else
                              f"có BẮT ĐẦU {cat[0]:%d/%m %H:%M} nhưng KHÔNG có KẾT THÚC — lượt bị cắt ngang/chết giữa chừng "
                              "(lệnh đòi duyệt quyền? xem python3 tools/quyen_lich_nen.py)" if cat else
                              f"KHÔNG có dấu vết nào — {dv['path']} chưa từng được tạo dù máy có bản chạy của tác vụ (lệnh ghi "
                              "dấu vết ĐẦU TIÊN bị cắt vì chưa áp quyền, hoặc bản chạy SKILL còn cũ? xem python3 "
                              "tools/quyen_lich_nen.py và python3 tools/dong_bo_tac_vu_lich.py)" if log_vang_may_chay else
                              "KHÔNG có dấu vết nào"))
            else:
                # file-tuan-iso: tệp mang tuần ISO của kỳ; file-thang (12/11/2026): tệp mang THÁNG của kỳ `{thang}` = YYYY-MM (phiếu
                # cập nhật tháng thư mục EndNote). Cả hai chỉ xét CÓ/KHÔNG — tên tệp không mang giờ chạy nên không tách được trễ.
                iso = s.isocalendar()
                f = goc / dv["path"].format(iso_nam=iso[0], iso_tuan=iso[1], thang=f"{s:%Y-%m}")
                if f.exists():
                    continue
                thieu.append((s, "lo", f"thiếu {f.relative_to(goc)}"))
        ra["khong_do_duoc"].extend(khong_ro)
        if not thieu:
            if not khong_ro:
                ra["ok"] += 1
            continue
        moi_nhat_hong = thieu[-1][0] == cac[-1]
        for s, muc, mo_ta in thieu:
            # «lo»/«thieu_tac_vu» (không dấu vết) 🔴 · «tre»/«khong_tron» 🟠 — chỉ ở kỳ GẦN NHẤT; kỳ cũ hơn 🟡 (kỳ sau đã
            # chạy lại).
            uu = (0 if muc in ("lo", "thieu_tac_vu") else 1) if (s == cac[-1] and moi_nhat_hong) else 2
            ra["phat_hien"].append({
                "id": tv["id"], "ky": s.strftime("%Y-%m-%d %H:%M"), "muc": muc, "uu": uu,
                "thong_diep": f"«{tv['id']}» kỳ {s:%d/%m/%Y %H:%M}: {mo_ta}"})
    ph, kd, da_xet = kiem_luot_app(so_khai, so_luot, bay_gio, {(p["id"], p["ky"]) for p in ra["phat_hien"]}, dau_vet_luc)
    ra["phat_hien"].extend(ph)
    ra["khong_do_duoc"].extend(kd)
    if so_luot and "so_app" in ra:
        ra["so_app"]["xet_theo_luot"] = da_xet
    return ra


def _in_boi_canh(kq: dict) -> None:
    """Hai dòng ⓘ cho người kiểm toán (21/12/2026): số tác vụ THẬT trong app (đừng đếm thư mục bản chạy — xác tác vụ đã xoá vẫn
    nằm đó) và chế độ vận hành hệ chứng cứ bác sĩ đã chốt (vắng thẻ tuần là đúng thiết kế, không phải sự cố)."""
    sa = kq.get("so_app") or {}
    if sa.get("tong"):
        print(f"   ⓘ Sổ app: {sa['tong']} tác vụ, {sa.get('bat_dinh_ky', 0)} bật định kỳ — đếm theo sổ app, KHÔNG theo thư mục "
              "bản chạy (xác tác vụ đã xoá vẫn còn thư mục)."
              + (f" Đã đối chiếu sổ lượt cho {sa['xet_theo_luot']} tác vụ có kỳ đến hạn." if "xet_theo_luot" in sa else ""))
    try:
        che_do = json.loads(SO_KHAI.read_text(encoding="utf-8")).get("che_do_chung_cu")
    except (OSError, ValueError, AttributeError):
        che_do = None
    if isinstance(che_do, dict) and che_do.get("tom_tat"):
        print(f"   ⓘ {che_do['tom_tat']}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cảm biến người chết cho lịch nền")
    ap.add_argument("--im-khi-on", action="store_true", help="không in gì khi mọi kỳ đến hạn đều có dấu vết")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    kq = kiem()
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=2))
    hong = [p for p in kq["phat_hien"] if p["uu"] <= 1]
    if a.json:
        return 1 if hong else 0
    if a.im_khi_on and not hong:
        # 02/10/2026 (HV-08): kỳ CŨ đã lỡ nhưng kỳ sau đã chạy lại (uu=2) từng in ra ở MỌI lần mở phiên tới hết cửa sổ 21 ngày
        # (đo: «kỳ 14/09» lặp 28 lần ở 15 phiên). Không còn việc gì để làm: chạy bù kỳ cũ vô ích vì kỳ sau đã chạy, và vòng quét dùng
        # con trỏ tăng dần nên lượt sau đã phủ cửa sổ của kỳ lỡ (không hở chứng cứ). Hook im lặng; chạy KHÔNG cờ vẫn in đủ để tra.
        # Kỳ GẦN NHẤT lỡ/trễ (uu ≤ 1) vẫn in như cũ.
        return 0
    if not kq["phat_hien"]:
        if not a.im_khi_on:
            if kq["ok"] == 0:
                # Không tác vụ nào đo được ⇒ không có gì để gọi là «đúng hẹn» (BH08).
                print("⚪ Lịch nền: KHÔNG đo được kỳ nào trên máy này"
                      + ("" if kq["khong_do_duoc"] else " (chưa có kỳ nào đến hạn)")
                      + " — không phải bằng chứng lịch đang nổ đúng hẹn, cũng không phải lỡ kỳ.")
            else:
                print(f"🟢 Mọi kỳ lịch nền đến hạn đều có dấu vết đúng hẹn ({kq['ok']} tác vụ có dấu vết).")
            for x in kq["khong_do_duoc"]:
                print(f"   ⚪ {x}")
            _in_boi_canh(kq)
        return 0
    print("🔴 LỊCH NỀN CÓ KỲ KHÔNG NỔ ĐÚNG HẸN / KHÔNG CHẠY TRỌN / CẤU HÌNH TÁC VỤ SAI" if hong
          else "🟡 Lịch nền: có kỳ cũ đã lỡ/không trọn (kỳ sau đã chạy lại)")
    for p in sorted(kq["phat_hien"], key=lambda x: (x["uu"], x["ky"])):
        print(f"   {'🔴' if p['uu'] == 0 else '🟠' if p['uu'] == 1 else '🟡'} {p['thong_diep']}")
    print("   → phiên Claude: gọi list_scheduled_tasks + list_task_runs (tác vụ bị xoá/tắt?), rồi «Run now» tác vụ đó để bù. "
          "Máy KHÔNG tự tạo/xoá tác vụ.")
    _in_boi_canh(kq)
    for x in kq["khong_do_duoc"]:
        print(f"   ⚪ {x}")
    return 1 if hong else 0


if __name__ == "__main__":
    raise SystemExit(main())
