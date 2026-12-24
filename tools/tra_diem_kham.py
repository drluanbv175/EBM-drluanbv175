#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRA CỨU TẠI ĐIỂM KHÁM — Clinical Quick View (PHA 5 LÔ 2, 15/08/2026).

Khác hẳn dashboard đọc-lúc-rảnh: giữa hai bệnh nhân chỉ có vài giây. Luật cứng:

  • CHỈ thẻ ĐÃ DUYỆT (N4): decision do bác sĩ chốt trong dashboard đã xác minh
    (`from_doctor_master`/`from_dashboard_master`). Ứng viên CANDIDATE (hàng quét
    tuần, `from_engine`) TUYỆT ĐỐI không hiện lúc đang khám.
  • KHÔNG có thẻ ⇒ nói thẳng «CHƯA ĐƯỢC GIÁM SÁT» + chỉ nguồn tra tay. CẤM sinh
    câu trả lời từ trí nhớ mô hình (mục 10) — câu hỏi được GHI LẠI làm tín hiệu
    bổ sung watchlist (LÔ 5, `state/cau-hoi-chua-giam-sat.jsonl`).
  • Thẻ có bản tổng hợp MỚI HƠN chưa rà (danh sách quét quý) → hiện kèm cờ 🟠
    «có bản mới hơn chưa rà» — đọc xong phải biết mình đang đứng trên nền nào.
  • Ngoại tuyến 100%% — mất mạng phòng khám không làm mất tra cứu.
  • Sổ CHẬM HƠN dashboard (22/12/2026, BH194): thẻ thuộc lát cắt đã có bản mới hơn mà mục đổi quyết định/mức/cách làm ⇒ cờ 🟠/🟡 ngay ở
    thẻ; dashboard hiện hành có mục khớp câu hỏi mà chưa vào sổ ⇒ khối 🆕 chỉ tên chủ đề, ngày, mã mục và đường mở — KHÔNG in nội dung
    chưa duyệt. Máy móc ở `ban_moi_chua_vao_so.py`; không đo được ⇒ ⚪.

VÁ 21/09/2026 (đánh giá hoàn thiện, việc #1) — bộ xếp hạng cũ TRẢ THẺ SAI CHỦ ĐỀ cho câu phổ biến nhất (đo sống trên 1.100 thẻ:
«tăng huyết áp mới chẩn đoán chọn thuốc gì» → thẻ cơn tăng đường huyết/tân sinh tủy/H. pylori; «hen bậc 3» → thẻ chẹn beta;
«gút cấp» → thẻ phù mạch; «viêm họng liên cầu» → thẻ viêm túi thừa) — đúng loại lỗi mà chính docstring này gọi là nguy hiểm hơn
«chưa giám sát». Ba nguyên nhân đọc được từ mã: (1) `_bo_dau` không gấp «đ»→«d» nên «đau»/«điều» KHÔNG khớp danh sách từ chung
«dau»/«dieu» và lọt vào token đặc hiệu; (2) khớp CHỨA-CHUỖI trên từng ÂM TIẾT («tang» ⊂ «tăng sinh», «hen» ⊂ «khen»); (3) ngưỡng
«một nửa số token» + điểm cộng từ ở phần khuyến cáo. Nay: gấp đ→d; khớp theo TỪ NGUYÊN; trọng số IDF trên toàn kho; một token NẶNG (≥75% token hiếm nhất) PHẢI khớp ở TIÊU ĐỀ thẻ;
phủ ≥70% khối lượng IDF VÀ ≥70% số token (hoặc ≥2 token đặc hiệu ở tiêu đề với phủ ≥50%); token ngắn có dấu (gút/đau/áp/cấp)
đòi khớp đúng dấu (tránh «gút»≠«gut», «đau»≠«dấu»; «đau đầu» là HAI token, không gộp thành một); từ ghép («đau đầu»,
«tăng huyết áp», «lợi tiểu») phải KỀ NHAU ở tiêu đề thẻ — không thì «đau»+«ban đầu» ở thẻ đau ngực trả lời câu hỏi đau đầu;
tiền tố đổi nghĩa «tiền/hậu» luôn phải kề. Thẻ cùng khuyến cáo khác quyết định KHÔNG bị gộp âm thầm (đặt cờ xung đột).
Không đủ tin cậy ⇒ «CHƯA GIÁM SÁT», KHÔNG bao giờ trả thẻ gần đúng.
VÁ 22/09/2026 (phản biện độc lập VÒNG 2, sau khi #1-#3 đã commit) — thêm 6 cơ chế nữa, mỗi cái có tái hiện thật trên kho 1.100
thẻ: (a) PHỦ ĐỊNH — từ đứng ngay sau «không/chưa» (hoặc cách một từ nối «có/bị/mắc») ở TIÊU ĐỀ thẻ mà câu hỏi KHÔNG phủ định
cùng từ đó bị loại khỏi phần khớp («KHÔNG lọc máu» không trả lời câu hỏi về người ĐANG lọc máu; «…KHI KHÔNG CÓ HEN» không trả
lời câu hỏi về hen); (b) VIẾT TẮT IN HOA 2-4 chữ đòi khớp ĐÚNG DẠNG HOA trong tiêu đề gốc (case-sensitive) — phân biệt «DM»
(tiếng Anh) khỏi «ĐM» (chữ Đ khác D), «MI» khỏi «mì», «PSA» khỏi «PsA»; (c) TIỀN TỐ «u» (khối u) như «tiền/hậu» — «u gan»
không còn ra thẻ xơ gan chỉ vì «u» bị bỏ như mã lẻ; (d) LUẬT «MỘT VẾ CỦA TỪ GHÉP TRƯỢT» (vd «phổi» của «viêm phổi») nay áp
cho MỌI độ dài câu, không chỉ ≤3 token — có bảng miễn trừ ĐÓNG cho từ ghép ĐỒNG NGHĨA («chống đông»≈«kháng đông») để không
loại oan; (e) TOKEN NGẮN GÕ KHÔNG DẤU MƠ HỒ — kho có ≥2 dạng có dấu cạnh tranh (không dạng nào áp đảo ≥70%) thì không dùng
làm bằng chứng riêng lẻ («ho» → hô/hỗ/hở, không có "ho"=cough thật trong kho); (f) MỎ NEO QUÁ PHỔ BIẾN sau khi loại token mơ
hồ — không bám vào từ còn lại nếu nó cũng quá chung («ho ra máu» sau khi loại «ho» chỉ còn «máu», quá phổ biến để làm neo).
Gấp dấu nay TÁCH-TỪ-TRƯỚC-RỒI-MỚI-GẤP (không gấp cả chuỗi rồi tách) — ký hiệu/phân số (℃,½,№…) từng làm 3 mảng song song
LỆCH ĐỘ DÀI, xoá sạch thông tin dấu («đau chân ℃» từng ra thẻ đau ngực); nay không còn lệch được về cấu trúc.
GIỚI HẠN THẬT CÒN LẠI, KHÔNG SỬA ĐƯỢC BẰNG LUẬT TỪ VỰNG (đo bằng bộ vàng `quality/eval/tra-diem-kham/bo-vang.json`, mục
`da_biet_chua_dat`) — thiên về ĐỘ CHÍNH XÁC hơn độ phủ (bác sĩ tra tay là an toàn, không nguy hiểm) — và ĐA NGHĨA THẬT của
tiếng Việt: «lá» trong «thuốc lá»(điếu thuốc) và «hai lá»(van tim) là CÙNG MỘT TỪ, không phải lỗi gấp dấu; «già» trong «người
già» và «ruột già» cũng vậy; «hạ kali máu» có thể là TÌNH TRẠNG (hạ kali) hay TÁC DỤNG THUỐC (thuốc làm hạ kali, tức điều trị
TĂNG kali) — cùng cụm từ, khác vai trò ngữ pháp; và một số fold KHÔNG có dạng có dấu cạnh tranh trong kho («sốt» không hề
xuất hiện, chỉ có «sót» — cơ chế mơ hồ cần ≥2 dạng để so sánh nên không bắt được). Muốn giải triệt để cần truy hồi ngữ nghĩa
(embedding + nhãn chủ đề bác sĩ duyệt), không phải thêm luật từ vựng — xem `audit/12-danh-gia-hoan-thien-he-thong_2026-09-21.md`.

VÁ 26/09/2026 (#5) — CỜ RÚT BÀI: thẻ [APPLY] đứng trên bài ĐÃ RÚT từng in y hệt thẻ sạch. Nay (chỉ HIỂN THỊ — không ẩn thẻ, không
đổi decision) mỗi thẻ được phân loại bằng `provenance_ledger.trang_thai_rut_the` từ nền Retraction Watch ngoại tuyến + sổ xác minh
(chỉ đọc, nạp trễ khi có thẻ khớp): ⛔ ĐÃ RÚT · ⛔ RÚT & ĐĂNG LẠI · 🟠 EoC · ⚪ chưa kiểm rút bài; thiếu mọi căn cứ ⇒ ⚪ đầu phiên.

VÁ 23/12/2026 — THẺ ĐẦU PHẢI TRẢ LỜI ĐÚNG CÂU HỎI. Đúng chủ đề chưa đủ: hỏi «lao tiềm ẩn điều trị thế nào» từng ra thẻ sàng lọc lao. Nay
`y_dinh_diem_kham.py` tách câu hỏi thành BỆNH và Ý ĐỊNH (thuốc, liều, đích, theo dõi, khi nào chuyển, ai cần tầm soát…) rồi xếp thẻ theo chủ đề trước,
ý định sau; dấu tiếng Việt được tôn trọng, viết tắt được bung. Không thẻ nào đúng ý ⇒ dòng 🟡 «SỔ CHƯA CÓ THẺ TRẢ LỜI ĐÚNG» đứng TRƯỚC thẻ, thẻ gần nhất
mang «▷ khác ý» thay cho «▶» và khối 🆕 in trước. Thẻ «▷» KHÔNG phải câu trả lời. Các bộ lọc an toàn ở trên giữ nguyên; `decision`, mức và chữ trong
thẻ không đổi.
ĐO: `python3 tools/cham_tra_diem_kham.py` chấm bộ vàng và 280 câu thường gặp theo THẺ ĐẦU trên sổ thật; tụt mốc ⇒ hòm việc báo. CI không có sổ nên
không thay được lượt chấm này. Bộ 280 câu do máy soạn, chưa qua bác sĩ. CÒN SÓT, dừng chỉnh để khỏi khớp riêng bộ câu mẫu: khoảng một phần mười câu có
thẻ đúng mà vẫn báo «chưa có»; câu hỏi bằng tên xét nghiệm («nhũ ảnh mấy năm một lần») dễ rơi vào nhóm này.

Dùng:  python3 tools/tra_diem_kham.py "copd đợt cấp bộ ba"
       python3 tools/tra_diem_kham.py --demo   # 5 câu mô phỏng + đo tốc độ
"""
from __future__ import annotations

import json
import functools
import math
import re
import sys
import time
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

GOC = Path(__file__).resolve().parents[1]
LEDGER = GOC / "EBM_MASTER" / "EBM_MASTER.json"
NGUON_DUYET = {"from_doctor_master", "from_dashboard_master"}
STATE = GOC / "state"          # nơi ghi nhật ký/tín hiệu — test đổi được để KHÔNG ghi vào state thật


@functools.lru_cache(maxsize=1 << 16)
def _bo_dau(s: str) -> str:
    """Gấp dấu về ASCII thường. Có bộ đệm GIỚI HẠN (hàm thuần): dựng chỉ mục gọi ~4 triệu lần trên một vốn từ vài chục nghìn
    từ — đo 29/11/2026 chiếm ~60% thời gian lượt tra lạnh; giới hạn kích thước vì máy chủ MCP sống lâu cũng gọi hàm này. GẤP CẢ «đ»→«d»: NFD không tách được «đ» nên bản cũ giữ nguyên «đau»/«điều» — trong khi
    danh sách từ chung viết «dau»/«dieu» ⇒ mọi từ có «đ» lọt thành token đặc hiệu (nguyên nhân số 1 của thẻ lạc đề)."""
    # NFKD (không phải NFD): «CHA₂DS₂-VASc» (chỉ số dưới) phải trùng «CHA2DS2-VASc» gõ ASCII.
    s = unicodedata.normalize("NFKD", (s or "").replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


_RE_TU = re.compile(r"\w+", re.UNICODE)
# Ký hiệu/phân số ĐƠN KÝ TỰ (℃ ℉ № ™ ® © ‰ ½ ¼ ¾ ⅓ ⅔ ⅛ ⅜ ⅝ ⅞) là \w (Unicode coi chúng "alnum") nên `_RE_TU` bắt được, nhưng
# gấp dấu (NFKD) làm chúng RÃ RA thành CHỮ SỐ/CHỮ CÁI rác («½»→«1⁄2») — không sai lệch số token nữa (đã sửa ở `_tach`/
# `_phan_tich_cau_hoi`, tách-rồi-gấp), nhưng vẫn để lại một token vô nghĩa có IDF cao (hiếm) VÀ có thể bị chọn làm mỏ neo,
# khiến MỌI thẻ bị loại (không thẻ nào chứa chuỗi rác đó). Bỏ hẳn cho sạch — đây là bệnh án hay gặp («sốt 39℃»).
_RE_KY_HIEU_BO = re.compile("[℃℉№™®©‰½¼¾⅓⅔⅛⅜⅝⅞]")


# «típ / tuýp / type 2» là MỘT từ ở y văn Việt (đái tháo đường TÝP 2 / type 2) — gộp để câu hỏi «tuýp 2» không rơi «ngoài kho».
_DONG_NGHIA = {"type": "tip", "tuyp": "tip", "typ": "tip"}
_DONG_NGHIA_THO = {"type": "tip", "tuýp": "tip", "típ": "tip", "typ": "tip", "tuyp": "tip"}
# Cụm CỐ ĐỊNH mà từ đầu đứng riêng đổi nghĩa hẳn («phù» ⊂ «phù hợp», «khó thở» ⊄ «khó chịu», «thiếu máu» ⊂ «thiếu máu cục bộ»):
# gộp thành MỘT token cả ở thẻ lẫn ở câu hỏi. Danh sách ĐÓNG, ngắn, mỗi mục có bằng chứng lạc đề đo được (phản biện 21/09).
_CUM_CO_DINH = (("thieu", "mau", "cuc", "bo"), ("phu", "hop"), ("kho", "chiu"), ("da", "thuoc"), ("can", "nhac"))


_DAU_CUM = frozenset(c[0] for c in _CUM_CO_DINH)


def _gop_cum(tok: list[str]) -> list[str]:
    if _DAU_CUM.isdisjoint(tok):          # đường nhanh: đa số chuỗi không có từ mở đầu cụm nào (kho 3.700 thẻ: giảm ~1/3 lượt lạnh)
        return tok
    ra: list[str] = []
    k = 0
    while k < len(tok):
        for cum in _CUM_CO_DINH if tok[k] in _DAU_CUM else ():
            if tuple(tok[k:k + len(cum)]) == cum:
                ra.append("".join(cum))
                k += len(cum)
                break
        else:
            ra.append(tok[k])
            k += 1
    return ra


def _tach(s: str) -> list[str]:
    """Các TỪ NGUYÊN đã gấp dấu (không phải chuỗi con), đã gộp đồng nghĩa và cụm cố định.

    TÁCH TỪ trên NFC TRƯỚC, rồi mới gấp dấu TỪNG TỪ — không gấp dấu cả chuỗi rồi tách lại. Gấp-trước-tách từng làm LỆCH SỐ
    TOKEN với `_tach_tho`/dạng-hoa khi một ký hiệu (℃, ½, №, ™…) NFKD ra thêm chữ cái mà bản NFC không tách ra (phản biện
    22/09: «đau chân ℃» → 3 mảng song song có độ dài khác nhau ⇒ MẤT TOÀN BỘ thông tin dấu, «chân» lọt thành «chẩn»/từ đệm).
    Tách-rồi-gấp loại bỏ khả năng này TẬN GỐC: số token luôn bằng số token của `_tach_tho`/dạng-hoa vì cả ba đều tách từ
    CÙNG một lượt `_RE_TU.findall` trên CÙNG chuỗi NFC — gấp dấu chỉ đổi NỘI DUNG từng token, không thể đổi SỐ token."""
    return _gop_cum([_DONG_NGHIA.get(_bo_dau(t), _bo_dau(t)) for t in _RE_TU.findall(unicodedata.normalize("NFC", s or ""))])


def _tach_tho(s: str) -> list[str]:
    """Các từ nguyên GIỮ DẤU (chỉ hạ chữ thường, NFC) — để phân biệt «gút»≠«gut», «đau»≠«dấu» ở từ ngắn."""
    return [_DONG_NGHIA_THO.get(t, t) for t in _RE_TU.findall(unicodedata.normalize("NFC", s or "").lower())]


# Từ chức năng + từ lâm sàng CHUNG (mồi nhiễu). Đã gấp dấu. KHÔNG đưa «dau» (đau≠dấu sau khi gấp «đ») — cặp «dấu hiệu»
# được gỡ riêng bằng cụm (xem _phan_tich_cau_hoi) để «đau đầu»/«đau ngực» vẫn còn token đặc hiệu.
_TU_CHUNG = frozenset("""
co la thi cua va voi cho khi nao gi sao the nhu ra vao len xuong duoc bi se da dang nen can hay hoac roi nay do kia mot cac
nhung moi chi tai tu den trong ngoai tren duoi sau truoc ma thuong luon hoan rat qua hon nhat khong ko nhieu it lan
tri dieu chan doan chon thuoc benh nhan nguoi lon tuoi cao nang nhe hieu canh bao nhap vien tru xu lam nhu bao lieu
dung phac do huong dan khuyen nguy tot xau lieu bn pt bnhan
""".split())

# Viết tắt hay gõ tại điểm khám → cụm đầy đủ (đã gấp dấu). Chỉ thêm khi chắc nghĩa duy nhất.
# Tiền tố ĐỔI NGHĨA thực thể y khoa đứng ngay trước danh từ («TIỀN đái tháo đường», «HẬU phẫu»): cặp có tiền tố này
# luôn phải kề nhau ở thẻ — nếu không, thẻ «đái tháo đường» trả lời câu hỏi «tiền đái tháo đường». Danh sách ĐÓNG, có chủ ý
# ngắn: mọi từ đệm khác (sau, đa, không…) quá nhập nhằng, thêm vào sẽ chặn oan.
_TIEN_TO_DOI_NGHIA = frozenset({"tien", "hau"})
# Từ chức năng NHƯNG khi gõ CÓ DẤU là từ y khoa («não» ≠ «nào», «chân» ≠ «chẩn», «thượng» ≠ «thường», «da»/«đa» ≠ «đã»):
# bản đầu gấp dấu rồi coi mọi «nao/can/chan/da/la/thuong» là từ đệm ⇒ «xuất huyết não» ra thẻ xuất huyết TIÊU HOÁ, «đau chân»
# ra thẻ đau NGỰC, «ung thư da» ra thẻ ung thư DẠ dày (phản biện độc lập 21/09). Quy tắc: gõ CÓ dấu ⇒ theo dạng có dấu;
# gõ KHÔNG dấu ⇒ chỉ giữ các từ ở `_GIU_KHI_KHONG_DAU` (thà thiếu độ phủ còn hơn trả sai họ).
_Y_KHOA_CO_DAU = {"co": {"co"}, "nao": {"não"}, "can": {"cân"}, "chan": {"chân"}, "da": {"da", "đa"}, "la": {"lá"}, "thuong": {"thượng"},
                  "thap": {"thấp"}, "doan": {"đoạn"}, "tu": {"tử"}, "gia": {"già"}}
# Từ ghép «đoạn»/«đoán» gấp cùng thành «doan» (khác dấu, không khác chữ cái) — «giai ĐOẠN 3» khác «chẩn ĐOÁN»; «TỬ» trong
# «đột tử»/«tương tác thuốc gây độc TÍNH»… khác «tự»/«từ»; «GIÀ» trong «người già»/«suy tim giai đoạn cuối» khác «đã».
# MỞ RỘNG 22/09/2026 (phản biện độc lập vòng 2): trước chỉ 3 từ (nao/da/thap) được luôn giữ khi gõ KHÔNG DẤU cả câu — quá
# hẹp, «dau chan» (không dấu) vẫn mất «chân» thành từ đệm dù đã bảo vệ dạng CÓ dấu. Nay: TOÀN BỘ từ trong _Y_KHOA_CO_DAU đều
# không bao giờ bị coi là từ đệm dù gõ không dấu — thà mất độ phủ (an toàn) còn hơn để một âm tiết rơi thành mồi nhiễu.
_GIU_KHI_KHONG_DAU = frozenset(_Y_KHOA_CO_DAU)
# Hướng ngược nhau: «hạ kali máu» KHÔNG được ra thẻ «tăng kali máu».
_DOI_NGUOC = {"tang": {"ha", "giam"}, "ha": {"tang"}, "giam": {"tang"}}
_NGUONG_TIEU_DE = 0.5      # khối lượng IDF khớp Ở TIÊU ĐỀ ≥50% tổng — token chỉ khớp ở khuyến cáo không đủ nêu chủ đề
_TU_PHAN_DO = frozenset({"tip", "doan", "stage", "cap", "nhom", "loai", "do", "he", "class"})
# Cặp từ ghép ĐỒNG NGHĨA (khác nửa đầu, cùng nghĩa lâm sàng): «chống đông»≈«kháng đông», «chống viêm»≈«kháng viêm» — một thẻ
# viết theo dạng NÀY vẫn phải trả lời câu hỏi viết theo dạng KIA. Danh sách ĐÓNG, ngắn, chỉ thêm khi chắc chắn đồng nghĩa
# (khác «cường/suy giáp» — đổi nửa đầu ĐỔI HẲN bệnh, không phải đồng nghĩa).
_TU_GHEP_DONG_NGHIA = {("chong", "dong"): ("khang", "dong"), ("chong", "viem"): ("khang", "viem")}
_VIET_TAT_HOA = {"RA": ["viem", "khop", "dang", "thap"]}     # «RA» chỉ nhận khi VIẾT HOA (còn «ra» là từ đệm)


def _la_tu_chung(fold: str, raw: str, co_dau: bool = False) -> bool:
    """`co_dau` = câu hỏi CÓ gõ dấu ở chỗ khác: khi đó một từ gõ TRẦN («co» trong «co giật», «da» trong «viêm da») là chính từ
    trần đó chứ không phải «có»/«đã» gõ thiếu dấu — giữ làm từ nội dung."""
    if fold not in _TU_CHUNG:
        return False
    y_khoa = _Y_KHOA_CO_DAU.get(fold)
    if not y_khoa:
        return True
    if raw in y_khoa and raw != fold:
        return False                       # gõ đúng dạng có dấu của từ y khoa
    if raw == fold:
        if co_dau:
            return False                   # câu có dấu mà từ này trần ⇒ là từ trần thật («co giật»), giữ
        return fold not in _GIU_KHI_KHONG_DAU   # gõ không dấu cả câu: nhập nhằng — chỉ giữ vài từ (an toàn hơn độ phủ)
    return True
_VIET_TAT = {"tha": ["tang", "huyet", "ap"], "dtd": ["dai", "thao", "duong"], "nmct": ["nhoi", "mau", "co", "tim"]}

# PHỦ ĐỊNH (22/09/2026, phản biện độc lập vòng 2): tiêu đề thẻ hay dùng «KHÔNG/CHƯA X» để nêu điều KHÔNG làm hoặc tiêu chí
# LOẠI TRỪ («…khi KHÔNG CÓ HEN», «…KHÔNG lọc máu»), còn câu hỏi tại điểm khám thường mô tả QUẦN THỂ KHẲNG ĐỊNH («đang lọc
# máu», «đã lọc máu»). Bag-of-words cũ không phân biệt được «X» (chủ đề chính) với «không X»/«chưa X» (điều bị loại trừ) —
# thẻ hướng dẫn cho quần thể KHÔNG lọc máu trả lời câu hỏi về quần thể ĐANG lọc máu là SAI QUẦN THỂ ở cấp guideline.
# `_LINK_TU`: từ nối một-bước giữa marker và danh từ thật («không CÓ hen», «chưa CÓ chỉ định») — bỏ qua để tới đúng đích.
_PHU_DINH_MARKER = frozenset({"khong", "chua"})
_LINK_TU = frozenset({"co", "bi", "mac"})


def _phu_dinh_tu_chuoi(seq: list[str]) -> set[str]:
    """Từ đứng ngay sau (hoặc cách một `_LINK_TU`) một marker phủ định trong `seq` — dùng CHUNG cho tiêu đề thẻ lẫn câu hỏi."""
    ra: set[str] = set()
    for i, w_ in enumerate(seq):
        if w_ not in _PHU_DINH_MARKER:
            continue
        if i + 1 >= len(seq):
            continue
        if seq[i + 1] in _LINK_TU and i + 2 < len(seq):
            ra.add(seq[i + 2])
        else:
            ra.add(seq[i + 1])
    return ra


_CHI_MUC: dict = {"khoa": None, "du_lieu": None}
_CHI_MUC_QUAN_THE: dict = {"khoa": None, "du_lieu": None}   # biến thể tiêu đề + quần thể (lượt dự phòng, 29/11/2026)


def _quan_the(c: dict) -> str:
    """Trường quần thể `pico.population` của thẻ (rỗng nếu vắng/sai kiểu)."""
    pico = c.get("pico") if isinstance(c.get("pico"), dict) else {}
    return str(pico.get("population") or "").strip()


_RE_DAU_LINH_VUC = re.compile(r"\s+[—–-]\s+|:|\s\(")


def _linh_vuc(c: dict) -> str:
    """NHÃN LĨNH VỰC của thẻ = phần đầu tên chủ đề dashboard nguồn (`source.title` trước « — », «:», « (»): «COPD», «Hội
    chứng ruột kích thích», «Hen phế quản người lớn ngoại trú»… Đo 29/11/2026: 3.249/3.249 thẻ đã duyệt có trường này, 120
    nhãn khác nhau. Đây là BỆNH CHÍNH của thẻ — khác quần thể, nơi bệnh kèm cũng được liệt kê («…mất ngủ (ung thư, đau mạn,
    hội chứng ruột kích thích…)»)."""
    src = c.get("source") if isinstance(c.get("source"), dict) else {}
    import y_dinh_diem_kham as yd
    return _RE_DAU_LINH_VUC.split(yd.bo_ngu_canh_ten(yd.bo_nguoi_benh_ten(str(src.get("title") or ""))), maxsplit=1)[0].strip()


def _cap_co_dau(van_ban: str) -> dict:
    """Cặp từ KỀ NHAU theo dạng gấp dấu → tập các cặp DẠNG CÓ DẤU tương ứng («viem","da» → {("viêm","đa"), ("viêm","da")}).

    Vì sao (29/11/2026): kiểm «kề nhau» trên dạng gấp dấu coi «viêm ĐA khớp»/«viêm ĐA dây» là «viêm DA» ⇒ câu «viêm da» ra
    thẻ viêm mạch do thấp và viêm khớp vảy nến (bộ vàng). Câu hỏi có ràng buộc dấu ở một vế thì cặp kề ở thẻ cũng phải đúng dấu.
    Tách từ MỘT lượt trên NFC rồi suy hai dạng song song (cùng độ dài, như `_phan_tich_cau_hoi`), KHÔNG gộp cụm cố định."""
    hoa = _RE_TU.findall(unicodedata.normalize("NFC", _RE_KY_HIEU_BO.sub(" ", van_ban or "")))
    gap = [_DONG_NGHIA.get(_bo_dau(t), _bo_dau(t)) for t in hoa]
    tho = [_DONG_NGHIA_THO.get(t.lower(), t.lower()) for t in hoa]
    ra: dict = {}
    for i in range(len(gap) - 1):
        ra.setdefault((gap[i], gap[i + 1]), set()).add((tho[i], tho[i + 1]))
    return ra


def _dung_chi_muc(cards: list[dict], quan_the: bool = False) -> dict:
    """Chỉ mục toàn kho: token nào xuất hiện ở bao nhiêu thẻ (IDF), và từng thẻ có những từ/cặp từ nào.

    `quan_the=True` (29/11/2026): «tiêu đề» của thẻ gồm thêm `pico.population` — CHỈ dùng cho lượt DỰ PHÒNG của
    `tra_chi_tiet` khi lượt theo tiêu đề không ra thẻ nào (xem đó). Mặc định giữ nguyên hành vi cũ."""
    import y_dinh_diem_kham as yd
    bo_dem = _CHI_MUC_QUAN_THE if quan_the else _CHI_MUC
    # Khoá theo NỘI DUNG (id + tiêu đề + độ dài khuyến cáo), không theo id(list): khoá cũ (id, len) trả chỉ mục CŨ khi thẻ bị
    # sửa tại chỗ cùng độ dài, và trả nhầm khi id được tái dùng sau khi danh sách bị giải phóng.
    khoa = hash(tuple((str(c.get("id")), str(c.get("topic")), str(c.get("pico_question")), _quan_the(c),
                       len(str(c.get("recommendation") or ""))) for c in cards))
    if bo_dem["khoa"] == khoa:
        return bo_dem["du_lieu"]
    df: Counter = Counter()
    df_cap: Counter = Counter()
    df_cap2: Counter = Counter()
    # BIẾN THỂ DẤU toàn kho (22/09/2026): fold → SỐ LẦN mỗi dạng CÓ DẤU xuất hiện («quan» → {quản:65,quan:46,quần:10,quán:6}).
    # Đếm (không chỉ tập hợp) để phân biệt MƠ HỒ THẬT (không dạng nào áp đảo, vd «ho»→hô/hỗ/hở gần đều nhau, «hô» KHÔNG
    # BAO GIỜ đúng nghĩa «ho») khỏi lệch-tần-số-vô-hại (vd «hen»→hen:8/hẹn:2 — «hen» rõ ràng là dạng thường gặp, đo 22/09
    # trên kho thật: chặn nhầm cả «hen»/«gut» sẽ mất độ phủ cho đúng câu hỏi phổ biến nhất) — xem `tra_chi_tiet`.
    bien_the_dau: dict[str, Counter] = {}
    the: list[dict] = []
    # Lượt QUẦN THỂ luôn chạy SAU lượt tiêu đề trên CÙNG danh sách thẻ (cùng khoá) ⇒ dùng lại phần không đổi giữa hai lượt
    # (token khuyến cáo — phần đắt nhất —, quần thể, nhãn lĩnh vực, tiêu đề gốc) thay vì tách lại: lượt trượt lạnh 1,46 s.
    luot_1 = _CHI_MUC["du_lieu"]["the"] if quan_the and _CHI_MUC["khoa"] == khoa else None
    for i, c in enumerate(cards):
        cu = luot_1[i] if luot_1 is not None else None
        qt = _quan_the(c)
        tieu_de_goc = yd.them_ten_benh(f"{c.get('topic', '')} {c.get('pico_question', '')}")
        tieu_de = tieu_de_goc + (f" {qt}" if quan_the else "")
        dai = _tach(tieu_de)
        chinh, tho = set(dai), set(_tach_tho(tieu_de))
        if cu is not None:
            chung = {k: cu[k] for k in ("rec", "rec_tho", "qt", "qt_tho", "lv", "lv_tho")}
            chung.update(chinh_goc=cu["chinh"], tho_goc=cu["tho"])
        else:
            rec_vb, lv = str(c.get("recommendation") or ""), _linh_vuc(c)
            chung = {"rec": set(_tach(rec_vb)), "rec_tho": set(_tach_tho(rec_vb)), "qt": set(_tach(qt)),
                     "qt_tho": set(_tach_tho(qt)), "lv": set(_tach(lv)), "lv_tho": set(_tach_tho(lv)),
                     "chinh_goc": set(_tach(tieu_de_goc)) if quan_the else chinh,
                     "tho_goc": set(_tach_tho(tieu_de_goc)) if quan_the else tho}
        rec = chung["rec"]
        # «cap_tho» (cặp kề DẠNG CÓ DẤU) tính TRỄ ở `_ke` — chỉ cần khi câu hỏi ràng buộc dấu và thẻ đã có cặp gấp dấu.
        the.append({"chinh": chinh, "cap": set(zip(dai, dai[1:])), "cap2": set(zip(dai, dai[2:])), "tho": tho,
                    "phu_dinh": _phu_dinh_tu_chuoi(dai), "tieu_de_goc": tieu_de, **chung})
        df.update(set(dai) | rec)
        df_cap.update(set(zip(dai, dai[1:])))
        df_cap2.update(set(zip(dai, dai[2:])))
        for goc_tu in _RE_TU.findall(unicodedata.normalize("NFC", tieu_de)):
            bien_the_dau.setdefault(_bo_dau(goc_tu), Counter())[goc_tu.lower()] += 1
    n = max(1, len(cards))
    idf = {t: math.log((n + 1) / (k + 0.5)) + 1.0 for t, k in df.items()}
    du_lieu = {"df": df, "df_cap": df_cap, "df_cap2": df_cap2, "idf": idf, "idf_toi_da": math.log((n + 1) / 0.5) + 1.0,
               "the": the, "bien_the_dau": bien_the_dau}
    bo_dem.update({"khoa": khoa, "du_lieu": du_lieu})
    return du_lieu


def _phan_tich_cau_hoi(cau_hoi: str) -> dict:
    """Phân tích câu hỏi → {'tk': token NỘI DUNG (gấp-dấu, dạng-có-dấu-nếu-cần), 'chuoi': chuỗi gấp-dấu ĐÃ BUNG viết tắt và
    GIỮ từ đệm (để xét «kề nhau» không bắc cầu qua từ đệm), 'dinh_danh': cặp (từ, mã 1 ký tự/số) bắt buộc kề}.

    Dạng có dấu CHỈ giữ cho từ NGẮN (≤4 ký tự gấp dấu) mà người gõ CÓ gõ dấu — đúng chỗ gấp dấu gây nhập nhằng thật:
    «gút»≠«gut», «đau»≠«đầu»≠«dấu», «họng»≠«hồng», «tiền»≠«tiến», «cấp»≠«cáp». Người gõ không dấu (raw None) thì khớp
    mọi dạng. Hai token cùng gấp-dấu nhưng khác dạng có dấu («đau đầu») là HAI token — bản cũ gộp thành một.
    Mã 1 ký tự/số đứng ngay sau một từ nội dung («viêm gan C», «vitamin D», «típ 2») là ĐỊNH DANH — bản cũ bỏ mọi token <2 ký
    tự nên «viêm gan C» ra thẻ viêm gan B; nay định danh phải kề từ đứng trước ở tiêu đề thẻ."""
    # TÁCH TỪ MỘT LẦN trên NFC, rồi suy ba dạng song song từ CÙNG danh sách token — đảm bảo LUÔN cùng độ dài (xem `_tach`).
    cau_hoi = _RE_KY_HIEU_BO.sub(" ", cau_hoi or "")
    hoa = _RE_TU.findall(unicodedata.normalize("NFC", cau_hoi))
    tho = [_DONG_NGHIA_THO.get(t.lower(), t.lower()) for t in hoa]
    dau = [_DONG_NGHIA.get(_bo_dau(t), _bo_dau(t)) for t in hoa]
    chuoi: list[str] = []
    dau_chuoi: dict[int, str] = {}      # vị trí trong `chuoi` → dạng CÓ DẤU bắt buộc (như `raw` của token nội dung)
    ket: list[tuple[str, str | None]] = []
    dinh_danh: list[tuple[str, str]] = []
    hoa_viet_tat: dict[str, str] = {}   # fold → dạng VIẾT HOA nguyên văn (DM, MI, PSA…) — đòi khớp ĐÚNG DẠNG ở thẻ, không lẫn chữ thường
    co_dau = any(a != b for a, b in zip(tho, dau))
    bo_nhap_nhang = False       # đã bỏ một từ nhập nhằng gõ trần («chan», «can») — nội dung còn lại có thể là nửa câu
    k = 0
    while k < len(dau):
        t = dau[k]
        # cụm cố định (thiếu máu cục bộ / phù hợp / khó chịu) → MỘT token
        gop = next((c for c in _CUM_CO_DINH if tuple(dau[k:k + len(c)]) == c), None)
        if gop:
            tt = "".join(gop)
            chuoi.append(tt)
            ket.append((tt, None))
            k += len(gop)
            continue
        # «dấu hiệu» và «tiền sử» là từ đệm của câu hỏi lâm sàng, không phải chủ đề
        if t == "dau" and k + 1 < len(dau) and dau[k + 1] == "hieu" and tho[k] == "dấu":
            chuoi += ["dau", "hieu"]
            k += 2
            continue
        if t == "tien" and k + 1 < len(dau) and dau[k + 1] == "su":
            chuoi += ["tien", "su"]
            k += 2
            continue
        bung = _VIET_TAT_HOA.get(hoa[k]) or _VIET_TAT.get(t) or [t]
        if len(bung) > 1:
            chuoi += bung
            ket += [(x, None) for x in bung]
            k += 1
            continue
        tt = bung[0]
        chuoi.append(tt)
        if _la_tu_chung(tt, tho[k], co_dau):
            if tt in _Y_KHOA_CO_DAU and tho[k] == tt:
                bo_nhap_nhang = True
            k += 1
            continue
        # TIỀN TỐ «u» (khối u) — như «tiền/hậu»: một CHỮ đứng TRƯỚC danh từ cơ quan, không phải mã đứng SAU. «u gan»/«u phổi»/
        # «u tuyến giáp»/«u não» trước đây bỏ «u» rồi để «gan/phổi/giáp/não» trần khớp bất kỳ thẻ nào chứa từ đó (xơ gan, viêm
        # phổi, suy giáp, nhồi máu não…) — CỜ ĐỎ ngoại trú nghiêm trọng đáng ra phải AN TOÀN hơn (phản biện 22/09).
        if t == "u" and tho[k] == "u" and k + 1 < len(dau) and dau[k + 1] not in _TU_CHUNG:
            dinh_danh.append(("u", dau[k + 1]))
            chuoi.append("u")
            k += 1
            continue
        if len(tt) == 1 or tt.isdigit():
            # mã định danh: chỉ nhận khi ngay trước là một từ NỘI DUNG (không phải từ đệm)
            # raw == fold: «ở» (fold «o») là từ đệm, không phải mã «O»; chỉ mã GÕ ĐÚNG ký tự ASCII mới là định danh
            # chữ cái: sau mọi từ nội dung («viêm gan C»); chữ số: chỉ sau từ phân độ («típ 2», «giai đoạn 3», «nhóm 1») —
            # «đau đầu 3 ngày» không được thành ràng buộc «đau kề 3» (phản biện 22/09)
            sau_tu_phan_do = bool(ket) and ket[-1][0] in _TU_PHAN_DO
            if len(tt) == 1 and tho[k] == tt and ket and len(chuoi) >= 2 and chuoi[-2] == ket[-1][0] \
                    and (not tt.isdigit() or sau_tu_phan_do):
                dinh_danh.append((chuoi[-2], tt))     # chỉ là RÀNG BUỘC kề nhau, KHÔNG vào phủ/IDF (mã 1 ký tự nhiễu điểm)
            k += 1
            continue
        # từ nhập nhằng gõ ĐÚNG ASCII («da» = da, «nao»…) đòi khớp CHÍNH dạng đó ở thẻ: «ung thư da» không được ra «ung thư dạ dày»
        raw = tho[k] if (len(tt) <= 4 and (tho[k] != tt or tt in _Y_KHOA_CO_DAU)) else None
        ket.append((tt, raw))
        if raw is not None:
            dau_chuoi[len(chuoi) - 1] = raw
        # VIẾT TẮT IN HOA (DM, MI, PSA, HA…) — chỉ «RA» có bảng bung riêng; mọi viết-tắt-hoa 2-4 chữ KHÁC đều đi qua đường
        # gấp-dấu thường nên trùng chữ THƯỜNG đồng âm («DM»≈«ĐM», «MI»≈«mì», «PSA»≈«PsA», «HA»≈«hạ»). Ghi lại DẠNG HOA NGUYÊN
        # VĂN; `tra_chi_tiet` đòi khớp ĐÚNG chuỗi hoa đó (phân biệt hoa/thường) trong tiêu đề thẻ trước khi nhận (phản biện 22/09).
        if 2 <= len(hoa[k]) <= 4 and hoa[k].isupper() and hoa[k].isalpha():
            hoa_viet_tat[tt] = hoa[k]
        k += 1
    cap_dau: dict[tuple[str, str], tuple[str | None, str | None]] = {}
    for i in range(len(chuoi) - 1):
        if i in dau_chuoi or i + 1 in dau_chuoi:
            cap_dau.setdefault((chuoi[i], chuoi[i + 1]), (dau_chuoi.get(i), dau_chuoi.get(i + 1)))
    return {"tk": list(dict.fromkeys(ket)), "chuoi": chuoi, "dinh_danh": list(dict.fromkeys(dinh_danh)),
            "cap_dau": cap_dau, "co_dau": co_dau,
            "bo_nhap_nhang": bo_nhap_nhang, "so_lan": Counter(t for t, _ in ket), "hoa_viet_tat": hoa_viet_tat,
            "phu_dinh": _phu_dinh_tu_chuoi(dau)}


def _duong_dan_vuot_qua():
    """Nạp `kiem_chung_cu_vuot_qua.doc_bao_cao_vuot_qua` — nguồn sự thật duy nhất về báo cáo «bị vượt qua» hợp lệ."""
    import importlib.util as _ilu
    sp = _ilu.spec_from_file_location("_kcv_tdk", Path(__file__).resolve().parent / "kiem_chung_cu_vuot_qua.py")
    m = _ilu.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m.doc_bao_cao_vuot_qua


def _bao_cao_vuot_qua() -> dict:
    """Báo cáo «bị vượt qua» hợp lệ mới nhất. Lỗi nạp ⇒ hop_le=False kèm lý do (KHÔNG âm thầm coi là «không có cờ»)."""
    try:
        return _duong_dan_vuot_qua()(GOC / "EBM-Dashboards" / "derivatives")
    except Exception as exc:  # noqa: BLE001 — cờ phụ; hỏng thì nói ra, không làm hỏng câu trả lời điểm khám
        return {"hop_le": False, "pmids": set(), "da_do": set(), "nguon": None, "ngay": None, "cu": False,
                "ly_do": f"không nạp được bộ đọc báo cáo ({type(exc).__name__})"}


# ── CỜ RÚT BÀI (vá 26/09/2026, #5) ────────────────────────────────────────────────────────────────────────
# Điểm khám từng hiện thẻ [APPLY] đứng trên bài ĐÃ RÚT y hệt một thẻ sạch: không tra Retraction Watch ngoại tuyến, không đọc sổ
# xác minh. Nay CHỈ HIỂN THỊ cờ (không ẩn thẻ, không đổi decision/gradeLevel, không ghi sổ nào — đó là thẩm quyền bác sĩ, BH10).
# Phân loại đi qua `provenance_ledger.trang_thai_rut_the` — CÙNG một luật gộp bất đối xứng với sổ truy nguyên toàn kho.
SO_XAC_MINH_REL = Path("EBM-Dashboards") / ".so-xac-minh-nguon.json"
_MUC_DUONG = {"duong", "rut_va_thay", "eoc"}


def _nap_module_tools(ten_tep: str, bi_danh: str):
    """Nạp một module cùng thư mục tools/ theo ĐƯỜNG TỆP (không phụ thuộc sys.path nơi gọi)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(bi_danh, Path(__file__).resolve().parent / ten_tep)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _nap_nen_rw():
    """Nền Retraction Watch NGOẠI TUYẾN của repo y khoa (bố cục lồng HOẶC anh em). Trả (chỉ mục | None, lý do khi None)."""
    bst = _nap_module_tools("ban_sao_tran.py", "_bst_tdk")
    mea = bst.duong_goc("medical-ebm-automation", GOC) or (GOC / "medical-ebm-automation")
    if not (mea / "app" / "sources" / "retraction_watch.py").is_file():
        return None, "không thấy repo y khoa (nền Retraction Watch)"
    if str(mea) not in sys.path:
        sys.path.insert(0, str(mea))
    import logging
    from app.sources.retraction_watch import RetractionWatchIndex  # noqa: PLC0415 — nạp trễ, chỉ khi có thẻ khớp
    logging.getLogger("app.sources.retraction_watch").setLevel(logging.WARNING)  # giữ màn hình điểm khám gọn
    rw = RetractionWatchIndex()
    if not rw.san_sang():
        return None, "chưa tải nền Retraction Watch (tools/tai_retraction_watch.py)"
    return rw, ""


def _nap_so_xac_minh():
    """Sổ xác minh nguồn, CHỈ ĐỌC. Trả (dict mục | None, lý do khi None). Sổ hỏng ≠ sổ rỗng: hỏng ⇒ None kèm lý do."""
    p = GOC / SO_XAC_MINH_REL
    if not p.exists():
        return None, "không có sổ xác minh"
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return None, f"sổ xác minh không đọc được ({type(exc).__name__})"
    muc = d.get("muc") if isinstance(d, dict) else None
    if not isinstance(muc, dict):
        return None, "sổ xác minh sai khuôn (thiếu 'muc')"
    return muc, ""


def dung_tra_rut_bai():
    """Dựng hàm tra rút bài cho TỪNG thẻ từ căn cứ đang có (không gọi mạng). Trả (hàm | None, [ghi chú lỗi nạp]).

    None khi KHÔNG nạp được căn cứ nào (thiếu cả nền RW lẫn sổ, hoặc bộ phân loại hỏng) — người gọi phải in ⚪, không im lặng.
    """
    ghi_chu: list[str] = []
    try:
        pl = _nap_module_tools("provenance_ledger.py", "_pl_tdk")
    except Exception as exc:  # noqa: BLE001 — hỏng thì nói ra (⚪), không làm hỏng câu trả lời điểm khám
        return None, [f"không nạp được bộ phân loại rút bài ({type(exc).__name__})"]
    try:
        rw, ly_do = _nap_nen_rw()
    except Exception as exc:  # noqa: BLE001
        rw, ly_do = None, f"nạp nền Retraction Watch lỗi ({type(exc).__name__}: {str(exc)[:80]})"
    if ly_do:
        ghi_chu.append(ly_do)
    so, ly_do_so = _nap_so_xac_minh()
    if ly_do_so:
        ghi_chu.append(ly_do_so)
    if rw is None and so is None:
        return None, ghi_chu

    def tra_rut(card: dict) -> dict:
        return pl.trang_thai_rut_the(card, rw, so or {})

    return tra_rut, ghi_chu


def _phan_loai_rut(tra_rut, card: dict) -> dict:
    """Gọi hàm tra, fail-closed: không có hàm / hàm lỗi / kết quả lạ ⇒ 'khong_biet' (⚪), KHÔNG BAO GIỜ thành 'sạch'."""
    if tra_rut is None:
        return {"muc": "khong_biet", "ly_do": "không có căn cứ rút bài"}
    try:
        kq = tra_rut(card)
    except Exception as exc:  # noqa: BLE001
        return {"muc": "khong_biet", "ly_do": f"tra rút bài lỗi ({type(exc).__name__})"}
    if not isinstance(kq, dict) or kq.get("muc") not in _MUC_DUONG | {"ok_con_han", "ok_qua_han", "khong_biet"}:
        return {"muc": "khong_biet", "ly_do": "kết quả tra rút bài không hợp lệ"}
    return kq


def _dong_co_rut(kq: dict) -> str | None:
    """Dòng cờ DƯƠNG TÍNH in ĐẦU thẻ (trước dòng ▶). None khi không dương tính."""
    nguon = "/".join(kq.get("nguon") or []) or "căn cứ rút bài"
    tb = f"; thông báo {kq['thong_bao']}" if kq.get("thong_bao") else ""
    if kq["muc"] == "duong":
        return f"  ⛔ NGUỒN ĐÃ BỊ RÚT ({nguon}{tb}) — KHÔNG DỰA VÀO, báo bác sĩ phụ trách thẻ"
    if kq["muc"] == "rut_va_thay":
        return f"  ⛔ RÚT & ĐĂNG LẠI ({nguon}{tb}) — đối chiếu số liệu với bản đã thay trước khi dựa vào"
    if kq["muc"] == "eoc":
        return f"  🟠 CÓ THÔNG BÁO QUAN NGẠI (Expression of Concern — {nguon}{tb}) — đọc lại nguồn trước khi dựa vào"
    return None


def _vuot_qua_pmids() -> set[str]:
    """Tương thích ngược (tập PMID). Dùng `_bao_cao_vuot_qua()` khi cần biết báo cáo có HỢP LỆ không."""
    return set(_bao_cao_vuot_qua()["pmids"])


NGUONG_PHU = 0.70   # phủ tối thiểu theo khối lượng IDF VÀ theo số token nội dung (nhánh A)


def tra(cau_hoi: str, cards: list[dict], vq: set[str]) -> list[dict]:
    """Tối đa 3 thẻ ĐÃ DUYỆT thật sự đúng chủ đề; rỗng = «chưa giám sát» (độ chính xác trước độ phủ)."""
    ket, _loai = tra_chi_tiet(cau_hoi, cards)
    return ket


def _la_tu_ghep(cp: tuple, ci: dict) -> bool:
    """Cặp (a, b) có phải TỪ GHÉP thật của kho không (dùng cho luật «từ ghép bắt buộc kề nhau»).

    VÁ 19/11/2026 (kiểm toàn diện, bộ vàng tụt 80/80 → 73/80): luật cũ «từng kề nhau ở ≥1 tiêu đề» MONG MANH khi kho lớn —
    MỘT tiêu đề «…kháng đông rung nhĩ…» biến cặp vắt ranh giới cụm «đông | rung» thành «từ ghép» ⇒ mọi thẻ viết khác
    («Kháng đông đường uống cho rung nhĩ (DOAC ưu tiên)») bị loại, câu «chống đông rung nhĩ DOAC» ra rỗng. Nay đòi bằng
    chứng tỉ lệ: trong các tiêu đề có CẢ HAI vế, chúng kề nhau ≥50%, HOẶC kề nhau ở ≥3 tiêu đề với tỉ lệ ≥10%. Đo trên kho
    thật 3.248 thẻ: cặp giả «đông-rung» 2/42 (0,05) ⇒ không phải từ ghép; từ ghép thật có thành phần phổ biến vẫn giữ
    («chống đông» 23/87, «tăng huyết» 24/74, «tăng cân» 11/69, «lợi tiểu» 8/18). Cặp hai vế giống nhau («đau đầu») giữ luật
    cũ — tỉ lệ vô nghĩa khi a = b."""
    ke = ci["df_cap"].get(cp, 0)
    if ke < 1:
        return False
    a, b = cp
    if a == b:
        return True
    bo_nho = ci.setdefault("_tu_ghep", {})
    if cp not in bo_nho:
        cung = sum(1 for t in ci["the"] if a in t["chinh"] and b in t["chinh"])
        ty_le = ke / cung if cung else 1.0
        bo_nho[cp] = ty_le >= 0.5 or (ke >= 3 and ty_le >= 0.1)
    return bo_nho[cp]


def tra_chi_tiet(cau_hoi: str, cards: list[dict], tran: int = 3) -> tuple[list[dict], str]:
    """Như `tra` nhưng trả thêm loại kết cục rỗng: 'khop' | 'khong_co' (không thẻ nào ĐẾN GẦN chủ đề) | 'khop_yeu' (có thẻ
    đã qua neo + phủ tiêu đề ≥50% nhưng dưới ngưỡng tin cậy — KHÔNG hiển thị, chỉ để ghi sổ). 'khop_yeu' là CẬN-TRÚNG thật:
    bản trước gán nó cho mọi thẻ chỉ chạm một từ chung ⇒ 83/97 câu ra khop_yeu và khoảng trống thật (viêm họng, ung thư vú…)
    bị loại khỏi số đếm miss.

    HAI LƯỢT (29/11/2026): lượt 1 khớp trên tiêu đề (chủ đề + câu PICO) như cũ. Chỉ khi lượt 1 KHÔNG ra thẻ nào mới chạy
    lượt 2 coi quần thể `pico.population` là một phần tiêu đề, với ĐỦ mọi luật chặt của lượt 1. Vì sao không gộp quần thể
    ngay từ lượt 1: đo trên sổ thật, gộp ngang hàng làm bộ vàng tụt 74 → 62/80 — thẻ dự phòng MIGRAINE «ở người tăng huyết
    áp» trả lời câu hỏi tăng huyết áp. Thẻ ra ở lượt 2 mang `_khop_quan_the=True` để màn hình nói rõ đã khớp qua quần thể.

    `tran` > 3: nơi gọi cần danh sách để gom theo chủ đề (khối 🆕), không phải ba thẻ để đọc ⇒ không bỏ thẻ kém xa thẻ đầu."""
    ket, loai = _tra_mot_luot(cau_hoi, cards, quan_the=False)
    qua_quan_the = False
    if not ket:
        ket, loai2 = _tra_mot_luot(cau_hoi, cards, quan_the=True)
        qua_quan_the = bool(ket)
        loai = "khop_yeu" if "khop_yeu" in (loai, loai2) else "khong_co"
    ra = _chon_ba(cau_hoi, cards, dict(ket), qua_quan_the, tran)
    return ra, ("khop" if ra else loai)


def _chon_ba(cau_hoi: str, cards: list[dict], khop: dict[int, list[str]], qua_quan_the: bool, tran: int = 3) -> list[dict]:
    """Ba thẻ hiện ra: xếp theo chủ đề và ý định (`y_dinh_diem_kham.xep`), gộp thẻ trùng khuyến cáo. `khop` = {vị trí thẻ: từ khớp}."""
    import y_dinh_diem_kham as yd
    ra: list[dict] = []
    da_thay: dict = {}
    # Câu hỏi bỏ chữ chỉ ý định («LDL mục tiêu bao nhiêu» → «LDL») chạm thêm thẻ; các thẻ này chỉ được nhận khi ĐÚNG Ý.
    con = yd.cau_noi_dung(cau_hoi)
    chu = yd.chu_nguoi_hoi(cau_hoi, 0)         # bộ khớp cũ trả từ đã bỏ dấu («thuoc hit»): in lại chữ người hỏi gõ
    them_vao = {i: tu for i, tu in (_tra_mot_luot(con, cards, quan_the=False)[0] if con else []) if i not in khop}
    for i, them in yd.xep(cau_hoi, cards, [*khop, *them_vao], giu_het=tran > 3):
        if i in them_vao and not them["_dung_y"]:
            continue
        c = cards[i]
        src = c.get("source") if isinstance(c.get("source"), dict) else {}
        khoa = (_bo_dau(str(c.get("recommendation") or ""))[:400], str(src.get("pmid") or ""))
        if khoa in da_thay:
            if da_thay[khoa]["decision"] != c.get("decision"):
                da_thay[khoa]["_xung_dot"] = True       # cùng khuyến cáo, KHÁC quyết định: không tự chọn bản «mới hơn»
            continue
        ban = dict(c, _khop=[chu.get(x, x) for x in khop.get(i) or ()] or them["_tu"], _xung_dot=False, **them)
        ban.pop("_tu", None)
        if qua_quan_the and i in khop:
            ban["_khop_quan_the"] = True
        da_thay[khoa] = ban
        if len(ra) < tran:
            ra.append(ban)
    return ra


def _tra_mot_luot(cau_hoi: str, cards: list[dict], quan_the: bool) -> tuple[list[tuple[int, list[str]]], str]:
    """Một lượt khớp (xem `tra_chi_tiet`); `quan_the` chọn biến thể chỉ mục. Trả MỌI thẻ qua cổng: [(vị trí trong `cards`, từ khớp)]."""
    pt = _phan_tich_cau_hoi(cau_hoi)
    tk_nd = pt["tk"]
    if not tk_nd:
        return [], "khong_co"
    if pt["bo_nhap_nhang"] and len(tk_nd) < 2:
        # «dau chan» gõ trần: «chan» (chân) bị bỏ như «chẩn» ⇒ còn mỗi «dau» khớp mọi thẻ đau ngực. Câu chỉ còn MỘT token sau khi
        # bỏ từ nhập nhằng thì không đủ tin cậy để trả thẻ (phản biện 22/09: «đau chân»=khong_co nhưng «dau chan»=3 thẻ đau ngực).
        return [], "khong_co"
    ci = _dung_chi_muc(cards, quan_the=quan_the)
    idf, df, n = ci["idf"], ci["df"], max(1, len(cards))

    def _ke(cp: tuple, t: dict) -> bool:
        """Cặp `cp` kề nhau ở tiêu đề thẻ — VÀ đúng dạng có dấu khi câu hỏi ràng buộc dấu ở một vế («viêm da» ≠ «viêm đa»).
        Cặp không có bản có-dấu ở thẻ (cụm cố định đã gộp, mã định danh) thì giữ phép kiểm gấp dấu như cũ."""
        if cp not in t["cap"]:
            return False
        ra, rb = pt["cap_dau"].get(cp, (None, None))
        if ra is None and rb is None:
            return True
        if "cap_tho" not in t:
            t["cap_tho"] = _cap_co_dau(t["tieu_de_goc"])
        cac = t["cap_tho"].get(cp)
        if not cac:
            return True
        return any((ra is None or x == ra) and (rb is None or y == rb) for x, y in cac)
    folds = [t for t, _r in tk_nd]
    # NGOÀI PHẠM VI: từ đặc hiệu ≥4 ký tự KHÔNG có ở BẤT KỲ thẻ nào toàn kho (vd «dengue») ⇒ chủ đề chưa được giám sát.
    if any(len(t) >= 4 and t not in df for t in folds):
        return [], "khong_co"
    def _mo_ho(f: str) -> bool:
        """MƠ HỒ SAU KHI GẤP DẤU: kho có ≥2 dạng CÓ dấu cho fold này mà KHÔNG dạng nào áp đảo rõ rệt (dạng thứ hai chiếm
        ≥30% tổng và ≥3 lần) — «ho»→hô 22/hỗ 12/hở 8 (không áp đảo, VÀ «ho»=cough không hề có mặt) là MƠ HỒ THẬT; «hen»→
        hen 8/hẹn 2 (25%, «hen» áp đảo) KHÔNG mơ hồ — chặn cả hai như nhau sẽ mất độ phủ cho câu hỏi phổ biến nhất."""
        bt = ci["bien_the_dau"].get(f)
        if not bt or len(bt) < 2:
            return False
        top = bt.most_common()
        return top[1][1] >= 3 and top[1][1] / top[0][1] >= 0.3

    # Token ngắn (≤4 ký tự) gõ KHÔNG dấu, KHÔNG lặp lại trong câu hỏi (loại «dau dau»=«đau đầu» viết liền — lặp lại là bằng
    # chứng cụm thật), mà MƠ HỒ theo `_mo_ho` — không biết người hỏi muốn dạng nào. Nếu MỌI token nội dung của câu hỏi đều
    # mơ hồ kiểu này thì không đủ căn cứ trả thẻ nào — một dạng SAI có thể là cờ đỏ thật bị bỏ lỡ («ho ra máu» ra thẻ «HỒ sơ
    # chảy máu» của thuốc kháng đông thay vì «chưa giám sát»). Phản biện độc lập 22/09.
    # Câu CÓ gõ dấu ở chỗ khác thì chữ gõ trần chính là chữ trần («vi» trong «đái máu vi thể», không phải «vì/vị/ví»): đòi thẻ có đúng chữ đó thay vì coi là
    # mơ hồ rồi bỏ cả câu (24/12/2026: năm thẻ đái máu vi thể trong sổ mà câu «đái máu vi thể» ra «chưa giám sát»). Chỉ áp khi sổ có dạng trần ấy
    # ở tiêu đề — «dau» không bao giờ là một chữ tiếng Việt nên câu gõ nửa dấu nửa không («dau lưng») vẫn theo đường cũ.
    if pt["co_dau"]:
        tk_nd = [(f, f) if r is None and len(f) <= 4 and _mo_ho(f) and ci["bien_the_dau"][f][f] >= 3 else (f, r) for f, r in tk_nd]
    mo_ho = frozenset(f for f, r in tk_nd
                      if r is None and len(f) <= 4 and pt["so_lan"].get(f, 1) < 2 and _mo_ho(f))
    if mo_ho and set(folds) <= mo_ho:
        return [], "khong_co"
    w = {t: idf.get(t, ci["idf_toi_da"]) for t in folds}          # từ chưa từng thấy (ngắn): nặng nhất và KHÔNG thể khớp
    tong = sum(w.values())
    _neo_uu_tien = [t for t in folds if t not in mo_ho] or folds     # mỏ neo KHÔNG ưu tiên token mơ hồ (nếu còn lựa chọn khác)
    neo = max(_neo_uu_tien, key=lambda t: w[t])                     # token hiếm nhất = mỏ neo chủ đề
    # MỎ NEO QUÁ PHỔ BIẾN SAU KHI ĐÃ LOẠI TOKEN MƠ HỒ: câu hỏi có từ mơ hồ bị loại khỏi vai trò neo (như «ho» trong «ho ra
    # máu»), và token còn lại làm neo cũng QUÁ CHUNG (ngưỡng TUYỆT ĐỐI, đo trên kho thật 1.100 thẻ: «máu»/«tim»/«quan» đều
    # >150 thẻ) — không đủ căn cứ. CHỈ áp khi có mo_ho (không áp đại trà: «đau» một mình cũng >150 thẻ nhưng LÀ triệu chứng
    # chính đáng, không phải hệ quả của việc loại bỏ một token mơ hồ) — phản biện 22/09.
    if mo_ho and df.get(neo, 0) > 150:
        return [], "khong_co"
    dac_hieu = math.log((n + 1) / (0.03 * n + 0.5)) + 1.0           # idf của token có mặt ở ≤3% số thẻ
    tap_nd = set(folds)
    goc = pt["chuoi"]
    # Cặp KỀ NHAU trong câu gốc (đã bung viết tắt, GIỮ từ đệm nên không bắc cầu) mà cả hai vế đều là token nội dung.
    cap_cau = list(dict.fromkeys((a, b) for a, b in zip(goc, goc[1:]) if a in tap_nd and b in tap_nd))
    # Cặp là TỪ GHÉP khi chính cặp đó từng kề nhau ở tiêu đề ≥1 thẻ trong kho («đau đầu», «lợi tiểu», «suy giáp»). Cặp ngang
    # qua ranh giới cụm («chống đông | rung nhĩ», «dài hạn | COPD», «béo phì | semaglutide») không bao giờ kề ở kho nên không
    # bị đòi — nếu đòi thì mọi câu ghép hai cụm đều trượt.
    cap_ghep = [cp for cp in cap_cau if _la_tu_ghep(cp, ci)]
    # Cặp cách nhau MỘT từ đệm trong câu hỏi («cai THUỐC lá», «thận NHÂN tạo»): từng gặp cách-một-từ ở kho thì thẻ có cả hai vế
    # phải có chúng trong khoảng ≤2 từ — «cai … lá» rải rác («cải thiện … van ba lá») không phải «cai thuốc lá».
    cap_cach = list(dict.fromkeys((a, b) for a, x, b in zip(goc, goc[1:], goc[2:])
                                  if a in tap_nd and b in tap_nd and x not in tap_nd
                                  and ci["df_cap2"].get((a, b), 0) >= 1))
    diem: list[tuple[float, str, int, list[str], bool, bool]] = []
    gan_dat = False
    for i, (c, t) in enumerate(zip(cards, ci["the"])):
        def khop(tk: tuple, tap: set, tap_tho: set) -> bool:
            return tk[0] in tap and (tk[1] is None or tk[1] in tap_tho)
        kc = [tk for tk in tk_nd if khop(tk, t["chinh"], t["tho"])]
        kr = [tk for tk in tk_nd if tk not in kc and khop(tk, t["rec"], t["rec_tho"])]
        # PHỦ ĐỊNH: từ được TIÊU ĐỀ nêu ngay sau «không/chưa» (hoặc cách một từ nối) mà câu hỏi KHÔNG phủ định từ đó — thẻ
        # đang dùng từ này để nói ĐIỀU LOẠI TRỪ/KHÔNG LÀM, không phải chủ đề chính («…khi KHÔNG CÓ HEN» không trả lời câu hỏi
        # về HEN; «KHÔNG lọc máu» không trả lời câu hỏi về người ĐANG lọc máu). Không đối xứng: mệnh đề phủ định hợp lệ
        # của CHÍNH thuốc/can thiệp đang hỏi («KHÔNG dùng aspirin…») không bị mất vì marker đứng ngay trước từ ĐỘNG TỪ
        # («dùng»), không phải trước chủ đề, nên chủ đề vẫn giữ nguyên trong kc (phản biện 22/09).
        kc = [tk for tk in kc if not (tk[0] in t["phu_dinh"] and tk[0] not in pt["phu_dinh"])]
        # VIẾT TẮT IN HOA: đòi khớp ĐÚNG chuỗi hoa trong TIÊU ĐỀ GỐC (case-sensitive, biên từ) — phân biệt «DM» (tiếng Anh)
        # khỏi «ĐM» (động mạch, dùng chữ Đ khác D), «MI» khỏi «mì», «PSA» khỏi «PsA» (khác hoa/thường).
        kc = [tk for tk in kc if tk[0] not in pt["hoa_viet_tat"]
              or re.search(r"\b" + re.escape(pt["hoa_viet_tat"][tk[0]]) + r"\b", t["tieu_de_goc"])]
        if not kc:
            continue
        khoi_tieu_de = sum(w[tk[0]] for tk in kc)
        khoi = khoi_tieu_de + 0.6 * sum(w[tk[0]] for tk in kr)
        so_tk = len(kc) + len(kr)
        # MỎ NEO: token hiếm nhất của câu hỏi PHẢI khớp ở TIÊU ĐỀ thẻ. Đã thử hai cách nới và cả hai làm hỏng độ chính xác:
        # «≥75% mỏ neo» cho «ung thư PHỔI» ra thẻ JAKi (chỉ khớp «ung thư»); «≥3 token nặng» cho «…bảo tồn EMPAGLIFLOZIN» ra
        # thẻ suy tim EF bảo tồn không nói gì về empagliflozin. Thà «chưa giám sát» (bác sĩ tra tay) hơn thẻ sai chủ thể.
        if neo not in {tk[0] for tk in kc}:
            continue
        cov, dem, cov_tieu_de = khoi / tong, so_tk / len(tk_nd), khoi_tieu_de / tong
        if cov_tieu_de < 0.5:
            continue
        gan_dat = True                                              # đến gần: từ đây trở đi rớt = «khớp yếu», không phải «không có»
        # Ba luật «từ ghép»:
        #  (1) cặp kề nhau của câu hỏi mà CẢ HAI vế khớp ở tiêu đề thẻ này VÀ từng là từ ghép ở kho thì phải kề nhau ở tiêu
        #      đề («đái tháo đường … giai đoạn tiền lâm sàng» không phải «tiền đái tháo đường»; «suy tim … cường giáp» không
        #      phải «suy giáp»); vế không khớp thì không đòi («oxy dài hạn COPD»);
        #  (2) tiền tố đổi nghĩa (tiền/hậu) và mã định danh 1 ký tự/số («gan C», «típ 2») luôn phải kề từ đứng cạnh;
        #  (3) thẻ CHƯA khớp từ hiếm nào ở tiêu đề thì ≥1 cặp kề bất kỳ phải trùng — chặn khớp rải rác toàn từ thường.
        kc_fold = {tk[0] for tk in kc}
        # «dinh_danh» nay có CẢ hai chiều: (từ_nội_dung, mã) cho hậu tố («gan», «C») lẫn ("u", từ_cơ_quan) cho tiền tố «u» —
        # chỉ đòi khi vế THUỘC NỘI DUNG (không phải "u"/mã 1 ký tự) có mặt trong kc_fold của thẻ này.
        bat_buoc = [cp for cp in cap_ghep if cp[0] in kc_fold and cp[1] in kc_fold] + \
                   [cp for cp in cap_cau if cp[0] in _TIEN_TO_DOI_NGHIA] + \
                   [cp for cp in pt["dinh_danh"] if cp[0] in kc_fold or cp[1] in kc_fold]
        co_hiem = any(w[tk[0]] >= dac_hieu for tk in kc)              # đã khớp một từ HIẾM ở tiêu đề = tự nó nêu chủ đề
        if any(not _ke(cp, t) for cp in bat_buoc):
            continue
        if any(cp not in t["cap"] and cp not in t["cap2"] for cp in cap_cach if cp[0] in kc_fold and cp[1] in kc_fold):
            continue
        if cap_cau and not co_hiem and not any(_ke(cp, t) for cp in cap_cau):
            continue
        # TỪ GHÉP CHỈ MỘT VẾ: thẻ chỉ mang MỘT nửa của một cặp đã biết là từ ghép trong kho («giáp» của «cường giáp», «phổi»
        # của «viêm phổi»), vế kia cũng có ở câu hỏi nhưng KHÔNG khớp — trước đây chỉ áp cho câu ≤3 token nên câu dài («kháng
        # sinh viêm PHỔI» → thẻ viêm TÚI THỪA chỉ nhờ «kháng sinh» khớp) vẫn lọt (phản biện 22/09). Miễn trừ CHỈ cho cặp có
        # trong `_TU_GHEP_DONG_NGHIA` VÀ thẻ có đủ cặp đồng nghĩa đó ở tiêu đề («KHÁNG đông» trả lời «chống đông»).
        if any((cp[0] in kc_fold) != (cp[1] in kc_fold) and _TU_GHEP_DONG_NGHIA.get(cp) not in t["cap"]
               for cp in cap_ghep):
            continue
        # Câu NGẮN (≤3 token) là một cụm chủ đề: token không khớp ở tiêu đề chỉ được là từ THƯỜNG và thẻ phải khớp một từ HIẾM
        # («đau đầu MIGRAINE» → thẻ migraine không có chữ «đau» vẫn được). «huyết áp THẤP» (không từ hiếm) không được ra thẻ
        # tăng huyết áp; «CƯỜNG giáp» (token không khớp là từ hiếm) không được ra thẻ chỉ có «giáp». Câu dài mới được lệch
        # nhiều hơn (đã có phủ tiêu đề ≥50%).
        if len(tk_nd) <= 3:
            khong_khop = [tk for tk in tk_nd if tk not in kc]
            if khong_khop and (not co_hiem or any(w[tk[0]] >= dac_hieu for tk in khong_khop)):
                continue
        # ĐỐI NGHĨA: câu hỏi «hạ kali» + thẻ chỉ mang «tăng kali» = thẻ ngược chiều.
        nguoc = False
        for d, sj in cap_cau:
            for d2 in _DOI_NGUOC.get(d, ()):
                if (d2, sj) in t["cap"] and (d, sj) not in t["cap"]:
                    nguoc = True
        if nguoc:
            continue
        n_dac_hieu = sum(1 for tk in kc if w[tk[0]] >= dac_hieu)
        # (A) phủ chặt; hoặc (B) khớp ≥2 token ĐẶC HIỆU (hiếm) ở tiêu đề với phủ ≥50% — cho câu dài có chữ thừa
        # («…viêm khớp dạng thấp JAK inhibitor…» vs thẻ «JAK inhibitor: nguy cơ tim mạch…»). Một token hiếm đơn lẻ
        # («gút» + «cấp» không khớp) KHÔNG đủ — đó chính là ca thẻ lạc đề. Cả hai nhánh đòi phủ TIÊU ĐỀ ≥50%.
        dat = ((cov >= NGUONG_PHU and dem >= NGUONG_PHU) or (n_dac_hieu >= 2 and cov >= 0.5)) \
            and cov_tieu_de >= _NGUONG_TIEU_DE
        if not dat:
            continue
        cap_khop = sum(w[a] + w[b] for a, b in cap_cau if _ke((a, b), t))
        # Người gõ KHÔNG dấu («hen») khớp mọi biến thể có dấu («hen» ≠ «hẹn») — gấp dấu là cố ý cho người gõ nhanh, nên
        # không dùng làm ngưỡng loại; chỉ xếp thẻ mang ĐÚNG dạng người gõ lên trước thẻ chỉ trùng sau khi gấp dấu.
        chinh_xac = sum(0.3 * w[tk[0]] for tk in kc if tk[1] is None and tk[0] in t["tho"])
        # PHỦ TRỌN: mọi token nội dung của câu hỏi có ở tiêu đề, quần thể HOẶC nhãn lĩnh vực của thẻ.
        tron = all(khop(tk, t["chinh"] | t["qt"] | t["lv"], t["tho"] | t["qt_tho"] | t["lv_tho"]) for tk in tk_nd)
        # ĐÚNG LĨNH VỰC (chỉ có nghĩa ở lượt quần thể): token chỉ khớp nhờ QUẦN THỂ (không có ở tiêu đề gốc) cũng phải nằm
        # trong nhãn lĩnh vực — tức là bệnh CHÍNH của thẻ, không phải bệnh kèm được liệt kê trong quần thể.
        dung_lv = all(khop(tk, t["lv"], t["lv_tho"]) for tk in kc if not khop(tk, t["chinh_goc"], t["tho_goc"]))
        diem.append((khoi + cap_khop + chinh_xac, str(c.get("date_added") or ""), i, sorted({tk[0] for tk in kc + kr}),
                     tron, dung_lv))
    if not diem:
        return [], ("khop_yeu" if gan_dat else "khong_co")
    # ĐÚNG QUẦN THỂ (29/11/2026): có thẻ PHỦ TRỌN câu hỏi ở tiêu đề + quần thể thì bỏ thẻ chỉ phủ một phần — thẻ thiếu hẳn
    # một từ của câu hỏi ở cả tiêu đề lẫn quần thể thường là SAI QUẦN THỂ. Đo trên sổ thật: «COPD bạch cầu ái toan» ra 3 thẻ
    # HEN/EGPA/viêm dạ dày ái toan (không thẻ nào có «COPD» ở tiêu đề hay quần thể) và đẩy thẻ GOLD «bạch cầu ái toan định
    # hướng ICS» (quần thể «COPD đang dùng thuốc giãn phế quản…») ra khỏi top 3. Không thẻ nào phủ trọn ⇒ giữ nguyên.
    if any(x[4] for x in diem):
        diem = [x for x in diem if x[4]]
    # Lượt QUẦN THỂ: có thẻ ĐÚNG LĨNH VỰC thì bỏ thẻ chỉ nhắc chủ đề như bệnh kèm. Đo trên sổ thật: «hội chứng ruột kích thích
    # điều trị» (lượt tiêu đề rỗng vì tên bệnh chỉ ở quần thể) ra thẻ calprotectin của Crohn, GERD kháng trị, CBT mất ngủ —
    # cả ba nhắc IBS trong quần thể và MỚI hơn nên thắng khi hoà điểm — trong khi 28 thẻ nhãn «Hội chứng ruột kích thích» bị
    # đẩy ra ngoài. Không thẻ nào đúng lĩnh vực ⇒ giữ nguyên.
    if quan_the and any(x[5] for x in diem):
        diem = [x for x in diem if x[5]]
    diem.sort(key=lambda x: x[1], reverse=True)     # cùng điểm ⇒ thẻ cập nhật GẦN đây hơn trước (sắp ổn định)
    diem.sort(key=lambda x: -x[0])
    return [(x[2], x[3]) for x in diem], "khop"


def _ghi_nhat_ky_tac_dong(ket: list[dict], giay: float, loai: str = "khong_co") -> None:
    """VÒNG ĐO TÁC ĐỘNG (Tầng-2, 16/08/2026 — bác sĩ duyệt) — KHÔNG-PII TỪ GỐC.

    Chỉ ghi TRƯỜNG PHÁI SINH: id thẻ khớp / cờ miss / thời điểm / độ trễ.
    CÂU HỎI THÔ TUYỆT ĐỐI KHÔNG LƯU ở đây — câu hỏi tại điểm khám có thể chứa
    chi tiết người bệnh; log tác động không được là nơi PII rò vào. (Riêng
    nhánh miss vẫn ghi câu hỏi vào watchlist-signal như LÔ 5 đã thiết kế —
    đó là kênh khác, phục vụ bổ sung giám sát, bác sĩ đã duyệt trước.)
    Ghi hỏng không được làm hỏng câu trả lời điểm khám — nuốt lỗi CÓ CHỦ ĐÍCH."""
    try:
        p = STATE / "nhat-ky-tac-dong.jsonl"
        p.parent.mkdir(exist_ok=True)
        import datetime as _dt
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "luc": _dt.datetime.now().isoformat(timespec="seconds"),
                "khop": [c.get("id") for c in ket] if ket else [],
                "miss": not ket,
                # 'khop_yeu' = có thẻ chạm chủ đề nhưng dưới ngưỡng ⇒ có thể là câu hỏi lệch từ khoá chứ KHÔNG phải khoảng
                # trống giám sát; người tiêu thụ sổ (do_tac_dong · tu_de_xuat_viec) không được đếm chung với miss THẬT.
                "loai": loai if not ket else "khop",
                # Có thẻ hiện ra nhưng máy đã nói «chưa có thẻ trả lời đúng ý» (`khac_y`) hoặc thẻ đầu thuộc chủ đề khác (`chu_de_khac`):
                # đây là khoảng trống của SỔ, không phải lượt trả lời tốt.
                "khac_y": bool(ket) and not ket[0].get("_dung_y", True),
                "chu_de_khac": bool(ket) and not ket[0].get("_chu_de_rieng", True),
                "ms": round(giay * 1000),
            }, ensure_ascii=False) + "\n")
    except OSError:
        pass


def the_da_duyet(so: dict) -> list[dict]:
    """Thẻ được phép hiện tại điểm khám (N4): nguồn duyệt + trích dẫn đã xác minh."""
    return [c for c in so["evidence_cards"] if c.get("provenance") in NGUON_DUYET
            and str(c.get("verification_status", "")).startswith("đã xác minh")]


def _ban_moi(cau_hoi: str, cards: list[dict]) -> dict | None:
    """Dashboard hiện hành chưa vào sổ khớp câu hỏi (`ban_moi_chua_vao_so.tim`). Lỗi bất kỳ ⇒ kết quả «không đo được» — phần dẫn đường
    hỏng không được làm mất câu trả lời từ thẻ đã duyệt, và không được im lặng như «không có bản mới»."""
    try:
        import ban_moi_chua_vao_so as bm
        # Chỉ mục luôn ĐỌC ở state thật; chỉ GHI/phóng dựng nền khi lượt tra được ghi state thật (MCP và kiểm thử đổi STATE ⇒ chỉ đọc).
        kq = bm.tim(cau_hoi, cards, goc=GOC, state=GOC / "state", ghi=STATE == GOC / "state")
        kq["da_nap"] = bm.ngay_trong_so(cards)
        return kq
    except Exception as e:                # noqa: BLE001 — xem docstring
        return {"do_duoc": False, "ly_do": "%s: %s" % (type(e).__name__, str(e)[:100]), "chua_lap": 0, "ban": [], "chi_muc": {}, "da_nap": {}}


def _in_ban_moi(ban_moi: dict | None) -> None:
    if ban_moi is None:
        return
    import ban_moi_chua_vao_so as bm
    for dong in bm.dong_ban_moi(ban_moi):
        print(dong)


def _viet_nam(cau_hoi: str, ket: list[dict]) -> dict:
    """Thuốc được bảo hiểm y tế trả và hướng dẫn Bộ Y tế cho câu hỏi này (`tra_bhyt_byt.tra`). Lỗi bất kỳ ⇒ «không đo được»: phần phụ hỏng
    không được làm mất câu trả lời từ thẻ đã duyệt. Chỉ lấy tên thuốc ở thẻ trả lời ĐÚNG Ý."""
    try:
        import tra_bhyt_byt as tv
        dung = [c for c in ket if c.get("_dung_y", True)]
        ten = [str(dung[0].get("_chu_de_so") or "") or str((dung[0].get("source") or {}).get("title") or "")] if dung and isinstance(dung[0].get("source"), dict) else []
        # Chỉ lấy thuốc ở phần khuyến cáo ĐANG HIỆN: thuốc nằm sau dấu «…» in ra sẽ không rõ ở đâu tới.
        hien = [_cat(str(c.get("recommendation") or ""), 220 if i else 420) for i, c in enumerate(ket) if c.get("_dung_y", True)]
        return tv.tra(cau_hoi, hien, ten, state=GOC / "state")
    except Exception as e:                # noqa: BLE001 — xem docstring
        return {"thuoc": [], "van_ban": [], "loi": ["danh mục bảo hiểm y tế và hướng dẫn Bộ Y tế (%s)" % type(e).__name__]}


def _in_viet_nam(viet_nam: dict | None) -> None:
    if viet_nam is None:
        return
    try:
        import tra_bhyt_byt as tv
        ra = tv.dong(viet_nam)
    except Exception as e:                # noqa: BLE001 — như `_viet_nam`
        ra = ["    ⚪ KHÔNG ĐỌC ĐƯỢC danh mục bảo hiểm y tế và hướng dẫn Bộ Y tế (%s): 'chưa biết', không phải 'không có'." % type(e).__name__]
    if ra:
        print("\n".join(ra))


_TEN_Y = {"chuyen": "khi nào chuyển, dấu hiệu nguy hiểm", "sang_loc": "sàng lọc", "du_phong": "dự phòng", "dich": "mục tiêu điều trị", "theo_doi": "theo dõi",
          "tranh": "an toàn, chống chỉ định", "chan_doan": "chẩn đoán", "thay": "thuốc thay thế khi không dùng được", "ngung": "giảm liều, ngừng thuốc",
          "noi_lai": "dùng lại thuốc đã ngừng", "tap": "tập luyện", "an": "chế độ ăn", "lieu": "liều", "thuoc": "chọn thuốc", "dieu_tri": "điều trị"}


def _cat(s: str, n: int) -> str:
    """Rút gọn ở ranh giới từ, có dấu «…» — chữ bị cắt giữa chừng đọc thành khuyến cáo khác."""
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(" ,;:—–-(") + " …"


def _ten_chu_de(ten: str) -> str:
    import y_dinh_diem_kham as yd
    return _cat(re.split(r"\s+[—–]\s+", yd.bo_ngu_canh_ten(ten), maxsplit=1)[0], 90)


# Câu an toàn nằm ở phần khuyến cáo bị cắt thì phải in ra: dấu «…» không cho biết thứ bị giấu là một chống chỉ định (đo 25/12/2026: 26 thẻ, 14 thẻ «Áp dụng»).
_RE_CAU_AN_TOAN = re.compile(r"(?<!không )(?<!không có )chống chỉ định|không (?:được )?dùng|không phối hợp|tránh dùng|cấm dùng|ng[ừư]ng ngay", re.I)


def _quanh(cau: str, mau: re.Pattern, n: int = 420) -> str:
    """Câu dài thì cắt QUANH chỗ khớp: cắt từ đầu câu sẽ giấu đúng chữ cần đọc thêm một lần nữa."""
    m = mau.search(cau)
    if len(cau) <= n or not m or m.end() <= n - 40:
        return _cat(cau, n)
    dau = cau.find(" ", max(0, m.start() - n // 3)) + 1
    return "… " + _cat(cau[dau:], n)


def dong_cau_bi_cat(the: dict, hien: str, nhom: list) -> list[str]:
    """Dòng đỏ cho những câu mà phần đang hiện (`hien`) không có: câu về nhóm người bệnh được hỏi, rồi câu chống chỉ định bị cắt."""
    import y_dinh_diem_kham as yd
    ra, da_in = [], []
    for m in nhom:
        if yd.viet_cho_nhom(the, m):            # cả thẻ nói về nhóm này: không có câu nào cần kéo riêng ra
            continue
        ten = yd.NHOM_CAM_THUOC[m]
        cau = yd.cau_ve_nhom(the, m)
        moi = [x for x in cau if x not in hien]
        if moi:
            ra.append("    🔴 Về %s, thẻ ghi: «%s»" % (ten, _quanh(" ".join(moi), m)))
            da_in += moi
        elif not cau:
            ra.append("    ⚪ Thẻ này KHÔNG nói gì về %s: 'chưa biết', không phải 'dùng được'." % ten)
    if hien.endswith("…"):
        # Chỉ xét phần CHƯA hiện: câu nằm vắt qua chỗ cắt mà chữ cấm đã hiện rồi thì không in lại.
        con = " ".join(yd.tach_cau(the.get("recommendation")))[len(hien) - 2:]
        cat = [x for x in yd.tach_cau(con) if _RE_CAU_AN_TOAN.search(x) and not any(x in y for y in da_in)]
        if cat:
            ra.append("    🔴 Phần bị cắt của khuyến cáo có câu an toàn: «%s»" % _quanh(" ".join(cat), _RE_CAU_AN_TOAN))
    return ra


def dong_nhom_cam_thuoc(cau_hoi: str, ket: list[dict]) -> list[str]:
    """Câu hỏi về người mang thai hay cho con bú mà thẻ đầu viết cho người bệnh chung ⇒ nói ra trước mọi thẻ."""
    import y_dinh_diem_kham as yd
    thieu = [yd.NHOM_CAM_THUOC[m] for m in yd.nhom_cam_thuoc(cau_hoi) if ket and not yd.viet_cho_nhom(ket[0], m)]
    return ["  🔴 CÂU HỎI VỀ %s, nhưng thẻ đầu KHÔNG viết riêng cho họ. Thuốc khuyên cho người bệnh chung có thể bị cấm ở nhóm này: đọc dòng đỏ dưới thẻ và nhãn thuốc trước khi kê."
            % " VÀ ".join(x.upper() for x in thieu)] if thieu else []


def dong_chua_dung_y(cau_hoi: str, ket: list[dict]) -> list[str]:
    """Mọi lời cảnh báo đặt TRƯỚC thẻ: nhóm người bệnh dễ bị kê nhầm thuốc, rồi thẻ lạc ý hay lạc chủ đề."""
    return dong_nhom_cam_thuoc(cau_hoi, ket) + _dong_lac_y(cau_hoi, ket)


def _dong_lac_y(cau_hoi: str, ket: list[dict]) -> list[str]:
    """Lời nói thật đặt TRƯỚC thẻ khi thẻ đầu không phải câu trả lời cho điều đang hỏi; rỗng khi thẻ đầu đúng chủ đề và đúng ý.

    Hai tình huống khác nhau: (1) không thẻ nào trả lời đúng ý; (2) thẻ đầu nói đúng việc nhưng lấy từ chủ đề của bệnh khác."""
    if not ket:
        return []
    dau = ket[0]
    so = _ten_chu_de(str(dau.get("_chu_de_so") or ""))
    import y_dinh_diem_kham as yd
    if not dau.get("_dung_y", True):
        y = ", ".join(_TEN_Y[x] for x in _TEN_Y if x in yd.phan_y(cau_hoi)["y"])
        ra = ["  🟡 SỔ CHƯA CÓ THẺ TRẢ LỜI ĐÚNG ĐIỀU ĐANG HỎI%s. Các thẻ ghi «khác ý» chỉ nhắc tới từ được hỏi, đừng dùng như câu trả lời." % (" (%s)" % y if y else "")]
        return ra + (["     Sổ có chủ đề gần nhất: «%s»." % so] if so else [])
    # Câu về người mang thai hay cho con bú: thẻ viết cho họ được đưa lên đầu dù thuộc bệnh khác («tăng huyết áp thai kỳ» ra thẻ lupus), nên thẻ đúng bệnh đứng
    # sau không miễn được lời báo này.
    ten_bang = str((dau.get("source") if isinstance(dau.get("source"), dict) else {}).get("title") or "")
    nhom_la = bool(so) and any(not yd.bang_cho_nhom(ten_bang, m) for m in yd.nhom_cam_thuoc(cau_hoi))         # bảng soạn riêng cho người mang thai thì không phải bảng lạ
    if not dau.get("_chu_de_rieng", True) and (nhom_la or not any(c.get("_chu_de_rieng") and c.get("_dung_y") for c in ket)):
        nguon = dau.get("source") if isinstance(dau.get("source"), dict) else {}
        return ["  🟡 %s; thẻ đầu lấy từ chủ đề khác, «%s». Đọc tiêu đề thẻ xem có đúng người bệnh đang khám không." % (
            "Chủ đề «%s» trong sổ không có thẻ trả lời đúng ý này" % so if so else "SỔ CHƯA CÓ CHỦ ĐỀ RIÊNG cho điều đang hỏi", _ten_chu_de(str(nguon.get("title") or "")))]
    return []


def in_quick_view(cau_hoi: str, ket: list[dict], vq: set[str], giay: float, loai: str = "khong_co",
                  vq_info: dict | None = None, ghi: bool = True, tra_rut=None,
                  rut_ghi_chu: list[str] | None = None, ban_moi: dict | None = None, viet_nam: dict | None = None) -> None:
    """In kết quả tra. `ban_moi` (kết quả `_ban_moi`) chỉ DẪN ĐƯỜNG tới dashboard chưa vào sổ, không in nội dung của nó. `tra_rut` (card → dict của `provenance_ledger.trang_thai_rut_the`) mặc định None = FAIL-CLOSED:
    mọi thẻ in ⚪ «chưa kiểm rút bài» kèm một dòng đầu phiên — KHÔNG BAO GIỜ im lặng như thẻ đã kiểm và sạch."""
    if ghi:                                   # --demo KHÔNG ghi: câu mô phỏng không phải lượt tra thật, làm nhiễu số đo tác động
        _ghi_nhat_ky_tac_dong(ket, giay, loai)
    print(f"\n❓ {cau_hoi}   ({giay*1000:.0f} ms)")
    if ket and tra_rut is None:
        ly_do = "; ".join(rut_ghi_chu) if rut_ghi_chu else "thiếu nền Retraction Watch lẫn sổ xác minh"
        print(f"  ⚪ KHÔNG KIỂM ĐƯỢC RÚT BÀI ({ly_do}) — 'chưa biết', không phải 'sạch'.")
    if vq_info is not None and not vq_info.get("hop_le"):
        print(f"  ⚪ Cờ «có bản tổng hợp mới hơn» KHÔNG ĐO ĐƯỢC ({vq_info.get('ly_do')}) — 'chưa biết', không phải 'không có'."
              + (f" Chỉ hiện các cờ DƯƠNG TÍNH từ báo cáo cũ {vq_info.get('ngay')}." if vq_info.get("cu") else ""))
    elif vq_info is not None and vq_info.get("ngay"):
        print(f"  (cờ «bản tổng hợp mới hơn» theo báo cáo dò ngày {vq_info['ngay']} — {vq_info.get('nguon')})")
    if not ket:
        print("  ⛔ CHỦ ĐỀ NÀY CHƯA ĐƯỢC GIÁM SÁT (chưa có thẻ ĐÃ DUYỆT khớp đủ chủ đề) — hệ KHÔNG sinh câu trả lời thay thế.")
        if loai == "khop_yeu":
            print("     (Có thẻ GẦN chủ đề nhưng chưa đủ tin cậy nên KHÔNG hiển thị — thử hỏi ngắn hơn/đúng từ khoá thẻ, "
                  "hoặc tra tay.)")
        _in_ban_moi(ban_moi)
        _in_viet_nam(viet_nam)
        print("     Tra tay: PubMed/guideline hội chuyên khoa · phác đồ BYT (kcb.vn).")
        # Ghi tín hiệu bổ sung watchlist. `loai` tách «không có thẻ nào chạm» khỏi «có thẻ chạm nhưng dưới ngưỡng» để
        # người đọc sổ không lẫn ca thiếu-phủ thật với ca hỏi lệch từ khoá.
        if not ghi:
            print("     (chế độ --demo: không ghi sổ ứng viên watchlist)")
            return
        st = STATE / "cau-hoi-chua-giam-sat.jsonl"
        try:
            st.parent.mkdir(exist_ok=True)
            # Câu hỏi tại điểm khám có thể chứa định danh người bệnh (email, số điện thoại, dãy ≥9 số): câu nghi PII KHÔNG được
            # lưu nguyên văn — chỉ lưu dấu «đã bỏ» để vòng phản hồi vẫn đếm được lượt miss.
            nghi_pii = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+|\d{9,}|\(?\b0\d{1,2}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}\b|\b(?:\+?84)[\s.-]?\d{2,3}[\s.-]?\d{3}[\s.-]?\d{3,4}\b|\b\d{3}[\s.-]\d{3}[\s.-]\d{3,4}\b", cau_hoi or ""))
            with st.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"cau_hoi": "[đã bỏ — nghi chứa định danh người bệnh]" if nghi_pii else cau_hoi,
                                    "luc": date.today().isoformat(), "loai": loai}, ensure_ascii=False) + "\n")
            print("     → đã ghi câu hỏi làm ứng viên BỔ SUNG WATCHLIST (vòng phản hồi LÔ 5).")
        except OSError:
            print("     (không ghi được sổ ứng viên watchlist — không ảnh hưởng câu trả lời)")
        return
    # Thẻ đầu không trả lời đúng điều đang hỏi ⇒ nói ra và dẫn tới bản mới TRƯỚC, rồi mới in thẻ gần đúng.
    chua_dung = dong_chua_dung_y(cau_hoi, ket)
    if chua_dung:
        print("\n".join(chua_dung))
        _in_ban_moi(ban_moi)
    import y_dinh_diem_kham as yd
    nhom_cam = yd.nhom_cam_thuoc(cau_hoi)
    for thu_tu, c in enumerate(ket):
        src = c.get("source") if isinstance(c.get("source"), dict) else {}
        pm = src.get("pmid") or ""
        co = " 🟠 CÓ BẢN TỔNG HỢP MỚI HƠN CHƯA RÀ (quét quý)" if pm and pm in vq else ""
        # «Chưa dò» ≠ «không có cờ»: báo cáo quý chỉ dò PMID của thẻ decision='apply' (đo 21/09: 163/657 PMID) — các thẻ còn lại
        # im lặng nghĩa là CHƯA ĐƯỢC HỎI, không phải sạch.
        if not co:
            if not pm:
                # Vá 22/09/2026 (phản biện vòng 2, review:cong-rut-bai #3): thẻ KHÔNG có PMID (đo
                # 21/09: 73/1100 thẻ đã duyệt, gồm 20 decision='apply') trước đây rơi qua điều kiện
                # `if pm and ...` mà không in gì cả — trông Y HỆT một thẻ đã dò và sạch. Cơ chế quét
                # quý chỉ khoá theo PMID nên KHÔNG BAO GIỜ đối chiếu được nhóm này, bất kể lượt quét
                # nào — đây là giới hạn CẤU TRÚC, không phải "chưa tới lượt".
                co = " ⚪ KHÔNG CÓ PMID — cơ chế «bản tổng hợp mới hơn» (dò theo PMID) không áp dụng được cho thẻ này"
            elif vq_info is not None and vq_info.get("hop_le") and pm not in (vq_info.get("da_do") or set()):
                co = " ⚪ CHƯA DÒ «bản tổng hợp mới hơn» (quét quý chỉ dò thẻ 'apply')"
        rec = _cat(str(c.get("recommendation") or ""), 220 if thu_tu else 420)
        tieu_de = _cat(str(c.get("topic") or ""), 220)
        rut = _phan_loai_rut(tra_rut, c)
        dong_rut = _dong_co_rut(rut)
        if dong_rut:
            print(dong_rut)                   # cờ rút bài DƯƠNG TÍNH là dòng ĐẦU TIÊN của thẻ — chỉ hiện cờ, không ẩn thẻ
        print(f"  {'▶' if c.get('_dung_y', True) else '▷ khác ý ·'} [{str(c.get('decision') or '?').upper()}] {tieu_de}")
        if ban_moi and ban_moi.get("chi_muc"):
            import ban_moi_chua_vao_so as bm
            the_cu = bm.co_the_cu(c, ban_moi["chi_muc"], ban_moi.get("da_nap") or {})
            if the_cu:
                print(bm.dong_the_cu(the_cu))
        print(f"    Khuyến cáo: {rec}{co}")
        for dong in dong_cau_bi_cat(c, rec, nhom_cam):
            print(dong)
        if c.get("_khop"):
            print(f"    (khớp theo: {', '.join(c['_khop'])}"
                  + (" — qua QUẦN THỂ của thẻ, đọc tiêu đề trước khi dựa vào" if c.get("_khop_quan_the") else "") + ")")
        if c.get("_xung_dot"):
            print("    ⚠️ Có thẻ KHÁC quyết định cho cùng khuyến cáo — đối chiếu EBM-Dashboards/quyet-dinh-da-duyet.json "
                  "và mau-thuan-da-duyet.json trước khi dựa vào.")
        if src.get("title"):
            print(f"    Chủ đề: {_ten_chu_de(str(src['title']))}")
        print(f"    Nguồn: {src.get('agency') or src.get('title','')[:40]} · "
              f"PMID {pm or '—'} / DOI {src.get('doi') or '—'} · "
              f"thẻ cập nhật {str(c.get('date_added') or '?')[:10]} · mức {c.get('gradeLevel')}")
        if rut["muc"] == "ok_qua_han":
            print("    ⚪ lần kiểm rút bài đã quá 30 ngày — cần kiểm lại")
        elif rut["muc"] == "khong_biet":
            print("    ⚪ chưa kiểm rút bài trong 30 ngày — 'chưa biết', không phải 'chưa bị rút'")
        goi = GOC / "implementation" / f"{c.get('id')}.md"
        if goi.exists():
            print(f"    📋 Gói triển khai: implementation/{c.get('id')}.md (cờ đỏ · nhóm đặc biệt · tái khám)")
    if not chua_dung:
        _in_ban_moi(ban_moi)
    _in_viet_nam(viet_nam)
    print("    ⚠️ Cờ đỏ/nhóm đặc biệt: xem gói triển khai hoặc dashboard chủ đề. "
          "Cần bác sĩ kiểm chứng — quyết định cuối thuộc bác sĩ điều trị.")


def main() -> int:
    t0 = time.perf_counter()
    d = json.loads(LEDGER.read_text(encoding="utf-8"))
    cards = the_da_duyet(d)
    vq_info = _bao_cao_vuot_qua()
    vq = set(vq_info["pmids"])
    t_nap = time.perf_counter() - t0

    if "--demo" in sys.argv:
        cau = ["COPD đợt cấp nhiều lần có nên bộ ba ICS LABA LAMA",
               "viêm khớp dạng thấp JAK inhibitor người cao tuổi nguy cơ tim mạch",
               "sàng lọc lao tiềm ẩn trước thuốc sinh học",
               "người cao tuổi đa thuốc benzodiazepine Beers",
               "sốt xuất huyết dengue ngoại trú dấu hiệu cảnh báo"]
        print(f"NẠP {len(cards)} thẻ đã duyệt trong {t_nap*1000:.0f} ms (ngoại tuyến)")
        rut_cache: dict = {}
        for q in cau:
            t1 = time.perf_counter()
            ket, loai = tra_chi_tiet(q, cards)
            giay = time.perf_counter() - t1
            if ket and "v" not in rut_cache:          # nạp căn cứ rút bài MỘT lần, và chỉ khi có thẻ khớp
                rut_cache["v"] = dung_tra_rut_bai()
            tra_rut, rut_gc = rut_cache.get("v", (None, None))
            in_quick_view(q, ket, vq, giay, loai, vq_info, ghi=False, tra_rut=tra_rut, rut_ghi_chu=rut_gc, viet_nam=_viet_nam(q, ket))
        return 0
    la = [a for a in sys.argv[1:] if a.startswith("--") and a != "--demo"]
    if la:
        print(f"Cờ không hỗ trợ: {' '.join(la)} — chỉ có --demo. (Không ghi nhật ký; câu hỏi phải đặt trong dấu nháy.)")
        return 2
    q = " ".join(a for a in sys.argv[1:] if a != "--demo").strip()
    if not q:
        print("Cách dùng: tra_diem_kham.py \"<câu hỏi>\" | --demo")
        return 2
    t1 = time.perf_counter()
    ket, loai = tra_chi_tiet(q, cards)
    giay = time.perf_counter() - t1
    # Căn cứ rút bài (~1 giây nạp nền RW) CHỈ nạp khi có thẻ khớp — câu «chưa giám sát» không chịu thêm độ trễ.
    tra_rut, rut_gc = dung_tra_rut_bai() if ket else (None, None)
    in_quick_view(q, ket, vq, giay, loai, vq_info, tra_rut=tra_rut, rut_ghi_chu=rut_gc, ban_moi=_ban_moi(q, cards), viet_nam=_viet_nam(q, ket))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
