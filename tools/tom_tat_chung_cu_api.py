#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TÓM TẮT CHỨNG CỨ ⑨ QUA CLAUDE API (Batch): soạn → kiểm chéo ĐỘC LẬP → sửa → kiểm chéo lại → dừng ở cổng sẵn có.

VÌ SAO (07/12/2026)
===================
Bác sĩ: «Làm cả 13 bài bằng API Claude nên hãy ước tính chi phí trước;». Sau khi xem gói ước tính, bác sĩ duyệt nguyên
văn «duyệt API tóm tắt 13 bài theo phương án B, tối đa 30 USD». Phương án B: Sonnet 5.5 soạn và sửa, Opus 5.5 kiểm chéo
(khác model ⇒ độc lập thật hơn); gửi bằng Batch API (giảm 50%). Trước đó bước ⑨ (`tom_tat_chung_cu_word.py`) chỉ chạy
bằng agent trong phiên Claude Code; công cụ này là đường API của CÙNG dây chuyền, KHÔNG thay cổng nào.

DÂY CHUYỀN (mỗi bài)
====================
  0. Gói đọc của `tom_tat_chung_cu_word.chuan_bi` (`~/.ebm-cache/tom-tat-chung-cu/<khoá>/`): `van_ban.txt` tách theo TRANG
     của PDF gắn trong EndNote + `ngu_canh.json`. Định danh không khớp / bài đã rút ⇒ bỏ bài (không gọi API).
  1. NGUỒN GỬI — chỉ gửi tệp mà cổng quyền `kiem_ngu_nghia_api.quyen_gui_toan_van` cho phép (fail-closed):
       · PDF trong EndNote TRÙNG BYTE một tệp kho `toan_van_oa/PMID-<n>_*` được phép gửi ⇒ gửi chính `van_ban.txt`;
       · không thì tìm bản PMC XML được phép (giấy phép CC / bản thảo tác giả) ⇒ gửi chữ XML, chèn mốc `=== TRANG n ===`
         theo trang của PDF EndNote bằng đối chiếu cục bộ (chỉ số trang đi ra ngoài, chữ PDF không bị gửi) — để `trang`
         trong tóm tắt khớp đúng tệp mà cổng `kiem_tom_tat` đối chiếu số liệu;
       · không có tệp nào được phép ⇒ bỏ bài, báo lý do.
  2. SOẠN (Sonnet 5.5, suy nghĩ thích ứng): đúng `HUONG_DAN_DOC` + khuôn `MAU` ⇒ `tom_tat.json`.
  3. KIỂM CHÉO ĐỘC LẬP (Opus 5.5, ngữ cảnh mới, không thấy lời soạn): chấm TỪNG mục `cac_muc_kiem_cheo` với toàn văn theo
     `HUONG_DAN_KIEM_CHEO`; máy dựng `kiem_cheo.json` gắn băm SHA-256 của đúng bản `tom_tat.json` đã chấm.
  4. Cổng tất định `kiem_tom_tat` + cổng `kiem_ket_qua_kiem_cheo`. Còn lỗi ⇒ SỬA (Sonnet: chỉ thay các khoá cấp 1 bị nêu,
     khoá định danh bị khoá) ⇒ kiểm chéo LẠI TOÀN BỘ bản mới (băm mới). Tối đa `SO_VONG_SUA` vòng; vẫn lỗi ⇒ «chưa đạt»,
     KHÔNG dựng Word. Bài «chưa đạt» chỉ đi tiếp khi được SỬA TRONG PHIÊN (đọc toàn văn, ghi `api/sua_trong_phien.json`
     gắn băm bản sửa + căn cứ từng mục) rồi `--kiem-lai` mở đúng MỘT lượt kiểm chéo độc lập (`mo_kiem_lai`).
  5. Đạt cả hai cổng ⇒ `--dung` gọi `tom_tat_chung_cu_word.dung(... gan_endnote=True, ap_dung=True)` như đường cũ.

RÀO
===
- CHẠY KHÔ mặc định: in nguồn gửi, cỡ, ước chi phí. Chỉ `--goi-api` mới tốn tiền, và PHẢI kèm `--tran-usd` > 0 cùng
  `--duyet "<nguyên văn lời bác sĩ>"` (ghi vào sổ lô). Trần là TRẦN, không phải lệnh chi.
- Trần của lô được ép HAI lớp: (a) trước mỗi batch: đã chi của lô + ước TỐI ĐA batch kế (token vào ước + toàn bộ max_tokens,
  `api_claude_nc.uoc_toi_da`) > trần ⇒ dừng, lưu trạng thái; (b) đặt `EBM_API_CLAUDE_TRAN_USD_THANG` = đã chi tháng lúc bắt
  đầu + trần cho TIẾN TRÌNH này ⇒ cầu nối dùng chung tự chặn (kể cả khi phép tính của công cụ này sai).
- «Đã chi của lô» = chênh lệch sổ chi phí tháng (`~/.ebm-api-claude-chi-phi.json`, cầu nối ghi theo `usage` thật) — công cụ
  khác chạy cùng lúc cũng bị tính vào ⇒ nghiêng về phía an toàn.
- Một model cho mỗi batch (sổ chi phí tính giá batch theo model đầu tiên). Batch không nhận `fallbacks`; yêu cầu lỗi/cụt/
  JSON hỏng ⇒ gửi lại MỘT lần ở vòng sau, lần hai vẫn hỏng ⇒ «chưa đạt».
- Không đổi `decision`/`gradeLevel`, không sinh lời dặn bệnh nhân; GRADE trong tóm tắt là máy đánh giá (in ở mục Lưu ý).
- Dưới pytest: cầu nối không dựng khách thật, không đụng sổ thật (rào của `api_claude_nc`).

LỆNH
====
  python3 tools/tom_tat_chung_cu_api.py PMID-31816298 PMID-42365189          # chạy khô: nguồn gửi + ước chi phí
  python3 tools/tom_tat_chung_cu_api.py --tang1-chua-lam                       # chạy khô cho mọi bài tầng 1 chưa có
  python3 tools/tom_tat_chung_cu_api.py PMID-31816298 --goi-api --tran-usd 30 --duyet "<nguyên văn bác sĩ>"
  python3 tools/tom_tat_chung_cu_api.py PMID-31816298 --dung                   # bài đã đạt cổng ⇒ Word + PDF + gắn EndNote
  python3 tools/tom_tat_chung_cu_api.py PMID-41081381 --kiem-lai               # chạy khô: bài «chua_dat» đã sửa đủ điều kiện?
  python3 tools/tom_tat_chung_cu_api.py PMID-41081381 --kiem-lai --goi-api --tran-usd 1 --duyet "<nguyên văn bác sĩ>"
  python3 tools/tom_tat_chung_cu_api.py --trang-thai PMID-31816298             # trạng thái lô/bài
Mã thoát: 0 xong (mọi bài đạt hoặc chạy khô) · 1 có bài chưa đạt · 2 không đo được (thiếu cầu nối/thư viện/gói) ·
3 dừng vì trần / thiếu lời duyệt / hết tín dụng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 — luồng không đổi được mã hoá thì giữ nguyên
        pass

GOC = Path(__file__).resolve().parents[1]
NGUON = "tom_tat_chung_cu_api"
MODEL_SOAN = "claude-sonnet-5-5"
MODEL_KIEM = "claude-opus-5-5"
EFFORT = "high"
MAX_TOKENS_SOAN = 64000
MAX_TOKENS_SUA = 64000
MAX_TOKENS_KIEM = 32000
SO_VONG_SUA = 2
SO_LAN_GUI_LAI = 1
LOI_DUYET_TOI_THIEU = 10
# Khoá định danh — bước sửa KHÔNG được thay (máy đặt lại từ bản ghi EndNote).
KHOA_KHOA = ("phien_ban_khuon", "khoa", "pmid", "doi", "loai_thiet_ke", "nguoi_soan")
NGUOI_SOAN = ("Claude Sonnet 5.5 qua API (soạn, sửa) · kiểm chéo độc lập Claude Opus 5.5 — đề xuất, chưa qua bác sĩ")
NGUOI_KIEM = "Claude Opus 5.5 qua API (ngữ cảnh mới, không soạn bản này)"
# Đối chiếu đoạn XML ↔ trang PDF: tỷ lệ 3-gram chữ của đoạn có trên trang tối thiểu để nhận trang đó.
NGUONG_KHOP_TRANG = 0.30
# Mô hình ước chi phí (đo 07/12/2026 trên 238 tóm tắt guideline có sẵn + bảng giá cầu nối): ký tự/token tiếng Anh nghiêng
# cao, tiếng Việt theo `KY_TU_MOI_TOKEN` đã hiệu chỉnh của cầu nối. Chỉ để CHẠY KHÔ báo quy mô — trần dùng `uoc_toi_da`.
KY_TU_MOI_TOKEN_EN = 3.5
KY_TU_TOM_TAT = {"thap": 41_000, "cao": 63_000}


# ───────────────────────── nạp mô-đun anh em ─────────────────────────

def _nap(ten: str, duong: Path):
    if ten in sys.modules:
        return sys.modules[ten]
    sp = importlib.util.spec_from_file_location(ten, duong)
    if sp is None or sp.loader is None:
        raise ImportError(str(duong))
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


def tt():
    """Mô-đun bước ⑨ (cổng, khuôn, gói đọc, dựng Word) — nguồn sự thật DUY NHẤT của luật tóm tắt."""
    return _nap("_ttapi_tt", Path(__file__).resolve().parent / "tom_tat_chung_cu_word.py")


def kna():
    """Cổng quyền gửi toàn văn + bóc đoạn JATS."""
    return _nap("_ttapi_kna", Path(__file__).resolve().parent / "kiem_ngu_nghia_api.py")


def duong_cau_noi(chi_dinh: Optional[str] = None) -> Path:
    if chi_dinh:
        return Path(chi_dinh)
    if os.environ.get("EBM_CAU_NOI_API"):
        return Path(os.environ["EBM_CAU_NOI_API"])
    return tt().goc_du_lieu("medical-ebm-automation") / "tools" / "api_claude_nc.py"


def nap_cau_noi(chi_dinh: Optional[str] = None):
    """Cầu nối API dùng chung của repo y khoa; vắng ⇒ None (phiên một-repo / worktree chưa nối engine)."""
    d = duong_cau_noi(chi_dinh)
    if not d.is_file():
        return None
    if str(d.parent) not in sys.path:
        sys.path.insert(0, str(d.parent))
    return _nap("_ttapi_cau_noi", d)


# ───────────────────────── nguồn gửi (cổng quyền, fail-closed) ─────────────────────────

def kho_toan_van() -> Path:
    return tt().goc_du_lieu("EBM-Dashboards") / "toan_van_oa"


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def nguon_gui(bg: Dict[str, Any], *, kho: Optional[Path] = None,
              quyen: Optional[Callable[[Path, str], Tuple[bool, str]]] = None) -> Dict[str, Any]:
    """Tệp nào được gửi cho API. `{"loai": "pdf_endnote"|"xml_can_trang"|None, "tep": tên, "ly_do": …}`.

    PDF trong EndNote chỉ được gửi khi TRÙNG BYTE một tệp kho được phép (quyền xét theo tệp kho — tên tệp mang loại nguồn).
    Không thì lấy bản PMC XML được phép. Không có gì ⇒ loai None (không gửi)."""
    kho = kho or kho_toan_van()
    quyen = quyen or kna().ham_quyen_theo_thu_muc(kho.parent)
    pmid, doi = bg.get("pmid"), bg.get("doi") or ""
    if not pmid:
        return {"loai": None, "tep": None, "ly_do": "bản ghi không có PMID — không tra được tệp kho"}
    ung_vien = sorted(kho.glob(f"PMID-{pmid}_*"))
    pdf = Path(bg["pdf"][0]) if bg.get("pdf") else None
    ly_do_tu_choi: List[str] = []
    if pdf and pdf.is_file():
        h = _sha(pdf)
        for f in ung_vien:
            if f.suffix.lower() == ".pdf" and _sha(f) == h:
                ok, ly = quyen(f, doi)
                if ok:
                    return {"loai": "pdf_endnote", "tep": f.name, "ly_do": ly}
                ly_do_tu_choi.append(f"{f.name}: {ly}")
    for f in ung_vien:
        if re.search(r"_PMC\d+\.xml$", f.name):
            ok, ly = quyen(f, doi)
            if ok:
                return {"loai": "xml_can_trang", "tep": f.name, "ly_do": ly
                        + (f" (PDF EndNote không gửi được: {'; '.join(ly_do_tu_choi)})" if ly_do_tu_choi else "")}
            ly_do_tu_choi.append(f"{f.name}: {ly}")
    return {"loai": None, "tep": None,
            "ly_do": "không tệp nào được phép gửi" + (f" — {'; '.join(ly_do_tu_choi)}" if ly_do_tu_choi else
                                                     " (PDF EndNote không trùng tệp kho nào, không có PMC XML)")}


def _ba_gram(s: str) -> set:
    t = re.findall(r"[a-z0-9]+", s.lower())
    return {" ".join(t[i:i + 3]) for i in range(len(t) - 2)}


_NHAN_BANG = re.compile(r"^\[([^\]]{1,170})\]")
MOC_NGOAI_TRANG = ("=== NGOÀI TRANG — dòng bảng của bản PMC KHÔNG tìm thấy trong lớp chữ của PDF EndNote (bảng ảnh/phụ lục). "
                   "Số chỉ có ở khối này KHÔNG được dùng ở bất kỳ trường nào (cổng đối chiếu số với PDF EndNote sẽ chặn); "
                   "điều quan trọng chỉ có ở đây ⇒ ghi vào `can_xac_nhan` ===")
# Trang chung của MỘT bảng: tỷ lệ 3-gram GỘP mọi dòng của bảng có trên một trang. Chữ bảng trong PDF bị xáo thứ tự nên
# từng dòng hiếm khi đạt `NGUONG_KHOP_TRANG` (đo 07/12/2026: dòng bảng trung vị 0,14–0,40, đoạn văn trung vị 1,0).
NGUONG_KHOP_BANG = 0.15


def _trang_tot_nhat(g: set, bo_trang: Sequence[set]) -> Tuple[Optional[int], float]:
    best, diem = None, 0.0
    if g:
        for so, bt in enumerate(bo_trang, 1):
            if bt:
                s = len(g & bt) / len(g)
                if s > diem:
                    best, diem = so, s
    return best, diem


def chen_trang(doan: Sequence[str], trang: Sequence[str], nguong: float = NGUONG_KHOP_TRANG) -> Tuple[str, Dict[str, int]]:
    """Chữ XML (danh sách đoạn) có mốc `=== TRANG n ===` theo trang PDF EndNote mà đoạn đó nằm (đối chiếu 3-gram cục bộ).

    Đoạn văn không khớp trang nào (≥ `nguong`) nhận trang của đoạn trước nó (thứ tự đoạn XML ≈ thứ tự trang). Dòng bảng
    (mở đầu «[nhãn — chú thích]») không tự khớp thì nhận TRANG CHUNG của cả bảng (gộp mọi dòng cùng nhãn, ≥
    `NGUONG_KHOP_BANG`). Đoạn được xếp theo (trang, thứ tự gốc). Trả (văn bản, thống kê khớp)."""
    bo_trang = [_ba_gram(x) for x in trang]
    trang_bang: Dict[str, int] = {}
    nhom: Dict[str, set] = {}
    for d in doan:
        mb = _NHAN_BANG.match(d)
        if mb:
            nhom.setdefault(mb.group(1), set()).update(_ba_gram(d[mb.end():]))
    for nhan, g in nhom.items():
        so, diem = _trang_tot_nhat(g, bo_trang)
        if so is not None and diem >= NGUONG_KHOP_BANG:
            trang_bang[nhan] = so
    gan: List[Tuple[int, int, str]] = []
    truoc = 1
    khop = doan_khong_khop = ngoai_trang = 0
    for i, d in enumerate(doan):
        best, diem = _trang_tot_nhat(_ba_gram(d), bo_trang)
        mb = _NHAN_BANG.match(d)
        if best is not None and diem >= nguong:
            so = best
            khop += 1
        elif mb and mb.group(1) in trang_bang:
            so = trang_bang[mb.group(1)]
            khop += 1
        elif mb:
            # bảng không có trong lớp chữ của PDF EndNote (bảng ảnh/phụ lục) ⇒ KHÔNG đoán trang
            so = 0
            ngoai_trang += 1
        else:
            so = truoc
            doan_khong_khop += 1
        if not mb:
            truoc = so
        gan.append((so, i, d))
    gan.sort(key=lambda x: (x[0] if x[0] > 0 else 10 ** 6, x[1]))
    dong: List[str] = []
    hien = None
    for so, _, d in gan:
        if so != hien:
            dong.append(f"=== TRANG {so} ===" if so > 0 else MOC_NGOAI_TRANG)
            hien = so
        dong.append(d)
    return "\n\n".join(dong), {"doan": len(doan), "khop": khop, "khong_khop": doan_khong_khop, "ngoai_trang": ngoai_trang}


def van_ban_gui(goi: Path, ng: Dict[str, Any], *, kho: Optional[Path] = None) -> Tuple[str, Dict[str, Any]]:
    """Chữ sẽ gửi (đúng loại nguồn đã được phép) + thống kê."""
    trang = tt().doc_van_ban(goi)
    if ng["loai"] == "pdf_endnote":
        return tt().ghep_van_ban(trang), {"so_trang": len(trang)}
    if ng["loai"] == "xml_can_trang":
        xml = (kho or kho_toan_van()) / ng["tep"]
        doan = kna()._doan_xml(xml.read_text(encoding="utf-8", errors="replace"), co_bang=True)
        chu, tk = chen_trang(doan, trang)
        return chu, dict(tk, so_trang=len(trang))
    raise ValueError("nguồn không được phép gửi")


# ───────────────────────── lời nhắn cho model ─────────────────────────

_ANH_XA = ("Trong lượt API này: `van_ban.txt` là khối <toan_van> (mỗi trang mở đầu bằng `=== TRANG n ===`); "
           "`ngu_canh.json` là khối <ngu_canh>.")


def he_thong_soan() -> str:
    m = tt()
    return (m.huong_dan_doc() + "\n```json\n" + json.dumps(m.MAU, ensure_ascii=False, indent=1) + "\n```\n\n"
            + _ANH_XA + "\nTrả về DUY NHẤT một đối tượng JSON đúng khuôn trên (không rào ```, không lời dẫn, không bình "
            "luận). `nguoi_soan` để nguyên — máy tự điền.")


def he_thong_kiem() -> str:
    return (tt().HUONG_DAN_KIEM_CHEO + "\n" + _ANH_XA + " Danh sách mục cần chấm là khối <can_kiem> (`duong_dan` + "
            "`noi_dung`). Máy tự ghi `tom_tat_sha256`, `nguoi_kiem`, `luc` — bạn KHÔNG ghi.\n"
            "Trả về DUY NHẤT JSON gọn (không rào ```): {\"muc\": [[\"<duong_dan sao y>\", \"<ket_luan>\", [<trang>], "
            "\"<ghi_chu>\"], …]} — MỖI mục của <can_kiem> đúng MỘT lần, theo đúng thứ tự, `ghi_chu` để \"\" khi kết luận "
            "là dung/suy_luan_hop_ly/ngoai_bai_co_nguon; bắt buộc ghi khi sai/khong_co_trong_bai (sai ở đâu, bài viết gì, "
            "trang).")


HUONG_DAN_SUA = (
    "SỬA bản tóm tắt của bạn theo các lỗi dưới đây. <loi_cong> là lỗi của cổng TẤT ĐỊNH (máy kiểm số/trang/khuôn); "
    "<loi_kiem_cheo> là kết luận của một người kiểm chéo ĐỘC LẬP đã đọc toàn văn. Đọc lại đúng chỗ trong <toan_van> rồi "
    "sửa cho ĐÚNG BÀI — không viết lệch bài để làm vừa người kiểm; nếu bạn chắc người kiểm sai, giữ câu nhưng viết lại cho "
    "rõ căn cứ (trang) để lượt kiểm sau đối chiếu được. Giữ nguyên mọi phần không bị nêu. Không đổi các khoá "
    + ", ".join(KHOA_KHOA) + ".\nTrả về DUY NHẤT JSON (không rào ```): {\"thay\": {\"<khoá cấp 1>\": <GIÁ TRỊ MỚI ĐẦY ĐỦ của "
    "khoá đó>, …}, \"giai_trinh\": [{\"duong_dan\": \"…\", \"da_sua\": \"…\"}]} — chỉ những khoá cấp 1 có thay đổi; giá trị "
    "là TOÀN BỘ khoá đó sau khi sửa (vd cả danh sách `khuyen_cao`), không phải đoạn vá.")


def _ngu_canh_gon(nc: Dict[str, Any]) -> Dict[str, Any]:
    """Ngữ cảnh dashboard đủ để hiểu bài đang được dùng thế nào — bỏ đường dẫn tệp, băm, giờ."""
    bg = nc.get("ban_ghi") or {}
    giu = ("dashboard", "chu_de", "muc", "tieu_de_muc", "vai", "ban_cu", "decision", "gradeLevel", "design",
           "population", "action", "monitoring", "vn")
    return {"ban_ghi": {k: bg.get(k) for k in ("khoa", "pmid", "doi", "tieu_de", "nam", "tac_gia", "tap_chi")},
            "tang_uu_tien": nc.get("tang_uu_tien"),
            "ngu_canh_dashboard": [{k: x.get(k) for k in giu if x.get(k) not in (None, "", [])}
                                   for x in (nc.get("ngu_canh_dashboard") or [])]}


def _khoi(ten: str, noi_dung: str) -> str:
    return f"<{ten}>\n{noi_dung}\n</{ten}>"


def _tham_so(API, noi_dung: str, he_thong: str, model: str, max_tokens: int) -> Dict[str, Any]:
    p = API.tham_so(noi_dung, he_thong=he_thong, model=model, max_tokens=max_tokens, effort=EFFORT)
    if p["model"] in API.MODEL_HIEN_HANH:
        p["thinking"] = {"type": "adaptive"}
    return p


def yeu_cau_soan(API, khoa: str, van_ban: str, nc: Dict[str, Any], lan: int) -> Tuple[str, Dict[str, Any]]:
    nd = "\n\n".join([_khoi("toan_van", van_ban), _khoi("ngu_canh", json.dumps(_ngu_canh_gon(nc), ensure_ascii=False)),
                      f"Viết tom_tat.json cho {khoa} theo hướng dẫn hệ thống. Trả về DUY NHẤT JSON."])
    return f"{khoa}_soan{lan}", _tham_so(API, nd, he_thong_soan(), MODEL_SOAN, MAX_TOKENS_SOAN)


def yeu_cau_kiem(API, khoa: str, van_ban: str, muc: Sequence[Tuple[str, str]], lan: int) -> Tuple[str, Dict[str, Any]]:
    ck = json.dumps([{"duong_dan": d, "noi_dung": n} for d, n in muc], ensure_ascii=False, indent=0)
    nd = "\n\n".join([_khoi("toan_van", van_ban), _khoi("can_kiem", ck),
                      f"Chấm từng mục của <can_kiem> ({len(muc)} mục). Trả về DUY NHẤT JSON gọn."])
    return f"{khoa}_kiem{lan}", _tham_so(API, nd, he_thong_kiem(), MODEL_KIEM, MAX_TOKENS_KIEM)


def yeu_cau_sua(API, khoa: str, van_ban: str, nc: Dict[str, Any], tom_tat: Dict[str, Any], loi_cong: Sequence[str],
                loi_kiem: Sequence[Dict[str, Any]], lan: int) -> Tuple[str, Dict[str, Any]]:
    nd = "\n\n".join([
        _khoi("toan_van", van_ban),
        _khoi("ngu_canh", json.dumps(_ngu_canh_gon(nc), ensure_ascii=False)),
        _khoi("tom_tat_hien_tai", json.dumps(tom_tat, ensure_ascii=False, indent=1)),
        _khoi("loi_cong", "\n".join(f"- {x}" for x in loi_cong) or "(không có)"),
        _khoi("loi_kiem_cheo", json.dumps(list(loi_kiem), ensure_ascii=False, indent=1) if loi_kiem else "(không có)"),
        HUONG_DAN_SUA])
    return f"{khoa}_sua{lan}", _tham_so(API, nd, he_thong_soan(), MODEL_SOAN, MAX_TOKENS_SUA)


# ───────────────────────── áp kết quả (tất định) ─────────────────────────

def ap_tom_tat(goi: Path, moi: Any, bg: Dict[str, Any]) -> Dict[str, Any]:
    """Ghi `tom_tat.json` từ JSON model trả: khoá định danh đặt lại từ bản ghi EndNote (không tin model)."""
    if not isinstance(moi, dict):
        raise ValueError("bản soạn không phải đối tượng JSON")
    moi = dict(moi)
    moi["phien_ban_khuon"] = tt().PHIEN_BAN_KHUON
    moi["khoa"] = bg["khoa"]
    if bg.get("pmid"):
        moi["pmid"] = bg["pmid"]
    if bg.get("doi"):
        moi["doi"] = bg["doi"]
    moi["nguoi_soan"] = NGUOI_SOAN
    (goi / "tom_tat.json").write_text(json.dumps(moi, ensure_ascii=False, indent=2), encoding="utf-8")
    return moi


def ap_sua(goi: Path, tom_tat: Dict[str, Any], tra: Any, bg: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Thay các khoá cấp 1 model trả trong `thay`; khoá định danh bị từ chối (ghi vào danh sách bỏ qua)."""
    if not isinstance(tra, dict) or not isinstance(tra.get("thay"), dict):
        raise ValueError("bản sửa thiếu đối tượng «thay»")
    moi = dict(tom_tat)
    bo: List[str] = []
    for k, v in tra["thay"].items():
        if k in KHOA_KHOA:
            bo.append(k)
            continue
        moi[k] = v
    return ap_tom_tat(goi, moi, bg), bo


def ap_kiem_cheo(goi: Path, tom_tat: Dict[str, Any], tra: Any) -> Dict[str, Any]:
    """Dựng `kiem_cheo.json` (khuôn của cổng) từ JSON gọn của người kiểm, gắn băm của ĐÚNG bản `tom_tat.json` trên đĩa.
    Mục lạ (đường dẫn không có trong danh sách) bị bỏ; mục thiếu để cổng `kiem_ket_qua_kiem_cheo` báo «bỏ sót»."""
    m = tt()
    if not isinstance(tra, dict) or not isinstance(tra.get("muc"), list):
        raise ValueError("kết quả kiểm chéo thiếu danh sách «muc»")
    hop_le = {d for d, _ in m.cac_muc_kiem_cheo(tom_tat)}
    muc: List[Dict[str, Any]] = []
    da = set()
    for x in tra["muc"]:
        if isinstance(x, dict):
            d, kl, tr, gc = x.get("duong_dan"), x.get("ket_luan"), x.get("trang"), x.get("ghi_chu")
        elif isinstance(x, list) and len(x) >= 2:
            d, kl = x[0], x[1]
            tr = x[2] if len(x) > 2 else []
            gc = x[3] if len(x) > 3 else ""
        else:
            continue
        if d not in hop_le or d in da:
            continue
        da.add(d)
        muc.append({"duong_dan": d, "ket_luan": kl, "trang": tr if isinstance(tr, list) else [tr],
                    "ghi_chu": str(gc or "")})
    kc = {"phien_ban": 1, "tom_tat_sha256": m.bam_tom_tat(goi), "nguoi_kiem": NGUOI_KIEM,
          "luc": dt.datetime.now().isoformat(timespec="seconds"), "muc": muc}
    (goi / "kiem_cheo.json").write_text(json.dumps(kc, ensure_ascii=False, indent=1), encoding="utf-8")
    return kc


def danh_gia(goi: Path) -> Tuple[List[str], List[str], List[Dict[str, Any]]]:
    """(lỗi cổng tất định, lỗi cổng kiểm chéo, các mục kiểm chéo sai/không có trong bài) của bản trên đĩa."""
    m = tt()
    tom = json.loads((goi / "tom_tat.json").read_text(encoding="utf-8"))
    nc = json.loads((goi / "ngu_canh.json").read_text(encoding="utf-8"))
    loi_cong = m.kiem_tom_tat(tom, m.doc_van_ban(goi), nc)
    loi_kc = m.kiem_ket_qua_kiem_cheo(goi, tom)
    sai: List[Dict[str, Any]] = []
    kc_tep = goi / "kiem_cheo.json"
    if kc_tep.is_file():
        try:
            kc = json.loads(kc_tep.read_text(encoding="utf-8"))
            sai = [x for x in kc.get("muc") or [] if x.get("ket_luan") in ("sai", "khong_co_trong_bai")
                   or x.get("ket_luan") not in m.KET_LUAN_KIEM_CHEO]
        except ValueError:
            pass
    return loi_cong, loi_kc, sai


# ───────────────────────── trạng thái bài + sổ lô ─────────────────────────

def thu_muc_api(goi: Path) -> Path:
    d = goi / "api"
    d.mkdir(parents=True, exist_ok=True)
    return d


def doc_trang_thai(goi: Path) -> Dict[str, Any]:
    f = goi / "api" / "trang_thai.json"
    if f.is_file():
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return {"buoc": "soan", "vong_sua": 0, "lan_soan": 0, "lan_kiem": 0, "lan_sua": 0, "gui_lai": 0, "lich_su": []}


def ghi_trang_thai(goi: Path, st: Dict[str, Any]) -> None:
    (thu_muc_api(goi) / "trang_thai.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


TEP_SUA_TRONG_PHIEN = "sua_trong_phien.json"
KHOA_SUA_TRONG_PHIEN = ("nguoi_sua", "ly_do", "can_cu", "sau", "tom_tat_sha256_sau")


def mo_kiem_lai(goi: Path, khoa: str, *, ap_dung: bool) -> Tuple[bool, str]:
    """Bài «chua_dat» đã được SỬA TRONG PHIÊN (người/agent đọc toàn văn) ⇒ mở đúng MỘT lượt kiểm chéo độc lập trên bản mới.

    Vì sao (07/12/2026): PMID-41081381 dừng «chua_dat» sau 2 vòng sửa Sonnet, còn 2 mục kiểm chéo sai có thật. Phiên Claude
    Code tự đối chiếu bảng khuyến cáo, sửa đúng 2 trường, rồi phải SỬA TAY `trang_thai.json` để công cụ chạy lại lượt kiểm,
    vì công cụ không có đường chính thức. Hàm này thay việc sửa tay bằng một cửa có điều kiện, fail-closed:
      · trạng thái phải là «chua_dat» (bài khác không cần cửa này);
      · `api/sua_trong_phien.json` có đủ `KHOA_SUA_TRONG_PHIEN`, trong đó `tom_tat_sha256_sau` TRÙNG băm `tom_tat.json` hiện
        tại (sửa xong mà còn đổi gì nữa ⇒ không khớp ⇒ chặn);
      · bản ghi phủ MỌI mục còn «sai» của lượt kiểm trước, mỗi mục có căn cứ (trang/nguyên văn) không rỗng;
      · bản sửa không còn lỗi cổng tất định `kiem_tom_tat`;
      · mỗi bản sửa (theo băm) chỉ mở kiểm lại MỘT lần — không thành vòng sửa thứ ba trá hình.
    Không mở thêm vòng sửa nào: `vong_sua` giữ nguyên ≥ `SO_VONG_SUA`, lượt kiểm còn «sai» ⇒ lại «chua_dat».
    `ap_dung=False` (chạy khô) chỉ kiểm điều kiện, không đổi trạng thái."""
    st = doc_trang_thai(goi)
    if st.get("buoc") != "chua_dat":
        return False, f"chỉ mở kiểm lại cho bài «chua_dat» (hiện «{st.get('buoc')}»)"
    tep = goi / "api" / TEP_SUA_TRONG_PHIEN
    try:
        ghi = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, f"thiếu/hỏng api/{TEP_SUA_TRONG_PHIEN} — ghi lại lần sửa trong phiên trước khi kiểm lại"
    thieu = [k for k in KHOA_SUA_TRONG_PHIEN if not ghi.get(k)]
    if thieu:
        return False, f"bản ghi sửa trong phiên thiếu khoá: {', '.join(thieu)}"
    sha = hashlib.sha256((goi / "tom_tat.json").read_bytes()).hexdigest()
    if ghi["tom_tat_sha256_sau"] != sha:
        return False, "băm tom_tat.json hiện tại KHÔNG khớp bản ghi sửa trong phiên (đã đổi sau khi ghi?) — chặn"
    if sha in (st.get("kiem_lai") or []):
        return False, "bản sửa này đã được kiểm lại một lần — sửa tiếp (bản ghi mới) hoặc giữ «chua_dat»"
    can_cu, sau = ghi.get("can_cu") or {}, ghi.get("sau") or {}
    chua_phu = [x.get("duong_dan") for x in st.get("loi_kiem") or []
                if x.get("duong_dan") not in sau or not str(can_cu.get(x.get("duong_dan")) or "").strip()]
    if chua_phu:
        return False, f"bản ghi chưa phủ (kèm căn cứ) mục còn sai: {', '.join(map(str, chua_phu))}"
    loi_cong = danh_gia(goi)[0]
    if loi_cong:
        return False, f"bản sửa còn {len(loi_cong)} lỗi cổng tất định — sửa tiếp: {'; '.join(loi_cong[:3])}"
    if not ap_dung:
        return True, "đủ điều kiện kiểm lại (chạy khô — chưa đổi trạng thái)"
    st["lich_su"].append({"cid": f"{khoa}_sua_trong_phien", "luc": dt.datetime.now().isoformat(timespec="seconds"),
                          "loai": "SuaTrongPhien", "nguoi_sua": ghi["nguoi_sua"], "vao": 0, "ra": 0})
    st["loi_kiem_truoc_sua_trong_phien"] = st.pop("loi_kiem", [])
    st.pop("ly_do", None)
    st.setdefault("kiem_lai", []).append(sha)
    st["buoc"] = "kiem"
    (goi / "kiem_cheo.json").unlink(missing_ok=True)  # kiểm chéo của bản cũ hết hiệu lực
    ghi_trang_thai(goi, st)
    return True, "đã mở một lượt kiểm chéo lại"


def _luu_tra(goi: Path, cid: str, van_ban: str) -> None:
    (thu_muc_api(goi) / f"{cid}.txt").write_text(van_ban or "", encoding="utf-8")


def thu_muc_lo() -> Path:
    d = tt().CACHE / "_api_lo"
    d.mkdir(parents=True, exist_ok=True)
    return d


def da_chi_thang(API) -> float:
    return float(API.doc_so_chi_phi().get("usd") or 0.0)


def vuot_tran(da_chi_lo: float, uoc_toi_da: Optional[float], tran: float) -> bool:
    """True ⇒ KHÔNG nộp batch kế. Ước tối đa không tính được (model chưa ghi giá) ⇒ coi là vượt (fail-closed)."""
    if uoc_toi_da is None:
        return True
    return da_chi_lo + uoc_toi_da > tran + 1e-9


# ───────────────────────── ước chi phí (chạy khô) ─────────────────────────

def uoc_chi_phi_bai(API, ky_tu_gui: int, kich_ban: str) -> float:
    """Ước chi phí MỘT bài theo phương án B (Batch, không cache): soạn + kiểm + (sửa + kiểm) × vòng — chỉ để báo quy mô."""
    s = KY_TU_TOM_TAT[kich_ban] / API.KY_TU_MOI_TOKEN
    t = ky_tu_gui / KY_TU_MOI_TOKEN_EN
    he = 10_000
    nghi = {"thap": 5_000, "cao": 15_000}[kich_ban]
    kiem_ra = {"thap": 6_000, "cao": 12_000}[kich_ban]
    vong = {"thap": 1, "cao": 2}[kich_ban]
    usd = API.uoc_chi_phi(int(he + t + 2_000), int(s + nghi), MODEL_SOAN, batch=True)
    usd += API.uoc_chi_phi(int(t + s + 4_000), int(kiem_ra + nghi), MODEL_KIEM, batch=True)
    for _ in range(vong):
        usd += API.uoc_chi_phi(int(he + t + s + 6_000), int(s * 0.5 + nghi), MODEL_SOAN, batch=True)
        usd += API.uoc_chi_phi(int(t + s + 4_000), int(kiem_ra + nghi), MODEL_KIEM, batch=True)
    return usd * (1.2 if kich_ban == "cao" else 1.0)


# ───────────────────────── chuẩn bị danh sách bài ─────────────────────────

def chuan_bi_bai(thu_vien: Path, ma: str, *, kho: Optional[Path] = None, quyen=None) -> Dict[str, Any]:
    """Bản ghi + gói đọc + nguồn gửi + chữ gửi của một bài. Lỗi ⇒ `{"loi": …, "ma_thoat": n}`."""
    m = tt()
    bg = m.tim_ban_ghi(thu_vien, ma)
    if bg is None:
        return {"ma": ma, "loi": "không thấy bản ghi có PDF trong EndNote", "ma_thoat": 2}
    goi = m.CACHE / bg["khoa"]
    if not ((goi / "van_ban.txt").is_file() and (goi / "ngu_canh.json").is_file()):
        rc, goi2 = m.chuan_bi(thu_vien, ma)
        if rc != 0 or goi2 is None:
            return {"ma": ma, "khoa": bg["khoa"], "loi": f"chuan_bi mã {rc}", "ma_thoat": rc or 2}
    nc = json.loads((goi / "ngu_canh.json").read_text(encoding="utf-8"))
    if not (nc.get("dinh_danh") or {}).get("khop"):
        return {"ma": ma, "khoa": bg["khoa"], "loi": "định danh PDF không khớp bản ghi — chặn", "ma_thoat": 3}
    if (nc.get("rut_bai") or {}).get("trang_thai") == "da_rut":
        return {"ma": ma, "khoa": bg["khoa"], "loi": "bài đã bị rút — chặn", "ma_thoat": 3}
    ng = nguon_gui(bg, kho=kho, quyen=quyen)
    if ng["loai"] is None:
        return {"ma": ma, "khoa": bg["khoa"], "loi": f"không gửi API: {ng['ly_do']}", "ma_thoat": 2, "nguon": ng}
    chu, tk = van_ban_gui(goi, ng, kho=kho)
    return {"ma": ma, "khoa": bg["khoa"], "bg": bg, "goi": goi, "nc": nc, "nguon": ng, "van_ban": chu, "thong_ke": tk}


# ───────────────────────── vòng chạy API ─────────────────────────

def _yeu_cau_cua(API, b: Dict[str, Any]) -> Optional[Tuple[str, Dict[str, Any]]]:
    goi, st = b["goi"], b["st"]
    if st["buoc"] == "soan":
        return yeu_cau_soan(API, b["khoa"], b["van_ban"], b["nc"], st["lan_soan"] + 1)
    if st["buoc"] == "kiem":
        tom = json.loads((goi / "tom_tat.json").read_text(encoding="utf-8"))
        return yeu_cau_kiem(API, b["khoa"], b["van_ban"], tt().cac_muc_kiem_cheo(tom), st["lan_kiem"] + 1)
    if st["buoc"] == "sua":
        tom = json.loads((goi / "tom_tat.json").read_text(encoding="utf-8"))
        return yeu_cau_sua(API, b["khoa"], b["van_ban"], b["nc"], tom, st.get("loi_cong") or [], st.get("loi_kiem") or [],
                           st["lan_sua"] + 1)
    return None


def _sau_kiem(b: Dict[str, Any]) -> None:
    """Sau một lượt kiểm chéo: đạt cả hai cổng ⇒ xong; còn lỗi ⇒ sửa (nếu còn vòng) hoặc chưa đạt."""
    st = b["st"]
    loi_cong, loi_kc, sai = danh_gia(b["goi"])
    if not loi_cong and not loi_kc:
        st["buoc"] = "xong"
        st.pop("loi_cong", None)
        st.pop("loi_kiem", None)
        return
    st["loi_cong"] = loi_cong
    # mục bỏ sót cũng là lỗi của lượt kiểm, không phải của bản soạn ⇒ chỉ đưa mục sai/không có trong bài cho người sửa
    st["loi_kiem"] = [{"duong_dan": x.get("duong_dan"), "ket_luan": x.get("ket_luan"), "ghi_chu": x.get("ghi_chu")}
                      for x in sai]
    if not loi_cong and not sai:
        # chỉ còn lỗi bỏ sót mục ⇒ kiểm lại (không phải sửa), tính như gửi lại
        if st.get("gui_lai", 0) < SO_LAN_GUI_LAI:
            st["gui_lai"] = st.get("gui_lai", 0) + 1
            st["buoc"] = "kiem"
            return
        st["buoc"] = "chua_dat"
        st["ly_do"] = "kiểm chéo bỏ sót mục sau khi gửi lại: " + "; ".join(loi_kc[:5])
        return
    if st["vong_sua"] < SO_VONG_SUA:
        st["buoc"] = "sua"
        return
    st["buoc"] = "chua_dat"
    st["ly_do"] = f"còn {len(loi_cong)} lỗi cổng, {len(sai)} mục kiểm chéo sai sau {SO_VONG_SUA} vòng sửa"


def ap_ket_qua(API, b: Dict[str, Any], cid: str, kq: Any) -> None:
    """Áp kết quả MỘT yêu cầu vào bài (tất định). Lỗi/cụt/JSON hỏng ⇒ gửi lại một lần, rồi «chưa đạt»."""
    st, goi = b["st"], b["goi"]
    buoc = st["buoc"]
    st["lich_su"].append({"cid": cid, "luc": dt.datetime.now().isoformat(timespec="seconds"),
                          "loai": type(kq).__name__,
                          **({"vao": kq.token_vao, "ra": kq.token_ra} if hasattr(kq, "token_vao") else {})})
    try:
        if isinstance(kq, Exception):
            raise kq
        _luu_tra(goi, cid, kq.van_ban)
        js = API.doc_json(kq.van_ban)
        if buoc == "soan":
            st["lan_soan"] += 1
            ap_tom_tat(goi, js, b["bg"])
            st["buoc"] = "kiem"
        elif buoc == "kiem":
            st["lan_kiem"] += 1
            tom = json.loads((goi / "tom_tat.json").read_text(encoding="utf-8"))
            ap_kiem_cheo(goi, tom, js)
            _sau_kiem(b)
        elif buoc == "sua":
            st["lan_sua"] += 1
            st["vong_sua"] += 1
            tom = json.loads((goi / "tom_tat.json").read_text(encoding="utf-8"))
            _, bo = ap_sua(goi, tom, js, b["bg"])
            if bo:
                st["lich_su"][-1]["bo_khoa_khoa"] = bo
            (goi / "kiem_cheo.json").unlink(missing_ok=True)  # bản mới ⇒ kiểm chéo cũ hết hiệu lực
            st["buoc"] = "kiem"
    except Exception as exc:  # noqa: BLE001 — mọi hỏng của MỘT yêu cầu chỉ ảnh hưởng bài đó
        st["lich_su"][-1]["loi"] = f"{type(exc).__name__}: {str(exc)[:200]}"
        if st.get("gui_lai", 0) < SO_LAN_GUI_LAI:
            st["gui_lai"] = st.get("gui_lai", 0) + 1
        else:
            st["buoc"] = "chua_dat"
            st["ly_do"] = f"{buoc}: {type(exc).__name__}: {str(exc)[:160]}"
    ghi_trang_thai(goi, st)


MODEL_CUA_BUOC = {"soan": MODEL_SOAN, "sua": MODEL_SOAN, "kiem": MODEL_KIEM}


def chay_api(API, bai: List[Dict[str, Any]], *, tran: float, duyet: str, client: Any = None,
             goi_lo: Optional[Callable] = None, so_vong_toi_da: int = 12) -> int:
    """Chạy các bài tới khi mỗi bài «xong» hoặc «chua_dat», hoặc chạm trần. Mã thoát theo docstring mô-đun."""
    if tran is None or tran <= 0:
        print("⛔ --goi-api cần --tran-usd > 0 (trần của bác sĩ)")
        return 3
    if len((duyet or "").strip()) < LOI_DUYET_TOI_THIEU:
        print("⛔ --goi-api cần --duyet \"<nguyên văn lời duyệt của bác sĩ trong chat>\"")
        return 3
    goi_lo = goi_lo or API.goi_lo
    bat_dau_thang = da_chi_thang(API)
    # lớp (b): cầu nối dùng chung tự chặn ở đã-chi-tháng + trần, cho riêng tiến trình này
    os.environ["EBM_API_CLAUDE_TRAN_USD_THANG"] = f"{bat_dau_thang + tran:.4f}"
    lo = {"bat_dau": dt.datetime.now().isoformat(timespec="seconds"), "duyet": duyet, "tran_usd": tran,
          "da_chi_thang_luc_bat_dau": round(bat_dau_thang, 6), "bai": [b["khoa"] for b in bai], "batch": []}
    tep_lo = thu_muc_lo() / f"lo_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    def ghi_lo() -> None:
        tep_lo.write_text(json.dumps(lo, ensure_ascii=False, indent=1), encoding="utf-8")
    ghi_lo()
    for b in bai:
        b["st"] = doc_trang_thai(b["goi"])
    dung_vi_tran = False
    for vong in range(so_vong_toi_da):
        con = [b for b in bai if b["st"]["buoc"] in MODEL_CUA_BUOC]
        if not con:
            break
        for model in (MODEL_SOAN, MODEL_KIEM):
            nhom = [b for b in con if MODEL_CUA_BUOC.get(b["st"]["buoc"]) == model]
            if not nhom:
                continue
            yc, theo_cid = [], {}
            for b in nhom:
                r = _yeu_cau_cua(API, b)
                if r:
                    yc.append(r)
                    theo_cid[r[0]] = b
            uoc = [API.uoc_toi_da(p, batch=True) for _, p in yc]
            uoc_tong = None if any(x is None for x in uoc) else sum(uoc)
            da_chi_lo = da_chi_thang(API) - bat_dau_thang
            if vuot_tran(da_chi_lo, uoc_tong, tran):
                print(f"⛔ DỪNG vì trần: lô đã chi {da_chi_lo:.2f} USD + batch kế ước tối đa "
                      f"{(uoc_tong or 0):.2f} USD > trần {tran:.2f} USD — trạng thái đã lưu, chạy lại sau khi bác sĩ quyết.")
                dung_vi_tran = True
                break
            print(f"→ vòng {vong + 1} · {model} · {len(yc)} yêu cầu · ước tối đa {uoc_tong:.2f} USD · "
                  f"lô đã chi {da_chi_lo:.2f}/{tran:.2f} USD")
            truoc = da_chi_thang(API)
            try:
                kq = goi_lo(yc, client=client, nguon=NGUON)
            except API.HetNganSach as exc:
                print(f"⛔ cầu nối chặn: {exc}")
                dung_vi_tran = True
                break
            chi = da_chi_thang(API) - truoc
            lo["batch"].append({"vong": vong + 1, "model": model, "so_yeu_cau": len(yc), "usd": round(chi, 6),
                                "cid": [c for c, _ in yc]})
            ghi_lo()
            for cid, r in kq.items():
                if cid in theo_cid:
                    ap_ket_qua(API, theo_cid[cid], cid, r)
            for cid, b in theo_cid.items():  # yêu cầu không có kết quả (bị huỷ) ⇒ như lỗi
                if cid not in kq:
                    ap_ket_qua(API, b, cid, API.KetQuaHong("batch không trả kết quả"))
        if dung_vi_tran:
            break
    lo["ket_thuc"] = dt.datetime.now().isoformat(timespec="seconds")
    lo["da_chi_lo_usd"] = round(da_chi_thang(API) - bat_dau_thang, 6)
    lo["ket_qua"] = {b["khoa"]: {"buoc": b["st"]["buoc"], "ly_do": b["st"].get("ly_do")} for b in bai}
    ghi_lo()
    print(f"Sổ lô: {tep_lo}")
    print(f"Đã chi cho lô: {lo['da_chi_lo_usd']:.2f} USD / trần {tran:.2f} USD")
    for b in bai:
        s = b["st"]
        print(f"  {b['khoa']}: {s['buoc']}" + (f" — {s.get('ly_do')}" if s.get("ly_do") else "")
              + f" (soạn {s['lan_soan']}, kiểm {s['lan_kiem']}, sửa {s['lan_sua']})")
    if dung_vi_tran:
        return 3
    return 0 if all(b["st"]["buoc"] == "xong" for b in bai) else 1


# ───────────────────────── CLI ─────────────────────────

def ma_tang1_chua_lam(thu_vien: Path) -> List[str]:
    """Mọi bài tầng 1 chưa có tóm tắt — đúng danh sách `liet-ke --tang 1 --chua-lam --json` của bước ⑨."""
    import subprocess
    r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "tom_tat_chung_cu_word.py"), "liet-ke",
                        "--tang", "1", "--chua-lam", "--json"], capture_output=True, text=True, encoding="utf-8")
    try:
        ds = json.loads(r.stdout)
    except ValueError:
        return []
    return [x.get("khoa") for x in ds if isinstance(x, dict) and x.get("khoa")]


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Tóm tắt chứng cứ ⑨ qua Claude API (Batch) — chạy khô mặc định")
    ap.add_argument("ma", nargs="*", help="PMID-n / REC-n")
    ap.add_argument("--tang1-chua-lam", action="store_true", help="mọi bài tầng 1 chưa có tóm tắt")
    ap.add_argument("--goi-api", action="store_true", help="GỌI API THẬT (tính phí)")
    ap.add_argument("--tran-usd", type=float, help="trần chi của lô (USD) — theo lời duyệt của bác sĩ")
    ap.add_argument("--duyet", default="", help="nguyên văn lời duyệt của bác sĩ trong chat")
    ap.add_argument("--dung", action="store_true", help="bài đã đạt cổng ⇒ dựng Word/PDF và gắn EndNote")
    ap.add_argument("--kiem-lai", action="store_true",
                    help="bài «chua_dat» đã sửa trong phiên (api/sua_trong_phien.json) ⇒ một lượt kiểm chéo lại")
    ap.add_argument("--trang-thai", action="store_true", help="in trạng thái từng bài")
    ap.add_argument("--cau-noi", help="đường dẫn api_claude_nc.py")
    a = ap.parse_args(argv)
    m = tt()
    thu_vien = m.mod("sk").thu_vien_cau_hinh()
    if thu_vien is None or not Path(thu_vien).exists():
        print("⚪ chưa cấu hình/không thấy thư viện EndNote")
        return 2
    ds = list(a.ma) + (ma_tang1_chua_lam(thu_vien) if a.tang1_chua_lam else [])
    ds = list(dict.fromkeys(ds))
    if not ds:
        print("⚪ không có bài nào")
        return 2
    if a.trang_thai or a.dung:
        rc = 0
        for ma in ds:
            bg = m.tim_ban_ghi(thu_vien, ma)
            if bg is None:
                print(f"⚪ {ma}: không thấy bản ghi")
                rc = max(rc, 2)
                continue
            goi = m.CACHE / bg["khoa"]
            st = doc_trang_thai(goi)
            print(f"{bg['khoa']}: {st['buoc']}" + (f" — {st.get('ly_do')}" if st.get("ly_do") else ""))
            if a.dung:
                if st["buoc"] != "xong":
                    print("   bỏ qua — chưa đạt cổng qua API")
                    rc = max(rc, 1)
                    continue
                rc = max(rc, m.dung(thu_vien, ma, gan_endnote=True, ap_dung=True))
        return rc
    API = nap_cau_noi(a.cau_noi)
    if API is None:
        print(f"⚪ không có cầu nối {duong_cau_noi(a.cau_noi)} — không ước/gọi được (phiên một-repo?)")
        return 2
    bai, rc = [], 0
    tong = {"thap": 0.0, "cao": 0.0}
    for ma in ds:
        b = chuan_bi_bai(thu_vien, ma)
        if b.get("loi"):
            print(f"✗ {b.get('khoa') or ma}: {b['loi']}")
            rc = max(rc, b["ma_thoat"] if b["ma_thoat"] != 3 else 1)
            continue
        if a.kiem_lai:
            ok, ly_do = mo_kiem_lai(b["goi"], b["khoa"], ap_dung=a.goi_api)
            print(("↻ " if ok else "✗ ") + f"{b['khoa']}: kiểm lại — {ly_do}")
            if not ok:
                rc = max(rc, 1)
                continue
        elif doc_trang_thai(b["goi"]).get("buoc") == "chua_dat":
            print(f"• {b['khoa']}: «chua_dat» — sửa trong phiên rồi dùng --kiem-lai (không tự mở vòng sửa mới)")
            rc = max(rc, 1)
            continue
        u = {k: uoc_chi_phi_bai(API, len(b["van_ban"]), k) for k in tong}
        for k in tong:
            tong[k] += u[k]
        tk = b["thong_ke"]
        print(f"• {b['khoa']}: gửi {b['nguon']['loai']} ({b['nguon']['tep']}) — {b['nguon']['ly_do']} · "
              f"{len(b['van_ban']):,} ký tự · {tk.get('so_trang')} trang PDF"
              + (f" · đoạn XML khớp trang {tk['khop']}/{tk['doan']}, ngoài trang {tk['ngoai_trang']}" if "doan" in tk else "")
              + f" · ước {u['thap']:.2f}–{u['cao']:.2f} USD")
        bai.append(b)
    print(f"TỔNG ước (phương án B, Batch): {tong['thap']:.2f}–{tong['cao']:.2f} USD cho {len(bai)} bài gửi được")
    if not a.goi_api:
        print("CHẠY KHÔ — không gọi API. Gọi thật: thêm --goi-api --tran-usd <N> --duyet \"<nguyên văn bác sĩ>\".")
        return rc
    if not bai:
        return rc or 2
    try:
        rc2 = chay_api(API, bai, tran=a.tran_usd, duyet=a.duyet)
    except API.HetNganSach as exc:
        print(f"⛔ {exc}")
        return 3
    except API.ThieuKhoa as exc:
        print(f"⚪ {exc}")
        return 2
    return max(rc, rc2) if rc2 != 3 else 3


if __name__ == "__main__":
    sys.exit(main())
