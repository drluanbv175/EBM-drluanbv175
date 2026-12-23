#!/usr/bin/env python3
"""Trang «Thay đổi gần đây» của vault Obsidian — MỘT dòng thời gian cho cả chứng cứ lẫn nghiên cứu (03/12/2026).

Vì sao có (bác sĩ 03/12/2026 duyệt «làm các bước nâng cấp được đề xuất», việc B): vault có [[Cập nhật nối tiếp]] (chủ đề có
bản mới) và [[Đề tài nghiên cứu]] (cổng G0–G10) nhưng không có chỗ nào trả lời «tuần này có gì mới?» — phải mở từng trang.

Ranh giới (đọc trước khi sửa):
- Hàm THUẦN, tất định; không đọc đĩa, không nhập mô-đun nào của hệ. Bên gọi (`xuat_obsidian.py`) đưa dữ liệu vào.
- Cửa sổ thời gian NEO VÀO SỰ KIỆN MỚI NHẤT, KHÔNG neo vào ngày mở trang: cùng dữ liệu ⇒ cùng nội dung (chạy lại không đổi
  tệp, KN-11), và trang không «cũ dần» âm thầm khi dữ liệu đứng yên (độ cũ của vault đo theo dữ liệu, `da_cu`).
- Ký cổng là bản ghi SỔ CÁI (gate · quyết định · vai · ngày) — trang này KHÔNG kiểm chữ ký, KHÔNG nói «đã duyệt hợp lệ»;
  trạng thái cổng đã xác minh nằm ở ghi chú đề tài (đo bằng `buoc_dang_mo`). Không chép chữ ký, mã định danh người ký, băm.
- Chỉ liệt kê; không đánh giá thay đổi nào đúng, không phán `decision`/`gradeLevel`.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import re

TEN_TRANG = "Thay đổi gần đây"
CUA_SO_NGAY = 30          # số ngày tính ngược từ sự kiện mới nhất
TOI_DA_DONG = 80          # bản cập nhật chứng cứ tối đa trong cửa sổ (chữ ký cổng không cắt) — cắt thì nói rõ

_GATE = re.compile(r"^G(?:10|[0-9])$")
_CHU_HOA = re.compile(r"^[A-Z][A-Z_]{0,39}$")


def _cat_tu(t: str, toi_da: int) -> str:
    """Rút gọn ở RANH GIỚI TỪ (16/12/2026, bác sĩ: trình bày «khó tiếp cận», chữ bị cắt giữa từ «chu…», «m…»): chỗ cắt rơi vào
    giữa một từ ⇒ lùi về khoảng trắng gần nhất (một khối liền không khoảng trắng ⇒ cắt cứng); bỏ dấu câu treo; thêm «…». Cùng luật ở mọi mô-đun
    obsidian_* (chốt đồng nhất trong tools/test_obsidian_trinh_bay_khoa_hoc_20261216.py)."""
    if len(t) <= toi_da:
        return t
    c = t[:max(1, toi_da - 1)]
    if c[-1:].isalnum() and t[len(c):len(c) + 1].isalnum():
        k = c.rfind(" ")
        if k > 0:
            c = c[:k]
    return c.rstrip(" ,;:–—-·/\\") + "…"


# Dấu «*» ĐƠN trong dữ liệu (tên alen «HLA-B*58:01», truy vấn «target*») phải thoát, không thì cặp dấu gần nhau thành chữ nghiêng và mất dấu.
RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def _o(s, toi_da: int = 120) -> str:
    """Chuỗi an toàn cho một dòng Markdown: bỏ xuống dòng, cắt dài, bỏ ký tự phá liên kết wiki."""
    s = re.sub(r"\s+", " ", str(s if s is not None else "")).replace("[[", "[").replace("]]", "]").strip()
    return RE_SAO_DON.sub(r"\\*", s if len(s) <= toi_da else _cat_tu(s, toi_da))


def ngay_tu_ten(d8: str) -> dt.date | None:
    """«20261203» → date; hỏng ⇒ None. Đúng 8 chữ số (strptime một mình nhận cả «2026123» thành 03/12/2026)."""
    if not re.fullmatch(r"\d{8}", str(d8 or "")):
        return None
    try:
        return dt.datetime.strptime(str(d8 or ""), "%Y%m%d").date()
    except ValueError:
        return None


def ngay_tu_iso(s: str) -> dt.date | None:
    """Mốc ISO 8601 (có/không múi giờ) → ngày THEO GIỜ VIỆT NAM (UTC+7) để khớp ngày bác sĩ ký; hỏng ⇒ None."""
    try:
        t = dt.datetime.fromisoformat(str(s or "").replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is not None:
        t = t.astimezone(dt.timezone(dt.timedelta(hours=7)))
    return t.date()


def su_kien_chu_de(chu_de: list[dict]) -> list[dict]:
    """`chu_de`: [{slug, ngay8, tieu_de, thu_tu, tong, ban_truoc, them, bo, doi}] (thu_tu 1 = bản đầu của chuỗi).
    Chủ đề không có ngày trong tên tệp thì không vào dòng thời gian (không đoán ngày)."""
    ra = []
    for c in chu_de:
        ngay = ngay_tu_ten(c.get("ngay8"))
        slug = str(c.get("slug") or "")
        if ngay is None or not slug:
            continue
        tieu = _o(c.get("tieu_de"))
        if int(c.get("thu_tu") or 1) <= 1:
            dong = "🆕 Chủ đề mới: [[%s]]%s" % (slug, (" — " + tieu) if tieu else "")
        else:
            them, bo, doi, truoc = int(c.get("them") or 0), int(c.get("bo") or 0), int(c.get("doi") or 0), str(c.get("ban_truoc") or "")
            m = re.search(r"_(\d{4})(\d{2})(\d{2})$", truoc)
            dong = "🔁 [[%s]] — bản nối tiếp %d/%d, so với [[%s%s]]: %s" % (
                slug, int(c.get("thu_tu") or 0), int(c.get("tong") or 0), truoc, "|bản %s/%s/%s" % (m[3], m[2], m[1]) if m else "",
                "thêm %d · bỏ %d · đổi quyết định hoặc mức %d" % (them, bo, doi) if them or bo or doi
                else "không thêm, không bỏ khuyến cáo nào, không đổi quyết định hay mức")
        ra.append({"ngay": ngay, "sap": (0, slug), "dong": dong})
    return ra


def su_kien_ky(de_tai: list[dict]) -> list[dict]:
    """`de_tai`: [{ten (tên ghi chú), su_kien_ky: [{luc, gate, quyet_dinh, vai}]}]. Bản ghi sai khuôn bị bỏ (không đoán)."""
    ra = []
    for d in de_tai:
        ten = str(d.get("ten") or "")
        if not ten:
            continue
        for k in d.get("su_kien_ky") or []:
            if not isinstance(k, dict):
                continue
            ngay = ngay_tu_iso(k.get("luc"))
            gate, qd, vai = str(k.get("gate") or ""), str(k.get("quyet_dinh") or ""), str(k.get("vai") or "")
            if ngay is None or not _GATE.match(gate) or not _CHU_HOA.match(qd) or (vai and not _CHU_HOA.match(vai)):
                continue
            dong = "✍️ [[%s]] · %s · %s%s (bản ghi sổ cái)" % (ten, gate, qd, (" · " + vai) if vai else "")
            ra.append({"ngay": ngay, "sap": (1, ten, str(k.get("luc") or ""), gate), "dong": dong})
    return ra


def _ngay_vn(d: dt.date) -> str:
    return d.strftime("%d/%m/%Y")


def dung_trang(su_kien: list[dict], dau: list[str], cuoi: list[str], *, co_de_tai: bool) -> str:
    """Văn bản trang. `dau`/`cuoi`: khung YAML + tiêu đề và chân trang theo khuôn chung của vault (bên gọi dựng).
    `co_de_tai`: lớp nghiên cứu đo được lượt này (False ⇒ nói rõ chữ ký cổng không có trong dòng thời gian)."""
    L = list(dau)
    if not co_de_tai:
        L += ["> ⚪ Lớp nghiên cứu không đo được lượt này — dòng thời gian KHÔNG có chữ ký cổng (không phải «không ai ký»).", ""]
    if not su_kien:
        L += ["⚪ Chưa có sự kiện nào có ngày (dashboard không mang ngày trong tên tệp, sổ cái trống hoặc không đọc được).", ""]
        return "\n".join(L + cuoi).rstrip() + "\n"
    moi_nhat = max(e["ngay"] for e in su_kien)
    tu = moi_nhat - dt.timedelta(days=CUA_SO_NGAY - 1)
    trong = sorted((e for e in su_kien if e["ngay"] >= tu), key=lambda e: (-e["ngay"].toordinal(), e["sap"]))
    cu = len(su_kien) - len(trong)
    L += ["> Cửa sổ **%d ngày** tính đến sự kiện mới nhất (**%s**) — không tính theo ngày mở trang, nên trang chỉ đổi khi có sự "
          "kiện mới. Hệ chỉ liệt kê; không đánh giá thay đổi nào đúng." % (CUA_SO_NGAY, _ngay_vn(moi_nhat)),
          "> ✍️ là bản ghi SỔ CÁI (cổng · quyết định · vai), trang này không kiểm chữ ký — trạng thái cổng đã xác minh xem ở "
          "ghi chú đề tài.", ""]
    # Chữ ký cổng KHÔNG BAO GIỜ bị cắt (ít, quan trọng); chỉ cắt bớt bản cập nhật chứng cứ CŨ NHẤT trong cửa sổ.
    ky = [e for e in trong if e["sap"][0] == 1]
    cd = [e for e in trong if e["sap"][0] != 1]
    cd_hien = cd[:TOI_DA_DONG]
    hien = sorted(ky + cd_hien, key=lambda e: (-e["ngay"].toordinal(), e["sap"]))
    ngay_truoc = None
    for e in hien:
        if e["ngay"] != ngay_truoc:
            L += ["", "## %s" % _ngay_vn(e["ngay"]), ""] if ngay_truoc is not None else ["## %s" % _ngay_vn(e["ngay"]), ""]
            ngay_truoc = e["ngay"]
        L.append("- " + e["dong"])
    if len(cd) > TOI_DA_DONG:
        L += ["", "… và %d bản cập nhật chứng cứ cũ hơn nữa trong cửa sổ (cắt để trang gọn; chữ ký cổng không bao giờ bị cắt) — "
              "xem [[Cập nhật nối tiếp]]." % (len(cd) - TOI_DA_DONG)]
    L += ["", "## Trước cửa sổ", "",
          ("%d sự kiện cũ hơn — xem [[Cập nhật nối tiếp]]%s." % (cu, " và [[Đề tài nghiên cứu]]" if co_de_tai else ""))
          if cu else "Không có sự kiện nào cũ hơn cửa sổ.", ""]
    return "\n".join(L + cuoi).rstrip() + "\n"
