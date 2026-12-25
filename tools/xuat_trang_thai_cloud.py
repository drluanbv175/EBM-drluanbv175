#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Xuất TRẠNG THÁI hệ cập nhật chứng cứ y khoa thành một mirror nhỏ, ĐI QUA GIT.

VÌ SAO CÓ (04/09/2026 — bác sĩ yêu cầu xây đồng bộ tự động Cloud↔cục bộ, đã
chọn phương án "mirror tóm tắt qua git" thay vì track toàn bộ cây dữ liệu hay
nối connector OneDrive):

`EBM-Dashboards/`/`EBM_MASTER/` nằm NGOÀI git CÓ CHỦ Ý (kiến trúc "mã→GitHub,
dữ liệu→OneDrive", xem .gitignore dòng 1-5) — nên một phiên Cloud (container
dựng MỚI mỗi lần) không bao giờ thấy được các thư mục này qua git, dù có đủ mã
nguồn. Công cụ này KHÔNG đảo ngược kiến trúc đó — dữ liệu dashboard vẫn ở
nguyên OneDrive, không nhân bản HTML/derivatives/video/zip. Nó chỉ chạy lại 3
bộ đếm ĐÃ CÓ SẴN (vốn đọc EBM-Dashboards/ khi được chạy trên máy THẬT có dữ
liệu) rồi đóng gói phần TÓM TẮT vào một file JSON nhỏ, git-tracked, để phiên
Cloud kế tiếp THẤY ĐƯỢC trạng thái mới nhất mà không cần OneDrive.

BỐN ĐIỀU CỐ Ý:
  1. CHỈ mirror phần TÓM TẮT/QUYẾT ĐỊNH ĐÃ DUYỆT — không copy dashboard HTML/
     derivatives/video/zip (đúng lý do các thứ đó bị loại khỏi git từ đầu:
     dung lượng lớn, không cần thiết chỉ để "biết trạng thái").
  2. AN TOÀN khi chạy trên máy KHÔNG có EBM-Dashboards/ (Cloud, Windows chưa
     có OneDrive…): ba bộ đếm bên dưới đã tự thiết kế để báo ⚪/🟡 "chưa có dữ
     liệu" thay vì crash — đã đo trực tiếp trên máy Cloud (đo 04/09/2026,
     0 crash, cả ba đều thoát trong vài giây). Nhưng máy đó KHÔNG ĐƯỢC GHI ĐÈ
     gương (vá 26/09/2026, #36): tái lập thật — gương 19.717 byte của Mac (có
     38 quyết định đã duyệt) bị ghi thành 1.038 byte «chưa có dữ liệu», mã 0,
     không chốt nào canh. Nay vắng EBM-Dashboards/ ⇒ KHÔNG ghi, in ⚪, mã 2
     (muốn ghi trạng thái rỗng có chủ ý thì phải truyền `--ghi-du-rong`).
     Tầng thứ hai: tools/kiem_o_nhiem_artifact.py chặn commit bản gương hạ cấp.
  3. KHÔNG PHẢI CỔNG — chỉ đọc và báo cáo, không tự sửa/áp dụng/ghi
     decision·gradeLevel (giữ đúng BH10). Muốn hành động dựa trên báo cáo là
     việc của bác sĩ.
  4. KHÔNG gọi mạng, không cần --online — ba bộ đếm bên dưới vốn đã offline.

Dùng:
    python3 tools/xuat_trang_thai_cloud.py           # ghi cloud-mirror/trang-thai-chung-cu.json
    python3 tools/xuat_trang_thai_cloud.py --in-thu  # chỉ in ra xem trước, không ghi file
    python3 tools/xuat_trang_thai_cloud.py --ghi-du-rong  # ÉP ghi dù thiếu EBM-Dashboards/
    python3 tools/xuat_trang_thai_cloud.py --nen     # hook SessionStart: phóng lượt sinh gương ở NỀN rồi trả ngay

CHẠY Ở NỀN (25/12/2026, BH209). Sinh gương mất hơn 60 giây trên máy thật, đúng bằng hạn của hook SessionStart: đo 10 ngày,
hook bị huỷ ở 756/757 lần nén phiên, mỗi lần bắt bác sĩ chờ trọn 60 giây. Hook nay gọi `--nen`.

Mã thoát: 0 = đã ghi gương (hoặc --in-thu) · 2 = CHƯA ĐO / KHÔNG GHI (máy không có
EBM-Dashboards/ thật). Không có mã «FAIL» — đây là báo cáo, không phải phán quyết.
Hai nơi gọi đều chịu được mã 2: hook SessionStart kết thúc bằng `; true`, bước ⑥ của
tools/xuat_goi_cap_nhat.py coi rc≠0 là bỏ qua best-effort.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util as _ilu
import json
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import day_do_song_cloud as _dds  # noqa: E402  (khoá nguyên tử + cách tách tiến trình dùng chung)

TEP_KHOA_NEN = _dds.THU_MUC_KHOA / "xuat-trang-thai-cloud.khoa"
DASH = REPO / "EBM-Dashboards"
MIRROR_DIR = REPO / "cloud-mirror"
MIRROR_FILE = MIRROR_DIR / "trang-thai-chung-cu.json"

# Ba bộ đếm ĐÃ CÓ SẴN, đều đọc EBM-Dashboards/ và đều tự an toàn khi thiếu dữ
# liệu (xem docstring). Danh sách này là NGUỒN DUY NHẤT — thêm bộ đếm mới thì
# thêm một dòng ở đây, không lặp tên script ở chỗ khác.
BO_DEM = [
    ("do_tuoi_chung_cu", ["kiem_do_tuoi_chung_cu.py"]),
    ("quyet_dinh_da_duyet", ["kiem_quyet_dinh_da_duyet.py"]),
    ("tu_de_xuat_viec", ["tu_de_xuat_viec.py", "--gon"]),
]

# Hai sổ máy-đọc CHỈ bác sĩ thêm/sửa (theo tools/kiem_quyet_dinh_da_duyet.py và
# CLAUDE.md) — nhỏ, đã là phần TÓM TẮT nên an toàn nhân bản nguyên văn.
SO_DA_DUYET = [
    ("quyet_dinh_da_duyet", "quyet-dinh-da-duyet.json"),
    ("mau_thuan_da_duyet", "mau-thuan-da-duyet.json"),
]


def _ten_may() -> str:
    """Uỷ quyền cho tools/nhan_dien_may.py — MỘT nguồn duy nhất (cùng idiom kiem_plugin_day_du.py)."""
    try:
        _spec = _ilu.spec_from_file_location("nhan_dien_may", Path(__file__).resolve().parent / "nhan_dien_may.py")
        _m = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_m)
        return _m.ten_may()
    except Exception:  # noqa: BLE001 — nhận diện máy hỏng không được làm chết báo cáo
        return "KHONG_XAC_DINH"


def _chay_bo_dem(ten_script: str, doi_them: list) -> dict:
    cmd = [sys.executable, str(REPO / "tools" / ten_script)] + doi_them
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=90, cwd=REPO, encoding="utf-8", errors="replace")
        return {"ma_thoat": p.returncode, "stdout": p.stdout.strip(),
                "stderr": p.stderr.strip()[:2000]}
    except Exception as exc:  # noqa: BLE001 — một bộ đếm lỗi không được làm sập cả báo cáo
        return {"ma_thoat": None, "stdout": "", "stderr": f"LỖI CHẠY: {type(exc).__name__}: {exc}"}


def _doc_so_nho(ten_file: str):
    p = DASH / ten_file
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return {"loi_doc": f"{type(exc).__name__}: {exc}"}


def xay_trang_thai() -> dict:
    trang_thai = {
        "sinh_luc": dt.datetime.now().isoformat(timespec="seconds"),
        "may": _ten_may(),
        "co_du_lieu_dashboard_that": DASH.is_dir(),
        "bo_dem": {khoa: _chay_bo_dem(args[0], args[1:]) for khoa, args in BO_DEM},
        "so_da_duyet": {khoa: _doc_so_nho(ten_file) for khoa, ten_file in SO_DA_DUYET},
    }
    return trang_thai


# VÁ 03/10/2026 (HV-13 kiểm toàn diện): hook SessionStart ghi lại gương MỖI phiên ⇒ 27 commit «chore» / 30 ngày cho một tệp
# mà diff chỉ là `sinh_luc` và các số TỰ TRÔI theo lịch (tuổi «94 ngày» thành «95 ngày», ngày in trong tiêu đề bảng, «N file chưa
# commit» — chính tệp gương là tệp chưa commit đó). Nay so CHỮ KÝ ỔN ĐỊNH: bỏ `sinh_luc`, che các token thời gian; chữ ký trùng
# và gương còn mới hơn LAM_TUOI_NGAY ⇒ KHÔNG ghi. Số đếm THẬT (cổng ký, số chủ đề, số mục, mã thoát…) không bị che nên vẫn ghi ngay.
LAM_TUOI_NGAY = 7
# VÁ 23/12/2026 — VÒNG TỰ NUÔI: 105 commit «chore(do-song)» trong ngày 22/12, cỡ 8–10 phút một lần. Bảng `tu_de_xuat_viec` nay chở
# TRẠNG THÁI TIẾN TRÌNH của máy (CI đang đỏ/xanh, PR chờ gộp, commit chưa đẩy, số worktree, số giác quan) ⇒ gương đổi ở gần như mọi
# phiên; mỗi lần đẩy lại sinh một lượt CI trên master, lượt đó thiếu máy macOS thì ĐỎ, dòng «CI đỏ» lại làm gương đổi ⇒ đẩy tiếp.
# Nay chia hai hạng: TIN KHẨN (quyết định bác sĩ đã duyệt, mã thoát, các bộ đếm khác, dòng đếm chữ ký cổng cứng) ghi NGAY; phần chữ
# còn lại của bộ đếm trong BO_DEM_TIN_NEN chỉ làm gương ghi lại khi gương đã quá NHIP_TIN_NEN_GIO giờ (≤ 4 lần/ngày).
NHIP_TIN_NEN_GIO = 6
BO_DEM_TIN_NEN = ("tu_de_xuat_viec",)
_DONG_TIN_KHAN = re.compile(r"cổng cứng có chữ ký")
_MAT_NA_THOI_GIAN = (
    (re.compile(r"\b\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?)?"), "<ngày>"),
    # dd/mm CHỈ khi kèm năm hoặc kèm giờ — «0/4 cổng cứng», «17/17 giác quan» là SỐ ĐẾM thật, không được che.
    (re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b"), "<ngày>"),
    (re.compile(r"\b\d{1,2}/\d{1,2}(?= \d{1,2}:\d{2})"), "<ngày>"),
    (re.compile(r"\b\d{1,2}:\d{2}\b"), "<giờ>"),
    (re.compile(r"\b\d+(?=\s*(?:ngày|ng\b|ng\)))"), "<n>"),
    (re.compile(r"\b\d+(?= file chưa commit)"), "<n>"),
)


def _che_thoi_gian(x):
    if isinstance(x, str):
        for mau, thay in _MAT_NA_THOI_GIAN:
            x = mau.sub(thay, x)
        return x
    if isinstance(x, dict):
        return {k: _che_thoi_gian(v) for k, v in x.items() if k != "sinh_luc"}
    if isinstance(x, list):
        return [_che_thoi_gian(v) for v in x]
    return x


def chu_ky_on_dinh(trang_thai: dict) -> str:
    """Chữ ký của gương sau khi bỏ `sinh_luc` và che token thời gian — trùng nhau ⇒ không có gì MỚI để Cloud biết."""
    return json.dumps(_che_thoi_gian(trang_thai), ensure_ascii=False, sort_keys=True)


def chu_ky_tin_khan(trang_thai: dict) -> str:
    """Chữ ký phần TIN KHẨN: mọi thứ trừ phần chữ của bộ đếm tin nền; của phần chữ đó chỉ giữ dòng đếm chữ ký cổng cứng."""
    ban = _che_thoi_gian(trang_thai)
    dem = {}
    for khoa, gia_tri in (ban.get("bo_dem") or {}).items():
        if khoa in BO_DEM_TIN_NEN and isinstance(gia_tri, dict):
            chu = str(gia_tri.get("stdout") or "")
            gia_tri = {k: v for k, v in gia_tri.items() if k not in ("stdout", "stderr")}
            gia_tri["dong_khan"] = [d.strip() for d in chu.splitlines() if _DONG_TIN_KHAN.search(d)]
        dem[khoa] = gia_tri
    return json.dumps({**ban, "bo_dem": dem}, ensure_ascii=False, sort_keys=True)


def can_ghi(moi: dict, tep: Path, bay_gio: dt.datetime | None = None) -> tuple[bool, str]:
    """(có ghi không, lý do). Ghi khi: gương cũ vắng/hỏng/mang giờ tương lai · TIN KHẨN đổi · tin nền đổi mà gương đã quá
    NHIP_TIN_NEN_GIO giờ · gương quá LAM_TUOI_NGAY ngày."""
    bay_gio = bay_gio or dt.datetime.now()
    try:
        cu = json.loads(tep.read_text(encoding="utf-8"))
        khoang = bay_gio - dt.datetime.fromisoformat(str(cu.get("sinh_luc")))
    except (OSError, ValueError, TypeError, AttributeError):
        return True, "gương cũ vắng/hỏng"
    tuoi, gio = khoang.days, khoang.total_seconds() / 3600
    if gio < 0:
        return True, "gương cũ mang giờ ở tương lai (đồng hồ lệch)"
    if chu_ky_tin_khan(cu) != chu_ky_tin_khan(moi):
        return True, "tin khẩn đổi (quyết định đã duyệt, mã thoát, bộ đếm hoặc chữ ký cổng)"
    if chu_ky_on_dinh(cu) != chu_ky_on_dinh(moi):
        if gio >= NHIP_TIN_NEN_GIO:
            return True, f"tin nền đổi, gương đã {gio:.0f} giờ tuổi"
        return False, f"chỉ tin nền đổi (CI, PR, việc máy) — gương mới {gio:.1f} giờ, chờ đủ {NHIP_TIN_NEN_GIO} giờ"
    if tuoi >= LAM_TUOI_NGAY:
        return True, f"gương {tuoi} ngày tuổi — làm mới định kỳ"
    return False, f"nội dung không đổi (chỉ số ngày/giờ trôi) — giữ gương {cu.get('sinh_luc')}"


def phong_nen(spawner=None, tep_khoa: Path | None = None) -> str:
    """Phóng lượt sinh gương ở tiến trình TÁCH RỜI. Trả «khong_du_lieu» · «dang_chay» · «da_phong» · «loi_phong»."""
    if not DASH.is_dir():
        return "khong_du_lieu"
    tep_khoa = tep_khoa or TEP_KHOA_NEN
    if not _dds.lay_khoa(tep_khoa):
        return "dang_chay"
    try:
        (spawner or _dds._tach)([sys.executable, str(Path(__file__).resolve()), "--im-khi-on", "--trong-nen"])
    except OSError:
        _dds.nha_khoa(tep_khoa)
        return "loi_phong"
    return "da_phong"


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Xuất trạng thái hệ cập nhật chứng cứ y khoa vào mirror đi qua git")
    ap.add_argument("--nen", action="store_true", help="phóng lượt sinh gương ở nền rồi trả ngay (hook SessionStart)")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--in-thu", action="store_true", help="chỉ in ra xem trước, không ghi file")
    ap.add_argument("--im-khi-on", action="store_true",
                    help="chỉ ghi file, không in gì khi có dữ liệu dashboard thật — dùng cho"
                         " hook SessionStart (bảng đề xuất tự động mỗi khi mở phiên trên Mac/"
                         "Windows). Vẫn in cảnh báo khi máy KHÔNG có EBM-Dashboards/ thật, vì đó"
                         " là tín hiệu bác sĩ cần biết (mirror chỉ ghi được trạng thái rỗng).")
    ap.add_argument("--ep-ghi", action="store_true",
                    help="ghi kể cả khi nội dung chỉ khác ở dấu thời gian (bước ⑥ của xuat_goi_cap_nhat.py — vừa cập nhật chứng cứ)")
    ap.add_argument("--ghi-du-rong", action="store_true",
                    help="ÉP ghi gương dù máy KHÔNG có EBM-Dashboards/ thật (mặc định: không"
                         " ghi, mã 2 — để không xoá gương giá trị thật của máy có dữ liệu)")
    a = ap.parse_args()

    if a.nen and phong_nen() != "khong_du_lieu":   # thiếu dữ liệu ⇒ đi tiếp xuống `_xuat`: báo ⚪ và mã 2 như chạy tay
        return 0
    if a.trong_nen:
        try:
            return _xuat(a)
        finally:
            _dds.nha_khoa(TEP_KHOA_NEN)
    return _xuat(a)


def _xuat(a: argparse.Namespace) -> int:
    if not a.in_thu and not DASH.is_dir() and not a.ghi_du_rong:
        # Vá 26/09/2026 (#36): KHÔNG ghi đè gương đang track bằng trạng thái rỗng. In cả
        # khi --im-khi-on — đây là tín hiệu bác sĩ cần thấy, không phải tiếng ồn.
        print(f"⚪ KHÔNG GHI {MIRROR_FILE.parent.name}/{MIRROR_FILE.name} — máy này không có EBM-Dashboards/"
              " thật (chưa đo được). Gương hiện có được GIỮ NGUYÊN. Chạy lại trên máy có"
              " OneDrive (Mac/Windows); cố ý ghi trạng thái rỗng thì thêm --ghi-du-rong.")
        return 2

    trang_thai = xay_trang_thai()
    noi_dung = json.dumps(trang_thai, ensure_ascii=False, indent=2)

    if a.in_thu:
        print(noi_dung)
        return 0

    im = a.im_khi_on and trang_thai["co_du_lieu_dashboard_that"]
    ghi, ly_do = (True, "--ep-ghi") if a.ep_ghi else can_ghi(trang_thai, MIRROR_FILE)
    if not ghi:
        if not im:
            print(f"≡ Không ghi {MIRROR_FILE.parent.name}/{MIRROR_FILE.name}: {ly_do}.")
        return 0
    MIRROR_DIR.mkdir(parents=True, exist_ok=True)
    MIRROR_FILE.write_text(noi_dung + "\n", encoding="utf-8", newline="\n")
    if not im:
        print(f"✓ Đã ghi {MIRROR_FILE}")
    if not trang_thai["co_du_lieu_dashboard_that"]:
        print("  ⚪ Máy này KHÔNG có EBM-Dashboards/ thật — mirror chỉ ghi được trạng thái"
              " 'chưa có dữ liệu'. Chạy lại trên máy có OneDrive (Mac/Windows) để mirror"
              " mang giá trị thật, rồi commit + push để Cloud thấy được.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
