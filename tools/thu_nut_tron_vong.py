#!/usr/bin/env python3
"""Thử nút «Xác thực thông qua» bằng CÔNG CỤ THẬT của repo y khoa: một đề tài giả lập chạy G0–G10, mọi chữ ký của chủ nhiệm đi qua nút.
Quyết định của Hội đồng (G2) và lần chốt đầu của một đề tài mới (G0, G1) đi qua phiếu của bản đồ 3D.

Phép thử nhanh (test_ky_mot_lan_20261227.py) dùng bộ đo giả nên che lỗi: lượt chạy thật đầu tiên lộ lỗi ở G4–G10 mà hơn 60 phép thử không
thấy (audit/nhat-ky/2026-12-27-nut-xac-thuc-chua-tung-chay-cong-cu-that.md). CI kho gốc không có repo y khoa nên không chạy được tệp này.
Chạy tay mỗi khi sửa nút hoặc sửa bước ký của repo y khoa, khoảng 20 phút, không mạng, không API, khoá giả, hồ sơ giả ở thư mục tạm:

    python3 tools/thu_nut_tron_vong.py [--yk <repo y khoa>] [--kich-ban rct_nhi_phan] [--chi-chot] [--giu]    # --giu: giữ màn hình từng lần bấm để đọc lại

Đề tài giả không bao giờ đạt chuẩn khoá của đề tài thật (không có hồ sơ của đơn vị, thư mục tạm không phải kho git). Vì vậy hai phép đo
chuẩn khoá chỉ ghi lý do rồi cho đi tiếp, bước khoá sổ chỉ ghi nhận là đã gọi; ba đoạn này đo trên bản sao hồ sơ đề tài thật.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "tools"))
import ky_mot_lan as K  # noqa: E402
import phieu_ban_do as PB  # noqa: E402

KY = ("G4", "G5", "G7", "G9", "G10")  # cổng mà chủ nhiệm xác thực; G2 chờ Hội đồng, G8 chờ người phản biện
TREN_BAN_DO = ("G4", "G7", "G10")  # các cổng thử đường xác thực từ bản đồ 3D; cổng còn lại thử đường gõ ở cửa sổ lệnh
CO_NGUOI = {"G4": ("epv_vif_reviewed", "missing_data_mechanism_confirmed", "subgroup_multiplicity_predefined_confirmed",
                   "subgroup_multiplicity_predefined_at", "reviewed_by_role", "reviewed_at", "dau_van_tay_chot"),
            "G7": ("manuscript_reviewed_confirmed", "dau_van_tay_chot", "reviewed_by_role", "reviewed_at")}
CHU_MAY = re.compile(r"approve_gate|--artifact|HUMAN-\d|<MÃ|\.bak-|\bNone\b")


def phieu(td: Any, goi: K.Goi, study: str) -> Dict[str, Any]:
    """Phiếu bảy bước mà điều phối tổng ghi trước khi trình; nội dung giả, khuôn thật."""
    cham = {k: {"muc": "dat", "vi_sao": "đã xét theo số đo ở bước hai"} for k in td.TIEU_CHI}
    lam, hoan = copy.deepcopy(cham), copy.deepcopy(cham)
    lam["chi_phi"]["muc"] = hoan["muc_tieu"]["muc"] = "mot_phan"
    luc = datetime.now().astimezone().isoformat(timespec="minutes")
    return {"schema": td.SCHEMA, "muc": "day_du", "nguoi_soan": "dieu-phoi-nghien-cuu",
            "doi_tuong": {"loai": "goi_xac_thuc", "ma": study, "dau": goi.cho_tham_dinh["dau"]},
            "van_de": {"cau_hoi": "Gói này đã đủ để trình chủ nhiệm chưa?", "cho_ai": "chủ nhiệm đề tài", "dat_khi": ["không còn việc của agent"]},
            "du_lieu": [{"noi_dung": "Bảng trách nhiệm ra mã 0", "pham_vi": "các cổng của gói", "luc": luc,
                         "can_cu": [{"loai": "lenh", "gia_tri": "hoi_dong_cong.py trach-nhiem", "ket_qua": "mã 0"}]}],
            "bang_chung": [{"noi_dung": "phép chấm sống của cổng", "muc": "phep_do", "vi_sao": "chạy lại ra cùng kết quả"}],
            "phan_bien": [{"sai_neu": "hồ sơ đổi sau lần chấm", "da_tim": "so mã băm", "ket_qua": "không thấy đổi"}],
            "phuong_an": [{"ten": "Trình ngay", "kieu": "lam", "cham": lam}, {"ten": "Hoãn một tuần", "kieu": "hoan", "cham": hoan}],
            "rui_ro": [{"rui_ro": "chủ nhiệm xác thực bản còn sót lỗi", "ai_chiu": "chủ nhiệm", "dao_nguoc": True, "giam_thieu": "mở lại bằng CAPA"}],
            "nhat_quan": {"da_doi_chieu": ["các cổng trước"], "mau_thuan": [], "khong_manh_hon_can_cu": "chỉ kết luận phần của agent"},
            "ket_luan": "Phần việc của agent đã xong.", "khuyen_nghi": {"phuong_an": "Trình ngay", "ly_do": "đủ điều kiện, đúng mục tiêu hơn"},
            "chac_chan": "cao", "chua_lam_duoc": [],
            "kiem_doc_lap": {"agent": "tham-dinh-dau-ra", "da_kiem": ["đọc lại hồ sơ"], "ket": "dong_y", "y_kien": []}}


def ngoai_ho_so_gia(yk: Path, study: str) -> bool:
    khoa = os.environ.get("EBM_GATE_KEY_PATH", "")
    if os.environ.get("PYTEST_CURRENT_TEST") and khoa and "ebm-secrets" not in khoa and study.startswith(("ZZCANARY", "PYTEST-")) and not (yk / ".git").exists():
        return False
    print("Chỉ chạy trên đề tài giả lập ở thư mục tạm, với khoá giả của pytest.", file=sys.stderr)
    return True


def dong_phe_duyet_cu(yk: Path, study: str) -> int:
    """Gửi lệnh thu hồi của nút qua công cụ ký thật. Ở đây phê duyệt đang có hiệu lực (kho tạm không có lịch sử git để đo bản «ngủ»):
    cái được thử là lệnh có được nhận không, sổ cái có đúng thêm một dòng mỗi cổng không, cổng có đóng lại không."""
    if ngoai_ho_so_gia(yk, study):
        return 3
    d, cong = K.BoDo(yk, study, K.ma_nguoi_ky(yk / "exports" / study) or "PI-01"), ("G4", "G10")
    import gate_contract as GC
    import giai_trinh_so_cai as GT
    tep = {g: GT.artifact_ky(g, study, d.ra) for g in cong}

    def so_cai() -> List[Dict[str, Any]]:
        return json.loads((d.ra / "approval_ledger.json").read_text(encoding="utf-8"))

    def con() -> List[str]:
        return [g for g in cong if GC.ledger_approved(g, study, tep[g], repo_root=yk)]
    cu, truoc = so_cai(), con()
    ma_cuoi = {r["gate_id"]: r["approval_id"] for r in cu if r["decision"] == "APPROVED"}
    ma = K._thu_hoi(d, [{"gate_id": g, "approval_id": ma_cuoi[g], "gio_vn": "01/01/2027 08:00", "tep_ky": tep[g].name} for g in cong])
    them = so_cai()[len(cu):]
    print("KQ_JSON " + json.dumps({"ma": ma, "truoc": truoc, "sau": con(), "them": [[r["gate_id"], r["decision"], r["reviewer_role"]] for r in them]}))
    return 0


def bam(yk: Path, study: str, tren_ban_do: bool = False) -> int:
    """Một lần bấm nút như chủ nhiệm: điều phối tổng ghi phiếu, chủ nhiệm đọc rồi gõ đồng ý. `tren_ban_do`: đọc gói trên bản đồ, gõ ở hộp của máy (hộp giả),
    và mọi công cụ gốc chạy trong cửa sổ lệnh giả như khi bấm từ bản đồ thật."""
    if ngoai_ho_so_gia(yk, study):
        return 3
    d = K.BoDo(yk, study, K.ma_nguoi_ky(yk / "exports" / study) or "PI-01")
    do_that, ly, da_khoa, hoi, thay = d.chua_khoa_duoc, [], [], [], []
    d.chua_khoa_duoc = lambda goi: ly.extend(do_that(goi)) or []
    d.chan_khoa = lambda: ""
    khoa_that = K._khoa_so

    def khoa_so(d_: Any, san: Any = None) -> K.Viec:
        v = khoa_that(d_, san)
        v.lam = lambda: da_khoa.append(v.ten) or 0
        return v
    K._khoa_so = khoa_so
    can = d.can_khoa
    d.can_khoa = lambda: [] if da_khoa else can()

    in_that = K.in_goi

    def xem(*a: Any, **k: Any) -> None:
        with contextlib.redirect_stdout(io.StringIO()) as chu:
            in_that(*a, **k)
        thay.append(chu.getvalue())
        print(thay[-1], end="")
    K.in_goi = xem

    goi = K.gom(d)
    if goi.cho_tham_dinh:
        _, loi = d.TD.ghi(phieu(d.TD, goi, study), study)
        if loi:
            print("Phiếu thẩm định không ghi được:", loi)

    def nhap(cau: str) -> str:
        loi = next((x for x in (K.DONG_Y, PB.KY_THAT) if x in cau), "")
        if loi:
            hoi.append(cau.strip())
        return loi
    buoc: List[str] = []
    if tren_ban_do:
        da_doc = K.gom(d)
        K.in_goi(study, da_doc, nguoi=True)
        d.hoi = lambda cau, _che: nhap(cau) or None
        goi_doc = json.loads(json.dumps(K.goi_cho_doc(da_doc)))
        if PB.can_phieu(goi_doc):  # chủ nhiệm điền phiếu: quyết định của Hội đồng theo dữ liệu giả lập; chốt đề tài mới thì mọi câu đều đúng, tra hôm nay
            goi_doc["dien"] = json.loads(os.environ.get("THU_NUT_DIEN") or "null") or {
                o["khoa"]: "dung" if o.get("kieu") == "chon" else date.today().isoformat() for o in goi_doc["o_hoi"]}
        ma = K.ky_tren_ban_do(d, goi_doc, lambda cau, _che: nhap(cau) or None, lambda b, **_k: buoc.append(b))
    else:
        ma = K.ky(d, nhap)
    print("\nKQ_JSON " + json.dumps({"ma": ma, "hoi": hoi, "khoa": len(da_khoa), "chu_may": CHU_MAY.findall("\n".join(thay)), "thay": thay,
                                     "chua_khoa_duoc": len(ly), "buoc": buoc}, ensure_ascii=False))
    return 0


def dien_g2(co: List[str], ref: str) -> Dict[str, str]:
    """Các cờ mà bộ giả lập định đưa cho lệnh ký G2 → đúng các ô bác sĩ sẽ điền trên bản đồ."""
    c = {x: co[i + 1] if i + 1 < len(co) and not co[i + 1].startswith("--") else "" for i, x in enumerate(co) if x.startswith("--")}
    dien = {k: c.get(f"--g2-{v}", "") for k, v in {
        "hoi_dong": "ethics-committee-ref", "so": "approval-number", "ngay": "approval-date", "loai": "ethics-decision", "de_cuong": "protocol-version", "den": "valid-until",
        "icf_ban": "icf-version", "tuyen": "recruitment-mode", "noi_dk": "registry", "ma_dk": "registration-id", "ngay_dk": "registration-date", "ngay_tim": "first-search-date"}.items()}
    dien.update(nguoi_ky=ref, hoi_dong=dien["hoi_dong"] or ref, han=PB.CO_HAN if dien["den"] else PB.KHONG_HAN, icf=PB.CO_ICF if dien["icf_ban"] else PB.MIEN_ICF)
    return {k: v for k, v in dien.items() if v}


def goi_nut(repo: Path, study: str, env: Dict[str, str], tam: Path, co: str, ten: str, dien: Any = None) -> Dict[str, Any]:
    r = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), co, str(repo), study], cwd=repo, env={**env, "THU_NUT_DIEN": json.dumps(dien)},
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
    (tam / f"man_hinh_{ten}.txt").write_text(r.stdout + "\n--- lỗi\n" + r.stderr[-6000:], encoding="utf-8")
    return next((json.loads(x[8:]) for x in r.stdout.splitlines() if x.startswith("KQ_JSON ")), {"ma": r.returncode, "loi": r.stderr[-500:]})


def lop_nut(tv: Any, tam: Path) -> Any:
    class Nut(tv.TronVong):
        """Đề tài giả lập như thường, nhưng chủ nhiệm không gõ lệnh ký nào: mọi lời đồng ý đi qua nút."""
        ghi: List[Dict[str, Any]] = []
        phieu: Dict[str, Any] = {}

        def goi_nut(self, co: str, ten: str, dien: Any = None) -> Dict[str, Any]:
            return goi_nut(self.repo, self.study, self.env, tam, co, ten, dien)

        def nut(self, g: str) -> None:
            truoc, kq = self.cham(g), self.goi_nut("--bam-ban-do" if g in TREN_BAN_DO else "--bam", g)
            self.ghi.append({"cong": g, "truoc": truoc, "sau": self.cham(g), **kq})
            print(f"\n{g}: {truoc} → {self.ghi[-1]['sau']}; gõ đồng ý {len(kq.get('hoi') or [])} lần; mã {kq.get('ma')}", flush=True)

        def _bo_co(self, g: str) -> None:
            """Người ký chưa đồng ý lời nào: nút phải tự trình rồi mới ghi."""
            m = self._meta()
            for k in CO_NGUOI[g]:
                m["gate_params"].setdefault(g, {}).pop(k, None)
            self._ghi_meta(m)

        def _ky(self, g: str, artifact: str, vai: str, ref: str, *them: str) -> Dict[str, Any]:
            if g in ("G4", "G5", "G9", "G10"):
                if vai != "PI":
                    return {"ma": None}  # chữ ký thống kê viên, quản lý dữ liệu: hệ không đòi
                if g == "G4":
                    self._bo_co(g)
                self.nut(g)
                if not self.ghi[-1]["sau"].startswith("PASS"):
                    self.dung = f"{g}: nút không ký được"
                    return {"ma": 1}
                import gia_lap_van_ban_tac_tu as VB
                VB.noi_so_trang_thai(self.out, self.study, g, self.hom_nay.isoformat(), f"{artifact}, chủ nhiệm xác thực qua nút")
                return {"ma": 0}
            self.nut(g)  # G2, G8: nút phải nói đang chờ ai, rồi người có thẩm quyền ký bằng đường của họ
            if g != "G2":
                return super()._ky(g, artifact, vai, ref, *them)
            type(self).phieu = {**self.goi_nut("--bam-ban-do", "G2_phieu", dien_g2(list(them), ref)), "sau": self.cham(g)}
            print(f"\nG2, phiếu trên bản đồ: {self.phieu['sau']}; mã {self.phieu.get('ma')}", flush=True)
            if self.phieu.get("ma"):
                self.dung = "G2: phiếu trên bản đồ không ghi được"
                return {"ma": 1}
            import gia_lap_van_ban_tac_tu as VB
            VB.noi_so_trang_thai(self.out, self.study, g, self.hom_nay.isoformat(), f"{artifact}, quyết định của Hội đồng nhập bằng phiếu trên bản đồ")
            return {"ma": 0}

        def g7(self) -> None:
            super().g7()
            self._bo_co("G7")
            self.nut("G7")
    return Nut


def _san(monkeypatch: Any) -> Any:
    tam, yk = Path(os.environ["THU_NUT_TAM"]), Path(os.environ["THU_NUT_YK"])
    sys.path.insert(0, str(yk / "tools"))
    import gia_lap_tron_vong as TV
    from tests import canh_bi_mat_that as CBM
    if not (tam / "khoa-gia").exists():
        CBM.tao_khoa_gia(tam / "khoa-gia")
    monkeypatch.setenv("EBM_GATE_KEY_PATH", str(tam / "khoa-gia" / CBM.TEN_KHOA_GIA))
    return tam, yk, TV


def test_chot_de_tai_moi(monkeypatch: Any, tmp_path: Path, tmp_path_factory: Any) -> None:
    """Đề tài mới của bộ kiểm repo y khoa: agent đã soạn đề xuất và phiếu; chủ nhiệm trả lời trên bản đồ, công cụ chốt thật hỏi, kiểm và ghi."""
    tam, yk, TV = _san(monkeypatch)
    from tests import test_de_xuat_g0_g1_20261222 as T
    nen = T.nen.__wrapped__(tmp_path_factory) if hasattr(T.nen, "__wrapped__") else T.nen.__pytest_wrapped__.obj(tmp_path_factory)
    repo = TV.dung_ban_sao_tron_vong(yk, tam / "chot")
    shutil.copytree(nen / "exports" / T.MA, repo / "exports" / T.MA)
    T._phieu(repo)
    kq = goi_nut(repo, T.MA, dict(os.environ), tam, "--bam-ban-do", "chot")
    assert kq["ma"] == 0 and kq["buoc"] == ["san_sang", "kiem", "hoi", "ghi", "xong"] and len(kq["hoi"]) == 1 and not kq["chu_may"], kq
    assert "gõ DONG-Y" in kq["hoi"][0] and len(kq["hoi"][0]) <= 1500 and "Công cụ không dùng tới" not in kq["hoi"][0], kq["hoi"]
    assert T.DX.cong_can_chot(T.MA, repo) == [] and (repo / "exports" / T.MA / T.DX.BIEN_NHAN).is_file(), "G0 và G1 đã chốt bằng bộ chấm thật"


def test_nut_tron_vong(monkeypatch: Any) -> None:
    tam, yk, TV = _san(monkeypatch)
    tv = lop_nut(TV, tam)(os.environ["THU_NUT_KICH_BAN"], TV.dung_ban_sao_tron_vong(yk, tam))
    bc = tv.chay_tron_vong()
    (tam / "ket_qua.json").write_text(json.dumps({"bam": tv.ghi, "dung": bc["dung"]}, ensure_ascii=False, indent=1), encoding="utf-8")
    assert not bc["dung"], bc["dung"]
    p = tv.phieu
    assert p["ma"] == 0 and p["buoc"] == ["san_sang", "kiem", "hoi", "ghi", "ghi", "xong"] and len(p["hoi"]) == 1 and "gõ KY THAT" in p["hoi"][0] and p["khoa"] == 1, p
    assert p["sau"].startswith(("PASS", "APPROVED")) and "Công cụ không dùng tới" not in p["hoi"][0] and not p["chu_may"], p
    assert [x["cong"] for x in tv.ghi] == ["G2", "G4", "G5", "G7", "G8", "G9", "G10"]
    for x in tv.ghi:
        assert not x.get("chu_may"), (x["cong"], x["chu_may"])
        if x["cong"] in KY:
            assert x["sau"].startswith("PASS") and len(x["hoi"]) == 1 and x["khoa"] == 1, x
            assert (x["buoc"][:3] == ["san_sang", "hoi", "kiem"] and x["buoc"][-1] == "xong") is (x["cong"] in TREN_BAN_DO), x["buoc"]
        else:
            assert x["ma"] == 1 and not x["hoi"] and any(x["cong"] in t for t in x["thay"]), x
    kq = tv.goi_nut("--thu-hoi", "thu_hoi")
    assert kq == {"ma": 0, "truoc": ["G4", "G10"], "sau": [], "them": [["G4", "REJECTED", "PI"], ["G10", "REJECTED", "PI"]]}, kq


def main(argv: Any = None) -> int:
    ap = argparse.ArgumentParser(description="Thử nút «Xác thực thông qua» trên một đề tài giả lập, bằng công cụ thật.")
    ap.add_argument("--yk", type=Path, help="repo y khoa; mặc định là repo cạnh kho này")
    ap.add_argument("--kich-ban", default="cat_ngang_mo_ta", help="mã kịch bản của bộ giả lập trọn vòng (repo y khoa)")
    ap.add_argument("--chi-chot", action="store_true", help="chỉ thử lần chốt đầu của đề tài mới, vài phút")
    ap.add_argument("--giu", action="store_true", help="giữ thư mục tạm để đọc lại màn hình từng lần bấm")
    ap.add_argument("--bam", nargs=2, metavar=("REPO", "DE_TAI"), help=argparse.SUPPRESS)
    ap.add_argument("--bam-ban-do", nargs=2, metavar=("REPO", "DE_TAI"), help=argparse.SUPPRESS)
    ap.add_argument("--thu-hoi", nargs=2, metavar=("REPO", "DE_TAI"), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.thu_hoi:
        return dong_phe_duyet_cu(Path(a.thu_hoi[0]), a.thu_hoi[1])
    if a.bam or a.bam_ban_do:
        yk_, study = a.bam or a.bam_ban_do
        return bam(Path(yk_), study, bool(a.bam_ban_do))
    yk = (a.yk or K.tim_yk()).expanduser().resolve()
    tam, mau = Path(tempfile.mkdtemp(prefix="thu-nut-")), yk / "tests" / "fixtures"
    env = {**os.environ, "PYTHONUTF8": "1", "THU_NUT_TAM": str(tam), "THU_NUT_YK": str(yk), "THU_NUT_KICH_BAN": a.kich_ban,
           "EBM_SPSS_PYTHON": str(tam / "khong-co-spss"),
           "GIA_LAP_A12_CHI_KHO": "1", "GIA_LAP_NEN_G0_DIR": str(mau / "gia_lap_nen_g0"), "GIA_LAP_A12_KHO": str(mau / "gia_lap_a12" / "a12_theo_pmid.json")}
    ma = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-s", "-p", "no:cacheprovider", "--noconftest", "-p", "tests.conftest",
                         f"--rootdir={yk}", str(Path(__file__).resolve()), *(["-k", "chot_de_tai_moi"] if a.chi_chot else [])], cwd=yk, env=env).returncode  # chỉ dùng lưới canh của repo y khoa
    if ma or a.giu:
        print(f"{'Hỏng. ' if ma else ''}Màn hình từng lần bấm và hồ sơ giả còn ở {tam}")
    else:
        shutil.rmtree(tam, ignore_errors=True)
    return ma


if __name__ == "__main__":
    raise SystemExit(main())
