"""Chốt cho THỨ TỰ ĐỌC thư mục gốc của vault Obsidian (02/12/2026).

Bác sĩ: «Sắp xếp như vậy không khoa học». Obsidian xếp danh sách tệp theo TÊN, nên tên cũ (Bằng chứng, Chỉ mục, Chủ đề, Nghiên cứu)
ra theo vần a-b-c chứ không theo logic. Nay thư mục có tiền tố số (01 Chỉ mục · 02 Nghiên cứu · 03 Chủ đề · 04 Bằng chứng) và
vault sinh trước đó được đổi tên thư mục bằng MỘT lệnh `rename` mỗi thư mục.

Điều cần chốt (mỗi ý có ít nhất một test đỏ khi bị phá):
  • tên theo đúng thứ tự đọc; `Ghi chú của tôi` (của bác sĩ) KHÔNG đánh số và KHÔNG bị đụng;
  • đổi tên giữ nguyên tệp + mã băm, đổi khoá manifest theo (manifest trên đĩa PHẢI đổi — bẫy so sánh với bản đã đổi trong bộ nhớ);
  • chạy thử không đụng đĩa; có cả tên cũ lẫn mới ⇒ dừng; thư mục không do hệ sinh / liên kết tượng trưng ⇒ không đụng;
  • đã đổi tay (Obsidian) hay lượt trước chết giữa chừng ⇒ chỉ đổi khoá; tệp bác sĩ sửa tay vẫn được lưu `.bak`;
  • `--kiem` báo CŨ khi còn tên cũ; ghi chú/canvas của bác sĩ trỏ bằng đường dẫn cũ ⇒ chỉ CẢNH BÁO, không sửa hộ.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / "xuat_obsidian.py")
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


X = _nap("xuat_obsidian_tt_dut")
BAY_GIO = dt.datetime(2026, 12, 2, 12, 0, 0)

FAKE_CONG = "import sys\nsys.exit(0)\n"


def dash(cau_hoi: str, pmid: str) -> str:
    it = {"id": "X", "title": "Mục thử", "source": "Nguồn thử", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
          "population": "Người lớn", "gradeSource": "GRADE thử", "gradeLevel": "mod", "decision": "consider",
          "action": "Hành động thử", "references": ["Tài liệu thử"], "pmid": pmid}
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": cau_hoi, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": "2026-10-20"},
            "summary": {"conclusion": "Kết luận thử", "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": [it]}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


def tao_goc(tmp_path: Path) -> Path:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG, encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_A.html").write_text(dash("Câu hỏi A?", "111"), encoding="utf-8")
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").write_text(dash("Câu hỏi B?", "222"), encoding="utf-8")
    return goc


def cong_ok(duong, goc):
    return {"ma": 0, "loi": [], "ly_do": ""}


def args(vault, goc, **kw):
    a = X.lap_parser().parse_args(["--vault", str(vault), "--goc-du-lieu", str(goc)])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


@pytest.fixture(autouse=True)
def moi_truong(tmp_path, monkeypatch):
    monkeypatch.setenv("EBM_KHOA_DIR", str(tmp_path / "khoa"))
    monkeypatch.setattr(X, "THU_MUC_KHOA", tmp_path / "khoa")
    monkeypatch.setattr(X, "TEP_KHOA", tmp_path / "khoa" / "obsidian-ban-sao.khoa")
    monkeypatch.setattr(X, "nap_nguon_rut", lambda ids, goc, dung_rw=True: X.NguonRut())


def chay(vault, goc, **kw):
    kw.setdefault("ap_dung", True)
    kw.setdefault("im", True)
    return X.chay(args(vault, goc, **kw), BAY_GIO, cong_ok)


def doc_mf(vault: Path) -> dict:
    return json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))


def ghi_mf(vault: Path, mf: dict) -> None:
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def vault_moi(tmp_path: Path):
    """Một lượt ghi THẬT vào vault mới (tên thư mục đã theo thứ tự đọc). Thêm một tệp lớp «Nghiên cứu» giả có trong manifest."""
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert chay(vault, goc) == 0
    nc = vault / X.NC.THU_MUC / "de-tai-thu.md"
    van = "ghi chú đề tài giả\n"
    # Ghi bằng chính hàm ghi của công cụ (newline="\n"): `Path.write_text` trên Windows đổi \n → \r\n nên băm trên đĩa lệch băm
    # trong manifest ⇒ công cụ coi là «bác sĩ sửa tay» (CI windows-latest 02/12/2026 đỏ 3 test vì đúng lỗi này).
    X.ghi_nguyen_tu(nc, van)
    mf = doc_mf(vault)
    mf["tep"][X.NC.THU_MUC + "/de-tai-thu.md"] = X.sha16(van)
    ghi_mf(vault, mf)
    return goc, vault


def ve_kieu_cu(vault: Path, doi_khoa: bool = True) -> None:
    """Đưa vault về BỐ CỤC TRƯỚC 02/12/2026: thư mục tên cũ (+ khoá manifest tên cũ nếu `doi_khoa`)."""
    for cu, moi in X.THU_MUC_TEN_CU.items():
        if (vault / moi).is_dir():
            os.rename(vault / moi, vault / cu)
    if doi_khoa:
        mf = doc_mf(vault)
        tep = {}
        for rel, h in mf["tep"].items():
            for cu, moi in X.THU_MUC_TEN_CU.items():
                if rel.startswith(moi + "/"):
                    rel = cu + rel[len(moi):]
                    break
            tep[rel] = h
        mf["tep"] = tep
        ghi_mf(vault, mf)


def chup(vault: Path) -> dict:
    """tên tương đối → băm nội dung, mọi tệp trong vault (trừ manifest)."""
    return {p.relative_to(vault).as_posix(): X.sha16(p.read_bytes())
            for p in sorted(vault.rglob("*")) if p.is_file() and p.name != X.TEN_MANIFEST}


def so_sanh_mf(a: dict, b: dict) -> bool:
    return {k: v for k, v in a.items() if k != "tao_luc"} == {k: v for k, v in b.items() if k != "tao_luc"}


# ───────────────────────────── tên theo thứ tự đọc ─────────────────────────────
def test_ten_thu_muc_theo_dung_thu_tu_doc():
    ten = [X.THU_MUC_CHI_MUC, X.NC.THU_MUC, X.THU_MUC_CHU_DE, X.THU_MUC_BANG_CHUNG, X.THU_MUC_CUA_TOI]
    assert ten == sorted(ten), "tên không xếp theo thứ tự đọc khi Obsidian sắp theo tên: %s" % ten
    for i, t in enumerate(ten[:4], start=1):
        assert t.startswith("0%d " % i), t
    assert not re.match(r"^\d", X.THU_MUC_CUA_TOI), "«Ghi chú của tôi» là của bác sĩ — không đánh số"
    assert X.TEN_TRANG_DAU.startswith("00 ")
    assert X.VD is None or (X.VD.THU_MUC.startswith("00 ") and X.VD.THU_MUC < X.THU_MUC_CHI_MUC), "hồ sơ vấn đề đứng trước «01 Chỉ mục»"
    assert X.NC.THU_MUC_CHI_MUC == X.THU_MUC_CHI_MUC and X.NC.DUONG_CHI_MUC.startswith(X.THU_MUC_CHI_MUC + "/")
    assert set(X.THU_MUC_TEN_CU) == {"Chỉ mục", "Nghiên cứu", "Chủ đề", "Bằng chứng"}
    assert set(X.THU_MUC_TEN_CU.values()) == {X.THU_MUC_CHI_MUC, X.NC.THU_MUC, X.THU_MUC_CHU_DE, X.THU_MUC_BANG_CHUNG}


def test_vault_moi_chi_co_ten_theo_thu_tu_doc(tmp_path):
    goc, vault = vault_moi(tmp_path)
    con = sorted(p.name for p in vault.iterdir() if p.is_dir() and not p.name.startswith("."))
    # «00 Vấn đề lâm sàng» (05/12/2026): hồ sơ đọc theo vấn đề đứng ĐẦU danh sách thư mục
    assert con == sorted([X.THU_MUC_CHI_MUC, X.NC.THU_MUC, X.THU_MUC_CHU_DE, X.THU_MUC_BANG_CHUNG, X.THU_MUC_CUA_TOI]
                         + ([X.VD.THU_MUC] if X.VD is not None else [])
                         # thẻ khám nhanh đứng trước hồ sơ đầy đủ; mẫu ghi chú đứng sau mọi lớp chứng cứ (23/12/2026)
                         + ([X.TK.THU_MUC] if X.TK is not None else []) + ([X.TI.THU_MUC_MAU] if X.TI is not None else [])
                         # lý do khám đứng trước thẻ: người bệnh vào với triệu chứng, chưa có tên bệnh (23/12/2026)
                         + ([X.LK.THU_MUC] if X.LK is not None else []))
    assert None in (X.LK, X.TK, X.VD) or con[:3] == [X.LK.THU_MUC, X.TK.THU_MUC, X.VD.THU_MUC]
    for cu in X.THU_MUC_TEN_CU:
        assert not (vault / cu).exists(), "tên cũ %s còn lại" % cu
    assert all(k.split("/")[0] in con or "/" not in k for k in doc_mf(vault)["tep"])


def test_canvas_khoi_dau_tro_dung_ten_moi(tmp_path):
    goc, vault = vault_moi(tmp_path)
    cv = json.loads((vault / X.THU_MUC_CUA_TOI / "Bản đồ của tôi.canvas").read_text(encoding="utf-8"))
    for nut in cv["nodes"]:
        if nut["type"] == "file":
            assert (vault / nut["file"]).is_file(), "thẻ canvas trỏ vào tệp không có: %s" % nut["file"]


# ───────────────────────────── đổi tên vault cũ ─────────────────────────────
def test_doi_ten_vault_cu_giu_tep_ma_bam_va_doi_khoa_manifest_tren_dia(tmp_path, capsys):
    goc, vault = vault_moi(tmp_path)
    truoc, mf_truoc = chup(vault), doc_mf(vault)
    ve_kieu_cu(vault)
    assert (vault / "Bằng chứng").is_dir() and not (vault / X.THU_MUC_BANG_CHUNG).exists()
    assert chay(vault, goc, im=False) == 0
    out = capsys.readouterr().out
    assert "Đã đổi tên 4 thư mục" in out and "mới 0 · đổi 0" in out and "xoá 0" in out, out
    assert chup(vault) == truoc, "tệp/mã băm đổi sau khi đổi tên thư mục"
    mf = doc_mf(vault)
    assert so_sanh_mf(mf, mf_truoc), "manifest TRÊN ĐĨA chưa đổi khoá (so với bản bộ nhớ thay vì bản đĩa?)"
    assert not any(k.startswith(tuple(c + "/" for c in X.THU_MUC_TEN_CU)) for k in mf["tep"])


def test_moi_thu_muc_doi_bang_mot_lenh_rename_khong_chep_tung_tep(tmp_path, monkeypatch):
    goc, vault = vault_moi(tmp_path)
    ve_kieu_cu(vault)
    goi: list[tuple[str, str, bool]] = []
    that = os.rename

    def do(src, dst, *a, **k):
        goi.append((Path(src).name, Path(dst).name, Path(src).is_dir()))
        return that(src, dst, *a, **k)

    monkeypatch.setattr(X.os, "rename", do)
    assert chay(vault, goc) == 0
    assert sorted(g[0] for g in goi) == sorted(X.THU_MUC_TEN_CU) and all(g[2] for g in goi), goi
    assert sorted(g[1] for g in goi) == sorted(X.THU_MUC_TEN_CU.values())


def test_chay_thu_khong_dung_o_dia_va_noi_se_doi_ten(tmp_path, capsys):
    goc, vault = vault_moi(tmp_path)
    ve_kieu_cu(vault)
    truoc, mf_truoc = chup(vault), doc_mf(vault)
    assert chay(vault, goc, ap_dung=False, im=False) == 0
    out = capsys.readouterr().out
    assert "SẼ đổi tên 4 thư mục" in out and "CHƯA tính được" in out, out
    assert "· xoá " not in out and "· mới " not in out, "chạy thử in số mới/xoá đo trên đĩa CHƯA đổi tên — gây hiểu nhầm: " + out
    assert chup(vault) == truoc and doc_mf(vault) == mf_truoc
    assert (vault / "Bằng chứng").is_dir() and not (vault / X.THU_MUC_BANG_CHUNG).exists()


def test_co_ca_ten_cu_lan_ten_moi_thi_dung_khong_dung_gi(tmp_path, capsys):
    goc, vault = vault_moi(tmp_path)
    ve_kieu_cu(vault)
    (vault / X.THU_MUC_CHU_DE).mkdir()                      # tên mới cũng có mặt ⇒ không biết bên nào là thật
    (vault / X.THU_MUC_CHU_DE / "la.md").write_text("của ai đó\n", encoding="utf-8")
    truoc, mf_truoc = chup(vault), doc_mf(vault)
    assert chay(vault, goc, im=False) == 3
    err = capsys.readouterr().err
    assert "đã có cả «Chủ đề» lẫn «%s»" % X.THU_MUC_CHU_DE in err, err
    assert chup(vault) == truoc and doc_mf(vault) == mf_truoc


def test_thu_muc_trung_ten_nhung_khong_do_he_sinh_khong_bi_dung(tmp_path):
    goc, vault = vault_moi(tmp_path)                        # manifest chỉ có khoá TÊN MỚI
    la = vault / "Chủ đề"
    la.mkdir()
    (la / "ghi-chu-cua-nguoi-khac.md").write_text("không phải của hệ\n", encoding="utf-8")
    assert chay(vault, goc) == 0
    assert (la / "ghi-chu-cua-nguoi-khac.md").read_text(encoding="utf-8") == "không phải của hệ\n"


def test_lien_ket_tuong_trung_ten_cu_khong_bi_dung(tmp_path):
    goc, vault = vault_moi(tmp_path)
    ve_kieu_cu(vault)
    that = tmp_path / "noi-khac"
    os.rename(vault / "Chủ đề", that)
    try:
        os.symlink(that, vault / "Chủ đề", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("máy này không tạo được liên kết tượng trưng")
    assert chay(vault, goc) == 0
    assert (vault / "Chủ đề").is_symlink(), "đã đổi tên một LIÊN KẾT TƯỢNG TRƯNG"
    assert that.is_dir() and (that / "A.md").is_file(), "nội dung đích của liên kết bị quét/đụng"
    assert (vault / X.THU_MUC_CHU_DE / "A.md").is_file() and not (vault / X.THU_MUC_CHU_DE).is_symlink()
    assert not any(k.startswith("Chủ đề/") for k in doc_mf(vault)["tep"])


def test_da_doi_ten_bang_tay_thi_chi_doi_khoa_manifest(tmp_path):
    """Bác sĩ đổi tên bằng Obsidian, hoặc lượt trước chết SAU rename và TRƯỚC khi ghi manifest."""
    goc, vault = vault_moi(tmp_path)
    truoc, mf_truoc = chup(vault), doc_mf(vault)
    ve_kieu_cu(vault, doi_khoa=False)
    mf = doc_mf(vault)
    tep = {}
    for rel, h in mf["tep"].items():
        for cu, moi in X.THU_MUC_TEN_CU.items():
            if rel.startswith(moi + "/"):
                rel = cu + rel[len(moi):]
                break
        tep[rel] = h
    ghi_mf(vault, dict(mf, tep=tep))                        # manifest tên cũ…
    for cu, moi in X.THU_MUC_TEN_CU.items():
        os.rename(vault / cu, vault / moi)                  # …nhưng thư mục đã ở tên mới
    assert chay(vault, goc) == 0
    assert chup(vault) == truoc and so_sanh_mf(doc_mf(vault), mf_truoc)


def test_tep_sua_tay_van_duoc_nhan_ra_va_luu_bak_sau_doi_ten(tmp_path):
    goc, vault = vault_moi(tmp_path)
    ve_kieu_cu(vault)
    chu_de = sorted((vault / "Chủ đề").glob("*.md"))[0]
    chu_de.write_text(chu_de.read_text(encoding="utf-8") + "\nBÁC SĨ GHI THÊM\n", encoding="utf-8")
    assert chay(vault, goc) == 0
    sao = list((vault / X.THU_MUC_BAN_SUA_TAY).glob("*.bak"))
    assert sao and any("BÁC SĨ GHI THÊM" in p.read_text(encoding="utf-8") for p in sao), "mất bản sửa tay của bác sĩ"
    assert "bác sĩ ghi thêm" not in (vault / X.THU_MUC_CHU_DE / chu_de.name).read_text(encoding="utf-8").lower()


def test_lop_nghien_cuu_cung_doi_ten_va_duoc_giu_khi_may_khong_do_duoc(tmp_path):
    goc, vault = vault_moi(tmp_path)
    ve_kieu_cu(vault)
    assert (vault / "Nghiên cứu" / "de-tai-thu.md").is_file()
    assert chay(vault, goc) == 0                            # goc không có repo y khoa ⇒ lớp «không đo được» ⇒ GIỮ lớp cũ
    giu = vault / X.NC.THU_MUC / "de-tai-thu.md"
    assert giu.read_text(encoding="utf-8") == "ghi chú đề tài giả\n", "lớp nghiên cứu bị xoá thay vì được giữ"
    assert (X.NC.THU_MUC + "/de-tai-thu.md") in doc_mf(vault)["tep"]


# ───────────────────────────── canh độ cũ + ghi chú của bác sĩ ─────────────────────────────
def test_kiem_bao_cu_khi_con_ten_cu_va_het_cu_sau_khi_doi(tmp_path):
    goc, vault = vault_moi(tmp_path)
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")
    ve_kieu_cu(vault)
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu and "tên cũ" in vi_sao, (cu, vi_sao)
    assert chay(vault, goc) == 0
    assert X.da_cu(vault, goc, BAY_GIO) == (False, "")


def test_kiem_bao_cu_khi_xung_dot_ten(tmp_path):
    goc, vault = vault_moi(tmp_path)
    ve_kieu_cu(vault)
    (vault / X.THU_MUC_BANG_CHUNG).mkdir()
    cu, vi_sao = X.da_cu(vault, goc, BAY_GIO)
    assert cu and "đã có cả" in vi_sao


def test_ghi_chu_cua_toi_khong_bi_ghi_chi_canh_bao_duong_dan_cu(tmp_path, capsys):
    goc, vault = vault_moi(tmp_path)
    ve_kieu_cu(vault)
    cv = vault / X.THU_MUC_CUA_TOI / "Bản đồ cũ.canvas"
    cv.write_text('{"nodes":[{"id":"a","type":"file","file":"Chỉ mục/Cập nhật nối tiếp.md"}]}\n', encoding="utf-8")
    ghi = vault / X.THU_MUC_CUA_TOI / "Ghi chú.md"
    ghi.write_text("chỉ có tên: [[PMID 111]] và [[Chủ đề A]]\n", encoding="utf-8")
    truoc = {p.name: p.read_bytes() for p in (cv, ghi)}
    assert chay(vault, goc, im=False) == 0
    out = capsys.readouterr().out
    assert "còn trỏ bằng ĐƯỜNG DẪN" in out and "Bản đồ cũ.canvas" in out and "Ghi chú.md" not in out.split("còn trỏ")[1], out
    assert {p.name: p.read_bytes() for p in (cv, ghi)} == truoc, "hệ đã ghi vào thư mục của bác sĩ"


def test_khong_canh_bao_khi_lien_ket_chi_co_ten(tmp_path):
    goc, vault = vault_moi(tmp_path)
    (vault / X.THU_MUC_CUA_TOI / "Ghi chú.md").write_text("[[PMID 111]] [[Chủ đề A]] [Chỉ mục](https://x.vn/Chỉ-mục)\n", encoding="utf-8")
    assert X.tham_chieu_duong_dan_cu(vault) == []
