#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt CHỮ VIẾT TẮT NHIỀU NGHĨA: mở chữ viết tắt mà sai nghĩa, mở dở hoặc lặp cụm thì bảng không được xuất (BH198, 23/12/2026).

VÌ SAO CÓ. Chiều 23/12/2026 một lượt thay hàng loạt mở 16.383 chữ viết tắt trên 169 bảng để người khám dễ đọc. Phép thay chỉ nhìn CHỮ,
không nhìn câu, nên cùng một chữ mang hai nghĩa thì ra câu sai y khoa mà mọi cổng đều xanh:
  · «XẢY RA NHIỀU HƠN»                          ⇒ «XẢY viêm khớp dạng thấp NHIỀU HƠN»            (RA là phó từ, không phải tên bệnh)
  · «hệ phân loại CGA» của KDIGO (nguyên nhân, mức lọc cầu thận, albumin niệu) ⇒ «đánh giá lão khoa toàn diện», nằm ở mục Áp dụng
  · «HFrEF EF <50%»                             ⇒ «suy tim phân suất tống máu giảm phân suất tống máu <50%»
  · «mức chứng cứ/GoR», «hướng dẫn-strong-rec»  (mở một nửa, nửa còn lại vẫn là mã)
Các câu này đã lan sang hơn mười trang Obsidian trước khi có người đọc thấy.

BA LOẠI LỖI (mã 3, bộ năm KHÔNG xuất), đo trên 190 bảng hiện hành trước khi đặt mức (0 báo nhầm) và trên bản sao lưu còn lỗi (bắt đủ):
  V1 nghĩa không hợp câu   — dạng đầy đủ đứng trong ngữ cảnh của nghĩa KHÁC của cùng chữ viết tắt (bảng DA_NGHIA)
  V2 lặp cụm               — một cụm từ ba tiếng trở lên viết hai lần liền nhau, hoặc «phân suất tống máu … phân suất tống máu»
  V3 mở dở                 — dạng đầy đủ dính liền mã chưa mở bằng dấu gạch chéo, dấu cộng hay gạch nối

Chốt KHÔNG đoán nghĩa đúng và KHÔNG sửa chữ: chỉ nêu chỗ, kèm nghĩa còn lại của chữ viết tắt để người sửa đọc lại nguồn.
Mã thoát: 0 đạt · 3 có lỗi · 2 KHÔNG ĐO ĐƯỢC. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterator

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]

# Mỗi dòng: (chữ viết tắt, biểu thức bắt dạng đầy đủ NẰM SAI ngữ cảnh, nghĩa còn lại cần xét).
# Biểu thức phải neo vào ngữ cảnh của nghĩa KIA; không bao giờ cấm chính dạng đầy đủ (bảng thấp khớp viết nó hàng nghìn lần).
_CAU = r"[^.;\n]"
DA_NGHIA: tuple[tuple[str, str, str], ...] = (
    ("RA", r"(?i)\b(?:xảy|diễn|sinh|thải|suy|nêu|đưa|rút|thoát|trào|bước|bật|vạch) viêm khớp dạng thấp", "phó từ «ra» viết hoa (XẢY RA, ĐƯA RA…)"),
    ("CGA", r"(?i)(?:KDIGO|albumin|mức lọc cầu thận|\be?GFR\b|\bACR\b|(?:hệ|sơ đồ) phân (?:loại|tầng|độ)|phân (?:loại|tầng|độ) bằng hệ|bệnh thận mạn theo)"
            + _CAU + r"{0,60}đánh giá lão khoa toàn diện", "phân loại bệnh thận mạn theo nguyên nhân, mức lọc cầu thận, albumin niệu"),
    ("CGA", r"(?i)đánh giá lão khoa toàn diện" + _CAU + r"{0,40}(?:KDIGO|albumin niệu|mức lọc cầu thận)",
     "phân loại bệnh thận mạn theo nguyên nhân, mức lọc cầu thận, albumin niệu"),
    ("MS", r"(?i)(?:van (?:hai lá|tim)|hẹp van|diện tích van|chênh áp qua van)" + _CAU + r"{0,30}xơ cứng rải rác", "hẹp van hai lá (mitral stenosis)"),
    ("AS", r"(?i)(?:van động mạch chủ|hẹp van|thay van|TAVI|chênh áp qua van)" + _CAU + r"{0,30}viêm cột sống dính khớp",
     "hẹp van động mạch chủ (aortic stenosis)"),
    ("HA", r"(?i)(?:tiêm|chất làm đầy|trọng lượng phân tử)" + _CAU + r"{0,12}(?<!tăng )(?<!hạ )\bhuyết áp (?:nội khớp|vào khớp|trọng lượng phân tử)|"
           r"(?:tiêm|bổ sung) (?:nội khớp )?(?:tăng )?huyết áp vào (?:khớp|gối)", "axit hyaluronic (hyaluronic acid)"),
    ("TCA", r"(?i)(?:bôi|chấm|lột da|sùi mào gà|mụn cóc)" + _CAU + r"{0,30}thuốc chống trầm cảm ba vòng", "axit trichloroacetic"),
    ("ICS", r"(?i)(?:tiểu tiện|tiểu không tự chủ|bàng quang|sàn chậu)" + _CAU + r"{0,40}corticoid hít", "Hội Tiểu tiện Quốc tế (International Continence Society)"),
    ("CI", r"(?i)(?:chống chỉ định|thuốc)" + _CAU + r"{0,12}khoảng tin cậy (?:tuyệt đối|tương đối)|"
           r"khoảng tin cậy (?:tuyệt đối|tương đối) (?:với|khi|ở)", "chống chỉ định (contraindication)"),
)

_DAY_DU = (r"(?:loại khuyến cáo|mức chứng cứ|mức bằng chứng|độ mạnh(?: khuyến cáo)?|khuyến cáo|hướng dẫn|huyết áp|phân suất tống máu|giả dược|"
           r"đái tháo đường|viêm khớp dạng thấp|bệnh thận mạn|thử nghiệm ngẫu nhiên|khoảng tin cậy|bệnh tim mạch|suy yếu|đầu tay)")
_MA = r"(?:GoR|LoE|LOE|COR|CoR|SoR|QoE)"
# Lặp trong ngoặc mà có thêm ý («biến cố tim mạch (biến cố tim mạch nặng HR 0,93)») vẫn đọc được nên KHÔNG tính là lỗi.
RE_LAP = re.compile(r"(?i)\b(\w+(?: \w+){2,9}) (?:\1\b|\(\1\))")
RE_LAP_EF = re.compile(r"(?i)phân suất tống máu (?:giảm nhẹ|giảm|bảo tồn) phân suất tống máu(?= ?[≤≥<>\d(])")
RE_LAP_HAI = re.compile(r"(?i)(?<![\w,])(biến cố|người bệnh|bệnh nhân|khuyến cáo|chứng cứ|điều trị|suy tim|nguy cơ|thử nghiệm|hướng dẫn) \1\b")
RE_MO_DO = re.compile(rf"(?i:{_DAY_DU})[/+]{_MA}\b|\b{_MA}[/+](?i:{_DAY_DU})|(?i:{_DAY_DU})-(?!19\b)[a-z]{{4,}}(?:-[a-z]+)*\b")

# Không soát: danh mục tài liệu và nguyên văn chiến lược tìm (chép nguyên văn tiếng Anh), nhật ký của máy.
BO = ("references", "url", "pmid", "doi", "id", "groups", "searchStrategy", "searchSources", "recordCounts", "nhatKyBienSoan",
      "decision", "gradeLevel", "verificationTool")


def di(o: Any, duong: str = "") -> Iterator[tuple[str, str]]:
    """Mọi chuỗi chữ người đọc thấy, kèm đường dẫn dấu chấm."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in BO:
                yield from di(v, f"{duong}.{k}".lstrip("."))
    elif isinstance(o, list):
        for v in o:
            yield from di(v, duong)
    elif isinstance(o, str):
        yield duong, o


def soi(s: str) -> list[tuple[str, str, str]]:
    """(mã lỗi, đoạn chữ, gợi ý) cho một chuỗi. Hàm thuần, không đọc tệp."""
    ra: list[tuple[str, str, str]] = []

    def them(ma: str, m: re.Match, goi_y: str) -> None:
        ra.append((ma, s[max(0, m.start() - 35):m.end() + 35].replace("\n", " ").strip(), goi_y))

    for chu, mau, kia in DA_NGHIA:
        for m in re.finditer(mau, s):
            them("V1", m, f"chữ «{chu}» còn nghĩa {kia}: đọc lại câu gốc")
    for r in (RE_LAP, RE_LAP_EF, RE_LAP_HAI):
        for m in r.finditer(s):
            if not (r is RE_LAP and re.search(r"\d", m[1])):       # «10 mg 10 mg» là liều lặp có chủ ý
                them("V2", m, "cụm từ viết hai lần liền nhau: bỏ một lần, giữ con số")
    for m in RE_MO_DO.finditer(s):
        them("V3", m, "mở dở một nửa: viết trọn cả hai vế bằng tiếng Việt")
    return ra


def kiem(data: dict) -> list[tuple[str, str, str, str, str]]:
    """(mã lỗi, mã mục hoặc «chung», tên ô, đoạn chữ, gợi ý) cho cả bảng; mỗi ô chỉ nêu một lần cho mỗi loại và đoạn."""
    ra: list[tuple[str, str, str, str, str]] = []
    nguon = [(str(it.get("id") or "?"), it) for it in data.get("items") or [] if isinstance(it, dict)]
    nguon.append(("chung", {k: v for k, v in data.items() if k != "items"}))
    for muc, o in nguon:
        for d, s in di(o):
            for ma, doan, goi_y in soi(s):
                dong = (ma, muc, d, doan, goi_y)
                if dong not in ra:
                    ra.append(dong)
    return ra


def _doc(p: Path) -> dict:
    """Khối DATA của một dashboard, đọc bằng đúng bộ đọc của dây chuyền bộ năm."""
    sp = importlib.util.spec_from_file_location("_vt_ban_doc", REPO / "tools" / "build_ban_doc_chung_cu.py")
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod.extract_data(p.read_text(encoding="utf-8"))


def _ban_hien_hanh(thu_muc: Path) -> list[Path]:
    """Bản mới nhất của từng chủ đề (tên kết thúc bằng tám chữ số ngày)."""
    moi: dict[str, tuple[str, Path]] = {}
    for p in thu_muc.glob("WebDashboard_*.html"):
        m = re.match(r"(.+)_(\d{8})$", p.stem)
        goc, ngay = (m[1], m[2]) if m else (p.stem, "")
        if goc not in moi or ngay > moi[goc][0]:
            moi[goc] = (ngay, p)
    return sorted(p for _, p in moi.values())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chốt chữ viết tắt nhiều nghĩa trên dashboard chứng cứ (chỉ đọc).")
    ap.add_argument("dashboard", nargs="*", type=Path)
    ap.add_argument("--tat-ca", type=Path, metavar="THU_MUC", help="soát mọi bản hiện hành trong thư mục")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    ds = list(a.dashboard) + (_ban_hien_hanh(a.tat_ca) if a.tat_ca else [])
    if not ds:
        print("⚪ KHÔNG ĐO ĐƯỢC: không có bảng nào để soát")
        return 2
    kq: dict[str, Any] = {}
    hong = []
    for p in ds:
        try:
            kq[p.name] = kiem(_doc(p))
        except (Exception, SystemExit) as e:  # noqa: BLE001 — bộ đọc dùng sys.exit khi khối DATA hỏng
            hong.append((p.name, str(e)[:160]))
    if a.json:
        print(json.dumps({"loi": kq, "khong_doc_duoc": hong}, ensure_ascii=False, indent=1))
    else:
        for ten, loi in kq.items():
            if loi:
                print(f"🔴 {ten}: {len(loi)} chỗ")
                for ma, muc, d, doan, goi_y in loi:
                    print(f"   {ma} {muc} · {d}: …{doan}…\n      → {goi_y}")
        for ten, vi in hong:
            print(f"⚪ {ten}: KHÔNG ĐO ĐƯỢC ({vi})")
    tong = sum(map(len, kq.values()))
    if not a.json:
        print(f"Tổng: {len(kq)} bảng đã soát · {tong} chỗ mở chữ viết tắt sai · {len(hong)} bảng không đọc được")
    return 3 if tong else (2 if hong else 0)


if __name__ == "__main__":
    sys.exit(main())
