#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CHẤM CÔNG CỤ TRA ĐIỂM KHÁM TRÊN SỔ THẬT — hai bộ câu, một ảnh chụp cho hòm việc (23/12/2026).

Vì sao có tệp này. Bộ vàng 80 câu chỉ chạy được trên máy có sổ (`EBM_MASTER/EBM_MASTER.json` nằm ngoài git); CI không có sổ nên tự bỏ qua. Ngày
23/12/2026 bộ vàng trên sổ thật đang ĐỎ một câu mà không nơi nào báo. Và bộ vàng chỉ hỏi «trong ba thẻ có thẻ nào liên quan không», nên
79/80 câu đạt trong khi thẻ ĐỨNG ĐẦU chỉ đúng 25/50 câu thường gặp.

Hai bộ câu:
  • bộ vàng `quality/eval/tra-diem-kham/bo-vang.json` — bác sĩ đã duyệt; mọi thẻ hiện ra phải đúng bệnh.
  • bộ thẻ đầu `quality/eval/tra-diem-kham/thu-the-dau.json` — máy soạn, CHƯA qua bác sĩ; chấm THẺ ĐẦU, chia bốn kết cục: đúng ngay · sổ không có
    và máy nói rõ · sổ có mà máy nói chưa có · sai mà không nói. Kết cục cuối là loại nguy hiểm.

Phép chấm so mẫu chữ (tên dashboard + tiêu đề thẻ) nên có thể chấm đúng oan; nó canh SỰ TỤT của công cụ, không thay việc đọc thẻ.

Dùng:  python3 tools/cham_tra_diem_kham.py [-v]      # đo và in (~1 phút, chỉ đọc)
       … --ghi         # đo rồi ghi ảnh chụp state/cham-tra-diem-kham.json (ngoài git)
       … --kiem        # 0 = ảnh chụp khớp sổ và mã hiện tại, hoặc máy không có sổ (không có gì để chấm lại; hòm việc nói ⚪) · 1 = cũ hoặc chưa có
       … --phong-nen   # phóng --ghi ở nền
Mã thoát khi đo: 0 đạt mốc · 1 tụt dưới mốc · 3 không đo được (máy không có sổ: «chưa đo», không phải «đạt»).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
GOC = TOOLS.parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
BO_VANG = GOC / "quality" / "eval" / "tra-diem-kham" / "bo-vang.json"
BO_THE_DAU = GOC / "quality" / "eval" / "tra-diem-kham" / "thu-the-dau.json"
ANH = "cham-tra-diem-kham.json"
SCHEMA = "ebm.cham_tra_diem_kham/1"
KET_CUC = ("dung", "noi_ro_khong_co", "co_ma_noi_chua_co", "sai_im_lang")
TEN_KET_CUC = {"dung": "đúng ngay thẻ đầu", "noi_ro_khong_co": "sổ không có, máy nói rõ", "co_ma_noi_chua_co": "sổ có mà máy nói chưa có",
               "sai_im_lang": "sai mà không nói"}
NOI_DUNG = 0.05         # số câu đúng được phép thấp hơn mốc 5 điểm phần trăm (sổ đổi thì vài câu đổi chỗ)
NOI_SAI = 0.01          # số câu sai mà không nói được phép cao hơn mốc 1 điểm phần trăm
_MA = ("tra_diem_kham.py", "y_dinh_diem_kham.py", "cham_tra_diem_kham.py")


def van_ban_the(c: dict) -> str:
    """Tiêu đề thẻ + bệnh đứng đầu tên dashboard, viết tắt đưa về chữ đủ, gấp dấu — nơi từ khoá của bộ vàng phải có mặt.

    «HFrEF» là suy tim, «OSA» là ngưng thở khi ngủ: so chữ trần thì thẻ đúng bị chấm lạc đề (đo 23/12/2026: 10/80 câu). Khuyến cáo của thẻ
    KHÔNG được tính: phép kiểm trên cả khuyến cáo cho mọi thẻ «đúng» kể cả thẻ lạc đề (phản biện 21/09)."""
    import tra_diem_kham as t
    import y_dinh_diem_kham as yd
    src = c.get("source") if isinstance(c.get("source"), dict) else {}
    return " ".join(t._tach(yd._thay_viet("%s %s %s" % (c.get("topic") or "", c.get("pico_question") or "", yd._benh_dau_ten(str(src.get("title") or ""))))))


def loi_vang(cau: dict, ket: list[dict]) -> list[str]:
    """Các lỗi của một câu bộ vàng; rỗng = đạt."""
    import tra_diem_kham as t
    k, q = cau["ky_vong"], cau["q"]
    if k == "chua_giam_sat":
        return ["«%s» phải CHƯA GIÁM SÁT nhưng ra %s" % (q, [str(x["topic"])[:50] for x in ket])] if ket else []
    if k == "trung":
        if not ket:
            return ["«%s» phải ra thẻ nhưng ra rỗng" % q]
        return ["«%s» ra thẻ LẠC ĐỀ: %s" % (q, str(x["topic"])[:70]) for x in ket
                if not any(" %s " % kw in " %s " % van_ban_the(x) for kw in cau["the_phai_chua_mot_trong"])]
    # Tiêu đề viết NGUYÊN cụm được hỏi thì không lạc đề, dù có nhắc cụm bị cấm: «Trước khi điều trị viêm gan C: thử viêm gan B, HIV…» là thẻ về viêm gan C.
    # Nhãn của bác sĩ giữ nguyên; thẻ chỉ nói về viêm gan B vẫn bị bắt.
    hoi = " %s " % " ".join(t._tach(q))
    return ["«%s» ra thẻ CẤM «%s»: %s" % (q, cam, str(x["topic"])[:70]) for x in ket for cam in cau["cam_tra_the_chua"]
            for td in [" %s " % " ".join(t._tach(str(x.get("topic", ""))))] if " %s " % cam in td and hoi not in td]


def _thoa(c: dict, cau: dict) -> bool:
    src = c.get("source") if isinstance(c.get("source"), dict) else {}
    chu = re.sub(r"\s+", " ", "%s %s" % (c.get("topic"), c.get("recommendation")))
    # «vắc-xin» và «vắc xin» là hai lối viết của một chữ: nhãn viết lối nào cũng nhận thẻ viết lối kia.
    cach = (chu, re.sub(r"(?i)\bvắc-xin\b", "vắc xin", chu), re.sub(r"(?i)\bvắc xin\b", "vắc-xin", chu))
    return bool(re.search(cau["dashboard"], str(src.get("title"))) and any(re.search(cau["the"], x) for x in cach))


def ket_cuc(cau: dict, ket: list[dict], cards: list[dict]) -> str:
    """Một trong `KET_CUC` cho THẺ ĐẦU của câu."""
    if ket and ket[0].get("_dung_y", True) and _thoa(ket[0], cau):
        return "dung"
    if not ket or not ket[0].get("_dung_y", True) or not ket[0].get("_chu_de_rieng", True):
        return "co_ma_noi_chua_co" if any(_thoa(c, cau) for c in cards) else "noi_ro_khong_co"
    return "sai_im_lang"


def _van_tay(goc: Path = GOC) -> str:
    h = hashlib.sha256()
    for p in (goc / "EBM_MASTER" / "EBM_MASTER.json", *(goc / "tools" / x for x in _MA), *(goc / "quality" / "eval" / "tra-diem-kham" / x for x in (BO_VANG.name, BO_THE_DAU.name))):
        h.update(p.read_bytes() if p.is_file() else b"-")
    return h.hexdigest()[:20]


def do(cards: list[dict], vang: dict, the_dau: dict) -> dict:
    """Chấm hai bộ câu trên `cards`. Thuần: không đọc/ghi tệp."""
    import tra_diem_kham as t
    loi = [e for c in vang["cau_hoi"] for e in [loi_vang(c, t.tra_chi_tiet(c["q"], cards)[0])] if e]
    dem = dict.fromkeys(KET_CUC, 0)
    chua: list[dict] = []
    for c in the_dau["cau_hoi"]:
        ket = t.tra_chi_tiet(c["q"], cards)[0]
        kc = ket_cuc(c, ket, cards)
        dem[kc] += 1
        if kc in ("sai_im_lang", "co_ma_noi_chua_co"):
            chua.append({"q": c["q"], "ket_cuc": kc, "the_dau": str(ket[0]["topic"])[:110] if ket else ""})
    chua_duyet = [c["q"] for c in vang["cau_hoi"] if c.get("bac_si_duyet") is not True]
    return {"so_the": len(cards),
            "vang": {"tong": len(vang["cau_hoi"]), "dat": len(vang["cau_hoi"]) - len(loi), "loi": [e[0] for e in loi], "chua_duyet": chua_duyet},
            "the_dau": {"tong": len(the_dau["cau_hoi"]), **dem, "cau_chua_dat": chua}}


def tut(kq: dict, the_dau: dict) -> list[str]:
    """Vì sao kết quả dưới mốc; rỗng = đạt mốc."""
    ra = []
    v, d, m = kq["vang"], kq["the_dau"], the_dau.get("moc") or {}
    if v["dat"] < v["tong"]:
        ra.append("bộ vàng còn %d/%d câu đạt" % (v["dat"], v["tong"]))
    tong = max(1, d["tong"])
    if m and d["sai_im_lang"] / tong > m["sai_im_lang"] / max(1, m["tong"]) + NOI_SAI:
        ra.append("%d/%d câu ra thẻ đầu sai mà không nói (mốc %d/%d)" % (d["sai_im_lang"], d["tong"], m["sai_im_lang"], m["tong"]))
    if m and d["dung"] / tong < m["dung"] / max(1, m["tong"]) - NOI_DUNG:
        ra.append("thẻ đầu chỉ đúng %d/%d câu (mốc %d/%d)" % (d["dung"], d["tong"], m["dung"], m["tong"]))
    return ra


def doc_anh(state: Path) -> dict | None:
    try:
        d = json.loads((state / ANH).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get("schema") == SCHEMA else None


def phong_nen(goc: Path = GOC) -> bool:
    """Phóng `--ghi` ở nền. Không phóng dưới pytest."""
    if os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("EBM_KHONG_PHONG_NEN"):
        return False
    kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": str(goc)}
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen([sys.executable, "-B", str(goc / "tools" / Path(__file__).name), "--ghi"], **kw)
        return True
    except OSError:
        return False


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Chấm công cụ tra điểm khám trên sổ thật")
    ap.add_argument("-v", "--chi-tiet", action="store_true", help="in từng câu chưa đạt")
    ap.add_argument("--ghi", action="store_true", help="ghi ảnh chụp cho hòm việc")
    ap.add_argument("--kiem", action="store_true", help="ảnh chụp còn khớp sổ và mã không")
    ap.add_argument("--phong-nen", action="store_true", help="phóng lượt đo ở nền")
    a = ap.parse_args(argv)
    so, state = GOC / "EBM_MASTER" / "EBM_MASTER.json", GOC / "state"
    if not so.is_file():
        print("⚪ CHƯA ĐO ĐƯỢC: máy này không có sổ EBM_MASTER/EBM_MASTER.json (ngoài git) — không phải ĐẠT.")
        return 0 if a.kiem or a.phong_nen else 3
    if a.kiem:
        anh = doc_anh(state)
        khop = bool(anh) and anh.get("van_tay") == _van_tay()
        print("🟢 Ảnh chụp khớp sổ và mã hiện tại." if khop else "🟠 Ảnh chụp đã cũ hoặc chưa có — chạy lại với --ghi.")
        return 0 if khop else 1
    if a.phong_nen:
        print("▶ Đã phóng lượt chấm ở nền." if phong_nen() else "⚪ Không phóng được lượt nền.")
        return 0
    if a.ghi and hasattr(os, "nice"):
        os.nice(10)
    import tra_diem_kham as t
    vt = _van_tay()
    vang, the_dau = (json.loads(p.read_text(encoding="utf-8")) for p in (BO_VANG, BO_THE_DAU))
    kq = do(t.the_da_duyet(json.loads(so.read_text(encoding="utf-8"))), vang, the_dau)
    ly_do = tut(kq, the_dau)
    v, d = kq["vang"], kq["the_dau"]
    print("Sổ có %d thẻ đã duyệt." % kq["so_the"])
    print("Bộ vàng: %d/%d câu đạt (bác sĩ đã duyệt nhãn của %d câu)." % (v["dat"], v["tong"], v["tong"] - len(v["chua_duyet"])))
    if v["chua_duyet"]:
        print("  Nhãn chờ bác sĩ duyệt: " + " · ".join(v["chua_duyet"]))
    print("Thẻ đầu (%d câu máy soạn, chưa qua bác sĩ): %s." % (d["tong"], " · ".join("%s %d" % (TEN_KET_CUC[k], d[k]) for k in KET_CUC)))
    if a.chi_tiet:
        for e in v["loi"]:
            print("  ✗", e)
        for c in d["cau_chua_dat"]:
            print("  %s %s — thẻ đầu: %s" % ("✗" if c["ket_cuc"] == "sai_im_lang" else "△", c["q"], c["the_dau"] or "không có"))
    print("🟠 DƯỚI MỐC: " + "; ".join(ly_do) if ly_do else "🟢 Đạt mốc.")
    if a.ghi:
        state.mkdir(exist_ok=True)
        tam = state / (ANH + ".tmp%d" % os.getpid())
        tam.write_text(json.dumps({"schema": SCHEMA, "do_luc": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "van_tay": vt, "duoi_moc": ly_do, **kq},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tam, state / ANH)
    return 1 if ly_do else 0


if __name__ == "__main__":
    raise SystemExit(main())
