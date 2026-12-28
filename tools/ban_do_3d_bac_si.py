#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ban_do_3d_bac_si.py — phần việc của BÁC SĨ làm trọn ngay trên bản đồ 3D (bác sĩ 28/12/2026: «Các tác vụ được thực hiện một
cách đầy đủ trên bàn đồ 3D»). Dùng bởi `ban_do_3d_nghien_cuu.py --mo`, không chạy riêng.

Trước đó bản đồ chỉ đo và giao việc: muốn đọc gói, xác thực, trả lời câu hỏi hay mở hồ sơ thì phải rời bản đồ. Nay:
  - đọc trọn gói chờ xác thực, đọc hồ sơ căn cứ, xem tài liệu từng cổng ngay trên trang;
  - trả lời câu hỏi đang chờ: máy ghi nguyên văn vào sổ `quyet_dinh_cho.py`, rồi giao điều phối tổng làm tiếp;
  - mở cửa sổ «Xac Thuc Thong Qua» đúng đề tài đang xem.

Ranh giới: agent chạy trên máy này về nguyên tắc cũng gọi được máy chủ bản đồ, nên trang mạng không bao giờ là bằng chứng có
bác sĩ ở đó. Vì thế:
  - XÁC THỰC: bản đồ chỉ mở cửa sổ của nút. Lời DONG-Y vẫn phải do người gõ ở cửa sổ đó, qua đúng mọi chốt của `ky_mot_lan.py`.
  - TRẢ LỜI CÂU HỎI: chỉ ghi khi có người bấm trên hộp xác nhận của hệ điều hành; hộp hiện nguyên văn câu trả lời.
  - ĐỌC, MỞ TỆP: chỉ tài liệu trong audit/ và exports/<đề tài>/, chỉ các đuôi ở `MO_DUOC`; không mở được tệp chạy."""
from __future__ import annotations

import http.client
import os
import re
import shlex
import subprocess
import sys
import tempfile
import threading
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import quyet_dinh_cho as QDC  # noqa: E402

CONG_MANG = 8977  # địa chỉ cố định của bản đồ hệ nghiên cứu: tab bác sĩ đã ghim phải mở lại được ở đúng chỗ cũ
NUT = "Xac Thuc Thong Qua"
DOC_DUOC = {".md", ".txt"}
MO_DUOC = DOC_DUOC | {".docx", ".pdf", ".xlsx", ".pptx", ".csv", ".png", ".jpg"}
TRAN_DOC = 2_000_000
NGUON = "ban-do-3d"
DONG_Y, KHONG = "Đúng, ghi lại", "Không ghi"
CHO_BAM = 180  # giây chờ người bấm hộp xác nhận; hết giờ là không ghi
TRAN_LOI, TRAN_HOP = 1200, 1600  # chữ của một câu trả lời, của cả hộp: dài hơn thì hộp cao quá màn hình, người bấm không đọc hết
_MOT_HOP = threading.Lock()  # mỗi lúc một hộp: hai hộp chồng nhau thì người bấm không biết đang đồng ý điều gì

# Tên tài liệu cho người đọc. Tệp ngoài bảng thì hiện tên tệp: không đoán.
TEN_TAI_LIEU = {
    "G0_A1_PICO_FINER": "Câu hỏi nghiên cứu, PICO, FINER", "G1_A1b_PROJECT_CHARTER": "Điều lệ đề tài",
    "G1_A2_PROTOCOL_DESIGN": "Thiết kế, đề cương lõi", "G1_A2b_EVIDENCE_LEDGER": "Sổ bằng chứng",
    "G1_A13_IMPLEMENTATION_PLAN": "Kế hoạch triển khai", "G1_A13b_RISK_REGISTER": "Sổ rủi ro", "G1_KINH_TE_Y_TE": "Phân tích kinh tế y tế",
    "G2_A3_ETHICS_PACKAGE": "Hồ sơ đạo đức", "G2_SAFETY_PLAN": "Kế hoạch an toàn người tham gia", "G3_A4_SAMPLE_SIZE": "Cỡ mẫu",
    "G3_BO_BIEN_SO": "Bộ biến số", "G4_A5_SAP_FINAL": "Kế hoạch phân tích thống kê", "G5_A6_DATA_MGMT": "Kế hoạch quản lý dữ liệu",
    "G6_A7_ANALYSIS_SCRIPTS": "Kết quả phân tích", "G6_DIEN_GIAI": "Diễn giải kết quả", "G7_A8_MANUSCRIPT": "Bản thảo",
    "G7_A8_MANUSCRIPT_EN": "Bản thảo tiếng Anh", "A12_CITATION_VERIFICATION": "Kiểm trích dẫn", "G8_A9_PRESUBMISSION": "Phản biện trước khi nộp",
    "G9_A10_AUTHOR_INTEGRITY": "Khai báo của tác giả", "G9_COVER_LETTER": "Thư nộp bài", "REPORTING_CHECKLIST": "Bảng kiểm chuẩn báo cáo",
    "DE_CUONG_THONG_NHAT": "Đề cương thống nhất", "DE_CUONG_NOP_HOI_DONG": "Đề cương nộp Hội đồng", "SO_TRANG_THAI": "Sổ trạng thái đề tài",
}
#: Tài liệu bác sĩ cần ở cổng này mà bảng nhiệm vụ của cổng không khai là đầu ra.
THEM_O_CONG = {"G2": ("DE_CUONG_NOP_HOI_DONG",)}


# ── Đọc và mở hồ sơ ──────────────────────────────────────────────────────────────────────────────────────────────────
def bo_bam(duong: str) -> str:
    """Bỏ mã băm trong ngoặc vuông mà gói xác thực ghi sau tên tệp."""
    return re.sub(r"\s+\[[^\]]*\]$", "", duong.strip())


def tep_ho_so(goc: Path, duong: Any, study: str = "") -> Path:
    """Đường dẫn trang gửi lên → tệp thật. Chỉ nhận tài liệu của audit/, của exports/, và gói căn cứ của câu đang chờ; lạ ⇒ ValueError.

    Gói xác thực ghi tệp kèm mã băm trong ngoặc vuông, có lúc chỉ ghi tên tệp trong thư mục đề tài: nhận cả hai kiểu."""
    p = Path(bo_bam(duong)) if isinstance(duong, str) and duong.strip() else None
    if p is None or p.is_absolute() or any(x.startswith(".") for x in p.parts) or p.suffix.lower() not in MO_DUOC:
        raise ValueError("Tệp này không mở được từ bản đồ.")
    yk = goc / "medical-ebm-automation"
    goi = {(nen / m["goi"]).resolve() for m in QDC.dang_cho(QDC.doc(goc / "state" / QDC.TEN_SO)[0]) for nen in (goc, yk)}
    cho_phep = [(goc / "audit").resolve(), (yk / "exports").resolve()]
    for nen in (goc, yk, *([yk / "exports" / study] if study else [])):
        that = (nen / p).resolve()
        if that.is_file() and that.suffix.lower() in MO_DUOC and (that in goi or any(that.is_relative_to(g) for g in cho_phep)):
            return that
    raise ValueError("Không thấy tệp này trong hồ sơ. Có thể tệp vừa được đổi tên.")


def doc_tep(goc: Path, duong: Any, study: str = "") -> Dict[str, Any]:
    """Nội dung một tài liệu để đọc ngay trên trang, kèm bản Word cùng tên nếu có."""
    p = tep_ho_so(goc, duong, study)
    if p.suffix.lower() not in DOC_DUOC or p.stat().st_size > TRAN_DOC:
        raise ValueError("Tệp này mở bằng ứng dụng của máy, không đọc được trên trang.")
    word = p.with_suffix(".docx")
    return {"ten": ten_tai_lieu(p, study), "tep": p.name, "noi_dung": p.read_text(encoding="utf-8", errors="replace"),
            "sua_luc": _gio(p), "word": duong_hien(goc, word) if word.is_file() else ""}


def duong_hien(goc: Path, p: Path) -> str:
    """Đường dẫn tương đối để trang gửi lại được. Luôn viết bằng «/», kể cả trên Windows: gói xác thực và sổ câu hỏi cũng ghi như vậy."""
    for nen in (goc / "medical-ebm-automation", goc):
        try:
            return p.resolve().relative_to(nen.resolve()).as_posix()
        except ValueError:
            continue
    return p.name


def _gio(p: Path) -> str:
    return datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat(timespec="minutes")


def ten_tai_lieu(p: Path, study: str = "") -> str:
    goc_ten = p.stem.removesuffix(f"_{study}") if study else p.stem
    return TEN_TAI_LIEU.get(goc_ten, p.stem.replace("_", " "))


def tai_lieu_cong(goc: Path, study: str, cong: str, dau_ra: List[str]) -> List[Dict[str, Any]]:
    """Tài liệu ĐANG CÓ của một cổng, mỗi tài liệu một dòng dù có cả bản Markdown lẫn Word. Bản lưu và tệp của máy không liệt kê."""
    thu_muc = goc / "medical-ebm-automation" / "exports" / study
    ten = [x.strip().replace("<mã>", study) for d in dau_ra for x in re.split(r"\s+hoặc\s+", d)] + [f"{t}_{study}.md" for t in THEM_O_CONG.get(cong, ())]
    stem = list(dict.fromkeys([Path(x).stem for x in ten if Path(x).suffix == ".md" and "/" not in x]
                              + sorted(p.stem for p in thu_muc.glob(f"{cong}_A*_{study}.md"))))
    ra = []
    for s in stem:
        md, khac = thu_muc / f"{s}.md", next((q for q in (thu_muc / f"{s}{d}" for d in (".docx", ".pdf")) if q.is_file()), None)
        if md.is_file() or khac:
            ra.append({"ten": ten_tai_lieu(Path(s), study), "sua_luc": _gio(md if md.is_file() else khac),
                       "doc": duong_hien(goc, md) if md.is_file() else "", "mo": duong_hien(goc, khac) if khac else ""})
    return ra


def mo_bang_may(p: Path) -> None:
    """Mở tệp hay thư mục bằng ứng dụng mặc định của máy."""
    try:
        if os.name == "nt":
            os.startfile(str(p))  # type: ignore[attr-defined]  # noqa: S606
            return
        r = subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(p)], capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        raise ValueError(f"Máy không mở được tệp này ({type(e).__name__}).") from e
    if r.returncode:
        raise ValueError("Máy không mở được tệp này.")


# ── Xác thực: chỉ mở cửa sổ, không xác thực thay ─────────────────────────────────────────────────────────────────────
def mo_xac_thuc(goc: Path, study: str) -> None:
    """Mở cửa sổ của nút «Xac Thuc Thong Qua» cho đúng một đề tài. Cửa sổ do hệ điều hành mở nên không thừa hưởng môi trường của phiên
    Claude, và chỉ nhận lời gõ của người ngồi ở máy; mọi chốt của nút giữ nguyên."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{1,120}", study):
        raise ValueError("Mã đề tài không hợp lệ.")
    nut = goc / (NUT + (".bat" if os.name == "nt" else ".command"))
    if not nut.is_file():
        raise ValueError(f"Không thấy nút «{NUT}» trong thư mục Claude AI.")
    if os.name == "nt":
        os.startfile(str(nut), arguments=f"--study {study}", cwd=str(goc))  # type: ignore[attr-defined,call-arg]  # noqa: S606
        return
    if sys.platform != "darwin":
        raise ValueError(f"Máy này không mở được cửa sổ xác thực từ bản đồ. Chạy tệp «{nut.name}».")
    # Finder không truyền được tham số cho tệp .command, nên mở qua một tệp tạm; tệp tự xoá ngay khi chạy
    thu_muc = Path(tempfile.mkdtemp(prefix="xac-thuc-"))
    tam = thu_muc / f"{NUT}.command"
    tam.write_text(f"#!/bin/bash\nrm -rf {shlex.quote(str(thu_muc))}\nexec /bin/bash {shlex.quote(str(nut))} --study {shlex.quote(study)}\n",
                   encoding="utf-8", newline="\n")
    tam.chmod(0o700)
    mo_bang_may(tam)


# ── Trả lời câu hỏi đang chờ ─────────────────────────────────────────────────────────────────────────────────────────
def hoi_nguoi(chu: str, cho: int = CHO_BAM) -> bool:
    """Hộp xác nhận của hệ điều hành. True chỉ khi có người bấm nút đồng ý; bấm huỷ, hết giờ, máy không có hộp ⇒ False."""
    try:
        if sys.platform == "darwin":
            ma = ("on run a", "tell current application to activate",
                  "display dialog (item 1 of a) with title (item 2 of a) buttons {item 3 of a, item 4 of a} default button 1 cancel button 1 "
                  "with icon caution giving up after (item 5 of a as integer)", "end run")
            r = subprocess.run(["osascript", *(x for d in ma for x in ("-e", d)), chu, "Bản đồ hệ nghiên cứu", KHONG, DONG_Y, str(cho)],
                               capture_output=True, text=True, encoding="utf-8", timeout=cho + 20)
            ra = unicodedata.normalize("NFC", r.stdout)
            return r.returncode == 0 and f"button returned:{DONG_Y}" in ra and "gave up:false" in ra
        if os.name == "nt":
            ps = ("Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.MessageBox]::Show($env:EBM_HOI, 'Ban do he nghien cuu', "
                  "'YesNo', 'Warning', 'Button2', 'DefaultDesktopOnly')")
            r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=cho, env={**os.environ, "EBM_HOI": f"{chu}\n\nYes: {DONG_Y}. No: {KHONG}."})
            return r.returncode == 0 and r.stdout.strip() == "Yes"
    except (OSError, subprocess.SubprocessError):
        pass
    return False


def ghi_tra_loi(goc: Path, study: str, tra_loi: Any, hoi: Optional[Callable[[str], bool]] = None) -> List[Dict[str, str]]:
    """Ghi câu trả lời của bác sĩ cho các câu đang chờ của MỘT đề tài (hoặc của hệ thống), sau khi có người bấm hộp xác nhận.

    `tra_loi`: danh sách {ma, loi, bam}; `bam` là bản gói mà trang đang hiện. Gói đổi trong lúc đọc ⇒ không ghi, đọc lại (NTD-12)."""
    tep = goc / "state" / QDC.TEN_SO
    try:
        cho = {m["ma"]: m for m in QDC.cua_de_tai(study or QDC.HE_THONG, tep)}
    except QDC.SoHong as e:
        raise ValueError(f"Sổ câu hỏi không đọc được ({e}). Chưa ghi gì.") from e
    if not isinstance(tra_loi, list) or not tra_loi:
        raise ValueError("Chưa có câu trả lời nào.")
    loi: Dict[str, str] = {}
    for x in tra_loi:
        ma, chu = (x.get("ma"), x.get("loi")) if isinstance(x, dict) else (None, None)
        if ma not in cho or ma in loi:
            raise ValueError("Có câu không còn chờ trả lời. Tải lại trang rồi trả lời lại.")
        if not isinstance(chu, str) or not 1 <= len(chu.strip()) <= TRAN_LOI:
            raise ValueError("Có câu trả lời đang trống hoặc quá dài.")
        if x.get("bam") != (QDC.bam_goi(cho[ma]["goi"], goc) or ""):
            raise ValueError("Gói căn cứ của câu này vừa đổi. Đọc lại rồi trả lời.")
        loi[ma] = chu.strip()
    hop = "\n\n".join(f"{i}. {cho[ma]['cau_hoi']}\nTrả lời: {chu}" for i, (ma, chu) in enumerate(loi.items(), 1))
    if len(hop) > TRAN_HOP:
        raise ValueError("Phần trả lời dài quá một hộp xác nhận. Trả lời từng câu một, hoặc viết gọn lại.")
    if not _MOT_HOP.acquire(blocking=False):
        raise ValueError("Đang có một hộp xác nhận chờ bấm trên màn hình máy này.")
    try:
        if not (hoi or hoi_nguoi)(f"Ghi lời này làm quyết định của bác sĩ?\n\n{hop}\n\nChỉ bấm «{DONG_Y}» nếu chính bác sĩ vừa trả lời trên bản đồ."):
            raise ValueError(f"Chưa ghi gì, vì hộp xác nhận chưa được bấm «{DONG_Y}».")
        muc = QDC.ghi_loi_bac_si(loi, NGUON, tep, goc)
    except QDC.SoHong as e:
        raise ValueError(f"Sổ câu hỏi không đọc được ({e}). Chưa ghi gì.") from e
    finally:
        _MOT_HOP.release()
    return [{k: str(m.get(k) or "") for k in ("ma", "cau_hoi", "goi", "lenh_ghi")} | {"loi": loi[m["ma"]]} for m in muc]


# ── Địa chỉ cố định ──────────────────────────────────────────────────────────────────────────────────────────────────
def o_dia_chi(cong: int, dau_hieu: str) -> str:
    """Cổng mạng này đang là gì: "trong" · "ban_do" (chính trang này, đang chạy sẵn) · "khac" (chương trình khác)."""
    k = http.client.HTTPConnection("127.0.0.1", cong, timeout=15)
    try:
        k.request("GET", "/")
        than = k.getresponse().read(4000).decode("utf-8", "replace")
        return "ban_do" if dau_hieu in than else "khac"
    except ConnectionRefusedError:
        return "trong"
    except (OSError, http.client.HTTPException):
        return "khac"
    finally:
        k.close()


def mo_may_chu(tao: Callable[[int], Any], cong: int, dau_hieu: str) -> Tuple[Optional[Any], str]:
    """(máy chủ, địa chỉ). Trang đang chạy sẵn ⇒ (None, địa chỉ cũ): chỉ việc mở lại. Cổng bị chương trình khác giữ ⇒ tự chọn cổng khác."""
    o = o_dia_chi(cong, dau_hieu) if cong else "trong"
    if o == "ban_do":
        return None, f"http://127.0.0.1:{cong}/"
    may = tao(0 if o == "khac" else cong)
    return may, f"http://127.0.0.1:{may.server_address[1]}/"
