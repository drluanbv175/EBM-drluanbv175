#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ky_mot_lan.py — hệ làm xong hết rồi mới trình MỘT gói, bác sĩ xác thực MỘT lần để thông qua (bác sĩ 27/12/2026:
«Bây giờ thu gom lại cho gọn gàng giúp hệ thống vận hành một cách tốt nhất,tự động nhất;Vì hệ hiện tại ký cổng nhiều quá» và
«ký là khi hệ thống phải hoàn thiện tất cả vấn đề như hồ sơ nộp hội đồng y đức,đề cương phải hoàn thiện đúng chuẩn […] nên
ký ở đây chỉ là tôi xác thực để thông qua»). Agent còn việc ở đề cương, cỡ mẫu hay hồ sơ nộp Hội đồng ⇒ KHÔNG trình gói.
Mọi gói phải qua điều phối tổng trước (bác sĩ 27/12/2026: «Tất cả vấn đề điều phối tổng thông qua và phải chịu trách nhiệm
trước chủ nhiệm đề tài»): phần việc của agent đã hết và các cổng nói cùng một điều; điều chưa bảo đảm phải nêu ra.

Trước đây một quyết định tách thành nhiều lệnh dài phải gõ đúng thứ tự (khoá lại G1 và G3 của một đề tài: bốn lệnh, ba lần
xác nhận). Công cụ này KHÔNG phải đường ký mới và không bớt cổng nào: nó gọi lại đúng các công cụ của repo y khoa, theo đúng
thứ tự, sau khi đã cho người ký xem trọn nội dung. Bốn lần ngồi cho một đề tài:

  1. Đề cương và hồ sơ nộp Hội đồng đã đủ (G0–G3 hết việc của agent): công thức biến phái sinh · bảng bộ biến · xác nhận G0, G1, G3 · khoá sổ
  2. Sau Hội đồng      G2 chỉ giao hồ sơ, không ký; có văn bản của Hội đồng thì nhập (công cụ riêng hỏi từng ô) · kế hoạch phân tích G4
  3. Khoá dữ liệu      G5
  4. Trước công bố     đọc bản thảo G7 · (phản biện G8 do người phản biện) · liêm chính G9 · gói phát hành G10

Giữ nguyên:
  - Chỉ người có thẩm quyền tự chạy `--ky` ở terminal; stdin/stdout không phải terminal, hoặc đang trong phiên Claude ⇒ mã 3.
  - Nội dung đổi giữa lúc xem và lúc gõ DONG-Y ⇒ không ghi gì. Việc MỚI lộ ra sau khi ghi ⇒ trình gói mới, hỏi lại.
  - Mọi từ chối của công cụ gốc giữ nguyên; bước nào từ chối thì dừng ở đó, chạy lại nút là đi tiếp từ chỗ dừng.
  - Lời khai của tác giả, quyết định của Hội đồng, nhận xét của phản biện: chỉ nêu là còn thiếu, không điền thay.

    python3 tools/ky_mot_lan.py                    # xem mọi đề tài (chỉ đọc)
    python3 tools/ky_mot_lan.py --study <mã>       # xem một gói
    python3 tools/ky_mot_lan.py --study <mã> --ky  # người có thẩm quyền tự chạy
Mã thoát: 0 xong hoặc không có gì phải ký · 1 còn việc, hoặc không gõ DONG-Y · 2 không đo được · 3 không có terminal/tham số
sai · 10 (khi xem) đang có gói chờ ký. Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

GOC = Path(__file__).resolve().parents[1]
DONG_Y = "DONG-Y"
CAN_KIEM = "Cần bác sĩ kiểm chứng."
CONG_THIET_KE = ("G0", "G1", "G3")
CONG_HO_SO = ("G0", "G1", "G2", "G3")  # phải hết việc của agent thì mới mời bác sĩ: đề cương + hồ sơ nộp Hội đồng
TEN_CONG = {"G0": "câu hỏi nghiên cứu", "G1": "thiết kế và đề cương lõi", "G2": "quyết định của Hội đồng Đạo đức",
            "G3": "cỡ mẫu và bộ biến số", "G4": "kế hoạch phân tích thống kê", "G5": "khoá dữ liệu",
            "G7": "bản thảo", "G8": "phản biện độc lập", "G9": "liêm chính tác giả", "G10": "gói phát hành"}
TEN_HO_SO = {**TEN_CONG, "G2": "hồ sơ nộp Hội đồng Đạo đức"}
LOI_G4 = (("epv_vif_reviewed", "đã rà số biến cố trên mỗi biến và đa cộng tuyến (mục 5)"),
          ("missing_data_mechanism_confirmed", "đồng ý cơ chế và cách xử lý dữ liệu thiếu (mục 6)"),
          ("subgroup_multiplicity_predefined_confirmed", "nhóm con và cách xử lý đa so sánh được định trước khi có dữ liệu"))


class KhongDoDuoc(RuntimeError):
    """Không đo được — không phải «đã xong», không phải «chưa đạt»."""


@dataclass
class Viec:
    """Một xác nhận đã sẵn sàng: `noi_dung` là điều người ký đọc, `lam` chạy sau DONG-Y và trả mã thoát."""
    ma: str
    ten: str
    noi_dung: List[str]
    lam: Callable[[], int]
    doc: List[str] = field(default_factory=list)

    def dau(self) -> str:
        return hashlib.sha256("\n".join([self.ma, *self.noi_dung, *self.doc]).encode("utf-8")).hexdigest()


@dataclass
class Goi:
    viec: List[Viec] = field(default_factory=list)
    cho: List[Tuple[str, str]] = field(default_factory=list)  # (ai, việc) — chưa ký được, nêu rõ chờ ai
    nhap_g2: bool = False
    luu_y: List[str] = field(default_factory=list)  # người ký cần biết; không chặn
    thong_qua: str = ""  # lời điều phối tổng chịu trách nhiệm về gói, kèm số đo

    def dau(self) -> str:
        return hashlib.sha256("".join(v.dau() for v in self.viec).encode("utf-8")).hexdigest()


def tim_yk(goc: Path = GOC) -> Path:
    """Repo y khoa: cạnh cây này, hoặc ở cây chính khi đang chạy trong worktree."""
    if (goc / "medical-ebm-automation" / "tools").is_dir():
        return goc / "medical-ebm-automation"
    r = subprocess.run(["git", "-C", str(goc), "config", "ebm.cayChinh"], capture_output=True, text=True, encoding="utf-8")
    p = Path(r.stdout.strip() or ".") / "medical-ebm-automation"
    if not (p / "tools").is_dir():
        raise KhongDoDuoc("không thấy repo y khoa cạnh repo này")
    return p


def de_tai_that(yk: Path) -> List[str]:
    ra = []
    for p in sorted((yk / "exports").glob("*/study_meta.json")):
        try:
            m = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if m.get("study_kind") != "synthetic_test" and (p.parent / "G0_checkpoint.json").is_file():
            ra.append(p.parent.name)
    return ra


def ma_nguoi_ky(ra: Path) -> Optional[str]:
    """Mã tham chiếu chủ nhiệm đã dùng trong hồ sơ (cột người duyệt công thức). Không đoán: chưa có thì hỏi."""
    dem: Counter = Counter()
    try:
        with (ra / "_bien-phai-sinh.csv").open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                m = re.match(r"PI:([A-Za-z0-9][\w.-]{1,40}):", str(r.get("nguoi_duyet") or ""))
                if m:
                    dem[m.group(1)] += 1
    except OSError:
        pass
    return dem.most_common(1)[0][0] if dem else None


class BoDo:
    """Cầu tới công cụ của repo y khoa. Test thay lớp này; mặc định gọi công cụ thật."""

    def __init__(self, yk: Path, study: str, ref: Optional[str]) -> None:
        self.yk, self.study, self.ra, self.ref = yk, study, yk / "exports" / study, ref
        if str(yk / "tools") not in sys.path:
            sys.path.insert(0, str(yk / "tools"))
        import bang_bien_g3 as BB
        import bien_phai_sinh as BPS
        import buoc_dang_mo as BDM
        import chay_xuyen_suot as CXS
        import ma_tran_muc_tieu_bien as MT
        import xac_nhan_lai_cong as XNL
        self.BB, self.BPS, self.BDM, self.CXS, self.MT, self.XNL = BB, BPS, BDM, CXS, MT, XNL

    def lenh(self, *ds: str) -> int:
        """Chạy công cụ y khoa ngay ở terminal này (công cụ hỏi mật khẩu khoá thì người ký gõ trực tiếp)."""
        return subprocess.run([sys.executable, "-B", f"tools/{ds[0]}", *ds[1:]], cwd=self.yk).returncode

    def lang(self, ham: Callable[[], int]) -> int:
        """Chạy bước không cần hỏi thêm: đạt thì chỉ in dòng kết quả, bị từ chối thì in trọn lời công cụ gốc."""
        with contextlib.redirect_stdout(io.StringIO()) as b:
            ma = ham()
        chu = b.getvalue()
        print("\n".join(x for x in chu.splitlines() if x.startswith(("✅", "✓"))) if not ma else chu)
        return ma

    def lenh_lang(self, *ds: str) -> int:
        r = self.goi(*ds)
        return self.lang(lambda: (print(r.stdout + r.stderr), r.returncode)[1])

    def goi(self, *ds: str) -> "subprocess.CompletedProcess[str]":
        return subprocess.run([sys.executable, "-B", f"tools/{ds[0]}", *ds[1:]], cwd=self.yk, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})

    # ── khoá sổ
    def can_khoa(self) -> List[str]:
        """Cổng đã đạt mà sổ chưa khoá (chạy thử, không ghi). Nhờ vậy bước khoá bị từ chối lần trước vẫn được mời lại."""
        r = self.goi("so_khoa.py", "chup", "--study", self.study)
        if "Chấm sống:" not in r.stdout:
            raise KhongDoDuoc("sổ khoá: " + ((r.stdout + r.stderr).strip()[-300:] or f"mã {r.returncode}"))
        return [x.strip()[2:] for x in r.stdout.splitlines() if x.strip().startswith("• ")]

    def chan_khoa(self) -> str:
        """Vì sao lúc này CHƯA khoá được (OneDrive, cây lạc hậu, tệp lệch). Đo TRƯỚC khi xin DONG-Y."""
        r = self.goi("toan_ven_bo_may.py")
        return "" if r.returncode == 0 else "\n".join(
            x for x in (r.stdout + r.stderr).splitlines() if x.lstrip().startswith(("-", "(", "⛔", "🔴"))) or "không đo được"

    def xuyen_cong(self, cong: Tuple[str, ...]) -> Tuple[List[Tuple[str, str]], List[str], int]:
        """Các cổng có nói cùng một điều không: (chỗ lệch chặn gói, chỗ người ký cần biết, số trục đã khớp).

        Lệch mềm mà nguồn nằm ở cổng SAU gói này thì chỉ nêu: khâu sau sửa khi tới lượt, không sửa trước."""
        r = self.goi("nhat_quan_xuyen_cong.py", "--study", self.study, "--json")
        try:
            k = json.loads(r.stdout)
            truc, khop = k["thong_so"], int(k["tong"]["khop"])
        except (ValueError, KeyError, TypeError) as e:
            raise KhongDoDuoc(f"đối chiếu giữa các cổng: {(r.stdout + r.stderr).strip()[-200:]}") from e
        cuoi, vuong, xem = max(int(g[1:]) for g in cong), [], []
        for t in truc:
            if t.get("muc") == "khop" or t.get("cho_khau_mo") or not set(cong) & set(t.get("cong_trach_nhiem") or []):
                continue
            cau = f"{t.get('ten')}: {str(t.get('ghi_chu') or '')[:200]}"
            nguon = [int(x) for x in re.findall(r"G(\d+)", " ".join(str(n.get("cong")) for n in t.get("nguon") or []))]
            if t["muc"] == "lech_cung" or (t["muc"] == "lech_mem" and max(nguon, default=0) <= cuoi):
                vuong.append(("chủ nhiệm" if t.get("vai_giai_quyet") else "agent", f"các cổng còn lệch nhau, {cau}"))
            else:
                xem.append(cau)
        return vuong, xem, khop

    def agent_con_viec(self, cong: Tuple[str, ...] = CONG_HO_SO) -> Tuple[List[str], List[str]]:
        """(việc agent còn phải làm ở các cổng của gói, sản phẩm chưa có phản biện độc lập còn hiệu lực)."""
        def _mot(g: str) -> Tuple[str, List[str]]:
            r = self.goi("hoi_dong_cong.py", "trach-nhiem", "--study", self.study, "--gate", g, "--json")
            try:
                k = json.loads(r.stdout)
                ket = k["ket_luan"]
            except (ValueError, KeyError, TypeError) as e:
                raise KhongDoDuoc(f"phần việc của agent ở {g}: {(r.stdout + r.stderr).strip()[-200:]}") from e
            if ket in ("DAT_TIEU_CHI", "AGENT_XONG_CHO_NGUOI", "CHO_CONG_TRUOC"):
                return "", [str(x) for x in k.get("chat_luong_chua_bao_dam") or []]
            if ket != "AGENT_CON_VIEC":
                raise KhongDoDuoc(f"phần việc của agent ở {g}: {ket}")
            viec = [str(v["id"]) for v in k.get("agent_con_viec") or [] if isinstance(v, dict) and v.get("id")]
            return f"{g}, {TEN_HO_SO.get(g, g)}: chưa hoàn thiện" + (f" ({', '.join(viec[:6])})" if viec else ""), []
        with ThreadPoolExecutor(max_workers=4) as nhom:
            kq = list(nhom.map(_mot, cong))
        return [x for x, _ in kq if x], [m for _, ds in kq for m in ds]

    # ── 1. thiết kế
    def cong_thuc(self) -> Dict[str, Dict[str, str]]:
        chua, _ = self.BB.cong_thuc_chua_duyet(self.ra)
        ps = self.MT.doc_phai_sinh(self.ra)
        return {t: {k: str(v or "") for k, v in ps[t].items()} for t in chua}

    def goi_bang(self) -> Dict[str, Any]:
        """Gói bảng bộ biến. Công thức chưa duyệt cũng nằm trong CÙNG gói này nên không tính là lý do hoãn."""
        cu = self.BB.cong_thuc_chua_duyet
        self.BB.cong_thuc_chua_duyet = lambda _d: ([], "")
        try:
            return self.BB.goi_duyet(self.ra, self.study)
        finally:
            self.BB.cong_thuc_chua_duyet = cu

    def in_goi_bang(self, goi: Dict[str, Any]) -> List[str]:
        with contextlib.redirect_stdout(io.StringIO()) as b:
            self.BB.in_goi_duyet({**goi, "dau": "tính sau khi duyệt công thức"})
        # công thức chưa duyệt đã là việc riêng trong cùng gói; dòng «điểm xem tay» đếm lại cho khớp phần còn in ra
        xem = [x for x in goi.get("xem") or [] if "công thức biến phái sinh chưa có người duyệt" not in x]
        ra = [x for x in b.getvalue().splitlines()[1:] if not x.startswith(("⇒", "Chỉ ghi", "- Dấu nội dung"))
              and "công thức biến phái sinh chưa có người duyệt" not in x]
        return [f"- {len(xem)} điểm máy nhờ xem tay (mục 6 của bảng):" if "điểm máy nhờ PI xem tay" in x else x for x in ra
                if xem or "điểm máy nhờ PI xem tay" not in x]

    def duyet_bang(self) -> int:
        return self.BB.duyet_bang(self.ra, self.study, nhap=lambda _c: DONG_Y)

    def goi_cong(self, g: str) -> Dict[str, Any]:
        try:
            return self.XNL.dung_goi(self.study, g, self.yk)
        except self.XNL.KhongDoDuoc as e:
            raise KhongDoDuoc(f"{g}: {e}") from e

    def xac_nhan(self, g: str) -> int:
        return self.XNL.xac_nhan(self.study, g, self.yk, nhap=lambda _c: DONG_Y)

    # ── 2–4. ký sổ cái
    def truoc_chua_khoa(self, g: str) -> List[str]:
        return [x["gate"] for x in self.BDM.khau_truoc_chua_khoa(self.study, g, self.ra)]

    def buoc_cong(self) -> Tuple[Any, Dict[str, Any], Any]:
        ctx = self.CXS.NguCanh(self.study, exports=self.yk / "exports")
        return ctx, ctx.chuoi(), self.CXS.viec_cua_cong

    def tham_so(self, g: str) -> Dict[str, Any]:
        m = json.loads((self.ra / "study_meta.json").read_text(encoding="utf-8"))
        return (m.get("gate_params") or {}).get(g) or {}

    def ghi_tham_so(self, g: str, them: Dict[str, Any]) -> bytes:
        """Ghi cờ xác nhận người ký vừa đồng ý; trả byte cũ để hoàn nguyên."""
        p = self.ra / "study_meta.json"
        cu = p.read_bytes()
        m = json.loads(cu.decode("utf-8"))
        m.setdefault("gate_params", {}).setdefault(g, {}).update(them)
        p.write_text(json.dumps(m, ensure_ascii=False, indent=2) + ("\n" if cu.endswith(b"\n") else ""),
                     encoding="utf-8", newline="\n")
        return cu


def _bam_tep(p: Path) -> str:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    except OSError:
        return "không đọc được"


def dieu_phoi_tong(d: Any, goi: Goi, cong: Tuple[str, ...]) -> bool:
    """Điều phối tổng xét gói trước khi tới chủ nhiệm. Chưa thông qua ⇒ rút gói, nêu việc còn lại; không phiền bác sĩ."""
    dang_do, chua_pb = d.agent_con_viec(cong)
    vuong, xem, khop = d.xuyen_cong(cong)
    if chua_pb:
        goi.luu_y.append(f"{', '.join(chua_pb)}: chưa có phản biện độc lập cho bản hiện tại (phản biện là tư vấn, không chặn)")
    goi.luu_y.extend(f"đối chiếu giữa các cổng còn chỗ cần xem, {x}" for x in xem)
    if dang_do or vuong:
        goi.viec.clear()
        goi.cho += [*(("agent", x) for x in dang_do), *vuong]
        return False
    goi.thong_qua = (f"Điều phối tổng đã thông qua và chịu trách nhiệm về gói này: {', '.join(cong)} hết việc của agent, "
                     f"{khop} điểm đối chiếu giữa các cổng khớp, {len(goi.luu_y)} điều cần chủ nhiệm biết.")
    return True


def gom_thiet_ke(d: Any, goi: Goi) -> None:
    ct = d.cong_thuc()
    if ct and not d.ref:
        goi.cho.append(("chủ nhiệm", "chưa có mã người ký trong hồ sơ; chạy --ky sẽ hỏi"))
    bang = d.goi_bang()
    if bang.get("khong_do"):
        goi.cho.append(("agent", f"bảng bộ biến: {bang.get('chan')}"))
    elif bang.get("chan"):
        goi.cho.append(("agent", f"bảng bộ biến: {bang['chan']}"))
    else:
        if ct:
            goi.viec.append(Viec("cong-thuc", f"Duyệt {len(ct)} công thức biến phái sinh", [
                f"{t}: {r.get('nhan') or r.get('dinh_nghia') or ''}".rstrip(": ") + f"\n      = {r.get('cong_thuc')}"
                for t, r in ct.items()],
                lambda: d.lenh_lang("bien_phai_sinh.py", "duyet", "--study", d.study, "--vai", "PI", "--tham-chieu", str(d.ref),
                               "--bien", ",".join(ct), "--ap-dung")))
        if ct or not bang.get("xong"):
            goi.viec.append(Viec("bang-bien", "Duyệt bảng bộ biến", d.in_goi_bang(bang), lambda: d.lang(d.duyet_bang), [bang["tep"]]))
    for g in CONG_THIET_KE:
        k = d.goi_cong(g)
        if k["trang_thai"] == "PASS":
            continue
        if not k.get("san_sang"):
            goi.cho.append(("agent", f"{g}: {k.get('du_kien_ly_do') or k.get('ket_luan')}"))
            continue
        goi.viec.append(Viec(f"xac-nhan-{g}", f"Xác nhận {g}, {TEN_CONG[g]}", [
            f"nội dung đã đổi từ lần xác nhận trước (dấu {k.get('dau_cu') or 'chưa có'} thành {k.get('dau_moi')})"],
            lambda g=g: d.lang(lambda: d.xac_nhan(g)), [f"{x['path']} [{str(x.get('sha256') or '')[:16]}]" for x in k.get("tai_lieu") or []]))
    if goi.viec and not dieu_phoi_tong(d, goi, CONG_HO_SO):
        return
    san = d.can_khoa()
    if goi.viec or san:
        goi.viec.append(Viec("khoa", "Khoá sổ các cổng đạt chuẩn, giữ nguyên bản đã khoá trước đó", san or [
            "máy chấm lại trước khi khoá; cổng nào chưa đạt thì bị từ chối và nêu lý do"],
            lambda: d.lenh("so_khoa.py", "chup", "--study", d.study, "--ghi")))


def _ky_so_cai(d: Any, ctx: Any, g: str) -> int:
    tep = re.search(r"--artifact\s+(\S+)", ctx.lenh_ky(g)[0])
    if not tep:
        print(f"Không xác định được tệp phải ký của {g}.")
        return 2
    return d.lenh("approve_gate.py", "--study", d.study, "--gate", g, "--artifact", tep.group(1).strip("'\""),
                  "--reviewer-role", "PI", "--reviewer-ref", str(d.ref))


def _ky_g4(d: Any, ctx: Any) -> int:
    ts = d.tham_so("G4")
    vai = str(ts.get("reviewed_by_role") or "")
    cu = d.ghi_tham_so("G4", {**{k: True for k, _ in LOI_G4},
                              "reviewed_by_role": vai if vai in ("PI", "STATISTICIAN") else "PI"})
    ma = d.xac_nhan("G4")
    if ma:
        (d.ra / "study_meta.json").write_bytes(cu)
        return ma
    return _ky_so_cai(d, ctx, "G4")


def _doc_g7(d: Any, dau: str) -> int:
    from datetime import datetime
    d.ghi_tham_so("G7", {"manuscript_reviewed_confirmed": True, "dau_van_tay_chot": dau, "reviewed_by_role": "PI",
                         "reviewed_at": datetime.now().astimezone().isoformat(timespec="seconds")})
    return d.lenh("g7_quality_gate.py", "--study", d.study)


def gom_ky(d: Any, goi: Goi) -> None:
    """Cổng đầu tiên còn mở sau thiết kế. Mỗi lần chỉ một cổng ký sổ cái: gói của cổng sau chưa tồn tại khi cổng trước chưa ký."""
    ctx, chuoi, viec_cua_cong = d.buoc_cong()
    for g in ("G2", "G4", "G5", "G7", "G8", "G9", "G10"):
        hang = next((r for r in chuoi.get("cong") or [] if r.get("gate") == g), {})
        if hang.get("da_khoa") is True:
            continue
        truoc = d.truoc_chua_khoa(g)
        if truoc:
            goi.cho.append(("hệ", f"{g}, {TEN_CONG[g]}: chờ {', '.join(truoc)} khoá trước"))
            return
        b = viec_cua_cong(ctx, chuoi, g)
        muc = set(re.findall(r"G\d+-HUMAN-\w+", " ".join(b.chi_tiet)))
        if g == "G2" and b.ma == "G2.ky":
            goi.nhap_g2 = True
            goi.cho.append(("Hội đồng Đạo đức", "G2: hồ sơ đã đủ để nộp, không cần ký; khi có văn bản chấp thuận thì bấm nút này để nhập số và ngày"))
        elif g == "G8":
            goi.cho.append(("người phản biện", f"G8: {b.viec}"))
        elif g == "G4" and b.loai == "nguoi" and muc <= {f"G4-HUMAN-0{i}" for i in range(1, 9)} and b.ma != "G4.du_kien":
            sap = re.search(r"--artifact\s+(\S+)", ctx.lenh_ky("G4")[0])
            tep = sap.group(1).strip("'\"") if sap else "?"
            goi.viec.append(Viec("ky-G4", "Ký G4, khoá kế hoạch phân tích trước khi có dữ liệu", [
                *(f"tôi {x}" for _, x in LOI_G4), "sau khi ký, sửa kế hoạch phải ghi thành bản bổ sung"],
                lambda: _ky_g4(d, ctx), [f"{tep} [{_bam_tep(d.yk / tep)}]"]))
        elif g == "G7" and muc and muc <= {"G7-HUMAN-04", "G7-HUMAN-05"}:
            dau = re.search(r'dau_van_tay_chot="([0-9a-f]{8,64})"', json.dumps(hang, ensure_ascii=False).replace('\\"', '"'))
            if dau:
                goi.viec.append(Viec("doc-G7", "Xác nhận đã đọc trọn bản thảo", [f"dấu bản thảo {dau.group(1)}"],
                                     lambda: _doc_g7(d, dau.group(1)), [str(ctx.tep("G7_A8_MANUSCRIPT_{study}.md").name)]))
            else:
                goi.cho.append(("chủ nhiệm", "G7: đọc bản thảo; không lấy được dấu nội dung để ghi"))
        elif g in ("G5", "G9", "G10") and b.ma == f"{g}.ky":
            goi.viec.append(Viec(f"ky-{g}", f"Ký {g}, {TEN_CONG[g]}", [b.viec, *b.chi_tiet[:1]],
                                 lambda g=g: _ky_so_cai(d, ctx, g), [ctx.lenh_ky(g)[0]]))
        else:
            ai = {"nguoi": "chủ nhiệm", "agent": "agent"}.get(b.loai, "hệ")
            goi.cho.append((ai, f"{g}: {b.viec}" + (f" ({'; '.join(b.chi_tiet[:3])})" if b.chi_tiet else "")))
        return


def gom(d: Any) -> Goi:
    """Gói ký hiện tại. Còn việc ở thiết kế thì chưa xét các cổng sau."""
    goi = Goi()
    gom_thiet_ke(d, goi)
    if not goi.viec and not any(ai == "agent" for ai, _ in goi.cho):
        gom_ky(d, goi)
        if goi.viec:
            dieu_phoi_tong(d, goi, tuple(dict.fromkeys(v.ma.rsplit("-", 1)[-1] for v in goi.viec)))
    return goi


def in_goi(study: str, goi: Goi, chi_tiet: bool = True) -> None:
    print(f"\n══ {study}")
    if goi.viec:
        print(f"Hệ đã làm xong phần của mình. {len(goi.viec)} mục chờ bác sĩ xác thực MỘT lần để thông qua:")
        for i, v in enumerate(goi.viec, 1):
            print(f"\n{i}. {v.ten}")
            if chi_tiet:
                for x in v.noi_dung:
                    print(f"   {x}")
                for x in v.doc:
                    print(f"   đọc: {x}")
    else:
        print("Chưa có gì cần bác sĩ xác thực lúc này.")
    if goi.viec and goi.thong_qua:
        print(f"\n{goi.thong_qua}")
    for x in goi.luu_y:
        print(f"\n  Lưu ý trước khi xác thực: {x}")
    for ai, x in goi.cho:
        print(f"  Chờ {ai}: {x}")


def ky(d: Any, nhap: Callable[[str], str] = input, toi_da: int = 6) -> int:
    """Vòng ký: trình gói → một DONG-Y → làm lần lượt → gom lại. Việc mới lộ ra thì trình gói mới, không ký ngầm."""
    if not d.ref:
        r = nhap("Mã tham chiếu chủ nhiệm (ví dụ PI-01; không ghi họ tên, số điện thoại): ").strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{1,40}", r):
            print("Mã không hợp lệ ⇒ không ghi gì.")
            return 1
        d.ref = r
    for _ in range(toi_da):
        goi = gom(d)
        in_goi(d.study, goi)
        if goi.nhap_g2 and nhap("\nĐã có quyết định chấp thuận bằng văn bản? Gõ CO để nhập, Enter để thôi: ").strip() == "CO":
            if d.lenh("trinh_ky_cong.py", "--study", d.study, "--gate", "G2"):
                return 1
            continue
        if not goi.viec:
            return 1 if goi.cho else 0
        chan = d.chan_khoa()
        if chan:
            print(f"\nChưa thông qua được lúc này vì máy chưa đủ điều kiện khoá; chưa ghi gì:\n{chan}")
            return 1
        if nhap(f"\nĐã đọc và đồng ý cả {len(goi.viec)} mục trên? Gõ {DONG_Y} để thông qua: ").strip() != DONG_Y:
            print("Không gõ đúng câu xác nhận ⇒ KHÔNG ghi gì.")
            return 1
        if gom(d).dau() != goi.dau():
            print("Nội dung vừa đổi trong lúc đọc ⇒ KHÔNG ghi gì. Chạy lại để xem bản mới.")
            return 1
        for i, v in enumerate(goi.viec, 1):
            print(f"\n── {i}/{len(goi.viec)} {v.ten}")
            ma = v.lam()
            if ma:
                print(f"\nDừng ở việc {i}: công cụ gốc từ chối (mã {ma}), lý do ở ngay trên. Đã ghi xong {i - 1} việc trước đó. "
                      "Xử lý xong chạy lại nút này, nó đi tiếp từ đây." if i > 1 else
                      f"\nDừng: công cụ gốc từ chối (mã {ma}), lý do ở ngay trên. Chưa việc nào được ghi.")
                return 1
    print("Đã qua nhiều vòng mà vẫn còn việc; chạy lại để xem.")
    return 1


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Một nút ký cho cả đề tài. " + CAN_KIEM)
    ap.add_argument("--study")
    ap.add_argument("--ky", action="store_true", help="người có thẩm quyền tự chạy ở terminal")
    ap.add_argument("--gon", action="store_true", help="khi xem: chỉ in tên việc")
    ap.add_argument("--yk", type=Path, help="repo y khoa (mặc định tự tìm)")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 3 if e.code else 0
    if a.ky and (os.environ.get("CLAUDECODE") or not (sys.stdin.isatty() and sys.stdout.isatty())):
        print("Từ chối: chỉ người có thẩm quyền tự chạy --ky ở Terminal; agent không ký thay.", file=sys.stderr)
        return 3
    try:
        yk = (a.yk or tim_yk()).resolve()
        ds = de_tai_that(yk)
        if a.study and a.study not in ds:
            print(f"Không thấy đề tài {a.study}.", file=sys.stderr)
            return 3
        co = False
        for s in [a.study] if a.study else ds:
            d = BoDo(yk, s, ma_nguoi_ky(yk / "exports" / s))
            if a.ky and a.study:
                return ky(d)
            goi = gom(d)
            in_goi(s, goi, not a.gon)
            co = co or bool(goi.viec)
        if a.ky:
            chon = input(f"\nXác thực đề tài nào? Gõ số 1 tới {len(ds)}, Enter để thôi: ").strip()
            if chon.isdigit() and 1 <= int(chon) <= len(ds):
                s = ds[int(chon) - 1]
                return ky(BoDo(yk, s, ma_nguoi_ky(yk / "exports" / s)))
            return 1
    except KhongDoDuoc as e:
        print(f"⚪ KHÔNG ĐO ĐƯỢC: {e}. Không phải «đã xong».", file=sys.stderr)
        return 2
    print("\n" + CAN_KIEM)
    return 10 if co else 0


if __name__ == "__main__":
    _py = Path.home() / ".ebm-venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if _py.is_file() and Path(sys.prefix).resolve() != _py.parents[1].resolve():
        sys.exit(subprocess.run([str(_py), "-B", __file__, *sys.argv[1:]]).returncode)
    sys.exit(main())
