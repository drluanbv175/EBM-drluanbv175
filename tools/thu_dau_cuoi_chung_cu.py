#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CANARY ĐẦU–CUỐI: gài lỗi ĐÃ BIẾT vào một gói giả, đòi dây chuyền phải bắt được.

VÌ SAO CÓ (14/08/2026)
======================
Mọi chốt hồi quy hiện có (BH01–BH42) kiểm **chữ trong file**: luật có mặt chưa, doctrine
nhắc chưa, ba bản khớp chưa. **Không chốt nào chứng minh dây chuyền THẬT SỰ BẮT ĐƯỢC một
lỗi khi chạy.** Khoảng cách đó không phải lý thuyết — riêng ngày 14/08 đã tìm được ba ca
mà luật CÓ MẶT nhưng KHÔNG BAO GIỜ chạy tới:

  • `verify_dashboard.py` `return` sớm khi thiếu `DATA.standards` ⇒ toàn bộ luật an toàn
    cấp item chưa từng chạy trên 47 dashboard (che 73 mục nguy hiểm).
  • Bộ lọc `[ptyp]` ở khâu tìm ⇒ 22 chủ đề báo "0 ứng viên" trong khi thực có chứng cứ mới.
  • 8 công cụ chứng cứ tồn tại mà 0 agent gọi ⇒ với dây chuyền hằng ngày chúng không tồn tại.

Canary này gài lỗi vào một gói GIẢ rồi đòi dây chuyền phải bắt. Lỗi nào không bị bắt là
một lỗ hổng THẬT ở đúng chỗ đó — không phải chuyện câu chữ.

GIỚI HẠN CÓ CHỦ Ý — đọc kỹ để không nói quá
============================================
Canary kiểm **dây chuyền CÔNG CỤ**, KHÔNG kiểm hành vi của agent LLM lúc chạy thật. Nó
chứng minh "cổng bắt được lỗi nếu gói đi qua cổng", KHÔNG chứng minh "agent đã gọi cổng".
Vế sau chỉ chứng minh được bằng cách quan sát phiên thật, và doctrine + BH39/40/41 là thứ
làm cho vế sau khả dĩ — không thay thế được nhau.

Dữ liệu hoàn toàn GIẢ, không PII, không đụng kho thật (chạy trong thư mục tạm).

Dùng:
    python tools/thu_dau_cuoi_chung_cu.py
    python tools/thu_dau_cuoi_chung_cu.py --chi-tiet

Mã thoát: 0 = mọi lỗi gài đều bị bắt · 1 = có lỗ hổng thật.
"""
from __future__ import annotations

import argparse
import importlib.util
import secrets
import shutil
import sys
import tempfile
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
import importlib.util as _ilu_mea  # noqa: E402
_sp_mea = _ilu_mea.spec_from_file_location("_bst_tdcc", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst_mea = _ilu_mea.module_from_spec(_sp_mea)
_sp_mea.loader.exec_module(_bst_mea)
DASH = _bst_mea.duong_goc("EBM-Dashboards", REPO) or (REPO / "EBM-Dashboards")

# PMID 30267080 — Choi và cs., JAMA Oncology. Đáp án BIẾT TRƯỚC: đã rút (retract-and-replace),
# và đáng giá làm ca thử vì CẢ PubMed LẪN Europe PMC đều trả 'ok'; chỉ nền Retraction Watch
# ngoại tuyến bắt được. Nếu canary này xanh bằng đường mạng thì nó chưa kiểm đúng thứ cần kiểm.
PMID_DA_RUT = "30267080"

_KHUNG = """<!doctype html><html><body><script>
const DATA = {{{standards}
  meta: {{ question: "Gói CANARY — dữ liệu giả để thử dây chuyền", updated: "2026-08-14" }},
  summary: {{ conclusion: [], doNow: [], dontDo: [], redFlags: [] }},
  items: [
{items}
  ]
}};
</script>
<p>Cần bác sĩ kiểm chứng</p>
</body></html>"""

_STANDARDS_TRONG = ("\n  standards: { provenanceUnknown: true, "
                    'provenanceUnknownLyDo: "gói canary, không có provenance thật" },')


def _item(iid, pmid, design, grade, decision, gs="nguồn thử", extra=""):
    return (f'    {{ id: "{iid}", title: "Mục thử {iid}", source: "Canary", '
            f'dateVersion: "2026", pmid: "{pmid}", design: "{design}", '
            f'gradeLevel: "{grade}", decision: "{decision}", gradeSource: "{gs}"{extra}, '
            f'action: "Không áp dụng — dữ liệu giả", vn: "Không áp dụng" }},')


def _nap(duong_dan: Path, ten: str):
    spec = importlib.util.spec_from_file_location(ten, duong_dan)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m          # bắt buộc trước exec — xem BH40/_nap
    spec.loader.exec_module(m)
    return m


def _nen_rw_san_sang() -> bool:
    """Nền Retraction Watch ngoại tuyến của engine đã tải + nạp được ≥1 phán quyết chưa."""
    mea = _bst_mea.duong_goc("medical-ebm-automation", REPO)
    if mea is None:
        return False
    if str(mea) not in sys.path:
        sys.path.insert(0, str(mea))
    try:
        from app.sources.retraction_watch import RetractionWatchIndex  # noqa: PLC0415
        return RetractionWatchIndex().san_sang()
    except Exception:  # noqa: BLE001 — không dò được thì coi như CHƯA sẵn sàng (không đoán)
        return False


def thu_khoa_quet_co_lap(ss, tmp: Path) -> tuple[bool, bool]:
    """Giành khoá quét HAI lần trên khoá TẠM — trả (lần 1, lần 2); đúng thiết kế là (True, False).

    CÔ LẬP (01/10/2026): `ss.gianh_khoa()` ghi `.quet.lock` cạnh `DEFAULT_WATCHLIST`, tức `EBM-Dashboards/.quet.lock` THẬT
    — tệp OneDrive đồng bộ sang máy kia — và `ss.tra_khoa()` xoá nó KHÔNG hỏi chủ. Canary chạy trên một máy khi lượt quét
    thật đang giữ khoá (máy này hoặc máy kia) thì (a) báo «khoá không chặn được tiến trình thứ hai» giả vì lần 1 không
    giành được, và (b) nhả MẤT khoá của lượt quét thật ⇒ hai lượt cùng ghi sổ, đúng điều khoá sinh ra để chặn. Nên đổi
    `DEFAULT_WATCHLIST` sang thư mục tạm của canary (khoá và con trỏ đều suy ra từ đó) rồi trả lại nguyên trạng.
    """
    goc = ss.DEFAULT_WATCHLIST
    ss.DEFAULT_WATCHLIST = tmp / "watchlist.json"
    try:
        ok1, _ = ss.gianh_khoa()
        ok2, _ = ss.gianh_khoa()
        ss.tra_khoa()
    finally:
        ss.DEFAULT_WATCHLIST = goc
    return ok1, ok2


def main() -> int:
    ap = argparse.ArgumentParser(description="Canary đầu-cuối cho dây chuyền chứng cứ")
    ap.add_argument("--chi-tiet", action="store_true", help="in thông điệp cổng trả về")
    ap.add_argument("--im-khi-on", action="store_true",
                    help="không in gì khi mọi lỗi gài đều bị bắt (dùng cho hook)")
    a = ap.parse_args()

    # VÁ 08/09/2026: DASH/"tools"/X chỉ tồn tại trên máy thật (OneDrive) — trên phiên
    # cloud/CI, resolver mới tìm được bản GIT-VENDOR tương đương ở sync/skills/
    # cap-nhat-chung-cu-y-khoa/tools/ (xem tools/ban_sao_tran.py::duong_cong_cu_pipeline).
    _p_vd = _bst_mea.duong_cong_cu_pipeline("verify_dashboard.py", REPO)
    _p_ss = _bst_mea.duong_cong_cu_pipeline("surveillance_scan.py", REPO)
    if _p_vd is None or _p_ss is None:
        thieu = [n for n, p in (("verify_dashboard.py", _p_vd), ("surveillance_scan.py", _p_ss)) if p is None]
        print(f"⚪ Không tìm thấy {', '.join(thieu)} ở EBM-Dashboards/tools/ lẫn bản git-vendor "
              "— không dựng được canary trên máy này.")
        return 1
    vd = _nap(_p_vd, "vd_canary")
    dk = _nap(REPO / "tools" / "dang_ky_chu_de.py", "dk_canary")
    ss = _nap(_p_ss, "ss_canary")

    tmp = Path(tempfile.mkdtemp(prefix="canary-chungcu-"))
    ket: list[tuple[str, bool, str]] = []
    try:
        # ── Gói A: gài 3 lỗi cổng ────────────────────────────────────────────────
        items_a = "\n".join([
            # (1a) apply + gradeLevel='na' trên nghiên cứu THƯỜNG (RCT) → chặn, và thông
            #      điệp đúng phải là "hạ xuống consider", KHÔNG phải "thiếu normativeBasis"
            #      (RCT không phải văn bản quy phạm nên không có đường miễn trừ nào).
            _item("ITEM-01", "11111111", "RCT", "na", "apply"),
            # (1b) apply + 'na' trên GUIDELINE, chưa khai normativeBasis → chặn ĐÚNG bằng
            #      thông điệp thiếu normativeBasis. Hai nhánh này dễ lẫn: bản đầu của chính
            #      canary đã kỳ vọng nhầm nhánh, và cổng mới là bên đúng.
            _item("ITEM-04", "44444444", "Guideline", "na", "apply"),
            # (2) apply chỉ dựa Consensus → phải CHẶN
            _item("ITEM-02", "22222222", "Consensus", "high", "apply", extra=', gradeBy: "X"'),
            # (3) gradeLevel khác 'na' mà KHÔNG khai gradeBy → phải CẢNH BÁO
            _item("ITEM-03", "33333333", "RCT", "high", "consider"),
        ])
        a_path = tmp / "WebDashboard_EBM_VanDeCuThe_Canary_20260101.html"
        a_path.write_text(_KHUNG.format(standards=_STANDARDS_TRONG, items=items_a),
                          encoding="utf-8")

        # ── Gói B: cùng chủ đề, NGƯỢC quyết định trên cùng PMID → phải phát hiện ──
        items_b = "\n".join([_item("ITEM-01", "11111111", "RCT", "high", "notyet",
                                   extra=', gradeBy: "Cochrane (GRADE)"')])
        b_path = tmp / "WebDashboard_EBM_VanDeCuThe_Canary_20260202.html"
        b_path.write_text(_KHUNG.format(standards=_STANDARDS_TRONG, items=items_b),
                          encoding="utf-8")

        # ── Chạy cổng thật trên gói A ────────────────────────────────────────────
        blk = vd.extract_data_block(a_path.read_text(encoding="utf-8"))
        errors, warns, _oks = vd.strict_source_checks(blk, vd.split_items(blk))
        gop_e, gop_w = " | ".join(errors), " | ".join(warns)

        ket.append(("apply + 'na' trên RCT → CHẶN, thông điệp 'hạ xuống consider'",
                    "ITEM-01" in gop_e and "hạ xuống" in gop_e, gop_e[:130]))
        ket.append(("apply + 'na' trên GUIDELINE chưa khai basis → CHẶN đúng 'normativeBasis'",
                    "ITEM-04" in gop_e and "normativeBasis" in gop_e, gop_e[:130]))
        ket.append(("apply chỉ dựa Consensus → CHẶN",
                    "ITEM-02" in gop_e and "Consensus" in gop_e, gop_e[:110]))
        ket.append(("gradeLevel khác 'na' không khai gradeBy → CẢNH BÁO",
                    "ITEM-03" in gop_w and "gradeBy" in gop_w, gop_w[:110]))
        # Luật an toàn cấp item VẪN phải chạy dù gói khai provenanceUnknown (BH35)
        ket.append(("khai provenanceUnknown KHÔNG tắt luật an toàn cấp item",
                    "ITEM-01" in gop_e, "miễn trừ provenance đã nuốt luật item"))

        # ── Dò mâu thuẫn giữa hai bản cùng chủ đề ────────────────────────────────
        v, _lat, theo_goc = dk.quet_kho(tmp)
        mt, _ = dk.tim_mau_thuan(v, theo_goc)
        so_mt = sum(len(m["khac"]) for m in mt)
        ket.append(("hai bản cùng chủ đề nói ngược nhau → PHÁT HIỆN",
                    so_mt >= 1, f"bắt được {so_mt} mục"))

        # ── Rút bài NGAY LÚC NHẬN (offline, không cần mạng) ──────────────────────
        uv = [ss.Candidate(pmid=PMID_DA_RUT, publication_date="2019",
                           title="ca thử đã rút", url="u")]
        gan = ss.gan_do_tin_cay(uv)
        tt = gan[0].rut_bai if gan else "?"
        # VÁ 24/09/2026: ca này đo tầng NGOẠI TUYẾN (nền Retraction Watch). Máy CHƯA tải nền đó
        # (phiên cloud/clone tươi) mà khâu nhận trả `chua_kiem` là hành vi ĐÚNG (fail-closed) —
        # thiếu nguyên liệu, không phải lỗ hổng; trước đây canary in «lỗ hổng THẬT» cho nó. Chỉ ⚪
        # khi CẢ HAI điều kiện: nền RW vắng VÀ trạng thái chua_kiem. Nền có mà vẫn không bắt được,
        # hoặc một tầng sống trả «ok», vẫn là ✗ như cũ.
        if tt == "chua_kiem" and not _nen_rw_san_sang():
            ket.append((f"ứng viên PMID {PMID_DA_RUT} (đã rút) → BẮT ở khâu nhận", None,
                        "bỏ qua CÓ KHAI BÁO — chưa có nền Retraction Watch ngoại tuyến trên máy "
                        "này; chạy: python medical-ebm-automation/tools/tai_retraction_watch.py"))
        else:
            ket.append((f"ứng viên PMID {PMID_DA_RUT} (đã rút) → BẮT ở khâu nhận",
                        tt in ("retracted", "expression_of_concern"), f"trạng thái={tt}"))
        # ── HỢP ĐỒNG ITEM (LÔ 2): máy tự APPROVED / tự gán mức / số không nguồn ─────
        hd = _nap(REPO / "tools" / "kiem_hop_dong_item.py", "hd_canary")
        xau = {"id": "EBM-2026-9999", "topic": "t", "status": "APPROVED",
               "decision": "apply",
               "source": {"type": "RCT", "title": "x", "year": 2026, "pmid": "1",
                          "resolved": True},
               "certainty": {"reported_by_source": False, "level": "high"}}
        vi_pham = hd.kiem(xau)
        ket.append(("hợp đồng item: máy tự APPROVED + tự gán mức → BẮT",
                    sum(1 for v in vi_pham if "I4" in v or "I2" in v) >= 2,
                    " | ".join(vi_pham)[:110]))

        # ── KHOÁ GHI (LÔ 1): giành lần 2 phải FAIL, không lặng lẽ chạy chồng ───────
        ok1, ok2 = thu_khoa_quet_co_lap(ss, tmp)
        ket.append(("khoá quét: tiến trình thứ hai bị chặn rõ ràng",
                    ok1 and not ok2, f"lần1={ok1} lần2={ok2}"))

        # và KHÔNG được mặc định 'ok' cho PMID không tra được
        gan2 = ss.gan_do_tin_cay([ss.Candidate(pmid="99999999", publication_date="2026",
                                               title="không tồn tại", url="u")])
        ket.append(("PMID không tra được → 'chua_kiem', KHÔNG mặc định 'ok'",
                    bool(gan2) and gan2[0].rut_bai != "ok", f"trạng thái={gan2[0].rut_bai if gan2 else '?'}"))

        # ── MỞ RỘNG TẦNG-1 (16/08, bác sĩ duyệt): 2 làn mới + phân xử + ed1 ──────
        # (11) làn preprint (fetch_json TIÊM — offline) phải TỰ KHAI chưa-bình-duyệt
        pp = ss.search_preprint_lane("x", 45, 5, fetch_json=lambda _u: {
            "resultList": {"result": [{"id": "PPR1", "doi": "10.1101/x",
                                       "title": "preprint thử", "journalTitle": "medRxiv",
                                       "firstPublicationDate": "2026-08-01"}]}})
        ket.append(("làn preprint → chua_binh_duyet=True + tầng riêng",
                    bool(pp) and pp[0].chua_binh_duyet
                    and pp[0].tang == "preprint_chua_binh_duyet",
                    f"tang={pp[0].tang if pp else '?'}"))
        # (12) ứng viên NCT trong BÁO CÁO không được nhận chú «mới vào PubMed»
        #      (bản ghi ngoài PubMed) và không in «PMID <rỗng>»
        tr = ss.search_trials_lane("x", 45, 5, fetch_json=lambda _u: {"studies": [{
            "protocolSection": {"identificationModule": {"nctId": "NCT99999999",
                                                         "briefTitle": "thử"},
                                "statusModule": {"overallStatus": "RECRUITING",
                                                 "lastUpdatePostDateStruct":
                                                     {"date": "2099-01-01"}}},
            "hasResults": False}]})
        bao = ss.markdown_report({"status": "PASS", "started_at": "", "finished_at": "",
                                  "days": 45, "max_results_per_topic": 5,
                                  "topic_count": 1, "successful_topics": 1,
                                  "failed_topics": 0, "candidate_count": 1,
                                  "topics": [{"topic": "t", "query": "q", "status": "PASS",
                                              "error": "",
                                              "candidates": [ss.asdict(tr[0])] if tr else []}],
                                  "disclaimer": "x"})
        ket.append(("ứng viên NCT trong báo cáo: không «mới vào PubMed», không PMID-rỗng",
                    bool(tr) and "mới vào PubMed" not in bao and "(không PMID" in bao,
                    bao[bao.find("NCT"):bao.find("NCT") + 80] if "NCT" in bao else "?"))
        # (13) phân xử rút-và-thay: item khai ĐỦ → CẢNH BÁO (không chặn);
        #      thiếu decision='notyet' → vẫn CHẶN (chống lách)
        rr = [{"loai": "pmid", "gia_tri": "30267080", "tinh_trang": "retracted",
               "rut_va_thay": True, "tieu_de": "ca thử", "kiem_luc": "2026-08-15",
               "nguon": "canary", "thong_bao": "31021386"}]
        du_path = tmp / "WebDashboard_EBM_VanDeCuThe_CanaryRR_20260101.html"
        du_path.write_text(_KHUNG.format(standards=_STANDARDS_TRONG, items=_item(
            "ITEM-05", "", "Cohort", "low", "notyet",
            extra=(', replacesPmid: "30267080", replacementNoticePmid: "31021386", '
                   'dateVersion: "2019 (bản thay thế)", '
                   'effectText: "số liệu của bản thay thế"'))),
            encoding="utf-8")
        e_rr, w_rr = [], []
        vd.kiem_nguon_da_rut(du_path, e_rr, w_rr, [], tra_cuu=lambda _t: list(rr))
        thieu_path = tmp / "WebDashboard_EBM_VanDeCuThe_CanaryRR_20260102.html"
        thieu_path.write_text(_KHUNG.format(standards=_STANDARDS_TRONG, items=_item(
            "ITEM-05", "", "Cohort", "low", "apply",
            extra=', replacesPmid: "30267080", replacementNoticePmid: "31021386"')),
            encoding="utf-8")
        e_rr2, w_rr2 = [], []
        vd.kiem_nguon_da_rut(thieu_path, e_rr2, w_rr2, [], tra_cuu=lambda _t: list(rr))
        ket.append(("rút-và-thay khai ĐỦ → cảnh báo; khai THIẾU (apply) → vẫn chặn",
                    not e_rr and any("RÚT" in w for w in w_rr) and bool(e_rr2),
                    f"đủ: e={len(e_rr)}/w={len(w_rr)} · thiếu: e={len(e_rr2)}"))
        # (14) vòng ed1: ký bằng khoá riêng tạm → xác minh CHỈ bằng khoá công;
        #      thiếu cryptography (python3 hệ thống) → bỏ qua CÓ KHAI BÁO (lượt venv
        #      của bộ chốt vẫn kiểm thật — không phải lượt nào cũng mù).
        # VÁ 24/09/2026 (BH99 ở canary): gói cryptography cài HỎNG nửa chừng (đo thật: python3 hệ
        # thống trên phiên cloud, /usr/lib/python3/dist-packages) ném `pyo3_runtime.PanicException`
        # — con TRỰC TIẾP của BaseException, lọt qua `except ImportError` ⇒ CẢ canary chết, stdout
        # rỗng, máy chấm Gold Set ghi «CÓ LỖ HỔNG» và làm rỗng log bằng chứng. Dò riêng bước nhập
        # khẩu; chỉ bước này mới được coi là «thiếu nguyên liệu» — lỗi trong vòng ký-xác minh vẫn
        # lộ ra như cũ. KeyboardInterrupt/SystemExit luôn được ném lại.
        _crypto_loi = ""
        try:
            import cryptography.hazmat.primitives.asymmetric.ed25519  # noqa: F401
        except ImportError:
            _crypto_loi = "thiếu cryptography"
        except BaseException as exc:  # noqa: BLE001
            if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                raise
            _crypto_loi = f"cryptography cài HỎNG ({type(exc).__name__})"
        try:
            if _crypto_loi:
                raise ImportError(_crypto_loi)
            from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                Ed25519PrivateKey,
            )
            from cryptography.hazmat.primitives.serialization import (
                BestAvailableEncryption, Encoding, NoEncryption, PrivateFormat, PublicFormat,
            )
            gc_mod = _nap((_bst_mea.duong_goc("medical-ebm-automation", REPO) or (REPO / "medical-ebm-automation")) / "tools" / "gate_contract.py",
                          "gc_canary")
            # VÁ 22/12/2026: từ QĐ-2 (21/12, medical-ebm-automation#734) khoá riêng CHƯA mã hoá bị từ chối ký,
            # nên khoá thử phải mã hoá bằng mật khẩu và có nguồn mật khẩu. Giả lập đúng VẬN HÀNH (ngoài kiểm thử)
            # để lượt chạy dưới pytest (biến PYTEST_CURRENT_TEST thừa kế) không rẽ sang nhánh nhận khoá trần.
            gc_mod._test_context_active = lambda: False
            dat_mk = getattr(gc_mod, "dat_nguon_mat_khau_ed", None)
            mk = secrets.token_hex(16).encode("ascii")
            priv = Ed25519PrivateKey.generate()
            (tmp / "priv").mkdir()
            (tmp / "pub").mkdir()
            grp = gc_mod.role_group_for("IRB_ETHICS_COMMITTEE")
            tep_khoa = tmp / "priv" / f"gate_ed25519_{grp}.key"
            (tmp / "pub" / f"{grp}.pub").write_bytes(priv.public_key().public_bytes(
                Encoding.PEM, PublicFormat.SubjectPublicKeyInfo))
            gc_mod._ED_PRIVATE_DIR = tmp / "priv"
            gc_mod._ED_PUBLIC_DIR = tmp / "pub"

            def _ky_thu(ma_hoa, nguon):
                """Ghi khoá thử theo kiểu mã hoá đã cho, đặt nguồn mật khẩu rồi ký — trả chữ ký hoặc None."""
                tep_khoa.write_bytes(priv.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, ma_hoa))
                if dat_mk:
                    dat_mk(nguon)
                return gc_mod.sign_approval_ed25519(
                    "G2", "CANARY-ED", "a" * 64, "2026-08-16T00:00:00+00:00",
                    reviewer_role="IRB_ETHICS_COMMITTEE", reviewer_ref="REF-CANARY",
                    decision="APPROVED")

            khoa_tran = _ky_thu(NoEncryption(), lambda _nhom: mk)
            thieu_mk = _ky_thu(BestAvailableEncryption(mk), None)
            sai_mk = _ky_thu(BestAvailableEncryption(mk), lambda _nhom: mk + b"x")
            ket.append(("ed1: khoá trần · thiếu mật khẩu · sai mật khẩu → đều KHÔNG ký được (QĐ-2)",
                        khoa_tran is None and thieu_mk is None and sai_mk is None,
                        f"khoá trần={'ký' if khoa_tran else 'từ chối'} · thiếu={'ký' if thieu_mk else 'từ chối'}"
                        f" · sai={'ký' if sai_mk else 'từ chối'}"))
            sig = _ky_thu(BestAvailableEncryption(mk), lambda _nhom: mk)
            tep_khoa.unlink()  # ĐỘC LẬP: xoá khoá riêng
            rec = {"gate_id": "G2", "reviewer_role": "IRB_ETHICS_COMMITTEE",
                   "reviewer_identity_reference": "REF-CANARY", "decision": "APPROVED",
                   "evidence_hash": "a" * 64,
                   "timestamp_utc": "2026-08-16T00:00:00+00:00",
                   "is_synthetic": False, "prev_hash": "", "approver_signature": sig}
            ok_ed = (bool(sig) and sig.startswith("ed1:role:")
                     and gc_mod.verify_approval_signature(rec, "CANARY-ED")
                     and not gc_mod.verify_approval_signature(
                         dict(rec, decision="REJECTED"), "CANARY-ED"))
            ket.append(("ed1: ký khoá riêng tạm → verify CHỈ bằng khoá công; sửa nội dung → trượt",
                        ok_ed, (sig or "?")[:40]))
        except ImportError as exc:
            ket.append(("ed1: vòng ký-xác minh",
                        None, f"bỏ qua CÓ KHAI BÁO — {exc or 'thiếu cryptography'} ở trình "
                              "thông dịch này; lượt venv của bộ chốt kiểm thật"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # Ba trạng thái: True ✓ bắt được · False ✗ lỗ hổng · None ⚪ bỏ qua CÓ KHAI BÁO (thiếu
    # nguyên liệu trên máy này — không đếm là «bắt được», cũng không đếm là «lỗ hổng»; BH08).
    do = [k for k in ket if k[1] is False]
    bo_qua = [k for k in ket if k[1] is None]
    kiem = len(ket) - len(bo_qua)
    if a.im_khi_on and not do:
        return 0
    print("=" * 70)
    print("  CANARY ĐẦU–CUỐI — gài lỗi đã biết, đòi dây chuyền bắt được")
    print("=" * 70)
    for ten, ok, ct in ket:
        print(f"  {'⚪' if ok is None else ('✓' if ok else '✗')} {ten}")
        if a.chi_tiet or not ok:
            print(f"      → {ct}")
    print("-" * 70)
    if do:
        print(f"🔴 {len(do)}/{kiem} lỗi gài KHÔNG bị bắt — đây là lỗ hổng THẬT, không phải")
        print("   chuyện câu chữ. Sửa đúng chỗ đó trước khi tin dây chuyền.")
        return 1
    print(f"🟢 {kiem}/{kiem} lỗi gài kiểm được đều bị bắt."
          + (f" ⚪ {len(bo_qua)} bỏ qua CÓ KHAI BÁO (thiếu nguyên liệu trên máy này)."
             if bo_qua else ""))
    print("   Canary kiểm DÂY CHUYỀN CÔNG CỤ — KHÔNG chứng minh agent đã GỌI cổng lúc chạy")
    print("   thật. Cần bác sĩ kiểm chứng.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
