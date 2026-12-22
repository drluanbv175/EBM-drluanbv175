#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HÀNG CHỜ BẢN NỐI TIẾP CHO KHOẢNG TRỐNG (G5, 12/12/2026) — tự lập PHIẾU, KHÔNG chạy agent, không gọi API.

VÌ SAO CÓ. Bác sĩ nói trong chat 12/12/2026, nguyên văn: «Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên khoa
đã được đồng bộ giữa hệ thống với Endnote và Obsidian;Nhưng với những chứng cứ được cập nhật hãy xây dựng tính tự động,với
các khoảng trống cũng phải tự động hoàn thiện giúp tôi.Hãy cho đề xuất thực hiện vấn đề trên một cách tốt nhất» và «Ghép G
vào». `tools/tim_chung_cu_khoang_trong.py` đã tìm (PubMed) chứng cứ ỨNG VIÊN mới hơn nguồn cho các khoảng trống ưu tiên và
ghi `state/khoang-trong-ung-vien.json`, nhưng ứng viên chỉ nằm trên vault — không có hàng chờ nào nói «chủ đề nào đáng dựng
bản nối tiếp, vì khoảng trống nào, với bài nào, tốn chừng nào». Bản nối tiếp là việc của agent (tốn token) nên phải qua bác
sĩ duyệt; công cụ này chỉ lập phiếu sẵn để bác sĩ duyệt một lần.

PHIẾU — mỗi chủ đề (dashboard hiện hành) có ≥ 1 khoảng trống mà tệp ứng viên có bài ĐỦ ĐIỀU KIỆN:
  • loại Tổng quan hệ thống / Phân tích gộp / Guideline (RCT không vào phiếu — một RCT đơn lẻ không đủ lý do dựng bản nối
    tiếp; vẫn hiện trên vault);
  • năm > năm nguồn đang dùng (`nam_goc` của bản ghi; nguồn không rõ năm ⇒ không so được ⇒ không vào, đếm ⚪);
  • nhãn rút bài bắt đầu bằng «✓» (do chuỗi 3 tầng ghi). «⚠️ chưa kiểm rút bài» hay nhãn rút/quan ngại ⇒ không vào.
  Mỗi phiếu: chủ đề · tệp dashboard · các khoảng trống (loại, hạng, nguồn, năm nguồn) · ứng viên · ước tính token.
  Mọi loại khoảng trống (🔴 ⛔ 🟡 ⚖) đều xét — ứng viên giải quyết được bất kỳ loại nào.
  KHÔNG TRÌNH LẠI (13/12/2026 — đọc 6 phiếu/7 ứng viên thấy hầu hết là ứng viên giả): ứng viên ĐÃ TRÍCH trong dashboard hiện hành
  cùng chủ đề (vd APAGE 41057234 ở ITEM-09/13 Polyp dạ dày) và ứng viên ĐÃ XEM (sổ `state/ung-vien-khoang-trong-da-xem.json`, kết
  luận lạc đề/không đủ/đã trích) không vào phiếu — liệt kê kèm nhãn ở `ung_vien_khong_trinh`; khoảng trống chỉ còn ứng viên như
  vậy không lập phiếu. Luật và sổ ở `tim_chung_cu_khoang_trong.py` (`phan_ung_vien`, `--da-xem`).
ƯỚC TÍNH TOKEN: repo KHÔNG có số đo token theo lượt cho một bản nối tiếp ⇒ `so_do: null` kèm «⚪ chưa có số đo»; ghi kèm
ước tính tham khảo sẵn có `UOC_TINH_NOI_TIEP` của `tools/cap_nhat_thang_thu_muc_endnote.py` (đọc bằng `ast`, không nạp mô-đun)
và nói rõ nguồn — không bịa số.
TRẦN NGÂN SÁCH: `tran_ngan_sach: null` + «chờ bác sĩ đặt». Bác sĩ đã đặt (khác null) ⇒ chạy lại GIỮ NGUYÊN giá trị đó CHỪNG NÀO các
phiếu vẫn nằm trong tập phiếu bác sĩ đã xem; có phiếu MỚI (chủ đề mới, hoặc chủ đề cũ thêm ứng viên) ⇒ trần cũ không tự lan sang
phiếu mới: ô trần về «chờ bác sĩ đặt», giá trị + lời bác sĩ + phạm vi cũ giữ nguyên văn ở `tran_da_dat` (22/12/2026 — quyết định
gắn với đúng đối tượng đã duyệt, CLAUDE.md §0.13; trần «TẤT CẢ» của gói 87 phiếu ngày 15/12 không phải lời duyệt cho 25 phiếu mới).
Khoá `quyet_dinh_bac_si` của một phiếu được giữ theo cùng luật; phiếu có ứng viên mới ⇒ dời sang `quyet_dinh_cu`.

ĐỘ TƯƠI (22/12/2026): `--kiem` (< 1 giây, chỉ đọc hai tệp `state/`) so hàng chờ với sổ vòng — mã 1 khi lạc hậu (bản nối tiếp mới ra,
ứng viên đổi); `--phong-nen` phóng `--ghi` ở nền khi cũ (nối trong `tu_sua_chua.py`). Trước đó chỉ tác vụ tháng ghi tệp này nên hàng
chờ đứng ở 1 phiếu trong khi thật là 25.

TOÀN VĂN — LÀN CHROME (13/12/2026; bác sĩ nói trong chat, nguyên văn: «Đã xây dựng làn Chrome giúp hoàn thiện các chứng
cứ,khoảng trống;Hãy luôn ghi nhớ không để tôi phải nhắc lại và bỏ sót»). Bản nối tiếp chỉ để «Áp dụng» khi đã đọc TOÀN VĂN, mà
trước 13/12 phiếu không hề nói ứng viên nào đã có toàn văn ⇒ làn Chrome (`tools/lan_chrome.py`) bị bỏ sót khỏi vòng khoảng trống.
Nay mỗi ứng viên mang `toan_van` ∈ {co_trong_kho · khong_quyen · chua} đo trên kho `EBM-Dashboards/toan_van_oa` (cùng phép đo với
`lan_chrome.py hang-cho`), mỗi phiếu và cả hàng chờ có ô đếm; «chua» ⇒ ① làn gom OA (`gom_toan_van_dashboard.py --pmid … --unpaywall`)
② còn thiếu ⇒ LÀN CHROME trong phiên uỷ quyền (`lan_chrome.py hang-cho --khoang-trong`; bác sĩ mở phiên, tự bấm xác minh/đăng
nhập). Kho không đọc được ⇒ `toan_van.do_duoc: false` (⚪), KHÔNG BAO GIỜ thành «0 bài thiếu».

ĐẦU RA: `state/hang-cho-ban-noi-tiep.json` (ngoài git). Chạy khô mặc định (in); `--ghi` mới ghi, nguyên tử. Không có giờ
chạy trong tệp — chạy lại cùng dữ liệu ⇒ 0 đổi (KN-11). Tệp ứng viên vắng/sai khuôn ⇒ ⚪ KHÔNG ĐO ĐƯỢC, không ghi, không
bao giờ thành «0 phiếu».

CỜ `EBM_HANG_CHO_NOI_TIEP`: vắng/`bao` (mặc định) ⇒ chạy khô, chỉ báo; `--ghi` mới ghi. TẮT hẳn:
`EBM_HANG_CHO_NOI_TIEP=tat` (hoặc `0`/`off`) ⇒ in một dòng «đã tắt», mã 0, không đọc không ghi.

KHÔNG làm: không chạy agent bản nối tiếp, không gọi Claude API/mạng, không dựng dashboard, không đổi `decision`/
`gradeLevel`, không ghi EndNote/watchlist. Ứng viên là CANDIDATE chưa thẩm định. Duyệt phiếu ⇒ phiên Claude có người chạy
skill `cap-nhat-chung-cu-y-khoa` (bản nối tiếp, cổng liêm chính, Cổng A/B nguyên vẹn) trong trần bác sĩ đặt.

Cách dùng:
  python3 tools/hang_cho_ban_noi_tiep.py [--goc <thư mục dữ liệu>]     # chạy khô
  python3 tools/hang_cho_ban_noi_tiep.py --ghi                          # ghi state/hang-cho-ban-noi-tiep.json
  python3 tools/hang_cho_ban_noi_tiep.py --kiem | --phong-nen           # đo độ cũ | làm mới ở nền khi cũ
Mã thoát: 0 xong/còn khớp · 1 (`--kiem`) lạc hậu · 2 ⚪ không đo được (tệp ứng viên vắng/sai khuôn) · 3 không có dữ liệu kho. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import ast
import copy
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
TEN_TEP = "hang-cho-ban-noi-tiep.json"
CO = "EBM_HANG_CHO_NOI_TIEP"
GIA_TRI_TAT = ("0", "tat", "tắt", "off", "false", "no")
NHAN_CHO = "chờ bác sĩ duyệt"
CHO_TRAN = "chờ bác sĩ đặt"
LOAI_NHAN = ("Tổng quan hệ thống", "Phân tích gộp", "Guideline")   # nhãn loại do tim_chung_cu_khoang_trong ghi
TIEN_TO_RUT_OK = "✓"
TIEN_TO_RUT_OK_DO = "🔴"   # nhãn tín hiệu rút bài dương (chuỗi 3 tầng): đã rút / expression of concern
THU_MUC_KHO = ("EBM-Dashboards", "toan_van_oa")   # kho toàn văn — CÙNG kho `lan_chrome.py hang-cho` đo
TT_CO, TT_KHONG_QUYEN, TT_CHUA = "co_trong_kho", "khong_quyen", "chua"
LENH_GOM_OA = "python3 tools/gom_toan_van_dashboard.py --pmid %s --unpaywall"
LENH_LAN_CHROME = "python3 tools/lan_chrome.py hang-cho --khoang-trong"
NGUON_UOC_TINH = TOOLS / "cap_nhat_thang_thu_muc_endnote.py"
TEN_HANG_UOC_TINH = "UOC_TINH_NOI_TIEP"
TEP_KHOA = Path.home() / ".claude" / "ebm-khoa" / "hang-cho-noi-tiep.khoa"   # ngoài OneDrive
HAN_KHOA_GIAY = 600   # một lượt --ghi đo 22/12/2026: 26 giây

_MOD: dict = {}


def _nap(ten: str, tep: str):
    if ten not in _MOD:
        spec = importlib.util.spec_from_file_location(ten, TOOLS / tep)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[ten] = mod
        spec.loader.exec_module(mod)
        _MOD[ten] = mod
    return _MOD[ten]


def _tim():
    return _nap("_g5_tim_chung_cu_khoang_trong", "tim_chung_cu_khoang_trong.py")


def _kt():
    return _nap("_g5_obsidian_khoang_trong", "obsidian_khoang_trong.py")


def co_tat(env: dict | None = None) -> bool:
    return str((env if env is not None else os.environ).get(CO, "")).strip().lower() in GIA_TRI_TAT


def uoc_tinh_tham_khao(tep: Path = NGUON_UOC_TINH) -> tuple | None:
    """Ước tính token / bản nối tiếp sẵn có của repo (hằng `UOC_TINH_NOI_TIEP`), đọc bằng `ast` — không nạp mô-đun, không
    đoán. Không đọc được ⇒ None."""
    try:
        cay = ast.parse(tep.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return None
    for nut in cay.body:
        if isinstance(nut, ast.Assign) and any(isinstance(t, ast.Name) and t.id == TEN_HANG_UOC_TINH for t in nut.targets):
            try:
                v = ast.literal_eval(nut.value)
            except ValueError:
                return None
            if isinstance(v, tuple) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
                return tuple(float(x) for x in v)
    return None


def o_uoc_tinh(tham_khao: tuple | None, so_chu_de: int = 1) -> dict:
    """Ô ước tính token: KHÔNG có số đo theo lượt ⇒ ⚪; kèm ước tính tham khảo có nguồn (hoặc không có)."""
    o = {"so_do": None, "nhan": "⚪ chưa có số đo token theo lượt cho bản nối tiếp"}
    if tham_khao:
        o["tham_khao_trieu_token"] = [round(tham_khao[0] * so_chu_de, 2), round(tham_khao[1] * so_chu_de, 2)]
        o["nguon_tham_khao"] = ("tools/cap_nhat_thang_thu_muc_endnote.py · %s = %s triệu token/chủ đề (ước tính sẵn có của "
                                "repo, không ghi ngày đo)" % (TEN_HANG_UOC_TINH, list(tham_khao)))
    else:
        o["nguon_tham_khao"] = "⚪ không đọc được ước tính tham khảo"
    return o


def ung_vien_du_dieu_kien(rec: dict) -> tuple[list, dict]:
    """(ứng viên đủ điều kiện, đếm loại bỏ theo lý do) của MỘT bản ghi nguồn trong tệp ứng viên."""
    dem = {"khong_phai_sr_ma_guideline": 0, "khong_moi_hon": 0, "chua_ro_rut_bai": 0, "co_tin_hieu_rut": 0}
    try:
        nam_goc = int(rec.get("nam_goc"))
    except (TypeError, ValueError):
        return [], dem
    ra = []
    for u in rec.get("ung_vien") or []:
        if not isinstance(u, dict):
            continue
        if u.get("loai") not in LOAI_NHAN:
            dem["khong_phai_sr_ma_guideline"] += 1
            continue
        try:
            nam = int(u.get("nam"))
        except (TypeError, ValueError):
            dem["khong_moi_hon"] += 1
            continue
        if nam <= nam_goc:
            dem["khong_moi_hon"] += 1
            continue
        rut = str(u.get("rut") or "")
        if rut.startswith(TIEN_TO_RUT_OK_DO):
            # Tín hiệu DƯƠNG (đã rút / expression of concern) là KẾT LUẬN, không phải «chưa kiểm» — tra lại không đổi được
            # (14/12/2026: PMID 39233046 mang «🔴 expression_of_concern» bị đếm vào «chưa rõ rút bài» kèm lệnh --kiem-rut thừa).
            dem["co_tin_hieu_rut"] += 1
            continue
        if not rut.startswith(TIEN_TO_RUT_OK):
            dem["chua_ro_rut_bai"] += 1
            continue
        x = {"pmid": str(u.get("pmid")), "loai": u.get("loai"), "nam": nam, "tap_chi": u.get("tap_chi"),
             "tieu_de": u.get("tieu_de"), "rut": u.get("rut")}
        if u.get("doi"):
            x["doi"] = str(u["doi"])
        ra.append(x)
    return ra, dem


def kho_toan_van(goc: Path, hom_nay=None) -> tuple[set, set] | None:
    """(PMID có trong kho toàn văn, PMID đã ghi «không có quyền» còn hạn) — CÙNG phép đo `lan_chrome.py hang-cho` (tên tệp
    `PMID-<n>_*` + sổ `trinh_duyet/khong-truy-cap.jsonl` qua `doc_toan_van_co_nguoi._khong_truy_cap`). Kho vắng ⇒ None (⚪)."""
    import datetime as _dt   # noqa: PLC0415
    import re as _re   # noqa: PLC0415
    kho = Path(goc).joinpath(*THU_MUC_KHO)
    if not kho.is_dir():
        return None
    co = {m.group(1) for f in kho.glob("PMID-*") if (m := _re.match(r"PMID-(\d+)_", f.name))}
    try:
        khong = {k for k in _nap("_g5_doc_toan_van_co_nguoi", "doc_toan_van_co_nguoi.py")._khong_truy_cap(
            kho, hom_nay or _dt.date.today()) if not str(k).startswith("doi:")}
    except Exception:  # noqa: BLE001 — sổ không quyền hỏng ⇒ ⚪ cả phép đo, không đoán
        return None
    return co, khong


def danh_dau_toan_van(hc: dict | None, kho: tuple[set, set] | None) -> dict | None:
    """Gắn `toan_van` cho từng ứng viên, từng phiếu và cả hàng chờ (THUẦN, trả bản mới). `kho` None ⇒ ô ⚪ không đo được."""
    if hc is None:
        return None
    ra = copy.deepcopy(hc)
    if kho is None:
        ra["toan_van"] = {"do_duoc": False, "nhan": "⚪ không đo được kho toàn văn — không phải «0 bài thiếu»"}
        return ra
    co, khong = kho
    tong = {TT_CO: set(), TT_KHONG_QUYEN: set(), TT_CHUA: set()}
    for p in ra.get("phieu") or []:
        dem = {TT_CO: set(), TT_KHONG_QUYEN: set(), TT_CHUA: set()}
        for g in p.get("khoang_trong") or []:
            for u in g.get("ung_vien") or []:
                tt = TT_CO if u["pmid"] in co else TT_KHONG_QUYEN if u["pmid"] in khong else TT_CHUA
                u["toan_van"] = tt
                dem[tt].add(u["pmid"])
                tong[tt].add(u["pmid"])
        p["toan_van"] = {k: len(v) for k, v in dem.items()}
    chua = sorted(tong[TT_CHUA])
    ra["toan_van"] = {"do_duoc": True, TT_CO: len(tong[TT_CO]), TT_KHONG_QUYEN: len(tong[TT_KHONG_QUYEN]), TT_CHUA: len(chua),
                      "chua_pmid": chua,
                      "lan": ("① làn gom OA: %s ② còn thiếu ⇒ LÀN CHROME (phiên uỷ quyền; bác sĩ mở phiên, tự bấm xác minh/đăng "
                              "nhập): %s" % (LENH_GOM_OA % " ".join(chua[:6]), LENH_LAN_CHROME)) if chua else ""}
    return ra


def lap_hang_cho(kts: list, ung_vien: dict | None, tep_theo_slug: dict | None = None,
                 tham_khao: tuple | None = None, da_xem: dict | None = None) -> dict | None:
    """Hàm chính THUẦN. Tệp ứng viên None/sai khuôn ⇒ None (⚪ không đo được — KHÔNG phải 0 phiếu).
    `da_xem`: sổ ứng viên đã xem (`tim_chung_cu_khoang_trong.doc_so_da_xem`; None ⇒ ⚪ không lọc). Ứng viên ĐÃ TRÍCH trong dashboard
    hiện hành (`g.da_trich`) hoặc ĐÃ XEM ở mọi khoá vòng của khoảng trống (`g.khoa_vong`) KHÔNG vào phiếu — liệt kê kèm nhãn ở
    `ung_vien_khong_trinh`; khoảng trống chỉ còn ứng viên như vậy không lập phiếu (13/12/2026)."""
    uv = _kt().kiem_ung_vien(ung_vien)
    if uv is None:
        return None
    ket = uv.get("ket") or {}
    KT = _kt()
    T = _tim()
    dem = {"khoang_trong": len(kts), "chua_tim": 0, "khong_hoi_duoc": 0, "khong_ro_nam_nguon": 0,
           "khong_phai_sr_ma_guideline": 0, "khong_moi_hon": 0, "chua_ro_rut_bai": 0, "co_tin_hieu_rut": 0,
           "khoang_trong_co_ung_vien": 0,
           "ung_vien_da_trich": 0, "ung_vien_da_xem": 0, "khoang_trong_chi_ung_vien_cu": 0, "khoang_trong_chua_gan_co_trich": 0}
    theo_slug: dict = {}
    khong_trinh: list = []
    for g in kts:
        rec = ket.get(g.khoa_nguon) if g.khoa_nguon else None
        if not isinstance(rec, dict):
            dem["chua_tim"] += 1
            continue
        if not rec.get("do_duoc"):
            dem["khong_hoi_duoc"] += 1
            continue
        try:
            int(rec.get("nam_goc"))
        except (TypeError, ValueError):
            dem["khong_ro_nam_nguon"] += 1
            continue
        ds, bo = ung_vien_du_dieu_kien(rec)
        for k, v in bo.items():
            dem[k] += v
        if not ds:
            continue
        da_trich = getattr(g, "da_trich", None)
        khoa_vong = getattr(g, "khoa_vong", None) or {}
        if da_trich is None:
            dem["khoang_trong_chua_gan_co_trich"] += 1
        co_moi = False
        for slug in sorted({m.slug for m in g.muc}):
            mm = [m for m in g.muc if m.slug == slug]
            khoa = [khoa_vong.get("%s#%d" % (m.slug, m.idx)) for m in mm]
            moi, cu, xem = T.phan_ung_vien(ds, (da_trich or {}).get(slug) if da_trich is not None else None,
                                           khoa if all(khoa) else [], da_xem)
            dem["ung_vien_da_trich"] += len(cu)
            dem["ung_vien_da_xem"] += len(xem)
            for u in cu + xem:
                khong_trinh.append({"chu_de": slug, "khoa_gom": g.khoa_gom, "muc": [m.idx for m in mm], "pmid": u["pmid"],
                                    "loai": u.get("loai"), "nam": u.get("nam"), "nhan": T.nhan_khong_trinh(u)})
            if not moi:
                continue
            co_moi = True
            theo_slug.setdefault(slug, []).append({
                "khoa_gom": g.khoa_gom, "hang": g.hang, "diem": g.diem,
                "loai": list(g.loai), "bieu_tuong": "".join(KT.LOAI[x][0] for x in g.loai if x in KT.LOAI),
                "muc": [m.idx for m in mm], "tieu_de_muc": str(mm[0].tieu_de)[:160],
                "nguon": g.khoa_nguon, "nam_goc": int(rec["nam_goc"]), "tieu_de_nguon": rec.get("tieu_de_goc"),
                "ung_vien": moi})
        dem["khoang_trong_co_ung_vien" if co_moi else "khoang_trong_chi_ung_vien_cu"] += 1
    phieu = []
    for slug, kt_ds in theo_slug.items():
        kt_ds.sort(key=lambda x: (x["hang"], x["khoa_gom"]))
        pm = sorted({u["pmid"] for x in kt_ds for u in x["ung_vien"]})
        phieu.append({"chu_de": slug, "dashboard": (tep_theo_slug or {}).get(slug), "nhan": NHAN_CHO,
                      "trang_thai": "CHO_BAC_SI_DUYET", "so_khoang_trong": len(kt_ds), "so_ung_vien": len(pm),
                      "khoang_trong": kt_ds, "uoc_tinh_token": o_uoc_tinh(tham_khao)})
    phieu.sort(key=lambda p: (min(x["hang"] for x in p["khoang_trong"]), p["chu_de"]))
    return {"_about": ("HÀNG CHỜ BẢN NỐI TIẾP cho khoảng trống chứng cứ (máy lập phiếu, %s): chủ đề có khoảng trống mà tệp ứng "
                       "viên đã thấy tổng quan/phân tích gộp/guideline MỚI HƠN nguồn, rút bài ✓. KHÔNG chạy agent, không gọi "
                       "API. Bác sĩ duyệt + đặt trần ⇒ phiên Claude có người dựng bản nối tiếp qua skill cap-nhat-chung-cu-y-khoa "
                       "(cổng liêm chính, Cổng A/B nguyên vẹn). Cần bác sĩ kiểm chứng." % NHAN_CHO),
            "phien_ban": 1, "sinh_tu": "tools/hang_cho_ban_noi_tiep.py",
            "nguon_ung_vien": {"tep": "state/khoang-trong-ung-vien.json", "do_luc": uv.get("do_luc"),
                               "van_tay": KT.van_tay_ung_vien(uv)},
            "tran_ngan_sach": None, "tran_ngan_sach_trang_thai": CHO_TRAN,
            "chay_agent": "KHÔNG — công cụ chỉ lập phiếu; agent chỉ chạy khi bác sĩ duyệt trong chat",
            "so_phieu": len(phieu), "tong_uoc_tinh_token": o_uoc_tinh(tham_khao, len(phieu)), "dem": dem, "phieu": phieu,
            "so_da_xem": {"tep": "state/%s" % T.TEN_TEP_DA_XEM, "do_duoc": da_xem is not None,
                          "so_ket_luan": sum(len(v) for v in ((da_xem or {}).get("muc") or {}).values())},
            "ung_vien_khong_trinh": sorted(khong_trinh, key=lambda x: (x["chu_de"], x["pmid"], x["khoa_gom"]))}


def _pmid_theo_chu_de(hc: dict) -> dict[str, set[str]]:
    return {str(p.get("chu_de")): {str(u.get("pmid")) for g in p.get("khoang_trong") or [] for u in g.get("ung_vien") or []}
            for p in hc.get("phieu") or [] if isinstance(p, dict)}


def gop_voi_cu(moi: dict, cu: object) -> dict:
    """Giữ thứ BÁC SĨ đã đặt — đúng đối tượng họ đã xem: trần và quyết định chỉ còn hiệu lực với phiếu không có gì mới (xem docstring
    mô-đun). Đối tượng đổi ⇒ không xoá lời bác sĩ mà dời sang `tran_da_dat` / `quyet_dinh_cu`."""
    if not isinstance(cu, dict):
        return moi
    ra = copy.deepcopy(moi)
    truoc, nay = _pmid_theo_chu_de(cu), _pmid_theo_chu_de(ra)
    phieu_moi = sorted(s for s, pm in nay.items() if s not in truoc or not pm <= truoc[s])
    if cu.get("tran_da_dat"):
        ra["tran_da_dat"] = copy.deepcopy(cu["tran_da_dat"])
    if cu.get("tran_ngan_sach") is not None:
        tt = cu.get("tran_ngan_sach_trang_thai") or "bác sĩ đã đặt"
        if phieu_moi:
            ra.setdefault("tran_da_dat", []).append({"tran_ngan_sach": cu["tran_ngan_sach"], "trang_thai": tt, "pham_vi": sorted(truoc)})
            ra["tran_ngan_sach_trang_thai"] = "%s — trần đã đặt trước chỉ thuộc phiếu cũ (xem tran_da_dat)" % CHO_TRAN
        else:
            ra["tran_ngan_sach"], ra["tran_ngan_sach_trang_thai"] = cu["tran_ngan_sach"], tt
    elif ra.get("tran_da_dat"):
        ra["tran_ngan_sach_trang_thai"] = cu.get("tran_ngan_sach_trang_thai") or CHO_TRAN
    cu_theo = {p.get("chu_de"): p for p in cu.get("phieu") or [] if isinstance(p, dict)}
    for p in ra["phieu"]:
        c = cu_theo.get(p["chu_de"]) or {}
        if c.get("quyet_dinh_cu"):
            p["quyet_dinh_cu"] = copy.deepcopy(c["quyet_dinh_cu"])
        if "quyet_dinh_bac_si" in c:
            if p["chu_de"] in phieu_moi:
                p.setdefault("quyet_dinh_cu", []).append(c["quyet_dinh_bac_si"])
            else:
                p["quyet_dinh_bac_si"] = c["quyet_dinh_bac_si"]
    return ra


# ───────────────────────────── độ tươi + nền (22/12/2026) ─────────────────────────────
def lac_hau(goc: Path) -> str:
    """Lý do hàng chờ đã cũ so với sổ vòng, "" khi còn khớp/không so được. Luật ở `vong_khoang_trong.hang_cho_lac_hau`; có tệp ứng viên
    và sổ vòng mà CHƯA có hàng chờ cũng là việc lập."""
    V = _nap("_g5_vong_khoang_trong", "vong_khoang_trong.py")
    st = Path(goc) / "state"
    so = V.doc_so(st / V.TEN_TEP)
    if so is None:
        return ""
    if not (st / TEN_TEP).exists():
        return "chưa lập hàng chờ" if (st / V.TEN_TEP_UNG_VIEN).exists() else ""
    return V.hang_cho_lac_hau(so, V.doc_json(st / TEN_TEP))


def phong_nen(goc: Path, spawner=None) -> bool:
    """Phóng một lượt `--ghi` ở nền (tách phiên, không chờ); lượt trước còn trong hạn khoá ⇒ không phóng chồng."""
    try:
        if time.time() - TEP_KHOA.stat().st_mtime < HAN_KHOA_GIAY:
            return False
    except OSError:
        pass
    try:
        TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
        TEP_KHOA.write_text(str(os.getpid()), encoding="utf-8")
    except OSError:
        return False
    lenh = [sys.executable, str(Path(__file__).resolve()), "--ghi", "--goc", str(goc)]
    if spawner is not None:
        spawner(lenh)
        return True
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(TOOLS.parent)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen(lenh, **kw)
    except OSError:
        return False
    return True


def ghi_hang_cho(tep: Path, moi: dict) -> tuple[int, str]:
    """Ghi nguyên tử; không đổi ⇒ không ghi. Tệp cũ hỏng ⇒ không ghi (không đè thứ chưa đọc được — có thể có trần bác sĩ đặt)."""
    cu = None
    if tep.exists():
        try:
            cu = json.loads(tep.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            return 2, "⚪ không ghi: %s hỏng (%s) — sửa tay trước" % (tep.name, type(e).__name__)
    gop = gop_voi_cu(moi, cu)
    if cu == gop:
        return 0, "= %s: hàng chờ không đổi (0 tệp ghi)" % tep.name
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_name("." + tep.name + ".tmp%d" % os.getpid())
    tam.write_text(json.dumps(gop, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    json.loads(tam.read_text(encoding="utf-8"))
    os.replace(tam, tep)
    return 0, "✓ %s: %d phiếu (%s; trần ngân sách: %s)" % (
        tep.name, gop["so_phieu"], NHAN_CHO, gop["tran_ngan_sach"] if gop["tran_ngan_sach"] is not None
        else gop.get("tran_ngan_sach_trang_thai") or CHO_TRAN)


def thu_thap(goc: Path) -> tuple[list, dict, dict | None, str | None]:
    """(khoảng trống hiện hành, {slug: tên tệp}, tệp ứng viên | None, lỗi | None) — dùng ĐÚNG bộ nạp của G4 (một nguồn)."""
    return _nap("_g5_de_xuat_watchlist_khoang_trong", "de_xuat_watchlist_khoang_trong.py").thu_thap(goc)


def in_bao_cao(hc: dict | None, che_do: str, so_kt: int) -> None:
    print("HÀNG CHỜ BẢN NỐI TIẾP CHO KHOẢNG TRỐNG (G5) — %s" % che_do)
    if hc is None:
        print("  ⚪ KHÔNG ĐO ĐƯỢC — tệp ứng viên state/khoang-trong-ung-vien.json vắng hoặc sai khuôn (%d khoảng trống chưa "
              "đối chiếu). Không phải «0 phiếu». Tìm ứng viên: python3 tools/tim_chung_cu_khoang_trong.py --ghi" % so_kt)
        return
    d = hc["dem"]
    print("  Tệp ứng viên lượt %s · khoảng trống %d · có ứng viên đủ điều kiện %d · ⚪ chưa tìm %d · ⚪ không hỏi được %d · "
          "⚪ không rõ năm nguồn %d" % (hc["nguon_ung_vien"]["do_luc"], d["khoang_trong"], d["khoang_trong_co_ung_vien"],
                                         d["chua_tim"], d["khong_hoi_duoc"], d["khong_ro_nam_nguon"]))
    print("  Ứng viên bị loại: không phải SR/MA/guideline %d · không mới hơn nguồn %d · chưa rõ rút bài %d · 🔴 có tín hiệu "
          "rút bài/EoC %d" % (d["khong_phai_sr_ma_guideline"], d["khong_moi_hon"], d["chua_ro_rut_bai"],
                              d.get("co_tin_hieu_rut", 0)))
    if d["chua_ro_rut_bai"]:
        print("  → %d ứng viên «chưa kiểm rút bài» bị loại khỏi phiếu — tra lại rút bài (không tìm lại PubMed): "
              "python3 tools/tim_chung_cu_khoang_trong.py --kiem-rut --ghi" % d["chua_ro_rut_bai"])
    sx = hc.get("so_da_xem") or {}
    print("  Ứng viên KHÔNG trình (vẫn liệt kê): đã trích trong dashboard hiện hành %d · đã xem %d · khoảng trống chỉ còn ứng viên "
          "như vậy %d%s%s" % (d.get("ung_vien_da_trich", 0), d.get("ung_vien_da_xem", 0), d.get("khoang_trong_chi_ung_vien_cu", 0),
                              "" if sx.get("do_duoc") else " · ⚪ sổ %s không đọc được — KHÔNG lọc ứng viên đã xem" % sx.get("tep"),
                              (" · ⚪ %d khoảng trống chưa gắn được cờ trích" % d["khoang_trong_chua_gan_co_trich"])
                              if d.get("khoang_trong_chua_gan_co_trich") else ""))
    for x in (hc.get("ung_vien_khong_trinh") or [])[:12]:
        print("    ◦ %s · PMID %s — %s" % (x["chu_de"], x["pmid"], x["nhan"][:150]))
    if len(hc.get("ung_vien_khong_trinh") or []) > 12:
        print("    ◦ … và %d nữa (đủ ở state/%s → ung_vien_khong_trinh)" % (len(hc["ung_vien_khong_trinh"]) - 12, TEN_TEP))
    t = hc["tong_uoc_tinh_token"]
    print("  PHIẾU: %d chủ đề · token: %s%s · trần ngân sách: %s · agent: KHÔNG chạy" % (
        hc["so_phieu"], t["nhan"], (" (tham khảo ≈ %s–%s triệu)" % tuple(str(x).replace(".", ",") for x in
                                                                        t["tham_khao_trieu_token"])) if t.get(
            "tham_khao_trieu_token") else "", CHO_TRAN if hc["tran_ngan_sach"] is None else hc["tran_ngan_sach"]))
    tv = hc.get("toan_van") or {}
    if not tv:
        print("  TOÀN VĂN ứng viên: ⚪ chưa đo")
    elif not tv.get("do_duoc"):
        print("  TOÀN VĂN ứng viên: %s" % tv.get("nhan"))
    else:
        print("  TOÀN VĂN ứng viên trong phiếu: %d có trong kho · %d ghi không quyền · %d CHƯA có%s" % (
            tv[TT_CO], tv[TT_KHONG_QUYEN], tv[TT_CHUA], (" ⇒ " + tv["lan"]) if tv[TT_CHUA] else ""))
    for p in hc["phieu"]:
        print("    • %s — %d khoảng trống · %d ứng viên (%s) · %s" % (
            p["chu_de"], p["so_khoang_trong"], p["so_ung_vien"],
            ", ".join(sorted({"PMID %s %s %s" % (u["pmid"], u["loai"], u["nam"]) for x in p["khoang_trong"]
                              for u in x["ung_vien"]}))[:200], NHAN_CHO))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Lập hàng chờ bản nối tiếp cho khoảng trống (mặc định chạy khô; không chạy agent)")
    ap.add_argument("--goc", default=None, help="thư mục chứa EBM-Dashboards/ và state/ (mặc định như xuat_obsidian)")
    ap.add_argument("--ra", default=None, help="tệp hàng chờ (mặc định <goc>/state/%s)" % TEN_TEP)
    ap.add_argument("--ghi", action="store_true", help="ghi tệp hàng chờ (mặc định chạy khô)")
    ap.add_argument("--kiem", action="store_true", help="đo độ cũ so với sổ vòng (mã 1 = lạc hậu); không tính lại, không ghi")
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ghi ở nền nếu --kiem báo cũ")
    a = ap.parse_args(argv)
    if co_tat():
        print("⚪ G5 hàng chờ bản nối tiếp ĐÃ TẮT bằng %s — không đọc, không ghi." % CO)
        return 0
    goc = Path(a.goc).expanduser().resolve() if a.goc else _tim()._x().goc_du_lieu(None)
    if a.kiem or a.phong_nen:
        ly = lac_hau(goc)
        if not ly:
            print("✓ Hàng chờ bản nối tiếp không lạc hậu so với sổ vòng khoảng trống (hoặc chưa có sổ để so).")
            return 0
        print("🟠 Hàng chờ bản nối tiếp đã CŨ: %s" % ly)
        if a.phong_nen:
            print("→ đã phóng lượt lập lại ở nền" if phong_nen(goc) else "→ lượt nền khác đang chạy, không phóng chồng")
            return 0
        return 1
    kts, tep, uv, loi = thu_thap(goc)
    if loi:
        print("⚪ Không có dữ liệu kho: %s" % loi)
        return 3
    hc = danh_dau_toan_van(lap_hang_cho(kts, uv, tep, uoc_tinh_tham_khao(), _tim().doc_so_da_xem(goc)), kho_toan_van(goc))
    in_bao_cao(hc, "GHI" if a.ghi else "CHẠY KHÔ", len(kts))
    if hc is None:
        print("Cần bác sĩ kiểm chứng.")
        return 2
    if not a.ghi:
        print("\n(Chạy khô — chưa ghi; thêm --ghi để ghi state/%s. Không chạy agent, không gọi API.)" % TEN_TEP)
        print("Cần bác sĩ kiểm chứng.")
        return 0
    ma, tb = ghi_hang_cho(Path(a.ra) if a.ra else goc / "state" / TEN_TEP, hc)
    print("\n" + tb)
    print("Cần bác sĩ kiểm chứng.")
    return ma


if __name__ == "__main__":
    sys.exit(main())
