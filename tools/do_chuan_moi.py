#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DÒ PHIÊN BẢN MỚI CỦA CHUẨN BÁO CÁO trên PubMed, so với sổ quy chuẩn (26/12/2026).

VÌ SAO: `cap_nhat_skill_theo_chuan.py` chỉ theo SỔ QUY CHUẨN; chuẩn quốc tế ra bản mới mà sổ chưa ghi thì cả sổ lẫn skill cùng cũ, và sổ chỉ
rà lại sau 365 ngày. Bác sĩ 26/12/2026: «phải hoàn thiện những vấn đề tự động vào hệ thống».

LÀM GÌ: với mỗi HỌ chuẩn có tên kèm năm trong bản chụp `sync/chuan-skill.json` (CONSORT, SPIRIT, PRISMA, STARD…), tìm bài có tên họ đó trong
tiêu đề, xuất bản từ năm của bản đang giữ; tiêu đề phải nêu tên họ kèm NĂM mới hơn mọi bản họ đó trong sổ. Kết quả chỉ là ỨNG VIÊN: máy
không sửa sổ, không sửa skill — phải đọc nguồn chính thức rồi mới sửa sổ bằng PR ở repo y khoa.

KHÔNG PHỦ: ICH, WMA, WHO, ICMJE, văn bản pháp luật Việt Nam (không công bố phiên bản qua PubMed) — vẫn theo hạn rà của sổ quy chuẩn.

Dùng:  python3 tools/do_chuan_moi.py                # dò ngay
       python3 tools/do_chuan_moi.py --kiem-han     # mã 1 khi lượt dò gần nhất quá 7 ngày (không gọi mạng)
       python3 tools/do_chuan_moi.py --phong-nen    # dò ở nền (tu_sua_chua)
Mã thoát: 0 dò đủ, không có ứng viên · 1 có ứng viên / quá hạn · 2 không dò đủ (mạng, NCBI). Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
TEP_CHUP = REPO / "sync" / "chuan-skill.json"
TEP_KET_QUA = REPO / "state" / "do-chuan-moi.json"
HAN_NGAY = 7
API = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
# Tên họ trùng từ thường trong y văn ⇒ tiêu đề phải mang ngữ cảnh chuẩn báo cáo mới tính.
NGU_CANH = re.compile(r"(?i)statement|guideline|checklist|reporting|extension|explanation|recommendation|tool|standards")
MAU_HO = re.compile(r"\b([A-Z][A-Za-z]*[A-Z][A-Za-z]*(?:[-+][A-Za-z]+)*)[ -]((?:19|20)\d\d)\b")


def ho_chuan(chup: dict) -> dict[str, int]:
    """{họ: năm mới nhất trong sổ}. Bản mở rộng (CONSORT-AI) là họ riêng."""
    ra: dict[str, int] = {}
    for c in chup["chuan"]:
        for ho, nam in MAU_HO.findall(c["phien_ban"]):
            ra[ho] = max(ra.get(ho, 0), int(nam))
    return ra


def _goi(duong: str, tham_so: dict, lan: int = 3) -> dict:
    url = API + duong + "?" + urllib.parse.urlencode({**tham_so, "db": "pubmed", "retmode": "json"})
    for i in range(lan):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:  # noqa: S310 — địa chỉ cố định của NCBI
                return json.loads(r.read().decode("utf-8"))
        except (OSError, ValueError):
            if i == lan - 1:
                raise
            time.sleep(2 * (i + 1))
    raise OSError("không gọi được")


def loc(ho: str, nam_cu: int, tieu_de: str) -> int | None:
    """Năm phiên bản mới nêu trong tiêu đề, hoặc None. «CONSORT-AI 2027» không phải bản mới của CONSORT."""
    nam = [int(n) for n in re.findall(rf"(?<![A-Za-z+-]){re.escape(ho)}\s+(?:statement\s+)?\(?((?:19|20)\d\d)\b", tieu_de)]
    nam = [n for n in nam if n > nam_cu]
    return max(nam) if nam and NGU_CANH.search(tieu_de) else None


def _do_mot_ho(ho: str, nam: int, goi, nghi: float) -> list[dict]:
    tim = goi("esearch.fcgi", {"term": f"{ho}[ti] AND {nam}:3000[dp]", "retmax": 200, "sort": "pub_date"})["esearchresult"]
    if "ERROR" in tim:
        raise ValueError(tim["ERROR"])
    time.sleep(nghi)
    ids = tim["idlist"]
    kq = goi("esummary.fcgi", {"id": ",".join(ids)})["result"] if ids else {}
    time.sleep(nghi)
    ra = []
    for i in ids:
        td = str((kq.get(i) or {}).get("title") or "")
        moi = loc(ho, nam, td)
        if moi:
            ra.append({"ho": ho, "dang_giu": nam, "moi": moi, "pmid": i, "tieu_de": td})
    return ra


def do(chup: dict, goi=_goi, nghi: float = 1.0) -> tuple[list[dict], list[str]]:
    """(ứng viên, họ không dò được). Ba luồng, mỗi luồng nghỉ một giây sau mỗi lần gọi ⇒ dưới trần 3 lần/giây của NCBI."""
    ho = sorted(ho_chuan(chup).items())
    ung, hong = [], []
    with ThreadPoolExecutor(3) as ex:
        viec = [(h, ex.submit(_do_mot_ho, h, n, goi, nghi)) for h, n in ho]
        for h, v in viec:
            try:
                ung += v.result()
            except (OSError, ValueError, KeyError, TypeError):
                hong.append(h)
    return ung, hong


def doc_ket_qua(tep: Path | None = None) -> dict | None:
    try:
        d = json.loads((tep or TEP_KET_QUA).read_text(encoding="utf-8"))
        dt.datetime.fromisoformat(d["luc"])
        return d
    except (OSError, ValueError, KeyError, TypeError):
        return None


def qua_han(d: dict | None, luc: dt.datetime | None = None) -> bool:
    """Lượt không dò đủ được thử lại sau một ngày."""
    if d is None:
        return True
    han = 1 if d.get("hong") else HAN_NGAY
    return (luc or dt.datetime.now()) - dt.datetime.fromisoformat(d["luc"]) >= dt.timedelta(days=han)


def con_hieu_luc(d: dict, chup: dict) -> list[dict]:
    """Ứng viên mà sổ hiện tại VẪN chưa có (sổ đã ghi bản mới thì tự hết)."""
    ho = ho_chuan(chup)
    moi: dict[str, dict] = {}
    for u in d.get("ung_vien") or []:   # một dòng mỗi họ: phiên bản cao nhất, bài có PMID nhỏ nhất (thường là bản gốc)
        cu = moi.get(u["ho"])
        if u["moi"] > ho.get(u["ho"], 0) and (cu is None or (-u["moi"], int(u["pmid"])) < (-cu["moi"], int(cu["pmid"]))):
            moi[u["ho"]] = u
    return list(moi.values())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Dò phiên bản mới của chuẩn báo cáo trên PubMed so với sổ quy chuẩn")
    ap.add_argument("--kiem-han", action="store_true")
    ap.add_argument("--phong-nen", action="store_true")
    a = ap.parse_args(argv)
    if a.kiem_han:
        if qua_han(doc_ket_qua()):
            print(f"Chưa dò phiên bản mới của chuẩn trong {HAN_NGAY} ngày")
            return 1
        return 0
    if a.phong_nen:
        subprocess.Popen([sys.executable, str(Path(__file__).resolve())], cwd=REPO, stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return 0
    chup = json.loads(TEP_CHUP.read_text(encoding="utf-8"))
    ung, hong = do(chup)
    TEP_KET_QUA.parent.mkdir(parents=True, exist_ok=True)
    TEP_KET_QUA.write_text(json.dumps({"luc": dt.datetime.now().isoformat(timespec="seconds"), "so_ho": len(ho_chuan(chup)),
                                       "ung_vien": ung, "hong": hong}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for u in ung:
        print(f"🟠 {u['ho']}: đang giữ {u['dang_giu']}, tiêu đề nêu {u['moi']} — PMID {u['pmid']}: {u['tieu_de']}")
    if hong:
        print(f"⚪ không dò được {len(hong)} họ: {', '.join(hong)}")
    if not ung and not hong:
        print(f"🟢 đã dò {len(ho_chuan(chup))} họ chuẩn, không thấy phiên bản mới hơn sổ. Cần bác sĩ kiểm chứng.")
    return 2 if hong else 1 if ung else 0


if __name__ == "__main__":
    raise SystemExit(main())
