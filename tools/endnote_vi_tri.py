#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""endnote_vi_tri.py — ĐƯA thư viện EndNote RA KHỎI thư mục đồng bộ và giữ BẢN DỰ PHÒNG MỘT CHIỀU trên đám mây (24/12/2026).

Vì sao có (bác sĩ 24/12/2026: «Vấn đề kết nối Endnote vẫn cha hoàn thiện,vẫn bị lỗi;Hãy giải quyết triệt để vấn đề này»). Nhật ký
hệ thống ngày 24/12/2026 bắt được đúng lúc hỏng: 15:54:37 EndNote mở giao dịch nhập (tệp nhật ký `sdb.nal`); OneDrive tải chính tệp
ấy lên, rồi 15:54:41 chép bản đã tải ĐÈ NGƯỢC lại lên đĩa giữa giao dịch; EndNote báo «Database error», 17 bài không vào. Chờ rảnh,
đọc bản chép, chặn khi kẹt (BH177, BH190, BH191) chỉ giảm số lần trúng, không bỏ được nguyên nhân: tệp cơ sở dữ liệu đang mở nằm
trong thư mục đồng bộ. Tài liệu EndNote 2025: không đặt thư viện đang dùng trong bất kỳ thư mục đồng bộ nào.

Lệnh:
  python3 tools/endnote_vi_tri.py kiem                       # thư viện đang ở đâu, bản dự phòng cũ bao lâu (chỉ đọc)
  python3 tools/endnote_vi_tri.py chuyen [--den THƯ_MỤC]     # chạy KHÔ: in kế hoạch; thêm --ap-dung mới làm (EndNote phải ĐÃ THOÁT)
  python3 tools/endnote_vi_tri.py du-phong [--ap-dung]       # chép phần đổi sang bản dự phòng; --neu-can: chỉ khi đổi và đã đủ 12 giờ
  python3 tools/endnote_vi_tri.py --kiem | --phong-nen       # khuôn `tu_sua_chua.py`: mã 1 khi tới kỳ dự phòng · phóng ở nền

Bất biến:
  • KHÔNG xoá gì. Bản cũ trong OneDrive được đổi chỗ vào `DU-PHONG/` và thành bản dự phòng; tệp biến khỏi thư viện vẫn còn ở đó.
  • Chỉ chép khi EndNote rảnh (`endnote_suc_khoe.do_ranh`); tệp cơ sở dữ liệu chép ra chỗ tạm, so lại dấu gốc rồi mới thay.
  • Số bản ghi tụt quá 10% so với lần dự phòng trước ⇒ DỪNG, giữ bản dự phòng cũ (KN-03).
  • Đổi cấu hình `~/.ebm-endnote.json` chỉ sau khi bản mới khớp số tệp, cỡ, băm hai cơ sở dữ liệu và `quick_check` lành.

Mã thoát: 0 xong/ổn · 1 có việc (còn trong thư mục đồng bộ, dự phòng quá hạn) · 2 từ chối hoặc không đo được.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

DAY = Path(__file__).resolve().parent
CAU_HINH = Path.home() / ".ebm-endnote.json"
DICH_MAC_DINH = Path.home() / "EndNote-EBM"
TEN_DU_PHONG = "DU-PHONG"
BIEN_NHAN = "BIEN-NHAN-DU-PHONG.json"
GHI_CHU = "DOC-TRUOC.txt"
KHOA_NEN = Path.home() / ".ebm-endnote-du-phong.khoa"
CHU_KY_GIO = 12          # hai lần dự phòng cách nhau ít nhất chừng này
HAN_DU_PHONG_GIO = 48    # thư viện đã đổi mà bản dự phòng cũ hơn ⇒ báo
TY_LE_TOI_THIEU = 0.9
# Tệp giao dịch của SQLite (`sdb.nal`, nhật ký tổng `sdb.9xx`): rác của phiên cũ, không thuộc thư viện.
_TEP_GIAO_DICH = re.compile(r"^[sp]db\.(nal|9[0-9A-Fa-f]{2})$")
CSDL = ("sdb.eni", "pdb.eni")
LOI_GHI_CHU = (
    "Đây là BẢN DỰ PHÒNG một chiều của thư viện EndNote, máy tự chép từ thư viện đang dùng.\n"
    "Đừng mở trực tiếp bằng EndNote: thư viện mở trong OneDrive sẽ gặp lỗi «Database error».\n"
    "Muốn khôi phục: chép cả tệp .enl lẫn thư mục .Data ra một thư mục ngoài OneDrive rồi mới mở.\n")


class TuChoi(RuntimeError):
    """Điều kiện an toàn chưa đủ — không làm gì."""


def _sk():
    sp = importlib.util.spec_from_file_location("_sk_evt", DAY / "endnote_suc_khoe.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def doc_cau_hinh(tep: Path | None = None) -> dict:
    tep = tep or CAU_HINH
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise TuChoi(f"không đọc được cấu hình {tep}: {type(e).__name__}") from e
    if not isinstance(d, dict) or not str(d.get("thu_vien") or "").endswith(".enl"):
        raise TuChoi(f"cấu hình {tep} chưa khai thư viện .enl")
    return d


def _ghi_json(tep: Path, d: dict) -> None:
    tam = tep.with_name(f"{tep.name}.tam-{os.getpid()}")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tam, tep)


def _bam(tep: Path) -> str:
    h = hashlib.sha256()
    with open(tep, "rb") as f:
        for khoi in iter(lambda: f.read(1 << 20), b""):
            h.update(khoi)
    return h.hexdigest()


def _chep(nguon: Path, dich: Path) -> None:
    """Chép giữ giờ sửa. macOS: nhân bản APFS (`cp -c`, không tốn đĩa); không được thì chép thường."""
    if sys.platform == "darwin":
        r = subprocess.run(["cp", "-c", "-p", str(nguon), str(dich)], capture_output=True)
        if r.returncode == 0:
            return
    shutil.copy2(nguon, dich)


def liet_ke(thu_vien: Path) -> dict[str, tuple[int, int]]:
    """{đường dẫn tương đối: (cỡ, giờ sửa ns)} của `.enl` và mọi tệp trong `.Data`, bỏ tệp giao dịch và `.DS_Store`."""
    goc = thu_vien.parent
    ra = {}
    for p in [thu_vien, *sorted(thu_vien.with_suffix(".Data").rglob("*"))]:
        if p.name == ".DS_Store" or _TEP_GIAO_DICH.match(p.name) or not p.is_file():
            continue
        st = p.stat()
        ra[p.relative_to(goc).as_posix()] = (st.st_size, st.st_mtime_ns)
    return ra


def so_ban_ghi(thu_vien: Path, sk) -> int:
    """Số bản ghi của thư viện, sau khi kiểm cấu trúc lành. Đọc qua `endnote_suc_khoe` (bản chép tạm; có bảng so sánh chữ riêng của
    EndNote mà `quick_check` cần). Hỏng cấu trúc ⇒ TuChoi."""
    loi = sk.kiem_cau_truc(thu_vien, 3)
    if loi:
        raise TuChoi(f"cơ sở dữ liệu của {thu_vien.name} hỏng cấu trúc: {str(loi[0])[:100]}")
    return sk.dem_ban_ghi(thu_vien)["trong_thu_vien"]


def endnote_dang_chay() -> bool:
    """Có tiến trình ứng dụng EndNote không (chỉ đọc danh sách tiến trình). Không đo được ⇒ coi như ĐANG chạy."""
    if sys.platform != "darwin":
        return True
    r = subprocess.run(["pgrep", "-f", r"/EndNote[^/]*\.app/Contents/MacOS/"], capture_output=True, text=True)
    return r.returncode != 1


def ke_hoach(den: Path, *, cau_hinh: Path | None = None, sk=None, dang_chay=None) -> dict:
    """Đo điều kiện chuyển, không ghi gì. Khoá `chan` rỗng ⇒ chuyển được."""
    sk = sk or _sk()
    ch = doc_cau_hinh(cau_hinh)
    tv = Path(ch["thu_vien"])
    moi = den.expanduser() / tv.name
    chan: list[str] = []
    if not tv.is_file() or not sk.sdb(tv).is_file():
        raise TuChoi(f"không thấy thư viện {tv}")
    noi = sk.vi_tri_dong_bo(tv)
    if noi is None:
        chan.append("thư viện đã nằm ngoài thư mục đồng bộ — không cần chuyển")
    if sk.vi_tri_dong_bo(moi) or _trong_desktop_documents(moi):
        chan.append(f"đích {moi.parent} cũng có thể bị đồng bộ — chọn thư mục khác")
    if moi.exists() or moi.with_suffix(".Data").exists():
        chan.append(f"đích đã có sẵn {moi.name}")
    if (dang_chay or endnote_dang_chay)():
        chan.append("EndNote đang mở — thoát hẳn EndNote (⌘Q) rồi chạy lại")
    if sk.tep_nhat_ky(tv).exists():
        chan.append("thư viện còn giao dịch ghi dở (sdb.nal) — mở lại EndNote cho nó tự dọn rồi thoát")
    if sk.ban_sao_xung_dot(tv):
        chan.append("thư viện có bản sao xung đột đồng bộ — xử lý trước")
    thieu = sk.tep_chua_tai(tv)
    if thieu:
        chan.append(f"{thieu} tệp chỉ còn trên mây — tải về trước")
    ds = liet_ke(tv)
    can = sum(c for c, _ in ds.values())
    cha = next(p for p in [moi.parent, *moi.parent.parents] if p.exists())
    if shutil.disk_usage(cha).free < can + (5 << 30):
        chan.append(f"đĩa không đủ chỗ cho {can / (1 << 30):.1f} GiB và 5 GiB dự trữ")
    return {"cu": tv, "moi": moi, "noi": noi, "so_tep": len(ds), "byte": can, "du_phong": tv.parent / TEN_DU_PHONG,
            "kho_tom_tat": tv.parent / "TomTatChungCu", "chan": chan, "cau_hinh": ch}


def _trong_desktop_documents(p: Path) -> bool:
    """~/Desktop, ~/Documents: iCloud có thể đồng bộ hai thư mục này mà không ai biết (đo 19/10/2026)."""
    nha = Path.home()
    return any(p.is_relative_to(nha / t) for t in ("Desktop", "Documents"))


def chuyen(den: Path, *, cau_hinh: Path | None = None, sk=None, dang_chay=None, in_ra=print) -> dict:
    """Nhân bản thư viện ra ngoài thư mục đồng bộ, kiểm, đổi cấu hình, rồi dời bản cũ vào `DU-PHONG/`. Không xoá gì."""
    sk = sk or _sk()
    tep_ch = cau_hinh or CAU_HINH
    kh = ke_hoach(den, cau_hinh=tep_ch, sk=sk, dang_chay=dang_chay)
    if kh["chan"]:
        raise TuChoi("; ".join(kh["chan"]))
    cu, moi = kh["cu"], kh["moi"]
    if kh["du_phong"].exists():
        raise TuChoi(f"đã có {kh['du_phong']} — kiểm tay trước")
    truoc = liet_ke(cu)
    moi.parent.mkdir(parents=True, exist_ok=True)
    for rel in truoc:
        d = moi.parent / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        _chep(cu.parent / rel, d)
    in_ra(f"  đã nhân bản {len(truoc)} tệp")
    if liet_ke(cu) != truoc or sk.tep_nhat_ky(cu).exists():
        raise TuChoi(f"thư viện cũ đổi trong lúc chép — bản mới ở {moi.parent} chưa dùng được, cấu hình chưa đổi")
    sau = liet_ke(moi)
    if {k: v[0] for k, v in sau.items()} != {k: v[0] for k, v in truoc.items()}:
        raise TuChoi("bản mới lệch số tệp hoặc cỡ tệp — cấu hình chưa đổi")
    for ten in (cu.name, *(f"{cu.stem}.Data/sdb/{t}" for t in CSDL)):
        if ten in truoc and _bam(cu.parent / ten) != _bam(moi.parent / ten):
            raise TuChoi(f"{ten}: băm bản mới khác bản cũ — cấu hình chưa đổi")
    so = so_ban_ghi(moi, sk)
    in_ra(f"  khớp số tệp, cỡ, băm; cấu trúc lành; {so} bản ghi")
    luu = tep_ch.with_name(f"{tep_ch.name}.truoc-chuyen-{datetime.now():%Y%m%d-%H%M%S}")
    shutil.copy2(tep_ch, luu)
    dp = kh["du_phong"]
    ch = dict(kh["cau_hinh"], thu_vien=str(moi), kho_tom_tat=str(kh["kho_tom_tat"]), du_phong=str(dp))
    _ghi_json(tep_ch, ch)
    # Dời bản cũ SAU khi cấu hình đã trỏ sang bản mới. Dời trong cùng ổ và cùng thư mục đồng bộ = đổi tên, không tải lại.
    dp.mkdir()
    os.replace(cu, dp / cu.name)
    os.replace(cu.with_suffix(".Data"), dp / f"{cu.stem}.Data")
    (dp / GHI_CHU).write_text(LOI_GHI_CHU, encoding="utf-8", newline="\n")
    _ghi_json(dp / BIEN_NHAN, _bien_nhan(moi, sk, so, len(truoc)))
    in_ra(f"  bản cũ nay là bản dự phòng: {dp}")
    return {"thu_vien": str(moi), "du_phong": str(dp), "so_ban_ghi": so, "so_tep": len(truoc), "cau_hinh_cu": str(luu)}


def _bien_nhan(tv: Path, sk, so: int, so_tep: int) -> dict:
    return {"luc": time.time(), "luc_doc": datetime.now().astimezone().isoformat(timespec="seconds"), "nguon": str(tv),
            "so_ban_ghi": so, "so_tep": so_tep, "dau_sdb": list(_dau(sk.sdb(tv)))}


def _dau(tep: Path) -> tuple[int, int]:
    st = tep.stat()
    return st.st_size, st.st_mtime_ns


def do_du_phong(*, cau_hinh: Path | None = None, sk=None, bay_gio: float | None = None) -> dict:
    """Tình trạng bản dự phòng (chỉ đọc). `trang_thai`: khong_ap_dung · chua_co · khop · cho_chu_ky · toi_ky · qua_han."""
    sk = sk or _sk()
    ch = doc_cau_hinh(cau_hinh)
    tv = Path(ch["thu_vien"])
    noi = sk.vi_tri_dong_bo(tv)
    if noi is not None:
        return {"trang_thai": "khong_ap_dung", "ly_do": f"thư viện còn nằm trong {noi}"}
    if not ch.get("du_phong"):
        return {"trang_thai": "khong_ap_dung", "ly_do": "chưa khai nơi dự phòng"}
    dp = Path(ch["du_phong"])
    try:
        bn = json.loads((dp / BIEN_NHAN).read_text(encoding="utf-8"))
        gio = ((time.time() if bay_gio is None else bay_gio) - float(bn["luc"])) / 3600
    except (OSError, ValueError, KeyError, TypeError):
        return {"trang_thai": "chua_co", "du_phong": str(dp), "ly_do": "chưa có biên nhận dự phòng đọc được"}
    kq = {"du_phong": str(dp), "gio": round(gio, 1), "so_ban_ghi": bn.get("so_ban_ghi"), "luc_doc": bn.get("luc_doc")}
    if tuple(bn.get("dau_sdb") or ()) == _dau(sk.sdb(tv)):
        return {**kq, "trang_thai": "khop"}
    return {**kq, "trang_thai": "qua_han" if gio >= HAN_DU_PHONG_GIO else "toi_ky" if gio >= CHU_KY_GIO else "cho_chu_ky"}


def du_phong(*, cau_hinh: Path | None = None, sk=None, ap_dung: bool = False, neu_can: bool = False,
             bay_gio: float | None = None) -> dict:
    """Chép phần ĐỔI của thư viện sang bản dự phòng. Không xoá tệp nào ở bản dự phòng."""
    sk = sk or _sk()
    ch = doc_cau_hinh(cau_hinh)
    tt = do_du_phong(cau_hinh=cau_hinh, sk=sk, bay_gio=bay_gio)
    if tt["trang_thai"] == "khong_ap_dung":
        return {"lam": False, **tt}
    if neu_can and tt["trang_thai"] in ("khop", "cho_chu_ky"):
        return {"lam": False, **tt}
    tv, dp = Path(ch["thu_vien"]), Path(ch["du_phong"])
    if not dp.parent.is_dir():
        raise TuChoi(f"không thấy {dp.parent} (OneDrive chưa sẵn sàng?)")
    ban = sk.do_ranh(tv, bay_gio=bay_gio)
    if ban:
        return {"lam": False, **tt, "ly_do": f"EndNote chưa rảnh: {ban}"}
    nguon = liet_ke(tv)
    dich = liet_ke(dp / tv.name) if (dp / tv.name).is_file() else {}
    doi = [k for k, v in nguon.items() if dich.get(k) != v]
    if not ap_dung:
        return {"lam": False, **tt, "se_chep": len(doi), "byte": sum(nguon[k][0] for k in doi)}
    tam = tv.parent / f".du-phong-tam-{os.getpid()}"
    tam.mkdir()
    try:
        # Cơ sở dữ liệu trước, ra chỗ tạm NGOÀI thư mục đồng bộ: bản dự phòng chỉ được thay khi cả bộ là một ảnh chụp yên.
        bo = [k for k in nguon if k == tv.name or k.rsplit("/", 1)[-1] in CSDL]
        for k in bo:
            (tam / k).parent.mkdir(parents=True, exist_ok=True)
            _chep(tv.parent / k, tam / k)
        if sk.tep_nhat_ky(tv).exists() or any(_dau(tv.parent / k) != nguon[k] for k in bo):
            return {"lam": False, **tt, "ly_do": "EndNote ghi trong lúc chép — để lượt sau"}
        so = so_ban_ghi(tam / tv.name, sk)
        cu = tt.get("so_ban_ghi")
        if isinstance(cu, int) and so < cu * TY_LE_TOI_THIEU:
            raise TuChoi(f"số bản ghi tụt từ {cu} còn {so} — giữ nguyên bản dự phòng cũ, chờ bác sĩ xem")
        dp.mkdir(exist_ok=True)
        for k in doi:
            if k in bo:
                continue
            t = tam / "tep"
            _chep(tv.parent / k, t)
            (dp / k).parent.mkdir(parents=True, exist_ok=True)
            os.replace(t, dp / k)
        for k in bo:
            if k in doi:
                (dp / k).parent.mkdir(parents=True, exist_ok=True)
                os.replace(tam / k, dp / k)
        (dp / GHI_CHU).write_text(LOI_GHI_CHU, encoding="utf-8", newline="\n")
        bn = _bien_nhan(tv, sk, so, len(nguon))
        bn["dau_sdb"] = list(nguon[f"{tv.stem}.Data/sdb/sdb.eni"])
        _ghi_json(dp / BIEN_NHAN, bn)
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    return {"lam": True, "trang_thai": "khop", "da_chep": len(doi), "so_ban_ghi": so, "du_phong": str(dp)}


def phong_nen(khoa: Path | None = None) -> bool:
    """Phóng `du-phong --neu-can --ap-dung` ở nền, mỗi lúc một lượt. Dưới pytest không phóng."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return False
    khoa = khoa or KHOA_NEN
    try:
        if time.time() - khoa.stat().st_mtime < 1800:
            return False
    except OSError:
        pass
    khoa.write_text(str(os.getpid()), encoding="utf-8")
    subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "du-phong", "--neu-can", "--ap-dung"],
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return True


def _in_kiem(sk) -> int:
    ch = doc_cau_hinh()
    tv = Path(ch["thu_vien"])
    noi = sk.vi_tri_dong_bo(tv)
    print(f"Thư viện: {tv}")
    if noi:
        print(f"  🔴 nằm trong {noi} — nguyên nhân của «Database error»; đưa ra ngoài: python3 tools/endnote_vi_tri.py chuyen")
        return 1
    tt = do_du_phong(sk=sk)
    bieu = {"khop": "🟢", "cho_chu_ky": "🟢", "toi_ky": "🟡", "qua_han": "🟠", "chua_co": "🟠"}.get(tt["trang_thai"], "⚪")
    print("  🟢 ngoài thư mục đồng bộ")
    print(f"  {bieu} bản dự phòng: {tt.get('luc_doc') or tt.get('ly_do')}" +
          (f" · {tt['so_ban_ghi']} bản ghi" if tt.get("so_ban_ghi") else ""))
    return 0 if bieu == "🟢" else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Vị trí thư viện EndNote và bản dự phòng một chiều")
    ap.add_argument("lenh", nargs="?", choices=("kiem", "chuyen", "du-phong"), default="kiem")
    ap.add_argument("--den", type=Path, default=DICH_MAC_DINH)
    ap.add_argument("--ap-dung", action="store_true")
    ap.add_argument("--neu-can", action="store_true")
    ap.add_argument("--kiem", action="store_true", help="khuôn tu_sua_chua: mã 1 khi tới kỳ dự phòng, im lặng khi máy chưa dùng")
    ap.add_argument("--phong-nen", action="store_true")
    a = ap.parse_args(argv)
    if a.phong_nen:
        print("đã phóng dự phòng EndNote ở nền" if phong_nen() else "đang có lượt dự phòng khác")
        return 0
    sk = _sk()
    try:
        if a.kiem:
            if not CAU_HINH.is_file():
                return 0
            return 1 if do_du_phong(sk=sk)["trang_thai"] in ("toi_ky", "qua_han", "chua_co") else 0
        if a.lenh == "kiem":
            return _in_kiem(sk)
        if a.lenh == "du-phong":
            kq = du_phong(sk=sk, ap_dung=a.ap_dung, neu_can=a.neu_can)
            print(json.dumps(kq, ensure_ascii=False))
            return 0
        kh = ke_hoach(a.den, sk=sk)
        print(f"Từ:       {kh['cu']} (trong {kh['noi'] or 'máy'})\nTới:      {kh['moi']}\nDự phòng: {kh['du_phong']}\n"
              f"Gồm {kh['so_tep']} tệp, {kh['byte'] / (1 << 30):.1f} GiB. Bản tóm tắt tiếng Việt ở lại {kh['kho_tom_tat']}")
        for c in kh["chan"]:
            print(f"  ✗ {c}")
        if not a.ap_dung:
            print("Chạy khô: chưa đổi gì." + ("" if kh["chan"] else " Thêm --ap-dung để làm."))
            return 2 if kh["chan"] else 0
        print(json.dumps(chuyen(a.den, sk=sk), ensure_ascii=False, indent=1))
        return 0
    except (TuChoi, OSError, sqlite3.Error) as e:
        print(f"✗ {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
