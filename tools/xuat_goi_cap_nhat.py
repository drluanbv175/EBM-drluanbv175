#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Xuất ĐỒNG THỜI bộ bốn sản phẩm của một lần cập nhật chứng cứ.

Một lệnh duy nhất, từ file Dashboard đã dựng xong:

    Dashboard (.html)  →  ① Dashboard (đầu vào, kiểm liêm chính)
                          ② Bản đọc (.html)  — trang đọc ngay tại phòng khám
                          ③ Bản Word (.docx) — tài liệu lưu trữ đầy đủ
                          ④ Bản Word dạng HTML — để ĐỌC THẲNG trong khung chat

Cách dùng:
    python3 tools/xuat_goi_cap_nhat.py <dashboard>.html [--online] [--parts parts.json]

    --online   chạy cổng liêm chính có phân giải PMID/DOI thật TRƯỚC khi xuất.
               Chỉ khi cổng PASS thì bản Word mới được truyền cờ --verified —
               nếu không, tool docx tự hạ câu chữ thành "CẦN xác minh" thay vì
               khẳng định sai là đã xác minh.
               KHÔNG có --online thì cổng VẪN chạy ở chế độ ngoại tuyến (vá
               26/09/2026): mọi luật không cần mạng (khoá summary lạ, nguồn đã rút
               có trong sổ, apply trên na/low…) vẫn CHẶN XUẤT (mã 3); bản Word
               không bao giờ nhận --verified và tiêu đề ghi «CHƯA xác minh nguồn sống».

Mã thoát: 0 xuất xong · 1 xuất nhưng thiếu sản phẩm/cổng chưa kết luận do mạng hoặc
thiếu công cụ · 2 thiếu dashboard/công cụ bắt buộc hoặc bước ② hỏng · 3 CHẶN XUẤT bởi cổng
liêm chính, bởi chốt trình bày ①-ter (câu sai, câu trống — BH196) hoặc bởi chốt chữ viết tắt
nhiều nghĩa ①-quater (BH198).
    --json     in kết quả dạng JSON (đường dẫn các file) để tự động hoá.

Vì sao gộp thành một lệnh: các sản phẩm này phải sinh từ CÙNG một khối DATA và
cùng một thời điểm. Chạy rời rạc thì dễ xảy ra tình trạng bản Word hoặc bản đọc
tụt lại một phiên bản so với dashboard mà không ai nhận ra.

Vì sao có bước ④ (thêm 05/08/2026, theo yêu cầu của bác sĩ): `.docx` là tệp nén
nhị phân nên khung chat của Claude KHÔNG mở thẳng được — nó chỉ hiện thẻ tải về,
bác sĩ phải rời khung chat mới đọc được tài liệu đầy đủ. Bước này dựng thêm một
bản HTML tự chứa từ CHÍNH file `.docx` vừa sinh (không dựng lại từ dữ liệu, để
không có đường nào làm hai bản lệch nhau).

    GIỮ: toàn bộ chữ, bảng, đề mục, thứ tự.
    MẤT: màu nền ô của bản Word — huy hiệu mức chứng cứ/quyết định chỉ còn phần
         chữ. Bản `.docx` vẫn là bản lưu trữ chuẩn; trang này chỉ để ĐỌC NHANH.

Bước ④ cần `pandoc`. Nếu máy KHÔNG có pandoc thì bỏ qua bước này và báo rõ ra
màn hình, KHÔNG làm hỏng ba sản phẩm còn lại và KHÔNG đổi mã thoát — pandoc là
tiện ích đọc, không phải cổng chất lượng. (Đã kiểm 05/08/2026: Mac có pandoc
3.10; máy Windows chưa kiểm, nên nhánh thiếu pandoc phải chạy êm.)

Chạy được trên cả macOS lẫn Windows: gọi trình thông dịch bằng sys.executable
(Windows không có lệnh `python3`) và tự ép UTF-8 cho stdout (Windows mặc định
cp1252 sẽ chết khi in tiếng Việt).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path



ROOT = Path(__file__).resolve().parent.parent
DASH_TOOLS = ROOT / "EBM-Dashboards" / "tools"
BAN_DOC = ROOT / "tools" / "build_ban_doc_chung_cu.py"

_spec_bst = importlib.util.spec_from_file_location(
    "_bst_xgcn", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst = importlib.util.module_from_spec(_spec_bst)
_spec_bst.loader.exec_module(_bst)

# VÁ 08/09/2026 — trước đây VERIFY/DOCX chỉ tìm ở EBM-Dashboards/tools/, nơi
# doctrine-canonical nhưng KHÔNG BAO GIỜ tồn tại trên một checkout thuần git
# (worktree không lồng cây OneDrive, clone tươi, CI, phiên cloud). Lệnh «một
# cửa» này bị chặn ngay ở bước đầu dù các bản GIT-VENDOR của chính hai tool
# này (sync/skills/cap-nhat-chung-cu-y-khoa/tools/) chạy tốt trên máy đó —
# xem tools/ban_sao_tran.py::duong_cong_cu_pipeline(). Vẫn giữ mặc định cũ
# làm phương án lùi để không đổi hành vi trên máy thật đã có EBM-Dashboards/.
VERIFY = _bst.duong_cong_cu_pipeline("verify_dashboard.py", ROOT) or (DASH_TOOLS / "verify_dashboard.py")
DOCX = _bst.duong_cong_cu_pipeline("build_dashboard_docx.py", ROOT) or (DASH_TOOLS / "build_dashboard_docx.py")

# CSS nhúng thẳng vào file Python (KHÔNG tách ra file asset riêng) để bước ④ không
# tạo thêm một thứ phải đồng bộ tay giữa Mac và Windows.
HTML_STYLE = """<style>
 body{font-family:"Times New Roman",Times,serif;max-width:900px;margin:0 auto;
      padding:28px 22px;line-height:1.55;color:#111;background:#fff}
 h1{font-size:1.9rem;border-bottom:3px solid #0e7490;padding-bottom:.4rem}
 h2{font-size:1.35rem;margin-top:2rem;color:#0f172a;border-left:5px solid #0e7490;
    padding-left:.55rem}
 h3{font-size:1.1rem;margin-top:1.4rem}
 table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.95rem}
 td,th{border:1px solid #cbd5e1;padding:7px 9px;vertical-align:top}
 tr:first-child td{background:#f1f5f9;font-weight:700}
 blockquote{border-left:4px solid #ca8a04;background:#fffbeb;margin:1rem 0;padding:.6rem 1rem}
 .hz-note{border:1px solid #fcd34d;background:#fffbeb;border-radius:8px;
          padding:.7rem .9rem;margin:0 0 1.4rem;font-size:.92rem;line-height:1.5}
 @media (max-width:700px){body{padding:16px 12px}table{font-size:.85rem}}
</style>"""

# Cảnh báo đặt NGAY ĐẦU trang: người đọc phải biết bản này mất màu, tránh hiểu nhầm
# là đã xem đủ như bản Word.
HTML_BANNER = """<div class="hz-note">
 <strong>Bản HTML sinh tự động từ file Word cùng tên.</strong> Giữ đủ chữ, bảng và
 đề mục; nhưng <strong>mất màu nền ô</strong> — huy hiệu mức chứng cứ và quyết định
 chỉ còn phần chữ. Cần bản có màu: mở file <code>.docx</code> hoặc dashboard.
</div>"""

# Banner cho NHÁNH DỰ PHÒNG (dựng bằng python-docx, không qua pandoc): nhánh này
# đọc màu từ chính .docx nên màu nền ô CÒN NGUYÊN — không được dùng lại câu cảnh
# báo "mất màu" ở trên, vì nói sai với người đọc.
HTML_BANNER_GIU_MAU = """<div class="hz-note">
 <strong>Bản HTML sinh tự động từ file Word cùng tên.</strong> Giữ đủ chữ, bảng,
 đề mục và <strong>màu nền ô</strong> (huy hiệu mức chứng cứ · quyết định).
 Không tái tạo ảnh nhúng và đánh số tự động của Word — bản <code>.docx</code> vẫn
 là bản lưu trữ chuẩn.
</div>"""


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


# Trần giây cho ⑦ (vá 15/10/2026, W1): ⑦ nối gom (≤ 900 s) + đọc sâu (≤ 900 s) + dò đường đọc online (≤ 900 s,
# `toan_van_theo_chu_de.TRAN_GIAY_DUONG_DOC`) + biên. Không trần thì một lượt mạng chậm kéo cả bộ năm quá ngân sách B4 của
# `ops/orchestrator.py` (B4 = 3600 cũ cho ①–⑥ + trần này) và orchestrator đọc thành «timeout», dừng cả lô.
TIMEOUT_TOAN_VAN = 3000


def run(cmd: list, cwd: Path | None = None, timeout: int | None = None) -> tuple[int, str]:
    """Chạy một tool con, trả về (mã thoát, đầu ra gộp). Quá `timeout` ⇒ (-9, lời báo) — người gọi tự quyết đi tiếp hay dừng."""
    try:
        proc = subprocess.run(
            [str(c) for c in cmd], cwd=str(cwd) if cwd else None,
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return -9, f"QUÁ {timeout} giây — dừng công cụ con"
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def _dang_kiem_thu() -> bool:
    """Đang chạy dưới pytest ⇒ ⑦ ⑧ không chạm mạng/EndNote thật. Tách hàm để test thay được (gọi ⑦ ⑧ với run() giả)."""
    return bool(os.environ.get("PYTEST_CURRENT_TEST"))


def kho_canh_dashboard(dash: Path) -> Path:
    """Kho toàn văn CẠNH dashboard — đúng kho cổng liêm chính (BH161) đọc (TT-07, 15/10/2026). Trước đây ⑦ ⑧ để công cụ con tự
    đoán kho (REPO/EBM-Dashboards cố định) ⇒ chạy từ worktree/bố cục anh em, ba nơi (⑦ · ⑧ · cổng) nhìn ba kho khác nhau."""
    return dash.parent / "toan_van_oa"


def buoc_dau_kiem_rut_bai(py: str, dash: Path, result: dict) -> int | None:
    """⓪ Ghi dấu kiểm rút bài cho nguồn của bảng TRƯỚC cổng ① (25/12/2026). Best-effort: không đổi mã thoát — người chặn là cổng.

    Cổng `--online` tra PubMed trực tiếp nhưng không ghi sổ, nên bảng mới xuất xong mà hồ sơ Obsidian vẫn ghi «Chưa kiểm»
    (đo 25/12/2026: 364 nguồn). Đặt trước cổng để một bài vừa bị rút, chỉ nền Retraction Watch thấy, cũng kịp vào sổ và bị
    cổng chặn ngay ở lượt này. Trả mã của công cụ con (None nếu không chạy)."""
    SO_NGUON = ROOT / "tools" / "so_xac_minh_nguon.py"
    if not SO_NGUON.exists():
        print("⓪ Dấu kiểm rút bài… ⚪ bỏ qua: thiếu tools/so_xac_minh_nguon.py")
        return None
    if _dang_kiem_thu():
        return None
    print("⓪ Dấu kiểm rút bài của từng nguồn (ghi vào sổ)…")
    rc, out = run([py, str(SO_NGUON), "--kiem-rut-bang", str(dash)], timeout=600)
    result["dau_kiem_rut_bai_ma"] = rc
    dong = [d for d in out.splitlines() if d.strip()]
    chinh = [d for d in dong if d.startswith("Dấu kiểm rút bài:") or d.lstrip().startswith(("🔴", "🟠", "⚪ Chưa kiểm"))]
    if not any(d.startswith("Dấu kiểm rút bài:") for d in chinh):
        print(f"   ⚪ KHÔNG ĐO ĐƯỢC (mã {rc}): " + (dong or ["không có đầu ra"])[-1][:160])
    for d in chinh:
        print("   " + d.strip())
    return rc


def buoc_toan_van(py: str, dash: Path, result: dict, khong_endnote: bool = False) -> int | None:
    """⑦ TOÀN VĂN MỌI TRÍCH DẪN + phiếu xác thực. Best-effort: không đổi rc_final. Trả mã của công cụ (None nếu không chạy).

    `result["toan_van"]` CHỈ ghi khi công cụ trả 0 VÀ đã lập phiếu xác thực (có trích dẫn thật) — TT-06: trước đây mã 0 của một lượt
    «Không có PMID nào» (đầu vào vắng bị bỏ lặng lẽ) cũng được ghi như đã xong. Mọi dòng «⚠»/«⚪» của công cụ con được in lại (W6).

    `khong_endnote`: ⑦ KHÔNG chỉ đọc — bước gom con gắn PDF mới vào EndNote đang mở. Cờ phải đi xuống tận đó (25/12/2026: ba PDF bị
    gắn trong một lượt `--khong-endnote` vì cờ chỉ chặn ⑧)."""
    TV = ROOT / "tools" / "toan_van_theo_chu_de.py"
    if not TV.exists():
        print("   ⚠ Bỏ qua: thiếu tools/toan_van_theo_chu_de.py")
        result["toan_van_ly_do"] = "thiếu tools/toan_van_theo_chu_de.py"
        return None
    bd = result.get("ban_doc") or ""
    bc_tv = (Path(bd).with_name(Path(bd).name.replace("_ban-doc.html", "_toan-van.md")) if bd.endswith("_ban-doc.html")
             else dash.parent / "derivatives" / f"{dash.stem}_toan-van.md")
    rc, out = run([py, str(TV), "--dashboard", str(dash), "--moi-trich-dan", "--kho", str(kho_canh_dashboard(dash)),
                   "--bao-cao", str(bc_tv), *(["--khong-endnote"] if khong_endnote else [])], timeout=TIMEOUT_TOAN_VAN)
    co_phieu = False
    canh_bao: list[str] = []
    for dong in out.splitlines():
        d = dong.strip()
        if not d:
            continue
        if d.startswith("PHIẾU"):
            co_phieu = True
        if d.startswith(("⚠", "⚪")):
            canh_bao.append(d)
        if d.startswith(("PHIẾU", "→", "⚠", "⚪")):
            print("   " + d)
    if canh_bao:
        result["toan_van_canh_bao"] = canh_bao
    if rc == 0 and co_phieu:
        result["toan_van"] = str(bc_tv)
    elif rc == 0:
        result["toan_van_ly_do"] = "không có trích dẫn nào có PMID/DOI để xét"
        print("   ⚪ " + result["toan_van_ly_do"])
    elif rc == -9:
        result["toan_van_ly_do"] = f"quá {TIMEOUT_TOAN_VAN} giây — chạy lại khi mạng ổn"
        print(f"   ⚠ Toàn văn QUÁ {TIMEOUT_TOAN_VAN} giây — bỏ qua, chạy lại sau (không chặn 5 sản phẩm trên).")
    else:
        result["toan_van_ly_do"] = (out.strip().splitlines() or ["không rõ"])[-1][:160]
        print("   ⚠ Toàn văn chưa chạy xong (không chặn 5 sản phẩm trên): " + result["toan_van_ly_do"])
    return rc


def lenh_endnote(py: str, dash: Path, verified: bool) -> list[str]:
    """Lệnh ⑧. Cổng liêm chính KHÔNG PASS sống (chạy ngoại tuyến · rc_loi do mạng) ⇒ thêm `--chua-xac-minh` (W10, 15/10/2026):
    khối «EBM · ĐỌC NHANH» không được ghi «chép từ dashboard đã qua cổng» khi bản Word cùng bộ năm nói «CHƯA xác minh nguồn sống».
    Công cụ chưa nhận cờ ⇒ argparse từ chối, ⑧ báo ⚠ và KHÔNG nạp (an toàn — không ghi khẳng định sai).
    `--kem-tong-hop` (bác sĩ yêu cầu 29/10/2026): nhóm của chủ đề có thêm MỘT bản ghi tự tạo «★ TÓM TẮT THỰC HÀNH» chép từ
    dashboard (`tools/trich_dan_tong_hop_chu_de.py`) — chạy SAU ③⑤ nên đính được PDF tài liệu chi tiết vừa xuất."""
    cmd = [py, str(ROOT / "tools" / "nap_endnote_chu_de.py"), "--file", str(dash), "--ap-dung", "--im-khi-chua-cau-hinh",
           "--kho-toan-van", str(kho_canh_dashboard(dash)), "--kem-tong-hop"]
    if not verified:
        cmd.append("--chua-xac-minh")
    return cmd


def lenh_in_pdf(py: str, dash: Path) -> list[str]:
    """Lệnh in toàn văn XML/HTML đã đọc trong kho thành PDF (18/10/2026) — chạy NGAY TRƯỚC ⑧ để EndNote có tệp gắn cho bài mà
    kho chỉ có XML JATS/HTML (đo 18/10: 320/873 bản ghi EndNote trống vì lý do này)."""
    return [py, str(ROOT / "tools" / "in_pdf_toan_van_kho.py"), "--kho", str(kho_canh_dashboard(dash)), "--file", str(dash),
            "--ap-dung"]


def buoc_endnote(py: str, dash: Path, verified: bool) -> int | None:
    """⑧ EndNote — best-effort như ⑤ ⑥, không đổi rc_final. Trả mã của công cụ (None nếu thiếu công cụ)."""
    NAP_EN = ROOT / "tools" / "nap_endnote_chu_de.py"
    if not NAP_EN.exists():
        print("   ⚠ Bỏ qua: thiếu tools/nap_endnote_chu_de.py")
        return None
    if (ROOT / "tools" / "in_pdf_toan_van_kho.py").exists():
        rc_in, out_in = run(lenh_in_pdf(py, dash))
        for dong in out_in.splitlines():
            if dong.strip().startswith(("In toàn văn", "✓", "⚠", "⚪")):
                print("   " + dong.strip())
        if rc_in not in (0, 1):
            print("   ⚠ Chưa in được toàn văn kho thành PDF (không chặn ⑧).")
    if not verified:
        print("   ⓘ Cổng CHƯA xác minh nguồn sống ⇒ nạp kèm --chua-xac-minh (khối đọc nhanh không ghi «đã qua cổng»).")
    rc, out = run(lenh_endnote(py, dash, verified))
    for dong in out.splitlines():
        if dong.strip():
            print("   " + dong.strip())
    if rc not in (0, 1):
        print("   ⚠ EndNote chưa nạp được (không chặn 5 sản phẩm trên).")
    return rc


# Trần giây cho ⑨: mỗi mục hàng chờ tra rút bài qua mạng (lỗi mạng ⇒ thử lại tới ≈ 45 giây/mục).
TRAN_GIAY_TOM_TAT_WORD = 1800


def lenh_tom_tat_word(py: str, dash: Path) -> list[str]:
    """Lệnh ⑨: hàng chờ tóm tắt Word cho trích dẫn MỚI có PDF của chủ đề này, dựng sẵn gói đọc (tra rút bài)."""
    return [py, str(ROOT / "tools" / "tom_tat_chung_cu_word.py"), "hang-cho", "--dashboard", str(dash), "--chuan-bi"]


def buoc_tom_tat_word(py: str, dash: Path) -> int | None:
    """⑨ TÓM TẮT CHỨNG CỨ WORD cho trích dẫn MỚI có PDF (bác sĩ 19/10/2026: «xây dựng cho những chứng cứ sau này, còn hiện
    tại hãy để nguyên»). Bản ghi thuộc mốc «để nguyên» không bao giờ vào hàng chờ. Python chỉ LIỆT KÊ + dựng gói đọc; việc
    đọc toàn văn, kiểm chéo độc lập và dựng Word là của phiên Claude (skill cap-nhat-chung-cu-y-khoa, bước ⑨). Best-effort
    như ⑧: không đổi rc_final."""
    if not (ROOT / "tools" / "tom_tat_chung_cu_word.py").exists():
        print("   ⚠ Bỏ qua: thiếu tools/tom_tat_chung_cu_word.py")
        return None
    rc, out = run(lenh_tom_tat_word(py, dash), timeout=TRAN_GIAY_TOM_TAT_WORD)
    for dong in out.splitlines():
        if dong.strip() and "| INFO" not in dong and "| WARNING" not in dong:
            print("   " + dong.rstrip())
    if rc not in (0, 2):
        print("   ⚠ Chưa lập được hàng chờ tóm tắt Word (không chặn 5 sản phẩm trên).")
    return rc


def ghi_sidecar_hash_data(dash: Path, word_path: str) -> None:
    """VÁ 25/08/2026 (BH76) — ghi sidecar `<tên>.data-sha256` cạnh bản Word, chứa
    SHA256 của khối `const DATA` trong dashboard TẠI THỜI ĐIỂM xuất.

    Vì sao cần: `tu_de_xuat_viec.py` từng đo độ tươi phái sinh bằng MTIME của
    file (docx cũ hơn html ⇒ "lỗi thời"). Một lần reskin THUẦN VỎ CSS/HTML (Sprint
    9, task 9.2 — đã xác nhận `DATA` byte-for-byte không đổi trên 66/67 dashboard)
    bump mtime của MỌI dashboard đã reskin, khiến CẢ 66 bản bị báo "lỗi thời" dù
    nội dung khoa học không đổi một ký tự — đẩy bác sĩ vào việc xuất lại 66 lần
    (mỗi lần gọi PubMed thật) cho một thay đổi thuần trình bày.

    Sidecar này cho phép so CONTENT thay vì MTIME: `tu_de_xuat_viec.py` chỉ báo
    "lỗi thời" khi hash hiện tại của DATA KHÁC hash lúc xuất — sống sót qua mọi
    thao tác không đụng DATA (reskin, đổi khoảng trắng ngoài DATA...). Không có
    sidecar (dashboard chưa từng xuất qua cơ chế này) thì cảm biến lùi về heuristic
    mtime cũ, không thay đổi hành vi cho dashboard cũ.

    Lỗi khi ghi sidecar KHÔNG được làm hỏng lượt xuất chính — đây là tiện ích tối
    ưu cho một cảm biến khác, không phải một trong bộ năm sản phẩm đã hứa."""
    try:
        sys.path.insert(0, str(VERIFY.parent))
        import verify_dashboard as vd  # noqa: E402 — cần sys.path.insert trước
        html = dash.read_text(encoding="utf-8", errors="replace")
        data_block = vd.extract_data_block(html)
        if not data_block:
            return
        h = hashlib.sha256(data_block.encode("utf-8")).hexdigest()
        Path(word_path).with_suffix(".data-sha256").write_text(h + "\n", encoding="utf-8")
    except (OSError, ImportError, UnicodeDecodeError):
        pass


def doc_tieu_de(dash: Path) -> str:
    """Lấy câu hỏi lâm sàng trong khối DATA để làm <title> cho trang HTML.

    Chấp nhận CẢ nháy đơn LẪN nháy kép vì hai template EW/DA dùng quy ước khác
    nhau (đúng cái bẫy đã làm vỡ parser của build_dashboard_docx.py hồi 18/07).
    Không đọc được thì lùi về tên file — đây chỉ là nhãn hiển thị, không được
    phép làm hỏng cả bước.
    """
    try:
        text = dash.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return dash.stem
    m = re.search(r"question\s*:\s*(['\"])(.*?)\1", text, re.S)
    if m and m.group(2).strip():
        return m.group(2).strip()
    return dash.stem


def _nap_tbc():
    """Nguồn chuẩn trình bày TOÀN HỆ `trinh_bay_chuan.py` (cùng cách tìm với `build_ban_doc_chung_cu._nap_tbc`): cùng thư mục
    trước, rồi `sync/skills/cap-nhat-chung-cu-y-khoa/tools/` của các thư mục cha. Thiếu ⇒ ImportError (fail-closed)."""
    if "trinh_bay_chuan_xuat_goi" in sys.modules:
        return sys.modules["trinh_bay_chuan_xuat_goi"]
    here = Path(__file__).resolve().parent
    for duong in [here / "trinh_bay_chuan.py"] + [cha / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "trinh_bay_chuan.py"
                                                  for cha in here.parents]:
        if duong.is_file():
            spec = importlib.util.spec_from_file_location("trinh_bay_chuan_xuat_goi", str(duong))
            m = importlib.util.module_from_spec(spec)
            sys.modules["trinh_bay_chuan_xuat_goi"] = m
            spec.loader.exec_module(m)
            return m
    raise ImportError("thiếu nguồn chuẩn trình bày trinh_bay_chuan.py")


def xuat_ban_word_html(docx_path: Path, dash: Path) -> tuple[Path | None, str]:
    """Dựng bản HTML tự chứa TỪ file .docx vừa sinh, để đọc thẳng trong khung chat.

    Trả về (đường dẫn hoặc None, lý do khi không sinh được).

    CỬA RA HTML (06/12/2026): bản pandoc/dự phòng ghi xong PHẢI đi qua `TBC.chuan_hoa_html` rồi mới trả. Trước đó tiêu đề trang lấy
    nguyên văn `question` của DATA (`doc_tieu_de`) hiện thành chữ ở đầu trang — «THEO DÕI AN TOÀN», «MỚI», «cập nhật 2026-10-13» —
    nên 24 bản Word dạng HTML lệch chuẩn trong khi bản Word cùng tên đạt; PDF giữ màu dựng từ HTML này nên lệch theo.
    """
    out = docx_path.with_suffix(".html")

    def qua_cua_ra() -> tuple[Path | None, str]:
        try:
            TBC = _nap_tbc()
            out.write_text(TBC.chuan_hoa_html(out.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        except Exception as e:  # noqa: BLE001 — không qua được cửa ra ⇒ không phát hành bản lệch chuẩn
            return None, f"không đưa được bản HTML qua cửa ra chuẩn trình bày ({e})"
        return out, ""
    pandoc = shutil.which("pandoc")
    if not pandoc:
        # NHÁNH DỰ PHÒNG (12/08/2026): máy không có pandoc — trước đây bỏ luôn cả
        # bước ④ VÀ bước ⑤, khiến Windows chỉ ra 3/5 sản phẩm trong khi Mac ra đủ
        # 5 từ cùng một dashboard. Dựng thẳng bằng python-docx (có sẵn trong venv).
        # Nhánh này còn GIỮ ĐƯỢC màu nền ô — thứ pandoc bỏ mất — nên không kèm
        # cảnh báo "mất màu".
        try:
            sys.path.insert(0, str(ROOT / "tools"))
            from docx_sang_html_khong_pandoc import dung_html_tu_docx

            dung_html_tu_docx(docx_path, out, tieu_de=doc_tieu_de(dash),
                              style=HTML_STYLE, banner=HTML_BANNER_GIU_MAU)
            return qua_cua_ra()
        except Exception as e:  # noqa: BLE001 — bước đọc, không phải cổng chất lượng
            return None, (f"không có pandoc và nhánh dự phòng cũng lỗi ({e}); "
                          "ba sản phẩm kia KHÔNG bị ảnh hưởng")
    with tempfile.TemporaryDirectory() as tmp:
        style = Path(tmp) / "style.html"
        banner = Path(tmp) / "banner.html"
        style.write_text(HTML_STYLE, encoding="utf-8")
        banner.write_text(HTML_BANNER, encoding="utf-8")
        base = [pandoc, "-f", "docx", "-t", "html5", "--standalone",
                "--include-in-header", str(style),
                "--include-before-body", str(banner),
                "--metadata", f"title={doc_tieu_de(dash)}",
                str(docx_path), "-o", str(out)]
        # --embed-resources là cờ của pandoc ≥ 2.19; bản cũ hơn dùng --self-contained.
        # Thử cờ mới trước, lỗi thì lùi về cờ cũ (máy Windows chưa rõ phiên bản).
        for co_nhung in ("--embed-resources", "--self-contained"):
            rc, msg = run(base[:1] + [co_nhung] + base[1:])
            if rc == 0 and out.exists():
                return qua_cua_ra()
            loi = msg.strip()
        return None, f"pandoc lỗi: {loi.splitlines()[-1] if loi else 'không rõ'}"


KHOI_BO_NAM = (("Dashboard     ", "dashboard"), ("Bản đọc       ", "ban_doc"),
               ("Bản Word      ", "word"), ("Word dạng HTML", "word_html"),
               ("PDF giữ màu   ", "pdf"))


def tom_tat_bo_nam(result: dict) -> str:
    """Dòng tiêu đề tổng kết — PHẢI nói đúng số sản phẩm THẬT SỰ sinh được.

    VÌ SAO CÓ (vá 13/08/2026): bản cũ in "── Bộ năm đã sẵn sàng ──" VÔ ĐIỀU KIỆN, kể
    cả khi chỉ sinh được 3/5. Ca thật cùng ngày: `AnToanThuoc_EMA_PRAC_20260614` hỏng
    ở bước ③ (chuỗi nối kiểu JS làm chết bộ dựng Word) nên mất cả ④ lẫn ⑤ — mà dòng
    tiêu đề vẫn tuyên bố "đã sẵn sàng". Người đọc lướt sẽ tin gói đã đủ và đem bản
    Word cũ đi dùng.

    Cùng họ với BH14/BH15/BH16: hệ NÓI SAI với bác sĩ mà không sai một phép tính nào.

    VÁ 26/09/2026 (#11): đủ 5 sản phẩm mà cổng liêm chính KHÔNG PASS sống (chạy
    ngoại tuyến, lỗi mạng, thiếu công cụ…) thì KHÔNG được nói «đã sẵn sàng» — tiêu
    đề mang hậu tố «CHƯA xác minh nguồn sống». Vắng khoá `cong_liem_chinh` cũng coi
    là chưa xác minh (thiếu dữ kiện ⇒ không tuyên bố xanh).
    """
    co = [nhan.strip() for nhan, key in KHOI_BO_NAM if result.get(key)]
    thieu = [nhan.strip() for nhan, key in KHOI_BO_NAM if not result.get(key)]
    cong = result.get("cong_liem_chinh")
    hau_to = "" if cong == "PASS" else f" — CHƯA xác minh nguồn sống (cổng: {cong or 'không rõ'})"
    if thieu:
        return f"── Bộ năm: {len(co)}/5 — THIẾU {', '.join(thieu)}{hau_to} ──"
    if hau_to:
        return f"── Bộ năm: 5/5{hau_to} ──"
    return "── Bộ năm đã sẵn sàng (5/5) ──"


# ── ① Cổng liêm chính — MỘT hàm cho CẢ hai chế độ (vá 26/09/2026, #11) ──────────
# Nhãn cổng khi chỉ chạy được phần NGOẠI TUYẾN (không phân giải PMID/DOI sống).
NHAN_CONG_NGOAI_TUYEN = "NGOẠI TUYẾN — chưa phân giải PMID/DOI sống"


def loc_dong_kiem_chu_de(out: str) -> list[str]:
    """Lọc các dòng kết quả KIỂM CHỦ ĐỀ trong đầu ra cổng liêm chính.

    Gồm cả bốn nhánh của `verify_dashboard.py` (§6 `--check-topic`): «đều khớp», «NGHI … LẠC CHỦ ĐỀ»,
    «KHÔNG CHẮC», «BỎ QUA/lỗi/Không chạy được». Trả về dòng đã bỏ khoảng trắng đầu, giữ nguyên chữ."""
    dau_hieu = ("Kiểm chủ đề", "LẠC CHỦ ĐỀ", "kiểm chủ đề")
    return [ln.strip() for ln in out.splitlines() if any(d in ln for d in dau_hieu)]


# Chính sách gọi Claude API tự động (bác sĩ 22/11/2026: «gọi Claude API khi tôi duyệt»).
TEP_CHINH_SACH_API = ROOT / "sync" / "api-khi-can.json"


def chinh_sach_cho_kiem_chu_de(tep: Path | None = None) -> bool:
    """`tu_chay.chu_de` của `sync/api-khi-can.json` có đúng là True không.

    Tệp vắng, hỏng, thiếu khoá hay sai kiểu ⇒ False (coi như TẮT — fail-closed, đúng lệ
    `kiem_ngu_nghia_api.bat_trong_chinh_sach`). Không bao giờ ném lỗi."""
    try:
        d = json.loads(Path(tep or TEP_CHINH_SACH_API).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    tc = d.get("tu_chay") if isinstance(d, dict) else None
    return isinstance(tc, dict) and tc.get("chu_de") is True


def quyet_kiem_chu_de(co_online: bool, khong_api: bool = False, duyet_api: str | None = None,
                      tep_chinh_sach: Path | None = None) -> tuple[bool, str]:
    """Có được gọi `--check-topic` (Claude API, TÍNH PHÍ) trong lượt bộ năm này không — kèm lý do.

    VÌ SAO (14/12/2026): từ 17/11 bộ năm `--online` LUÔN truyền `--check-topic`, nên mỗi lần xuất gói là
    một lượt gọi API trả phí — kể cả sau khi bác sĩ đặt chính sách `tu_chay.chu_de = false` ngày 22/11
    («gọi Claude API khi tôi duyệt») và cả khi có `--khong-api`. Chính sách đó chỉ được `api_khi_can.py`
    tôn trọng; bộ năm đi vòng qua nó. Thứ tự: ngoại tuyến ⇒ không; `--khong-api` ⇒ không; có lời duyệt
    trong chat (`--duyet-api`) ⇒ có; chính sách `tu_chay.chu_de = true` ⇒ có; còn lại ⇒ không."""
    if not co_online:
        return False, "ngoại tuyến"
    if khong_api:
        return False, "--khong-api"
    if duyet_api is not None:
        return True, "có lời duyệt của bác sĩ (--duyet-api)"
    if chinh_sach_cho_kiem_chu_de(tep_chinh_sach):
        return True, "chính sách tu_chay.chu_de = true"
    return False, ("chính sách sync/api-khi-can.json → tu_chay.chu_de không bật và lượt này chưa có lời duyệt "
                   "của bác sĩ (--duyet-api)")


def _chay_cong(py: str, dash: Path, co_online: bool, result: dict,
               kiem_chu_de: bool | None = None, ly_do_kiem_chu_de: str = "") -> tuple[int | None, bool, int]:
    """Chạy cổng liêm chính (verify_dashboard.py thường, rồi --strict-sources).

    Trả về (ma_chan, verified, rc_loi):
      · ma_chan = 3 ⇒ CHẶN XUẤT (người gọi trả 3 ngay, không chạy ②③④⑤); None ⇒ đi tiếp.
      · verified = True CHỈ khi chạy --online VÀ lượt thường PASS.
      · rc_loi = 1 ⇒ người gọi đặt rc_final = 1 (thiếu công cụ, hoặc lỗi do máy/mạng).

    VÌ SAO GỘP THÀNH MỘT HÀM (vá 26/09/2026, phát hiện #11): bản cũ bọc TOÀN BỘ cổng
    trong `if a.online:`. Chạy không có `--online` (quên cờ, máy mất mạng) thì KHÔNG
    luật nào chạy — kể cả những luật KHÔNG cần mạng: khoá summary lạ (BH61), nguồn đã
    rút có trong sổ, `decision='apply'` trên gradeLevel na/low (strict_source_checks)
    — rồi vẫn in «Bộ năm đã sẵn sàng (5/5)», mã thoát 0. Tuyến ops/orchestrator B2 thì
    LUÔN chạy --strict-sources cả ngoại tuyến (BH96) ⇒ hai tuyến xuất bản lệch nhau.
    Nay hai chế độ dùng CHUNG đúng một logic, chỉ khác cờ `--online` truyền xuống, nên
    không thể trôi lệch nhau lần nữa. Luật ngoại tuyến là TẬP CON của luật --online
    (đã chặn sẵn) ⇒ không gói nào qua tuyến doctrine bị chặn thêm.

    KHÔNG dùng mã 2 cho «chạy ngoại tuyến»: `ops/orchestrator.py::phan_loai` đọc B4
    rc=2 là «thiếu công cụ/đường dẫn» ⇒ chẩn đoán sai.
    """
    if not VERIFY.exists():
        print("✗ Thiếu verify_dashboard.py — bỏ qua cổng liêm chính", file=sys.stderr)
        result["cong_liem_chinh"] = "THIẾU TOOL"
        return None, False, 1

    # --check-topic đi KÈM --online (17/11/2026): cổng kỹ thuật không bắt được item LẠC CHỦ ĐỀ
    # (dashboard Tim mạch từng lọt 8/20 mục sản/nhi/hô hấp/thận — chỉ đọc tay mới thấy). Cờ này
    # từng để «opt-in» nên dây chuyền hằng ngày KHÔNG BAO GIỜ truyền ⇒ công cụ coi như không tồn
    # tại (doctrine §6.4). Chỉ CẢNH BÁO, không vào `errors` nên không đổi mã thoát; thiếu khoá API
    # thì in rõ «BỎ QUA — thiếu ANTHROPIC_API_KEY» thay vì im lặng. Ngoại tuyến KHÔNG gọi (cần mạng).
    # VÁ 14/12/2026 — `--check-topic` gọi Claude API TÍNH PHÍ ⇒ chỉ khi `quyet_kiem_chu_de` cho phép (chính sách
    # `tu_chay.chu_de` hoặc lời duyệt trong chat). Người gọi không nói gì ⇒ tự quyết theo chính sách (fail-closed).
    if kiem_chu_de is None:
        kiem_chu_de, ly_do_kiem_chu_de = quyet_kiem_chu_de(co_online)
    co = (["--online"] + (["--check-topic"] if kiem_chu_de else [])) if co_online else []
    if co_online:
        print("① Cổng liêm chính (--online)…")
    else:
        print("① Cổng liêm chính NGOẠI TUYẾN (không có --online — chạy mọi luật không cần"
              " mạng; KHÔNG phân giải PMID/DOI sống, bản Word sẽ ghi 'CẦN xác minh')…")
    # cwd = thư mục cha của chính bản VERIFY đang dùng — đúng cả khi đó là
    # EBM-Dashboards (máy thật) lẫn sync/skills/cap-nhat-chung-cu-y-khoa
    # (bản vendor qua git, dùng trên checkout thuần git — xem duong_cong_cu_pipeline()).
    rc, out = run([py, VERIFY, dash] + co, cwd=VERIFY.parent.parent)
    tail = [ln for ln in out.splitlines() if ln.strip()][-1:] or [""]
    print("   " + tail[0].strip())
    # VÁ 12/12/2026 — KẾT QUẢ KIỂM CHỦ ĐỀ KHÔNG ĐƯỢC NUỐT. Bộ năm chỉ in DÒNG CUỐI của cổng
    # («PASS — 0 lỗi cứng, N cảnh báo»), nên cảnh báo «N item KHÔNG CHẮC/LẠC CHỦ ĐỀ» — kết quả
    # của một lượt gọi API trả phí — biến mất khỏi mọi đầu ra; sổ kiểm chủ đề chỉ giữ số đếm, không
    # giữ mã mục ⇒ muốn biết mục nào phải trả tiền gọi lại. Ca thật: mạch vành 20261212 có 1 mục
    # «không chắc» mà bộ năm chỉ báo «PASS». Nay in nguyên các dòng đó và đưa vào `result`.
    dong_chu_de = loc_dong_kiem_chu_de(out)
    for ln in dong_chu_de:
        print("   " + ln)
    if co_online and kiem_chu_de:
        result["kiem_chu_de"] = dong_chu_de or ["(cổng không in dòng kiểm chủ đề nào)"]
    elif co_online:
        dong_bo = (f"⚪ Kiểm chủ đề (--check-topic, Claude API tính phí): CHƯA CHẠY — {ly_do_kiem_chu_de or 'không được phép'}."
                   " KHÔNG phải «đều khớp». Bác sĩ duyệt thì chạy lại bộ năm với --duyet-api \"<nguyên văn lời duyệt>\","
                   " hoặc: python3 tools/api_khi_can.py --chay --chi chu_de --duyet \"<nguyên văn lời duyệt>\"")
        print("   " + dong_bo)
        result["kiem_chu_de"] = [dong_bo]
    verified = False
    rc_loi = 0
    if rc == 0:
        if co_online:
            verified = True
            result["cong_liem_chinh"] = "PASS"
        else:
            # Qua được phần ngoại tuyến KHÔNG có nghĩa là nguồn đã được xác minh.
            result["cong_liem_chinh"] = NHAN_CONG_NGOAI_TUYEN
    elif rc == 2:
        # VÁ 2026-09-04 (Workflow đối kháng đa-agent, CRITICAL) — trước đây MỌI
        # rc != 0 (kể cả rc=1) chỉ hạ câu chữ rồi vẫn chạy tiếp ②③④⑤, nên một lỗi
        # NỘI DUNG THẬT — vd kiem_khoa_summary() bắt khoá `notDo` thay vì `dontDo`
        # (BH61, xoá mất cả panel "Không nên/giới hạn" của MỌI sản phẩm phái sinh),
        # hay kiem_nguon_da_rut() bắt một trích dẫn ĐÃ BỊ RÚT — vẫn cho ra đủ bản
        # đọc/Word/PDF kèm dòng "── Bộ năm đã sẵn sàng ──" như không có gì xảy ra.
        # verify_dashboard.py TỰ phân biệt rc=1 (≥1 lỗi cứng KHÔNG do mạng — nội
        # dung/an toàn/cấu trúc dữ liệu thật sự sai) với rc=2 (TOÀN BỘ lỗi cứng là
        # do MÁY/MẠNG — xem _canh_bao_loi_mang/report() trong chính file đó); dùng
        # lại đúng ranh giới đã có thay vì tự đặt luật mới. rc=2 vẫn xuất như cũ
        # (đây KHÔNG phải kết luận về nguồn — chạy lại khi mạng ổn).
        result["cong_liem_chinh"] = "CHƯA XÁC MINH ĐƯỢC (mạng)"
        rc_loi = 1
        print("   ⚠ Cổng CHƯA xác minh được do MÁY/MẠNG (không phải lỗi nguồn) —"
              " vẫn xuất file nhưng bản Word sẽ KHÔNG khẳng định 'đã xác minh'.")
    else:
        # rc=1: ≥1 lỗi cứng THẬT (nội dung/an toàn/cấu trúc dữ liệu) — CHẶN XUẤT
        # ngay ở đây, không để lọt xuống ②③④⑤ rồi báo "Bộ năm đã sẵn sàng" sai sự
        # thật (đúng HỌ lỗi với nhánh loi_an_toan bên dưới, chỉ khác chỗ nhánh đó
        # chỉ bắt được đúng MỘT mẫu văn bản "decision='apply'").
        result["cong_liem_chinh"] = "CHẶN BỞI CỔNG LIÊM CHÍNH"
        loi = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("✗")]
        print(f"   ⛔ CHẶN XUẤT — cổng liêm chính có {len(loi)} lỗi cứng KHÔNG "
              "phải do mạng (nội dung/an toàn/cấu trúc dữ liệu):")
        for ln in loi[:8]:
            print("      " + ln)
        if len(loi) > 8:
            print(f"      … và {len(loi)-8} mục nữa")
        print("   Sửa dashboard rồi chạy lại — KHÔNG có đường nào né được cổng này.")
        return 3, False, rc_loi

    # ── ①-bis Cổng NGUỒN NGHIÊM NGẶT (thêm 2026-08-11) ────────────────
    # `DESIGN-SPEC.md` §6 đòi `--online --strict-sources` từ đầu, nhưng dây
    # chuyền chỉ chạy `--online` nên nhóm luật mạnh nhất chưa bao giờ thi
    # hành. Rà 58 dashboard đã phát hành ngày 11/08 cho thấy vì sao phải
    # tách hai loại lỗi thay vì chặn tất:
    #   · 47/52 bản FAIL chỉ vì THIẾU `DATA.standards` — khối siêu dữ liệu
    #     ra đời SAU những bản đó. Nội dung lâm sàng không sai. Chặn cả
    #     nhóm này là chặn oan, và "sửa" bằng cách bịa ra hợp đồng nguồn
    #     cho một lần tìm kiếm đã xảy ra từ lâu chính là bịa provenance.
    #   · 4 bản mang lỗi THẬT: `decision='apply'` trên `gradeLevel` na/low,
    #     hoặc apply chỉ dựa Consensus. Đây là lỗi AN TOÀN — một khuyến cáo
    #     "áp dụng ngay" tựa trên chứng cứ chưa đủ mạnh.
    # Nên: lỗi an toàn thì CHẶN xuất; thiếu siêu dữ liệu thì cảnh báo.
    # strict_source_checks() tự hỗ trợ chạy ngoại tuyến (chỉ bỏ phần phân giải sống).
    # VÁ 12/12/2026 — lượt nghiêm ngặt KHÔNG truyền `--check-topic`: kiểm chủ đề chỉ cảnh báo, đã
    # chạy ở lượt thường ngay trên; truyền lại ở đây là gọi API trả phí LẦN HAI cho cùng một nội dung
    # (đo 12/12: mỗi bộ năm `--online` chấm chủ đề hai lần) mà không thêm luật nào.
    co_nghiem = ["--online"] if co_online else []
    rc_s, out_s = run([py, VERIFY, dash] + co_nghiem + ["--strict-sources"],
                      cwd=VERIFY.parent.parent)
    if rc_s == 0:
        result["cong_nguon_nghiem"] = "PASS"
        return None, verified, rc_loi
    loi_an_toan = [ln.strip() for ln in out_s.splitlines()
                   if "decision='apply'" in ln]
    if loi_an_toan:
        result["cong_nguon_nghiem"] = "CHẶN"
        print(f"   ⛔ CHẶN XUẤT — {len(loi_an_toan)} mục khai"
              " 'Áp dụng ngay' trên chứng cứ chưa đủ mạnh:")
        for ln in loi_an_toan[:8]:
            print("      " + ln)
        if len(loi_an_toan) > 8:
            print(f"      … và {len(loi_an_toan)-8} mục nữa")
        print("   Cách sửa ĐÚNG: HẠ `decision` xuống consider/notyet."
              " TUYỆT ĐỐI không nâng `gradeLevel` — đó là lỗi tự gán mức.")
        result["cong_liem_chinh"] = "CHẶN BỞI CỔNG NGUỒN"
        return 3, False, rc_loi
    # Cổng PROVENANCE GÓI MỚI (bác sĩ 21/11/2026 «chặn có sổ nợ»; luật ở verify_dashboard.kiem_provenance_goi_moi): gói
    # dựng từ 15/08/2026 khai provenanceUnknown mà KHÔNG ghi lượt tìm của chính bản, ngoài sổ nợ còn hạn ⇒ CHẶN XUẤT (mã 3 —
    # orchestrator đọc B4 rc=3 là «CHẶN XUẤT bởi cổng liêm chính»). VÁ 20/12/2026: trước đó dòng «✗ PROVENANCE GÓI MỚI» rơi
    # vào nhánh «FAIL (lý do khác)» bên dưới — chỉ cảnh báo rồi VẪN xuất ⇒ 9 bản tin gộp nối tiếp 17/12/2026 (không lượt tìm,
    # mang nguyên cờ của bản gốc trước mốc) qua bộ năm ngày 18/12 dù cổng nghiêm ngặt chặn. Tệp trong sổ nợ còn hạn chỉ ra «⚠
    # NỢ PROVENANCE» ⇒ không vào nhánh này. Sửa đúng: bản nối tiếp ghi lượt tìm của CHÍNH bản (searchSources + currency).
    loi_provenance = [ln.strip() for ln in out_s.splitlines()
                      if ln.strip().startswith("✗ PROVENANCE GÓI MỚI")]
    if loi_provenance:
        result["cong_nguon_nghiem"] = "CHẶN"
        print("   ⛔ CHẶN XUẤT — cổng provenance gói mới (bác sĩ 21/11/2026 «chặn có sổ nợ»): gói khai provenanceUnknown"
              " mà KHÔNG ghi lượt tìm của chính bản:")
        for ln in loi_provenance[:3]:
            print("      " + ln)
        print("   Cách sửa ĐÚNG: bản nối tiếp ghi lượt tìm THẬT của chính bản vào searchSources + currency (+ searchStrategy,"
              " PRISMA-S), giữ cờ cho mục kế thừa — KHÔNG bịa chiến lược cho lần tìm cũ, agent KHÔNG tự lập/gia hạn sổ nợ.")
        result["cong_liem_chinh"] = "CHẶN BỞI CỔNG PROVENANCE"
        return 3, False, rc_loi
    # Nhánh KHÔNG-an-toàn có nhiều nguyên nhân khác nhau; trước 12/08/2026
    # chỗ này gán CỨNG một nguyên nhân duy nhất là "thiếu DATA.standards".
    # Đo thật hôm đó: một dashboard CÓ ĐỦ khối standards rớt cổng chỉ vì
    # DNS gãy khi hỏi Crossref, mà vẫn bị in ra là thiếu siêu dữ liệu ⇒ đẩy
    # bác sĩ đi bổ sung thứ đã có sẵn, và che mất nguyên nhân thật là mạng.
    thieu_std = any("THIẾU DATA.standards" in ln or "standards thiếu" in ln
                    for ln in out_s.splitlines())
    loi_mang = [ln.strip() for ln in out_s.splitlines()
                if "CHƯA XÁC MINH ĐƯỢC" in ln or "lỗi mạng" in ln]
    if thieu_std:
        result["cong_nguon_nghiem"] = "THIẾU DATA.standards"
        print("   ⚠ Cổng nguồn nghiêm ngặt không đạt vì thiếu"
              " `DATA.standards` (bản cũ) — không chặn, nhưng nên bổ sung"
              " khối hợp đồng nguồn khi cập nhật lần sau.")
    elif loi_mang:
        result["cong_nguon_nghiem"] = "CHƯA KẾT LUẬN ĐƯỢC (mạng)"
        print(f"   ⚠ Cổng nguồn nghiêm ngặt CHƯA kết luận được:"
              f" {len(loi_mang)} định danh không phân giải được do MẠNG/DNS."
              " Đây KHÔNG phải kết luận nguồn sai — chạy lại khi mạng ổn,"
              " hoặc dùng `tools/so_xac_minh_nguon.py` để tích luỹ bằng"
              " chứng qua nhiều vòng.")
    else:
        result["cong_nguon_nghiem"] = "FAIL (lý do khác)"
        print("   ⚠ Cổng nguồn nghiêm ngặt không đạt — KHÔNG phải lỗi an"
              " toàn, cũng không phải thiếu `DATA.standards`. Nguyên văn:")
        for ln in [dong for dong in out_s.splitlines() if dong.strip().startswith("✗")][:8]:
            print("      " + ln.strip())
    return None, verified, rc_loi


def main() -> int:
    configure_utf8_stdio()
    ap = argparse.ArgumentParser(
        description="Xuất đồng thời Dashboard + Bản đọc + Bản Word + Bản Word dạng HTML"
                    " cho một lần cập nhật chứng cứ")
    ap.add_argument("dashboard", help="đường dẫn WebDashboard_*.html")
    ap.add_argument("--online", action="store_true",
                    help="chạy cổng liêm chính có phân giải PMID/DOI thật trước khi xuất")
    ap.add_argument("--parts", help="file JSON nhóm 'phần' lớn cho bản Word (tuỳ chọn)")
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    ap.add_argument("--khong-endnote", action="store_true",
                    help="KHÔNG ghi EndNote ở bất kỳ bước nào: bỏ ⑧, và ⑦ chỉ gom PDF vào kho, không gắn vào EndNote — cho lượt lịch "
                         "(ranh giới quyền lượt lịch BH173) hoặc phiên được dặn không ghi EndNote")
    ap.add_argument("--khong-api", action="store_true",
                    help="bỏ MỌI bước gọi Claude API tính phí cho lượt này: ④-quinquies (kiểm ngữ nghĩa) và kiểm chủ đề --check-topic ở cổng ①")
    ap.add_argument("--khong-obsidian", action="store_true",
                    help="bỏ bước ⑩ (phóng làm mới bản sao Obsidian ở nền) cho lượt này")
    ap.add_argument("--duyet-api", default=None,
                    help="NGUYÊN VĂN lời duyệt của bác sĩ trong chat cho các bước gọi Claude API tính phí: ④-quinquies (chuyển thẳng thành --duyet) và kiểm chủ đề --check-topic ở cổng ① — cần vì chính sách tu_chay.ngu_nghia_xuat_goi và tu_chay.chu_de = false từ 22/11/2026")
    a = ap.parse_args()

    dash = Path(a.dashboard).resolve()
    if not dash.exists():
        print(f"✗ Không thấy dashboard: {dash}", file=sys.stderr)
        return 2

    missing = [p.name for p in (BAN_DOC, DOCX) if not p.exists()]
    if missing:
        print(f"✗ Thiếu tool: {', '.join(missing)}", file=sys.stderr)
        print("  Tool trong EBM-Dashboards/tools/ đồng bộ qua OneDrive (không qua git);"
              " bản vendor qua git ở sync/skills/cap-nhat-chung-cu-y-khoa/tools/ cũng"
              " không thấy — đợi OneDrive xanh, hoặc kiểm tra checkout git.", file=sys.stderr)
        return 2

    py = sys.executable
    result = {"dashboard": str(dash), "ban_doc": None, "word": None,
              "word_html": None, "word_html_ly_do": None,
              "pdf": None, "pdf_ly_do": None,
              "cong_liem_chinh": "KHÔNG CHẠY", "verified_flag": False}
    rc_final = 0

    # ── ⓪ Dấu kiểm rút bài vào sổ — trước cổng, cần mạng (25/12/2026) ───────────
    if a.online:
        buoc_dau_kiem_rut_bai(py, dash, result)

    # ── ① Cổng liêm chính — LUÔN chạy (vá 26/09/2026, #11) ──────────────────────
    # Có --online: đủ luật + phân giải PMID/DOI sống. Không có --online: vẫn chạy
    # mọi luật KHÔNG cần mạng (xem _chay_cong) — không còn đường xuất bỏ qua cổng.
    kiem_cd, ly_do_cd = quyet_kiem_chu_de(a.online, a.khong_api, a.duyet_api)
    ma_chan, verified, rc_loi = _chay_cong(py, dash, a.online, result,
                                           kiem_chu_de=kiem_cd, ly_do_kiem_chu_de=ly_do_cd)
    if rc_loi:
        rc_final = 1
    if ma_chan is not None:
        if a.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return ma_chan

    result["verified_flag"] = verified

    # ── ①-ter Chốt TRÌNH BÀY (BH196, bác sĩ 23/12/2026) ───────────────────────
    # «Với cách trình bày vấn đề này sẽ không hiểu được chứng cứ đó»: cổng ① kiểm nguồn, không đọc CHỮ. Đặt TRƯỚC ② vì bản đọc,
    # Word, PDF đều chép chữ từ DATA — câu sai thì cả năm sản phẩm sai. Mã 3 (câu sai hoặc trống) ⇒ CHẶN XUẤT; mã 1 (đọc khó)
    # chỉ nêu; mã khác ⇒ nói «không đo được», không im lặng.
    print("①-ter Chốt trình bày (người khám đọc vào phải hiểu)…")
    KTB = ROOT / "tools" / "kiem_trinh_bay_dashboard.py"
    if not KTB.exists():
        print("   ⚪ KHÔNG ĐO ĐƯỢC: thiếu tools/kiem_trinh_bay_dashboard.py")
    else:
        rc, out = run([py, str(KTB), str(dash), "--kho", str(kho_canh_dashboard(dash))])
        result["trinh_bay_ma"] = rc
        dong = [d for d in out.splitlines() if d.strip()]
        tong = [d for d in dong if d.startswith("Tổng:")]
        if rc == 3 and tong:
            print("   ⛔ CHẶN XUẤT — bảng còn câu sai hoặc bỏ trống:")
            co_loi = False
            for d in dong:
                if d.lstrip().startswith(("🔴", "🟠")):
                    co_loi = "🔴" in d
                if co_loi and d not in tong:
                    print("   " + d)
            print("   Cách sửa ĐÚNG: sửa ngay trong khối DATA theo gợi ý trên rồi chạy lại; không xoá mục để qua chốt.")
            result["cong_liem_chinh"] = "CHẶN BỞI CHỐT TRÌNH BÀY"
            if a.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            return 3
        if not tong or rc not in (0, 1):
            print("   ⚪ KHÔNG ĐO ĐƯỢC phần trình bày: " + (dong or ["không rõ"])[-1][:160])
        else:
            print("   " + tong[-1])
            if rc == 1:
                print(f"   🟠 Có chỗ đọc khó — xem từng chỗ: python3 tools/kiem_trinh_bay_dashboard.py {shlex.quote(str(dash))} --het"
                      " (không chặn xuất).")

    # ── ①-quater Chốt CHỮ VIẾT TẮT NHIỀU NGHĨA (BH198, 23/12/2026) ─────────────
    # Thay hàng loạt chữ viết tắt không nhìn câu: «XẢY RA» ⇒ «XẢY viêm khớp dạng thấp», phân loại CGA của KDIGO ⇒ «đánh giá lão khoa
    # toàn diện» ở mục Áp dụng. ①-ter không biết nghĩa y khoa nên không thấy. Mã 3 ⇒ CHẶN XUẤT; mã khác 0 ⇒ nói «không đo được».
    print("①-quater Chốt chữ viết tắt nhiều nghĩa (mở đúng nghĩa của câu)…")
    KVT = ROOT / "tools" / "kiem_viet_tat_da_nghia.py"
    if not KVT.exists():
        print("   ⚪ KHÔNG ĐO ĐƯỢC: thiếu tools/kiem_viet_tat_da_nghia.py")
    else:
        rc, out = run([py, str(KVT), str(dash)])
        result["viet_tat_ma"] = rc
        dong = [d for d in out.splitlines() if d.strip()]
        tong = [d for d in dong if d.startswith("Tổng:")]
        if rc == 3 and tong:
            print("   ⛔ CHẶN XUẤT — có chữ viết tắt mở sai nghĩa, mở dở hoặc lặp cụm:")
            for d in dong:
                print("   " + d)
            print("   Cách sửa ĐÚNG: đọc lại nguồn của câu đó rồi viết đúng nghĩa trong khối DATA; không thay hàng loạt.")
            result["cong_liem_chinh"] = "CHẶN BỞI CHỐT CHỮ VIẾT TẮT"
            if a.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            return 3
        if not tong or rc != 0:
            print("   ⚪ KHÔNG ĐO ĐƯỢC phần chữ viết tắt: " + (dong or ["không rõ"])[-1][:160])
        else:
            print("   " + tong[-1])

    # ── ② Bản đọc ─────────────────────────────────────────────────────────────
    print("② Bản đọc…")
    rc, out = run([py, BAN_DOC, dash])
    if rc != 0:
        print(out.strip(), file=sys.stderr)
        return 2
    for line in out.splitlines():
        if line.startswith("✓ Đã ghi"):
            result["ban_doc"] = line.replace("✓ Đã ghi", "").strip()
    print("   " + (result["ban_doc"] or "(không rõ đường dẫn)"))

    # ── ③ Bản Word ────────────────────────────────────────────────────────────
    print("③ Bản Word…")
    cmd = [py, DOCX, dash]
    if verified:
        cmd.append("--verified")
    if a.parts:
        cmd += ["--parts", str(Path(a.parts).resolve())]
    rc, out = run(cmd, cwd=DOCX.parent.parent)
    if rc != 0:
        print(out.strip(), file=sys.stderr)
        rc_final = 1
    else:
        for line in out.splitlines():
            if line.startswith("✓ Đã ghi"):
                result["word"] = line.replace("✓ Đã ghi", "").split("—")[0].strip()
        print("   " + (result["word"] or "(không rõ đường dẫn)"))
        if result["word"]:
            ghi_sidecar_hash_data(dash, result["word"])

    # ── ④ Bản Word dạng HTML (đọc thẳng trong khung chat) ─────────────────────
    # Chỉ chạy khi ③ đã ra file thật — không dựng HTML từ một bản Word không tồn tại.
    print("④ Bản Word dạng HTML (đọc thẳng trong khung chat)…")
    if not result["word"]:
        result["word_html_ly_do"] = "chưa có file .docx ở bước ③"
        print("   ⚠ Bỏ qua: " + result["word_html_ly_do"])
    else:
        html, ly_do = xuat_ban_word_html(Path(result["word"]), dash)
        if html:
            result["word_html"] = str(html)
            result["word_html_bo_may"] = "pandoc" if shutil.which("pandoc") else "python-docx"
            print("   " + str(html))
            # Nói đúng theo nhánh đã dùng: pandoc bỏ màu nền ô, nhánh python-docx giữ.
            if result["word_html_bo_may"] == "pandoc":
                print("   (giữ đủ chữ và bảng; MẤT màu nền ô — bản .docx vẫn là bản lưu trữ chuẩn)")
            else:
                print("   (dựng bằng python-docx vì máy không có pandoc; giữ cả chữ, bảng "
                      "VÀ màu nền ô)")
        else:
            result["word_html_ly_do"] = ly_do
            print("   ⚠ Bỏ qua: " + ly_do)
            # VÁ 13/08/2026: bản HTML của Word là MỘT trong bộ năm đã hứa (bác sĩ đọc
            # thẳng trong khung chat vì .docx không mở được ở đó) — thiếu nó là thiếu
            # một sản phẩm, phải phản ánh vào mã thoát. KHÁC bước ⑤ PDF: PDF là tiện
            # ích đọc, cố ý KHÔNG đổi mã thoát (đã ghi trong doctrine).
            rc_final = 1

    # ── ④-bis K3: mệnh đề điều kiện có còn nguyên trong bản đọc/Word không (25/09/2026) ──
    # Bác sĩ duyệt 25/09/2026 (audit/16): MỨC CẢNH BÁO — KHÔNG đổi rc_final, không chặn
    # xuất; chỉ cân nhắc chặn sau khi đo báo động giả trên bộ vàng do bác sĩ gắn nhãn.
    # 14/11/2026: K3 so theo TỪNG MỤC (cụm của mục chỉ tìm trong đoạn của chính mục đó) — vẫn CẢNH BÁO.
    print("④-bis Kiểm giữ mệnh đề điều kiện (K3, chỉ cảnh báo)…")
    K3 = ROOT / "tools" / "kiem_cheo_ngu_nghia.py"
    if not K3.exists():
        print("   ⚠ Bỏ qua: thiếu tools/kiem_cheo_ngu_nghia.py")
    else:
        cmd = [py, str(K3), str(dash)]
        if result.get("ban_doc"):
            cmd += ["--ban-doc", result["ban_doc"]]
        if result.get("word_html"):
            cmd += ["--word-html", result["word_html"]]
        rc, out = run(cmd)
        result["k3_ma"] = rc
        tong = [dong for dong in out.splitlines() if dong.startswith("Tổng:")]
        print("   " + (tong[-1] if tong else (out.strip().splitlines() or ["không rõ"])[-1][:160]))
        if rc == 1:
            print("   🟠 Có cụm điều kiện không thấy nguyên văn — chạy lại lệnh trên để xem từng dòng;"
                  " đọc lại trước khi gửi (không chặn xuất).")

    # ── ④-ter K1 quần thể + K4 chiều khuyến cáo (25/09/2026, audit/16) ──
    # Cần tóm tắt nguồn ⇒ chỉ chạy khi có --online. CÙNG mức CẢNH BÁO như K3: không đổi
    # rc_final, không chặn xuất (bác sĩ duyệt 25/09/2026).
    # 14/11/2026: cùng công cụ chạy thêm K3b (nguồn khuyến cáo có điều kiện mà mục không giữ) và K4b
    # (mục nói KHÔNG làm trong khi nguồn ủng hộ) — VẪN CẢNH BÁO; chuyển CHẶN là quyết định của bác sĩ.
    K1 = ROOT / "tools" / "kiem_quan_the_chieu.py"
    if not a.online:
        print("④-ter Bỏ qua K1/K2/K3b/K4/K4b (không có --online — cần tóm tắt nguồn).")
    elif not K1.exists():
        print("④-ter ⚠ Bỏ qua: thiếu tools/kiem_quan_the_chieu.py")
    else:
        print("④-ter Kiểm quần thể + cỡ mẫu + điều kiện nguồn + chiều khuyến cáo (K1/K2/K3b/K4/K4b, chỉ cảnh báo)…")
        rc, out = run([py, str(K1), str(dash), "--online"])
        result["k1k4_ma"] = rc
        tong = [dong for dong in out.splitlines() if dong.startswith("Tổng:")]
        print("   " + (tong[-1] if tong else (out.strip().splitlines() or ["không rõ"])[-1][:160]))
        if rc == 1:
            print("   🟠 Có mục cần đọc lại nguồn gốc (quần thể/điều kiện/chiều) — chạy lại lệnh trên để xem"
                  " đoạn nguồn; không chặn xuất.")

    # ── ④-quinquies Kiểm ngữ nghĩa bằng Claude API (bác sĩ 20/11/2026, «Làm 2,3,6» — mục 3) ──
    # Quần thể · chiều · điều kiện của mục `apply` có PMID, mô hình đọc tóm tắt nguồn. CHỈ CẢNH BÁO như K3: không đổi
    # rc_final, không chặn xuất. CHƯA HIỆU CHUẨN (bộ vàng chưa có nhãn độc lập của bác sĩ) — mọi dòng in ra mang nhãn đó.
    # Gọi API chỉ khi chính sách sync/api-khi-can.json → tu_chay.ngu_nghia_xuat_goi = true; giữ mù mục bộ vàng chờ nhãn.
    KNA = ROOT / "tools" / "kiem_ngu_nghia_api.py"
    if not a.online:
        print("④-quinquies Bỏ qua kiểm ngữ nghĩa API (không có --online — cần tóm tắt nguồn).")
    elif a.khong_api:
        print("④-quinquies Bỏ qua kiểm ngữ nghĩa API (--khong-api).")
    elif not KNA.exists():
        print("④-quinquies ⚠ Bỏ qua: thiếu tools/kiem_ngu_nghia_api.py")
    else:
        print("④-quinquies Kiểm ngữ nghĩa bằng Claude API (quần thể/chiều/điều kiện — CHƯA HIỆU CHUẨN, chỉ cảnh báo)…")
        lenh_api = [py, str(KNA), "--dashboard", str(dash), "--online", "--goi-api"]
        if a.duyet_api is not None:      # 29/11/2026: chính sách tự chạy TẮT từ 22/11 ⇒ chỉ chạy khi có lời duyệt trong chat
            lenh_api += ["--duyet", a.duyet_api]
        rc, out = run(lenh_api, timeout=1800)
        result["ngu_nghia_api_ma"] = rc
        tong = [dong for dong in out.splitlines() if dong.startswith("Tổng:")]
        print("   " + (tong[-1] if tong else (out.strip().splitlines() or ["không rõ"])[-1][:160]))
        if not tong:   # công cụ con sập/quá giờ (traceback cũng thoát mã 1) — KHÔNG được đọc thành «API nghi lệch»
            print("   ⚠ Bộ kiểm API không chạy xong (không có dòng «Tổng:») — chạy lại lệnh trên để xem lỗi; không chặn xuất.")
        elif rc == 1:
            print("   🟠 API nghi một số mục lệch nguồn — chạy lại lệnh trên để xem lý do từng mục; đây là GỢI Ý chưa hiệu"
                  " chuẩn, bác sĩ đọc lại nguồn rồi quyết (không chặn xuất).")

    # ── ④-quater Tin cậy cao nhất · mới nhất · toàn văn (bác sĩ giao 06/11/2026) ──
    # «Luôn đảm bảo những chứng cứ có độ tin cậy cao nhất và mới nhất» + «… hãy lấy toàn văn luôn». CHỈ CẢNH BÁO như K3:
    # không đổi rc_final, không chặn xuất. Ngoại tuyến (đọc DATA + kho toàn văn cạnh dashboard bằng chính hàm của cổng).
    print("④-quater Kiểm phiên bản guideline + toàn văn nguồn mạnh/mới (chỉ cảnh báo)…")
    KMN = ROOT / "tools" / "kiem_moi_nhat_toan_van.py"
    if not KMN.exists():
        print("   ⚠ Bỏ qua: thiếu tools/kiem_moi_nhat_toan_van.py")
    else:
        rc, out = run([py, str(KMN), str(dash), "--kho", str(kho_canh_dashboard(dash))])
        result["moi_nhat_toan_van_ma"] = rc
        tong = [dong for dong in out.splitlines() if dong.startswith("Tổng:")]
        print("   " + (tong[-1] if tong else (out.strip().splitlines() or ["không rõ"])[-1][:160]))
        if rc == 1:
            print("   🟠 Có guideline ≥ 5 năm chưa ghi «đã kiểm phiên bản» hoặc nguồn mạnh/mới chưa có toàn văn — chạy lại lệnh"
                  " trên để xem từng mục (gom OA/Unpaywall → làn Chrome uỷ quyền); không chặn xuất.")

    # ── ④-sexies Bảng này có nói khác bảng khác về cùng một nghiên cứu, có dẫn hướng dẫn cũ không? (BH204, 23/12/2026) ──
    # CHỈ CẢNH BÁO: chọn bên nào đúng là của bác sĩ. `--online` ⇒ hỏi thêm PubMed cho đúng các họ hướng dẫn bảng này đang dẫn.
    print("④-sexies So với các bảng khác: cùng nghiên cứu có ghi giống nhau, hướng dẫn có phải bản mới nhất (chỉ cảnh báo)…")
    NQLB = ROOT / "tools" / "kiem_nhat_quan_lien_bang.py"
    if not NQLB.exists():
        print("   ⚠ Bỏ qua: thiếu tools/kiem_nhat_quan_lien_bang.py")
    else:
        rc, out = run([py, str(NQLB), "--bang", str(dash)] + (["--online"] if a.online else []))
        result["nhat_quan_lien_bang_ma"] = rc
        dong_nq = [dong for dong in out.splitlines() if dong.startswith(("🟠", "🆕", "⚪", "Tổng:"))]
        print("\n".join("   " + dong[:260] for dong in dong_nq) if dong_nq else
              f"   ⚪ KHÔNG ĐO ĐƯỢC (mã {rc}) — không phải «các bảng ghi giống nhau».")

    # ── ④-septies Mọi con số ở mọi ô của bảng có trong bài gốc không? (BH207, bác sĩ 25/12/2026) ──
    # CHỈ CẢNH BÁO: số có thể nằm trong hình, phụ lục hoặc tính từ số ca. 🟠 = mở bài đọc lại, số lệch thì sửa đúng theo bài.
    print("④-septies Soi từng con số ở mọi ô với bài gốc (chỉ cảnh báo)…")
    DCCS = ROOT / "tools" / "doi_chieu_con_so.py"
    if not DCCS.exists():
        print("   ⚠ Bỏ qua: thiếu tools/doi_chieu_con_so.py")
    else:
        rc, out = run([py, str(DCCS), "--moi-o", str(dash)] + ([] if a.online else ["--khong-mang"]))
        result["doi_chieu_con_so_ma"] = rc
        dong_cs = [dong for dong in out.splitlines() if dong.startswith(("🟠", "⚪", "Tổng:"))]
        print("\n".join("   " + dong[:260] for dong in dong_cs) if dong_cs else
              f"   ⚪ KHÔNG ĐO ĐƯỢC (mã {rc}) — không phải «mọi con số đều khớp».")

    # ── ⑤ Bản PDF GIỮ MÀU ─────────────────────────────────────────────────────
    # pandoc bỏ hết màu nền ô khi chuyển .docx → HTML, nên bước ④ chỉ còn chữ.
    # Bước này đọc màu TỪ CHÍNH .docx rồi bơm lại vào HTML, sau đó in bằng Chrome
    # headless — cách duy nhất trên máy này giữ đúng huy hiệu mức chứng cứ.
    print("⑤ Bản PDF giữ màu…")
    if not result["word"]:
        result["pdf_ly_do"] = "chưa có file .docx ở bước ③"
        print("   ⚠ Bỏ qua: " + result["pdf_ly_do"])
    else:
        cmd = [py, str(ROOT / "tools" / "docx_sang_pdf_giu_mau.py"), result["word"]]
        if result.get("word_html"):
            cmd += ["--html-co-san", result["word_html"]]   # khỏi gọi lại pandoc
        rc, out = run(cmd)
        dong_ok = [dong for dong in out.splitlines() if dong.strip().startswith("✓")]
        if rc == 0 and dong_ok:
            result["pdf"] = str(Path(result["word"]).with_suffix(".pdf"))
            for dong in out.splitlines():
                if dong.strip():
                    print("   " + dong.strip())
        else:
            result["pdf_ly_do"] = (out.strip().splitlines() or ["không rõ"])[-1][:120]
            print("   ⚠ Bỏ qua: " + result["pdf_ly_do"])
            # PDF là tiện ích đọc, KHÔNG phải cổng chất lượng → không đổi mã thoát

    # ── ⑥ Mirror trạng thái đi qua git, để phiên Cloud thấy được (04/09/2026) ──
    # Best-effort NHƯ bước ⑤: đây là tiện ích ĐỒNG BỘ, không phải cổng chất lượng —
    # lỗi ở đây KHÔNG được đổi rc_final và KHÔNG được làm hỏng 5 sản phẩm trên.
    print("⑥ Mirror trạng thái cho Cloud…")
    XUAT_CLOUD = ROOT / "tools" / "xuat_trang_thai_cloud.py"
    if not XUAT_CLOUD.exists():
        print("   ⚠ Bỏ qua: thiếu tools/xuat_trang_thai_cloud.py")
    else:
        rc, out = run([py, str(XUAT_CLOUD), "--ep-ghi"])   # vừa cập nhật chứng cứ ⇒ ghi kể cả khi chỉ đổi số ngày
        if rc == 0 and out.strip():
            for dong in out.splitlines():
                if dong.strip():
                    print("   " + dong.strip())
        else:
            print("   ⚠ Bỏ qua (không chặn 5 sản phẩm trên): " + (out.strip().splitlines() or ["không rõ"])[-1][:160])

    # ── ⑦ TOÀN VĂN MỌI TRÍCH DẪN + phiếu xác thực (bác sĩ yêu cầu 11/10/2026: «tất cả phải được kiểm tra, đọc và tải
    # toàn văn …, không được thì đưa ra giải pháp để tôi xác thực») ──
    # Chạy TRƯỚC EndNote để PDF vừa gom được gắn ngay lúc nhập. Cần mạng ⇒ chỉ khi --online. Best-effort: không đổi
    # rc_final; dưới pytest không gọi mạng thật.
    print("⑦ Toàn văn mọi trích dẫn…")
    if _dang_kiem_thu():
        print("   ⚪ Bỏ qua trong lượt test.")
    elif not a.online:
        print("   ⚪ Bỏ qua (không có --online — cần mạng để gom toàn văn và dò đường đọc).")
    else:
        buoc_toan_van(py, dash, result, khong_endnote=a.khong_endnote)

    # ── ⑧ EndNote: trích dẫn của chủ đề vào nhóm «EBM · <câu hỏi>» (bác sĩ yêu cầu 11/10/2026) ──
    # Best-effort NHƯ ⑤ ⑥: tiện ích quản lý tài liệu, KHÔNG phải cổng — không đổi rc_final. Máy chưa cấu hình
    # (~/.ebm-endnote.json) hoặc không phải Mac ⇒ một dòng ⚪. Dưới pytest KHÔNG BAO GIỜ chạm EndNote thật
    # (dashboard của test là dữ liệu giả — nạp vào thư viện thật của bác sĩ là làm bẩn tài liệu).
    print("⑧ EndNote…")
    if _dang_kiem_thu():
        print("   ⚪ Bỏ qua trong lượt test.")
    elif a.khong_endnote:
        print("   ⚪ Bỏ qua (--khong-endnote: lượt lịch không ghi EndNote — phiên có người chạy lại không cờ này).")
    else:
        buoc_endnote(py, dash, verified)

    # ── ⑨ TÓM TẮT CHỨNG CỨ WORD cho trích dẫn MỚI có PDF (bác sĩ 19/10/2026) — sau ⑧ để bài vừa nạp có mặt. Gói đọc tra
    # rút bài ⇒ cần mạng ⇒ chỉ khi --online. Phiên Claude xử lý hàng chờ theo skill (đọc → kiểm chéo độc lập → Word). ──
    print("⑨ Tóm tắt chứng cứ Word (trích dẫn mới có PDF)…")
    if _dang_kiem_thu():
        print("   ⚪ Bỏ qua trong lượt test.")
    elif not a.online:
        print("   ⚪ Bỏ qua (không có --online — gói đọc cần tra rút bài).")
    else:
        buoc_tom_tat_word(py, dash)

    # ── ⑩ Bản sao Obsidian (bác sĩ 01/12/2026: «hoàn thiện vấn đề kết nối Obsidian…») — vừa có dashboard mới ⇒ phóng lượt
    # làm mới gương ĐỌC-MỘT-CHIỀU ở NỀN (tools/xuat_obsidian.py --phong-nen: chỉ so băm rồi tách tiến trình; không chờ).
    # Best-effort NHƯ ⑤ ⑥ ⑧: tiện ích đọc, KHÔNG phải cổng — không đổi rc_final. Vault chưa bật (chưa `--khoi-tao`) ⇒ một dòng ⚪.
    # Dưới pytest KHÔNG phóng (dashboard của test là dữ liệu giả).
    print("⑩ Bản sao Obsidian…")
    XUAT_OBS = ROOT / "tools" / "xuat_obsidian.py"
    if _dang_kiem_thu():
        print("   ⚪ Bỏ qua trong lượt test.")
    elif a.khong_obsidian:
        print("   ⚪ Bỏ qua (--khong-obsidian).")
    elif not XUAT_OBS.exists():
        print("   ⚠ Bỏ qua: thiếu tools/xuat_obsidian.py")
    else:
        # Kho trích dẫn PubMed (22/12/2026) TRƯỚC lượt dựng vault: dashboard vừa xong có bài mới ⇒ tải bản ghi thư mục và thông báo biên tập
        # của chúng ngay trong lượt có mạng, vì lượt dựng vault không gọi mạng. Lỗi mạng ⇒ vault vẫn dựng, thiếu trích dẫn thì hòm việc nhắc.
        TDN = ROOT / "tools" / "trich_dan_nguon.py"
        if a.online and TDN.exists():
            rc, out = run([py, str(TDN), "--bo-sung", "--dashboard", str(dash)], timeout=300)
            dong = [x.strip() for x in out.splitlines() if x.strip()]
            print("   " + (dong[0][:200] if dong else "⚠ kho trích dẫn: không rõ (mã %d)" % rc))
        rc, out = run([py, str(XUAT_OBS), "--phong-nen"], timeout=120)
        dong = [x.strip() for x in out.splitlines() if x.strip()]
        print("   " + (dong[-1][:200] if dong else ("✓ không có gì phải làm" if rc == 0 else "⚠ không rõ (mã %d)" % rc)))

    # VÁ 13/08/2026 — TIÊU ĐỀ PHẢI NÓI ĐÚNG SỰ THẬT.
    # Bản cũ in "── Bộ năm đã sẵn sàng ──" VÔ ĐIỀU KIỆN, kể cả khi chỉ sinh được 3/5.
    # Ca thật cùng ngày: `AnToanThuoc_EMA_PRAC_20260614` hỏng bước ③ nên mất cả ④ và
    # ⑤, mà dòng tiêu đề vẫn tuyên bố "đã sẵn sàng" — người đọc lướt sẽ tin gói đủ.
    # Cùng họ lỗi với BH14/BH15/BH16: hệ NÓI SAI mà không sai một phép tính nào.
    print("\n" + tom_tat_bo_nam(result))
    for nhan, key in KHOI_BO_NAM:
        print(f"  {nhan}  {result.get(key) or '(CHƯA SINH ĐƯỢC)'}")
    print(f"  Cổng liêm chính: {result['cong_liem_chinh']}")
    for ln in result.get("kiem_chu_de") or []:
        print(f"    ↳ {ln}")
    print("\nCần bác sĩ kiểm chứng trước khi áp dụng cho người bệnh cụ thể.")

    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return rc_final


if __name__ == "__main__":
    raise SystemExit(main())
