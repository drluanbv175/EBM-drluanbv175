#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ban_do_3d_chung_cu.py — BẢN ĐỒ 3D điều hành hệ cập nhật chứng cứ (bác sĩ 27/12/2026: «Lập bản đồ 3D cho hệ thống cập nhật
chứng cứ», rồi «Gom Máy và điều phối chứng cứ lại thành một Điều phối tổng», «Cập nhật củ đề cũng gom vào một điều phối tổng»). Anh em với `ban_do_3d_nghien_cuu.py`; dùng chung thư viện 3D và phần chạy agent thật `ban_do_3d_giao_viec.py`.

Tám phòng, ba chặng: thu nhận → thẩm định, kiểm → đưa vào dùng; mỗi phòng một agent (bác sĩ: «Mỗi phòng gom lại chịu một Agent»). MỘT điều phối tổng
(`dieu-phoi-chung-cu`) nhận mọi việc, giao từng phòng, thẩm định bảy bước (`tham_dinh_bay_buoc.py`), và là người duy nhất trình bác sĩ.
CẤU TRÚC: phòng, agent, loại việc, trần, kỳ thử, điều không được làm đọc từ `sync/hien-chuong-chung-cu.json`; lịch từ
`sync/lich-nen-ky-vong.json`; bảng khâu ở `KHAU` (phép thử kiểm mọi công cụ, agent có thật).
TRẠNG THÁI chỉ đọc ảnh chụp mà các phép đo của hệ đã ghi (`state/…`) cùng ba lệnh đo nhanh. Ảnh chụp vắng ⇒ «chưa đo được»;
quá hạn ⇒ «số đo đã cũ». Hai trường hợp đó không bao giờ tô màu đạt. Việc đang chờ lấy từ hòm việc, xếp vào khâu theo tên công cụ.

Chạy:
  python3 tools/ban_do_3d_chung_cu.py         # dựng trang ảnh chụp
  python3 tools/ban_do_3d_chung_cu.py --mo    # mở bản đồ sống (hoặc bấm đúp «Ban Do 3D Chung Cu»)

Khi mở bằng --mo: số đo tự làm mới khi ảnh chụp đổi; «Chạy ngay» chỉ gồm phép đo ở `VIEC_CHAY_NGAY`; «Giao ngay» chạy agent thật.
Agent được giao bị chặn ở `CAM_THEM`: ghi lời duyệt, nạp sổ cái, sửa sổ quyết định, mở phiên uỷ quyền. Bác sĩ vẫn là người quyết.
Ra: BAN-DO-3D-CHUNG-CU.html và state/ban-do-3d-chung-cu.json (không vào git).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import threading
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, unquote

_O_DAY = Path(__file__).resolve().parent


def _nap(ten: str) -> Any:
    """Nạp một BẢN RIÊNG của tệp anh em, để đổi lời nền và danh sách cấm mà không đụng bản đồ nghiên cứu."""
    sp = importlib.util.spec_from_file_location("_chung_cu_" + ten, _O_DAY / (ten + ".py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


if str(_O_DAY) not in sys.path:
    sys.path.insert(0, str(_O_DAY))
NC = _nap("ban_do_3d_nghien_cuu")   # dung_trang, _ghi, trinh_python
GV = _nap("ban_do_3d_giao_viec")
DT = _nap("ghi_duyet_the_tuan")     # đếm thẻ tuần chưa có quyết định
TN = _nap("dieu_phoi_tong_chung_cu")  # chia việc: bác sĩ xác thực, thao tác tay, tự xử lý
TD = _nap("tham_dinh_bay_buoc")       # sổ kết luận đã qua thẩm định bảy bước
MC = _nap("mach_chung_cu")            # mạch suy luận của một khuyến cáo
BC = _nap("ban_do_3d_bac_si_chung_cu")  # thẻ tuần, lời trả lời, tài liệu: phần bác sĩ làm ngay trên trang
ND = _nap("noi_dung_phong_chung_cu")  # hồ sơ thật đang nằm ở từng phòng, gọi bằng tên

GOC_REPO = _O_DAY.parent
MAU = _O_DAY / "ban_do_3d_chung_cu.mau.html"
CANH = _O_DAY / "ban_do_3d_thu_vien" / "canh_chung_cu.js"
CHO_CANH = "/*CANH_CHUNG_CU*/"
TEN_TRANG = "BAN-DO-3D-CHUNG-CU.html"
CONG_MANG = 8978  # địa chỉ cố định, cùng luật với bản đồ nghiên cứu (8977): tab bác sĩ đã ghim phải mở lại được
DAU_HIEU = "<title>Văn phòng chứng cứ 3D</title>"  # nhận ra chính trang này khi nó đang chạy sẵn
TEN_SO_DO = "ban-do-3d-chung-cu.json"
HET_GIO = 600  # chấm lại sổ tra mất gần bốn phút khi máy bận
CA_HE = "he-chung-cu"  # phạm vi của một việc giao không gắn chủ đề nào

# ── Agent được giao từ bản đồ này ──
CAM_THEM = [
    "Bash(*ghi_vuot_qua_da_xet*)", "Bash(*bo_vang_kiem_ngu_nghia*ghi*)", "Bash(*ingest_dashboard*--ap-dung*)",
    "Bash(*manage_ledger*)", "Bash(*sync_all*)", "Bash(*ap_dung_de_xuat_watchlist*--ap-dung*)", "Bash(*phien_uy_quyen_chrome*--mo*)",
    "Bash(*--ghi-uy-quyen*)", "Bash(*--bac-si-da-doc*)", "Bash(*endnote_vi_tri*chuyen*)", "Bash(*khoa_nguyen_tac*)",
    "Edit(EBM_MASTER/**)", "Edit(EBM-Dashboards/quyet-dinh-da-duyet.json)", "Edit(EBM-Dashboards/mau-thuan-da-duyet.json)",
    "Edit(EBM-Dashboards/vuot-qua-da-xet.json)", "Edit(EBM-Dashboards/rut-bai-da-xem-xet.json)",
    "Edit(EBM-Dashboards/dieu-khoan-bac-si-uy-quyen.json)", "Edit(EBM-Dashboards/watchlist.json)",
    "Edit(state/duyet-the-tuan.jsonl)", "Edit(state/loi-bac-si-chung-cu.jsonl)", "Bash(*loi-bac-si-chung-cu*)", "Bash(*duyet-the-tuan.jsonl*)",
    "Edit(sync/hien-chuong-chung-cu.json)", "Edit(sync/nguyen-tac-duyet.json)",
]
GV.CAM = [*GV.CAM, *CAM_THEM]
GV.LOI_NEN = (
    "Bạn là Điều phối tổng của hệ cập nhật chứng cứ, thay bác sĩ xử lý và chịu trách nhiệm trước bác sĩ; việc giao từ bản đồ 3D. Nếu lời giao nêu tên agent của bạn thì bạn CHÍNH LÀ agent đó, "
    "không gọi lại chính mình. Không có người ngồi trả lời giữa chừng: cần bác sĩ quyết thì dừng, viết câu hỏi rõ ràng ở cuối, bác sĩ "
    "sẽ trả lời tiếp trong cùng cuộc này. Mọi kết luận hay khuyến nghị phải có hồ sơ bảy bước qua «python3 tools/tham_dinh_bay_buoc.py kiem "
    "<tệp> --ghi» và nêu mã hồ sơ; chưa có mã thì gọi là nhận định, chưa thẩm định. Việc bị từ chối quyền thì ghi lại, không tìm đường vòng. Không tự đổi quyết định, mức chứng "
    "cứ hay liều; không bịa nguồn; không tra được rút bài thì ghi «chưa kiểm rút bài». Báo cáo cuối bằng tiếng Việt, ngắn, gọi tên vấn "
    "đề chứ không gọi mã: đã làm gì, căn cứ, còn gì chờ bác sĩ. Bác sĩ chỉ thấy câu trả lời CUỐI CÙNG của bạn: nếu hook hay hệ thống "
    "nhắc thêm việc sau khi bạn đã báo cáo thì xử lý xong phải viết lại TRỌN báo cáo, không nói về hook.")
GV.tep_nhat_ky = lambda goc: goc / "state" / "giao-viec-3d-chung-cu.jsonl"

# ── Người trong văn phòng ──
DIEU_PHOI = "dieu-phoi-chung-cu"
TEN_AGENT = {
    DIEU_PHOI: ("Điều phối tổng", "Nhận mọi việc của hệ chứng cứ, kể cả cập nhật một chủ đề. Tự chạy phép đo, giao agent chuyên môn, kiểm lại rồi trình bác sĩ một gói. Chịu trách nhiệm trước bác sĩ."),
    "cap-nhat-guideline": ("Theo dõi chứng cứ mới", "Tìm bài mới, hướng dẫn đã có bản mới và chủ đề nào cần làm mới trước."),
    "ke-don-an-toan": ("An toàn thuốc", "Đọc cảnh báo của cơ quan quản lý, xem khuyến cáo nào đang dùng bị ảnh hưởng."),
    "trich-xuat-y-van": ("Đọc bài gốc", "Trích dân số, thiết kế, kết cục và con số từ bài gốc, giữ đúng như bài báo cáo."),
    "tham-dinh-grade-nnt": ("Thẩm định", "Xét nguy cơ sai lệch, chấm độ tin cậy theo GRADE, tính lợi ích và tác hại tuyệt đối, kể cả bài về xét nghiệm và hình ảnh. Đặt cạnh các bảng ghi khác nhau về cùng một nghiên cứu rồi đề xuất cách ghi thống nhất."),
    "kiem-chung-trich-dan": ("Kiểm trích dẫn", "Xác minh PMID, DOI có thật, đúng nội dung và tình trạng rút bài."),
    "tham-dinh-dau-ra": ("Phản biện độc lập", "Không tham gia soạn; chấm từng câu với nguồn và phản biện kết luận của Điều phối tổng trước khi tới bác sĩ."),
    "so-cai-ghi-nho": ("Thư ký sổ", "Giữ sổ tra và ba nơi khớp nhau: hệ thống, EndNote, Obsidian. Chỉ nạp điều bác sĩ đã xác thực."),
    "tra-cuu-chung-cu": ("Tra câu hỏi lâm sàng", "Trả lời một câu hỏi tại phòng khám, có trích dẫn."),
}
BAC_SI = "bac-si"

# ── Tám phòng ──
# Agent và sổ tay nghề của phòng đọc từ `phong` của hiến chương. `buoc`: agent của phòng làm gì, theo thứ tự; việc nào cũng do điều phối
# tổng giao và nhận lại. `so_do`: các số đo của phòng, số đầu lên biển. `viec`: mẫu tìm trong hòm việc, xét theo `THU_TU_XEP`.
KHAU: List[Dict[str, Any]] = [
    {"id": "quet", "chang": 0, "ten": "Chứng cứ mới", "y": "Mỗi tuần hỏi PubMed và cơ quan ban hành hướng dẫn cho từng chủ đề, rồi xếp chủ đề nào phải làm mới trước.",
     "cong_cu": ["surveillance_scan.py", "kiem_san_luong_giam_sat.py", "kiem_do_tuoi_chung_cu.py", "hang_cho_ban_noi_tiep.py", "tim_chung_cu_khoang_trong.py", "dat_canh_chung_cu_moi.py"],
     "buoc": ["quét từng chủ đề giám sát", "xem hướng dẫn nào đã có bản mới", "xếp chủ đề cần làm mới"], "so_do": ["quet", "hang_cho"], "do": ["do_tuoi"],
     "viec": r"hang_cho_ban_noi_tiep|cần bản nối tiếp|orchestrator\.py --topic|dang_ky_tong_thuat|vong_khoang_trong\.py|san_luong_giam_sat|weekly_safety|do_mang_nguon|cau-hoi-chua-giam-sat|watchlist"},
    {"id": "thuoc", "chang": 0, "ten": "An toàn thuốc", "y": "Theo dõi cảnh báo của FDA, EMA, MHRA và Bộ Y tế, rồi tìm khuyến cáo đang dùng thuốc đó.",
     "cong_cu": ["canh_bao_thuoc_khuyen_cao.py", "o_an_toan_thuoc.py", "tra_bhyt_byt.py", "an_toan_thuoc_tuan.py"],
     "buoc": ["gom cảnh báo của cơ quan quản lý", "đối chiếu với khuyến cáo đang dùng"], "so_do": ["thuoc"], "do": ["thuoc"], "viec": r"canh_bao_thuoc|o_an_toan|tra_bhyt|cafes"},
    {"id": "toan_van", "chang": 0, "ten": "Đọc bài gốc", "y": "Khuyến cáo «Áp dụng» phải dựa trên bài đã đọc toàn văn. Tìm bản mở trước, đọc rồi trích con số.",
     "cong_cu": ["gom_toan_van_dashboard.py", "lan_chrome.py", "doc_sau_toan_van.py", "so_toan_van.py"],
     "buoc": ["tìm bản toàn văn mở", "đọc bài, trích con số"], "so_do": ["toan_van"], "do": [], "viec": r"lan_chrome|doc_toan_van_co_nguoi|chưa có PDF|rag_toan_van"},
    {"id": "tham_dinh", "chang": 1, "ten": "Thẩm định, đối chiếu", "y": "Xét bài có đáng tin không, lợi ích lớn tới đâu, con số có đúng như bài gốc không. Một nghiên cứu ở nhiều bảng phải được ghi như nhau.",
     "cong_cu": ["con_so_khuyen_cao.py", "doi_chieu_con_so.py", "kiem_phan_hang.py", "kiem_nhat_quan_lien_bang.py", "dang_ky_chu_de.py"],
     "buoc": ["xét nguy cơ sai lệch", "chấm mức chứng cứ, tính lợi ích", "tìm lại từng con số trong bài gốc", "so mọi bảng, đề xuất cách ghi thống nhất"], "so_do": ["tham_dinh", "nhat_quan"], "do": ["con_so", "nhat_quan"], "viec": r"bo_vang|dang_ky_chu_de|kiem_nhat_quan"},
    {"id": "rut_bai", "chang": 1, "ten": "Trích dẫn, rút bài", "y": "Mã bài phải có thật và đúng nội dung. Mỗi tháng hỏi lại mọi nguồn trong kho xem có bài nào đã bị rút.",
     "cong_cu": ["chu_trinh_chung_cu.py", "so_xac_minh_nguon.py", "kiem_rut_bai_endnote.py", "doc_ket_qua_rut_bai_kho.py"],
     "buoc": ["hỏi ba nguồn báo rút bài", "xem khuyến cáo nào dựa vào bài đó"], "so_do": ["rut_bai"], "do": ["rut_bai"], "viec": r"chu_trinh_chung_cu|rut_bai"},
    {"id": "dung_bang", "chang": 2, "ten": "Dựng bảng, chốt kiểm", "y": "Điều phối tổng viết bảng; agent của phòng chấm từng câu với nguồn. Cổng máy chặn khi thiếu nguồn, câu khó hiểu hoặc con số sai chiều.",
     "cong_cu": ["xuat_goi_cap_nhat.py", "kiem_trinh_bay_dashboard.py", "kiem_viet_tat_da_nghia.py", "dieu_phoi_chung_cu.py", "ghi_duyet_the_tuan.py", "tham_dinh_bay_buoc.py"],
     "buoc": ["chạy cổng liêm chính", "chấm từng câu với nguồn", "phản biện kết luận"], "so_do": ["dung_bang", "duyet"], "do": ["luot"], "viec": r"xac_nhan_trinh_duyet|ghi_duyet_the_tuan"},
    {"id": "dong_bo", "chang": 2, "ten": "Sổ tra và ba nơi", "y": "Thẻ đã xác thực vào sổ tra. Hệ thống, EndNote và Obsidian phải cùng nói một điều, kèm toàn văn và bản tiếng Việt.",
     "cong_cu": ["doi_chieu_ba_noi.py", "nap_endnote_chu_de.py", "xuat_obsidian.py", "so_do_phu_van_de.py", "ban_moi_chua_vao_so.py", "liet_ke_the_trung_hub.py", "dong_bo_cong_cu_hub.py"],
     "buoc": ["so hệ thống, EndNote và Obsidian", "xem sổ tra chậm hơn bảng bao nhiêu"], "so_do": ["ba_noi", "vao_so"], "do": ["ba_noi", "endnote", "vao_so"],
     "viec": r"ban_moi_chua_vao_so|ingest_dashboard|liet_ke_the_trung|endnote|obsidian|trich_dan_nguon|tom_tat_chung_cu"},
    {"id": "tra_kham", "chang": 2, "ten": "Tra tại phòng khám", "y": "Bác sĩ hỏi, sổ trả đúng thẻ đã duyệt. Ngoài phạm vi thì phải nói là chưa giám sát.",
     "cong_cu": ["tra_diem_kham.py", "cham_tra_diem_kham.py"],
     "buoc": ["tìm trong thẻ đã duyệt", "tra thêm khi sổ chưa có"], "so_do": ["tra_kham"], "do": ["tra_kham"], "viec": r"tra_diem_kham"},
]
CHANG = ["Thu nhận", "Thẩm định và kiểm", "Đưa vào dùng"]
# Câu việc nhắc nhiều công cụ: phòng hẹp nghĩa xét trước (việc thiếu PDF cũng nhắc EndNote).
THU_TU_XEP = ["toan_van", "thuoc", "quet", "tham_dinh", "dung_bang", "tra_kham", "dong_bo", "rut_bai"]
TEN_SO_DO_PHONG = {"quet": "Độ phủ của lượt quét", "hang_cho": "Chủ đề cần làm mới", "thuoc": "Cảnh báo thuốc", "toan_van": "Toàn văn", "tham_dinh": "Con số của khuyến cáo",
                   "rut_bai": "Lượt kiểm rút bài", "nhat_quan": "Nghiên cứu ghi khác nhau", "dung_bang": "Bảng đạt chuẩn", "duyet": "Thẻ tuần", "ba_noi": "Ba nơi", "vao_so": "Sổ tra",
                   "tra_kham": "Câu thử tại phòng khám"}
MAT = {"giam_sat": "Có theo dõi định kỳ", "quet": "Đã quét trong 35 ngày", "chuan": "Đạt chuẩn trình bày và nguồn", "toan_van": "Có toàn văn PDF",
       "ban_viet": "Có bản tiếng Việt chi tiết", "endnote": "Có trong EndNote", "obsidian": "Có trong Obsidian",
       "phai_sinh": "Bản đọc và Word còn mới", "hinh_anh": "Có hình ảnh thật"}

# ── Danh mục ĐÓNG các phép đo bấm chạy được. Chỉ đọc hoặc chỉ in; không việc nào duyệt, nạp sổ, ghi EndNote hay vault. ──
VIEC_CHAY_NGAY: Dict[str, Tuple[str, List[str]]] = {
    "do_tuoi": ("Đo độ mới của các chủ đề", ["tools/kiem_do_tuoi_chung_cu.py"]),
    "thuoc": ("Xem cảnh báo thuốc", ["tools/canh_bao_thuoc_khuyen_cao.py"]),
    "con_so": ("Đếm con số chưa đối chiếu", ["tools/con_so_khuyen_cao.py", "--cho-doc"]),
    "rut_bai": ("Đọc lượt kiểm rút bài gần nhất", ["tools/doc_ket_qua_rut_bai_kho.py"]),
    "nhat_quan": ("Xem nghiên cứu ghi khác nhau", ["tools/kiem_nhat_quan_lien_bang.py"]),
    "luot": ("Xem lượt điều phối gần nhất", ["tools/dieu_phoi_chung_cu.py", "trang-thai"]),
    "vao_so": ("Đo sổ tra chậm hơn bảng bao nhiêu", ["tools/ban_moi_chua_vao_so.py", "--do-phu"]),
    "ba_noi": ("So ba nơi", ["tools/doi_chieu_ba_noi.py"]),
    "endnote": ("Xem sức khoẻ EndNote", ["tools/endnote_suc_khoe.py"]),
    "tra_kham": ("Chấm lại sổ tra", ["tools/cham_tra_diem_kham.py", "-v"]),
    "lich": ("Xem lịch chạy nền", ["tools/kiem_lich_nen.py"]),
}


# ── Đọc cấu trúc ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _json(p: Path) -> Optional[Any]:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def cay_chinh() -> Path:
    """Gốc có dữ liệu thật: cây này, hoặc cây chính khai ở `git config ebm.cayChinh`."""
    def co(p: Path) -> bool:
        return (p / "EBM-Dashboards").is_dir() and (p / "state" / "hom-viec.json").is_file()
    if co(GOC_REPO):
        return GOC_REPO
    try:
        r = subprocess.run(["git", "-C", str(GOC_REPO), "config", "--get", "ebm.cayChinh"], capture_output=True, text=True,
                           encoding="utf-8", timeout=20)
        if r.stdout.strip() and co(Path(r.stdout.strip())):
            return Path(r.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    raise SystemExit("Không tìm thấy dữ liệu chứng cứ (EBM-Dashboards/, state/). Chạy ở cây chính hoặc thêm --goc <thư mục>.")


def doc_cau_truc(sync: Path = GOC_REPO / "sync") -> Dict[str, Any]:
    hc = json.loads((sync / "hien-chuong-chung-cu.json").read_text(encoding="utf-8"))
    lich = json.loads((sync / "lich-nen-ky-vong.json").read_text(encoding="utf-8"))
    phong = {p["ma"]: p for p in hc["phong"]}
    nha = {p["agent"]: p["ma"] for p in hc["phong"]}
    loai: Dict[str, List[str]] = {}
    for v in hc["loai_viec"].values():
        loai.setdefault(v["agent"], []).append(v["ten"])
    return {
        "chang": CHANG, "mat": MAT, "dieu_phoi": DIEU_PHOI,
        "khau": [{**{k: x[k] for k in ("id", "chang", "ten", "y", "cong_cu", "buoc", "do")}, "agent": phong[x["id"]]["agent"], "so_tay": phong[x["id"]]["so_tay"]} for x in KHAU],
        "agent": [{"id": i, "ten": t, "mo_ta": m, "nha": nha.get(i), "viec_tuan": loai.get(i, [])} for i, (t, m) in TEN_AGENT.items()],
        "khong_duoc": hc["tham_quyen"]["khong"], "tran": hc["nhip"]["tran"], "ky_thu": hc["nhip"]["thu_nghiem"]["ky"],
        "lich": [{"id": t["id"], "cron": t["cron"]} for t in lich["tac_vu"]], "viec": {k: v[0] for k, v in VIEC_CHAY_NGAY.items()},
    }


# ── Đọc trạng thái ───────────────────────────────────────────────────────────────────────────────────────────────────
def _luc(s: Any) -> Optional[datetime]:
    """Giờ trong ảnh chụp; thiếu múi giờ thì là giờ máy. Đọc không được ⇒ None, không đoán."""
    try:
        d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d.astimezone()


def _so(d: Any, *duong: str) -> Optional[int]:
    """Lấy một số theo đường khoá; vắng hay không phải số ⇒ None (KHÔNG phải 0)."""
    for k in duong:
        d = d.get(k) if isinstance(d, dict) else None
    return d if isinstance(d, int) and not isinstance(d, bool) else None


def _do(luc: Any, han_ngay: float, chu: str, dat: Optional[int], tong: Optional[int] = None, ngay_bay_gio: Optional[datetime] = None,
        **them: Any) -> Optional[Dict[str, Any]]:
    """Một số đo. `dat`/`tong`: bao nhiêu trên bao nhiêu; `thieu` > 0 nghĩa là khâu còn việc."""
    khi = _luc(luc)
    if khi is None or dat is None:
        return None
    cu = (ngay_bay_gio or datetime.now().astimezone()) - khi > timedelta(days=han_ngay)
    return {"luc": khi.isoformat(timespec="minutes"), "cu": cu, "chu": chu, "so": dat, "tong": tong,
            "thieu": them.pop("thieu", (tong - dat) if tong is not None else 0), "ghi": [g for g in them.pop("ghi", []) if g], **them}


def do_khau(goc: Path, lenh: Dict[str, Any], bay_gio: Optional[datetime] = None) -> Dict[str, Optional[Dict[str, Any]]]:
    """Số đo của từng khâu, đọc từ ảnh chụp. Vắng một ảnh chụp ⇒ khâu đó None. `lenh`: kết quả ba lệnh đo nhanh."""
    st = goc / "state"
    sdp, thuoc, hang = _json(st / "so-do-phu-van-de.json"), _json(st / "canh-bao-thuoc-khuyen-cao.json"), _json(st / "hang-cho-ban-noi-tiep.json")
    nq, bn, tk = _json(st / "nhat-quan-lien-bang.json"), _json(st / "doi-chieu-ba-noi.json"), _json(st / "cham-tra-diem-kham.json")
    oat = _json(st / "o-an-toan-thuoc.json")

    def mat(ten: str, chu: str, *phu: Tuple[str, str]) -> Optional[Dict[str, Any]]:
        o = lambda t, k: _so(sdp, "tong_hop", "dem", t, k)  # noqa: E731
        bo = [ten, *(t for t, _ in phu)]
        if any(o(t, k) is None for t in bo for k in ("du", "thieu", "khong_do")):
            return None
        return _do(sdp.get("do_luc"), 2, chu, o(ten, "du"), o(ten, "du") + o(ten, "thieu") + o(ten, "khong_do"), bay_gio,
                   thieu=sum(o(t, "thieu") + o(t, "khong_do") for t in bo),
                   ghi=[f"{c}: {o(t, 'du')} trên {o(t, 'du') + o(t, 'thieu') + o(t, 'khong_do')}" for t, c in phu])

    kq: Dict[str, Optional[Dict[str, Any]]] = {i: None for i in TEN_SO_DO_PHONG}
    kq["quet"] = mat("quet", "vấn đề đã quét trong 35 ngày", ("giam_sat", "Vấn đề có chủ đề giám sát"))
    kq["toan_van"] = mat("toan_van", "vấn đề đủ toàn văn cho mục Áp dụng")
    kq["dung_bang"] = mat("chuan", "bảng đạt chuẩn trên đúng bản đang dùng", ("phai_sinh", "Bảng có bản đọc và Word còn mới"))
    if isinstance(thuoc, dict) and isinstance(thuoc.get("canh_bao"), list):
        n = len(thuoc["canh_bao"])
        kq["thuoc"] = _do(thuoc.get("luc"), 8, "cảnh báo chạm thuốc trong khuyến cáo, 180 ngày qua", n, None, bay_gio,
                          ghi=[f"Bảng còn mục Áp dụng thiếu ô an toàn: {len(oat['thieu'])} (đo ngày {oat.get('ngay')})"
                               if isinstance(oat, dict) and isinstance(oat.get("thieu"), dict) else ""])
    if isinstance(hang, dict):
        kq["hang_cho"] = _do((hang.get("nguon_ung_vien") or {}).get("do_luc"), 35, "chủ đề có bảng cũ hơn chứng cứ mới", _so(hang, "so_phieu"), None,
                             bay_gio, thieu=_so(hang, "so_phieu"))
    cs = sdp.get("con_so") if isinstance(sdp, dict) else None
    if all(_so(cs, k) is not None for k in ("apply", "cho_doc", "cho_doi_chieu", "khong")):
        no = cs["cho_doc"] + cs["cho_doi_chieu"]
        kq["tham_dinh"] = _do(sdp.get("do_luc"), 2, "khuyến cáo Áp dụng đã xét con số", cs["apply"] - no, cs["apply"], bay_gio, thieu=no,
                              ghi=[f"Trong đó {cs['khong']} mục bài gốc không có con số, chỉ nêu cơ sở áp dụng"])
    rb = lenh.get("rut_bai")
    if isinstance(rb, dict) and _so(rb, "ma") is not None:
        con = _so(bn, "bang", "dem", "rut_bai_con_apply")
        kq["rut_bai"] = _do(rb.get("luc"), 35, "lần kiểm cả kho gần nhất " + ("có phát hiện phải xem" if rb["ma"] else "không có phát hiện"), rb["ma"], None,
                            bay_gio, thieu=int(rb["ma"] != 0), an_so=True, khan=bool(con),
                            ghi=[f"Khuyến cáo Áp dụng còn dựa vào bài đã rút: {con}" if con is not None else "Chưa đo được khuyến cáo nào còn dựa vào bài đã rút"])
    if isinstance(nq, dict) and all(isinstance(nq.get(k), list) for k in ("lech", "cu", "moi")):
        kq["nhat_quan"] = _do(nq.get("ngay"), 8, "nghiên cứu được các bảng ghi khác nhau", len(nq["lech"]), None, bay_gio,
                              thieu=len(nq["lech"]) + len(nq["cu"]) + len(nq["moi"]),
                              ghi=[f"Mục còn dẫn hướng dẫn cũ: {len(nq['cu'])}", f"Hướng dẫn mới chưa vào sổ: {len(nq['moi'])}"])
    the = the_tuan(goc, bay_gio)
    if the:
        kq["duyet"] = _do(the["luc"], 8, f"thẻ của gói {the['ten']} đã có quyết định", the["da"], the["tong"], bay_gio)
    vs = lenh.get("vao_so")
    if _so(vs, "muc_chua_vao_so") is not None and _so(vs, "ap_dung_chua_vao_so") is not None:
        lech = sum(_so(vs, k) or 0 for k in ("the_khac_quyet_dinh", "the_khac_muc", "the_khac_cach_lam"))
        kq["vao_so"] = _do(lenh.get("luc"), 2, "mục của bảng hiện hành chưa vào sổ", vs["muc_chua_vao_so"], None, bay_gio, thieu=vs["muc_chua_vao_so"] + lech,
                           ghi=[f"Trong đó mục Áp dụng: {vs['ap_dung_chua_vao_so']}", f"Thẻ trong sổ khác bảng hiện hành: {lech}"])
    d = (bn or {}).get("bang", {}).get("dem") if isinstance(bn, dict) else None
    if isinstance(d, dict) and d and all(_so(d, k) is not None for k in d):
        kq["ba_noi"] = _do(bn.get("do_luc"), 2, "nguồn Áp dụng khớp cả ba nơi", _so(d, "dong_bo"), sum(d.values()), bay_gio,
                           ghi=[f"{c}: {_so(sdp, 'tong_hop', 'dem', t, 'thieu')} vấn đề thiếu" if _so(sdp, "tong_hop", "dem", t, "thieu") is not None else ""
                                for t, c in (("ban_viet", "Bản tiếng Việt"), ("hinh_anh", "Hình ảnh"))])
    dau = (tk or {}).get("the_dau") if isinstance(tk, dict) else None
    if _so(dau, "tong") is not None and _so(dau, "sai_im_lang") is not None:
        kq["tra_kham"] = _do(tk.get("do_luc"), 8, "câu thử ra đúng thẻ hoặc nói rõ chưa có", dau["tong"] - dau["sai_im_lang"], dau["tong"], bay_gio,
                             ghi=[f"Trả sai thẻ mà không nói: {dau['sai_im_lang']} câu", f"Sổ có thẻ mà báo chưa có: {_so(dau, 'co_ma_noi_chua_co')} câu",
                                  f"Sổ đang giữ {_so(tk, 'so_the')} thẻ"])
    return kq


def the_tuan(goc: Path, bay_gio: Optional[datetime] = None) -> Optional[Dict[str, Any]]:
    """Gói thẻ tuần mới nhất: bao nhiêu thẻ bác sĩ đã quyết. Đếm bằng chính công cụ ghi quyết định, đọc trực tiếp nên số luôn mới."""
    goi = DT.goi_moi_nhat(goc / "queue")
    try:
        the, chua = DT.chua_quyet(goi, goc / "state" / "duyet-the-tuan.jsonl") if goi else ([], [])
    except OSError:
        return None
    return {"ten": goi.stem[-3:], "tong": len(the), "da": len(the) - len(chua),
            "luc": (bay_gio or datetime.now().astimezone()).isoformat()} if the else None


def xep_viec(hom: Any, giu_goc: bool = False) -> Dict[str, List[Dict[str, Any]]]:
    """Việc trong hòm việc → khâu. Việc chuẩn bị gói duyệt là bản lặp của việc bác sĩ nên bỏ; không thuộc khâu nào thì vào `ngoai`."""
    mau = {k["id"]: re.compile(k["viec"], re.I) for k in KHAU}
    uq = TN.uy_quyen()
    ra: Dict[str, List[Dict[str, Any]]] = {**{k["id"]: [] for k in KHAU}, "ngoai": []}
    for v in hom.get("viec", []) if isinstance(hom, dict) else []:
        viec, lenh = str(v.get("viec") or ""), str(v.get("lenh") or "")
        if viec.startswith("[NTD-00") or lenh.startswith("git "):  # bản lặp của việc bác sĩ · việc dọn kho mã
            continue
        k = next((i for i in THU_TU_XEP if mau[i].search(lenh) or mau[i].search(viec)), "ngoai")
        g = v.get("goi") if isinstance(v.get("goi"), dict) else {}
        ai = {"👤": "bac_si", "🛎": "phien"}.get(v.get("ai"), "may")
        ra[k].append({**({"goc": v} if giu_goc else {}), "ai": ai, "phan": TN.phan_xu(ai, v.get("loai"), viec + " " + lenh, (g.get("bon_tru") or {}).get("san_sang_quyet") is True, uq), "uu": v.get("uu") if isinstance(v.get("uu"), int) else 9, "viec": viec,
                      "lenh": lenh, "khuyen_nghi": str(g.get("khuyen_nghi") or ""), "he_qua": str(g.get("he_qua") or ""), "han": str(g.get("han") or "")})
    for ds in ra.values():
        ds.sort(key=lambda x: (list(TN.PHAN).index(x["phan"]), x["uu"]))
    return ra


def trang_thai_khau(do: List[Optional[Dict[str, Any]]], viec: List[Dict[str, Any]], hom_con_han: bool) -> str:
    """Một màu cho một phòng. Thiếu một số đo, số đo cũ hay hòm việc cũ ⇒ không bao giờ «đạt»."""
    if any(d and d.get("khan") for d in do):
        return "khan"
    if any(v["phan"] == "xac_thuc" and v["uu"] <= 1 for v in viec):
        return "can_quyet"
    if not do or None in do:
        return "khong_do"
    if any(v["phan"] == "xac_thuc" for v in viec):
        return "cho_bac_si"
    if any(d["cu"] for d in do) or not hom_con_han:
        return "so_cu"
    return "con_viec" if viec or any(d["thieu"] for d in do) else "dat"


def chu_de(goc: Path) -> List[Dict[str, Any]]:
    """Mỗi vấn đề một dòng: câu hỏi, ngày bản đang dùng, chín mặt."""
    s = _json(goc / "state" / "so-do-phu-van-de.json")
    ra = []
    for v in s.get("van_de", []) if isinstance(s, dict) else []:
        if isinstance(v, dict) and v.get("khoa") and isinstance(v.get("truc"), dict):
            ra.append({"id": v["khoa"], "hoi": ND.ten_van_de(v) or v["khoa"], "ngay": str(v.get("ngay") or ""), "tep": str(v.get("tep") or ""), "so_ban": v.get("so_ban"),
                       "mat": {m: [(v["truc"].get(m) or {}).get("tt", "khong_do"), (v["truc"].get(m) or {}).get("ly_do", "")] for m in MAT}})
    return ra


def noi_dung(goc: Path) -> Dict[str, Any]:
    """Hồ sơ của tám phòng. Thẻ tuần nào chưa quyết thì hỏi chính công cụ ghi quyết định."""
    goi = DT.goi_moi_nhat(goc / "queue")

    def chua() -> Optional[List[str]]:
        try:
            return DT.chua_quyet(goi, goc / "state" / "duyet-the-tuan.jsonl")[1] if goi else None
        except OSError:
            return None
    return ND.dung(goc, goi, chua)


def _dong_van_de(goc: Path) -> List[Dict[str, Any]]:
    s = _json(goc / "state" / "so-do-phu-van-de.json")
    return [v for v in (s.get("van_de") or [] if isinstance(s, dict) else []) if isinstance(v, dict) and v.get("khoa") and v.get("tep")]


def mach_cua(goc: Path, khoa: str, muc: Optional[str] = None) -> Optional[Dict[str, Any]]:
    v = next((v for v in _dong_van_de(goc) if v["khoa"] == khoa), None)
    return MC.dung_mach(goc, v, muc) if v else None


def _chay_json(goc: Path, doi_so: List[str]) -> Optional[Any]:
    """Một phép đo chỉ đọc, lấy JSON. Mã thoát khác 0 là kết quả của phép đo, không phải hỏng."""
    try:
        r = subprocess.run([NC.trinh_python(), "-B", *doi_so], cwd=str(goc), capture_output=True, text=True, encoding="utf-8", timeout=HET_GIO,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
        return json.loads(r.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def do_lenh(goc: Path) -> Dict[str, Any]:
    """Hai số không có ảnh chụp sẵn: sổ tra chậm bao nhiêu, lượt kiểm rút bài gần nhất. Lưu lại cho lần dựng sau."""
    with ThreadPoolExecutor(max_workers=2) as n:
        a = n.submit(_chay_json, goc, ["tools/ban_moi_chua_vao_so.py", "--do-phu", "--json"])
        b = n.submit(_chay_json, goc, ["tools/doc_ket_qua_rut_bai_kho.py", "--json"])
        kq = {"luc": datetime.now().astimezone().isoformat(timespec="minutes"), "vao_so": a.result(), "rut_bai": b.result()}
    viec = [v for k, ds in xep_viec(_json(goc / "state" / "hom-viec.json")).items() if k != "ngoai" for v in ds]
    if viec:  # không đọc được hòm việc thì giữ nguyên sổ ngày mở
        p = goc / "state" / TN.SO_NGAY_MO
        NC._ghi(p, json.dumps(TN.cap_nhat_ngay_mo(_json(p) or {}, viec, datetime.now().astimezone()), ensure_ascii=False, indent=1))
    NC._ghi(goc / "state" / TEN_SO_DO, json.dumps(kq, ensure_ascii=False, indent=1))
    return kq


def ky_toi(cron: str, tu: datetime) -> Optional[str]:
    """Kỳ kế tiếp của một tác vụ (chỉ ba dạng cron mà lịch của hệ dùng). Dạng lạ ⇒ None."""
    m = re.fullmatch(r"(\d+) (\d+) (\*|\d+-\d+) \* (\*/7|\d)", cron)
    if not m:
        return None
    phut, gio, ngay, thu = int(m[1]), int(m[2]), m[3], m[4]
    a, b = (1, 31) if ngay == "*" else map(int, ngay.split("-"))
    thu_py = 6 if thu == "*/7" or thu in "07" else int(thu) - 1
    for i in range(70):
        d = (tu + timedelta(days=i)).replace(hour=gio, minute=phut, second=0, microsecond=0)
        if d > tu and a <= d.day <= b and d.weekday() == thu_py:
            return d.isoformat(timespec="minutes")
    return None


def dung_du_lieu(goc: Path, ct: Optional[Dict[str, Any]] = None, may: Optional[Dict[str, Any]] = None, bay_gio: Optional[datetime] = None) -> Dict[str, Any]:
    bg = bay_gio or datetime.now().astimezone()
    lenh = _json(goc / "state" / TEN_SO_DO)
    hom = _json(goc / "state" / "hom-viec.json")
    luc = _luc(hom.get("sinh_luc")) if isinstance(hom, dict) else None
    con_han = luc is not None and bg - luc <= timedelta(days=2)
    do, viec = do_khau(goc, lenh if isinstance(lenh, dict) else {}, bg), xep_viec(hom)
    ct = ct or doc_cau_truc()
    moi = [v for ds in viec.values() for v in ds]
    TN.gan_so_ngay(moi, _json(goc / "state" / TN.SO_NGAY_MO) or {}, bg)
    BC.gan(goc, moi)
    return {"dung_luc": bg.isoformat(timespec="minutes"), "thu_muc": str(goc), "cau_truc": ct, "may": may,
            "hom_luc": luc.isoformat(timespec="minutes") if luc else None, "ngoai": len(viec["ngoai"]),
            "khau": {k["id"]: {"tt": trang_thai_khau([do[i] for i in k["so_do"]], viec[k["id"]], con_han), "viec": viec[k["id"]],
                               "do": [{"ten": TEN_SO_DO_PHONG[i], **(do[i] or {"trong": True})} for i in k["so_do"]]} for k in KHAU},
            "noi_dung": noi_dung(goc), "the_tuan": BC.the_tuan(goc),
            "mach": MC.dang_nghi(goc, _dong_van_de(goc)),
            "ket_luan": [{k: d.get(k) for k in ("ma", "luc", "cau_hoi", "ket_luan", "do_chac", "tu_quyet")} for d in TD.doc_so(goc)[-8:]][::-1],
            "ky_toi": {t["id"]: ky_toi(t["cron"], bg) for t in ct["lich"]}, "chu_de": chu_de(goc)}


def dung_trang(du_lieu: Dict[str, Any]) -> str:
    khuon, canh = MAU.read_text(encoding="utf-8"), CANH.read_text(encoding="utf-8")
    if khuon.count(CHO_CANH) != 1 or "</script" in canh.lower():
        raise ValueError("khuôn trang hoặc cảnh 3D không hợp lệ")
    return NC.dung_trang(du_lieu, khuon.replace(CHO_CANH, canh))


# ── Máy chủ của bản đồ sống ──────────────────────────────────────────────────────────────────────────────────────────
NGUON = ["state/canh-bao-thuoc-da-doi-chieu.jsonl", "EBM-Dashboards/.so-xac-minh-nguon.json", "state/so-do-phu-van-de.json", "state/canh-bao-thuoc-khuyen-cao.json", "state/hang-cho-ban-noi-tiep.json", "state/nhat-quan-lien-bang.json",
         "state/doi-chieu-ba-noi.json", "state/cham-tra-diem-kham.json", "state/o-an-toan-thuoc.json", "state/hom-viec.json", "state/duyet-the-tuan.jsonl",
         "state/" + TEN_SO_DO, "state/" + TN.SO_NGAY_MO, "state/" + BC.SO_LOI, "state/chi-muc-ban-hien-hanh.json", TD.SO, "queue"]
NGUON_LENH = ["state/hom-viec.json", "EBM_MASTER/EBM_MASTER.json", "state/chi-muc-ban-hien-hanh.json", "state/kiem-rut-bai-kho.log"]


def dau(goc: Path, ds: List[str]) -> str:
    """Dấu của các tệp nguồn: cỡ và giờ sửa, không đọc nội dung."""
    ra = []
    for t in ds:
        try:
            s = (goc / t).stat()
            ra.append(f"{t}|{s.st_size}|{s.st_mtime_ns}")
        except OSError:
            ra.append(t + "|-")
    return "\n".join(ra)


def tao_may_chu(goc: Path, cong_mang: int = 0) -> ThreadingHTTPServer:
    """Máy chủ chỉ nghe 127.0.0.1; việc gì cũng phải mang mã phiên nằm trong trang do chính nó phát."""
    ct = doc_cau_truc()
    ma_phien = secrets.token_urlsafe(24)
    khoa, viec, giao = threading.Lock(), {}, GV.GiaoViec(goc)
    nho: Dict[str, Any] = {"dau": None, "dl": None}

    def du_lieu() -> Dict[str, Any]:
        with khoa:
            d = dau(goc, [*NGUON, *(p.relative_to(goc).as_posix() for p in (goc / "queue").glob("tuan-*.md"))]) + datetime.now().strftime("|%Y%m%d%H")  # sang giờ mới thì tính lại hạn của số đo
            if nho["dau"] != d:
                nho.update(dl=dung_du_lieu(goc, ct), dau=d)
            return nho["dl"]

    def _chay(ma: str, ds: List[str]) -> None:
        try:
            r = subprocess.run([NC.trinh_python(), "-B", *ds], cwd=str(goc), capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=HET_GIO, env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
            ra = {"xong": True, "ma": r.returncode, "van_ban": (r.stdout.strip() or r.stderr.strip())[:20000]}
        except (OSError, subprocess.SubprocessError) as e:
            ra = {"xong": True, "ma": -1, "van_ban": f"Không chạy được: {type(e).__name__}"}
        with khoa:
            viec[ma].update(ra)

    class XuLy(BaseHTTPRequestHandler):
        def log_message(self, *a: Any) -> None:
            pass

        def _tra(self, ma: int, than: Any, loai: str = "application/json", **them: str) -> None:
            b = than if isinstance(than, bytes) else (than if isinstance(than, str) else json.dumps(than, ensure_ascii=False)).encode("utf-8")
            self.send_response(ma)
            for k, v in {"Content-Type": loai + "; charset=utf-8", "Content-Length": str(len(b)), "Cache-Control": "no-store", "X-Frame-Options": "DENY",
                         "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff", **them}.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b)

        def _dung_chu(self) -> bool:
            chu = f"127.0.0.1:{self.server.server_address[1]}"
            return self.headers.get("Host") == chu and self.headers.get("Origin") in (None, f"http://{chu}")

        def _co_ma(self) -> bool:
            return secrets.compare_digest((self.headers.get("X-Ma-Phien") or "").encode("utf-8"), ma_phien.encode("ascii"))

        def do_GET(self) -> None:
            if not self._dung_chu():
                return self._tra(403, {"loi": "Sai địa chỉ."})
            if self.path == "/":
                return self._tra(200, dung_trang({**du_lieu(), "may": {"ma": ma_phien, "ban": ban_trang()}}), "text/html")
            if self.path.startswith("/bang/"):  # mở bảng chứng cứ; hộp cát để trang đó không gọi được máy chủ này
                ten = unquote(self.path[6:])
                p = goc / "EBM-Dashboards" / ten
                if ten in {c["tep"] for c in du_lieu()["chu_de"]} and p.is_file():
                    return self._tra(200, p.read_bytes(), "text/html", **{"Content-Security-Policy": "sandbox allow-scripts allow-popups allow-modals"})
                return self._tra(404, {"loi": "Không có bảng này."})
            if not self._co_ma():
                return self._tra(403, {"loi": "Trang đã cũ. Tải lại bản đồ."})
            if self.path.startswith("/mach?"):
                q = parse_qs(self.path[6:])
                m = mach_cua(goc, (q.get("cd") or [""])[0], (q.get("muc") or [None])[0])
                return self._tra(200, m) if m else self._tra(404, {"loi": "Không đọc được bảng chứng cứ của vấn đề này."})
            m = re.fullmatch(r"/viec/([0-9a-f]{12})", self.path)
            if m:
                with khoa:
                    v = dict(viec.get(m[1]) or {})
                return self._tra(200, v) if v else self._tra(404, {"loi": "Không có việc này."})
            m = re.fullmatch(r"/giao/([0-9a-f]{12})(?:\?tu=(\d{1,9}))?", self.path)
            if m:
                v = giao.xem(m[1], int(m[2] or 0))
                if v:  # câu trả lời nào có hồ sơ bảy bước thì nêu, không có thì trang nói rõ chưa phải kết luận
                    tu = datetime.now().astimezone() - timedelta(seconds=v["giay"] + 5)
                    v["ho_so"] = [{k: d.get(k) for k in ("ma", "ket_luan", "do_chac", "tu_quyet")} for d in TD.doc_so(goc) if (_luc(d.get("luc")) or tu) > tu]
                return self._tra(200, v) if v else self._tra(404, {"loi": "Không có việc này."})
            if self.path.startswith("/doc?"):
                try:
                    return self._tra(200, BC.doc_tep(goc, (parse_qs(self.path[5:]).get("tep") or [""])[0]))
                except (OSError, ValueError) as e:
                    return self._tra(404, {"loi": str(e) if isinstance(e, ValueError) else "Tệp chưa tải về máy."})
            if self.path == "/lich-su":
                return self._tra(200, {"viec": BC.da_giao(giao)})
            if self.path == "/trang-thai":
                d = du_lieu()
                return self._tra(200, {**{k: d[k] for k in ("dung_luc", "hom_luc", "ngoai", "khau", "noi_dung", "ket_luan", "ky_toi", "chu_de", "the_tuan")}, "ban": ban_trang(), "dang_giao": giao.dang_chay()})
            return self._tra(404, {"loi": "Không có trang này."})

        def do_POST(self) -> None:
            if not (self._dung_chu() and self._co_ma()):
                return self._tra(403, {"loi": "Trang đã cũ hoặc không phải của máy chủ này. Mở lại bản đồ."})
            try:
                dai = int(self.headers.get("Content-Length") or 0)
                m = re.fullmatch(r"/giao/([0-9a-f]{12})/dung", self.path)
                if m:
                    return self._tra(200, {"da_dung": giao.dung(m[1])})
                if self.path not in ("/viec", "/giao", "/the-tuan", "/tra-loi") or not 0 < dai < 40000:
                    raise ValueError("Yêu cầu không hợp lệ.")
                yc = json.loads(self.rfile.read(dai).decode("utf-8"))
                if not isinstance(yc, dict):
                    raise ValueError("Yêu cầu không hợp lệ.")
                if self.path == "/the-tuan":
                    return self._tra(200, {"da_ghi": BC.ghi_the(goc, yc)})
                if self.path == "/tra-loi":
                    ds = [v for k in du_lieu()["khau"].values() for v in k["viec"]]
                    return self._tra(200, {"da_ghi": BC.ghi_loi(goc, yc, ds)})
                if self.path == "/giao":
                    pham_vi = yc.get("study") or CA_HE
                    if pham_vi not in {CA_HE, *(c["id"] for c in du_lieu()["chu_de"])} or (yc.get("tiep") is None and yc.get("agent") != DIEU_PHOI):
                        raise ValueError("Mọi việc giao qua điều phối tổng, theo chủ đề có trong hệ.")
                    return self._tra(202, {"id": giao.giao(yc.get("agent"), pham_vi, yc.get("loi"), yc.get("tiep"))})
                if not isinstance(yc.get("viec"), str) or yc["viec"] not in VIEC_CHAY_NGAY:
                    raise ValueError("Việc này không nằm trong danh mục chạy từ bản đồ.")
            except (json.JSONDecodeError, UnicodeDecodeError):
                return self._tra(400, {"loi": "Yêu cầu không đọc được."})
            except ValueError as e:
                return self._tra(400, {"loi": str(e)})
            with khoa:
                ma = next((k for k, v in viec.items() if v["viec"] == yc["viec"] and not v["xong"]), None)
                if ma is None:
                    if sum(not v["xong"] for v in viec.values()) >= 3:
                        return self._tra(429, {"loi": "Đang có ba phép đo chạy. Đợi một phép đo xong rồi bấm lại."})
                    ma = secrets.token_hex(6)
                    viec[ma] = {"viec": yc["viec"], "xong": False}
                    threading.Thread(target=_chay, args=(ma, VIEC_CHAY_NGAY[yc["viec"]][1]), daemon=True).start()
            return self._tra(202, {"id": ma})

    may = ThreadingHTTPServer(("127.0.0.1", cong_mang), XuLy)
    may.giao = giao
    may.ranh = lambda: not giao.dang_chay() and all(v["xong"] for v in list(viec.values())) and not BC.BS._MOT_HOP.locked()
    return may


# ── Luôn mới: mã đổi thì tự mở lại, khuôn trang đổi thì trang tự tải lại, hòm việc cũ thì tự đo lại ──────────────────────
MA_NGUON = ["mach_chung_cu.py", "noi_dung_phong_chung_cu.py", "dieu_phoi_tong_chung_cu.py", "tham_dinh_bay_buoc.py", "ghi_duyet_the_tuan.py", "quyet_dinh_cho.py"]


def _bam_tep(ds: List[Path]) -> str:
    h = hashlib.sha256()
    for p in ds:
        try:
            h.update(p.name.encode("utf-8") + p.read_bytes())
        except OSError:
            h.update(b"-")
    return h.hexdigest()[:16]


def ban_trang() -> str:
    """Bản của khuôn trang và cảnh. Trang đang mở thấy số này đổi thì tự tải lại."""
    return _bam_tep([MAU, CANH, *sorted((_O_DAY / "ban_do_3d_thu_vien").glob("*.js"))])


def ban_ma() -> str:
    """Bản của mã máy chủ, tính theo nội dung: OneDrive chạm giờ sửa tệp thì không coi là đổi."""
    return _bam_tep([*sorted(_O_DAY.glob("ban_do_3d*.py")), *(_O_DAY / t for t in MA_NGUON), _O_DAY.parent / "sync" / "hien-chuong-chung-cu.json"])


def ma_chay_duoc() -> bool:
    """Bản mới có nạp được không. Đang kéo dở hay mã hỏng ⇒ giữ bản đang chạy."""
    try:
        return subprocess.run([sys.executable, "-B", str(_O_DAY / "ban_do_3d_chung_cu.py"), "--help"], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def canh_ma(may: Any, dung: threading.Event, ban: Callable[[], str] = ban_ma, thu: Callable[[], bool] = ma_chay_duoc, nhip: float = 30) -> None:
    """Mã đổi, đứng yên một nhịp, nạp được và không việc nào đang chạy ⇒ dừng máy chủ với cờ `mo_lai`; `main` mở lại bằng bản mới."""
    dau_, truoc, hong = ban(), None, None
    while not dung.wait(nhip):
        moi = ban()
        if moi != dau_ and moi == truoc and moi != hong and may.ranh():
            if thu():
                may.mo_lai = True
                may.shutdown()
                return
            hong = moi
        truoc = moi


def lam_moi_hom_viec(goc: Path) -> None:
    """Hòm việc chỉ được đo lại khi mở phiên Claude; bản đồ mở cả ngày nên tự nhắc. Công cụ tự xét cũ hay mới, có khoá, chạy nền."""
    subprocess.run([NC.trinh_python(), "-B", "tools/hom_viec_mot_cua.py", "--doc", "--lam-moi-nen"], cwd=str(goc), capture_output=True, timeout=120)


def canh_hom_viec(goc: Path, dung: threading.Event, lam: Callable[[Path], None] = lam_moi_hom_viec, nhip: float = 1800) -> None:
    while True:
        try:
            lam(goc)
        except Exception:  # noqa: BLE001 — một lượt nhắc hỏng không được làm chết việc canh; số cũ vẫn bị trang nói là cũ
            pass
        if dung.wait(nhip):
            return


def canh_nguon(goc: Path, dung: threading.Event, do: Callable[[Path], Any] = do_lenh, nhip: float = 20, nghi: float = 600) -> None:
    """Sổ cái hay chỉ mục bảng đổi ⇒ chạy lại hai lệnh đo, cách nhau ít nhất `nghi` giây."""
    cu = None
    while True:
        moi = dau(goc, NGUON_LENH)
        if moi != cu:
            cu = moi
            try:
                do(goc)
            except Exception:  # noqa: BLE001 — một lượt đo hỏng không được làm chết việc canh
                pass
            if dung.wait(nghi):
                return
        elif dung.wait(nhip):
            return


def main(argv: Optional[List[str]] = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Bản đồ 3D điều hành hệ cập nhật chứng cứ (chỉ đọc số đo; không duyệt, không nạp sổ).")
    ap.add_argument("--mo", action="store_true", help="mở bản đồ sống trên máy này")
    ap.add_argument("--khong-do", action="store_true", help="dùng số đo đã lưu, không chạy lại hai lệnh đo")
    ap.add_argument("--khong-trinh-duyet", action="store_true", help="với --mo: không tự mở trình duyệt")
    ap.add_argument("--cong-mang", type=int, default=CONG_MANG, help="với --mo: cổng mạng; giữ một số để tab đã ghim luôn mở lại được (0: tự chọn)")
    ap.add_argument("--goc", type=Path, help="thư mục chứa EBM-Dashboards/ và state/")
    a = ap.parse_args(argv)
    goc = (a.goc or cay_chinh()).resolve()
    if not a.mo and not a.khong_do:
        do_lenh(goc)
    dl = dung_du_lieu(goc)
    NC._ghi(goc / TEN_TRANG, dung_trang(dl))
    for k in dl["cau_truc"]["khau"]:
        v = dl["khau"][k["id"]]
        so = "; ".join("chưa đo được " + d["ten"].lower() if d.get("trong") else f"{d['so']}{'/' + str(d['tong']) if d['tong'] is not None else ''} {d['chu']}" for d in v["do"])
        print(f"- {k['ten']}: {v['tt']}, {so}, {len(v['viec'])} việc")
    print(f"Đã dựng {goc / TEN_TRANG}")
    if not a.mo:
        return 0
    may, dia_chi = NC.BS.mo_may_chu(lambda cong: tao_may_chu(goc, cong), a.cong_mang, DAU_HIEU)
    if not a.khong_trinh_duyet:
        webbrowser.open(dia_chi)
    if may is None:
        print(f"Bản đồ đang chạy sẵn ở {dia_chi} — đã mở lại trang đó, cửa sổ này đóng được.", flush=True)
        return 0
    print(f"Bản đồ đang mở ở {dia_chi} — đóng cửa sổ này (hoặc Ctrl+C) để tắt.", flush=True)
    dung = threading.Event()
    threading.Thread(target=canh_nguon, args=(goc, dung), daemon=True).start()
    threading.Thread(target=canh_hom_viec, args=(goc, dung), daemon=True).start()
    if os.name != "nt":  # Windows không thay được chính tiến trình đang chạy: mở lại bằng nút
        threading.Thread(target=canh_ma, args=(may, dung), daemon=True).start()

    def _tat(*_a: Any) -> None:  # đóng cửa sổ Terminal gửi SIGHUP: phải dừng agent đang chạy trước khi thoát
        raise KeyboardInterrupt
    for ten in ("SIGTERM", "SIGHUP"):
        if hasattr(signal, ten):
            signal.signal(getattr(signal, ten), _tat)
    try:
        may.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        dung.set()
        may.giao.dung_het()
        may.server_close()
    if getattr(may, "mo_lai", False):  # cùng số tiến trình, cùng địa chỉ: tab đã ghim không phải làm gì
        ds = [x for x in sys.argv[1:] if x != "--khong-trinh-duyet"]
        os.execv(sys.executable, [sys.executable, "-B", str(Path(__file__).resolve()), *ds, "--khong-trinh-duyet"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
