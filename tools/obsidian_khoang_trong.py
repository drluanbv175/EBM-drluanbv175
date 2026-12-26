#!/usr/bin/env python3
"""Bản đồ VẤN ĐỀ và KHOẢNG TRỐNG chứng cứ cho vault Obsidian. Từ câu hỏi lâm sàng và trích dẫn của kho, lớp này chỉ ra chỗ
CHƯA RÕ, gợi ý khung đề xuất nghiên cứu, và trình bày chứng cứ ứng viên có thể giải quyết. CHỈ ĐỌC, hàm thuần, tất định.

Vì sao có (05/12/2026), bác sĩ yêu cầu:
«Với Obsidian biểu đồ vẫn chưa thể hiện rõ được chi tiết vấn đề, quá ngắn gọn; Từ bản đồ các vấn đề và trích dẫn từ đó giúp tìm
ra các khoảng trống, những vấn đề chưa được rõ ràng sau đó giúp đưa ra cho tôi đề xuất cho nghiên cứu và tìm các chứng cứ giúp
giải quyết các vấn đề áp dụng cho thực hành lâm sàng một cách tốt nhất».
Bản đồ tổng quan (02/12) chỉ cho thấy chủ đề nào chung nguồn với chủ đề nào. Nút là tên tệp, không có nội dung vấn đề, và không
nói chỗ nào còn chưa rõ. Đo thật 05/12 trên 117 chủ đề hiện hành (3.615 mục):
- 396 mục «Chưa đủ thay đổi»;
- 294 mục «Cân nhắc» với chứng cứ Thấp/Rất thấp;
- 61 mục «Áp dụng» dựa trên chứng cứ Thấp/Rất thấp;
- 173 mục có 95% CI cắt qua mốc không khác biệt.
Các tín hiệu đó vốn nằm sẵn trong dashboard đã qua cổng, nhưng không trang nào gom lại.

PHÂN LOẠI — luật CỐ ĐỊNH, đọc TRƯỜNG có cấu trúc của dashboard (văn bản tự do chỉ dùng cho HAI tín hiệu do người soạn
dashboard viết: tiêu đề mục TỰ GHI chứng cứ chưa đủ, `tu_neu_thieu`; và tiêu đề TỰ GHI đã bị phủ định/bác bỏ, `da_phu_dinh_ro`):
- 🔴 `rut`: nguồn đã rút/có quan ngại, theo sổ rút bài của lượt dựng (bất đối xứng).
- ⛔ `chua_du`: `decision = notyet` («Chưa đủ thay đổi») với mức Thấp/Rất thấp/không phân hạng, HOẶC tiêu đề tự ghi chứng cứ
  chưa đủ.
- 🟡 `ap_dung_yeu`: `decision = apply` với `gradeLevel` Thấp/Rất thấp. Mục có `normativeBasis` vẫn xếp loại này, ghi kèm và
  bị trừ điểm.
- ⚖ `bat_dinh`: `decision = consider` với mức Thấp/Rất thấp, HOẶC 95% CI cắt qua mốc không khác biệt (tỷ số: lo < 1 < hi;
  chênh lệch: lo < 0 < hi), HOẶC tiêu đề tự ghi chứng cứ chưa đủ.
- ✅ `ro`: «Áp dụng ngay» + mức Cao/Trung bình, không vướng loại nào ở trên.
- ✋ `ro_khong`: «Chưa đủ thay đổi» + mức Cao/Trung bình — chứng cứ đủ chắc rằng CHƯA/KHÔNG nên đổi thực hành (vd «KHÔNG dùng
  statin để giảm đợt cấp COPD»). Đã khá rõ, KHÔNG phải khoảng trống. Cũng xếp ✋: «Chưa đủ thay đổi» mà TIÊU ĐỀ TỰ GHI tín hiệu
  đã bị phủ định/bác bỏ (vd «Tín hiệu lợi ích của statin từ nghiên cứu quan sát cũ — đã bị STATCOPE phủ định», mức Thấp vì mức
  là của tín hiệu quan sát cũ; câu hỏi đã có thử nghiệm trả lời) — trừ khi tiêu đề CŨNG tự ghi chứng cứ chưa đủ. Đo 05/12/2026:
  2 mục trong kho (cùng một mục chép sang hai chủ đề COPD), trước đó bị xếp nhầm ⛔.
- ◻ `khac`: các mục còn lại. Nhóm này gồm `na` (nguồn không phân hạng), mà `na` KHÔNG có nghĩa là yếu, nên không xếp là
  khoảng trống.

Ba luật bị LOẠI sau khi đo dữ liệu thật 05/12/2026 (ghi lại để đừng thêm lại):
- «Đối nghịch theo nguồn» (cùng nguồn, chủ đề này «Áp dụng ngay», chủ đề kia «Chưa đủ thay đổi»): 61 cặp như vậy đều là các
  khuyến cáo KHÁC NHAU trong cùng một guideline (vd «Statin cường độ cao» và «KHÔNG dùng aspirin dự phòng tiên phát» cùng
  trích một guideline). Không cặp nào trùng vấn đề con (Jaccard từ khoá tiêu đề + can thiệp cao nhất 0,37). Lệch theo nguồn
  vẫn đặt cạnh ở «Lệch giữa các chủ đề».
- 95% CI cắt mốc ở mục «Áp dụng ngay»: 15/15 là kết quả AN TOÀN hoặc không kém hơn (SUMMIT, TIOSPIR, ngưỡng truyền máu…). Đó
  là bằng chứng trấn an, không phải bất định.
- «Chưa đủ thay đổi» mức Cao/Trung bình: 53/54 là kết luận phủ định đã chắc (STATCOPE, SERVE-HF, BLOCK-COPD…). Xếp vào ✋, trừ
  khi tiêu đề tự ghi chứng cứ chưa đủ.

GỘP — một khoảng trống = MỘT vấn đề con: cùng nguồn VÀ tiêu đề gần trùng (Jaccard từ khoá ≥ `NGUONG_CUNG_VAN_DE`; mục chép y
nguyên sang nhiều chủ đề). Một guideline nhiều khuyến cáo ⇒ nhiều khoảng trống riêng.

XẾP HẠNG — bảng điểm cộng/trừ công khai (`diem_uu_tien`), in kèm lý do ở từng khoảng trống:
- Điểm gốc theo loại nặng nhất. Mỗi loại thêm +1.
- Rất thấp +1.
- Tiêu đề tự ghi chứng cứ chưa đủ +1.
- Mỗi chủ đề khác cùng nêu vấn đề con đó +1, tối đa +3.
- Đề tài nghiên cứu của bác sĩ trích nguồn đó +2.
- Đã tìm thấy chứng cứ ứng viên mới hơn +1.
- Mọi mục đều từ nguồn không phân hạng (cần đọc nguồn để biết là thiếu chứng cứ hay đã rõ không lợi) −1.
- Có căn cứ chuẩn mực −2.
- Mục theo dõi (bản dự thảo / thông báo cơ quan quản lý) −2. Những mục này không phải khoảng trống nghiên cứu.

Ranh giới — giữ 8 ranh giới của vault (§6.5):
① Một chiều: hệ → vault.
② KHÔNG đổi/không phán `decision`/`gradeLevel`. «Khoảng trống» chỉ là ĐỌC LẠI chính các trường đó. Phát biểu khoảng trống
  luôn giới hạn «trong kho chứng cứ của hệ»; cấm «chưa từng / lần đầu / chưa có nghiên cứu nào» (hợp đồng G0 của agent
  `khoang-trong-nghien-cuu`).
③ Rút bài bất đối xứng. Ứng viên chứng cứ chỉ mang nhãn do công cụ chuỗi 3 tầng ghi; mọi trường hợp khác là «chưa kiểm rút bài».
④ Chỉ dashboard đã qua cổng.
KHUNG ĐỀ XUẤT là gợi ý theo luật (`khung_de_xuat`), KHÔNG phải đề cương:
- FINER khả thi/đạo đức ghi «CẦN PI QUYẾT»;
- cỡ mẫu chỉ tính ở G3, với effect size có nguồn.
Ứng viên chứng cứ là CANDIDATE chưa thẩm định: không vào dashboard, không đổi quyết định. Vault KHÔNG chép tóm tắt/toàn văn
NXB, chỉ ghi định danh · năm · loại · tiêu đề · tạp chí.
Không in giờ chạy (chạy lại không đổi tệp — KN-11).

Hàm chính:
- `gom_khoang_trong(chu_de, de_tai_theo_khoa, ung_vien)` — thuần;
- `muc_chu_de(...)`, `trang_tong_quan(...)`, `trang_de_xuat(...)` — trả danh sách dòng markdown.
Bên gọi (`xuat_obsidian`) lo khung YAML, đường dẫn, ghi tệp.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path


def _nap_dien_giai(ten: str = "dien_giai_khoang_trong"):
    """Mô-đun diễn giải nằm cạnh tệp này; đã nạp thì dùng lại. Không nạp được ⇒ ném lỗi (lớp khoảng trống tắt và bên gọi báo rõ)."""
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, Path(__file__).with_name(ten + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    try:
        spec.loader.exec_module(mod)
    except Exception:
        sys.modules.pop(ten, None)
        raise
    return mod


DG = _nap_dien_giai()
CS = _nap_dien_giai("con_so_khuyen_cao")        # dòng số liệu của từng khuyến cáo (25/12/2026)

TEN_TRANG = "Bản đồ vấn đề và khoảng trống"                 # trang ở «01 Chỉ mục»
TEN_TRANG_DE_XUAT = "Khoảng trống và đề xuất nghiên cứu"     # cũng ở «01 Chỉ mục» (không phụ thuộc repo y khoa)
TEN_MUC = "Chỗ chưa chắc của chứng cứ và cách xử trí lúc này"   # mục trong ghi chú chủ đề
TEN_TEP_UNG_VIEN = "khoang-trong-ung-vien.json"              # <gốc>/state/ — do tools/tim_chung_cu_khoang_trong.py ghi
CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"

# mã loại: (biểu tượng, nhãn, điểm gốc) — THỨ TỰ = thứ tự nặng nhẹ khi trình bày
LOAI = {
    "rut": ("🔴", "Nguồn đã rút / có quan ngại", 6),
    "chua_du": ("⛔", "Chưa đủ để đổi thực hành", 4),
    "ap_dung_yeu": ("🟡", "Áp dụng trên chứng cứ Thấp/Rất thấp", 4),
    "bat_dinh": ("⚖", "Còn bất định", 3),
}
THU_TU_LOAI = tuple(LOAI)
KHAC = {"ro": ("✅", "Đã đủ rõ để áp dụng"),
        "ro_khong": ("✋", "Đã khá rõ: chưa/không nên đổi thực hành"),
        "khac": ("◻", "Cân nhắc / nguồn không phân hạng — chưa xếp là khoảng trống")}
TRANG_THAI_THU_TU = ("ro", "ro_khong") + THU_TU_LOAI + ("khac",)
GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp", "na": "Không phân hạng", "": "Không phân hạng"}
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc chọn lọc", "notyet": "Chưa đủ thay đổi", "": "Chưa ghi quyết định"}
YEU = ("low", "vlow")
VUNG = ("high", "mod")

DIEM_VLOW = 1
DIEM_TU_NEU_THIEU = 1
DIEM_THEM_LOAI = 1
TRAN_DIEM_RONG = 3
DIEM_DE_TAI = 2
DIEM_UNG_VIEN = 1
TRU_CHUAN_MUC = 2
TRU_THEO_DOI = 2
TRU_KHONG_PHAN_HANG = 1
NGUONG_CUNG_VAN_DE = 0.6  # Jaccard từ khoá tiêu đề để coi hai mục cùng nguồn là MỘT vấn đề con (mục chép sang nhiều chủ đề)

# Tiêu đề mục TỰ GHI chứng cứ chưa đủ — một trong HAI tín hiệu văn bản được đọc (do người soạn dashboard viết, không phải máy suy).
RE_TU_NEU_THIEU = re.compile(r"chưa đủ (bằng chứng|chứng cứ|dữ liệu)|(chứng cứ|bằng chứng) (còn )?chưa đủ|chưa được (thử nghiệm|"
                             r"chứng minh|kiểm chứng)|chưa có (rct|thử nghiệm)|insufficient evidence|còn tranh cãi", re.I)
# Tiêu đề mục TỰ GHI tín hiệu đã bị phủ định/bác bỏ (tín hiệu văn bản thứ hai, 05/12/2026) — chỉ đọc khi «Chưa đủ thay đổi».
RE_TU_NEU_PHU_DINH = re.compile(r"đã bị [^.;:—]{0,60}(phủ định|bác bỏ)|\brefuted\b", re.I)
_TU_DUNG = frozenset("và của cho ở có không là với theo các những người bệnh điều trị trong khi được từ đến hoặc nếu the in of and "
                     "for with to a an".split())

# Họ thiết kế cho luật đề xuất: tiền tố (không phân biệt hoa/thường) — cùng tinh thần DESIGN_FAMILIES của verify_dashboard
TIEN_TO_THU_NGHIEM = ("rct", "meta", "tổng quan hệ thống", "systematic", "thử nghiệm", "trial", "phân tích gộp", "network meta")
TIEN_TO_THEO_DOI = ("nhãn thuốc", "cơ quan quản lý", "regulatory", "fda", "ema", "prac")
DAU_THEO_DOI_TIEU_DE = ("DỰ THẢO", "DRAFT")

TOP_TONG_QUAN = 30        # bảng ưu tiên ở trang tổng quan
TOP_UNG_VIEN_THE = 3      # bài mới hơn nêu tên trong thẻ câu hỏi; nhiều hơn thì thêm liên kết mở đủ trên PubMed
TOP_DE_XUAT = 25          # số khoảng trống trình bày đầy đủ khung đề xuất
TOP_BANG_DAY_DU = 150     # bảng toàn kho ở trang đề xuất (phần còn lại xem ở từng chủ đề)

CUM_TU_CAM = ("chưa từng", "lần đầu", "chưa có nghiên cứu nào")


# ───────────────────────────── dữ liệu vào ─────────────────────────────
@dataclass(frozen=True)
class MucVao:
    slug: str
    idx: int
    tieu_de: str
    dec: str = ""
    grade: str = ""
    pico: tuple = ()               # (("P", văn bản), ("I", …), …) — nguyên văn dashboard
    thiet_ke: str = ""
    khoa: tuple | None = None      # ("PMID", "123") | ("DOI", "10.x/y") | None
    ten_nguon: str = ""            # tên hồ sơ nguồn trong «04 Bằng chứng» ("" nếu không có)
    nam: str = ""                  # năm của nguồn (từ dateVersion), chỉ để hiển thị
    hieu_so: str = ""              # chuỗi hiệu số đã định dạng (nguyên văn số của dashboard)
    ci_qua_moc: bool = False
    chuan_muc: bool = False        # có `normativeBasis`
    rut: bool = False
    vn_can_xac_nhan: bool = False  # trường `vn` có nhãn «[CẦN …]»
    ma: str = ""                   # mã khuyến cáo trong dashboard (ITEM-NN); "" ⇒ gọi bằng số thứ tự
    chi_tiet: dict | None = field(default=None, hash=False, compare=False, repr=False)   # mục dashboard nguyên bản (để diễn giải)

    @property
    def nhan(self) -> str:
        """Tên gọi của mục ở mọi trang: MÃ của dashboard. Số thứ tự khác mã ở 32 dashboard (đo 22/12/2026) nên in số là chỉ nhầm mục."""
        return self.ma or str(self.idx)


@dataclass(frozen=True)
class ChuDeVao:
    slug: str
    cau_hoi: str
    nhom: str = ""                 # «Nhóm 03» | «Riêng lẻ» | "" (bản đồ tổng quan không nạp được)
    chac_chan: str = ""            # EtD `certainty` nguyên văn
    muc: tuple = ()
    tom_tat: dict | None = field(default=None, hash=False, compare=False, repr=False)      # `summary` của dashboard: câu trả lời, nên, không nên, cờ đỏ


@dataclass
class KhoangTrong:
    khoa_gom: str                  # «PMID:123|<slug>#<idx>» (mục đầu của cụm) | «muc:<slug>#<idx>» khi mục không có nguồn
    loai: tuple
    muc: list                      # [MucVao] — mọi dòng của các chủ đề hiện hành mang cùng nguồn (đã gộp)
    diem: int = 0
    giai_thich: list = field(default_factory=list)
    loai_kt: tuple = ()            # phân loại khoảng trống theo hợp đồng G0 (`khoang-trong-nghien-cuu`)
    de_tai: tuple = ()
    ung_vien: dict | None = None
    hang: int = 0
    khoa_nguon: str = ""           # «PMID:123» | «DOI:…» | "" — khoá tra tệp ứng viên (tìm theo NGUỒN)
    # Gắn bởi `tim_chung_cu_khoang_trong.gan_trich_va_khoa` (13/12/2026); None = chưa đo (người dùng KHÔNG được suy ra «chưa trích»):
    da_trich: dict | None = None   # {slug: {PMID: [mã mục]}} — PMID dashboard hiện hành của từng chủ đề đã trích (pmid/source/references)
    ung_vien_moi: list | None = None   # ứng viên còn phải đọc: đã bỏ bài hồ sơ đã trích và bài đã có kết luận trong sổ đã xem (None = chưa lọc)
    khoa_vong: dict | None = None  # {"<slug>#<idx>": khoá vòng} — khoá `vong_khoang_trong.phan_muc` của từng mục

    @property
    def chinh(self) -> MucVao:
        return self.muc[0]


# ───────────────────────────── tiện ích ─────────────────────────────
def _cat_tu(t: str, toi_da: int) -> str:
    """Rút gọn ở RANH GIỚI TỪ (16/12/2026, bác sĩ: trình bày «khó tiếp cận», chữ bị cắt giữa từ «chu…», «m…»): chỗ cắt rơi vào
    giữa một từ ⇒ lùi về khoảng trắng gần nhất (một khối liền không khoảng trắng ⇒ cắt cứng); bỏ dấu câu treo; thêm «…». Cùng luật ở mọi mô-đun
    obsidian_* (chốt đồng nhất trong tools/test_obsidian_trinh_bay_khoa_hoc_20261216.py)."""
    if len(t) <= toi_da:
        return t
    c = t[:max(1, toi_da - 1)]
    if c[-1:].isalnum() and t[len(c):len(c) + 1].isalnum():
        k = c.rfind(" ")
        if k > 0:
            c = c[:k]
    return c.rstrip(" ,;:–—-·/\\") + "…"


RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def _o(s, toi_da: int = 0) -> str:
    """Ô bảng markdown: một dòng, thoát «|»."""
    t = re.sub(r"\s+", " ", str(s if s is not None else "")).strip().replace("|", "\\|")
    if toi_da and len(t) > toi_da:
        t = _cat_tu(t, toi_da)
    return RE_SAO_DON.sub(r"\\*", t)


def _float(x) -> float | None:
    try:
        return float(str(x).replace(",", ".").strip())
    except (TypeError, ValueError):
        return None


def la_chenh_lech(effect: dict) -> bool:
    """Thước đo CHÊNH LỆCH (mốc 0) hay TỶ SỐ (mốc 1). `scale` khai tường minh thắng; còn lại suy từ `measure` (khớp nguyên từ)."""
    sc = str(effect.get("scale") or "").lower()
    if sc in ("difference", "ratio"):
        return sc == "difference"
    m = str(effect.get("measure") or "").lower()
    if re.search(r"\b(s?md|wmd|rd|ard|arr|mean difference|risk difference)\b", m):
        return True
    return any(c in m for c in ("chênh", "hiệu số trung bình", "khác biệt trung bình", "δ", "β"))


def ci_qua_moc(effect) -> bool:
    """95% CI cắt qua mốc không khác biệt? Không đọc được lo/hi ⇒ False (không đo được ≠ bất định)."""
    if not isinstance(effect, dict):
        return False
    lo, hi = _float(effect.get("lo")), _float(effect.get("hi"))
    if lo is None or hi is None or lo > hi:
        return False
    moc = 0.0 if la_chenh_lech(effect) else 1.0
    return lo < moc < hi


def pico_tu_dashboard(pico) -> tuple:
    """PICO của một mục: dict {P: [văn bản, nhãn khớp] | văn bản}. Trả (("P", văn bản), …) theo thứ tự P-I-C-O, bỏ ô trống/«—»."""
    ra = []
    if not isinstance(pico, dict):
        return ()
    for k in ("P", "I", "C", "O"):
        v = pico.get(k)
        if isinstance(v, (list, tuple)):
            v = v[0] if v else ""
        v = re.sub(r"\s+", " ", str(v or "")).strip()
        if v and v not in ("—", "-", "–"):
            ra.append((k, v))
    return tuple(ra)


def la_theo_doi(m: MucVao) -> bool:
    """Mục THEO DÕI (thông báo cơ quan quản lý / bản dự thảo) — đang chờ bản chính thức, không phải khoảng trống nghiên cứu."""
    tk = m.thiet_ke.strip().lower()
    return tk.startswith(TIEN_TO_THEO_DOI) or any(d in m.tieu_de.upper() for d in DAU_THEO_DOI_TIEU_DE)


def la_thu_nghiem(m: MucVao) -> bool:
    return m.thiet_ke.strip().lower().startswith(TIEN_TO_THU_NGHIEM)


def khoa_chuoi(khoa) -> str:
    return "%s:%s" % (khoa[0], khoa[1]) if khoa else ""


def tu_neu_thieu(tieu_de: str) -> bool:
    """Tiêu đề mục tự ghi chứng cứ chưa đủ («chưa đủ chứng cứ», «chưa được thử nghiệm», «insufficient evidence»…)."""
    return bool(RE_TU_NEU_THIEU.search(str(tieu_de or "")))


def da_phu_dinh_ro(m) -> bool:
    """«Chưa đủ thay đổi» mà tiêu đề TỰ GHI đã bị phủ định/bác bỏ, KHÔNG tự ghi chứng cứ chưa đủ ⇒ đã khá rõ là không nên đổi
    thực hành (✋), không phải khoảng trống ⛔ (05/12/2026)."""
    td = str(m.tieu_de or "")
    return m.dec == "notyet" and bool(RE_TU_NEU_PHU_DINH.search(td)) and not tu_neu_thieu(td)


def tu_khoa(tieu_de: str) -> frozenset:
    """Từ khoá của tiêu đề (chữ thường, bỏ dấu câu và từ dừng) — chỉ dùng để nhận mục chép y nguyên sang nhiều chủ đề."""
    t = re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFC", str(tieu_de or "")).lower())
    return frozenset(w for w in t.split() if len(w) > 1 and w not in _TU_DUNG)


def jaccard(a: frozenset, b: frozenset) -> float:
    return len(a & b) / len(a | b) if (a or b) else 0.0


# ───────────────────────────── phân loại ─────────────────────────────
def phan_loai(m: MucVao) -> tuple:
    """Các loại khoảng trống của MỘT mục (theo THU_TU_LOAI). Rỗng ⇒ không phải khoảng trống (luật ở docstring mô-đun)."""
    co = set()
    thieu = tu_neu_thieu(m.tieu_de)
    if m.rut:
        co.add("rut")
    if m.dec == "notyet" and (m.grade not in VUNG or thieu) and not da_phu_dinh_ro(m):
        co.add("chua_du")
    if m.dec == "apply" and m.grade in YEU:
        co.add("ap_dung_yeu")
    if m.dec == "consider" and (m.grade in YEU or m.ci_qua_moc or thieu):
        co.add("bat_dinh")
    return tuple(x for x in THU_TU_LOAI if x in co)


def trang_thai(m: MucVao, loai: tuple | None = None) -> str:
    loai = phan_loai(m) if loai is None else loai
    if loai:
        return loai[0]
    if m.grade in VUNG and m.dec in ("apply", "notyet"):
        return "ro" if m.dec == "apply" else "ro_khong"
    if da_phu_dinh_ro(m):
        return "ro_khong"
    return "khac"


def diem_uu_tien(loai: tuple, muc: list, de_tai: tuple, co_ung_vien: bool) -> tuple:
    """(điểm, [lý do]) — bảng điểm công khai ở docstring; điểm không âm."""
    if not loai:
        return 0, []
    goc = max(LOAI[x][2] for x in loai)
    diem, ly = goc, ["%s +%d" % (LOAI[loai[0]][1], goc)]
    if len(loai) > 1:
        diem += DIEM_THEM_LOAI * (len(loai) - 1)
        ly.append("thêm %d loại +%d" % (len(loai) - 1, DIEM_THEM_LOAI * (len(loai) - 1)))
    if any(m.grade == "vlow" for m in muc):
        diem += DIEM_VLOW
        ly.append("mức Rất thấp +%d" % DIEM_VLOW)
    thieu = any(tu_neu_thieu(m.tieu_de) for m in muc)
    if thieu:
        diem += DIEM_TU_NEU_THIEU
        ly.append("dashboard tự ghi chứng cứ chưa đủ +%d" % DIEM_TU_NEU_THIEU)
    so_cd = len({m.slug for m in muc})
    if so_cd > 1:
        them = min(TRAN_DIEM_RONG, so_cd - 1)
        diem += them
        ly.append("%d chủ đề cùng nêu +%d" % (so_cd, them))
    if de_tai:
        diem += DIEM_DE_TAI
        ly.append("đề tài nghiên cứu trích +%d" % DIEM_DE_TAI)
    if co_ung_vien:
        diem += DIEM_UNG_VIEN
        ly.append("đã thấy ứng viên mới hơn +%d" % DIEM_UNG_VIEN)
    if not thieu and "rut" not in loai and all(m.grade in ("na", "") for m in muc):
        diem -= TRU_KHONG_PHAN_HANG
        ly.append("nguồn không phân hạng — đọc nguồn để biết thiếu chứng cứ hay đã rõ không lợi −%d" % TRU_KHONG_PHAN_HANG)
    if "ap_dung_yeu" in loai and all(m.chuan_muc for m in muc if m.dec == "apply" and m.grade in YEU):
        diem -= TRU_CHUAN_MUC
        ly.append("có căn cứ chuẩn mực −%d" % TRU_CHUAN_MUC)
    if all(la_theo_doi(m) for m in muc):
        diem -= TRU_THEO_DOI
        ly.append("mục theo dõi (dự thảo/cơ quan quản lý) −%d" % TRU_THEO_DOI)
    return max(diem, 0), ly


def loai_khoang_trong(loai: tuple, muc: list, co_ung_vien: bool) -> tuple:
    """Phân loại theo hợp đồng G0 (`loai_khoang_trong` ⊆ bang_chung · boi_canh · cap_nhat · …)."""
    ra = []
    if loai and not all(la_theo_doi(m) for m in muc):
        ra.append("bang_chung")
    if any(m.vn_can_xac_nhan for m in muc):
        ra.append("boi_canh")
    if co_ung_vien or all(la_theo_doi(m) for m in muc):
        ra.append("cap_nhat")
    return tuple(ra)


def _co_ung_vien(rec) -> bool:
    return bool(isinstance(rec, dict) and rec.get("do_duoc") and rec.get("ung_vien"))


def gom_khoang_trong(chu_de: list, de_tai_theo_khoa: dict | None = None, ung_vien: dict | None = None) -> list:
    """Mọi khoảng trống của các chủ đề HIỆN HÀNH. Một khoảng trống = MỘT vấn đề con: cùng nguồn VÀ tiêu đề gần trùng (mục chép
    sang nhiều chủ đề gộp lại, liệt kê đủ chủ đề); một guideline nhiều khuyến cáo ⇒ nhiều khoảng trống. Xếp điểm giảm dần (khoá
    phụ tất định). `de_tai_theo_khoa`: {("PMID","1"): ["mã đề tài", …]}. `ung_vien`: nội dung tệp
    `state/khoang-trong-ung-vien.json` (hoặc None) — tra theo NGUỒN."""
    de_tai_theo_khoa = de_tai_theo_khoa or {}
    ket = ((ung_vien or {}).get("ket") or {}) if isinstance(ung_vien, dict) else {}
    cum: list = []                 # [{"k", "nguon", "loai", "muc", "tk"}] theo thứ tự gặp (tất định)
    theo_nguon: dict = {}
    for cd in sorted(chu_de, key=lambda c: c.slug):
        for m in cd.muc:
            lo = phan_loai(m)
            if not lo:
                continue
            kn = khoa_chuoi(m.khoa)
            tk = tu_khoa(m.tieu_de)
            g = None
            if kn:
                for x in theo_nguon.get(kn, ()):
                    if any(jaccard(tk, y) >= NGUONG_CUNG_VAN_DE for y in x["tk"]):
                        g = x
                        break
            if g is None:
                g = {"k": ("%s|%s#%d" % (kn, m.slug, m.idx)) if kn else "muc:%s#%d" % (m.slug, m.idx), "nguon": kn,
                     "loai": set(), "muc": [], "tk": []}
                cum.append(g)
                if kn:
                    theo_nguon.setdefault(kn, []).append(g)
            g["loai"].update(lo)
            g["muc"].append(m)
            g["tk"].append(tk)
    ra = []
    for g in cum:
        loai = tuple(x for x in THU_TU_LOAI if x in g["loai"])
        muc = sorted(g["muc"], key=lambda m: (THU_TU_LOAI.index(phan_loai(m)[0]), m.slug, m.idx))
        dt_ = tuple(sorted(set(de_tai_theo_khoa.get(muc[0].khoa, ()) if muc[0].khoa else ())))
        rec = ket.get(g["nguon"]) if (g["nguon"] and isinstance(ket.get(g["nguon"]), dict)) else None
        diem, ly = diem_uu_tien(loai, muc, dt_, _co_ung_vien(rec))
        ra.append(KhoangTrong(khoa_gom=g["k"], loai=loai, muc=muc, diem=diem, giai_thich=ly,
                              loai_kt=loai_khoang_trong(loai, muc, _co_ung_vien(rec)), de_tai=dt_, ung_vien=rec,
                              khoa_nguon=g["nguon"]))
    ra.sort(key=lambda g: (-g.diem, THU_TU_LOAI.index(g.loai[0]), g.chinh.slug, g.chinh.idx, g.khoa_gom))
    for i, g in enumerate(ra, 1):
        g.hang = i
    return ra


# ───────────────────────────── phát biểu & khung đề xuất ─────────────────────────────
def _ds_lien_ket(slugs) -> str:
    return ", ".join("[[%s]]" % s for s in slugs)


def _pico_txt(m: MucVao, k: str) -> str:
    return dict(m.pico).get(k, "")


def khung_de_xuat(g: KhoangTrong) -> list:
    """Khung đề xuất nghiên cứu theo LUẬT (không phải đề cương). Mỗi dòng là một gạch đầu dòng markdown."""
    m = g.chinh
    qt, cth, ss, kc = (_pico_txt(m, k) for k in ("P", "I", "C", "O"))   # quần thể · can thiệp · so sánh · kết cục
    ra = []
    if "rut" in g.loai:
        ra.append("**Thay nguồn trước:** tìm nguồn thay thế cùng câu hỏi qua dây chuyền cập nhật chứng cứ — không đặt câu hỏi "
                  "nghiên cứu mới trên một nguồn đã rút/quan ngại.")
    if all(la_theo_doi(x) for x in g.muc):
        ra.append("**Theo dõi bản chính thức / kết luận cơ quan quản lý** — chưa phải khoảng trống nghiên cứu; cập nhật khi có bản cuối.")
    elif {"chua_du", "bat_dinh", "ap_dung_yeu"} & set(g.loai):
        if la_thu_nghiem(m):
            ra.append("**Nghiên cứu thứ cấp (khả thi tại chỗ, không tuyển bệnh nhân):** tổng quan hệ thống + phân tích gộp CẬP NHẬT "
                      "đúng PICO trên — gộp thêm thử nghiệm mới, xét lại độ chính xác (khoảng tin cậy) và tính nhất quán.")
            ra.append("**Tra thử nghiệm đang chạy** cùng PICO (ClinicalTrials.gov; WHO ICTRP không có API — tra tay) trước khi "
                      "đề xuất thử nghiệm mới.")
        else:
            ra.append("**Đoàn hệ tiến cứu tại phòng khám ngoại trú:** theo dõi «%s» ở «%s» được «%s»%s."
                      % (kc or "kết cục chính", qt or "quần thể của câu hỏi", cth or "can thiệp", (" so với «%s»" % ss) if ss else ""))
            ra.append("**Cắt ngang — khoảng cách giữa khuyến cáo và thực hành:** tỷ lệ «%s» đang được áp dụng «%s» tại phòng khám "
                      "và lý do không áp dụng." % (qt or "người bệnh đủ chỉ định", cth or "khuyến cáo"))
    if "boi_canh" in g.loai_kt:
        # Vòng 4 (bác sĩ 05/12/2026: «Bỏ dòng xác nhận tại đơn vị với tất cả vấn đề tương tự»): không trích nhãn, nói đúng khoảng trống.
        ra.append("**Bối cảnh Việt Nam:** hồ sơ chưa có dữ liệu trong nước cho một số khuyến cáo của câu hỏi này; một đề tài mô tả tại chỗ có "
                  "thể bổ sung phần đó.")
    ra.append("**Trước khi chọn:** chủ nhiệm đề tài xét tính khả thi và đạo đức; cỡ mẫu tính sau, từ hiệu quả có nguồn (PMID, DOI hoặc MCID). "
              "Chọn khung này thì mở đề tài qua `dieu-phoi-nghien-cuu` với đúng PICO trên.")
    return ra


def can_de_co_loi_giai(g: KhoangTrong, d) -> list:
    """Việc cụ thể để câu hỏi có lời giải chắc hơn (26/12/2026, bác sĩ: «phải đề xuất hay giải quyết triệt để không để nửa vời»): bài mới hơn phải
    đọc, hoặc nghiên cứu có thể trả lời. `d` = `dien_giai(g.chinh)`. Bài mới hơn là ứng viên CHƯA thẩm định, không đổi quyết định nào."""
    if "rut" in g.loai:
        return ["Tìm nguồn thay thế cho nguồn đã rút hoặc có quan ngại, rồi mới trả lời lại câu hỏi."]
    if all(la_theo_doi(x) for x in g.muc):
        return ["Chờ bản chính thức của cơ quan quản lý hoặc hội chuyên khoa; có bản đó thì cập nhật hồ sơ."]
    ra, rec = [], g.ung_vien
    uv = g.ung_vien_moi if g.ung_vien_moi is not None else ((rec or {}).get("ung_vien") or [])
    if uv:
        def bai(u):
            rut = str(u.get("rut") or "").strip()
            return "[%s](https://pubmed.ncbi.nlm.nih.gov/%s/) (%s, %s%s)" % (
                _o(u.get("tieu_de"), 90).replace("[", "(").replace("]", ")").rstrip("."), u.get("pmid"), _o(u.get("loai") or "chưa rõ thiết kế", 40).lower(),
                _o(u.get("nam")), "" if rut.startswith("✓") else "; rút bài: %s" % _o(rut or "chưa kiểm", 60))
        ra.append("Đọc và thẩm định %d bài mới hơn (máy tìm theo từ khoá, chưa thẩm định, chưa dùng cho người bệnh): %s%s." % (
            len(uv), "; ".join(bai(u) for u in uv[:TOP_UNG_VIEN_THE]), "; [mở cả %d bài trên PubMed](https://pubmed.ncbi.nlm.nih.gov/?term=%s)" % (
                len(uv), "+".join(str(u.get("pmid")) for u in uv)) if len(uv) > TOP_UNG_VIEN_THE else ""))
    elif rec is None:
        ra.append("⚪ Chưa tìm bài mới hơn cho câu hỏi này.")
    elif not rec.get("do_duoc"):
        ra.append("⚪ Lượt tìm bài mới hơn không hỏi được nguồn, nên chưa biết có hay không.")
    elif rec.get("ung_vien"):
        ra.append("Các bài mới hơn mà máy tìm được đều đã có trong hồ sơ hoặc đã xem và không đổi câu trả lời.")
    else:
        ra.append("Lượt tìm trên PubMed%s không thấy bài mới hơn cùng câu hỏi; điều đó không có nghĩa là không có." % (
            (" ngày %s" % rec["do_luc"]) if rec.get("do_luc") else ""))
    if d.nhom == "khong_loi":
        return ra + ["Không cần mở nghiên cứu mới để quyết định khi khám: chứng cứ hiện có đã đủ để không làm thường quy."]
    kh = str((g.chinh.chi_tiet or {}).get("frame") or "").upper()
    if "PIRT" in kh or "CHẨN ĐOÁN" in kh:
        tk = "nghiên cứu độ chính xác chẩn đoán trên người bệnh ngoại trú liên tiếp, có tiêu chuẩn tham chiếu"
    elif "PROGRESS" in kh or "PECO" in kh:
        tk = "đoàn hệ tiến cứu tại phòng khám, định trước các yếu tố nhiễu phải kiểm soát"
    elif la_thu_nghiem(g.chinh):
        tk = "tổng quan hệ thống kèm phân tích gộp cập nhật đúng câu hỏi này, sau khi tra các thử nghiệm đang chạy"
    else:
        tk = "thử nghiệm ngẫu nhiên so sánh trực tiếp; khi chưa làm được thì đoàn hệ tiến cứu tại phòng khám"
    return ra + ["Nghiên cứu có thể trả lời (gợi ý, chủ nhiệm đề tài chốt): %s." % tk]


def nhan_ung_vien(rec, do_luc: str = "") -> list:
    """Dòng trình bày ứng viên chứng cứ của một khoảng trống. Không tìm ⇒ nói chưa tìm; tìm không được ⇒ ⚪; 0 ứng viên ≠ không có.
    Ngày tìm lấy từ chính bản ghi (`do_luc` của nguồn), rồi mới tới ngày của lượt."""
    if rec is None:
        return ["⚪ Chưa tìm bài mới hơn cho câu hỏi này; chạy `python3 tools/tim_chung_cu_khoang_trong.py --ghi` (PubMed: tổng quan/"
                "phân tích gộp/guideline và RCT MỚI HƠN nguồn đang dùng, cùng chủ đề)."]
    ngay = str(rec.get("do_luc") or do_luc or "")
    ngay = (" ngày %s" % ngay) if ngay else ""
    if not rec.get("do_duoc"):
        return ["⚪ Lượt tìm%s không hỏi được nguồn (%s) — chưa biết có chứng cứ mới hay không." % (
            ngay, _o(rec.get("ly_do") or "không rõ lý do", 120))]
    uv = rec.get("ung_vien") or []
    lac = int(rec.get("so_lac") or 0)
    goc = _o(rec.get("tieu_de_goc"), 140)
    ra = []
    if not uv:
        ra.append("Lượt tìm%s: 0 ứng viên mới hơn cùng chủ đề qua liên kết PubMed — KHÔNG có nghĩa là không có chứng cứ mới; "
                  "đường tra rộng hơn là dây chuyền `cap-nhat-chung-cu-y-khoa`." % ngay)
    for u in uv:
        rut = str(u.get("rut") or "").strip() or "⚠️ chưa kiểm rút bài"
        ra.append("%s *%s* %s (PMID %s) · %s · rút bài: %s" % (
            _o(u.get("tieu_de"), 200), _o(u.get("tap_chi"), 60), _o(u.get("nam")), _o(u.get("pmid")), _o(u.get("loai") or "chưa rõ thiết kế", 40), _o(rut, 90)))
    if uv:
        ra.append("Tìm%s, so với nguồn đang dùng «%s»%s. Các bài này CHƯA được thẩm định." % (
            ngay, goc or "—", ("; đã bỏ %d bài không cùng chủ đề" % lac) if lac else ""))
    elif lac:
        ra.append("Đã loại %d bài liên kết lạc chủ đề (không chung từ chủ đề với nguồn «%s»)." % (lac, goc or "—"))
    if rec.get("ly_do"):
        ra.append("⚪ Một phần lượt tìm không hỏi được: %s." % _o(rec.get("ly_do"), 120))
    return ra


def _dem_trang_thai(cd: ChuDeVao) -> dict:
    d = {k: 0 for k in TRANG_THAI_THU_TU}
    for m in cd.muc:
        d[trang_thai(m)] += 1
    return d


# ───────────────────────────── trang & mục ─────────────────────────────
def _nguon_md(m: MucVao) -> str:
    if m.ten_nguon:
        return "[[%s]]" % m.ten_nguon
    return "%s %s" % m.khoa if m.khoa else "—"


def dien_giai(m: MucVao):
    """Lập luận của một mục (câu hỏi · đã biết · vì sao · xử trí · điều gì sẽ đổi) — một nơi tính, mọi trang dùng chung."""
    return DG.dien_giai(m, m.chi_tiet or {}, la_theo_doi(m))


def chan_muc(m: MucVao, d) -> str:
    """Dòng cuối của một khung: mã khuyến cáo bấm được · quyết định · độ chắc chắn · nguồn · mức đọc."""
    phan = [DG.lien_muc(m.ma) if m.ma else "Mục %d" % m.idx, "quyết định trong hồ sơ: %s" % DEC.get(m.dec, m.dec).lower(),
            ("độ chắc chắn: %s" % GRADE[m.grade].lower()) if m.grade in DG.DO_CHAC else "nguồn không ghi độ chắc chắn",
            "nguồn: %s%s" % (_nguon_md(m), (" (%s)" % _o(m.nam, 12)) if m.nam else "")]
    if d.chi_tom_tat:
        phan.append("mới đọc bản tóm tắt")
    return " · ".join(phan)


def muc_chu_de(cd: ChuDeVao) -> list:
    """Mục «chỗ chưa chắc» trong ghi chú MỘT chủ đề (hiện hành)."""
    return ["## %s" % TEN_MUC, ""] + than_chua_chac(cd)


def than_chua_chac(cd: ChuDeVao) -> list:
    """Mỗi chỗ chưa chắc là một câu hỏi lâm sàng kèm điều đã biết, vì sao chưa chắc, xử trí lúc này và điều gì sẽ làm đổi quyết định (bác
    sĩ 22/12/2026) — thay bảng nhãn «Chưa đủ để đổi thực hành · hạng 216». Dùng chung cho ghi chú chủ đề và trang vấn đề; thứ hạng toàn
    kho chỉ có nghĩa ở trang đề xuất nghiên cứu nên không in ở đây."""
    co = frozenset(m.ma for m in cd.muc if m.ma)
    ds = [(dien_giai(m), m) for m in cd.muc if phan_loai(m)]
    if not ds:
        return ["Không khuyến cáo nào của chủ đề vướng chứng cứ thấp, kết quả chưa ngã ngũ hoặc nguồn có vấn đề.", ""]
    dem = {}
    for d, _ in ds:
        dem[d.nhom] = dem.get(d.nhom, 0) + 1
    L = ["%d trong %d khuyến cáo của chủ đề còn chỗ chưa chắc: %s. Mỗi khung dưới đây là một câu hỏi lâm sàng, đọc theo thứ tự: đã "
         "biết gì, vì sao chưa chắc, lúc này nên làm gì, điều gì sẽ làm đổi quyết định." % (
             len(ds), len(cd.muc), "; ".join("%d %s" % (dem[k], _CAU_DEM[k]) for k in DG.NHOM if dem.get(k))), ""]
    L += DG.trinh_bay([(d, chan_muc(m, d), m.ma or "Mục %d" % m.idx) for d, m in ds], co)
    if cd.chac_chan:
        L += ["> [!quote]- Đánh giá chung về độ chắc chắn của chứng cứ (nguyên văn hồ sơ)", "> " + DG.md(cd.chac_chan, co), ""]
    return L + ["Khung đề tài nghiên cứu gợi ý từ các chỗ chưa chắc: [[%s]]." % TEN_TRANG_DE_XUAT, ""]


_CAU_DEM = {"rut": "có nguồn cần đọc lại", "dang_lam": "vẫn nên làm dù chứng cứ yếu", "can_nhac": "cân nhắc cho từng người bệnh",
            "khong_loi": "đã nghiên cứu mà không thấy lợi ích hoặc có hại", "chua_doi": "chưa nên đổi cách làm hiện nay",
            "cho_quan_ly": "chờ kết luận chính thức"}


# Tình trạng chứng cứ → nghĩa khi khám. Thứ tự: từ làm được ngay tới không nên làm; cuối cùng là phần nguồn không ghi mức.
NGHIA_TRANG_THAI = (
    ("ro", "Nên làm, chứng cứ đủ chắc", "Làm thường quy khi người bệnh giống nhóm đã được nghiên cứu."),
    ("ap_dung_yeu", "Nên làm, chứng cứ còn yếu", "Vẫn làm vì có hướng dẫn, nhãn thuốc hoặc lợi ích hơn hẳn nguy cơ; theo dõi đáp ứng và sẵn sàng đổi."),
    ("bat_dinh", "Chưa ngã ngũ", "Quyết định cùng từng người bệnh, nói rõ điều chưa chắc."),
    ("chua_du", "Chưa đủ để đổi cách làm", "Giữ cách làm hiện nay."),
    ("ro_khong", "Đủ chắc là không nên đổi", "Không làm thường quy."),
    ("rut", "Nguồn đã rút hoặc có quan ngại", "Không dựa vào nguồn này; tìm nguồn thay thế."),
    ("khac", "Nguồn không ghi mức chứng cứ, hoặc chỉ cân nhắc", "Không ghi mức không có nghĩa là yếu; đọc nguồn trước khi dùng."),
)
COT_TRANG_THAI = tuple(k for k, _, _ in NGHIA_TRANG_THAI if k != "khac")


def _the_cau_hoi(kts: list, so_chu_de: int) -> list:
    """Các câu hỏi lâm sàng của trang tổng và trang đề xuất, mỗi câu một thẻ đánh số theo thứ tự ưu tiên toàn kho."""
    L = []
    for g in kts:
        m, cds = g.chinh, sorted({x.slug for x in g.muc})
        L += DG.the_cau_hoi(dien_giai(m), "**Chủ đề:** %s%s · **Nguồn:** %s%s" % (
            _ds_lien_ket(cds[:so_chu_de]), (" và %d chủ đề khác" % (len(cds) - so_chu_de)) if len(cds) > so_chu_de else "", _nguon_md(m),
            (" (%s)" % _o(m.nam, 12)) if m.nam else ""), so=g.hang)
    return L


def _ten_ngan(cau_hoi: str) -> str:
    """Tên bệnh trong câu hỏi của chủ đề: phần đứng trước dấu «—», «:», «(» đầu tiên."""
    t = re.split(r"\s+[—–-]\s+|[:(…]", re.sub(r"\*+", "", cau_hoi), maxsplit=1)[0].strip(" .,;")
    return t if len(t) <= 70 else t[:70].rsplit(" ", 1)[0] + "…"


def _ten_nhom(cds: list) -> str:
    """Tên nhóm bằng TÊN BỆNH (chủ đề nhiều khuyến cáo nhất), thay «Nhóm 19 · 5 chủ đề»."""
    ten = [_ten_ngan(c.cau_hoi) for c in sorted(cds, key=lambda c: (-len(c.muc), c.slug))[:2]]
    du = len(cds) - len(ten)
    return "; ".join(ten) + ((" và %d chủ đề khác" % du) if du > 0 else "")


def trang_tong_quan(chu_de: list, kts: list) -> list:
    """Thân trang «01 Chỉ mục/Bản đồ vấn đề và khoảng trống» (không gồm khung YAML)."""
    dem = {k: 0 for k in TRANG_THAI_THU_TU}
    for cd in chu_de:
        for k, v in _dem_trang_thai(cd).items():
            dem[k] += v
    L = ["# %s" % TEN_TRANG,
         "Trang này trả lời hai câu hỏi: việc nào chứng cứ đã đủ chắc để làm, và câu hỏi lâm sàng nào chưa có lời giải chắc chắn nên phải "
         "quyết định cùng từng người bệnh. Nội dung lấy từ %d khuyến cáo của %d chủ đề đang dùng. %s." % (
             sum(dem.values()), len(chu_de), CUNG_CO_KIEM_CHUNG), "",
         "## Chứng cứ của kho chắc đến đâu", "",
         "| Tình trạng chứng cứ | Dùng thế nào khi khám | Số khuyến cáo |", "|---|---|---|"]
    L += ["| %s | %s | %d |" % (ten, nghia, dem[k]) for k, ten, nghia in NGHIA_TRANG_THAI if dem[k]]
    L += ["", "Hai chủ đề dùng cùng một nguồn mà quyết định khác nhau được nêu riêng ở [[Lệch giữa các chủ đề]].", "",
          "## Câu hỏi lâm sàng chưa có lời giải chắc chắn", "",
          "%d câu nên đọc trước, trong %d câu. Câu đứng trước là câu mà chứng cứ yếu nhất hoặc nhiều chủ đề cùng vướng; cách xếp ở [[%s]]." % (
              min(TOP_TONG_QUAN, len(kts)), len(kts), TEN_TRANG_DE_XUAT), ""]
    L += _the_cau_hoi(kts[:TOP_TONG_QUAN], 3) + [DG.CACH_DOC, "",
         "## Từng chủ đề đang chắc ở đâu, chưa chắc ở đâu", "",
         "Mỗi bảng gồm các chủ đề dùng chung chứng cứ. Số trong ô là số khuyến cáo; ô trống nghĩa là không có. Bấm tên chủ đề để đọc từng "
         "câu hỏi.", ""]
    theo_nhom: dict = {}
    for cd in chu_de:
        theo_nhom.setdefault(cd.nhom or "Chưa xếp nhóm", []).append(cd)
    cot = [(k, ten) for k, ten, _ in NGHIA_TRANG_THAI if k in COT_TRANG_THAI and dem[k]]
    for ten in sorted(theo_nhom, key=lambda t: (t.startswith(("Riêng", "Chưa")), t)):
        cds = sorted(theo_nhom[ten], key=lambda c: c.slug)
        L += ["### %s" % ("Chủ đề chưa dùng chung chứng cứ với chủ đề nào" if ten.startswith(("Riêng", "Chưa")) else _ten_nhom(cds)), "",
              "| Chủ đề | %s |" % " | ".join(t for _, t in cot), "|---|%s" % ("---|" * len(cot))]
        for cd in cds:
            d = _dem_trang_thai(cd)
            L.append("| [[%s]] | %s |" % (cd.slug, " | ".join(str(d[k]) if d[k] else "" for k, _ in cot)))
        L.append("")
    return L


def _muc_de_xuat(g: KhoangTrong, do_luc: str, ten_de_tai) -> list:
    """Một câu hỏi nghiên cứu: đã biết gì, vì sao chưa chắc, nghiên cứu nào sẽ trả lời, có bài mới hơn nào cần đọc trước."""
    m, d = g.chinh, dien_giai(g.chinh)
    cds = sorted({x.slug for x in g.muc})
    L = ["### %d. %s" % (g.hang, DG.md(d.cau_hoi)), "",
         "- **Đã biết:** %s" % DG.o_da_biet(d),
         "- **Vì sao chưa chắc:** %s" % (" ".join(DG.md(x) for x in d.vi_sao) or "—"),
         "- **Kết quả sẽ làm đổi quyết định:** %s" % DG.md(d.doi_khi)]
    if m.pico:
        L.append("- **PICO theo hồ sơ:** %s" % " · ".join("**%s** %s" % (k, _o(v, 220)) for k, v in m.pico))
    L += ["- **Thiết kế có thể làm** (gợi ý, chủ nhiệm đề tài chốt):"] + ["    - " + x for x in khung_de_xuat(g)]
    L += ["- **Bài mới hơn nên đọc trước khi chọn câu hỏi này:**"] + ["    - " + x for x in nhan_ung_vien(g.ung_vien, do_luc)]
    L.append("- **Chủ đề và nguồn:** %s%s · %s%s" % (
        "; ".join("[[%s]]%s" % (x.slug, (" (%s)" % x.ma) if x.ma else "") for x in g.muc[:6]),
        (" và %d chủ đề khác" % (len(cds) - 6)) if len(cds) > 6 else "", _nguon_md(m), (" (%s)" % _o(m.nam, 12)) if m.nam else ""))
    if g.de_tai:
        ten = [ten_de_tai(x) if ten_de_tai else None for x in g.de_tai]
        L.append("- **Đề tài đang dùng nguồn này:** %s" % ", ".join(("[[%s]]" % t) if t else _o(x) for x, t in zip(g.de_tai, ten)))
    return L + ["- *Vì sao xếp thứ %d: %s (%d điểm).*" % (g.hang, "; ".join(g.giai_thich), g.diem), ""]


def trang_de_xuat(chu_de: list, kts: list, ung_vien: dict | None, ten_de_tai=None) -> list:
    """Thân trang «01 Chỉ mục/Khoảng trống và đề xuất nghiên cứu». `ten_de_tai(ma)` → tên ghi chú đề tài hoặc None."""
    do_luc = str((ung_vien or {}).get("do_luc") or "") if isinstance(ung_vien, dict) else ""
    da_tim = sum(1 for g in kts if g.ung_vien is not None)
    co = sum(1 for g in kts if _co_ung_vien(g.ung_vien))
    L = ["# %s" % TEN_TRANG_DE_XUAT,
         "Trang này dành cho việc chọn đề tài nghiên cứu: các câu hỏi lâm sàng mà chứng cứ hiện có chưa trả lời được, nghiên cứu nào có thể "
         "trả lời, và bài mới hơn cần đọc trước. Để khám bệnh, đọc [[%s]]. %s." % (TEN_TRANG, CUNG_CO_KIEM_CHUNG), "",
         "> [!warning] Đây là gợi ý để chọn câu hỏi, KHÔNG phải đề cương hay khuyến cáo",
         "> Thiết kế gợi ý sinh theo luật cố định từ loại nghiên cứu đang có. Bài mới hơn chưa được thẩm định: không dùng cho người bệnh và không "
         "đổi quyết định nào trước khi qua dây chuyền cập nhật chứng cứ.", ""]
    if isinstance(ung_vien, dict):
        L += ["Lượt tìm bài mới hơn gần nhất: ngày %s, đã tìm cho %d câu hỏi, %d câu có bài mới hơn nguồn đang dùng." % (do_luc or "không rõ", da_tim, co), ""]
    else:
        L += ["⚪ Chưa có lượt tìm bài mới hơn nào; chạy `python3 tools/tim_chung_cu_khoang_trong.py --ghi` để tìm trên PubMed.", ""]
    L += ["## %d câu hỏi nên xét trước" % min(TOP_DE_XUAT, len(kts)), ""]
    for g in kts[:TOP_DE_XUAT]:
        L += _muc_de_xuat(g, do_luc, ten_de_tai)
    con = kts[TOP_DE_XUAT:TOP_BANG_DAY_DU]
    if con:
        L += ["## Các câu hỏi tiếp theo", ""] + _the_cau_hoi(con, 2)
    if len(kts) > TOP_BANG_DAY_DU:
        L += ["*Còn %d câu hỏi khác, đọc ở mục «%s» trong từng ghi chú chủ đề.*" % (len(kts) - TOP_BANG_DAY_DU, TEN_MUC), ""]
    return L + ["## Cách xếp thứ tự", "",
                "Thứ tự chỉ để chọn việc đọc trước; điểm không nói gì về độ mạnh của chứng cứ hay mức nên làm.", "",
                "| Yếu tố | Điểm |", "|---|---|"] + [
                "| %s | %d |" % (LOAI[k][1], LOAI[k][2]) for k in THU_TU_LOAI] + [
                "| Thuộc thêm một loại ở trên | +%d |" % DIEM_THEM_LOAI, "| Có khuyến cáo mức rất thấp | +%d |" % DIEM_VLOW,
                "| Hồ sơ tự ghi chứng cứ chưa đủ | +%d |" % DIEM_TU_NEU_THIEU,
                "| Mỗi chủ đề khác cùng vướng câu hỏi này | +1, tối đa +%d |" % TRAN_DIEM_RONG,
                "| Đề tài nghiên cứu đang dùng nguồn | +%d |" % DIEM_DE_TAI, "| Đã thấy bài mới hơn | +%d |" % DIEM_UNG_VIEN,
                "| Mọi nguồn đều không ghi mức chứng cứ | −%d |" % TRU_KHONG_PHAN_HANG,
                "| Nên làm, có căn cứ chuẩn mực | −%d |" % TRU_CHUAN_MUC,
                "| Dự thảo hoặc đang chờ cơ quan quản lý | −%d |" % TRU_THEO_DOI, ""]


# ───────────────────────────── tệp ứng viên (state) ─────────────────────────────
def kiem_ung_vien(du_lieu) -> dict | None:
    """Tệp ứng viên hợp lệ ⇒ trả lại; sai khuôn ⇒ None (không đo được, KHÔNG đoán)."""
    if not isinstance(du_lieu, dict) or not isinstance(du_lieu.get("ket"), dict):
        return None
    for v in du_lieu["ket"].values():
        if not isinstance(v, dict) or "do_duoc" not in v:
            return None
        if v.get("ung_vien") is not None and not isinstance(v.get("ung_vien"), list):
            return None
    return du_lieu


def van_tay_ung_vien(du_lieu) -> str:
    """Vân tay nội dung tệp ứng viên (đổi kết quả tìm ⇒ vault làm mới); None/sai khuôn ⇒ chuỗi rỗng ổn định."""
    if not isinstance(du_lieu, dict):
        return ""
    return hashlib.sha256(json.dumps(du_lieu, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def cum_tu_cam(van_ban: str) -> list:
    """Cụm từ bị cấm trong phát biểu khoảng trống (hợp đồng G0) có mặt trong văn bản sinh ra — dùng cho chốt kiểm."""
    t = van_ban.lower()
    return [c for c in CUM_TU_CAM if c in t]
