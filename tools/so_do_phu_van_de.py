#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SỔ ĐỘ PHỦ TỪNG VẤN ĐỀ — mỗi vấn đề của hệ chứng cứ một dòng, đối chiếu ở cả ba nơi (23/12/2026, BH199).

Vì sao có. Bác sĩ 23/12/2026: «Hãy đảm bảo việc cập nhật rà soát và bổ sung tất cả các vấn đề trong hệ thống chứng cứ,trong Obsidian và
trong Endnote». Trước đó lượt tháng chỉ có số GỘP: `doi_chieu_ba_noi` đếm nguồn của mục «Áp dụng», phiếu tháng đi theo thư mục EndNote,
bộ quét đi theo watchlist. Không phép đo nào trả lời được câu «vấn đề X đã được rà trong tháng này chưa, và có đủ ở ba nơi chưa»; vấn đề
nằm ngoài watchlist hay ngoài EndNote rơi khỏi cả ba con số mà không ai thấy.

Đo gì. Với mỗi dashboard HIỆN HÀNH, chín trục:
  giam_sat   có mục watchlist đang bật canh vấn đề này
  quet       mục đó có lượt quét ĐẠT trong cửa sổ `CUA_SO_UNG_VIEN_NGAY` ngày (hằng của phiếu tháng, không khai lại số)
  obsidian   vault dựng từ ĐÚNG bản này (cùng băm)
  endnote    mọi nguồn của mục «Áp dụng» và «Cân nhắc» có bản ghi còn sống trong EndNote
  toan_van   mọi nguồn của mục «Áp dụng» có PDF toàn văn mở được trong EndNote
  ban_viet   mọi nguồn «Áp dụng» đạt luật ★ (tin cậy cao, bản hiện hành) có bản tiếng Việt chi tiết cạnh PDF ấy
  chuan      cổng liêm chính đạt trên đúng bản này, và chữ trong bảng không có lỗi trình bày
  phai_sinh  bản đọc và Word không cũ hơn nội dung
  hinh_anh   vấn đề có hình ảnh thật đi kèm: nối tới mục hình ảnh còn sống, tệp đúng băm, bài nguồn ảnh không bị rút
Trục `hinh_anh` theo lời bác sĩ 25/12/2026: «hãy hợp nhất và các vấn đề của tôi trong hệ thống chứng cứ,Endnote và Obsidian;Và việc hợp nhất sẽ được xây dựng đồng bộ
vào hệ thống,vào tác vụ cập nhật định kỳ», «Chứng cứ hình ảnh nên phải luôn có hình ảnh kết hợp đi kèm một cách chi tiết». Bảng nối ở `sync/hinh-anh-theo-van-de.json`;
vấn đề mà hình ảnh không giúp quyết định gì thì khai ở khoá `khong_can` kèm lý do, chưa khai thì tính là thiếu.
Hai trục `toan_van`, `ban_viet` theo lời bác sĩ 24/12/2026: «Với các chứng cứ áp dụng cho thực hành lâm sàng với độ tin cậy cao nhất và mới nhất phải đảm bảo toàn
văn (PDF và bản dịch tiếng Việt) và luôn phải đảm bảo sự đồng bộ». Nguồn không có PMID (trang cơ quan, nhãn thuốc) không nằm trong ảnh chụp nên không đếm ở hai trục này.
Thêm hai chiều ngược: thư mục EndNote có bài thật mà hệ chưa có vấn đề tương ứng, và vấn đề có trong Obsidian mà hệ không còn bản nào.

Ba trạng thái, không gộp: «du» · «thieu» · «khong_do» (không đo được KHÔNG phải đủ, cũng KHÔNG phải thiếu); «khong_ap» khi người khai cố ý
không giám sát (bản tin gộp). Bài bác sĩ đã loại khỏi EndNote (`bo_qua`) không bao giờ bị đếm là thiếu.

CHỈ ĐỌC dashboard, manifest vault và ảnh chụp `state/doi-chieu-ba-noi.json`; không mạng, không ghi EndNote, không đổi `decision`/`gradeLevel`,
không sửa watchlist. Chỉ ghi `state/so-do-phu-van-de.json` và `EBM-Dashboards/derivatives/SO-DO-PHU-VAN-DE.md`.

RÀ ĐỊNH KỲ TỪNG THƯ MỤC ENDNOTE (25/12/2026). Bác sĩ: «- **Tình trạng cập nhật:** ⚪ Chưa được rà soát định kỳ hãy đưa vào tác vụ tháng để không tất
cả các vấn đề luôn được cập nhật định kỳ». Phiếu tháng lập một lần đầu tháng nên thư mục tạo sau đó mang nhãn ấy tới kỳ sau. Lượt có ghi (tuần và
tháng) nay đo lại phiếu khi còn thư mục chưa có trong phiếu, khi có lượt quét mới hơn phiếu, hoặc khi phiếu quá sáu ngày
(`cap_nhat_thang_thu_muc_endnote.do_lai_phieu`: ghi đè phiếu đang có, không lập phiếu tháng khác), rồi nêu tên thư mục còn sót nếu có.

Dùng:  python3 tools/doi_chieu_ba_noi.py --ghi          # lượt tuần và lượt tháng: đối chiếu xong tự lập sổ này
       python3 tools/so_do_phu_van_de.py [--ghi] [--json]  # chạy riêng, đọc ảnh chụp ba nơi hiện có
Mã thoát khi chạy riêng: 0 mọi vấn đề đủ · 1 còn vấn đề thiếu · 2 không đo được. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import tempfile
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
PHIEN_BAN = 1
TEN_SO = "so-do-phu-van-de.json"
TEN_BANG = "SO-DO-PHU-VAN-DE.md"
HAN_ANH_CHUP_GIO = 24          # ảnh chụp ba nơi cũ hơn ⇒ trục EndNote là «không đo được», không dùng số cũ
TRAN_IN = 8                    # số vấn đề in ra cho mỗi trục; bảng .md ghi đủ

TRUC = ("giam_sat", "quet", "obsidian", "endnote", "toan_van", "ban_viet", "chuan", "phai_sinh", "hinh_anh")
NHAN_TRUC = {"giam_sat": "có giám sát", "quet": "đã quét trong hạn", "obsidian": "Obsidian đúng bản", "endnote": "nguồn có trong EndNote",
             "toan_van": "nguồn «Áp dụng» có PDF toàn văn", "ban_viet": "nguồn «Áp dụng» tin cậy cao có bản tiếng Việt",
             "chuan": "đạt chuẩn", "phai_sinh": "bản đọc và Word còn mới",
             "hinh_anh": "có hình ảnh đã kiểm nguồn"}
VIEC = {
    "giam_sat": "bác sĩ duyệt đề xuất giám sát: python3 tools/ap_dung_de_xuat_watchlist.py (chạy khô trước)",
    "quet": "lượt tháng quét bù ở bước 6; quá 8 chủ đề thì quét lại cả danh sách",
    "obsidian": "python3 tools/xuat_obsidian.py --phong-nen",
    "endnote": "phiên có người, từng vấn đề: python3 tools/nap_endnote_chu_de.py --file EBM-Dashboards/<tệp> (chạy khô, rồi --ap-dung)",
    "toan_van": "python3 tools/in_pdf_toan_van_kho.py --pmid <PMID> --ap-dung, rồi python3 tools/nap_endnote_chu_de.py --gan-kho --pmid <PMID> --ap-dung (kho chưa có: gom_toan_van_dashboard.py --pmid <PMID> --unpaywall)",
    "ban_viet": "phiên có người, từng bài: python3 tools/tom_tat_chung_cu_word.py hang-cho",
    "chuan": "sửa tại dashboard rồi chạy lại cổng: python3 tools/kiem_trinh_bay_dashboard.py EBM-Dashboards/<tệp>",
    "phai_sinh": "python3 tools/xuat_goi_cap_nhat.py EBM-Dashboards/<tệp> --online",
    "hinh_anh": "phiên có người: thêm ảnh thật có giấy phép mở vào bảng hình ảnh, rồi nối ở sync/hinh-anh-theo-van-de.json",
}


def gon_cau_hoi(cau: str, toi_da: int = 199) -> str:
    """Rút gọn câu hỏi về trong hạn, lùi về khoảng trắng chứ không cắt giữa chữ."""
    cau = cau.strip()
    return cau if len(cau) <= toi_da else cau[:toi_da - 1].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def _nap(ten: str, tep: str):
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


def _truc(tt: str, ly_do: str = "", **them) -> dict:
    return {"tt": tt, "ly_do": ly_do, **them}


# ───────────────────────────── phán từng trục (thuần) ─────────────────────────────
def truc_giam_sat(pg: dict) -> dict:
    """`pg` = `chu_de_resolver.resolve(...)`; lỗi nạp watchlist ⇒ không đo được, không phải «chưa khai»."""
    if pg.get("loi_nap"):
        return _truc("khong_do", "không đọc được danh sách giám sát: %s" % pg["loi_nap"])
    if pg.get("loai") == "watchlist" and pg.get("a2_arg"):
        return _truc("du", chu_de=pg["a2_arg"])
    if pg.get("loai") == "khong_can":
        return _truc("khong_ap", str(pg.get("ly_do") or "cố ý không giám sát"))
    return _truc("thieu", "chưa có chủ đề giám sát nào canh vấn đề này")


def truc_quet(giam_sat: dict, dat_luc: dict[str, dt.datetime] | None, cua_so: int) -> dict:
    """`dat_luc` = {chủ đề watchlist: lúc quét ĐẠT gần nhất trong cửa sổ}; None ⇒ không đọc được báo cáo quét nào."""
    if giam_sat["tt"] == "khong_ap":
        return _truc("khong_ap", giam_sat["ly_do"])
    if giam_sat["tt"] == "khong_do" or dat_luc is None:
        return _truc("khong_do", "không đọc được báo cáo quét" if dat_luc is None else giam_sat["ly_do"])
    if giam_sat["tt"] == "thieu":
        return _truc("thieu", "không có giám sát nên không lượt quét nào soi tới")
    luc = dat_luc.get(giam_sat["chu_de"])
    if luc is None:
        return _truc("thieu", "«%s» không có lượt quét đạt nào trong %d ngày" % (giam_sat["chu_de"], cua_so))
    return _truc("du", ngay=luc.date().isoformat())


def truc_obsidian(ten_tep: str, sha: str, manifest: dict | None) -> dict:
    if manifest is None:
        return _truc("khong_do", "không đọc được bản ghi của vault")
    r = (manifest.get("nguon") or {}).get(ten_tep)
    if r is None:
        return _truc("thieu", "bản này chưa vào vault")
    if r.get("sha") != sha:
        return _truc("thieu", "vault còn dựng từ nội dung cũ của tệp")
    if r.get("trang_thai") != "xuat":
        return _truc("thieu", "vault không xuất bản này: %s" % ("; ".join(r.get("cong_loi") or []) or "cổng liêm chính không cho qua"))
    return _truc("du")


def truc_endnote(nguon: list[dict], co: set[str] | None, bo_qua: set[str], ly_do_khong_do: str = "") -> dict:
    """`nguon` = [{khoa, dinh_danh, decision}] mục Áp dụng/Cân nhắc; `co` = khoá có bản ghi còn sống."""
    if co is None:
        return _truc("khong_do", ly_do_khong_do or "EndNote không đo được")
    can = {}
    for n in nguon:
        if n["khoa"] not in can or n["decision"] == "apply":
            can[n["khoa"]] = n
    loai = [k for k, n in can.items() if k not in co and set(n["dinh_danh"]) & bo_qua]
    thieu = [n for k, n in can.items() if k not in co and k not in loai]
    ap = [n["khoa"] for n in thieu if n["decision"] == "apply"]
    cn = [n["khoa"] for n in thieu if n["decision"] != "apply"]
    so = {"tong": len(can), "thieu_ap_dung": ap, "thieu_can_nhac": cn, "bac_si_da_loai": len(loai)}
    if not thieu:
        return _truc("du", **so)
    return _truc("thieu", "thiếu %d nguồn «Áp dụng», %d nguồn «Cân nhắc» trên tổng %d" % (len(ap), len(cn), len(can)), **so)


def _truc_ap_dung(hang: list[dict] | None, thieu, cau: str, ly_do_khong_do: str) -> dict:
    if hang is None:
        return _truc("khong_do", ly_do_khong_do or "không đọc được ảnh chụp ba nơi")
    ds = [str(h.get("id") or h.get("khoa")) for h in hang if thieu(h)]
    return _truc("thieu", cau % (len(ds), len(hang)), tong=len(hang), thieu=ds) if ds else _truc("du", tong=len(hang))


def truc_toan_van(hang: list[dict] | None, ly_do_khong_do: str = "") -> dict:
    """`hang` = hàng ảnh chụp của các nguồn «Áp dụng» thuộc bảng này; None = không đo được."""
    return _truc_ap_dung(hang, lambda h: not h.get("toan_van"), "%d/%d nguồn «Áp dụng» chưa có PDF toàn văn trong EndNote", ly_do_khong_do)


def truc_ban_viet(hang: list[dict] | None, ly_do_khong_do: str = "") -> dict:
    """Chỉ đòi bản tiếng Việt với nguồn đạt luật ★ (`dat_sao`): bác sĩ 08/11/2026 giới hạn ở chứng cứ tin cậy cao và mới nhất."""
    return _truc_ap_dung(None if hang is None else [h for h in hang if h.get("dat_sao")], lambda h: not h.get("tom_tat_pdf"),
                         "%d/%d nguồn «Áp dụng» tin cậy cao chưa có bản tiếng Việt", ly_do_khong_do)


def truc_chuan(ten_tep: str, sha: str, sha_cong: str, manifest: dict | None, trinh_bay: dict | None) -> dict:
    """Cổng liêm chính: kết quả vault đã đo trên ĐÚNG bản và ĐÚNG phiên bản cổng. Trình bày: `kiem_trinh_bay_dashboard.kiem`."""
    r = ((manifest or {}).get("nguon") or {}).get(ten_tep) or {}
    loi_tb = len((trinh_bay or {}).get("loi") or [])
    canh = len((trinh_bay or {}).get("canh_bao") or [])
    if loi_tb:
        return _truc("thieu", "%d lỗi trình bày trong bảng" % loi_tb, canh_bao=canh)
    dung_ban = r.get("sha") == sha and r.get("verify_sha") == sha_cong
    if dung_ban and r.get("cong_ma") not in (0, None):
        return _truc("thieu", "cổng liêm chính không đạt: %s" % ("; ".join(r.get("cong_loi") or []) or "mã %s" % r.get("cong_ma")), canh_bao=canh)
    if trinh_bay is None:
        return _truc("khong_do", "không chạy được phép kiểm trình bày")
    if not dung_ban or r.get("cong_ma") is None:
        return _truc("khong_do", "cổng liêm chính chưa đo lại trên bản này", canh_bao=canh)
    return _truc("du", canh_bao=canh)


def truc_hinh_anh(goc: str, noi: dict | None, khong_can: dict, kho: dict, anh: dict | None, da_rut: set[str] | None, ly_do_khong_do: str = "") -> dict:
    """Hình ảnh của MỘT vấn đề. `kho` = {bảng: {mã mục: [tệp ảnh]}} của các bản hiện hành; `anh` = {tệp: {"loi": "" hoặc lý do, "pmid": …}} sau khi
    đối chiếu băm với sổ (None = không đọc được sổ); `da_rut` = PMID đã bị rút theo sổ xác minh (None = không đọc được). Bảng hình ảnh tự có ảnh
    của mình; vấn đề khác lấy ảnh qua bảng nối."""
    if noi is None:
        return _truc("khong_do", ly_do_khong_do or "không đọc được bảng nối hình ảnh")
    cho = [(goc, ma) for ma in kho.get(goc) or {}] + [x for x in noi.get(goc) or ()]
    if not cho:
        return (_truc("khong_ap", khong_can[goc]) if goc in khong_can else
                _truc("thieu", "chưa có hình ảnh nào, cũng chưa ghi vì sao không cần"))
    gay = ["%s#%s" % (b, ma) for b, ma in cho if not (kho.get(b) or {}).get(ma)]
    tep = sorted({t for b, ma in cho for t in (kho.get(b) or {}).get(ma) or []})
    if gay:
        return _truc("thieu", "%d chỗ nối tới mục hình ảnh không còn hoặc chưa có ảnh: %s" % (len(gay), ", ".join(gay[:3])), gay=gay, so_anh=len(tep))
    if anh is None:
        return _truc("khong_do", "không đọc được sổ hình ảnh", so_anh=len(tep))
    rut = [t for t in tep if str((anh.get(t) or {}).get("pmid") or "") in (da_rut or set())]
    if rut:
        return _truc("thieu", "bài nguồn của %d ảnh đã bị rút, phải gỡ ảnh: %s" % (len(rut), ", ".join(rut[:3])), rut=rut, so_anh=len(tep))
    hong = ["%s (%s)" % (t, (anh.get(t) or {}).get("loi", "chưa có trong sổ")) for t in tep if (anh.get(t) or {"loi": "chưa có trong sổ"})["loi"]]
    if hong:
        return _truc("thieu", "%d ảnh không còn đúng hồ sơ: %s" % (len(hong), ", ".join(hong[:3])), hong=hong, so_anh=len(tep))
    if da_rut is None:
        return _truc("khong_do", "không đọc được sổ rút bài nên chưa biết nguồn ảnh còn đứng vững không", so_anh=len(tep))
    return _truc("du", so_anh=len(tep))


def tong_hop(van_de: list[dict]) -> dict:
    """Đếm theo trục. «đủ» của MỘT vấn đề đòi mọi trục đủ hoặc không áp; còn trục không đo được ⇒ vấn đề đó chưa được gọi là đủ."""
    dem = {t: {k: sum(1 for v in van_de if v["truc"][t]["tt"] == k) for k in ("du", "thieu", "khong_do", "khong_ap")} for t in TRUC}
    tt = [{x["tt"] for x in v["truc"].values()} for v in van_de]
    return {"tong": len(van_de), "dem": dem, "du_moi_truc": sum(1 for s in tt if s <= {"du", "khong_ap"}),
            "co_thieu": sum(1 for s in tt if "thieu" in s), "chi_khong_do": sum(1 for s in tt if "thieu" not in s and "khong_do" in s)}


# ───────────────────────────── đọc dữ liệu thật ─────────────────────────────
def khoa_co_endnote(anh: dict | None, bay_gio: dt.datetime) -> tuple[set[str] | None, str]:
    """Khoá nguồn có bản ghi còn sống, đọc từ ảnh chụp ba nơi. Ảnh chụp vắng, cũ hay EndNote không đo được ⇒ (None, lý do)."""
    if not anh:
        return None, "chưa có ảnh chụp ba nơi"
    en = anh.get("endnote") or {}
    if not en.get("do_duoc"):
        return None, "EndNote không đo được: %s" % (en.get("ly_do") or "không rõ lý do")
    try:
        luc = dt.datetime.fromisoformat(str(anh.get("do_luc")))
        if luc.tzinfo is None:
            luc = luc.astimezone()
        tuoi = (bay_gio - luc).total_seconds() / 3600
    except ValueError:
        return None, "ảnh chụp ba nơi không ghi giờ đo"
    if tuoi > HAN_ANH_CHUP_GIO:
        return None, "ảnh chụp ba nơi đã %d giờ tuổi" % tuoi
    b = anh.get("bang") or {}
    return ({h["khoa"] for h in b.get("hang") or [] if h.get("endnote") == "co"} | set(b.get("mo_nhanh") or {})), ""


def ap_dung_theo_bang(anh: dict | None, do_duoc: bool) -> dict[str, list[dict]] | None:
    """{tên tệp dashboard: hàng ảnh chụp của các nguồn «Áp dụng» thuộc bảng}. `do_duoc` = kết luận của `khoa_co_endnote` trên cùng ảnh chụp."""
    if not anh or not do_duoc:
        return None
    ra: dict[str, list[dict]] = {}
    for h in (anh.get("bang") or {}).get("hang") or []:
        for ten in h.get("chu_de") or []:
            ra.setdefault(str(ten), []).append(h)
    return ra


def nguon_cua(X, items: list, gop_doi: dict | None = None) -> list[dict]:
    """`gop_doi` = {DOI: PMID} trong manifest vault: mục chỉ ghi DOI mà bài đó có PMID thì ảnh chụp ba nơi giữ khoá PMID, nên phải so bằng PMID
    (26/12/2026: hai hướng dẫn KDIGO có đủ trong EndNote vẫn bị báo thiếu vì so bằng khoá DOI)."""
    gop = {str(k).lower(): str(v) for k, v in (gop_doi or {}).items()}
    ra = []
    for it in items:
        q = str((it or {}).get("decision") or "").strip().lower() if isinstance(it, dict) else ""
        if q not in ("apply", "consider"):
            continue
        pmid, doi = X.dinh_danh_muc(it)
        pmid = pmid or gop.get(str(doi or "").lower(), "")
        if pmid or doi:
            ra.append({"khoa": ("pmid:" + pmid) if pmid else ("doi:" + doi), "dinh_danh": [x for x in (pmid, doi) if x], "decision": q})
    return ra


def chi_co_o_endnote(dash_dir: Path) -> dict:
    """Thư mục EndNote có bài thật mà chưa gắn vấn đề nào, theo phiếu tháng mới nhất. Không có phiếu ⇒ không đo được."""
    for p in sorted((dash_dir / "derivatives").glob("CAP-NHAT-THANG-THU-MUC_*.json"), reverse=True):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        return {"do_duoc": True, "phieu": p.name, "sinh_luc": d.get("sinh_luc"),
                "thu_muc": [{"ten": t.get("ten"), "so_bai": t.get("so_bai")} for t in d.get("thu_muc") or []
                            if t.get("nhom") == "c" and t.get("phu_loai") == "noi_dung_that"]}
    return {"do_duoc": False, "ly_do": "chưa có phiếu tháng nào", "thu_muc": []}


def ra_dinh_ky(goc: Path, CN) -> dict:
    """Mọi thư mục EndNote có bài đã có trong phiếu rà định kỳ chưa. Cây lấy từ ảnh chụp mà vault dùng, nên số này đúng bằng nhãn bác sĩ thấy."""
    cu = CN.phieu_moi_nhat(goc / "EBM-Dashboards")
    if cu is None:
        return {"do_duoc": False, "ly_do": "chưa có phiếu tháng nào đọc được thư viện EndNote"}
    d = cu[1]
    tm = [t for t in d.get("thu_muc") or [] if isinstance(t, dict)]
    try:
        cay = json.loads((goc / "state" / "endnote-cay-chuyen-khoa.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cay = None
    chua = CN.thu_muc_chua_vao(cay, d)
    return {"do_duoc": chua is not None, "ly_do": "" if chua is not None else "không đọc được ảnh chụp cây thư mục EndNote", "phieu": cu[0].name,
            "sinh_luc": d.get("sinh_luc"), "so_thu_muc": len(tm), "chua_vao": chua or [],
            "cho_quet": sorted({str(c.get("watchlist")) for t in tm for c in t.get("cho_quet") or [] if isinstance(c, dict)})}


def du_lieu_hinh_anh(goc: Path, X, da_doc: dict) -> dict:
    """Đọc một lần cho cả sổ: bảng nối (repo), ảnh từng mục của bản hiện hành, hồ sơ và băm từng tệp ảnh đang dùng, PMID nguồn ảnh đã bị rút."""
    HA = _nap("obsidian_hinh_anh", "obsidian_hinh_anh.py")
    ra: dict = {"noi": None, "khong_can": {}, "kho": {}, "anh": None, "da_rut": None, "ly_do": ""}
    for ten, (_sha, d, _loi) in da_doc.items():
        muc = {str(i["id"]): [str(a["file"]) for a in i["images"] if isinstance(a, dict) and a.get("file")]
               for i in (d or {}).get("items") or [] if isinstance(i, dict) and i.get("id") and isinstance(i.get("images"), list) and i["images"]}
        if muc:
            ra["kho"][HA.goc_slug(X.slug_chu_de(ten))] = muc
    try:
        chu = (REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8")
        ra["noi"], ra["khong_can"] = HA.doc_noi(chu), HA.doc_khong_can(chu)
    except (OSError, ValueError, AttributeError, TypeError) as e:
        ra["ly_do"] = "không đọc được sync/%s: %s" % (HA.TEN_TEP_NOI, str(e)[:120])
    dash = goc / "EBM-Dashboards"
    so = HA.doc_so_anh(dash)
    if so is not None:
        ra["anh"] = {}
        for t in {t for m in ra["kho"].values() for ds in m.values() for t in ds}:
            h = so.get(t) if isinstance(so.get(t), dict) else {}
            try:
                loi = "" if h.get("sha256") and HA.sha256_tep(dash / HA.THU_MUC_GOC / t) == h["sha256"] else "khác băm đã ghi" if h else "chưa có trong sổ"
            except OSError:
                loi = "mất tệp"
            ra["anh"][t] = {"loi": loi, "pmid": str(h.get("pmid") or "")}
    try:
        SX = _nap("_sxm_sdp", "so_xac_minh_nguon.py")
        muc = json.loads((dash / SX.SO.name).read_text(encoding="utf-8"))["muc"]
        ra["da_rut"] = {k.split(":", 1)[1] for k, bg in muc.items() if k.startswith("pmid:") and SX._la_duong_tinh(bg)}
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        pass
    return ra


def hinh_anh_ba_noi(bang: dict | None, hien_hanh: dict, manifest: dict | None, cay: dict | None, mat_tien: str | None, duong_chung: str, thu_muc_vd: str,
                    benh: dict | None = None) -> dict:
    """Bác sĩ có NHÌN THẤY phần hình ảnh ở từng nơi không. Trục `hinh_anh` chỉ đo dữ liệu đã nối; đo 26/12/2026 trục đó đủ 142/142 mà bác sĩ không thấy
    gì, vì chín bảng mang tên như một bệnh thường và trang đầu không có đường tới. `bang` = `obsidian_hinh_anh.doc_bang`; `hien_hanh` = {bảng bỏ
    ngày: tệp}; `cay` = ảnh chụp cây EndNote; `mat_tien` = chữ của Antifacts.html; `benh` = `noi_hinh_anh_endnote.cap_thieu` (bài hình ảnh chưa vào nhóm bệnh). Đầu vào
    None ⇒ nơi đó «không đo được», không phải «thiếu»."""
    ra: dict = {"so_bang": len(hien_hanh), "chua_khai": None if bang is None else sorted(set(hien_hanh) - set(bang))}
    ds = {k: v["ten"] for k, v in (bang or {}).items() if k in hien_hanh}
    tep = (manifest or {}).get("tep")
    co_bang = bang is not None
    ra["obsidian"] = {"do_duoc": co_bang and isinstance(tep, dict)}
    if ra["obsidian"]["do_duoc"]:
        ra["obsidian"].update(trang_chung=duong_chung in tep, thieu=sorted(t for t in ds.values() if "%s/%s.md" % (thu_muc_vd, t) not in tep))
    ra["endnote"] = {"do_duoc": co_bang and bool((cay or {}).get("do_duoc"))}
    if ra["endnote"]["do_duoc"]:
        uu = {u: c.get("ten") for c in cay.get("chuyen_khoa") or [] for u in c.get("nhom") or []}
        nhom = {_nfc(n.get("ten")): uu.get(n.get("uuid")) for n in cay.get("nhom") or []}
        ra["endnote"].update(thieu=sorted(t for t in ds.values() if "EBM · " + t not in nhom),
                             ngoai_bo=sorted(t for t in ds.values() if "EBM · " + t in nhom and not nhom["EBM · " + t]),
                             benh=None if benh is None else {"luot": sum(map(len, benh["cap"].values())), "nhom": sorted(benh["cap"])})
    ra["mat_tien"] = {"do_duoc": mat_tien is not None}
    if mat_tien is not None:
        ra["mat_tien"].update(thieu=sorted(f for f in hien_hanh.values() if f not in mat_tien))
    return ra


def _nfc(s) -> str:
    return unicodedata.normalize("NFC", str(s or "")).strip()


def doc_hinh_anh_ba_noi(goc: Path, X, manifest: dict | None, da_doc: dict, nhom_cua: dict | None = None) -> dict:
    HA = _nap("obsidian_hinh_anh", "obsidian_hinh_anh.py")
    try:
        bang = HA.doc_bang((REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8"))
    except (OSError, ValueError, AttributeError, TypeError):
        bang = None
    try:
        cay = _nap("_cay_sdp", "cay_chuyen_khoa_endnote.py").doc_tep(goc)
    except Exception:  # noqa: BLE001
        cay = None
    try:
        mat_tien = (goc / "Antifacts.html").read_text(encoding="utf-8", errors="replace")
    except OSError:
        mat_tien = None
    hh = {HA.goc_slug(X.slug_chu_de(t)): t for t in da_doc if HA.la_bang(X.slug_chu_de(t))}
    benh = None
    if (cay or {}).get("do_duoc") and nhom_cua:                                      # máy chưa khai nhóm nào ⇒ không đo được, không phải «đủ»
        try:
            NH = _nap("_noi_ha_sdp", "noi_hinh_anh_endnote.py")
            benh = NH.cap_thieu(HA.doc_noi((REPO / "sync" / HA.TEN_TEP_NOI).read_text(encoding="utf-8")),
                                NH.muc_cua({t: v[1] for t, v in da_doc.items()}, X.slug_chu_de, HA), nhom_cua, cay)
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            benh = None
    return hinh_anh_ba_noi(bang, hh, manifest, cay, mat_tien, X.DUONG_HINH_ANH, X.VD.THU_MUC, benh)


def con_so_khuyen_cao(goc: Path, X, da_doc: dict) -> dict:
    """Số khuyến cáo «Áp dụng» có con số, đã đối chiếu tới đâu (`con_so_khuyen_cao.do`); hỏng hay vắng sổ ⇒ {"ly_do": …}, sổ độ phủ vẫn lập."""
    try:
        cs = _nap("con_so_khuyen_cao", "con_so_khuyen_cao.py")
        so = cs.doc_so(goc)
        if so is None:
            return {"ly_do": "không đọc được EBM-Dashboards/%s" % cs.TEN_SO}
        return cs.do([(X.slug_chu_de(t), d.get("items") or []) for t, (_sha, d, _loi) in sorted(da_doc.items()) if d], so)
    except Exception as e:  # noqa: BLE001
        return {"ly_do": "%s: %s" % (type(e).__name__, str(e)[:160])}


def dong_ra_dinh_ky(r: dict) -> list[str]:
    if not r["do_duoc"]:
        return ["Rà định kỳ thư mục EndNote: ⚪ không đo được (%s)" % r["ly_do"]]
    ra = ["Rà định kỳ thư mục EndNote (%s, đo %s): %d thư mục · chưa vào phiếu %d%s · bản tổng hợp chờ lượt quét kế tiếp ở %d chủ đề giám sát" % (
        r["phieu"], str(r["sinh_luc"])[:16].replace("T", " "), r["so_thu_muc"], len(r["chua_vao"]),
        (" — " + ", ".join("%s (%d bài)" % (x["ten"], x["so_bai"]) for x in r["chua_vao"])) if r["chua_vao"] else "", len(r["cho_quet"]))]
    if r["chua_vao"]:
        ra.append("    ⇒ python3 tools/cap_nhat_thang_thu_muc_endnote.py --ghi")
    return ra


def chi_co_o_obsidian(X, manifest: dict | None, hien_hanh: set[str]) -> list[str] | None:
    if manifest is None:
        return None
    co = {X.lat_cat(t) for t in hien_hanh}
    return sorted({X.lat_cat(t) for t, r in (manifest.get("nguon") or {}).items() if r.get("trang_thai") == "xuat"} - co)


# Cùng MỘT văn bản đăng ở nhiều tạp chí: mỗi nơi một PMID và DOI, PubMed không nối các bản với nhau. Thẻ tuần dẫn bản này mà dashboard dẫn bản
# kia thì vẫn là đã vào. Chỉ thêm nhóm khi tên bài trên PubMed trùng nhau (năm bản dưới đây đối chiếu ngày 23/12/2026).
BAI_SONG_SONG = (
    ("42370864", "42366997", "42366993", "10.1016/j.jacc.2026.05.036", "10.1161/cir.0000000000001455", "10.1093/eurheartj/ehag500"),
    ("42742157", "42747450", "10.2337/dci26-0122", "10.1007/s00125-026-06833-z"),
)


def ma_cua_the(t: dict) -> set[str]:
    """Mọi PMID và DOI chỉ đúng bài của thẻ, gồm cả bản đăng song song ở tạp chí khác."""
    ma = {t["pmid"], t["doi"]} - {""}
    return ma.union(*(n for n in BAI_SONG_SONG if ma & set(n)))


def the_da_duyet(goc: Path) -> list[dict] | None:
    """Thẻ gói tuần mà quyết định SAU CÙNG của bác sĩ là ✓, kèm PMID/DOI đầu tiên trong khối thẻ. Sổ duyệt vắng ⇒ []; không đọc được ⇒ None."""
    so = goc / "state" / "duyet-the-tuan.jsonl"
    try:
        duyet = _nap("_gdt_sdp", "ghi_duyet_the_tuan.py").doc_so(so) if so.exists() else {}
        khoi: dict[str, str] = {}
        for g in sorted((goc / "queue").glob("tuan-*.md")) if duyet else []:
            for k in re.split(r"(?=\[W\d{1,2}-\d{2}\])", g.read_text(encoding="utf-8", errors="replace")):
                m = re.match(r"\[(W\d{1,2}-\d{2})\]", k)
                if m and re.search(r"PMID|10\.\d{4,9}/", k):
                    khoi.setdefault(m.group(1), k)
    except (OSError, ValueError, KeyError, TypeError):
        return None
    ra = []
    for the, q in sorted(duyet.items()):
        if q.get("quyet_dinh") == "ap_dung":
            k = khoi.get(the, "")
            p, d = re.search(r"\bPMID[:\s]*(\d{1,9})\b", k), re.search(r"\b10\.\d{4,9}/(?:[^\s·|()\]»]|\([^\s()]*\))+", k)
            ra.append({"the": the, "ten": k.split("\n", 1)[0][len(the) + 2:].strip(" *")[:110], "pmid": p.group(1) if p else "",
                       "doi": d.group(0).rstrip(".,;").lower() if d else ""})
    return ra


def the_chua_vao(the: list[dict] | None, da_thay: set[str]) -> dict:
    """Thẻ ✓ mà không PMID hay DOI nào của nó có trong dashboard HIỆN HÀNH. Thẻ không mang mã thì không đối chiếu được, không đếm là đã vào."""
    if the is None:
        return {"do_duoc": False, "ly_do": "không đọc được sổ duyệt hoặc gói tuần", "tong": 0, "chua_vao": [], "khong_ma": []}
    return {"do_duoc": True, "tong": len(the), "chua_vao": [t for t in the if ma_cua_the(t) and not ma_cua_the(t) & da_thay],
            "khong_ma": [t["the"] for t in the if not t["pmid"] and not t["doi"]]}


def lap_so(goc: Path, bay_gio: dt.datetime, anh: dict | None) -> dict | None:
    """Đo mọi vấn đề hiện hành. None ⇒ không thấy kho dashboard (bản sao trần) — không đo được."""
    CN = _nap("_cntm_sdp", "cap_nhat_thang_thu_muc_endnote.py")
    X = _nap("_x_sdp", "xuat_obsidian.py")
    dash_dir = goc / "EBM-Dashboards"
    ban = CN.dashboards_moi_nhat(dash_dir) if dash_dir.is_dir() else {}
    if not ban:
        return None
    cdr = _nap("_cdr_sdp", "chu_de_resolver.py")
    TB = _nap("_tb_sdp", "kiem_trinh_bay_dashboard.py")
    du_lieu = cdr.nap_du_lieu(dash_dir)
    gio_tran = bay_gio.replace(tzinfo=None)
    bc = CN.doc_bao_cao_quet(dash_dir, goc / "logs", gio_tran)
    dat_luc = CN.quet_dat_gan_nhat(bc["bao_cao"]) if bc["bao_cao"] else None
    co, ly_do_en = khoa_co_endnote(anh, bay_gio)
    ch, _loi = CN.doc_cau_hinh_endnote()
    bo_qua = CN.bo_qua_cau_hinh(ch)
    try:
        manifest = X.doc_manifest(X.vault_mac_dinh()) or None
    except Exception:  # noqa: BLE001 — khai vault hỏng ⇒ trục Obsidian không đo được, các trục khác vẫn đo
        manifest = None
    vd = dash_dir / "tools" / "verify_dashboard.py"
    sha_cong = X.sha16(vd.read_bytes()) if vd.is_file() else ""
    try:
        cu = {p.name for p in _nap("_tdx_sdp", "tu_de_xuat_viec.py").liet_ke_dashboard_phai_sinh_loi_thoi(dash_dir)}
    except Exception:  # noqa: BLE001
        cu = None

    # Đọc MỘT lần mỗi tệp, song song: kho nằm trong OneDrive nên chờ đĩa là chính (đo 23/12/2026: 189 tệp, 22 giây CPU mà mất 125 giây).
    boc = X.nap_module(REPO / "tools" / "build_ban_doc_chung_cu.py", "ebm_obs_bd").extract_data

    duyet = the_da_duyet(goc)
    ma_duyet = {x for t in duyet or [] for x in ma_cua_the(t)}
    da_thay: set[str] = set()

    def doc(m: dict) -> tuple[str, str, dict | None, str]:
        tep = Path(m["tep"])
        try:
            tho = tep.read_bytes()
            thuong = tho.lower()
            da_thay.update(x for x in ma_duyet if re.search(rb"(?<![\w.])" + re.escape(x.encode()) + rb"(?!\w)", thuong))
            d = boc(tho.decode("utf-8"))
        except (SystemExit, OSError, ValueError) as e:
            return tep.name, "", None, "không đọc được dashboard: %s" % str(e)[:120]
        return (tep.name, X.sha16(tho), d, "") if isinstance(d, dict) else (tep.name, "", None, "khối DATA không phải đối tượng")

    with ThreadPoolExecutor(8) as ex:
        da_doc = {ten: (sha, d, loi) for ten, sha, d, loi in ex.map(doc, ban.values())}
    tach_ten = _nap("_dkcd_sdp", "dang_ky_chu_de.py").tach_ten

    theo_bang = ap_dung_theo_bang(anh, co is not None)
    ha = du_lieu_hinh_anh(goc, X, da_doc)
    goc_slug = _nap("obsidian_hinh_anh", "obsidian_hinh_anh.py").goc_slug
    van_de, bo = [], []
    for khoa, m in sorted(ban.items()):
        tep = Path(m["tep"])
        sha, data, loi = da_doc[tep.name]
        if data is None:
            bo.append({"tep": tep.name, "ly_do": loi, "hong": True})
            continue
        if data.get("meta", {}).get("kind") == "cong-cu" or not data.get("items") or X.la_mau_gia(data):
            bo.append({"tep": tep.name, "ly_do": "công cụ, bản mẫu hoặc bản không có thẻ chứng cứ", "hong": False})
            continue
        lat = (tach_ten(tep.name) or (khoa, khoa, ""))[0]
        gs = truc_giam_sat(cdr.resolve(lat, du_lieu))
        try:
            tb = TB.kiem(data)
        except Exception:  # noqa: BLE001
            tb = None
        ps = (_truc("khong_do", "không đo được bản phái sinh") if cu is None else
              _truc("thieu", "bản đọc hoặc Word vắng hay cũ hơn nội dung") if tep.name in cu else _truc("du"))
        van_de.append({"khoa": khoa, "tep": tep.name, "ngay": m["ngay"], "so_ban": len(m["cac_ban"]),
                       "hoi": gon_cau_hoi(str((data.get("meta") or {}).get("question") or (data.get("meta") or {}).get("title") or lat)),
                       "truc": {"giam_sat": gs, "quet": truc_quet(gs, dat_luc, CN.CUA_SO_UNG_VIEN_NGAY),
                                "obsidian": truc_obsidian(tep.name, sha, manifest),
                                "endnote": truc_endnote(nguon_cua(X, data["items"], (manifest or {}).get("gop_doi")), co, bo_qua, ly_do_en),
                                "toan_van": truc_toan_van(None if theo_bang is None else theo_bang.get(tep.name, []), ly_do_en),
                                "ban_viet": truc_ban_viet(None if theo_bang is None else theo_bang.get(tep.name, []), ly_do_en),
                                "chuan": truc_chuan(tep.name, sha, sha_cong, manifest, tb), "phai_sinh": ps,
                                "hinh_anh": truc_hinh_anh(goc_slug(X.slug_chu_de(tep.name)), ha["noi"], ha["khong_can"], ha["kho"], ha["anh"],
                                                          ha["da_rut"], ha["ly_do"])}})
    wl = list(du_lieu.get("watchlist") or [])
    return {"phien_ban": PHIEN_BAN, "do_luc": bay_gio.isoformat(timespec="seconds"), "cua_so_ngay": CN.CUA_SO_UNG_VIEN_NGAY,
            "tong_hop": tong_hop(van_de), "van_de": van_de, "khong_tinh": bo,
            "giam_sat": {"so_chu_de": len(wl), "chua_quet": None if du_lieu.get("loi") else CN.chu_de_chua_quet(wl, bc["bao_cao"])},
            "the_duyet": the_chua_vao(duyet, da_thay), "ra_dinh_ky": ra_dinh_ky(goc, CN), "con_so": con_so_khuyen_cao(goc, X, da_doc),
            "hinh_anh_ba_noi": doc_hinh_anh_ba_noi(goc, X, manifest, da_doc, (ch or {}).get("nhom_theo_chu_de")),
            "chi_o_endnote": chi_co_o_endnote(dash_dir),
            "chi_o_obsidian": chi_co_o_obsidian(X, manifest, {Path(m["tep"]).name for m in ban.values()})}


# ───────────────────────────── trình bày ─────────────────────────────
TIEU_DE_HINH = "CHẨN ĐOÁN HÌNH ẢNH — bác sĩ mở được ở đâu"      # ba SKILL chứng cứ chép nguyên khối này vào báo cáo (CHUAN-CHUNG mục 1b)


def dong_hinh_anh(so: dict) -> list[str]:
    """Khối hình ảnh cho báo cáo tuần và tháng: có bao nhiêu, nối tới đâu, ba nơi và mặt tiền có lối vào chưa, chủ đề giám sát đã quét chưa."""
    h = so["hinh_anh_ba_noi"]
    d = so["tong_hop"]["dem"]["hinh_anh"]
    bang = [v for v in so["van_de"] if "_HinhAnh_" in v["khoa"]]
    ra = [TIEU_DE_HINH, "  Hệ thống: %d bảng hình ảnh · %d vấn đề có ảnh thật · %d vấn đề đã ghi vì sao không cần · %d còn thiếu · ⚪ không đo được %d" % (
        h["so_bang"], d["du"] - sum(v["truc"]["hinh_anh"]["tt"] == "du" for v in bang), d["khong_ap"], d["thieu"], d["khong_do"])]
    if h["chua_khai"] is None:
        ra.append("  ⚪ không đọc được phần khai tên bảng (sync/hinh-anh-theo-van-de.json · bang)")
    elif h["chua_khai"]:
        ra.append("  ✗ bảng chưa khai tên «Chẩn đoán hình ảnh — …»: %s ⇒ khai ở sync/hinh-anh-theo-van-de.json · bang" % ", ".join(h["chua_khai"]))
    if bang:
        ra.append("  Giám sát: %d/%d bảng có chủ đề đang bật · %d/%d đã quét đạt trong %d ngày" % (
            sum(v["truc"]["giam_sat"]["tt"] == "du" for v in bang), len(bang), sum(v["truc"]["quet"]["tt"] == "du" for v in bang), len(bang), so["cua_so_ngay"]))
    ob, en, mt = h["obsidian"], h["endnote"], h["mat_tien"]

    def noi(ten: str, x: dict, loi: list[str], viec: str) -> None:
        ra.append("  %s: %s" % (ten, "⚪ không đo được" if not x["do_duoc"] else "✓ đủ lối vào" if not loi else "✗ %s ⇒ %s" % ("; ".join(loi), viec)))
    noi("Obsidian", ob, ([] if ob.get("trang_chung") else ["chưa có trang «00 Chẩn đoán hình ảnh»"]) + (
        ["%d bảng chưa có trang mang tên hình ảnh: %s" % (len(ob["thieu"]), ", ".join(ob["thieu"][:3]))] if ob.get("thieu") else []) if ob["do_duoc"] else [],
        "python3 tools/xuat_obsidian.py --phong-nen")
    noi("EndNote", en, (["%d nhóm chưa mang tên hình ảnh: %s" % (len(en["thieu"]), ", ".join(en["thieu"][:3]))] if en.get("thieu") else []) + (
        ["%d nhóm chưa vào bộ chuyên khoa: %s" % (len(en["ngoai_bo"]), ", ".join(en["ngoai_bo"][:3]))] if en.get("ngoai_bo") else []),
        "phiên có người đổi tên hoặc kéo nhóm trong EndNote, rồi python3 tools/cay_chuyen_khoa_endnote.py --ghi")
    if en["do_duoc"]:
        b = en.get("benh")
        noi("EndNote, bài hình ảnh trong nhóm bệnh", {"do_duoc": b is not None}, ["%d lượt bài chưa nằm trong %d nhóm bệnh: %s" % (
            b["luot"], len(b["nhom"]), ", ".join(b["nhom"][:3]))] if b and b["luot"] else [], "phiên có người chạy python3 tools/noi_hinh_anh_endnote.py --ap-dung")
    noi("Mặt tiền Antifacts", mt, ["thiếu %d bảng bản mới nhất: %s" % (len(mt["thieu"]), ", ".join(mt["thieu"][:3]))] if mt.get("thieu") else [],
        "python3 tools/build_antifacts.py")
    return ra


def dong_tom_tat(so: dict) -> list[str]:
    th = so["tong_hop"]
    ra = ["TỪNG VẤN ĐỀ — đo lúc %s" % so["do_luc"].replace("T", " "),
          "Vấn đề hiện hành: %d · đủ cả chín mặt %d · còn thiếu ít nhất một mặt %d · chỉ vướng phần không đo được %d"
          % (th["tong"], th["du_moi_truc"], th["co_thieu"], th["chi_khong_do"])]
    for t in TRUC:
        d = th["dem"][t]
        ra.append("  %s: đủ %d · thiếu %d · ⚪ không đo được %d%s" % (NHAN_TRUC[t], d["du"], d["thieu"], d["khong_do"],
                                                                   (" · không áp dụng %d" % d["khong_ap"]) if d["khong_ap"] else ""))
        thieu = [v for v in so["van_de"] if v["truc"][t]["tt"] == "thieu"]
        if t == "endnote":
            thieu.sort(key=lambda v: (-len(v["truc"][t]["thieu_ap_dung"]), -len(v["truc"][t]["thieu_can_nhac"])))
        for v in thieu[:TRAN_IN]:
            ra.append("    - %s: %s" % (v["tep"], v["truc"][t]["ly_do"]))
        if len(thieu) > TRAN_IN:
            ra.append("    … còn %d vấn đề nữa, xem bảng %s" % (len(thieu) - TRAN_IN, TEN_BANG))
        if thieu:
            ra.append("    ⇒ %s" % VIEC[t])
        kd = sorted({v["truc"][t]["ly_do"] for v in so["van_de"] if v["truc"][t]["tt"] == "khong_do"})
        if kd:
            ra.append("    ⚪ lý do: %s" % " · ".join(kd[:3]))
    cq = so["giam_sat"]["chua_quet"]
    if cq is None:
        ra.append("Chủ đề giám sát: ⚪ không đo được chủ đề nào chưa quét (không đọc được danh sách hoặc báo cáo quét)")
    else:
        ra.append("Chủ đề giám sát: %d đang bật · chưa có lượt quét đạt trong %d ngày: %d%s"
                  % (so["giam_sat"]["so_chu_de"], so["cua_so_ngay"], len(cq), (" — " + ", ".join(cq[:TRAN_IN])) if cq else ""))
    ra += dong_hinh_anh(so) if so.get("hinh_anh_ba_noi") else []
    ra += dong_ra_dinh_ky(so["ra_dinh_ky"])
    cs = so["con_so"]
    ra.append("Con số của khuyến cáo: ⚪ không đo được (%s)" % cs["ly_do"] if cs.get("ly_do") else
              _nap("con_so_khuyen_cao", "con_so_khuyen_cao.py").cau_do(cs))
    td = so["the_duyet"]
    if not td["do_duoc"]:
        ra.append("Thẻ bác sĩ đã duyệt ✓: ⚪ không đo được (%s)" % td["ly_do"])
    else:
        ra.append("Thẻ bác sĩ đã duyệt ✓: %d · chưa có trong dashboard hiện hành nào: %d%s" % (
            td["tong"], len(td["chua_vao"]), (" — " + ", ".join(t["the"] for t in td["chua_vao"])) if td["chua_vao"] else ""))
        if td["chua_vao"]:
            ra.append("    ⇒ phiên có người đọc toàn văn rồi dựng bản nối tiếp cho vấn đề tương ứng, hoặc ghi lý do không đưa vào")
        if td["khong_ma"]:
            ra.append("    ⚪ thẻ không mang PMID hay DOI nên không đối chiếu được: %s" % ", ".join(td["khong_ma"]))
    en = so["chi_o_endnote"]
    if not en["do_duoc"]:
        ra.append("Chỉ có trong EndNote: ⚪ không đo được (%s)" % en["ly_do"])
    else:
        ra.append("Chỉ có trong EndNote, hệ chưa có vấn đề tương ứng (theo %s): %d thư mục%s"
                  % (en["phieu"], len(en["thu_muc"]), (" — " + ", ".join("%s (%s bài)" % (x["ten"], x["so_bai"]) for x in en["thu_muc"][:TRAN_IN]))
                     if en["thu_muc"] else ""))
    ob = so["chi_o_obsidian"]
    ra.append("Chỉ còn trong Obsidian, hệ không còn bản nào: %s" % ("⚪ không đo được" if ob is None else len(ob)))
    hong = [b for b in so["khong_tinh"] if b["hong"]]
    if hong:
        ra.append("⚪ Không đọc được %d dashboard: %s" % (len(hong), ", ".join(b["tep"] for b in hong[:TRAN_IN])))
    return ra


def dong_so_sanh(cu: dict | None, moi: dict) -> list[str]:
    """So với lần đo trước (lượt tháng đo TRƯỚC khi làm và SAU khi làm; lượt tuần so với tuần trước). Vấn đề vừa rơi khỏi mức đủ nêu tên."""
    try:
        d0, d1 = cu["tong_hop"], moi["tong_hop"]
        chung = [t for t in TRUC if t in d0["dem"]]
        # Sổ lập trước khi thêm mặt đo thì «đủ mọi mặt» của hai lần không cùng nghĩa: không so hai con số ấy, chỉ so từng mặt có ở cả hai.
        dau = ("đủ cả chín mặt %d → %d" % (d0["du_moi_truc"], d1["du_moi_truc"]) if len(chung) == len(TRUC)
               else "lần trước đo %d mặt nên không so tổng (nay đủ cả chín mặt %d)" % (len(d0["dem"]), d1["du_moi_truc"]))
        ra = ["So với lần đo %s: %s; số vấn đề thiếu: %s" % (str(cu["do_luc"])[:16].replace("T", " "), dau,
            " · ".join("%s %d → %d" % (NHAN_TRUC[t], d0["dem"][t]["thieu"], d1["dem"][t]["thieu"]) for t in chung))]
        truoc = {v["khoa"]: v["truc"] for v in cu["van_de"]}
        for t in TRUC:
            roi = [v["tep"] for v in moi["van_de"] if v["truc"][t]["tt"] == "thieu" and (truoc.get(v["khoa"]) or {}).get(t, {}).get("tt") == "du"]
            if roi:
                ra.append("  vừa thiếu «%s»: %s%s" % (NHAN_TRUC[t], ", ".join(roi[:TRAN_IN]), " …" if len(roi) > TRAN_IN else ""))
        return ra
    except (KeyError, TypeError):
        return []


DAU = {"du": "✓", "thieu": "✗", "khong_do": "⚪", "khong_ap": "–"}


def bang_md(so: dict) -> str:
    def o(s) -> str:
        return re.sub(r"\s+", " ", str(s)).replace("|", "\\|")
    dong = ["# Sổ độ phủ từng vấn đề của hệ chứng cứ", "",
            "Đo lúc %s. Dấu: ✓ đủ · ✗ thiếu · ⚪ không đo được · – không áp dụng. Tệp này do `tools/so_do_phu_van_de.py` sinh lại mỗi lượt tuần"
            " và lượt tháng, sửa tay sẽ mất." % so["do_luc"].replace("T", " "), "", "## Tóm tắt", "", "```text"]
    dong += dong_tom_tat(so) + ["```", "", "## Từng vấn đề", "",
                                "| Vấn đề | Ngày bản | " + " | ".join(NHAN_TRUC[t] for t in TRUC) + " | Còn thiếu gì |",
                                "|---|---|" + "---|" * len(TRUC) + "---|"]
    for v in sorted(so["van_de"], key=lambda v: (-sum(1 for x in v["truc"].values() if x["tt"] == "thieu"), v["khoa"])):
        ngay = "%s/%s/%s" % (v["ngay"][6:], v["ngay"][4:6], v["ngay"][:4])
        con = "; ".join(v["truc"][t]["ly_do"] for t in TRUC if v["truc"][t]["tt"] == "thieu")
        dong.append("| %s | %s | %s | %s |" % (o(v["hoi"]), ngay, " | ".join(DAU[v["truc"][t]["tt"]] for t in TRUC), o(con) or "đủ"))
    bu = sorted((v for v in so["van_de"] if v["truc"]["endnote"]["tt"] == "thieu"),
                key=lambda v: (-len(v["truc"]["endnote"]["thieu_ap_dung"]), -len(v["truc"]["endnote"]["thieu_can_nhac"])))
    if bu:
        dong += ["", "## Lệnh bù EndNote, vấn đề thiếu nhiều nhất đi trước", "",
                 "Chạy trong phiên Claude có người, khi EndNote đang mở; lệnh dưới là chạy khô, thêm `--ap-dung` để nạp thật.", "", "```bash"]
        dong += ["python3 tools/nap_endnote_chu_de.py --file EBM-Dashboards/%s" % v["tep"] for v in bu] + ["```"]
    if so["the_duyet"]["chua_vao"]:
        dong += ["", "## Thẻ bác sĩ đã duyệt mà chưa vào dashboard hiện hành nào", "", "| Thẻ | Nội dung | Mã nguồn |", "|---|---|---|"]
        dong += ["| %s | %s | %s |" % (t["the"], o(t["ten"]), o(" · ".join(x for x in ("PMID " + t["pmid"] if t["pmid"] else "", t["doi"]) if x)))
                 for t in so["the_duyet"]["chua_vao"]]
    en = so["chi_o_endnote"]
    dong += ["", "## Thư mục EndNote có bài mà hệ chưa có vấn đề tương ứng", ""]
    dong += (["- %s — %s bài" % (o(x["ten"]), x["so_bai"]) for x in en["thu_muc"]] or ["Không có."]) if en["do_duoc"] else ["⚪ Không đo được."]
    if so["chi_o_obsidian"]:
        dong += ["", "## Vấn đề chỉ còn trong Obsidian", ""] + ["- %s" % o(x) for x in so["chi_o_obsidian"]]
    return "\n".join(dong + ["", "Cần bác sĩ kiểm chứng.", ""])


def _ghi_nguyen_tu(tep: Path, chu: str) -> None:
    tep.parent.mkdir(parents=True, exist_ok=True)
    fd, tam = tempfile.mkstemp(prefix="." + tep.name + ".", dir=str(tep.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(chu)
        os.replace(tam, tep)
    finally:
        if os.path.exists(tam):
            os.unlink(tam)


def bu_phieu(goc: Path, bay_gio: dt.datetime) -> str:
    """Đo lại phiếu rà định kỳ khi cần; trả một dòng nói đã làm gì, "" khi phiếu còn đúng. Hỏng ⇒ dòng ⚪, không cản việc lập sổ."""
    try:
        CN = _nap("_cntm_sdp", "cap_nhat_thang_thu_muc_endnote.py")
        dash_dir = goc / "EBM-Dashboards"
        cu = CN.phieu_moi_nhat(dash_dir)
        gio_tran = bay_gio.replace(tzinfo=None)
        quet = CN.quet_dat_gan_nhat(CN.doc_bao_cao_quet(dash_dir, goc / "logs", gio_tran)["bao_cao"])
        vi = CN.can_do_lai(cu[1] if cu else None, ra_dinh_ky(goc, CN).get("chua_vao"), max(quet.values(), default=None), gio_tran)
        if not vi:
            return ""
        xong, chu = CN.do_lai_phieu(dash_dir, gio_tran)
        return ("Đã đo lại phiếu rà định kỳ (%s): %s" if xong else "Phiếu rà định kỳ cần đo lại (%s): ⚪ chưa đo được — %s") % (vi, chu)
    except Exception as e:  # noqa: BLE001
        return "Phiếu rà định kỳ: ⚪ không đo lại được — %s: %s" % (type(e).__name__, str(e)[:160])


def chay(goc: Path, bay_gio: dt.datetime, anh: dict | None, *, ghi: bool, ra=print) -> dict | None:
    """Lập sổ, in tóm tắt, ghi hai tệp. Người gọi: `doi_chieu_ba_noi --ghi` và CLI dưới. Lượt có ghi đo lại phiếu rà định kỳ TRƯỚC khi lập sổ."""
    if ghi and (goc / "EBM-Dashboards").is_dir():
        d = bu_phieu(goc, bay_gio)
        if d:
            ra(d)
    so = lap_so(goc, bay_gio, anh)
    if so is None:
        ra("TỪNG VẤN ĐỀ: ⚪ KHÔNG ĐO ĐƯỢC — không thấy kho EBM-Dashboards")
        return None
    try:
        cu = json.loads((goc / "state" / TEN_SO).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cu = None
    for d in dong_tom_tat(so) + dong_so_sanh(cu, so):
        ra(d)
    if ghi:
        _ghi_nguyen_tu(goc / "state" / TEN_SO, json.dumps(so, ensure_ascii=False, indent=1) + "\n")
        bang = goc / "EBM-Dashboards" / "derivatives" / TEN_BANG
        _ghi_nguyen_tu(bang, bang_md(so))
        ra("đã ghi %s" % bang)
    return so


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sổ độ phủ từng vấn đề của hệ chứng cứ ở ba nơi (chỉ đọc)")
    ap.add_argument("--ghi", action="store_true", help="ghi state/%s và derivatives/%s" % (TEN_SO, TEN_BANG))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--goc", help="gốc dữ liệu (mặc định: gốc repo này)")
    a = ap.parse_args(argv)
    goc = Path(a.goc).expanduser() if a.goc else REPO
    DC = _nap("_dc_sdp", "doi_chieu_ba_noi.py")
    anh = DC.doc_anh_chup(goc / "state" / DC.TEP_ANH_CHUP.name)
    so = chay(goc, dt.datetime.now().astimezone(), anh, ghi=a.ghi, ra=(lambda *_: None) if a.json else print)
    if so is None:
        return 2
    if a.json:
        print(json.dumps(so, ensure_ascii=False, indent=1))
    th = so["tong_hop"]
    return 1 if th["co_thieu"] else 2 if th["chi_khong_do"] else 0


if __name__ == "__main__":
    sys.exit(main())
