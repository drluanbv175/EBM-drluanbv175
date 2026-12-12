# -*- coding: utf-8 -*-
"""Test KHOÁ TRẠNG THÁI ĐẠT CHUẨN của kết nối EndNote · Obsidian (08/12/2026).

Bác sĩ, nguyên văn: «Cổng kết nối Obsidian và Endnote của tôi đã đạt chuẩn cho hệ thống cập nhất chứng cứ y khoa và nghiên
cứu y khoa chưa;Nếu đạt hãy khoá lại,nếu chưa đạt hoàn thiện cho đạt và sau đó khoa lại cho tôi».

Khoá là bánh cóc MỘT CHIỀU ĐI LÊN: ô đã khoá phải còn ✅ và giữ đủ chốt; thêm chốt được; bớt chốt, hạ ô, sửa tay bản
khoá ⇒ 🔴. Chỉ khoá khi mọi ô ✅ và 0 🔴; lời duyệt phải là lời bác sĩ nguyên văn.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import khoa_nguyen_tac as K  # noqa: E402
import nguyen_tac_ket_noi as N  # noqa: E402

LOI = ("Cổng kết nối Obsidian và Endnote của tôi đã đạt chuẩn cho hệ thống cập nhất chứng cứ y khoa và nghiên cứu y khoa "
       "chưa;Nếu đạt hãy khoá lại,nếu chưa đạt hoàn thiện cho đạt và sau đó khoa lại cho tôi")
LOI_V2 = "Khoá phiên bản 2 chuẩn kết nối (TQ-11)"    # bác sĩ 12/12/2026 — khoá lại sau nhóm A–G (sàn 232 chốt)


def _o(ma: str, kn: str, chot: list[str], tt: str = N.DAT) -> dict:
    return {"ma": ma, "ket_noi": kn, "trang_thai": tt, "chot": chot, "loi": [], "ghi_chu": [], "ten": ma}


def _kq(*o: dict, loi: list[str] | None = None) -> dict:
    o = list(o)
    dem = {t: sum(1 for x in o if x["trang_thai"] == t) for t in (N.DAT, N.CHUA_DAT, N.CHUA_DO, N.KHONG_AP_DUNG, N.DO)}
    return {"o": o, "loi": list(loi or []), "dem": dem, "tieu_de": {}}


def _ban(kq: dict) -> dict:
    ban, ly_do = N.tao_ban_khoa(kq, LOI, "2026-12-08", None, {})
    assert ban is not None, ly_do
    return ban


A = "tools/test_a.py::test_mot"
B = "tools/test_b.py::test_hai"
C = "tools/test_c.py::test_ba"


# ── bánh cóc ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_khoa_giu_nguyen_thi_xanh_va_them_chot_van_xanh():
    kq = _kq(_o("KN-01", "endnote", [A, B]), _o("KN-01", "obsidian", [C]))
    ban = _ban(kq)
    tt, loi = N.kiem_khoa(ban, kq["o"])
    assert loi == [] and tt["so_o"] == 2 and tt["phien_ban"] == 1
    chat_hon = [_o("KN-01", "endnote", [A, B, C]), _o("KN-01", "obsidian", [C, A])]
    assert N.kiem_khoa(ban, chat_hon)[1] == []


@pytest.mark.parametrize("tt", [N.CHUA_DAT, N.CHUA_DO, N.KHONG_AP_DUNG, N.DO])
def test_o_da_khoa_tut_hang_la_do(tt):
    kq = _kq(_o("KN-01", "endnote", [A]), _o("KN-01", "obsidian", [C]))
    ban = _ban(kq)
    loi = N.kiem_khoa(ban, [_o("KN-01", "endnote", [A], tt), _o("KN-01", "obsidian", [C])])[1]
    assert len(loi) == 1 and "PHÁ KHOÁ ĐẠT CHUẨN" in loi[0] and "KN-01/endnote" in loi[0]


def test_bot_chot_da_khoa_la_do():
    kq = _kq(_o("KN-01", "endnote", [A, B]))
    ban = _ban(kq)
    loi = N.kiem_khoa(ban, [_o("KN-01", "endnote", [A])])[1]
    assert len(loi) == 1 and "mất 1 chốt" in loi[0] and B in loi[0]


def test_o_da_khoa_bien_mat_la_do():
    kq = _kq(_o("KN-01", "endnote", [A]), _o("KN-02", "endnote", [B]))
    ban = _ban(kq)
    loi = N.kiem_khoa(ban, [_o("KN-01", "endnote", [A])])[1]
    assert len(loi) == 1 and "KN-02/endnote" in loi[0] and "không còn" in loi[0]


def test_sua_tay_ban_khoa_la_do():
    kq = _kq(_o("KN-01", "endnote", [A, B]))
    ban = _ban(kq)
    sua = copy.deepcopy(ban)
    sua["ban_hien_hanh"]["o"]["KN-01"]["endnote"] = [A]          # nới khoá bằng tay để gỡ được chốt B
    loi = N.kiem_khoa(sua, [_o("KN-01", "endnote", [A])])[1]
    assert any("băm" in x for x in loi)


def test_chua_khoa_thi_khong_do_va_noi_ra(tmp_path):
    assert N.kiem_khoa(None, [_o("KN-01", "endnote", [A], N.CHUA_DAT)]) == (None, [])
    assert N.nap_khoa(tmp_path / "khong-co.json") is None


@pytest.mark.parametrize("noi_dung", ["{hỏng", json.dumps({"schema": "khac"}), json.dumps({"schema": N.SCHEMA_KHOA})])
def test_ban_khoa_hong_khong_bao_gio_la_chua_khoa(tmp_path, noi_dung):
    tep = tmp_path / "khoa.json"
    tep.write_text(noi_dung, encoding="utf-8", newline="\n")
    with pytest.raises(N.KhongDocDuoc):
        N.nap_khoa(tep)


# ── chỉ khoá khi đạt, chỉ bằng lời bác sĩ ──────────────────────────────────────────────────────────────────────────────

def test_tu_choi_khoa_khi_con_o_chua_dat_hoac_con_do():
    ban, ly_do = N.tao_ban_khoa(_kq(_o("KN-01", "endnote", [A]), _o("KN-01", "obsidian", [C], N.CHUA_DO)), LOI, "2026-12-08",
                                None, {})
    assert ban is None and "chưa đạt trọn" in ly_do and "KN-01/obsidian" in ly_do
    ban, ly_do = N.tao_ban_khoa(_kq(_o("KN-01", "endnote", [A]), loi=["x"]), LOI, "2026-12-08", None, {})
    assert ban is None and "🔴" in ly_do


@pytest.mark.parametrize("loi", ["", "<lời bác sĩ>", "(kết luận thật của bác sĩ)  <x>", "khoa lai di", "ok", "[CẦN BÁC SĨ] khoá"])
def test_tu_choi_loi_khong_phai_nguyen_van_bac_si(loi):
    ban, ly_do = N.tao_ban_khoa(_kq(_o("KN-01", "endnote", [A])), loi, "2026-12-08", None, {})
    assert ban is None and "NGUYÊN VĂN" in ly_do


def test_khoa_lai_giu_ban_cu_p13():
    kq = _kq(_o("KN-01", "endnote", [A]))
    b1 = _ban(kq)
    b2, _ = N.tao_ban_khoa(_kq(_o("KN-01", "endnote", [A, B])), LOI + " (lần 2)", "2026-12-09", b1, {})
    assert b2["ban_hien_hanh"]["phien_ban"] == 2 and b2["ban_cu"] == [b1["ban_hien_hanh"]]
    assert b2["ban_hien_hanh"]["o"]["KN-01"]["endnote"] == [A, B]


def test_cli_khoa_chay_kho_khong_ghi_va_tu_choi_giu_cho(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(N, "chay_chot_test", lambda kq, goc: (0, "135 chốt pytest: 148 passed"))
    tep = tmp_path / "khoa.json"
    assert N.main(["khoa", "--loi", "<lời bác sĩ>", "--tep-khoa", str(tep)]) == 2
    assert N.main(["khoa", "--loi", LOI, "--tep-khoa", str(tep), "--ngay", "2026-12-08"]) == 0
    assert not tep.exists() and "CHẠY KHÔ" in capsys.readouterr().out
    assert N.main(["khoa", "--loi", LOI, "--tep-khoa", str(tep), "--ngay", "2026-12-08", "--ap-dung"]) == 0
    d = json.loads(tep.read_text(encoding="utf-8"))
    assert d["ban_hien_hanh"]["loi_bac_si"] == LOI and d["ban_hien_hanh"]["dieu_kien"]["do"] == 0


def test_cli_khoa_tu_choi_khi_chay_that_do(tmp_path, monkeypatch):
    monkeypatch.setattr(N, "chay_chot_test", lambda kq, goc: (1, "1 failed"))
    tep = tmp_path / "khoa.json"
    assert N.main(["khoa", "--loi", LOI, "--tep-khoa", str(tep), "--ap-dung"]) == 1 and not tep.exists()


# ── lỗi khoá phải tới được cổng (danh_gia → kiem → pre-commit/CI) ─────────────────────────────────────────────────────

def test_ban_khoa_bi_sua_tay_lam_danh_gia_va_lenh_kiem_do(tmp_path, capsys):
    d = N.nap_khoa(REPO / N.TEP_KHOA)
    ma = sorted(d["ban_hien_hanh"]["o"])[0]
    kn = sorted(d["ban_hien_hanh"]["o"][ma])[0]
    d["ban_hien_hanh"]["o"][ma][kn] = d["ban_hien_hanh"]["o"][ma][kn] + ["tools/test_khong_co.py::test_ma"]  # siết giả
    tep = tmp_path / "khoa.json"
    tep.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8", newline="\n")
    kq = N.danh_gia(REPO, tep)
    assert any("PHÁ KHOÁ ĐẠT CHUẨN" in x and "băm" in x for x in kq["loi"])
    assert any("PHÁ KHOÁ ĐẠT CHUẨN" in x and "mất 1 chốt" in x for x in kq["loi"])
    assert N.main(["kiem", "--tep-khoa", str(tep)]) != 0
    capsys.readouterr()


def test_xoa_ban_khoa_da_dang_ky_la_do(tmp_path, monkeypatch):
    monkeypatch.setattr(N, "TEP_KHOA", tmp_path / "da-bi-xoa.json")       # goc / đường tuyệt đối = chính đường đó
    monkeypatch.setattr(N, "tep_khoa_bat_buoc", lambda goc: True)
    kq = N.danh_gia(REPO)
    assert any("PHÁ KHOÁ ĐẠT CHUẨN" in x and "không còn" in x for x in kq["loi"])
    assert N.tao_ban_khoa(kq, LOI, "2026-12-08", None, {})[0] is None       # không khoá đè được khi khoá cũ bị xoá


def test_chua_dang_ky_thi_thieu_tep_khong_do(tmp_path):
    assert N.tep_khoa_bat_buoc(REPO) is True                                  # KNT-08 đã có trong sổ
    assert N.tep_khoa_bat_buoc(tmp_path) is False                             # chưa có sổ ⇒ «chưa khoá», không đỏ
    (tmp_path / "sync").mkdir()
    (tmp_path / "sync" / "khoa-nguyen-tac.json").write_text(json.dumps({"bo": [{"tep": "khac.json"}]}), encoding="utf-8")
    assert N.tep_khoa_bat_buoc(tmp_path) is False


# ── khoá thật trong repo ───────────────────────────────────────────────────────────────────────────────────────────────

def test_repo_da_khoa_dat_chuan_24_o_bang_loi_bac_si():
    d = N.nap_khoa(REPO / N.TEP_KHOA)
    assert d is not None, "bản khoá đạt chuẩn phải có trong repo (bác sĩ 08/12/2026: «Nếu đạt hãy khoá lại»)"
    hh = d["ban_hien_hanh"]
    assert hh["phien_ban"] == 2 and hh["loi_bac_si"] == LOI_V2 and hh["vai"] == "BAC_SI"
    v1 = [x for x in d["ban_cu"] if x["phien_ban"] == 1]     # P-13: phiên bản cũ giữ nguyên, đúng lời bác sĩ đã khoá nó
    assert len(v1) == 1 and v1[0]["loi_bac_si"] == LOI and v1[0]["vai"] == "BAC_SI"
    kq = N.danh_gia(REPO)
    assert kq["loi"] == [] and kq["khoa"]["so_o"] == 24


def test_ban_khoa_la_bo_knt08_da_duyet():
    so = K.nap(REPO / K.TEP_SO)
    bo = {b["ma"]: b for b in so["bo"]}
    assert bo["KNT-08"]["tep"] == N.TEP_KHOA.as_posix() and bo["KNT-08"]["loai"] == "khoi"
    tt = {x["ma"]: x["trang_thai"] for x in K.danh_gia(so, REPO)["bo"]}
    assert tt["KNT-08"] == K.KHOA
    ds8 = [b for b in so["so_duyet"] if "KNT-08" in (b.get("pham_vi") or [])]
    assert ds8[0]["vai"] == "BAC_SI" and ds8[0]["loi_nguyen_van"] == LOI
    assert ds8[-1]["vai"] == "BAC_SI" and ds8[-1]["loi_nguyen_van"] == LOI_V2, "duyệt mới nhất của KNT-08 phải là lời khoá v2"
