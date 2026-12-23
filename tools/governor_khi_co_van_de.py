#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RESEARCH GOVERNOR CHẠY KHI CÓ VẤN ĐỀ — thay hai tác vụ lịch Chủ nhật (23/12/2026).

Bác sĩ 23/12/2026: «Research Governor đã được xây dựng để giải quyết vấn đề nên khi có vấn đề phải thực hiện các bước xác
thực và sau đó đưa khuyến nghị tôi xác thực.» ⇒ bỏ `ebm-governor-nghien-cuu-tuan` và `ebm-governor-tu-thi-cong`; công cụ này
thấy DẤU HIỆU thì phóng lượt rà ở nền, hòm việc trình kết quả. Không gọi Claude, không tốn token.

DẤU HIỆU (đủ một là chạy):
  · chưa có lượt nào đọc được (vắng, hỏng, sai khuôn, không đọc được mốc giờ);
  · sổ khoá, phiếu CAPA, sổ cái phê duyệt hoặc `study_meta.json` của một đề tài sửa SAU lượt gần nhất;
  · đề tài thật mới, chưa có trong lượt gần nhất;
  · lượt gần nhất quá hạn `nhip.khi_co_van_de.toi_da_ngay` của hiến chương (mặc định 8 ngày) — số quá cũ không được coi là
    hiện hành, nên đo lại thay vì để hòm việc treo «chưa đo được».

BA BƯỚC: xác thực (lượt `governor_nghien_cuu.py luot --ghi` chỉ gọi lệnh ĐỌC, mỗi kết luận kèm lệnh, mã, băm) → khuyến nghị
(hòm việc làm mới ngay sau lượt; việc 👤 đi qua gói bốn trụ NTD-00) → bác sĩ xác thực. Công cụ này KHÔNG sửa mã hay hồ sơ,
KHÔNG ký, KHÔNG cho qua cổng, KHÔNG gọi `tu-thi-cong`.

Dùng:
    python3 tools/governor_khi_co_van_de.py            # chỉ kiểm: in dấu hiệu
    python3 tools/governor_khi_co_van_de.py --chay     # có dấu hiệu thì chạy lượt rà rồi làm mới hòm việc (vài phút)

Mã thoát: 0 = không có dấu hiệu, hoặc đã rà xong · 1 = có dấu hiệu, chưa rà (chỉ kiểm / đang nghỉ / có lượt khác) ·
2 = không đo được (máy không có repo y khoa hay venv, lượt rà hỏng). Tắt đường tự phóng: EBM_KHONG_TU_RA_GOVERNOR=1.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(__file__).resolve().parents[1]
GOC_MEA = REPO / "medical-ebm-automation"
SCHEMA_LUOT = "ebm.governor_luot/1"
TOI_DA_NGAY = 8
KHOA = Path.home() / ".claude" / "ebm-khoa" / "governor-khi-co-van-de.khoa"
DAU_THU = Path.home() / ".claude" / "ebm-khoa" / "governor-khi-co-van-de.lan-thu"
KHOA_HET_HAN_PHUT = 30       # lượt rà đo thật 21 giây – 5,5 phút; khoá cũ hơn là lượt chết
NGHI_PHUT = 180              # lượt hỏng (hoặc tệp đổi liên tục) không được chạy lại ngay
GIAY_TOI_DA = 25 * 60


def python_venv() -> Path | None:
    """Python của `~/.ebm-venv`; vắng ⇒ None. KHÔNG dùng python3 hệ thống: thiếu `cryptography` thì chữ ký không kiểm được."""
    p = Path.home() / ".ebm-venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return p if p.is_file() else None


def _doc_json(p: Path) -> object:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def toi_da_ngay(goc_mea: Path) -> int:
    """Hạn tuổi của lượt rà theo hiến chương; không đọc được ⇒ mặc định."""
    try:
        v = _doc_json(goc_mea / "config" / "research_governor.json")["nhip"]["khi_co_van_de"]["toi_da_ngay"]  # type: ignore[index]
    except (KeyError, TypeError):
        return TOI_DA_NGAY
    return v if isinstance(v, int) and not isinstance(v, bool) and v > 0 else TOI_DA_NGAY


def _tep_trang_thai(thu_muc: Path) -> list[Path]:
    """Tệp trạng thái của một đề tài mà lượt rà chỉ ĐỌC — sửa sau lượt nghĩa là số của lượt đã cũ."""
    return [thu_muc / "study_meta.json", thu_muc / "approval_ledger.json", thu_muc / "qms" / "SO_KHOA.json",
            *sorted((thu_muc / "qms" / "CAPA").glob("CAPA-*.json"))]


def _doi_sau(thu_muc: Path, moc: float) -> list[str]:
    ra = []
    for p in _tep_trang_thai(thu_muc):
        try:
            if p.stat().st_mtime > moc:
                ra.append(p.relative_to(thu_muc).as_posix())
        except OSError:
            continue
    return ra


def dau_hieu(goc_mea: Path | None = None, bay_gio: dt.datetime | None = None) -> list[str] | None:
    """Các dấu hiệu cần rà. [] = không có vấn đề mới; None = không đo được (máy không có repo y khoa). Thuần đọc."""
    goc_mea = goc_mea or GOC_MEA
    if not (goc_mea / "tools" / "governor_nghien_cuu.py").is_file():
        return None
    kq = _doc_json(goc_mea / "state" / "governor" / "luot-gan-nhat.json")
    if not isinstance(kq, dict) or kq.get("schema") != SCHEMA_LUOT or not isinstance(kq.get("de_tai"), list):
        return ["chưa có lượt rà nào đọc được"]
    try:
        luc = dt.datetime.fromisoformat(str(kq.get("luc")))
    except ValueError:
        return ["lượt rà gần nhất không đọc được mốc giờ"]
    if luc.tzinfo is None:
        luc = luc.replace(tzinfo=dt.timezone.utc)
    ra: list[str] = []
    tuoi = ((bay_gio or dt.datetime.now(dt.timezone.utc)) - luc).total_seconds() / 86400
    han = toi_da_ngay(goc_mea)
    if tuoi > han:
        ra.append(f"lượt rà gần nhất đã {tuoi:.1f} ngày (hạn {han})")
    da_ra = {str(x.get("study")) for x in kq["de_tai"] if isinstance(x, dict)}
    for tm in sorted(p for p in (goc_mea / "exports").glob("*") if p.is_dir()):
        doi = _doi_sau(tm, luc.timestamp())
        if tm.name in da_ra:
            if doi:
                ra.append(f"{tm.name}: {', '.join(doi[:3])}" + (f" (+{len(doi) - 3})" if len(doi) > 3 else "") + " sửa sau lượt rà")
            continue
        meta = _doc_json(tm / "study_meta.json")
        if "study_meta.json" in doi and isinstance(meta, dict) and meta.get("study_kind") != "synthetic_test":
            ra.append(f"{tm.name}: đề tài mới, chưa rà lần nào")
    return ra


def _moi_hon(tep: Path, phut: int, bay_gio: dt.datetime) -> bool:
    try:
        t = dt.datetime.fromtimestamp(tep.stat().st_mtime, dt.timezone.utc)
    except OSError:
        return False
    return bay_gio - t < dt.timedelta(minutes=phut)


def _chay_lenh(lenh: list[str]) -> int:
    env = dict(os.environ, EBM_WORKSPACE_ROOT=str(REPO), PYTHONIOENCODING="utf-8")
    return subprocess.run(lenh, cwd=str(REPO), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL, timeout=GIAY_TOI_DA).returncode


def chay(goc_mea: Path | None = None, bay_gio: dt.datetime | None = None, chay_lenh=_chay_lenh) -> int:
    """Có dấu hiệu ⇒ chạy MỘT lượt rà rồi làm mới hòm việc. Không bao giờ chạy chồng, không chạy lại trong giờ nghỉ."""
    goc_mea = goc_mea or GOC_MEA
    bay_gio = bay_gio or dt.datetime.now(dt.timezone.utc)
    ly_do = dau_hieu(goc_mea, bay_gio)
    if ly_do is None:
        print("⚪ không đo được: máy này không có repo y khoa")
        return 2
    if not ly_do:
        print("🟢 không có dấu hiệu mới — không cần rà")
        return 0
    py = python_venv()
    if py is None:
        print("⚪ không đo được: thiếu ~/.ebm-venv")
        return 2
    if _moi_hon(DAU_THU, NGHI_PHUT, bay_gio):
        print(f"⏳ vừa rà trong {NGHI_PHUT} phút — đợi lượt làm mới sau")
        return 1
    KHOA.parent.mkdir(parents=True, exist_ok=True)
    if KHOA.exists() and not _moi_hon(KHOA, KHOA_HET_HAN_PHUT, bay_gio):
        KHOA.unlink(missing_ok=True)
    try:
        os.close(os.open(str(KHOA), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        print("⏳ đang có lượt rà khác")
        return 1
    try:
        DAU_THU.write_text(bay_gio.isoformat() + "\n", encoding="utf-8", newline="\n")
        ma = chay_lenh([str(py), str(goc_mea / "tools" / "governor_nghien_cuu.py"), "luot", "--ghi"])
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"⚪ lượt rà hỏng: {type(exc).__name__}")
        return 2
    finally:
        KHOA.unlink(missing_ok=True)
    # Mã 0/1/2 của lượt đều đã ghi trạng thái; chỉ nhận là xong khi mốc của lượt mới hơn lúc bắt đầu.
    kq = _doc_json(goc_mea / "state" / "governor" / "luot-gan-nhat.json")
    try:
        xong = dt.datetime.fromisoformat(str(kq["luc"])).timestamp() >= bay_gio.timestamp() - 1  # type: ignore[index]
    except (KeyError, TypeError, ValueError):
        xong = False
    if not xong:
        print(f"⚪ lượt rà không ghi được kết quả (mã {ma})")
        return 2
    print("✓ đã rà — vì: " + " · ".join(ly_do))
    try:
        chay_lenh([sys.executable, str(REPO / "tools" / "hom_viec_mot_cua.py"), "--lam-moi"])
    except (OSError, subprocess.SubprocessError):
        print("⚪ chưa làm mới được hòm việc — phiên sau tự làm mới")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Research Governor chạy khi có vấn đề")
    ap.add_argument("--chay", action="store_true", help="có dấu hiệu thì chạy lượt rà rồi làm mới hòm việc")
    if ap.parse_args(argv).chay:
        return chay()
    ly_do = dau_hieu()
    if ly_do is None:
        print("⚪ không đo được: máy này không có repo y khoa")
        return 2
    print("🟢 không có dấu hiệu mới" if not ly_do else "🟠 cần rà lại, vì:\n" + "\n".join(f"  · {x}" for x in ly_do))
    return 1 if ly_do else 0


if __name__ == "__main__":
    raise SystemExit(main())
