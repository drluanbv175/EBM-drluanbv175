#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CHỐT HỒI QUY QUYẾT ĐỊNH ĐÃ DUYỆT — bắt tái phạm im lặng (16/08/2026).

VÌ SAO CÓ
=========
Bộ chốt BH01–BH57 đóng vòng học cho CÔNG CỤ. Nhưng vòng học NỘI DUNG thì chưa:
15 quyết định lâm sàng bác sĩ duyệt 13–14/08 (hạ `decision`, khai
`normativeBasis`, giữ `apply` cho cảnh báo an toàn…) chỉ nằm trong văn xuôi
CLAUDE.md — một dashboard sinh lại từ skill cũ, hoặc một đợt sửa hàng loạt sau
này, có thể LẬT NGƯỢC IM LẶNG các quyết định đó mà không chốt nào kêu. Đã xảy
ra thật: 5 mục Đau Đầu tái lệch chính là hệ quả đợt sửa 12/08; và họ lỗi «sửa
xong lại như cũ» từng có tiền sử ở CSS dashboard.

CÁCH LÀM
========
Sổ máy-đọc: `EBM-Dashboards/quyet-dinh-da-duyet.json` (CHỈ bác sĩ thêm/sửa).
Với mỗi quyết định: tìm item theo `item` id (ưu tiên) hoặc `pmid` trong file
nêu đích danh, so từng trường kỳ vọng. Kỳ vọng dạng danh sách = «một trong».

Ba mức, tách «không biết» khỏi «có vấn đề» (BH08):
  ✓  khớp — quyết định còn nguyên
  🔴 LỆCH — tái phạm quyết định đã duyệt (mã thoát 2)
  ⚪ không kiểm được — file/item biến mất, đổi tên (mã thoát 1; không đỏ oan)

BẢN THAY (01/12/2026)
=====================
Bước loại trùng `EBM_MASTER/tools/dedupe.py` (sync_all) DỜI bản cũ có cùng
«danh tính» (bộ PMID) với một bản nối tiếp mới hơn vào
`EBM_MASTER/BACKUPS/duplicates_<ngày>/EBM-Dashboards__<tên>`. Sổ vẫn ghi tên
file cũ ⇒ ca thật 30/11: 179/284 quyết định rơi về ⚪ «FILE không còn» dù bản
nối tiếp vẫn mang đúng quyết định. Nay khi file nêu trong sổ không còn:
  1. tìm bản sao loại trùng trong BACKUPS/duplicates_* (bản lưu hồ sơ gốc);
  2. tìm BẢN THAY trong EBM-Dashboards/ cùng danh tính (dùng CHÍNH hàm
     `identity`/`ngay_phien_ban` của dedupe.py — một nguồn sự thật);
  3. lấy mục gốc trong bản sao, neo theo (pmid, doi, url) — rỗng cả ba thì
     theo tiêu đề — rồi tìm mục tương ứng ở bản thay (ưu tiên cùng ITEM id);
  4. so kỳ vọng trên bản thay. Không xác định DUY NHẤT được ⇒ ⚪, không bao
     giờ ✓ đoán mò.

Chốt chỉ ĐO và BÁO — không ghi vào dashboard (BH10). Muốn áp lại quyết định,
bác sĩ ra lệnh riêng. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
DASH = REPO / "EBM-Dashboards"
SO = DASH / "quyet-dinh-da-duyet.json"
HUB = REPO / "EBM_MASTER"


def _nap_vd():
    spec = importlib.util.spec_from_file_location("_vd_qd", DASH / "tools" / "verify_dashboard.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_vd_qd"] = mod
    spec.loader.exec_module(mod)
    return mod


def _nap_dd(hub: Path):
    """Nạp `dedupe.py` — nguồn DUY NHẤT của «danh tính» dashboard và «ngày phiên bản».

    Không nạp được ⇒ None ⇒ các quyết định trỏ vào file đã bị loại trùng báo ⚪ (fail-closed,
    không bao giờ ✓ khi không đo được)."""
    duong = hub / "tools" / "dedupe.py"
    if not duong.exists():
        return None
    try:
        spec = importlib.util.spec_from_file_location("_dd_qd", duong)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["_dd_qd"] = mod
        spec.loader.exec_module(mod)
        return mod
    except Exception:  # noqa: BLE001 — nạp hỏng là «không đo được», không giết cả chốt
        return None


def _ban_sao_loai_trung(ten: str, dash_dir: Path, hub: Path) -> Path | None:
    """Bản sao mà dedupe.py đã dời vào BACKUPS/duplicates_*/<thư mục>__<tên> (đợt MỚI nhất trước)."""
    kho = hub / "BACKUPS"
    if not kho.is_dir():
        return None
    for dot in sorted(kho.glob("duplicates_*"), reverse=True):
        ung = dot / f"{dash_dir.name}__{ten}"
        if ung.is_file():
            return ung
    return None


def _ban_thay(ban_sao: Path, dash_dir: Path, dd, chi_muc: dict) -> str | None:
    """Tên dashboard HIỆN HÀNH cùng danh tính với `ban_sao` — đúng luật «giữ» của dedupe.py."""
    idv = dd.identity(str(ban_sao))
    if not idv:
        return None
    if not chi_muc:
        for fn in sorted(os.listdir(dash_dir)):
            if fn.startswith("WebDashboard_EBM_") and fn.endswith(".html"):
                chi_muc.setdefault(dd.identity(str(dash_dir / fn)), []).append(fn)
    ung = chi_muc.get(idv) or []
    if not ung:
        return None
    return sorted(ung, key=lambda f: (not dd.is_default_skin(f), -dd.ngay_phien_ban(f), len(f)))[0]


def _chuan(x) -> str:
    return " ".join(str(x or "").split()).lower()


def _tim_muc(vd, items: list, muc_id, pmid_kv):
    """Tìm mục trong một gói theo ITEM id (ưu tiên) hoặc PMID — luật gốc của chốt."""
    if muc_id:
        return next((c for c in items if vd.field(c, "id") == muc_id), None)
    if pmid_kv:
        return next((c for c in items if (vd.field(c, "pmid") or "").strip() == pmid_kv), None)
    return None


def _muc_o_ban_thay(vd, goc, items_thay: list):
    """Mục ở bản thay tương ứng mục gốc; trả (mục, lý_do_không_xác_định).

    Neo (pmid, doi, url) — cả ba rỗng thì theo tiêu đề. Nhiều ứng viên ⇒ ưu tiên cùng ITEM id,
    rồi cùng tiêu đề; vẫn không DUY NHẤT ⇒ (None, lý do) — không đoán."""
    moc = tuple(_chuan(vd.field(goc, k)) for k in ("pmid", "doi", "url"))
    tieu_de = _chuan(vd.field(goc, "title"))
    if any(moc):
        ung = [c for c in items_thay if tuple(_chuan(vd.field(c, k)) for k in ("pmid", "doi", "url")) == moc]
    elif tieu_de:
        ung = [c for c in items_thay if _chuan(vd.field(c, "title")) == tieu_de]
    else:
        return None, "mục gốc không có pmid/doi/url/tiêu đề để neo"
    if not ung:
        return None, "mục đã duyệt không còn trong bản thay"
    if len(ung) == 1:
        return ung[0], ""
    cung_id = [c for c in ung if vd.field(c, "id") == vd.field(goc, "id")]
    if len(cung_id) == 1:
        return cung_id[0], ""
    cung_td = [c for c in ung if _chuan(vd.field(c, "title")) == tieu_de]
    if len(cung_td) == 1:
        return cung_td[0], ""
    return None, f"{len(ung)} mục cùng nguồn ở bản thay, không xác định duy nhất"


def _doc_items(vd, f: Path, cache: dict) -> list:
    """Đọc + cache danh sách mục của một gói (ném lỗi nếu khối DATA hỏng)."""
    k = str(f)
    if k not in cache:
        cache[k] = vd.split_items(vd.extract_data_block(f.read_text(encoding="utf-8", errors="replace")))
    return cache[k]


def kiem(so_path: Path = SO, dash_dir: Path = DASH,
         hub: Path = HUB) -> tuple[list[str], list[str], list[str]]:
    """Trả (khop, lech, khong_kiem_duoc) — hàm thuần để chốt BH đột biến bằng fixture."""
    vd = _nap_vd()
    dd = None
    dd_da_nap = False
    chi_muc: dict = {}
    du_lieu = json.loads(so_path.read_text(encoding="utf-8"))
    khop: list[str] = []
    lech: list[str] = []
    mu: list[str] = []
    cache: dict[str, list[str]] = {}
    for qd in du_lieu.get("quyet_dinh", []):
        ten = qd.get("file") or "(thiếu tên file)"
        # SỬA 2026-09-04 (Workflow đối kháng đa-agent vòng 2, phát hiện MEDIUM-HIGH)
        # — `qd.get('pmid', '?')` chỉ trả default khi THIẾU key, không áp dụng khi
        # pmid được khai TƯỜNG MINH là null (item cũng null). Xác nhận bằng thực
        # nghiệm: qd={'item': None, 'pmid': None} làm `'PMID ' + qd.get('pmid','?')`
        # ném TypeError vì cộng chuỗi với None — và trước bản vá, lỗi này KHÔNG có
        # try/except nào bọc quanh, văng thẳng ra ngoài kiem()/main(), giết chết
        # chốt cho MỌI bản ghi khác trong sổ thay vì chỉ báo "⚪ không kiểm được"
        # cho riêng bản ghi hỏng — đúng chốt này sinh ra để canh việc bác sĩ đã
        # tự tay khai (lỗi nhập liệu, không phải tấn công).
        muc_id = qd.get("item")
        pmid_kv = qd.get("pmid")
        nhan = f"{ten} · {muc_id or (('PMID ' + pmid_kv) if pmid_kv else '(thiếu cả item lẫn pmid)')}"
        # Bọc TOÀN BỘ xử lý một bản ghi — đúng nguyên tắc đã áp dụng sẵn cho lỗi
        # đọc khối DATA ngay bên dưới: một bản ghi trong sổ bị hỏng dữ liệu (thiếu
        # trường, sai kiểu) là "⚪ không kiểm được" cho RIÊNG bản ghi đó, không phải
        # lý do dừng cả chốt.
        try:
            f = dash_dir / ten
            if not f.exists():
                ban_sao = _ban_sao_loai_trung(ten, dash_dir, hub)
                if ban_sao is None:
                    mu.append(f"{nhan} — FILE không còn (đổi tên? xoá?)")
                    continue
                if not dd_da_nap:
                    dd, dd_da_nap = _nap_dd(hub), True
                if dd is None:
                    mu.append(f"{nhan} — file đã bị loại trùng ({ban_sao.parent.name}) nhưng không nạp được "
                              "dedupe.py để tìm bản thay")
                    continue
                thay = _ban_thay(ban_sao, dash_dir, dd, chi_muc)
                if thay is None:
                    mu.append(f"{nhan} — file đã bị loại trùng ({ban_sao.parent.name}) nhưng không còn bản "
                              "cùng bộ nguồn trong EBM-Dashboards/")
                    continue
                try:
                    goc = _tim_muc(vd, _doc_items(vd, ban_sao, cache), muc_id, pmid_kv)
                    items_thay = _doc_items(vd, dash_dir / thay, cache)
                except Exception as e:  # noqa: BLE001 — khối DATA hỏng là «không kiểm được»
                    mu.append(f"{nhan} — khối DATA bản sao/bản thay không đọc được: {e}")
                    continue
                if goc is None:
                    mu.append(f"{nhan} — ITEM biến mất khỏi bản sao loại trùng")
                    continue
                muc, ly_do_mu = _muc_o_ban_thay(vd, goc, items_thay)
                if muc is None:
                    mu.append(f"{nhan} — bản thay {thay}: {ly_do_mu}")
                    continue
                nhan = f"{nhan} → bản thay {thay} · {vd.field(muc, 'id')}"
            else:
                try:
                    items = _doc_items(vd, f, cache)
                except Exception as e:  # noqa: BLE001 — khối DATA hỏng là «không kiểm được», không phải «lệch»
                    mu.append(f"{nhan} — khối DATA không đọc được: {e}")
                    continue
                muc = _tim_muc(vd, items, muc_id, pmid_kv)
                if muc is None:
                    mu.append(f"{nhan} — ITEM biến mất khỏi gói")
                    continue
            loi_muc = []
            for truong, ky_vong in qd["ky_vong"].items():
                thuc = (vd.field(muc, truong) or "").strip()
                dat = thuc in ky_vong if isinstance(ky_vong, list) else thuc == ky_vong
                if not dat:
                    mong = " | ".join(ky_vong) if isinstance(ky_vong, list) else ky_vong
                    loi_muc.append(f"{truong}='{thuc or '(rỗng)'}' ≠ đã duyệt '{mong}'")
            if loi_muc:
                lech.append(f"{nhan} — {'; '.join(loi_muc)} (duyệt {qd['duyet']}: {qd['ly_do'][:60]})")
            else:
                khop.append(nhan)
        except Exception as e:  # noqa: BLE001 — bản ghi sổ hỏng là «không kiểm được», không giết cả lượt
            mu.append(f"{nhan} — bản ghi trong sổ hỏng, không đọc được: {e}")
    return khop, lech, mu


def main() -> int:
    if not SO.exists():
        print("⚪ Chưa có sổ quyet-dinh-da-duyet.json — không có gì để canh.")
        return 1
    khop, lech, mu = kiem()
    print(f"CHỐT QUYẾT ĐỊNH ĐÃ DUYỆT — {len(khop) + len(lech) + len(mu)} mục trong sổ")
    for x in lech:
        print(f"  🔴 TÁI PHẠM: {x}")
    for x in mu:
        print(f"  ⚪ {x}")
    print(f"KẾT: ✓ {len(khop)} còn nguyên · 🔴 {len(lech)} tái phạm · ⚪ {len(mu)} không kiểm được.")
    print("Chốt chỉ ĐO — muốn áp lại quyết định, bác sĩ ra lệnh riêng. Cần bác sĩ kiểm chứng.")
    return 2 if lech else (1 if mu else 0)


if __name__ == "__main__":
    raise SystemExit(main())
