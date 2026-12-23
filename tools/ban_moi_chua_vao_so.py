#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BẢN MỚI CHƯA VÀO SỔ TRA — nối dashboard hiện hành với tra cứu điểm khám (22/12/2026, BH194).

Vì sao có: `tra_diem_kham.py` chỉ đọc sổ cái `EBM_MASTER.json`, còn sổ chỉ đổi khi có lượt nạp được bác sĩ đồng ý. Đo 22/12/2026:
178/178 dashboard hiện hành mới hơn sổ — 61 lát cắt chưa từng nạp, 117 lát cắt còn ở bản cũ; ~1.230 mục chưa có trong sổ (76 mục «Áp
dụng») và ~139 mục đã có thẻ nhưng QUYẾT ĐỊNH hoặc MỨC CHỨNG CỨ nay khác. Câu «sốt xuất huyết dengue khi nào nhập viện» ra thẻ WHO chung
mà không một chữ cho biết đã có bản Dengue riêng. Sổ im lặng về độ cũ của chính nó là xanh giả.

Công cụ làm HAI việc, cả hai chỉ DẪN ĐƯỜNG:
  1. `tim()` — dashboard hiện hành có mục khớp câu hỏi mà mục đó chưa vào sổ. Khớp bằng CHÍNH bộ khớp của tra điểm khám (không có bộ khớp
     thứ hai) nên cùng độ chặt: thà im hơn báo lạc đề.
  2. `co_the_cu()` — thẻ đang hiện thuộc lát cắt đã có bản mới hơn, và mục cùng tiêu đề ở bản đó đã đổi quyết định, mức chứng cứ hoặc
     cách làm.

LUẬT N4 giữ nguyên: nội dung chưa duyệt KHÔNG hiện lúc đang khám. Chỉ in tên chủ đề, ngày bản, mã ITEM và đường mở — không in khuyến cáo,
quyết định, mức chứng cứ hay tiêu đề mục (tiêu đề mục thường đã là khuyến cáo).

Luật «mục đã có trong sổ»: có thẻ đã duyệt mang CÙNG tiêu đề sau chuẩn hoá (chữ thường, bỏ dấu câu và khoảng trắng thừa). Không so theo
PMID: một guideline sinh hàng chục mục cùng PMID, so như vậy là nói «đã có» cho mục chưa hề nạp. Mục chỉ sửa câu chữ tiêu đề vì thế bị đếm
là «chưa vào sổ» — sai về chiều an toàn (bác sĩ mở bản mới).

Chỉ mục `state/chi-muc-ban-hien-hanh.json` (ngoài git) chỉ giữ trường cần để khớp, làm mới tăng dần theo mtime + kích thước tệp; ≤ TRAN_DOC_NGAY
tệp đổi thì đọc ngay trong lượt tra, nhiều hơn thì phóng dựng nền và in ⚪ — không im lặng. Hỏng chỉ mục không bao giờ làm hỏng câu trả lời
chính.

Dùng:  python3 tools/ban_moi_chua_vao_so.py --do-phu      # sổ tra đang chậm hơn dashboard bao nhiêu
       python3 tools/ban_moi_chua_vao_so.py --lam-moi     # dựng/làm mới chỉ mục
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from datetime import datetime
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

GOC = Path(__file__).resolve().parents[1]
if str(GOC / "tools") not in sys.path:
    sys.path.insert(0, str(GOC / "tools"))

PHIEN_BAN = 1
TEN_CHI_MUC = "chi-muc-ban-hien-hanh.json"
TEN_KHOA = "chi-muc-ban-hien-hanh.khoa"
TRAN_DOC_NGAY = 3            # số dashboard đổi được đọc ngay trong lượt tra (≈0,1 giây/tệp); nhiều hơn ⇒ dựng nền
TRAN_HIEN = 3                # số chủ đề báo ra trong một lượt tra
TRAN_MA_MUC = 6
HAN_KHOA_GIAY = 900          # khoá dựng nền cũ hơn mức này là của tiến trình đã chết
_TEN = re.compile(r"(WebDashboard_.+)_(\d{8})\.html")
_RE_NGUON_BAN = re.compile(r"(?:nạp từ dashboard|phiên bản nối tiếp)\s+(\S+?\.html)")


def chuan(s) -> str:
    """Tiêu đề chuẩn hoá để so «đã có trong sổ»: NFC, chữ thường, dấu câu và khoảng trắng gộp thành một dấu cách."""
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFC", str(s or "")).lower()).strip()


def _ngay_vn(yyyymmdd: str) -> str:
    return "%s/%s/%s" % (yyyymmdd[6:8], yyyymmdd[4:6], yyyymmdd[:4])


def ban_hien_hanh(dash: Path) -> list[Path]:
    """Mỗi lát cắt giữ bản ngày lớn nhất — cùng luật `tham_dinh_trong_phien.ban_hien_hanh`, chép tối thiểu để lượt tra không phải nạp
    module lớn; `test_ban_moi_chua_vao_so_20261222.py` ép hai hàm trả kết quả như nhau."""
    moi: dict[str, tuple[str, Path]] = {}
    for f in Path(dash).glob("WebDashboard_*.html"):
        m = _TEN.fullmatch(f.name)
        if m and (m.group(1) not in moi or m.group(2) > moi[m.group(1)][0]):
            moi[m.group(1)] = (m.group(2), f)
    return sorted(f for _, f in moi.values())


def _dau_tep(f: Path) -> list[int]:
    st = f.stat()
    return [st.st_mtime_ns, st.st_size]


def _doc_mot(f: Path) -> dict:
    """Trích trường cần để khớp từ một dashboard. Không đọc được ⇒ {'loi': …} (vẫn vào chỉ mục, để báo ⚪ chứ không biến mất)."""
    import build_ban_doc_chung_cu as bd
    try:
        d = bd.extract_data(f.read_text(encoding="utf-8"))
    except (SystemExit, OSError, UnicodeDecodeError, ValueError) as e:
        return {"loi": str(e)[:160]}
    if not isinstance(d, dict) or not isinstance(d.get("items"), list):
        return {"loi": "khối DATA không có danh sách mục"}
    meta = d.get("meta") if isinstance(d.get("meta"), dict) else {}
    muc = []
    for it in d["items"]:
        if not isinstance(it, dict) or not str(it.get("title") or "").strip():
            continue
        p = it.get("pico") if isinstance(it.get("pico"), dict) else {}
        muc.append({"id": str(it.get("id") or ""), "title": str(it.get("title")),
                    "P": str(p.get("P") or it.get("population") or ""), "I": str(p.get("I") or ""), "O": str(p.get("O") or ""),
                    "decision": str(it.get("decision") or ""), "gradeLevel": str(it.get("gradeLevel") or ""),
                    "action": str(it.get("action") or "")})
    return {"chu_de": str(meta.get("question") or "").strip(), "muc": muc}


def _vault() -> Path | None:
    try:
        import xuat_obsidian as x
        v = x.vault_mac_dinh()
        return v if (v / ".ebm-manifest.json").is_file() else None
    except Exception:            # noqa: BLE001 — vault chỉ thêm tiện ích; thiếu vault không được làm hỏng chỉ mục
        return None


def _cong_va_trang(vault: Path | None) -> tuple[dict, dict]:
    """({tên dashboard: {'sha','ma'}} từ manifest vault, {tên lát cắt: (ngày, tên trang)}) — bằng chứng ĐÃ CÓ, không chạy lại cổng."""
    cong, trang = {}, {}
    if vault is None:
        return cong, trang
    try:
        m = json.loads((vault / ".ebm-manifest.json").read_text(encoding="utf-8"))
        cong = {k: {"sha": v.get("sha"), "ma": v.get("cong_ma")} for k, v in (m.get("nguon") or {}).items() if isinstance(v, dict)}
    except (OSError, ValueError, AttributeError):
        pass
    for f in (vault / "00 Vấn đề lâm sàng").glob("*.md"):
        try:
            with f.open(encoding="utf-8") as h:
                dau = h.read(1500)
        except (OSError, UnicodeDecodeError):
            continue
        k = re.search(r'^chu_de: "?([^"\n]+?)_(\d{8})"?\s*$', dau, re.M)
        if k:
            trang[k.group(1)] = (k.group(2), f.stem)
    return cong, trang


def _bam(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()[:16]


def _slug(goc: str) -> str:
    return re.sub(r"^WebDashboard_(?:EBM_(?:VanDeCuThe_)?)?", "", goc)


def doc_chi_muc(state: Path) -> dict:
    try:
        d = json.loads((state / TEN_CHI_MUC).read_text(encoding="utf-8"))
        if d.get("phien_ban") == PHIEN_BAN and isinstance(d.get("tep"), dict):
            return d
    except (OSError, ValueError, AttributeError):
        pass
    return {"phien_ban": PHIEN_BAN, "tep": {}}


def _ghi(state: Path, d: dict) -> None:
    """Ghi nguyên tử: lượt tra khác đang đọc không bao giờ thấy tệp dở."""
    state.mkdir(parents=True, exist_ok=True)
    fd, tam = tempfile.mkstemp(prefix=TEN_CHI_MUC, dir=str(state))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as h:
            json.dump(d, h, ensure_ascii=False, separators=(",", ":"))
        os.replace(tam, state / TEN_CHI_MUC)
    except OSError:
        try:
            os.unlink(tam)
        except OSError:
            pass
        raise


def lam_moi(goc: Path, state: Path, tran: int | None = None, voi_vault: bool = True, ghi: bool = True) -> dict:
    """Làm mới chỉ mục. `tran` = số tệp tối đa đọc trong lượt này (None = hết); `ghi=False` = chỉ đọc (MCP, kiểm thử). Trả {'chi_muc',
    'con_lai': [tên chưa đọc]}."""
    d = doc_chi_muc(state)
    hh = {f.name: f for f in ban_hien_hanh(goc / "EBM-Dashboards")}
    cu = d["tep"]
    moi = {}
    can = []
    for ten, f in hh.items():
        dau = _dau_tep(f)
        if isinstance(cu.get(ten), dict) and cu[ten].get("dau") == dau:
            moi[ten] = cu[ten]
        else:
            can.append((ten, f, dau))
    lam = can if tran is None else can[:tran] if len(can) <= tran else []
    for ten, f, dau in lam:
        moi[ten] = dict(_doc_mot(f), dau=dau)
    if voi_vault and (lam or any("cong" not in v for v in moi.values())):
        cong, trang = _cong_va_trang(_vault())
        for ten, v in moi.items():
            c = cong.get(ten)
            v["cong"] = "dat" if c and c["ma"] == 0 and c["sha"] == _bam(hh[ten]) else "chua_co"
            m = _TEN.fullmatch(ten)
            t = trang.get(_slug(m.group(1)))
            v["trang"] = t[1] if t and t[0] == m.group(2) else ""
    con = [ten for ten, _f, _d in can if ten not in moi]
    # Tệp vừa bị sửa mà chưa kịp đọc lại: dùng tạm mục của lần đọc trước để vẫn DẪN được tới đúng dashboard, đánh dấu `cho_doc`. Trước 23/12/2026 cả tệp biến khỏi lượt tra,
    # nên hôm nhiều dashboard cùng được sửa (đo: 169/190) câu «sốt xuất huyết khi nào nhập viện» không dẫn tới đâu.
    for ten in con:
        if isinstance(cu.get(ten), dict):
            moi[ten] = dict(cu[ten], cho_doc=True, cong="chua_co")
    doi = bool(lam) or set(moi) != set(cu) or moi != cu
    d = {"phien_ban": PHIEN_BAN, "luc": datetime.now().isoformat(timespec="seconds"), "tep": moi}
    if doi and not con and ghi:
        _ghi(state, d)
    return {"chi_muc": d, "con_lai": con}


def _giu_khoa(state: Path) -> bool:
    """Một lượt dựng nền tại một thời điểm. Khoá tạo độc quyền (O_EXCL); khoá quá HAN_KHOA_GIAY coi như của tiến trình đã chết."""
    p = state / TEN_KHOA
    try:
        state.mkdir(parents=True, exist_ok=True)
        if p.exists() and time.time() - p.stat().st_mtime > HAN_KHOA_GIAY:
            p.unlink()
        os.close(os.open(str(p), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return True
    except OSError:
        return False


def phong_nen(state: Path) -> bool:
    """Phóng dựng chỉ mục ở nền, tách khỏi lượt tra. Không phóng dưới pytest (kiểm thử không được sinh tiến trình lạc)."""
    if os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("EBM_KHONG_PHONG_NEN"):
        return False
    kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": str(GOC)}
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True
    try:
        subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), "--lam-moi", "--state", str(state)], **kw)
        return True
    except OSError:
        return False


def ngay_trong_so(cards: list[dict]) -> dict[str, str]:
    """{lát cắt: ngày bản mới nhất ĐÃ có thẻ} — đọc từ history của thẻ (cùng khuôn `ingest_dashboard.card_dashboard_names`)."""
    ra: dict[str, str] = {}
    for c in cards:
        for h in c.get("history") or []:
            for ten in _RE_NGUON_BAN.findall(str((h or {}).get("change") or "")) if isinstance(h, dict) else ():
                m = _TEN.fullmatch(unicodedata.normalize("NFC", ten))
                if m and m.group(2) > ra.get(m.group(1), ""):
                    ra[m.group(1)] = m.group(2)
    return ra


_BUNG = ((re.compile(r"\bĐTĐ\b"), "đái tháo đường"), (re.compile(r"\bTHA\b"), "tăng huyết áp"), (re.compile(r"\bNMCT\b"), "nhồi máu cơ tim"))


def _bung(s: str) -> str:
    """Bung viết tắt ở phía DASHBOARD: bộ khớp chỉ bung ở phía câu hỏi, nên câu «đái tháo đường» không chạm được tên chủ đề viết «ĐTĐ»."""
    for mau, day_du in _BUNG:
        s = mau.sub(day_du, s)
    return s


def _the_gia(ten: str, tt: dict, it: dict) -> dict:
    """Mục dashboard dưới dạng thẻ để chạy qua bộ khớp của tra điểm khám — cùng ánh xạ trường như `ingest_dashboard.build_card`."""
    return {"id": "%s#%s" % (ten, it["id"] or it["title"][:40]), "topic": _bung(it["title"]),
            "pico_question": ("%s — %s" % (it["I"], it["O"])).strip(" —") or it["title"],
            "pico": {"population": it["P"]}, "recommendation": it["action"] or it["title"], "source": {"title": tt.get("chu_de") or ""},
            "decision": it["decision"], "date_added": _TEN.fullmatch(ten).group(2), "_dash": ten, "_ma": it["id"]}


def muc_chua_vao_so(chi_muc: dict, cards: list[dict]) -> list[dict]:
    """Thẻ giả của mọi mục hiện hành mà sổ chưa có thẻ cùng tiêu đề, chỉ xét dashboard MỚI HƠN bản đã nạp của lát cắt."""
    co = {chuan(c.get("topic")) for c in cards}
    da = ngay_trong_so(cards)
    ra = []
    for ten, tt in (chi_muc.get("tep") or {}).items():
        m = _TEN.fullmatch(ten)
        if not m or m.group(2) <= da.get(m.group(1), ""):
            continue
        ra += [_the_gia(ten, tt, it) for it in tt.get("muc") or [] if chuan(it["title"]) not in co]
    return ra


def _the_chu_de(ten: str, tt: dict) -> dict:
    """Thẻ giả ở mức CHỦ ĐỀ: tên câu hỏi của dashboard. Câu «tăng huyết áp khó kiểm soát» trúng tên chủ đề dù không mục nào mang đủ chữ."""
    return {"id": ten, "topic": _bung(tt["chu_de"])[:200], "pico_question": "", "pico": {}, "recommendation": tt["chu_de"],
            "source": {"title": tt["chu_de"]}, "decision": "", "date_added": _TEN.fullmatch(ten).group(2), "_dash": ten, "_ma": ""}


def _dung_chu_de(cau_hoi: str, chu_de: str, df: dict, so_ban: int, t, co_muc: bool) -> bool:
    """Tên chủ đề có nói về điều đang hỏi không: chung ≥2 từ nội dung, hoặc chung một từ hiếm (≤8% số dashboard). Chặn mục lẻ nằm trong
    dashboard khác hẳn: «gãy xương đùi trẻ em» từng dẫn sang tiên lượng động kinh chỉ vì một mục nhắc gãy xương."""
    hoi = {tk[0] for tk in t._phan_tich_cau_hoi(cau_hoi)["tk"]}
    chung = hoi & set(t._tach(_bung(chu_de)))
    if not co_muc:                        # chỉ trúng tên chủ đề: tên phải mang ĐỦ mọi từ nội dung của câu hỏi
        return chung == hoi
    return len(chung) >= 2 or any(df.get(x, 0) <= max(1, 0.08 * so_ban) for x in chung)


def _ten_ngan(tt: dict, tran: int = 130) -> str:
    """Tên hiện ra: tên trang Obsidian (đã rút gọn sẵn) hoặc câu hỏi cắt ở ranh giới từ."""
    s = tt.get("trang") or tt.get("chu_de") or ""
    return s if len(s) <= tran else s[:tran].rsplit(" ", 1)[0].rstrip(" ,;:—–-") + "…"


def tim(cau_hoi: str, cards: list[dict], goc: Path = GOC, state: Path | None = None, phong=phong_nen, ghi: bool = True) -> dict:
    """Dashboard hiện hành có mục khớp câu hỏi mà chưa vào sổ.

    Trả {'do_duoc': bool, 'ly_do': str, 'chua_lap': int, 'ban': [{ten, chu_de, ngay, ma, trang, cong}], 'chi_muc': dict}."""
    state = state or goc / "state"
    try:
        kq = lam_moi(goc, state, tran=TRAN_DOC_NGAY, voi_vault=False, ghi=ghi)
    except OSError as e:
        return {"do_duoc": False, "ly_do": "không đọc/ghi được chỉ mục: %s" % str(e)[:120], "chua_lap": 0, "ban": [], "chi_muc": {}}
    cm, con = kq["chi_muc"], kq["con_lai"]
    if ghi and (con or any("cong" not in v for v in cm["tep"].values())):
        phong(state)
    if not cm["tep"]:
        return {"do_duoc": False, "ly_do": ("chỉ mục đang dựng ở nền" if ghi else "chỉ mục chưa dựng") if con else "không thấy dashboard nào ở EBM-Dashboards/",
                "chua_lap": len(con), "ban": [], "chi_muc": cm}
    import tra_diem_kham as t
    muc = muc_chua_vao_so(cm, cards)
    the = muc + [_the_chu_de(ten, cm["tep"][ten]) for ten in sorted({x["_dash"] for x in muc}) if cm["tep"][ten].get("chu_de")]
    df: dict[str, int] = {}
    for tt in cm["tep"].values():
        for x in set(t._tach(_bung(tt.get("chu_de") or ""))):
            df[x] = df.get(x, 0) + 1
    # MỘT lượt khớp rồi gom theo dashboard, tốt nhất trước. Bỏ dashboard đã xét rồi khớp lại từ đầu thì mỗi lượt dựng lại chỉ mục của cả nghìn thẻ giả (3–4 giây/câu).
    theo_ban: dict[str, list[dict]] = {}
    for k in t.tra_chi_tiet(cau_hoi, the, tran=len(the) or 1)[0] if the else []:
        theo_ban.setdefault(k["_dash"], []).append(k)
    ban = []
    for ten, cua in theo_ban.items():
        ma, tt = [k["_ma"] for k in cua if k["_ma"]], cm["tep"][ten]
        if len(ma) >= 2 or _dung_chu_de(cau_hoi, tt.get("chu_de") or "", df, len(cm["tep"]), t, bool(ma)):
            ban.append({"ten": ten, "chu_de": _ten_ngan(tt) or ten, "ngay": _TEN.fullmatch(ten).group(2), "ma": ma[:TRAN_MA_MUC],
                        "trang": tt.get("trang") or "", "cong": tt.get("cong") or "chua_co"})
        if len(ban) == TRAN_HIEN:
            break
    return {"do_duoc": True, "ly_do": "", "chua_lap": len(con) + sum(1 for v in cm["tep"].values() if v.get("loi")), "ban": ban, "chi_muc": cm}


def co_the_cu(card: dict, chi_muc: dict, da_nap: dict[str, str]) -> dict | None:
    """Thẻ thuộc lát cắt đã có bản MỚI HƠN chưa vào sổ, và mục cùng tiêu đề ở bản đó đã khác.

    {'ten','ngay','ma','doi': tập con của ('quyet_dinh','muc','cach_lam')} hoặc None. Không thấy mục cùng tiêu đề ⇒ None: không đoán."""
    goc_the = ngay_trong_so([card])
    for ten, tt in (chi_muc.get("tep") or {}).items():
        m = _TEN.fullmatch(ten)
        if tt.get("cho_doc"):       # mục của lần đọc trước: đủ để dẫn đường, không đủ để nói «bản mới đã đổi quyết định»
            continue
        if not m or m.group(1) not in goc_the or m.group(2) <= max(goc_the[m.group(1)], da_nap.get(m.group(1), "")):
            continue
        for it in tt.get("muc") or []:
            if chuan(it["title"]) != chuan(card.get("topic")):
                continue
            doi = []
            if it["decision"] != str(card.get("decision") or ""):
                doi.append("quyet_dinh")
            if it["gradeLevel"] != str(card.get("gradeLevel") or ""):
                doi.append("muc")
            if chuan(it["action"] or it["title"]) != chuan(card.get("recommendation")):
                doi.append("cach_lam")
            if doi:
                return {"ten": ten, "ngay": m.group(2), "ma": it["id"], "doi": doi}
    return None


_TEN_DOI = {"quyet_dinh": "QUYẾT ĐỊNH", "muc": "mức chứng cứ", "cach_lam": "cách làm"}


def dong_the_cu(co: dict) -> str:
    """Dòng cờ in ngay dưới tên thẻ."""
    return "    %s BẢN HIỆN HÀNH %s đã đổi %s của mục này (%s) — thẻ dưới đây theo bản cũ; mở EBM-Dashboards/%s trước khi dựa vào." % (
        "🟠" if "quyet_dinh" in co["doi"] else "🟡", _ngay_vn(co["ngay"]), ", ".join(_TEN_DOI[x] for x in co["doi"]), co["ma"] or "—", co["ten"])


def dong_ban_moi(kq: dict) -> list[str]:
    """Khối in dưới phần trả lời. Không đo được ⇒ một dòng ⚪; đo được mà không có bản nào ⇒ rỗng."""
    ra = []
    if not kq.get("do_duoc"):
        return ["  ⚪ Chưa biết có bản mới chưa vào sổ hay không (%s) — «chưa biết», không phải «không có»." % kq.get("ly_do")]
    if kq["ban"]:
        ra.append("  🆕 CÓ BẢN MỚI CHƯA VÀO SỔ TRA — chưa qua bước duyệt vào sổ nên không hiện nội dung ở đây; mở bản này đọc trước khi quyết định:")
        for b in kq["ban"]:
            ra.append("     • %s (bản %s%s)" % (b["chu_de"], _ngay_vn(b["ngay"]), ", mục khớp: " + ", ".join(b["ma"]) if b["ma"] else ""))
            ra.append("       Mở: EBM-Dashboards/%s%s%s" % (b["ten"], " · có trang cùng tên trong Obsidian" if b["trang"] else "",
                                                            "" if b["cong"] == "dat" else " · ⚪ chưa thấy bằng chứng qua cổng liêm chính"))
    if kq["chua_lap"]:
        ra.append("  ⚪ %d dashboard chưa vào chỉ mục (đang dựng ở nền hoặc không đọc được) — phần 🆕 có thể thiếu." % kq["chua_lap"])
    return ra


def do_phu(goc: Path = GOC, state: Path | None = None) -> dict:
    """Sổ tra đang chậm hơn dashboard bao nhiêu (đo hết, không trần)."""
    state = state or goc / "state"
    import tra_diem_kham as t
    d = json.loads((goc / "EBM_MASTER" / "EBM_MASTER.json").read_text(encoding="utf-8"))
    cards = t.the_da_duyet(d)
    cm = lam_moi(goc, state)["chi_muc"]
    da = ngay_trong_so(cards)
    the = muc_chua_vao_so(cm, cards)
    dem = {"ban": len(cm["tep"]), "chua_tung_nap": 0, "so_con_ban_cu": 0, "khong_doc_duoc": 0}
    for ten, tt in cm["tep"].items():
        m = _TEN.fullmatch(ten)
        dem["khong_doc_duoc"] += bool(tt.get("loi"))
        if m.group(1) not in da:
            dem["chua_tung_nap"] += 1
        elif da[m.group(1)] < m.group(2):
            dem["so_con_ban_cu"] += 1
    lech = [(c, k) for c in cards for k in [co_the_cu(c, cm, da)] if k]
    dem.update(muc_chua_vao_so=len(the), ap_dung_chua_vao_so=sum(1 for x in the if x["decision"] == "apply"),
               the_khac_quyet_dinh=sum(1 for _c, k in lech if "quyet_dinh" in k["doi"]), the_khac_muc=sum(1 for _c, k in lech if "muc" in k["doi"]),
               the_khac_cach_lam=sum(1 for _c, k in lech if "cach_lam" in k["doi"]))
    dem["the_ap_dung_da_ha"] = sorted("%s → %s %s" % (c.get("id"), k["ten"], k["ma"]) for c, k in lech
                                      if "quyet_dinh" in k["doi"] and c.get("decision") == "apply")
    return dem


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--do-phu", action="store_true", help="đo sổ tra chậm hơn dashboard bao nhiêu")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--lam-moi", action="store_true", help="dựng/làm mới chỉ mục (một lượt tại một thời điểm)")
    ap.add_argument("--state", default=None, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    state = Path(a.state) if a.state else GOC / "state"
    if a.lam_moi:
        if not _giu_khoa(state):
            print("Đang có lượt dựng chỉ mục khác.")
            return 0
        try:
            kq = lam_moi(GOC, state)
        finally:
            try:
                (state / TEN_KHOA).unlink()
            except OSError:
                pass
        hong = [k for k, v in kq["chi_muc"]["tep"].items() if v.get("loi")]
        print("Chỉ mục: %d dashboard hiện hành%s." % (len(kq["chi_muc"]["tep"]), "; ⚪ không đọc được: " + ", ".join(hong) if hong else ""))
        return 0
    if a.do_phu:
        if not (GOC / "EBM_MASTER" / "EBM_MASTER.json").is_file():
            print("⚪ Chưa đo được: máy này không có sổ cái EBM_MASTER.json.")
            return 2
        d = do_phu()
        if a.json:
            print(json.dumps(d, ensure_ascii=False))
            return 0
        print("SỔ TRA ĐIỂM KHÁM SO VỚI DASHBOARD HIỆN HÀNH")
        print("  %d dashboard hiện hành: %d chủ đề chưa từng vào sổ, %d chủ đề sổ còn ở bản cũ%s" % (
            d["ban"], d["chua_tung_nap"], d["so_con_ban_cu"], ", ⚪ %d không đọc được" % d["khong_doc_duoc"] if d["khong_doc_duoc"] else ""))
        print("  %d mục chưa vào sổ, trong đó %d mục «Áp dụng»" % (d["muc_chua_vao_so"], d["ap_dung_chua_vao_so"]))
        print("  Thẻ trong sổ khác bản hiện hành: %d khác quyết định · %d khác mức chứng cứ · %d khác cách làm" % (
            d["the_khac_quyet_dinh"], d["the_khac_muc"], d["the_khac_cach_lam"]))
        if d["the_ap_dung_da_ha"]:
            print("  🟠 Thẻ sổ ghi «Áp dụng» mà bản hiện hành KHÔNG còn «Áp dụng» (%d):" % len(d["the_ap_dung_da_ha"]))
            for x in d["the_ap_dung_da_ha"]:
                print("     - " + x)
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
