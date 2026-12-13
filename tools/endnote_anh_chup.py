#!/usr/bin/env python3
"""Ảnh chụp trạng thái thư viện EndNote sau mỗi lần NHẢ khoá ghi (I5, 13/12/2026) — CHỈ ĐỌC EndNote.

Yêu cầu (việc «Kiểm Obsidian và EndNote», 12/12/2026): «sinh EBM_MASTER/endnote-anh-chup.json sau mỗi lần nhả khoá EndNote».
ĐÍCH GHI: nguyên tắc KN-01 (bác sĩ duyệt, khoá theo KNT-07) cấm kết nối ghi vào `EBM_MASTER` ⇒ công cụ này ghi `state/endnote-anh-
chup.json` (ngoài git, cùng chỗ ảnh chụp đối chiếu ba nơi) và KHÔNG có đường nào ghi vào `EBM_MASTER`; đổi đích sang `EBM_MASTER`
cần bác sĩ sửa KN-01 trước (TQ-11). `--dich` chỉ nhận đường dẫn NGOÀI `EBM_MASTER`.

Nội dung (không tiêu đề, không tên nhóm, không đường dẫn tệp — chỉ số đếm và mã): số bản ghi trong thư viện / thùng rác / có tệp,
số tệp đính kèm, số nhóm, nhóm trùng tên (số tên), nhóm không đo được thành viên, vân tay NỘI DUNG (băm của các số đếm + (mã nhóm,
số bản ghi) theo thứ tự). Chạy lại khi thư viện không đổi ⇒ không ghi lại tệp (KN-11); `do_luc` là lúc đo ra nội dung hiện có.

Kích hoạt: `khoa_ghi_endnote._tha_khoa` (chỗ MỌI đường ghi EndNote cùng đi qua) phóng `endnote_anh_chup.py --phong-nen` ở nền khi
cờ `EBM_ENDNOTE_ANH_CHUP` BẬT (TẮT mặc định; vắng ⇒ khoá `endnote_anh_chup` = true trong `~/.ebm-endnote.json`); dưới pytest/ngoài
macOS không phóng; kết nối phụ — nuốt lỗi, không đổi kết quả lượt ghi (KN-09).
Mã thoát: 0 · 2 không đo được (không ghi gì, KHÔNG BAO GIỜ ghi ảnh rỗng đè ảnh tốt) · 4 tham số sai. `--phong-nen` luôn 0.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (OSError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]
TEP_ANH = REPO / "state" / "endnote-anh-chup.json"
SCHEMA = "ebm.endnote_anh_chup/1"
BIEN_CO = "EBM_ENDNOTE_ANH_CHUP"
KHOA_KHAI = "endnote_anh_chup"
_CO_BAT = {"1", "bat", "on", "true", "yes"}
_CO_TAT = {"0", "tat", "off", "false", "no"}
CAM_DICH = "EBM_MASTER"


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, Path(__file__).resolve().with_name(tep))
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


def bat(env: dict | None = None, home: Path | None = None) -> tuple[bool, str]:
    """(bật?, lời báo cờ hỏng). Biến môi trường thắng; vắng ⇒ khoá `endnote_anh_chup` (đúng kiểu true) trong ~/.ebm-endnote.json."""
    e = os.environ if env is None else env
    v = str(e.get(BIEN_CO) or "").strip().lower()
    if v in _CO_BAT:
        return True, ""
    if v in _CO_TAT:
        return False, ""
    if v:
        return False, "cờ %s=%r không hợp lệ — coi như TẮT" % (BIEN_CO, v)
    try:
        khai = json.loads(((Path(home) if home else Path.home()) / ".ebm-endnote.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, ""
    return (isinstance(khai, dict) and khai.get(KHOA_KHAI) is True), ""


def dich_hop_le(p: Path) -> bool:
    """KN-01: không bao giờ ghi vào EBM_MASTER (so theo từng phần của đường dẫn đã chuẩn hoá, không phân biệt hoa thường)."""
    return CAM_DICH.casefold() not in {x.casefold() for x in Path(os.path.abspath(p)).parts}


def sha16(x) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def dung_anh(dem: dict, nhom: list[dict], so_tep: int, trung_ten: int) -> dict:
    """Hàm THUẦN: nội dung ảnh chụp (chưa có `do_luc`)."""
    khong_do = sorted(n["group_id"] for n in nhom if n.get("rec") is None)
    noi_dung = {"ban_ghi": {"trong_thu_vien": int(dem.get("trong_thu_vien") or 0), "thung_rac": int(dem.get("thung_rac") or 0),
                            "co_tep": int(dem.get("co_tep") or 0)},
                "so_tep_dinh_kem": int(so_tep), "so_nhom": len(nhom), "so_ten_nhom_trung": int(trung_ten),
                "nhom_khong_do_duoc": khong_do,
                "nhom": [[n["group_id"], n.get("so_ban_ghi")] for n in sorted(nhom, key=lambda x: x["group_id"])]}
    return {"schema": SCHEMA, **{k: v for k, v in noi_dung.items() if k != "nhom"}, "van_tay_noi_dung": sha16(noi_dung)}


def chup(thu_vien: Path, sk) -> tuple[dict | None, str]:
    """(ảnh chụp, lỗi). Đọc bản sao tạm của sdb.eni — không AppleScript, không ghi."""
    try:
        if not Path(thu_vien).is_file():
            return None, "tệp thư viện .enl vắng (OneDrive chưa tải về?)"
        dem = sk.dem_ban_ghi(Path(thu_vien))
        with sk.ban_sao_csdl(Path(thu_vien)) as kn:
            nhom = sk._doc_nhom_kn(kn)
            so_tep = int(kn.execute("SELECT count(*) FROM file_res").fetchone()[0])
    except Exception as e:  # noqa: BLE001 — cảm biến hỏng ⇒ «không đo được», không im lặng
        return None, "%s: %s" % (type(e).__name__, str(e)[:160])
    return dung_anh(dem, nhom, so_tep, len(sk.nhom_trung_ten(nhom))), ""


def ghi(anh: dict, tep: Path, bay_gio: dt.datetime) -> bool:
    """Ghi NGUYÊN TỬ khi vân tay nội dung đổi (hoặc tệp vắng/hỏng). True nếu đã ghi."""
    if not dich_hop_le(tep):
        raise ValueError("KN-01: không ghi vào %s" % CAM_DICH)
    try:
        cu = json.loads(Path(tep).read_text(encoding="utf-8"))
        if isinstance(cu, dict) and cu.get("van_tay_noi_dung") == anh["van_tay_noi_dung"]:
            return False
    except (OSError, ValueError):
        pass
    Path(tep).parent.mkdir(parents=True, exist_ok=True)
    tam = Path(tep).with_name(".%s.%d.tam" % (Path(tep).name, os.getpid()))
    tam.write_text(json.dumps({**anh, "do_luc": bay_gio.isoformat(timespec="seconds")}, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8", newline="\n")
    os.replace(tam, tep)
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Ảnh chụp trạng thái thư viện EndNote (chỉ đọc EndNote).")
    ap.add_argument("--ghi", action="store_true", help="ghi state/endnote-anh-chup.json (chỉ khi nội dung đổi)")
    ap.add_argument("--phong-nen", action="store_true", help="lượt nền sau khi nhả khoá: chỉ chạy khi cờ bật; nuốt lỗi; luôn mã 0")
    ap.add_argument("--dich", default=None, help="tệp đích (không được nằm trong EBM_MASTER — KN-01)")
    ap.add_argument("--thu-vien", default=None)
    try:
        a = ap.parse_args(argv)
    except SystemExit:
        return 4
    tep = Path(a.dich).expanduser() if a.dich else TEP_ANH
    if not dich_hop_le(tep):
        print("✗ KN-01: kết nối không ghi vào %s — đổi đích cần bác sĩ sửa KN-01 (TQ-11)." % CAM_DICH, file=sys.stderr)
        return 4
    if a.phong_nen:
        try:
            b, _ = bat()
            if not b:
                return 0
            sk = _nap("_sk_anh_chup", "endnote_suc_khoe.py")
            tv = Path(a.thu_vien).expanduser() if a.thu_vien else sk.thu_vien_cau_hinh()
            anh, _ = chup(tv, sk) if tv else (None, "")
            if anh is not None:
                ghi(anh, tep, dt.datetime.now().astimezone())
        except Exception:  # noqa: BLE001 — kết nối phụ (KN-09)
            pass
        return 0
    sk = _nap("_sk_anh_chup", "endnote_suc_khoe.py")
    try:
        tv = Path(a.thu_vien).expanduser() if a.thu_vien else sk.thu_vien_cau_hinh()
    except Exception:  # noqa: BLE001
        tv = None
    if tv is None:
        print("⚪ KHÔNG ĐO ĐƯỢC: chưa khai thư viện EndNote (~/.ebm-endnote.json)", file=sys.stderr)
        return 2
    anh, loi = chup(tv, sk)
    if anh is None:
        print("⚪ KHÔNG ĐO ĐƯỢC: %s — không ghi ảnh chụp." % loi, file=sys.stderr)
        return 2
    b = anh["ban_ghi"]
    print("EndNote: %d bản ghi · %d trong thùng rác · %d có tệp · %d tệp đính kèm · %d nhóm (%d tên trùng, %d không đo được)" % (
        b["trong_thu_vien"], b["thung_rac"], b["co_tep"], anh["so_tep_dinh_kem"], anh["so_nhom"], anh["so_ten_nhom_trung"],
        len(anh["nhom_khong_do_duoc"])))
    print("Vân tay nội dung: %s" % anh["van_tay_noi_dung"])
    if a.ghi:
        print(("đã ghi %s" if ghi(anh, tep, dt.datetime.now().astimezone()) else "không đổi — giữ %s") % tep.as_posix())
    else:
        print("CHẠY KHÔ — không ghi (thêm --ghi để ghi %s)." % tep.as_posix())
    print("Cần bác sĩ kiểm chứng.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
