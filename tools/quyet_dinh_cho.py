#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QUYẾT ĐỊNH CHỜ BÁC SĨ — sổ cho những câu hỏi mà không cảm biến nào đo được (26/12/2026).

VÌ SAO CÓ. Hòm việc (`tu_de_xuat_viec.py`) chỉ thấy việc mà một cảm biến ĐO được: cổng, sổ khoá, PR, thẻ tuần. Một câu hỏi đã soạn
đủ gói trong `audit/GOI-*.md` thì không cảm biến nào thấy. Kiểm 26/12/2026: năm quyết định đang chờ, hai câu có hạn trong vòng một
tuần, hòm việc không hiện câu nào; cùng lúc đó hòm việc mời nộp hồ sơ và ký cổng của một đề tài còn điểm sửa phải quyết TRƯỚC khi nộp.

SỔ `state/quyet-dinh-cho.json` — ngoài git (câu hỏi có thể mang nội dung đề tài, repo gốc công khai), OneDrive mang sang máy kia.
Mỗi mục: `ma` · `de_tai` (mã đề tài, hoặc `he-thong`) · `cau_hoi` (một câu, có dấu hỏi) · `tham_quyen` (ĐÚNG một mã TQ-01…15) ·
`goi` (tệp gói 8 thành phần, có thật) · `khuyen_nghi` · `lenh_ghi` (máy làm gì khi bác sĩ đồng ý); tuỳ chọn `truoc_cong` (phải quyết
trước khi khoá/ký cổng này) · `cham_khau` (khâu sẽ phải mở) · `han` (YYYY-MM-DD, chỉ khi có hạn thật — NTD-04) · `can_cu` · `lua_chon`.

VÀO HÒM VIỆC qua `tu_de_xuat_viec.them_quyet_dinh_cho`:
  • mỗi đề tài MỘT dòng 👤 (câu đầu theo thứ tự cổng → hạn, kèm mã các câu tiếp) — NTD-05; ưu tiên theo NTD-07: chặn tiến độ đề
    tài hoặc hạn ≤ 7 ngày/quá hạn ⇒ 1 · có hạn ⇒ 2 · còn lại ⇒ 3;
  • lời mời ký/xác nhận cổng N của đề tài còn câu phải quyết trước cổng ≤ N ⇒ gộp thành một dòng ⏳ chưa tới lượt (không bỏ việc);
  • lời mời ký còn lại của mỗi đề tài ⇒ MỘT dòng 👤 do điều phối tổng trình, xem bằng `ky_mot_lan.py`: các cổng không gặp chủ nhiệm.
    Nút đó và bản đồ 3D cũng đọc sổ này (28/12/2026): còn câu phải quyết trước thì chưa mời xác thực, và nêu đúng câu ấy;
  • dòng mời chi để đọc lại đề cương (Claude API, họp Hội đồng Khoa học) của đề tài còn câu có `cham_khau` hoặc còn CAPA mở ⇒ gộp thành một dòng ⏳.
Sổ hỏng/sai khuôn ⇒ giác quan CHẾT (⚪), không bao giờ đọc thành «không còn gì chờ quyết».

CHỈ ghi câu đã tới lượt, gói đã đủ, và KHÔNG cảm biến nào đo (cổng chờ ký, công thức chờ duyệt… đã có cảm biến — ghi thêm là hỏi hai
lần). `xong` chỉ từ lời bác sĩ trong chat, chép nguyên văn (NTD-09); sổ giữ băm của gói lúc quyết (NTD-11), mục đã quyết không xoá.

Dùng:
  python3 tools/quyet_dinh_cho.py ds [--de-tai <mã>] [--tat-ca] [--json]
  python3 tools/quyet_dinh_cho.py them --tu-tep <mục.json> [--ghi]          # một mục hoặc danh sách; mặc định chạy khô
  python3 tools/quyet_dinh_cho.py xong <MÃ> --loi "<nguyên văn lời bác sĩ>"
  python3 tools/quyet_dinh_cho.py bo <MÃ> --ly-do "<vì sao không còn cần quyết>"
  python3 tools/quyet_dinh_cho.py kiem                                       # 0 đạt · 1 có mục sai/quá hạn · 2 sổ không đọc được
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
SCHEMA = "ebm.quyet_dinh_cho/1"
TEN_SO = "quyet-dinh-cho.json"
HE_THONG = "he-thong"
TRANG_THAI = ("cho", "da_quyet", "bo")
BAT_BUOC = ("ma", "de_tai", "cau_hoi", "tham_quyen", "goi", "khuyen_nghi", "lenh_ghi")
NGAY_GAP = 7                       # NTD-07: hạn ≤ 7 ngày ⇒ ưu tiên ≤ 1
TRAN_CAU_HOI = 260                 # NTD-08: một câu; dài hơn thì để trong gói
_RE_MA = re.compile(r"[A-Z0-9][A-Z0-9-]{2,30}")
_RE_CONG = re.compile(r"G(?:10|[0-9])")
_RE_TIENG_VIET = re.compile(r"[ăâđêôơưàáảãạèéẻẽẹìíỉĩịòóỏõọùúủũụỳýỷỹỵ]", re.I)
# Hai khuôn câu do `tu_de_xuat_viec.py` sinh khi mời người ký/xác nhận một cổng (phép thử đi qua chính hàm sinh dòng đó).
_RE_MOI_KY = (
    re.compile(r"^Research Governor · (?P<dt>\S+): (?:gói ký |\d+ việc chờ người có thẩm quyền.*? — đầu tiên: )(?P<g>G(?:10|[0-9]))\b"),
    re.compile(r"^(?P<dt>C1a|BTM): \d+/\d+ cổng cứng có chữ ký — bước tiếp là hồ sơ (?P<g>G(?:10|[0-9]))\b"),
    re.compile(r"^(?P<dt>C1a|BTM): (?P<g>G0) chờ PI chốt\b"),
)
CHUA_CO_GOI_NOP = "chưa có gói nộp — dựng: "
_RE_HO_SO = re.compile(rf"(?:xem medical-ebm-automation/|{CHUA_CO_GOI_NOP}).*?(?= · đo lại|$)")
NUT_XAC_THUC = "bác sĩ bấm «Xác thực» trên bản đồ 3D, hoặc tự bấm «Xac Thuc Thong Qua.command» (Windows: tệp .bat cùng tên)"
# Dòng mời CHI cho một lượt đọc lại đề cương: kiểm trích dẫn A12, phản biện máy, bình duyệt độc lập (Claude API), họp Hội đồng Khoa học
# (token). Dòng governor chỉ nhận khi đó là việc DUY NHẤT của nhóm: «N việc … — đầu tiên: …» với N > 1 còn che việc khác của bác sĩ.
_RE_MOI_CHI = (
    re.compile(r"^Kiểm máy API (?P<dt>\S+): báo cáo (?P<ten>.+?) đã CŨ .*CHỜ BÁC SĨ DUYỆT gọi"),
    re.compile(r"^Đề tài (?P<dt>\S+): .*?(?P<ten>bình duyệt độc lập).*phan_bien_doc_lap_api\.py --de-cuong"),
    re.compile(r"^Research Governor · (?P<dt>\S+): 1 việc chờ người có thẩm quyền[^—]* — đầu tiên: \d+ mục phiếu (?P<ten>Hội đồng Khoa học) "),
)
# Dòng việc hệ «kế hoạch phân tích ↔ đặc tả phân tích G6 lệch» do governor sinh, chỉ nhận khi đó là việc DUY NHẤT của hệ (cùng lý do trên).
_RE_LECH_DAC_TA = re.compile(r"^Research Governor · (?P<dt>\S+): hệ còn 1 việc — đầu tiên: lech\w*: SAP ↔ đặc tả phân tích G6\b")



def _nap_ntd():
    ten = "_ntd_qdc"
    if ten not in sys.modules:
        sp = importlib.util.spec_from_file_location(ten, Path(__file__).resolve().parent / "nguyen_tac_duyet.py")
        m = importlib.util.module_from_spec(sp)
        sys.modules[ten] = m
        sp.loader.exec_module(m)
    return sys.modules[ten]


def cay_chinh() -> Path:
    """Cây làm việc CHÍNH (`git config ebm.cayChinh`); không khai ⇒ cây này. Ghi sổ vào worktree tạm là mất khi gỡ worktree."""
    try:
        r = subprocess.run(["git", "-C", str(REPO), "config", "--get", "ebm.cayChinh"], capture_output=True, text=True, timeout=5,
                           encoding="utf-8", errors="replace")
        p = Path((r.stdout or "").strip())
        return p if r.returncode == 0 and p.is_absolute() and p.is_dir() else REPO
    except (OSError, subprocess.SubprocessError):
        return REPO


def tep_so() -> Path:
    return cay_chinh() / "state" / TEN_SO


def _ngay(v: Any) -> dt.date | None:
    try:
        return dt.date.fromisoformat(v) if isinstance(v, str) else None
    except ValueError:
        return None


def _so_cong(g: Any) -> int | None:
    return int(g[1:]) if isinstance(g, str) and _RE_CONG.fullmatch(g) else None


def _duong_goi(goi: str, repo: Path = REPO) -> Path | None:
    """Tệp gói tìm ở cây chính, cây này rồi repo y khoa; không có ⇒ None. Không nhận đường dẫn tuyệt đối hay `..`."""
    p = Path(goi)
    if p.is_absolute() or ".." in p.parts:
        return None
    for g in dict.fromkeys((cay_chinh(), repo, _nap_ntd().goc_y_khoa())):
        if (g / p).is_file():
            return g / p
    return None


def loi_muc(m: Any) -> list[str]:
    """Lỗi KHUÔN của một mục (rỗng = đúng). Không phán nội dung y khoa."""
    if not isinstance(m, dict):
        return ["mục không phải đối tượng"]
    loi = [f"thiếu «{k}»" for k in BAT_BUOC if not (isinstance(m.get(k), str) and m[k].strip())]
    if loi:
        return loi
    if not _RE_MA.fullmatch(m["ma"]):
        loi.append(f"mã «{m['ma']}» phải là chữ in hoa, số, gạch nối")
    if m["tham_quyen"] not in {x for x, _ in _nap_ntd().PHAN_LOAI}:
        loi.append(f"thẩm quyền «{m['tham_quyen']}» ngoài danh mục TQ-01…15 (việc của hệ thì đừng ghi vào đây)")
    ch = m["cau_hoi"].strip()
    if not ch.endswith("?") or not _RE_TIENG_VIET.search(ch) or len(ch) > TRAN_CAU_HOI or "\n" in ch:
        loi.append(f"câu hỏi phải là MỘT câu tiếng Việt có dấu hỏi, ≤ {TRAN_CAU_HOI} ký tự")
    if m.get("truoc_cong") is not None and _so_cong(m["truoc_cong"]) is None:
        loi.append(f"truoc_cong «{m['truoc_cong']}» không phải G0…G10")
    ck = m.get("cham_khau")
    if ck is not None and not (isinstance(ck, list) and ck and all(_so_cong(g) is not None for g in ck)):
        loi.append("cham_khau phải là danh sách G0…G10")
    if m["de_tai"] == HE_THONG and (m.get("truoc_cong") or ck):
        loi.append("việc hệ thống không gắn cổng đề tài")
    if m.get("han") is not None and _ngay(m["han"]) is None:
        loi.append(f"hạn «{m['han']}» không phải ngày YYYY-MM-DD")
    lc = m.get("lua_chon")
    if lc is not None and not (isinstance(lc, list) and all(k in " ".join(map(str, lc)).lower() for k in ("hoãn", "không"))):
        loi.append("lựa chọn phải là danh sách có cả «hoãn» lẫn «không» (NTD-03)")
    if m.get("trang_thai", "cho") not in TRANG_THAI:
        loi.append(f"trạng thái «{m.get('trang_thai')}» lạ")
    if m.get("trang_thai") == "da_quyet" and not str((m.get("quyet") or {}).get("loi") or "").strip():
        loi.append("đã quyết mà không có nguyên văn lời bác sĩ (NTD-09)")
    return loi


def doc(tep: Path | None = None) -> tuple[list[dict], str | None]:
    """(các mục, lý do KHÔNG đọc được | None). Chưa có sổ ⇒ ([], None): chưa ai ghi gì. Hỏng, sai khuôn, trùng mã ⇒ có lý do."""
    tep = tep or tep_so()
    if not tep.exists():
        return [], None
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [], f"sổ không đọc được ({type(exc).__name__})"
    if not isinstance(d, dict) or d.get("schema") != SCHEMA or not isinstance(d.get("muc"), list):
        return [], "sổ sai khuôn"
    for i, m in enumerate(d["muc"], 1):
        loi = loi_muc(m)
        if loi:
            return [], f"mục {i} sai khuôn: {loi[0]}"
    ma = [m["ma"] for m in d["muc"]]
    trung = sorted({x for x in ma if ma.count(x) > 1})
    return ([], f"trùng mã {', '.join(trung)}") if trung else (d["muc"], None)


def ghi(muc: list[dict], tep: Path | None = None) -> None:
    tep = tep or tep_so()
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_name(tep.name + f".tam-{os.getpid()}")
    tam.write_text(json.dumps({"schema": SCHEMA, "muc": muc}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, tep)


# ───────────────────────── thứ tự · ưu tiên · dòng hòm việc (thuần) ─────────────────────────
def dang_cho(muc: list[dict]) -> list[dict]:
    """Mục chưa quyết, xếp theo thứ tự cổng → hạn → thứ tự ghi (NTD-05: đề tài trình theo thứ tự cổng)."""
    cho = [m for m in muc if m.get("trang_thai", "cho") == "cho"]
    return sorted(cho, key=lambda m: (99 if m.get("truoc_cong") is None else _so_cong(m["truoc_cong"]), m.get("han") or "9999-12-31"))


class SoHong(RuntimeError):
    """Có sổ mà không đọc được. Không phải «không còn câu nào chờ»."""


def cua_de_tai(de_tai: str, tep: Path) -> list[dict]:
    """Câu của MỘT đề tài đang chờ bác sĩ. Nút xác thực và bản đồ 3D đọc ở đây, để ba nơi bác sĩ nhìn nói cùng một điều."""
    muc, loi = doc(tep)
    if loi:
        raise SoHong(loi)
    return [m for m in dang_cho(muc) if m["de_tai"] == de_tai]


def chan_goi(cau: list[dict], cong) -> list[dict]:
    """Câu phải quyết trước khi trình gói của các cổng `cong`: mốc không vượt cổng cao nhất của gói, cùng luật với `hoan_dong_ky`."""
    cao = max(_so_cong(g) for g in cong)
    return [m for m in cau if m.get("truoc_cong") and _so_cong(m["truoc_cong"]) <= cao]


def moc(m: dict, hom_nay: dt.date | None = None) -> str:
    """«trước G1, hạn 30/12/2026 (còn 2 ngày)»; câu không có mốc nào ⇒ rỗng."""
    ra = [f"trước {m['truoc_cong']}"] if m.get("truoc_cong") else []
    han = _ngay(m.get("han"))
    if han:
        con = (han - (hom_nay or dt.date.today())).days
        ra.append(f"hạn {han:%d/%m/%Y} ({'đã quá hạn' if con < 0 else 'hôm nay' if con == 0 else f'còn {con} ngày'})")
    return ", ".join(ra)


def moc_chu(m: dict, hom_nay: dt.date | None = None) -> str:
    """Mốc thành một câu đọc được: «Cần trước G2», «Hạn 15/01/2027 (còn 18 ngày)»."""
    s = moc(m, hom_nay)
    return f"Cần {s}" if s.startswith("trước") else s[:1].upper() + s[1:]


def uu_tien(m: dict, hom_nay: dt.date) -> int:
    han = _ngay(m.get("han"))
    if m.get("truoc_cong") or (han and (han - hom_nay).days <= NGAY_GAP):
        return 1
    return 2 if han else 3


def _ten_ngan(de_tai: str) -> str:
    return next((k for k, v in _nap_ntd().BI_DANH_DE_TAI.items() if v == de_tai), "Hệ thống" if de_tai == HE_THONG else de_tai)


def dong_hom(muc: list[dict], hom_nay: dt.date | None = None) -> list[tuple]:
    """Mỗi đề tài MỘT dòng 👤 mang gói của câu đầu; các câu sau chỉ nêu mã. Dòng gấp hơn, hạn gần hơn đứng trước (thứ tự cổng chỉ so
    được trong cùng một đề tài)."""
    hom_nay = hom_nay or dt.date.today()
    theo: dict[str, list[dict]] = {}
    for m in dang_cho(muc):
        theo.setdefault(m["de_tai"], []).append(m)
    ra: list[tuple] = []
    khoa_xep: list[tuple[int, str]] = []
    for de_tai, ds in theo.items():
        dau = ds[0]
        uu, gan = min(uu_tien(m, hom_nay) for m in ds), min((m for m in ds if m.get("han")), key=lambda m: m["han"], default=None)
        moc = ""
        if gan:
            con = (_ngay(gan["han"]) - hom_nay).days
            moc = (f", hạn {_ngay(gan['han']):%d/%m/%Y}" + (f" ({gan['ma']})" if gan is not dau else "")
                   + (" — ĐÃ QUÁ HẠN" if con < 0 else ""))
        cong = f", trước {dau['truoc_cong']}" if dau.get("truoc_cong") else ""
        cham = f" [chạm {', '.join(dau['cham_khau'])}]" if dau.get("cham_khau") else ""
        tiep = f" · tiếp theo: {', '.join(m['ma'] for m in ds[1:])}" if len(ds) > 1 else ""
        goi: dict[str, Any] = {
            "cau_hoi": dau["cau_hoi"], "can_cu": f"gói {dau['goi']}" + (f" · {dau['can_cu']}" if dau.get("can_cu") else ""),
            "khuyen_nghi": dau["khuyen_nghi"] if dau["khuyen_nghi"].startswith("ĐỀ XUẤT") else f"ĐỀ XUẤT: {dau['khuyen_nghi']}",
            "lenh_ghi": dau["lenh_ghi"]}
        if isinstance(dau.get("lua_chon"), list) and dau["lua_chon"]:
            goi["lua_chon"] = [str(x) for x in dau["lua_chon"]]
        ra.append((uu, "👤", f"{_ten_ngan(de_tai)}: {len(ds)} quyết định chờ bác sĩ{moc}{cong} — {dau['cau_hoi']}{cham}{tiep}",
                   f"python3 tools/quyet_dinh_cho.py ds --de-tai {de_tai}  # gói: {dau['goi']}",
                   {"tham_quyen": [dau["tham_quyen"]], "goi": goi}))
        khoa_xep.append((uu, gan["han"] if gan else "9999-12-31"))
    return [ra[i] for i in sorted(range(len(ra)), key=khoa_xep.__getitem__)]


def _moi_ky(dong) -> tuple[str, str] | None:
    """(mã đề tài, cổng) khi đây là dòng 👤 mời ký/xác nhận một cổng; không khớp khuôn ⇒ None (giữ nguyên dòng, không giấu việc)."""
    k = next((k for k in (rx.match(str(dong[2])) for rx in _RE_MOI_KY) if k), None) if dong[1] == "👤" else None
    return (_nap_ntd().BI_DANH_DE_TAI.get(k["dt"], k["dt"]), k["g"]) if k else None


def hoan_dong_ky(de_xuat: list, muc: list[dict]) -> list:
    """Lời mời ký/xác nhận cổng N của đề tài còn câu phải quyết TRƯỚC cổng ≤ N ⇒ MỘT dòng ⏳ 🤖 ưu tiên 3 mỗi đề tài, nêu đúng câu còn
    chờ. Không khớp khuôn, không còn câu nào chờ ⇒ giữ nguyên dòng (thận trọng: không giấu việc của bác sĩ)."""
    cho = [m for m in dang_cho(muc) if m.get("truoc_cong")]
    ra: list = []
    gop: dict[str, tuple[int, set[str], list[str]]] = {}
    for dong in de_xuat:
        k = _moi_ky(dong)
        truoc = [m["ma"] for m in cho if k and m["de_tai"] == k[0] and _so_cong(m["truoc_cong"]) <= _so_cong(k[1])]
        if not k or not truoc:
            ra.append(dong)
            continue
        if k[0] not in gop:
            gop[k[0]] = (len(ra), set(), [])
            ra.append(None)
        gop[k[0]][1].add(k[1])
        gop[k[0]][2].extend(x for x in truoc if x not in gop[k[0]][2])
    for ma, (i, cong, ds) in gop.items():
        ra[i] = (3, "🤖", f"{_ten_ngan(ma)}: ⏳ {', '.join(sorted(cong, key=_so_cong))} chưa tới lượt xác thực — còn {len(ds)} quyết định phải "
                          f"chốt trước: {', '.join(ds)}; chốt xong điều phối tổng trình một gói",
                 f"python3 tools/quyet_dinh_cho.py ds --de-tai {ma}")
    return ra


def co_phieu_tham_dinh(goc_mea: Path, ma: str) -> bool:
    """Điều phối tổng đã từng cất phiếu bảy bước cho gói xác thực của đề tài này chưa. Chỉ xem CÓ hay không cho nhanh: phiếu có còn khớp
    gói hiện tại không thì `ky_mot_lan.py` đo lại lúc mở, lệch là nó không trình."""
    return any((goc_mea / "exports" / ma / "tham_dinh").glob("*_goi_xac_thuc_*.json"))


def gop_moi_ky(de_xuat: list, da_tham_dinh: Callable[[str], bool] | None = None) -> list:
    """Mọi lời mời ký/xác nhận cổng của CÙNG đề tài ⇒ MỘT dòng 👤 do điều phối tổng trình (bác sĩ 27/12/2026: «Tất cả phải qua điều phối
    tổng,điều phối tổng sẽ xử lí và chịu trách nhiệm trước chủ nhiệm đề tài;Các cổng không gặp trực tiếp chủ nhiệm đề tài»).

    Trước đó mỗi cổng mỗi dòng, mỗi dòng một lệnh trình ký riêng: C1a chốt xong hai quyết định là hiện ba dòng (G2, G2, G4). Đứng SAU
    `hoan_dong_ky`. Bước hiện tại là cổng thấp nhất; gói của cổng sau chưa có khi cổng trước chưa xong nên không mời trước. Lệnh là lệnh
    XEM (`ky_mot_lan.py` không `--ky`): nó đo lại và chỉ trình khi điều phối tổng đã thông qua. G2 là việc của Hội đồng, G8 là việc của
    người phản biện: nói đúng như thế, không mời chủ nhiệm ký. Gói chưa có phiếu thẩm định bảy bước (`da_tham_dinh(ma)` là False; None là
    không đo được, giữ dòng 👤) ⇒ còn là việc của điều phối tổng, 🤖 (bác sĩ 27/12/2026: thẩm định trước mọi kết luận, khuyến nghị)."""
    ra: list = []
    gop: dict[str, tuple[int, list[tuple[int, tuple]]]] = {}
    for dong in de_xuat:
        k = _moi_ky(dong)
        if not k:
            ra.append(dong)
            continue
        if k[0] not in gop:
            gop[k[0]] = (len(ra), [])
            ra.append(None)
        gop[k[0]][1].append((_so_cong(k[1]), dong))
    ntd = _nap_ntd()
    for ma, (i, ds) in gop.items():
        so = min(n for n, _ in ds)
        dau = [d for n, d in ds if n == so]
        khai = (ntd.tham_quyen_khai(d[4].get("tham_quyen")) if len(d) > 4 and isinstance(d[4], dict) else None for d in dau)
        tq = next((x for x in khai if x), None) or ntd.phan_loai(dau[0][2], dau[0][3])
        if so == 2:
            viec, hoi, nghi = (
                "điều phối tổng giao một bộ hồ sơ nộp Hội đồng Đạo đức (G2), không cần ký — nộp Hội đồng; có văn bản chấp thuận thì "
                "nhập số và ngày", "Bộ hồ sơ này đã nộp Hội đồng Đạo đức, hoặc đã có văn bản chấp thuận chưa?",
                "ĐỀ XUẤT: nộp bộ hồ sơ hiện hành; có văn bản thì bấm nút để nhập số và ngày")
        elif so == 8:
            viec, hoi, nghi = (
                "điều phối tổng chuyển bản thảo cho người phản biện độc lập (G8), chủ nhiệm không ký phần này — xem còn chờ gì",
                "Đã có nhận xét của người phản biện độc lập chưa?",
                "ĐỀ XUẤT: gửi bản thảo cho người phản biện; có nhận xét thật thì họ tự ghi, chủ nhiệm không ký thay")
        else:
            viec, hoi, nghi = (
                f"điều phối tổng trình MỘT gói để chủ nhiệm xác thực một lần, đang ở G{so} — xem trọn nội dung rồi thông qua",
                "Bác sĩ xác thực gói này để thông qua chưa?", "ĐỀ XUẤT: xem trọn gói bằng lệnh của dòng này rồi bấm nút, xác thực một lần")
        ho_so = next((m.group(0) for _, d in ds for m in [_RE_HO_SO.search(str(d[3]))] if m), "") if so == 2 else ""
        uu = min(d[0] for _, d in ds)
        if ho_so.startswith(CHUA_CO_GOI_NOP):   # phần của hệ chưa xong thì không mời bác sĩ (NTD-02)
            ra[i] = (uu, "🤖", f"{_ten_ngan(ma)}: hồ sơ nộp Hội đồng Đạo đức (G2) chưa dựng gói nộp — điều phối tổng dựng xong mới trình",
                     ho_so[len(CHUA_CO_GOI_NOP):])
            continue
        if so != 8 and da_tham_dinh and not da_tham_dinh(ma):
            ra[i] = (uu, "🤖", f"{_ten_ngan(ma)}: điều phối tổng phải thẩm định bảy bước cho gói đang ở G{so} rồi mới trình chủ nhiệm",
                     f"python3 tools/ky_mot_lan.py --study {ma} --cho-tham-dinh")
            continue
        ra[i] = (uu, "👤", f"{_ten_ngan(ma)}: {viec}", f"python3 tools/ky_mot_lan.py --study {ma}" + (f" · {ho_so}" if ho_so else ""),
                 {**({"tham_quyen": [tq]} if tq else {}), "goi": {"cau_hoi": hoi, "khuyen_nghi": nghi, "lenh_ghi": NUT_XAC_THUC}})
    return ra


def hoan_dong_chi_api(de_xuat: list, muc: list[dict], capa_mo: Callable[[str], list[str] | None] | None = None) -> list:
    """Dòng mời chi cho lượt đọc lại đề cương mà đề cương CÒN SẮP ĐỔI ⇒ MỘT dòng ⏳ 🤖 ưu tiên 3 mỗi đề tài, nêu đúng thứ còn chờ.

    Còn sắp đổi = có quyết định chờ mang `cham_khau` (đồng ý là mở khâu ra sửa), hoặc có phiếu CAPA mở (`capa_mo(ma)`; None là không
    đo được ⇒ không tính). Trả tiền lúc này là đọc một bản sắp cũ. 26/12/2026: C1a đóng phiếu CAPA cuối trong khi các điểm sửa kế hoạch
    phân tích còn chờ duyệt ⇒ dòng mời chi hiện lại ngay. Không còn gì chờ ⇒ giữ nguyên dòng."""
    cham: dict[str, list[str]] = {}
    for m in dang_cho(muc):
        if m.get("cham_khau"):
            cham.setdefault(m["de_tai"], []).append(m["ma"])
    bi_danh = _nap_ntd().BI_DANH_DE_TAI
    ra: list = []
    gop: dict[str, tuple[int, list[str], list[str]]] = {}
    for dong in de_xuat:
        khop = next((k for k in (rx.match(str(dong[2])) for rx in _RE_MOI_CHI) if k), None) if dong[1] in ("👤", "🛎") else None
        ma = bi_danh.get(khop["dt"], khop["dt"]) if khop else ""
        cho = [*cham.get(ma, []), *((capa_mo(ma) if capa_mo else None) or [])] if ma else []
        if not cho:
            ra.append(dong)
            continue
        if ma not in gop:
            gop[ma] = (len(ra), [], cho)
            ra.append(None)
        if khop["ten"] not in gop[ma][1]:
            gop[ma][1].append(khop["ten"])
    for ma, (i, ten, cho) in gop.items():
        ra[i] = (3, "🤖", f"{_ten_ngan(ma)}: ⏳ chưa tới lượt chi cho việc đọc lại đề cương ({'; '.join(ten)}) — đề cương còn sắp đổi theo "
                          f"{', '.join(cho)}; chạy MỘT lượt trên bản đã khoá lại, lúc đó hòm việc tự mời",
                 f"python3 tools/quyet_dinh_cho.py ds --de-tai {ma}")
    return ra


def hoan_dong_dac_ta(de_xuat: list, muc: list[dict]) -> list:
    """Dòng «hệ còn việc: đặc tả phân tích G6 lệch kế hoạch phân tích» của đề tài có quyết định chờ mà đồng ý là mở khâu ≤ G4 ra sửa ⇒ ⏳.

    Kế hoạch phân tích còn sắp đổi thì khớp đặc tả lúc này là sửa một bản bác sĩ đã duyệt theo văn bản sắp cũ. 27/12/2026: C1a có 20 chỗ
    lệch nằm trong chính gói đang chờ bác sĩ, mà hòm việc ghi «máy chạy được ngay». Không còn gì chờ ⇒ giữ nguyên dòng."""
    cham: dict[str, list[str]] = {}
    for m in dang_cho(muc):
        so = [n for n in map(_so_cong, m.get("cham_khau") or []) if n is not None]
        if so and min(so) <= 4:
            cham.setdefault(m["de_tai"], []).append(m["ma"])
    bi_danh = _nap_ntd().BI_DANH_DE_TAI
    ra = []
    for dong in de_xuat:
        khop = _RE_LECH_DAC_TA.match(str(dong[2])) if dong[1] == "🤖" else None
        ma = bi_danh.get(khop["dt"], khop["dt"]) if khop else ""
        if not cham.get(ma):
            ra.append(dong)
            continue
        ra.append((3, "🤖", f"{_ten_ngan(ma)}: ⏳ chưa tới lượt chỉnh đặc tả phân tích G6 theo kế hoạch phân tích — kế hoạch còn sắp đổi theo "
                            f"{', '.join(cham[ma])}; bác sĩ quyết xong thì sửa một lượt rồi trình duyệt lại đặc tả",
                   f"python3 tools/quyet_dinh_cho.py ds --de-tai {ma}"))
    return ra


# ───────────────────────── CLI ─────────────────────────
def _in(m: dict, hom_nay: dt.date) -> None:
    han = _ngay(m.get("han"))
    con = f" · hạn {han:%d/%m/%Y} (còn {(han - hom_nay).days} ngày)" if han else ""
    print(f"\n[{m['ma']}] {_ten_ngan(m['de_tai'])} · {m['tham_quyen']}"
          + (f" · trước {m['truoc_cong']}" if m.get("truoc_cong") else "") + con)
    print(f"  Câu hỏi     : {m['cau_hoi']}\n  Khuyến nghị : {m['khuyen_nghi']}\n  Gói         : {m['goi']}")
    if m.get("can_cu"):
        print(f"  Căn cứ thêm : {m['can_cu']}")
    print(f"  Khi đồng ý  : {m['lenh_ghi']}")
    if m.get("trang_thai", "cho") != "cho":
        q = m.get("quyet") or {}
        print(f"  Kết quả     : {m['trang_thai']} {q.get('luc', '')} — «{q.get('loi') or q.get('ly_do') or ''}»")


def bam_goi(goi: str, repo: Path = REPO) -> str | None:
    """Mã băm của gói căn cứ; không thấy tệp ⇒ None. Quyết định gắn với đúng bản này (NTD-12)."""
    p = _duong_goi(goi, repo)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p else None


def _dong(m: dict, trang_thai: str, them: dict, repo: Path = REPO) -> None:
    m["trang_thai"] = trang_thai
    m["quyet"] = {**them, "luc": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "bam_goi": bam_goi(m["goi"], repo)}


def ghi_loi_bac_si(tra_loi: dict[str, str], nguon: str, tep: Path, repo: Path = REPO) -> list[dict]:
    """Ghi lời bác sĩ trả lời nhiều câu trong MỘT lần, nguyên văn; một câu không ghi được thì không ghi câu nào (ValueError).

    Nơi gọi phải chắc đây là lời của người thật: khung chat (lệnh `xong`), hoặc hộp xác nhận của máy khi trả lời trên bản đồ 3D."""
    muc, loi = doc(tep)
    if loi:
        raise SoHong(loi)
    cho = {m["ma"]: m for m in muc if m.get("trang_thai", "cho") == "cho"}
    for ma, chu in tra_loi.items():
        if ma not in cho:
            raise ValueError(f"{ma}: câu này không còn chờ trả lời")
        if not str(chu).strip():
            raise ValueError(f"{ma}: chưa có câu trả lời")
    for ma, chu in tra_loi.items():
        _dong(cho[ma], "da_quyet", {"loi": str(chu).strip(), "nguon": nguon}, repo)
    ghi(muc, tep)
    return [cho[ma] for ma in tra_loi]


def _dong_muc(muc: list[dict], ma: str, trang_thai: str, them: dict, tep: Path) -> int:
    m = next((x for x in muc if x["ma"] == ma), None)
    if m is None or m.get("trang_thai", "cho") != "cho":
        print(f"❌ {ma}: " + ("không có trong sổ" if m is None else f"đã {m['trang_thai']} — đổi ý thì ghi mục MỚI (NTD-12)"))
        return 1
    _dong(m, trang_thai, them)
    ghi(muc, tep)
    print(f"✅ {ma}: {trang_thai}" + (f" — máy làm tiếp: {m['lenh_ghi']}" if trang_thai == "da_quyet" else ""))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sổ quyết định chờ bác sĩ")
    ap.add_argument("--so", type=Path, help="đường dẫn sổ (mặc định state/quyet-dinh-cho.json của cây chính)")
    con = ap.add_subparsers(dest="lenh", required=True)
    p = con.add_parser("ds")
    p.add_argument("--de-tai")
    p.add_argument("--tat-ca", action="store_true")
    p.add_argument("--json", action="store_true")
    p = con.add_parser("them")
    p.add_argument("--tu-tep", type=Path, required=True)
    p.add_argument("--ghi", action="store_true")
    for ten, co in (("xong", "--loi"), ("bo", "--ly-do")):
        p = con.add_parser(ten)
        p.add_argument("ma")
        p.add_argument(co, required=True)
    con.add_parser("kiem")
    a = ap.parse_args(argv)
    tep, hom_nay = a.so or tep_so(), dt.date.today()
    muc, loi = doc(tep)
    if loi:
        print(f"⚪ {tep}: {loi} — KHÔNG phải «không còn gì chờ quyết»", file=sys.stderr)
        return 2
    if a.lenh == "ds":
        ds = [m for m in (muc if a.tat_ca else dang_cho(muc)) if not a.de_tai or m["de_tai"] == a.de_tai]
        if a.json:
            print(json.dumps(ds, ensure_ascii=False, indent=1))
            return 0
        print(f"{len(ds)} quyết định" + ("" if a.tat_ca else " chờ bác sĩ") + (f" của {a.de_tai}" if a.de_tai else ""))
        for m in ds:
            _in(m, hom_nay)
        print("\nCần bác sĩ kiểm chứng.")
        return 0
    if a.lenh == "them":
        try:
            moi = json.loads(a.tu_tep.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"❌ {a.tu_tep}: không đọc được ({type(exc).__name__})")
            return 2
        moi = moi if isinstance(moi, list) else [moi]
        co, loi_ds = {m["ma"] for m in muc}, []
        for m in moi:
            ten = m.get("ma") if isinstance(m, dict) else "?"
            ds = loi_muc(m)
            if not ds and m.get("trang_thai", "cho") != "cho":
                ds = ["mục mới phải ở trạng thái chờ"]
            if not ds and ten in co:
                ds = ["mã đã có trong sổ (đổi ý hoặc đổi gói ⇒ mã mới, NTD-12)"]
            if not ds and _duong_goi(m["goi"]) is None:
                ds = [f"không thấy gói {m['goi']}"]
            loi_ds += [f"{ten}: {x}" for x in ds]
            co.add(ten)
        if loi_ds:
            print("❌ chưa ghi gì:\n  " + "\n  ".join(loi_ds))
            return 1
        luc = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        for m in moi:
            _in(m, hom_nay)
        if a.ghi:
            ghi(muc + [{**m, "trang_thai": "cho", "ghi_luc": luc} for m in moi], tep)
        print(f"\n{'✅ đã ghi' if a.ghi else 'chạy khô, thêm --ghi để ghi'}: {len(moi)} mục → {tep}")
        return 0
    if a.lenh in ("xong", "bo"):
        van = (a.loi if a.lenh == "xong" else a.ly_do).strip()
        if not van:
            print("❌ phải chép nguyên văn lời bác sĩ (NTD-09)" if a.lenh == "xong" else "❌ phải nêu lý do")
            return 1
        return _dong_muc(muc, a.ma, "da_quyet" if a.lenh == "xong" else "bo", {"loi" if a.lenh == "xong" else "ly_do": van}, tep)
    # kiem
    cho, loi_ds = dang_cho(muc), []
    for m in cho:
        if _duong_goi(m["goi"]) is None:
            loi_ds.append(f"{m['ma']}: không thấy gói {m['goi']}")
        han = _ngay(m.get("han"))
        if han and han < hom_nay:
            loi_ds.append(f"{m['ma']}: quá hạn {(hom_nay - han).days} ngày")
    print(f"{'🔴' if loi_ds else '🟢'} sổ quyết định: {len(cho)} chờ · {len(muc) - len(cho)} đã đóng"
          + ("\n  " + "\n  ".join(loi_ds) if loi_ds else ""))
    return 1 if loi_ds else 0


if __name__ == "__main__":
    raise SystemExit(main())
