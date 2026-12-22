# -*- coding: utf-8 -*-
"""Chốt CANH THEO SỔ LƯỢT CỦA APP (22/12/2026) — bác sĩ: «báo khi có tác vụ lịch lỡ kỳ hoặc chạy không trọn, cho mọi tác vụ đang
bật chứ không chỉ 5 tác vụ đã khai».

Khuôn dữ liệu chép từ sổ thật của app (đo 22/12/2026, 68 lượt): phiên lịch mang `scheduledTaskId`, `createdAt`/`lastActivityAt` mili-giây;
`completedTurns` vắng ⇔ lượt «stopped».
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]


def _nap(ten: str):
    spec = importlib.util.spec_from_file_location(f"_{ten}_sl", GOC / "tools" / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


klm = _nap("kiem_lich_nen")
BAY_GIO = dt.datetime(2026, 12, 22, 11, 0)
KY = dt.datetime(2026, 12, 20, 20, 0)  # Chủ nhật
TAO = dt.datetime(2026, 12, 14, 20, 40)


def _ms(luc: dt.datetime) -> int:
    return int(luc.timestamp() * 1000)


def _so_app(tmp_path: Path, tac_vu: list[dict], luot: list[tuple], **khoa) -> Path:
    """Dựng sổ app giả: luot = [(mã, bắt đầu, phút, completedTurns | None)]."""
    d = tmp_path / "claude-code-sessions" / "a" / "b"
    d.mkdir(parents=True)
    tep = d / "scheduled-tasks.json"
    tep.write_text(json.dumps({"scheduledTasks": tac_vu, **khoa}), encoding="utf-8")
    for i, (ma, luc, phut, so) in enumerate(luot):
        p = {"sessionId": f"local_{i}", "scheduledTaskId": ma, "createdAt": _ms(luc),
             "lastActivityAt": _ms(luc + dt.timedelta(minutes=phut))}
        if so is not None:
            p["completedTurns"] = so
        (d / f"local_{i}.json").write_text(json.dumps(p), encoding="utf-8")
    return tep


def _tv(tmp_path: Path, ma: str = "a", cron: str = "0 20 * * 0", bat: bool = True, tao: dt.datetime = TAO, co_tep: bool = True) -> dict:
    tep = tmp_path / "ban-chay" / ma / "SKILL.md"
    if co_tep:
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text("x", encoding="utf-8")
    return {"id": ma, "cronExpression": cron, "enabled": bat, "createdAt": _ms(tao), "filePath": str(tep)}


def _kiem(tep: Path, so_khai: dict | None = None, bay_gio: dt.datetime = BAY_GIO, goc: Path | None = None) -> dict:
    return klm.kiem(hom_nay=bay_gio, so_khai=so_khai or {"tac_vu": []}, goc=goc or tep.parent, ban_chay=tep.parent,
                    cau_hinh_app={}, tac_vu_trong_app={}, so_luot=klm.so_luot_app([tep]))


def _muc(kq: dict) -> list[tuple]:
    return [(p["id"], p["ky"], p["muc"], p["uu"]) for p in kq["phat_hien"]]


def test_tac_vu_chua_khai_lo_ky_la_do(tmp_path):
    kq = _kiem(_so_app(tmp_path, [_tv(tmp_path)], []))
    assert _muc(kq) == [("a", "2026-12-20 20:00", "lo", 0)]


def test_chay_het_trong_han_thi_im(tmp_path):
    assert _muc(_kiem(_so_app(tmp_path, [_tv(tmp_path)], [("a", KY + dt.timedelta(hours=16), 30, 1)]))) == []


def test_phien_bi_dung_giua_chung_la_khong_tron(tmp_path):
    kq = _kiem(_so_app(tmp_path, [_tv(tmp_path)], [("a", KY + dt.timedelta(hours=16), 75, None)]))
    assert _muc(kq) == [("a", "2026-12-20 20:00", "khong_tron", 1)]
    assert "21/12 12:00" in kq["phat_hien"][0]["thong_diep"] and "21/12 13:15" in kq["phat_hien"][0]["thong_diep"]


def test_khong_luot_tra_loi_nao_cung_la_khong_tron(tmp_path):
    assert _muc(_kiem(_so_app(tmp_path, [_tv(tmp_path)], [("a", KY, 5, 0)])))[0][2] == "khong_tron"


def test_phien_con_hoat_dong_thi_chua_phan_xu(tmp_path):
    luot = [("a", KY + dt.timedelta(hours=29), 9 * 60, None)]  # hoạt động cuối 10:00, đang đo lúc 11:00
    assert _muc(_kiem(_so_app(tmp_path, [_tv(tmp_path)], luot))) == []


def test_luot_sau_han_la_tre_va_noi_khong_can_chay_lai(tmp_path):
    kq = _kiem(_so_app(tmp_path, [_tv(tmp_path)], [("a", KY + dt.timedelta(hours=32), 20, 2)]))
    assert _muc(kq) == [("a", "2026-12-20 20:00", "tre", 1)]
    assert "KHÔNG cần «Run now» lại" in kq["phat_hien"][0]["thong_diep"]


def test_dung_giua_chung_roi_bu_het_noi_ca_hai(tmp_path):
    luot = [("a", KY, 5, None), ("a", KY + dt.timedelta(hours=33), 20, 1)]
    kq = _kiem(_so_app(tmp_path, [_tv(tmp_path)], luot))
    assert _muc(kq)[0][2:] == ("khong_tron", 1) and "lượt bù 22/12 05:00" in kq["phat_hien"][0]["thong_diep"]


def test_ky_cu_lo_ma_ky_sau_da_chay_chi_la_vang(tmp_path):
    tv = _tv(tmp_path, tao=dt.datetime(2026, 12, 7))
    assert _muc(_kiem(_so_app(tmp_path, [tv], [("a", KY, 20, 1)]))) == [("a", "2026-12-13 20:00", "lo", 2)]


def test_luot_cua_ky_nay_khong_cuu_ky_kia(tmp_path):
    # Lượt của tuần TRƯỚC không được làm kỳ tuần này thành «đã chạy».
    tv = _tv(tmp_path, tao=dt.datetime(2026, 12, 7))
    luot = [("a", dt.datetime(2026, 12, 13, 20, 5), 20, 1)]
    assert _muc(_kiem(_so_app(tmp_path, [tv], luot))) == [("a", "2026-12-20 20:00", "lo", 0)]


def test_ky_truoc_khi_tao_va_ky_chua_het_han_khong_xet(tmp_path):
    assert _muc(_kiem(_so_app(tmp_path, [_tv(tmp_path, tao=dt.datetime(2026, 12, 21))], []))) == []
    tep = _so_app(tmp_path / "2", [_tv(tmp_path)], [])
    assert _muc(_kiem(tep, bay_gio=KY + dt.timedelta(hours=29))) == []


def test_tac_vu_tat_hoac_mot_lan_khong_xet(tmp_path):
    mot_lan = {"id": "b", "enabled": True, "fireAt": _ms(KY), "createdAt": _ms(TAO), "filePath": "/khong/co"}
    assert _muc(_kiem(_so_app(tmp_path, [_tv(tmp_path, bat=False, co_tep=False), mot_lan], []))) == []


def test_mat_tep_quy_trinh_bao_do_truoc_ky_ke(tmp_path):
    # Đúng gốc của kỳ 20/12/2026: app trỏ tới SKILL.md không còn trên đĩa. Phải đỏ cả khi chưa kỳ nào đến hạn.
    tep = _so_app(tmp_path, [_tv(tmp_path, tao=BAY_GIO, co_tep=False)], [])
    assert _muc(_kiem(tep)) == [("a", "", "mat_tep", 0)]


def test_ly_do_app_ghi_duoc_dien_giai(tmp_path):
    bo_qua = {"a": [{"at": _ms(KY), "reason": "start_failed", "detail": "task_file_missing"}]}
    kq = _kiem(_so_app(tmp_path, [_tv(tmp_path)], [], recordedPlaceSkips=bo_qua))
    assert "không thấy tệp SKILL.md" in kq["phat_hien"][0]["thong_diep"]
    kq = _kiem(_so_app(tmp_path / "2", [_tv(tmp_path)], [], recordedSkips={"a": [{"at": _ms(KY), "reason": "ly_do_la"}]}))
    assert "ly_do_la" in kq["phat_hien"][0]["thong_diep"]


def _khai(loai: str, **them) -> dict:
    return {"tac_vu": [{"id": "a", "cron": "0 20 * * 0", "tu_ngay": "2026-12-14", "grace_gio": 30, "dau_vet": {"loai": loai, **them}}]}


def _log(goc: Path, luc: str, duoi: str = "(mã 0)") -> None:
    (goc / "l.log").write_text(f"===== {luc} : KẾT THÚC {duoi} =====\n", encoding="utf-8")


def test_da_khai_lo_ky_chi_bao_mot_lan(tmp_path):
    tep = _so_app(tmp_path, [_tv(tmp_path)], [])
    (tep.parent / "l.log").write_text("", encoding="utf-8")
    assert _muc(_kiem(tep, _khai("log-ket-thuc", path="l.log"))) == [("a", "2026-12-20 20:00", "lo", 0)]


def test_da_khai_phien_bi_dung_ma_log_cung_bao_thi_chi_mot_dong(tmp_path):
    tep = _so_app(tmp_path, [_tv(tmp_path)], [("a", KY, 60, None)])
    (tep.parent / "l.log").write_text("", encoding="utf-8")
    assert _muc(_kiem(tep, _khai("log-ket-thuc", path="l.log"))) == [("a", "2026-12-20 20:00", "lo", 0)]


def test_da_khai_log_xong_som_ma_phien_bi_dung_thi_van_bao(tmp_path):
    # Log tháng do SCRIPT ghi ở bước 3; phiên bị dừng ở bước sau thì log vẫn «PASS».
    tep = _so_app(tmp_path, [_tv(tmp_path)], [("a", KY, 60, None)])
    _log(tep.parent, "2026-12-20 20:30:00", "tổng thể=PASS")
    kq = _kiem(tep, _khai("log-ket-thuc", path="l.log"))
    assert _muc(kq) == [("a", "2026-12-20 20:00", "khong_tron", 1)]
    assert "các bước SAU dấu vết" in kq["phat_hien"][0]["thong_diep"]


def test_da_khai_dau_vet_do_chinh_phien_ghi_cuoi_luot_thi_du(tmp_path):
    tep = _so_app(tmp_path, [_tv(tmp_path)], [("a", KY, 60, None)])
    _log(tep.parent, "2026-12-20 20:59:00")
    assert _muc(_kiem(tep, _khai("log-ket-thuc", path="l.log", ghi_boi="tools/ghi_dau_vet_lich.py"))) == []


def test_da_khai_dau_ra_duoc_bu_sau_khi_phien_bi_dung_chi_la_vang(tmp_path):
    tep = _so_app(tmp_path, [_tv(tmp_path)], [("a", KY + dt.timedelta(hours=16), 75, None)])
    (tep.parent / "ds-2026-12-22.md").write_text("x", encoding="utf-8")
    assert _muc(_kiem(tep, _khai("file-ngay", path="ds-{ngay}.md"))) == [("a", "2026-12-20 20:00", "khong_tron", 2)]


def test_da_khai_co_dau_ra_ma_khong_co_phien_lich_khong_phai_lo(tmp_path):
    tep = _so_app(tmp_path, [_tv(tmp_path)], [])
    _log(tep.parent, "2026-12-20 20:59:00")
    assert _muc(_kiem(tep, _khai("log-ket-thuc", path="l.log"))) == []


def test_da_khai_khong_dau_vet_duoc_canh_theo_so_luot(tmp_path):
    kq = _kiem(_so_app(tmp_path, [_tv(tmp_path)], []), _khai("khong-co"))
    assert _muc(kq) == [("a", "2026-12-20 20:00", "lo", 0)]


def test_cron_khong_doc_duoc_la_khong_do_duoc(tmp_path):
    kq = _kiem(_so_app(tmp_path, [_tv(tmp_path, cron="0 20 * * SUN")], []))
    assert _muc(kq) == [] and any("0 20 * * SUN" in x for x in kq["khong_do_duoc"])


@pytest.mark.parametrize("cron, so_ky", [("30 8 * * 1-5", 5), ("0 */6 * * *", 28), ("15 9,21 * * 0", 2), ("0 9-17/4 * * *", 21),
                                         ("0 9 * * *", 7)])
def test_bo_doc_cron_mo_rong(cron, so_ky):
    ky = klm.cac_ky(cron, dt.date(2026, 12, 14), dt.date(2026, 12, 20))
    assert len(ky) == so_ky and ky == sorted(ky)


@pytest.mark.parametrize("cron", ["60 9 * * *", "0 9 * * 9", "0 9 * * */0", "0 9 5-2 * *"])
def test_cron_ngoai_mien_bi_tu_choi(cron):
    with pytest.raises(ValueError):
        klm.cac_ky(cron, dt.date(2026, 12, 14), dt.date(2026, 12, 20))


def test_so_khai_truyen_vao_khong_doc_so_luot_that(tmp_path, monkeypatch):
    monkeypatch.setattr(klm, "so_luot_app", lambda *a, **k: pytest.fail("đọc sổ lượt thật trong ngữ cảnh thử"))
    klm.kiem(hom_nay=BAY_GIO, so_khai={"tac_vu": []}, goc=tmp_path, ban_chay=tmp_path, cau_hinh_app={}, tac_vu_trong_app={})


def test_do_that_co_doc_so_luot(tmp_path, monkeypatch):
    tep = _so_app(tmp_path, [_tv(tmp_path, ma="chua-khai")], [])
    monkeypatch.setenv("EBM_CAU_HINH_LICH_APP", str(tep))
    kq = klm.kiem(hom_nay=BAY_GIO, goc=GOC, ban_chay=tmp_path)
    assert ("chua-khai", "2026-12-20 20:00", "lo", 0) in _muc(kq)
    assert kq["so_app"]["xet_theo_luot"] == 1


def test_phien_hong_hoac_khong_phai_lich_bi_bo_qua(tmp_path):
    tep = _so_app(tmp_path, [_tv(tmp_path)], [("tac-vu-khac", KY, 5, 1)])
    (tep.parent / "local_hong.json").write_text('{"scheduledTaskId": ', encoding="utf-8")
    (tep.parent / "local_thuong.json").write_text(json.dumps({"sessionId": "x", "createdAt": _ms(KY), "completedTurns": 3}),
                                                  encoding="utf-8")
    assert klm.so_luot_app([tep])["a"]["luot"] == []


def test_hom_viec_xep_mat_tep_la_viec_may_lam_duoc():
    tdx = _nap("tu_de_xuat_viec")
    viec, _tt = tdx.phan_loai_lich_nen([{"id": "a", "muc": "mat_tep", "uu": 0, "thong_diep": "m"},
                                        {"id": "a", "muc": "lo", "uu": 0, "thong_diep": "n"}])
    assert [(v[1], "dong_bo_tac_vu_lich.py --ap-dung" in v[3]) for v in viec] == [("🤖", True), ("🛎", False)]


# --- tự chép lại tệp quy trình mà app đang thiếu (dong_bo_tac_vu_lich, mức «mat_tep») -----------------------------------------
dbt = _nap("dong_bo_tac_vu_lich")


def _repo_gia(tmp_path: Path, *ma: str, quyen: dict | None = None) -> Path:
    repo = tmp_path / "repo"
    (repo / "sync").mkdir(parents=True)
    (repo / "sync" / "lich-nen-ky-vong.json").write_text(json.dumps({"tac_vu": [{"id": m} for m in ma]}), encoding="utf-8")
    if quyen is not None:
        (repo / "sync" / "quyen-lich-nen.json").write_text(json.dumps(quyen), encoding="utf-8")
    for m in ma:
        d = repo / "sync" / "scheduled-tasks" / m
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(f"quy trình {m}\n", encoding="utf-8")
    return repo


def test_app_tro_toi_tep_vang_thi_chep_dung_cho(tmp_path):
    repo, dich = _repo_gia(tmp_path, "a", "b"), tmp_path / "moi" / "scheduled-tasks" / "a" / "SKILL.md"
    loai = dbt.phan_loai(repo, tmp_path / "ban-chay-trong", vang={"a": [dich]})
    assert loai == {"a": "mat_tep", "b": "chua_tao"}  # «b» không có trong app: vẫn không tự tạo
    assert dbt.khoi_phuc_tep(repo, loai, {"a": [dich], "b": [tmp_path / "khong-duoc-ghi"]}) == ["a"]
    assert dich.read_text(encoding="utf-8") == "quy trình a\n" and not (tmp_path / "khong-duoc-ghi").exists()


def test_tep_vua_xuat_hien_thi_khong_ghi_de(tmp_path):
    repo, dich = _repo_gia(tmp_path, "a"), tmp_path / "x" / "SKILL.md"
    dich.parent.mkdir()
    dich.write_text("bản bác sĩ vừa sửa", encoding="utf-8")
    assert dbt.khoi_phuc_tep(repo, {"a": "mat_tep"}, {"a": [dich]}) == []
    assert dich.read_text(encoding="utf-8") == "bản bác sĩ vừa sửa"


def test_quyen_chua_du_thi_khong_chep_tep_mat(tmp_path, monkeypatch):
    repo, dich = _repo_gia(tmp_path, "a"), tmp_path / "x" / "SKILL.md"
    monkeypatch.setattr(dbt, "cong_quyen", lambda *a, **k: ("thieu", ["x"]))
    assert dbt.phan_loai(repo, tmp_path, vang={"a": [dich]}) == {"a": "cho_quyen"}
    assert dbt.khoi_phuc_tep(repo, {"a": "mat_tep"}, {"a": [dich]}) == [] and not dich.exists()


def test_main_ap_dung_cuu_tep_ca_khi_thu_muc_ban_chay_vang(tmp_path, monkeypatch, capsys):
    # Thư mục cấu hình vừa đổi: `scheduled-tasks/` chưa tồn tại. Trước 22/12 nhánh này thoát ⚪ «máy không chạy tác vụ lịch».
    repo = _repo_gia(tmp_path, "a")
    tep = _so_app(tmp_path, [_tv(tmp_path, co_tep=False)], [])
    dich = tmp_path / "ban-chay" / "a" / "SKILL.md"
    monkeypatch.setenv("EBM_CAU_HINH_LICH_APP", str(tep))
    monkeypatch.setenv("EBM_TAC_VU_LICH_DIR", str(tmp_path / "ban-chay"))
    monkeypatch.setattr(dbt, "REPO", repo)
    monkeypatch.setattr(sys, "argv", ["x", "--im-khi-on"])
    assert dbt.main() == 1 and not dich.exists()
    monkeypatch.setattr(sys, "argv", ["x", "--ap-dung"])
    assert dbt.main() == 0 and dich.is_file()
    assert "Đã chép lại tệp quy trình" in capsys.readouterr().out
