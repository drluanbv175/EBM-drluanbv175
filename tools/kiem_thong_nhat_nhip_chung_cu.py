#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KIỂM CÁC TÁC VỤ CHỨNG CỨ CÓ THỐNG NHẤT VỚI NHAU KHÔNG (23/12/2026, BH199).

Vì sao có. Bác sĩ 23/12/2026: «Các tác vụ tuần và các tác vụ liên quan về cập nhật chứng cứ luôn phải thống nhất với tác vụ tháng». Trước đó
mỗi SKILL tự nói phạm vi và lệnh của mình: tác vụ tháng có bước ba nơi mà tác vụ tuần không có, và không phép kiểm nào thấy.

Nguồn chuẩn là `sync/scheduled-tasks/CHUAN-CHUNG-CHUNG-CU.md`. Công cụ đọc CHÍNH hai bảng trong tệp đó (mục 2 chủ việc, mục 4 số dùng chung), không
chép lại nội dung, rồi đối chiếu với `sync/quyen-lich-nen.json`, ba SKILL và hằng số trong mã:
  1. lệnh trong bảng được khai và được viết ở ĐÚNG các tác vụ ghi trong dòng đó, không thiếu và không thừa;
  2. lệnh từ hai tác vụ trở lên cùng gõ mà chưa có dòng trong bảng là việc chưa có chủ;
  3. cả ba SKILL dẫn tới tệp chuẩn;
  4. số trong bảng khớp hằng số trong mã và khớp số viết trong SKILL;
  5. mục 1b: mỗi tác vụ có phần chẩn đoán hình ảnh, và SKILL của nó có đúng chữ ghi trong bảng (26/12/2026, BH213).
Chỉ đọc. Mã thoát: 0 thống nhất · 1 có chỗ lệch · 2 không đo được (thiếu tệp hoặc bảng không đọc được). Cần bác sĩ kiểm chứng.

Dùng: python3 tools/kiem_thong_nhat_nhip_chung_cu.py [--goc <thư mục repo>]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
CHUAN = "sync/scheduled-tasks/CHUAN-CHUNG-CHUNG-CU.md"
TUAN, THANG = "goi-duyet-tuan-ebm", "cap-nhat-thang-ebm"
TAC_VU = (TUAN, THANG, "kiem-rut-bai-kho-thang")
MOI_TAC_VU = "mọi tác vụ"
# Số viết trong SKILL: (tác vụ, mẫu, tên dòng ở mục 4). Mẫu không khớp chỗ nào ⇒ cũng là lệch: SKILL đã đổi cách nói mà phép kiểm chưa theo.
SO_TRONG_SKILL = (
    (THANG, r"lượt quét đạt\s+trong\s+(\d+)\s+ngày", "Cửa sổ «đã quét» (ngày)"),
    (THANG, r"còn QUÁ (\d+) chủ đề", "Trần quét bù mỗi lượt tháng (chủ đề)"),
    (THANG, r"--quet --toi-da (\d+)", "Trần quét bù mỗi lượt tháng (chủ đề)"),
    (THANG, r"≤\s*(\d+) thẻ", "Trần thẻ mỗi gói"),
    (TUAN, r"TỐI ĐA (\d+) thẻ", "Trần thẻ mỗi gói"),
)


class KhongDoDuoc(Exception):
    """Thiếu tệp hoặc bảng không đọc được: không kết luận được là thống nhất hay lệch."""


def bang(van: str, muc: str) -> list[list[str]]:
    """Các hàng (đã bỏ hàng tiêu đề) của bảng đầu tiên trong mục `## <muc>…`."""
    m = re.search(r"^## %s.*?$(.*?)(?=^## |\Z)" % re.escape(muc), van, re.M | re.S)
    hang = [[o.strip() for o in d.strip().strip("|").split("|")] for d in (m.group(1) if m else "").splitlines() if d.startswith("|")]
    if len(hang) < 3:
        raise KhongDoDuoc("mục %s của tệp chuẩn không có bảng" % muc)
    return hang[2:]


def _mau(lenh: str) -> re.Pattern:
    """Lệnh trong bảng → mẫu tìm trong SKILL: «*» khớp chỗ điền, mọi khoảng trắng khớp cả chỗ xuống dòng."""
    return re.compile(r"`" + r"\s+".join(re.escape(x).replace(r"\*", r"[^`]+?") for x in lenh.split()) + r"`")


def kiem(goc: Path) -> list[str]:
    try:
        chuan = (goc / CHUAN).read_text(encoding="utf-8")
        quyen = json.loads((goc / "sync" / "quyen-lich-nen.json").read_text(encoding="utf-8"))["tac_vu"]
        skill = {t: (goc / "sync" / "scheduled-tasks" / t / "SKILL.md").read_text(encoding="utf-8") for t in TAC_VU}
        lenh_khai = {t: list(quyen[t]["lenh"]) for t in TAC_VU}
    except (OSError, ValueError, KeyError) as e:
        raise KhongDoDuoc("%s: %s" % (type(e).__name__, e)) from e
    lech: list[str] = []

    trong_bang: set[str] = set()
    for hang in bang(chuan, "2."):
        if len(hang) != 4:
            raise KhongDoDuoc("hàng không đủ bốn cột ở mục 2: %s" % " | ".join(hang))
        viec, lenh, chu, cung = hang[0], hang[1].strip("`"), hang[2], [x.strip() for x in hang[3].split(",") if x.strip()]
        trong_bang.add(lenh)
        la = [x for x in cung + ([] if chu == MOI_TAC_VU else [chu]) if x not in TAC_VU]
        if la:
            lech.append("«%s»: tên tác vụ lạ trong bảng: %s" % (viec, ", ".join(la)))
        nen = set(cung) | ({chu} if chu != MOI_TAC_VU else set())
        for t in TAC_VU:
            khai, viet = lenh in lenh_khai[t], bool(_mau(lenh).search(skill[t]))
            if t in nen and not khai:
                lech.append("«%s»: %s phải gõ `%s` nhưng chưa khai quyền" % (viec, t, lenh))
            if t in nen and not viet:
                lech.append("«%s»: %s phải gõ `%s` nhưng SKILL không có lệnh đó" % (viec, t, lenh))
            if t not in nen and khai:
                lech.append("«%s»: %s gõ `%s` mà bảng chủ việc không ghi" % (viec, t, lenh))
    for lenh in sorted({x for t in TAC_VU for x in lenh_khai[t]} - trong_bang):
        o = [t for t in TAC_VU if lenh in lenh_khai[t]]
        if len(o) > 1:
            lech.append("việc chưa có chủ: `%s` được gõ ở %s mà bảng không có dòng nào" % (lenh, ", ".join(o)))

    lech += ["%s không dẫn tới %s" % (t, CHUAN) for t in TAC_VU if CHUAN not in skill[t]]

    # Bác sĩ 26/12/2026 hỏi thẳng tác vụ nào đã có hình ảnh; bảng mục 1b là câu trả lời, nên một tác vụ vắng trong bảng cũng là lệch.
    co_hinh: set[str] = set()
    for hang in bang(chuan, "1b."):
        if len(hang) != 3:
            raise KhongDoDuoc("hàng không đủ ba cột ở mục 1b: %s" % " | ".join(hang))
        t, chu = hang[0], hang[2].strip("«»")
        co_hinh.add(t)
        if t not in TAC_VU:
            lech.append("hình ảnh: tên tác vụ lạ ở mục 1b: %s" % t)
        elif not chu or chu not in skill[t]:
            lech.append("hình ảnh: SKILL %s không có «%s» như mục 1b ghi" % (t, chu))
    lech += ["hình ảnh: mục 1b không nói %s làm gì với chẩn đoán hình ảnh" % t for t in TAC_VU if t not in co_hinh]

    so: dict[str, int] = {}
    for hang in bang(chuan, "4."):
        try:
            so[hang[0]] = int(hang[1])
        except (IndexError, ValueError) as e:
            raise KhongDoDuoc("hàng số không đọc được ở mục 4: %s" % " | ".join(hang)) from e
        m = re.fullmatch(r"`([^`]+\.py)` · `(\w+)`", hang[2] if len(hang) > 2 else "")
        if not m:
            continue
        try:
            that = re.search(r"^%s\s*=\s*(\d+)" % m.group(2), (goc / m.group(1)).read_text(encoding="utf-8"), re.M)
        except OSError as e:
            raise KhongDoDuoc("không đọc được %s" % m.group(1)) from e
        if not that or int(that.group(1)) != so[hang[0]]:
            lech.append("số «%s» ở tệp chuẩn là %d, trong mã là %s" % (hang[0], so[hang[0]], that.group(1) if that else "không thấy hằng " + m.group(2)))
    for t, mau, ten in SO_TRONG_SKILL:
        thay = {int(x) for x in re.findall(mau, skill[t])}
        if ten not in so:
            lech.append("tệp chuẩn thiếu số «%s»" % ten)
        elif thay != {so[ten]}:
            lech.append("số «%s» là %d, SKILL %s viết %s" % (ten, so[ten], t, sorted(thay) or "không thấy"))
    return lech


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kiểm ba tác vụ chứng cứ theo cùng một chuẩn (chỉ đọc)")
    ap.add_argument("--goc", help="gốc repo (mặc định: repo này)")
    a = ap.parse_args(argv)
    try:
        lech = kiem(Path(a.goc).expanduser() if a.goc else REPO)
    except KhongDoDuoc as e:
        print("⚪ KHÔNG ĐO ĐƯỢC các tác vụ chứng cứ có thống nhất không: %s" % e)
        return 2
    if lech:
        print("🔴 CÁC TÁC VỤ CHỨNG CỨ LỆCH NHAU: %d chỗ" % len(lech))
        for x in lech:
            print("  - " + x)
        return 1
    print("🟢 Ba tác vụ chứng cứ (tuần, tháng, rút bài) theo cùng một chuẩn: %s" % CHUAN)
    return 0


if __name__ == "__main__":
    sys.exit(main())
