"""Cảm biến «bình duyệt độc lập trước mốc nộp/khoá» của `tu_de_xuat_viec.py` — 14/11/2026, viết lại 16/12/2026.

Bài học 29/10/2026: một agent `binh-duyet` tìm 4 lỗi 🔴 + 10 🟠 trong gói nộp Hội đồng của C1a mà mọi cổng máy đều cho
qua; bác sĩ duyệt cố định bước bình duyệt độc lập trước mốc nộp/khoá. Từ 16/12/2026 cảm biến phán CHỈ theo VÂN TAY sha256
bản bình duyệt ghi là đã đọc (gắn với tên tệp gói, hoặc trùng băm hiện hành/manifest G10) — không theo ngày, không theo
mtime, không theo G10_QUALITY_REPORT.json (tệp bị git bỏ qua ⇒ lệch checkpoint đã commit: C1a ⚪ suốt 03–16/12/2026).
Ngoại tuyến, chỉ dùng thư mục tạm — không đọc exports/ thật.
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import os
import unicodedata
from pathlib import Path

import pytest

_TEP = Path(__file__).resolve().parent / "tu_de_xuat_viec.py"
_sp = importlib.util.spec_from_file_location("tu_de_xuat_viec_binh_duyet", _TEP)
M = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(M)

MA = "de-tai-that-X1"
G10_LUC = "2026-10-28T19:19:08.041909"  # mốc lắp G10 thật của C1a (G10_checkpoint.generated_at, giờ máy VN không múi)
CHAM_LUC = "2026-10-28T13:51:46.967735+00:00"  # lượt chấm G10 thật của C1a (G10_QUALITY_REPORT.generated_at = 20:51 giờ VN)
NOI_DUNG_NOP = "# Đề cương nộp Hội đồng\nN = 1.000\n"
NOI_DUNG_TN = "# Đề cương thống nhất\n18 mục\n"


@pytest.fixture(autouse=True)
def _reset():
    M._GIAC_QUAN_CHET.clear()
    M._SO_GIAC_QUAN["chay"] = 0
    yield
    M._GIAC_QUAN_CHET.clear()


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _goi(files: dict) -> str:
    """package_sha256 đúng thuật toán `g10_quality_gate._manifest`."""
    return hashlib.sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def _ghi_bao_cao(d: Path, goi: str, cham: str) -> None:
    (d / "G10_QUALITY_REPORT.json").write_text(
        json.dumps({"kind": "g10_quality_report", "generated_at": cham, "package_sha256": goi}),
        encoding="utf-8", newline="\n")


def _cham_lai(d: Path, cham: str) -> None:
    """Mô phỏng `g10_quality_gate.py` (ghi, G10 CHƯA ký): băm lại gói hiện hành vào release_manifest, GIỮ NGUYÊN
    generated_at (PF.ghi_checkpoint_giu_moc_sinh) và ghi G10_QUALITY_REPORT.json mang package_sha256 mới."""
    tep_ck = d / "G10_checkpoint.json"
    ck = json.loads(tep_ck.read_text(encoding="utf-8"))
    files = {k: {"path": v["path"], "sha256": hashlib.sha256((d / v["path"]).read_bytes()).hexdigest()}
             for k, v in ck["release_manifest"]["files"].items()}
    ck["release_manifest"] = {"algorithm": "SHA-256", "files": files, "package_sha256": _goi(files)}
    tep_ck.write_text(json.dumps(ck), encoding="utf-8", newline="\n")
    _ghi_bao_cao(d, _goi(files), cham)


def _de_tai(exports: Path, ma: str = MA, *, g10: str | None = G10_LUC, meta: dict | str | None = None,
            nop: str | None = NOI_DUNG_NOP, tn: str | None = NOI_DUNG_TN, sua_sau_g10: bool = False,
            trong_manifest: bool = True, cham: str | None = CHAM_LUC) -> Path:
    """Dựng một thư mục đề tài: tệp gói + G10_checkpoint.json mang manifest băm ĐÚNG nội dung lúc lắp + (mặc định)
    G10_QUALITY_REPORT.json của lượt chấm ghi manifest đó — đúng dòng chảy thật (bộ lắp gọi bộ chấm ngay sau khi lắp)."""
    d = exports / ma
    d.mkdir(parents=True)
    meta_txt = meta if isinstance(meta, str) else json.dumps(meta or {"topic": "x"}, ensure_ascii=False)
    (d / "study_meta.json").write_text(meta_txt, encoding="utf-8", newline="\n")
    tep = {}
    if nop is not None:
        tep["irb_protocol_md"] = (f"DE_CUONG_NOP_HOI_DONG_{ma}.md", nop)
    if tn is not None:
        tep["final_protocol_md"] = (f"DE_CUONG_THONG_NHAT_{ma}.md", tn)
    for ten, nd in tep.values():
        (d / ten).write_text(nd + ("\nSửa sau khi lắp G10.\n" if sua_sau_g10 else ""), encoding="utf-8", newline="\n")
    if g10 is not None:
        files = {k: {"path": ten, "sha256": _sha(nd)} for k, (ten, nd) in tep.items()} if trong_manifest else {}
        ck = {"gate": "G10", "study": ma, "generated_at": g10,
              "release_manifest": {"algorithm": "SHA-256", "files": files, "package_sha256": _goi(files)}}
        (d / "G10_checkpoint.json").write_text(json.dumps(ck), encoding="utf-8", newline="\n")
        if cham is not None:
            _ghi_bao_cao(d, _goi(files), cham)
    return d


def _gate_contract(goc: Path, noi_dung: str) -> Path:
    """`<goc>/tools/gate_contract.py` giả — đúng chỗ mặc định cảm biến tìm (`<exports>/../tools/gate_contract.py`)."""
    p = goc / "tools" / "gate_contract.py"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(noi_dung, encoding="utf-8", newline="\n")
    return p


def _denylist(*ten: str) -> str:
    """Khuôn giống gate_contract thật: chú thích, AnnAssign `frozenset({...})`, hàm phía sau."""
    dong = "".join(f"    {t!r},\n    # chú thích giữa các mục\n" for t in ten)
    return ("import unicodedata\n\n# Danh sách đề tài THẬT\nREAL_STUDY_DENYLIST: frozenset = frozenset({\n" + dong
            + "})\n\n\ndef is_real_study_denylisted(study):\n    return False\n")


def _van_tay(d: Path, *, bo: tuple[str, ...] = (), cu: dict[str, str] | None = None) -> str:
    """Khối vân tay đúng khuôn `--van-tay-goi` cho gói HIỆN HÀNH của `d` (bỏ tệp trong `bo`; `cu` thay băm theo tên)."""
    bam = dict(M.van_tay_goi(d), **(cu or {}))
    return "".join(f"sha256 {h}  {t}\n" for t, h in bam.items() if t not in bo)


def _binh_duyet(d: Path, ngay: str | None = "20261029", noi_dung: str = "> Bình duyệt độc lập.\n# Báo cáo\n",
                ten: str | None = None) -> Path:
    if ten is None:
        ten = f"PHAN_BIEN_DE_CUONG_NOP_{ngay}_{d.name}.md" if ngay else f"PHAN_BIEN_DE_CUONG_NOP_{d.name}.md"
    p = d / ten
    p.write_text(noi_dung, encoding="utf-8", newline="\n")
    return p


# ── chưa tới G10 / không phải đề tài thật ⇒ không báo ──────────────────────────────────────────────────────────────────

def test_chua_lap_g10_khong_bao_khong_chet(tmp_path):
    _de_tai(tmp_path, g10=None)
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path) == []
    assert M._GIAC_QUAN_CHET == [] and M._SO_GIAC_QUAN["chay"] == 1


def test_de_tai_synthetic_test_ngoai_danh_sach_that_bo_qua(tmp_path):
    _gate_contract(tmp_path, _denylist("hai-long-benh-nhan-C1a-BVQY175", "KKB-HAI-LONG-2026"))
    _de_tai(tmp_path / "exports", meta={"study_kind": "synthetic_test"})
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path / "exports") == [] and M._GIAC_QUAN_CHET == []


def test_thu_muc_he_thong_va_thu_muc_khong_study_meta_bo_qua(tmp_path):
    _de_tai(tmp_path, ma="phase_2b")              # thư mục hệ thống dù có study_meta + G10
    (tmp_path / "chatgpt_project").mkdir()
    (tmp_path / "rac").mkdir()                    # không study_meta ⇒ không phải đề tài
    (tmp_path / "rac" / "G10_checkpoint.json").write_text("{}", encoding="utf-8", newline="\n")
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path) == [] and M._GIAC_QUAN_CHET == []


def test_vang_exports_la_giac_quan_chet(tmp_path):
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path / "khong-co") == []
    assert len(M._GIAC_QUAN_CHET) == 1 and "exports" in M._GIAC_QUAN_CHET[0]


# ── đã lắp G10 ─────────────────────────────────────────────────────────────────────────────────────────────────────────

NOP = f"DE_CUONG_NOP_HOI_DONG_{MA}.md"
TN = f"DE_CUONG_THONG_NHAT_{MA}.md"


def _sua(d: Path, ten: str, them: str = "\nSửa sau bình duyệt.\n") -> None:
    p = d / ten
    p.write_text(p.read_text(encoding="utf-8") + them, encoding="utf-8", newline="\n")


def test_lap_g10_chua_co_binh_duyet_nao_bao_chuong(tmp_path):
    _de_tai(tmp_path)
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and kq[0][0] == 1
    assert f"Đề tài {MA}" in kq[0][1] and "CHƯA có bản bình duyệt độc lập" in kq[0][1]
    # 16/12/2026 — bác sĩ: bình duyệt độc lập «dùng API Claude» ⇒ lời nhắc trỏ chế độ --de-cuong, nói rõ có chi phí
    assert "phan_bien_doc_lap_api.py --de-cuong" in kq[0][1] and "chi khi bác sĩ duyệt" in kq[0][1]
    assert "lắp 28/10/2026" in kq[0][1]
    assert f"phan_bien_doc_lap_api.py --study {MA} --de-cuong" in kq[0][2] and "--goi-api" in kq[0][2]
    assert f"--van-tay-goi {MA}" in kq[0][2] and "binh-duyet" in kq[0][2]   # tệp gói khác vẫn có đường agent


def test_ban_binh_duyet_ghi_du_van_tay_goi_hien_hanh_la_da_phu(tmp_path):
    d = _de_tai(tmp_path, sua_sau_g10=True)   # gói lệch manifest G10 — vẫn phủ: bình duyệt đọc ĐÚNG nội dung hiện hành
    _binh_duyet(d, "20261020", noi_dung="# Báo cáo\n" + _van_tay(d))
    assert M.xet_binh_duyet_de_tai(d) == ("ok", "")
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path) == [] and M._GIAC_QUAN_CHET == []


# ── ca THẬT C1a 16/12/2026 — nguyên nhân giác quan chết ──────────────────────────────────────────────────────────────────

def test_ca_that_c1a_binh_duyet_co_van_tay_goi_sua_sau_la_da_cu_khong_phai_chet(tmp_path):
    # G10 lắp 03/12 (manifest NOP=h_cu); bình duyệt 04/12 ghi «sha256 <h>  <tên>» của gói đã đọc; NOP sửa 14/12 (CAPA
    # 20261214-01). G10_QUALITY_REPORT.json (git bỏ qua) còn của lượt 22/11 với gói KHÁC ⇒ bản cũ ra ⚪ «không ràng buộc
    # được». Đúng: so vân tay ⇒ 🟠 bình duyệt ĐÃ CŨ, nói rõ gói đã đọc là gói G10 nào.
    d = _de_tai(tmp_path, g10="2026-12-03T19:31:30.016484", cham="2026-11-22T09:14:40+00:00")
    _ghi_bao_cao(d, "b" * 64, "2026-11-22T09:14:40+00:00")
    doc = _van_tay(d)
    h_cu = M.van_tay_goi(d)[NOP]
    _binh_duyet(d, "20261204", noi_dung="> Bình duyệt độc lập.\n\nNgày bình duyệt: 04/12/2026\n" + doc)
    _sua(d, NOP)
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert M._GIAC_QUAN_CHET == [] and len(kq) == 1 and kq[0][0] == 1
    dong = kq[0][1]
    assert "bình duyệt độc lập ĐÃ CŨ" in dong and "bản 04/12/2026" in dong
    assert f"đã đọc {h_cu[:12]}…, nay {M.van_tay_goi(d)[NOP][:12]}…" in dong
    assert "DE_CUONG_NOP_HOI_DONG:" in dong and "DE_CUONG_THONG_NHAT:" not in dong      # TN còn nguyên ⇒ không bị kể
    goi = json.loads((d / "G10_checkpoint.json").read_text(encoding="utf-8"))["release_manifest"]["package_sha256"]
    assert f"gói đã đọc = gói G10 {goi[:12]}…" in dong and "lệch manifest G10 (DE_CUONG_NOP_HOI_DONG)" in dong


@pytest.mark.parametrize("ngay", ["20261020", "20261028", "20261029", "20261231"])
def test_binh_duyet_khong_van_tay_la_chua_rang_buoc_khong_bao_gio_ok(tmp_path, ngay):
    # Ngày bình duyệt trước/cùng/sau ngày lắp G10, báo cáo chấm ràng buộc đúng manifest: KHÔNG ngày nào thay được vân tay.
    d = _de_tai(tmp_path)
    _binh_duyet(d, ngay)
    assert M.xet_binh_duyet_de_tai(d)[0] == "chua_rang_buoc"
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert M._GIAC_QUAN_CHET == [] and len(kq) == 1 and kq[0][0] == 2
    assert "KHÔNG ràng buộc được với gói hiện hành" in kq[0][1] and "không ghi vân tay" in kq[0][1]
    assert "DE_CUONG_NOP_HOI_DONG, DE_CUONG_THONG_NHAT" in kq[0][1]
    assert f"bản {ngay[6:]}/{ngay[4:6]}/{ngay[:4]}" in kq[0][1]


def test_van_tay_dung_ten_ma_bam_cu_la_da_cu_du_ngay_moi(tmp_path):
    d = _de_tai(tmp_path)
    doc = _van_tay(d)
    _sua(d, TN)
    _binh_duyet(d, "20261231", noi_dung="# Báo cáo\n" + doc)       # ngày «mới hơn» mọi mốc — không cứu được
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and kq[0][0] == 1 and "ĐÃ CŨ" in kq[0][1] and "DE_CUONG_THONG_NHAT:" in kq[0][1]


def test_mot_tep_co_van_tay_tep_kia_khong_la_chua_rang_buoc_dung_tep(tmp_path):
    d = _de_tai(tmp_path)
    _binh_duyet(d, "20261029", noi_dung="# Báo cáo\n" + _van_tay(d, bo=(TN,)))
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and kq[0][0] == 2
    assert "sha256 của DE_CUONG_THONG_NHAT —" in kq[0][1] and "DE_CUONG_NOP_HOI_DONG" not in kq[0][1]


def test_mot_tep_cu_mot_tep_chua_rang_buoc_bao_ca_hai(tmp_path):
    d = _de_tai(tmp_path)
    doc = _van_tay(d, bo=(TN,))
    _sua(d, NOP)
    _binh_duyet(d, "20261029", noi_dung="# Báo cáo\n" + doc)
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and kq[0][0] == 1
    assert "DE_CUONG_NOP_HOI_DONG:" in kq[0][1] and "chưa ràng buộc: DE_CUONG_THONG_NHAT" in kq[0][1]


def test_hex_tro_trung_manifest_g10_gan_voi_tep_va_la_da_cu(tmp_path):
    # Bản cũ chỉ dán băm trơ (không tên tệp). Băm trùng băm của tệp trong manifest G10 ⇒ biết bình duyệt đọc gói G10 đó.
    d = _de_tai(tmp_path, sua_sau_g10=True)
    cu = "".join(f"sha256 {_sha(nd)}\n" for nd in (NOI_DUNG_NOP, NOI_DUNG_TN))   # băm LÚC LẮP, gói nay đã sửa
    _binh_duyet(d, "20261020", noi_dung="# Báo cáo\n" + cu)
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and kq[0][0] == 1 and "ĐÃ CŨ" in kq[0][1] and "gói đã đọc = gói G10" in kq[0][1]


def test_hex_tro_trung_bam_hien_hanh_la_da_phu(tmp_path):
    d = _de_tai(tmp_path)
    _binh_duyet(d, "20261020", noi_dung="# Báo cáo\n" + "".join(f"`{h}`\n" for h in M.van_tay_goi(d).values()))
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path) == [] and M._GIAC_QUAN_CHET == []


def test_hex_tro_khong_trung_gi_khong_gan_duoc(tmp_path):
    d = _de_tai(tmp_path)
    _binh_duyet(d, "20261029", noi_dung="# Báo cáo\npackage_sha256 " + "c" * 64 + "\n")
    assert M.xet_binh_duyet_de_tai(d)[0] == "chua_rang_buoc"


def test_dong_mang_hai_ten_tep_khong_gan(tmp_path):
    # Một dòng nêu cả hai tệp + một băm lạ ⇒ không biết băm của tệp nào ⇒ không gắn (không đoán).
    d = _de_tai(tmp_path)
    _binh_duyet(d, "20261029", noi_dung=f"# Báo cáo\n{NOP} và {TN}: sha256 {'d' * 64}\n")
    assert M.xet_binh_duyet_de_tai(d)[0] == "chua_rang_buoc"


def test_van_tay_ban_docx_khong_gan_cho_ban_md(tmp_path):
    d = _de_tai(tmp_path)
    docx = "".join(f"sha256 {'e' * 64}  {t.removesuffix('.md')}.docx\n" for t in (NOP, TN))
    _binh_duyet(d, "20261029", noi_dung="# Báo cáo\n" + docx)
    assert M.xet_binh_duyet_de_tai(d)[0] == "chua_rang_buoc"


def test_bang_markdown_gan_van_tay(tmp_path):
    d = _de_tai(tmp_path)
    bang = "| Tệp | sha256 |\n|---|---|\n" + "".join(f"| `{t}` | `{h}` |\n" for t, h in M.van_tay_goi(d).items())
    _binh_duyet(d, "20261029", noi_dung="# Báo cáo\n" + bang)
    assert M.xet_binh_duyet_de_tai(d) == ("ok", "")


def test_ban_cu_doc_dung_goi_hien_hanh_van_phu_du_ban_moi_doc_goi_khac(tmp_path):
    # Bản 20/10 đọc đúng gói hiện hành; bản 30/10 đọc một gói đã sửa rồi gói được hoàn về ⇒ nội dung hiện hành ĐÃ được bình
    # duyệt (bản 20/10) ⇒ phủ.
    d = _de_tai(tmp_path)
    _binh_duyet(d, "20261020", noi_dung="# Báo cáo\n" + _van_tay(d))
    _binh_duyet(d, "20261030", noi_dung="# Báo cáo\n" + _van_tay(d, cu={NOP: "f" * 64}),
                ten=f"PHAN_BIEN_DE_CUONG_20261030_{MA}.md")
    assert M.xet_binh_duyet_de_tai(d) == ("ok", "")


def test_lay_ban_moi_nhat_co_van_tay_de_bao(tmp_path):
    d = _de_tai(tmp_path)
    doc = _van_tay(d)
    _sua(d, NOP)
    _binh_duyet(d, "20261020", noi_dung="# Báo cáo\n" + doc)
    _binh_duyet(d, "20261030", noi_dung="# Báo cáo\n" + doc, ten=f"PHAN_BIEN_DE_CUONG_20261030_{MA}.md")
    _binh_duyet(d, "20261105", ten=f"PHAN_BIEN_DE_CUONG_KHONG_VAN_TAY_20261105_{MA}.md")   # mới hơn nhưng không vân tay
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and "bản 30/10/2026 đã đọc" in kq[0][1] and "20/10/2026" not in kq[0][1]


# ── bản nhận xét G8 (người phản biện thật / lượt Claude API có nguồn gốc) ──────────────────────────────────────────────

def _nguon_goc_g8(d: Path, tep: str, sha: str) -> None:
    (d / f"G8_PEER_REVIEW_PROVENANCE_{d.name}.json").write_text(
        json.dumps({"schema": "x", "ban_thao": {"tep": tep, "sha256": sha, "so_dong": 3}}), encoding="utf-8", newline="\n")


def test_nguon_goc_g8_gan_van_tay_ban_thao_da_doc(tmp_path):
    d = _de_tai(tmp_path)
    _binh_duyet(d, ten=f"G8_PEER_REVIEW_REPORT_{MA}.md", noi_dung="# Báo cáo phản biện\n" + _van_tay(d, bo=(NOP,)))
    _nguon_goc_g8(d, NOP, M.van_tay_goi(d)[NOP])
    assert M.xet_binh_duyet_de_tai(d) == ("ok", "")
    _nguon_goc_g8(d, NOP, "a" * 64)                                 # nguồn gốc ghi băm khác ⇒ bản G8 đọc gói cũ
    assert M.xet_binh_duyet_de_tai(d)[0] == "viec"


@pytest.mark.parametrize("ng", ["{hỏng", json.dumps({"ban_thao": {"tep": "", "sha256": "a" * 64}}), json.dumps([1])])
def test_nguon_goc_g8_hong_khong_gan_va_khong_vo(tmp_path, ng):
    d = _de_tai(tmp_path)
    _binh_duyet(d, ten=f"G8_PEER_REVIEW_REPORT_{MA}.md", noi_dung="# Báo cáo phản biện\n")
    (d / f"G8_PEER_REVIEW_PROVENANCE_{MA}.json").write_text(ng, encoding="utf-8", newline="\n")
    assert M.xet_binh_duyet_de_tai(d)[0] == "chua_rang_buoc"


def test_nguon_goc_g8_khong_gan_cho_ban_phan_bien_khac(tmp_path):
    d = _de_tai(tmp_path)
    _binh_duyet(d, "20261029")
    _nguon_goc_g8(d, NOP, M.van_tay_goi(d)[NOP])           # chỉ thuộc G8_PEER_REVIEW_REPORT — tệp này không có
    assert M.xet_binh_duyet_de_tai(d)[0] == "chua_rang_buoc"


# ── ngày chỉ để HIỂN THỊ: từ tên/phần đầu nội dung, không mtime, không bao giờ quyết định phán quyết ──────────────────────

def test_mtime_khong_anh_huong_phan_quyet(tmp_path):
    d = _de_tai(tmp_path)
    p = _binh_duyet(d, "20261029", noi_dung="# Báo cáo\n" + _van_tay(d))
    os.utime(p, (0, 0))                                        # mtime 1970 — OneDrive trôi
    os.utime(d / "G10_checkpoint.json", (4_000_000_000, 4_000_000_000))
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path) == [] and M._GIAC_QUAN_CHET == []


def test_ngay_trong_dong_dau_khi_ten_khong_mang_ngay(tmp_path):
    d = _de_tai(tmp_path)
    _binh_duyet(d, None, noi_dung="> Bình duyệt độc lập ngày 25/10/2026 do một agent.\n# Báo cáo\n")
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and "bản 25/10/2026" in kq[0][1]


def test_ngay_o_than_bai_sau_1500_ky_tu_khong_phai_ngay_binh_duyet(tmp_path):
    d = _de_tai(tmp_path)
    noi_dung = ("> Báo cáo bình duyệt độc lập (không ghi ngày ở đầu).\n# Báo cáo\n" + "Nhận xét chi tiết.\n" * 120
                + "Theo phản biện vòng trước ngày 30/10/2026, mục 4 đã sửa.\nNgày: 30/10/2026\n")
    assert len(noi_dung) > 1600 and "30/10/2026" not in noi_dung[:1500]   # tự kiểm fixture
    _binh_duyet(d, None, noi_dung=noi_dung)
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and "30/10/2026" not in kq[0][1] and f"PHAN_BIEN_DE_CUONG_NOP_{MA}.md" in kq[0][1]


def test_bao_cao_g8_co_dong_ngay_duoc_hien(tmp_path):
    d = _de_tai(tmp_path)
    _binh_duyet(d, ten=f"G8_PEER_REVIEW_REPORT_{MA}.md", noi_dung="# Báo cáo phản biện\n**Ngày:** 30/10/2026\n")
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and kq[0][0] == 2 and "bản 30/10/2026" in kq[0][1]


def test_phan_hoi_va_quyet_dinh_cua_tac_gia_khong_phai_ban_binh_duyet(tmp_path):
    d = _de_tai(tmp_path)
    _binh_duyet(d, ten="PHAN-HOI-BINH-DUYET_X1.md", noi_dung="Bình duyệt ngày 30/10/2026\n" + _van_tay(d))
    _binh_duyet(d, ten="QUYET-DINH-BINH-DUYET_X1.md", noi_dung="Bình duyệt ngày 30/10/2026\n" + _van_tay(d))
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and "CHƯA có bản bình duyệt độc lập" in kq[0][1]


# ── manifest G10: lúc VIẾT (có múi) chỉ để hiển thị; G10_QUALITY_REPORT không còn tham gia phán quyết ─────────────────────

def test_manifest_lam_moi_sau_binh_duyet_giu_generated_at_khong_bao_gio_ok(tmp_path):
    # Tái hiện của người duyệt PR #337: lắp 28/10, bình duyệt 29/10, SỬA gói 31/10 rồi chấm lại G10 ⇒ manifest khớp gói đã
    # sửa mà generated_at vẫn 28/10. Bình duyệt không vân tay ⇒ 🟡; có vân tay gói lúc đọc ⇒ 🟠 đã cũ. Không bao giờ «ok».
    d = _de_tai(tmp_path)
    doc = _van_tay(d)
    p = _binh_duyet(d, "20261029")
    _sua(d, NOP, "\nSửa 31/10 sau bình duyệt.\n")
    _cham_lai(d, "2026-10-31T03:00:00+00:00")
    ck = json.loads((d / "G10_checkpoint.json").read_text(encoding="utf-8"))
    assert ck["generated_at"] == G10_LUC                                        # tự kiểm: mốc lắp GIỮ NGUYÊN
    assert ck["release_manifest"]["files"]["irb_protocol_md"]["sha256"] == M.van_tay_goi(d)[NOP]   # và tệp KHỚP manifest
    assert M.xet_binh_duyet_de_tai(d)[0] == "chua_rang_buoc"
    p.write_text("# Báo cáo\n" + doc, encoding="utf-8", newline="\n")
    loai, dong = M.xet_binh_duyet_de_tai(d)
    assert loai == "viec" and "ĐÃ CŨ" in dong and "gói đã đọc = gói G10" not in dong   # manifest đã làm mới ⇒ không trùng


@pytest.mark.parametrize("hong", ["vang", "goi_lech", "gio_khong_mui", "json_hong"])
def test_bao_cao_chat_luong_g10_khong_tham_gia_phan_quyet(tmp_path, hong):
    d = _de_tai(tmp_path)
    doc = _van_tay(d)
    _binh_duyet(d, "20261029", noi_dung="# Báo cáo\n" + doc)
    bc = d / "G10_QUALITY_REPORT.json"
    if hong == "vang":
        bc.unlink()
    elif hong == "goi_lech":
        _ghi_bao_cao(d, "0" * 64, "2026-10-28T13:51:46+00:00")
    elif hong == "gio_khong_mui":
        _ghi_bao_cao(d, "1" * 64, "2026-10-28T13:51:46")
    else:
        bc.write_text("{hỏng", encoding="utf-8", newline="\n")
    assert M.xet_binh_duyet_de_tai(d) == ("ok", "")
    _sua(d, TN)
    assert M.xet_binh_duyet_de_tai(d)[0] == "viec" and M._GIAC_QUAN_CHET == []


def _ghi_luc_viet(d: Path, luc: str) -> None:
    tep = d / "G10_checkpoint.json"
    ck = json.loads(tep.read_text(encoding="utf-8"))
    ck["release_manifest_written_at"] = luc
    tep.write_text(json.dumps(ck), encoding="utf-8", newline="\n")


def test_luc_viet_manifest_co_mui_hien_theo_gio_vn(tmp_path):
    d = _de_tai(tmp_path)
    _ghi_luc_viet(d, "2026-12-03T12:31:30.016484+00:00")
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and "manifest viết 19:31 03/12/2026" in kq[0][1]


@pytest.mark.parametrize("luc", ["2026-12-03T12:31:30", "không-phải-giờ", ""])
def test_luc_viet_manifest_khong_mui_hoac_hong_lui_ve_ngay_lap(tmp_path, luc):
    d = _de_tai(tmp_path)
    _ghi_luc_viet(d, luc)
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and "lắp 28/10/2026" in kq[0][1] and "manifest viết" not in kq[0][1]


# ── hỏng / thiếu ⇒ ⚪ hoặc báo — không bao giờ «ổn» giả ─────────────────────────────────────────────────────────────────

def test_g10_thieu_generated_at_van_phan_quyet_theo_van_tay(tmp_path):
    d = _de_tai(tmp_path, g10="")
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and "chưa rõ mốc lắp" in kq[0][1]
    _binh_duyet(d, "20261029")
    assert M.xet_binh_duyet_de_tai(d)[0] == "chua_rang_buoc"
    _binh_duyet(d, "20261029", noi_dung="# Báo cáo\n" + _van_tay(d))
    assert M.xet_binh_duyet_de_tai(d) == ("ok", "")


def test_g10_hong_ma_chua_binh_duyet_van_bao_chuong(tmp_path):
    d = _de_tai(tmp_path)
    (d / "G10_checkpoint.json").write_text("{hỏng", encoding="utf-8", newline="\n")
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert len(kq) == 1 and "CHƯA có bản bình duyệt độc lập" in kq[0][1]


def test_study_meta_hong_khi_da_lap_g10_la_khong_do_duoc(tmp_path):
    _de_tai(tmp_path, meta="{hỏng")
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path) == []
    assert len(M._GIAC_QUAN_CHET) == 1 and "study_meta" in M._GIAC_QUAN_CHET[0]


def test_lap_g10_ma_khong_thay_tep_goi_la_khong_do_duoc(tmp_path):
    _de_tai(tmp_path, nop=None, tn=None)
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path) == []
    assert len(M._GIAC_QUAN_CHET) == 1 and "không thấy" in M._GIAC_QUAN_CHET[0]


def test_hai_de_tai_doc_lap_nhau(tmp_path):
    d1 = _de_tai(tmp_path, ma="de-tai-A")
    _binh_duyet(d1, "20261029", noi_dung="# Báo cáo\n" + _van_tay(d1))
    _de_tai(tmp_path, ma="de-tai-B")
    _de_tai(tmp_path, ma="de-tai-C", g10=None)
    d4 = _de_tai(tmp_path, ma="de-tai-D")
    _binh_duyet(d4, "20261029")
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path)
    assert [(x[0], x[1].split(":")[0]) for x in kq] == [(1, "Đề tài de-tai-B"), (2, "Đề tài de-tai-D")]
    assert M._GIAC_QUAN_CHET == []


# ── nối dây: main() thật sự GỌI cảm biến với exports của repo y khoa, nhãn 🛎 ────────────────────────────────────────────

def test_main_goi_cam_bien_voi_exports_y_khoa_va_nhan_chuong():
    cay = ast.parse(_TEP.read_text(encoding="utf-8"))
    main = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    vong = [n for n in ast.walk(main) if isinstance(n, ast.For) and isinstance(n.iter, ast.Call)
            and getattr(n.iter.func, "id", "") == "giac_quan_binh_duyet_doc_lap"]
    assert len(vong) == 1, "main() phải lặp trên kết quả giac_quan_binh_duyet_doc_lap(...)"
    assert "exports" in ast.unparse(vong[0].iter.args[0])
    assert "🛎" in ast.unparse(vong[0])


def test_van_tay_goi_cli(tmp_path, monkeypatch, capsys):
    d = _de_tai(tmp_path / "exports")
    monkeypatch.setattr(M, "_GOC_MEA", tmp_path)
    monkeypatch.setattr("sys.argv", ["tu_de_xuat_viec.py", "--van-tay-goi", MA])
    assert M.main() == 0
    ra = capsys.readouterr().out
    for ten, h in M.van_tay_goi(d).items():
        assert f"sha256 {h}  {ten}" in ra
    goi = json.loads((d / "G10_checkpoint.json").read_text(encoding="utf-8"))["release_manifest"]["package_sha256"]
    assert f"# manifest G10: package_sha256 {goi} (lắp 28/10/2026) — gói hiện hành khớp manifest" in ra
    # Dán NGUYÊN đầu ra vào bản bình duyệt ⇒ phủ (dòng chú thích mang băm gói không làm hỏng việc gắn).
    _binh_duyet(d, "20261029", noi_dung="# Báo cáo\n" + ra)
    assert M.xet_binh_duyet_de_tai(d) == ("ok", "")
    _sua(d, NOP)
    monkeypatch.setattr("sys.argv", ["tu_de_xuat_viec.py", "--van-tay-goi", MA])
    assert M.main() == 0
    assert "gói hiện hành LỆCH manifest ở " + NOP in capsys.readouterr().out
    monkeypatch.setattr("sys.argv", ["tu_de_xuat_viec.py", "--van-tay-goi", "../ngoai"])
    assert M.main() == 2


# ── đề tài thật theo HAI lớp của repo y khoa: study_kind + REAL_STUDY_DENYLIST ─────────────────────────────────────────

_MA_DAU = "khảo-sát-thật-Y2"


@pytest.mark.parametrize("ma,ten_trong_danh_sach", [
    (MA, f"  {MA.upper()}  "),                                  # khác hoa/thường + khoảng trắng
    (_MA_DAU, unicodedata.normalize("NFD", _MA_DAU)),           # cùng chữ, khác dạng tổ hợp Unicode
])
def test_synthetic_trong_danh_sach_that_van_do_nhu_de_tai_that(tmp_path, ma, ten_trong_danh_sach):
    # Lỗi chép study_meta giữa các đề tài: đề tài THẬT mang nhầm study_kind=synthetic_test ⇒ vẫn đo, kèm cảnh báo cờ.
    _gate_contract(tmp_path, _denylist("de-tai-khac", ten_trong_danh_sach))
    _de_tai(tmp_path / "exports", ma=unicodedata.normalize("NFC", ma), meta={"study_kind": "synthetic_test"})
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path / "exports")
    assert len(kq) == 1 and "CHƯA có bản bình duyệt độc lập" in kq[0][1]
    assert "REAL_STUDY_DENYLIST" in kq[0][1] and "cờ đặt nhầm" in kq[0][1]


def test_synthetic_trong_danh_sach_that_da_binh_duyet_van_hien_canh_bao(tmp_path):
    _gate_contract(tmp_path, _denylist(MA))
    d = _de_tai(tmp_path / "exports", meta={"study_kind": "synthetic_test"})
    p = _binh_duyet(d, "20261029")
    kq = M.giac_quan_binh_duyet_doc_lap(tmp_path / "exports")             # không vân tay ⇒ 🟡 kèm cảnh báo cờ
    assert len(kq) == 1 and kq[0][0] == 2 and "cờ đặt nhầm" in kq[0][1]
    p.write_text("# Báo cáo\n" + _van_tay(d), encoding="utf-8", newline="\n")
    M._GIAC_QUAN_CHET.clear()
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path / "exports") == []     # đã phủ ⇒ cờ nhầm hiện ở ⚪
    assert len(M._GIAC_QUAN_CHET) == 1 and "REAL_STUDY_DENYLIST" in M._GIAC_QUAN_CHET[0]


@pytest.mark.parametrize("gate_contract", [None, "def f(:\n", "X = 1\n", "REAL_STUDY_DENYLIST: frozenset = frozenset()\n"])
def test_synthetic_khi_khong_doc_duoc_danh_sach_that_la_khong_do_duoc(tmp_path, gate_contract):
    if gate_contract is not None:
        _gate_contract(tmp_path, gate_contract)
    _de_tai(tmp_path / "exports", meta={"study_kind": "synthetic_test"})
    assert M.giac_quan_binh_duyet_doc_lap(tmp_path / "exports") == []
    assert len(M._GIAC_QUAN_CHET) == 1 and "không đọc được REAL_STUDY_DENYLIST" in M._GIAC_QUAN_CHET[0]


def test_doc_danh_sach_that_tu_gate_contract_that_cua_repo_y_khoa():
    # Bộ đọc ast phải hiểu đúng khuôn tệp THẬT (AnnAssign + frozenset({...}) + chú thích). Vắng repo y khoa (Cloud/CI) ⇒ bỏ.
    tep = M._GOC_MEA / "tools" / "gate_contract.py"
    if not tep.is_file():
        pytest.skip("không có medical-ebm-automation/tools/gate_contract.py ở cây này")
    ds = M.doc_danh_sach_de_tai_that(tep)
    assert ds is not None and "hai-long-benh-nhan-c1a-bvqy175" in ds
