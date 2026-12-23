"""Chốt «bản ghi BÓNG ngoài OneDrive · nhận lại theo băm · chờ Thùng rác» của `tools/xuat_obsidian.py` (21/12/2026).

Bác sĩ 21/12/2026, nguyên văn: «đừng để lỗi đồng bộ Onedrive» · «Kiểm tra lại kết nối Obsidian với hệ thống đã được hoàn thiện sau
đồng bộ chưa».

Đo thật trước khi sửa: hàng tải lên của OneDrive đứng từ 06:15 ngày 20/12; một phiên khác reset OneDrive lúc 09:45 ⇒ `.ebm-manifest.json`
trong vault lùi về bản cũ trên máy chủ; tệp nội dung 09:38 được chép trả từ bản sao lưu (không kèm manifest). Ba tệp hệ («Bản đồ kết
nối chứng cứ» .md/.canvas, «Uptodate_20261220») trùng TỪNG BYTE với băm của manifest sao lưu 09:40 mà manifest hiện hành không có ⇒
«tệp lạ», hệ không bao giờ ghi đè ⇒ bản đồ đứng ở dữ liệu 20/12, `--kiem` báo cũ mãi, lượt nền 30 phút/lần chạy vô ích. Cùng cơ
chế, tệp hệ VẮNG mà manifest đã lùi mất khoá thì bị coi là MỚI và tạo lại cùng tên — điều kiện «tái chế» làm OneDrive tự ngắt.

Dữ liệu giả hoàn toàn, không mạng; bản ghi bóng đặt vào thư mục tạm qua `EBM_OBSIDIAN_BONG` (không bao giờ ghi vào thư mục nhà thật).
Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_obsidian_manifest_bong_20261221.py

ĐÍNH CHÍNH 23/12/2026: tạo lại tệp vừa xoá không phải nguyên nhân làm OneDrive tự ngắt; nguyên nhân là hai tên tiếng Việt mà macOS không
xếp được thứ tự (`tools/ten_tep_onedrive.py`). Luật kiểm ở tệp này vẫn giữ vì tôn trọng việc bác sĩ đã dời hoặc xoá tệp.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("xuat_obsidian_bong", REPO / "tools" / "xuat_obsidian.py")
X = importlib.util.module_from_spec(_spec)
sys.modules["xuat_obsidian_bong"] = X
_spec.loader.exec_module(X)

BAY_GIO = dt.datetime(2026, 12, 21, 8, 0, 0)
HOM_NAY = BAY_GIO.date()
FAKE_CONG = "import sys\nsys.exit(0)\n"


def muc(pmid, title="Mục thử", dec="consider"):
    return {"id": "X", "title": title, "source": "Nguồn thử", "org": "Tổ chức", "dateVersion": "2026", "design": "RCT",
            "population": "Người lớn", "gradeSource": "GRADE thử", "gradeLevel": "mod", "decision": dec,
            "action": "Hành động thử", "references": ["Tài liệu thử"], "pmid": pmid}


def dash(question, items, ket_luan="Kết luận thử"):
    data = {"meta": {"eyebrow": "Tim mạch · thử", "question": question, "pico": {"P": "p", "I": "i", "C": "c", "O": "o"},
                     "updated": "2026-10-20"},
            "summary": {"conclusion": ket_luan, "doNow": ["Làm A"], "dontDo": ["Không B"], "redFlags": ["Cờ C"]},
            "items": items}
    return "<html><script>const DATA = " + json.dumps(data, ensure_ascii=False) + ";</script></html>"


def viet_dash(goc: Path, ten: str, cau_hoi: str, pmid: str, ket_luan: str = "Kết luận thử") -> None:
    (goc / "EBM-Dashboards" / ("WebDashboard_EBM_%s.html" % ten)).write_text(dash(cau_hoi, [muc(pmid, "Mục " + ten)], ket_luan),
                                                                          encoding="utf-8", newline="\n")


def tao_goc(tmp_path: Path) -> Path:
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards" / "tools").mkdir(parents=True)
    (goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py").write_text(FAKE_CONG, encoding="utf-8", newline="\n")
    viet_dash(goc, "A", "Chủ đề A", "111")
    viet_dash(goc, "B", "Chủ đề B", "222")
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
    monkeypatch.delenv("EBM_OBSIDIAN_BONG", raising=False)


@pytest.fixture
def bong(tmp_path, monkeypatch):
    d = tmp_path / "bong"
    monkeypatch.setenv("EBM_OBSIDIAN_BONG", str(d))
    return d


def rel_chu_de(ten: str) -> str:
    return "%s/%s.md" % (X.THU_MUC_CHU_DE, ten)


def sinh(vault, goc, bay_gio=BAY_GIO, **kw) -> int:
    return X.chay(args(vault, goc, ap_dung=True, im=kw.pop("im", True), **kw), bay_gio, cong_ok)


# ───────────────────────────── bản ghi bóng: đường dẫn, đọc, ghi ─────────────────────────────
def test_duoi_pytest_khong_co_bien_thi_khong_dung_bong_ke_ca_vault_onedrive(tmp_path):
    """Rào tuyệt đối: chạy test không bao giờ ghi vào `~/.ebm-obsidian-bong` thật, kể cả với vault mang tên OneDrive."""
    assert X.duong_manifest_bong(tmp_path / "OneDrive-Personal" / "Obsidian Vault") is None
    assert X.duong_manifest_bong(tmp_path / "vault") is None


def test_ngoai_pytest_chi_vault_trong_cay_dong_bo_moi_dung_bong(tmp_path, monkeypatch):
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    assert X.duong_manifest_bong(tmp_path / "vault", home=tmp_path / "nha") is None      # vault cục bộ: đám mây không lùi bản
    p = X.duong_manifest_bong(tmp_path / "OneDrive-Personal" / "Obsidian Vault", home=tmp_path / "nha")
    assert p is not None and p.parent == tmp_path / "nha" / X.TEN_THU_MUC_BONG and p.suffix == ".json"
    assert "onedrive" not in str(p.relative_to(tmp_path)).lower()                      # bóng NGOÀI cây đồng bộ


def test_ten_bong_theo_vault_khac_vault_khac_ten(tmp_path, bong):
    a, b = X.duong_manifest_bong(tmp_path / "v1"), X.duong_manifest_bong(tmp_path / "v2")
    assert a.parent == bong and b.parent == bong and a != b
    assert X.duong_manifest_bong(tmp_path / "v1") == a


def test_ghi_doc_bong_dung_vault_va_chi_ghi_khi_doi(tmp_path, bong):
    vault = tmp_path / "vault"
    mf = {"tao_luc": "2026-12-21T08:00:00", "tep": {"a.md": "h1"}, "nguon": {"x": 1}}
    assert X.ghi_manifest_bong(vault, mf) is True
    m = X.doc_manifest_bong(vault)
    assert m["tep"] == {"a.md": "h1"} and m["tao_luc"] == "2026-12-21T08:00:00" and "nguon" not in m
    assert X.ghi_manifest_bong(vault, mf) is False                                     # y hệt ⇒ không chạm tệp (KN-11)
    assert X.doc_manifest_bong(tmp_path / "vault-khac") == {}                          # tệp của vault khác không bao giờ dùng nhầm


@pytest.mark.parametrize("noi_dung", ["{hong", "[]", '{"tep": []}', '{"tep": {}, "vault": "/khac"}'])
def test_bong_hong_hoac_sai_vault_thi_bo_qua(tmp_path, bong, noi_dung):
    vault = tmp_path / "vault"
    p = X.duong_manifest_bong(vault)
    p.parent.mkdir(parents=True)
    p.write_text(noi_dung, encoding="utf-8", newline="\n")
    assert X.doc_manifest_bong(vault) == {}


# ───────────────────────────── gộp bóng ─────────────────────────────
def test_gop_bong_chi_khi_bong_moi_hon():
    mf = {"tao_luc": "2026-12-20T06:00:00", "tep": {"a.md": "cu", "b.md": "hb"}}
    bong = {"tao_luc": "2026-12-20T09:40:00", "tep": {"a.md": "moi", "b.md": "hb", "c.md": "hc"},
            "da_xoa": {"d.md": {"ngay": "2026-12-20", "bam": "hd"}}}
    gop, them = X.hop_nhat_bong(mf, bong)
    assert them == 1
    assert gop["tep"] == {"a.md": "moi", "b.md": "hb", "c.md": "hc"}               # băm của bóng (mới hơn) thắng
    assert gop["_bang_khac"] == {"a.md": ["cu"]}                                    # băm cũ vẫn là của hệ
    assert gop["da_xoa"] == bong["da_xoa"]
    assert mf["tep"] == {"a.md": "cu", "b.md": "hb"}                                # không sửa tại chỗ đối tượng gốc


@pytest.mark.parametrize("tao_luc_bong", ["2026-12-20T06:00:00", "2026-12-19T23:00:00", "khong-phai-gio", None])
def test_khong_gop_khi_bong_khong_moi_hon_hoac_gio_hong(tao_luc_bong):
    mf = {"tao_luc": "2026-12-20T06:00:00", "tep": {"a.md": "cu"}}
    gop, them = X.hop_nhat_bong(mf, {"tao_luc": tao_luc_bong, "tep": {"a.md": "moi", "c.md": "hc"}})
    assert gop is mf and them == 0


def test_khong_gop_khi_vault_chua_co_manifest():
    """Bác sĩ dọn sạch vault để sinh lại từ đầu ⇒ không biến cả bộ thành «vắng»."""
    gop, them = X.hop_nhat_bong({}, {"tao_luc": "2026-12-21T00:00:00", "tep": {"a.md": "h"}})
    assert gop == {} and them == 0
    rong = {"tao_luc": "2026-12-20T00:00:00", "tep": {}}
    gop, them = X.hop_nhat_bong(rong, {"tao_luc": "2026-12-21T00:00:00", "tep": {"a.md": "h"}})
    assert gop is rong and them == 0


# ───────────────────────────── hàm ghi: băm khác, nhận lại theo băm, chờ thùng rác ─────────────────────────────
def test_tep_khop_bam_khac_cua_he_khong_luu_bak(tmp_path):
    vault = tmp_path / "vault"
    (vault / "x").mkdir(parents=True)
    (vault / "x" / "a.md").write_text("ban cu\n", encoding="utf-8", newline="\n")
    mf = {"tep": {"x/a.md": X.sha16("ban giua\n")}, "_bang_khac": {"x/a.md": [X.sha16("ban cu\n")]}}
    kq = X.ghi_ban_sao(vault, {"x/a.md": "ban moi\n"}, mf, True, False, "t", hom_nay=HOM_NAY)
    assert kq["doi"] == 1 and kq["sua_tay_da_luu"] == 0 and not (vault / X.THU_MUC_BAN_SUA_TAY).exists()
    assert (vault / "x" / "a.md").read_text(encoding="utf-8") == "ban moi\n"


def test_tep_khong_khop_ban_ghi_nao_van_la_sua_tay(tmp_path):
    vault = tmp_path / "vault"
    (vault / "x").mkdir(parents=True)
    (vault / "x" / "a.md").write_text("bac si sua\n", encoding="utf-8", newline="\n")
    mf = {"tep": {"x/a.md": X.sha16("ban giua\n")}, "_bang_khac": {"x/a.md": [X.sha16("ban cu\n")]}}
    kq = X.ghi_ban_sao(vault, {"x/a.md": "ban moi\n"}, mf, True, False, "t", hom_nay=HOM_NAY)
    assert kq["sua_tay_da_luu"] == 1 and any((vault / X.THU_MUC_BAN_SUA_TAY).iterdir())


def test_nhan_theo_ban_ghi_chi_tep_co_tren_dia_va_khop_dung_bam(tmp_path):
    vault = tmp_path / "vault"
    (vault / "x").mkdir(parents=True)
    (vault / "x" / "he.md").write_text("tep he\n", encoding="utf-8", newline="\n")
    (vault / "x" / "bac-si.md").write_text("ghi chu cua bac si\n", encoding="utf-8", newline="\n")
    ban_ghi = {"tep": {"x/he.md": X.sha16("tep he\n"), "x/bac-si.md": X.sha16("tep he khac\n"),
                       "x/vang.md": X.sha16("vang\n"), "x/da-co.md": "h", "../thoat.md": "h"}}
    mf, nhan = X.nhan_theo_ban_ghi(vault, {"tep": {"x/da-co.md": "h0"}}, ban_ghi)
    assert nhan == ["x/he.md"]
    assert mf["tep"] == {"x/da-co.md": "h0", "x/he.md": X.sha16("tep he\n")}       # khoá sẵn có giữ nguyên băm của vault


def test_xoa_mo_coi_ghi_ngay_va_bam(tmp_path):
    vault = tmp_path / "vault"
    (vault / "x").mkdir(parents=True)
    (vault / "x" / "cu.md").write_text("cu\n", encoding="utf-8", newline="\n")
    kq = X.ghi_ban_sao(vault, {}, {"tep": {"x/cu.md": X.sha16("cu\n")}}, True, False, "t", hom_nay=HOM_NAY)
    assert kq["xoa"] == 1 and not (vault / "x" / "cu.md").exists()
    assert kq["da_xoa"] == {"x/cu.md": {"ngay": "2026-12-21", "bam": X.sha16("cu\n")}}


def test_chay_thu_khong_ghi_da_xoa(tmp_path):
    vault = tmp_path / "vault"
    (vault / "x").mkdir(parents=True)
    (vault / "x" / "cu.md").write_text("cu\n", encoding="utf-8", newline="\n")
    kq = X.ghi_ban_sao(vault, {}, {"tep": {"x/cu.md": X.sha16("cu\n")}}, False, False, "t", hom_nay=HOM_NAY)
    assert kq["xoa"] == 1 and kq["da_xoa"] == {} and (vault / "x" / "cu.md").exists()


@pytest.mark.parametrize("so_ngay, tao_lai", [(0, False), (29, False), (30, True), (45, True)])
def test_tep_he_vua_xoa_chua_tao_lai_trong_30_ngay(tmp_path, so_ngay, tao_lai):
    vault = tmp_path / "vault"
    vault.mkdir()
    ngay_xoa = HOM_NAY - dt.timedelta(days=so_ngay)
    mf = {"tep": {}, "da_xoa": {"x/cu.md": {"ngay": ngay_xoa.isoformat(), "bam": "h"}}}
    kq = X.ghi_ban_sao(vault, {"x/cu.md": "lai can\n"}, mf, True, False, "t", hom_nay=HOM_NAY)
    assert (vault / "x" / "cu.md").exists() is tao_lai
    if tao_lai:
        assert kq["moi"] == 1 and kq["cho_thung_rac"] == [] and kq["da_xoa"] == {}
    else:
        assert kq["cho_thung_rac"] == ["x/cu.md"] and kq["moi"] == 0
        assert kq["da_xoa"] == {"x/cu.md": {"ngay": ngay_xoa.isoformat(), "bam": "h"}}   # mang tiếp tới khi hết hạn
        assert "x/cu.md" not in kq["tep_moi"]


def test_co_tao_lai_tep_vang_tao_ngay_ca_khi_moi_xoa(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    mf = {"tep": {}, "da_xoa": {"x/cu.md": {"ngay": HOM_NAY.isoformat(), "bam": "h"}}}
    kq = X.ghi_ban_sao(vault, {"x/cu.md": "lai can\n"}, mf, True, False, "t", tao_lai_vang=True, hom_nay=HOM_NAY)
    assert (vault / "x" / "cu.md").exists() and kq["tao_lai"] == ["x/cu.md"] and kq["da_xoa"] == {}


def test_ban_da_xoa_duoc_dat_lai_nguyen_ven_la_tep_he_khong_phai_tep_la(tmp_path):
    vault = tmp_path / "vault"
    (vault / "x").mkdir(parents=True)
    (vault / "x" / "cu.md").write_text("ban da xoa\n", encoding="utf-8", newline="\n")       # OneDrive/bác sĩ khôi phục từ Thùng rác
    mf = {"tep": {}, "da_xoa": {"x/cu.md": {"ngay": HOM_NAY.isoformat(), "bam": X.sha16("ban da xoa\n")}}}
    kq = X.ghi_ban_sao(vault, {"x/cu.md": "ban moi\n"}, mf, True, False, "t", hom_nay=HOM_NAY)
    assert kq["tep_la_bo_qua"] == [] and kq["doi"] == 1 and kq["sua_tay_da_luu"] == 0
    assert (vault / "x" / "cu.md").read_text(encoding="utf-8") == "ban moi\n" and kq["da_xoa"] == {}


def test_khac_noi_dung_ban_da_xoa_van_la_tep_la(tmp_path):
    vault = tmp_path / "vault"
    (vault / "x").mkdir(parents=True)
    (vault / "x" / "cu.md").write_text("ghi chu bac si\n", encoding="utf-8", newline="\n")
    mf = {"tep": {}, "da_xoa": {"x/cu.md": {"ngay": HOM_NAY.isoformat(), "bam": X.sha16("ban da xoa\n")}}}
    kq = X.ghi_ban_sao(vault, {"x/cu.md": "ban moi\n"}, mf, True, False, "t", hom_nay=HOM_NAY)
    assert kq["tep_la_bo_qua"] == ["x/cu.md"]
    assert (vault / "x" / "cu.md").read_text(encoding="utf-8") == "ghi chu bac si\n"


def test_doc_da_xoa_bo_muc_hong_qua_han_va_ngay_tuong_lai():
    raw = {"a": {"ngay": "2026-12-20", "bam": "h"}, "b": {"ngay": "2026-11-21", "bam": "h"}, "c": {"ngay": "hong"},
           "d": "2026-12-20", "e": {"ngay": "2026-12-25", "bam": "h"}, 5: {"ngay": "2026-12-20"}}
    assert X._doc_da_xoa(raw, HOM_NAY) == {"a": {"ngay": "2026-12-20", "bam": "h"}}
    assert X._doc_da_xoa([], HOM_NAY) == {} and X._doc_da_xoa(None, HOM_NAY) == {}


# ───────────────────────────── trọn lượt `chay` (điểm nối) ─────────────────────────────
def test_manifest_bi_lui_ban_ghi_bong_cuu_ca_tep_la_lan_tep_vang(tmp_path, bong, capsys):
    """Tái hiện 20–21/12/2026: manifest trong vault lùi về bản trước; một tệp hệ mới vẫn còn trên đĩa, một tệp hệ mới bị dời ra
    ngoài. Có bóng: tệp còn trên đĩa KHÔNG thành «tệp lạ», tệp đã dời KHÔNG bị tạo lại cùng tên."""
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert sinh(vault, goc) == 0
    mf_cu = (vault / X.TEN_MANIFEST).read_text(encoding="utf-8")
    viet_dash(goc, "C", "Chủ đề C", "333")
    viet_dash(goc, "D", "Chủ đề D", "444")
    assert sinh(vault, goc, BAY_GIO + dt.timedelta(hours=1)) == 0
    assert (vault / rel_chu_de("C")).exists() and (vault / rel_chu_de("D")).exists()
    assert X.doc_manifest_bong(vault)["tep"] == X.doc_manifest(vault)["tep"]          # bóng = bản trên đĩa
    (vault / X.TEN_MANIFEST).write_text(mf_cu, encoding="utf-8", newline="\n")                      # OneDrive lùi manifest
    (vault / rel_chu_de("D")).unlink()                                                # bác sĩ dời D ra ngoài
    capsys.readouterr()
    assert sinh(vault, goc, BAY_GIO + dt.timedelta(hours=2), im=False) == 0
    ra = capsys.readouterr().out
    assert not (vault / rel_chu_de("D")).exists(), "lượt sinh tạo lại tệp hệ cùng tên sau khi manifest bị lùi"
    mf = X.doc_manifest(vault)
    assert rel_chu_de("C") in mf["tep"] and "la" not in mf
    assert mf["vang"] == [rel_chu_de("D")]
    assert "⟲ Manifest trong vault CŨ hơn bản ghi bóng" in ra and "tệp LẠ" not in ra, ra


def test_luot_khong_doi_gi_van_dung_bong_dung_ban_tren_dia(tmp_path, bong):
    """Lượt đầu sau khi nâng cấp thường KHÔNG đổi manifest ⇒ vẫn phải dựng bóng, và bóng mang ĐÚNG `tao_luc` của bản trên đĩa
    (bóng «mới hơn» giả sẽ làm lượt sau gộp vô cớ)."""
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert sinh(vault, goc) == 0
    X.duong_manifest_bong(vault).unlink()
    truoc = (vault / X.TEN_MANIFEST).read_bytes()
    assert sinh(vault, goc, BAY_GIO + dt.timedelta(hours=3)) == 0
    assert (vault / X.TEN_MANIFEST).read_bytes() == truoc
    b, mf = X.doc_manifest_bong(vault), X.doc_manifest(vault)
    assert b["tep"] == mf["tep"] and b["tao_luc"] == mf["tao_luc"]


def test_khong_bong_thi_khong_doi_hanh_vi_va_khong_ghi_bong(tmp_path):
    """Vault cục bộ (không có `EBM_OBSIDIAN_BONG`, dưới pytest) ⇒ không tệp bóng nào; manifest như trước."""
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert sinh(vault, goc) == 0
    assert X.duong_manifest_bong(vault) is None and not (tmp_path / "bong").exists()
    assert "la" not in X.doc_manifest(vault) and "da_xoa" not in X.doc_manifest(vault)


def test_tep_la_ghi_vao_manifest_roi_nhan_lai_bang_manifest_sao_luu(tmp_path, capsys):
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert sinh(vault, goc) == 0
    sao_luu = tmp_path / "sao-luu-manifest.json"
    sao_luu.write_bytes((vault / X.TEN_MANIFEST).read_bytes())
    rel = rel_chu_de("B")
    mf = json.loads((vault / X.TEN_MANIFEST).read_text(encoding="utf-8"))
    del mf["tep"][rel]                                                                # manifest mất khoá của B
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf, ensure_ascii=False), encoding="utf-8", newline="\n")
    viet_dash(goc, "B", "Chủ đề B", "222", "Kết luận đã cập nhật")                           # B có bản mới cần ghi
    capsys.readouterr()
    assert sinh(vault, goc, im=False) == 0
    ra = capsys.readouterr().out
    assert "Kết luận đã cập nhật" not in (vault / rel).read_text(encoding="utf-8")            # tệp lạ: không đụng
    assert X.doc_manifest(vault)["la"] == [rel] and "--nhan-tu-manifest" in ra
    capsys.readouterr()
    assert sinh(vault, goc, im=False, nhan_tu_manifest=str(sao_luu)) == 0
    ra = capsys.readouterr().out
    assert "Kết luận đã cập nhật" in (vault / rel).read_text(encoding="utf-8")
    mf = X.doc_manifest(vault)
    assert rel in mf["tep"] and "la" not in mf
    assert "✓ Nhận lại 1 tệp" in ra and not (vault / X.THU_MUC_BAN_SUA_TAY).exists(), ra


def test_nhan_tu_manifest_khong_doc_duoc_thi_ma_2_khong_ghi(tmp_path):
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert sinh(vault, goc) == 0
    truoc = (vault / X.TEN_MANIFEST).read_bytes()
    viet_dash(goc, "B", "Chủ đề B", "222", "Kết luận đã cập nhật")
    assert sinh(vault, goc, nhan_tu_manifest=str(tmp_path / "khong-co.json")) == 2
    assert (vault / X.TEN_MANIFEST).read_bytes() == truoc


def test_luot_sinh_xoa_mo_coi_roi_can_lai_trong_30_ngay_thi_cho(tmp_path, capsys):
    goc = tao_goc(tmp_path)
    vault = tmp_path / "vault"
    X.khoi_tao(vault)
    assert sinh(vault, goc) == 0
    rel = rel_chu_de("B")
    ban_b = (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").read_bytes()
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").unlink()                     # B rời kho ⇒ ghi chú B mồ côi
    assert sinh(vault, goc) == 0
    assert not (vault / rel).exists()
    mf = X.doc_manifest(vault)
    assert mf["da_xoa"][rel]["ngay"] == "2026-12-21"
    (goc / "EBM-Dashboards" / "WebDashboard_EBM_B.html").write_bytes(ban_b)          # B quay lại sau 3 ngày
    capsys.readouterr()
    assert sinh(vault, goc, BAY_GIO + dt.timedelta(days=3), im=False) == 0
    ra = capsys.readouterr().out
    assert not (vault / rel).exists(), "tạo lại cùng tên khi Thùng rác OneDrive còn bản cũ"
    # cả cụm tệp của B (ghi chú chủ đề, hồ sơ nguồn, hồ sơ vấn đề, sơ đồ lập luận) đều chờ — không riêng ghi chú chủ đề
    assert "⏳ " in ra and "tệp hệ đã xoá trong 30 ngày" in ra and "chờ thùng rác " in ra and X.THU_MUC_CHU_DE + " (1)" in ra, ra
    truoc = (vault / X.TEN_MANIFEST).read_bytes()
    assert sinh(vault, goc, BAY_GIO + dt.timedelta(days=3)) == 0                      # chạy lại: manifest y nguyên (KN-11)
    assert (vault / X.TEN_MANIFEST).read_bytes() == truoc
    assert sinh(vault, goc, BAY_GIO + dt.timedelta(days=31)) == 0                     # quá hạn ⇒ tạo bình thường
    assert (vault / rel).exists() and "da_xoa" not in X.doc_manifest(vault)


def test_co_dong_lenh_nhan_tu_manifest_mac_dinh_tat():
    assert X.lap_parser().parse_args([]).nhan_tu_manifest is None
    assert X.lap_parser().parse_args(["--nhan-tu-manifest", "a.json"]).nhan_tu_manifest == "a.json"


def test_chua_co_noi_ro_khi_tep_co_tren_dia(tmp_path):
    vault = tmp_path / "vault"
    (vault / "01 Chỉ mục").mkdir(parents=True)
    assert X._chua_co(vault, "trang X", "01 Chỉ mục/X.md") == "trang X chưa có (01 Chỉ mục/X.md)"
    (vault / "01 Chỉ mục" / "X.md").write_text("x", encoding="utf-8", newline="\n")
    ly_do = X._chua_co(vault, "trang X", "01 Chỉ mục/X.md")
    assert ly_do.startswith("trang X chưa có (01 Chỉ mục/X.md) — ") and "tệp LẠ" in ly_do and "--nhan-tu-manifest" in ly_do
