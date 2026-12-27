#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RAG NGỮ NGHĨA cho kho toàn văn — hỏi câu tự nhiên, nhận ĐOẠN xếp hạng (Tầng-2, 16/08/2026; phủ trọn kho 29/11/2026).

Vì sao: mọi phép tra hiện có (doc_toan_van, «RAG» cũ) là KHỚP CHUỖI CON — hỏi
«chờ lâu có làm bệnh nhân bớt hài lòng không» sẽ trượt bài viết «waiting time was
inversely associated with satisfaction». Lớp này embedding TĨNH đa ngữ
(model2vec · minishlab/potion-multilingual-128M — đo thật 16/08: cùng nghĩa
Việt↔Anh 0.484 vs ngoài chủ đề 0.046, biên 10×; CPU tức thời, KHÔNG cần torch/GPU).

Phủ kho (29/11/2026). Bản đầu chỉ đọc `PMID-*.xml` (PMC). Đo 29/11 trên kho chung: 1825 bài XML nhưng 1786 PMID
CHỈ có PDF/HTML (Unpaywall, kênh TDM Wiley, phiên uỷ quyền Chrome của bác sĩ) ⇒ gần nửa kho vô hình với RAG, và
bảng tự-đề-xuất không bao giờ báo chỉ mục cũ khi thêm PDF/HTML (nó chỉ so giờ sửa của XML). Nay mỗi PMID lấy ĐÚNG
MỘT tệp toàn văn THẬT theo nguồn sự thật của hệ đọc toàn văn — `doc_toan_van_co_nguoi.tep_toan_van` (tên khớp nguyên
`TEN_TEP_TOAN_VAN`) + `la_html_toan_van` (HTML phải qua cổng nội dung, chưa biết ≠ có) — theo thứ tự `NGUON_UU_TIEN`:
XML PMC → HTML qua cổng (lấy THÂN BÀI đã bỏ tài liệu tham khảo/hậu bài) → PDF (Unpaywall → TDM → Chrome). Tệp đọc
không ra chữ thì rơi sang tệp kế của cùng PMID; mọi tệp bị bỏ đều có lý do trong `meta.json["bo_qua"]` và được in
ra — không bỏ im lặng. `_BANIN.pdf` là bản IN dựng lại từ XML/HTML (không phải nguồn) nên không vào chỉ mục.

Trung thực phạm vi:
  · Máy chỉ XẾP HẠNG + TRÍCH VỊ TRÍ — không tóm tắt thay, không diễn giải thay.
  · Embedding tĩnh = nghĩa mức TỪ/CỤM gộp — đủ cho «tìm đoạn liên quan», KHÔNG phải
    hiểu suy luận; điểm số chỉ so SÁNH TƯƠNG ĐỐI trong một lượt hỏi.
  · Đoạn từ tệp `_WTDM`/`_CHR` là nội dung CÓ BẢN QUYỀN: kết quả in nhãn nguồn; chỉ dùng tham chiếu nội bộ, không dán
    nguyên văn dài ra đầu ra.
  · Model tải một lần về ~/.cache/huggingface (ngoài OneDrive); offline chưa có
    cache → nói rõ và CHỈ đường, không lặng lẽ rơi về khớp chuỗi.

Phụ thuộc MỚI (bác sĩ duyệt «Tầng 2» 16/08): `model2vec` trong venv ~/.ebm-venv.
Máy Windows phải cài lại tay:  %USERPROFILE%\\.ebm-venv\\Scripts\\pip install model2vec
PDF đọc bằng `pypdf` (có sẵn trong ~/.ebm-venv); thiếu thì PDF được ghi «bỏ qua» kèm lý do.

Dùng:  python3 tools/rag_toan_van.py --dung-index            # dựng/làm mới chỉ mục
       python3 tools/rag_toan_van.py --kiem-lech             # chỉ mục có khớp kho không (rẻ, không cần model)
       python3 tools/rag_toan_van.py --tim "chờ lâu có giảm hài lòng?" [--k 5]
       python3 tools/rag_toan_van.py --tim "..." --study <mã>  # kho của MỘT đề tài
Mã thoát: 0 · 1 thiếu kho/chỉ mục (hoặc --kiem-lech thấy lệch) · 2 thiếu phụ thuộc/model.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
import importlib.util as _ilu_mea  # noqa: E402
_sp_mea = _ilu_mea.spec_from_file_location("_bst_rtv", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst_mea = _ilu_mea.module_from_spec(_sp_mea)
_sp_mea.loader.exec_module(_bst_mea)
_GOC_DASH = _bst_mea.duong_goc("EBM-Dashboards", REPO) or (REPO / "EBM-Dashboards")
KHO_CHUNG = _GOC_DASH / "toan_van_oa"
MODEL_ID = "minishlab/potion-multilingual-128M"
CO_DOAN, CHONG_LAN = 110, 25          # từ mỗi đoạn · từ gối nhau
# 29/11/2026 — phủ trọn kho làm chỉ mục gấp đôi (~3.600 bài, ~0,5 triệu đoạn). Giữ dung lượng OneDrive ngang cũ:
# véc-tơ lưu float16 (chỉ dùng xếp hạng tương đối — sai số ~1e-3 không đổi thứ tự có nghĩa) và mỗi đoạn chỉ lưu
# TRICH_LUU ký tự đầu — đúng phần `tim` in ra; muốn đọc trọn thì mở tệp gốc (`tep`), không nhân bản thêm toàn văn
# (kể cả nội dung có bản quyền) vào chỉ mục.
TRICH_LUU = 300

# (nguồn, đuôi) theo thứ tự ưu tiên trong MỘT PMID. XML PMC sạch nhất; HTML đã qua cổng cho THÂN BÀI không kèm tài
# liệu tham khảo; PDF còn đầu/chân trang nên xếp sau. Nguồn khớp nhóm `TEN_TEP_TOAN_VAN` của doc_toan_van_co_nguoi.
NGUON_UU_TIEN: tuple[tuple[str, str], ...] = (
    ("PMC", ".xml"), ("UPW", ".html"), ("CHR", ".html"), ("UPW", ".pdf"), ("WTDM", ".pdf"), ("CHR", ".pdf"))
NHAN_NGUON = {
    "PMC": "PMC (OA)",
    "UPW": "bản OA qua Unpaywall",
    "WTDM": "PDF kênh TDM Wiley — CÓ BẢN QUYỀN, chỉ dùng nội bộ",
    "CHR": "phiên uỷ quyền Chrome của bác sĩ — CÓ BẢN QUYỀN, chỉ dùng nội bộ",
}

_MO_DUN: dict[str, object] = {}


def _mo_dun(tep: str):
    """Nạp (một lần) mô-đun anh em trong tools/ — dùng CHUNG nguồn sự thật của hệ đọc toàn văn, không chép luật."""
    if tep not in _MO_DUN:
        ten = f"_rtv_{Path(tep).stem}"
        sp = _ilu_mea.spec_from_file_location(ten, Path(__file__).resolve().parent / tep)
        m = _ilu_mea.module_from_spec(sp)
        sys.modules[ten] = m
        sp.loader.exec_module(m)
        _MO_DUN[tep] = m
    return _MO_DUN[tep]


def _nap_model():
    try:
        from model2vec import StaticModel
    except ImportError:
        print("🔴 Thiếu phụ thuộc `model2vec` — cài: ~/.ebm-venv/bin/pip install model2vec")
        return None
    try:
        return StaticModel.from_pretrained(MODEL_ID)
    except Exception as e:  # noqa: BLE001 — lần đầu cần mạng tải model
        print(f"🔴 Chưa tải được model ({type(e).__name__}) — cần mạng CHO LẦN ĐẦU; "
              "đã có cache thì chạy offline được. KHÔNG rơi về khớp chuỗi im lặng.")
        return None


def _gon(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _van_ban(p: Path) -> str:
    try:
        return re.sub(r"\s+", " ", _mo_dun("so_mu.py").chu_xml(ET.fromstring(p.read_bytes())))
    except ET.ParseError:
        return ""


def _chunks(vb: str) -> list[str]:
    tu = vb.split()
    ra, i = [], 0
    while i < len(tu):
        ra.append(" ".join(tu[i:i + CO_DOAN]))
        i += CO_DOAN - CHONG_LAN
    return ra


def _kho(study: str | None) -> Path:
    if study:
        return (_bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")) / "exports" / study / "toan_van_oa"
    return KHO_CHUNG


def tep_ung_vien(kho: Path) -> dict[str, int]:
    """{tên: cỡ byte} của mọi tệp ở GỐC kho có tên toàn văn hợp lệ (`TEN_TEP_TOAN_VAN`) — tập chỉ mục phải xét.

    Chỉ liệt kê + stat, không đọc nội dung (rẻ, dùng được cho bảng tự-đề-xuất). Dấu vân là CỠ chứ không phải giờ sửa:
    kho đồng bộ Mac↔Windows qua OneDrive, giờ sửa đổi độ phân giải giữa hai hệ tệp nên sẽ báo «lệch» giả trên máy kia."""
    rx = _mo_dun("doc_toan_van_co_nguoi.py").TEN_TEP_TOAN_VAN
    ra: dict[str, int] = {}
    try:
        muc = list(os.scandir(kho))
    except OSError:
        return ra
    for e in muc:
        try:
            if rx.fullmatch(e.name) and e.is_file():
                ra[e.name] = e.stat().st_size
        except OSError:
            continue
    return ra


def van_ban_tep(q: Path) -> str:
    """Chữ của MỘT tệp toàn văn: XML → toàn bộ chữ · HTML → thân bài (cổng nội dung bỏ tài liệu tham khảo/hậu bài) ·
    PDF → chữ mọi trang. PDF hỏng/thiếu pypdf ⇒ ném `LoiDocPdf` (người gọi ghi lý do, không nuốt)."""
    if q.suffix == ".xml":
        return _van_ban(q)
    if q.suffix == ".html":
        gt = _mo_dun("gom_toan_van_dashboard.py")
        return _gon(gt.phan_tich_trang_html(_mo_dun("so_mu.py").doi_sup_html(q.read_bytes().decode("utf-8", errors="replace")))["than_bai"])
    trang, _tieu_de = _mo_dun("doc_sau_toan_van.py")._doc_pdf(q)
    return _gon(" ".join(trang))


def tai_lieu_kho(kho: Path) -> tuple[list[dict], dict[str, int], dict[str, str]]:
    """([{pmid, pmc, nguon, tep, van_ban}], tệp đã xét {tên: cỡ}, tệp bỏ qua {tên: lý do}) — mỗi PMID ĐÚNG MỘT tài liệu.

    Chọn tệp theo `NGUON_UU_TIEN` trên `doc_toan_van_co_nguoi.tep_toan_van` (tên hợp lệ); HTML phải qua
    `la_html_toan_van`. Tệp không ra chữ ⇒ thử tệp kế của cùng PMID. PMID không còn tệp nào ⇒ không có tài liệu
    (lý do nằm ở `bo_qua`)."""
    dtv = _mo_dun("doc_toan_van_co_nguoi.py")
    da_xet = tep_ung_vien(kho)
    pmids = sorted({dtv.TEN_TEP_TOAN_VAN.fullmatch(t).group(1) for t in da_xet}, key=int)
    tai_lieu: list[dict] = []
    bo_qua: dict[str, str] = {}
    for pm in pmids:
        theo_nguon = dtv.tep_toan_van(kho, pm)
        for nguon, duoi in NGUON_UU_TIEN:
            van_ban, tep = "", None
            for q in (q for q in theo_nguon.get(nguon, []) if q.suffix == duoi):
                if duoi == ".html" and not dtv.la_html_toan_van(q):
                    bo_qua[q.name] = "HTML không qua cổng nội dung toàn văn (tóm tắt/tường phí/trang giới thiệu)"
                    continue
                try:
                    van_ban = van_ban_tep(q)
                except Exception as e:  # noqa: BLE001 — một tệp hỏng không giết cả lượt dựng; lý do được ghi lại
                    bo_qua[q.name] = f"không đọc được ({getattr(e, 'ly_do', type(e).__name__)}: {e})"[:240]
                    continue
                if len(van_ban.split()) < CO_DOAN // 2:
                    bo_qua[q.name] = f"không trích được chữ ({len(van_ban.split())} từ — PDF ảnh/XML hỏng?)"
                    van_ban = ""
                    continue
                tep = q
                break
            if tep is not None:
                pmc = re.search(r"_PMC(\d+)\.xml$", tep.name)
                tai_lieu.append({"pmid": pm, "pmc": pmc.group(1) if pmc else None, "nguon": nguon,
                                 "tep": tep.name, "van_ban": van_ban})
                break
    return tai_lieu, da_xet, bo_qua


def _ghi_nguyen_tu(dich: Path, ghi) -> None:
    """Ghi qua tệp `.tam` rồi `os.replace` — người đọc giữa chừng không thấy tệp ghi dở."""
    tam = dich.with_name(dich.name + ".tam")
    with open(tam, "wb") as f:
        ghi(f)
    os.replace(tam, dich)


def dung_index(kho: Path) -> int:
    import numpy as np
    model = _nap_model()
    if model is None:
        return 2
    tai_lieu, da_xet, bo_qua = tai_lieu_kho(kho)
    if not tai_lieu:
        print(f"🔴 Kho không có tệp toàn văn đọc được: {kho}")
        return 1
    meta, texts = [], []
    for d in tai_lieu:
        for j, ch in enumerate(_chunks(d["van_ban"])):
            meta.append({"pmid": d["pmid"], "pmc": d["pmc"], "nguon": d["nguon"], "tep": d["tep"], "doan": j})
            texts.append(ch)
        d["van_ban"] = ""   # nhả bộ nhớ: kho chung ~3.600 bài
    vec = model.encode(texts)
    vec = (vec / (np.linalg.norm(vec, axis=1, keepdims=True) + 1e-9)).astype("float16")
    rag = kho / ".rag"
    rag.mkdir(exist_ok=True)
    theo_nguon = Counter(d["nguon"] for d in tai_lieu)
    _ghi_nguyen_tu(rag / "vec.npy", lambda f: np.save(f, vec))
    _ghi_nguyen_tu(rag / "chunks.jsonl", lambda f: f.write((
        "\n".join(json.dumps({**m, "t": t[:TRICH_LUU]}, ensure_ascii=False) for m, t in zip(meta, texts)) + "\n").encode("utf-8")))
    _ghi_nguyen_tu(rag / "meta.json", lambda f: f.write(json.dumps(
        {"model": MODEL_ID, "n_file": len(tai_lieu), "n_doan": len(texts), "co_doan": CO_DOAN,
         "theo_nguon": dict(sorted(theo_nguon.items())), "ngay": datetime.now().isoformat(timespec="seconds"),
         "da_xet": dict(sorted(da_xet.items())), "bo_qua": dict(sorted(bo_qua.items()))},
        ensure_ascii=False).encode("utf-8")))
    print(f"✓ Chỉ mục ngữ nghĩa: {len(tai_lieu)} bài → {len(texts)} đoạn (~{CO_DOAN} từ/đoạn) → {rag}")
    print("  theo nguồn: " + " · ".join(f"{NHAN_NGUON.get(k, k).split(' —')[0]} {v}" for k, v in sorted(theo_nguon.items())))
    if bo_qua:
        ly_do = Counter(v.split(" (")[0].split(":")[0] for v in bo_qua.values())
        print(f"  ⚠ {len(bo_qua)} tệp KHÔNG vào chỉ mục (chi tiết: meta.json → bo_qua): "
              + " · ".join(f"{k} {v}" for k, v in ly_do.most_common()))
    return 0


def chi_muc_lech(kho: Path) -> tuple[int, str]:
    """(số tệp lệch, mô tả) giữa kho và chỉ mục — −1 chưa có chỉ mục/meta hỏng · 0 khớp. Rẻ: không đọc nội dung tệp."""
    rag = kho / ".rag"
    if not (rag / "vec.npy").exists() or not (rag / "meta.json").exists():
        return -1, "chưa có chỉ mục"
    try:
        meta = json.loads((rag / "meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return -1, "meta.json hỏng"
    hien = tep_ung_vien(kho)
    cu = meta.get("da_xet")
    if not isinstance(cu, dict):
        n = sum(1 for t in hien if not t.endswith(".xml"))
        return max(n, 1), f"chỉ mục định dạng cũ (chỉ XML PMC) — {n} tệp PDF/HTML chưa xét"
    moi = [t for t, co in hien.items() if cu.get(t) != co]
    mat = [t for t in cu if t not in hien]
    if not moi and not mat:
        return 0, "khớp kho"
    return len(moi) + len(mat), f"{len(moi)} tệp mới/đổi · {len(mat)} tệp đã rời kho"


def tim(kho: Path, cau_hoi: str, k: int) -> int:
    import numpy as np
    rag = kho / ".rag"
    if not (rag / "vec.npy").exists():
        print(f"🔴 Chưa có chỉ mục cho {kho} — chạy --dung-index trước "
              "(kho đổi sau khi gom thêm bài thì cũng cần dựng lại).")
        return 1
    model = _nap_model()
    if model is None:
        return 2
    vec = np.load(rag / "vec.npy").astype("float32", copy=False)   # float16 (bản mới) hay float32 (bản cũ) đều đọc được
    rows = [json.loads(x) for x in
            (rag / "chunks.jsonl").read_text(encoding="utf-8").splitlines() if x]
    if len(rows) != vec.shape[0]:
        print(f"🔴 Chỉ mục hỏng/đang dựng dở ({len(rows)} đoạn ≠ {vec.shape[0]} véc-tơ) — chạy lại --dung-index.")
        return 1
    n_lech, mo_ta = chi_muc_lech(kho)
    if n_lech:
        print(f"⚠ Chỉ mục LỆCH kho ({mo_ta}) — kết quả dưới đây có thể thiếu bài; chạy --dung-index để phủ trọn.\n")
    q = model.encode([cau_hoi])[0]
    q = q / (np.linalg.norm(q) + 1e-9)
    diem = vec @ q
    thu_tu = np.argsort(-diem)
    print(f"❓ «{cau_hoi}» — top {k} đoạn (xếp hạng ngữ nghĩa, điểm chỉ so tương đối):\n")
    da_in_pmid: set[str] = set()
    in_duoc = 0
    for idx in thu_tu:
        r = rows[int(idx)]
        if r["pmid"] in da_in_pmid:
            continue          # mỗi bài lấy đoạn TỐT NHẤT — tránh một bài chiếm cả bảng
        da_in_pmid.add(r["pmid"])
        nguon = r.get("nguon") or "PMC"   # chỉ mục định dạng cũ chỉ có XML PMC
        lien_ket = (f"https://pmc.ncbi.nlm.nih.gov/articles/PMC{r['pmc']}/" if r.get("pmc")
                    else f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/")
        print(f"  {diem[int(idx)]:.3f} · PMID {r['pmid']} · {lien_ket} · {NHAN_NGUON.get(nguon, nguon)}")
        print(f"        …{r['t'][:230]}…\n")
        in_duoc += 1
        if in_duoc >= k:
            break
    print("Máy chỉ XẾP HẠNG + TRÍCH VỊ TRÍ — diễn giải là của bác sĩ. "
          "Đoạn mang nhãn «CÓ BẢN QUYỀN» chỉ dùng tham chiếu nội bộ. Cần bác sĩ kiểm chứng.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="RAG ngữ nghĩa trên kho toàn văn")
    ap.add_argument("--tim", help="câu hỏi tự nhiên (Việt/Anh đều được)")
    ap.add_argument("--dung-index", action="store_true")
    ap.add_argument("--kiem-lech", action="store_true", help="chỉ mục có khớp kho không (mã 1 nếu lệch/chưa có)")
    ap.add_argument("--study", help="dùng kho của một đề tài thay vì kho chung")
    ap.add_argument("--k", type=int, default=5)
    a = ap.parse_args()
    kho = _kho(a.study)
    if not kho.exists():
        print(f"🔴 Không có kho: {kho}")
        return 1
    if a.dung_index:
        return dung_index(kho)
    if a.kiem_lech:
        n, mo_ta = chi_muc_lech(kho)
        print(f"{'✓' if n == 0 else '⚠'} Chỉ mục {kho / '.rag'}: {mo_ta}")
        return 0 if n == 0 else 1
    if a.tim:
        return tim(kho, a.tim, a.k)
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
