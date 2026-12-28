#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ky_mot_lan.py — hệ làm xong hết rồi mới trình MỘT gói, bác sĩ xác thực MỘT lần để thông qua (bác sĩ 27/12/2026:
«Bây giờ thu gom lại cho gọn gàng giúp hệ thống vận hành một cách tốt nhất,tự động nhất;Vì hệ hiện tại ký cổng nhiều quá» và
«ký là khi hệ thống phải hoàn thiện tất cả vấn đề như hồ sơ nộp hội đồng y đức,đề cương phải hoàn thiện đúng chuẩn […] nên
ký ở đây chỉ là tôi xác thực để thông qua»). Agent còn việc ở đề cương, cỡ mẫu hay hồ sơ nộp Hội đồng ⇒ KHÔNG trình gói.
Mọi gói phải qua điều phối tổng trước (bác sĩ 27/12/2026: «Tất cả vấn đề điều phối tổng thông qua và phải chịu trách nhiệm
trước chủ nhiệm đề tài»): phần việc của agent đã hết, các cổng nói cùng một điều, máy đã làm thử trọn gói trên bản sao và thấy gõ
xong là khoá được (chuẩn khoá của repo y khoa), và điều phối tổng đã thẩm định đúng gói này qua bảy bước (phiếu
`tham_dinh_ket_luan.py` của repo y khoa, bác sĩ 27/12/2026); điều chưa bảo đảm phải nêu ra. Còn câu bác sĩ phải quyết trước (sổ
`quyet_dinh_cho.py`, chung với hòm việc) thì cũng KHÔNG trình gói: nút nêu đúng câu ấy, kèm khuyến nghị và hạn.

Trước đây một quyết định tách thành nhiều lệnh dài phải gõ đúng thứ tự (khoá lại G1 và G3 của một đề tài: bốn lệnh, ba lần
xác nhận). Công cụ này KHÔNG phải đường ký mới và không bớt cổng nào: nó gọi lại đúng các công cụ của repo y khoa, theo đúng
thứ tự, sau khi đã cho người ký xem trọn nội dung. Bốn lần ngồi cho một đề tài (đề tài mới thêm lần 0: chốt đề tài và mục
tiêu trên phiếu đề xuất G0–G1, công cụ `de_xuat_g0_g1.py chot` hỏi từng dữ kiện):

  1. Đề cương và hồ sơ nộp Hội đồng đã đủ (G0–G3 hết việc của agent): công thức biến phái sinh · bảng bộ biến · xác nhận G0, G1, G3 · khoá sổ
  2. Sau Hội đồng      G2 chỉ giao hồ sơ, không ký; có văn bản của Hội đồng thì nhập (công cụ riêng hỏi từng ô) · kế hoạch phân tích G4
  3. Khoá dữ liệu      G5
  4. Trước công bố     đọc bản thảo G7 · (phản biện G8 do người phản biện) · liêm chính G9 · gói phát hành G10

Giữ nguyên:
  - Chỉ người có thẩm quyền tự chạy `--ky` ở terminal; stdin/stdout không phải terminal, hoặc đang trong phiên Claude ⇒ mã 3.
  - Từ bản đồ 3D (`--ky-tren-ban-do`, bác sĩ 28/12/2026: «Tất cả phải được thực hiện chi tiết trên bản đồ 3D»): bác sĩ đọc trọn gói trên bản đồ,
    công cụ NÀY tự hỏi DONG-Y bằng hộp của hệ điều hành (`hop_hoi_may.py`). Trang và máy chủ bản đồ không chuyển được lời đồng ý nào, nên agent
    có gọi cũng chỉ làm hiện một hộp trên màn hình bác sĩ. Gói đo lại ngay trước khi ghi phải trùng từng chữ với bản đã đọc.
  - Hai việc nhiều câu (nhập quyết định của Hội đồng, chốt đề tài mới): bác sĩ điền một phiếu trên bản đồ, `phieu_ban_do.py` trả lời công cụ gốc bằng
    đúng các ô ấy; lời đồng ý cuối vẫn gõ ở hộp của hệ điều hành, hộp kê đủ những gì công cụ đã nhận.
  - Nội dung đổi giữa lúc xem và lúc gõ DONG-Y ⇒ không ghi gì. Việc MỚI lộ ra sau khi ghi ⇒ trình gói mới, hỏi lại.
  - Mọi từ chối của công cụ gốc giữ nguyên; bước nào từ chối thì dừng ở đó, chạy lại nút là đi tiếp từ chỗ dừng.
  - Lời khai của tác giả, quyết định của Hội đồng, nhận xét của phản biện: chỉ nêu là còn thiếu, không điền thay.

    python3 tools/ky_mot_lan.py                    # xem mọi đề tài (chỉ đọc)
    python3 tools/ky_mot_lan.py --study <mã>       # xem một gói
    python3 tools/ky_mot_lan.py --study <mã> --cho-tham-dinh   # JSON: gói chờ điều phối tổng thẩm định, kèm dấu; và gói đã trình, để bản đồ 3D hiện
    python3 tools/ky_mot_lan.py --study <mã> --ky  # người có thẩm quyền tự chạy
Mã thoát: 0 xong hoặc không có gì phải ký · 1 còn việc, hoặc không gõ DONG-Y · 2 không đo được · 3 không có terminal/tham số
sai · 4 máy không hiện được hộp hỏi (chỉ khi gọi từ bản đồ) · 10 (khi xem) đang có gói chờ ký. Sửa tệp này hoặc sửa bước ký của repo y khoa thì chạy thêm `tools/thu_nut_tron_vong.py`:
bộ đo giả của phép thử nhanh không thấy lỗi ở chỗ nối với công cụ thật. Cần bác sĩ kiểm chứng."""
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
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import hop_hoi_may as HH  # noqa: E402 — hỏi người bằng hộp của hệ điều hành
import phieu_ban_do as PB  # noqa: E402 — phiếu bác sĩ điền trên bản đồ
import quyet_dinh_cho as QDC  # noqa: E402 — câu đang chờ bác sĩ, sổ chung với hòm việc

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

GOC = Path(__file__).resolve().parents[1]
DONG_Y = "DONG-Y"
DANG_KIEM = "\nĐang kiểm {}, khoảng một hai phút…"  # máy đo thật nên lâu; không nói thì người bấm tưởng nút treo
DANG_GHI = "\nĐã nhận lời đồng ý. Máy so lại lần cuối rồi mới ghi, khoảng một hai phút. Đừng đóng cửa sổ này…"
CAN_KIEM = "Cần bác sĩ kiểm chứng."
BAC_SI = "bác sĩ"  # trong `Goi.cho`: gói bị giữ vì còn câu bác sĩ phải trả lời trước
CONG_THIET_KE = ("G0", "G1", "G3")
CONG_HO_SO = ("G0", "G1", "G2", "G3")  # phải hết việc của agent thì mới mời bác sĩ: đề cương + hồ sơ nộp Hội đồng
TEN_CONG = {"G0": "câu hỏi nghiên cứu", "G1": "thiết kế và đề cương lõi", "G2": "quyết định của Hội đồng Đạo đức",
            "G3": "cỡ mẫu và bộ biến số", "G4": "kế hoạch phân tích thống kê", "G5": "khoá dữ liệu",
            "G7": "bản thảo", "G8": "phản biện độc lập", "G9": "liêm chính tác giả", "G10": "gói phát hành"}
TEN_HO_SO = {**TEN_CONG, "G2": "hồ sơ nộp Hội đồng Đạo đức"}
CONG_CHU_NHIEM_KY = ("G4", "G5", "G9", "G10")  # cổng mà vai chủ nhiệm ghi được quyết định vào sổ cái
THU_HOI = "thu-hoi"
DAU_BAO = "@@"  # đầu dòng máy đọc: bản đồ 3D hiện từng bước đang làm
MA_KHONG_HOP = 4
CUA_NGUOI = {"nguoi": "chủ nhiệm", "chi_phi": "chủ nhiệm"}  # loại bước còn lại (soạn, chạy máy, gỡ lỗi) là việc của điều phối tổng
LOI_G3 = (("effect_source_confirmed", "đã xem nguồn của tham số chính dùng để tính cỡ mẫu"),
          ("assumptions_confirmed", "đồng ý các giả định phụ ở bảng tham số (bỏ cuộc, tỷ lệ biến cố, độ lệch chuẩn, tỷ lệ hiện mắc)"),
          ("hypothesis_confirmed", "đồng ý loại giả thuyết của phép tính"),
          ("recruitment_feasibility_confirmed", "xác nhận cơ sở tuyển đủ cỡ mẫu này trong thời gian thu thập"))
LOI_G4 = (("epv_vif_reviewed", "đã rà số biến cố trên mỗi biến và đa cộng tuyến (mục 5)"),
          ("missing_data_mechanism_confirmed", "đồng ý cơ chế và cách xử lý dữ liệu thiếu (mục 6)"),
          ("subgroup_multiplicity_predefined_confirmed", "xác nhận nhóm con và cách xử lý đa so sánh đã định trước khi có dữ liệu"))
LOI_KY = {"G5": "đồng ý khoá bộ dữ liệu này; từ đây chỉ phân tích trên đúng bản đã khoá",
          "G9": "xác nhận từng tác giả đã tự khai và bộ khai báo là đúng: đóng góp, xung đột lợi ích, tài trợ, dùng AI, chia sẻ dữ liệu",
          "G10": "đồng ý phát hành đúng các tệp trong gói này"}
MUC_DICH_GOI = {"ETHICS_SUBMISSION": "trình Hội đồng Đạo đức", "REGISTRY_UPDATE": "cập nhật bản đăng ký nghiên cứu",
                "JOURNAL_SUBMISSION": "nộp tạp chí", "INSTITUTIONAL_ARCHIVE": "lưu trữ tại đơn vị",
                "INTERNAL_HANDOFF": "bàn giao nội bộ", "RESEARCH_DOSSIER": "hồ sơ nghiên cứu hoàn chỉnh"}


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
    tu_hoi: bool = False  # công cụ gốc tự hỏi từng dữ kiện rồi tự xin DONG-Y: không hỏi đồng ý hai lần
    thu: Optional[Callable[[Path], int]] = None  # cùng việc đó làm trên bản sao hồ sơ, để biết trước có khoá được không

    def dau(self) -> str:
        return hashlib.sha256("\n".join([self.ma, *self.noi_dung, *self.doc]).encode("utf-8")).hexdigest()


@dataclass
class Goi:
    viec: List[Viec] = field(default_factory=list)
    cho: List[Tuple[str, str]] = field(default_factory=list)  # (ai, việc) — chưa ký được, nêu rõ chờ ai
    nhap_g2: bool = False
    o_hoi: List[Dict[str, Any]] = field(default_factory=list)  # các ô bác sĩ điền trên bản đồ; rỗng là gói chỉ cần một lời đồng ý
    ho_so: List[str] = field(default_factory=list)  # bộ hồ sơ bác sĩ mang nộp Hội đồng, để mở ngay từ gói
    luu_y: List[str] = field(default_factory=list)  # người ký cần biết; không chặn
    thong_qua: str = ""  # lời điều phối tổng chịu trách nhiệm về gói, kèm số đo
    tham_dinh: List[str] = field(default_factory=list)  # phiếu bảy bước của điều phối tổng, cho chủ nhiệm đọc
    cho_tham_dinh: Dict[str, Any] = field(default_factory=dict)  # gói đã xong phần máy, còn chờ điều phối tổng thẩm định
    cho_quyet: List[Dict[str, Any]] = field(default_factory=list)  # câu của đề tài mà chỉ bác sĩ trả lời được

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
    """Mã tham chiếu chủ nhiệm đã dùng trong hồ sơ: cột người duyệt công thức, chưa có thì sổ cái. Không đoán: chưa có đâu thì hỏi."""
    dem: Counter = Counter()
    try:
        with (ra / "_bien-phai-sinh.csv").open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                m = re.match(r"PI:([A-Za-z0-9][\w.-]{1,40}):", str(r.get("nguoi_duyet") or ""))
                if m:
                    dem[m.group(1)] += 1
    except OSError:
        pass
    if not dem:
        with contextlib.suppress(OSError, ValueError, AttributeError, TypeError):
            dem.update(m for r in json.loads((ra / "approval_ledger.json").read_text(encoding="utf-8")) if r.get("reviewer_role") == "PI"
                       for m in [str(r.get("reviewer_identity_reference") or "")] if re.fullmatch(r"[A-Za-z0-9][\w.-]{1,40}", m))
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
        import chuan_khoa as CK
        import ma_tran_muc_tieu_bien as MT
        import so_khoa as SK
        import tham_dinh_ket_luan as TD
        import xac_nhan_lai_cong as XNL
        self.BB, self.BPS, self.BDM, self.CXS, self.MT, self.XNL, self.TD, self.CK, self.SK = BB, BPS, BDM, CXS, MT, XNL, TD, CK, SK
        self._khoa: Dict[str, List[str]] = {}  # dấu gói → vì sao chưa khoá được; gói không đổi thì không đo lại
        self.hoi: Optional[Callable[[str, bool], Optional[str]]] = None  # không có cửa sổ lệnh thì câu công cụ tự hỏi đi qua đây

    def lenh(self, *ds: str) -> int:
        """Chạy công cụ y khoa ngay ở terminal này (công cụ hỏi mật khẩu khoá thì người ký gõ trực tiếp). Từ bản đồ thì mọi câu nó hỏi đi qua `hoi`."""
        lenh = [sys.executable, "-B", f"tools/{ds[0]}", *ds[1:]]
        if self.hoi:
            return HH.chay_hoi_qua_hop(lenh, self.yk, self.hoi, lambda x: print(x, end="", flush=True))
        return subprocess.run(lenh, cwd=self.yk).returncode

    def lang(self, ham: Callable[[], int]) -> int:
        """Chạy bước không cần hỏi thêm: đạt thì chỉ in dòng kết quả, bị từ chối thì in trọn lời công cụ gốc."""
        with contextlib.redirect_stdout(io.StringIO()) as b:
            ma = ham()
        chu = b.getvalue()
        # câu «Bước kế: <lệnh>» của công cụ gốc là để chạy rời; ở đây nút tự làm bước ấy
        print("\n".join(x.split(" Bước kế:")[0] for x in chu.splitlines() if x.startswith(("✅", "✓"))) if not ma else chu)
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

    def chua_khoa_duoc(self, goi: Goi) -> List[str]:
        """Chủ nhiệm gõ đồng ý xong mà bước khoá vẫn từ chối thì vì sao; rỗng là khoá được. Luật có sẵn của hệ nghiên cứu: «gói ký chỉ
        trình khi chuẩn khoá đạt» (R-26). Nút này từng không đo, nên có thể mời xác thực một gói mà ngay sau đó máy không khoá."""
        dau = goi.dau()
        if dau not in self._khoa:
            try:
                self._khoa[dau] = self._thu_khoa(goi.viec) if any(v.thu for v in goi.viec) else [
                    x for g in dict.fromkeys(v.ma.rsplit("-", 1)[-1] for v in goi.viec if v.ma != THU_HOI) for x in self._chuan_truoc_ky(g)]
            except Exception as e:  # noqa: BLE001 — không thử được thì nói không đo được, không coi là khoá được
                raise KhongDoDuoc(f"thử bước khoá: {type(e).__name__}: {str(e)[:200]}") from e
        return self._khoa[dau]

    def _thu_khoa(self, viec: List[Viec]) -> List[str]:
        """Làm thử trọn gói thiết kế trên bản sao, theo đúng thứ tự, rồi chạy đúng bước khoá sổ ở chế độ không ghi."""
        with tempfile.TemporaryDirectory(prefix="thu-khoa-") as t, contextlib.redirect_stdout(io.StringIO()) as chu:
            ra = self.XNL._chep_tam(self.ra, self.study, Path(t))
            for v in viec:
                if v.thu and v.thu(ra):
                    return [f"{v.ten}: làm thử trên bản sao đã bị từ chối ({' '.join(chu.getvalue().split())[-300:]})"]
            k = self.SK.chup(ra / "qms", ra, self.study, {"vai": "he_thong", "ma": "ky_mot_lan"})
            tu_choi = dict(k["tu_choi"])
            for g in CONG_THIET_KE:
                if g not in tu_choi and not k["khoa_song"].get(g):  # không bị từ chối nhưng cũng không khoá: còn tiêu chí ngoài gói
                    c = self.CK.danh_gia(self.study, g, ra)
                    tu_choi[g] = "; ".join([*c["do"], *c["chua_do"]][:4]) or "chấm lại vẫn chưa đạt"
        return [f"{g}, {TEN_CONG[g]}: xác thực xong vẫn chưa khoá được, {ly}" for g, ly in tu_choi.items()]

    def _chuan_truoc_ky(self, g: str) -> List[str]:
        """Cổng ký sổ cái và hồ sơ nộp Hội đồng: chuẩn khoá của một gói sắp trình (chỉ chữ ký của chính cổng là chưa có)."""
        capa = ((self.SK.doc_so(self.ra / "qms").get("cong") or {}).get(g) or {}).get("mo_boi_capa")
        c = self.CK.danh_gia(self.study, g, self.ra, capa_mo=capa, truoc_ky=True)
        return [] if c["ket"] == "DAT" else [f"{g}, {TEN_HO_SO.get(g, g)}: chưa đủ chuẩn để khoá, {'; '.join([*c['do'], *c['chua_do']][:4])}"]

    def thu_cong_thuc(self, ra: Path, ten: List[str]) -> int:
        cu, self.BPS._study_dir = self.BPS._study_dir, lambda _s: ra
        try:
            return self.BPS.main(["duyet", "--study", self.study, "--vai", "PI", "--tham-chieu", str(self.ref or "PI-thu"), "--bien", ",".join(ten),
                                  "--ap-dung"])
        finally:
            self.BPS._study_dir = cu

    def thu_bang(self, ra: Path) -> int:
        return self.BB.duyet_bang(ra, self.study, nhap=lambda _c: DONG_Y)

    def thu_xac_nhan(self, ra: Path, g: str, them: Dict[str, Any]) -> int:
        if them:
            _ghi_tham_so(ra, g, them)
        return self.XNL.xac_nhan(self.study, g, ra.parents[1], nhap=lambda _c: DONG_Y)

    def xuyen_cong(self, cong: Tuple[str, ...]) -> Tuple[List[Tuple[str, str]], List[str], int]:
        """Các cổng có nói cùng một điều không: (chỗ lệch chặn gói, chỗ người ký cần biết, số trục đã khớp).

        Lệch mềm mà nguồn nằm ở cổng SAU gói này thì chỉ nêu: khâu sau sửa khi tới lượt, không sửa trước. Trục tự khai
        cổng có agent phải sửa (`khau_xu_ly`) thì theo cổng đó: đặc tả phân tích dùng tới G6 nhưng G4 sửa trước khi ký."""
        r = self.goi("nhat_quan_xuyen_cong.py", "--study", self.study, "--json")
        try:
            k = json.loads(r.stdout)
            truc, khop = k["thong_so"], int(k["tong"]["khop"])
        except (ValueError, KeyError, TypeError) as e:
            raise KhongDoDuoc(f"đối chiếu giữa các cổng: {(r.stdout + r.stderr).strip()[-200:]}") from e
        cuoi, vuong, xem, chua = max(int(g[1:]) for g in cong), [], [], []
        for t in truc:
            if t.get("muc") == "khop" or t.get("cho_khau_mo") or not set(cong) & set(t.get("cong_trach_nhiem") or []):
                continue
            if t.get("muc") == "chua_du":
                chua.append(str(t.get("ten")))
                continue
            cau = f"{t.get('ten')}: {str(t.get('ghi_chu') or '')[:200]}"
            nguon = [int(x) for x in re.findall(r"G(\d+)", str(t.get("khau_xu_ly") or [n.get("cong") for n in t.get("nguon") or []]))]
            if t["muc"] == "lech_cung" or (t["muc"] == "lech_mem" and max(nguon, default=0) <= cuoi):
                vuong.append(("chủ nhiệm" if t.get("vai_giai_quyet") else "agent", f"các cổng còn lệch nhau, {cau}"))
            else:
                xem.append(cau)
        if chua:
            xem.append(f"{len(chua)} điểm chưa đối chiếu được vì mới có một nơi ghi, không phải là đã khớp ({'; '.join(chua)})")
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

    def tham_dinh(self, dau: str) -> Tuple[List[str], List[str]]:
        """Phiếu bảy bước của điều phối tổng cho ĐÚNG gói này: (chữ cho chủ nhiệm đọc, []) hoặc ([], còn thiếu gì)."""
        p, thieu = self.TD.hieu_luc(self.study, "goi_xac_thuc", dau=dau)
        return (self.TD.cho_nguoi(p), []) if p else ([], thieu)

    def cho_quyet(self) -> List[Dict[str, Any]]:
        """Câu của đề tài này đang chờ bác sĩ trả lời. Sổ hỏng là không đo được, không phải hết câu."""
        try:
            return QDC.cua_de_tai(self.study, self.yk.parent / "state" / QDC.TEN_SO)
        except QDC.SoHong as e:
            raise KhongDoDuoc(f"sổ quyết định chờ bác sĩ: {e}") from e

    def phe_duyet_cu(self) -> List[Dict[str, Any]]:
        """Phê duyệt ghi khi cổng trước chưa khoá, nay hết hiệu lực CHỈ vì tài liệu đã sửa: đặt lại đúng bản cũ là nó có hiệu lực trở lại.
        Đo bằng bộ giải trình sổ cái của repo y khoa; không đo được là không đo được, không phải là không có."""
        if not (self.ra / "approval_ledger.json").is_file():
            return []
        r = self.goi("giai_trinh_so_cai.py", "do", "--study", self.study, "--json")
        try:
            k = json.loads(r.stdout)
            if k["do_duoc"]:
                return [b for b in k["ban_ghi"] if b["song_lai_neu_khoi_phuc"] and b["ngoai_thu_tu"]]
            ly = "; ".join(k["ly_do_khong_do_duoc"])
        except (ValueError, KeyError, TypeError):
            ly = (r.stdout + r.stderr).strip()[-200:]
        raise KhongDoDuoc(f"phê duyệt cũ trong sổ cái: {ly}")

    # ── 0. đề tài mới
    def chot_dau(self) -> Optional[Tuple[str, str, Path]]:
        """G0 hoặc G1 chưa được chốt lần nào ⇒ (ai, việc, phiếu) theo chuỗi của repo y khoa; None khi đã chốt ít nhất một lần
        (nội dung đổi sau đó đi đường xác nhận lại)."""
        g = next((g for g in ("G0", "G1") if not self.tham_so(g).get("dau_van_tay_chot")), None)
        if g is None:
            return None
        ctx, _, _ = self.buoc_cong()
        b = self.CXS.buoc_de_xuat(ctx, g)
        # công cụ chốt so dấu trên bản .md, nên bác sĩ cũng đọc đúng bản ấy; bản đồ có sẵn nút mở bản Word cùng tên
        phieu = next(iter(sorted(self.ra.glob("PHIEU_CHOT_G0_G1_*.md"))), self.ra)
        if b is None:
            return "agent", f"{g}: chưa dựng được nền bằng chứng để đề xuất; điều phối tổng chạy chay_xuyen_suot.py rồi xem lý do", phieu
        return CUA_NGUOI.get(b.loai, "agent"), f"{g}: {b.viec}", phieu

    def lan_dau(self, g: str, loi: Tuple[Tuple[str, str], ...]) -> Optional[Dict[str, Any]]:
        """Cổng chưa có lời xác nhận nào của người: chấm thử CẢ cổng trên bản sao như thể chủ nhiệm đồng ý từng lời trong `loi`.
        None khi các lời đã có sẵn. Không ghi gì vào hồ sơ."""
        ts = self.tham_so(g)
        them: Dict[str, Any] = {k: True for k, _ in loi if ts.get(k) is not True}
        if not str(ts.get("reviewed_by_role") or "").strip():
            them["reviewed_by_role"] = "PI"
        if not them:
            return None
        with tempfile.TemporaryDirectory(prefix="xac-nhan-lan-dau-") as t:
            ra = self.XNL._chep_tam(self.ra, self.study, Path(t))
            _ghi_tham_so(ra, g, them)
            try:
                k = self.XNL.dung_goi(self.study, g, Path(t))
                if k.get("dau_moi"):
                    self.XNL.ghi_xac_nhan(ra, g, k["dau_moi"], self.XNL._thoi_diem_bay_gio())
                bao = self.XNL.cham(g, self.study, ra, Path(t))
            except self.XNL.KhongDoDuoc as e:
                raise KhongDoDuoc(f"{g}: {e}") from e
        con = [f"{x.get('id')} {x.get('label')}" for n in ("automatic_criteria", "human_criteria") for x in bao.get(n) or []
               if x.get("status") != "PASS"]
        return {**k, "trang_thai": "REVIEW", "san_sang": not con, "them": them, "du_kien_ly_do": "; ".join(con[:4])}

    def o_chot(self) -> List[Dict[str, Any]]:
        """Các câu công cụ chốt sẽ hỏi, theo đúng thứ tự của nó: dữ kiện chỉ bác sĩ biết, rồi ngày tự tra từng nơi đăng ký."""
        import de_xuat_g0_g1 as DX
        dx, meta = DX._doc(self.ra / DX.TEP.format(study=self.study)), DX._doc(self.ra / "study_meta.json")
        can = DX.cong_can_chot(self.study, self.yk)
        tra = ["WHO ICTRP", *(["PROSPERO"] if DX.can_prospero(dx, meta) else []), *(["COMET"] if DX.can_comet(dx, meta) else [])] if "G0" in can else []
        ghi: Dict[str, str] = {}
        for g in can:
            for khoa, o in (dx.get(g) or {}).items():
                cau = DX._chu(o.get("bac_si_kiem")) if isinstance(o, dict) else ""
                if cau:  # một câu hỏi chung cho nhiều mục thì chép đủ các mục
                    gt = o.get("gia_tri")
                    if khoa == "design":  # hồ sơ ghi mã thiết kế; bác sĩ đọc tên
                        from run_g1_auto import _DESIGN_LABEL
                        gt = _DESIGN_LABEL.get(str(gt), gt)
                    ghi[cau] = "\n".join(x for x in (ghi.get(cau), DX._chu(gt)) if x)
        if "COMET" in tra:
            ghi["COMET"] = DX._ket_qua_comet(dx)
        return PB.o_chot(DX.cau_hoi_bac_si(dx, can), tra, ghi)

    def o_g2(self) -> List[Dict[str, Any]]:
        """Các ô của quyết định Hội đồng, kèm phiên bản mà bộ chấm G2 sẽ đem so với văn bản."""
        import g2_quality_gate as G2Q
        import trinh_ky_cong as TKC
        g2 = G2Q._g2_meta(json.loads((self.ra / "study_meta.json").read_text(encoding="utf-8")))
        ban = {"de_cuong": g2.get("protocol_version"), **({"icf": "miễn"} if g2.get("icf_waiver_requested") is True else {"icf_ban": g2.get("icf_version")})}
        return PB.o_g2(TKC.doc_design_code(self.ra), ban)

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
        return _ghi_tham_so(self.ra, g, them)

    def doc_cong(self, g: str, tep_ky: str) -> Tuple[List[str], List[str]]:
        """(điều cần biết, tài liệu phải đọc) của một cổng sắp xác thực, bằng lời thường. Có bản Word thì chỉ nêu bản Word; tệp máy
        mang chữ ký nêu kèm mã băm, để phiếu thẩm định và lời đồng ý gắn vào đúng bản này."""
        import dung_goi_ky as DGK
        ds = [self.ra / x["tep"] for x in DGK.tai_lieu_cong(self.ra, self.study, g)]
        biet = [f"chữ ký gắn vào {Path(tep_ky).name}, bản {_bam_tep(self.yk / tep_ky)}"]
        try:
            if g == "G5":
                ds.insert(0, self.ra / "DATA_LOCK_memo.md")
                k = json.loads((self.ra / "DATA_LOCK_manifest.json").read_text(encoding="utf-8"))
                biet.insert(0, f"bộ dữ liệu có {k['row_count']} dòng, {k['column_count']} biến, khoá ngày {_ngay_vn(k['lock_date'])}, "
                               f"còn {len(k['query_log']['open_queries'])} câu hỏi dữ liệu chưa trả lời")
            elif g == "G10":
                k = json.loads((self.ra / "G10_RELEASE_READINESS.json").read_text(encoding="utf-8"))["release"]
                goi = json.loads((self.yk / tep_ky).read_text(encoding="utf-8"))["release_manifest"]["files"]
                biet.insert(0, f"gói phiên bản {k['package_version']}, mục đích: {MUC_DICH_GOI.get(k['purpose'], k['purpose'])}, "
                               f"nơi nhận: {k['target_system_or_recipient_ref']}; gồm {len(goi)} tệp, kê đủ trong {Path(tep_ky).name}")
        except (OSError, ValueError, KeyError, TypeError) as e:
            raise KhongDoDuoc(f"{g}: không đọc được bản khai của cổng ({type(e).__name__})") from e
        word = {p.stem for p in ds if p.suffix == ".docx"}
        return biet, [f"{p.name} [{_bam_tep(p)}]" for p in ds if p.suffix == ".docx" or (p.suffix == ".md" and p.stem not in word)]

    def dau_ban_thao(self) -> str:
        """Dấu bản thảo mà bộ chấm G7 đang so. Lấy từ báo cáo chấm sống: dò trong câu chữ thì có lúc không thấy, bác sĩ đọc xong
        mà nút không ghi được (lộ ra khi chạy thử trên đề tài giả lập, 27/12/2026)."""
        import g7_quality_gate as G7Q
        dau = str(G7Q.evaluate_study(self.study, self.ra, write=False).get("dau_ban_thao") or "")
        if not re.fullmatch(r"[0-9a-f]{8,64}", dau):
            raise KhongDoDuoc("G7: bộ chấm không trả dấu của bản thảo")
        return dau

    def ho_so_g2(self) -> List[str]:
        """Các tệp của bộ hồ sơ nộp Hội đồng, kèm mã băm: phiếu thẩm định gắn vào đúng bản này."""
        ds = [*sorted(self.ra.glob("G2_A*.md")), *sorted(self.ra.glob("DE_CUONG_NOP_HOI_DONG_*.md"))]
        return [f"{p.name} [{_bam_tep(p)}]" for p in ds]


def _ghi_tham_so(ra: Path, g: str, them: Dict[str, Any]) -> bytes:
    p = ra / "study_meta.json"
    cu = p.read_bytes()
    m = json.loads(cu.decode("utf-8"))
    m.setdefault("gate_params", {}).setdefault(g, {}).update(them)
    p.write_text(json.dumps(m, ensure_ascii=False, indent=2) + ("\n" if cu.endswith(b"\n") else ""), encoding="utf-8", newline="\n")
    return cu


def _ngay_vn(s: Any) -> str:
    return "/".join(reversed(str(s)[:10].split("-")))


def _bam_tep(p: Path) -> str:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    except OSError:
        return "không đọc được"


def dieu_phoi_tong(d: Any, goi: Goi, cong: Tuple[str, ...]) -> bool:
    """Điều phối tổng xét gói trước khi tới chủ nhiệm. Chưa thông qua ⇒ rút gói, nêu việc còn lại; không phiền bác sĩ."""
    cau = QDC.chan_goi(d.cho_quyet(), cong)  # câu trả lời còn có thể đổi nội dung gói, nên chưa mời xác thực và chưa thẩm định
    dang_do, chua_pb = d.agent_con_viec(cong)
    vuong, xem, khop = d.xuyen_cong(cong)
    if chua_pb:
        goi.luu_y.append(f"{', '.join(chua_pb)}: chưa có phản biện độc lập cho bản hiện tại (phản biện là tư vấn, không chặn)")
    goi.luu_y.extend(f"đối chiếu giữa các cổng còn chỗ cần xem, {x}" for x in xem)
    if dang_do or vuong or cau:
        goi.viec.clear()
        goi.cho += [*(("agent", x) for x in dang_do), *vuong]
        if cau:
            goi.cho.append((BAC_SI, f"{len(cau)} câu phải trả lời trước khi trình gói này ({', '.join(m['ma'] for m in cau)})"))
        return False
    chua = [] if goi.viec[0].tu_hoi else d.chua_khoa_duoc(goi)  # chốt câu hỏi lần đầu chưa phải là khoá cổng
    if chua:
        goi.viec.clear()
        goi.cho += [("agent", x) for x in chua]
        return False
    goi.tham_dinh, thieu = d.tham_dinh(goi.dau())
    if not goi.tham_dinh:  # bác sĩ 27/12/2026: mọi kết luận, khuyến nghị của điều phối tổng phải thẩm định độc lập trước
        goi.cho_tham_dinh = {"loai": "goi_xac_thuc", "ma": d.study, "dau": goi.dau(), "thieu": thieu, "luu_y": list(goi.luu_y),
                             "viec": [{"ten": v.ten, "noi_dung": v.noi_dung, "doc": v.doc} for v in goi.viec]}
        goi.viec.clear()
        goi.cho.append(("agent", f"điều phối tổng phải thẩm định bảy bước cho gói này rồi mới trình ({'; '.join(thieu[:3])})"))
        return False
    khop_ = f"{khop} điểm đối chiếu giữa các cổng khớp" if khop else "chưa có điểm nào giữa các cổng xác nhận được là khớp"
    goi.thong_qua = (f"Điều phối tổng đã thông qua và chịu trách nhiệm về gói này: {', '.join(cong)} hết việc của agent, "
                     f"{khop_}, {len(goi.luu_y)} điều cần chủ nhiệm biết.")
    return True


def gom_chot_dau(d: Any, goi: Goi) -> bool:
    """Lần 0 của đề tài mới. Chốt đề tài và mục tiêu là việc của bác sĩ (30/11/2026), nên phải có đường ở chính nút này."""
    b = d.chot_dau()
    if b is None:
        return False
    ai, viec, phieu = b
    if ai != "chủ nhiệm":
        goi.cho.append((ai, viec))
        return True
    goi.viec.append(Viec("chot-dau", "Đề tài mới: chốt câu hỏi nghiên cứu và đề cương lõi", [
        "máy đã chấm thử G0 và G1 đạt với đúng bản đề xuất trong phiếu",
        "nút sẽ hỏi từng dữ kiện chỉ chủ nhiệm biết và ngày chủ nhiệm tự tra WHO ICTRP; sai một câu thì không ghi gì"],
        lambda: d.lenh("de_xuat_g0_g1.py", "chot", "--study", d.study), [f"exports/{d.study}/{phieu.name} [{_bam_tep(phieu)}]"], tu_hoi=True))
    if dieu_phoi_tong(d, goi, ("G0",)):
        goi.o_hoi = d.o_chot()
    return True


def _xac_nhan_kem_loi(d: Any, g: str, them: Dict[str, Any]) -> int:
    """Ghi các lời chủ nhiệm vừa đồng ý rồi xác nhận cổng; công cụ gốc từ chối thì trả nguyên byte tệp cũ."""
    cu = d.ghi_tham_so(g, them) if them else None
    ma = d.lang(lambda: d.xac_nhan(g))
    if ma and cu is not None:
        (d.ra / "study_meta.json").write_bytes(cu)
    return ma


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
                               "--bien", ",".join(ct), "--ap-dung"), thu=lambda ra: d.thu_cong_thuc(ra, list(ct))))
        if ct or not bang.get("xong"):
            goi.viec.append(Viec("bang-bien", "Duyệt bảng bộ biến", d.in_goi_bang(bang), lambda: d.lang(d.duyet_bang), [bang["tep"]],
                                 thu=lambda ra: d.thu_bang(ra)))
    for g in CONG_THIET_KE:
        k = (d.lan_dau(g, LOI_G3) if g == "G3" else None) or d.goi_cong(g)  # G0, G1 chốt lần đầu ở lần 0
        if k["trang_thai"] == "PASS":
            continue
        if not k.get("san_sang"):
            goi.cho.append(("agent", f"{g}: {k.get('du_kien_ly_do') or k.get('ket_luan')}"))
            continue
        them = k.get("them") or {}
        goi.viec.append(Viec(f"xac-nhan-{g}", f"Xác nhận {g}, {TEN_CONG[g]}", [f"tôi {x}" for o, x in LOI_G3 if o in them] + [
            f"nội dung đã đổi từ lần xác nhận trước (dấu {k['dau_cu']} thành {k.get('dau_moi')})" if k.get("dau_cu") else
            f"xác nhận lần đầu, dấu nội dung {k.get('dau_moi')}"],
            lambda g=g, them=them: _xac_nhan_kem_loi(d, g, them),
            [f"{x['path']} [{str(x.get('sha256') or '')[:16]}]" for x in k.get("tai_lieu") or []],
            thu=lambda ra, g=g, them=them: d.thu_xac_nhan(ra, g, them)))
    if goi.viec or not goi.cho:
        gom_thu_hoi(d, goi)
    if goi.viec and not dieu_phoi_tong(d, goi, CONG_HO_SO):
        return
    san = d.can_khoa()
    if san or any(v.ma != THU_HOI for v in goi.viec):  # thu hồi không làm cổng nào đạt thêm nên một mình nó không có gì để khoá
        goi.viec.append(_khoa_so(d, san))


def gom_thu_hoi(d: Any, goi: Goi) -> None:
    """Phê duyệt cũ còn «ngủ» thì đóng luôn trong gói này. Trước đó việc này là một câu hỏi riêng, đồng ý xong bác sĩ còn phải tự chạy
    hai lệnh ký rời, trái lời bác sĩ 27/12/2026 «xác thực để thông qua» một lần."""
    cu = d.phe_duyet_cu()
    ds = [b for b in cu if b["gate_id"] in CONG_CHU_NHIEM_KY]
    if ds:
        goi.viec.append(Viec(THU_HOI, f"Đóng hẳn {len(ds)} phê duyệt cũ đã hết hiệu lực", [
            *(f"{b['gate_id']}, {TEN_CONG[b['gate_id']]}: phê duyệt lúc {_gio_ngay(b['gio_vn'])}, khi {_va(b['cong_cung_truoc_chua_duyet'])} "
              f"chưa khoá (bản ghi {b['approval_id']})" for b in ds),
            "chúng hết hiệu lực chỉ vì tài liệu đã sửa sau đó; đặt lại đúng bản cũ thì có hiệu lực trở lại, nên phải ghi thu hồi",
            "sổ cái thêm mỗi phê duyệt một dòng từ chối, không xoá dòng nào; không cổng nào mở ra, tới lượt thì xác thực như thường"],
            lambda: _thu_hoi(d, ds)))
    goi.cho += [("người đã phê duyệt", f"{b['gate_id']}, {TEN_CONG[b['gate_id']]}: phê duyệt cũ lúc {_gio_ngay(b['gio_vn'])} phải do chính vai đó thu hồi")
                for b in cu if b not in ds]


def _thu_hoi(d: Any, ds: List[Dict[str, Any]]) -> int:
    for b in ds:
        ma = d.lenh("approve_gate.py", "--study", d.study, "--gate", b["gate_id"], "--artifact", f"exports/{d.study}/{b['tep_ky']}",
                    "--reviewer-role", "PI", "--reviewer-ref", str(d.ref), "--decision", "REJECTED",
                    "--scope", f"Thu hồi phê duyệt {b['gate_id']} {b['approval_id']} ({b['gio_vn']}) ghi khi chưa tới lượt; tới lượt thì ký lại")
        if ma:
            return ma
    return 0


def _gio_ngay(s: str) -> str:
    """«19/11/2026 04:08» thành «04:08 ngày 19/11/2026»."""
    ngay, _, gio = s.partition(" ")
    return f"{gio} ngày {ngay}" if gio else s


def _va(ds: List[str]) -> str:
    return " và ".join([", ".join(ds[:-1]), ds[-1]] if len(ds) > 1 else ds)


def _khoa_so(d: Any, san: Optional[List[str]] = None) -> Viec:
    """Bước cuối của mọi gói: xác thực và khoá sổ là một lần, không hỏi lại."""
    return Viec("khoa", "Khoá sổ các cổng đạt chuẩn, giữ nguyên bản đã khoá trước đó", san or [
        "máy chấm lại trước khi khoá; cổng nào chưa đạt thì bị từ chối và nêu lý do"],
        lambda: d.lenh("so_khoa.py", "chup", "--study", d.study, "--ghi"))


def _tep_ky(ctx: Any, g: str) -> str:
    """Tệp đại diện mà lệnh ký của repo y khoa đòi cho cổng này."""
    tep = re.search(r"--artifact\s+(\S+)", ctx.lenh_ky(g)[0])
    if not tep:
        raise KhongDoDuoc(f"{g}: không xác định được tệp phải ký")
    return tep.group(1).strip("'\"")


def _ky_so_cai(d: Any, ctx: Any, g: str) -> int:
    return d.lenh("approve_gate.py", "--study", d.study, "--gate", g, "--artifact", _tep_ky(ctx, g),
                  "--reviewer-role", "PI", "--reviewer-ref", str(d.ref))


def _ky_g4(d: Any, ctx: Any) -> int:
    vai = str(d.tham_so("G4").get("reviewed_by_role") or "")
    ma = _xac_nhan_kem_loi(d, "G4", {**{k: True for k, _ in LOI_G4},
                                     "reviewed_by_role": vai if vai in ("PI", "STATISTICIAN") else "PI"})
    return ma or _ky_so_cai(d, ctx, "G4")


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
            goi.nhap_g2, goi.o_hoi = True, d.o_g2()  # đã có văn bản của Hội đồng thì luôn nhập được, không chờ phiếu thẩm định
            goi.ho_so = [f"exports/{d.study}/{x}" for x in d.ho_so_g2()]
            tam = Goi([Viec("giao-G2", "Giao hồ sơ nộp Hội đồng Đạo đức, không cần ký", ["bộ chấm G2: đủ để nộp"], lambda: 0, d.ho_so_g2())])
            if dieu_phoi_tong(d, tam, CONG_HO_SO):  # «đã đủ để nộp» cũng là một kết luận của điều phối tổng
                goi.cho.append(("Hội đồng Đạo đức", "G2: hồ sơ đã đủ để nộp, không cần ký; khi có văn bản chấp thuận thì bấm nút này để nhập số và ngày"))
            else:
                goi.cho += tam.cho
            goi.luu_y, goi.tham_dinh, goi.thong_qua, goi.cho_tham_dinh = tam.luu_y, tam.tham_dinh, tam.thong_qua, tam.cho_tham_dinh
        elif g == "G8" and b.loai in CUA_NGUOI:  # agent chưa làm xong hồ sơ phản biện thì chưa phải lượt người phản biện
            goi.cho.append(("người phản biện", f"G8, {TEN_CONG[g]}: {b.viec.replace(' G8', '')}"))
        elif g == "G4" and b.loai == "nguoi" and muc <= {f"G4-HUMAN-0{i}" for i in range(1, 9)} and b.ma != "G4.du_kien":
            biet, doc = d.doc_cong(g, _tep_ky(ctx, g))
            goi.viec.append(Viec("ky-G4", "Xác thực G4, khoá kế hoạch phân tích trước khi có dữ liệu", [
                *(f"tôi {x}" for _, x in LOI_G4), "sau khi khoá, sửa kế hoạch phải ghi thành bản bổ sung", *biet],
                lambda: _ky_g4(d, ctx), doc))
        elif g == "G7" and muc and muc <= {"G7-HUMAN-04", "G7-HUMAN-05"}:
            dau = d.dau_ban_thao()
            goi.viec.append(Viec("doc-G7", "Xác thực G7, bản thảo", ["tôi đã đọc trọn bản thảo này", f"lời xác nhận gắn vào bản có dấu {dau}"],
                                 lambda: _doc_g7(d, dau), d.doc_cong(g, "G7_checkpoint.json")[1]))
        elif g in ("G5", "G9", "G10") and b.ma == f"{g}.ky":
            biet, doc = d.doc_cong(g, _tep_ky(ctx, g))
            goi.viec.append(Viec(f"ky-{g}", f"Xác thực {g}, {TEN_CONG[g]}", [f"tôi {LOI_KY[g]}", *biet],
                                 lambda g=g: _ky_so_cai(d, ctx, g), doc))
        else:
            goi.cho.append((CUA_NGUOI.get(b.loai, "agent"), f"{g}, {TEN_CONG[g]}: {b.viec.removeprefix(g + ' ')}"
                            + (f" ({'; '.join(b.chi_tiet[:3])})" if b.chi_tiet else "")))
        return


def gom(d: Any) -> Goi:
    """Gói ký hiện tại. Công cụ gốc in chú thích của máy trong lúc chấm; điều người đọc cần đã nằm trong gói nên không in lại."""
    with contextlib.redirect_stdout(io.StringIO()):
        return _gom(d)


def _gom(d: Any) -> Goi:
    """Còn việc ở thiết kế thì chưa xét các cổng sau; đề tài mới chưa chốt thì chưa xét thiết kế."""
    goi = Goi(cho_quyet=d.cho_quyet())
    if gom_chot_dau(d, goi):
        return goi
    gom_thiet_ke(d, goi)
    if not goi.viec and not any(ai in ("agent", BAC_SI) for ai, _ in goi.cho):
        gom_ky(d, goi)
        if goi.viec and dieu_phoi_tong(d, goi, tuple(dict.fromkeys(v.ma.rsplit("-", 1)[-1] for v in goi.viec))):
            goi.viec.append(_khoa_so(d))
    return goi


def goi_cho_doc(goi: Goi) -> Dict[str, Any]:
    """Đúng những gì `in_goi` in cho bác sĩ, dạng dữ liệu, kèm dấu: bản đồ 3D hiện gói để đọc, lúc ghi so lại đúng bản đã đọc."""
    return {"dau": goi.dau() if goi.viec else "", "nhap_g2": goi.nhap_g2,
            "viec": [{"ma": v.ma, "ten": v.ten, "noi_dung": v.noi_dung, "doc": v.doc, **({"tu_hoi": True} if v.tu_hoi else {})} for v in goi.viec],
            **({"o_hoi": goi.o_hoi} if goi.o_hoi else {}), **({"ho_so": goi.ho_so} if goi.ho_so else {}), "thong_qua": goi.thong_qua, "tham_dinh": goi.tham_dinh, "luu_y": goi.luu_y if goi.thong_qua else [],
            "cho": [[ai, x] for ai, x in goi.cho if ai not in ("agent", "hệ", BAC_SI)]}


def in_goi(study: str, goi: Goi, chi_tiet: bool = True, nguoi: bool = False) -> None:
    """`nguoi`: bác sĩ đang bấm nút, nên việc của máy chỉ nêu tên; lý do kỹ thuật để cho lượt xem của agent."""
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
    if goi.thong_qua:
        print(f"\n{goi.thong_qua}")
        print("\nThẩm định của điều phối tổng trước khi trình:")
        for x in goi.tham_dinh if chi_tiet else goi.tham_dinh[:2]:
            print(f"  {x}")
    for x in goi.luu_y if goi.thong_qua else ():  # chưa thông qua thì lưu ý đi theo gói tới điều phối tổng (--cho-tham-dinh)
        print(f"\n  Lưu ý{' trước khi xác thực' if goi.viec else ''}: {x}")
    if goi.cho_quyet:
        print(f"\n{'Ngoài gói này, điều phối tổng còn' if goi.viec else 'Điều phối tổng'} cần bác sĩ trả lời {len(goi.cho_quyet)} câu:")
        for i, m in enumerate(goi.cho_quyet, 1):
            print(f"\n{i}. {m['cau_hoi']}")
            for x in [*(m.get("lua_chon") or []), "Khuyến nghị " + m["khuyen_nghi"].removeprefix("ĐỀ XUẤT:").strip(),
                      ", ".join(x for x in (QDC.moc_chu(m), f"căn cứ: {m['goi']}") if x)] if chi_tiet else []:
                print(f"   {x}")
        print("\nTrả lời ngay trên bản đồ 3D, hoặc trong khung chat với Claude; máy ghi đúng lời bác sĩ rồi làm tiếp.")
    may = [x.split(":")[0].split(" (")[0] for ai, x in goi.cho if nguoi and ai in ("agent", "hệ")]
    if may:
        print(f"  Hệ còn làm tiếp{'' if goi.cho_quyet else ', bác sĩ chưa phải làm gì'}: {'; '.join(dict.fromkeys(may))}.")
    for ai, x in goi.cho:
        if ai != BAC_SI and not (nguoi and ai in ("agent", "hệ")):  # câu chờ bác sĩ đã nêu trọn ở trên
            print(f"  Chờ {ai}: {x}")


def khong_bao(_buoc: str, **_k: Any) -> None:
    """Ở terminal thì chữ in ra đã đủ cho người đọc."""


def ghi_goi(goi: Goi, bao: Callable[..., None] = khong_bao) -> int:
    """Làm lần lượt từng mục sau lời đồng ý. Bước nào bị từ chối thì dừng ở đó; chạy lại là đi tiếp."""
    for i, v in enumerate(goi.viec, 1):
        print(f"\n── {i}/{len(goi.viec)} {v.ten}")
        bao("ghi", i=i, n=len(goi.viec), ten=v.ten)
        ma = v.lam()
        if ma:
            print(f"\nDừng ở việc {i}: công cụ gốc từ chối (mã {ma}), lý do ở ngay trên. Đã ghi xong {i - 1} việc trước đó. "
                  "Xử lý xong chạy lại nút này, nó đi tiếp từ đây." if i > 1 else
                  f"\nDừng: công cụ gốc từ chối (mã {ma}), lý do ở ngay trên. Chưa việc nào được ghi.")
            bao("tu_choi", i=i, n=len(goi.viec), ten=v.ten)
            return 1
    return 0


def ky(d: Any, nhap: Callable[[str], str] = input, toi_da: int = 6) -> int:
    """Vòng ký: trình gói → một DONG-Y → làm lần lượt → gom lại. Việc mới lộ ra thì trình gói mới, không ký ngầm."""
    if not d.ref:
        r = nhap("Mã tham chiếu chủ nhiệm (ví dụ PI-01; không ghi họ tên, số điện thoại): ").strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{1,40}", r):
            print("Mã không hợp lệ ⇒ không ghi gì.")
            return 1
        d.ref = r
    print(DANG_KIEM.format(d.study), flush=True)
    for _ in range(toi_da):
        goi = gom(d)
        in_goi(d.study, goi, nguoi=True)
        if goi.nhap_g2 and nhap("\nĐã có quyết định chấp thuận bằng văn bản? Gõ CO để nhập, Enter để thôi: ").strip() == "CO":
            if d.lenh("trinh_ky_cong.py", "--study", d.study, "--gate", "G2") or _khoa_so(d).lam():
                return 1  # công cụ nhập đã xin xác nhận; khoá sổ là bước cuối của chính lần đó
            continue
        if not goi.viec:
            return 1 if goi.cho else 0
        if goi.viec[0].tu_hoi:
            if nhap("\nĐã đọc phiếu? Gõ CO để chốt, Enter để thôi: ").strip() != "CO" or goi.viec[0].lam():
                return 1
            continue
        chan = d.chan_khoa()
        if chan:
            print(f"\nChưa thông qua được lúc này vì máy chưa đủ điều kiện khoá; chưa ghi gì:\n{chan}")
            return 1
        if nhap(f"\nĐã đọc và đồng ý cả {len(goi.viec)} mục trên? Gõ {DONG_Y} để thông qua: ").strip() != DONG_Y:
            print("Không gõ đúng câu xác nhận ⇒ KHÔNG ghi gì.")
            return 1
        print(DANG_GHI, flush=True)
        if gom(d).dau() != goi.dau():
            print("Nội dung vừa đổi trong lúc đọc ⇒ KHÔNG ghi gì. Chạy lại để xem bản mới.")
            return 1
        if ghi_goi(goi):
            return 1
        print(f"\n✅ Đã thông qua cả {len(goi.viec)} mục. Máy xem còn gì cần bác sĩ nữa không, khoảng một hai phút…", flush=True)
    print("Đã qua nhiều vòng mà vẫn còn việc; chạy lại để xem.")
    return 1


def dau_da_doc(viec: List[Dict[str, Any]]) -> str:
    """Dấu của gói dựng lại từ đúng những chữ bản đồ đã hiện cho bác sĩ, cùng cách tính với `Goi.dau`."""
    return Goi([Viec(str(v.get("ma") or ""), "", [str(x) for x in v.get("noi_dung") or []], lambda: 1, [str(x) for x in v.get("doc") or []])
                for v in viec]).dau()


def la_dong_y(chu: str) -> bool:
    """Chữ gõ trong hộp có phải lời đồng ý không. Bộ gõ tiếng Việt hay chữ thường không làm lời ấy đổi nghĩa: «dong-y», «Đồng ý» đều là đồng ý."""
    return PB.dung_loi(chu, DONG_Y)


def ky_tren_ban_do(d: Any, da_doc: Dict[str, Any], hoi: Callable[[str, bool], Optional[str]], bao: Callable[..., None] = khong_bao) -> int:
    """Bác sĩ đã đọc trọn gói trên bản đồ 3D rồi bấm xác thực ở đó. Khác `ky` hai điểm, không bớt chốt nào:
      - chỉ xem nhanh có ghi khoá được không rồi hỏi DONG-Y ngay, vì nội dung đã đọc xong; máy đo lại SAU lời đồng ý và chỉ ghi khi gói trùng từng chữ
        với bản đã đọc;
      - mỗi lần đúng một gói: việc mới lộ ra sau khi ghi phải hiện trên bản đồ để đọc trước đã, không hỏi nối tiếp.
    Gói có phiếu thì đi đường của phiếu (`_ghi_phieu`). `hoi(câu, che chữ)` trả None khi người đóng hộp."""
    viec = [v for v in da_doc.get("viec") or [] if isinstance(v, dict)]
    ten = " ".join(str(da_doc.get("ten") or d.study).split())
    ten = ten if len(ten) <= 170 else ten[:170].rsplit(" ", 1)[0] + "…"

    def dung(buoc: str, ly: str) -> int:
        print("\n" + ly)
        bao(buoc, chu=ly)
        return 1

    def khoa_duoc() -> bool:
        chan = d.chan_khoa()
        if chan:
            print(chan)  # lý do của máy đi vào lời của công cụ, để điều phối tổng gỡ; bác sĩ chỉ cần biết là chưa ghi gì
        return not chan
    chua = "Máy chưa đủ điều kiện ghi khoá lúc này nên chưa ghi gì. Đây là việc của máy, không phải của bác sĩ."
    if not viec and not da_doc.get("nhap_g2"):
        return dung("khong_co", "Không có gói nào để xác thực.")
    if da_doc.get("nhap_g2") or viec[0].get("tu_hoi"):
        return _ghi_phieu(d, da_doc, viec, ten, hoi, bao, dung)
    bao("san_sang")
    if not khoa_duoc():
        return dung("chua_khoa_duoc", chua)
    bao("hoi")
    if not d.ref:
        d.ref = (hoi("Mã tham chiếu chủ nhiệm, ví dụ PI-01. Không ghi họ tên hay số điện thoại:", False) or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{1,40}", d.ref):
            return dung("thoi", "Mã tham chiếu chưa hợp lệ nên chưa ghi gì.")
    cau = (f"Xác thực {len(viec)} mục của đề tài «{ten}»\n\n" + "\n".join(f"{i}. {v.get('ten')}" for i, v in enumerate(viec, 1))
           + f"\n\nĐồng ý cả {len(viec)} mục thì gõ {DONG_Y} vào ô dưới.")
    for lan in range(3):
        tl = hoi(cau if not lan else f"Chữ vừa gõ chưa phải {DONG_Y}.\n\n{cau}", False)
        if tl is None:
            return dung("thoi", "Hộp xác thực đã đóng mà chưa có lời đồng ý, nên chưa ghi gì.")
        if la_dong_y(tl):
            break
    else:
        return dung("thoi", f"Ba lần gõ đều chưa phải {DONG_Y}, nên chưa ghi gì.")
    bao("kiem")
    goi = gom(d)
    if goi.dau() != dau_da_doc(viec):
        return dung("da_doi", DA_DOI)
    if not khoa_duoc():
        return dung("chua_khoa_duoc", chua)
    if ghi_goi(goi, bao):
        return 1
    print(f"\n✅ Đã thông qua cả {len(goi.viec)} mục.")
    bao("xong", n=len(goi.viec))
    return 0


DA_DOI = "Hồ sơ đã khác bản bác sĩ đọc trên bản đồ, nên chưa ghi gì. Đọc lại bản mới rồi xác thực."
GHI_G2, GHI_CHOT = "Ghi quyết định của Hội đồng Đạo đức vào hồ sơ", "Chốt câu hỏi nghiên cứu và đề cương lõi"


def _ghi_phieu(d: Any, da_doc: Dict[str, Any], viec: List[Dict[str, Any]], ten: str, hoi: Callable[[str, bool], Optional[str]],
               bao: Callable[..., None], dung: Callable[[str, str], int]) -> int:
    """Gói bác sĩ trả lời bằng phiếu trên bản đồ. Đo lại hồ sơ TRƯỚC khi chạy công cụ gốc, vì từ đó công cụ hỏi thẳng tới lời đồng ý cuối; công cụ gốc
    vẫn hỏi đủ câu, vẫn là nơi duy nhất kiểm và ghi."""
    muc, dien = [GHI_CHOT] if viec else [GHI_G2, _khoa_so(d).ten], da_doc.get("dien")
    bao("san_sang", phieu="chot" if viec else "g2", muc=muc)
    bao("kiem")
    goi = gom(d)
    if ((goi.dau() != dau_da_doc(viec)) if viec else not goi.nhap_g2) or da_doc.get("o_hoi") != json.loads(json.dumps(goi.o_hoi)):
        return dung("da_doi", DA_DOI)
    loi = PB.loi_phieu(goi.o_hoi, dien)
    if loi:
        return dung("phieu_sai", f"{loi} Chưa ghi gì.")
    tl = PB.TraLoi(goi.o_hoi, dien, hoi, bao, ten, {"i": 1, "n": len(muc), "ten": muc[0]})
    d.hoi, cu = tl, d.hoi
    try:
        ma = goi.viec[0].lam() if viec else d.lenh("trinh_ky_cong.py", "--study", d.study, "--gate", "G2")
    finally:
        d.hoi = cu
    if ma and tl.thoi:
        return dung("thoi", "Hộp xác thực đã đóng mà chưa có lời đồng ý, nên chưa ghi gì.")
    if ma:
        return dung("tu_choi", f"«{muc[0]}» chưa được ghi. Lý do ở lời của công cụ.")
    if not viec:
        bao("ghi", i=2, n=2, ten=muc[1])
        if _khoa_so(d).lam():
            return dung("tu_choi", "Đã ghi quyết định của Hội đồng, còn bước khoá sổ bị từ chối. Lý do ở lời của công cụ.")
    print(f"\n✅ Đã ghi xong: {'; '.join(muc)}.")
    bao("xong", n=len(muc))
    return 0


NUT_HOP = {DONG_Y: "Xác thực", PB.KY_THAT: "Ghi lại"}  # chữ trên nút của hộp xin lời đồng ý


def _tu_ban_do(yk: Path, study: str, tep: Path) -> int:
    """Nối `ky_tren_ban_do` với hộp thật của máy."""
    def bao(buoc: str, **k: Any) -> None:
        print(f"\n{DAU_BAO}{json.dumps({'b': buoc, **k}, ensure_ascii=False)}", flush=True)

    def hoi(cau: str, che: bool) -> Optional[str]:
        """Báo cho trang biết đang có hộp chờ: bác sĩ nhìn bản đồ thì thấy vì sao máy dừng. Chữ gõ không báo lại."""
        bao("hop", chu=(cau.strip().splitlines() or [""])[-1].strip()[:200])
        tl = HH.go(cau, next((nut for loi, nut in NUT_HOP.items() if loi in cau), "Tiếp tục"), che=che)
        bao("hop_xong")
        return tl
    d = BoDo(yk, study, ma_nguoi_ky(yk / "exports" / study))
    d.hoi = hoi
    try:
        return ky_tren_ban_do(d, json.loads(tep.read_text(encoding="utf-8")), hoi, bao)
    except HH.KhongCoHop as e:
        bao("khong_hop", chu=f"Máy không hiện được hộp hỏi ({e}), nên mục đang chờ hỏi chưa được ghi.")
        return MA_KHONG_HOP
    except KhongDoDuoc as e:
        bao("khong_do", chu=f"Máy không đo lại được hồ sơ ({e}), nên chưa ghi gì.")
        raise


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Một nút ký cho cả đề tài. " + CAN_KIEM)
    ap.add_argument("--study")
    ap.add_argument("--ky", action="store_true", help="người có thẩm quyền tự chạy ở terminal")
    ap.add_argument("--ky-tren-ban-do", type=Path, metavar="TỆP", help="bản đồ 3D gọi: gói bác sĩ vừa đọc trên bản đồ (JSON), hỏi DONG-Y bằng hộp của máy")
    ap.add_argument("--gon", action="store_true", help="khi xem: chỉ in tên việc")
    ap.add_argument("--cho-tham-dinh", action="store_true", help="in gói đang chờ điều phối tổng thẩm định, kèm dấu (JSON)")
    ap.add_argument("--yk", type=Path, help="repo y khoa (mặc định tự tìm)")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 3 if e.code else 0
    if (a.ky or a.ky_tren_ban_do) and os.environ.get("CLAUDECODE") or a.ky and not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("Từ chối: chỉ người có thẩm quyền tự chạy --ky ở Terminal; agent không ký thay.", file=sys.stderr)
        return 3
    if a.ky_tren_ban_do and (a.ky or not a.study):
        print("--ky-tren-ban-do đi với --study, không đi với --ky.", file=sys.stderr)
        return 3
    try:
        yk = (a.yk or tim_yk()).resolve()
        ds = de_tai_that(yk)
        if a.study and a.study not in ds:
            print(f"Không thấy đề tài {a.study}.", file=sys.stderr)
            return 3
        if a.ky_tren_ban_do:
            return _tu_ban_do(yk, a.study, a.ky_tren_ban_do)
        co, chon_duoc = False, []
        for s in [a.study] if a.study else ds:
            d = BoDo(yk, s, ma_nguoi_ky(yk / "exports" / s))
            if a.ky and a.study:
                return ky(d)
            if a.ky:
                print(DANG_KIEM.format(s), flush=True)
            goi = gom(d)
            if a.cho_tham_dinh:
                print(json.dumps({**(goi.cho_tham_dinh or {"study": s, "khong_can": "không có gói nào đang chờ thẩm định", "cho": goi.cho}),
                                  "cho_quyet": goi.cho_quyet, "goi": goi_cho_doc(goi)}, ensure_ascii=False, indent=1))
                continue
            in_goi(s, goi, not a.gon, nguoi=a.ky)
            co = co or bool(goi.viec)
            if goi.viec or goi.nhap_g2:
                chon_duoc.append(s)
        if a.ky and not chon_duoc:
            print("\nLúc này chưa đề tài nào có gói để xác thực.")
            return 1
        if a.ky:
            print("\nXác thực đề tài nào?\n" + "\n".join(f"  {i}. {s}" for i, s in enumerate(chon_duoc, 1)))
            chon = input("Gõ số, Enter để thôi: ").strip()
            if chon.isdigit() and 1 <= int(chon) <= len(chon_duoc):
                s = chon_duoc[int(chon) - 1]
                return ky(BoDo(yk, s, ma_nguoi_ky(yk / "exports" / s)))
            return 1
    except KhongDoDuoc as e:
        print(f"⚪ KHÔNG ĐO ĐƯỢC: {e}. Không phải «đã xong».", file=sys.stderr)
        return 2
    if not a.cho_tham_dinh:
        print("\n" + CAN_KIEM)
    return 10 if co else 0


if __name__ == "__main__":
    _py = Path.home() / ".ebm-venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if _py.is_file() and Path(sys.prefix).resolve() != _py.parents[1].resolve():
        sys.exit(subprocess.run([str(_py), "-B", __file__, *sys.argv[1:]]).returncode)
    sys.exit(main())
