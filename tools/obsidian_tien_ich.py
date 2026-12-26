#!/usr/bin/env python3
"""TIỆN ÍCH TRA CỨU của vault Obsidian: tên gọi khác của bệnh, đưa bản cũ xuống cuối, mẫu ghi chú của bác sĩ (23/12/2026).

Ba mục bác sĩ duyệt: «Thêm tên viết tắt, tiếng Anh và không dấu» · «Đưa bản cũ xuống cuối kết quả tìm kiếm, không xóa» · «Mẫu ghi chú ca
đã ẩn danh và thẻ ôn tập».

1. TÊN GỌI (`sync/ten-goi-van-de.json`): {mã hồ sơ bỏ ngày: [tên khác]}. Mỗi tên chỉ thuộc MỘT trang — hai trang cùng tên thì «Mở nhanh» không
   biết đưa trang nào lên đầu. KHÔNG lưu dạng không dấu: Obsidian tự bỏ dấu khi so (đo 23/12/2026 trên vault thật: gõ «rung nhi» và «rung nhĩ»
   ra cùng 69 kết quả), thêm vào chỉ làm danh sách gợi ý dài gấp đôi.
2. BẢN CŨ: Obsidian có sẵn danh sách tệp loại trừ (`userIgnoreFilters` trong `.obsidian/app.json`). Đọc mã ứng dụng 1.16.2: tệp trong danh sách
   bị trừ điểm và in mờ ở «Mở nhanh» và gợi ý liên kết; ở «Tìm kiếm» toàn vault, đồ thị và bảng Bases thì không hiện. Tệp vẫn nguyên trên đĩa,
   mọi liên kết tới nó vẫn mở được (trang vấn đề liệt kê «Các bản trước»). Hệ giữ đúng MỘT mục của mình, không đụng mục bác sĩ tự thêm; bác sĩ
   xoá mục đó thì các lượt sau KHÔNG thêm lại.
3. MẪU GHI CHÚ («05 Mẫu ghi chú»): bác sĩ chèn vào ghi chú của mình bằng plugin lõi «Mẫu». Hệ KHÔNG ghi vào «Ghi chú của tôi».
"""
from __future__ import annotations

import json
import re
import unicodedata

THU_MUC_MAU = "05 Mẫu ghi chú"
TEN_TEP_TEN_GOI = "ten-goi-van-de.json"
RE_NGAY_CUOI = re.compile(r"_?\d{8}$")


# ───────────────────────────── 1. tên gọi ─────────────────────────────
def khoa_ten(s: str) -> str:
    """Khoá so tên như Obsidian: bỏ dấu, không phân biệt hoa thường, gộp khoảng trắng."""
    t = unicodedata.normalize("NFD", str(s).casefold()).replace("đ", "d")
    return " ".join("".join(c for c in t if not unicodedata.combining(c)).split())


def doc_ten_goi(chu: str) -> dict:
    """{mã hồ sơ bỏ ngày: (tên, …)} từ nội dung tệp JSON; tệp hỏng hoặc sai khuôn ⇒ {} (mất tên phụ, lượt sinh vẫn chạy)."""
    try:
        d = json.loads(chu).get("ten_goi")
        return {str(k): tuple(x for x in v if isinstance(x, str) and x.strip()) for k, v in d.items() if isinstance(v, list)}
    except (ValueError, AttributeError):
        return {}


def doc_ten_trang(chu: str) -> dict:
    """{mã hồ sơ bỏ ngày: tên trang đặt sẵn} (26/12/2026). Tên máy cắt từ câu hỏi mở đầu bằng «Ở phòng khám ngoại trú, …» nên trang «Đo chức năng
    hô hấp» đứng cuối danh sách 240 trang, bác sĩ tưởng chưa có. Tệp hỏng ⇒ {} (trang lấy tên từ câu hỏi như cũ)."""
    try:
        d = json.loads(chu).get("ten_trang") or {}
        return {str(k): " ".join(v.split()) for k, v in d.items() if isinstance(v, str) and v.strip()}
    except (ValueError, AttributeError):
        return {}


def ten_goi_cua(slug: str, bang: dict) -> tuple:
    return tuple((bang or {}).get(RE_NGAY_CUOI.sub("", slug), ()))


def ten_trung(bang: dict) -> dict:
    """{tên đã chuẩn hoá: [mã hồ sơ…]} của các tên xuất hiện ở nhiều hơn một trang (hoặc hai lần trong một trang)."""
    dem: dict = {}
    for ma, ds in bang.items():
        for x in ds:
            dem.setdefault(khoa_ten(x), []).append(ma)
    return {k: v for k, v in dem.items() if len(v) > 1}


# ───────────────────────────── 2. bản cũ ─────────────────────────────
def _thoat_js(s: str) -> str:
    return re.sub(r"([\\^$.*+?()\[\]{}|/])", r"\\\1", s)


def dau_bo_loc(thu_muc: str) -> str:
    """Phần đầu nhận ra mục của HỆ trong danh sách loại trừ (mục bác sĩ tự thêm không bao giờ mở đầu như vậy)."""
    return "/^%s\\/(?:" % _thoat_js(thu_muc)


def bo_loc_ban_cu(thu_muc: str, slug_cu) -> str:
    """Một biểu thức chính quy duy nhất khớp ĐÚNG các ghi chú bản cũ; gom theo chủ đề cho gọn. Không có bản cũ ⇒ ""."""
    nhom: dict = {}
    for s in sorted(set(slug_cu)):
        m = re.fullmatch(r"(.*_)(\d{8})", s)
        nhom.setdefault(m[1] if m else s, []).append(m[2] if m else "")
    if not nhom:
        return ""
    ds = [_thoat_js(g) + ("" if ng == [""] else ng[0] if len(ng) == 1 else "(?:%s)" % "|".join(ng)) for g, ng in sorted(nhom.items())]
    return dau_bo_loc(thu_muc) + "|".join(ds) + ")\\.md$/"


def cap_nhat_loai_tru(cau_hinh, thu_muc: str, bo_loc: str, da_tung_them: bool):
    """(cấu hình mới | None nếu không cần ghi, có mục của hệ sau lượt này không). `cau_hinh` = nội dung `app.json` đã đọc.
    Hỏng khuôn ⇒ ValueError (nơi gọi báo ⚪, không sửa tệp)."""
    if not isinstance(cau_hinh, dict):
        raise ValueError("app.json không phải đối tượng")
    ds = cau_hinh.get("userIgnoreFilters")
    ds = [] if ds is None else ds
    if not isinstance(ds, list) or any(not isinstance(x, str) for x in ds):
        raise ValueError("userIgnoreFilters không phải danh sách chuỗi")
    dau = dau_bo_loc(thu_muc)
    cua_he = [x for x in ds if x.startswith(dau)]
    if not cua_he and da_tung_them:
        return None, False                                   # bác sĩ đã xoá mục này trong Cài đặt ⇒ tôn trọng
    moi = [x for x in ds if not x.startswith(dau)] + ([bo_loc] if bo_loc else [])
    if moi == ds:
        return None, bool(cua_he)
    ra = {k: v for k, v in cau_hinh.items() if k != "userIgnoreFilters"}
    if moi:
        ra["userIgnoreFilters"] = moi
    return ra, bool(bo_loc)


# ───────────────────────────── 3. mẫu ghi chú ─────────────────────────────
LUU_Y_AN_DANH = ("**Không ghi:** họ tên, ngày sinh, địa chỉ, số điện thoại, số hồ sơ, số thẻ bảo hiểm, ảnh nhận ra người bệnh. Tuổi ghi theo "
                 "khoảng mười năm; thời gian ghi tương đối, ví dụ «3 tháng trước».")

MAU_CA = """---
loai: "ca-an-danh"
van_de: ""
nhom_tuoi: ""
ngay_hen_xem_lai: ""
da_co_ket_cuc: false
tags: ["cua-toi/ca"]
---

# {{title}}

%s

## Người bệnh và lý do khám

- Nhóm tuổi, giới:
- Lý do khám, từ khi nào:
- Bệnh kèm:
- Thuốc đang dùng (ghi tên hoạt chất):
- Chức năng thận, gan (khi có liên quan):

## Dấu hiệu nguy hiểm đã kiểm

- Đã hỏi, đã khám:
- Có hay không, xử trí ngay thế nào:

## Câu hỏi cần trả lời

- Người bệnh (P):
- Can thiệp hoặc xét nghiệm định làm (I):
- So với (C):
- Kết cục người bệnh quan tâm (O):

## Chứng cứ đã dùng

Gõ hai dấu ngoặc vuông mở rồi tên bệnh hoặc PMID để nối tới thẻ khám, hồ sơ nguồn.

| Khuyến cáo hoặc nguồn | Người bệnh này giống nhóm nghiên cứu ở đâu | Khác ở đâu, ảnh hưởng gì |
|---|---|---|
|  |  |  |

## Quyết định và lý do

- Đã chọn:
- Vì sao:
- Người bệnh mong muốn gì:
- Phương án không chọn, vì sao:

## Theo dõi

- Theo dõi gì, khi nào xem lại:
- Dấu hiệu nào thì đổi hướng xử trí:

## Kết cục và bài học

- Kết cục (điền ở lần xem lại):
- Điều sẽ làm khác lần sau:
""" % LUU_Y_AN_DANH

MAU_ON = """---
loai: "the-on-tap"
van_de: ""
ngay_on: "{{date:YYYY-MM-DD}}"
so_lan_nho: 0
tags: ["cua-toi/on-tap"]
---

# {{title}}

## Câu hỏi

Một câu hỏi, một ý cần nhớ; viết theo tình huống khám, không hỏi định nghĩa.

## Trả lời

Tự trả lời trước khi đọc phần này.

- Ý chính:
- Con số hoặc ngưỡng cần nhớ (chép đúng từ nguồn):
- Không áp dụng khi:

## Nguồn

Gõ hai dấu ngoặc vuông mở rồi PMID hoặc tên bệnh để nối tới hồ sơ nguồn, thẻ khám.

## Hẹn ôn lại

Ôn xong thì sửa hai thuộc tính ở đầu ghi chú. Lịch giãn cách dưới đây là gợi ý, chỉnh theo trí nhớ của mình.

| Kết quả lần ôn này | Tăng «so_lan_nho» | Đặt «ngay_on» sau hôm nay |
|---|---|---|
| Quên hoặc nhớ sai | Về 0 | 1 ngày |
| Nhớ đúng lần 1 | 1 | 3 ngày |
| Nhớ đúng lần 2 | 2 | 1 tuần |
| Nhớ đúng lần 3 | 3 | 1 tháng |
| Nhớ đúng từ lần 4 | 4 trở lên | 3 tháng |
"""

MAU_HOI = """---
loai: "cau-hoi-lam-sang"
van_de: ""
ngay_hoi: "{{date:YYYY-MM-DD}}"
da_tra_loi: false
tags: ["cua-toi/cau-hoi"]
---

# {{title}}

%s

## Tình huống làm nảy ra câu hỏi

## Câu hỏi

- Người bệnh (P):
- Can thiệp hoặc xét nghiệm (I):
- So với (C):
- Kết cục (O):

## Câu trả lời

- Trả lời ngắn:
- Dựa vào nguồn nào (PMID hoặc thẻ khám):
- Chắc chắn đến đâu:
- Từ nay làm khác đi điều gì:

Trả lời xong thì đổi thuộc tính «da_tra_loi» thành đã chọn.
""" % LUU_Y_AN_DANH

# Dùng chung `loai` với «Câu hỏi lâm sàng» ⇒ điều còn chưa rõ hiện ngay ở bảng «Ôn tập và ca của tôi» có sẵn (23/12/2026).
MAU_BA_DONG = """---
loai: "cau-hoi-lam-sang"
van_de: ""
ngay_hoi: "{{date:YYYY-MM-DD}}"
da_tra_loi: false
tags: ["cua-toi/cau-hoi", "cua-toi/ba-dong"]
---

# {{title}}

%s

1. **Câu hỏi lúc khám:**
2. **Thẻ đã dùng:**
3. **Điều chưa rõ:**

Không còn gì chưa rõ thì đổi thuộc tính «da_tra_loi» thành đã chọn. Còn để trống thì ghi chú này hiện ở mục câu hỏi chưa trả lời của bảng
«Ôn tập và ca của tôi».
""" % LUU_Y_AN_DANH

HUONG_DAN = """# Mẫu ghi chú: cách dùng

Bốn mẫu dưới đây để bác sĩ tạo ghi chú riêng trong thư mục «Ghi chú của tôi». Hệ không đọc để đổi khuyến cáo và không ghi vào thư mục đó.

| Mẫu | Dùng khi |
|---|---|
| [[Ba dòng sau khám]] | Vừa khám xong, chỉ có một phút: câu hỏi, thẻ đã dùng, điều chưa rõ |
| [[Ca đã ẩn danh]] | Muốn giữ lại một ca đáng nhớ: đã quyết định gì, dựa vào chứng cứ nào, kết cục ra sao |
| [[Thẻ ôn tập]] | Muốn nhớ lâu một ngưỡng, một chống chỉ định, một cách xử trí |
| [[Câu hỏi lâm sàng]] | Đang khám thì nảy ra câu hỏi chưa kịp tra; ghi lại để tra sau |

**Cách tạo:** tạo ghi chú mới trong «Ghi chú của tôi» → mở bảng lệnh (⌘P, Windows: Ctrl+P) → gõ «mẫu» hoặc «template» → chọn mẫu.

**Xem lại:** bảng [[Ôn tập và ca của tôi.base|Ôn tập và ca của tôi]] cho biết thẻ nào đến hạn ôn hôm nay, ca nào cần xem lại kết cục, câu hỏi nào chưa trả lời.

%s

*Mẫu chỉ là khung để ghi; nội dung y khoa trong ghi chú riêng vẫn phải đối chiếu với nguồn. Cần bác sĩ kiểm chứng.*
""" % LUU_Y_AN_DANH


def tep_mau(khung_yaml) -> dict:
    """{đường dẫn: văn bản} của thư mục mẫu. Các mẫu KHÔNG mang dấu «ghi chú do hệ sinh»: chèn mẫu là chép cả thuộc tính sang ghi chú của
    bác sĩ, dấu đó sẽ làm ghi chú riêng bị hiểu là của hệ và bị ẩn khung thuộc tính."""
    ra = {"%s/%s.md" % (THU_MUC_MAU, t): x for t, x in (("Ca đã ẩn danh", MAU_CA), ("Thẻ ôn tập", MAU_ON), ("Câu hỏi lâm sàng", MAU_HOI),
                                                         ("Ba dòng sau khám", MAU_BA_DONG))}
    ra["%s/00 Cách dùng mẫu.md" % THU_MUC_MAU] = khung_yaml({"ebm_sinh_tu_dong": True, "loai": "huong-dan", "tags": ["ebm/chi-muc"]}) + "\n\n" + HUONG_DAN
    return ra
