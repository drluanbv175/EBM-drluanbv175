#!/usr/bin/env python3
"""Tóm tắt tuần các đề tài nghiên cứu: cổng G0–G9 nào kẹt, thiếu gì, hạn nào gần (22/12/2026).

Vì sao có (bác sĩ 22/12/2026, nguyên văn: «Rà đề tài hằng tuần: chỉ đọc, báo cổng G0–G9 nào kẹt, thiếu gì, hạn nào gần.»):
`governor_nghien_cuu.py bao-cao` in đủ mọi phép đo nhưng không có bảng theo cổng, và KHÔNG đọc sổ tiến độ của đề tài — ngày
22/12/2026 đề tài BTM có hơn mười việc quá hạn từ 24/11 tới 14/12 mà báo cáo tuần không nhắc dòng nào; hạn duy nhất nó in là
hạn CAPA nằm giữa một câu dài.

Ba nguồn, đều CHỈ ĐỌC (công cụ không ghi tệp nào, không gọi công cụ khác, không gọi mạng):
- `medical-ebm-automation/state/governor/luot-gan-nhat.json` — vị trí từng cổng, việc còn thiếu, gói ký (lượt tuần vừa ghi);
- `medical-ebm-automation/exports/<mã>/qms/CAPA/*.json` — hạn xử lý của CAPA chưa đóng;
- `medical-ebm-automation/exports/<mã>/tien_do/TIEN_DO_<mã>.json` — hạn từng việc và từng giai đoạn (sổ do chủ nhiệm chỉnh).

Ranh giới: không ký, không cho qua cổng, không đổi trạng thái việc trong sổ tiến độ, không suy hạn khi nguồn không ghi.
Không đo được ≠ không kẹt ≠ không có hạn: lượt vắng/cũ/sai khuôn, vị trí cổng lạ, sổ tiến độ vắng/hỏng ⇒ ⚪ kèm lý do.
Đề tài chưa có sổ tiến độ, hoặc sổ lâu không cập nhật, thì nói rõ «chưa biết hạn» nhưng không làm hỏng mã thoát: đó là thiếu
của ĐỀ TÀI (báo để lập sổ), không phải lượt đo hỏng — nếu tính là mã 2 thì mọi lượt tuần sẽ bị báo «không trọn» mãi.
Mã thoát: 0 = không cổng nào kẹt và không hạn nào quá/sắp tới · 1 = có · 2 = có phần không đo được.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
TEN_REPO_Y_KHOA = "medical-ebm-automation"
SCHEMA_GOVERNOR = "ebm.governor_luot/1"
SCHEMA_TIEN_DO = "de_tai/so_tien_do/v1"
GIO_VN = dt.timezone(dt.timedelta(hours=7))
CONG = tuple(f"G{i}" for i in range(10))          # G0–G9, đúng phạm vi bác sĩ giao
TOI_DA_TUOI_NGAY = 8                               # lượt governor chạy hằng tuần
SAP_TOI_NGAY = 30
SO_TIEN_DO_CU_NGAY = 30
TOI_DA_MUC_MOI_CONG = 5
TOI_DA_MUC_CHUNG = 2
TOI_DA_KY_TU = 170

# Vị trí cổng — cùng giá trị với `buoc_dang_mo.py` của repo y khoa.
KET = {"KHAU_CAN_HOAN_THIEN": "đang hoàn thiện", "CHO_KY": "chờ ký"}
KHONG_KET = {"DA_KHOA": "đã khoá", "KHOA_NGOAI_THU_TU": "đã khoá trước thứ tự, phải xác nhận lại",
             "CHUA_LAM_TIEP": "chờ cổng trước", "CHUA_TOI_LUOT": "chưa tới lượt"}
NHAN_AI = {"may": "máy", "bs": "bác sĩ", "may_bs": "máy và bác sĩ", "hd": "Hội đồng", "pb": "phản biện ngoài",
           "tc": "tạp chí"}


class KhongDoDuoc(Exception):
    """Nguồn vắng/hỏng/sai khuôn — nói ra lý do, không đoán thành «ổn»."""


def cat_tu(t: str, toi_da: int = TOI_DA_KY_TU) -> str:
    """Rút gọn ở ranh giới từ."""
    t = re.sub(r"\s+", " ", str(t)).strip()
    if len(t) <= toi_da:
        return t
    c = t[:toi_da - 1]
    k = c.rfind(" ")
    return (c[:k] if k > 0 else c).rstrip(" ,;:–—-·") + "…"


def doc_ngay(s: object) -> dt.date | None:
    """Đọc `dd/mm/yyyy` hoặc `yyyy-mm-dd…`; không đọc được ⇒ None (không đoán)."""
    t = str(s or "").strip()
    for mau, khuon in ((r"\d{1,2}/\d{1,2}/\d{4}", "%d/%m/%Y"), (r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d")):
        m = re.match(mau, t)
        if m:
            try:
                return dt.datetime.strptime(m.group(0), khuon).date()
            except ValueError:
                return None
    return None


def vn(d: dt.date) -> str:
    return d.strftime("%d/%m/%Y")


def _doc_json(p: Path) -> dict:
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        raise KhongDoDuoc("chưa có tệp") from e
    except (OSError, ValueError) as e:
        raise KhongDoDuoc(f"không đọc được ({type(e).__name__})") from e
    if not isinstance(d, dict):
        raise KhongDoDuoc("sai khuôn")
    return d


def doc_luot(repo: Path, hom_nay: dt.date) -> tuple[dict, dt.datetime, str | None]:
    """Lượt governor gần nhất → (dữ liệu, giờ đo theo giờ Việt Nam, câu cảnh báo khi lượt cũ)."""
    d = _doc_json(repo / "state" / "governor" / "luot-gan-nhat.json")
    if d.get("schema") != SCHEMA_GOVERNOR or not isinstance(d.get("de_tai"), list):
        raise KhongDoDuoc("sai khuôn lượt governor")
    try:
        luc = dt.datetime.fromisoformat(str(d.get("luc")).replace("Z", "+00:00"))
    except ValueError as e:
        raise KhongDoDuoc("lượt governor không ghi giờ đo") from e
    luc = (luc if luc.tzinfo else luc.replace(tzinfo=dt.timezone.utc)).astimezone(GIO_VN)
    tuoi = (hom_nay - luc.date()).days
    return d, luc, (f"lượt đo đã cũ {tuoi} ngày (hạn {TOI_DA_TUOI_NGAY} ngày)" if tuoi > TOI_DA_TUOI_NGAY else None)


def cong_cua_muc(v: dict) -> str | None:
    """Mục việc của governor thuộc cổng nào (theo chính câu mô tả); không rõ ⇒ None = việc chung của đề tài."""
    t = str(v.get("mo_ta") or "")
    m = re.match(r"(G\d+)(?=[ :\-])", t) or re.search(r"thuộc (G\d+)\b", t)
    if m:
        return m.group(1)
    return "G4" if v.get("nguon") == "hop_dong_sap" else None


def doc_capa(repo: Path, ma: str) -> list[dict]:
    """CAPA chưa đóng của đề tài: mã, hạn, cổng, mô tả. Tệp hỏng ⇒ KhongDoDuoc (không bỏ qua im lặng)."""
    ra = []
    for p in sorted((repo / "exports" / ma / "qms" / "CAPA").glob("CAPA-*.json")):
        try:
            c = _doc_json(p)
        except KhongDoDuoc as e:
            raise KhongDoDuoc(f"{p.name}: {e}") from e
        if c.get("trang_thai") in ("DONG", "HUY"):
            continue
        mo_ta = (c.get("van_de") or {}).get("mo_ta") if isinstance(c.get("van_de"), dict) else ""
        ra.append({"ma": c.get("ma") or p.stem, "han": doc_ngay(c.get("han_xu_ly")), "mo_ta": mo_ta or "",
                   "cong": [g for g in (c.get("pham_vi") or {}).get("cong") or [] if isinstance(g, str)]})
    return ra


def doc_tien_do(repo: Path, ma: str) -> dict:
    """Sổ tiến độ của đề tài (việc chưa xong có hạn, hạn từng giai đoạn)."""
    d = _doc_json(repo / "exports" / ma / "tien_do" / f"TIEN_DO_{ma}.json")
    if d.get("schema") != SCHEMA_TIEN_DO or not isinstance(d.get("viec"), list) \
            or not isinstance(d.get("giai_doan"), list):
        raise KhongDoDuoc("sai khuôn sổ tiến độ")
    viec = [{"ma": v.get("id"), "ten": v.get("ten") or "", "han": doc_ngay(v.get("han")),
             "ai": "chờ bác sĩ quyết" if v.get("trang_thai") == "cho_bs" else NHAN_AI.get(v.get("ai"), v.get("ai") or "?")}
            for v in d["viec"] if v.get("trang_thai") != "xong"]
    giai_doan = [{"cong": re.findall(r"\bG\d+\b", str(g.get("ten") or "")), "ten": g.get("ten") or "",
                  "den": doc_ngay(g.get("den"))} for g in d["giai_doan"]]
    return {"viec": viec, "giai_doan": giai_doan, "cap_nhat": doc_ngay(d.get("cap_nhat"))}


def _con_lai(han: dt.date, hom_nay: dt.date) -> str:
    n = (han - hom_nay).days
    return f"quá {-n} ngày" if n < 0 else ("hôm nay" if n == 0 else f"còn {n} ngày")


def tom_tat_de_tai(st: dict, repo: Path, hom_nay: dt.date, sap_toi: int = SAP_TOI_NGAY) -> dict:
    """Một đề tài → {ma, cong, ket, han_gan, han_ke_tiep, chung, khong_do (lượt đo hỏng), chua_biet_han (đề tài thiếu sổ)}."""
    ma = str(st.get("study") or "?")
    khong_do: list[str] = [str(v.get("mo_ta")) for v in st.get("khong_do") or []]
    chua_biet_han: list[str] = []
    try:
        capa = doc_capa(repo, ma)
    except KhongDoDuoc as e:
        capa = []
        khong_do.append(f"CAPA: {e} ⇒ không biết hạn CAPA")
    try:
        td = doc_tien_do(repo, ma)
    except KhongDoDuoc as e:
        td = None
        chua_biet_han.append(f"sổ tiến độ của đề tài {e} (exports/{ma}/tien_do/)")

    theo_cong: dict[str | None, list[str]] = {}
    cho: dict[str | None, list[str]] = {}
    vo: set[str | None] = set()
    for nhom, dau in (("vo_khoa", ""), ("cong_chan_bao", "cổng chặn: "), ("viec_he", ""), ("cho_nguoi", "")):
        for v in st.get(nhom) or []:
            if v.get("nguon") == "capa":
                continue                              # lấy từ tệp CAPA để có hạn và cổng
            g = cong_cua_muc(v)
            vai = f" [{v['vai']}]" if v.get("vai") else ""
            chu = re.sub(rf"^{g}\s*:\s*", "", str(v.get("mo_ta") or "")) if g else str(v.get("mo_ta") or "")
            theo_cong.setdefault(g, []).append(dau + cat_tu(chu) + vai)
            if nhom == "vo_khoa":
                vo.add(g)
    for v in st.get("cho_toi_luot") or []:
        g = cong_cua_muc(v)
        # Bỏ đuôi «— chưa tới lượt: …» và mã cổng đầu câu; phần còn lại là đúng thứ còn thiếu.
        chu = re.sub(r"^G\d+ (?=G\d+-)", "", str(v.get("mo_ta") or "")).split(" — chưa tới lượt")[0]
        cho.setdefault(g, []).append(cat_tu(chu, 110))
    ky = {g.get("gate"): g for g in st.get("goi_ky") or []}
    vi_tri = st.get("vi_tri") if isinstance(st.get("vi_tri"), dict) else {}
    cho_cong_truoc = [str(g) for g in st.get("khau_ht_cho_cong_truoc") or []]

    hang, ket = [], []
    for g in CONG:
        vt = vi_tri.get(g)
        mo_capa = [c["ma"] for c in capa if g in c["cong"] and vt not in ("DA_KHOA", "KHOA_NGOAI_THU_TU")]
        thieu = list(theo_cong.get(g, []))
        if g in ky:
            v = ky[g].get("vai")
            thieu.insert(0, "chữ ký " + ("/".join(v) if isinstance(v, list) else str(v)) + " (gói ký đã sẵn)")
        if vt in KET or g in vo:
            nhan = "🔴 vỡ khoá" if g in vo else "🟠 kẹt, " + KET[vt]
            if vt == "KHAU_CAN_HOAN_THIEN" and cho_cong_truoc:
                nhan += f", chờ {', '.join(cho_cong_truoc)} khoá trước"
            ket.append(g)
        elif vt in KHONG_KET:
            nhan = KHONG_KET[vt]
            if mo_capa and vt == "CHUA_LAM_TIEP" and thieu:
                nhan = "🟠 kẹt, đang mở lại theo CAPA"
                ket.append(g)
        else:
            nhan = "⚪ không rõ vị trí"
            khong_do.append(f"{g}: vị trí «{vt}» không nhận ra")
        if g in ket:
            thieu += cho.get(g, [])
        elif cho.get(g):
            thieu.append(f"{len(cho[g])} mục làm khi tới lượt")
        den = [x["den"] for x in (td or {}).get("giai_doan", []) if g in x["cong"] and x["den"]]
        # Hạn chỉ in cho cổng CHƯA khoá: cổng đã khoá thì hạn giai đoạn không còn là việc.
        han = min(den) if den and vt not in ("DA_KHOA", "KHOA_NGOAI_THU_TU") else None
        hang.append({"cong": g, "trang_thai": nhan, "thieu": thieu, "han": han})

    ds_han = [{"han": c["han"], "viec": f"{c['ma']} ({', '.join(c['cong']) or 'đề tài'}): {cat_tu(c['mo_ta'], 110)}",
               "ai": "máy"} for c in capa if c["han"]]
    khong_do += [f"{c['ma']}: không ghi hạn đọc được" for c in capa if not c["han"]]
    if td:
        ds_han += [{"han": v["han"], "viec": f"{v['ma']} {cat_tu(v['ten'], 110)}", "ai": v["ai"]}
                   for v in td["viec"] if v["han"]]
        chua_biet_han += [f"việc {v['ma']} của sổ tiến độ không có hạn đọc được" for v in td["viec"] if not v["han"]]
        if td["cap_nhat"] and (hom_nay - td["cap_nhat"]).days > SO_TIEN_DO_CU_NGAY:
            chua_biet_han.append(f"sổ tiến độ cập nhật lần cuối {vn(td['cap_nhat'])}, {(hom_nay - td['cap_nhat']).days} "
                                 "ngày trước, nên việc ghi «chưa xong» có thể đã xong")
    ds_han.sort(key=lambda x: (x["han"], x["viec"]))
    gan = [x for x in ds_han if (x["han"] - hom_nay).days <= sap_toi]
    return {"ma": ma, "cong": hang, "ket": ket, "han_gan": gan,
            "han_ke_tiep": next((x for x in ds_han if (x["han"] - hom_nay).days > sap_toi), None),
            "chung": theo_cong.get(None, []), "khong_do": khong_do, "chua_biet_han": chua_biet_han}


def _o(t: str) -> str:
    return t.replace("|", "\\|")


def dung_md(kq: list[dict], luc: dt.datetime, canh_bao: str | None, hom_nay: dt.date, sap_toi: int) -> str:
    """Bản tóm tắt Markdown: một bảng cổng và một bảng hạn cho mỗi đề tài."""
    d = [f"## Tóm tắt đề tài tuần — {vn(hom_nay)}", "",
         f"Trạng thái cổng đo lúc {luc.strftime('%d/%m/%Y %H:%M')} (giờ Việt Nam)."]
    if canh_bao:
        d.append(f"⚪ Chưa đo được tuần này: {canh_bao}; bảng dưới là số cũ.")
    for x in kq:
        qua = sum((h["han"] - hom_nay).days < 0 for h in x["han_gan"])
        d += ["", f"### {x['ma']}", "",
              f"**Cổng kẹt:** {', '.join(x['ket']) or 'không có'}. **Hạn:** {qua} việc đã quá hạn, "
              f"{len(x['han_gan']) - qua} việc tới hạn trong {sap_toi} ngày.", "",
              "| Cổng | Trạng thái | Còn thiếu | Hạn giai đoạn |", "|---|---|---|---|"]
        for h in x["cong"]:
            t = h["thieu"][:TOI_DA_MUC_MOI_CONG]
            du = len(h["thieu"]) - len(t)
            thieu = "; ".join(t) + (f"; và {du} mục nữa" if du else "")
            han = f"{vn(h['han'])} ({_con_lai(h['han'], hom_nay)})" if h["han"] else ""
            d.append(f"| {h['cong']} | {h['trang_thai']} | {_o(thieu)} | {han} |")
        if x["chung"]:
            du = len(x["chung"]) - TOI_DA_MUC_CHUNG
            d += ["", "Việc chung của đề tài: " + "; ".join(x["chung"][:TOI_DA_MUC_CHUNG])
                  + (f"; và {du} mục nữa" if du > 0 else "") + "."]
        if x["han_gan"]:
            d += ["", "| Hạn | Còn lại | Việc | Người làm |", "|---|---|---|---|"]
            d += [f"| {vn(h['han'])} | {_con_lai(h['han'], hom_nay)} | {_o(h['viec'])} | {h['ai']} |" for h in x["han_gan"]]
        if x["han_ke_tiep"]:
            h = x["han_ke_tiep"]
            d += ["", f"Hạn kế tiếp: {vn(h['han'])} ({_con_lai(h['han'], hom_nay)}), {h['viec']}."]
        ghi = [f"⚪ Chưa đo được: {k}." for k in x["khong_do"]] + [f"⚪ Hạn chưa chắc: {k}." for k in x["chua_biet_han"]]
        if ghi:
            d += ["", "  \n".join(ghi)]
    d += ["", "Chỉ đọc: không ký, không cho qua cổng, không đổi sổ tiến độ. Cần bác sĩ kiểm chứng."]
    return "\n".join(d)


def ma_thoat(kq: list[dict], canh_bao: str | None) -> int:
    if canh_bao or not kq or any(x["khong_do"] for x in kq):
        return 2
    return 1 if any(x["ket"] or x["han_gan"] for x in kq) else 0


def main(argv: list[str] | None = None) -> int:
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Tóm tắt tuần các đề tài: cổng kẹt, thiếu gì, hạn gần (chỉ đọc)")
    p.add_argument("--goc", type=Path, default=GOC, help="gốc repo «Claude AI»")
    p.add_argument("--sap-toi", type=int, default=SAP_TOI_NGAY, help="số ngày tính là «sắp tới hạn»")
    a = p.parse_args(argv)
    repo = a.goc / TEN_REPO_Y_KHOA
    hom_nay = dt.datetime.now(GIO_VN).date()
    try:
        luot, luc, canh_bao = doc_luot(repo, hom_nay)
    except KhongDoDuoc as e:
        print(f"⚪ KHÔNG ĐO ĐƯỢC tình trạng đề tài: state/governor/luot-gan-nhat.json {e} — không phải «không cổng nào kẹt».")
        return 2
    kq = [tom_tat_de_tai(st, repo, hom_nay, a.sap_toi) for st in luot["de_tai"]]
    if not kq:
        print("⚪ KHÔNG ĐO ĐƯỢC: lượt governor không có đề tài nào — không phải «không cổng nào kẹt».")
        return 2
    print(dung_md(kq, luc, canh_bao, hom_nay, a.sap_toi))
    return ma_thoat(kq, canh_bao)


if __name__ == "__main__":
    sys.exit(main())
