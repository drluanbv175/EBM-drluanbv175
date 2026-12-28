#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ban_do_3d_bac_si_chung_cu.py — phần việc của BÁC SĨ làm ngay trên bản đồ hệ chứng cứ (bác sĩ 28/12/2026: «đảm bảo bản đồ luôn
được cập nhật ;Tất cả phải chi tiết và thực hiện tác vụ tại bản đồ»). Dùng bởi `ban_do_3d_chung_cu.py --mo`, không chạy riêng.

  - THẺ TUẦN: đọc trọn từng thẻ, chọn áp dụng, không, hoãn, kèm ghi chú; ghi đúng sổ `state/duyet-the-tuan.jsonl` mà
    `ghi_duyet_the_tuan.py` vẫn dùng.
  - VIỆC CHỜ BÁC SĨ: trả lời tại chỗ; lời nguyên văn vào `state/loi-bac-si-chung-cu.jsonl`, rồi trang đưa sẵn phiếu giao Điều phối tổng.
  - TÀI LIỆU nêu trong một việc: đọc ngay trên trang.

Ranh giới, giống bản đồ nghiên cứu: agent trên máy này về nguyên tắc cũng gọi được máy chủ bản đồ, nên trang không bao giờ là bằng
chứng có bác sĩ. Mọi lời chỉ vào sổ khi có người bấm hộp xác nhận của hệ điều hành, và hộp hiện nguyên văn điều sắp ghi. Duyệt chi
Claude API không nhận ở đây (chỉ duyệt trong chat). Không đổi quyết định hay mức chứng cứ của bảng nào."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import ban_do_3d_bac_si as BS  # noqa: E402
import dieu_phoi_tong_chung_cu as TN  # noqa: E402
import ghi_duyet_the_tuan as DT  # noqa: E402

SO_LOI = "loi-bac-si-chung-cu.jsonl"
TEN_HOP = "Bản đồ hệ chứng cứ"
NHAN = {"ap_dung": "Áp dụng", "khong": "Không áp dụng", "hoan": "Hoãn"}
THU_MUC_DOC = ("queue", "EBM-Dashboards/derivatives", "audit")
TRAN_GHI_CHU = 200
_RE_TEP = re.compile(r"(?:queue|EBM-Dashboards/derivatives|audit)/[^\s«»\"'`,;()]+?\.md")
_RE_API = re.compile(r"api_khi_can|--goi-api|claude api", re.I)


def _bam(chu: str) -> str:
    return hashlib.sha256(chu.encode("utf-8")).hexdigest()[:16]


# ── Tài liệu ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def tep_doc(goc: Path, duong: Any) -> Path:
    """Đường dẫn trang gửi lên → tệp thật. Chỉ Markdown trong ba thư mục hồ sơ; lạ ⇒ ValueError."""
    p = Path(duong) if isinstance(duong, str) and duong.strip() else None
    if p is None or p.is_absolute() or p.suffix.lower() != ".md" or any(x.startswith(".") for x in p.parts):
        raise ValueError("Tệp này không mở được từ bản đồ.")
    that = (goc / p).resolve()
    if not that.is_file() or not any(that.is_relative_to((goc / t).resolve()) for t in THU_MUC_DOC):
        raise ValueError("Không thấy tệp này trong hồ sơ.")
    if that.stat().st_size > BS.TRAN_DOC:
        raise ValueError("Tệp này dài quá, mở bằng ứng dụng của máy.")
    return that


def doc_tep(goc: Path, duong: Any) -> Dict[str, Any]:
    p = tep_doc(goc, duong)
    van = p.read_text(encoding="utf-8", errors="replace")
    dau = re.search(r"^#\s+(.+)$", van, re.M)
    return {"ten": dau[1].strip() if dau else p.stem.replace("_", " "), "noi_dung": van, "sua_luc": BS._gio(p)}


def tai_lieu_cua(goc: Path, v: Dict[str, Any]) -> List[str]:
    """Tài liệu đọc được mà một việc nhắc tới, chỉ kể tệp đang có."""
    ra = []
    for t in dict.fromkeys(_RE_TEP.findall(f"{v.get('viec')} {v.get('lenh')}")):
        try:
            tep_doc(goc, t)
            ra.append(t)
        except ValueError:
            pass
    return ra


# ── Thẻ tuần ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def the_tuan(goc: Path) -> Optional[Dict[str, Any]]:
    """Gói tuần mới nhất, từng thẻ kèm nội dung và quyết định đã ghi. Không có gói hay gói không có thẻ ⇒ None."""
    goi = DT.goi_moi_nhat(goc / "queue")
    if goi is None:
        return None
    van = goi.read_text(encoding="utf-8", errors="replace")
    moc = list(re.finditer(r"^(?:\*\*|#{2,4}\s*)\[(W\d{1,2}-\d{2})\]\s*(.*)$", van, re.M))
    so = DT.doc_so(goc / "state" / "duyet-the-tuan.jsonl")
    the: Dict[str, Dict[str, Any]] = {}
    for i, m in enumerate(moc):
        than = van[m.end():moc[i + 1].start() if i + 1 < len(moc) else len(van)]
        cat = re.search(r"^#{1,3} ", than, re.M)
        than = (than[:cat.start()] if cat else than).strip()
        da = so.get(m[1])
        the.setdefault(m[1], {"ma": m[1], "ten": m[2].strip().strip("*").strip(), "than": than, "bam": _bam(m[0] + than),
                              "quyet": {k: da.get(k) for k in ("quyet_dinh", "ghi_chu", "luc")} if da else None})
    thieu = [t for t in DT.the_cua_goi(goi) if t not in the]  # thẻ có mã mà không tách được: nói ra, không giấu
    return {"goi": goi.stem, "tep": f"queue/{goi.name}", "the": list(the.values()), "khong_tach_duoc": thieu} if the or thieu else None


def _xac_nhan(chu: str, hoi: Optional[Callable[[str], bool]]) -> None:
    if len(chu) > BS.TRAN_HOP:
        raise ValueError("Nội dung dài quá một hộp xác nhận. Ghi từng phần, hoặc viết gọn lại.")
    if not BS._MOT_HOP.acquire(blocking=False):
        raise ValueError("Đang có một hộp xác nhận chờ bấm trên màn hình máy này.")
    try:
        if not (hoi or BS.hoi_nguoi)(f"{TEN_HOP}\n\n{chu}"):
            raise ValueError(f"Chưa ghi gì, vì hộp xác nhận chưa được bấm «{BS.DONG_Y}».")
    finally:
        BS._MOT_HOP.release()


def ghi_the(goc: Path, yc: Dict[str, Any], hoi: Optional[Callable[[str], bool]] = None) -> int:
    """Ghi quyết định của bác sĩ cho các thẻ của gói mới nhất. Gói hay thẻ đổi trong lúc đọc ⇒ không ghi (NTD-12)."""
    def kiem() -> Dict[str, Dict[str, Any]]:
        g = the_tuan(goc)
        if g is None or g["goi"] != yc.get("goi"):
            raise ValueError("Đã có gói tuần khác. Mở lại thẻ rồi quyết.")
        return {t["ma"]: t for t in g["the"]}
    co, ds = kiem(), yc.get("the")
    if not isinstance(ds, list) or not ds:
        raise ValueError("Chưa chọn quyết định cho thẻ nào.")
    qd: List[Dict[str, str]] = []
    for x in ds:
        ma, dau, chu = (x.get("ma"), x.get("dau"), x.get("ghi_chu") or "") if isinstance(x, dict) else (None, None, "")
        if ma not in co or ma in [q["the"] for q in qd] or dau not in NHAN or not isinstance(chu, str) or len(chu) > TRAN_GHI_CHU:
            raise ValueError("Có thẻ hoặc ghi chú không hợp lệ. Mở lại thẻ rồi quyết.")
        if x.get("bam") != co[ma]["bam"]:
            raise ValueError("Nội dung một thẻ vừa đổi. Đọc lại rồi quyết.")
        qd.append({"the": ma, "quyet_dinh": dau, "ghi_chu": " ".join(chu.split())})
    dong = [f"{q['the']}: {NHAN[q['quyet_dinh']]}{'. ' + q['ghi_chu'] if q['ghi_chu'] else ''}" for q in qd]
    ten = [f"{d}\n   {co[q['the']]['ten'][:80]}" for d, q in zip(dong, qd)]
    _xac_nhan("Ghi quyết định này của bác sĩ?\n\n" + "\n".join(ten) + f"\n\nChỉ bấm «{BS.DONG_Y}» nếu chính bác sĩ vừa chọn trên bản đồ.", hoi)
    moi = kiem()
    if any(moi.get(q["the"], {}).get("bam") != co[q["the"]]["bam"] for q in qd):
        raise ValueError("Nội dung thẻ đổi trong lúc chờ bấm hộp. Chưa ghi gì.")
    DT.ghi(qd, "bản đồ 3D: " + "; ".join(dong), goc / "state" / "duyet-the-tuan.jsonl")
    return len(qd)


def da_giao(giao: Any, so: int = 15) -> List[Dict[str, Any]]:
    """Việc đã giao từ bản đồ, mới trước; lời giao chỉ trả phần đầu, đủ để gọi tên việc."""
    cho = set(giao.cho_tra_loi().values())
    return [{"id": x["id"], "luc": x.get("luc"), "study": x.get("study") or "", "loi": str(x.get("loi") or "")[:1200],
             "hong": bool(x["ket"].get("hong")), "hoi": x["id"] in cho} for x in list(reversed(giao._doc_nhat_ky()))[:so]]


# ── Trả lời một việc chờ bác sĩ ──────────────────────────────────────────────────────────────────────────────────────
def bam_viec(v: Dict[str, Any]) -> str:
    """Băm của việc đang hiện. Bỏ số ngày treo, vì nó tự đổi mỗi ngày mà việc vẫn là việc cũ."""
    return _bam(re.sub(r"\(\d+ ngày\)", "", str(v.get("viec"))) + "|" + str(v.get("lenh")))


def cach_tra_loi(v: Dict[str, Any]) -> str:
    """"the" (mở thẻ tuần) · "chat" (chi Claude API chỉ duyệt trong chat) · "loi" (trả lời tại chỗ) · "" (không phải việc của bác sĩ)."""
    if v.get("ai") != "bac_si":
        return ""
    chu = f"{v.get('viec')} {v.get('lenh')}"
    return "the" if "ghi_duyet_the_tuan" in chu else "chat" if _RE_API.search(chu) else "loi"


def doc_loi(goc: Path) -> Dict[str, Dict[str, Any]]:
    """Lời sau cùng của bác sĩ cho từng việc. Dòng hỏng thì bỏ qua dòng đó."""
    ra: Dict[str, Dict[str, Any]] = {}
    try:
        dong = (goc / "state" / SO_LOI).read_text(encoding="utf-8").splitlines()
    except OSError:
        return ra
    for d in dong:
        try:
            x = json.loads(d)
            ra[x["khoa"]] = x
        except (ValueError, KeyError, TypeError):
            continue
    return ra


def gan(goc: Path, viec: List[Dict[str, Any]]) -> None:
    """Gắn vào từng việc: tài liệu đọc được, cách trả lời, băm, lời đã ghi. Việc đổi nội dung ⇒ lời cũ không còn tính (NTD-12)."""
    loi = doc_loi(goc)
    for v in viec:
        v["tai_lieu"], v["tra_loi"], v["bam"] = tai_lieu_cua(goc, v), cach_tra_loi(v), bam_viec(v)
        x = loi.get(TN.khoa_viec(v))
        v["da_tra_loi"] = {"loi": x.get("loi"), "luc": x.get("luc")} if x and x.get("bam") == v["bam"] else None


def ghi_loi(goc: Path, yc: Dict[str, Any], viec: List[Dict[str, Any]], hoi: Optional[Callable[[str], bool]] = None) -> Dict[str, str]:
    """Ghi lời bác sĩ cho một việc đang chờ. `viec`: các việc trang đang hiện, đã qua `gan`."""
    v = next((x for x in viec if x.get("bam") == yc.get("bam") and x.get("tra_loi") == "loi"), None)
    if v is None:
        raise ValueError("Việc này không còn chờ, hoặc nội dung vừa đổi. Tải lại rồi trả lời.")
    loi = yc.get("loi")
    if not isinstance(loi, str) or not 1 <= len(loi.strip()) <= BS.TRAN_LOI:
        raise ValueError("Câu trả lời đang trống hoặc quá dài.")
    loi = loi.strip()
    if _RE_API.search(loi):
        raise ValueError("Duyệt chi Claude API chỉ nhận trong chat với Claude, không nhận từ bản đồ.")
    _xac_nhan(f"Ghi lời này làm quyết định của bác sĩ?\n\nViệc: {v['viec'][:500]}\n\nTrả lời: {loi}\n\n"
              f"Chỉ bấm «{BS.DONG_Y}» nếu chính bác sĩ vừa trả lời trên bản đồ.", hoi)
    ghi = {"khoa": TN.khoa_viec(v), "bam": v["bam"], "viec": v["viec"], "lenh": v["lenh"], "loi": loi,
           "luc": datetime.now().astimezone().isoformat(timespec="seconds"), "nguoi_quyet": "bac_si", "kenh": BS.NGUON}
    p = goc / "state" / SO_LOI
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ghi, ensure_ascii=False) + "\n")
    return {"viec": v["viec"], "lenh": v["lenh"], "loi": loi, "luc": ghi["luc"]}
