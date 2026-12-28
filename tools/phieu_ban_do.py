#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""phieu_ban_do.py — phiếu bác sĩ điền ngay trên bản đồ 3D (bác sĩ 28/12/2026: «Tất cả phải chi tiết và thực hiện tác vụ tại bản đồ»).
Dùng bởi `ky_mot_lan.py` và `ban_do_3d_nghien_cuu.py`, không chạy riêng.

Hai việc trước đó phải trả lời cả chục hộp nối nhau trên màn hình: nhập quyết định của Hội đồng Đạo đức, và chốt câu hỏi cùng đề cương lõi của đề tài
mới. Nay bác sĩ điền một phiếu trên trang, đọc lại thong thả, rồi máy trả lời công cụ gốc bằng đúng các ô ấy.

Công cụ gốc vẫn hỏi đủ từng câu và vẫn là nơi duy nhất kiểm, ghi. Trang mạng không chứng minh được ai đã điền, nên:
  - lời đồng ý cuối (KY THAT, DONG-Y) LUÔN gõ ở hộp của hệ điều hành, và hộp ấy kê đủ những gì công cụ đã nhận;
  - câu không khớp ô nào, câu công cụ hỏi lại, mật khẩu khoá: hỏi ở hộp, không đoán và không lấy ô khác thế vào.

Một ô: `khoa` · `nhan` (chữ trên trang) · `kieu` chu/ngay/chon · `chon` [[giá trị của công cụ, chữ hiện ra]] · `khi` [ô khác, giá trị] thì ô này mới hiện ·
`tuy_chon` không bắt buộc · `ghi` điều đề xuất đang ghi · `den_nay` không ở tương lai · `tu_nay` không ở quá khứ · `khong_truoc` không trước ngày ở ô ấy · `hoi` đầu câu hỏi của công cụ
gốc, để biết ô nào trả lời câu nào."""
from __future__ import annotations

import re
import unicodedata
from datetime import date
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

TRAN_O = 200  # chữ của một ô: mã số, phiên bản, tên Hội đồng
TRAN_KE = 1100  # chữ của phần kê lại: hộp của máy chỉ hiện 1500 chữ cuối, dài hơn thì mất phần đầu mà người bấm không biết
SO_LAN_GO = 3
KY_THAT, DONG_Y = "KY THAT", "DONG-Y"
#: Câu xin lời đồng ý cuối của công cụ gốc → lời phải gõ, và câu mời trong hộp.
LOI_XIN = {KY_THAT: (re.compile(r"Gõ đúng chữ\s+KY THAT\b[^\n]*$"), "Đúng với văn bản của Hội đồng"),
           DONG_Y: (re.compile(r"\bGõ\s+DONG-Y\s+để ghi\b[^\n]*$"), "Đã đọc phiếu và đồng ý chốt")}
#: Phần đứng sau câu hỏi: danh sách đánh số và dòng nhắc nhập. Nhóm 1 là danh sách, rỗng khi câu hỏi gõ chữ.
_DUOI = r"((?:\n[ \t]*\d+\) [^\n]*)*)(?:\n[ \t]*(?:Chọn số|gõ «dung» hoặc «sai»)[^\n]*)?$"
TRONG = "để trống"

CO_HAN, KHONG_HAN = "Có ngày hết hiệu lực", "Không ghi hạn (xác nhận)"
CO_ICF, MIEN_ICF = "Có phiên bản ICF được duyệt", "Được MIỄN ICF"
TUYEN_MOI = "PROSPECTIVE_NEW_PARTICIPANTS"
KHAC = "sai"  # câu trả lời làm phiếu chưa ghi được: đề xuất sai thực tế, hoặc văn bản của Hội đồng khác hồ sơ đang có
O_G2: Tuple[Dict[str, Any], ...] = (
    {"khoa": "nguoi_ky", "nhan": "Người ký quyết định", "goi_y": "Chức danh hoặc mã, không ghi họ tên. Ví dụ: Chủ tịch Hội đồng", "hoi": "Người ký"},
    {"khoa": "hoi_dong", "nhan": "Hội đồng Đạo đức", "goi_y": "Tên hoặc mã của Hội đồng", "hoi": "Tên/mã Hội đồng"},
    {"khoa": "so", "nhan": "Số quyết định", "hoi": "SỐ quyết định"},
    {"khoa": "ngay", "nhan": "Ngày phê duyệt", "kieu": "ngay", "den_nay": True, "hoi": "NGÀY phê duyệt"},
    {"khoa": "loai", "nhan": "Loại quyết định", "kieu": "chon", "hoi": "Loại quyết định",
     "chon": [["APPROVED", "Chấp thuận"], ["EXEMPT", "Miễn xét duyệt (EXEMPT)"], ["WAIVER", "Miễn trừ yêu cầu (WAIVER)"]]},
    {"khoa": "de_cuong", "nhan": "Phiên bản đề cương được duyệt", "goi_y": "Ví dụ: 1.1", "hoi": "Phiên bản đề cương"},
    {"khoa": "han", "nhan": "Hiệu lực của quyết định", "kieu": "chon", "hoi": "Hiệu lực quyết định",
     "chon": [[CO_HAN, "Có ngày hết hiệu lực"], [KHONG_HAN, "Văn bản không ghi hạn"]]},
    {"khoa": "den", "nhan": "Hiệu lực đến ngày", "kieu": "ngay", "tu_nay": True, "khi": ["han", CO_HAN], "hoi": "Hiệu lực đến"},
    {"khoa": "icf", "nhan": "Phiếu đồng thuận tham gia nghiên cứu", "kieu": "chon", "hoi": "Phiếu đồng thuận (ICF)",
     "chon": [[CO_ICF, "Hội đồng duyệt một phiên bản"], [MIEN_ICF, "Được miễn phiếu đồng thuận"]]},
    {"khoa": "icf_ban", "nhan": "Phiên bản phiếu đồng thuận", "goi_y": "Ví dụ: 1.0", "khi": ["icf", CO_ICF], "hoi": "Phiên bản ICF"},
    {"khoa": "tuyen", "nhan": "Người tham gia", "kieu": "chon", "hoi": "Kiểu tuyển mẫu",
     "chon": [[TUYEN_MOI, "Tuyển người tham gia mới"], ["RETROSPECTIVE_SECONDARY_DATA", "Dùng dữ liệu có sẵn"], ["NOT_APPLICABLE", "Không có người tham gia"]]},
    {"khoa": "noi_dk", "nhan": "Nơi đã đăng ký nghiên cứu", "goi_y": "Ví dụ: OSF Registries", "khi": ["tuyen", TUYEN_MOI], "hoi": "Registry đã đăng ký"},
    {"khoa": "ma_dk", "nhan": "Mã đăng ký", "khi": ["tuyen", TUYEN_MOI], "hoi": "Mã đăng ký"},
    {"khoa": "ngay_dk", "nhan": "Ngày đăng ký", "kieu": "ngay", "den_nay": True, "khi": ["tuyen", TUYEN_MOI], "hoi": "Ngày đăng ký"},
    {"khoa": "ngay_tim", "nhan": "Ngày bắt đầu tìm y văn", "kieu": "ngay", "den_nay": True, "khong_truoc": "ngay_dk", "hoi": "SR/MA"},  # chỉ tổng quan hệ thống
    {"khoa": "pham_vi", "nhan": "Phạm vi phê duyệt", "goi_y": "Không bắt buộc", "tuy_chon": True, "hoi": "Phạm vi phê duyệt"},
)
TRANG_TRA = {"WHO ICTRP": "https://trialsearch.who.int/", "PROSPERO": "https://www.crd.york.ac.uk/prospero/", "COMET": "https://www.comet-initiative.org/Studies"}
#: Tra để biết điều gì, và tra ra khác thì làm gì: ô ngày đứng một mình không nói được.
_TRUNG = "Xem có đề tài trùng đang chạy không. Thấy trùng thì đừng ghi ngày: bấm «Giao việc», báo điều phối tổng."
NHAC_TRA = {"WHO ICTRP": _TRUNG, "PROSPERO": _TRUNG,
            "COMET": "Xem bệnh này đã có bộ kết cục cốt lõi chưa. Tra ra khác đề xuất thì đừng ghi ngày: bấm «Giao việc», báo điều phối tổng."}
TRAN_GHI = 600  # chữ của đề xuất chép dưới câu hỏi; dài hơn thì đọc ở phiếu


def o_g2(thiet_ke: str, ban: Optional[Mapping[str, str]] = None) -> List[Dict[str, Any]]:
    """Các ô của quyết định Hội đồng. Tổng quan hệ thống đăng ký đề cương chứ không đăng ký tuyển người, nên ba ô đăng ký luôn hiện; thử nghiệm ngẫu nhiên
    thì chỉ có tuyển người mới. Cùng luật với công cụ ký, để bác sĩ biết ngay lúc điền.
    `ban`: `de_cuong`, `icf_ban` → phiên bản hồ sơ đang ghi; có `icf` là hồ sơ đang đề nghị miễn phiếu đồng thuận. Công cụ ký so từng chữ («v1.0» không khớp
    «1.0»), nên đã biết hồ sơ ghi gì thì bác sĩ chọn chứ không gõ; văn bản ghi khác thì hồ sơ phải sửa trước."""
    co = {k: str(v).strip() for k, v in (ban or {}).items() if str(v or "").strip()}
    ra = [dict(o) for o in O_G2 if thiet_ke == "sr_ma" or o["khoa"] != "ngay_tim"]
    for o in ra:
        if o["khoa"] in co:
            v = co[o["khoa"]]
            o["chon"] = ([[MIEN_ICF, "Được miễn, đúng như hồ sơ đề nghị"], [KHAC, "Không được miễn"]] if o["khoa"] == "icf"
                         else [[v, f"{v}, đúng bản trong hồ sơ nộp"], [KHAC, "Phiên bản khác"]])
            o.update(kieu="chon", khac="Văn bản của Hội đồng khác với hồ sơ đang có nên chưa ghi được. Giao điều phối tổng sửa hồ sơ cho khớp trước.")
            o.pop("goi_y", None)
        if thiet_ke == "sr_ma" and (o.get("khi") or [""])[0] == "tuyen":
            del o["khi"]
        if thiet_ke == "rct" and o["khoa"] == "tuyen":
            o["chon"] = o["chon"][:1]
    return ra


def chu_ghi(v: str) -> str:
    """Chữ của đề xuất viết để đọc ngay dưới câu hỏi: xuống dòng thật thay cho `<br>` của ô bảng, dài quá thì cắt ở chỗ hết từ."""
    v = re.sub(r"\s*<br\s*/?>\s*", "\n", v).strip()
    return v if len(v) <= TRAN_GHI else v[:TRAN_GHI].rsplit(None, 1)[0] + "…"


def o_chot(cau: Sequence[Tuple[str, str]], noi_tra: Sequence[str], ghi: Optional[Mapping[str, str]] = None) -> List[Dict[str, Any]]:
    """Các ô chốt đề tài mới: mỗi dữ kiện chỉ bác sĩ biết là một câu đúng hay sai, rồi ngày bác sĩ tự tra từng nơi đăng ký.
    `ghi`: câu hỏi (hoặc tên nơi tra) → điều đề xuất đang ghi, để bác sĩ thấy mình đang xác nhận đúng hay sai điều gì."""
    dang_ghi = {k: chu_ghi(v) for k, v in (ghi or {}).items() if v and chu_ghi(v)}
    return [*({"khoa": f"cau_{i}", "nhan": c, "ngan": muc, "kieu": "chon", "chon": [["dung", "Đúng"], [KHAC, "Sai"]], "hoi": f"{i}. [{muc}] {c}",
               **({"ghi": dang_ghi[c]} if c in dang_ghi else {})} for i, (muc, c) in enumerate(cau, 1)),
            *({"khoa": f"tra_{i}", "nhan": f"Ngày bác sĩ tự tra {t}", "kieu": "ngay", "den_nay": True, "trang": TRANG_TRA.get(t, ""), "goi_y": NHAC_TRA.get(t, ""),
               "hoi": f"Ngày bác sĩ tự tra {t}", **({"ghi": dang_ghi[t]} if t in dang_ghi else {})} for i, t in enumerate(noi_tra, 1))]


def can_phieu(goi: Optional[Mapping[str, Any]]) -> bool:
    """Gói này bác sĩ trả lời bằng phiếu, không phải bằng một lời đồng ý chung."""
    return bool(goi and (goi.get("nhap_g2") or any(isinstance(v, Mapping) and v.get("tu_hoi") for v in goi.get("viec") or [])))


# ── Đọc phiếu ────────────────────────────────────────────────────────────────────────────────────────────────────────
def dang_hien(o_hoi: Sequence[Mapping[str, Any]], dien: Mapping[str, Any]) -> List[Mapping[str, Any]]:
    """Các ô phải điền với những gì đã chọn: ô phụ chỉ hiện khi ô chính có đúng giá trị của nó."""
    return [o for o in o_hoi if not o.get("khi") or dien.get(o["khi"][0]) == o["khi"][1]]


def doc_o(o: Mapping[str, Any], v: str) -> str:
    """Giá trị của một ô viết cho người đọc."""
    if o.get("kieu") == "ngay":
        return "/".join(reversed(v.split("-")))
    return dict(map(tuple, o.get("chon") or [])).get(v, v)


def ten_ngan(o: Mapping[str, Any]) -> str:
    return str(o.get("ngan") or o["nhan"])


def loi_phieu(o_hoi: Sequence[Mapping[str, Any]], dien: Any, hom_nay: Optional[str] = None) -> str:
    """Chỗ đầu tiên chưa dùng được, bằng lời cho bác sĩ; rỗng là phiếu dùng được. Công cụ gốc vẫn kiểm lại mọi ô theo luật của nó."""
    if not isinstance(dien, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in dien.items()):
        return "Phiếu không đọc được. Tải lại trang rồi điền lại."
    hien, nay = dang_hien(o_hoi, dien), hom_nay or date.today().isoformat()
    if set(dien) - {o["khoa"] for o in hien}:
        return "Phiếu có ô không còn dùng. Tải lại trang rồi điền lại."
    nhan = {o["khoa"]: o["nhan"] for o in hien}
    for o in hien:
        v, ten = dien.get(o["khoa"], ""), f"«{o['nhan'] if len(o['nhan']) <= 90 else o['nhan'][:90].rsplit(' ', 1)[0] + '…'}»"
        if not v.strip():
            if o.get("tuy_chon"):
                continue
            return f"Chưa điền ô {ten}."
        if v != v.strip() or len(v) > TRAN_O or any(unicodedata.category(c).startswith("C") for c in v):
            return f"Ô {ten} dài quá {TRAN_O} chữ hoặc có ký tự lạ."
        if o.get("kieu") == "chon" and v not in [c[0] for c in o["chon"]]:
            return f"Ô {ten} chưa chọn đúng một mục trong danh sách."
        if o.get("kieu") == "ngay":
            try:
                if date.fromisoformat(v).isoformat() != v:
                    raise ValueError
            except ValueError:
                return f"Ô {ten} chưa phải một ngày hợp lệ."
            if o.get("den_nay") and v > nay:
                return f"Ô {ten} đang ở tương lai."
            if o.get("tu_nay") and v < nay:
                return f"Ô {ten} đã qua: quyết định hết hiệu lực thì chưa ghi được."
            if v < dien.get(o.get("khong_truoc", ""), ""):
                return f"Ô {ten} đứng trước ô «{nhan[o['khong_truoc']]}»."
        if v == KHAC and o.get("kieu") == "chon":
            return o.get("khac") or "Còn câu bác sĩ trả lời là sai nên chưa chốt được. Gửi lại để điều phối tổng soạn lại."
    if len(ke_lai({o["khoa"]: (ten_ngan(o), doc_o(o, dien[o["khoa"]])) for o in hien if dien.get(o["khoa"])}, [])) > TRAN_KE:
        return "Phiếu dài quá một hộp xác nhận. Viết gọn lại các ô chữ."
    return ""


def ke_lai(nhan: Mapping[str, Tuple[str, str]], thua: Sequence[str]) -> str:
    """Kê những gì công cụ đã nhận, mỗi ô một dòng, để người bấm hộp đọc lại. Ô đã điền mà công cụ không hỏi tới thì nói rõ, không im."""
    return "\n".join([*(f"{ten}: {chu}" for ten, chu in nhan.values()), *([f"Công cụ không dùng tới: {', '.join(thua)}"] if thua else [])])


# ── Trả lời công cụ gốc ──────────────────────────────────────────────────────────────────────────────────────────────
def dung_loi(chu: str, loi: str) -> bool:
    """Chữ gõ trong hộp có phải đúng lời ấy không. Bộ gõ tiếng Việt, chữ thường, dấu cách không làm lời đổi nghĩa: «Đồng ý» là DONG-Y, «Ký thật» là KY THAT."""
    def gon(s: str) -> str:
        s = unicodedata.normalize("NFD", s.strip().lower().replace("đ", "d"))
        return re.sub(r"[\s\-–—]", "", "".join(c for c in s if not unicodedata.combining(c)))
    return gon(chu) == gon(loi)


class TraLoi:
    """Người trả lời của `hop_hoi_may.chay_hoi_qua_hop`: câu nào có ô thì trả bằng ô, mỗi ô một lần; còn lại hỏi người ở hộp."""

    def __init__(self, o_hoi: Sequence[Mapping[str, Any]], dien: Mapping[str, str], hoi: Callable[[str, bool], Optional[str]],
                 bao: Callable[..., None], ten: str, muc: Mapping[str, Any]) -> None:
        self.o_hoi, self.dien, self.hoi, self.bao, self.ten, self.muc = o_hoi, dien, hoi, bao, ten, dict(muc)
        self.nhan: Dict[str, Tuple[str, str]] = {}  # ô → (tên ô, chữ công cụ đã nhận), theo thứ tự công cụ hỏi
        self.thoi = False  # người đã đóng hộp hoặc gõ không đúng: chưa ghi, không phải công cụ từ chối
        self._vua = ""

    def __call__(self, cau: str, che: bool) -> Optional[str]:
        # cửa sổ lệnh nhắc lại chữ vừa đưa vào ở đầu câu sau: bỏ đi, kẻo chữ của bác sĩ bị đọc như câu hỏi
        chu = (cau[len(self._vua):] if cau.startswith(self._vua) else cau).strip()
        tra = self._nguoi(chu, True) if che else self._dap(chu)
        self._vua = "" if che else tra or ""
        return tra

    def _nguoi(self, chu: str, che: bool) -> Optional[str]:
        tl = self.hoi(chu, che)
        self.thoi = self.thoi or tl is None
        return tl

    def _dap(self, chu: str) -> Optional[str]:
        for loi, (mau, moi) in LOI_XIN.items():
            if mau.search(chu):
                return self._xin(loi, moi)
        # hai ô cùng khớp phần đầu câu thì lấy ô khớp dài hơn: «Ngày đăng ký» không trả lời thay cho «Ngày đăng ký lại»
        o = max((o for o in self.o_hoi if re.search(rf"(?:^|\n)[ \t]*{re.escape(o['hoi'])}[^\n]*{_DUOI}", chu)), key=lambda o: len(o["hoi"]), default=None)
        khoa, ten = (o["khoa"], ten_ngan(o)) if o else (f"hop_{len(self.nhan)}", _ten_cau(chu))
        tra = self._tu_o(o, chu) if o and khoa not in self.nhan else None
        if tra is not None:
            self.nhan[khoa] = (ten, doc_o(o, self.dien[khoa]) if tra else TRONG)
            return tra
        tra = self._nguoi(chu, False)
        if tra is not None:
            self.nhan[khoa] = (ten, _chu_chon(chu, tra))
        return tra

    def _tu_o(self, o: Mapping[str, Any], chu: str) -> Optional[str]:
        """Chữ đưa vào công cụ cho ô này; None khi ô bắt buộc mà trống, hoặc danh sách của công cụ không có giá trị ấy."""
        v, ds = self.dien.get(o["khoa"], ""), _danh_sach(chu)
        if not v:
            return "" if o.get("tuy_chon") else None
        so = re.search(rf"\n[ \t]*(\d+)\) {re.escape(v)}[ \t]*(?:\n|$)", ds)
        return v if not ds else so[1] if so else None

    def _xin(self, loi: str, moi: str) -> Optional[str]:
        """Hộp cuối của máy: kê đủ những gì công cụ đã nhận rồi mới xin lời đồng ý. Không có lời đồng ý thì công cụ nhận hết đường nhập, tức là huỷ."""
        thua = [ten_ngan(o) for o in self.o_hoi if self.dien.get(o["khoa"]) and o["khoa"] not in self.nhan]
        cau = f"{self.muc['ten']}\nĐề tài «{self.ten}»\n\n{ke_lai(self.nhan, thua)}\n\n{moi} thì gõ {loi} vào ô dưới."
        self.bao("hoi")
        for lan in range(SO_LAN_GO):
            tl = self._nguoi(cau if not lan else f"Chữ vừa gõ chưa phải {loi}.\n\n{cau}", False)
            if tl is None:
                return None
            if dung_loi(tl, loi):
                self.bao("ghi", **self.muc)
                return loi
        self.thoi = True
        return None


def _danh_sach(chu: str) -> str:
    m = re.search(_DUOI, chu)
    return m[1] if m else ""


def _ten_cau(chu: str) -> str:
    """Tên của một câu không có ô nào: dòng hỏi, bỏ danh sách và dòng nhắc nhập đứng sau."""
    return ["Câu hỏi thêm", *re.sub(_DUOI, "", chu).strip().splitlines()][-1].strip().rstrip(": ")


def _chu_chon(chu: str, go: str) -> str:
    """Người gõ số thứ tự thì kê lại bằng chữ của mục ấy."""
    m = re.search(rf"\n[ \t]*{re.escape(go.strip())}\) ([^\n]*)", _danh_sach(chu))
    return m[1].strip() if m else go.strip() or TRONG
