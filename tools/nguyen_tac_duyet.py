#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NGUYÊN TẮC DUYỆT các vấn đề thuộc thẩm quyền bác sĩ — NTD-00 (cốt lõi) + 15 NTD + danh mục thẩm quyền ĐÓNG (01/12/2026).

VÌ SAO CÓ. Bác sĩ 01/12/2026: «Xây dựng lại nguyên tắc duyệt các vấn đề của tôi; Hệ thống đã xây dựng hệ thống các
nguyên tắc chuẩn mực đầy đủ chưa, nếu chưa hãy hoàn thiện cho đầy đủ giúp tôi». Đo sống cùng ngày: nguyên tắc duyệt nằm
rải rác (CLAUDE.md §0.5, ≥ 14 công cụ, nhiều tệp bộ nhớ), không có chốt máy chung; dòng 👤 ở hòm việc chỉ có 4 trường
(ưu tiên · nhãn · mô tả · lệnh) — thiếu lựa chọn, khuyến nghị, hệ quả, hạn; có dòng giao nhầm vai; công thức biến phái
sinh hết hiệu lực không được trình lại. Bác sĩ duyệt NGUYÊN VĂN bản dự thảo (AskUserQuestion 01/12/2026):
«Duyệt nguyên văn (Recommended)» · «Máy tự gộp PR hệ thống (Recommended)» · «Dùng như dự thảo (Recommended)».

NGUYÊN TẮC CỐT LÕI NTD-00 (bác sĩ 01/12/2026, nguyên văn): «Nguyên tắc quan trọng nhất để duyệt đúng là: đủ thông tin +
tiêu chí rõ ràng + đánh giá khách quan + xem xét tác động.Nên phải quyết trước tất cả các bước trên cho tôi một cách tốt
nhất». Thi công: mỗi loại thẩm quyền có bộ chuẩn bốn trụ hệ quyết trước (`CHUAN_BON_TRU` · `TIEU_CHI`); mỗi dòng 👤 mang
`goi.bon_tru` — gói chưa đủ ⇒ dòng 🤖 «hoàn thiện gói duyệt» đi kèm, thẩm quyền không đổi.

NGUỒN SỰ THẬT DUY NHẤT: `sync/nguyen-tac-duyet.json` (16 NTD + 15 loại thẩm quyền + sổ duyệt nối chuỗi băm). Công cụ này
KHÔNG viết lại nội dung nguyên tắc — chỉ kiểm. Bảng phân loại (`PHAN_LOAI`) và khuôn gói duyệt (`KHUON_GOI`) là phần THI
CÔNG: sửa được mà không cần duyệt lại, miễn không đổi danh mục hay nội dung nguyên tắc (đổi những thứ đó ⇒ băm lệch ⇒ ĐỎ).

Dùng:
  python3 tools/nguyen_tac_duyet.py xem          # in 16 NTD + danh mục
  python3 tools/nguyen_tac_duyet.py kiem-hom     # kiểm từng dòng 👤 của state/hom-viec.json theo NTD
  python3 tools/nguyen_tac_duyet.py kiem-so      # băm bản đã duyệt · chuỗi sổ duyệt · lời duyệt hết hiệu lực
  python3 tools/nguyen_tac_duyet.py phu          # mỗi NTD có chốt máy chưa (⚪ = chưa, không bao giờ tính xanh)
  python3 tools/nguyen_tac_duyet.py tat-ca

Mã thoát: 0 đạt · 1 có ĐỎ · 2 KHÔNG ĐO ĐƯỢC (thiếu/hỏng tệp). Chỉ ĐỌC — không ghi gì. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
TEP_NT = REPO / "sync" / "nguyen-tac-duyet.json"
TEP_HOM = REPO / "state" / "hom-viec.json"
MA_OK, MA_DO, MA_KHONG_DO = 0, 1, 2
THANH_PHAN_GOI = ("cau_hoi", "can_cu", "lua_chon", "khuyen_nghi", "he_qua", "dao_nguoc_chi_phi", "han", "lenh_ghi")
TRAN_DO_DAI = 600                  # NTD-08: một dòng việc ≪ 2 phút đọc (≈ 200 từ/phút ⇒ 2 phút ≈ 2000 ký tự)
TUOI_BANG_TOI_DA_GIO = 24          # NTD-13: bảng cũ hơn ⇒ vòng chưa khép
DAU_HIEU_HE_CON_VIEC = re.compile(r"hệ còn việc|hệ làm tiếp", re.I)                       # NTD-02
DAU_HIEU_AN_TOAN = re.compile(r"rút-bỏ-hẳn|ĐÃ RÚT|cờ đỏ|chống chỉ định|lộ PII|lộ khoá|TRƯỢT \d+ ca critical", re.I)  # NTD-06
DAU_TIENG_VIET = re.compile(r"[ăâđêôơưàáảãạèéẻẽẹìíỉĩịòóỏõọùúủũụỳýỷỹỵ]", re.I)


def _chuan(x: Any) -> str:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def bam_noi_dung(d: dict) -> str:
    """Băm phần ĐÃ DUYỆT: nguyen_tac + danh_muc_tham_quyen (không gồm sổ duyệt)."""
    return hashlib.sha256(_chuan({"nguyen_tac": d.get("nguyen_tac"),
                                  "danh_muc_tham_quyen": d.get("danh_muc_tham_quyen")}).encode("utf-8")).hexdigest()


def bam_ban_ghi(bg: dict) -> str:
    than = {k: v for k, v in bg.items() if k != "bam_ban_ghi"}
    return hashlib.sha256((str(bg.get("truoc") or "") + _chuan(than)).encode("utf-8")).hexdigest()


def nap(tep: Path = TEP_NT) -> dict:
    return json.loads(Path(tep).read_text(encoding="utf-8"))


def kiem_ban_duyet(d: dict) -> list[str]:
    """NTD-09/10/11/12 trên chính bộ nguyên tắc: băm khớp bản ghi duyệt MỚI NHẤT, chuỗi sổ nguyên vẹn, bản ghi có nguyên
    văn + phạm vi + vai. Trả danh sách lỗi (rỗng = đạt)."""
    loi: list[str] = []
    so = d.get("so_duyet") or []
    if not so:
        return ["sổ duyệt rỗng — bộ nguyên tắc chưa có lời duyệt nào của bác sĩ"]
    truoc = ""
    for i, bg in enumerate(so, 1):
        if str(bg.get("truoc") or "") != truoc:
            loi.append(f"sổ duyệt bản ghi {i}: «truoc» không nối với bản ghi trước (chuỗi băm gãy)")
        if bam_ban_ghi(bg) != bg.get("bam_ban_ghi"):
            loi.append(f"sổ duyệt bản ghi {i}: băm bản ghi lệch — bản ghi đã bị sửa sau khi ghi")
        loi_nv = bg.get("loi_nguyen_van")
        if not loi_nv or (isinstance(loi_nv, dict) and not all(str(v).strip() for v in loi_nv.values())):
            loi.append(f"sổ duyệt bản ghi {i}: thiếu lời nguyên văn của bác sĩ (NTD-09)")
        if not str(bg.get("pham_vi") or "").strip():
            loi.append(f"sổ duyệt bản ghi {i}: thiếu phạm vi (NTD-10)")
        if str(bg.get("vai") or "") != "BAC_SI":
            loi.append(f"sổ duyệt bản ghi {i}: vai không phải BAC_SI")
        truoc = str(bg.get("bam_ban_ghi") or "")
    if so[-1].get("bam_noi_dung") != bam_noi_dung(d):
        loi.append("nội dung nguyên tắc/danh mục ĐÃ ĐỔI so với bản bác sĩ duyệt (băm lệch) — phải trình bác sĩ duyệt lại "
                   "(NTD-11, TQ-11)")
    ma_nt = [x.get("ma") for x in d.get("nguyen_tac") or []]
    if ma_nt != [f"NTD-{i:02d}" for i in range(0, 16)]:
        loi.append(f"bộ nguyên tắc không đủ/đúng thứ tự NTD-00..15: {ma_nt}")
    # NTD-00 là lời CỦA BÁC SĨ: phải neo đúng nguyên văn đã ghi trong sổ duyệt (không phải diễn giải của máy).
    nt00 = next((x for x in d.get("nguyen_tac") or [] if x.get("ma") == "NTD-00"), {})
    nv00 = str(nt00.get("nguyen_van_bac_si") or "").strip()
    trong_so = {str(v).strip() for bg in so for v in ((bg.get("loi_nguyen_van") or {}).values()
                                                      if isinstance(bg.get("loi_nguyen_van"), dict) else [])}
    if not nv00 or nv00 not in trong_so:
        loi.append("NTD-00 không neo nguyên văn bác sĩ có trong sổ duyệt (nguyen_van_bac_si)")
    ma_tq = [x.get("ma") for x in d.get("danh_muc_tham_quyen") or []]
    if ma_tq != [f"TQ-{i:02d}" for i in range(1, 16)]:
        loi.append(f"danh mục thẩm quyền không đủ/đúng thứ tự TQ-01..15: {ma_tq}")
    return loi


def kiem_chuan_bon_tru(ma_tq: list[str]) -> list[str]:
    """NTD-00 «hệ quyết trước»: MỌI loại thẩm quyền phải có bộ chuẩn bốn trụ đủ (thông tin · tiêu chí có phép đánh giá ·
    tác động bốn chiều). Thiếu loại nào ⇒ gói của loại đó không thể đủ trụ ⇒ ĐỎ."""
    loi = []
    for ma in ma_tq:
        ch = CHUAN_BON_TRU.get(ma)
        if not ch:
            loi.append(f"NTD-00: {ma} chưa có bộ chuẩn bốn trụ")
            continue
        if not ch.get("thong_tin"):
            loi.append(f"NTD-00: {ma} không khai thông tin cần có")
        la = [t for t in ch.get("tieu_chi") or [] if t not in TIEU_CHI]
        if not ch.get("tieu_chi") or la:
            loi.append(f"NTD-00: {ma} tiêu chí rỗng hoặc không có phép đánh giá: {la}")
        if [k for k in TRU_TAC_DONG if not str((ch.get("tac_dong") or {}).get(k) or "").strip()]:
            loi.append(f"NTD-00: {ma} thiếu chiều tác động")
    loi += [f"NTD-00: bộ chuẩn có loại ngoài danh mục: {m}" for m in CHUAN_BON_TRU if m not in ma_tq]
    return loi


# ───────────────────────── NTD-01: phân loại dòng 👤 vào danh mục ĐÓNG ─────────────────────────
# Thứ tự QUAN TRỌNG: luật hẹp trước luật rộng (vd «ĐANG CHẶN … cho qua» trước «cổng … chữ ký»).
PHAN_LOAI: list[tuple[str, re.Pattern[str]]] = [
    ("TQ-15", re.compile(r"xoá vĩnh viễn|xóa vĩnh viễn|xoá hẳn", re.I)),
    ("TQ-14", re.compile(r"gửi (thư|email|tin nhắn) thay", re.I)),
    ("TQ-07", re.compile(r"khoá riêng|khóa riêng|Ed25519|HMAC|Phat Khoa", re.I)),
    ("TQ-11", re.compile(r"nguyên tắc (duyệt|riêng|mới)|BAM_DA_DUYET|NTD-\d", re.I)),
    ("TQ-12", re.compile(r"PR .*(nội dung y khoa|cần bác sĩ duyệt)", re.I)),
    ("TQ-03", re.compile(r"ĐANG CHẶN.*cho qua|cho qua cổng", re.I)),
    ("TQ-06", re.compile(r"rút-bỏ-hẳn|ĐÃ RÚT|Expression of concern|BẢN ĐÍNH CHÍNH bị rút|sổ rút bài", re.I)),
    ("TQ-13", re.compile(r"bộ vàng", re.I)),
    ("TQ-08", re.compile(r"API Claude|gọi API|Kiểm máy API|API khi cần|CAFÉ-S|tín dụng|USD|triệu token|"
                         r"console\.anthropic", re.I)),
    ("TQ-05", re.compile(r"Cổng A\b|Cổng B\b|lời dặn bệnh nhân|liều dùng", re.I)),
    ("TQ-02", re.compile(r"cổng cứng có chữ ký|hồ sơ G2|IRB|PI ký|gói ký|ký lại|chờ ký|ký cổng", re.I)),
    ("TQ-01", re.compile(r"chốt đề tài|mục tiêu nghiên cứu|số liệu thật|dữ liệu thật|PI chốt|FINER", re.I)),
    ("TQ-04", re.compile(r"decision|gradeLevel|nạp hub|thẻ (gói )?tu[aầ]n\S*\s+chưa (ghi )?quyết|quyết định ĐÃ DUYỆT|"
                         r"mục 'apply'|"
                         r"công thức|biến phái sinh|đặt-cạnh|hai-bản-nói-ngược|watchlist|kiểm chéo G6|thống kê viên|"
                         r"NGHI LẠC|ngoài giám sát", re.I)),
    ("TQ-09", re.compile(r"launchd|kênh email|Time Machine|GitHub Actions|connector|cài đặt|khai quyền|"
                         r"tác vụ lịch|bộ canh nền", re.I)),
    ("TQ-10", re.compile(r"thùng rác|đăng nhập|chặn bot|CAPTCHA|tải lên|skill tài khoản|claude\.ai|vượt chặn|"
                         r"trình duyệt|toàn văn|EndNote|OneDrive", re.I)),
]


def phan_loai(viec: str, lenh: str = "") -> str | None:
    """Mã TQ-xx của một dòng 👤, hoặc None khi không thuộc danh mục (NTD-01 ⇒ việc của hệ)."""
    chu = f"{viec} {lenh}"
    for ma, mau in PHAN_LOAI:
        if mau.search(chu):
            return ma
    return None


def tham_quyen_khai(tq: Any, ten_tq: dict[str, str] | None = None) -> str | None:
    """Mã TQ-xx do giác quan NGUỒN khai trên dòng 👤 (khoá `tham_quyen` ở phần tử thứ 5) — đọc từ một sổ có khai thẩm
    quyền, vd `duyet.tham_quyen` của sổ yêu cầu hoàn thiện (repo y khoa, qua governor `lop-he`).

    Nhận khi có ĐÚNG MỘT mã (chuỗi, hoặc danh sách chuỗi sau khi bỏ trùng) thuộc danh mục đóng (`ten_tq`; danh mục không
    đọc được ⇒ bộ mã của `PHAN_LOAI`). Mã lạ · ≥ 2 mã khác nhau · sai khuôn ⇒ None: `chuan_hoa` dò chữ như cũ — không bao
    giờ tự chọn một trong nhiều mã (một gói duyệt chỉ mang một loại thẩm quyền).

    12/12/2026: dòng governor «6 mục chờ bác sĩ duyệt (YC-05 … YC-19C)» không có từ khoá nào của `PHAN_LOAI` nên bị gắn
    «NTD-01 ngoài danh mục thẩm quyền — hệ làm» dù sổ khai TQ-11 — phân loại theo chữ là phép ĐOÁN, khai báo của nguồn
    là sự thật đã ghi sổ."""
    if isinstance(tq, str):
        ds = [tq]
    elif isinstance(tq, list) and tq and all(isinstance(m, str) for m in tq):
        ds = list(dict.fromkeys(tq))
    else:
        return None
    hop_le = set(ten_tq or ()) or {m for m, _ in PHAN_LOAI}
    return ds[0] if len(ds) == 1 and ds[0] in hop_le else None


# ───────────────────────── NTD-03: khuôn gói duyệt theo loại thẩm quyền ─────────────────────────
_HOAN, _KHONG = "Hoãn — giữ nguyên hiện trạng, hệ nhắc lại theo ưu tiên", "Không — từ chối, hệ ghi lý do vào sổ"
KHUON_GOI: dict[str, dict[str, Any]] = {
    "TQ-01": dict(cau_hoi="Bác sĩ chốt nội dung đề tài/mục tiêu/số liệu này chưa?",
                  lua_chon=["Chốt như gói đề xuất", "Chốt kèm sửa (ghi nội dung sửa)", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: đọc gói của hệ rồi chốt — các cổng sau phụ thuộc quyết định này",
                  he_qua="Chốt ⇒ hệ chạy tiếp các cổng sau; hoãn ⇒ đề tài đứng ở khâu này",
                  dao_nguoc_chi_phi="Đảo được bằng quyết định mới (cổng sau phải sinh lại); không tốn tiền",
                  lenh_ghi="điền study_meta.json → gate_params bằng nút/công cụ của cổng (bác sĩ tự xác nhận)"),
    "TQ-02": dict(cau_hoi="Người có vai ký cổng/hồ sơ này theo gói ký chưa?",
                  lua_chon=["Ký theo gói ký", "Trả về sửa (ghi lý do)", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: ký khi gói ký «ĐƯỢC TRÌNH» (phần của hệ đã đạt); còn chặn thì xem lý do trước",
                  he_qua="Ký ⇒ cổng khoá, đề tài sang khâu sau; chưa ký ⇒ cổng sau bị chặn (fail-closed)",
                  dao_nguoc_chi_phi="Chữ ký vào sổ niêm phong — muốn đổi phải ký lại bản mới; không tốn tiền",
                  lenh_ghi="người có vai tự chạy approve_gate.py / bấm nút ký — máy không ký thay (NTD-14)"),
    "TQ-03": dict(cau_hoi="Cổng đang chặn: bác sĩ cho qua, hay chờ đủ điều kiện?",
                  lua_chon=["Cho qua trên đúng bộ lý do chặn hiện tại", "Chờ — để hệ/người có vai hoàn thiện", _HOAN,
                            _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: chờ đủ điều kiện, trừ khi lý do chặn đã được bác sĩ chấp nhận rủi ro",
                  he_qua="Cho qua ⇒ cổng sau chạy trên phần còn thiếu (rủi ro ghi vào vết kiểm toán); chờ ⇒ đề tài đứng",
                  dao_nguoc_chi_phi="Lời cho qua gắn băm bộ lý do — lý do đổi ⇒ tự hết hiệu lực; không tốn tiền",
                  lenh_ghi='cd medical-ebm-automation && python3 tools/nguyen_tac_cong.py cho-qua --study <mã> '
                           '--cong GN --ma <mã> --loi "<nguyên văn bác sĩ>"'),
    "TQ-04": dict(cau_hoi="Bác sĩ duyệt thay đổi quyết định/nội dung chứng cứ hoặc công thức thống kê này chưa?",
                  lua_chon=["Duyệt như đề xuất", "Duyệt kèm sửa", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: đọc căn cứ (đặt cạnh, không phán chiều) rồi quyết — máy không đổi decision/grade/"
                              "công thức thay bác sĩ",
                  he_qua="Duyệt ⇒ hệ áp đúng nội dung đã duyệt và chạy lại chốt; không duyệt ⇒ giữ bản đang dùng",
                  dao_nguoc_chi_phi="Đảo được bằng quyết định mới (gắn băm phiên bản); không tốn tiền",
                  lenh_ghi="lệnh ghi riêng của từng loại (ghi_duyet_the_tuan.py · bien_phai_sinh.py duyet · sửa "
                           "dashboard theo lời bác sĩ) — chép nguyên văn"),
    "TQ-05": dict(cau_hoi="Bác sĩ viết/duyệt nội dung Cổng A (lời dặn, liều, tiêu chí) hoặc ghi Cổng B chưa?",
                  lua_chon=["Duyệt nội dung", "Sửa nội dung", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: chỉ bác sĩ viết lời dặn/liều — máy chỉ chuẩn bị căn cứ",
                  he_qua="Chưa duyệt ⇒ không áp dụng cho bệnh nhân",
                  dao_nguoc_chi_phi="Áp cho bệnh nhân là KHÔNG đảo được sau khi dùng — an toàn trước",
                  lenh_ghi="bác sĩ ghi trực tiếp; máy ghi sổ Cổng B theo lời bác sĩ"),
    "TQ-06": dict(cau_hoi="Nguồn bị rút/cảnh báo: bác sĩ xử lý thế nào ở các nơi đang trích?",
                  lua_chon=["Gỡ/thay nguồn theo đề xuất", "Giữ kèm cảnh báo (ghi lý do)", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: gỡ hoặc thay bằng bản đã thay thế — nguồn đã rút bị cổng chặn cứng",
                  he_qua="Không xử lý ⇒ cổng tiếp tục chặn gói có trích nguồn này",
                  dao_nguoc_chi_phi="Đảo được; không tốn tiền",
                  lenh_ghi="bác sĩ ký sổ rút bài; máy sửa nơi trích theo đúng lời bác sĩ"),
    "TQ-07": dict(cau_hoi="Bác sĩ phát/thay khoá riêng cho vai này chưa?",
                  lua_chon=["Tự bấm nút phát khoá", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: chỉ bác sĩ tự bấm — máy không đọc, không chép khoá",
                  he_qua="Chưa phát ⇒ vai đó chưa có chữ ký mạnh (ed1)",
                  dao_nguoc_chi_phi="Thu hồi được bằng phát khoá mới; không tốn tiền",
                  lenh_ghi="bấm đúp «Phat Khoa Ed25519.command» (bác sĩ tự bấm)"),
    "TQ-08": dict(cau_hoi="Bác sĩ duyệt chi phí (API/token/dịch vụ trả phí) cho việc này chưa?",
                  lua_chon=["Duyệt chạy (ghi nguyên văn lời duyệt)", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: duyệt khi kết quả cũ đã hết hiệu lực hoặc đang chặn việc khác; số tiền ở mô tả",
                  he_qua="Duyệt ⇒ máy chạy đúng phạm vi đã duyệt; hoãn ⇒ kết quả cũ/«chưa đo» giữ nguyên, không đọc là đạt",
                  dao_nguoc_chi_phi="Tiền/token đã chi KHÔNG hoàn lại được",
                  lenh_ghi='python3 tools/api_khi_can.py --chay --duyet "<nguyên văn lời duyệt>" (hoặc lệnh ở dòng việc)'),
    "TQ-09": dict(cau_hoi="Bác sĩ đổi cài đặt hệ thống/tài khoản này chưa?",
                  lua_chon=["Tự cài/bật theo hướng dẫn", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: làm theo lệnh ở dòng việc — máy không tự đổi cài đặt hệ thống/tài khoản",
                  he_qua="Chưa đổi ⇒ phần canh/tự động tương ứng vẫn tắt (đã ghi ⚪, không đọc là xanh)",
                  dao_nguoc_chi_phi="Đảo được (gỡ cài đặt); không tốn tiền",
                  lenh_ghi="bác sĩ tự chạy lệnh/nút ở dòng việc"),
    "TQ-10": dict(cau_hoi="Bác sĩ làm thao tác chỉ người làm được này chưa?",
                  lua_chon=["Tự làm theo hướng dẫn", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: làm khi tiện — máy đã chuẩn bị xong phần của máy",
                  he_qua="Chưa làm ⇒ việc phụ thuộc đứng chờ; không ảnh hưởng an toàn",
                  dao_nguoc_chi_phi="Tuỳ thao tác (thùng rác EndNote khôi phục được tới khi đổ rác); không tốn tiền",
                  lenh_ghi="bác sĩ tự thao tác (nút/trình duyệt/ứng dụng) — máy ghi kết quả sau khi đo lại"),
    "TQ-11": dict(cau_hoi="Bác sĩ duyệt nguyên tắc mới/sửa đổi này chưa?",
                  lua_chon=["Duyệt nguyên văn", "Duyệt kèm sửa", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: đọc dự thảo rồi duyệt — chưa duyệt thì máy không nạp vào mã/agent",
                  he_qua="Duyệt ⇒ ghim băm, thi công; không ⇒ giữ bộ nguyên tắc đang hiệu lực",
                  dao_nguoc_chi_phi="Đảo được bằng lời duyệt mới (bản ghi mới trong sổ); không tốn tiền",
                  lenh_ghi="máy ghi bản ghi duyệt mới vào sổ nguyên tắc tương ứng (nối chuỗi băm)"),
    "TQ-12": dict(cau_hoi="PR này mang nội dung y khoa cần duyệt — bác sĩ cho gộp chưa?",
                  lua_chon=["Gộp", "Trả về sửa", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: gộp khi CI xanh và nội dung y khoa đã được bác sĩ đọc",
                  he_qua="Chưa gộp ⇒ nội dung chưa vào nhánh chính",
                  dao_nguoc_chi_phi="Đảo được bằng PR hoàn tác; không tốn tiền",
                  lenh_ghi="bác sĩ nêu SỐ PR trong chat ⇒ máy gộp"),
    "TQ-13": dict(cau_hoi="Bác sĩ gắn nhãn độc lập cho bộ vàng chưa?",
                  lua_chon=["Gắn nhãn", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: gắn khi có thời gian — nhãn phải độc lập với máy mới đo được máy",
                  he_qua="Chưa gắn ⇒ độ chính xác bộ kiểm ngữ nghĩa vẫn «chưa đo được»",
                  dao_nguoc_chi_phi="Sửa nhãn được; không tốn tiền",
                  lenh_ghi="python3 tools/bo_vang_kiem_ngu_nghia.py phieu (bác sĩ tự gắn)"),
    "TQ-14": dict(cau_hoi="Bác sĩ đồng ý gửi thư/tin nhắn này thay mình chưa?",
                  lua_chon=["Gửi đúng bản nháp", "Sửa rồi gửi", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: đọc bản nháp trước khi đồng ý",
                  he_qua="Gửi ⇒ người nhận thấy ngay",
                  dao_nguoc_chi_phi="Thư đã gửi KHÔNG thu hồi được",
                  lenh_ghi="bác sĩ nói «gửi» trong chat"),
    "TQ-15": dict(cau_hoi="Bác sĩ đồng ý xoá VĨNH VIỄN dữ liệu này chưa?",
                  lua_chon=["Xoá vĩnh viễn", "Chỉ chuyển thùng rác/lưu trữ", _HOAN, _KHONG],
                  khuyen_nghi="ĐỀ XUẤT: chọn cách ít phá huỷ nhất (lưu trữ/thùng rác)",
                  he_qua="Xoá vĩnh viễn ⇒ mất hẳn",
                  dao_nguoc_chi_phi="KHÔNG đảo được",
                  lenh_ghi="bác sĩ nói rõ trong chat, nêu đúng đối tượng"),
}

_RE_HAN = re.compile(r"hạn\s+(\d{1,2})/(\d{1,2})/(\d{4})")
_RE_CON = re.compile(r"còn\s+(\d+)\s+ngày")


def han_tu_dong(viec: str, hom_nay: dt.date | None = None) -> tuple[str, int | None]:
    """(mô tả hạn, số ngày còn lại hoặc None). Không có hạn cứng ⇒ nói đúng như thế (không bịa hạn)."""
    hom_nay = hom_nay or dt.date.today()
    m = _RE_HAN.search(viec)
    if m:
        try:
            han = dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            con = (han - hom_nay).days
            return f"{han:%d/%m/%Y} (còn {con} ngày; quá hạn ⇒ theo mô tả dòng việc)", con
        except ValueError:
            pass
    m = _RE_CON.search(viec)
    if m:
        return f"còn {m.group(1)} ngày (theo mô tả dòng việc)", int(m.group(1))
    return "không có hạn cứng — ưu tiên theo mức ở dòng việc", None


# Lệnh ghi quyết định của TQ-04 theo từng việc cụ thể (cờ đã đo trên CLI thật của từng công cụ); không khớp ⇒ lệnh của dòng.
_LENH_GHI_TQ04: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"thẻ (gói )?tu[aầ]n", re.I),
     'python3 tools/ghi_duyet_the_tuan.py "duyệt W<số>: 1 ✓ 3 ✗ 5 hoãn" --ghi  (chép nguyên văn lời bác sĩ)'),
    (re.compile(r"biến phái sinh", re.I),
     "thống kê viên/PI tự chạy: cd medical-ebm-automation && python3 tools/bien_phai_sinh.py duyet --study <mã> "
     "--vai THONG_KE_VIEN|PI --tham-chieu <mã người duyệt> --bien <tên biến> --ap-dung"),
    # 02/12/2026: chủ đề mới từ phiếu tháng thư mục EndNote — trước đây chỉ chép tay sau khi duyệt (không có lệnh ghi)
    (re.compile(r"chưa có watchlist", re.I),
     "python3 tools/ap_dung_de_xuat_watchlist.py --thu-muc-endnote --ap-dung  (xem trước: bỏ --ap-dung; thêm "
     "--chu-de <chuỗi> để duyệt từng chủ đề)"),
]


# ───────────────────────── NTD-00: BỐN TRỤ duyệt đúng — HỆ QUYẾT TRƯỚC (bác sĩ 01/12/2026) ─────────────────────────
# Bác sĩ: «Nguyên tắc quan trọng nhất để duyệt đúng là: đủ thông tin + tiêu chí rõ ràng + đánh giá khách quan + xem xét
# tác động. Nên phải quyết trước tất cả các bước trên cho tôi một cách tốt nhất». Nội dung NTD-00 (nguyên văn) nằm ở
# `sync/nguyen-tac-duyet.json` (băm); bộ chuẩn bốn trụ THEO LOẠI dưới đây là phần THI CÔNG bác sĩ GIAO hệ quyết trước —
# sửa được không cần duyệt lại, miễn không trái NTD-00..15. Mỗi loại thẩm quyền có: thông tin phải có (mẫu kiểm được) ·
# tiêu chí rõ ràng (mã trong TIEU_CHI, mỗi mã có MỘT phép đánh giá khách quan trả «đạt / chưa đạt / chưa đo được» kèm
# căn cứ) · tác động bốn chiều (an toàn · tiến độ · chi phí · việc liên quan). Gói chưa đủ ⇒ «chưa sẵn sàng quyết»: dòng
# vẫn là 👤 (thẩm quyền không đổi) nhưng hệ sinh dòng 🤖 hoàn thiện đi kèm — không đẩy việc chuẩn bị sang bác sĩ.
TRU_TAC_DONG = ("an_toan", "tien_do", "chi_phi", "viec_lien_quan")
KET_HOP_LE = ("đạt", "chưa đạt", "chưa đo được")
THANH_PHAN_BON_TRU = ("thong_tin", "tieu_chi", "danh_gia", "tac_dong", "san_sang_quyet", "con_thieu")
NHAN_HOAN_THIEN = "[NTD-00 hoàn thiện gói duyệt]"
BI_DANH_DE_TAI = {"C1a": "hai-long-benh-nhan-C1a-BVQY175", "BTM": "btm-dtd2-ngoai-tru-BVQY175"}
_RE_DE_TAI = re.compile(r"\b(?:[a-z0-9]+-)+[A-Za-z0-9]+-BVQY175\b|\bgia-lap-[\w-]+")
_RE_CONG = re.compile(r"\bG(10|[0-9])\b")
_RE_TEP = re.compile(r"(?<![\w/])((?:[\w.<>…-]+/)*[\w.<>…-]+\.(?:md|jsonl?|docx|csv|command|ps1|py|html|xlsx|txt))\b")
_RE_TEP_NGOAC = re.compile(r"«([^»]+\.(?:command|ps1|md|docx|json|py))»")
_RE_CONG_CU = re.compile(r"(?:(?:tools|ops)/)?\b([a-z][\w]*\.py)\b")
_RE_CHI_PHI = re.compile(r"[~≈]?\s*\d[\d.,–-]*\s*(?:USD|\$|(?:triệu\s+)?token)", re.I)
_RE_LENH = re.compile(r"python3?|git |gh |cd |mở |bấm|xem |\.md\b|\.json\b|\.command\b|\.docx\b", re.I)


def _ung_vien_duong(p: str, ctx: dict) -> list[Path]:
    goc = [ctx["repo"], ctx["goc_mea"]]
    return [g / p for g in goc] + ([g / "tools" / p for g in goc] + [g / "ops" / p for g in goc] if "/" not in p else [])


def _ton_tai(p: str, ctx: dict) -> bool:
    return any(x.exists() for x in _ung_vien_duong(p, ctx))


def _mat_khong_do_duoc(mat: list[str], ctx: dict) -> str | None:
    """Tệp «không thấy» khi KHÔNG có repo y khoa cạnh repo gốc (bản sao trần CI/Cloud một repo) thì không phân biệt
    được «thiếu thật» với «nằm ở repo vắng mặt» ⇒ trả lời do «chưa đo được» (CLAUDE.md §0.2: không báo đỏ giả)."""
    if mat and not Path(ctx["goc_mea"]).is_dir():
        return (f"không kiểm được {', '.join(mat)}: không có repo y khoa cạnh repo gốc ({Path(ctx['goc_mea']).name}"
                " vắng) — chạy trên máy có cả hai repo")
    return None


def _dg_tham_quyen(ctx: dict) -> tuple[str, str]:
    return "đạt", f"{ctx['loai']} «{ctx['ten_loai']}» thuộc danh mục đóng (NTD-01)"


def _dg_may_xong(ctx: dict) -> tuple[str, str]:
    if DAU_HIEU_HE_CON_VIEC.search(ctx["viec"]):
        return "chưa đạt", "mô tả còn «hệ còn việc/hệ làm tiếp» — phần máy chưa xong (NTD-02)"
    return "đạt", "không còn dấu hiệu «hệ còn việc/hệ làm tiếp» ở dòng việc (NTD-02)"


def _dg_can_cu(ctx: dict) -> tuple[str, str]:
    """Căn cứ phải MỞ/CHẠY LẠI được: mọi tệp nhắc tới tồn tại; đường dẫn rút gọn «…»/khuôn «<…>» là không mở được."""
    chu = f"{ctx['lenh']} {ctx['goi'].get('can_cu', '')}"
    ngoac = set(_RE_TEP_NGOAC.findall(f"{ctx['viec']} {chu}"))  # tên «…» có dấu cách: lấy nguyên, rồi bỏ khỏi chuỗi
    tep = sorted(set(_RE_TEP.findall(_RE_TEP_NGOAC.sub(" ", chu))) | ngoac)
    if not tep:
        return (("đạt", "lệnh đo lại chạy trực tiếp (không trỏ tệp)") if _RE_LENH.search(ctx["lenh"])
                else ("chưa đo được", "dòng việc không nêu tệp hay lệnh nào để kiểm lại"))
    khuon = [p for p in tep if re.search(r"\.\.\.|…|<[^>]*>", p)]
    mat = [p for p in tep if p not in khuon and not _ton_tai(p, ctx)]
    vang = None if khuon else _mat_khong_do_duoc(mat, ctx)
    if vang:
        return "chưa đo được", vang
    if khuon or mat:
        return "chưa đạt", "; ".join(([f"đường dẫn rút gọn/khuôn không mở được: {', '.join(khuon)}"] if khuon else [])
                                     + ([f"không thấy tệp: {', '.join(mat)}"] if mat else []))
    return "đạt", f"mở được: {', '.join(tep[:4])}" + (f" (+{len(tep) - 4})" if len(tep) > 4 else "")


def _dg_cong_cu_ghi(ctx: dict) -> tuple[str, str]:
    lg = str(ctx["goi"].get("lenh_ghi") or "")
    cc = sorted(set(_RE_CONG_CU.findall(_RE_TEP_NGOAC.sub(" ", lg))) | set(_RE_TEP_NGOAC.findall(lg)))
    if not cc:
        return ("đạt", "ghi bằng lời bác sĩ trong chat hoặc thao tác chính tay (không cần công cụ)") if lg.strip() \
            else ("chưa đạt", "gói không có lệnh ghi quyết định")
    mat = [x for x in cc if not _ton_tai(x, ctx)]
    vang = _mat_khong_do_duoc(mat, ctx)
    if vang:
        return "chưa đo được", vang
    return ("chưa đạt", f"công cụ ghi không có: {', '.join(mat)}") if mat else ("đạt", f"công cụ ghi có thật: {', '.join(cc)}")


# Kết luận «phần agent của cổng HOÀN CHỈNH» — đúng tập mã thoát 0 của `hoi_dong_cong.ma_thoat_trach_nhiem` (repo y khoa):
# DAT_TIEU_CHI (mọi tiêu chí đạt — vd G3 không có vai ký) · AGENT_XONG_CHO_NGUOI. Vá 02/12/2026: bản cũ chỉ nhận
# AGENT_XONG_CHO_NGUOI ⇒ gói «cổng G3 BTM đang chặn» bị báo «phần agent chưa xong» trong khi trach-nhiem trả DAT_TIEU_CHI
# 27/27 tiêu chí, mã 0.
KET_LUAN_AGENT_XONG = ("DAT_TIEU_CHI", "AGENT_XONG_CHO_NGUOI")


def _dg_trach_nhiem(ctx: dict) -> tuple[str, str]:
    """Phần agent của cổng hoàn chỉnh ⇔ `hoi_dong_cong.py trach-nhiem --json` mã 0 với kết luận thuộc KET_LUAN_AGENT_XONG
    (CLAUDE.md §1). Mã thoát phải khớp kết luận (0 ⇔ hoàn chỉnh) — lệch ⇒ «chưa đo được», không đoán bên nào đúng."""
    chu = f"{ctx['viec']} {ctx['lenh']}"
    m_dt = _RE_DE_TAI.search(chu)
    st = m_dt.group(0) if m_dt else next((v for k, v in BI_DANH_DE_TAI.items() if re.search(rf"\b{k}\b", chu)), None)
    m_c = _RE_CONG.search(chu)
    if not st or not m_c:
        return "chưa đo được", "không suy được đề tài/cổng từ dòng việc để chạy trach-nhiem"
    cong = f"G{m_c.group(1)}"
    lenh = [sys.executable, "-B", str(ctx["goc_mea"] / "tools" / "hoi_dong_cong.py"), "trach-nhiem", "--study", st,
            "--gate", cong, "--json"]
    lenh_in = f"cd medical-ebm-automation && python3 tools/hoi_dong_cong.py trach-nhiem --study {st} --gate {cong}"
    try:
        ma, out = ctx["chay"](lenh)
        d = json.loads(out)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return "chưa đo được", f"{lenh_in} lỗi {type(exc).__name__}"
    if not isinstance(d, dict):
        return "chưa đo được", f"{lenh_in} trả JSON không phải đối tượng"
    kl = str(d.get("ket_luan") or "")
    tom = f"{lenh_in} → {kl} · {d.get('so_dat')}/{d.get('so_tieu_chi')} tiêu chí · sống {d.get('trang_thai_song')}"
    xong = kl in KET_LUAN_AGENT_XONG
    if kl == "KHONG_DO_DUOC" or (ma == 0) != xong:
        return "chưa đo được", f"{tom} — mã thoát {ma} không khớp kết luận"
    return ("đạt" if xong else "chưa đạt"), tom


def _de_tai_va_cong(ctx: dict) -> tuple[str | None, list[str]]:
    """Đề tài (mã đủ hoặc bí danh C1a/BTM) và MỌI cổng GN nêu trên dòng việc + lệnh (theo thứ tự cổng)."""
    chu = f"{ctx['viec']} {ctx['lenh']}"
    m_dt = _RE_DE_TAI.search(chu)
    st = m_dt.group(0) if m_dt else next((v for k, v in BI_DANH_DE_TAI.items() if re.search(rf"\b{k}\b", chu)), None)
    return st, sorted({f"G{x}" for x in _RE_CONG.findall(chu)}, key=lambda g: int(g[1:]))


# mã thoát hợp đồng của phan_tich_tac_dong.py theo mức (0 THẤP · 1 TRUNG_BINH/CAO · 2 không đo được)
_MA_TAC_DONG = {"THAP": 0, "TRUNG_BINH": 1, "CAO": 1}
# nguồn trạng thái khoá mà phan_tich_tac_dong.py khai (từ bước 3, 03/12/2026) → nhãn trong căn cứ của gói
_NGUON_KHOA = {"so_khoa": "theo sổ khoá", "buoc_dang_mo": "theo tiến độ — đề tài chưa có sổ khoá"}


def danh_sach_tac_dong(st: str, cong: list[str], goc_mea: Path, chay) -> tuple[str, str]:
    """Danh sách khâu bị ảnh hưởng khi đổi các khâu `cong` của đề tài `st` — chạy `phan_tich_tac_dong.py` (repo y khoa)
    cho TỪNG khâu. Trả («đạt», danh sách) hoặc («chưa đo được», lý do) — không bao giờ «đạt» khi danh sách chưa đủ tin:
    JSON hỏng · thiếu `anh_huong` · mã thoát lệch mức · còn phép đo khoá/tài liệu/nhất quán chưa đo (riêng sổ cái lỗi
    chỉ mất phần chữ ký, vẫn có danh sách khâu)."""
    phan = []
    for g in cong:
        lenh = [sys.executable, "-B", str(Path(goc_mea) / "tools" / "phan_tich_tac_dong.py"), "--study", st,
                "--cong", g, "--json"]
        lenh_in = f"cd medical-ebm-automation && python3 tools/phan_tich_tac_dong.py --study {st} --cong {g}"
        try:
            ma, out = chay(lenh)
            d = json.loads(out)
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            return "chưa đo được", f"{lenh_in} lỗi {type(exc).__name__}"
        if not isinstance(d, dict) or not isinstance(d.get("anh_huong"), list):
            return "chưa đo được", f"{lenh_in} không trả danh sách khâu bị ảnh hưởng"
        muc = d.get("muc_do")
        lech = [str(x) for x in d.get("khong_do") or [] if not str(x).startswith("sổ cái phê duyệt")]
        if muc not in _MA_TAC_DONG or ma != _MA_TAC_DONG[muc] or lech:
            return "chưa đo được", (f"{lenh_in} → {muc} (mã {ma}) — danh sách chưa đủ tin: "
                                    + ("; ".join(lech[:2]) or "mã thoát không khớp mức"))
        nk = d.get("nguon_khoa")
        if nk not in _NGUON_KHOA:
            # Đo thật 03/12/2026: bản phan_tich_tac_dong.py trước bước 3 lấy khoá theo TIẾN ĐỘ ⇒ C1a báo «ĐÃ KHOÁ: không»
            # trong khi G0/G1/G3 đang khoá ở sổ khoá — nhận nó là xanh giả.
            return "chưa đo được", (f"{lenh_in} không khai nguồn trạng thái khoá (bản trước bước 3 lấy khoá theo tiến"
                                    " độ, báo sai khâu đang mở theo CAPA là chưa khoá) — cần bản lấy khoá từ SỔ KHOÁ")
        ah = [a for a in d["anh_huong"] if isinstance(a, dict)]
        khoa = [str(a.get("gate")) for a in ah if a.get("da_khoa") is True]
        ky = [f"{a.get('gate')} ({', '.join(sorted({str(v) for v in a['chu_ky']}))})" for a in ah if a.get("chu_ky")]
        phan.append(f"{lenh_in} → mức {muc} · khâu bị ảnh hưởng: {', '.join(str(a.get('gate')) for a in ah) or '—'}"
                    f" · ĐÃ KHOÁ ({_NGUON_KHOA[nk]}): {', '.join(khoa) or 'không'} · có chữ ký: {', '.join(ky) or 'không'}")
    return "đạt", " | ".join(phan)


def _dg_tac_dong_khau(ctx: dict) -> tuple[str, str]:
    """Bước 3 bác sĩ duyệt 03/12/2026: «Khi bác sĩ ra quyết định mới chạm tới khâu đã khoá: gói trình phải kèm đủ danh
    sách các khâu bị ảnh hưởng (lấy từ `phan_tich_tac_dong.py`). Thiếu danh sách đó thì máy chặn.»

    Căn cứ của tiêu chí CHÍNH LÀ danh sách đó (khâu bị ảnh hưởng · khâu ĐÃ KHOÁ · khâu có chữ ký) ⇒ gói luôn mang nó.
    Không tính được ⇒ «chưa đo được» ⇒ gói chưa sẵn sàng, hệ hoàn thiện (NTD-00) — không bao giờ «đạt» cho có.
    Dòng không chạm đề tài (vd quyết định chứng cứ) ⇒ «đạt» kèm lý do. Dòng PR: giác quan PR chờ gộp đo từ TỆP của PR
    (`danh_gia_tac_dong_pr`) và ghi đè; tự đo từ chữ của dòng PR thì «chưa đo được» (PR y khoa thường chạm
    exports/<đề tài> — không đoán là «không chạm»)."""
    st, cong = _de_tai_va_cong(ctx)
    if not st:
        if re.search(r"#\d+", ctx["viec"]):
            return "chưa đo được", ("dòng PR không nêu đề tài/khâu — danh sách khâu bị ảnh hưởng phải tính từ TỆP của PR"
                                    " (giác quan PR chờ gộp của tu_de_xuat_viec.py)")
        return "đạt", "dòng việc không chạm khâu của đề tài nào — không có khâu đã khoá bị kéo theo"
    if not cong:
        return "chưa đo được", (f"dòng việc chạm đề tài {st} nhưng không nêu khâu GN — không tính được danh sách khâu bị"
                                " ảnh hưởng")
    return danh_sach_tac_dong(st, cong, ctx["goc_mea"], ctx["chay"])


# Nội dung KHOÁ của một khâu — CÙNG LUẬT `so_khoa.cong_cua_tep`/`cong_bi_cham` của repo y khoa (dự báo phá khoá ở
# pre-commit): tệp `GN_*` nằm thẳng trong exports/<đề tài>/, đuôi nội dung, trừ checkpoint/QUALITY_REPORT/bản tạm; cộng
# `study_meta.json → gate_params.GN` đổi giữa hai phía. Tệp khác (đề cương thống nhất, A12_*, qms/, sổ cái…) không thuộc
# nội dung khoá của khâu nào — CAPA trong qms/ tự mang danh sách (`capa.py tac-dong`, repo y khoa chặn khi thiếu).
_RE_TEP_DE_TAI_PR = re.compile(r"^exports/([^/]+)/([^/]+)$")
_RE_TEP_KHAU = re.compile(r"^(G(?:10|[0-9]))_")
_DUOI_NOI_DUNG_KHOA = (".md", ".json", ".csv", ".r", ".py", ".txt", ".yaml", ".yml")
_LOAI_TRU_KHOA = re.compile(r"QUALITY_REPORT|\.bak|~\$")
_CONG = tuple(f"G{i}" for i in range(11))


def khau_noi_dung_khoa(ten: str) -> str | None:
    """Khâu mà tệp tên `ten` (trong exports/<đề tài>/) thuộc NỘI DUNG KHOÁ; None khi không thuộc."""
    m = _RE_TEP_KHAU.match(ten)
    if not m:
        return None
    g = m.group(1)
    if ten == f"{g}_checkpoint.json" or _LOAI_TRU_KHOA.search(ten) or Path(ten).suffix.lower() not in _DUOI_NOI_DUNG_KHOA:
        return None
    return g


def khau_pr_cham(tep: list[str], doc_meta) -> tuple[dict[str, list[str]], list[str]]:
    """{đề tài: [khâu]} mà các tệp đổi chạm vào nội dung khoá + lỗi đo. `doc_meta(đường_dẫn)` ⇒ (study_meta trước,
    study_meta sau) — None là tệp vắng ở phía đó; ném lỗi khi không đọc được (⇒ lỗi đo, không đoán «không đổi»)."""
    theo: dict[str, list[str]] = {}
    for p in tep:
        m = _RE_TEP_DE_TAI_PR.match(str(p))
        if m:
            theo.setdefault(m.group(1), []).append(m.group(2))
    cham: dict[str, list[str]] = {}
    loi: list[str] = []
    for st, ds in theo.items():
        g = {x for x in map(khau_noi_dung_khoa, ds) if x}
        if "study_meta.json" in ds:
            duong = f"exports/{st}/study_meta.json"
            try:
                truoc, sau = doc_meta(duong)
                gp_t = (truoc or {}).get("gate_params") or {}
                gp_s = (sau or {}).get("gate_params") or {}
                g |= {c for c in _CONG if gp_t.get(c) != gp_s.get(c)}
            except Exception as exc:  # noqa: BLE001 — không đọc được hai phía ⇒ không suy được khâu đổi
                loi.append(f"{duong}: không đọc được hai phía ({type(exc).__name__}) — không suy được gate_params đổi")
        if g:
            cham[st] = sorted(g, key=lambda x: int(x[1:]))
    return cham, loi


def danh_gia_tac_dong_pr(ds_pr: list[tuple[str, list[str], Any]], goc_mea: Path | None = None, chay=None) -> dict:
    """Tiêu chí «tac_dong_khau» cho dòng PR y khoa chờ gộp (TQ-12), đo từ TỆP của từng PR: (số PR, tệp đổi, doc_meta).
    Mỗi PR chạm khâu ⇒ danh sách khâu bị ảnh hưởng từ `phan_tich_tac_dong.py`; PR nào chưa đo được ⇒ cả tiêu chí «chưa đo
    được» (gói chưa sẵn sàng, hệ hoàn thiện) — không bao giờ «đạt» khi thiếu danh sách của một PR."""
    goc_mea = Path(goc_mea or goc_y_khoa())
    chay = chay or (lambda ds: _chay_lenh(ds, cwd=goc_mea))
    dem: dict[tuple[str, tuple[str, ...]], tuple[str, str]] = {}
    dat: list[str] = []
    chua: list[str] = []
    for so, tep, doc_meta in ds_pr:
        cham, loi = khau_pr_cham(tep, doc_meta)
        if loi:
            chua.append(f"{so}: " + "; ".join(loi))
            continue
        if not cham:
            dat.append(f"{so}: không chạm nội dung khoá của khâu nào (tệp GN_* / gate_params.GN — cùng luật so_khoa"
                       " du-bao)")
            continue
        for st, cong in cham.items():
            k = (st, tuple(cong))
            if k not in dem:
                dem[k] = danh_sach_tac_dong(st, cong, goc_mea, chay)
            ket, cc = dem[k]
            (dat if ket == "đạt" else chua).append(f"{so} {st} chạm {', '.join(cong)}: {cc}")
    if chua:
        return {"ma": "tac_dong_khau", "ket": "chưa đo được", "can_cu": " | ".join(chua + dat)}
    return {"ma": "tac_dong_khau", "ket": "đạt", "can_cu": " | ".join(dat) or "không có PR y khoa chờ gộp"}


def _dg_ci_pr(ctx: dict) -> tuple[str, str]:
    m = re.search(r"#(\d+)", ctx["viec"])
    return "chưa đo được", (f"gh pr view {m.group(1)} --json statusCheckRollup,mergeable,files" if m
                            else "dòng không nêu số PR")


def _tc_mau(mau: str, khi_dat: str, khi_chua: str):
    rx = re.compile(mau, re.I)

    def _f(ctx: dict) -> tuple[str, str]:
        m = rx.search(f"{ctx['viec']} {ctx['lenh']} {ctx['goi'].get('can_cu', '')}")
        return ("đạt", f"{khi_dat}: «{m.group(0)[:60]}»") if m else ("chưa đạt", khi_chua)
    return _f


# mã → (tiêu chí rõ ràng, phép đánh giá khách quan, là_tiêu_chí_chuẩn_bị). Tiêu chí CHUẨN BỊ «chưa đạt» ⇒ gói chưa sẵn
# sàng (việc của hệ); tiêu chí QUYẾT ĐỊNH «chưa đạt» là thông tin cho bác sĩ cân nhắc (vd kết quả cũ còn dùng được ⇒ hoãn).
TIEU_CHI: dict[str, tuple[str, Any, bool]] = {
    "tham_quyen": ("Đúng thẩm quyền bác sĩ — thuộc danh mục đóng TQ-01…15 (NTD-01)", _dg_tham_quyen, True),
    "may_xong": ("Phần máy làm được đã xong — không còn bước của hệ (NTD-02)", _dg_may_xong, True),
    "can_cu": ("Căn cứ mở/chạy lại được — tệp tồn tại, không đường dẫn rút gọn", _dg_can_cu, True),
    "cong_cu_ghi": ("Có đường ghi quyết định đúng loại (công cụ/nút có thật, hoặc lời bác sĩ trong chat)",
                    _dg_cong_cu_ghi, True),
    "trach_nhiem_cong": ("Phần agent của cổng hoàn chỉnh — trach-nhiem mã 0 (DAT_TIEU_CHI hoặc AGENT_XONG_CHO_NGUOI)",
                         _dg_trach_nhiem, True),
    "ci_pr": ("PR: CI xanh, không xung đột, nêu tệp y khoa chạm tới", _dg_ci_pr, True),
    "tac_dong_khau": ("Quyết định chạm khâu đề tài ⇒ gói kèm ĐỦ danh sách khâu bị ảnh hưởng (phan_tich_tac_dong.py) — "
                      "khâu đã khoá, khâu có chữ ký (bước 3, bác sĩ 03/12/2026)", _dg_tac_dong_khau, True),
    "ly_do_chay": ("Có lý do phải chạy/làm lại: kết quả hiện có đã cũ/đổi/nợ hạn/chưa đo",
                   _tc_mau(r"CŨ|ĐỔI|HẾT HIỆU LỰC|NỢ|provenanceUnknown|chưa có nhãn|chưa đo|chưa có lượt", "lý do",
                           "kết quả hiện có vẫn còn hiệu lực — hoãn được"), False),
    "pham_vi": ("Phạm vi xác định — lệnh nêu đúng đề tài/chủ đề/biến/hàng đợi",
                _tc_mau(r"--(?:chi|topic|study|bien|queue|pmid)\b\s*\S+", "phạm vi", "lệnh không giới hạn phạm vi"), True),
    "dat_canh": ("Có tài liệu để đọc/so trước khi quyết (bản đặt cạnh, chạy khô, lịch sử thay đổi, gói thẻ)",
                 _tc_mau(r"đặt-cạnh|DAT-CANH|log -p|chạy khô|_ly_do|diff|xem trước|kiem --study|gói thẻ queue/\S+\.md",
                         "để so", "chưa có bản đặt cạnh/chạy khô/gói thẻ để so"), True),
    "thao_tac_nguoi": ("Là thao tác chỉ người làm được (đăng nhập, tải lên, bấm nút, thùng rác, đọc bài cấm AI)",
                       _tc_mau(r"tải (đúng )?ZIP|tải lên|đăng nhập|bấm|thùng rác|vượt chặn|đọc trực tiếp|tự vượt",
                               "thao tác", "không thấy thao tác chỉ người làm được — có thể là việc của hệ"), True),
    "doi_tuong_ro": ("Đối tượng quyết định cụ thể — có tên/số lượng/mã",
                     _tc_mau(r"\b\d+\s*(?:/\s*\d+\s*)?(?:mục|thẻ|chủ đề|bản|ca|biến|skill)|«[^»]+»|PMID|ITEM-\d+|"
                             r"\b[A-Z][a-z]+[A-Z]\w*\b|BVQY175", "đối tượng", "không nêu đối tượng cụ thể"), True),
    "nhan_doc_lap": ("Nhãn gắn ĐỘC LẬP với máy — có phiếu gắn nhãn",
                     _tc_mau(r"phieu|phiếu|độc lập", "phiếu", "không có phiếu gắn nhãn độc lập"), True),
    "lenh_cai": ("Có lệnh cài/bật cụ thể, xem trước được",
                 _tc_mau(r"--cai\S*|--ap-dung|nhap_kenh|bật|cài", "lệnh", "không có lệnh cài/bật cụ thể"), True),
    "du_thao": ("Có dự thảo + điểm khác bản đang hiệu lực",
                _tc_mau(r"dự thảo|DU-THAO|kiem-so|diff", "dự thảo", "không có dự thảo/điểm khác"), True),
    "nguon_rut": ("Nguồn rút/cảnh báo đã tra bằng công cụ, nêu định danh",
                  _tc_mau(r"PMID\s*\d+|DOI|ĐÃ RÚT|rút-bỏ-hẳn|Expression of concern", "định danh",
                          "không nêu định danh nguồn rút"), True),
    "vai_ro": ("Nêu đúng vai cần khoá/ký", _tc_mau(r"\bvai\b|THONG_KE|\bPI\b|\bIRB\b|nhóm", "vai", "không nêu vai"), True),
    "ban_nhap": ("Có bản nháp + người nhận cụ thể",
                 _tc_mau(r"bản nháp|người nhận|gửi (?:cho|tới)", "bản nháp", "không có bản nháp/người nhận"), True),
    "can_cu_y_khoa": ("Nội dung y khoa có nguồn PMID/DOI/thẻ đã duyệt",
                      _tc_mau(r"PMID|DOI|thẻ|guideline", "nguồn", "không nêu nguồn y khoa"), True),
    "khoi_phuc": ("Nêu rõ khôi phục được hay không (thùng rác/lưu trữ/vĩnh viễn)",
                  _tc_mau(r"thùng rác|lưu trữ|vĩnh viễn|khôi phục", "khôi phục", "không nêu khả năng khôi phục"), True),
}

_TT_CHUNG = [("việc cần quyết, tiếng Việt", DAU_TIENG_VIET.pattern), ("căn cứ đo lại: tệp hoặc lệnh", _RE_LENH.pattern)]
_TT_DE_TAI = ("đề tài", r"BVQY175|--study|\bC1a\b|\bBTM\b|gia-lap")
_TT_CONG = ("cổng/hồ sơ", r"\bG(?:10|[0-9])\b|hồ sơ|gói ký")
_AN_TOAN_KHONG_BN = "Không chạm trực tiếp người bệnh"


def _ct(thong_tin: list, tieu_chi: list[str], an_toan: str, tien_do: str, chi_phi: str, viec_lien_quan: str) -> dict:
    return {"thong_tin": _TT_CHUNG + thong_tin, "tieu_chi": ["tham_quyen", "may_xong", "can_cu", *tieu_chi, "cong_cu_ghi"],
            "tac_dong": {"an_toan": an_toan, "tien_do": tien_do, "chi_phi": chi_phi, "viec_lien_quan": viec_lien_quan}}


# Bộ chuẩn bốn trụ cho TỪNG loại thẩm quyền (hệ quyết trước theo lời giao của bác sĩ 01/12/2026). {han}/{chi_phi} được
# điền từ chính dòng việc; không có thì nói đúng thế (không bịa hạn/số tiền).
CHUAN_BON_TRU: dict[str, dict] = {
    "TQ-01": _ct([_TT_DE_TAI], ["doi_tuong_ro", "tac_dong_khau"],
                 "Không chạm người bệnh; chốt sai đề tài/mục tiêu/số liệu ⇒ mọi cổng sau làm lại",
                 "Chốt ⇒ cổng sau chạy tiếp; hoãn ⇒ đề tài đứng ở khâu này · hạn: {han}",
                 "Không tốn tiền; đổi sau khi chốt ⇒ sinh lại các khâu sau (thời gian)", "Mọi cổng G sau phụ thuộc"),
    "TQ-02": _ct([_TT_DE_TAI, _TT_CONG], ["trach_nhiem_cong"],
                 "Chữ ký vào sổ niêm phong, chịu trách nhiệm pháp lý; người tham gia chỉ được tiếp cận sau khi đúng cổng"
                 " đạt", "Chưa ký ⇒ cổng sau fail-closed · hạn: {han}", "Không tốn tiền; ký lại = bản ghi mới",
                 "Các cổng sau + nhất quán xuyên cổng + gói phát hành G10"),
    "TQ-03": _ct([_TT_DE_TAI, _TT_CONG, ("lý do chặn", r"ĐANG CHẶN|lý do|chặn")], ["trach_nhiem_cong"],
                 "Cho qua ⇒ cổng sau chạy trên phần còn thiếu; quyền lợi người tham gia đặt trước tiến độ",
                 "Cho qua ⇒ đề tài đi tiếp; chờ ⇒ đứng tới khi đủ điều kiện · hạn: {han}",
                 "Không tốn tiền; lời cho qua tự hết hiệu lực khi bộ lý do đổi", "Cổng sau; vết kiểm toán của đề tài"),
    "TQ-04": _ct([("đối tượng (thẻ/mục/công thức/chủ đề)", r"thẻ|mục|công thức|chủ đề|ITEM|biến|watchlist|decision|"
                   r"gradeLevel|hub")], ["doi_tuong_ro", "dat_canh", "tac_dong_khau"],
                 "Đổi decision/grade/công thức ⇒ đổi khuyến cáo hoặc kết quả phân tích; hoãn giữ bản đang dùng (an toàn mặc"
                 " định)", "Duyệt ⇒ hệ áp và chạy lại chốt; hoãn ⇒ giữ nguyên · hạn: {han}",
                 "Không tốn tiền; đảo được bằng quyết định mới (gắn băm)",
                 "Dashboard/bộ năm/hub/thẻ điểm khám hoặc phân tích G6 dùng nội dung này"),
    "TQ-05": _ct([("nội dung Cổng A/B", r"Cổng A|Cổng B|lời dặn|liều")], ["can_cu_y_khoa"],
                 "Áp cho bệnh nhân KHÔNG đảo được sau khi dùng — an toàn đặt trước mọi thứ",
                 "Chưa duyệt ⇒ không áp dụng cho bệnh nhân · hạn: {han}", "Không tốn tiền",
                 "Sổ Cổng B; lời dặn in cho bệnh nhân"),
    "TQ-06": _ct([("nguồn bị rút (PMID/DOI)", r"PMID|DOI|\d{7,8}")], ["nguon_rut"],
                 "Trích nguồn đã rút ⇒ khuyến cáo có thể sai; cổng chặn cứng gói còn trích",
                 "Không xử lý ⇒ gói có trích nguồn này đứng · hạn: {han}", "Không tốn tiền",
                 "Mọi dashboard/đề cương/bản thảo đang trích nguồn"),
    "TQ-07": _ct([("vai cần khoá", r"\bvai\b|\bPI\b|\bIRB\b|THONG_KE|nhóm")], ["vai_ro"],
                 "Khoá riêng lộ ⇒ chữ ký giả được; chỉ bác sĩ bấm, máy không đọc/chép khoá",
                 "Chưa phát ⇒ vai đó chưa có chữ ký mạnh (ed1) · hạn: {han}", "Không tốn tiền",
                 "Ký cổng của vai; con dấu niêm phong sổ cái"),
    "TQ-08": _ct([("lý do cần chạy", r"CŨ|ĐỔI|NỢ|HẾT HIỆU LỰC|provenanceUnknown|chưa đo|chưa có nhãn"),
                  ("ước tính chi phí", _RE_CHI_PHI.pattern), ("phạm vi chạy", r"--chi\b|--topic\b|--study\b|đề tài|chủ đề")],
                 ["ly_do_chay", "pham_vi"],
                 _AN_TOAN_KHONG_BN + "; không chạy ⇒ kết quả cũ/«chưa đo» giữ nguyên, KHÔNG được đọc là đạt",
                 "Duyệt ⇒ máy chạy đúng phạm vi rồi đo lại; hoãn ⇒ việc phụ thuộc đứng · hạn: {han}",
                 "{chi_phi} — tiền/token đã chi KHÔNG hoàn lại", "Cổng/dashboard đang chờ kết quả đo lại"),
    "TQ-09": _ct([("cài đặt cần đổi", r"launchd|kênh|Time Machine|GitHub|connector|lịch|cài")], ["lenh_cai"],
                 _AN_TOAN_KHONG_BN + "; chưa đổi ⇒ phần canh/tự động tương ứng vẫn tắt (đã ghi ⚪)",
                 "Chưa đổi ⇒ cảnh báo nền không tới bác sĩ · hạn: {han}", "Không tốn tiền; gỡ được",
                 "Bộ canh nền, lịch nền, kênh cảnh báo"),
    "TQ-10": _ct([("thao tác cần người", r"tải|đăng nhập|bấm|thùng rác|vượt|đọc|trình duyệt")], ["thao_tac_nguoi"],
                 _AN_TOAN_KHONG_BN, "Chưa làm ⇒ việc phụ thuộc đứng chờ · hạn: {han}",
                 "Không tốn tiền; vài phút thao tác của bác sĩ", "Việc phụ thuộc nêu ở dòng việc"),
    "TQ-11": _ct([("nguyên tắc/dự thảo", r"nguyên tắc|NTD|dự thảo|BAM_DA_DUYET|sync/nguyen-tac")], ["du_thao"],
                 "Nguyên tắc chi phối mọi lần trình sau — duyệt sai lan rộng; chưa duyệt ⇒ giữ bộ đang hiệu lực",
                 "Chưa duyệt ⇒ máy không nạp vào mã/agent · hạn: {han}", "Không tốn tiền; đảo bằng lời duyệt mới",
                 "Mọi agent/công cụ áp nguyên tắc này"),
    "TQ-12": _ct([("số PR", r"#\d+")], ["ci_pr", "tac_dong_khau"],
                 "Nội dung y khoa vào nhánh chính ⇒ được dây chuyền dùng", "Chưa gộp ⇒ nội dung chưa dùng · hạn: {han}",
                 "Không tốn tiền; hoàn tác bằng PR ngược", "Nhánh chính, CI, bản sao đồng bộ"),
    "TQ-13": _ct([("bộ vàng + số mục", r"bộ vàng|\d+ mục")], ["nhan_doc_lap"],
                 _AN_TOAN_KHONG_BN + "; chưa gắn ⇒ độ chính xác bộ kiểm ngữ nghĩa «chưa đo được» (không đọc là đạt)",
                 "Không chặn cổng · hạn: {han}", "Không tốn tiền; thời gian gắn nhãn của bác sĩ",
                 "Bộ kiểm ngữ nghĩa K1–K4 và kiểm máy API"),
    "TQ-14": _ct([("người nhận + nội dung", r"gửi|thư|tin nhắn")], ["ban_nhap"],
                 "Thư đã gửi KHÔNG thu hồi được", "Gửi ⇒ người nhận thấy ngay · hạn: {han}", "Không tốn tiền",
                 "Quan hệ với người nhận; hồ sơ liên quan"),
    "TQ-15": _ct([("đối tượng xoá + số lượng", r"\d+|«[^»]+»")], ["doi_tuong_ro", "khoi_phuc"],
                 "Xoá vĩnh viễn KHÔNG đảo được — ưu tiên lưu trữ/thùng rác", "Không ảnh hưởng tiến độ · hạn: {han}",
                 "Không tốn tiền; mất dữ liệu không lấy lại được", "Mọi nơi tham chiếu dữ liệu bị xoá"),
}


def _chay_lenh(lenh: list[str], giay: int = 60, cwd: Path | None = None) -> tuple[int, str]:
    r = subprocess.run(lenh, capture_output=True, text=True, timeout=giay, cwd=cwd, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout


def bon_tru(viec: str, lenh: str, loai: str, goi: dict, ten_loai: str = "", repo: Path = REPO,
            goc_mea: Path | None = None, chay=None, danh_gia_ghi_de: list[dict] | None = None) -> dict[str, Any]:
    """Dựng trụ NTD-00 cho một dòng 👤: thông tin cần/thiếu · tiêu chí · đánh giá khách quan từng tiêu chí · tác động
    bốn chiều · sẵn sàng quyết. `danh_gia_ghi_de`: giác quan nguồn đã đo một tiêu chí (theo mã) thì dùng kết quả đó."""
    ch = CHUAN_BON_TRU[loai]
    goc_mea = goc_mea or goc_y_khoa()
    ctx = {"viec": viec, "lenh": lenh, "loai": loai, "ten_loai": ten_loai, "goi": goi, "repo": repo, "goc_mea": goc_mea,
           "chay": chay or (lambda ds: _chay_lenh(ds, cwd=goc_mea))}
    chu = f"{viec} {lenh} {goi.get('can_cu', '')}"
    can = [n for n, _ in ch["thong_tin"]]
    thieu = [n for n, m in ch["thong_tin"] if not re.search(m, chu, re.I)]
    gd = {str(x.get("ma")): x for x in danh_gia_ghi_de or [] if x.get("ket") in KET_HOP_LE and x.get("can_cu")}
    danh_gia = []
    for ma in ch["tieu_chi"]:
        nhan, ham, chuan_bi = TIEU_CHI[ma]
        try:
            ket, can_cu = (gd[ma]["ket"], gd[ma]["can_cu"]) if ma in gd else ham(ctx)
        except Exception as exc:  # noqa: BLE001 — phép đo hỏng là «chưa đo được», không bao giờ là «đạt»
            ket, can_cu = "chưa đo được", f"phép đánh giá lỗi {type(exc).__name__}"
        danh_gia.append({"ma": ma, "tieu_chi": nhan, "ket": ket, "can_cu": can_cu, "chuan_bi": chuan_bi})
    m_cp = _RE_CHI_PHI.search(chu)
    dien = {"han": goi.get("han") or "không có hạn cứng",
            "chi_phi": f"ước tính {m_cp.group(0).strip()}" if m_cp else "dòng việc chưa nêu chi phí"}
    tac_dong = {k: v.format(**dien) for k, v in ch["tac_dong"].items()}
    con_thieu = ([f"thiếu thông tin: {x}" for x in thieu]
                 + [f"chưa đo: {d['tieu_chi']} — {d['can_cu']}" for d in danh_gia if d["ket"] == "chưa đo được"]
                 + [f"chưa đạt (chuẩn bị): {d['tieu_chi']} — {d['can_cu']}" for d in danh_gia
                    if d["chuan_bi"] and d["ket"] == "chưa đạt"])
    return {"thong_tin": {"can": can, "thieu": thieu}, "tieu_chi": [d["tieu_chi"] for d in danh_gia],
            "danh_gia": danh_gia, "tac_dong": tac_dong, "san_sang_quyet": not con_thieu, "con_thieu": con_thieu}


def kiem_bon_tru(bt: Any) -> list[str]:
    """Lỗi CẤU TRÚC của trụ NTD-00 trong một gói (rỗng = đúng khuôn). Không phán nội dung y khoa."""
    if not isinstance(bt, dict):
        return ["gói thiếu bốn trụ NTD-00"]
    loi = [f"thiếu «{k}»" for k in THANH_PHAN_BON_TRU if k not in bt]
    if loi:
        return loi
    if not (bt["thong_tin"] or {}).get("can"):
        loi.append("trụ 1 (thông tin): không khai thông tin cần có")
    if not bt["tieu_chi"] or not bt["danh_gia"]:
        loi.append("trụ 2–3: không có tiêu chí/đánh giá")
    for d in bt["danh_gia"] or []:
        if d.get("ket") not in KET_HOP_LE or not str(d.get("can_cu") or "").strip():
            loi.append(f"trụ 3: tiêu chí «{str(d.get('tieu_chi'))[:50]}» không có kết quả hợp lệ kèm căn cứ")
    if [k for k in TRU_TAC_DONG if not str((bt["tac_dong"] or {}).get(k) or "").strip()]:
        loi.append("trụ 4 (tác động): thiếu chiều an toàn/tiến độ/chi phí/việc liên quan")
    nhat_quan = not (bt["thong_tin"] or {}).get("thieu") and not any(
        d.get("ket") == "chưa đo được" or (d.get("chuan_bi") and d.get("ket") == "chưa đạt") for d in bt["danh_gia"] or [])
    if bool(bt["san_sang_quyet"]) != (nhat_quan and not bt["con_thieu"]):
        loi.append("«san_sang_quyet» không khớp thông tin thiếu/kết quả đánh giá")
    return loi


def goi_duyet(viec: str, lenh: str, loai: str, hom_nay: dt.date | None = None,
              ghi_de: dict[str, Any] | None = None, ten_loai: str = "", repo: Path = REPO,
              goc_mea: Path | None = None, chay=None) -> dict[str, Any]:
    """Gói 8 thành phần (NTD-03) + BỐN TRỤ (NTD-00) cho một dòng 👤: khuôn của loại + dữ kiện riêng của dòng.
    `ghi_de`: giác quan nguồn biết rõ hơn khuôn thì ghi đè từng thành phần; khoá «danh_gia» ghi đè phép đánh giá
    của tiêu chí (danh sách {ma, ket, can_cu})."""
    k = KHUON_GOI[loai]
    han, _ = han_tu_dong(viec, hom_nay)
    tom = re.sub(r"\s+", " ", viec).strip()
    lenh_ghi = k["lenh_ghi"]
    if loai == "TQ-04":
        lenh_ghi = next((g for m, g in _LENH_GHI_TQ04 if m.search(viec)),
                        f"chạy lệnh của dòng việc theo đúng lời bác sĩ (chép nguyên văn): {lenh}")
    goi = {"cau_hoi": f"{k['cau_hoi']} — {tom[:200]}",
           "can_cu": f"đo lại bằng: {lenh}" if str(lenh).strip() else "",
           "lua_chon": list(k["lua_chon"]), "khuyen_nghi": k["khuyen_nghi"], "he_qua": k["he_qua"],
           "dao_nguoc_chi_phi": k["dao_nguoc_chi_phi"], "han": han, "lenh_ghi": lenh_ghi}
    goi.update({t: v for t, v in (ghi_de or {}).items() if t in THANH_PHAN_GOI and v})
    goi["bon_tru"] = bon_tru(viec, lenh, loai, goi, ten_loai, repo, goc_mea, chay, (ghi_de or {}).get("danh_gia"))
    return goi


def _ten_tq(tep: Path = TEP_NT) -> dict[str, str]:
    try:
        return {x["ma"]: x["ten"] for x in nap(tep).get("danh_muc_tham_quyen") or []}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def chuan_hoa(de_xuat: list, hom_nay: dt.date | None = None, ten_tq: dict[str, str] | None = None, repo: Path = REPO,
              goc_mea: Path | None = None, chay=None) -> tuple[list, dict[str, list[str]]]:
    """Áp NTD-00/01/02/03 lên danh sách việc của `tu_de_xuat_viec.py` TRƯỚC khi ghi bảng.

    • 👤 mang dấu hiệu «hệ còn việc / hệ làm tiếp» ⇒ ĐỎ (NTD-02), chuyển 🤖 — phần máy chưa xong thì máy làm tiếp.
    • 👤 không thuộc danh mục ⇒ ĐỎ (NTD-01), chuyển 🤖 kèm nhãn để người đọc thấy vì sao. Loại thẩm quyền: mã giác quan
      nguồn KHAI ở phần tử thứ 5 (`{"tham_quyen": …}`, xem `tham_quyen_khai`) thắng; không khai/khai không hợp lệ ⇒ dò chữ.
    • 👤 thuộc danh mục ⇒ thêm phần tử thứ 5 {loai, goi} — gói 8 thành phần (NTD-03) + bốn trụ (NTD-00).
    • Gói chưa đủ bốn trụ ⇒ dòng 👤 GIỮ NGUYÊN thẩm quyền, kèm dòng 🤖 «hoàn thiện gói duyệt» liệt kê đúng phần còn
      thiếu (NTD-00: hệ quyết trước và hoàn thiện cả bốn trụ — không đẩy việc chuẩn bị sang bác sĩ).
    Dòng 🤖/🛎 giữ nguyên. Trả (danh sách mới, báo cáo {"ngoai_danh_muc", "he_con_viec", "chua_san_sang"})."""
    ra: list = []
    bc: dict[str, list[str]] = {"ngoai_danh_muc": [], "he_con_viec": [], "chua_san_sang": []}
    ten_tq = _ten_tq() if ten_tq is None else ten_tq
    goc_mea = goc_mea or goc_y_khoa()
    for dong in de_xuat:
        uu, ai, viec, lenh = dong[:4]
        if ai != "👤":
            ra.append(tuple(dong))
            continue
        if DAU_HIEU_HE_CON_VIEC.search(viec):
            bc["he_con_viec"].append(viec[:160])
            ra.append((uu, "🤖", f"[NTD-02 phần máy chưa xong — hệ làm tiếp] {viec}", lenh))
            continue
        nguon = dong[4] if len(dong) > 4 and isinstance(dong[4], dict) else {}
        loai = tham_quyen_khai(nguon.get("tham_quyen"), ten_tq) or phan_loai(viec, lenh)
        if loai is None:
            bc["ngoai_danh_muc"].append(viec[:160])
            ra.append((uu, "🤖", f"[NTD-01 ngoài danh mục thẩm quyền — hệ làm] {viec}", lenh))
            continue
        ghi_de = nguon.get("goi")
        goi = goi_duyet(viec, lenh, loai, hom_nay, ghi_de, ten_tq.get(loai, ""), repo, goc_mea, chay)
        ra.append((uu, ai, viec, lenh, {"loai": loai, "goi": goi}))
        bt = goi["bon_tru"]
        if not bt["san_sang_quyet"]:
            bc["chua_san_sang"].append(viec[:160])
            gon = re.sub(r"\s+", " ", viec)[:90]
            ra.append((uu, "🤖", f"{NHAN_HOAN_THIEN} «{gon}…»: "
                                  + "; ".join(bt["con_thieu"])[:300] + " — hệ hoàn thiện rồi mới trình",
                       "python3 tools/nguyen_tac_duyet.py kiem-hom  # đo lại bốn trụ sau khi hoàn thiện"))
    return ra, bc


# ───────────────────────── kiểm bảng hòm việc (state/hom-viec.json) ─────────────────────────
def _khoa_trung(viec: str) -> str:
    return re.sub(r"[\d\s.,:;()«»—–-]+", " ", viec.lower()).strip()[:120]


def kiem_hom(bang: dict, ma_tq: set[str], bay_gio: dt.datetime | None = None) -> dict[str, list[str]]:
    """Kiểm bảng hòm việc theo NTD-01..08, 13. Trả {"do": [...], "xam": [...]} — ⚪ khi không đủ dữ kiện để phán."""
    do: list[str] = []
    xam: list[str] = []
    bay_gio = bay_gio or dt.datetime.now()
    if "chet" not in bang or "chua_do" not in bang:                                         # NTD-04
        do.append("NTD-04: bảng thiếu khoá «chet»/«chua_do» — giác quan hỏng có thể bị đọc thành «không việc»")
    try:                                                                                    # NTD-13
        tuoi = (bay_gio - dt.datetime.fromisoformat(str(bang.get("sinh_luc")))).total_seconds() / 3600
        if tuoi > TUOI_BANG_TOI_DA_GIO:
            do.append(f"NTD-13: bảng hòm việc cũ {tuoi:.0f} giờ (> {TUOI_BANG_TOI_DA_GIO}) — vòng chưa khép")
    except (TypeError, ValueError):
        xam.append("NTD-13: bảng không có mốc «sinh_luc» đọc được")
    da_thay: dict[str, str] = {}
    for i, v in enumerate(bang.get("viec") or [], 1):
        if v.get("ai") != "👤":
            continue
        viec, uu = str(v.get("viec") or ""), v.get("uu")
        ten = f"dòng {i} «{viec[:70]}»"
        if uu not in (0, 1, 2, 3):                                                          # NTD-07
            do.append(f"NTD-07: {ten} ưu tiên {uu!r} ngoài 0–3")
        if DAU_HIEU_HE_CON_VIEC.search(viec):                                               # NTD-02
            do.append(f"NTD-02: {ten} mang «hệ còn việc/hệ làm tiếp» mà vẫn là 👤")
        loai = v.get("loai")                                                                # NTD-01
        if loai is None:
            xam.append(f"NTD-01/03: {ten} chưa có «loai»/«goi» (bảng sinh trước NTD — chạy lại hòm việc)")
        elif loai not in ma_tq:
            do.append(f"NTD-01: {ten} loại {loai!r} không thuộc danh mục thẩm quyền")
        else:
            goi = v.get("goi") or {}
            thieu = [t for t in THANH_PHAN_GOI if not goi.get(t)]                           # NTD-03
            if thieu:
                do.append(f"NTD-03: {ten} gói duyệt thiếu {', '.join(thieu)}")
            lc = " ".join(goi.get("lua_chon") or []).lower()
            if "hoãn" not in lc or "không" not in lc:
                do.append(f"NTD-03: {ten} lựa chọn thiếu «hoãn»/«không»")
            bt = goi.get("bon_tru")                                                         # NTD-00
            loi_bt = kiem_bon_tru(bt)
            if loi_bt:
                do.append(f"NTD-00: {ten} bốn trụ sai khuôn: {'; '.join(loi_bt)[:200]}")
            elif not bt["san_sang_quyet"]:
                gon = re.sub(r"\s+", " ", viec)[:90]
                kem = any(x.get("ai") == "🤖" and str(x.get("viec") or "").startswith(f"{NHAN_HOAN_THIEN} «{gon}")
                          for x in bang.get("viec") or [])
                (xam if kem else do).append(
                    f"NTD-00: {ten} gói CHƯA sẵn sàng quyết ({'; '.join(bt['con_thieu'])[:160]})"
                    + (" — hệ đang hoàn thiện (có dòng 🤖 đi kèm)" if kem else " — KHÔNG có dòng 🤖 hoàn thiện đi kèm"))
        if DAU_HIEU_AN_TOAN.search(viec) and uu != 0:                                        # NTD-06
            do.append(f"NTD-06: {ten} là việc an toàn mà ưu tiên {uu} (phải 0)")
        _, con = han_tu_dong(viec, bay_gio.date())                                           # NTD-07
        if con is not None and con <= 7 and isinstance(uu, int) and uu > 1:
            do.append(f"NTD-07: {ten} hạn còn {con} ngày mà ưu tiên {uu} (phải ≤ 1)")
        if len(viec) > TRAN_DO_DAI or not DAU_TIENG_VIET.search(viec):                       # NTD-08
            do.append(f"NTD-08: {ten} dài {len(viec)} ký tự hoặc không phải tiếng Việt")
        k = _khoa_trung(viec)                                                                # NTD-05
        if k in da_thay:
            do.append(f"NTD-05: {ten} trùng vấn đề với {da_thay[k]}")
        da_thay.setdefault(k, ten)
    return {"do": do, "xam": xam}


# ───────────────────────── lời duyệt hết hiệu lực (NTD-11) ─────────────────────────
def _nap_ban_sao_tran():
    sp = importlib.util.spec_from_file_location("_bst_ntd", REPO / "tools" / "ban_sao_tran.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def goc_y_khoa() -> Path:
    try:
        return _nap_ban_sao_tran().duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")
    except Exception:  # noqa: BLE001
        return REPO / "medical-ebm-automation"


def de_tai_that(goc_mea: Path) -> list[str]:
    """Đề tài thật có sổ công thức biến phái sinh (bỏ đề tài giả lập/synthetic_test)."""
    ra = []
    for p in sorted((goc_mea / "exports").glob("*/_bien-phai-sinh.csv")):
        st = p.parent.name
        if st.startswith("gia-lap"):
            continue
        try:
            if json.loads((p.parent / "study_meta.json").read_text(encoding="utf-8")).get("study_kind") == "synthetic_test":
                continue
        except (OSError, ValueError):
            pass
        ra.append(st)
    return ra


def cong_thuc_het_hieu_luc(goc_mea: Path | None = None, chay=None, giay: int = 120) -> tuple[list[tuple[str, str]], list[str]]:
    """([(đề tài, tên biến)] có lời duyệt HẾT HIỆU LỰC, [lý do không đo được]). Chạy `bien_phai_sinh.py kiem --json`
    (chỉ ĐỌC). Không đo được ⇒ lý do, KHÔNG BAO GIỜ là «không có gì hết hiệu lực»."""
    goc_mea = goc_mea or goc_y_khoa()
    cong_cu = goc_mea / "tools" / "bien_phai_sinh.py"
    if not cong_cu.is_file():
        return [], ["repo y khoa chưa có tools/bien_phai_sinh.py"]

    def _chay_that(lenh: list[str]) -> tuple[int, str]:
        r = subprocess.run(lenh, capture_output=True, text=True, timeout=giay, cwd=goc_mea, encoding="utf-8",
                           errors="replace")
        return r.returncode, r.stdout

    chay = chay or _chay_that
    het, khong_do = [], []
    for st in de_tai_that(goc_mea):
        try:
            ma, out = chay([sys.executable, "-B", str(cong_cu), "kiem", "--study", st, "--json"])
            d = json.loads(out)
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            khong_do.append(f"{st}: {type(exc).__name__}")
            continue
        if ma not in (0, 1) or not isinstance(d, dict):
            khong_do.append(f"{st}: mã thoát {ma}")
            continue
        het += [(st, str(b.get("ten"))) for b in d.get("bien") or [] if "HET_HIEU_LUC" in (b.get("trang_thai") or [])]
    return het, khong_do


# Khâu DÙNG công thức biến phái sinh: tính SAU khi khoá G5, dùng ở G6 (repo y khoa `g5_quality_gate.py` — «calc» sau
# khoá; governor `_MT_KHAU["DC-PHAI-SINH"] = "G6"`). Lời duyệt lại chỉ là việc của người khi G5 ĐÃ khoá.
CONG_TRUOC_DUNG_CONG_THUC = "G5"


def cong_da_khoa(goc_mea: Path, st: str, gate: str, chay=None, giay: int = 180) -> tuple[bool | None, str]:
    """(cổng `gate` của đề tài đã khoá chưa — None = không đo được, lý do). Đo bằng `buoc_dang_mo.py --json` của repo y
    khoa (chỉ ĐỌC; chính công cụ mà chốt thứ tự khâu và governor dùng)."""
    cong_cu = goc_mea / "tools" / "buoc_dang_mo.py"
    if chay is None and not cong_cu.is_file():
        return None, "repo y khoa chưa có tools/buoc_dang_mo.py"

    def _chay_that(lenh: list[str]) -> tuple[int, str]:
        r = subprocess.run(lenh, capture_output=True, text=True, timeout=giay, cwd=goc_mea, encoding="utf-8",
                           errors="replace")
        return r.returncode, r.stdout

    try:
        ma, out = (chay or _chay_that)([sys.executable, "-B", str(cong_cu), "--study", st, "--json"])
        d = json.loads(out)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return None, f"buoc_dang_mo {type(exc).__name__}"
    if ma not in (0, 1, 2) or not isinstance(d, dict):
        return None, f"buoc_dang_mo mã thoát {ma}"
    for c in d.get("cong") or []:
        if isinstance(c, dict) and c.get("gate") == gate:
            k = c.get("da_khoa")
            return (k if isinstance(k, bool) else None), str(c.get("ly_do_khoa") or "")
    return None, f"buoc_dang_mo không có dòng {gate}"


def giac_quan_loi_duyet_het_hieu_luc(tep_nt: Path = TEP_NT, goc_mea: Path | None = None, chay=None
                                     ) -> tuple[list[tuple], list[str]]:
    """(việc 👤, lý do không đo được) cho hòm việc: lời duyệt bị băm vô hiệu phải QUAY LẠI hòm việc (NTD-11).

    THỨ TỰ KHÂU (03/12/2026 — cùng lớp lỗi với governor #489): công thức biến phái sinh chỉ dùng ở G6, nên lời duyệt lại
    là việc của người CHỈ khi G5 đã khoá. G5 chưa khoá ⇒ chưa tới lượt, không trình (governor ⑫ giữ mục ⏳ «DC-PHAI-SINH
    … thuộc G6»; C1a từng hiện 🟠👤 «duyệt lại PhieuHopLe» khi G2, G4 còn chưa ký). Không đo được G5 ⇒ VẪN trình kèm
    lý do không đo được (chiều an toàn: thừa một dòng còn hơn giấu một việc thật)."""
    viec: list[tuple[int, str, str, str]] = []
    chet: list[str] = []
    try:
        loi = kiem_ban_duyet(nap(tep_nt))
    except (OSError, ValueError) as exc:
        loi, chet = [], [f"nguyên tắc duyệt: không đọc được {tep_nt.name} ({type(exc).__name__})"]
    if loi:
        viec.append((1, "👤", f"Nguyên tắc duyệt (sync/nguyen-tac-duyet.json) không khớp bản bác sĩ duyệt: {loi[0][:160]}"
                              + (f" (+{len(loi) - 1})" if len(loi) > 1 else "") + " — duyệt lại hoặc khôi phục bản đã duyệt",
                     "python3 tools/nguyen_tac_duyet.py kiem-so"))
    het, khong_do = cong_thuc_het_hieu_luc(goc_mea, chay)
    chet += [f"công thức biến phái sinh: {x}" for x in khong_do]
    theo_de_tai: dict[str, list[str]] = {}
    for st, ten in het:
        theo_de_tai.setdefault(st, []).append(ten)
    goc_mea = goc_mea or goc_y_khoa()
    for st, ds in theo_de_tai.items():
        khoa, ly = cong_da_khoa(goc_mea, st, CONG_TRUOC_DUNG_CONG_THUC, chay)
        if khoa is False:
            continue  # chưa tới lượt — xem docstring
        if khoa is None:
            chet.append(f"công thức biến phái sinh {st}: không đo được {CONG_TRUOC_DUNG_CONG_THUC} đã khoá chưa ({ly}) "
                        "— vẫn trình")
        viec.append((1, "👤", f"{st}: công thức biến phái sinh {', '.join(ds)} đã ĐỔI sau khi duyệt — lời duyệt HẾT HIỆU "
                              "LỰC; thống kê viên/PI đọc thay đổi rồi duyệt lại",
                     f"cd medical-ebm-automation && python3 tools/bien_phai_sinh.py kiem --study {st}",
                     {"goi": {"can_cu": f"trạng thái: cd medical-ebm-automation && python3 tools/bien_phai_sinh.py kiem "
                                        f"--study {st} · nội dung đổi: git -C medical-ebm-automation log -p -- "
                                        f"exports/{st}/_bien-phai-sinh.csv",
                              "lenh_ghi": f"thống kê viên/PI tự chạy: cd medical-ebm-automation && python3 tools/"
                                          f"bien_phai_sinh.py duyet --study {st} --vai THONG_KE_VIEN|PI --tham-chieu "
                                          f"<mã người duyệt> --bien {','.join(ds)} --ap-dung",
                              "he_qua": "Chưa duyệt lại ⇒ ma trận 8 nguyên tắc giữ ô ĐỎ (biến số × tái lập); G6 không "
                                        "được dùng công thức chưa duyệt"}}))
    return viec, chet


# ───────────────────────── phủ chốt máy của từng NTD ─────────────────────────
CHOT_THEO_NTD: dict[str, str] = {
    "NTD-00": "bon_tru/kiem_bon_tru/kiem_hom: gói có bốn trụ (thông tin cần/thiếu · tiêu chí · đánh giá khách quan có "
              "căn cứ · tác động 4 chiều), chưa sẵn sàng ⇒ dòng 🤖 hoàn thiện đi kèm; kiem_chuan_bon_tru: đủ 15 loại; "
              "kiem_ban_duyet: NTD-00 neo nguyên văn bác sĩ",
    "NTD-01": "chuan_hoa/kiem_hom: loai thuộc danh mục; ngoài danh mục ⇒ ĐỎ + chuyển 🤖",
    "NTD-02": "chuan_hoa/kiem_hom: dấu hiệu «hệ còn việc/hệ làm tiếp» ở dòng 👤 ⇒ ĐỎ + chuyển 🤖",
    "NTD-03": "kiem_hom: đủ 8 thành phần gói, lựa chọn có «hoãn»/«không»",
    "NTD-04": "kiem_hom: bảng có «chet»/«chua_do» — giác quan hỏng không bị đọc thành «không việc»",
    "NTD-05": "kiem_hom: không trùng vấn đề trong cùng bảng",
    "NTD-06": "kiem_hom: dòng an toàn ở ưu tiên 0",
    "NTD-07": "kiem_hom: ưu tiên 0–3; hạn ≤ 7 ngày ⇒ ưu tiên ≤ 1",
    "NTD-08": "kiem_hom: tiếng Việt, ≤ TRAN_DO_DAI ký tự",
    "NTD-09": "kiem_ban_duyet: bản ghi duyệt có lời nguyên văn",
    "NTD-10": "kiem_ban_duyet: bản ghi duyệt có phạm vi",
    "NTD-11": "kiem_ban_duyet (băm nội dung) + giac_quan_loi_duyet_het_hieu_luc (công thức phái sinh)",
    "NTD-12": "kiem_ban_duyet: chuỗi băm sổ duyệt nguyên vẹn",
    "NTD-13": "kiem_hom: bảng hòm việc không cũ quá TUOI_BANG_TOI_DA_GIO giờ",
    "NTD-14": "kiem_lenh_ky: dòng TQ-02 không trỏ lệnh ký chạy thay (approve_gate trong lệnh của dòng việc)",
    "NTD-15": "kiem_hoc: chốt hồi quy quyết định đã duyệt (kiem_quyet_dinh_da_duyet.py) có mặt và được hòm việc gọi",
}


def kiem_lenh_ky(bang: dict) -> list[str]:
    """NTD-14: dòng ký (TQ-02) phải trỏ gói ký/nút của người — không trỏ lệnh ký chạy thay."""
    return [f"NTD-14: dòng «{str(v.get('viec'))[:70]}» có lệnh ký chạy thay: {v.get('lenh')}"
            for v in bang.get("viec") or []
            if v.get("loai") == "TQ-02" and re.search(r"approve_gate\.py\b(?!.*--thu)", str(v.get("lenh") or ""))]


def kiem_hoc(repo: Path = REPO) -> list[str]:
    """NTD-15: chốt hồi quy quyết định đã duyệt có mặt và được hòm việc gọi trên DÒNG THI HÀNH."""
    loi = []
    if not (repo / "tools" / "kiem_quyet_dinh_da_duyet.py").is_file():
        loi.append("NTD-15: thiếu tools/kiem_quyet_dinh_da_duyet.py")
    try:
        than = [x for x in (repo / "tools" / "tu_de_xuat_viec.py").read_text(encoding="utf-8").splitlines()
                if not x.lstrip().startswith("#")]
        if not any("kiem_quyet_dinh_da_duyet.py" in x for x in than):
            loi.append("NTD-15: tu_de_xuat_viec.py không gọi kiem_quyet_dinh_da_duyet.py")
    except OSError:
        loi.append("NTD-15: không đọc được tools/tu_de_xuat_viec.py")
    return loi


def phu(d: dict) -> tuple[list[str], list[str]]:
    """(NTD có chốt, NTD ⚪ chưa có chốt). Mã NTD trong cấu hình phải khớp đúng bảng chốt."""
    ma = [x["ma"] for x in d.get("nguyen_tac") or []]
    return [m for m in ma if m in CHOT_THEO_NTD], [m for m in ma if m not in CHOT_THEO_NTD]


# ───────────────────────── CLI ─────────────────────────
def _in_ds(tieu_de: str, ds: list[str], dau: str) -> None:
    if ds:
        print(tieu_de)
        for x in ds:
            print(f"  {dau} {x}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Nguyên tắc duyệt (NTD-00..15) — chỉ đọc, chỉ kiểm.")
    ap.add_argument("viec", choices=["xem", "kiem-hom", "kiem-so", "phu", "tat-ca"])
    ap.add_argument("--tep", type=Path, default=TEP_NT)
    ap.add_argument("--hom", type=Path, default=TEP_HOM)
    a = ap.parse_args(argv)
    try:
        d = nap(a.tep)
    except (OSError, ValueError) as exc:
        print(f"⚪ KHÔNG ĐO ĐƯỢC: không đọc được {a.tep} ({type(exc).__name__})")
        return MA_KHONG_DO
    ma_tq = {x["ma"] for x in d.get("danh_muc_tham_quyen") or []}
    do: list[str] = []
    xam: list[str] = []
    if a.viec == "xem":
        print(f"NGUYÊN TẮC DUYỆT v{d.get('phien_ban')} — bác sĩ duyệt {d['so_duyet'][-1].get('luc')}")
        for x in d["nguyen_tac"]:
            print(f"  {x['ma']} [{x['nhom']}] {x['ten']}: {x['noi_dung']}")
        print("Danh mục thẩm quyền (ĐÓNG):")
        for x in d["danh_muc_tham_quyen"]:
            print(f"  {x['ma']} {x['ten']}")
        return MA_OK
    if a.viec in ("kiem-so", "tat-ca"):
        do += kiem_ban_duyet(d)
        het, khong_do = cong_thuc_het_hieu_luc()
        do += [f"NTD-11: {st} · {ten}: lời duyệt công thức HẾT HIỆU LỰC — chưa duyệt lại" for st, ten in het]
        xam += [f"NTD-11: công thức phái sinh không đo được — {x}" for x in khong_do]
    if a.viec in ("kiem-hom", "tat-ca"):
        try:
            bang = json.loads(a.hom.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"⚪ KHÔNG ĐO ĐƯỢC: không đọc được {a.hom} ({type(exc).__name__})")
            return MA_KHONG_DO
        kq = kiem_hom(bang, ma_tq)
        do += kq["do"] + kiem_lenh_ky(bang)
        xam += kq["xam"]
    if a.viec in ("phu", "tat-ca"):
        co, chua = phu(d)
        do += kiem_hoc() + kiem_chuan_bon_tru(sorted(ma_tq))
        print(f"Phủ chốt máy: {len(co)}/{len(co) + len(chua)} NTD có chốt" + (f" · ⚪ chưa: {', '.join(chua)}" if chua else ""))
        xam += [f"{m}: chưa có chốt máy" for m in chua]
    _in_ds("🔴 ĐỎ:", do, "•")
    _in_ds("⚪ CHƯA ĐO ĐƯỢC:", xam, "•")
    if not do and not xam:
        print("✅ Đạt theo nguyên tắc duyệt NTD-00..15 (phạm vi lệnh đã chạy). Cần bác sĩ kiểm chứng.")
    return MA_DO if do else (MA_KHONG_DO if xam else MA_OK)


if __name__ == "__main__":
    raise SystemExit(main())
