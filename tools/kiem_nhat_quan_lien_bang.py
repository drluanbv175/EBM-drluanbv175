#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CÙNG MỘT NGUỒN, NHIỀU BẢNG: các bảng có nói giống nhau và có cùng dùng bản mới nhất không?

VÌ SAO CÓ (23/12/2026)
======================
Kho có 190 bảng hiện hành, một thử nghiệm lớn thường nằm ở 5–15 bảng khác chủ đề. `dang_ky_chu_de.py` chỉ so các bản
trong CÙNG chủ đề gốc và chỉ so `decision`, nên lượt rà tay 23/12/2026 mới thấy 44 nghiên cứu bị ghi khác mức chứng cứ
hoặc khác quyết định giữa các chủ đề, và vài mục còn dẫn hướng dẫn cũ dù bảng khác đã có bản mới. Bác sĩ mở bảng nào thì
tin bảng đó — hai bảng nói khác nhau về cùng một thử nghiệm là điều bác sĩ không có cách nào tự thấy.

BA PHÉP ĐO
  N1  cùng một nghiên cứu (PMID, không có thì DOI) mà các bảng ghi khác `gradeLevel` hoặc khác `decision`.
      Chỉ so khi mỗi bảng có ĐÚNG MỘT mục cho nguồn đó — nhiều mục là nhiều khẳng định khác nhau (bài học BH28: không
      tự đoán «khác kết cục» theo độ giống tiêu đề). Hướng dẫn mang nhiều khuyến cáo ⇒ không đem so.
  N2  mục dẫn phiên bản hướng dẫn đã có bản thay (`sync/ho-huong-dan.json`), kể cả khi bản mới chưa bảng nào dùng.
  N3  (`--online`) hỏi PubMed xem họ hướng dẫn nào đã có bản mới hơn mà sổ họ chưa biết.

CHỈ ĐO VÀ BÁO. Không sửa bảng, không đổi `decision`, không nâng hay hạ `gradeLevel`; việc chọn bên nào đúng là của bác sĩ.
Cặp bác sĩ đã xem ở `EBM-Dashboards/mau-thuan-da-duyet.json` được đếm riêng, không biến mất; lời duyệt chỉ có hiệu lực trong đúng
chủ đề đã duyệt (hoặc chủ đề khai «lien-bang»), bảng ngoài chủ đề đó ghi khác thì vẫn báo.

TỰ CHẠY: `tu_sua_chua.py` gọi `--kiem` mỗi phiên, cũ thì phóng `--ghi` ở nền (đo lại khi bảng đổi, hỏi PubMed mỗi 7 ngày); hòm việc
đọc ảnh chụp `state/nhat-quan-lien-bang.json` qua `viec()`. Bộ năm gọi `--bang` cho bảng đang xuất.

Dùng:
    python3 tools/kiem_nhat_quan_lien_bang.py                      # toàn kho
    python3 tools/kiem_nhat_quan_lien_bang.py --bang <tệp>.html    # chỉ dòng dính tới một bảng (bộ năm gọi)
    python3 tools/kiem_nhat_quan_lien_bang.py --ho-so <PMID>       # mọi mục đang dùng một nguồn, đặt cạnh nhau
    python3 tools/kiem_nhat_quan_lien_bang.py --online             # thêm N3
    python3 tools/kiem_nhat_quan_lien_bang.py --json
    python3 tools/kiem_nhat_quan_lien_bang.py --ghi | --kiem | --phong-nen     # ảnh chụp cho hòm việc
Mã thoát: 0 = không có dòng nào · 1 = có dòng cần đọc · 2 = KHÔNG ĐO ĐƯỢC (không phải «không có lệch»).
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import datetime as dt
import functools
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001 — stdout bị thay (pytest) thì bỏ qua
        pass

GOC = Path(__file__).resolve().parents[1]
SO_HO = GOC / "sync" / "ho-huong-dan.json"
TEN_ANH = "nhat-quan-lien-bang.json"
HAN_HOI_NGAY = 7          # hỏi lại PubMed xem có bản hướng dẫn mới
HAN_ANH_NGAY = 10         # ảnh chụp cũ hơn thế này thì hòm việc nói ⚪, không coi là «không có lệch»
TEP_KHOA = Path.home() / ".claude" / "ebm-khoa" / "nhat-quan-lien-bang.khoa"   # ngoài OneDrive
HAN_KHOA_GIAY = 1800
TRUONG = ("id", "title", "decision", "gradeLevel", "gradeSource", "gradeBy", "design", "source", "org", "dateVersion", "pmid",
          "doi", "population", "effectText", "action", "safety", "normativeBasis")
RE_HUONG_DAN = re.compile(r"^\s*(guideline|hướng dẫn|khuyến cáo|consensus|đồng thuận|nhãn thuốc|tiêu chuẩn|phân loại|định nghĩa)", re.I)
# «chưa có bản thay thế» KHÔNG phải lý do giữ: câu đó sai ngay khi có bản mới, nên mục phải được báo lại.
RE_DA_KHAI = re.compile(r"(?<!chưa có )bản thay thế|bản cũ (?:được )?giữ|giữ (?:bản cũ|nguồn)|không (?:bàn|đề cập)(?: lại)?", re.I)
RE_BAN_LUAN = re.compile(r"^\s*\[?(correction|corrigendum|erratum|retract|author|reply|appraisal|highlights|know your|insights|commentary)"
                         r"|commentary|real-world|cross-sectional|plain language|clinical summary|systematic review|translation|"
                         r"implementation of|discordance|what now|misrepresented|patient and family guide| vs\.? ", re.I)
MUC_CHU = {"high": "cao", "mod": "trung bình", "low": "thấp", "vlow": "rất thấp", "na": "không phân hạng"}
QD_CHU = {"apply": "áp dụng", "consider": "cân nhắc", "notyet": "chưa đủ"}


def _nap(ten: str):
    """Nạp một công cụ cùng thư mục (không phụ thuộc PYTHONPATH)."""
    sp = importlib.util.spec_from_file_location("_nqlb_" + ten, Path(__file__).resolve().parent / f"{ten}.py")
    mod = importlib.util.module_from_spec(sp)
    sys.modules["_nqlb_" + ten] = mod
    sp.loader.exec_module(mod)
    return mod


@functools.lru_cache(maxsize=1)
def _dkcd():
    return _nap("dang_ky_chu_de")


def ban_hien_hanh(dash: Path) -> list[Path]:
    """Bản mới nhất của từng lát cắt — cùng luật với hàng chờ cập nhật (`dat_canh_chung_cu_moi.chi_ban_moi_nhat`)."""
    D = _nap("dat_canh_chung_cu_moi")
    return sorted(D.chi_ban_moi_nhat(sorted(dash.glob("WebDashboard_*.html")), D._tach_ten_chu_de()))


def doc_bang(tep: Path, vd=None) -> list[dict]:
    """Mọi mục của một bảng, mỗi mục là dict các trường cần so + `bang`. Bảng không đọc được ⇒ ValueError (không im lặng)."""
    vd = vd or _dkcd().nap_vd()
    khoi = vd.extract_data_block(Path(tep).read_text(encoding="utf-8", errors="replace"))
    if not khoi:
        raise ValueError("không thấy khối DATA")
    ra = []
    for c in vd.split_items(khoi):
        it = {k: str(vd.field(c, k) or "").strip() for k in TRUONG}
        it["bang"] = Path(tep).name
        ra.append(it)
    return ra


def khoa_nguon(it: dict) -> str:
    pm = it.get("pmid", "")
    return f"PMID {pm}" if re.fullmatch(r"\d{1,9}", pm) else (f"DOI {it['doi'].lower()}" if it.get("doi", "").startswith("10.") else "")


def ten_bang(ten: str) -> str:
    m = re.match(r"WebDashboard_EBM_(?:VanDeCuThe_)?(.+?)_\d{8}\.html$", ten)
    return m.group(1) if m else ten


def _da_duyet(k: str, don: list[dict], da_duyet: dict[str, set[str]]) -> bool:
    """Lời duyệt chỉ phủ chủ đề đã duyệt: mọi bảng của dòng phải thuộc MỘT chủ đề đã khai cho PMID đó, hoặc khai «lien-bang»."""
    chu_de = da_duyet.get(k.split(" ", 1)[1], set())
    return "lien-bang" in chu_de or any(all(ten_bang(m["bang"]).startswith(c) for m in don) for c in chu_de if c)


def lech_cung_nguon(muc: list[dict], da_duyet: dict[str, set[str]] | None = None) -> tuple[list[dict], list[dict], int]:
    """N1 → (lệch, đã duyệt, số nguồn không so được vì một bảng có nhiều mục cùng nguồn)."""
    theo = collections.defaultdict(lambda: collections.defaultdict(list))
    for it in muc:
        k = khoa_nguon(it)
        if k and not RE_HUONG_DAN.match(it.get("design", "")):
            theo[k][it["bang"]].append(it)
    lech, duyet, khong_so = [], [], 0
    for k, bang in sorted(theo.items()):
        if len(bang) < 2:
            continue
        don = [v[0] for v in bang.values() if len(v) == 1]
        if len(don) < len(bang):
            khong_so += 1
        if len(don) < 2:
            continue
        khac = [t for t in ("gradeLevel", "decision") if len({x[t] for x in don if x[t]}) > 1]
        if khac:
            dong = {"nguon": k, "khac": khac, "muc": don}
            (duyet if _da_duyet(k, don, da_duyet or {}) else lech).append(dong)
    return lech, duyet, khong_so


def doc_ho(tep: Path = SO_HO) -> list[dict]:
    ho = json.loads(Path(tep).read_text(encoding="utf-8"))["ho"]
    for h in ho:
        if not h.get("ban") or [b["nam"] for b in h["ban"]] != sorted({b["nam"] for b in h["ban"]}):
            raise ValueError(f"họ «{h.get('ma')}»: `ban` rỗng hoặc không xếp tăng theo năm")
    return ho


def nam_cua_muc(it: dict, h: dict) -> int | None:
    """Năm phiên bản mà mục đang dẫn trong họ `h`; None = mục không thuộc họ này. Chữ ghi nguồn thắng PMID (GOLD/ADA hằng
    năm: PMID của bài tóm lược năm trước vẫn được dẫn cạnh báo cáo mới)."""
    if h.get("chi_khi") and not re.search(h["chi_khi"], it.get("title", ""), re.I):
        return None
    if h.get("bo_khi") and re.search(h["bo_khi"], it.get("source", ""), re.I):
        return None
    if h.get("mau_nam"):
        nam = [int(m.group(1)) for m in re.finditer(h["mau_nam"], it.get("source", ""), re.I)]
        if nam:
            return max(nam)
    for b in h["ban"]:
        if it.get("pmid") in b["pmid"]:
            return b["nam"]
    return None


def huong_dan_cu(muc: list[dict], ho: list[dict]) -> tuple[list[dict], list[dict]]:
    """N2 → (dẫn bản cũ, bản cũ nhưng mục ĐÃ ghi lý do giữ). Bản mới nhất = lớn nhất giữa sổ họ và chính kho. Lý do chỉ tính khi nêu đúng
    năm của bản mới nhất: ghi «bản thay thế 2023» không che được bản 2026."""
    cu, da_khai = [], []
    for h in ho:
        co = [(it, n) for it in muc if (n := nam_cua_muc(it, h)) is not None]
        moi = max([h["ban"][-1]["nam"]] + [n for _i, n in co])
        for it, n in co:
            if n < moi:
                d = {"ho": h["ma"], "ten": h["ten"], "dang_dan": n, "ban_moi": moi, "muc": it,
                     "pmid_moi": next((b["pmid"] for b in h["ban"] if b["nam"] == moi), [])}
                cs = it.get("gradeSource", "")
                (da_khai if RE_DA_KHAI.search(cs) and str(moi) in cs else cu).append(d)
    return cu, da_khai


def _hoi(duong: str, tham: dict) -> dict:
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/{duong}?" + urllib.parse.urlencode({**tham, "db": "pubmed", "retmode": "json"})
    loi: Exception | None = None
    for i in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:  # noqa: S310 — địa chỉ cố định https của NCBI
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            loi = exc
            time.sleep(1.5 * (i + 1))
    raise ConnectionError(f"PubMed không trả lời: {type(loi).__name__}")


def la_ban_huong_dan(t: dict, nam_khai: int, hom_nay: dt.date) -> bool:
    """Bài trên PubMed có phải CHÍNH bản hướng dẫn mới, hay chỉ là bài bàn về nó? (đo 23/12/2026: tiêu đề khớp mẫu cho 26 bài
    thì 25 bài là bình luận, tóm lược, bản dịch của bản đang khai). Theo thứ tự: tiêu đề «critical/focused update» ⇒ nhận ·
    bài bàn luận ⇒ bỏ · tiêu đề có ghi năm ⇒ chỉ nhận khi năm đó MỚI HƠN bản đang khai · không ghi năm ⇒ nhận khi ra sau năm
    đang khai và PubMed gán loại hướng dẫn, hoặc mới vào ≤ 200 ngày chưa gán loại (PubMed gán chậm hàng tháng — BH38)."""
    td, loai = str(t.get("title") or ""), set(t.get("pubtype") or [])
    try:
        ngay = dt.date(*(int(x) for x in str(t.get("sortpubdate") or "")[:10].split("/")))
    except (TypeError, ValueError):
        return False
    if re.match(r"\s*(critical|focused) update", td, re.I) and ngay.year > nam_khai:
        return True
    if loai & {"Comment", "Letter", "Editorial", "News", "Published Erratum"} or RE_BAN_LUAN.search(td):
        return False
    nam = [int(x) for x in re.findall(r"\b(20[1-4]\d)\b", td)]
    if nam:
        return max(nam) > nam_khai
    if ngay.year > nam_khai and loai & {"Practice Guideline", "Guideline"}:
        return True
    return (hom_nay - ngay).days <= 200 and not loai & {"Review", "Systematic Review", "Meta-Analysis"}


def ban_moi_tren_pubmed(ho: list[dict], hoi=_hoi, nghi: float = 0.35, hom_nay: dt.date | None = None) -> tuple[list[dict], list[str]]:
    """N3 → (bản mới chưa khai, họ không hỏi được). Hai luồng — trần chung của mọi phiên với PubMed."""
    moi, hong, ung = [], [], []
    ho = [h for h in ho if h.get("truy_van")]

    def mot(h: dict) -> list[str] | None:
        try:
            ids = hoi("esearch.fcgi", {"term": h["truy_van"], "sort": "pub_date", "retmax": 8, "mindate": str(h["ban"][-1]["nam"]),
                                       "maxdate": "3000", "datetype": "pdat"})["esearchresult"]["idlist"]
        except Exception:  # noqa: BLE001 — một họ hỏng không được làm mất cả lượt; báo ra ở `hong`
            return None
        time.sleep(nghi)
        return ids

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        for h, ids in zip(ho, ex.map(mot, ho)):
            if ids is None:
                hong.append(h["ma"])
                continue
            biet = {p for b in h["ban"] for p in b["pmid"]} | set(h.get("da_xem", []))
            ung += [(h, p) for p in ids if p not in biet]
    if not ung:
        return moi, hong
    tom: dict = {}
    can = sorted({p for _h, p in ung})
    for i in range(0, len(can), 200):
        try:
            tom.update(hoi("esummary.fcgi", {"id": ",".join(can[i:i + 200])})["result"])
        except Exception:  # noqa: BLE001
            hong.append("tiêu đề bài mới")
    for h, p in ung:
        t = tom.get(p) or {}
        td = str(t.get("title") or "")
        if td and re.search(h.get("mau_tieu_de", "."), td, re.I) and la_ban_huong_dan(t, h["ban"][-1]["nam"], hom_nay or dt.date.today()):
            moi.append({"ho": h["ma"], "ten": h["ten"], "pmid": p, "tieu_de": td, "ngay": str(t.get("sortpubdate") or "")[:10],
                        "dang_khai": h["ban"][-1]["nam"]})
    return moi, hong


def pmid_da_duyet(dash: Path) -> dict[str, set[str]]:
    """PMID → các chủ đề bác sĩ đã duyệt là không mâu thuẫn. Sổ không đọc được ⇒ rỗng (mọi dòng vẫn báo)."""
    ra: dict[str, set[str]] = collections.defaultdict(set)
    try:
        for m in json.loads((dash / "mau-thuan-da-duyet.json").read_text(encoding="utf-8")).get("muc", []):
            ra[str(m.get("pmid", ""))].add(str(m.get("chu_de", "")))
    except (OSError, json.JSONDecodeError, AttributeError):
        return {}
    return dict(ra)


def do_kho(dash: Path, tep_ho: Path = SO_HO) -> dict:
    """Đo N1 + N2 trên mọi bản hiện hành. Bảng không đọc được nằm ở `hong`, không bị bỏ qua thầm lặng."""
    vd = _dkcd().nap_vd()
    tep = ban_hien_hanh(dash)
    muc, hong = [], []
    for f in tep:
        try:
            muc += doc_bang(f, vd)
        except (OSError, ValueError) as exc:
            hong.append(f"{f.name}: {exc}")
    lech, duyet, khong_so = lech_cung_nguon(muc, pmid_da_duyet(dash))
    cu, da_khai = huong_dan_cu(muc, doc_ho(tep_ho))
    return {"so_bang": len(tep), "so_muc": len(muc), "muc": muc, "lech": lech, "da_duyet": duyet, "khong_so": khong_so, "cu": cu,
            "da_khai": da_khai, "hong": hong}


def loc_bang(kq: dict, ten: str) -> dict:
    """Chỉ giữ dòng dính tới bảng `ten` (góc nhìn của bảng đang xuất)."""
    return {**kq, "lech": [x for x in kq["lech"] if any(m["bang"] == ten for m in x["muc"])],
            "da_duyet": [x for x in kq["da_duyet"] if any(m["bang"] == ten for m in x["muc"])],
            "cu": [x for x in kq["cu"] if x["muc"]["bang"] == ten], "da_khai": [x for x in kq["da_khai"] if x["muc"]["bang"] == ten]}


def _dong_muc(m: dict) -> str:
    return (f"{ten_bang(m['bang'])} {m['id']}: mức {MUC_CHU.get(m['gradeLevel'], m['gradeLevel'] or '?')}, "
            f"{QD_CHU.get(m['decision'], m['decision'] or '?')} — {m['title'][:110]}")


def in_ket_qua(kq: dict, toi_da: int = 400) -> None:
    for x in kq["lech"][:toi_da]:
        ten = " và ".join({"gradeLevel": "mức chứng cứ", "decision": "quyết định"}[t] for t in x["khac"])
        print(f"🟠 {x['nguon']}: {len(x['muc'])} bảng ghi khác {ten}")
        for m in x["muc"]:
            print("     " + _dong_muc(m))
    for x in kq["cu"][:toi_da]:
        m = x["muc"]
        print(f"🟠 {ten_bang(m['bang'])} {m['id']}: đang dẫn {x['ten']} bản {x['dang_dan']}, đã có bản {x['ban_moi']}"
              + (f" (PMID {', '.join(x['pmid_moi'][:3])})" if x["pmid_moi"] else "") + f" — {m['title'][:90]}")
    for x in kq.get("moi", []):
        print(f"🆕 {x['ten']}: PubMed có bài mới hơn bản {x['dang_khai']} đang khai — PMID {x['pmid']} ({x['ngay']}): {x['tieu_de'][:150]}")
    for x in kq["hong"]:
        print(f"⚪ Không đọc được bảng {x}")
    for x in kq.get("moi_hong", []):
        print(f"⚪ Không hỏi được PubMed cho họ {x}")


def in_ho_so(kq: dict, pmid: str) -> int:
    """Mọi mục đang dùng một nguồn, đặt cạnh nhau: soạn mục mới thì chép từ đây thay vì viết lại từ đầu."""
    ds = [m for m in kq["muc"] if m["pmid"] == pmid]
    if not ds:
        print(f"Chưa bảng nào dùng PMID {pmid}.")
        return 0
    print(f"PMID {pmid} — {len(ds)} mục ở {len({m['bang'] for m in ds})} bảng")
    for m in ds:
        print(f"\n● {_dong_muc(m)}")
        for t, nhan in (("effectText", "Kết quả"), ("action", "Việc cần làm"), ("safety", "An toàn"), ("gradeSource", "Căn cứ xếp mức")):
            if m[t]:
                print(f"   {nhan}: {m[t]}")
    return 0


# ───────────────────────── ảnh chụp cho hòm việc, tự làm mới ở nền ─────────────────────────
def van_tay(dash: Path, tep_ho: Path = SO_HO) -> str:
    """Băm tên, cỡ, giờ sửa của các bảng hiện hành + nội dung sổ họ + sổ đã duyệt: đổi một thứ là phải đo lại."""
    h = hashlib.sha256()
    for f in ban_hien_hanh(dash):
        st = f.stat()
        h.update(f"{f.name}|{st.st_size}|{int(st.st_mtime)}\n".encode())
    for f in (Path(tep_ho), dash / "mau-thuan-da-duyet.json"):
        h.update(f.read_bytes() if f.is_file() else b"-")
    return h.hexdigest()[:24]


def doc_anh(state: Path) -> dict | None:
    try:
        d = json.loads((state / TEN_ANH).read_text(encoding="utf-8"))
        dt.date.fromisoformat(d["ngay"])
        return d if isinstance(d.get("lech"), list) and isinstance(d.get("cu"), list) and isinstance(d.get("moi"), list) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _can_hoi(anh: dict | None, hom_nay: dt.date) -> bool:
    try:
        return (hom_nay - dt.date.fromisoformat((anh or {})["ngay_hoi_pubmed"])).days >= HAN_HOI_NGAY
    except (KeyError, TypeError, ValueError):
        return True


def can_lam_moi(dash: Path, state: Path, hom_nay: dt.date) -> str:
    """Lý do phải đo lại, "" khi ảnh chụp còn khớp hoặc máy này không có kho."""
    if not any(dash.glob("WebDashboard_*.html")):
        return ""
    anh = doc_anh(state)
    if anh is None:
        return "chưa có ảnh chụp"
    if anh.get("van_tay") != van_tay(dash):
        return "bảng hoặc sổ đã đổi"
    return "đã tới kỳ hỏi PubMed" if _can_hoi(anh, hom_nay) else ""


def ghi_anh(dash: Path, state: Path, hom_nay: dt.date, hoi=_hoi, nghi: float = 0.35) -> dict:
    """Đo lại và ghi ảnh chụp. PubMed chỉ hỏi lại khi tới kỳ; hỏi hỏng hết thì giữ kết quả cũ và KHÔNG ghi ngày hỏi mới."""
    vt, cu_anh, kq = van_tay(dash), doc_anh(state), do_kho(dash)
    if not kq["so_muc"]:
        raise ValueError(f"0 mục đọc được ở {dash}")
    ho = doc_ho()
    moi, hong, ngay_hoi = (cu_anh or {}).get("moi", []), (cu_anh or {}).get("moi_hong", []), (cu_anh or {}).get("ngay_hoi_pubmed", "")
    if _can_hoi(cu_anh, hom_nay):
        m2, h2 = ban_moi_tren_pubmed(ho, hoi=hoi, nghi=nghi, hom_nay=hom_nay)
        hong = h2
        if len(h2) < sum(1 for h in ho if h.get("truy_van")):
            moi, ngay_hoi = m2, hom_nay.isoformat()
    biet = {p for h in ho for p in [*(p for b in h["ban"] for p in b["pmid"]), *h.get("da_xem", [])]}
    gon = ("id", "bang", "title", "decision", "gradeLevel")
    d = {"ngay": hom_nay.isoformat(), "van_tay": vt, "ngay_hoi_pubmed": ngay_hoi, "so_bang": kq["so_bang"], "so_muc": kq["so_muc"],
         "lech": [{"nguon": x["nguon"], "khac": x["khac"], "muc": [{k: m[k] for k in gon} for m in x["muc"]]} for x in kq["lech"]],
         "cu": [{**x, "muc": {k: x["muc"][k] for k in gon}} for x in kq["cu"]],
         "moi": [x for x in moi if x["pmid"] not in biet], "moi_hong": hong, "hong": kq["hong"]}
    state.mkdir(parents=True, exist_ok=True)
    tam = state / f"{TEN_ANH}.{os.getpid()}.tam"
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tam, state / TEN_ANH)
    return d


def phong_nen(spawner=None) -> bool:
    """Phóng `--ghi` ở nền; lượt trước còn trong hạn khoá thì không phóng chồng. Không phóng dưới pytest."""
    if spawner is None and (os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("EBM_KHONG_PHONG_NEN")):
        return False
    try:
        if time.time() - TEP_KHOA.stat().st_mtime < HAN_KHOA_GIAY:
            return False
    except OSError:
        pass
    lenh = [sys.executable, "-B", str(Path(__file__).resolve()), "--ghi"]
    kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": str(GOC)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000
    else:
        kw["start_new_session"] = True
    try:
        TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
        TEP_KHOA.write_text(str(os.getpid()), encoding="utf-8")
        (spawner or (lambda x: subprocess.Popen(x, **kw)))(lenh)
    except OSError:
        return False
    return True


def viec(state: Path, hom_nay: dt.date) -> tuple[list[tuple[int, str, str, str]], list[str], list[str]]:
    """(việc, dòng ⓘ, dòng ⚪) cho hòm việc. Chỉ đọc ảnh chụp; chưa có hoặc quá cũ thì nói ⚪."""
    lenh = "python3 tools/kiem_nhat_quan_lien_bang.py"
    d = doc_anh(state)
    if d is None:
        return [], [], [f"nhất quán giữa các bảng chứng cứ — chưa có ảnh chụp, không phải «không có lệch» ({lenh} --ghi)"]
    ra, chua = [], []
    if d["moi"]:
        ra.append((1, "🛎", f"{len(d['moi'])} bản hướng dẫn mới trên PubMed chưa vào sổ ({'; '.join(x['ten'] for x in d['moi'][:3])}): đọc, ghi vào "
                   "sync/ho-huong-dan.json rồi lập bản nối tiếp cho các bảng đang dẫn bản cũ", lenh + " --online"))
    if d["cu"]:
        ten = sorted({ten_bang(x["muc"]["bang"]) for x in d["cu"]})
        ra.append((1, "🛎", f"{len(d['cu'])} mục còn dẫn hướng dẫn đã có bản mới ở {len(ten)} bảng ({', '.join(ten[:3])}): đối chiếu với bản mới, đổi nguồn "
                   "hoặc ghi lý do giữ", lenh))
    if d["lech"]:
        qd = sum("decision" in x["khac"] for x in d["lech"])
        ra.append((1, "👤", f"{len(d['lech'])} nghiên cứu được các bảng ghi khác nhau ({qd} khác quyết định, {len(d['lech']) - qd} chỉ khác mức chứng cứ): "
                   "chọn cách ghi thống nhất", lenh, {"tham_quyen": ["TQ-04"]}))
    tuoi = (hom_nay - dt.date.fromisoformat(d["ngay"])).days
    if tuoi > HAN_ANH_NGAY:
        chua.append(f"nhất quán giữa các bảng chứng cứ — số đo đã {tuoi} ngày")
    if d.get("hong"):
        chua.append(f"nhất quán giữa các bảng chứng cứ — {len(d['hong'])} bảng không đọc được")
    if _can_hoi({"ngay_hoi_pubmed": d.get("ngay_hoi_pubmed", "")}, hom_nay - dt.timedelta(days=HAN_ANH_NGAY)):
        chua.append("bản hướng dẫn mới — chưa hỏi được PubMed hoặc lần hỏi gần nhất đã quá lâu")
    return ra, [f"Nhất quán giữa {d['so_bang']} bảng chứng cứ: {len(d['lech'])} nghiên cứu ghi khác nhau, {len(d['cu'])} mục dẫn hướng dẫn cũ, "
                f"{len(d['moi'])} bản hướng dẫn mới"], chua


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Dò cùng một nguồn bị ghi khác nhau giữa các bảng và mục còn dẫn hướng dẫn cũ (chỉ báo)")
    ap.add_argument("--bang", help="chỉ dòng dính tới bảng này")
    ap.add_argument("--ho-so", metavar="PMID", help="in mọi mục đang dùng một nguồn")
    ap.add_argument("--online", action="store_true", help="hỏi PubMed xem họ hướng dẫn nào đã có bản mới hơn sổ")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--dash", help="thư mục bảng (mặc định EBM-Dashboards)")
    ap.add_argument("--state", help="thư mục ảnh chụp (mặc định state/ cạnh thư mục bảng)")
    ap.add_argument("--ghi", action="store_true", help="đo lại và ghi ảnh chụp cho hòm việc")
    ap.add_argument("--kiem", action="store_true", help="ảnh chụp còn khớp không (mã 1 = cũ)")
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ghi ở nền")
    a = ap.parse_args(argv)
    dash = Path(a.dash) if a.dash else (Path(a.bang).resolve().parent if a.bang else _dkcd().DASH)
    state = Path(a.state) if a.state else dash.parent / "state"
    if a.phong_nen:
        print("Đã phóng nền." if phong_nen() else "Không phóng nền (đang có lượt khác hoặc bị tắt).")
        return 0
    if a.kiem:
        cu = can_lam_moi(dash, state, dt.date.today())
        print(f"Cần đo lại: {cu}." if cu else "Ảnh chụp còn khớp, hoặc máy này không có kho.")
        return 1 if cu else 0
    if a.ghi:
        try:
            d = ghi_anh(dash, state, dt.date.today())
        except (OSError, ValueError, KeyError) as exc:
            print(f"⚪ Không đo được: {exc}")
            return 2
        print(viec(state, dt.date.today())[1][0] + f" (hỏi PubMed ngày {d['ngay_hoi_pubmed'] or 'chưa được'}).")
        return 0
    try:
        kq = do_kho(dash)
    except (FileNotFoundError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"⚪ Không đo được: {exc}")
        return 2
    if not kq["so_bang"] or (not kq["so_muc"]):
        print(f"⚪ Không đo được: 0 bảng đọc được ở {dash} — không phải «không có lệch».")
        return 2
    if a.ho_so:
        return in_ho_so(kq, a.ho_so.strip())
    if a.online:
        ho = doc_ho()
        if a.bang:
            dung = [m for m in kq["muc"] if m["bang"] == Path(a.bang).name]
            ho = [h for h in ho if any(nam_cua_muc(m, h) is not None for m in dung)]
        kq["moi"], kq["moi_hong"] = ban_moi_tren_pubmed(ho)
    if a.bang:
        kq = loc_bang(kq, Path(a.bang).name)
    if a.json:
        print(json.dumps({k: v for k, v in kq.items() if k != "muc"}, ensure_ascii=False, indent=1))
    else:
        in_ket_qua(kq)
        print(f"Tổng: {kq['so_bang']} bảng, {kq['so_muc']} mục · {len(kq['lech'])} nghiên cứu ghi khác nhau · {len(kq['cu'])} mục dẫn "
              f"hướng dẫn đã có bản mới" + (f" · {len(kq['moi'])} bản mới trên PubMed chưa vào sổ" if a.online else "")
              + f" · đã duyệt {len(kq['da_duyet'])} · đã ghi lý do giữ bản cũ {len(kq['da_khai'])} · không so được {kq['khong_so']}")
    return 1 if kq["lech"] or kq["cu"] or kq.get("moi") or kq["hong"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
