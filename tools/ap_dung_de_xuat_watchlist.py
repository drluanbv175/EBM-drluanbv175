#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ÁP DỤNG ĐỀ XUẤT WATCHLIST — chép tầng truy vấn `queries` đã được bác sĩ DUYỆT vào watchlist.json (EV-02, 02/10/2026).

Máy chỉ ĐỀ XUẤT (`EBM-Dashboards/watchlist.de-xuat.json`, soạn khi `tools/kiem_san_luong_giam_sat.py` báo chủ đề «mù»);
việc chép vào watchlist thật là quyết định của bác sĩ vì truy vấn là phán đoán y khoa. Công cụ này chỉ làm phần máy móc,
an toàn, đảo ngược được:

    python3 tools/ap_dung_de_xuat_watchlist.py                    # CHẠY KHÔ (mặc định): kiểm hợp lệ + hiện thay đổi, không ghi gì
    python3 tools/ap_dung_de_xuat_watchlist.py --ap-dung          # ghi: sao lưu watchlist.json.bak-<giờ> rồi chép
    python3 tools/ap_dung_de_xuat_watchlist.py --chu-de gout      # chỉ chủ đề có tên chứa chuỗi này

BẢO ĐẢM (đều có test):
  • CHỈ thay `queries` của chủ đề đã có trong watchlist (khớp TÊN CHÍNH XÁC); `topic`, `query` cũ, `truy_van_du_phong`,
    `active` và mọi chủ đề không nằm trong đề xuất giữ nguyên từng byte giá trị.
  • Chủ đề lạ/trùng tên ⇒ từ chối. Bộ tầng phải TRÙNG bộ tầng hiện có (không âm thầm bỏ tầng `moi_vao_pubmed`).
  • `moi_vao_pubmed` phải `edat` + `loc_thiet_ke:false` (bất biến của bộ quét — nếu không nó rơi lại vào bẫy bộ lọc loại thiết kế).
  • Mỗi truy vấn phải cân ngoặc và có số dấu nháy chẵn (lỗi gõ làm PubMed trả 0 hoặc báo lỗi).
  • Ghi nguyên tử (tệp tạm + os.replace); sao lưu được so byte với bản gốc trước khi ghi đè; không ghi được thì giữ nguyên.
CHỦ ĐỀ MỚI TỪ THƯ MỤC ENDNOTE (thêm 02/12/2026, `--thu-muc-endnote`): phiếu cập nhật tháng thư mục EndNote ghi khoá
`_de_xuat_thu_muc_endnote` (chủ đề gốc có dashboard mà không mục watchlist nào canh); phiên Claude soạn `queries` 4 tầng +
ghi số đo `san_luong_90_ngay`. Trước đây việc chép chủ đề MỚI vào watchlist chỉ làm tay sau khi bác sĩ duyệt (không có lệnh
ghi xác định cho gói quyết định NTD-03). Đường này:
  • CHỈ THÊM chủ đề chưa có (tên trùng ⇒ từ chối — đổi tầng chủ đề có sẵn đi đường `topics` ở trên);
  • bộ tầng phải ĐÚNG {guideline, sr_ma, rct, moi_vao_pubmed}, cùng các bất biến cú pháp/datetype ở trên;
  • phải có số đo sản lượng và không «mù» (tổng 4 tầng > NGUONG_MU, cùng ngưỡng với kiem_san_luong_giam_sat.py);
  • chủ đề gốc đã ánh xạ tới mục KHÁC trong giam-sat-chu-de.json ⇒ từ chối (không âm thầm đổi ánh xạ người đã khai);
  • ghi watchlist.json + giam-sat-chu-de.json (ánh xạ) + đánh dấu DA_AP_DUNG trong watchlist.de-xuat.json — sao lưu cả ba,
    so byte, ghi nguyên tử; một bước hỏng ⇒ chép bản sao lưu đè lại các tệp đã ghi (không để nửa vời).
KHOÁ ĐỀ XUẤT KHOẢNG TRỐNG (thêm 12/12/2026, `--khoa _de_xuat_khoang_trong`): `tools/de_xuat_watchlist_khoang_trong.py`
(G4) soạn đề xuất cho chủ đề có khoảng trống ⛔/⚖ mà không mục watchlist nào canh, dưới khoá RIÊNG (phiếu tháng sinh lại khoá
`_de_xuat_thu_muc_endnote` mỗi tháng nên không ghi chung). Cùng khuôn mục, cùng MỌI bất biến ở trên — chỉ đổi khoá đọc và khoá
được đánh dấu DA_AP_DUNG; mặc định vẫn là `_de_xuat_thu_muc_endnote`.
Mã thoát: 0 xong/không có gì để đổi · 1 đề xuất không hợp lệ (không ghi gì) · 2 không đọc/ghi được tệp.
Sau khi áp dụng: đo lại bằng `python3 tools/kiem_san_luong_giam_sat.py`. Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parent.parent
WATCHLIST = REPO / "EBM-Dashboards" / "watchlist.json"
DE_XUAT = REPO / "EBM-Dashboards" / "watchlist.de-xuat.json"
GIAM_SAT = REPO / "EBM-Dashboards" / "giam-sat-chu-de.json"
DATETYPE_HOP_LE = {"pdat", "edat"}
TANG_MOI = "moi_vao_pubmed"
KHOA_THU_MUC = "_de_xuat_thu_muc_endnote"   # = cap_nhat_thang_thu_muc_endnote.KHOA_DE_XUAT (test khoá hai bên khớp)
KHOA_KHOANG_TRONG = "_de_xuat_khoang_trong"  # = de_xuat_watchlist_khoang_trong.KHOA (test khoá hai bên khớp)
TT_CHUA_SOAN, TT_DA_AP_DUNG = "CHUA_SOAN_TRUY_VAN", "DA_AP_DUNG"
BO_TANG_CHUAN = ("guideline", "sr_ma", "rct", TANG_MOI)
NGUONG_MU = 3   # = kiem_san_luong_giam_sat.NGUONG_MU (test khoá hai bên khớp): tổng 4 tầng/90 ngày ≤ ngưỡng ⇒ truy vấn «mù»


def _truy_van_hop_le(q: object) -> str | None:
    """Trả lý do nếu truy vấn rõ ràng sai cú pháp; None nếu qua. Chỉ bắt lỗi gõ — không thay PubMed kiểm cú pháp."""
    if not isinstance(q, str) or not q.strip():
        return "truy vấn rỗng/không phải chuỗi"
    sau = 0
    for ch in q:
        sau += (ch == "(") - (ch == ")")
        if sau < 0:
            return "ngoặc đóng thừa"
    if sau != 0:
        return "ngoặc không cân"
    if q.count('"') % 2:
        return "số dấu nháy kép lẻ"
    if q.count("[") != q.count("]"):
        return "ngoặc vuông [..] không cân"
    return None


def kiem_tung_chu_de(muc_cu: dict, muc_moi: dict) -> list[str]:
    """Danh sách lỗi của MỘT chủ đề đề xuất so với mục hiện có (rỗng = hợp lệ)."""
    loi: list[str] = []
    ds = muc_moi.get("queries")
    if not isinstance(ds, list) or not ds:
        return ["đề xuất thiếu `queries`"]
    tang_cu = [t.get("tang") for t in muc_cu.get("queries") or []]
    tang_moi = [t.get("tang") if isinstance(t, dict) else None for t in ds]
    if len(set(tang_moi)) != len(tang_moi):
        loi.append(f"trùng tên tầng: {tang_moi}")
    if set(tang_moi) != set(tang_cu):
        loi.append(f"bộ tầng {sorted(map(str, tang_moi))} khác bộ tầng hiện có {sorted(map(str, tang_cu))} "
                   "(không âm thầm thêm/bỏ tầng)")
    for t in ds:
        if not isinstance(t, dict):
            loi.append("một tầng không phải đối tượng")
            continue
        nhan = str(t.get("tang"))
        if t.get("datetype") not in DATETYPE_HOP_LE:
            loi.append(f"tầng {nhan}: datetype {t.get('datetype')!r} ngoài {sorted(DATETYPE_HOP_LE)}")
        if not isinstance(t.get("loc_thiet_ke"), bool):
            loi.append(f"tầng {nhan}: loc_thiet_ke phải là true/false")
        ly_do = _truy_van_hop_le(t.get("query"))
        if ly_do:
            loi.append(f"tầng {nhan}: {ly_do}")
        if nhan == TANG_MOI and (t.get("datetype") != "edat" or t.get("loc_thiet_ke") is not False):
            loi.append(f"tầng {TANG_MOI} phải datetype=edat và loc_thiet_ke=false (bất biến của bộ quét)")
    return loi


def lap_ke_hoach(watchlist: dict, de_xuat: dict, loc_ten: str = "") -> tuple[list[tuple[str, dict]], list[str], list[str]]:
    """Trả (các thay đổi [(tên, queries mới)], lỗi, không đổi). Lỗi ở BẤT KỲ chủ đề nào ⇒ người gọi không ghi gì."""
    theo_ten: dict[str, list[dict]] = {}
    for t in watchlist.get("topics", []):
        theo_ten.setdefault(t.get("topic"), []).append(t)
    doi, loi, khong_doi = [], [], []
    thay_ten: set[str] = set()
    for muc in de_xuat.get("topics", []):
        ten = muc.get("topic")
        if loc_ten and loc_ten.lower() not in str(ten).lower():
            continue
        if ten in thay_ten:
            loi.append(f"{ten}: xuất hiện hai lần trong đề xuất")
            continue
        thay_ten.add(ten)
        cu = theo_ten.get(ten) or []
        if len(cu) != 1:
            loi.append(f"{ten}: " + ("không có trong watchlist" if not cu else f"trùng tên {len(cu)} lần trong watchlist"))
            continue
        e = kiem_tung_chu_de(cu[0], muc)
        if e:
            loi.extend(f"{ten}: {x}" for x in e)
            continue
        if muc["queries"] == cu[0].get("queries"):
            khong_doi.append(ten)
        else:
            doi.append((ten, muc["queries"]))
    return doi, loi, khong_doi


def ap_dung_vao(watchlist: dict, doi: list[tuple[str, list]], hom_nay: str) -> dict:
    """Bản watchlist mới (sao chép sâu): chỉ `queries` của chủ đề đổi + `_updated`."""
    moi = copy.deepcopy(watchlist)
    theo_ten = {t["topic"]: t for t in moi["topics"]}
    for ten, qs in doi:
        theo_ten[ten]["queries"] = copy.deepcopy(qs)
    moi["_updated"] = hom_nay
    return moi


def lap_ke_hoach_thu_muc(watchlist: dict, de_xuat: dict, giam_sat: dict, loc_ten: str = "", khoa: str = KHOA_THU_MUC
                         ) -> tuple[list[dict], list[str], list[str]]:
    """(các chủ đề sẽ THÊM [{chu_de_goc, topic}], lỗi, bỏ qua) cho khoá `khoa` (mặc định `_de_xuat_thu_muc_endnote`). Lỗi ở
    BẤT KỲ mục nào ⇒ người gọi không ghi gì."""
    khoi = de_xuat.get(khoa)
    if not isinstance(khoi, dict):
        return [], [f"đề xuất không có khoá {khoa}"], []
    muc_gs = giam_sat.get("muc") if isinstance(giam_sat, dict) else None
    if not isinstance(muc_gs, dict):
        return [], ["giam-sat-chu-de.json không có đối tượng `muc`"], []
    ten_wl = {t.get("topic") for t in watchlist.get("topics", []) if isinstance(t, dict)}
    them: list[dict] = []
    loi: list[str] = []
    bo_qua: list[str] = []
    thay_ten: set[str] = set()
    thay_goc: set[str] = set()
    for m in khoi.get("chu_de") or []:
        if not isinstance(m, dict):
            loi.append("một mục đề xuất không phải đối tượng")
            continue
        ten, goc = m.get("topic_de_xuat"), m.get("chu_de_goc")
        nhan = str(goc or ten)
        if loc_ten and loc_ten.lower() not in f"{ten} {goc}".lower():
            continue
        if m.get("trang_thai") == TT_DA_AP_DUNG:
            bo_qua.append(f"{nhan}: đã áp dụng")
            continue
        if m.get("trang_thai") == TT_CHUA_SOAN or not m.get("queries"):
            bo_qua.append(f"{nhan}: chưa soạn truy vấn — không có gì để áp (việc của phiên Claude, NTD-02)")
            continue
        e: list[str] = []
        if not isinstance(ten, str) or not ten.strip():
            e.append("thiếu `topic_de_xuat`")
        elif ten in ten_wl:
            e.append("tên chủ đề ĐÃ có trong watchlist — đường này chỉ THÊM chủ đề mới (đổi tầng chủ đề có sẵn: khoá `topics`)")
        elif ten in thay_ten:
            e.append("tên chủ đề xuất hiện hai lần trong đề xuất")
        if not isinstance(goc, str) or not goc.strip():
            e.append("thiếu `chu_de_goc`")
        elif goc in thay_goc:
            e.append("chủ đề gốc xuất hiện hai lần trong đề xuất")
        elif goc in muc_gs and muc_gs[goc] != ten:
            e.append(f"chủ đề gốc đã ánh xạ tới «{muc_gs[goc]}» trong giam-sat-chu-de.json — không âm thầm đổi ánh xạ")
        if not isinstance(m.get("query"), str) or not m["query"].strip():
            e.append("thiếu `query` (trường cũ, bộ quét giữ để tương thích ngược)")
        e.extend(kiem_tung_chu_de({"queries": [{"tang": t} for t in BO_TANG_CHUAN]}, m))
        sl = m.get("san_luong_90_ngay")
        tong = sl.get("tong") if isinstance(sl, dict) else None
        if not isinstance(tong, int) or isinstance(tong, bool):
            e.append("chưa có số đo sản lượng `san_luong_90_ngay.tong` — đo bằng kiem_san_luong_giam_sat.py --watchlist "
                     "<bản nháp> trước khi trình")
        elif tong <= NGUONG_MU:
            e.append(f"truy vấn MÙ: {tong} bản ghi/90 ngày ≤ {NGUONG_MU} — soạn lại trước khi trình")
        if e:
            loi.extend(f"{nhan}: {x}" for x in e)
            continue
        thay_ten.add(ten)
        thay_goc.add(goc)
        them.append({"chu_de_goc": goc, "topic": {"topic": ten, "query": m["query"], "active": True,
                                                   "queries": copy.deepcopy(m["queries"])}, "so_do": tong})
    return them, loi, bo_qua


def _ghi_nguyen_tu(p: Path, d: dict) -> None:
    tam = p.with_name(p.name + f".tmp{os.getpid()}")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    json.loads(tam.read_text(encoding="utf-8"))  # đọc lại được trước khi thay
    os.replace(tam, p)


def ap_dung_thu_muc(wl_p: Path, gs_p: Path, dx_p: Path, wl: dict, gs: dict, dx: dict, them: list[dict],
                    luc: datetime, khoa: str = KHOA_THU_MUC) -> tuple[int, str]:
    """Ghi ba tệp (sao lưu + so byte trước). Bước nào hỏng ⇒ chép bản sao lưu đè lại tệp đã ghi. Trả (mã, thông điệp)."""
    duoi = ".bak-" + luc.strftime("%Y%m%d-%H%M%S") + "-thu-muc-endnote"
    tep = [wl_p, gs_p, dx_p]
    sao: dict[Path, Path] = {}
    try:
        for p in tep:
            b = p.with_name(p.name + duoi)
            shutil.copyfile(p, b)
            if b.read_bytes() != p.read_bytes():
                return 2, f"✗ Bản sao lưu KHÔNG khớp byte với bản gốc — dừng, không ghi: {b}"
            sao[p] = b
    except OSError as e:
        return 2, f"✗ Không sao lưu được: {e} — không ghi gì"
    wl2, gs2, dx2 = copy.deepcopy(wl), copy.deepcopy(gs), copy.deepcopy(dx)
    ngay = luc.strftime("%Y-%m-%d")
    goc_da = {x["chu_de_goc"] for x in them}
    for x in them:
        wl2["topics"].append(copy.deepcopy(x["topic"]))
        gs2["muc"][x["chu_de_goc"]] = x["topic"]["topic"]
    wl2["_updated"], gs2["_updated"] = ngay, ngay
    for m in dx2[khoa].get("chu_de") or []:
        if isinstance(m, dict) and m.get("chu_de_goc") in goc_da and m.get("trang_thai") != TT_DA_AP_DUNG:
            m["trang_thai"] = TT_DA_AP_DUNG
            m["ap_dung_luc"] = luc.strftime("%Y-%m-%dT%H:%M")
    da_ghi: list[Path] = []
    try:
        for p, d in ((wl_p, wl2), (gs_p, gs2), (dx_p, dx2)):
            _ghi_nguyen_tu(p, d)
            da_ghi.append(p)
    except (OSError, ValueError) as e:
        for p in da_ghi:
            shutil.copyfile(sao[p], p)
        return 2, f"✗ Không ghi được ({e}) — đã chép bản sao lưu đè lại {len(da_ghi)} tệp đã ghi; không đổi gì"
    return 0, f"✓ Đã thêm {len(them)} chủ đề; sao lưu đuôi {duoi}"


def main_thu_muc(a: argparse.Namespace) -> int:
    wl_p, gs_p, dx_p = Path(a.watchlist), Path(a.giam_sat), Path(a.de_xuat)
    try:
        wl, gs, dx = (json.loads(p.read_text(encoding="utf-8")) for p in (wl_p, gs_p, dx_p))
    except (OSError, ValueError) as e:
        print(f"✗ Không đọc được tệp: {e}")
        return 2
    them, loi, bo_qua = lap_ke_hoach_thu_muc(wl, dx, gs, a.chu_de, a.khoa)
    if loi:
        print(f"✗ ĐỀ XUẤT ({a.khoa}) KHÔNG HỢP LỆ — {len(loi)} lỗi, KHÔNG ghi gì:")
        for x in loi:
            print("   ·", x)
        return 1
    print(f"{'ÁP DỤNG' if a.ap_dung else 'CHẠY KHÔ'} ({a.khoa}) — {len(them)} chủ đề MỚI · {len(bo_qua)} bỏ qua")
    for x in them:
        t = x["topic"]
        print(f"  + {t['topic']}\n      {len(t['queries'])} tầng ({', '.join(q['tang'] for q in t['queries'])}) · "
              f"sản lượng 90 ngày {x['so_do']} · ánh xạ giam-sat-chu-de.json: {x['chu_de_goc']} → mục này")
    for x in bo_qua:
        print(f"  = {x}")
    if not them:
        print("Không có gì để thêm.")
        return 0
    if not a.ap_dung:
        print("\n(Chạy khô — chưa ghi gì. Thêm --ap-dung để ghi; watchlist.json, giam-sat-chu-de.json và "
              "watchlist.de-xuat.json sẽ được sao lưu trước.)")
        return 0
    ma, tb = ap_dung_thu_muc(wl_p, gs_p, dx_p, wl, gs, dx, them, datetime.now(), a.khoa)
    print("\n" + tb)
    if ma == 0:
        print("  Đo lại: python3 tools/kiem_phu_giam_sat.py · python3 tools/kiem_san_luong_giam_sat.py "
              "(khôi phục: chép các bản .bak-…-thu-muc-endnote đè lại)")
    return ma


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chép đề xuất watchlist đã duyệt vào watchlist.json (mặc định chạy khô)")
    ap.add_argument("--watchlist", default=str(WATCHLIST))
    ap.add_argument("--de-xuat", default=str(DE_XUAT))
    ap.add_argument("--chu-de", default="", help="chỉ chủ đề có tên chứa chuỗi này")
    ap.add_argument("--ap-dung", action="store_true", help="GHI thật (có sao lưu). Không có cờ này = chạy khô")
    ap.add_argument("--thu-muc-endnote", action="store_true",
                    help=f"THÊM chủ đề MỚI từ khoá {KHOA_THU_MUC} (+ ánh xạ giam-sat-chu-de.json) thay vì đổi tầng chủ đề có sẵn")
    ap.add_argument("--giam-sat", default=str(GIAM_SAT))
    ap.add_argument("--khoa", default=KHOA_THU_MUC, choices=(KHOA_THU_MUC, KHOA_KHOANG_TRONG),
                    help="khoá đề xuất đọc cùng --thu-muc-endnote (mặc định %(default)s; đề xuất khoảng trống G4: "
                         f"{KHOA_KHOANG_TRONG})")
    a = ap.parse_args(argv)
    if a.thu_muc_endnote:
        return main_thu_muc(a)
    wl_p, dx_p = Path(a.watchlist), Path(a.de_xuat)
    try:
        wl_text = wl_p.read_text(encoding="utf-8")
        wl = json.loads(wl_text)
        dx = json.loads(dx_p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"✗ Không đọc được tệp: {e}")
        return 2
    doi, loi, khong_doi = lap_ke_hoach(wl, dx, a.chu_de)
    if loi:
        print(f"✗ ĐỀ XUẤT KHÔNG HỢP LỆ — {len(loi)} lỗi, KHÔNG ghi gì:")
        for x in loi:
            print("   ·", x)
        return 1
    print(f"{'ÁP DỤNG' if a.ap_dung else 'CHẠY KHÔ'} — {len(doi)} chủ đề đổi · {len(khong_doi)} đã giống hệt (bỏ qua)")
    for ten, qs in doi:
        print(f"  → {ten}: {len(qs)} tầng ({', '.join(t['tang'] for t in qs)})")
    for ten in khong_doi:
        print(f"  = {ten}: không đổi")
    if not doi:
        print("Không có gì để đổi.")
        return 0
    if not a.ap_dung:
        print("\n(Chạy khô — chưa ghi gì. Thêm --ap-dung để ghi; watchlist.json sẽ được sao lưu trước.)")
        return 0
    sao_luu = wl_p.with_name(wl_p.name + ".bak-" + datetime.now().strftime("%Y%m%d-%H%M%S"))
    try:
        shutil.copyfile(wl_p, sao_luu)
        if sao_luu.read_bytes() != wl_p.read_bytes():
            print(f"✗ Bản sao lưu KHÔNG khớp byte với bản gốc — dừng, không ghi: {sao_luu}")
            return 2
        moi = ap_dung_vao(wl, doi, datetime.now().strftime("%Y-%m-%d"))
        tam = wl_p.with_name(wl_p.name + f".tmp{os.getpid()}")
        tam.write_text(json.dumps(moi, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        json.loads(tam.read_text(encoding="utf-8"))  # đọc lại được trước khi thay
        os.replace(tam, wl_p)
    except OSError as e:
        print(f"✗ Không ghi được: {e} — watchlist.json giữ nguyên")
        return 2
    print(f"\n✓ Đã ghi {wl_p.name}; sao lưu: {sao_luu.name}")
    print("  Đo lại: python3 tools/kiem_san_luong_giam_sat.py   (khôi phục: chép lại bản .bak-… đè lên watchlist.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
