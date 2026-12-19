#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SOẠN GÓI HÒM THƯ CLAUDE DUET — đường GHI duy nhất từ Claude Duet (đám mây) vào Obsidian + EndNote (18/12/2026).

Bác sĩ yêu cầu 18/12/2026: «giải quyết vấn đề Claude Duet có quyền ghi và đọc Obsidian và Endnote». Ràng buộc đã có hiệu lực:
  • «Mac ghi vault» (12/12/2026): máy Mac «Dr Luân BV175» là nơi DUY NHẤT ghi vault; EndNote chỉ ghi trên Mac, qua khoá ghi.
  • «Bản đồ vấn đề và khoảng trống, Vòng khoảng trống và tất cả vấn đề phải được đồng bộ» (12/12/2026) ⇒ không ghi lẻ từng trang.
  • «Chỉ thực hiện tác vụ khi bác sĩ yêu cầu lúc đó; không tự động» (14/12/2026) ⇒ không có lịch nền nào tự áp gói.

Vì vậy Claude Duet KHÔNG ghi thẳng tệp vault hay thư viện EndNote. Nó GHI một gói `ebm.hop_thu_duet/1` vào hòm thư trên OneDrive
(`Claude AI/EBM-HopThu-Duet/vao/<mã gói>.json`); trên Mac, lệnh một chạm `Ap Hop Thu Claude Duet.command` (bác sĩ tự bấm, hoặc
Claude Duet bấm hộ khi bác sĩ cho phép dùng máy) chạy giao dịch của `tools/nhan_hop_thu_duet.py` (kiểm · xác minh · đối chiếu ba
nơi · sinh lại vault MỘT lần cho cả họ trang khoảng trống) rồi `tools/nap_endnote_chu_de.py --hop-thu` (nạp EndNote qua khoá ghi).

Công cụ này chỉ SOẠN và KIỂM TRƯỚC gói, bằng ĐÚNG hàm kiểm của bên nhận (`nhan_hop_thu_duet.kiem_goi`, `xac_minh`) — một luật cho
hai đầu, không có bộ kiểm thứ hai lệch luật. Nó không ghi OneDrive, không ghi vault, không ghi EndNote, không gọi API trả phí.
  ① dựng gói: schema đóng, mã gói `DUET-YYYYMMDD-<8 hex băm nội dung>` (cùng nội dung ⇒ cùng mã ⇒ bên nhận coi là trùng, gửi lại
     không sinh bản thứ hai), `nguon` = «Claude Duet», `tao_luc` theo giờ Việt Nam.
  ② kiểm khuôn + PII bằng `kiem_goi` (bộ quét `obsidian_quet_pii`); có danh mục (manifest vault, sổ khoảng trống tải từ OneDrive)
     thì xét luôn chủ đề và mã khoảng trống — không có ⇒ «Mac sẽ xét», KHÔNG báo xanh giả.
  ③ `--xac-minh`: tra PubMed esummary / Crossref MIỄN PHÍ (cùng hàm của bên nhận): định danh giả ⇒ từ chối ngay ở đám mây.
  ④ in gói (stdout) hoặc ghi `<thư mục>/<mã gói>.json` (`--ra`) — thư mục CỤC BỘ của phiên; đẩy lên OneDrive là bước riêng,
     chỉ khi bác sĩ đồng ý.
Mã thoát: 0 gói dùng được (đủ xanh, hoặc chỉ còn phần Mac sẽ xét) · 1 gói bị từ chối · 2 tham số sai.
Tên tệp = mã gói (không bao giờ chứa tên người). Lý do từ chối không chép giá trị tự do của gói.

ĐƯỜNG ĐỌC (không cần công cụ, ghi ở đây để phiên sau khỏi dò lại — đều CHỈ ĐỌC qua kết nối OneDrive):
  • vault: `Obsidian Vault/` (ghi chú sinh + `.ebm-manifest.json`); trang «05 Claude Duet/» cho kết quả nhận gói.
  • trạng thái máy: `Claude AI/state/` — `hop-thu-duet.json` (sổ hòm thư), `so-khoang-trong.json` (sổ I0, có khi cờ I0 bật),
    `vong-khoang-trong.json`, `doi-chieu-ba-noi.json`, `endnote-cay-chuyen-khoa.json`, `endnote-anh-chup.json` (I5, khi cờ bật).
  • EndNote: KHÔNG tải `.enl`/`.Data` lên đám mây để đọc (thư viện đang mở trên Mac; bản đọc dở có thể lệch) — đọc qua các ảnh
    chụp chỉ-đọc ở `state/` do Mac sinh.

Dùng:
  python3 tools/soan_goi_duet.py --chu-de "<slug chủ đề>" --ma-van-de "<tên hồ sơ vấn đề>" --pmid 123 456 [--xac-minh] [--ra DIR]
  python3 tools/soan_goi_duet.py --chu-de … --ma-khoang-trong KT-0123456789 --doi 10.1000/x --manifest m.json --so-kt so.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(__file__).resolve().parents[1]
NGUON = "Claude Duet"
GIO_VN = dt.timezone(dt.timedelta(hours=7))
THU_MUC_CHU_DE = "03 Chủ đề"
MA_DUNG_DUOC, MA_TU_CHOI, MA_THAM_SO = 0, 1, 2


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


H = _nap("_nhan_hop_thu_soan_goi", "nhan_hop_thu_duet.py")


def dung_goi(chu_de: str, *, ma_khoang_trong=(), ma_van_de=(), pmid=(), doi=(), ghi_chu: str = "",
             bay_gio: dt.datetime | None = None) -> dict:
    """Gói `ebm.hop_thu_duet/1` — hàm thuần. Mã gói băm NỘI DUNG (bỏ mã + giờ, đúng `bam_goi` của bên nhận) ⇒ cùng nội dung gửi lại
    cho cùng mã. Trích dẫn theo thứ tự PMID rồi DOI; trùng do bên nhận gộp."""
    bay_gio = (bay_gio or dt.datetime.now(GIO_VN)).astimezone(GIO_VN)
    trich = [{"pmid": str(p).strip()} for p in pmid if str(p).strip()] + [{"doi": str(d).strip()} for d in doi if str(d).strip()]
    goi = {"schema": H.SCHEMA, "ma_goi": "", "chu_de": str(chu_de or "").strip(),
           "ma_khoang_trong": [str(x).strip() for x in ma_khoang_trong if str(x).strip()],
           "ma_van_de": [str(x).strip() for x in ma_van_de if str(x).strip()],
           "trich_dan": trich, "ghi_chu": str(ghi_chu or "").strip(), "nguon": NGUON,
           "tao_luc": bay_gio.isoformat(timespec="minutes")}
    goi["ma_goi"] = "DUET-%s-%s" % (bay_gio.strftime("%Y%m%d"), H.bam_goi(goi)[:8])
    return goi


def chu_de_tu_manifest(mf: dict | None) -> set | None:
    """Tên ghi chú «03 Chủ đề/*» theo manifest vault (`.ebm-manifest.json`, khoá `tep`) — đúng cách bên nhận dựng danh mục."""
    if not isinstance(mf, dict) or not isinstance(mf.get("tep"), dict):
        return None
    return {Path(r).stem for r in mf["tep"] if str(r).startswith(THU_MUC_CHU_DE + "/")}


def kiem_truoc(goi: dict, nc: dict | None = None, tra_pm=None, tra_cr=None) -> dict:
    """Kiểm gói như bên nhận sẽ kiểm. Trả {"ket_luan" ∈ dung_duoc|tu_choi, "trang_thai", "ly_do", "phan_mac_se_xet": [..]}.

    `nc` None ⇒ không có danh mục ⇒ bên nhận trả CHỜ với lý do danh mục: coi là «dùng được, Mac sẽ xét chủ đề/mã» — không bao giờ
    gọi đó là đã qua cổng chủ đề. Lý do CHỜ không thuộc danh mục (ví dụ không nạp được bộ quét PII) ⇒ TỪ CHỐI ở đám mây (fail-closed:
    không gửi gói chưa quét PII)."""
    nc = nc if nc is not None else {"chu_de": None, "kt": None, "van_de": None}
    k = H.kiem_goi(goi, nc)
    mac: list[str] = []
    if k["trang_thai"] == H.TT_CHO:
        danh_muc = [x for x in k["ly_do"] if "danh mục" in x or "sổ khoảng trống" in x]
        if len(danh_muc) != len(k["ly_do"]):
            return {"ket_luan": "tu_choi", "trang_thai": k["trang_thai"], "ly_do": k["ly_do"], "phan_mac_se_xet": []}
        mac = list(k["ly_do"])
        # vẫn xác minh định danh ở đám mây: dựng bản «hợp lệ» tạm của chính gói để dùng đúng hàm xac_minh của bên nhận
        k = dict(k, trang_thai=H.TT_HOP_LE, goi=_chuan_tam(goi))
    if k["trang_thai"] == H.TT_TU_CHOI:
        return {"ket_luan": "tu_choi", "trang_thai": k["trang_thai"], "ly_do": k["ly_do"], "phan_mac_se_xet": []}
    if tra_pm is not None or tra_cr is not None:
        ket = [k]
        H.xac_minh(ket, tra_pm or H.khong_mang, tra_cr or H.khong_mang)
        k = ket[0]
        if k["trang_thai"] == H.TT_TU_CHOI:
            return {"ket_luan": "tu_choi", "trang_thai": k["trang_thai"], "ly_do": k["ly_do"], "phan_mac_se_xet": []}
        if k["trang_thai"] == H.TT_CHO:
            mac += k["ly_do"]
    else:
        mac.append("chưa xác minh PMID/DOI ở đám mây (thêm --xac-minh) — Mac sẽ xác minh")
    return {"ket_luan": "dung_duoc", "trang_thai": k["trang_thai"], "ly_do": [], "phan_mac_se_xet": mac}


def _chuan_tam(goi: dict) -> dict:
    """Trích dẫn chuẩn hoá theo đúng `_doc_trich_dan` của bên nhận (để xac_minh đọc được) — gói đã qua khuôn nên không lỗi."""
    ly: list[str] = []
    return {"trich_dan": H._doc_trich_dan(goi.get("trich_dan"), ly)}


def _doc_json(tep: str | None):
    if not tep:
        return None
    try:
        return json.loads(Path(tep).expanduser().read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise SystemExit("✗ không đọc được %s (%s)" % (Path(tep).name, type(e).__name__)) from e


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Soạn + kiểm trước gói hòm thư Claude Duet (xem docstring).")
    ap.add_argument("--chu-de", required=True, help="slug chủ đề (tên ghi chú «03 Chủ đề/<slug>»)")
    ap.add_argument("--ma-khoang-trong", nargs="*", default=[], help="mã KT-/KTN-<10 hex> của sổ khoảng trống hợp nhất")
    ap.add_argument("--ma-van-de", nargs="*", default=[], help="tên hồ sơ «00 Vấn đề lâm sàng/<tên>»")
    ap.add_argument("--pmid", nargs="*", default=[])
    ap.add_argument("--doi", nargs="*", default=[])
    ap.add_argument("--ghi-chu", default="", help="ghi chú ngắn (KHÔNG thông tin người bệnh)")
    ap.add_argument("--manifest", help="`.ebm-manifest.json` của vault (tải chỉ-đọc từ OneDrive) ⇒ xét chủ đề ngay")
    ap.add_argument("--so-kt", help="`state/so-khoang-trong.json` (tải chỉ-đọc) ⇒ xét mã khoảng trống ngay")
    ap.add_argument("--xac-minh", action="store_true", help="tra PubMed/Crossref miễn phí ngay ở đám mây")
    ap.add_argument("--ra", help="thư mục CỤC BỘ ghi <mã gói>.json (mặc định: in ra stdout)")
    ap.add_argument("--json", action="store_true", help="in kết quả kiểm dạng JSON")
    a = ap.parse_args(argv)
    if not a.pmid and not a.doi:
        print("✗ cần ít nhất một --pmid hoặc --doi", file=sys.stderr)
        return MA_THAM_SO
    mf, so_kt = _doc_json(a.manifest), _doc_json(a.so_kt)
    chu_de_vault = chu_de_tu_manifest(mf)
    nc = H.ngu_canh(so_kt, chu_de_vault, None) if (chu_de_vault is not None or so_kt is not None) else None
    goi = dung_goi(a.chu_de, ma_khoang_trong=a.ma_khoang_trong, ma_van_de=a.ma_van_de, pmid=a.pmid, doi=a.doi,
                   ghi_chu=a.ghi_chu)
    kq = kiem_truoc(goi, nc, *((H.tra_pubmed, H.tra_crossref) if a.xac_minh else (None, None)))
    if a.json:
        print(json.dumps({"ma_goi": goi["ma_goi"], **kq}, ensure_ascii=False, indent=1))
    if kq["ket_luan"] == "tu_choi":
        if not a.json:
            print("✗ Gói %s bị từ chối:" % goi["ma_goi"])
            for x in kq["ly_do"]:
                print("  - %s" % x)
        return MA_TU_CHOI
    noi_dung = json.dumps(goi, ensure_ascii=False, indent=1) + "\n"
    if a.ra:
        thu_muc = Path(a.ra).expanduser()
        thu_muc.mkdir(parents=True, exist_ok=True)
        tep = thu_muc / ("%s.json" % goi["ma_goi"])
        tep.write_text(noi_dung, encoding="utf-8", newline="\n")
        if not a.json:
            print("✓ Gói %s dùng được · tệp %s (%s)" % (goi["ma_goi"], tep.name, hashlib.sha256(noi_dung.encode()).hexdigest()[:12]))
    elif not a.json:
        sys.stdout.write(noi_dung)
    if not a.json:
        for x in kq["phan_mac_se_xet"]:
            print("  ⏳ Mac sẽ xét: %s" % x, file=sys.stderr)
        print("Cần bác sĩ kiểm chứng.", file=sys.stderr)
    return MA_DUNG_DUOC


if __name__ == "__main__":
    sys.exit(main())
