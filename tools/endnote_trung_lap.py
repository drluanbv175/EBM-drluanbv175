#!/usr/bin/env python3
"""Báo TRÙNG LẶP trong thư viện EndNote (I6, 13/12/2026) — CHỈ ĐỌC, KHÔNG GỠ.

Năm giác quan, đều đọc bản sao tạm của `sdb.eni` (`endnote_suc_khoe.ban_sao_csdl`) và tệp đính kèm trên đĩa:
  ① NHÓM TRÙNG THEO MÃ BẢN GHI — hai/ nhiều nhóm có CÙNG tập mã bản ghi (recNum) dù tên khác nhau; nhóm trùng TÊN đã có chốt riêng
    (`endnote_suc_khoe.nhom_trung_ten`) và được in kèm để đủ bức tranh. Nhóm rỗng không tính là trùng nhau (mọi nhóm rỗng đều
    «giống nhau» — không phải tín hiệu). Thành viên không giải được ⇒ nhóm đó «không đo được», không bị coi là khác/giống.
  ② PDF ĐÍNH KÈM TRÙNG NỘI DUNG — băm SHA-256 tệp trong `<thư viện>.Data/PDF/` theo `file_res`; chỉ băm tệp có kích thước trùng
    với tệp khác (nội dung giống thì kích thước giống) ⇒ không đọc lại 4 GB mỗi lượt. Tệp là bản giữ chỗ OneDrive chưa tải
    (cờ SF_DATALESS) ⇒ KHÔNG đọc (đọc sẽ kéo tệp về) — đếm «không đo được». Cụm trùng báo theo MÃ BẢN GHI: cùng một PDF gắn
    vào ≥ 2 bản ghi (ứng viên bản ghi trùng) hoặc một bản ghi gắn hai bản giống hệt.
  ③ LIÊN KẾT GÃY — EndNote còn ghi tệp đính kèm mà tệp không có trên đĩa.
  ④ TỆP MỒ CÔI (22/12/2026) — PDF nằm trong `<thư viện>.Data/PDF/` mà không bản ghi nào còn trỏ tới: thay tệp đính kèm thì EndNote
    bỏ liên kết nhưng để tệp cũ lại trên đĩa. Chỉ đếm số tệp và dung lượng, không đọc nội dung; không đổi mã thoát.
  ⑤ BẢN GHI TRÙNG MÃ ĐỊNH DANH (22/12/2026) — hai bản ghi cùng «Accession Number» (PMID, hoặc khoá EBM-TT) và đều còn trong thư viện.
    Sync chạy khi EndNote đang kẹt giao dịch thì kéo về bản sao mới của bài vừa nạp; ①② không thấy vì bản sao không có PDF và nằm
    lẻ trong nhóm. Thư viện thật 22/12/2026: 21 cặp như vậy từ 04/11, 15/12 và 16/12 mà không giác quan nào báo.
Bản ghi đang ở THÙNG RÁC không tính ở ② và ⑤ (đã xử lý xong), nhưng tệp của nó vẫn KHÔNG phải tệp mồ côi (khôi phục được).

Ranh giới: không ghi EndNote, không AppleScript, không xoá/dời/sửa tệp, không ghi state/ — chỉ in (`--json` cho máy đọc). Gỡ
trùng là việc của bác sĩ trong EndNote (KN-03: hệ không có công cụ xoá). Không in tiêu đề/tên tệp — chỉ mã bản ghi, mã nhóm, băm
rút gọn, kích thước. Không đọc được thư viện ⇒ mã 2, KHÔNG BAO GIỜ «không có trùng».
Mã thoát: 0 không có trùng · 1 có cụm trùng (thông tin, không phải lỗi hệ) · 2 không đo được · 4 tham số sai.
Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (OSError, ValueError):
        pass

SF_DATALESS = 0x40000000      # macOS: tệp giữ chỗ của File Provider (OneDrive chưa tải nội dung về máy)
KHOI = 1 << 20


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, Path(__file__).resolve().with_name(tep))
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


def nhom_trung_thanh_vien(nhom: list[dict]) -> tuple[list[dict], list[int]]:
    """Hàm THUẦN. ([{rec_so, so_ban_ghi, nhom: [{group_id, ten}]}] các cụm ≥ 2 nhóm cùng tập mã bản ghi KHÁC RỖNG, [group_id không
    đo được]). Thứ tự tất định theo group_id nhỏ nhất của cụm."""
    gom: dict[tuple, list[dict]] = {}
    khong_do: list[int] = []
    for n in nhom:
        if n.get("rec") is None:
            khong_do.append(n["group_id"])
            continue
        khoa = tuple(sorted(set(n["rec"])))
        if khoa:
            gom.setdefault(khoa, []).append(n)
    cum = [{"so_ban_ghi": len(k), "nhom": [{"group_id": n["group_id"], "ten": n.get("ten", "")} for n in sorted(ds, key=lambda x: x[
        "group_id"])]} for k, ds in gom.items() if len(ds) >= 2]
    return sorted(cum, key=lambda c: c["nhom"][0]["group_id"]), sorted(khong_do)


def la_giu_cho(st) -> bool:
    return bool(getattr(st, "st_flags", 0) & SF_DATALESS)


def bam_tep(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for khoi in iter(lambda: f.read(KHOI), b""):
            h.update(khoi)
    return h.hexdigest()


def pdf_trung(tep_theo_rec: dict[int, list[str]], duong, stat=os.stat, bam=bam_tep) -> dict:
    """`tep_theo_rec` {recNum: [`file_path` của `file_res`]} · `duong(file_path)` ⇒ đường dẫn thật hoặc None (dùng ĐÚNG luật ghép của
    `doi_chieu_ba_noi.duong_tep`: tương đối trong .Data/PDF, liên kết tuyệt đối giữ nguyên, tương đối không an toàn ⇒ None). Trả
    {"cum": [{bam, kich_thuoc, so_tep, rec}], "da_bam", "tong_tep", "khong_do_duoc": {lý do: số}, "tep_vang"}. Chỉ băm nhóm cùng kích thước.

    `tep_vang` [{rec, con_tep_khac}]: đính kèm EndNote còn ghi mà tệp không có trên đĩa ⇒ bấm vào báo lỗi. `con_tep_khac` = bản ghi vẫn
    còn ít nhất một tệp đính kèm khác có trên đĩa (22/12/2026: 3 liên kết gãy chỉ được đếm, không ai biết ở bản ghi nào)."""
    khong: dict[str, int] = {}
    theo_co: dict[int, list[tuple[int, Path]]] = {}
    da_thay: set[tuple[int, int]] = set()
    tong = 0
    vang: list[int] = []
    con: set[int] = set()
    for rec, ds in sorted(tep_theo_rec.items()):
        for rel in ds:
            tong += 1
            p = duong(rel)
            if p is None:
                khong["đường dẫn không an toàn/rỗng (không ghép)"] = khong.get("đường dẫn không an toàn/rỗng (không ghép)", 0) + 1
                continue
            try:
                st = stat(p)
            except OSError:
                khong["tệp không có trên đĩa"] = khong.get("tệp không có trên đĩa", 0) + 1
                vang.append(rec)
                continue
            con.add(rec)
            if la_giu_cho(st):
                khong["bản giữ chỗ OneDrive chưa tải (không đọc để khỏi kéo về)"] = khong.get(
                    "bản giữ chỗ OneDrive chưa tải (không đọc để khỏi kéo về)", 0) + 1
                continue
            khoa_tep = (st.st_dev, st.st_ino)
            if st.st_ino and khoa_tep in da_thay:
                # cùng MỘT tệp trên đĩa được ghép hai lần (đường dẫn lặp/liên kết cứng) — không phải hai bản trùng nội dung
                khong["cùng một tệp được trỏ nhiều lần (không tính là trùng)"] = khong.get(
                    "cùng một tệp được trỏ nhiều lần (không tính là trùng)", 0) + 1
                continue
            da_thay.add(khoa_tep)
            theo_co.setdefault(st.st_size, []).append((rec, p))
    theo_bam: dict[str, list[tuple[int, Path, int]]] = {}
    da_bam = 0
    for co, ds in theo_co.items():
        if len(ds) < 2:
            continue
        for rec, p in ds:
            try:
                b = bam(p)
            except OSError:
                khong["không đọc được tệp"] = khong.get("không đọc được tệp", 0) + 1
                continue
            da_bam += 1
            theo_bam.setdefault(b, []).append((rec, p, co))
    cum = [{"bam": b[:16], "kich_thuoc": ds[0][2], "so_tep": len(ds), "rec": sorted({r for r, _, _ in ds})}
           for b, ds in theo_bam.items() if len(ds) >= 2]
    return {"cum": sorted(cum, key=lambda c: c["rec"]), "da_bam": da_bam, "tong_tep": tong, "khong_do_duoc": dict(sorted(khong.items())),
            "tep_vang": [{"rec": r, "con_tep_khac": r in con} for r in vang]}


def tep_mo_coi(tep_theo_rec: dict[int, list[str]], thu_muc_pdf: Path, duong) -> dict | None:
    """{"so", "byte"} các tệp trong `<thư viện>.Data/PDF/<thư mục>/` không bản ghi nào trỏ tới; None = không đọc được thư mục.
    So tên sau khi chuẩn hoá NFC (macOS trả tên tiếng Việt dạng NFD). Tệp ẩn của hệ điều hành (.DS_Store) không tính."""
    def chuan(p) -> str:
        return unicodedata.normalize("NFC", str(p))
    dang_dung = {chuan(p) for ds in tep_theo_rec.values() for p in map(duong, ds) if p is not None}
    so = byte = 0
    try:
        for thu_muc in os.scandir(thu_muc_pdf):
            for f in os.scandir(thu_muc.path) if thu_muc.is_dir() else [thu_muc]:
                if f.is_file() and not f.name.startswith(".") and chuan(f.path) not in dang_dung:
                    so, byte = so + 1, byte + f.stat().st_size
    except OSError:
        return None
    return {"so": so, "byte": byte}


def doc_ma_dinh_danh(kn) -> tuple[list[tuple[int, str]], set[int]]:
    """([(recNum, mã định danh)] của bản ghi CÒN trong thư viện, {recNum đang ở thùng rác})."""
    con: list[tuple[int, str]] = []
    rac: set[int] = set()
    for r, tt, ma in kn.execute("SELECT id, trash_state, accession_number FROM refs ORDER BY id"):
        if tt:
            rac.add(int(r))
        else:
            con.append((int(r), str(ma or "").strip()))
    return con, rac


def ban_ghi_trung(con: list[tuple[int, str]]) -> list[list[int]]:
    """Hàm THUẦN. Các cụm ≥ 2 mã bản ghi có CÙNG mã định danh khác rỗng; mã rỗng không phải tín hiệu trùng."""
    gom: dict[str, list[int]] = {}
    for rec, ma in con:
        if ma:
            gom.setdefault(ma, []).append(rec)
    return sorted(sorted(ds) for ds in gom.values() if len(ds) >= 2)


def doc_tep_dinh_kem(kn, chuan=None, sql_tep=None) -> dict[int, list[str]]:
    """{recNum: [đường dẫn tệp đính kèm]}; `chuan(file_path, file_type)` = `endnote_suc_khoe.duong_dan_file_res` (liên kết tuyệt
    đối EndNote lưu thiếu «/» đầu — 16/12/2026) — vắng ⇒ đường dẫn nguyên văn."""
    ra: dict[int, list[str]] = {}
    if chuan is None or sql_tep is None:
        for r, p in kn.execute("SELECT refs_id, file_path FROM file_res ORDER BY refs_id, file_pos, rowid"):
            ra.setdefault(int(r), []).append(str(p or ""))
        return ra
    for r, p, ft in kn.execute(sql_tep(kn)):
        ra.setdefault(int(r), []).append(chuan(p, ft))
    return ra


def do(thu_vien: Path, sk, DBN) -> tuple[dict | None, str]:
    try:
        if not Path(thu_vien).is_file():
            return None, "tệp thư viện .enl vắng (OneDrive chưa tải về?)"
        with sk.ban_sao_csdl(Path(thu_vien)) as kn:
            nhom = sk._doc_nhom_kn(kn)
            tep = doc_tep_dinh_kem(kn, getattr(sk, "duong_dan_file_res", None), getattr(sk, "sql_tep_dinh_kem", None))
            con, rac = doc_ma_dinh_danh(kn)
    except Exception as e:  # noqa: BLE001 — cảm biến hỏng phải LỘ RA thành «không đo được»
        return None, "%s: %s" % (type(e).__name__, str(e)[:160])
    cum_nhom, khong_do = nhom_trung_thanh_vien(nhom)
    thu_muc_pdf = Path(thu_vien).with_suffix(".Data") / "PDF"
    pdf = pdf_trung({r: ds for r, ds in tep.items() if r not in rac}, lambda rel: DBN.duong_tep(rel, thu_muc_pdf))
    pdf["mo_coi"] = tep_mo_coi(tep, thu_muc_pdf, lambda rel: DBN.duong_tep(rel, thu_muc_pdf))
    trung = ban_ghi_trung(con)
    return {"so_nhom": len(nhom), "ban_ghi_trung": trung, "nhom_trung_thanh_vien": cum_nhom, "nhom_khong_do_duoc": khong_do,
            "nhom_trung_ten": sk.nhom_trung_ten(nhom), "pdf": pdf,
            "ma": 1 if (cum_nhom or pdf["cum"] or trung) else 0}, ""


def in_bao_cao(kq: dict, ra=print) -> None:
    ra("EndNote (chỉ đọc): %d nhóm · %d tệp đính kèm · băm %d tệp cùng kích thước" % (
        kq["so_nhom"], kq["pdf"]["tong_tep"], kq["pdf"]["da_bam"]))
    ra("① Nhóm trùng theo mã bản ghi: %d cụm" % len(kq["nhom_trung_thanh_vien"]))
    for c in kq["nhom_trung_thanh_vien"]:
        ra("  • %d bản ghi giống hệt ở nhóm %s" % (c["so_ban_ghi"], ", ".join("#%d" % n["group_id"] for n in c["nhom"])))
    if kq["nhom_khong_do_duoc"]:
        ra("  ⚪ không đo được thành viên của nhóm %s" % ", ".join("#%d" % g for g in kq["nhom_khong_do_duoc"]))
    ra("   (nhóm trùng TÊN: %d tên)" % len(kq["nhom_trung_ten"] or []))
    ra("② PDF đính kèm trùng nội dung: %d cụm" % len(kq["pdf"]["cum"]))
    for c in kq["pdf"]["cum"]:
        ra("  • băm %s · %d KB · %d tệp · bản ghi %s" % (c["bam"], c["kich_thuoc"] // 1024, c["so_tep"],
                                                          ", ".join("#%d" % r for r in c["rec"])))
    for ly, n in kq["pdf"]["khong_do_duoc"].items():
        ra("  ⚪ %d tệp không đo được: %s" % (n, ly))
    if kq["pdf"].get("tep_vang"):
        ra("③ Liên kết đính kèm gãy (EndNote còn ghi, tệp không có trên đĩa): %d" % len(kq["pdf"]["tep_vang"]))
        for v in kq["pdf"]["tep_vang"]:
            ra("  • bản ghi #%d · %s" % (v["rec"], "bản ghi vẫn còn tệp đính kèm khác" if v["con_tep_khac"]
                                              else "bản ghi KHÔNG còn tệp đính kèm nào trên đĩa"))
    if "mo_coi" in kq["pdf"]:
        mc = kq["pdf"]["mo_coi"]
        ra("④ Tệp mồ côi (nằm trong thư viện, không bản ghi nào trỏ tới): %s" % (
            "⚪ không đo được" if mc is None else "%d tệp · %d MB" % (mc["so"], mc["byte"] // 1048576)))
    if "ban_ghi_trung" in kq:
        ra("⑤ Bản ghi trùng mã định danh (còn trong thư viện): %d cụm" % len(kq["ban_ghi_trung"]))
        for ds in kq["ban_ghi_trung"]:
            ra("  • bản ghi %s" % " = ".join("#%d" % r for r in ds))
    ra("Không gỡ gì — gỡ trùng là việc bác sĩ làm trong EndNote. Cần bác sĩ kiểm chứng.")


def do_theo_cau_hinh(thu_vien: Path | None = None) -> tuple[dict | None, str, bool]:
    """Đo theo thư viện đã khai (`~/.ebm-endnote.json`) hoặc `thu_vien` truyền vào — dùng chung cho dòng lệnh và giác quan hòm việc
    (`tu_de_xuat_viec.giac_quan_endnote_trung_lap`, nối dây 21/12/2026 theo QĐ-4 bác sĩ duyệt «Duyệt theo khuyến nghị»).
    Trả (kết quả, lỗi, chưa_khai): chưa khai thư viện ⇒ (None, lý do, True) — kết nối CHƯA BẬT, không phải cảm biến chết (KN-06);
    khai rồi mà không đọc được ⇒ (None, lý do, False) — KHÔNG BAO GIỜ «không có trùng»."""
    sk = _nap("_sk_trung_lap", "endnote_suc_khoe.py")
    try:
        tv = Path(thu_vien).expanduser() if thu_vien else sk.thu_vien_cau_hinh()
    except Exception as e:  # noqa: BLE001
        return None, "chưa khai thư viện EndNote (~/.ebm-endnote.json) — %s" % type(e).__name__, True
    if tv is None:
        return None, "chưa khai thư viện EndNote (~/.ebm-endnote.json)", True
    kq, loi = do(tv, sk, _nap("_dbn_trung_lap", "doi_chieu_ba_noi.py"))
    return kq, loi, False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Báo trùng lặp trong thư viện EndNote (chỉ đọc, không gỡ).")
    ap.add_argument("--thu-vien", default=None, help="tệp .enl (mặc định theo ~/.ebm-endnote.json)")
    ap.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit:
        return 4
    kq, loi, chua_khai = do_theo_cau_hinh(a.thu_vien)
    if kq is None:
        print("⚪ KHÔNG ĐO ĐƯỢC: %s%s" % (loi, "" if chua_khai else " — không có nghĩa là không có trùng."), file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=1))
    else:
        in_bao_cao(kq)
    return kq["ma"]

if __name__ == "__main__":
    sys.exit(main())
