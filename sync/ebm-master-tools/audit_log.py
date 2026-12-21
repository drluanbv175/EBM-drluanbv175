#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_log.py — Ghi một dòng THẬT vào EBM_MASTER/AUDIT_LOG.jsonl mỗi khi có
thao tác thay đổi sổ cái (ingest, cách ly, gán chuyên khoa, đổi quyết định...).

TRƯỚC 2026-07-06: AUDIT_LOG.jsonl chỉ có 1 dòng khởi tạo (SYSTEM_INITIALIZATION,
2026-06-28) — mọi lần ingest/sync thật sau đó (đã xác nhận qua BACKUPS/ và mtime
EBM_MASTER.json) đều KHÔNG được ghi lại, khiến không thể tra "lần đồng bộ gần
nhất là khi nào, đã thêm gì" mà không suy luận gián tiếp qua mtime/backup.

21/12/2026 (F9 — đánh giá khoá cổng): AUDIT_LOG.jsonl là SỔ CÁI CỔNG B (lịch sử
mọi lần ghi hub). Bản ghi nay đi qua `medical-ebm-automation/tools/so_cong_b.py`
(`noi_them`): chuỗi băm prev_hash + evidence_hash, con dấu niêm phong tái dùng
gate_contract.write_ledger_seal; kiểm `python3 medical-ebm-automation/tools/so_cong_b.py
kiem` (sửa tay sổ ⇒ 🔴). Không nạp được so_cong_b (thiếu repo y khoa) ⇒ vẫn nối
dòng như cũ để không chặn nạp chứng cứ, kèm cảnh báo — dòng không chuỗi sau mốc
chuyển tiếp sẽ bị `kiem` báo 🔴 (đúng: nó nằm ngoài chuỗi).

NGUỒN CHUẨN (21/12/2026): tệp này sống trong git ở sync/ebm-master-tools/ của repo
gốc; bản chạy EBM_MASTER/tools/ được chép bằng tools/dong_bo_cong_cu_hub.py —
KHÔNG sửa thẳng bản chạy.

Dùng: from audit_log import append; append(hub, event_type=..., description=...)
"""
import datetime
import importlib.util
import json
import os

# Windows: stdout mặc định cp1252 giết print() tiếng Việt — ép UTF-8 (chốt BH55/R4)
import sys as _sys_r4
for _s_r4 in (_sys_r4.stdout, _sys_r4.stderr):
    try:
        _s_r4.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

# Thư mục tools/ của repo y khoa (chứa so_cong_b.py). EBM_SO_CONG_B_TOOLS: chỗ khác (kiểm thử).
# Mặc định: <repo gốc>/medical-ebm-automation/tools — đúng cho cả bản chạy EBM_MASTER/tools/
# lẫn bản nguồn sync/ebm-master-tools/ (cùng sâu hai cấp dưới repo gốc).
_GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_SO_CONG_B_MAC_DINH = os.path.join(_GOC, "medical-ebm-automation", "tools", "so_cong_b.py")
_so_cong_b_da_nap = None


def _nap_so_cong_b():
    """Module so_cong_b của repo y khoa, hoặc None (kèm lý do in ra) nếu không nạp được."""
    global _so_cong_b_da_nap
    thu_muc = os.environ.get("EBM_SO_CONG_B_TOOLS")
    duong = os.path.join(thu_muc, "so_cong_b.py") if thu_muc else _SO_CONG_B_MAC_DINH
    if _so_cong_b_da_nap is not None and getattr(_so_cong_b_da_nap, "__file__", "") == duong:
        return _so_cong_b_da_nap
    if not os.path.isfile(duong):
        print("  ⚠ Sổ Cổng B: không thấy %s — dòng AUDIT_LOG ghi KHÔNG chuỗi băm." % duong)
        return None
    try:
        spec = importlib.util.spec_from_file_location("_so_cong_b_hub", duong)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except Exception as exc:  # noqa: BLE001 — nạp hỏng không được chặn nạp chứng cứ
        print("  ⚠ Sổ Cổng B: không nạp được so_cong_b.py (%s) — dòng AUDIT_LOG ghi KHÔNG chuỗi băm." % exc)
        return None
    _so_cong_b_da_nap = mod
    return mod


def _next_log_id(hub):
    """Đọc log_id lớn nhất hiện có trong AUDIT_LOG.jsonl, sinh log_id kế tiếp
    theo mẫu AL-<năm>-<số thứ tự 6 chữ số>. Không đọc được (file rỗng/hỏng
    dòng cuối) → bắt đầu lại từ 1 cho năm hiện tại, không chặn ghi."""
    path = os.path.join(hub, "AUDIT_LOG.jsonl")
    year = datetime.datetime.now(datetime.timezone.utc).year
    max_seq = 0
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    lid = json.loads(line).get("log_id", "")
                except (json.JSONDecodeError, AttributeError):
                    continue
                parts = lid.split("-")
                if len(parts) == 3 and parts[0] == "AL":
                    try:
                        max_seq = max(max_seq, int(parts[2]))
                    except ValueError:
                        pass
    return "AL-%d-%06d" % (year, max_seq + 1)


def append(hub, event_type, actor, description, affected_files=None,
           source_files_modified=None, pii_present=False, notes="",
           session_id=""):
    """Thêm một dòng JSONL thật vào EBM_MASTER/AUDIT_LOG.jsonl. Không bao giờ
    raise ra ngoài — lỗi ghi log không được phép chặn pipeline ingest chính.
    Trả kết quả của so_cong_b.noi_them (dict) khi ghi qua sổ Cổng B, None nếu ghi
    kiểu cũ hoặc lỗi."""
    try:
        entry = {
            "log_id": _next_log_id(hub),
            "timestamp_utc": datetime.datetime.now(datetime.timezone.utc)
                .strftime("%Y-%m-%dT%H:%M:%SZ"),
            "event_type": event_type,
            "actor": actor,
            "session_id": session_id or ("auto_%s" % datetime.date.today().isoformat()),
            "description": description,
            "affected_files": affected_files or [],
            "source_files_modified": source_files_modified or [],
            "pii_present": pii_present,
            "notes": notes,
        }
        so_cong_b = _nap_so_cong_b()
        if so_cong_b is not None:
            # Không rơi về ghi kiểu cũ khi noi_them lỗi: nó có thể đã nối dòng rồi mới lỗi (niêm phong) ⇒ ghi lại là trùng.
            kq = so_cong_b.noi_them(hub, entry)
            if kq.get("canh_bao"):
                print("  ⚠ Sổ Cổng B: %s" % kq["canh_bao"])
            return kq
        path = os.path.join(hub, "AUDIT_LOG.jsonl")
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as exc:  # noqa: BLE001 — ghi log không được chặn pipeline
        print("  ⚠ Không ghi được AUDIT_LOG.jsonl (%s) — bỏ qua, không chặn ingest." % exc)
    return None
