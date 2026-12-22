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
import json
import re
import unicodedata
from dataclasses import dataclass, field

TEN_TRANG = "Bản đồ vấn đề và khoảng trống"                 # trang ở «01 Chỉ mục»
TEN_TRANG_DE_XUAT = "Khoảng trống và đề xuất nghiên cứu"     # cũng ở «01 Chỉ mục» (không phụ thuộc repo y khoa)
TEN_MUC = "Bản đồ vấn đề và khoảng trống"                    # mục trong ghi chú chủ đề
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

SO_LA_TOI_DA = 8          # lá tối đa vẽ cho MỘT loại trong sơ đồ của một chủ đề (đủ chi tiết mà sơ đồ vẫn đọc được)
SO_LA_RO_TOI_DA = 6
TOP_TONG_QUAN = 30        # bảng ưu tiên ở trang tổng quan
TOP_DE_XUAT = 25          # số khoảng trống trình bày đầy đủ khung đề xuất
TOP_BANG_DAY_DU = 150     # bảng toàn kho ở trang đề xuất (phần còn lại xem ở từng chủ đề)

MM_KIEU = (
    "classDef kt_goc fill:#d1c4e9,stroke:#4527a0,color:#111",
    "classDef kt_ro fill:#a5d6a7,stroke:#1b5e20,color:#111",
    "classDef kt_chua_du fill:#ffcdd2,stroke:#c62828,color:#111",
    "classDef kt_bat_dinh fill:#fff59d,stroke:#f57f17,color:#111",
    "classDef kt_ap_dung_yeu fill:#ffcc80,stroke:#e65100,color:#111",
    "classDef kt_ro_khong fill:#b3e5fc,stroke:#01579b,color:#111",
    "classDef kt_rut fill:#ffcdd2,stroke:#b71c1c,stroke-width:4px,color:#111",
    "classDef kt_khac fill:#eceff1,stroke:#607d8b,color:#111",
    "classDef kt_la fill:#ffffff,stroke:#90a4ae,color:#111",
)
MM_CHI_THI = '%%{init: {"flowchart": {"wrappingWidth": 360, "nodeSpacing": 12, "rankSpacing": 46, "padding": 8}}}%%'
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


def _mm(s, toi_da: int = 70) -> str:
    """Nhãn nút Mermaid an toàn (cùng luật `xuat_obsidian.mm_nhan`): bỏ ký tự cú pháp, rút gọn."""
    t = unicodedata.normalize("NFC", str(s if s is not None else ""))
    t = re.sub(r"[\x00-\x1f\x7f]", " ", t)
    for x, y in (('"', "'"), ("`", "'"), ("\\", "/"), ("|", "/"), ("<", "‹"), (">", "›"), ("[", "("), ("]", ")"),
                 ("{", "("), ("}", ")"), (";", ","), ("#", "")):
        t = t.replace(x, y)
    t = re.sub(r"%+", "%", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > toi_da:
        t = _cat_tu(t, toi_da)
    return t or "—"


# Dấu «*» ĐƠN trong dữ liệu (tên alen «HLA-B*58:01», truy vấn «target*») phải thoát, không thì cặp dấu gần nhau thành chữ nghiêng và mất dấu.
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
    diem, ly = goc, ["%s %s +%d" % (LOAI[loai[0]][0], LOAI[loai[0]][1].lower(), goc)]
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
def chu_loai(loai) -> str:
    """Lý do khoảng trống bằng LỜI (16/12/2026: bỏ chuỗi mã biểu tượng «⛔ ⚖» trong ô bảng — người đọc phải tra chú giải)."""
    phan = [LOAI[x][1] for x in THU_TU_LOAI if x in loai]
    if not phan:
        return "—"
    return "; ".join([phan[0][:1].upper() + phan[0][1:]] + [v[:1].lower() + v[1:] for v in phan[1:]])


def _ds_lien_ket(slugs) -> str:
    return ", ".join("[[%s]]" % s for s in slugs)


def phat_bieu(g: KhoangTrong) -> str:
    """Phát biểu khoảng trống — chỉ nói điều CHÍNH các trường dashboard ghi, giới hạn trong kho chứng cứ của hệ."""
    cau = []
    so_cd = len({m.slug for m in g.muc})
    pham_vi = ("Trong kho chứng cứ hiện hành của hệ (%d chủ đề nêu vấn đề con này)" % so_cd) if so_cd > 1 else \
        "Trong kho chứng cứ hiện hành của hệ (chủ đề [[%s]])" % g.chinh.slug
    if "rut" in g.loai:
        cau.append("nguồn đang được trích có tín hiệu rút bài/quan ngại — cần nguồn thay thế trước mọi kết luận")
    if any(tu_neu_thieu(m.tieu_de) for m in g.muc):
        cau.append("chính dashboard ghi chứng cứ còn chưa đủ")
    if "chua_du" in g.loai:
        mm = [m for m in g.muc if m.dec == "notyet"]
        if mm and all(m.grade in ("na", "") for m in mm):
            cau.append("dashboard ghi «Chưa đủ thay đổi» từ nguồn không phân hạng — đọc nguồn để biết là thiếu chứng cứ hay chứng "
                       "cứ cho thấy không có lợi")
        else:
            cau.append("dashboard ghi «Chưa đủ thay đổi» với mức %s — chứng cứ hiện có chưa đủ để đổi thực hành"
                       % ("/".join(sorted({GRADE[m.grade] for m in mm if m.grade in GRADE})) or "chưa ghi"))
    if "ap_dung_yeu" in g.loai:
        mm = [m for m in g.muc if m.dec == "apply" and m.grade in YEU]
        cm = " (có căn cứ chuẩn mực)" if mm and all(m.chuan_muc for m in mm) else ""
        cau.append("dashboard ghi «Áp dụng ngay» trong khi mức chứng cứ là %s%s — khuyến cáo đang dựa trên chứng cứ chưa chắc chắn"
                   % ("/".join(sorted({GRADE[m.grade] for m in mm})) or "Thấp", cm))
    if "bat_dinh" in g.loai:
        vi = []
        if any(m.dec == "consider" and m.grade in YEU for m in g.muc):
            vi.append("«Cân nhắc chọn lọc» với mức chứng cứ Thấp/Rất thấp")
        if any(m.dec == "consider" and m.ci_qua_moc for m in g.muc):
            vi.append("«Cân nhắc chọn lọc» với 95% CI cắt qua mốc không khác biệt")
        if vi:
            cau.append("dashboard ghi %s — hiệu quả còn bất định" % " và ".join(vi))
    return "%s, %s." % (pham_vi, "; ".join(cau)) if cau else ""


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
                      "đúng PICO dưới đây — gộp thêm thử nghiệm mới, xét lại độ chính xác (khoảng tin cậy) và tính nhất quán.")
            ra.append("**Tra thử nghiệm đang chạy** cùng PICO (ClinicalTrials.gov; WHO ICTRP không có API — tra tay) trước khi "
                      "đề xuất thử nghiệm mới.")
        else:
            ra.append("**Đoàn hệ tiến cứu tại phòng khám ngoại trú:** theo dõi «%s» ở «%s» được «%s»%s."
                      % (kc or "kết cục chính", qt or "quần thể của câu hỏi", cth or "can thiệp", (" so với «%s»" % ss) if ss else ""))
            ra.append("**Cắt ngang — khoảng cách giữa khuyến cáo và thực hành:** tỷ lệ «%s» đang được áp dụng «%s» tại phòng khám "
                      "và lý do không áp dụng." % (qt or "người bệnh đủ chỉ định", cth or "khuyến cáo"))
    if "boi_canh" in g.loai_kt:
        # Vòng 4 (bác sĩ 05/12/2026: «Bỏ dòng xác nhận tại đơn vị với tất cả vấn đề tương tự»): không trích nhãn, nói đúng khoảng trống.
        ra.append("**Bối cảnh Việt Nam:** dashboard chưa có dữ liệu trong nước cho một số khuyến cáo của câu hỏi này — một đề tài "
                  "mô tả tại chỗ có thể lấp khoảng trống đó.")
    ra.append("**FINER:** khả thi và đạo đức — CẦN PI QUYẾT; cỡ mẫu chỉ tính ở G3 với effect size có nguồn (PMID/DOI/MCID). "
              "Chọn khung này ⇒ `dieu-phoi-nghien-cuu` mở G0 với PICO dưới đây.")
    return ra


def nhan_ung_vien(rec, do_luc: str = "") -> list:
    """Dòng trình bày ứng viên chứng cứ của một khoảng trống. Không tìm ⇒ nói chưa tìm; tìm không được ⇒ ⚪; 0 ứng viên ≠ không có.
    Ngày tìm lấy từ chính bản ghi (`do_luc` của nguồn), rồi mới tới ngày của lượt."""
    if rec is None:
        return ["⚪ Chưa tìm cho khoảng trống này — chạy `python3 tools/tim_chung_cu_khoang_trong.py --ghi` (PubMed: tổng quan/"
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
        khop = ", ".join(str(x) for x in (u.get("khop") or []))
        ra.append("PMID %s (%s) · %s · %s — *%s* · khớp chủ đề: %s · rút bài: %s" % (
            _o(u.get("pmid")), _o(u.get("nam")), _o(u.get("loai") or "?", 40), _o(u.get("tieu_de"), 160),
            _o(u.get("tap_chi"), 60), _o(khop, 60) or "chưa đối chiếu được", _o(rut, 90)))
    if uv:
        ra.append("Lượt tìm%s · so với nguồn «%s»%s." % (ngay, goc or "—",
                                                     (" · đã loại %d bài lạc chủ đề (không chung từ chủ đề với tiêu đề nguồn)" % lac)
                                                     if lac else ""))
    elif lac:
        ra.append("Đã loại %d bài liên kết lạc chủ đề (không chung từ chủ đề với nguồn «%s»)." % (lac, goc or "—"))
    if rec.get("ly_do"):
        ra.append("⚪ Một phần lượt tìm không hỏi được: %s." % _o(rec.get("ly_do"), 120))
    return ra


# ───────────────────────────── sơ đồ Mermaid ─────────────────────────────
def _nhan_la(m: MucVao) -> str:
    p = dict(m.pico)
    dong = ["%s · %s" % (_mm(m.nhan, 20), _mm(m.tieu_de, 80))]
    pi = " · ".join("%s: %s" % (k, _mm(p[k], 46)) for k in ("P", "I") if p.get(k))
    if pi:
        dong.append(pi)
    if p.get("O"):
        dong.append("O: %s" % _mm(p["O"], 60))
    cuoi = [GRADE.get(m.grade, m.grade)]
    if m.hieu_so:
        cuoi.append(_mm(m.hieu_so, 50))
    if m.khoa:
        cuoi.append("%s %s" % (m.khoa[0], _mm(m.khoa[1], 40)))
    dong.append(" · ".join(cuoi))
    return "<br/>".join(dong)


def so_do_chu_de(cd: ChuDeVao) -> str:
    """Vấn đề (câu hỏi) → trạng thái (đã rõ / từng loại khoảng trống / còn lại) → TỪNG mục (tiêu đề · P·I·O · mức · hiệu số ·
    nguồn). Mục «còn lại» chỉ ghi số (chi tiết ở «Bằng chứng chi tiết»)."""
    theo: dict = {}
    for m in cd.muc:
        theo.setdefault(trang_thai(m), []).append(m)
    L = ["```mermaid", MM_CHI_THI, "flowchart LR", '  q["%s"]' % _mm("Vấn đề: " + cd.cau_hoi, 140)]
    lop: dict = {"kt_goc": ["q"], "kt_la": []}
    for j, tt in enumerate(TRANG_THAI_THU_TU):
        ms = theo.get(tt) or []
        if not ms:
            continue
        bt, nh = (KHAC[tt] if tt in KHAC else LOAI[tt][:2])
        nid = "s%d" % j
        if tt == "khac":
            L.append('  %s["%s"]' % (nid, _mm("%s %s · %d mục (xem Bằng chứng chi tiết)" % (bt, nh, len(ms)), 120)))
            L.append("  q --> %s" % nid)
            lop.setdefault("kt_khac", []).append(nid)
            continue
        tran = SO_LA_RO_TOI_DA if tt in ("ro", "ro_khong") else SO_LA_TOI_DA
        ve = ms[:tran]
        L.append('  %s["%s"]' % (nid, _mm("%s %s · %d mục%s" % (bt, nh, len(ms), (" (vẽ %d)" % len(ve)) if len(ve) < len(ms) else ""), 90)))
        L.append("  q --> %s" % nid)
        lop.setdefault("kt_" + tt, []).append(nid)
        for m in ve:
            lid = "m%d_%d" % (j, m.idx)
            L.append('  %s["%s"]' % (lid, _nhan_la(m)))
            L.append("  %s --> %s" % (nid, lid))
            lop["kt_rut" if m.rut else "kt_la"].append(lid)
    for ten, ids in lop.items():
        if ids:
            L.append("  class %s %s" % (",".join(ids), ten))
    L.extend("  " + k for k in MM_KIEU)
    L.append("```")
    return "\n".join(L)


def _dem_trang_thai(cd: ChuDeVao) -> dict:
    d = {k: 0 for k in TRANG_THAI_THU_TU}
    for m in cd.muc:
        d[trang_thai(m)] += 1
    return d


def _dong_dem(d: dict) -> str:
    phan = ["%s %d %s" % (KHAC["ro"][0], d["ro"], "đã rõ")]
    if d.get("ro_khong"):
        phan.append("%s %d đã khá rõ là chưa/không nên" % (KHAC["ro_khong"][0], d["ro_khong"]))
    phan += ["%s %d %s" % (LOAI[k][0], d[k], LOAI[k][1].lower()) for k in THU_TU_LOAI if d[k]]
    phan.append("%s %d cân nhắc/không phân hạng" % (KHAC["khac"][0], d["khac"]))
    return " · ".join(phan)


def so_do_nhom(ten_nhom: str, cds: list) -> str:
    """Nhóm → TỪNG chủ đề (câu hỏi lâm sàng, không phải tên tệp) → số mục theo trạng thái (chỉ trạng thái có mục)."""
    L = ["```mermaid", MM_CHI_THI, "flowchart LR", '  g["%s"]' % _mm("%s · %d chủ đề" % (ten_nhom, len(cds)), 60)]
    lop: dict = {"kt_goc": ["g"]}
    for i, cd in enumerate(cds):
        cid = "c%d" % i
        L.append('  %s["%s"]' % (cid, _mm(cd.cau_hoi, 110)))
        L.append("  g --> %s" % cid)
        lop.setdefault("kt_la", []).append(cid)
        d = _dem_trang_thai(cd)
        for j, tt in enumerate(TRANG_THAI_THU_TU[:-1]):
            if not d[tt]:
                continue
            bt, nh = (KHAC[tt] if tt in KHAC else LOAI[tt][:2])
            nid = "c%d_%d" % (i, j)
            L.append('  %s["%s"]' % (nid, _mm("%s %d %s" % (bt, d[tt], nh.lower()), 60)))
            L.append("  %s --> %s" % (cid, nid))
            lop.setdefault("kt_" + tt, []).append(nid)
    for ten, ids in lop.items():
        if ids:
            L.append("  class %s %s" % (",".join(ids), ten))
    L.extend("  " + k for k in MM_KIEU)
    L.append("```")
    return "\n".join(L)


# ───────────────────────────── trang & mục ─────────────────────────────
def _nguon_md(m: MucVao) -> str:
    if m.ten_nguon:
        return "[[%s]]" % m.ten_nguon
    return "%s %s" % m.khoa if m.khoa else "—"


def _hang_cua(kts: list) -> dict:
    """{(slug, idx): hạng toàn kho}."""
    ra = {}
    for g in kts:
        for m in g.muc:
            ra.setdefault((m.slug, m.idx), g.hang)
    return ra


def muc_chu_de(cd: ChuDeVao, kts: list) -> list:
    """Mục «Bản đồ vấn đề và khoảng trống» trong ghi chú MỘT chủ đề (hiện hành)."""
    d = _dem_trang_thai(cd)
    hang = _hang_cua(kts)
    L = ["## %s" % TEN_MUC, "",
         "Đọc lại các trường của chính dashboard này (quyết định · mức chứng cứ · hiệu số · căn cứ chuẩn mực · nguồn rút bài) để chỉ "
         "ra chỗ ĐÃ RÕ và chỗ CÒN CHƯA RÕ — không đổi quyết định hay mức chứng cứ. Xếp hạng toàn kho và khung đề xuất nghiên cứu: "
         "[[%s]]." % TEN_TRANG_DE_XUAT, "", _dong_dem(d), "", so_do_chu_de(cd), "",
         "*Tím = vấn đề · xanh lá = đã đủ rõ để áp dụng · xanh dương = đã khá rõ là chưa/không nên đổi thực hành · đỏ nhạt = chưa "
         "đủ để đổi thực hành · vàng = còn bất định · cam = áp dụng trên chứng cứ thấp · viền đỏ dày = nguồn đã rút/quan ngại · xám = "
         "cân nhắc/không phân hạng (KHÔNG có nghĩa là yếu).*", ""]
    if cd.chac_chan:
        L.extend(["> [!quote]- Dashboard ghi về độ chắc chắn của chứng cứ (EtD) — nguyên văn", "> " + _o(cd.chac_chan), ""])
    dong = []
    for m in cd.muc:
        lo = phan_loai(m)
        if not lo:
            continue
        h = hang.get((m.slug, m.idx))
        dong.append([_o(m.nhan), _o(m.tieu_de), chu_loai(lo) + (("<br>(ưu tiên toàn kho: hạng %d)" % h) if h else ""),
                     "%s · %s" % (DEC.get(m.dec, m.dec), GRADE.get(m.grade, m.grade)), _o(m.hieu_so, 160) or "—", _nguon_md(m)])
    if dong:
        L.extend(["| # | Vấn đề con (mục) | Lý do khoảng trống | Quyết định · mức chứng cứ | Hiệu số | Nguồn |",
                  "|---|---|---|---|---|---|"] + ["| %s |" % " | ".join(r) for r in dong] + [""])
    else:
        L.extend(["Không có mục nào vướng các loại khoảng trống theo luật (mục «cân nhắc/không phân hạng» không tính).", ""])
    return L


def _tom_tat_loai(kts: list, chu_de: list) -> list:
    so_muc = {k: 0 for k in THU_TU_LOAI}
    tt = {k: 0 for k in TRANG_THAI_THU_TU}
    for cd in chu_de:
        for m in cd.muc:
            lo = phan_loai(m)
            tt[trang_thai(m, lo)] += 1
            for x in lo:
                so_muc[x] += 1
    so_kt = {k: sum(1 for g in kts if k in g.loai) for k in THU_TU_LOAI}
    L = ["| Loại | Số mục (mọi chủ đề) | Số khoảng trống (gộp theo vấn đề con) |", "|---|---|---|"]
    for k in THU_TU_LOAI:
        L.append("| %s %s | %d | %d |" % (LOAI[k][0], LOAI[k][1], so_muc[k], so_kt[k]))
    L.extend(["", "Không phải khoảng trống: %s %d mục đã đủ rõ để áp dụng · %s %d mục đã khá rõ là chưa/không nên đổi thực hành · "
              "%s %d mục cân nhắc/không phân hạng." % (KHAC["ro"][0], tt["ro"], KHAC["ro_khong"][0], tt["ro_khong"],
                                                       KHAC["khac"][0], tt["khac"])])
    return L


def _chu_thich_cach_doc() -> list:
    return ["**Cách đọc.** Mỗi chủ đề là một VẤN ĐỀ lâm sàng (câu hỏi của dashboard); mỗi mục là một vấn đề con có PICO và nguồn. "
            "Phân loại đọc đúng các trường có cấu trúc:",
            "- %s **%s** — «Áp dụng ngay» + mức Cao/Trung bình." % KHAC["ro"],
            "- %s **%s** — «Chưa đủ thay đổi» + mức Cao/Trung bình: chứng cứ đủ chắc rằng chưa/không có lợi. Không phải khoảng trống."
            % KHAC["ro_khong"],
            "- %s **%s** — «Chưa đủ thay đổi» với mức Thấp/Rất thấp/không phân hạng, hoặc dashboard tự ghi chứng cứ chưa đủ."
            % LOAI["chua_du"][:2],
            "- %s **%s** — «Cân nhắc» với mức Thấp/Rất thấp, 95%% CI cắt qua mốc không khác biệt, hoặc dashboard tự ghi chứng cứ "
            "chưa đủ." % LOAI["bat_dinh"][:2],
            "- %s **%s** — «Áp dụng ngay» mà mức Thấp/Rất thấp (căn cứ chuẩn mực ghi kèm)." % LOAI["ap_dung_yeu"][:2],
            "- %s **%s** — theo sổ rút bài (bất đối xứng)." % LOAI["rut"][:2],
            "- %s **%s** — «Không phân hạng» là nguồn không cấp mức, KHÔNG có nghĩa là yếu." % KHAC["khac"],
            "- Lệch quyết định giữa các chủ đề cùng trích MỘT nguồn: xem [[Lệch giữa các chủ đề]]. Một guideline chứa nhiều khuyến "
            "cáo khác nhau, nên lệch theo nguồn tự nó KHÔNG phải khoảng trống.",
            "- Một khoảng trống = một vấn đề con (cùng nguồn, tiêu đề gần trùng); mục chép sang nhiều chủ đề được gộp.",
            ""]


def trang_tong_quan(chu_de: list, kts: list) -> list:
    """Thân trang «01 Chỉ mục/Bản đồ vấn đề và khoảng trống» (không gồm khung YAML)."""
    so_muc = sum(len(cd.muc) for cd in chu_de)
    L = ["# %s" % TEN_TRANG,
         "Từ các VẤN ĐỀ lâm sàng (câu hỏi của từng chủ đề) và TRÍCH DẪN của chúng: chỗ nào đã đủ rõ để áp dụng, chỗ nào còn chưa rõ, "
         "khoảng trống nào nên ưu tiên. Đo trên %d chủ đề hiện hành · %d mục chứng cứ. Sinh tự động, một chiều — chỉ trình bày lại "
         "dữ liệu dashboard đã qua cổng, không đổi quyết định hay mức chứng cứ. Khung đề xuất nghiên cứu và chứng cứ ứng viên: "
         "[[%s]]. %s." % (len(chu_de), so_muc, TEN_TRANG_DE_XUAT, CUNG_CO_KIEM_CHUNG), ""]
    L.extend(_chu_thich_cach_doc())
    L.extend(["## Toàn kho theo loại", ""] + _tom_tat_loai(kts, chu_de) + [""])
    L.extend(["## %d khoảng trống ưu tiên cao nhất" % min(TOP_TONG_QUAN, len(kts)), "",
              "Điểm = loại nặng nhất + số chủ đề cùng nêu + dashboard tự ghi thiếu chứng cứ + đề tài nghiên cứu trích + có ứng viên "
              "mới hơn − nguồn không phân hạng − căn cứ chuẩn mực − mục theo dõi (bảng điểm đầy đủ ở [[%s]])." % TEN_TRANG_DE_XUAT, "",
              "| Hạng (điểm) | Vấn đề con | Lý do khoảng trống | Tổng hợp chứng cứ | Quyết định · mức chứng cứ | Nguồn |",
              "|---|---|---|---|---|---|"])
    for g in kts[:TOP_TONG_QUAN]:
        m = g.chinh
        cds = sorted({x.slug for x in g.muc})
        L.append("| %d (%d) | %s | %s | %s | %s | %s |" % (
            g.hang, g.diem, _o(m.tieu_de), chu_loai(g.loai),
            _ds_lien_ket(cds[:3]) + (" +%d" % (len(cds) - 3) if len(cds) > 3 else ""),
            "%s · %s" % (DEC.get(m.dec, m.dec), GRADE.get(m.grade, m.grade)), _nguon_md(m)))
    L.append("")
    L.extend(["## Theo nhóm chủ đề", "",
              "Nhóm lấy từ [[Bản đồ tổng quan]] (chủ đề chung nguồn). Mỗi sơ đồ: nhóm → câu hỏi của TỪNG chủ đề → số mục theo trạng "
              "thái. Bấm tên chủ đề ở bảng dưới sơ đồ để mở bản đồ chi tiết (từng vấn đề con, PICO, mức, nguồn).", ""])
    theo_nhom: dict = {}
    for cd in chu_de:
        theo_nhom.setdefault(cd.nhom or "Chưa xếp nhóm", []).append(cd)
    for ten in sorted(theo_nhom, key=lambda t: (t.startswith(("Riêng", "Chưa")), t)):
        cds = sorted(theo_nhom[ten], key=lambda c: c.slug)
        tong = {k: 0 for k in TRANG_THAI_THU_TU}
        for cd in cds:
            for k, v in _dem_trang_thai(cd).items():
                tong[k] += v
        L.extend(["### %s · %d chủ đề" % (ten, len(cds)), "", _dong_dem(tong), "", so_do_nhom(ten, cds), "",
                  "| Tổng hợp chứng cứ | Đủ rõ để áp dụng | Rõ là chưa/không nên đổi | Chưa đủ để đổi | Còn bất định | "
                  "Áp dụng trên chứng cứ thấp | Nguồn rút/quan ngại |", "|---|---|---|---|---|---|---|"])
        for cd in cds:
            d = _dem_trang_thai(cd)
            L.append("| [[%s]] | %d | %d | %d | %d | %d | %d |" % (
                cd.slug, d["ro"], d["ro_khong"], d["chua_du"], d["bat_dinh"], d["ap_dung_yeu"], d["rut"]))
        L.append("")
    return L


def trang_de_xuat(chu_de: list, kts: list, ung_vien: dict | None, ten_de_tai=None) -> list:
    """Thân trang «01 Chỉ mục/Khoảng trống và đề xuất nghiên cứu». `ten_de_tai(ma)` → tên ghi chú đề tài hoặc None."""
    do_luc = str((ung_vien or {}).get("do_luc") or "") if isinstance(ung_vien, dict) else ""
    da_tim = sum(1 for g in kts if g.ung_vien is not None)
    co = sum(1 for g in kts if _co_ung_vien(g.ung_vien))
    L = ["# %s" % TEN_TRANG_DE_XUAT,
         "Khoảng trống chứng cứ của kho, xếp hạng bằng bảng điểm công khai; với các khoảng trống ưu tiên: phát biểu khoảng trống, "
         "PICO nguyên văn, KHUNG ĐỀ XUẤT NGHIÊN CỨU theo luật và CHỨNG CỨ ỨNG VIÊN có thể giải quyết cho thực hành. Bản đồ: "
         "[[%s]]. %s." % (TEN_TRANG, CUNG_CO_KIEM_CHUNG), "",
         "> [!warning] Đây là gợi ý để bác sĩ chọn, KHÔNG phải đề cương hay khuyến cáo",
         "> Khung đề xuất sinh theo luật cố định từ loại khoảng trống và thiết kế của nguồn; FINER khả thi/đạo đức là của PI; cỡ mẫu chỉ "
         "tính ở G3 với effect size có nguồn. Chứng cứ ứng viên là CANDIDATE chưa thẩm định — không vào dashboard, không đổi quyết "
         "định; muốn dùng cho bệnh nhân phải qua dây chuyền `cap-nhat-chung-cu-y-khoa` (cổng liêm chính, Cổng A/B nguyên vẹn).", ""]
    if not isinstance(ung_vien, dict):
        L.extend(["**Tìm chứng cứ ứng viên:** ⚪ chưa có lượt tìm — `python3 tools/tim_chung_cu_khoang_trong.py --ghi` (PubMed, miễn "
                  "phí, không khoá; ứng viên tra rút bài bằng công cụ chuỗi 3 tầng).", ""])
    else:
        L.extend(["**Tìm chứng cứ ứng viên:** lượt ngày %s — %d khoảng trống đã tìm, %d có ứng viên mới hơn. Tìm lại: "
                  "`python3 tools/tim_chung_cu_khoang_trong.py --ghi`." % (do_luc or "không rõ", da_tim, co), ""])
    L.extend(["## Bảng điểm ưu tiên", "",
              "| Thành phần | Điểm |", "|---|---|"]
             + ["| %s %s (điểm gốc) | %d |" % (LOAI[k][0], LOAI[k][1], LOAI[k][2]) for k in THU_TU_LOAI]
             + ["| Mỗi loại thêm | +%d |" % DIEM_THEM_LOAI, "| Có mục mức Rất thấp | +%d |" % DIEM_VLOW,
                "| Dashboard tự ghi chứng cứ chưa đủ | +%d |" % DIEM_TU_NEU_THIEU,
                "| Mỗi chủ đề khác cùng nêu vấn đề con (tối đa) | +1 (≤ +%d) |" % TRAN_DIEM_RONG,
                "| Đề tài nghiên cứu của bác sĩ trích nguồn | +%d |" % DIEM_DE_TAI,
                "| Đã thấy chứng cứ ứng viên mới hơn | +%d |" % DIEM_UNG_VIEN,
                "| Mọi mục từ nguồn không phân hạng | −%d |" % TRU_KHONG_PHAN_HANG,
                "| Áp dụng có căn cứ chuẩn mực | −%d |" % TRU_CHUAN_MUC,
                "| Mục theo dõi (dự thảo / cơ quan quản lý) | −%d |" % TRU_THEO_DOI, ""])
    L.append("## %d khoảng trống ưu tiên — khung đề xuất và chứng cứ ứng viên" % min(TOP_DE_XUAT, len(kts)))
    L.append("")
    for g in kts[:TOP_DE_XUAT]:
        m = g.chinh
        cds = sorted({x.slug for x in g.muc})
        L.append("### %d. %s" % (g.hang, _o(m.tieu_de, 140)))
        L.append("")
        L.append("- **Điểm %d** — %s" % (g.diem, "; ".join(g.giai_thich)))
        L.append("- **Loại:** %s · phân loại G0: %s" % (" · ".join("%s %s" % LOAI[x][:2] for x in g.loai),
                                                        ", ".join("`%s`" % x for x in g.loai_kt) or "—"))
        L.append("- **Vấn đề (chủ đề):** %s" % "; ".join("[[%s]] (%s)" % (x.slug, x.ma or "mục %d" % x.idx) for x in g.muc[:6])
                 + (" … +%d" % (len(g.muc) - 6) if len(g.muc) > 6 else ""))
        L.append("- **Quyết định · mức · hiệu số:** %s · %s%s · nguồn %s%s" % (
            DEC.get(m.dec, m.dec), GRADE.get(m.grade, m.grade), (" · %s" % _o(m.hieu_so, 80)) if m.hieu_so else "", _nguon_md(m),
            (" (%s)" % _o(m.nam, 12)) if m.nam else ""))
        pb = phat_bieu(g)
        if pb:
            L.append("- **Phát biểu khoảng trống:** %s" % pb)
        if m.pico:
            L.append("- **PICO (nguyên văn dashboard):** %s" % " · ".join("**%s** %s" % (k, _o(v, 160)) for k, v in m.pico))
        L.append("- **Khung đề xuất nghiên cứu (gợi ý theo luật — PI chốt):**")
        L.extend("    - " + x for x in khung_de_xuat(g))
        L.append("- **Chứng cứ ứng viên có thể giải quyết** (CANDIDATE, chưa thẩm định):")
        L.extend("    - " + x for x in nhan_ung_vien(g.ung_vien, do_luc))
        L.append("    - Đưa vào thực hành: dây chuyền `cap-nhat-chung-cu-y-khoa` cho %s → bản nối tiếp qua cổng." % _ds_lien_ket(cds[:2]))
        if g.de_tai:
            ten = [ten_de_tai(x) if ten_de_tai else None for x in g.de_tai]
            L.append("- **Đề tài nghiên cứu trích nguồn này:** %s" % ", ".join(("[[%s]]" % t) if t else _o(x) for x, t in zip(g.de_tai, ten)))
        L.append("")
    L.extend(["## Toàn bộ khoảng trống (%d)%s" % (len(kts), (" — %d đầu" % TOP_BANG_DAY_DU) if len(kts) > TOP_BANG_DAY_DU else ""), "",
              "| Hạng (điểm) | Vấn đề con | Lý do khoảng trống | Tổng hợp chứng cứ | Quyết định · mức chứng cứ | Nguồn |",
              "|---|---|---|---|---|---|"])
    for g in kts[:TOP_BANG_DAY_DU]:
        m = g.chinh
        cds = sorted({x.slug for x in g.muc})
        L.append("| %d (%d) | %s | %s | %s | %s | %s |" % (
            g.hang, g.diem, _o(m.tieu_de), chu_loai(g.loai),
            _ds_lien_ket(cds[:2]) + (" +%d" % (len(cds) - 2) if len(cds) > 2 else ""),
            "%s · %s" % (DEC.get(m.dec, m.dec), GRADE.get(m.grade, m.grade)), _nguon_md(m)))
    if len(kts) > TOP_BANG_DAY_DU:
        L.extend(["", "*Còn %d khoảng trống điểm thấp hơn — xem mục «%s» trong từng ghi chú chủ đề.*" % (len(kts) - TOP_BANG_DAY_DU, TEN_MUC)])
    L.append("")
    return L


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
