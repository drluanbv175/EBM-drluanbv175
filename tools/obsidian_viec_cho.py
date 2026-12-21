#!/usr/bin/env python3
"""Trang «Việc đang chờ» của vault Obsidian — gương MỘT CHIỀU của hòm việc + Research Governor (03/12/2026).

Vì sao có (bác sĩ 03/12/2026, nguyên văn: «Làm A,B mở CAPA cho P1;Tiếp tục nâng cấp» — A = trang đọc một chiều «Việc đang chờ»):
bác sĩ hỏi «có cần phải kết nối với Obsidian để không bị quên các vấn đề». Hệ đã có hai nơi biết việc đang chờ — hòm việc
(`state/hom-viec.json`, `tools/tu_de_xuat_viec.py`) và lượt Research Governor (`medical-ebm-automation/state/governor/
luot-gan-nhat.json`) — nhưng chỉ hiện ở đầu phiên Claude. Vault có trang đề tài + gói ký nhưng KHÔNG có chỗ nào gom việc chờ.

Ranh giới (đọc trước khi sửa):
- Obsidian KHÔNG phải nơi nhớ thứ hai: trang chỉ TRÌNH BÀY hai bản chụp có sẵn, không đọc ngược, không có ô đánh dấu «đã xong»
  (đánh dấu ở vault không đi về hệ ⇒ hai nguồn lệch nhau, trái KN-01). Quyết định chỉ từ lời bác sĩ trong chat.
- Hàm dựng trang THUẦN, tất định (`dung_trang`); chỉ `doc_hom_viec`/`doc_governor` đọc đĩa, và chỉ ĐỌC.
- Không đo được ≠ không có việc ≠ có việc: tệp vắng/hỏng/sai khuôn ⇒ ⚪ nói rõ, KHÔNG BAO GIỜ in «không còn việc» (KN-02, §0.2).
- Không phán: gói ký, vai, trạng thái cổng chép đúng như governor ghi; trang không ký, không «cho qua», không đổi thứ tự.
- Giờ đo: hiện đúng giờ của bản chụp; độ cũ tính theo HÔM NAY bằng khối Bases sống (`today() − date(do_ngay_…)`), không in
  «cũ N giờ» lúc sinh (chạy lại sẽ đổi tệp, trái KN-11).
- Vân tay (`van_tay`) = băm trang dựng ở mức NGÀY (bỏ giờ phút): nội dung đổi hoặc sang ngày đo mới ⇒ vault làm mới; đo lại trong
  cùng ngày mà nội dung y hệt ⇒ không ghi lại (đỡ ghi đĩa/OneDrive mỗi lần mở phiên).
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from typing import Callable, NamedTuple

TEN_TRANG = "Việc đang chờ"
LOAI = "chi-muc-viec-dang-cho"
TEP_HOM_VIEC = Path("state") / "hom-viec.json"
TEP_GOVERNOR = Path("state") / "governor" / "luot-gan-nhat.json"
SCHEMA_GOVERNOR = "ebm.governor_luot/1"
TEN_REPO_Y_KHOA = "medical-ebm-automation"
GIO_VN = dt.timezone(dt.timedelta(hours=7))
TOI_DA_KY_TU = 600                 # một dòng việc dài hơn thì cắt (có dấu «…»); lệnh đo lại không cắt
LENH_HOM_VIEC = "python3 tools/hom_viec_mot_cua.py --lam-moi"
LENH_GOVERNOR = "cd medical-ebm-automation && python3 tools/governor_nghien_cuu.py luot --ghi"
LENH_DU_HOM_VIEC = "python3 tools/tu_de_xuat_viec.py"
KHOA_LUC_HOM_VIEC = "sinh_luc"
KHOA_LUC_GOVERNOR = "luc"
BIEU_UU = {0: "🔴", 1: "🟠"}       # mặc định 🟡 — CÙNG luật `hom_viec_mot_cua.dong_hom`


class Nguon(NamedTuple):
    """Một bản chụp đã đọc. `du_lieu` None ⇔ không đo được (`loi` nói vì sao)."""
    ten: str                       # đường dẫn hiển thị (tương đối, kiểu POSIX)
    du_lieu: dict | None
    loi: str | None


# ───────────────────────────── đọc (chỉ ĐỌC) ─────────────────────────────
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


def _doc_json(p: Path) -> tuple[dict | None, str | None]:
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "chưa có tệp"
    except (OSError, ValueError) as e:
        return None, "không đọc được (%s)" % type(e).__name__
    if not isinstance(d, dict):
        return None, "sai khuôn (không phải đối tượng JSON)"
    return d, None


def _lay_luc(s) -> dt.datetime | None:
    try:
        return dt.datetime.fromisoformat(str(s or "").replace("Z", "+00:00"))
    except ValueError:
        return None


def doc_hom_viec(goc: Path) -> Nguon:
    """Bảng hòm việc của cây dữ liệu `goc`. Khuôn tối thiểu: `viec` là danh sách, `sinh_luc` là mốc ISO đọc được."""
    ten = TEP_HOM_VIEC.as_posix()
    d, loi = _doc_json(Path(goc) / TEP_HOM_VIEC)
    if d is None:
        return Nguon(ten, None, loi)
    if not isinstance(d.get("viec"), list):
        return Nguon(ten, None, "sai khuôn (thiếu danh sách `viec`)")
    if _lay_luc(d.get(KHOA_LUC_HOM_VIEC)) is None:
        return Nguon(ten, None, "sai khuôn (`sinh_luc` không phải mốc thời gian)")
    return Nguon(ten, d, None)


def tim_goc_y_khoa(goc: Path) -> Path | None:
    """Gốc repo y khoa: `goc/medical-ebm-automation` (cây chung) rồi anh em `goc.parent/…` (worktree)."""
    for base in (Path(goc), Path(goc).parent):
        c = base / TEN_REPO_Y_KHOA
        if (c / "tools").is_dir():
            return c
    return None


def doc_governor(goc: Path) -> Nguon:
    """Lượt governor gần nhất. Khuôn tối thiểu: `schema` đúng, `luc` đọc được, `de_tai` là danh sách đối tượng."""
    ten = (Path(TEN_REPO_Y_KHOA) / TEP_GOVERNOR).as_posix()
    gy = tim_goc_y_khoa(goc)
    if gy is None:
        return Nguon(ten, None, "không thấy repo y khoa trên máy này")
    d, loi = _doc_json(gy / TEP_GOVERNOR)
    if d is None:
        return Nguon(ten, None, loi)
    if d.get("schema") != SCHEMA_GOVERNOR:
        return Nguon(ten, None, "sai khuôn (schema %r, cần %r)" % (d.get("schema"), SCHEMA_GOVERNOR))
    if _lay_luc(d.get(KHOA_LUC_GOVERNOR)) is None:
        return Nguon(ten, None, "sai khuôn (`luc` không phải mốc thời gian)")
    if not isinstance(d.get("de_tai"), list) or not all(isinstance(x, dict) for x in d["de_tai"]):
        return Nguon(ten, None, "sai khuôn (`de_tai` không phải danh sách đề tài)")
    return Nguon(ten, d, None)


# ───────────────────────────── trình bày (thuần) ─────────────────────────────
# Dấu «*» ĐƠN trong dữ liệu (tên alen «HLA-B*58:01», truy vấn «target*») phải thoát, không thì cặp dấu gần nhau thành chữ nghiêng và mất dấu.
RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def _o(s, toi_da: int = TOI_DA_KY_TU) -> str:
    """Chuỗi an toàn cho một dòng Markdown: gộp khoảng trắng, bỏ ký tự phá liên kết wiki/bảng, cắt dài."""
    s = re.sub(r"\s+", " ", str(s if s is not None else "")).replace("[[", "[").replace("]]", "]").replace("|", "¦").strip()
    s = RE_SAO_DON.sub(r"\\*", s if len(s) <= toi_da else _cat_tu(s, toi_da)).replace("<", "&lt;")
    return re.sub(r"(?<!\S)#(?=\w)", r"\\#", s)         # «#1A» của hòm việc không phải thẻ; «<tệp>» không phải thẻ HTML


def _ma(s) -> str:
    """Lệnh trong khối mã nội dòng: không xuống dòng, không dấu «`» (đổi thành «'»), không cắt (lệnh phải chạy được)."""
    return "`%s`" % re.sub(r"\s+", " ", str(s or "")).replace("`", "'").replace("|", "¦").strip()


def _luc_hien(luc: dt.datetime, chi_ngay: bool) -> str:
    """Mốc hiển thị. Có múi giờ ⇒ đổi sang giờ Việt Nam; không có ⇒ giờ máy sinh bảng (ghi nguyên)."""
    co_mui = luc.tzinfo is not None
    if co_mui:
        luc = luc.astimezone(GIO_VN)
    if chi_ngay:
        return luc.strftime("%d/%m/%Y")
    return luc.strftime("%d/%m/%Y %H:%M") + (" (giờ Việt Nam)" if co_mui else "")   # thứ tự chuẩn toàn hệ (trinh_bay_chuan)


def ngay_do(n: Nguon, khoa: str) -> str | None:
    """Ngày đo (ISO, theo giờ Việt Nam nếu có múi giờ) cho thuộc tính `do_ngay_*`; không đo được ⇒ None. `khoa`: trường mốc của nguồn
    (`KHOA_LUC_HOM_VIEC` / `KHOA_LUC_GOVERNOR`)."""
    if n.du_lieu is None:
        return None
    luc = _lay_luc(n.du_lieu.get(khoa))
    if luc is None:
        return None
    return (luc.astimezone(GIO_VN) if luc.tzinfo is not None else luc).date().isoformat()


def _viec_hv(hv: Nguon, ai: str) -> list[dict]:
    if hv.du_lieu is None:
        return []
    ra = [v for v in hv.du_lieu.get("viec") or [] if isinstance(v, dict) and v.get("ai") == ai]
    return sorted(ra, key=lambda v: v.get("uu", 9) if isinstance(v.get("uu"), int) else 9)   # sắp ỔN ĐỊNH: cùng mức giữ thứ tự gốc


def _ds(x) -> list[dict]:
    return [v for v in (x if isinstance(x, list) else []) if isinstance(v, dict)]


# 05/12/2026 (kiểm toán, việc N1): ba lớp hệ thống của governor (kiểm chứng · giám sát agent · quy chuẩn). Hòm việc đo SỐNG
# chúng (`tu_de_xuat_viec.lop_he_governor_song`) và luôn chuyển tiếp vào `chua_do`/việc 🤖 của mình (đo sống, hoặc ảnh chụp
# tuần có nhãn tuổi khi không đo sống được). Mục cùng nguồn của LƯỢT TUẦN ở trang này chỉ dùng khi hòm việc KHÔNG đọc được —
# trước đây cùng một lớp hiện hai lần (đếm đôi ⚪), và sau N1 còn là hai con số khác ngày trên cùng trang.
# Cùng tập với `tu_de_xuat_viec.NGUON_LOP_HE_GOVERNOR` — test đối chiếu.
NGUON_LOP_HE_GOVERNOR = frozenset({"kiem_chung_he_thong", "giam_sat_agent", "lop_quy_chuan", "yeu_cau_hoan_thien"})


def _chung_gov(gv: Nguon, khoa: str, hv: Nguon) -> list[dict]:
    """`khong_do_chung`/`viec_he_chung` của lượt governor; bỏ mục ba lớp hệ thống khi hòm việc đọc được (hòm việc đã mang)."""
    ds = _ds(gv.du_lieu.get(khoa)) if gv.du_lieu is not None else []
    if hv.du_lieu is None:
        return ds
    return [v for v in ds if v.get("nguon") not in NGUON_LOP_HE_GOVERNOR]


def _dong_viec_gov(v: dict, tien: str = "") -> str:
    """Một dòng việc của governor (`{nguon, mo_ta, lenh, vai?}`); `tien`: chữ đặt trước (biểu tượng, đề tài)."""
    vai = _o(v.get("vai"), 40)
    dong = "- %s%s%s" % (tien, ("**[%s]** " % vai) if vai else "", _o(v.get("mo_ta")))
    if v.get("lenh"):
        dong += " — đo lại: %s" % _ma(v.get("lenh"))
    return dong


def dem(hv: Nguon, gv: Nguon) -> dict:
    """Số liệu của trang (cũng là thuộc tính YAML). Nguồn không đo được ⇒ các số của nó là None (không phải 0)."""
    d: dict = {"so_viec_bac_si": None, "so_may_cho_chay": None, "so_goi_ky": None, "so_viec_nguoi_co_vai": None,
               "so_cho_toi_luot": None, "so_vo_khoa": None, "so_khong_do": None}
    khong = 0
    if hv.du_lieu is not None:
        d["so_viec_bac_si"] = len(_viec_hv(hv, "👤"))
        d["so_may_cho_chay"] = len(_viec_hv(hv, "🛎"))
        khong += len(hv.du_lieu.get("chet") or []) + len(hv.du_lieu.get("chua_do") or [])
    if gv.du_lieu is not None:
        dt_ = _ds(gv.du_lieu.get("de_tai"))
        d["so_goi_ky"] = sum(len(_ds(t.get("goi_ky"))) for t in dt_)
        d["so_viec_nguoi_co_vai"] = (sum(len(_ds(t.get("cho_nguoi"))) + len(_ds(t.get("cong_chan_bao"))) for t in dt_)
                                     + len(_chung_gov(gv, "viec_nguoi_chung", hv)))
        d["so_cho_toi_luot"] = sum(len(_ds(t.get("cho_toi_luot"))) for t in dt_)
        d["so_vo_khoa"] = sum(len(_ds(t.get("vo_khoa"))) for t in dt_)
        khong += sum(len(_ds(t.get("khong_do"))) for t in dt_) + len(_chung_gov(gv, "khong_do_chung", hv))
    if hv.du_lieu is not None or gv.du_lieu is not None:
        d["so_khong_do"] = khong
    return d


def khoi_bases(thu_muc_chi_muc: str) -> list[str]:
    """Khối Bases nhúng: độ cũ của hai bản chụp tính theo HÔM NAY lúc mở trang (không ghi gì vào ghi chú). Cùng cú pháp đã đo trên
    Obsidian thật ở `obsidian_bases` (`file.inFolder`, so thuộc tính, `today() − date()`)."""
    return ["```base",
            "filters:",
            "  and:",
            "    - file.inFolder(%s)" % json.dumps(thu_muc_chi_muc, ensure_ascii=False),
            '    - loai == "%s"' % LOAI,
            "formulas:",
            "  cu_hom_viec: if(do_ngay_hom_viec, (today() - date(do_ngay_hom_viec)).days)",
            "  cu_governor: if(do_ngay_governor, (today() - date(do_ngay_governor)).days)",
            "properties:",
            "  formula.cu_hom_viec:",
            '    displayName: "Hòm việc: đo cách hôm nay (ngày)"',
            "  formula.cu_governor:",
            '    displayName: "Governor: đo cách hôm nay (ngày)"',
            "views:",
            "  - type: table",
            '    name: "Độ cũ tính theo hôm nay"',
            "    order:",
            "      - formula.cu_hom_viec",
            "      - formula.cu_governor",
            "```"]


def dung_trang(hv: Nguon, gv: Nguon, *, thu_muc_chi_muc: str, chi_ngay: bool = False,
               ten_ghi_chu_de_tai: Callable[[str], str | None] | None = None) -> list[str]:
    """Phần THÂN trang (sau tiêu đề, trước chân trang). Thuần, tất định. `chi_ngay` (dùng cho vân tay) bỏ giờ phút.
    `ten_ghi_chu_de_tai(mã)` → tên ghi chú đề tài trong vault để đặt liên kết (None/không có ⇒ in mã trần)."""
    L: list[str] = []

    def _de_tai(ma: str) -> str:
        ten = ten_ghi_chu_de_tai(ma) if ten_ghi_chu_de_tai else None
        return "[[%s]]" % ten if ten else "`%s`" % _o(ma, 80)

    L += ["> [!info] Gương MỘT CHIỀU — chỉ để không quên việc đang chờ",
          "> Trang trình bày hai bản chụp có sẵn: hòm việc và lượt Research Governor. Đây **không phải nơi quyết định**: quyết định "
          "chỉ từ lời bác sĩ trong chat, hệ ghi bằng công cụ của nó. Hệ không đọc lại gì từ vault — đánh dấu/sửa ở đây không đi về "
          "hệ (ghi chú riêng: thư mục `Ghi chú của tôi/`). Không đo được ≠ không còn việc.", ""]

    # ── Đo lúc nào ──
    L += ["## Đo lúc nào", "", "| Nguồn | Bản chụp lúc | Trạng thái | Làm mới |", "|---|---|---|---|"]
    for n, lenh, khoa in ((hv, LENH_HOM_VIEC, KHOA_LUC_HOM_VIEC), (gv, LENH_GOVERNOR, KHOA_LUC_GOVERNOR)):
        nhan = "Hòm việc" if n is hv else "Research Governor"
        if n.du_lieu is None:
            L.append("| %s (`%s`) | — | ⚪ không đo được: %s | %s |" % (nhan, n.ten, _o(n.loi, 120), _ma(lenh)))
        else:
            L.append("| %s (`%s`) | %s | ✅ đọc được | %s |" % (nhan, n.ten, _luc_hien(_lay_luc(n.du_lieu.get(khoa)), chi_ngay),
                                                            _ma(lenh)))
    L += ["", "> Độ cũ tính theo **hôm nay** ở bảng sống ngay dưới (Bases). Trang chỉ ghi lại khi nội dung hai nguồn đổi hoặc "
              "sang ngày đo mới — đo lại trong cùng ngày mà nội dung y hệt thì giờ ở bảng trên là của bản chụp đầu tiên trong ngày. "
              "Hòm việc tự làm mới mỗi lần mở phiên khi cũ quá 6 giờ hoặc mã đổi; governor chạy theo tác vụ tuần và mỗi lần "
              "`luot --ghi`.", ""]
    L += khoi_bases(thu_muc_chi_muc) + [""]

    gv_dt = _ds(gv.du_lieu.get("de_tai")) if gv.du_lieu is not None else []

    # ── 🔴 vỡ khoá: luôn đứng đầu ──
    vo = [(t, v) for t in gv_dt for v in _ds(t.get("vo_khoa"))]
    if vo:
        L += ["## 🔴 Vỡ khoá — cần xử trí trước mọi việc khác", ""]
        for t, v in vo:
            L.append(_dong_viec_gov(v, "%s · " % _de_tai(str(t.get("study") or "?"))))
        L.append("")

    # ── 1. Gói ký theo thứ tự ──
    L += ["## 1. Gói ký theo thứ tự — Research Governor", ""]
    if gv.du_lieu is None:
        L += ["⚪ Không đọc được lượt governor (%s) — mục này **không** có nghĩa là không có gói ký." % _o(gv.loi, 160), ""]
    elif not gv_dt:
        L += ["⚪ Lượt governor không có đề tài nào — không phải «không có gói ký»; đo lại: %s." % _ma(LENH_GOVERNOR), ""]
    else:
        for t in gv_dt:
            ma = str(t.get("study") or "?")
            khoa = ", ".join(_o(g, 8) for g in (t.get("da_khoa") or []) if isinstance(g, str)) or "chưa cổng nào"
            L += ["### %s" % _de_tai(ma), "",
                  "- Khâu đang mở: **%s** · đã khoá: %s · kết luận lượt: `%s`" % (
                      _o(t.get("khau_dang_mo") or "?", 8), khoa, _o(t.get("ket_luan") or "?", 40))]
            goi = sorted(_ds(t.get("goi_ky")), key=lambda g: g.get("thu_tu", 99) if isinstance(g.get("thu_tu"), int) else 99)
            if not goi:
                L += ["- Không có gói ký đang trình ở lượt này.", ""]
                continue
            L += ["", "| Thứ tự | Cổng | Vai ký | Trạng thái cổng | Ba trục |", "|---|---|---|---|---|"]
            for g in goi:
                bt = g.get("ba_truc") if isinstance(g.get("ba_truc"), dict) else {}
                vai = ", ".join(_o(x, 30) for x in (g.get("vai") or []) if isinstance(x, str)) or "?"
                L.append("| %s | %s | %s | `%s` | %s |" % (_o(g.get("thu_tu"), 4), _o(g.get("gate"), 4), vai,
                                                          _o(g.get("status"), 60),
                                                          _o("%s (%s)" % (bt.get("trang_thai") or "?", bt.get("ket") or "?"), 60)))
            L += ["", "*Ký theo đúng thứ tự trong bảng; chữ ký do người có vai tự làm bằng công cụ ký — trang này không ký, "
                      "không «cho qua».*", ""]

    # ── 2. Việc chờ bác sĩ (hòm việc) ──
    L += ["## 2. Việc chờ bác sĩ — hòm việc (👤)", ""]
    if hv.du_lieu is None:
        L += ["⚪ Không đọc được hòm việc (%s) — mục này **không** có nghĩa là không còn việc. Xem ngay: %s." % (
            _o(hv.loi, 160), _ma(LENH_DU_HOM_VIEC)), ""]
    else:
        bs = _viec_hv(hv, "👤")
        if not bs:
            L += ["Không có việc 👤 trong bản chụp này.", ""]
        for v in bs:
            uu = v.get("uu") if isinstance(v.get("uu"), int) else None
            goi = v.get("goi") if isinstance(v.get("goi"), dict) else {}
            dong = "- %s %s%s" % (BIEU_UU.get(uu, "🟡"), _o(v.get("viec")), (" · `%s`" % _o(v.get("loai"), 12)) if v.get("loai") else "")
            L.append(dong)
            if goi.get("khuyen_nghi"):
                L.append("  - Khuyến nghị của hệ: %s" % _o(goi.get("khuyen_nghi")))
            if v.get("lenh"):
                L.append("  - Đo lại/xem: %s" % _ma(v.get("lenh")))
        L.append("")

    # ── 3. Việc của người có vai (governor) ──
    L += ["## 3. Việc của người có vai — Research Governor (👤 · 🔔)", ""]
    if gv.du_lieu is None:
        L += ["⚪ Không đọc được lượt governor — xem mục 1.", ""]
    else:
        co = False
        for t in gv_dt:
            muc = _ds(t.get("cong_chan_bao")) + _ds(t.get("cho_nguoi"))
            if not muc:
                continue
            co = True
            L += ["### %s" % _de_tai(str(t.get("study") or "?")), ""]
            for v in _ds(t.get("cong_chan_bao")):
                L.append(_dong_viec_gov(v, "🔔 cổng chặn — bác sĩ quyết mở/cho qua · "))
            L += [_dong_viec_gov(v) for v in _ds(t.get("cho_nguoi"))]
            L.append("")
        # 07/12/2026 (R-29): việc 👤 của lớp hệ thống (không thuộc đề tài) — hòm việc đọc được thì nó đã mang bản sống.
        chung_nguoi = _chung_gov(gv, "viec_nguoi_chung", hv)
        if chung_nguoi:
            co = True
            L += ["### Toàn hệ — lớp hệ thống", ""]
            L += [_dong_viec_gov(v) for v in chung_nguoi]
            L.append("")
        if not co:
            L += ["Không có việc người có vai trong lượt này.", ""]

    # ── 4. ⏳ chờ tới lượt ──
    L += ["## 4. ⏳ Chờ tới lượt — chưa phải việc hôm nay", "",
          "Việc của khâu sau, chỉ trình khi các cổng trước đã khoá (gói ký theo thứ tự). Liệt kê để biết trước, không cần làm ngay.", ""]
    if gv.du_lieu is None:
        L += ["⚪ Không đọc được lượt governor — xem mục 1.", ""]
    else:
        co = False
        for t in gv_dt:
            muc = _ds(t.get("cho_toi_luot"))
            if not muc:
                continue
            co = True
            L += ["### %s (%d)" % (_de_tai(str(t.get("study") or "?")), len(muc)), ""] + [_dong_viec_gov(v) for v in muc] + [""]
        if not co:
            L += ["Không có việc chờ tới lượt.", ""]

    # ── 5. Máy đang lo ──
    L += ["## 5. Máy đang lo (🛎 · 🤖)", ""]
    if hv.du_lieu is None:
        L += ["⚪ Không đọc được hòm việc — xem mục 2.", ""]
    else:
        chuong, may = _viec_hv(hv, "🛎"), _viec_hv(hv, "🤖")
        L.append("🛎 máy làm được nhưng chưa ai chạy: **%d** · 🤖 máy tự lo: **%d**." % (len(chuong), len(may)))
        for v in chuong:
            L.append("- 🛎 %s%s" % (_o(v.get("viec")), (" — %s" % _ma(v.get("lenh"))) if v.get("lenh") else ""))
        L.append("")
    if gv.du_lieu is not None:
        vh = [(t, v) for t in gv_dt for v in _ds(t.get("viec_he"))] + [(None, v) for v in _chung_gov(gv, "viec_he_chung", hv)]
        if vh:
            L += ["Việc hệ theo governor (**%d**):" % len(vh)]
            for t, v in vh:
                tien = ("%s · " % _de_tai(str(t.get("study") or "?"))) if t is not None else ""
                L.append(_dong_viec_gov(v, "🤖 " + tien))
            L.append("")

    # ── 6. ⚪ không đo được ──
    L += ["## 6. ⚪ Không đo được", "", "Giác quan/lệnh không đo được ≠ ổn ≠ lỗi — cần làm cho đo được.", ""]
    khong: list[str] = []
    if hv.du_lieu is None:
        khong.append("- Hòm việc: %s" % _o(hv.loi, 160))
    else:
        khong += ["- Hòm việc · giác quan: %s" % _o(x) for x in (hv.du_lieu.get("chet") or [])]
        khong += ["- Hòm việc · mục: %s" % _o(x) for x in (hv.du_lieu.get("chua_do") or [])]
    if gv.du_lieu is None:
        khong.append("- Research Governor: %s" % _o(gv.loi, 160))
    else:
        for t in gv_dt:
            khong += [_dong_viec_gov(v, "%s · " % _de_tai(str(t.get("study") or "?"))) for v in _ds(t.get("khong_do"))]
        khong += [_dong_viec_gov(v) for v in _chung_gov(gv, "khong_do_chung", hv)]
    L += (khong or ["Không có mục nào không đo được trong hai bản chụp."]) + [""]
    return L


def van_tay(hv: Nguon, gv: Nguon, *, thu_muc_chi_muc: str) -> str:
    """Vân tay phần trang TRÌNH BÀY, ở mức NGÀY (bỏ giờ phút) — cùng nội dung trong cùng ngày ⇒ cùng vân tay ⇒ vault không ghi lại.
    Không phụ thuộc liên kết đề tài (tên ghi chú do vault đặt, đổi tên vault không phải đổi nguồn). Lý do «không đo được» cũng KHÔNG
    vào vân tay: đổi từ «chưa có tệp» sang «không thấy repo y khoa» không phải dữ liệu mới (không đo được ≠ cũ, cùng luật lớp
    nghiên cứu); chỉ đọc được ↔ không đọc được và nội dung đọc được mới làm vault làm mới."""
    hv, gv = (n if n.du_lieu is not None else Nguon(n.ten, None, "⚪") for n in (hv, gv))
    van = "\n".join(dung_trang(hv, gv, thu_muc_chi_muc=thu_muc_chi_muc, chi_ngay=True))
    return hashlib.sha256(van.encode("utf-8")).hexdigest()[:16]
