"""tools/day_do_song_cloud.py — Mac tự commit + đẩy ĐÚNG dữ liệu đo sống lên GitHub (14/11/2026).

VÌ SAO: bác sĩ chọn «Một chiều + tự động» — kho chứng cứ ở lại OneDrive (repo công khai, toàn văn có bản quyền), Cloud chỉ
đọc gương tóm tắt qua git. Đo 14/11: 7 tệp đo sống nằm chờ trên Mac 9 ngày vì không gì commit/đẩy. Chốt giữ: chỉ danh sách
trắng được commit (tệp khác để nguyên), rào Cloud/vắng kho/sai nhánh/🔴, không đẩy commit lạ, đẩy lỗi thì lượt sau đẩy tiếp,
và tu_sua_chua có gọi công cụ (không ai gọi thì như không có — BH41).
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


DDS = _nap("dds_20261114", "day_do_song_cloud.py")
ENV = {"HOME": "/tmp"}   # không có CLAUDE_CODE_REMOTE


def _g(cwd: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, encoding="utf-8",
                          check=True).stdout.strip()


def _dung(tmp_path: Path) -> tuple[Path, Path]:
    """Remote trần + bản sao trên nhánh master có sẵn các tệp đo sống đã track + EBM-Dashboards/."""
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "master", str(remote)], check=True)
    may = tmp_path / "may"
    subprocess.run(["git", "clone", "-q", str(remote), str(may)], check=True, capture_output=True)
    _g(may, "config", "user.email", "t@example.invalid")
    _g(may, "config", "user.name", "Kiem thu")
    _g(may, "checkout", "-q", "-b", "master")
    for rel in ("cloud-mirror/trang-thai-chung-cu.json", "data/sources.json", "README.md", "alerts/2026-11-01.md"):
        p = may / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("v1\n", encoding="utf-8")
    _g(may, "add", "-A")
    _g(may, "commit", "-q", "-m", "goc")
    _g(may, "push", "-q", "origin", "master")
    (may / "EBM-Dashboards").mkdir()
    return remote, may


def _chay(may: Path, **kw) -> int:
    kw.setdefault("moi_truong", ENV)
    kw.setdefault("sinh_guong", lambda r, e: 0)
    kw.setdefault("an_toan", lambda r: 0)
    return DDS.chay(may, **kw)


def _doi_do_song(may: Path) -> None:
    (may / "cloud-mirror/trang-thai-chung-cu.json").write_text("v2\n", encoding="utf-8")
    (may / "alerts/2026-11-13.md").write_text("canh bao\n", encoding="utf-8")
    (may / "README.md").write_text("viec do cua phien khac\n", encoding="utf-8")   # NGOÀI danh sách trắng
    (may / "alerts/con").mkdir()
    (may / "alerts/con/khong.md").write_text("x\n", encoding="utf-8")            # lồng sâu — ngoài danh sách


def test_danh_sach_trang():
    assert DDS.thuoc_danh_sach_trang("alerts/2026-11-13.md")
    assert DDS.thuoc_danh_sach_trang("data/sources.json")
    for rel in ("alerts/con/khong.md", "alerts/2026-11-13.txt", "README.md", "EBM-Dashboards/WebDashboard_x.html",
                "toan_van_oa/PMID-1_CHR.html", "cloud-mirror/khac.json"):
        assert not DDS.thuoc_danh_sach_trang(rel), rel


def test_ap_dung_chi_commit_danh_sach_trang_roi_day(tmp_path):
    remote, may = _dung(tmp_path)
    _doi_do_song(may)
    assert _chay(may, ap_dung=True) == 0
    tep = _g(remote, "show", "--name-only", "--format=", "master").split()
    assert sorted(tep) == ["alerts/2026-11-13.md", "cloud-mirror/trang-thai-chung-cu.json"], tep
    con = _g(may, "status", "--porcelain")
    assert "README.md" in con and "alerts/con/" in con, "tệp ngoài danh sách trắng phải ĐỂ NGUYÊN, chưa commit"


def test_khong_cuon_tep_phien_khac_da_stage(tmp_path):
    """16/12/2026: lượt nền chạy song song phiên khác — tệp người khác đã `git add` (vd `tu_keo_repo` nhận tệp giống từng
    byte trước khi tua nhanh) KHÔNG được lọt vào commit đo sống, và vẫn ở nguyên trong chỉ mục."""
    remote, may = _dung(tmp_path)
    _doi_do_song(may)
    _g(may, "add", "--", "README.md")
    assert _chay(may, ap_dung=True) == 0
    tep = _g(remote, "show", "--name-only", "--format=", "master").split()
    assert sorted(tep) == ["alerts/2026-11-13.md", "cloud-mirror/trang-thai-chung-cu.json"], tep
    assert "M  README.md" in _g(may, "status", "--porcelain"), "tệp phiên khác đã stage phải còn nguyên trong chỉ mục"


def test_chay_thu_khong_ghi_gi(tmp_path):
    remote, may = _dung(tmp_path)
    _doi_do_song(may)
    truoc = _g(remote, "rev-parse", "master")
    assert _chay(may, ap_dung=False) == 1
    assert _g(remote, "rev-parse", "master") == truoc
    assert _g(may, "rev-parse", "HEAD") == truoc


def test_rao_cloud_vang_kho_sai_nhanh_va_an_toan_do(tmp_path):
    remote, may = _dung(tmp_path)
    _doi_do_song(may)
    truoc = _g(may, "rev-parse", "HEAD")
    assert _chay(may, ap_dung=True, moi_truong={"CLAUDE_CODE_REMOTE": "true"}) == 0
    assert _chay(may, ap_dung=True, dash=tmp_path / "khong_co") == 0
    assert _chay(may, ap_dung=True, an_toan=lambda r: 2) == 2
    _g(may, "checkout", "-q", "-b", "nhanh-khac")
    assert _chay(may, ap_dung=True) == 2
    assert _g(may, "rev-parse", "HEAD") == truoc, "mọi rào phải dừng TRƯỚC khi commit"


def test_khong_day_commit_la(tmp_path):
    remote, may = _dung(tmp_path)
    (may / "README.md").write_text("sua ma\n", encoding="utf-8")
    _g(may, "commit", "-qam", "commit cua bac si")
    truoc = _g(remote, "rev-parse", "master")
    (may / "data/sources.json").write_text("v2\n", encoding="utf-8")
    assert _chay(may, ap_dung=True) == 2
    assert _g(remote, "rev-parse", "master") == truoc


def test_day_loi_thi_giu_commit_luot_sau_day_tiep(tmp_path):
    remote, may = _dung(tmp_path)
    (may / "data/sources.json").write_text("v2\n", encoding="utf-8")
    url = _g(may, "remote", "get-url", "origin")
    # fetch vẫn chạy được nhưng push bị từ chối: remote chỉ-đọc qua pushurl hỏng
    _g(may, "remote", "set-url", "--push", "origin", str(tmp_path / "khong-ton-tai.git"))
    assert _chay(may, ap_dung=True) == 1
    assert _g(may, "status", "--porcelain") == "", "commit phải được giữ cục bộ"
    _g(may, "remote", "set-url", "--push", "origin", url)
    assert _chay(may, ap_dung=False) == 1, "commit đo sống chưa đẩy phải được báo"
    assert _chay(may, ap_dung=True) == 0
    assert _g(remote, "rev-parse", "master") == _g(may, "rev-parse", "HEAD")


def test_tu_sua_chua_goi_cong_cu():
    """16/12/2026: hook SessionStart chỉ có 60 giây mà sinh gương mất 73,8 giây ⇒ tu_sua_chua phải gọi `--phong-nen` (đẩy ở
    nền), KHÔNG gọi `--ap-dung` đồng bộ (bị cắt trước khi commit — 15 ngày không lượt nào đẩy được, 29/11–16/12)."""
    ts = (REPO / "tools" / "tu_sua_chua.py").read_text(encoding="utf-8")
    dong = [d for d in ts.splitlines() if "day_do_song_cloud.py" in d and not d.lstrip().startswith("#")]
    assert any('"--phong-nen"' in d for d in dong) and any('"--im-khi-on"' in d for d in dong), dong
    assert not any('"--ap-dung"' in d for d in dong), "gọi --ap-dung đồng bộ trong hook 60 giây sẽ bị cắt: " + repr(dong)


def test_phong_nen_chi_khi_co_viec_va_giu_khoa(tmp_path):
    _remote, may = _dung(tmp_path)
    khoa = tmp_path / "khoa" / "dds.khoa"
    da_phong: list[list[str]] = []
    # không có việc ⇒ không phóng, không giữ khoá
    assert DDS.phong_nen(may, spawner=da_phong.append, tep_khoa=khoa, moi_truong=ENV) == "khong_viec"
    assert da_phong == [] and not khoa.exists()
    _doi_do_song(may)
    assert DDS.phong_nen(may, spawner=da_phong.append, tep_khoa=khoa, moi_truong=ENV) == "da_phong"
    assert len(da_phong) == 1 and da_phong[0][-3:] == ["--ap-dung", "--im-khi-on", "--trong-nen"] and khoa.exists()
    # đang có lượt nền giữ khoá ⇒ không phóng chồng
    assert DDS.phong_nen(may, spawner=da_phong.append, tep_khoa=khoa, moi_truong=ENV) == "dang_chay"
    assert len(da_phong) == 1
    # khoá quá hạn (lượt nền chết) ⇒ lấy lại được
    import os
    cu = khoa.stat().st_mtime - DDS.HAN_KHOA_GIAY - 5
    os.utime(khoa, (cu, cu))
    assert DDS.phong_nen(may, spawner=da_phong.append, tep_khoa=khoa, moi_truong=ENV) == "da_phong"
    # Cloud ⇒ không làm gì
    assert DDS.phong_nen(may, spawner=da_phong.append, tep_khoa=tmp_path / "k2",
                         moi_truong={"CLAUDE_CODE_REMOTE": "true"}) == "cloud"


def test_phong_nen_loi_tao_tien_trinh_nha_khoa(tmp_path):
    _remote, may = _dung(tmp_path)
    _doi_do_song(may)
    khoa = tmp_path / "dds.khoa"

    def hong(_lenh):
        raise OSError("khong tao duoc")
    assert DDS.phong_nen(may, spawner=hong, tep_khoa=khoa, moi_truong=ENV) == "loi_phong"
    assert not khoa.exists()


def test_luot_nen_day_ghi_ket_qua_va_luon_nha_khoa(tmp_path):
    remote, may = _dung(tmp_path)
    _doi_do_song(may)
    khoa = tmp_path / "dds.khoa"
    kq = tmp_path / "state" / "kq.json"
    assert DDS.lay_khoa(khoa)
    ma = DDS.chay_trong_nen(may, tep_khoa=khoa, tep_ket_qua=kq, moi_truong=ENV, sinh_guong=lambda r, e: 0,
                            an_toan=lambda r: 0)
    assert ma == 0 and not khoa.exists()
    assert DDS.doc_ket_qua(kq)["ma"] == 0
    assert _g(remote, "rev-parse", "master") == _g(may, "rev-parse", "HEAD")
    # lượt nền văng lỗi ⇒ vẫn ghi kết quả + nhả khoá (không để khoá treo 30 phút, không im lặng)
    assert DDS.lay_khoa(khoa)

    def vang(_r, _e):
        raise RuntimeError("guong hong")
    _doi_do_song_lai = may / "cloud-mirror/trang-thai-chung-cu.json"
    _doi_do_song_lai.write_text("v3\n", encoding="utf-8")
    ma2 = DDS.chay_trong_nen(may, tep_khoa=khoa, tep_ket_qua=kq, moi_truong=ENV, sinh_guong=vang, an_toan=lambda r: 0)
    assert ma2 == 99 and not khoa.exists()
    d = DDS.doc_ket_qua(kq)
    assert d["ma"] == 99 and "guong hong" in d["dau_ra"]


def test_kiem_bao_luot_nen_hong(tmp_path, capsys):
    kq = tmp_path / "kq.json"
    DDS.ghi_ket_qua(3, "🔴 hook pre-commit chặn commit dữ liệu đo sống", kq)
    DDS._bao_luot_nen_hong(kq)
    assert "mã 3" in capsys.readouterr().out
    DDS.ghi_ket_qua(0, "ok", kq)
    DDS._bao_luot_nen_hong(kq)
    assert capsys.readouterr().out == ""


# ─────────── 16/12/2026: tua nhanh hỏng ⇒ tự đặt lại commit đo sống lên origin/master ───────────
# Sự cố: lượt nền tạo commit cục bộ `chore(do-song)` rồi lỡ lần đẩy vì origin vừa gộp PR mới ⇒ master rẽ nhánh, MỌI lượt
# sau dừng ở `merge --ff-only` (mã 2), cây chính tụt 15 commit, phiên điều phối phải `rebase --autostash` bằng tay.
# Mỗi kịch bản nhận MÔ-ĐUN làm tham số để phần đột biến bên dưới chạy lại đúng kịch bản trên bản mã bị đột biến.

def _commit_do_song_cuc_bo(may: Path, noi_dung: str = "v2\n") -> str:
    (may / "cloud-mirror/trang-thai-chung-cu.json").write_text(noi_dung, encoding="utf-8")
    _g(may, "commit", "-q", "-m", "chore(do-song): guong Cloud (tu dong)", "--", "cloud-mirror/trang-thai-chung-cu.json")
    return _g(may, "rev-parse", "HEAD")


def _gop_pr_tren_origin(tmp_path: Path, remote: Path, sua: dict[str, str], ten: str = "pr") -> str:
    """Một bản sao khác đẩy commit lên origin (mô phỏng PR vừa gộp) — remote là thư mục cục bộ, không mạng."""
    khac = tmp_path / f"khac-{ten}"
    subprocess.run(["git", "clone", "-q", str(remote), str(khac)], check=True, capture_output=True)
    _g(khac, "config", "user.email", "pr@example.invalid")
    _g(khac, "config", "user.name", "PR")
    for rel, nd in sua.items():
        p = khac / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(nd, encoding="utf-8")
    _g(khac, "add", "-A")
    _g(khac, "commit", "-q", "-m", f"Merge {ten}")
    _g(khac, "push", "-q", "origin", "master")
    return _g(khac, "rev-parse", "HEAD")


def _dung_ket(tmp_path: Path) -> tuple[Path, Path, str, str]:
    """Trạng thái KẸT thật: master cục bộ có 1 commit đo sống chưa đẩy, origin vừa có PR mới ⇒ tua nhanh hỏng."""
    remote, may = _dung(tmp_path)
    (may / "ghi-chu.txt").write_text("goc\n", encoding="utf-8")
    _g(may, "add", "ghi-chu.txt")
    _g(may, "commit", "-q", "-m", "them ghi chu")
    _g(may, "push", "-q", "origin", "master")
    cu = _commit_do_song_cuc_bo(may)
    pr = _gop_pr_tren_origin(tmp_path, remote, {"README.md": "pr moi\n", "tools/moi.py": "X = 1\n"})
    _g(may, "fetch", "-q", "origin")
    kq = subprocess.run(["git", "-C", str(may), "merge", "--ff-only", "-q", "origin/master"], capture_output=True)
    assert kq.returncode != 0, "kịch bản phải tái hiện đúng trạng thái kẹt: tua nhanh hỏng"
    return remote, may, cu, pr


def _chay_mod(M, may: Path, **kw) -> int:
    kw.setdefault("moi_truong", ENV)
    kw.setdefault("sinh_guong", lambda r, e: 0)
    kw.setdefault("an_toan", lambda r: 0)
    return M.chay(may, **kw)


def _kb_dat_lai_roi_day(M, tmp_path: Path) -> None:
    remote, may, cu, pr = _dung_ket(tmp_path)
    # phiên khác đang dở: một tệp ĐÃ STAGE ngoài danh sách trắng; gương lại vừa sinh mới (bẩn); cảnh báo mới chưa track
    (may / "ghi-chu.txt").write_text("viec do da stage\n", encoding="utf-8")
    _g(may, "add", "ghi-chu.txt")
    (may / "cloud-mirror/trang-thai-chung-cu.json").write_text("v3\n", encoding="utf-8")
    (may / "alerts/2026-12-16.md").write_text("canh bao\n", encoding="utf-8")
    assert _chay_mod(M, may, ap_dung=True) == 0
    dau = _g(remote, "rev-parse", "master")
    assert dau == _g(may, "rev-parse", "HEAD"), "master cục bộ phải trùng origin sau khi đẩy"
    lich_su = _g(remote, "rev-list", "master").split()
    assert pr in lich_su, "commit PR trên origin phải còn nguyên (đặt lại, không ghi đè)"
    assert cu not in lich_su, "commit cũ phải được dựng lại trên origin, không đẩy nguyên bản rẽ nhánh"
    loi_nhan = _g(remote, "log", "--format=%s", f"{pr}..master").splitlines()
    assert len(loi_nhan) == 2 and loi_nhan[1] == "chore(do-song): guong Cloud (tu dong)", loi_nhan
    assert _g(remote, "show", "master:README.md") == "pr moi"
    assert _g(remote, "show", "master:cloud-mirror/trang-thai-chung-cu.json") == "v3"
    da_day = set(_g(remote, "diff", "--name-only", pr, "master").split())
    assert da_day == {"cloud-mirror/trang-thai-chung-cu.json", "alerts/2026-12-16.md"}, da_day
    assert (may / "README.md").read_text(encoding="utf-8").strip() == "pr moi", "cây làm việc phải nhận tệp origin đổi"
    assert (may / "tools/moi.py").is_file()
    assert "M  ghi-chu.txt" in _g(may, "status", "--porcelain"), "tệp phiên khác đã stage phải còn nguyên trong chỉ mục"
    assert (may / "ghi-chu.txt").read_text(encoding="utf-8").strip() == "viec do da stage"


def _kb_commit_la_van_dung(M, tmp_path: Path) -> None:
    remote, may, _cu, pr = _dung_ket(tmp_path)
    (may / "ghi-chu.txt").write_text("bac si sua\n", encoding="utf-8")
    _g(may, "commit", "-q", "-m", "commit cua bac si", "--", "ghi-chu.txt")   # tệp origin KHÔNG đổi
    truoc = _g(may, "rev-parse", "HEAD")
    assert _chay_mod(M, may, ap_dung=True) == 2
    assert _g(may, "rev-parse", "HEAD") == truoc, "có commit lạ chưa đẩy ⇒ không được dời master"
    assert _g(remote, "rev-parse", "master") == pr, "không được đẩy gì"
    assert (may / "README.md").read_text(encoding="utf-8").strip() == "v1", "cây làm việc giữ nguyên"


def _kb_origin_doi_cung_tep_do_song(M, tmp_path: Path) -> None:
    remote, may = _dung(tmp_path)
    (may / "data/sources.json").write_text("so nguon may\n", encoding="utf-8")
    _g(may, "commit", "-q", "-m", "chore(do-song): so nguon", "--", "data/sources.json")
    truoc = _g(may, "rev-parse", "HEAD")
    pr = _gop_pr_tren_origin(tmp_path, remote, {"data/sources.json": "PR them nguon moi\n", "README.md": "pr\n"})
    assert _chay_mod(M, may, ap_dung=True) == 2
    assert _g(may, "rev-parse", "HEAD") == truoc
    assert _g(remote, "rev-parse", "master") == pr
    assert _g(remote, "show", "master:data/sources.json") == "PR them nguon moi", "thay đổi của PR không được bị ghi đè"


def _kb_origin_da_co_dung_noi_dung(M, tmp_path: Path) -> None:
    remote, may = _dung(tmp_path)
    _commit_do_song_cuc_bo(may, "v2\n")
    pr = _gop_pr_tren_origin(tmp_path, remote, {"cloud-mirror/trang-thai-chung-cu.json": "v2\n", "README.md": "pr\n"})
    assert _chay_mod(M, may, ap_dung=True) == 0
    assert _g(may, "rev-parse", "HEAD") == pr == _g(remote, "rev-parse", "master"), "commit rỗng phải bị bỏ như rebase"
    assert _g(may, "status", "--porcelain") == ""


def _kb_tep_ban_trung_tep_origin(M, tmp_path: Path) -> None:
    remote, may, cu, pr = _dung_ket(tmp_path)
    (may / "README.md").write_text("phien khac dang sua\n", encoding="utf-8")   # chưa commit, origin cũng đổi tệp này
    _g(may, "add", "ghi-chu.txt")
    assert _chay_mod(M, may, ap_dung=True) == 2
    assert _g(may, "rev-parse", "HEAD") == cu
    assert _g(remote, "rev-parse", "master") == pr
    assert (may / "README.md").read_text(encoding="utf-8").strip() == "phien khac dang sua", "không ghi đè việc dở"
    assert _g(may, "diff", "--cached", "--name-only") == "", "chỉ mục thật không bị đụng"


def test_tua_nhanh_hong_dat_lai_commit_do_song_roi_day(tmp_path):
    _kb_dat_lai_roi_day(DDS, tmp_path)


def test_tua_nhanh_hong_co_commit_la_van_dung_ma_2(tmp_path):
    _kb_commit_la_van_dung(DDS, tmp_path)


def test_tua_nhanh_hong_origin_doi_cung_tep_do_song_thi_dung(tmp_path):
    _kb_origin_doi_cung_tep_do_song(DDS, tmp_path)


def test_tua_nhanh_hong_origin_da_co_dung_noi_dung_thi_bo_commit_rong(tmp_path):
    _kb_origin_da_co_dung_noi_dung(DDS, tmp_path)


def test_tua_nhanh_hong_tep_ban_trung_tep_origin_thi_dung(tmp_path):
    _kb_tep_ban_trung_tep_origin(DDS, tmp_path)


def _kb_kiem_cay_fail_closed(M, tmp_path: Path) -> None:
    """Cây dựng lại mà khác origin ở tệp ngoài danh sách của mình (hoặc khác HEAD cũ ở tệp origin không đổi) ⇒ báo lỗi."""
    remote, may, cu, pr = _dung_ket(tmp_path)
    assert M.kiem_cay_dat_lai(may, cu, pr, cu, {"cloud-mirror/trang-thai-chung-cu.json"}, {"README.md", "tools/moi.py"})
    assert M.kiem_cay_dat_lai(may, cu, pr, pr, {"README.md"}, set())
    # cây đúng (chỉ khác origin ở tệp của mình, chỉ khác HEAD cũ ở tệp origin đổi) ⇒ đạt
    assert M.kiem_cay_dat_lai(may, cu, pr, pr, set(), {"README.md", "tools/moi.py", "cloud-mirror/trang-thai-chung-cu.json"}) == ""


def test_kiem_cay_dat_lai_fail_closed(tmp_path):
    _kb_kiem_cay_fail_closed(DDS, tmp_path)


# ─────────── ĐỘT BIẾN (§0.8 CLAUDE.md): mỗi mục đổi ĐÚNG MỘT đoạn mã thi hành ⇒ kịch bản tương ứng PHẢI đỏ ───────────
_NGUON = (REPO / "tools" / "day_do_song_cloud.py").read_text(encoding="utf-8")

_DOT_BIEN = [
    ("bo-dat-lai-khi-tua-nhanh-hong", "da_dat, ly_do = dat_lai_len_origin(repo)", 'da_dat, ly_do = False, "dot bien"',
     _kb_dat_lai_roi_day),
    ("bo-chan-commit-la", "if len(cha) != 1 or not tep or not all(thuoc_danh_sach_trang(t) for t in tep):",
     "if len(cha) != 1 or not tep:", _kb_commit_la_van_dung),
    ("bo-chan-trung-tep-do-song", "    if trung:\n", "    if False:\n", _kb_origin_doi_cung_tep_do_song),
    ("coi-noi-dung-khop-la-xung-dot", "trung = sorted((tep_minh & tep_ho) - da_khop)", "trung = sorted(tep_minh & tep_ho)",
     _kb_origin_da_co_dung_noi_dung),
    ("doi-cay-bang-reset-ghi-de", '"read-tree", "-m", "-u", cu, cha_moi)', '"read-tree", "--reset", "-u", cha_moi)',
     _kb_tep_ban_trung_tep_origin),
    ("doi-cay-bang-reset-mat-stage", '"read-tree", "-m", "-u", cu, cha_moi)', '"read-tree", "--reset", "-u", cha_moi)',
     _kb_dat_lai_roi_day),
    ("bo-kiem-cay-fail-closed", "    if la_voi_origin or la_voi_cu:\n", "    if False:\n", _kb_kiem_cay_fail_closed),
]


def _nap_dot_bien(cu: str, moi: str):
    import types
    assert _NGUON.count(cu) == 1, f"SỔ LỆCH: đoạn «{cu}» phải khớp ĐÚNG MỘT chỗ — sửa mục đột biến cùng lúc sửa chốt"
    mod = types.ModuleType("dds_dot_bien")
    mod.__file__ = str(REPO / "tools" / "day_do_song_cloud.py")
    exec(compile(_NGUON.replace(cu, moi), mod.__file__, "exec"), mod.__dict__)   # noqa: S102 — mã của chính repo
    return mod


@pytest.mark.parametrize("cu, moi, kich_ban", [(c, m, k) for _t, c, m, k in _DOT_BIEN], ids=[t for t, *_ in _DOT_BIEN])
def test_dot_bien_bi_bat_dung_cho(tmp_path, cu, moi, kich_ban):
    (tmp_path / "goc").mkdir()
    (tmp_path / "dot-bien").mkdir()
    kich_ban(DDS, tmp_path / "goc")                      # bản gốc xanh (đột biến cần nền xanh)
    with pytest.raises(AssertionError):
        kich_ban(_nap_dot_bien(cu, moi), tmp_path / "dot-bien")
