#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SỨC KHOẺ VAULT OBSIDIAN — đồng bộ OneDrive THẬT và liên kết THẬT trong ứng dụng (22/12/2026).

Bác sĩ 22/12/2026, nguyên văn: «Sơ đồ lập luận Obsidian đã bị lỗi cho đồng bộ Onedrive hãy chỉnh sửa hoàn thiện giúp tôi».

VÌ SAO CÓ
  1. Ba lần sự cố 20–21/12 phiên nào cũng phải viết lại phép đo «vault đã lên OneDrive chưa» bằng tay; cờ File Provider
     (`ubiquitousItemIsUploaded`) từng báo «đã lên» sai. Nguồn đo được ở đây là CSDL của chính OneDrive (`SyncEngineDatabase.db`).
  2. Đo 22/12: sau một lượt ghi 4.367 tệp, Obsidian đang mở báo 672 liên kết «chưa phân giải» (1.072 lượt) ở 26 sơ đồ lập luận dù MỌI
     tệp đích đều có. Chỉ mục trong bộ nhớ của ứng dụng chưa tính lại; báo cho nó đọc lại đúng các tệp đó thì về 0, không cần nạp
     lại cửa sổ.

LỆNH
  python3 tools/obsidian_suc_khoe.py kiem      # CHỈ ĐỌC: vault ↔ CSDL OneDrive + liên kết trong Obsidian đang mở
  python3 tools/obsidian_suc_khoe.py lam-moi   # nhờ Obsidian ĐANG MỞ tính lại liên kết (không ghi tệp, không nạp lại cửa sổ)
  `xuat_obsidian.py --ap-dung` tự gọi `lam-moi` sau khi ghi.

RANH GIỚI
  • `kiem` nêu 🔴 khi trong số tệp chờ lên có cặp tên OneDrive trên Mac nhầm là một (`tools/ten_tep_onedrive.py`): cặp đó làm nó tự ngắt.
  • Không ghi vault, không ghi CSDL OneDrive (đọc trên bản nhân bản ở thư mục tạm), không khởi động lại OneDrive, không gọi mạng.
  • Không bao giờ MỞ Obsidian: ứng dụng không chạy ⇒ ⚪ (lệnh `obsidian` tự mở ứng dụng nên phải hỏi trước).
  • Không đo được (Windows, chưa cài, CSDL đổi khuôn) ⇒ ⚪ nêu lý do, KHÔNG báo xanh.
  • CSDL chỉ cho biết điều OneDrive TRÊN MÁY NÀY ghi nhận; bằng chứng cuối là trang web OneDrive.
Mã thoát `kiem`: 0 ổn · 1 có chỗ cần xem · 2 không đo được mục nào. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

def _nap_luat_ten():
    sp = importlib.util.spec_from_file_location("_ten_tep_onedrive_sk", str(Path(__file__).with_name("ten_tep_onedrive.py")))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


TTO = _nap_luat_ten()
TEN_CSDL = "SyncEngineDatabase.db"
DA_DONG_BO = 2                 # `fileStatus` của 4.600/4.600 tệp vault khi OneDrive yên (đo 21 và 22/12/2026; suy từ quan sát)
BO_QUA = {".DS_Store"}         # OneDrive không đồng bộ tệp này
HAN_GIAY = 60


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def cung_duong(a, b) -> bool:
    """Hai đường dẫn là một? So theo `Path`, không so chuỗi: cùng một vault, Windows viết `\\` còn nơi khác viết `/`."""
    return Path(nfc(str(a))) == Path(nfc(str(b)))


# ───────────────────────────── ① vault ↔ CSDL OneDrive ─────────────────────────────
def duong_csdl(home: Path | None = None) -> Path | None:
    if sys.platform != "darwin":
        return None
    p = (home or Path.home()) / "Library" / "Application Support" / "OneDrive" / "settings" / "Personal" / TEN_CSDL
    return p if p.is_file() else None


def _nhan_ban(nguon: Path, dich: Path) -> None:
    """Nhân bản APFS (`cp -c`: tức thời, không tốn đĩa); ổ không hỗ trợ ⇒ chép thường."""
    r = subprocess.run(["cp", "-c", str(nguon), str(dich)], capture_output=True, check=False)
    if r.returncode != 0:
        shutil.copy2(nguon, dich)


def doc_csdl(csdl: Path, ten_vault: str) -> dict[str, list[int]]:
    """{đường dẫn trong vault (NFC): [fileStatus, …]} — hai phần tử trở lên = hai bản ghi CÙNG đường dẫn. Thư mục vault nhận theo tên; không thấy hoặc thấy nhiều ⇒ ValueError."""
    c = sqlite3.connect(str(csdl))
    try:
        ten, con = {}, {}
        for r, cha, t in c.execute("SELECT resourceID, parentResourceID, folderName FROM od_ClientFolder_Records"):
            ten[r] = nfc(str(t))
            con.setdefault(cha, []).append(r)
        goc = [r for r, t in ten.items() if t == nfc(ten_vault)]
        if len(goc) != 1:
            raise ValueError("CSDL OneDrive có %d thư mục tên «%s»" % (len(goc), ten_vault))
        duong, cho = {goc[0]: ""}, [goc[0]]
        while cho:
            r = cho.pop()
            for k in con.get(r, []):
                duong[k] = duong[r] + ten[k] + "/"
                cho.append(k)
        ra: dict[str, list[int]] = {}
        for cha, t, st in c.execute("SELECT parentResourceID, fileName, fileStatus FROM od_ClientFile_Records"):
            if cha in duong:
                ra.setdefault(duong[cha] + nfc(str(t)).replace("&#x3a;", ":"), []).append(int(st or 0))
        return ra
    finally:
        c.close()


def tep_vault(vault: Path) -> set[str]:
    ra = set()
    for d, _, fs in os.walk(vault):
        for f in fs:
            if f not in BO_QUA and not f.endswith(".tmp"):
                ra.add(nfc(os.path.relpath(os.path.join(d, f), vault)).replace(os.sep, "/"))
    return ra


def cap_nham_ten(duong) -> list[tuple[str, str]]:
    """Các cặp tệp cùng thư mục trong `duong` mà OneDrive trên Mac nhầm là một. Hàm thuần."""
    theo: dict[str, list[str]] = {}
    for r in duong:
        cha, _, ten = r.rpartition("/")
        theo.setdefault(cha, []).append(ten)
    return [((cha + "/" if cha else "") + a, b) for cha, ds in sorted(theo.items()) for a, b, _ in TTO.cap_de_nham(ds)]


def so_khop(dia: set[str], csdl: dict[str, list[int]]) -> dict:
    """So hai tập đường dẫn. Hàm thuần."""
    return {"dia": len(dia), "csdl": len(csdl),
            "chua_ghi_nhan": sorted(dia - set(csdl)),                 # có trên đĩa, OneDrive chưa biết
            "nham_ten": cap_nham_ten(dia - set(csdl)),                # cặp chờ lên sẽ làm OneDrive tự ngắt (hộp thoại «same name»)
            "chi_csdl": sorted(set(csdl) - dia),                      # OneDrive còn ghi, đĩa không còn
            "trung_ten": sorted(k for k, v in csdl.items() if len(v) > 1),
            "chua_dong_bo": sorted(k for k, v in csdl.items() if any(x != DA_DONG_BO for x in v))}


def on(kq: dict) -> bool:
    return not (kq["chua_ghi_nhan"] or kq["chi_csdl"] or kq["trung_ten"] or kq["chua_dong_bo"])


def do_onedrive(vault: Path, csdl: Path | None = None) -> tuple[dict | None, str]:
    """(kết quả so khớp, "") hoặc (None, lý do không đo được)."""
    csdl = csdl or duong_csdl()
    if csdl is None:
        return None, "không thấy CSDL OneDrive trên máy này (chỉ đo được trên macOS)"
    with tempfile.TemporaryDirectory(prefix="ebm-od-") as tam:
        try:
            for duoi in ("", "-wal", "-shm"):
                n = csdl.with_name(csdl.name + duoi)
                if n.is_file():
                    _nhan_ban(n, Path(tam) / n.name)
            return so_khop(tep_vault(vault), doc_csdl(Path(tam) / csdl.name, vault.name)), ""
        except (OSError, sqlite3.Error, ValueError) as e:
            return None, "không đọc được CSDL OneDrive: %s" % e


# ───────────────────────────── ② liên kết trong Obsidian đang mở ─────────────────────────────
JS_DO = """(()=>{const mc=app.metadataCache,u=mc.unresolvedLinks;let treo=0,gay=[];const nguon=[];
for(const s in u){const ks=Object.keys(u[s]);let co=false;for(const k of ks){if(mc.getFirstLinkpathDest(k.split('#')[0],s)){treo++;co=true}
else gay.push(s+' → '+k)}if(co)nguon.push(s)}
return JSON.stringify({vault:app.vault.adapter.getBasePath(),treo,nguon:nguon.length,gay:gay.length,mau:gay.slice(0,8)})})()"""
JS_LAM_MOI = """(async()=>{const mc=app.metadataCache;const nguon=()=>Object.keys(mc.unresolvedLinks).filter(s=>
Object.keys(mc.unresolvedLinks[s]).some(k=>mc.getFirstLinkpathDest(k.split('#')[0],s)));
const da=new Set();let yen=0;for(let i=0;i<60&&yen<4;i++){const ds=nguon();yen=ds.length?0:yen+1;
if(i%6===0)for(const p of ds){da.add(p);const f=app.vault.getAbstractFileByPath(p);if(f)app.vault.trigger('modify',f)}
await new Promise(r=>setTimeout(r,500))}
return JSON.stringify({vault:app.vault.adapter.getBasePath(),truoc:da.size,sau:nguon().length})})()"""     # yên 2 giây liền mới dừng, tối đa 30 giây


def _chay(lenh: list[str]) -> tuple[int, str]:
    try:
        r = subprocess.run(lenh, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=HAN_GIAY, check=False)
    except (OSError, subprocess.SubprocessError) as e:
        return 127, str(e)
    return r.returncode, r.stdout


def ung_dung_dang_mo(chay=_chay) -> tuple[bool, str]:
    """Obsidian ĐANG chạy và có lệnh `obsidian`? Phải hỏi trước: gọi lệnh khi ứng dụng tắt sẽ tự mở nó."""
    if sys.platform != "darwin":
        return False, "chỉ hỗ trợ macOS"
    if shutil.which("obsidian") is None:
        return False, "chưa bật lệnh `obsidian` (Obsidian → Settings → General → Command line interface)"
    if chay(["pgrep", "-x", "Obsidian"])[0] != 0:
        return False, "Obsidian không mở"
    return True, ""


def vault_dang_mo(vault: Path, so: Path | None = None) -> bool:
    """Theo sổ của Obsidian (`obsidian.json`), đúng đường dẫn này có đang mở không? Hỏi TRƯỚC khi gọi lệnh: lệnh chạy trên cửa sổ đang mở,
    nên vault tạm trùng tên sẽ tác động nhầm vault thật."""
    so = so or Path.home() / "Library" / "Application Support" / "obsidian" / "obsidian.json"
    try:
        ds = json.loads(so.read_text(encoding="utf-8"))["vaults"].values()
        return any(v.get("open") and cung_duong(v.get("path"), vault) for v in ds)
    except (OSError, ValueError, KeyError, AttributeError):
        return False


def _hoi(js: str, vault: Path, chay=_chay) -> tuple[dict | None, str]:
    mo, ly_do = ung_dung_dang_mo(chay)
    if not mo:
        return None, ly_do
    if not vault_dang_mo(vault):
        return None, "Obsidian không mở vault này"
    ma, ra = chay(["obsidian", "vault=" + vault.name, "eval", "code=" + js])
    i = ra.find("{")
    try:
        kq = json.loads(ra[i:ra.rindex("}") + 1]) if ma == 0 and i >= 0 else None
    except ValueError:
        kq = None
    if not isinstance(kq, dict):
        return None, "Obsidian không trả lời đúng khuôn"
    if not cung_duong(kq.get("vault"), vault):
        return None, "Obsidian đang mở vault khác"
    return kq, ""


def do_lien_ket(vault: Path, chay=_chay) -> tuple[dict | None, str]:
    """`treo` = liên kết ứng dụng báo gãy nhưng tệp đích CÓ (chỉ mục cũ — `lam-moi` sửa được); `gay` = tệp đích không có."""
    return _hoi(JS_DO, vault, chay)


def lam_moi_lien_ket(vault: Path, chay=_chay) -> tuple[dict | None, str]:
    return _hoi(JS_LAM_MOI, vault, chay)


# ───────────────────────────── dòng lệnh ─────────────────────────────
def _vault() -> Path:
    sp = importlib.util.spec_from_file_location("_xuat_obsidian_sk", str(Path(__file__).with_name("xuat_obsidian.py")))
    m = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = m
    sp.loader.exec_module(m)
    return Path(m.vault_mac_dinh())


def _in_ds(nhan: str, ds: list[str]) -> None:
    if ds:
        cum = Counter(x.rsplit("/", 1)[0] if "/" in x else "(gốc vault)" for x in ds)
        print("  • %s: %d — %s" % (nhan, len(ds), " · ".join("%s (%d)" % c for c in cum.most_common(4))))


def kiem(vault: Path) -> int:
    print("Vault: %s" % vault)
    od, loi = do_onedrive(vault)
    if od is None:
        print("⚪ OneDrive: %s" % loi)
    else:
        print("%s OneDrive (theo CSDL trên máy này): %d tệp trên đĩa · %d bản ghi" % ("🟢" if on(od) else "🟠", od["dia"], od["csdl"]))
        _in_ds("OneDrive chưa ghi nhận", od["chua_ghi_nhan"])
        for a, b in od["nham_ten"]:
            print("  🔴 OneDrive nhầm hai tên này là một và sẽ ngừng đồng bộ: «%s» và «%s» → chuyển một tệp ra ngoài OneDrive, rồi chạy "
                  "python3 tools/xuat_obsidian.py --ap-dung (tệp được tạo lại bằng tên khác)" % (a, b))
        _in_ds("OneDrive còn ghi nhưng đĩa không còn", od["chi_csdl"])
        _in_ds("HAI bản ghi cùng đường dẫn", od["trung_ten"])
        _in_ds("chưa ở trạng thái đã đồng bộ", od["chua_dong_bo"])
    lk, loi = do_lien_ket(vault)
    if lk is None:
        print("⚪ Liên kết trong Obsidian: %s" % loi)
    else:
        print("%s Liên kết trong Obsidian: %d gãy thật · %d lượt chờ làm mới ở %d tệp%s" % (
            "🟠" if lk["gay"] or lk["treo"] else "🟢", lk["gay"], lk["treo"], lk["nguon"],
            " → python3 tools/obsidian_suc_khoe.py lam-moi" if lk["treo"] else ""))
        for x in lk.get("mau") or []:
            print("  • %s" % x)
    print("Cần bác sĩ kiểm chứng.")
    if od is None and lk is None:
        return 2
    return 1 if (od is not None and not on(od)) or (lk is not None and (lk["gay"] or lk["treo"])) else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sức khoẻ vault Obsidian: đồng bộ OneDrive và liên kết trong ứng dụng")
    ap.add_argument("lenh", choices=("kiem", "lam-moi"), nargs="?", default="kiem")
    ap.add_argument("--vault", help="mặc định: vault đã khai của xuat_obsidian.py")
    a = ap.parse_args(argv)
    vault = Path(a.vault).expanduser() if a.vault else _vault()
    if a.lenh == "kiem":
        return kiem(vault)
    kq, loi = lam_moi_lien_ket(vault)
    if kq is None:
        print("⚪ Không làm mới được: %s" % loi)
        return 2
    print("Tệp có liên kết chờ làm mới: %d → %d" % (kq["truoc"], kq["sau"]))
    return 1 if kq["sau"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
