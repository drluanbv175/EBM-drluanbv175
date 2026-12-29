#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ban_do_3d_nghien_cuu.py — sinh BẢN ĐỒ 3D điều hành hệ nghiên cứu G0–G10 (bác sĩ yêu cầu 27/12/2026).

Bản đồ có năm tầng: người có thẩm quyền → điều phối tổng → điều phối cổng → cổng → agent chuyên trách.
CẤU TRÚC đọc thẳng từ mã của repo y khoa (không chép tay lần thứ hai):
  - nhiệm vụ, người chấm chéo, điểm quyết định, phân công tiêu chí: `tools/hoi_dong_cong.py`
  - vai ký cổng cứng: `tools/gate_contract.py::_GATE_REQUIRED_STAKEHOLDERS`
  - tên cổng, nguyên tắc riêng: `config/nguyen_tac_cong.json` · công cụ của agent: `config/phan_cong_cong_cu.json`
TRẠNG THÁI đọc từ ba phép đo CHỈ ĐỌC có sẵn: `buoc_dang_mo.py`, `hoi_dong_cong.py trach-nhiem`, `ky_mot_lan.py --cho-tham-dinh`.
CÂU CHỜ BÁC SĨ đọc sống từ sổ `quyet_dinh_cho.py`, chung với hòm việc và nút xác thực.
Không đo được thì ghi «chưa đo được», không bao giờ tô màu đạt. Công cụ này không ký, không mở, không chặn cổng.

Chạy:
  python3 tools/ban_do_3d_nghien_cuu.py            # dựng lại trang từ số đo gần nhất (vài giây)
  python3 tools/ban_do_3d_nghien_cuu.py --do       # đo sống mọi đề tài rồi dựng (nhiều phút)
  python3 tools/ban_do_3d_nghien_cuu.py --do --study <mã>
  python3 tools/ban_do_3d_nghien_cuu.py --mo       # mở bản đồ có nút «Chạy ngay» (hoặc bấm đúp «Ban Do 3D Nghien Cuu»)

VIỆC CỦA BÁC SĨ LÀM TRỌN TRÊN BẢN ĐỒ (bác sĩ 28/12/2026: «Các tác vụ được thực hiện một cách đầy đủ trên bàn đồ 3D»), ở
`ban_do_3d_bac_si.py`: đọc gói chờ xác thực và hồ sơ, xác thực, trả lời câu đang chờ, mở đề tài mới, xem lại việc đã giao.
Lời DONG-Y gõ ở hộp của hệ điều hành do chính công cụ xác thực hiện ra, không gõ trên trang; câu trả lời chỉ được ghi khi người bấm hộp xác nhận.

GIAO VIỆC TỪ BẢN ĐỒ (bác sĩ 27/12/2026: «Từ bản đồ có thể giao nhiệm vụ hay thực hiện tác vụ một cách trực tiếp»):
  - Giao ngay: agent chạy thật ở nền trên máy này, cảnh 3D đi theo từng bước thật (`ban_do_3d_giao_viec.py`).
  - Hoặc mở phiên riêng trong ứng dụng Claude (`claude://code/new`) đã điền sẵn lời giao.
  - Khi bản đồ đang mở (--mo), hồ sơ đề tài đổi thì máy tự đo lại và trang tự cập nhật.
  - Chạy ngay: chỉ các phép đo CHỈ ĐỌC ở `VIEC_CHAY_NGAY`, qua máy chủ nghe trên 127.0.0.1, có mã phiên. Trình duyệt
    gửi MÃ VIỆC, không gửi được câu lệnh. Không có việc nào ký, khoá, duyệt hay sửa hồ sơ.
Ra: BAN-DO-3D-NGHIEN-CUU.html và state/ban-do-3d-nghien-cuu.json ở gốc cây chính. Cả hai mang trạng thái đề tài thật
nên KHÔNG đưa vào git (kho công khai).
"""
from __future__ import annotations

import argparse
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
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from urllib.parse import parse_qs, urlsplit

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import ban_do_3d_bac_si as BS  # noqa: E402 — phần việc của bác sĩ làm ngay trên bản đồ
import ban_do_3d_giao_viec as GV  # noqa: E402 — chạy agent thật + canh hồ sơ đổi
import ban_do_3d_thuong_truc as TT  # noqa: E402 — khởi động cùng máy, tự lấy bản mới
import phieu_ban_do as PB  # noqa: E402 — phiếu bác sĩ điền trên bản đồ
import quyet_dinh_cho as QDC  # noqa: E402 — câu đang chờ bác sĩ, sổ chung với hòm việc và nút xác thực

GOC_REPO = Path(__file__).resolve().parents[1]
MAU = Path(__file__).resolve().with_name("ban_do_3d_nghien_cuu.mau.html")
TEN_TRANG = "BAN-DO-3D-NGHIEN-CUU.html"
TEN_SO_DO = "ban-do-3d-nghien-cuu.json"
THU_VIEN = Path(__file__).resolve().with_name("ban_do_3d_thu_vien")
CHO_DU_LIEU = "/*DU_LIEU_BAN_DO*/null"
CHO_MA = {"/*DOC_3D*/": "doc.js", "/*DIEN_3D*/": "dien.js", "/*PHIEU_3D*/": "phieu.js", "/*VONG_3D*/": "vong.js", "/*THU_VIEN_3D*/": "three-0.187.0.min.js",
         "/*PHONG_3D*/": "phong.js", "/*CANH_3D*/": "canh.js"}
HET_GIO_MOI_PHEP_DO = 900  # giây — chấm sống một cổng trên OneDrive có lúc mất vài phút
BAN_SO_DO = 5  # 5 từ 30/12/2026: số đo có thêm vòng tạp chí; đổi nghĩa của một trạng thái thì tăng số này: số đo kiểu cũ coi như chưa đo, không hiển thị sai nghĩa

VAI_NGUOI = {
    "PI": "Chủ nhiệm đề tài",
    "IRB": "Hội đồng Đạo đức",
    "STATISTICIAN": "Thống kê viên",
    "DATA_MANAGER": "Quản lý dữ liệu",
    "INDEPENDENT_PEER_REVIEWER": "Người phản biện ngoài",  # người thật ở G8; ba phản biện độc lập là agent, xem VAI_CHUNG
}
TEN_AGENT = {
    "an-toan-nghien-cuu": "An toàn người tham gia", "bien-so-nghien-cuu": "Bộ biến số", "binh-duyet": "Bình duyệt",
    "cau-hoi-nghien-cuu": "Câu hỏi nghiên cứu", "co-mau-nghien-cuu": "Cỡ mẫu", "co-van-tac-gia": "Cố vấn tác giả",
    "cong-cu-do-luong": "Công cụ đo lường", "dao-duc-dang-ky": "Đạo đức, đăng ký",
    "dien-giai-ket-qua": "Diễn giải kết quả", "hieu-dinh-song-ngu": "Hiệu đính song ngữ",
    "huong-dan-lam-sang": "Hướng dẫn lâm sàng", "ke-hoach-trien-khai": "Kế hoạch triển khai",
    "khoang-trong-nghien-cuu": "Khoảng trống nghiên cứu", "kiem-chung-trich-dan": "Kiểm chứng trích dẫn",
    "kinh-te-y-te": "Kinh tế y tế", "meta-phan-tich": "Phân tích gộp", "mo-hinh-tien-luong": "Mô hình tiên lượng",
    "nghien-cuu-dinh-tinh": "Nghiên cứu định tính", "nop-bai-phan-hoi": "Tạp chí",
    "phan-bien-doc-lap": "Đọc như phản biện ngoài", "phan-tich-thong-ke": "Phân tích thống kê",
    "quan-ly-du-lieu": "Quản lý dữ liệu", "so-cai-ghi-nho": "Sổ cái, ghi nhớ",
    "tham-dinh-phe-binh": "Thẩm định phê bình", "thiet-ke-nghien-cuu": "Thiết kế nghiên cứu",
    "thong-ke-vien-phan-bien": "Rà thống kê", "thu-thu-tai-lieu": "Thủ thư tài liệu",
    "tong-quan-y-van": "Tổng quan y văn", "trich-xuat-y-van": "Trích xuất y văn", "viet-ban-thao": "Viết bản thảo",
}
# Bác sĩ 30/12/2026: «Hoàn thiện một Agent và một bàn về vấn đề tạp chí», «Phải đảm bảo một vòng khép kín». Một bàn duy nhất thêm vào phòng,
# vì việc tạp chí đi tiếp sau G10 (nộp, chờ, phản biện, đăng, bài học) mà mười một bàn cổng không có chỗ. Khâu nào do công cụ này đo.
AGENT_TAP_CHI, DO_TAP_CHI = "nop-bai-phan-hoi", "tools/vong_tap_chi.py"
# Vai dùng chung cho mọi cổng — đứng ở tầng điều phối, không phải agent nhiệm vụ của một cổng.
VAI_CHUNG = {
    # bác sĩ 27/12/2026: ba vai này đều là PHẢN BIỆN, độc lập, để nghiên cứu không còn sai sót (mã agent giữ nguyên)
    "giam-khao-cong": ("Phản biện soát lỗi",
                       "Không phải người soạn. Soát từng sản phẩm theo tám tiêu chí; lỗi nào nêu ra cũng kèm căn cứ."),
    "phan-bien-tranh-bien": ("Phản biện đối lập",
                             "Cố bác kết luận của cổng bằng phản đối mạnh nhất có căn cứ; không bịa phản đối cho có."),
    "trong-tai-tranh-bien": ("Phản biện phân xử",
                             "Không tham gia soạn. Kiểm căn cứ hai bên rồi phân xử; việc thuộc thẩm quyền người thì chuyển bác sĩ."),
    "tham-dinh-dau-ra": ("Chốt kiểm đầu ra", "Kiểm liêm chính lần cuối trước khi trả sản phẩm cho bác sĩ."),
}
DIEU_PHOI_TONG = "dieu-phoi-nghien-cuu"
DAU_HIEU = "<title>Văn phòng nghiên cứu 3D</title>"  # nhận ra chính trang này khi nó đang chạy sẵn
NHAN_LAUNCHD = "vn.drluan.ebm-ban-do-3d"
# Danh mục ĐÓNG các việc bấm chạy được từ bản đồ. Mọi lệnh đều chỉ đọc hồ sơ đề tài; `do` chỉ ghi state/ và trang bản đồ.
# {study}/{gate}/{agent} được thay bằng giá trị ĐÃ đối chiếu với danh sách thật, không bao giờ qua shell.
VIEC_CHAY_NGAY: Dict[str, Dict[str, Any]] = {
    "do": {"ten": "Đo lại toàn đề tài", "can": ("study",), "lenh": None},
    "cham_cong": {"ten": "Chấm lại cổng này", "can": ("study", "gate"),
                  "lenh": ["tools/hoi_dong_cong.py", "trach-nhiem", "--study", "{study}", "--gate", "{gate}"]},
    "uoc_tinh": {"ten": "Ước tính chi phí họp hội đồng", "can": ("study", "gate"),
                 "lenh": ["tools/hoi_dong_cong.py", "uoc-tinh", "--study", "{study}", "--gate", "{gate}"]},
    "con_gi": {"ten": "Liệt kê việc còn lại", "can": ("study",), "lenh": ["tools/study_readiness.py", "--study", "{study}"]},
    "nhat_quan": {"ten": "Kiểm nhất quán xuyên cổng", "can": ("study",),
                  "lenh": ["tools/nhat_quan_xuyen_cong.py", "--study", "{study}"]},
    "agent": {"ten": "Kiểm tiêu chuẩn agent này", "can": ("agent",),
              "lenh": ["tools/tieu_chuan_hoan_thien.py", "--agent", "{agent}"]},
}


def cay_chinh() -> Path:
    """Gốc có `medical-ebm-automation/`: cây này, hoặc cây chính khai ở `git config ebm.cayChinh`."""
    if (GOC_REPO / "medical-ebm-automation" / "tools").is_dir():
        return GOC_REPO
    try:
        r = subprocess.run(["git", "-C", str(GOC_REPO), "config", "--get", "ebm.cayChinh"], capture_output=True,
                           text=True, encoding="utf-8", timeout=20)
        p = Path(r.stdout.strip())
        if r.stdout.strip() and (p / "medical-ebm-automation" / "tools").is_dir():
            return p
    except (OSError, subprocess.SubprocessError):
        pass
    raise SystemExit("Không tìm thấy medical-ebm-automation/ — chạy ở cây chính hoặc thêm --goc <thư mục>.")


def trinh_python() -> str:
    """Python của venv dự án nếu có (đủ thư viện để chấm cổng), không thì Python đang chạy."""
    for con in ("bin/python", "Scripts/python.exe"):
        p = Path.home() / ".ebm-venv" / con
        if p.exists():
            return str(p)
    return sys.executable


def cong_cua_agent(cong: List[Dict[str, Any]]) -> Dict[str, str]:
    """Agent chuyên môn → cổng dùng nó trước nhất (cổng có nhiệm vụ của nó, không có thì cổng nó chấm chéo).

    Mỗi cổng chỉ có MỘT agent ngồi làm (điều phối cổng, bác sĩ 27/12/2026); agent chuyên môn là sổ tay nghề của cổng đó.
    """
    kq: Dict[str, str] = {}
    for vai in ("agent", "cham"):
        for c in cong:
            for n in c["nhiem_vu"]:
                for ten in [n["agent"]] if vai == "agent" else n["cham"]:
                    kq.setdefault(ten, c["id"])
    return kq


# ── Cấu trúc ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def doc_cau_truc(yk: Path) -> Dict[str, Any]:
    """Cấu trúc cổng — agent — vai, đọc từ mã của repo y khoa."""
    sys.path.insert(0, str(yk / "tools"))
    try:
        import gate_contract as GC  # noqa: PLC0415
        import hoi_dong_cong as HD  # noqa: PLC0415
    finally:
        sys.path.pop(0)
    nt = json.loads((yk / "config" / "nguyen_tac_cong.json").read_text(encoding="utf-8"))
    cc = json.loads((yk / "config" / "phan_cong_cong_cu.json").read_text(encoding="utf-8"))["cong_cu"]

    cong: List[Dict[str, Any]] = []
    agent: Dict[str, Dict[str, Any]] = {}

    def _agent(ten: str) -> Dict[str, Any]:
        return agent.setdefault(ten, {"id": ten, "ten": TEN_AGENT.get(ten, ten), "lam": [], "cham": [], "cong_cu": 0})

    for g in HD.CONG:
        nhiem_vu = []
        for n in HD.NHIEM_VU[g]:
            nhiem_vu.append({"ma": n["ma"], "viec": n["viec"], "agent": n["agent"], "cham": list(n["cham_chuyen_mon"]),
                             "dieu_kien": n.get("dieu_kien"), "dau_ra": list(n["dau_ra"])})
            if not n["agent"].startswith("dieu-phoi-") and n["agent"] not in VAI_CHUNG:
                _agent(n["agent"])["lam"].append(n["ma"])
            for c in n["cham_chuyen_mon"]:
                if c not in VAI_CHUNG:
                    _agent(c)["cham"].append(n["ma"])
        cong.append({
            "id": g, "ten": nt["ten_cong"][g], "dieu_phoi": HD.dieu_phoi_cong(g),
            "ky": list(GC._GATE_REQUIRED_STAKEHOLDERS.get(g, ())), "nhiem_vu": nhiem_vu,
            "quyet_dinh": [{"ma": d["ma"], "cau_hoi": d["cau_hoi"], "tham_quyen": d["tham_quyen"]}
                           for d in HD.DIEM_QUYET_DINH.get(g, [])],
            "nguyen_tac": [{"ten": x["ten"], "do_duoc": bool(x.get("tieu_chi"))} for x in nt["cong"].get(g, [])],
            "so_tieu_chi": len(HD.PHAN_CONG[g]),
        })
    for m in cc.values():
        if m.get("chu") in agent:
            agent[m["chu"]]["cong_cu"] += 1
    return {"cho": cong_cua_agent(cong), "cong": cong, "agent": sorted(agent.values(), key=lambda a: a["id"]),
            "vai_nguoi": [{"id": k, "ten": VAI_NGUOI.get(k, k)} for k in HD.THAM_QUYEN],
            "vai_chung": [{"id": k, "ten": v[0], "mo_ta": v[1]} for k, v in VAI_CHUNG.items()],
            "dieu_phoi_tong": DIEU_PHOI_TONG,
            "tap_chi": {"id": AGENT_TAP_CHI} if AGENT_TAP_CHI in agent and (yk / DO_TAP_CHI).is_file() else None}


# ── Trạng thái ───────────────────────────────────────────────────────────────────────────────────────────────────────
def trang_thai_cong(buoc: Optional[Dict[str, Any]], tn: Optional[Dict[str, Any]]) -> str:
    """Gộp hai phép đo thành MỘT trạng thái để tô màu. Thiếu phép đo ⇒ `khong_do`, không suy đoán.

    Thứ tự: khoá (chỉ khi phép đo chuỗi khoá nói đã khoá) → chưa tới lượt → khâu trước chưa xong → ai đang giữ việc."""
    if not buoc or buoc.get("khong_do"):
        return "khong_do"
    if buoc.get("da_khoa") is True:
        return "da_khoa"
    if buoc.get("vi_tri") == "CHUA_TOI_LUOT":
        return "chua_toi_luot"
    if buoc.get("vi_tri") == "CHUA_LAM_TIEP":
        return "cho_cong_truoc"
    if not tn:
        return "khong_do"
    return {"AGENT_XONG_CHO_NGUOI": "cho_nguoi", "AGENT_CON_VIEC": "agent_con_viec", "CHO_CONG_TRUOC": "cho_cong_truoc",
            "CHUA_PHAN_CONG": "loi_phan_cong", "DAT_TIEU_CHI": "dat_cho_khoa"}.get(tn.get("ket_luan"), "khong_do")


def _gon_viec(ds: Any) -> List[Dict[str, Any]]:
    giu = ("id", "label", "viec", "vai", "agent", "agent_chuan_bi", "nhiem_vu", "cong")
    return [{k: x[k] for k in giu if x.get(k)} for x in (ds or [])]


def gop_trang_thai(study: str, buoc: Optional[Dict[str, Any]], tn: Dict[str, Optional[Dict[str, Any]]],
                   thoi_diem: str) -> Dict[str, Any]:
    """Trạng thái một đề tài cho trang: mỗi cổng một mục, kể cả cổng không đo được."""
    theo_cong = {c["gate"]: c for c in (buoc or {}).get("cong", [])}
    cong = {}
    for i in range(11):
        g = f"G{i}"
        b, t = theo_cong.get(g), tn.get(g)
        cong[g] = {
            "trang_thai": trang_thai_cong(b, t),
            "so_dat": t.get("so_dat") if t else None, "so_tieu_chi": t.get("so_tieu_chi") if t else None,
            "mo_boi_capa": (b or {}).get("mo_boi_capa"),
            "cho_nguoi": _gon_viec((t or {}).get("cho_nguoi")), "agent_con_viec": _gon_viec((t or {}).get("agent_con_viec")),
            "cho_cong_truoc": _gon_viec((t or {}).get("cho_cong_truoc")),
            "chua_phan_cong": _gon_viec((t or {}).get("chua_phan_cong")),
            "ap_dung": {n["ma"]: n.get("ap_dung") for n in (t or {}).get("nhiem_vu", [])},
            "danh_gia_cheo": {n["ma"]: (n.get("danh_gia_cheo") or {}).get("trang_thai") for n in (t or {}).get("nhiem_vu", [])},
            "chat_luong_chua_bao_dam": list((t or {}).get("chat_luong_chua_bao_dam") or []),
        }
    return {"study": study, "do_luc": thoi_diem, "khau_dang_mo": (buoc or {}).get("khau_dang_mo"), "cong": cong}


def _chay_json(yk: Path, doi_so: List[str]) -> Optional[Dict[str, Any]]:
    """Chạy một phép đo chỉ đọc, lấy JSON. Mã thoát 1–2 của phép đo là KẾT QUẢ (còn việc), không phải hỏng."""
    mt = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    try:
        r = subprocess.run([trinh_python(), "-B", *doi_so], cwd=str(yk), env=mt, capture_output=True, text=True,
                           encoding="utf-8", timeout=HET_GIO_MOI_PHEP_DO)
        kq = json.loads(r.stdout)
        return kq if isinstance(kq, dict) else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def xet_goi(kq: Dict[str, Any], tay_ai: Callable[[], str]) -> Dict[str, Any]:
    """Cổng đã hết việc của agent thì gói đang ở tay ai: bác sĩ còn phải trả lời một câu trước ⇒ `cho_quyet`; chưa qua thẩm định của điều
    phối tổng ⇒ `cho_tham_dinh`; đã trình ⇒ `cho_nguoi`; không đo được ⇒ `khong_do`, không đoán (bác sĩ 27/12/2026).

    Gói lập cho khâu ĐANG MỞ, nên cổng khác cùng hết việc của agent thì chưa có gói. G8 do người phản biện quyết, không qua gói xác thực."""
    for g, c in kq["cong"].items():
        if c["trang_thai"] == "cho_nguoi" and g != "G8":
            c["trang_thai"] = tay_ai() if g == kq["khau_dang_mo"] else "cho_tham_dinh"
    return kq


def do_song(yk: Path, study: str, so_luong: int) -> Dict[str, Any]:
    """Đo một đề tài: chuỗi khoá, bảng trách nhiệm 11 cổng, rồi gói xác thực đang ở tay ai kèm nội dung gói để bác sĩ đọc (chỉ đọc)."""
    with ThreadPoolExecutor(max_workers=so_luong) as nhom:
        b = nhom.submit(_chay_json, yk, ["tools/buoc_dang_mo.py", "--study", study, "--json"])
        tc = nhom.submit(_chay_json, yk, [DO_TAP_CHI, "--study", study, "--json"]) if (yk / DO_TAP_CHI).is_file() else None
        t = {f"G{i}": nhom.submit(_chay_json, yk, ["tools/hoi_dong_cong.py", "trach-nhiem", "--study", study,
                                                    "--gate", f"G{i}", "--json"]) for i in range(11)}
        kq = gop_trang_thai(study, b.result(), {g: f.result() for g, f in t.items()},
                            datetime.now().astimezone().isoformat(timespec="minutes"))
        kq["tap_chi"] = tc.result() if tc else None
    goi: Dict[str, Any] = {}

    def tay_ai() -> str:
        k = _xem_goi(yk, study)
        goi.update((k or {}).get("goi") or {})
        for noi, khoa in [*((v, "doc") for v in goi.get("viec") or []), *([(goi, "ho_so")] if goi.get("ho_so") else [])]:
            noi[khoa] = [x if isinstance(x, dict) else {"tep": x, "ten": BS.ten_tai_lieu(Path(BS.bo_bam(x)), study)} for x in noi[khoa]]
        return trang_thai_goi(k)
    kq = xet_goi(kq, tay_ai)
    if (kq["cong"].get(kq["khau_dang_mo"]) or {}).get("trang_thai") == "dat_cho_khoa":
        tay_ai()  # đạt đủ tiêu chí mà chưa khoá: khoá sổ cũng là một lần xác thực, bác sĩ cần đọc được gói ấy
    return {**kq, "goi": goi or None}


def viec_con_cua_agent(yk: Path, study: str, cong: str = "") -> Optional[List[str]]:
    """Việc agent còn nợ ở khâu ĐANG MỞ, đo sống. Được giao một cổng mà khâu mở đã sang cổng khác ⇒ []; không đo được ⇒ None."""
    b = _chay_json(yk, ["tools/buoc_dang_mo.py", "--study", study, "--json"])
    g = (b or {}).get("khau_dang_mo")
    if not b or (g is None and b.get("khong_do")):
        return None
    if not g or (cong and cong != g):
        return []
    t = _chay_json(yk, ["tools/hoi_dong_cong.py", "trach-nhiem", "--study", study, "--gate", g, "--json"])
    if not t or "ket_luan" not in t:
        return None
    con = [f"{g} {x.get('id')}: {x.get('label') or x.get('viec') or ''}" for x in t.get("agent_con_viec") or []]
    return con if con or (cong and not chua_chot_lan_nao(yk, study)) else goi_con_thieu(yk, study)


def chua_chot_lan_nao(yk: Path, study: str) -> bool:
    """Đề tài mới: chủ nhiệm chưa chốt G0 hoặc G1 lần nào, nên việc của hai cổng này chỉ xong khi đã có phiếu để chốt."""
    try:
        ts = json.loads((yk / "exports" / study / "study_meta.json").read_text(encoding="utf-8")).get("gate_params") or {}
        return not all((ts.get(g) or {}).get("dau_van_tay_chot") for g in ("G0", "G1"))
    except (OSError, ValueError, AttributeError):
        return False


def _xem_goi(yk: Path, study: str) -> Optional[Dict[str, Any]]:
    """Hỏi chính nút xác thực, chế độ chỉ đọc (gần một phút). Không đo được ⇒ None."""
    return _chay_json(yk, [str(GOC_REPO / "tools" / "ky_mot_lan.py"), "--study", study, "--yk", str(yk), "--cho-tham-dinh"])


def trang_thai_goi(k: Optional[Dict[str, Any]]) -> str:
    """Trạng thái của khâu đang mở khi agent đã xong, theo nút xác thực: bác sĩ mở nơi nào cũng thấy cùng một điều."""
    if k is None:
        return "khong_do"
    cho = [ai for ai, _ in k.get("cho") or []]
    return "cho_quyet" if "bác sĩ" in cho else "cho_tham_dinh" if k.get("dau") or "agent" in cho else "cho_nguoi"


def cau_cho(goc: Path, study: str) -> Optional[List[Dict[str, Any]]]:
    """Câu của đề tài mà chỉ bác sĩ trả lời được, đọc sống từ sổ. Sổ hỏng ⇒ None, không phải hết câu."""
    try:
        return [{"ma": m["ma"], "cau_hoi": m["cau_hoi"], "lua_chon": [str(x) for x in m.get("lua_chon") or []], "moc": QDC.moc(m), "moc_chu": QDC.moc_chu(m), "goi": m["goi"],
                 "bam": QDC.bam_goi(m["goi"], goc) or "", "khuyen_nghi": m["khuyen_nghi"].removeprefix("ĐỀ XUẤT:").strip()}
                for m in QDC.cua_de_tai(study, goc / "state" / QDC.TEN_SO)]
    except QDC.SoHong:
        return None


def khop_cau(so: Optional[Dict[str, Any]], cau: Optional[List[Dict[str, Any]]]) -> Optional[Dict[str, Any]]:
    """Bác sĩ vừa trả lời hết câu mà lượt đo sau chưa xong: số đo cũ còn ghi «chờ bác sĩ trả lời» thì sai, việc đã ở tay điều phối tổng."""
    if not so or cau is None or cau:
        return so
    return {**so, "cong": {g: {**c, "trang_thai": "cho_tham_dinh"} if c["trang_thai"] == "cho_quyet" else c for g, c in so["cong"].items()}}


def dau_de_tai(goc: Path, study: str) -> str:
    """Dấu của mọi thứ quyết định trạng thái: hồ sơ, và các câu còn chờ bác sĩ. Bác sĩ vừa trả lời thì cũng phải đo lại."""
    cau = cau_cho(goc, study)
    hs = goc / "medical-ebm-automation" / "exports" / study
    # bài đã nộp thì «đã N ngày», mốc hỏi thăm, hạn sửa đổi theo ngày dù không tệp nào đổi
    ngay = [datetime.now().date().isoformat()] if (hs / f"VONG_TAP_CHI_{study}.json").is_file() else []
    return "|".join([GV.dau_ho_so(hs), *ngay, *(["?"] if cau is None else [c["ma"] for c in cau])])


def goi_con_thieu(yk: Path, study: str) -> Optional[List[str]]:
    """Việc của điều phối tổng còn chắn giữa hồ sơ đã xong và chủ nhiệm: phần chưa soạn, hoặc gói xác thực chưa thẩm định bảy bước.
    Câu chờ bác sĩ không tính vào đây: agent không trả lời thay. Không đo được ⇒ None."""
    k = _xem_goi(yk, study)
    if k is None:
        return None
    if k.get("dau"):
        return [f"gói xác thực chờ thẩm định bảy bước: xem gói bằng «python3 tools/ky_mot_lan.py --study {study} --cho-tham-dinh», cất phiếu loại "
                f"goi_xac_thuc, mã {study}, dấu {k['dau']}. Kết luận của việc này cũng là gói đó thì dùng lại nội dung, chỉ đổi đối tượng"]
    return [str(x) for ai, x in k.get("cho") or [] if ai == "agent"]


def phieu_tham_dinh(yk: Path, study: str, ma: str) -> Optional[Dict[str, Any]]:
    """Phiếu bảy bước của một việc giao, do công cụ của repo y khoa kiểm (bác sĩ 27/12/2026)."""
    return _chay_json(yk, ["tools/tham_dinh_ket_luan.py", "xem", *(["--study", study] if study else []), "--loai", "viec_giao", "--ma", ma, "--json"])


def de_tai_that(yk: Path) -> List[Dict[str, str]]:
    """Đề tài thật: thư mục trong exports/ có study_meta.json khai tên đề tài."""
    ra = []
    for p in sorted((yk / "exports").glob("*/study_meta.json")):
        try:
            m = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        ten = m.get("title_vi") or m.get("topic") or m.get("title")
        if ten and m.get("study_kind") != "synthetic_test":
            ra.append({"study": p.parent.name, "ten": str(ten)})
    return ra


# ── Dựng trang ───────────────────────────────────────────────────────────────────────────────────────────────────────
def dung_trang(du_lieu: Dict[str, Any], mau: Optional[str] = None) -> str:
    """Nhét dữ liệu vào khuôn. Thoát `<` để chữ trong hồ sơ không đóng được thẻ script."""
    khuon = MAU.read_text(encoding="utf-8") if mau is None else mau
    if khuon.count(CHO_DU_LIEU) != 1:
        raise ValueError(f"khuôn phải có đúng một chỗ {CHO_DU_LIEU}")
    chuoi = json.dumps(du_lieu, ensure_ascii=False, separators=(",", ":"))
    chuoi = chuoi.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    for cho, tep in CHO_MA.items():
        if cho in khuon:
            ma = (THU_VIEN / tep).read_text(encoding="utf-8")
            if "</script" in ma.lower():
                raise ValueError(f"{tep} chứa thẻ đóng script")
            khuon = khuon.replace(cho, ma)
    return khuon.replace(CHO_DU_LIEU, chuoi)


def _ghi(p: Path, van: str) -> None:
    """Ghi qua tệp tạm rồi thay, để OneDrive không đồng bộ một trang dở."""
    p.parent.mkdir(parents=True, exist_ok=True)
    tam = p.with_name(p.name + ".tam")
    tam.write_text(van, encoding="utf-8", newline="\n")
    os.replace(tam, p)


def dung_du_lieu(goc: Path, cau_truc: Optional[Dict[str, Any]] = None, may: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Gói dữ liệu của trang: cấu trúc, đề tài, số đo gần nhất, thư mục giao việc, và (nếu có) máy chủ chạy ngay."""
    yk = goc / "medical-ebm-automation"
    cu = doc_so_do(goc)
    return {"dung_luc": datetime.now().astimezone().isoformat(timespec="minutes"), "thu_muc": str(goc),
            "cau_truc": cau_truc or doc_cau_truc(yk), "may": may, "he_thong": cau_cho(goc, QDC.HE_THONG),
            "tap_chi": _chay_json(yk, [DO_TAP_CHI, "--chung", "--json"]) if (yk / DO_TAP_CHI).is_file() else None,
            "de_tai": [{**d, "do": khop_cau(cu.get(d["study"]), cau), "cho_quyet": cau} for d in de_tai_that(yk) for cau in [cau_cho(goc, d["study"])]]}


def doc_so_do(goc: Path) -> Dict[str, Any]:
    try:
        kq = json.loads((goc / "state" / TEN_SO_DO).read_text(encoding="utf-8"))
        # gói cần phiếu mà số đo cũ chưa ghi các ô thì coi như chưa đo: máy đo lại, trang không hiện một phiếu trống
        return {k: v for k, v in kq.items() if v.get("ban") == BAN_SO_DO and not (PB.can_phieu(v.get("goi")) and not v["goi"].get("o_hoi"))}
    except (OSError, ValueError, AttributeError):
        return {}


_KHOA_SO_DO = threading.Lock()


def do_va_luu(goc: Path, study: str, so_luong: int, dau: Optional[str] = None) -> Dict[str, Any]:
    """Đo một đề tài rồi lưu; đọc lại sổ ngay trước khi ghi để hai lượt đo hai đề tài không đè nhau."""
    yk = goc / "medical-ebm-automation"
    dau = dau or dau_de_tai(goc, study)  # lấy TRƯỚC khi đo: sửa giữa chừng thì lần sau vẫn thấy lệch
    kq = {**do_song(yk, study, so_luong), "dau": dau, "ban": BAN_SO_DO}
    with _KHOA_SO_DO:
        so = doc_so_do(goc)
        so[study] = kq
        _ghi(goc / "state" / TEN_SO_DO, json.dumps(so, ensure_ascii=False, indent=1))
    return kq


def lenh_tu_mo(goc: Path) -> List[str]:
    """Lệnh mở bản đồ khi đăng nhập. Luôn là mã ở cây chính: cây làm việc tạm sẽ bị gỡ. Cây chính chưa có bản chạy thường trực ⇒ ValueError."""
    tep = goc / "tools" / Path(__file__).name
    if not TT.chay_thu(tep, "--tu-kiem", "--thuong-truc", "--goc", str(goc)):
        raise ValueError("Bản đồ trong thư mục Claude AI chưa phải bản mới nên chưa bật được. Máy tự kéo bản mới về trong vài giờ; khi đó bật lại.")
    return [trinh_python(), "-B", str(tep), "--mo", "--khong-trinh-duyet", "--thuong-truc"]


# ── Dấu của bản đang chạy ─────────────────────────────────────────────────────────────────────────────────────────────
def dau_trang() -> str:
    """Khuôn và mã của trang, đọc từ đĩa: đổi là trang đang mở tự tải lại, không cần mở lại máy chủ."""
    return TT.bam_tep([MAU, *(THU_VIEN / t for t in CHO_MA.values())])


def tep_may_giu(yk: Path) -> List[Path]:
    """Thứ máy chủ chỉ đọc một lần lúc mở: mã của nó, mã repo y khoa đã nạp để lấy cấu trúc cổng, hai tệp cấu hình đi kèm."""
    return [*TT.tep_dang_nap([GOC_REPO / "tools", yk]), yk / "config" / "nguyen_tac_cong.json", yk / "config" / "phan_cong_cong_cu.json"]


# ── Máy chủ «Chạy ngay» ──────────────────────────────────────────────────────────────────────────────────────────────
def lenh_cua_viec(yeu_cau: Any, study_co: set, agent_co: set) -> List[str]:
    """Đổi yêu cầu của trang thành đối số lệnh. Chỉ nhận mã việc trong danh mục và giá trị CÓ THẬT; sai ⇒ ValueError."""
    if not isinstance(yeu_cau, dict) or yeu_cau.get("viec") not in VIEC_CHAY_NGAY:
        raise ValueError("Việc này không nằm trong danh mục chạy từ bản đồ.")
    v = VIEC_CHAY_NGAY[yeu_cau["viec"]]
    hop_le = {"study": study_co, "gate": {f"G{i}" for i in range(11)}, "agent": agent_co}
    gia_tri = {}
    for k in v["can"]:
        x = yeu_cau.get(k)
        if not isinstance(x, str) or x not in hop_le[k]:
            raise ValueError(f"Giá trị «{k}» không có trong hệ.")
        gia_tri[k] = x
    return [t.format(**gia_tri) for t in (v["lenh"] or ["{study}"])]


def tao_may_chu(goc: Path, cong_mang: int = 0, so_luong: int = 4) -> ThreadingHTTPServer:
    """Máy chủ chỉ nghe 127.0.0.1. Mọi yêu cầu chạy việc phải mang mã phiên nằm trong trang do chính nó phát."""
    yk = goc / "medical-ebm-automation"
    cau_truc = doc_cau_truc(yk)
    agent_co = {a["id"] for a in cau_truc["agent"]} | set(VAI_CHUNG) | {c["dieu_phoi"] for c in cau_truc["cong"]} | {DIEU_PHOI_TONG}
    cong_co = {f"G{i}" for i in range(11)}
    ma_phien = TT.ma_phien_truoc() or secrets.token_urlsafe(24)
    tep_giu = tep_may_giu(yk)
    dau_may = TT.bam_tep(tep_giu)
    viec: Dict[str, Dict[str, Any]] = {}
    khoa = threading.Lock()
    xt = BS.XacThuc(goc, GOC_REPO / "tools" / "ky_mot_lan.py", trinh_python(), lambda s: canh.vua_ghi_xong(s))
    giao = GV.GiaoViec(goc, con_viec=lambda s, c: viec_con_cua_agent(yk, s, c), phieu=lambda s, m: phieu_tham_dinh(yk, s, m))

    def _do_lai(study: str, dau: str) -> None:
        do_va_luu(goc, study, so_luong, dau)
        _ghi(goc / TEN_TRANG, dung_trang(dung_du_lieu(goc, cau_truc)))  # trang mở ngoại tuyến cũng theo kịp

    canh = GV.CanhHoSo(lambda: [d["study"] for d in de_tai_that(yk)], lambda s: yk / "exports" / s, lambda: doc_so_do(goc), _do_lai,
                       dau=lambda s: dau_de_tai(goc, s), dang_ghi=xt.dang_ghi)

    def _xac_thuc(study: str, yc: Dict[str, Any]) -> Dict[str, Any]:
        """Bác sĩ bấm xác thực đúng gói đang đọc (`dau`). Gói đã khác thì không hỏi; máy không có hộp gõ chữ, hoặc trang xin cửa sổ, thì mở cửa sổ của nút."""
        goi = (doc_so_do(goc).get(study) or {}).get("goi") or {}
        if giao.dang_lam(study):
            raise ValueError("Điều phối tổng đang làm ở đề tài này nên hồ sơ còn đổi. Đợi việc đó xong, hoặc bấm «Dừng việc này», rồi xác thực.")
        if yc.get("cua_so") or not BS.co_hop_go():
            BS.mo_xac_thuc(goc, study)
            canh.theo_sat(study)
            return {"mo": True}
        if canh.da_doi(study):
            raise ValueError("Hồ sơ vừa đổi, máy đang đo lại. Vài phút nữa gói đúng với hồ sơ mới hiện ở đây.")
        if not (goi.get("viec") or goi.get("nhap_g2")) or yc.get("dau") != (goi.get("dau") or ""):
            raise ValueError("Gói này đã khác bản đang hiện. Khung sẽ tự cập nhật; đọc lại rồi xác thực.")
        if PB.can_phieu(goi):
            loi = PB.loi_phieu(goi["o_hoi"], yc.get("dien"))
            if loi:
                raise ValueError(loi)
            goi = {**goi, "dien": yc["dien"]}
        return {"id": xt.bat_dau(study, goi, next((d["ten"] for d in de_tai_that(yk) if d["study"] == study), study))}

    def _tu_mo(bat: bool) -> Callable[[], None]:
        lenh = lenh_tu_mo(goc) if bat else []
        return lambda: TT.dat_tu_mo(NHAN_LAUNCHD, lenh, bat)

    def _chay(ma: str, yc: Dict[str, Any], doi_so: List[str]) -> None:
        try:
            if yc["viec"] == "do":
                kq = do_va_luu(goc, doi_so[0], so_luong)
                hong = [g for g, c in kq["cong"].items() if c["trang_thai"] == "khong_do"]
                ra = {"xong": True, "ma": 0, "van_ban": "Đo xong." + (f" Chưa đo được: {', '.join(hong)}." if hong else "")}
            else:
                r = subprocess.run([trinh_python(), "-B", *doi_so], cwd=str(yk), capture_output=True, text=True,
                                   encoding="utf-8", errors="replace", timeout=HET_GIO_MOI_PHEP_DO,
                                   env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
                ra = {"xong": True, "ma": r.returncode, "van_ban": (r.stdout.strip() or r.stderr.strip())[-20000:]}
        except (OSError, subprocess.SubprocessError) as e:
            ra = {"xong": True, "ma": -1, "van_ban": f"Không chạy được: {type(e).__name__}"}
        with khoa:
            viec[ma].update(ra)

    class XuLy(BaseHTTPRequestHandler):
        def log_message(self, *a: Any) -> None:  # im lặng: đường dẫn có tên đề tài
            pass

        def _tra(self, ma: int, than: Any, loai: str = "application/json") -> None:
            self.da_tra = (ma, str(than.get("loi") or "") if isinstance(than, dict) else "")
            b = (than if isinstance(than, str) else json.dumps(than, ensure_ascii=False)).encode("utf-8")
            self.send_response(ma)
            for k, v in (("Content-Type", loai + "; charset=utf-8"), ("Content-Length", str(len(b))),
                         ("Cache-Control", "no-store"), ("X-Frame-Options", "DENY"), ("Referrer-Policy", "no-referrer")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b)

        def _ve_dia_chi_chinh(self) -> bool:
            """Gõ «localhost» thì chuyển sang 127.0.0.1, không báo lỗi. Chỉ chuyển trang chủ, không trả dữ liệu gì."""
            cong = self.server.server_address[1]
            if self.path != "/" or self.headers.get("Host") != f"localhost:{cong}":
                return False
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{cong}/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return True

        def _dung_chu(self) -> bool:
            """Chặn trang web lạ mượn trình duyệt gọi vào: đúng Host của mình, và nếu có Origin thì phải là mình."""
            chu = f"127.0.0.1:{self.server.server_address[1]}"
            return self.headers.get("Host") == chu and self.headers.get("Origin") in (None, f"http://{chu}")

        def _co_ma(self) -> bool:
            return secrets.compare_digest((self.headers.get("X-Ma-Phien") or "").encode("utf-8"), ma_phien.encode("ascii"))

        def _hoi(self, ten: str) -> str:
            return (parse_qs(urlsplit(self.path).query).get(ten) or [""])[0]

        def _doc_cho_bac_si(self) -> bool:
            """Tài liệu và việc đã giao, chỉ đọc. True khi đường dẫn thuộc nhóm này và đã trả lời."""
            duong = urlsplit(self.path).path
            if duong not in ("/doc", "/tai-lieu", "/lich-su") or not self._co_ma():
                return False
            study, cong = self._hoi("study"), self._hoi("cong")
            try:
                if study and study not in {d["study"] for d in de_tai_that(yk)}:
                    raise ValueError("Đề tài này không có trong hệ.")
                if duong == "/doc":
                    self._tra(200, BS.doc_tep(goc, self._hoi("tep"), study))
                elif duong == "/lich-su":
                    self._tra(200, {"viec": giao.lich_su(study)})
                else:
                    c = next((x for x in cau_truc["cong"] if x["id"] == cong), None)
                    if c is None or not study:
                        raise ValueError("Cổng hoặc đề tài này không có trong hệ.")
                    self._tra(200, {"tai_lieu": BS.tai_lieu_cong(goc, study, cong, [x for n in c["nhiem_vu"] for x in n["dau_ra"]])})
            except (ValueError, OSError) as e:
                self._tra(400, {"loi": str(e) if isinstance(e, ValueError) else "Tệp này đang không đọc được."})
            return True

        def _lam_cho_bac_si(self, yc: Any, study_co: set) -> bool:
            """Ba việc của chính bác sĩ: xác thực, ghi câu trả lời, mở tệp. Lỗi ⇒ ValueError kèm lời cho bác sĩ."""
            if self.path not in ("/xac-thuc", "/tra-loi", "/mo"):
                return False
            study, tep = (yc.get("study"), yc.get("tep")) if isinstance(yc, dict) else (None, None)
            khong_can_de_tai = study == "" and (self.path == "/tra-loi" or self.path == "/mo" and tep)  # câu và gói của hệ thống
            if not isinstance(study, str) or study not in study_co and not khong_can_de_tai:
                raise ValueError("Đề tài này không có trong hệ.")
            try:
                if self.path == "/xac-thuc":
                    ra = _xac_thuc(study, yc)
                elif self.path == "/mo":
                    BS.mo_bang_may(BS.tep_ho_so(goc, tep, study) if tep else yk / "exports" / study)
                    ra = {"mo": True}
                else:
                    ra = {"da_ghi": BS.ghi_tra_loi(goc, study, yc.get("tra_loi"))}
                    if study:
                        canh.theo_sat(study)
            except OSError as e:
                raise ValueError("Máy chưa làm được việc này vì tệp đang bận. Đợi một lát rồi thử lại.") from e
            self._tra(200, ra)
            return True

        def do_GET(self) -> None:
            if self._ve_dia_chi_chinh():
                return None
            if not self._dung_chu():
                return self._tra(403, {"loi": "Sai địa chỉ."})
            if self.path == "/":
                return self._tra(200, dung_trang(dung_du_lieu(goc, cau_truc, {"ma": ma_phien, "hop": BS.co_hop_go(), "tu_mo": TT.dang_tu_mo(NHAN_LAUNCHD), "ban": f"{dau_may}.{dau_trang()}"})), "text/html")
            m = re.fullmatch(r"/viec/([0-9a-f]{12})", self.path)
            if m and self._co_ma():
                with khoa:
                    v = dict(viec.get(m.group(1)) or {})
                return self._tra(200, v) if v else self._tra(404, {"loi": "Không có việc này."})
            m = re.fullmatch(r"/giao/([0-9a-f]{12})(?:\?tu=(\d{1,9}))?", self.path)
            if m and self._co_ma():
                v = giao.xem(m.group(1), int(m.group(2) or 0))
                if v and v.get("ket"):  # agent nhắc tới tài liệu nào trong câu trả lời thì cũng bấm mở được
                    v = {**v, "ket": {**v["ket"], "lien": BS.lien_ho_so(goc, goc / "_", str(v["ket"].get("van_ban") or ""), v.get("study") or "")["lien"]}}
                return self._tra(200, v) if v else self._tra(404, {"loi": "Không có việc này."})
            m = re.fullmatch(r"/xac-thuc/([0-9a-f]{12})", self.path)
            if m and self._co_ma():
                v = xt.xem(m.group(1))
                return self._tra(200, v) if v else self._tra(404, {"loi": "Không còn lần xác thực này."})
            if self.path == "/trang-thai" and self._co_ma():
                so, cau = doc_so_do(goc), {d["study"]: cau_cho(goc, d["study"]) for d in de_tai_that(yk)}
                return self._tra(200, {"do": {s: khop_cau(so.get(s), c) for s, c in cau.items() if s in so}, "cho_quyet": cau, "doi": [s for s in cau if canh.da_doi(s)],
                                       "dang_do": canh.dang_do, "dang_lam": giao.theo_de_tai(), "he_thong": cau_cho(goc, QDC.HE_THONG),
                                       "viec_hoi": giao.cho_tra_loi(), "xac_thuc": xt.dang(), "tu_mo": TT.dang_tu_mo(NHAN_LAUNCHD), "ban": f"{dau_may}.{dau_trang()}"})
            if self._doc_cho_bac_si():
                return None
            return self._tra(404, {"loi": "Không có trang này."})

        def do_POST(self) -> None:
            self.da_tra = (0, "")
            with khoa:
                may.dang_nhan += 1
            try:
                if may.dang_doi_ban:
                    return self._tra(503, {"loi": "Bản đồ đang lấy bản mới. Đợi vài giây rồi bấm lại."})
                self._nhan()
            finally:
                with khoa:
                    may.dang_nhan -= 1
                BS.ghi_yeu_cau(goc, re.sub(r"[0-9a-f]{12}", "…", self.path)[:40], *self.da_tra)

        def _nhan(self) -> None:
            if not (self._dung_chu() and self._co_ma()):
                return self._tra(403, {"loi": "Trang đã cũ hoặc không phải của máy chủ này. Mở lại bản đồ."})
            try:
                dai = int(self.headers.get("Content-Length") or 0)
                m = re.fullmatch(r"/giao/([0-9a-f]{12})/dung", self.path)
                if m:
                    return self._tra(200, {"da_dung": giao.dung(m.group(1))})
                if self.path not in ("/viec", "/giao", "/xac-thuc", "/tra-loi", "/mo", "/tu-mo") or not 0 < dai < 80000:
                    raise ValueError("Yêu cầu không hợp lệ.")
                yc = json.loads(self.rfile.read(dai).decode("utf-8"))
                if self.path == "/tu-mo":
                    return self._tra(200, {"tu_mo": BS.doi_tu_mo(yc.get("bat") if isinstance(yc, dict) else None, _tu_mo)})
                study_co = {d["study"] for d in de_tai_that(yk)}
                if self._lam_cho_bac_si(yc, study_co):
                    return None
                if self.path == "/giao":
                    if not isinstance(yc, dict) or yc.get("study") not in study_co | {""} or yc.get("cong", "") not in cong_co | {""}:
                        raise ValueError("Cổng hoặc đề tài này không có trong hệ.")
                    if yc.get("tiep") is None and yc.get("agent") != DIEU_PHOI_TONG:  # bác sĩ 27/12/2026
                        raise ValueError("Các cổng không nhận việc trực tiếp từ chủ nhiệm. Giao cho điều phối tổng.")
                    if yc["study"] and xt.dang_ghi(yc["study"]):
                        raise ValueError("Máy đang ghi lời xác thực của đề tài này. Đợi vài phút cho xong rồi giao việc.")
                    return self._tra(202, {"id": giao.giao(DIEU_PHOI_TONG, yc["study"], yc.get("loi"), yc.get("tiep"), yc.get("cong", ""))})
                doi_so = lenh_cua_viec(yc, study_co, agent_co)
            except ValueError as e:
                return self._tra(400, {"loi": str(e) if not isinstance(e, (json.JSONDecodeError, UnicodeDecodeError))
                                       else "Yêu cầu không đọc được."})
            nhan = json.dumps([yc["viec"], *doi_so])
            with khoa:
                cu = next((k for k, v in viec.items() if v["nhan"] == nhan and not v["xong"]), None)
                if cu is None and sum(not v["xong"] for v in viec.values()) >= 3:
                    return self._tra(429, {"loi": "Đang có ba việc chạy. Đợi một việc xong rồi bấm lại."})
                ma = cu or secrets.token_hex(6)
                if cu is None:
                    viec[ma] = {"nhan": nhan, "xong": False}
            if cu is None:
                threading.Thread(target=_chay, args=(ma, yc, doi_so), daemon=True).start()
            return self._tra(202, {"id": ma})

    may = ThreadingHTTPServer(("127.0.0.1", cong_mang), XuLy)
    may.giao, may.canh, may.xac_thuc, may.ma_phien = giao, canh, xt, ma_phien
    may.dang_nhan, may.dang_doi_ban, may.mo_lai = 0, False, False

    def ranh() -> bool:
        """Không có việc nào dở để bị cắt ngang. Lần xác thực vừa xong ít phút cũng tính là dở: trang còn đang hiện kết quả của nó."""
        with khoa:
            ban = may.dang_nhan or any(not v["xong"] for v in viec.values())
        return not (ban or giao.dang_chay() or xt.dang() or canh.dang_do)
    may.ranh, may.dau_ma = ranh, lambda: TT.bam_tep(tep_giu)
    return may


def mo_ban_do(goc: Path, cong: int, so_luong: int, thuong_truc: bool) -> tuple:
    """(máy chủ, địa chỉ). Bản thường trực giữ đúng một địa chỉ: có bản khác đang giữ thì đợi, không mở ở chỗ khác."""
    while thuong_truc:
        TT.doi_cong_trong(cong)
        try:
            return tao_may_chu(goc, cong, so_luong), f"http://127.0.0.1:{cong}/"
        except OSError:  # vừa đợi xong thì có bản khác mở trước
            continue
    return BS.mo_may_chu(lambda c: tao_may_chu(goc, c, so_luong), cong, DAU_HIEU)


def main(argv: Optional[List[str]] = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Bản đồ 3D điều hành hệ nghiên cứu G0–G10 (chỉ đọc hồ sơ đề tài).")
    ap.add_argument("--do", action="store_true", help="đo sống trạng thái đề tài trước khi dựng (nhiều phút)")
    ap.add_argument("--study", help="chỉ đo một đề tài")
    ap.add_argument("--luong", type=int, default=4, help="số phép đo chạy cùng lúc (mặc định 4)")
    ap.add_argument("--mo", action="store_true", help="mở bản đồ kèm máy chủ «Chạy ngay» trên máy này")
    ap.add_argument("--khong-trinh-duyet", action="store_true", help="với --mo: không tự mở trình duyệt")
    ap.add_argument("--cong-mang", type=int, default=BS.CONG_MANG, help="với --mo: cổng mạng; giữ một số để tab đã ghim luôn mở lại được (0: tự chọn)")
    ap.add_argument("--goc", type=Path, help="thư mục chứa medical-ebm-automation/")
    ap.add_argument("--thuong-truc", action="store_true", help="với --mo: bản khởi động cùng máy; địa chỉ đang bận thì đợi, không mở ở chỗ khác")
    ap.add_argument("--cai-launchd", action="store_true", help="cho bản đồ khởi động cùng máy (macOS); chạy thử, thêm --ap-dung mới cài")
    ap.add_argument("--go-launchd", action="store_true", help="gỡ phần khởi động cùng máy; chạy thử, thêm --ap-dung mới gỡ")
    ap.add_argument("--ap-dung", action="store_true", help="với --cai-launchd, --go-launchd: làm thật")
    ap.add_argument("--tu-kiem", action="store_true", help="dựng thử trang trong bộ nhớ rồi thoát, không ghi gì: máy chủ dùng để thử bản mới trước khi mở lại")
    a = ap.parse_args(argv)
    goc = a.goc or cay_chinh()
    yk = goc / "medical-ebm-automation"
    if a.tu_kiem:
        tao_may_chu(goc).server_close()
        dung_trang(dung_du_lieu(goc))
        return 0
    if a.cai_launchd or a.go_launchd:
        try:
            return TT.cai_launchd(NHAN_LAUNCHD, [] if a.go_launchd else lenh_tu_mo(goc), a.ap_dung, a.go_launchd)
        except ValueError as e:
            print(f"✗ {e}", file=sys.stderr)
            return 2
    de_tai = de_tai_that(yk)
    if a.study and a.study not in {d["study"] for d in de_tai}:
        print(f"Không có đề tài «{a.study}» trong exports/.", file=sys.stderr)
        return 2
    if a.do:
        for d in de_tai:
            if a.study in (None, d["study"]):
                print(f"Đang đo {d['study']} …", flush=True)
                do_va_luu(goc, d["study"], max(1, a.luong))
    du_lieu = dung_du_lieu(goc)
    _ghi(goc / TEN_TRANG, dung_trang(du_lieu))
    for d in du_lieu["de_tai"]:
        print(f"- {d['study']}: " + (f"đo lúc {d['do']['do_luc']}, khâu đang mở {d['do']['khau_dang_mo'] or '—'}"
                                     if d["do"] else "CHƯA ĐO (chạy lại với --do)"))
    print(f"Đã dựng {goc / TEN_TRANG}")
    if a.mo:
        may, dia_chi = mo_ban_do(goc, a.cong_mang, max(1, a.luong), a.thuong_truc)
        if not a.khong_trinh_duyet:
            webbrowser.open(dia_chi)
        if may is None:
            print(f"Bản đồ đang chạy sẵn ở {dia_chi} — đã mở lại trang đó, cửa sổ này đóng được.", flush=True)
            return 0
        if a.cong_mang and may.server_address[1] != a.cong_mang:
            print(f"Địa chỉ quen của bản đồ (cổng {a.cong_mang}) đang bị chương trình khác giữ, nên lần này bản đồ ở địa chỉ khác.", flush=True)
        print(f"Bản đồ đang mở ở {dia_chi} — đóng cửa sổ này (hoặc Ctrl+C) để tắt.", flush=True)
        dung = threading.Event()
        threading.Thread(target=may.canh.chay, args=(dung,), daemon=True).start()
        if os.name != "nt":  # Windows không thay được chính tiến trình đang chạy: mở lại bằng nút
            threading.Thread(target=TT.canh_ma, args=(may, dung, may.dau_ma, may.ranh, lambda: TT.chay_thu(Path(__file__).resolve(), "--tu-kiem", "--goc", str(goc))),
                             daemon=True).start()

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
        if may.mo_lai:
            TT.mo_lai(Path(__file__).resolve(), sys.argv[1:] if argv is None else argv, may.ma_phien)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
