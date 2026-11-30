#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TỰ GHI NHỚ LỜI DẶN CỦA BÁC SĨ — chép NGUYÊN VĂN lời dặn đứng / quyết định vào sổ bộ nhớ ngay lúc bác sĩ gõ.

VÌ SAO CÓ (30/11/2026). Bác sĩ: «Hãy thực hiện những ghi nhớ một cách tự động giúp tôi để mọi phiên đều thấy và thực
hiện các vấn đề tốt nhất cho tôi». Trước bản này, lời dặn chỉ vào bộ nhớ khi agent NHỚ ghi (§0.12): một lời dặn nói giữa
lượt dài (vd «đừng đề xuất plugin bộ nhớ nữa») sống hay chết tuỳ agent có ghi bàn giao trước khi ngữ cảnh bị nén hay không.
Bộ này tách hai việc: MÁY chép nguyên văn (không quên, không diễn giải) — AGENT chuẩn hoá thành tệp memory (cần phán đoán:
gộp với luật cũ, ghi kèm ràng buộc thẩm quyền).

BA MẮT XÍCH:
  1. Bắt (hook UserPromptSubmit) — gọi từ `tools/nhac_dinh_tuyen.py` trong CÙNG tiến trình (một hook khai trong settings;
     phiên mở ở repo y khoa có cầu nối `nhac_dinh_tuyen_cau_noi.py` chạy đúng hook đó nên cũng được bắt). Câu khớp ⇒ nối
     một mục `[ ]` vào `<bộ nhớ>/so-loi-dan-tu-bat.md` + in additionalContext ngắn bảo agent chuẩn hoá ngay lượt đó.
     Câu không khớp ⇒ im lặng, không tốn token.
  2. Nhắc cuối lượt (hook Stop `tools/nhac_ban_giao_cuoi_luot.py`) — còn mục `[ ]` của phiên này ⇒ chặn dừng MỘT lần.
  3. Mở phiên (hòm việc, qua `chi_muc_bo_nho.dong_hom_viec`) — đếm mục `[ ]` của MỌI phiên + trích câu mới nhất, để phiên
     sau thấy cả lời dặn mà phiên trước chưa kịp chuẩn hoá.

LUẬT BẮT (theo CÂU, không theo cả lượt gõ):
  • lời dặn: «ghi nhớ / hãy nhớ / nhớ giúp…», «từ nay / từ giờ / lần sau / mọi phiên…», «không bao giờ / tuyệt đối không /
    luôn luôn / đừng … nữa / mặc định là…».
  • quyết định: «tôi quyết định / tôi chọn / tôi đồng ý / tôi duyệt / tôi không muốn…», «chốt là…».
  • BỎ QUA: câu hỏi (kết bằng «?», «chưa», «không», «chứ», «nhỉ»…); tin hệ thống/agent (mở đầu «<», «/»); khối dán
    `<pasted_content>` và khối mã (không phải lời của bác sĩ); lượt gõ còn > 1.500 ký tự sau khi bỏ khối dán (lời nhắc
    của tác vụ lịch / skill, không phải lời dặn).
  • KHÔNG CHÉP NGUYÊN VĂN khi câu có chi tiết CA CỤ THỂ («65 tuổi», «bệnh nhân nam», «tôi có bệnh nhân»…) hoặc mẫu
    PII/khoá của `kiem_bi_mat_truoc_commit.py` — chỉ nhắc agent tự ghi luật KHÁI QUÁT, không kèm chi tiết người bệnh.

LỆNH:
    python3 tools/bat_loi_dan_bac_si.py --liet-ke [--tat-ca] [--json]
    python3 tools/bat_loi_dan_bac_si.py --xong LD-20261130-1632-ab12 --tep feedback-x.md
    python3 tools/bat_loi_dan_bac_si.py --bo LD-20261130-1632-ab12 --ly-do "duyệt một lần, không phải luật đứng"
    --thu-muc <memory/>  (mặc định: EBM_MEMORY_DIR, rồi bộ nhớ cây chính — cùng bộ dò của chi_muc_bo_nho)
Tắt bắt tạm thời: biến môi trường EBM_KHONG_TU_GHI_NHO=1. Dưới pytest mà không đặt EBM_MEMORY_DIR ⇒ không ghi sổ thật.

Mã thoát CLI: 0 = xong · 1 = không thấy mã · 2 = không thấy bộ nhớ (⚪). Không gọi mạng; chạy Mac lẫn Windows.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
# Nạp NGOÀI try (bài học 29/11: tên sai bị nuốt trong try ⇒ chốt câm đúng nơi cần nó). Tên sai phải vỡ to ở test.
import chi_muc_bo_nho as _cmbn  # noqa: E402
from kiem_bi_mat_truoc_commit import CANH_BAO, CHAN  # noqa: E402

TEN_SO = "so-loi-dan-tu-bat.md"
TRAN_TRICH = 600            # ký tự tối đa chép cho một mục
TRAN_LUOT_GO = 1500         # lượt gõ dài hơn (sau khi bỏ khối dán) ⇒ lời nhắc máy, không phải lời dặn
NGUONG_CA_NGUYEN_CAU = 400  # lượt gõ ngắn hơn ⇒ chép cả lượt (giữ ngữ cảnh); dài hơn ⇒ chỉ chép các câu khớp

# Thẻ ĐÓNG cũng mang thuộc tính (`</pasted_content id="…">`) — đo 30/11/2026: khớp cứng `</pasted_content>` bỏ sót khối,
# lượt gõ thành > 1.500 ký tự và lời dặn «Hãy ghi nhớ…» kèm khối dán bị bỏ qua im lặng.
_KHOI_DAN = re.compile(r"<pasted_content\b[^>]*>.*?</pasted_content\b[^>]*>", re.S | re.I)
_KHOI_MA = re.compile(r"```.*?```", re.S)
_TACH_CAU = re.compile(r"(?<=[.!?;])\s+|\n+")

LOI_DAN = re.compile(
    r"\b(?:ghi nhớ|hãy nhớ|nhớ giúp|nhớ dùm|nhớ hộ|nhớ cho tôi|nhớ kỹ|nhớ lấy|(?:lưu|ghi|đưa) (?:vào|lại vào) bộ nhớ"
    r"|từ nay|từ giờ|từ bây giờ|kể từ (?:nay|giờ|bây giờ|hôm nay)|từ (?:lần|phiên) sau|lần sau|các lần sau|lần tới"
    r"|mọi phiên|mỗi phiên|các phiên sau|phiên sau|mãi mãi|vĩnh viễn"
    r"|không bao giờ|đừng bao giờ|tuyệt đối không|tuyệt đối đừng|luôn luôn|lúc nào cũng|bao giờ cũng|thôi đừng"
    r"|đừng(?:\s+\S+){1,8}\s+nữa|không (?:cần )?(?:đề xuất|nhắc|hỏi|cài|dùng|chạy|gửi|mở|làm)(?:\s+\S+){0,6}\s+nữa"
    r"|mặc định (?:là|phải|luôn|dùng|chọn|bật|tắt)|quy tắc (?:là|mới)|luật (?:là|mới))\b",
    re.I,
)
QUYET_DINH = re.compile(
    r"\b(?:tôi (?:quyết định|chọn|đồng ý|duyệt|không đồng ý|không duyệt|không muốn|muốn giữ)|quyết định (?:là|của tôi)"
    r"|chốt (?:là|phương án)|đã quyết)\b",
    re.I,
)
# Câu hỏi: lời dặn thì không hỏi. Bác sĩ hay kết câu hỏi bằng «chưa.» / «không» thay cho dấu «?».
_CAU_HOI = re.compile(r"(?:\?|\b(?:chưa|không|chứ|nhỉ|à|hả|sao|ko|k)\s*[.!…]*)\s*$", re.I)
# Chi tiết của MỘT người bệnh cụ thể ⇒ không chép nguyên văn vào bộ nhớ (KHÔNG PII), chỉ nhắc ghi luật khái quát.
CA_CU_THE = re.compile(
    r"\b\d{1,3}\s*tuổi\b|\b(?:bn|bệnh nhân|người bệnh|ông|bà|cụ|anh|chị|cháu|bé)\s+(?:nam|nữ)\b"
    r"|\btôi (?:có|đang khám|vừa khám|đang theo dõi) (?:một |1 )?(?:bệnh nhân|người bệnh|bn|ca)\b"
    r"|\bsinh (?:năm|ngày)\b|\bmã (?:bn|bệnh nhân|bệnh án|hồ sơ)\b|\bsố (?:hồ sơ|bệnh án|giường)\b",
    re.I,
)
_MUC = re.compile(r"^- \[(?P<tt>[ x-])\] (?P<ma>LD-\d{8}-\d{4}-[0-9a-f]{4}) · (?P<luc>[^·]+?) · phiên (?P<phien>\S+)"
                  r" · (?P<loai>[^—]+?) — «(?P<trich>.*)»(?P<duoi>.*)$")

DAU_SO = """---
name: so-loi-dan-tu-bat
description: Sổ lời dặn/quyết định của bác sĩ do hook tự chép NGUYÊN VĂN — mục [ ] là chưa chuẩn hoá thành memory
metadata:
  type: feedback
---
# Sổ lời dặn tự bắt

Hook UserPromptSubmit (`tools/bat_loi_dan_bac_si.py`, gọi từ `tools/nhac_dinh_tuyen.py`) chép nguyên văn câu bác sĩ có
lời dặn đứng / quyết định. `[ ]` = chưa chuẩn hoá · `[x]` = đã thành tệp memory · `[-]` = không phải lời dặn.
Chuẩn hoá: viết hoặc sửa tệp feedback/project + 1 dòng MEMORY.md (luật cũ mâu thuẫn ⇒ sửa tệp cũ), rồi
`python3 tools/bat_loi_dan_bac_si.py --xong <mã> --tep <tệp.md>`; bỏ: `--bo <mã> --ly-do "…"`.

"""


def lam_sach(prompt: str) -> str | None:
    """Phần là LỜI CỦA BÁC SĨ trong một lượt gõ; None khi là tin hệ thống/agent/lệnh hoặc lời nhắc máy quá dài."""
    van = (prompt or "").strip()
    if not van or van.startswith("/") or (van.startswith("<") and not van.lower().startswith("<pasted_content")):
        return None
    van = _KHOI_MA.sub(" ", _KHOI_DAN.sub(" ", van)).strip()
    if not van or len(van) > TRAN_LUOT_GO:
        return None
    return van


def la_cau_hoi(cau: str) -> bool:
    return bool(_CAU_HOI.search(cau.strip()))


def loai_cau(cau: str) -> str | None:
    """«lời dặn» / «quyết định» / None cho MỘT câu."""
    cau = cau.strip()
    if len(cau) < 6 or la_cau_hoi(cau):
        return None
    if LOI_DAN.search(cau):
        return "lời dặn"
    if QUYET_DINH.search(cau):
        return "quyết định"
    return None


def nghi_pii(van: str) -> bool:
    """Có chi tiết ca cụ thể hoặc mẫu PII/khoá ⇒ không chép nguyên văn."""
    return bool(CA_CU_THE.search(van)) or any(m.search(van) for m in (*CHAN.values(), *CANH_BAO.values()))


def bat(prompt: str) -> dict | None:
    """Phân tích một lượt gõ. None = không có lời dặn. Có ⇒ {loai, trich, pii}."""
    van = lam_sach(prompt)
    if van is None:
        return None
    khop = [(c.strip(), lc) for c in _TACH_CAU.split(van) if c and c.strip() for lc in [loai_cau(c)] if lc]
    if not khop:
        return None
    loai = "lời dặn" if any(lc == "lời dặn" for _, lc in khop) else "quyết định"
    trich = van if len(van) <= NGUONG_CA_NGUYEN_CAU else " … ".join(c for c, _ in khop)
    trich = re.sub(r"\s*\n\s*", " ⏎ ", trich).replace("«", "“").replace("»", "”").strip()
    if len(trich) > TRAN_TRICH:
        trich = trich[: TRAN_TRICH - 1].rstrip() + "…"
    # Lời dặn thường TRỎ vào khối bác sĩ dán kèm («Hãy ghi nhớ …» + danh sách luật). Khối dán không chép (có thể chứa PII,
    # không phải lời gõ) — chỉ đánh dấu để agent chuẩn hoá đọc nó từ chính lượt gõ đó.
    dan = sum(len(m.group(0)) for m in _KHOI_DAN.finditer(prompt or ""))
    if dan:
        trich += f" [+ khối dán {dan} ký tự kèm theo]"
    return {"loai": loai, "trich": trich, "pii": nghi_pii(van)}


def ma_moi(trich: str, luc: datetime) -> str:
    bam = hashlib.sha1(" ".join(trich.lower().split()).encode("utf-8")).hexdigest()[:4]
    return f"LD-{luc:%Y%m%d-%H%M}-{bam}"


def thu_muc_bo_nho(chi_dinh: str | None = None) -> Path | None:
    """Thư mục memory/; dưới pytest mà không chỉ rõ EBM_MEMORY_DIR ⇒ None (không bao giờ ghi vào sổ THẬT khi chạy test)."""
    if chi_dinh is None and os.environ.get("PYTEST_CURRENT_TEST") and not os.environ.get("EBM_MEMORY_DIR"):
        return None
    return _cmbn.tim_thu_muc(chi_dinh)


def doc_so(thu_muc: Path) -> list[dict]:
    tep = thu_muc / TEN_SO
    if not tep.is_file():
        return []
    ra = []
    for dong in tep.read_text(encoding="utf-8").splitlines():
        m = _MUC.match(dong)
        if m:
            ra.append(m.groupdict())
    return ra


def ghi_so(thu_muc: Path, muc: dict, phien: str, luc: datetime | None = None) -> tuple[str, bool]:
    """Nối một mục `[ ]` vào sổ. Trả (mã, mới?) — câu đã có trong sổ (mọi trạng thái) ⇒ trả mã cũ, không nối thêm."""
    luc = luc or datetime.now()
    for cu in doc_so(thu_muc):
        if cu["trich"] == muc["trich"]:
            return cu["ma"], False
    ma = ma_moi(muc["trich"], luc)
    tep = thu_muc / TEN_SO
    dong = f"- [ ] {ma} · {luc:%d/%m/%Y %H:%M} · phiên {(phien or '?')[:8]} · {muc['loai']} — «{muc['trich']}»\n"
    moi = not tep.is_file()
    # Một lần ghi «a» cho mỗi mục (đủ nhỏ để không xen kẽ giữa hai phiên); tệp mới thì ghi kèm phần đầu.
    with open(tep, "a", encoding="utf-8", newline="\n") as f:
        f.write((DAU_SO if moi else "") + dong)
    return ma, True


def doi_trang_thai(thu_muc: Path, ma: str, tt: str, ghi_chu: str, hom_nay: datetime | None = None) -> bool:
    """Đánh dấu một mục `[x]` (đã chuẩn hoá) hoặc `[-]` (bỏ). Ghi nguyên tử qua tệp tạm."""
    tep = thu_muc / TEN_SO
    if not tep.is_file():
        return False
    ngay = f"{(hom_nay or datetime.now()):%d/%m/%Y}"
    dong_moi, thay = [], False
    for dong in tep.read_text(encoding="utf-8").splitlines():
        m = _MUC.match(dong)
        if m and m["ma"] == ma and not thay:
            duoi = f" → {ghi_chu} ({ngay})" if tt == "x" else f" ✗ {ghi_chu} ({ngay})"
            # Giữ nguyên phần «- [?] » … «trích» (6 ký tự đầu là ô trạng thái), thay đuôi cũ bằng đuôi mới.
            dong = f"- [{tt}] " + dong[6: dong.rfind("»") + 1] + duoi
            thay = True
        dong_moi.append(dong)
    if not thay:
        return False
    tam = tep.with_name(f".{TEN_SO}.tam-{os.getpid()}")
    with open(tam, "w", encoding="utf-8", newline="\n") as f:  # open(newline=) chạy cả Python hệ thống cũ (3.9)
        f.write("\n".join(dong_moi) + "\n")
    os.replace(tam, tep)
    return True


def cho_chuan_hoa(thu_muc: Path, phien: str | None = None) -> list[dict]:
    """Mục `[ ]` (của một phiên nếu chỉ rõ)."""
    return [m for m in doc_so(thu_muc) if m["tt"] == " " and (phien is None or m["phien"] == phien[:8])]


def xu_ly_hook(du_lieu: dict) -> str:
    """Lõi hook UserPromptSubmit: trả additionalContext (chuỗi rỗng = im lặng). Không bao giờ ném lỗi ra ngoài."""
    if os.environ.get("EBM_KHONG_TU_GHI_NHO") == "1" or not isinstance(du_lieu, dict):
        return ""
    muc = bat(du_lieu.get("prompt", ""))
    if muc is None:
        return ""
    if muc["pii"]:
        return ("📝 TỰ GHI NHỚ: câu có dạng lời dặn/quyết định nhưng kèm chi tiết CA CỤ THỂ hoặc mẫu giống PII ⇒ KHÔNG chép "
                "nguyên văn vào bộ nhớ. Nếu đó là luật chung, tự ghi memory bằng lời KHÁI QUÁT, không kèm chi tiết người bệnh.")
    thu_muc = thu_muc_bo_nho()
    if thu_muc is None:
        return (f"📝 TỰ GHI NHỚ: câu có {muc['loai']} của bác sĩ nhưng máy này không thấy thư mục bộ nhớ (⚪) ⇒ chưa chép "
                "được vào sổ; làm theo trong phiên và ghi bộ nhớ khi có.")
    ma, _moi = ghi_so(thu_muc, muc, str(du_lieu.get("session_id") or ""))
    return (f"📝 TỰ GHI NHỚ ({ma}): câu này có {muc['loai']} của bác sĩ — hook đã chép NGUYÊN VĂN vào sổ bộ nhớ `{TEN_SO}`. "
            "Lượt này: làm theo; chuẩn hoá thành tệp memory feedback/project + 1 dòng MEMORY.md (luật cũ mâu thuẫn ⇒ sửa tệp "
            "cũ, không thêm bản thứ hai; lời dặn chạm ranh giới thẩm quyền CLAUDE.md §0.5 ⇒ ghi kèm ràng buộc, không ghi "
            f"thành lệnh vượt luật), rồi `python3 tools/bat_loi_dan_bac_si.py --xong {ma} --tep <tệp.md>`; không phải lời "
            f"dặn ⇒ `--bo {ma} --ly-do \"…\"`. Hook Stop nhắc một lần nếu còn mục chưa xử lý.")


def dong_tom_tat(thu_muc: Path | None) -> str | None:
    """Mẩu cho dòng 🧠 của hòm việc: số mục `[ ]` của MỌI phiên + câu mới nhất. Không có ⇒ None."""
    if thu_muc is None:
        return None
    cho = cho_chuan_hoa(thu_muc)
    if not cho:
        return None
    moi = cho[-1]["trich"]
    moi = moi if len(moi) <= 70 else moi[:69] + "…"
    return (f"📝 {len(cho)} lời dặn tự bắt CHƯA chuẩn hoá (mới nhất: «{moi}») — "
            "python3 tools/bat_loi_dan_bac_si.py --liet-ke")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sổ lời dặn bác sĩ tự bắt — liệt kê / đánh dấu đã chuẩn hoá / bỏ")
    ap.add_argument("--thu-muc", help="thư mục memory/ (mặc định: EBM_MEMORY_DIR hoặc bộ nhớ cây chính)")
    nhom = ap.add_mutually_exclusive_group()
    nhom.add_argument("--liet-ke", action="store_true", help="liệt kê mục chưa chuẩn hoá (mặc định)")
    nhom.add_argument("--xong", metavar="MA", help="đánh dấu mục đã chuẩn hoá thành tệp memory (kèm --tep)")
    nhom.add_argument("--bo", metavar="MA", help="đánh dấu không phải lời dặn (kèm --ly-do)")
    ap.add_argument("--tep", help="tệp memory đã chứa lời dặn (với --xong)")
    ap.add_argument("--ly-do", help="lý do bỏ (với --bo)")
    ap.add_argument("--tat-ca", action="store_true", help="liệt kê cả mục đã xử lý")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    thu_muc = _cmbn.tim_thu_muc(a.thu_muc)
    if thu_muc is None:
        print("⚪ không tìm thấy thư mục bộ nhớ (đặt --thu-muc hoặc EBM_MEMORY_DIR) — KHÔNG phải «không có lời dặn».")
        return 2
    if a.xong or a.bo:
        ma = a.xong or a.bo
        ghi_chu = (a.tep or "").strip() if a.xong else (a.ly_do or "").strip()
        if not ghi_chu:
            ap.error("--xong cần --tep <tệp.md>; --bo cần --ly-do \"…\"")
        if a.xong and not (thu_muc / ghi_chu).is_file():
            print(f"❌ không thấy tệp memory {ghi_chu} trong {thu_muc.as_posix()} — ghi tệp trước rồi mới đánh dấu.")
            return 1
        if not doi_trang_thai(thu_muc, ma, "x" if a.xong else "-", ghi_chu):
            print(f"❌ không thấy mục {ma} trong {TEN_SO}.")
            return 1
        print(f"✅ {ma} → {'đã chuẩn hoá: ' + ghi_chu if a.xong else 'bỏ: ' + ghi_chu}")
        return 0
    ds = doc_so(thu_muc) if a.tat_ca else cho_chuan_hoa(thu_muc)
    if a.json:
        print(json.dumps(ds, ensure_ascii=False, indent=1))
        return 0
    if not ds:
        print(f"🟢 không còn lời dặn chưa chuẩn hoá ({TEN_SO}).")
        return 0
    for m in ds:
        print(f"[{m['tt']}] {m['ma']} · {m['luc']} · phiên {m['phien']} · {m['loai']} — «{m['trich']}»{m['duoi']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
