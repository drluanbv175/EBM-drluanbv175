#!/usr/bin/env python3
"""Khung nhìn Bases cho vault Obsidian — bảng SỐNG, sắp xếp/lọc được, KHÔNG cần plugin (Bases là plugin LÕI của Obsidian).

Vì sao có (02/12/2026, bác sĩ: «tiếp tục nâng cấp và hoàn thiện»): các trang chỉ mục (`Độ tươi`, `Lệch giữa các chủ đề`…) là bảng
TĨNH Markdown — tính một lần lúc sinh, không bấm cột để sắp xếp được, và tuổi của chủ đề đứng yên ở ngày sinh. Bases đọc thẳng
các thuộc tính (frontmatter) mà bộ sinh ĐÃ ghi sẵn (`cap_nhat`, `so_muc_apply`, `rut_bai_dau_hieu`, `lech_decision`…) nên không đổi
nội dung ghi chú nào, và tính TUỔI theo NGÀY HÔM NAY ngay khi mở — «chủ đề này đã bao lâu chưa cập nhật» luôn đúng dù bản sao
chưa được sinh lại.

Nguyên tắc (giữ nguyên các luật của vault):
- ĐỌC MỘT CHIỀU: tệp `.base` là khung nhìn, KHÔNG ghi gì vào ghi chú, không đổi `decision`/`gradeLevel`, không phán đúng/sai.
- Sinh TỰ ĐỘNG, tất định (không in giờ chạy), thuộc manifest như mọi tệp sinh tự động — bác sĩ bấm sắp xếp cột trong Obsidian thì
  Obsidian ghi lại tệp ⇒ lượt sinh sau coi là «sửa tay» (lưu `.bak` rồi ghi lại bản chuẩn). Muốn giữ khung nhìn riêng: nhân bản
  tệp `.base` sang `Ghi chú của tôi/` (hệ không bao giờ ghi vào đó).
- Chỉ dùng cú pháp có trong tài liệu chính thức (help.obsidian.md → Bases syntax): `filters` · `formulas` · `properties` · `views`,
  hàm `file.inFolder()` · `today()` · `date()` · `if()`. Công cụ KHÔNG nhập thư viện YAML — khối YAML do bộ phát nhỏ ở đây viết
  (CI chỉ có pytest) và được test khoá nguyên văn.
- Đo bằng Obsidian THẬT (ảnh/cây AX), không chỉ test chuỗi: 02/12/2026 đã mở từng khung nhìn ở Obsidian 1.15.1.

Hàm chính: `dung_khung_nhin(thu_muc) -> {đường dẫn tương đối: văn bản .base}` (thuần, tất định).
"""
from __future__ import annotations

import json
import re

TEN_BANG_CHU_DE = "Bảng canh chủ đề.base"
TEN_BANG_NGUON = "Bảng canh nguồn.base"
TEN_BANG_DE_TAI = "Bảng canh đề tài.base"
TEN_BANG_VAN_DE = "Bảng tra vấn đề.base"
TEN_BANG_CUA_TOI = "Ôn tập và ca của tôi.base"

THANG_TRE = 12                                # chủ đề quá 12 tháng chưa cập nhật = «cũ» (cùng ngưỡng 🟡 của trang «Độ tươi»)
NGAY_TRONG_THANG = 30.44                      # 365,25 / 12 — đổi ngày → tháng; làm tròn XUỐNG (đủ tháng mới tính)


# ───────────────────────────── bộ phát YAML tối giản ─────────────────────────────
# Chuỗi trùng từ khoá YAML phải được đặt trong nháy (nếu không YAML đọc thành bool/null).
_TU_KHOA_YAML = {"true", "false", "null", "yes", "no", "on", "off", "y", "n", "~"}


def _khoa(k: str) -> str:
    return k if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", k) else json.dumps(k, ensure_ascii=False)


def _vo_huong(v) -> str:
    """Giá trị vô hướng. Chuỗi có nháy kép (biểu thức) ⇒ nháy đơn cho dễ đọc; còn lại nháy kép kiểu JSON (hợp lệ YAML)."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    s = str(v)
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", s) and s.lower() not in _TU_KHOA_YAML:
        return s                                          # định danh/kiểu (table, ASC, note.cap_nhat…): để trần cho dễ đọc
    if "'" not in s and '"' in s:
        return "'" + s + "'"
    return json.dumps(s, ensure_ascii=False)


def phat_yaml(obj, muc: int = 0) -> list[str]:
    """dict/list/vô hướng → các dòng YAML (thụt 2 dấu cách). Chỉ đủ cho khuôn `.base`; thứ tự khoá = thứ tự chèn."""
    le = "  " * muc
    ra: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)) and v:
                ra.append("%s%s:" % (le, _khoa(k)))
                ra.extend(phat_yaml(v, muc + 1))
            else:
                ra.append("%s%s: %s" % (le, _khoa(k), "{}" if isinstance(v, dict) else "[]" if isinstance(v, list) else _vo_huong(v)))
    elif isinstance(obj, list):
        for it in obj:
            if isinstance(it, (dict, list)) and it:
                con = phat_yaml(it, muc + 1)
                ra.append(le + "- " + con[0][len(le) + 2:])          # dòng đầu của phần tử nằm ngay sau «- »
                ra.extend(con[1:])
            else:
                ra.append("%s- %s" % (le, "{}" if isinstance(it, dict) else "[]" if isinstance(it, list) else _vo_huong(it)))
    else:
        ra.append(le + _vo_huong(obj))
    return ra


def _tep(noi_dung: dict) -> str:
    return "\n".join(phat_yaml(noi_dung)) + "\n"


# ───────────────────────────── ba khung nhìn ─────────────────────────────
def _bang(ten: str, cot: list[str], sap: str | None = None, huong: str = "ASC", loc=None, nhom: str | None = None,
          gioi_han: int | None = None) -> dict:
    v: dict = {"type": "table", "name": ten}
    if gioi_han:
        v["limit"] = gioi_han
    if loc:
        v["filters"] = loc
    if nhom:
        v["groupBy"] = {"property": nhom, "direction": "ASC"}
    v["order"] = cot
    if sap:
        v["sort"] = [{"property": sap, "direction": huong}]
    return v


def bang_canh_chu_de(thu_muc_chu_de: str, co_nhom: bool = True) -> str:
    """Chủ đề (BẢN HIỆN HÀNH) — độ tươi sống, mục «Áp dụng ngay», dấu hiệu rút bài, chưa kiểm rút bài, theo chuyên khoa;
    `co_nhom`: có khung nhìn «Theo nhóm chứng cứ» (chỉ khi bản đồ tổng quan được dựng — thuộc tính `nhom_chu_de` mới có)."""
    # Cột QUAN TRỌNG đứng trước (cửa sổ hẹp chỉ thấy vài cột đầu): tên · ngày · tuổi hôm nay · ba chỉ báo an toàn · phần mô tả
    cot = ["file.name", "note.cap_nhat_ngay", "formula.tuoi_thang", "note.so_muc_apply", "note.rut_bai_dau_hieu",
           "note.chua_kiem_rut_bai", "note.chuyen_khoa", "note.so_muc"]
    thuoc_tinh = {
        "file.name": {"displayName": "Chủ đề"},
        "note.cap_nhat_ngay": {"displayName": "Cập nhật"},
        "formula.tuoi_thang": {"displayName": "Tuổi hôm nay (tháng)"},
        "note.so_muc_apply": {"displayName": "Mục «Áp dụng ngay»"},
        "note.rut_bai_dau_hieu": {"displayName": "Mục đã rút/quan ngại"},
        "note.chua_kiem_rut_bai": {"displayName": "Mục CHƯA kiểm rút bài"},
        "note.chuyen_khoa": {"displayName": "Chuyên khoa"},
        "note.so_muc": {"displayName": "Số mục"},
    }
    khung = [
        _bang("Cũ nhất trước", cot, "note.cap_nhat_ngay"),
        _bang("Quá %d tháng chưa cập nhật" % THANG_TRE, cot, "note.cap_nhat_ngay", loc="formula.tuoi_thang >= %d" % THANG_TRE),
        _bang("Có mục «Áp dụng ngay»", cot, "note.so_muc_apply", "DESC", loc="so_muc_apply > 0"),
        _bang("Có mục đã rút/quan ngại", cot, "note.rut_bai_dau_hieu", "DESC", loc="rut_bai_dau_hieu > 0"),
        _bang("Còn mục chưa kiểm rút bài", cot, "note.chua_kiem_rut_bai", "DESC", loc="chua_kiem_rut_bai > 0"),
        _bang("Theo chuyên khoa", cot, "note.cap_nhat_ngay", nhom="note.chuyen_khoa"),
    ]
    if co_nhom:
        # Nhóm chung nguồn của «Bản đồ tổng quan» (02/12/2026): thuộc tính `nhom_chu_de` do bộ sinh ghi; nhóm do DỮ LIỆU quyết định,
        # không phải chuyên khoa (trường `chuyen_khoa` của dashboard phần lớn ghi «Cập nhật chứng cứ» nên nhóm theo nó ít giúp).
        thuoc_tinh["note.nhom_chu_de"] = {"displayName": "Nhóm chứng cứ"}
        khung.append(_bang("Theo nhóm chứng cứ (chung nguồn)", ["file.name", "note.nhom_chu_de"] + cot[1:], "note.cap_nhat_ngay",
                           nhom="note.nhom_chu_de"))
    return _tep({
        "filters": {"and": ['file.inFolder("%s")' % thu_muc_chu_de, "ban_hien_hanh == true"]},
        "formulas": {
            # tuổi theo NGÀY HÔM NAY lúc mở. Dùng `cap_nhat_ngay` (ISO, bộ sinh đã chuẩn hoá từ `meta.updated` — dashboard có khi ghi
            # «08 tháng 6 năm 2026»); không có ngày ⇒ để TRỐNG (không đoán «mới» hay «cũ»)
            "tuoi_thang": "if(cap_nhat_ngay, ((today() - date(cap_nhat_ngay)).days / %s).floor())" % NGAY_TRONG_THANG,
        },
        "properties": thuoc_tinh,
        "views": khung,
    })


# Trạng thái `dong_bo_endnote` CẦN XỬ LÝ (trùng `obsidian_dong_bo.CAN_XU_LY` trừ «thieu_obsidian» — hồ sơ đang mở thì đã có ở vault).
# «khong_do_duoc»/«chua_do» KHÔNG vào khung nhìn này: không đo được ≠ chưa đồng bộ (không báo đỏ giả); trang «Đồng bộ ba nơi» nói rõ.
DONG_BO_CAN_XU_LY = ("rut_bai_con_apply", "thieu_endnote", "chi_trong_thung_rac", "thieu_toan_van", "thieu_sao")


def bang_canh_nguon(thu_muc_bang_chung: str, co_dong_bo: bool = False) -> str:
    """Hồ sơ nguồn (PMID/DOI) — lệch quyết định/mức chứng cứ giữa các chủ đề, đã rút/quan ngại, được nhiều chủ đề cùng trích; nguồn
    đỡ mục «Áp dụng» theo tình trạng bản tóm tắt chứng cứ tiếng Việt (02/12/2026: «co» · «chua-co» · «khong-do-duoc»).
    `co_dong_bo`: thêm cột + khung nhìn «Áp dụng — chưa đồng bộ EndNote» (thuộc tính `dong_bo_endnote`, chỉ khi lớp đồng bộ ba nơi bật)."""
    cot = ["file.name", "note.tac_gia_nam", "note.ten_goc", "note.so_chu_de_hien_hanh", "note.so_ban", "note.lech_decision", "note.lech_hang",
           "note.rut_bai", "note.tom_tat_tieng_viet"] + (["note.dong_bo_endnote"] if co_dong_bo else [])
    thuoc_tinh = {
        "file.name": {"displayName": "Nguồn"},
        "note.tac_gia_nam": {"displayName": "Tác giả, năm"},
        "note.ten_goc": {"displayName": "Tên bài"},
        "note.tap_chi": {"displayName": "Tạp chí"},
        "note.co_ap_dung": {"displayName": "Đang «Áp dụng ngay»"},
        "note.so_chu_de_hien_hanh": {"displayName": "Số chủ đề hiện hành trích"},
        "note.so_ban": {"displayName": "Số bản dashboard"},
        "note.lech_decision": {"displayName": "Lệch quyết định"},
        "note.lech_hang": {"displayName": "Lệch mức chứng cứ"},
        "note.rut_bai": {"displayName": "Tình trạng rút bài"},
        "note.tom_tat_tieng_viet": {"displayName": "Tóm tắt tiếng Việt"},
    }
    if co_dong_bo:
        thuoc_tinh["note.dong_bo_endnote"] = {"displayName": "Đồng bộ EndNote"}
    # cột của khung nhìn này: trạng thái đồng bộ ngay sau tên (cửa sổ hẹp chỉ thấy vài cột đầu)
    cot_dong_bo = ["file.name", "note.tac_gia_nam", "note.dong_bo_endnote", "note.tom_tat_tieng_viet", "note.so_chu_de_hien_hanh", "note.rut_bai"]
    them = ([_bang("Áp dụng — chưa đồng bộ EndNote", cot_dong_bo, "note.dong_bo_endnote",
                   loc={"or": ['dong_bo_endnote == "%s"' % t for t in DONG_BO_CAN_XU_LY]})] if co_dong_bo else [])
    # Hai khung nhìn của lớp nguồn (22/12/2026): đủ mọi quyết định; trang «Nguồn cần đọc lại» chỉ nêu mục đang «Áp dụng ngay» ở phần đính chính
    cot_doc_lai = ["file.name", "note.tac_gia_nam", "note.ten_goc", "note.tap_chi", "note.co_ap_dung", "note.so_chu_de_hien_hanh", "note.rut_bai"]
    them += [_bang("Có bản mới hơn", cot_doc_lai, "note.co_ap_dung", "DESC", loc={"and": ["co_ban_moi == true", "con_dung == true"]}),
             _bang("Có đính chính", cot_doc_lai, "note.co_ap_dung", "DESC", loc={"and": ["co_dinh_chinh == true", "con_dung == true"]})]
    return _tep({
        "filters": {"and": ['file.inFolder("%s")' % thu_muc_bang_chung]},
        "properties": thuoc_tinh,
        "views": them + [
            _bang("Lệch quyết định", cot, "note.so_chu_de_hien_hanh", "DESC", loc="lech_decision == true"),
            _bang("Lệch mức chứng cứ", cot, "note.so_chu_de_hien_hanh", "DESC", loc="lech_hang == true"),
            _bang("Đã rút / quan ngại", cot, "file.name", loc={"or": ['rut_bai == "da-rut"', 'rut_bai == "quan-ngai"']}),
            _bang("Nhiều chủ đề cùng trích", cot, "note.so_chu_de_hien_hanh", "DESC", loc="so_chu_de_hien_hanh >= 2"),
            _bang("Áp dụng — có tóm tắt tiếng Việt", cot, "note.so_chu_de_hien_hanh", "DESC",
                  loc={"and": ["co_ap_dung == true", 'tom_tat_tieng_viet == "co"']}),
            _bang("Áp dụng — CHƯA có tóm tắt tiếng Việt", cot, "file.name",
                  loc={"and": ["co_ap_dung == true", 'tom_tat_tieng_viet == "chua-co"']}),
        ],
    })


def bang_tra_van_de(thu_muc_van_de: str) -> str:
    """Hồ sơ vấn đề (176 trang ở «00 Vấn đề lâm sàng») thành bảng lọc được: theo chuyên khoa, có khuyến cáo áp dụng ngay, có nguồn đã ra bản
    mới, còn câu hỏi mở. Trước 22/12/2026 cả ba bảng đều đứng trên thư mục khác nên trang bác sĩ mở hằng ngày không tra được bằng bảng."""
    cot = ["file.name", "note.chuyen_khoa", "note.so_ap_dung", "note.so_can_nhac", "note.so_chua", "note.so_nguon_co_ban_moi", "note.so_cau_hoi_mo",
           "note.cap_nhat"]
    return _tep({
        "filters": {"and": ['file.inFolder("%s")' % thu_muc_van_de, 'loai == "ho-so-van-de"']},
        "properties": {
            "file.name": {"displayName": "Vấn đề lâm sàng"},
            "note.chuyen_khoa": {"displayName": "Chuyên khoa"},
            "note.so_ap_dung": {"displayName": "Áp dụng ngay"},
            "note.so_can_nhac": {"displayName": "Cân nhắc chọn lọc"},
            "note.so_chua": {"displayName": "Chưa đủ thay đổi"},
            "note.so_nguon_co_ban_moi": {"displayName": "Khuyến cáo có nguồn đã ra bản mới"},
            "note.so_cau_hoi_mo": {"displayName": "Câu hỏi chưa chắc"},
            "note.cap_nhat": {"displayName": "Cập nhật"},
        },
        "views": [
            _bang("Theo chuyên khoa", cot, "file.name", nhom="note.chuyen_khoa"),
            _bang("Có khuyến cáo áp dụng ngay", cot, "note.so_ap_dung", "DESC", loc="so_ap_dung > 0"),
            _bang("Có nguồn đã ra bản mới", cot, "note.so_nguon_co_ban_moi", "DESC", loc="so_nguon_co_ban_moi > 0"),
            _bang("Còn chỗ chưa chắc", cot, "note.so_cau_hoi_mo", "DESC", loc="so_cau_hoi_mo > 0"),
        ],
    })


def bang_cua_toi(thu_muc_cua_toi: str) -> str:
    """Ghi chú bác sĩ tạo từ ba mẫu («05 Mẫu ghi chú»): thẻ nào đến hạn ôn hôm nay, ca nào chưa ghi kết cục, câu hỏi nào chưa trả lời. Chỉ
    ĐỌC thuộc tính của ghi chú trong thư mục riêng của bác sĩ; hệ không ghi vào đó. Thẻ chưa có ngày ôn ⇒ vẫn hiện ở «Mọi thẻ ôn tập»."""
    cot_on = ["file.name", "note.van_de", "note.ngay_on", "note.so_lan_nho"]
    cot_ca = ["file.name", "note.van_de", "note.nhom_tuoi", "note.ngay_hen_xem_lai", "note.da_co_ket_cuc"]
    return _tep({
        "filters": {"and": ['file.inFolder("%s")' % thu_muc_cua_toi]},
        "properties": {
            "file.name": {"displayName": "Ghi chú"},
            "note.van_de": {"displayName": "Vấn đề"},
            "note.ngay_on": {"displayName": "Ngày ôn"},
            "note.so_lan_nho": {"displayName": "Số lần nhớ đúng liên tiếp"},
            "note.nhom_tuoi": {"displayName": "Nhóm tuổi"},
            "note.ngay_hen_xem_lai": {"displayName": "Hẹn xem lại"},
            "note.da_co_ket_cuc": {"displayName": "Đã có kết cục"},
            "note.ngay_hoi": {"displayName": "Ngày hỏi"},
            "note.da_tra_loi": {"displayName": "Đã trả lời"},
        },
        "views": [
            _bang("Thẻ đến hạn ôn", cot_on, "note.ngay_on", loc={"and": ['loai == "the-on-tap"', "date(ngay_on) <= today()"]}),
            _bang("Mọi thẻ ôn tập", cot_on, "note.ngay_on", loc='loai == "the-on-tap"'),
            _bang("Ca chưa ghi kết cục", cot_ca, "note.ngay_hen_xem_lai", loc={"and": ['loai == "ca-an-danh"', "da_co_ket_cuc != true"]}),
            _bang("Mọi ca", cot_ca, "file.name", loc='loai == "ca-an-danh"'),
            _bang("Câu hỏi chưa trả lời", ["file.name", "note.van_de", "note.ngay_hoi", "note.da_tra_loi"], "note.ngay_hoi",
                  loc={"and": ['loai == "cau-hoi-lam-sang"', "da_tra_loi != true"]}),
        ],
    })


def bang_canh_de_tai(thu_muc_nghien_cuu: str) -> str:
    """Đề tài nghiên cứu G0–G10 — cổng đang mở, độ cũ của LẦN ĐO (tính theo hôm nay), đề tài không đo được."""
    cot = ["file.name", "note.khau_dang_mo", "note.do_duoc", "note.do_ngay", "formula.do_cu_ngay", "note.so_tltk",
           "note.so_tltk_co_ho_so", "note.tltk_da_rut_hoac_quan_ngai"]
    return _tep({
        "filters": {"and": ['file.inFolder("%s")' % thu_muc_nghien_cuu, 'loai == "de-tai-nghien-cuu"']},
        "formulas": {
            # độ cũ của ảnh chụp tình trạng (ghi chú đề tài chỉ là bản chụp lúc `do_ngay`); thiếu `do_ngay` ⇒ trống
            "do_cu_ngay": "if(do_ngay, (today() - date(do_ngay)).days)",
        },
        "properties": {
            "file.name": {"displayName": "Đề tài"},
            "note.khau_dang_mo": {"displayName": "Cổng đang mở"},
            "note.do_duoc": {"displayName": "Đo được"},
            "note.do_ngay": {"displayName": "Đo ngày"},
            "formula.do_cu_ngay": {"displayName": "Lần đo cách hôm nay (ngày)"},
            "note.so_tltk": {"displayName": "Số TLTK"},
            "note.so_tltk_co_ho_so": {"displayName": "TLTK có hồ sơ nguồn"},
            "note.tltk_da_rut_hoac_quan_ngai": {"displayName": "TLTK đã rút/quan ngại"},
        },
        "views": [
            _bang("Cổng đang mở", cot, "note.khau_dang_mo"),
            _bang("Lần đo cũ nhất trước", cot, "note.do_ngay"),
            _bang("Không đo được", cot, "file.name", loc="do_duoc == false"),
        ],
    })


def dung_khung_nhin(thu_muc_chi_muc: str, thu_muc_chu_de: str, thu_muc_bang_chung: str,
                    thu_muc_nghien_cuu: str | None, co_nhom: bool = True, co_dong_bo: bool = False,
                    thu_muc_van_de: str | None = None, thu_muc_cua_toi: str | None = None) -> dict[str, str]:
    """{đường dẫn tương đối: văn bản .base}. Khung nhìn đề tài chỉ có khi lớp «Nghiên cứu» được nạp (`thu_muc_nghien_cuu` ≠ None);
    khung nhìn «Theo nhóm chứng cứ» chỉ có khi bản đồ tổng quan được dựng (`co_nhom`); «Áp dụng — chưa đồng bộ EndNote» chỉ khi
    lớp đồng bộ ba nơi bật (`co_dong_bo`); «Bảng tra vấn đề» chỉ khi lớp hồ sơ vấn đề nạp được (`thu_muc_van_de`);
    «Ôn tập và ca của tôi» chỉ khi có thư mục mẫu ghi chú (`thu_muc_cua_toi`)."""
    ra = {
        "%s/%s" % (thu_muc_chi_muc, TEN_BANG_CHU_DE): bang_canh_chu_de(thu_muc_chu_de, co_nhom),
        "%s/%s" % (thu_muc_chi_muc, TEN_BANG_NGUON): bang_canh_nguon(thu_muc_bang_chung, co_dong_bo),
    }
    if thu_muc_van_de:
        ra["%s/%s" % (thu_muc_chi_muc, TEN_BANG_VAN_DE)] = bang_tra_van_de(thu_muc_van_de)
    if thu_muc_cua_toi:
        ra["%s/%s" % (thu_muc_chi_muc, TEN_BANG_CUA_TOI)] = bang_cua_toi(thu_muc_cua_toi)
    if thu_muc_nghien_cuu:
        ra["%s/%s" % (thu_muc_chi_muc, TEN_BANG_DE_TAI)] = bang_canh_de_tai(thu_muc_nghien_cuu)
    return ra
