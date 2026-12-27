#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TÓM TẮT THỰC HÀNH TIẾNG VIỆT trong trường Abstract của từng trích dẫn EndNote (13/10/2026).

Bác sĩ yêu cầu: «Với mỗi trích dẫn đưa vào EndNote hãy đảm bảo tải toàn văn, trong phần edit của trích dẫn với mục
Abstract hãy ghi nội dung tiếng Việt tóm tắt trích dẫn đó cho thực hành lâm sàng … giúp tôi mở mỗi trích dẫn có thể
đọc nhanh chứng cứ đó».

NGUYÊN TẮC (không nới bằng cờ):
  • KHÔNG sinh nội dung y khoa mới. Khối tiếng Việt CHÉP các trường của mục dashboard đã qua cổng liêm chính
    — rút gọn được, thêm khẳng định thì không (CHAT-BRIEF-SPEC).
  • Bản ĐỌC NHANH (bác sĩ yêu cầu 13/10: «ngắn gọn và thể hiện điểm nhấn»): dòng đầu = khuyến nghị · mức chứng cứ ·
    thiết kế; ★ = tiêu đề mục (câu điểm nhấn của dashboard) kèm PICO (đối tượng · can thiệp · so sánh · kết cục, nhãn
    lệch câu hỏi); rồi Kết quả · Thực hành · An toàn · Lưu ý · Tại Việt Nam; «Đặt cạnh» ≤ 3 mục cùng câu hỏi trong chủ đề.
    Rút gọn bằng CHỌN TRƯỜNG, không cắt giữa câu (cắt câu có thể mất mệnh đề điều kiện); trường dài quá trần thì bỏ
    cả trường. Một ngữ cảnh chính (bản dashboard mới nhất); chủ đề khác chỉ nêu tên — khuyến nghị lệch nhau thì ❗.
  • Nhấn mạnh bằng NHÃN IN HOA + biểu tượng màu trong BMP (✅ ⚠️ ⛔ ⏸️ ▶️ ⭐ ❗ ℹ️) — EndNote không ghi được chữ đậm qua
    AppleScript và trường không có màu chữ (đo 13/10, xem chú thích `NHAN_DONG`).
  • Bài chỉ là TÀI LIỆU THAM KHẢO của một mục ⇒ ghi đúng vai đó; KHÔNG gán kết quả/khuyến nghị của nguồn chính
    cho bài tham khảo (gán nhầm = một khẳng định sai về bài). Dashboard không có nội dung riêng cho bài tham khảo ⇒
    «Tóm tắt MÁY» (thiết kế · PICO · kết quả) rút từ ABSTRACT GỐC, lưu ở kho riêng `EBM-Dashboards/tom-tat-abstract-vi.json`
    (ngoài git), nhãn rõ «chưa qua cổng dashboard — không phải khuyến nghị», không mức chứng cứ. Chốt cứng: mọi con số
    trong tóm tắt phải có NGUYÊN VĂN trong abstract gốc của chính bản ghi — lệch một số ⇒ không in tóm tắt đó.
    Bài KHÔNG có abstract (20/10/2026, bác sĩ cho phép): mục kho khai `"nguon": "toan_van_pmc"` thì nguồn và văn bản
    đối chiếu số là TOÀN VĂN PMC TRUY CẬP MỞ trong kho (`PMID-<n>_PMC<id>.xml`) — cùng chốt cứng; bài CÓ abstract mà khai
    nguồn này, hoặc kho không có tệp PMC đó ⇒ không in. Nhãn và dòng chân ghi rõ nguồn là toàn văn. Mở rộng 13/11/2026
    (bác sĩ: «có mở rộng cho abstract guideline»): bài CÓ abstract nhưng abstract chỉ mô tả chung, không nêu khuyến cáo,
    cũng được soạn từ toàn văn PMC khi mục kho khai lý do ở `abstract_khong_noi_dung` — nhãn ghi «abstract gốc không nêu
    nội dung khuyến cáo».
  • Nhãn giữ đúng nhãn của dashboard: «Nguồn không phân hạng» (gradeLevel 'na') KHÔNG có nghĩa là chứng cứ yếu;
    giá trị lạ ⇒ «chưa rõ», không đoán.
  • Abstract gốc (PubMed/nhà xuất bản) GIỮ NGUYÊN dưới dấu phân cách; chạy lại chỉ thay khối tiếng Việt.
    Khối không mang ngày chạy — chỉ ngày phiên bản dashboard — nên chạy lại khi dashboard không đổi là không ghi gì.
  • Mỗi khối có PMID/DOI + dòng trạng thái toàn văn + «Cần bác sĩ kiểm chứng».
  • Trước lần ghi đầu tiên của một lượt: sao lưu cơ sở dữ liệu thư viện; sao lưu hỏng ⇒ KHÔNG ghi gì.

Gọi qua `tools/nap_endnote_chu_de.py --tom-tat-vi` (riêng) hoặc tự chạy sau mỗi lượt nạp `--ap-dung`.
Cần bác sĩ kiểm chứng."""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import sqlite3
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

MO_DAU = "【EBM · ĐỌC NHANH】"
# Dấu mở đầu của MỌI dạng khối đã từng ghi (13/10: bản đầy đủ → bản đọc nhanh). Chạy lại phải nhận ra để THAY khối cũ —
# không nhận ra là coi khối cũ như abstract gốc và lồng khối mới lên trên.
MO_DAU_DA_DUNG = (MO_DAU, "【TÓM TẮT THỰC HÀNH · tiếng Việt】")
PHAN_CACH = "━━━━━━━━ ABSTRACT GỐC (nguyên văn PubMed/nhà xuất bản) ━━━━━━━━"
CHAN = "Cần bác sĩ kiểm chứng · chép từ dashboard đã qua cổng, không thêm khẳng định mới · áp dụng qua Cổng A."
NHAN_GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp",
              "na": "nguồn không phân hạng (≠ chứng cứ yếu)"}
# TRÌNH BÀY (bác sĩ 13/10: «nội dung cần nhấn mạnh hãy in đậm», «có thể hiện được màu sắc không»). Đo 13/10 trên EndNote
# 2025: `set field` chỉ nhận chữ thường, `set record contents` (XML có <style>) bị bỏ qua, sửa thẳng `text_styles` trong
# sdb.eni kích hoạt trigger dùng hàm/collation riêng của EndNote (nguy cơ hỏng chỉ mục); thanh định dạng của trường không
# có màu chữ. ⇒ Nhấn mạnh bằng NHÃN IN HOA + biểu tượng màu trong mặt phẳng cơ bản (BMP) — EndNote lưu được và hiện có màu
# trên macOS (đã nhìn thật). Ký tự ngoài BMP bị EndNote đổi thành «?» ⇒ mọi nhãn phải nằm trong BMP (có test chốt).
NHAN_QD = {"apply": "✅ ÁP DỤNG NGAY", "consider": "⚠️ CÂN NHẮC CHỌN LỌC", "notyet": "⏸️ CHƯA ĐỦ THAY ĐỔI"}
NHAN_DONG = {"diem_nhan": "⭐", "ket_qua": "▶️ KẾT QUẢ", "action": "✅ THỰC HÀNH", "safety": "⛔ AN TOÀN",
             "cho_bac_si": "⚑ VIỆC CHỜ BÁC SĨ",
             "flag": "⚠️ LƯU Ý", "vn": "▶️ TẠI VIỆT NAM", "doi_chieu": "ℹ️ ĐỐI CHIẾU VÀ LỊCH SỬ THẨM ĐỊNH", "rut": "❌ RÚT VÀ THAY", "dat_canh": "↔️ ĐẶT CẠNH TRONG CHỦ ĐỀ",
             "lech": "❗ KHUYẾN NGHỊ KHÁC NHAU GIỮA CÁC CHỦ ĐỀ", "tham_khao": "ℹ️ TÀI LIỆU THAM KHẢO BỔ TRỢ",
             "may": "ℹ️ TÓM TẮT MÁY TỪ ABSTRACT",
             "may_pmc": "ℹ️ TÓM TẮT MÁY TỪ TOÀN VĂN PMC (bài không có abstract)",
             "may_pmc_abs": "ℹ️ TÓM TẮT MÁY TỪ TOÀN VĂN PMC (abstract gốc không nêu nội dung khuyến cáo)",
             "thu_vien": "ℹ️ TÀI LIỆU TRONG THƯ VIỆN (không thuộc dashboard nào)"}
# Hậu tố tệp trong kho toàn văn → nhãn nguồn ngắn (cùng quy ước với nap_endnote_chu_de.NGUON_PDF).
NGUON_TOAN_VAN = (("_CHR", "bản quyền — dùng cá nhân"), ("_WTDM", "TDM Wiley"), ("_UPW", "truy cập mở"),
                  ("_PMC", "truy cập mở"))
# Bản ĐỌC NHANH (bác sĩ yêu cầu 13/10: «ngắn gọn, thể hiện điểm nhấn»): rút gọn bằng cách CHỌN TRƯỜNG — trường nào in ra thì
# in NGUYÊN VẸN (cắt giữa câu có thể mất mệnh đề điều kiện «ngoài thai kỳ», «nếu không chống chỉ định»). Trường dài quá
# trần thì bỏ cả trường; «Thực hành», «An toàn», «Lưu ý» luôn in nguyên vẹn.
TRAN_KET_QUA = 320
TRAN_VN = 220
TRAN_THAM_KHAO = 220
TOI_DA_CHU_DE_KHAC = 3
# Trích dẫn CHỈ là tài liệu tham khảo (bác sĩ 13/10: «hoàn thiện với các trích dẫn còn lại»): tóm tắt MÁY từ abstract gốc.
# 24/10/2026 — bác sĩ: «những chứng cứ chưa đạt chuẩn thì hãy tóm tắt tiếng việt một cách chi tiết vào phần Abstract của
# trích dẫn», chọn «Từ abstract gốc, có cổng số liệu»: thêm HẠN CHẾ và KẾT LUẬN CỦA TÁC GIẢ (cùng chốt số với các trường khác);
# tóm tắt máy in cả cho bài là MỤC CHÍNH của dashboard (dưới khối đã qua cổng, tách riêng dòng chân) và cho bài trong thư viện
# không thuộc dashboard nào (`ghi_thu_vien`).
TEP_TOM_TAT_ABS = "tom-tat-abstract-vi.json"
NHAN_TOM_TAT = (("thiet_ke", "THIẾT KẾ"), ("P", "P · ĐỐI TƯỢNG"), ("I", "I · CAN THIỆP/PHƠI NHIỄM"), ("C", "C · SO SÁNH"),
                ("O", "O · KẾT CỤC"), ("ket_qua", "KẾT QUẢ"), ("han_che", "HẠN CHẾ"),
                ("ket_luan", "KẾT LUẬN CỦA TÁC GIẢ"))
CHAN_MAY = ("Cần bác sĩ kiểm chứng · «Tóm tắt MÁY» rút từ abstract gốc bên dưới, chưa qua cổng dashboard, không phải "
            "khuyến nghị · áp dụng qua Cổng A.")
CHAN_MAY_PMC = ("Cần bác sĩ kiểm chứng · «Tóm tắt MÁY» rút từ toàn văn PMC truy cập mở (bài không có abstract), chưa qua cổng "
                "dashboard, không phải khuyến nghị · áp dụng qua Cổng A.")
CHAN_MAY_PMC_ABS = ("Cần bác sĩ kiểm chứng · «Tóm tắt MÁY» rút từ toàn văn PMC truy cập mở (abstract gốc bên dưới không nêu nội "
                    "dung khuyến cáo), chưa qua cổng dashboard, không phải khuyến nghị · áp dụng qua Cổng A.")
# NGUỒN của tóm tắt máy (20/10/2026 — bác sĩ: «cho phép tóm tắt máy từ toàn văn PMC truy cập mở khi bài không có abstract,
# giữ chốt kiểm con số so với toàn văn»). Mặc định «abstract». «toan_van_pmc» nhận khi bản ghi không có abstract, và văn bản
# đối chiếu số là JATS XML PMC trong kho — không phải bản lưu phiên Chrome (_CHR, có bản quyền) hay HTML Unpaywall.
# MỞ RỘNG 13/11/2026 (bác sĩ: «Luật tóm tắt máy: có mở rộng cho abstract guideline»): bản ghi CÓ abstract nhưng abstract chỉ là
# đoạn mô tả chung không nêu khuyến cáo (vd ADA Standards of Care, guideline của hiệp hội) cũng được soạn từ toàn văn PMC — CHỈ
# khi mục kho khai LÝ DO ở `abstract_khong_noi_dung` (không khai ⇒ vẫn từ chối như trước). Cùng chốt số so với toàn văn PMC;
# nhãn và dòng chân ghi rõ «abstract gốc không nêu nội dung»; abstract gốc vẫn giữ nguyên bên dưới dấu phân cách.
NGUON_TOM_TAT = ("abstract", "toan_van_pmc")
KHONG_ABSTRACT = "(PubMed không có abstract cho bài này)"
_TEP_PMC = re.compile(r"PMID-\d+_PMC\d+\.xml")
# KHUÔN kho tóm tắt máy (TT-08, 15/10/2026): kho do một phiên Claude soạn tay theo SKILL — khoá sai trước đó bị bỏ IM LẶNG.
# Khoá định danh: «PMID <n>» hoặc «DOI <doi chữ thường>»; trường hợp lệ: đúng các khoá của NHAN_TOM_TAT. `--mau` in khuôn này.
KHOA_TRUONG_TOM_TAT = tuple(k for k, _ in NHAN_TOM_TAT)
# Trường SIÊU DỮ LIỆU của kho (17/10/2026) — hợp lệ nhưng KHÔNG BAO GIỜ in vào EndNote:
#   `soan`   — ai/khi nào/từ nguồn nào soạn mục. 164/165 mục mang trường này từ 13/10 nên trước đó mỗi lượt nạp in hàng loạt
#              «trường lạ soan» — nhiễu che mất lỗi khuôn thật.
#   `bo_qua` — LÝ DO cố ý không tóm tắt máy (13/10: trường Abstract của bản ghi là GHI CHÚ của bác sĩ, không phải abstract
#              PubMed). Mục `bo_qua` không bao giờ in tóm tắt máy và không bị tính «chưa tóm tắt» — trước đó công cụ vẫn mời
#              phiên sau «SOẠN mục» trái với quyết định đã ghi.
#   `nguon`  — (20/10/2026) nguồn soạn: «abstract» (mặc định) hoặc «toan_van_pmc» (xem NGUON_TOM_TAT); không in nguyên văn,
#              chỉ đổi nhãn, dòng chân và văn bản đối chiếu số.
#   `abstract_khong_noi_dung` — (13/11/2026) LÝ DO abstract gốc không dùng được làm nguồn (vd «abstract guideline chỉ mô tả
#              chung, không nêu khuyến cáo»); CHỈ đi cùng «nguon»: «toan_van_pmc» và là điều kiện để bài CÓ abstract được soạn
#              từ toàn văn PMC. Không in nguyên văn.
TRUONG_SIEU_DU_LIEU = ("soan", "bo_qua", "nguon", "abstract_khong_noi_dung")
_KHOA_DINH_DANH = re.compile(r"PMID \d{1,9}|DOI 10\.\d{4,9}/\S+")
MAU_KHO_TOM_TAT = {
    "_about": ("Kho «Tóm tắt MÁY» cho trích dẫn CHỈ là tài liệu tham khảo — phiên Claude soạn từ ABSTRACT GỐC (mọi con số phải có "
               "nguyên văn trong abstract, lệch ⇒ không in). Khoá định danh «PMID <n>» hoặc «DOI <doi chữ thường>»; trường hợp lệ: "
               + ", ".join(KHOA_TRUONG_TOM_TAT) + ". Siêu dữ liệu tuỳ chọn, không bao giờ in: «soan» (ai/khi nào/từ nguồn nào "
               "soạn) và «bo_qua» (LÝ DO cố ý không tóm tắt — vd trường Abstract của bản ghi là ghi chú của bác sĩ; mục bo_qua "
               "không in tóm tắt máy, không tính «chưa tóm tắt», KHÔNG soạn đè), «nguon» («abstract» mặc định; «toan_van_pmc» "
               "cho bài không có abstract — soạn từ toàn văn PMC truy cập mở PMID-<n>_PMC<id>.xml trong kho, số đối chiếu "
               "với toàn văn đó; bài CÓ abstract chỉ khi khai thêm «abstract_khong_noi_dung» = LÝ DO abstract không nêu nội "
               "dung, vd abstract guideline chỉ mô tả chung). Khoá lạ khác bị báo lỗi, mục không có trường hợp lệ (và không "
               "bo_qua) = «chưa tóm tắt»."),
    "muc": {
        "PMID 12345678": {k: f"<{nhan.lower()} — tiếng Việt, rút từ abstract gốc>" for k, nhan in NHAN_TOM_TAT},
        "DOI 10.1000/vi-du.2026.001": {k: f"<{nhan.lower()}>" for k, nhan in NHAN_TOM_TAT},
    },
}


def _nap():
    """Công cụ nạp EndNote cùng thư mục — nạp theo đường dẫn (tools/ không phải gói Python)."""
    import importlib.util  # noqa: PLC0415
    sp = importlib.util.spec_from_file_location("_nap_endnote_tomtat", Path(__file__).resolve().parent / "nap_endnote_chu_de.py")
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def _nap_tbc():
    """Nguồn chuẩn trình bày TOÀN HỆ (06/12/2026; bác sĩ: «…phải luôn thể hiện sự đồng bộ từ hệ thống,Endnote,Obsidian…»)."""
    import importlib.util  # noqa: PLC0415
    duong = Path(__file__).resolve().parents[1] / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "trinh_bay_chuan.py"
    sp = importlib.util.spec_from_file_location("trinh_bay_chuan_endnote", duong)
    mod = importlib.util.module_from_spec(sp)
    sys.modules["trinh_bay_chuan_endnote"] = mod
    sp.loader.exec_module(mod)
    return mod


TBC = _nap_tbc()


def _chu_chuan(s) -> str:
    """Phần NỘI DUNG của một trường dashboard theo chuẩn toàn hệ — ghi chú vận hành (đặt cạnh, kiểm phiên bản, lượt vượt-qua…)
    tách khỏi nội dung (TBC.phan_doan); EndNote không ghi được chữ đậm (đo 13/10) ⇒ CHỮ HOA nhấn mạnh thành chữ thường
    (TBC.van_ban_thuong). Nhãn dòng của khối (▶️ KẾT QUẢ…) giữ in hoa như thiết kế 13/10. Các đoạn nối bằng `TBC.noi_doan` (giữ
    « · » giữa hai mệnh đề — 06/12/2026 nối bằng dấu cách từng dính «Cập nhật thông tin Không nới lỏng…»)."""
    if not isinstance(s, str) or not s.strip():
        return ""
    return TBC.noi_doan(TBC.phan_doan(s)["chinh"], TBC.van_ban_thuong)


# Trường của mục được in trong khối ĐỌC NHANH — ghi chú đối chiếu của chúng ra dòng riêng (`_dong_doi_chieu`).
TRUONG_KHOI = ("effectText", "action", "safety", "flag", "vn")


def _dong_doi_chieu(it: dict) -> list[str]:
    """Ghi chú ĐỐI CHIẾU (thẩm định máy, mức đọc nguồn, kiểm phiên bản, đặt cạnh, lịch sử…) của các trường in trong khối: TÁCH
    ra mục riêng như mọi kênh của chuẩn toàn hệ (TBC.the_muc → «Đối chiếu và lịch sử thẩm định»), KHÔNG bỏ. 06/12/2026: khối chỉ in
    phần nội dung ⇒ «Thẩm định máy trong phiên … — chưa qua người kiểm» và «Đặt cạnh ITEM-07…» biến mất khỏi EndNote — mất một lời
    nhắc minh bạch mà bác sĩ cần thấy khi đọc bản ghi."""
    ten = {TBC.ten_truong(k, it) for k in TRUONG_KHOI}
    ra = []
    for g in TBC.the_muc(it)["doi_chieu"]:
        if g.get("truong") not in ten:
            continue
        nd = _gon(TBC.noi_doan(g["noi_dung"], TBC.van_ban_thuong))
        if nd:
            ra.append(f"   – {g['nhan']} ({g['truong']}): {nd}")
    return [f"{NHAN_DONG['doi_chieu']}:"] + ra if ra else []


_GIU_CHO = {"—", "–", "-", "--", "n/a", "none"}
# EndNote KHÔNG lưu được ký tự ngoài mặt phẳng cơ bản (emoji) — đo 13/10: «🔴» đọc lại thành «?». Đổi sang nhãn chữ
# giữ nghĩa màu cảnh báo của dashboard; ký tự lạ khác ⇒ «◆» (không để EndNote tự đổi thành «?»).
_EMOJI = {"🔴": "●đỏ", "🟥": "●đỏ", "🟠": "●cam", "🟧": "●cam", "🟡": "●vàng", "🟨": "●vàng",
          "🟢": "●xanh", "🟩": "●xanh", "🔵": "●lam", "🛑": "⛔", "👤": "[bác sĩ]", "🤖": "[máy]"}
_NGOAI_BMP = re.compile(r"[\U00010000-\U0010FFFF]")


def _gon(s) -> str:
    """Chuỗi một dòng, gộp khoảng trắng; ô giữ chỗ («—», «N/A») ⇒ rỗng; emoji ngoài mặt phẳng cơ bản ⇒ chữ.
    Không cắt chữ — rút gọn bằng cách bỏ trường, không bằng cách cụt câu."""
    t = re.sub(r"\s+", " ", str(s or "")).strip()
    for e, chu in _EMOJI.items():
        t = t.replace(e, chu)
    t = _NGOAI_BMP.sub("◆", t)
    return "" if t.lower() in _GIU_CHO else t


def _ngay_dashboard(dash: Path) -> str:
    m = re.search(r"_(\d{4})(\d{2})(\d{2})$", dash.stem)
    return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else ""


def _hieu_so(e) -> str:
    """{measure, hr, ci} → «RR 0.84 (KTC 95% 0.74–0.95)». Thiếu số đo/giá trị thì bỏ — không đoán chiều."""
    if not isinstance(e, dict) or not e.get("measure") or e.get("hr") in (None, ""):
        return ""
    ci = _gon(e.get("ci"))
    return f"{_gon(e['measure'])} {e['hr']}" + (f" (KTC 95% {ci})" if ci else "")


def ngu_canh(files: list[Path], doc_data) -> dict[str, dict]:
    """{khoá: {pmid, doi, ngu_canh: [...]}} — khoá «pmid:<n>» hoặc «doi:<doi>».

    Mỗi chủ đề (khoá = tên tệp bỏ đuôi ngày) lấy ngữ cảnh từ phiên bản MỚI NHẤT. Trích dẫn chỉ còn ở phiên bản CŨ hơn
    (bản mới đã bỏ) vẫn nằm trong nhóm EndNote ⇒ vẫn có ngữ cảnh, gắn nhãn «bản dashboard cũ» — không trộn hai bản
    cho cùng một trích dẫn của cùng chủ đề."""
    nap = _nap()
    chuan_doi, khoa_chu_de, sap_xep_phien_ban = nap.chuan_doi, nap.khoa_chu_de, nap.sap_xep_phien_ban
    da_thay: dict[str, set[str]] = {}   # chủ đề → khoá trích dẫn đã có ngữ cảnh từ phiên bản mới hơn
    ra: dict[str, dict] = {}
    tap_khoa: list[set[str]] = []       # mọi tập khoá đang giữ (đổi tên khi gộp khoá «doi:» vào khoá «pmid:»)

    def gop_doi_vao_pmid(doi: str, k_pm: str) -> None:
        """Trích dẫn gặp TRƯỚC chỉ có DOI (khoá «doi:»), gặp SAU kèm PMID ⇒ một khoá «pmid:» (đo 13/10: SELECT là mục chính
        trích theo DOI ở chủ đề CKM, là tham khảo kèm PMID ở chủ đề GLP-1 — hai khoá cùng trỏ một bản ghi EndNote)."""
        cu = ra.pop(f"doi:{doi}", None)
        if cu is None:
            return
        dich = ra.setdefault(k_pm, {"pmid": k_pm.split(":", 1)[1], "doi": doi, "ngu_canh": []})
        dich["doi"] = dich["doi"] or doi
        for ngc in cu["ngu_canh"]:
            if not any(x["dashboard"] == ngc["dashboard"] and x["vai"] == ngc["vai"] and x.get("muc") == ngc.get("muc")
                       for x in dich["ngu_canh"]):
                dich["ngu_canh"].append(ngc)
        for t in tap_khoa:
            if f"doi:{doi}" in t:
                t.discard(f"doi:{doi}")
                t.add(k_pm)

    def khoa_cua(pmid, doi) -> tuple[str | None, str | None, str | None]:
        pmid = pmid if pmid and re.fullmatch(r"\d{1,9}", str(pmid)) else None
        doi = chuan_doi(doi)
        if not pmid and not doi:
            return None, None, None
        if pmid:
            if doi:
                gop_doi_vao_pmid(doi, f"pmid:{pmid}")
            return f"pmid:{pmid}", pmid, doi
        for k, v in ra.items():  # trích dẫn chỉ có DOI có thể đã gặp dưới khoá PMID ở nơi khác
            if v.get("doi") == doi:
                return k, None, doi
        return f"doi:{doi}", None, doi

    for dash in sap_xep_phien_ban([Path(f) for f in files]):
        chu_de = khoa_chu_de(dash)
        ban_cu = chu_de in da_thay
        cua_chu_de = da_thay.setdefault(chu_de, set())
        trong_ban_nay: set[str] = set()
        tap_khoa.extend(x for x in (cua_chu_de, trong_ban_nay) if not any(x is t for t in tap_khoa))
        data = doc_data(dash) or {}
        cau_hoi = _gon((data.get("meta") or {}).get("question")) or dash.stem

        def them(pmid, doi, nc: dict) -> None:
            khoa, pmid, doi = khoa_cua(pmid, doi)
            if not khoa or khoa in cua_chu_de:
                return
            trong_ban_nay.add(khoa)
            muc = ra.setdefault(khoa, {"pmid": pmid, "doi": doi, "ngu_canh": []})
            muc["pmid"] = muc["pmid"] or pmid
            muc["doi"] = muc["doi"] or doi
            if not any(x["dashboard"] == nc["dashboard"] and x["vai"] == nc["vai"] and x.get("muc") == nc.get("muc")
                       for x in muc["ngu_canh"]):
                muc["ngu_canh"].append(dict(nc, ban_cu=ban_cu))

        cac_muc = [x for x in data.get("items") or [] if isinstance(x, dict)]
        for it in cac_muc:
            chung = {"dashboard": dash.name, "ngay": _ngay_dashboard(dash), "chu_de": cau_hoi,
                     "muc": str(it.get("id") or "?"), "tieu_de": _gon(TBC.van_ban_thuong(it.get("title") or ""))}
            pm_chinh = _gon(it.get("pmid")) or None
            doi_chinh = it.get("doi")
            them(pm_chinh, doi_chinh, dict(chung, vai="muc", item=it, anh_em=cac_muc))
            for tk in it.get("references") or []:
                tk = str(tk)
                m_pm = re.search(r"PMID[:\s]*(\d{6,9})", tk)
                m_doi = re.search(r"\b(10\.\d{4,9}/[^\s\"<>]+)", tk)
                pm = m_pm.group(1) if m_pm else None
                do = m_doi.group(1) if m_doi else None
                if (pm and pm == pm_chinh) or (not pm and do and chuan_doi(do) == chuan_doi(doi_chinh)):
                    continue  # tham khảo trỏ lại chính nguồn của mục — đã có ngữ cảnh «muc»
                them(pm, do, dict(chung, vai="tham_khao", tham_khao=_gon(tk),
                                  nguon_chinh=f"PMID {pm_chinh}" if pm_chinh else (f"DOI {doi_chinh}" if doi_chinh else "—")))
        cua_chu_de |= trong_ban_nay
    return ra


_DTV = None
_NHAN_DA_PHU = None


def _dtv():
    """`doc_toan_van_co_nguoi` — NGUỒN SỰ THẬT dùng chung về độ phủ toàn văn (`bao_phu_cuc_bo`), nạp một lần."""
    global _DTV
    if _DTV is None:
        import importlib.util  # noqa: PLC0415
        sp = importlib.util.spec_from_file_location("_dtv_tom_tat", Path(__file__).resolve().parent / "doc_toan_van_co_nguoi.py")
        _DTV = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(_DTV)
    return _DTV


def _nhan_da_phu(trang_thai: str) -> str:
    """Nhãn người đọc của một trạng thái ĐÃ PHỦ — dùng chung `toan_van_theo_chu_de.NHAN_DA_PHU` (phiếu ⑦); không nạp được ⇒ mã."""
    global _NHAN_DA_PHU
    if _NHAN_DA_PHU is None:
        try:
            import importlib.util  # noqa: PLC0415
            sp = importlib.util.spec_from_file_location("_tvcd_tom_tat", Path(__file__).resolve().parent / "toan_van_theo_chu_de.py")
            m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
            _NHAN_DA_PHU = dict(m.NHAN_DA_PHU)
        except Exception:  # noqa: BLE001 — chỉ là nhãn hiển thị
            _NHAN_DA_PHU = {}
    return _NHAN_DA_PHU.get(trang_thai, trang_thai)


def trang_thai_toan_van(pmid: str | None, kho: Path | None) -> str:
    """Dòng «Toàn văn» của khối ĐỌC NHANH — theo NGUỒN SỰ THẬT `doc_toan_van_co_nguoi.bao_phu_cuc_bo` (TT-03, 15/10/2026: trước đó
    glob riêng `PMID-<n>_*` ⇒ trang giới thiệu kho lưu trữ thành «có HTML (truy cập mở)», tệp tạm `.tam-*` thành «có XML», còn bài
    bác sĩ đã đọc trực tiếp lại «CHƯA có»). Chỉ khi ĐÃ PHỦ mới xét tệp — chỉ tệp toàn văn THẬT (tên hợp lệ, HTML qua cổng nội
    dung) — để in loại PDF/HTML/XML."""
    if kho is None:
        return "chưa xét (không thấy kho)"
    if not pmid:
        return "chưa xét (không có PMID)"
    try:
        dtv = _dtv()
        t = dtv.bao_phu_cuc_bo([str(pmid)], kho)[str(pmid)]
    except Exception as e:  # noqa: BLE001 — không nạp/đo được nguồn sự thật ⇒ nói «chưa xét», không sập cả khối ĐỌC NHANH
        return f"chưa xét (không đo được độ phủ toàn văn: {type(e).__name__})"
    if t not in dtv.TRANG_THAI_DA_PHU:
        return "CHƯA có — cách lấy ở phiếu toàn văn của chủ đề (derivatives/…_toan-van.md)"
    tep = sorted(q.name for q in dtv.tep_toan_van_that(kho, str(pmid)))
    if not tep:   # đã đọc qua làn trình duyệt / bác sĩ đã đọc trực tiếp — máy KHÔNG có tệp toàn văn
        doc_sau = (kho / "doc_sau" / f"PMID-{pmid}.md").is_file()
        return _nhan_da_phu(t) + (" · có bản đọc sâu" if doc_sau else "")
    pdf = [x for x in tep if x.lower().endswith(".pdf")]
    chinh = pdf[0] if pdf else tep[0]
    nguon = next((nh for hau_to, nh in NGUON_TOAN_VAN if hau_to in chinh), "kho toàn văn")
    loai = "PDF" if pdf else ("HTML" if chinh.lower().endswith((".html", ".htm")) else "XML")
    doc_sau = (kho / "doc_sau" / f"PMID-{pmid}.md").is_file()
    return f"có {loai} ({nguon})" + (" · có bản đọc sâu" if doc_sau else "")


def _chu_de_ngan(cau_hoi: str) -> str:
    """Nhãn chủ đề ngắn — phần trước « — »/«:» đầu tiên, ≤ 70 ký tự. Đây là NHÃN nhóm, không phải khẳng định y khoa."""
    t = re.split(r"\s[—–]\s|:\s", cau_hoi or "", maxsplit=1)[0].strip() or (cau_hoi or "")
    return t if len(t) <= 70 else t[:69].rstrip() + "…"


def _ngay_so(nc: dict) -> int:
    m = re.search(r"_(\d{8})\.html?$", nc.get("dashboard") or "")
    return int(m.group(1)) if m else 0


def _nhan(bang: dict, gia_tri) -> str:
    g = str(gia_tri or "")
    return bang.get(g, f"chưa rõ («{g}»)" if g else "chưa ghi")


def _dong_nguon_goc(nc: dict) -> str:
    return (f"Chủ đề: {_chu_de_ngan(nc['chu_de'])}" + (f" · {nc['ngay']}" if nc["ngay"] else "")
            + (" (bản dashboard CŨ)" if nc.get("ban_cu") else ""))


NHAN_PICO = (("P", "ĐỐI TƯỢNG"), ("I", "CAN THIỆP/PHƠI NHIỄM"), ("C", "SO SÁNH"), ("O", "KẾT CỤC"))
# Nhãn khớp của từng thành phần PICO so với câu hỏi của chủ đề (trường `pico` của mục dashboard). «match» không in.
NHAN_KHOP = {"mis": " ⚠️ LỆCH câu hỏi của chủ đề", "partial": " (khớp một phần)", "diff": " (khác câu hỏi)",
             "gap": " (khoảng trống)"}
TOI_DA_DAT_CANH = 3
# ĐẶT CẠNH (bác sĩ yêu cầu 13/10: «so sánh với các kết quả khác»): mục KHÁC của cùng dashboard có cùng can thiệp (I) và
# kết cục (O) — máy ghép theo từ khoá PICO, CHỈ đặt cạnh, không phán chiều (luật của dat_canh_chung_cu_moi.py). Bắt buộc
# trùng I: chỉ trùng nhóm so sánh (C, vd «không dùng công cụ») từng ghép nhầm thang điểm suy tim với vắc-xin RSV (đo 13/10).
NGUONG_I, NGUONG_O, NGUONG_I_MANH = 0.25, 0.15, 0.5
_TU_DUNG = {"va", "hoac", "cua", "cho", "voi", "khong", "nhom", "benh", "nhan", "nguoi", "dieu", "tri", "cham", "soc",
            "thuong", "quy", "don", "thuan", "sau", "truoc", "trong", "ngay", "tuan", "thang", "nam", "lieu", "muc",
            "kem", "theo", "duoc", "co", "la", "mot", "cac", "tren", "duoi", "toi", "den", "tu", "khi", "neu", "dung",
            "thuoc", "so", "gia", "chuan", "hon", "it", "nhat", "lon", "nho", "the", "nay", "do", "bi", "can", "giua",
            "ve", "tai", "phat",
            # đơn vị, liều, đường dùng — đo 13/10: «mg» + «tối đa»/«dưới da» (cùng thành «da») ghép nhầm finerenone
            # (FINEARTS-HF) với semaglutide (FLOW); chúng không nói gì về CÂU HỎI nghiên cứu
            "mg", "mcg", "ml", "kg", "ug", "iu", "da", "tiem", "uong", "lan", "moi", "duong", "tinh", "nen", "dai",
            "ngan", "lien", "tuc", "dau", "hang",
            # «ức chế» là từ chung của mọi nhóm thuốc ức chế — từng ghép SGLT2i với DPP-4i (đo 13/10)
            "uc", "che"}


def _pico_tp(it: dict, k: str) -> tuple[str, str]:
    """(nội dung, nhãn khớp) của một thành phần PICO — trường là [nội dung, nhãn] hoặc chuỗi."""
    v = (it.get("pico") or {}).get(k) if isinstance(it.get("pico"), dict) else None
    if isinstance(v, (list, tuple)):
        return _gon(v[0] if v else ""), str(v[1]) if len(v) > 1 else ""
    return _gon(v), ""


def _tu_khoa(s: str) -> set[str]:
    import unicodedata  # noqa: PLC0415
    t = unicodedata.normalize("NFD", (s or "").lower()).replace("đ", "d")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return {w for w in re.findall(r"[a-z0-9]+", t) if len(w) >= 2 and not w.isdigit() and w not in _TU_DUNG}


_GIU_CHO_PICO = re.compile(r"^\(.*\b(không|chưa)\b.*\)$", re.I)


def _tk_pico(it: dict, k: str) -> set[str]:
    """Từ khoá của một thành phần PICO để GHÉP. Ô giữ chỗ «(không nêu rõ trong abstract)» ⇒ rỗng — đo 13/10: hai mục
    cùng ghi câu giữ chỗ đó bị ghép thành «cùng câu hỏi». Khi HIỂN THỊ vẫn in nguyên câu giữ chỗ (nói thật là thiếu)."""
    nd = _pico_tp(it, k)[0]
    return set() if _GIU_CHO_PICO.match(nd) else _tu_khoa(nd)


def _jac(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _ung_vien_canh(it: dict, anh_em: list[dict]) -> list[tuple[float, dict, bool]]:
    """(điểm, mục, cùng kết cục?) của mục khác cùng dashboard có cùng câu hỏi: trùng I và O, hoặc trùng I rất mạnh
    (khi đó kết cục có thể KHÁC — dòng đặt cạnh phải nói ra, không để người đọc tưởng hai bài đo cùng một thứ)."""
    tk = {k: _tk_pico(it, k) for k in "ICO"}
    ung: list[tuple[float, dict, bool]] = []
    for b in anh_em:
        if b is it or (it.get("pmid") and _gon(b.get("pmid")) == _gon(it.get("pmid"))):
            continue
        si = _jac(tk["I"], _tk_pico(b, "I"))
        so = _jac(tk["O"], _tk_pico(b, "O"))
        if (si >= NGUONG_I and so >= NGUONG_O) or si >= NGUONG_I_MANH:
            ung.append((si + so + 0.3 * _jac(tk["C"], _tk_pico(b, "C")), b, so >= NGUONG_O))
    return ung


def dat_canh(ngu_canh_muc: list[dict]) -> list[tuple[dict, bool]]:
    """Gom ứng viên đặt cạnh từ MỌI chủ đề có trích bài này làm nguồn chính (một bài có thể chỉ có «hàng xóm» cùng
    câu hỏi ở dashboard khác); khử trùng theo PMID/DOI/tiêu đề; tối đa TOI_DA_DAT_CANH, điểm cao trước."""
    tot: dict[str, tuple[float, dict, bool]] = {}
    for ngu in ngu_canh_muc:
        for diem, b, cung_o in _ung_vien_canh(ngu["item"], ngu.get("anh_em") or []):
            khoa = _gon(b.get("pmid")) or _gon(b.get("doi")) or _gon(b.get("title"))
            if khoa not in tot or diem > tot[khoa][0]:
                tot[khoa] = (diem, b, cung_o)
    return [(b, cung_o) for _, b, cung_o in sorted(tot.values(), key=lambda x: -x[0])[:TOI_DA_DAT_CANH]]


def _dong_dat_canh(b: dict, cung_o: bool = True) -> str:
    dd = f"PMID {_gon(b.get('pmid'))}" if _gon(b.get("pmid")) else (f"DOI {_gon(b.get('doi'))}" if b.get("doi") else "")
    phu = " · ".join(x for x in (dd, _nhan(NHAN_QD, b.get("decision")), f"chứng cứ: {_nhan(NHAN_GRADE, b.get('gradeLevel'))}",
                                 _hieu_so(b.get("effect"))) if x)
    o = _pico_tp(b, "O")[0]
    return f"   – {_gon(b.get('title'))} [{phu}]" + ("" if cung_o or not o else f" — kết cục khác: {o}")


def _khoi_muc(nc: dict, khac: list[dict], so_tham_khao: int) -> list[str]:
    it = nc["item"]
    thiet_ke = " ".join(x for x in (_gon(it.get("design")), _gon(it.get("dateVersion"))) if x)
    dong = [f"{MO_DAU} {_nhan(NHAN_QD, it.get('decision'))} · Chứng cứ: {_nhan(NHAN_GRADE, it.get('gradeLevel'))}"
            + (f" · {thiet_ke}" if thiet_ke else ""),
            f"{NHAN_DONG['diem_nhan']} {nc['tieu_de']}"]
    for k, nhan in NHAN_PICO:
        nd, khop = _pico_tp(it, k)
        if k == "P" and not nd:
            nd = _gon(_chu_chuan(it.get("population")))
        if nd:
            dong.append(f"   {k} · {nhan}: {TBC.van_ban_thuong(nd)}{NHAN_KHOP.get(khop, '')}")
    et = _gon(_chu_chuan(it.get("effectText")))
    ket_qua = "; ".join(x for x in (et if len(et) <= TRAN_KET_QUA else "", _hieu_so(it.get("effect"))) if x)
    if ket_qua:
        dong.append(f"{NHAN_DONG['ket_qua']}: {ket_qua}")
    for khoa in ("action", "safety", "flag"):
        v = _gon(_chu_chuan(it.get(khoa)))
        if v:
            dong.append(f"{NHAN_DONG[khoa]}: {v}")
    cho = [TBC.van_ban_thuong(x) for g in TBC.the_muc(it)["cho_bac_si"] for x in g["noi_dung"]]
    if cho:
        dong.append(f"{NHAN_DONG['cho_bac_si']}: " + _gon(" · ".join(cho)))
    vn = _gon(_chu_chuan(it.get("vn")))
    if vn and len(vn) <= TRAN_VN:
        dong.append(f"{NHAN_DONG['vn']}: {vn}")
    dong += _dong_doi_chieu(it)
    if it.get("replacementNoticePmid") or it.get("replacementNoticeDoi") or it.get("replacesPmid"):
        tb = it.get("replacementNoticePmid") or it.get("replacementNoticeDoi") or "—"
        dong.append(f"{NHAN_DONG['rut']}: bài gốc đã bị rút và thay thế (thông báo {tb}) — số liệu theo BẢN ĐÃ THAY.")
    canh = dat_canh([nc, *khac])
    if canh:
        dong.append(f"{NHAN_DONG['dat_canh']} (máy ghép theo PICO — chỉ đặt cạnh, không phán chiều):")
        dong += [_dong_dat_canh(b, cung_o) for b, cung_o in canh]
    if khac:
        if any(x["item"].get("decision") != it.get("decision") for x in khac):
            dong.append(f"{NHAN_DONG['lech']} — " + "; ".join(
                f"{_chu_de_ngan(x['chu_de'])}: {_nhan(NHAN_QD, x['item'].get('decision'))}"
                for x in [nc, *khac[:TOI_DA_CHU_DE_KHAC]]))
        else:
            dong.append("▸ Cũng dùng trong: " + "; ".join(_chu_de_ngan(x["chu_de"]) for x in khac[:TOI_DA_CHU_DE_KHAC])
                        + (f" (+{len(khac) - TOI_DA_CHU_DE_KHAC})" if len(khac) > TOI_DA_CHU_DE_KHAC else ""))
    if so_tham_khao:
        dong.append(f"▸ Còn là tài liệu tham khảo cho {so_tham_khao} mục khác")
    dong.append(_dong_nguon_goc(nc))
    return dong


def nap_tom_tat_abstract(dash: Path | None) -> dict[str, dict]:
    """Kho tóm tắt máy `<EBM-Dashboards>/tom-tat-abstract-vi.json` → {«PMID <n>» | «DOI <doi chữ thường>»: {trường}}.
    Vắng tệp ⇒ {}; tệp hỏng/sai khuôn ⇒ ValueError — người gọi báo rõ, không lặng lẽ coi như rỗng."""
    tep = dash / TEP_TOM_TAT_ABS if dash else None
    if tep is None or not tep.is_file():
        return {}
    du_lieu = json.loads(tep.read_text(encoding="utf-8"))
    muc = du_lieu.get("muc") if isinstance(du_lieu, dict) else None
    if not isinstance(muc, dict) or not all(isinstance(v, dict) for v in muc.values()):
        raise ValueError(f"{tep.name}: thiếu khoá «muc» dạng {{định danh: {{trường: nội dung}}}}")
    return muc


def kiem_kho_tom_tat(kho_tt: dict) -> list[str]:
    """Lỗi KHUÔN của kho tóm tắt máy (TT-08, 15/10/2026 — trước đó khoá sai bị bỏ IM LẶNG: `design/population` ⇒ không in, không báo
    thiếu; «thiết kế» có dấu ⇒ mất trường mà không ai biết). Khoá định danh sai dạng / DOI không chữ thường / trường lạ ⇒ một dòng
    lỗi; khuôn đúng: `python3 tools/tom_tat_endnote_vi.py --mau`."""
    loi = []
    for k, v in (kho_tt or {}).items():
        if not _KHOA_DINH_DANH.fullmatch(str(k)):
            loi.append(f"kho tóm tắt máy: khoá «{k}» sai dạng — cần «PMID <n>» hoặc «DOI <doi chữ thường>» (xem --mau)")
            continue
        if str(k).startswith("DOI ") and str(k)[4:] != str(k)[4:].lower():
            loi.append(f"kho tóm tắt máy: khoá «{k}» — DOI phải viết chữ thường (bộ đọc tra «DOI <doi chữ thường>»)")
        la = [f for f in (v or {}) if f not in KHOA_TRUONG_TOM_TAT and f not in TRUONG_SIEU_DU_LIEU]
        if la:
            loi.append(f"kho tóm tắt máy: «{k}» có trường lạ {', '.join(map(str, la))} — trường hợp lệ: "
                       + ", ".join(KHOA_TRUONG_TOM_TAT) + "; siêu dữ liệu (không in): " + ", ".join(TRUONG_SIEU_DU_LIEU)
                       + " (xem --mau)")
        if "bo_qua" in (v or {}) and not _gon(v.get("bo_qua")):
            loi.append(f"kho tóm tắt máy: «{k}» có «bo_qua» rỗng — ghi LÝ DO cố ý không tóm tắt, hoặc bỏ hẳn trường này")
        elif _bo_qua(v) and any(_gon(v.get(f)) for f in KHOA_TRUONG_TOM_TAT):
            loi.append(f"kho tóm tắt máy: «{k}» vừa «bo_qua» vừa có trường tóm tắt — mâu thuẫn; mục bo_qua KHÔNG in tóm tắt "
                       "máy (xoá bo_qua nếu bác sĩ đã đồng ý cho tóm tắt)")
        if "nguon" in (v or {}) and v.get("nguon") not in NGUON_TOM_TAT:
            loi.append(f"kho tóm tắt máy: «{k}» có «nguon» = «{v.get('nguon')}» — chỉ nhận: " + ", ".join(NGUON_TOM_TAT)
                       + " (mục này không in)")
        if "abstract_khong_noi_dung" in (v or {}):
            if not _gon(v.get("abstract_khong_noi_dung")):
                loi.append(f"kho tóm tắt máy: «{k}» có «abstract_khong_noi_dung» rỗng — ghi LÝ DO abstract gốc không nêu nội "
                           "dung, hoặc bỏ hẳn trường này")
            elif v.get("nguon") != "toan_van_pmc":
                loi.append(f"kho tóm tắt máy: «{k}» có «abstract_khong_noi_dung» nhưng «nguon» không phải «toan_van_pmc» — "
                           "trường này chỉ đi cùng nguồn toàn văn PMC")
    return loi


_SO = re.compile(r"\d+(?:\.\d+)?")

# MỌI dấu cách Unicode loại Zs trừ dấu cách thường (U+00A0, U+1680, U+2000–U+200A, U+202F, U+205F, U+3000). Viết bằng mã
# thoát, không viết ký tự trần: ký tự vô hình trong mã nguồn chính là cách U+2008 lọt khỏi lớp ký tự cũ (13/11/2026).
_DAU_CACH_UNICODE = re.compile(r"[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]")


_SME = None


def _sme():
    """`so_mu_endnote.py`: chữ vào EndNote đúng dạng số mũ, và cách đọc số có số mũ (`.SM` = `so_mu.py`), nạp một lần."""
    global _SME
    if _SME is None:
        sp = importlib.util.spec_from_file_location("_so_mu_tom_tat_vi", Path(__file__).resolve().parent / "so_mu_endnote.py")
        _SME = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(_SME)
    return _SME


def _cac_so(s: str) -> set[str]:
    """Các con số trong chuỗi. Chuẩn hoá hai cách viết của abstract: «0·85» (Lancet) → 0.85; «1,234» / «1 234» (phân
    cách hàng nghìn) → 1234. Dấu phẩy thập phân KHÔNG chuẩn hoá — tóm tắt phải chép số đúng như abstract.

    Mọi dấu cách Unicode loại Zs đổi về dấu cách thường TRƯỚC khi tách số (13/11/2026): PubMed efetch có khi dùng U+2008 /
    U+2009 / U+202F / U+00A0 làm dấu nghìn («18 152» viết bằng U+2008, PMID 35219395) trong khi EndNote lưu dấu cách
    thường — hàm chạy cho CẢ tóm tắt lẫn văn bản gốc nên hai phía luôn so cùng một dạng. Bẫy giữ nguyên có chủ ý: số 4 chữ
    số + dấu cách + số 3 chữ số bị gộp theo luật hàng nghìn (năm «2024 120» → 2024120)."""
    s = _DAU_CACH_UNICODE.sub(" ", s or "")
    s = re.sub(r"(?<=\d)[·⋅](?=\d)", ".", s)
    s = re.sub(r"(?<=\d)[, ](?=\d{3}(?!\d))", "", s)
    return set(_SO.findall(s))


def so_khong_khop(tom_tat: dict, goc: str) -> list[str]:
    """Các số có trong tóm tắt máy mà KHÔNG có nguyên văn trong abstract gốc. Rỗng mới được in tóm tắt."""
    sm = _sme().SM
    # Số in nhỏ của abstract cũng là số có trong bài: tóm tắt viết «54Fe», «10 12/L» vẫn khớp «⁵⁴Fe», «10¹²/L». Tách riêng bằng dấu cách nên «0,85²⁰»
    # cho 0,85 và 20, không bao giờ cho 0,8520.
    co = _cac_so(sm.doc_so_bai(goc)) | _cac_so(re.sub("[⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: f" {sm.ve_thuong(m[0])} ", goc or ""))
    return sorted({x for k, _ in NHAN_TOM_TAT for x in _cac_so(sm.doc_so(str(tom_tat.get(k) or ""))) if x not in co})


def _bo_qua(tt) -> bool:
    """Mục kho mang «bo_qua» có nội dung ⇒ CỐ Ý không tóm tắt máy (xem TRUONG_SIEU_DU_LIEU)."""
    return isinstance(tt, dict) and bool(_gon(tt.get("bo_qua")))


def _muc_kho(muc: dict, kho_tt: dict):
    """Mục kho tóm tắt máy của MỘT trích dẫn: tra «PMID <n>» trước, rồi «DOI <doi chữ thường>»; không có ⇒ None."""
    tt = kho_tt.get(f"PMID {muc['pmid']}") if muc.get("pmid") else None
    if tt is None and muc.get("doi"):
        tt = kho_tt.get(f"DOI {str(muc['doi']).lower()}")
    return tt


def khong_co_abstract(goc: str) -> bool:
    """Bản ghi KHÔNG có abstract: trường trống, hoặc chỉ còn dòng giữ chỗ do chính công cụ ghi ở lượt trước."""
    return chuan_dong(goc) in ("", KHONG_ABSTRACT)


def van_ban_toan_van_pmc(pmid: str | None, kho: Path | None) -> str:
    """Văn bản TOÀN VĂN PMC TRUY CẬP MỞ (JATS XML `PMID-<n>_PMC<id>.xml` trong kho, qua `tep_toan_van_that`) của MỘT PMID —
    văn bản đối chiếu số cho tóm tắt máy «toan_van_pmc». Không có tệp hợp lệ / XML hỏng ⇒ ''. Các mẩu chữ nối bằng dấu cách:
    nối liền thì «<td>12</td><td>3</td>» thành «123» — một con số không có trong bài lại được coi là khớp. Số mũ, số chú thích giữ đúng dạng."""
    if not pmid or kho is None:
        return ""
    try:
        tep = sorted(q for q in _dtv().tep_toan_van_that(kho, str(pmid)) if _TEP_PMC.fullmatch(q.name))
    except Exception:  # noqa: BLE001 — không đo được kho ⇒ coi như không có toàn văn (không in), không đoán
        return ""
    for q in tep:
        try:
            goc = ET.parse(q).getroot()
        except (ET.ParseError, OSError):
            continue
        return " ".join(_sme().SM.chu_xml(goc).split())
    return ""


def kiem_tom_tat_may(tt, goc: str, pmid: str | None = None, kho: Path | None = None) -> tuple[dict | None, list[str]]:
    """(tóm tắt máy dùng được, số lệch) cho MỘT mục kho. Mục «bo_qua» ⇒ không bao giờ in, kể cả khi lỡ có trường tóm tắt
    (mâu thuẫn — báo ở `kiem_kho_tom_tat`); mục không có trường hợp lệ ⇒ (None, []). Có số lệch văn bản đối chiếu ⇒
    (None, các số lệch): không in.

    Văn bản đối chiếu: abstract gốc của bản ghi (mặc định); mục `"nguon": "toan_van_pmc"` ⇒ toàn văn PMC truy cập mở trong
    `kho` — khi bản ghi không có abstract, hoặc (13/11/2026) bản ghi CÓ abstract mà mục khai LÝ DO ở `abstract_khong_noi_dung`
    (abstract guideline chỉ mô tả chung). Bị từ chối vì nguồn (bài có abstract mà không khai lý do, kho thiếu tệp PMC,
    «nguon» lạ) ⇒ (None, [một dòng «⛔ …»]) — fail-closed, không in."""
    if _bo_qua(tt) or not isinstance(tt, dict) or not any(_gon(tt.get(k)) for k in KHOA_TRUONG_TOM_TAT):
        return None, []
    nguon = tt.get("nguon") or "abstract"
    if nguon not in NGUON_TOM_TAT:
        return None, [f"⛔ «nguon» = «{nguon}» không hợp lệ"]
    doi_chieu = goc
    if nguon == "toan_van_pmc":
        if not khong_co_abstract(goc) and not _gon(tt.get("abstract_khong_noi_dung")):
            return None, ["⛔ bản ghi CÓ abstract — tóm tắt máy phải rút từ abstract (nguồn toàn văn PMC chỉ cho bài không có abstract,"
                          " hoặc khi mục khai lý do ở «abstract_khong_noi_dung»)"]
        doi_chieu = van_ban_toan_van_pmc(pmid, kho)
        if not doi_chieu:
            return None, ["⛔ kho không có toàn văn PMC truy cập mở (PMID-<n>_PMC<id>.xml) để đối chiếu số"]
    lech = so_khong_khop(tt, doi_chieu)
    return (None, lech) if lech else (tt, [])


def tom_tat_cho(muc: dict, kho_tt: dict, goc: str, kho: Path | None = None) -> tuple[dict | None, list[str]]:
    """(tóm tắt máy, số lệch) cho MỘT trích dẫn của dashboard. Từ 24/10/2026 áp cả cho bài là MỤC CHÍNH (trước đó chỉ bài tham
    khảo): khối dashboard đã qua cổng vẫn đứng trước, tóm tắt máy in tách riêng bên dưới với dòng chân của nó — xem
    `khoi_tieng_viet`. Luật chốt số và nguồn: `kiem_tom_tat_may`."""
    if not kho_tt:
        return None, []
    return kiem_tom_tat_may(_muc_kho(muc, kho_tt), goc, muc.get("pmid"), kho)


def _dong_may(tom_tat: dict) -> list[str]:
    """Nhãn + các trường của tóm tắt máy — một chỗ dựng cho mọi loại khối, nên chữ giống hệt nhau ở mọi nơi in."""
    nhan_may = NHAN_DONG[_loai_may(tom_tat)]
    return [f"{nhan_may} (chưa qua cổng dashboard — không phải khuyến nghị):",
            *(f"   {nhan}: {_gon(tom_tat.get(k))}" for k, nhan in NHAN_TOM_TAT if _gon(tom_tat.get(k)))]


def _loai_may(tom_tat: dict) -> str:
    """Khoá nhãn theo nguồn soạn: «may» (abstract) · «may_pmc» (toàn văn PMC, bài không có abstract) · «may_pmc_abs» (toàn
    văn PMC, abstract gốc không nêu nội dung — 13/11/2026)."""
    if tom_tat.get("nguon") != "toan_van_pmc":
        return "may"
    return "may_pmc_abs" if _gon(tom_tat.get("abstract_khong_noi_dung")) else "may_pmc"


def _chan_may(tom_tat: dict) -> str:
    return {"may": CHAN_MAY, "may_pmc": CHAN_MAY_PMC, "may_pmc_abs": CHAN_MAY_PMC_ABS}[_loai_may(tom_tat)]


def _khoi_tham_khao(nc: dict, so_khac: int, tom_tat: dict | None = None) -> list[str]:
    dong = [f"{MO_DAU} {NHAN_DONG['tham_khao']}",
            f"{NHAN_DONG['diem_nhan']} Cho mục «{nc['tieu_de']}» (nguồn chính {nc['nguon_chinh']}) — kết quả và khuyến nghị thuộc NGUỒN CHÍNH, "
            "không gán cho bài này"]
    if tom_tat:
        dong += _dong_may(tom_tat)
    if len(nc["tham_khao"]) <= TRAN_THAM_KHAO:
        dong.append(f"▸ Dashboard ghi: {nc['tham_khao']}")
    if so_khac:
        dong.append(f"▸ Cũng là tham khảo cho {so_khac} mục khác")
    dong.append(_dong_nguon_goc(nc))
    return dong


def khoi_tieng_viet(muc: dict, kho: Path | None, tom_tat: dict | None = None) -> str:
    """Khối ĐỌC NHANH cho MỘT trích dẫn (đầu ra của `ngu_canh`): một ngữ cảnh chính — bản dashboard MỚI NHẤT, không
    phải bản cũ — các chủ đề khác chỉ nêu tên; khuyến nghị lệch nhau giữa chủ đề thì nêu rõ ❗. `tom_tat` (đã qua
    `tom_tat_cho`): bài tham khảo ⇒ in trong khối tham khảo, dòng chân «Tóm tắt MÁY»; bài là MỤC CHÍNH (24/10/2026) ⇒ khối
    dashboard giữ NGUYÊN kèm dòng chân «chép từ dashboard đã qua cổng», rồi một dòng trống và tóm tắt máy với dòng chân
    riêng — hai nguồn nội dung không bao giờ dùng chung một dòng chân."""
    xep = sorted(muc["ngu_canh"], key=lambda x: (bool(x.get("ban_cu")), -_ngay_so(x)))
    chinh = [x for x in xep if x["vai"] == "muc"]
    tk = [x for x in xep if x["vai"] == "tham_khao"]
    dinh_danh = f"PMID {muc['pmid']}" if muc.get("pmid") else f"DOI {muc.get('doi')}"
    dong_dd = f"{dinh_danh} · Toàn văn: {trang_thai_toan_van(muc.get('pmid'), kho)}"
    if chinh:
        dong = [*_khoi_muc(chinh[0], chinh[1:], len(tk)), dong_dd, CHAN]
        if tom_tat:
            dong += ["", *_dong_may(tom_tat), _chan_may(tom_tat)]
    else:
        dong = [*_khoi_tham_khao(tk[0], len(tk) - 1, tom_tat), dong_dd, _chan_may(tom_tat) if tom_tat else CHAN]
    return _sme().chuan("\n".join(dong))                      # cửa ra: mọi dòng của khối đúng dạng số mũ, kể cả chữ của kho tóm tắt máy


def khoi_thu_vien(dinh_danh: str, tom_tat: dict, kho: Path | None, pmid: str | None = None) -> str:
    """Khối cho bài trong thư viện KHÔNG thuộc dashboard nào (24/10/2026): chỉ có tóm tắt máy — không mức chứng cứ, không
    khuyến nghị. Dòng đầu mang `MO_DAU` để lượt chạy lại nhận ra và THAY khối cũ (abstract gốc giữ dưới dấu phân cách)."""
    return _sme().chuan("\n".join([f"{MO_DAU} {NHAN_DONG['thu_vien']}", *_dong_may(tom_tat),
                                   f"{dinh_danh} · Toàn văn: {trang_thai_toan_van(pmid, kho)}", _chan_may(tom_tat)]))


def chuan_dong(s: str) -> str:
    """EndNote đổi \\n thành \\r khi lưu — so sánh luôn trên dạng \\n, bỏ khoảng trắng cuối."""
    return (s or "").replace("\r\n", "\n").replace("\r", "\n").strip()


def tach_goc(cu: str) -> str:
    """Abstract GỐC trong trường hiện tại: phần dưới dấu phân cách nếu đã có khối tiếng Việt, nguyên trường nếu chưa."""
    cu = chuan_dong(cu)
    if cu.startswith(MO_DAU_DA_DUNG):
        _, co, sau = cu.partition(PHAN_CACH)
        return sau.strip() if co else ""
    return cu


def ghep_abstract(cu: str, khoi: str) -> str:
    goc = tach_goc(cu)
    return f"{khoi}\n\n{PHAN_CACH}\n{goc}" if goc else f"{khoi}\n\n{PHAN_CACH}\n{KHONG_ABSTRACT}"


def _sk():
    """Mô-đun `tools/endnote_suc_khoe.py` (header nhật ký `sdb.nal`) — nạp một lần."""
    m = sys.modules.get("_sk_tom_tat_vi")
    if m is None:
        sp = importlib.util.spec_from_file_location("_sk_tom_tat_vi", Path(__file__).resolve().parent / "endnote_suc_khoe.py")
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        m = sys.modules.setdefault("_sk_tom_tat_vi", m)
    return m


GHI_CHU_GIAO_DICH_MO = (
    "Bản sao lưu này chụp lúc EndNote đang giữ một giao dịch ghi CHƯA commit (sdb.nal còn header).\n"
    "Đã chép nguyên byte sdb.eni + sdb.nal (đặt tên sdb.eni-journal — tên SQLite nhận là nhật ký nóng) rồi để SQLite CUỘN LẠI:\n"
    "sdb.eni ở đây là trạng thái ĐÃ COMMIT cuối cùng trước giao dịch, quick_check lành. Thay đổi nằm trong giao dịch dở KHÔNG có\n"
    "trong bản này (chúng chỉ nằm trong bộ nhớ EndNote / bản EndNote online nếu đã Sync). Sự cố 02–03/11/2026:\n"
    "audit/nhat-ky/2026-11-03-endnote-giao-dich-treo-cuon-lai.md\n")


def _chep_yen(sdb: Path, dich: Path) -> bool:
    """Chép nguyên byte sdb.eni. False ⇒ tệp đổi trong lúc chép (chép lại). 22/12/2026: thay `backup()` của SQLite — nó giữ khoá đọc
    trên tệp THẬT suốt lượt chép, EndNote COMMIT đúng lúc đó bị từ chối rồi treo giao dịch; mà lượt sao lưu luôn chạy sát lệnh ghi."""
    def dau():
        st = sdb.stat()
        return st.st_size, st.st_mtime_ns
    truoc = dau()
    shutil.copyfile(sdb, dich)
    return dau() == truoc


def _chep_kem_nhat_ky(sdb: Path, nal: Path, thu_muc: Path) -> bool:
    """Chép nguyên byte sdb.eni + sdb.nal → `sdb.eni` + `sdb.eni-journal`. False ⇒ tệp đổi/biến mất trong lúc chép (chép lại)."""
    def dau():
        return tuple((p.stat().st_size, p.stat().st_mtime_ns) for p in (sdb, nal))
    try:
        truoc = dau()
        shutil.copyfile(sdb, thu_muc / "sdb.eni")
        shutil.copyfile(nal, thu_muc / "sdb.eni-journal")
        return dau() == truoc
    except FileNotFoundError:  # nhật ký biến mất = giao dịch vừa commit ⇒ lượt sau sao lưu thường
        return False


def _cuon_lai_va_kiem(thu_muc: Path) -> None:
    """Mở bản sao lưu ĐỌC-GHI: SQLite thấy `sdb.eni-journal` là nhật ký nóng và CUỘN LẠI về trạng thái commit cuối (rồi tự xoá
    nhật ký). quick_check không lành / nhật ký còn đó ⇒ OSError — người gọi KHÔNG ghi gì."""
    kn = sqlite3.connect(thu_muc / "sdb.eni")
    try:
        for ten in ("ENCIN_Base", "ENCI_Base"):  # collation riêng của EndNote — bản thay thế chỉ để quick_check chạy được
            kn.create_collation(ten, lambda a, b: (a > b) - (a < b))
        kq = [r[0] for r in kn.execute("PRAGMA quick_check(20)")]
    finally:
        kn.close()
    if kq != ["ok"]:
        raise OSError(f"bản sao lưu chụp giữa giao dịch không cuộn lại lành được (quick_check: {kq[:2]})")
    if (thu_muc / "sdb.eni-journal").exists():
        raise OSError("bản sao lưu: SQLite không cuộn lại nhật ký giao dịch (sdb.eni-journal còn nguyên)")


def sao_luu_thu_vien(thu_vien: Path, dich: Path | None = None, *, so_lan: int = 3, ngu=time.sleep) -> Path:
    """Sao lưu NHẤT QUÁN cơ sở dữ liệu làm việc (`<thư viện>.Data/sdb/sdb.eni`, đọc được khi EndNote đang mở) + chép
    tệp `.enl`. Trả thư mục sao lưu. Lỗi ⇒ ném — người gọi KHÔNG được ghi gì khi chưa sao lưu được.

    Giao dịch ghi đang mở (03/11/2026): `backup()` của SQLite chỉ đọc sdb.eni — nhật ký mang tên lạ `sdb.nal` nên SQLite không
    thấy ⇒ bản sao lưu là ảnh chụp GIỮA giao dịch. Mọi bản sao lưu từ 19:01 ngày 02/11 tới chiều 03/11 đều vậy («malformed»),
    khiến một phiên kết luận nhầm «thư viện hỏng cấu trúc». Nay: có giao dịch ⇒ chép nguyên byte kèm nhật ký rồi cuộn lại
    (`_cuon_lai_va_kiem`) + `GIAO-DICH-MO.txt`; không có giao dịch trước VÀ sau, tệp không đổi lúc chép (`_chep_yen`) mới tin."""
    sdb = thu_vien.with_suffix(".Data") / "sdb" / "sdb.eni"
    if not sdb.is_file():
        raise OSError(f"không thấy cơ sở dữ liệu làm việc {sdb}")
    sk = _sk()
    goc = dich or (Path.home() / ".ebm-endnote-sao-luu")
    thu_muc = goc / f"{thu_vien.stem}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    thu_muc.mkdir(parents=True, exist_ok=False)
    giao_dich = False
    for lan in range(max(1, so_lan)):
        for duoi in ("", "-journal"):
            (thu_muc / f"sdb.eni{duoi}").unlink(missing_ok=True)
        if not sk.giao_dich_mo(thu_vien):
            # không giao dịch cả trước lẫn sau, tệp không đổi trong lúc chép ⇒ ảnh chụp nhất quán
            if _chep_yen(sdb, thu_muc / "sdb.eni") and not sk.giao_dich_mo(thu_vien):
                break
        elif _chep_kem_nhat_ky(sdb, sk.tep_nhat_ky(thu_vien), thu_muc):
            giao_dich = True
            break
        if lan + 1 < so_lan:
            ngu(0.5)
    else:
        raise OSError("sdb.eni/sdb.nal đổi liên tục trong lúc sao lưu (EndNote đang ghi) — chưa sao lưu được, thử lại sau")
    if giao_dich:
        _cuon_lai_va_kiem(thu_muc)
        (thu_muc / "GIAO-DICH-MO.txt").write_text(GHI_CHU_GIAO_DICH_MO, encoding="utf-8", newline="\n")
    if (thu_muc / "sdb.eni").stat().st_size < 4096:
        raise OSError("bản sao lưu sdb.eni rỗng bất thường")
    shutil.copy2(thu_vien, thu_muc / thu_vien.name)
    try:   # bản vừa chụp TRÙNG từng byte bản mới nhất ⇒ bỏ bản mới, trả bản cũ (cùng trạng thái thư viện)
        trung = _ban_truoc_trung_noi_dung(goc, thu_muc)
    except Exception:  # noqa: BLE001 — so sánh hỏng thì GIỮ bản mới; bỏ trùng chỉ là tiết kiệm chỗ
        trung = None
    if trung is not None:
        try:
            shutil.rmtree(thu_muc)
            thu_muc = trung
        except OSError:
            if not (thu_muc / "sdb.eni").is_file():   # xoá dở mất sdb.eni ⇒ bản cũ (trùng nội dung) mới là bản lành
                thu_muc = trung
    try:   # dọn bản cũ theo luật giữ–xoá; KHÔNG BAO GIỜ được làm lượt sao lưu này thất bại
        don_sao_luu_cu(goc, ap_dung=True)
    except Exception:  # noqa: BLE001 — mọi lỗi dọn đều bỏ qua, bản sao lưu vừa tạo mới là việc chính
        pass
    return thu_muc


KHUON_THU_MUC_SAO_LUU = re.compile(r"^.+-(\d{8})-(\d{6})$")
GIU_NGAY_SAO_LUU = 14
GIU_HET_GIO_SAO_LUU = 48
# Trần số bản của tầng ① (16/12/2026). Lúc EndNote kẹt ghi, công cụ thử ghi lặp lại và mỗi lần thử tạo một bản ~94 MB:
# 14–16/12 sinh 130 bản (74 bản riêng ngày 15/12), tầng ① «giữ MỌI bản trong 48 giờ» không có trần nên giữ hết ⇒ kho
# 13,8 GB, máy còn 28,9 GiB. Có trần: bão ghi cỡ nào thì tầng ① cũng chỉ ~10 × 94 MB, bản tràn trần rơi xuống tầng ② (mốc ngày).
GIU_TOI_DA_TRONG_GIO_SAO_LUU = 10
GIU_IT_NHAT_SAO_LUU = 5


def _ban_truoc_trung_noi_dung(goc: Path, moi: Path) -> Path | None:
    """Bản sao lưu MỚI NHẤT khác `moi` trong kho, nếu nó TRÙNG `moi` từng byte (cùng danh sách tệp, từng tệp bằng
    nhau) — tức thư viện không đổi giữa hai lần sao lưu (đo 16/12/2026: hai bản 11:44 và 11:49 cùng md5 sdb.eni).
    Không có bản trước / khác dù một byte / khác danh sách tệp (vd một bản có `GIAO-DICH-MO.txt`) ⇒ None: GIỮ bản mới.
    Chỉ so với bản mới nhất — trạng thái thư viện quay lại một bản cũ hơn vẫn được sao lưu, để còn mốc theo thời gian."""
    import filecmp

    ung_vien: list[tuple[datetime, Path]] = []
    for d in goc.iterdir():
        if d == moi or not d.is_dir():
            continue
        moc = _moc_tu_ten(d.name)
        if moc is not None and (d / "sdb.eni").is_file():
            ung_vien.append((moc, d))
    if not ung_vien:
        return None
    truoc = max(ung_vien, key=lambda x: x[0])[1]
    ten_moi = sorted(p.name for p in moi.iterdir())
    if ten_moi != sorted(p.name for p in truoc.iterdir()):
        return None
    for ten in ten_moi:
        a, b = moi / ten, truoc / ten
        if not (a.is_file() and b.is_file() and filecmp.cmp(a, b, shallow=False)):
            return None
    return truoc


def _moc_tu_ten(ten: str) -> datetime | None:
    """Mốc thời gian lấy từ ĐUÔI TÊN thư mục (`…-YYYYMMDD-HHMMSS`), KHÔNG lấy từ mtime: mtime đổi khi OneDrive tải
    lại hoặc khi chép sang máy khác, tên thì không. Không đọc được mốc ⇒ None (người gọi GIỮ, không đoán)."""
    m = KHUON_THU_MUC_SAO_LUU.match(ten)
    if not m:
        return None
    try:
        return datetime.strptime(f"{m.group(1)}-{m.group(2)}", "%Y%m%d-%H%M%S")
    except ValueError:
        return None


def _noi_cho_xoa(goc: Path) -> Path:
    """Nơi DỜI bản cũ tới: Thùng rác của người dùng (macOS `~/.Trash` — bác sĩ thấy và hoàn tác được bằng Finder);
    không có thì `<kho>/_cho-xoa/` để còn chạy trên Windows. Theo lệ `don_ban_sao_git.py`: DỜI, không xoá."""
    tr = Path.home() / ".Trash"
    return tr if tr.is_dir() else (goc / "_cho-xoa")


def don_sao_luu_cu(goc: Path | None = None, *, giu_ngay: int = GIU_NGAY_SAO_LUU,
                   giu_het_gio: int = GIU_HET_GIO_SAO_LUU, giu_it_nhat: int = GIU_IT_NHAT_SAO_LUU,
                   giu_toi_da_trong_gio: int = GIU_TOI_DA_TRONG_GIO_SAO_LUU,
                   ap_dung: bool = False, xoa_han: bool = False, bay_gio: datetime | None = None) -> dict:
    """Luật GIỮ–XOÁ cho kho sao lưu thư viện EndNote (08/11/2026).

    Mỗi lượt ghi EndNote tạo một bản ~38 MB và TRƯỚC ĐÂY không có luật nào dọn: đo 08/11/2026 kho đã
    **16,75 GB / 1570 tệp** chỉ sau 4 tuần (tháng 10: 6,37 GB · tháng 11: 10,38 GB).

    GIỮ theo BA TẦNG — kho này để CUỘN LẠI khi một lượt ghi làm hỏng thư viện, nên dày ở gần và thưa ở xa:
      ① `giu_toi_da_trong_gio` bản MỚI NHẤT trong `giu_het_gio` giờ gần nhất (cuộn lại ngay sau một lượt ghi vừa chạy);
        bản trong khung giờ mà tràn trần thì xét tiếp như tầng ② — trần thêm 16/12/2026 sau bão 130 bản / 13,8 GB;
      ② bản MỚI NHẤT của mỗi NGÀY trong `giu_ngay` ngày (phát hiện hỏng muộn vài ngày vẫn còn mốc để về);
      ③ bản MỚI NHẤT của mỗi THÁNG cũ hơn (~38 MB/tháng làm bảo hiểm — sự cố 02–03/11/2026 được cứu nhờ có sao lưu);
      + sàn `giu_it_nhat` bản mới nhất, kể cả khi đặt hạn rất ngắn.
    Đo 08/11: 308 bản → giữ ~20, thu hồi ~7 GB, mà mọi mốc cuộn lại vẫn còn.

    CHỈ xét thư mục khớp ĐÚNG khuôn `<tên>-YYYYMMDD-HHMMSS` VÀ có `sdb.eni` bên trong — kho này dùng CHUNG với các
    loại sao lưu khác (`tom-tat-abstract-vi-…json`, `thay-ban-in-p-…`), mọi thứ khác KHÔNG bị đụng tới.

    Chạy khô mặc định (`ap_dung=False`). `ap_dung=True` **DỜI vào Thùng rác**, hoàn tác được bằng Finder — chỉ
    `xoa_han=True` mới xoá hẳn (không dùng trong đường ghi tự động). Lỗi một thư mục không làm hỏng cả lượt (ghi vào
    `loi`); người gọi trong ĐƯỜNG GHI phải bọc try/except — dọn sao lưu KHÔNG BAO GIỜ được làm lượt sao lưu thất bại."""
    goc = goc or (Path.home() / ".ebm-endnote-sao-luu")
    bay_gio = bay_gio or datetime.now()
    bc: dict = {"goc": str(goc), "xet": 0, "giu": 0, "xoa": [], "byte": 0, "loi": [],
                "ap_dung": ap_dung, "xoa_han": xoa_han, "noi_cho_xoa": str(_noi_cho_xoa(goc)),
                "bo_qua_khong_khop": 0}
    if not goc.is_dir():
        return bc
    ung_vien: list[tuple[datetime, Path]] = []
    for d in sorted(goc.iterdir()):
        if not d.is_dir():
            continue
        moc = _moc_tu_ten(d.name)
        if moc is None or not (d / "sdb.eni").is_file():
            bc["bo_qua_khong_khop"] += 1
            continue
        ung_vien.append((moc, d))
    bc["xet"] = len(ung_vien)
    ung_vien.sort(key=lambda x: x[0], reverse=True)
    han_gio = bay_gio - timedelta(hours=max(0, giu_het_gio))
    han_ngay = bay_gio - timedelta(days=max(0, giu_ngay))
    giu: set[Path] = set()
    da_giu: set[str] = set()   # mốc NGÀY/THÁNG đã có bản đại diện
    so_trong_gio = 0
    for moc, d in ung_vien:    # ung_vien đã sắp MỚI NHẤT TRƯỚC ⇒ bản đầu của mỗi mốc là bản mới nhất của mốc đó
        if moc >= han_gio and so_trong_gio < max(0, giu_toi_da_trong_gio):
            giu.add(d)
            so_trong_gio += 1
        # Bản giữ ở tầng ① CŨNG đánh dấu mốc ngày của nó: mốc ngày = bản MỚI NHẤT của ngày, dù nó nằm ở tầng nào.
        # Không đánh dấu thì bản đầu tràn trần của mỗi ngày bị giữ thêm làm «mốc ngày» trùng lặp.
        khoa = moc.strftime("ngay:%Y-%m-%d") if moc >= han_ngay else moc.strftime("thang:%Y-%m")
        if khoa not in da_giu:
            da_giu.add(khoa)
            giu.add(d)
    for _moc, d in ung_vien:
        if len(giu) >= max(0, giu_it_nhat):
            break
        giu.add(d)
    for _moc, d in ung_vien:
        if d in giu:
            continue
        try:
            co = sum(x.stat().st_size for x in d.rglob("*") if x.is_file())
        except OSError:
            co = 0
        if ap_dung:
            try:
                if xoa_han:
                    shutil.rmtree(d)
                else:
                    noi = _noi_cho_xoa(goc)
                    noi.mkdir(parents=True, exist_ok=True)
                    dich = noi / d.name
                    k = 1
                    while dich.exists():        # trùng tên trong Thùng rác ⇒ thêm hậu tố, KHÔNG ghi đè
                        dich = noi / f"{d.name}~{k}"
                        k += 1
                    shutil.move(str(d), str(dich))
            except OSError as e:
                bc["loi"].append(f"{d.name}: {e}")
                continue
        bc["xoa"].append(d.name)
        bc["byte"] += co
    bc["giu"] = len(giu)
    return bc


def ghi_tom_tat(endnote, files: list[Path], *, kho: Path | None, ap_dung: bool, doc_data,
                sao_luu=None, tom_tat_abs: dict | None = None, boi_canh: list[Path] | None = None,
                bo_qua=None) -> dict:
    """Ghi khối tiếng Việt vào trường Abstract của mọi bản ghi khớp (PMID → «Accession Number», rồi DOI).

    Chạy khô (ap_dung=False): chỉ đếm. Bản ghi mà nội dung mới trùng nội dung cũ ⇒ không ghi. `tom_tat_abs` = kho
    tóm tắt máy (`nap_tom_tat_abstract`); số lệch abstract gốc của bản ghi ⇒ báo ở `tom_tat_lech_so`, không in;
    trích dẫn chỉ là tham khảo mà kho CHƯA có mục ⇒ `tham_khao_chua_tom_tat` (cần một phiên Claude soạn — máy không tự sinh).

    `boi_canh` = MỌI dashboard của thư mục. Bước ⑧ của dây chuyền chỉ nạp MỘT dashboard; dựng ngữ cảnh chỉ từ nó thì một
    bài là MỤC CHÍNH ở chủ đề khác bị ghi đè bằng khối «tham khảo», mất «Cũng dùng trong»/«Đặt cạnh» (đo 13/10: SELECT).
    Có `boi_canh` ⇒ ngữ cảnh từ toàn bộ, nhưng CHỈ GHI trích dẫn có mặt trong `files`.

    `bo_qua(pmid, doi, co_ban_ghi) -> lý do | None` (18/10/2026, `nap_endnote_chu_de.ham_bo_qua`): trích dẫn trong danh sách
    loại trừ của bác sĩ — hoặc chưa có bản ghi mà đang nằm trong thùng rác EndNote — KHÔNG ghi khối và KHÔNG vào
    `khong_co_ban_ghi` (danh sách đó mời «nạp chủ đề trước», tức mời nhập lại bài bác sĩ đã bỏ); đưa sang `bo_qua_theo_bac_si`."""
    ds = ngu_canh(sorted({*map(Path, files), *map(Path, boi_canh)}) if boi_canh else files, doc_data)
    if boi_canh:
        ten = {Path(f).name for f in files}
        ds = {k: v for k, v in ds.items() if any(x["dashboard"] in ten for x in v["ngu_canh"])}
    bc: dict = {"trich_dan": len(ds), "co_ban_ghi": 0, "khong_co_ban_ghi": [], "khong_doi": 0,
                "se_ghi": 0, "da_ghi": 0, "loi": kiem_kho_tom_tat(tom_tat_abs or {}), "sao_luu": None, "tom_tat_may": 0,
                "tom_tat_lech_so": [], "tham_khao_chua_tom_tat": [], "tham_khao_bo_qua": [], "bo_qua_theo_bac_si": []}
    theo_pm = endnote.tim_khop([v["pmid"] for v in ds.values() if v.get("pmid")], "Accession Number")
    con_doi = [v["doi"] for v in ds.values() if v.get("doi") and not theo_pm.get(v.get("pmid") or "")]
    theo_doi = endnote.tim_khop(con_doi, "DOI") if con_doi else {}
    cap: list[tuple[str, dict]] = []
    da_ma: set[str] = set()
    for v in ds.values():
        ma = theo_pm.get(v.get("pmid") or "") or theo_doi.get(v.get("doi") or "") or []
        ly_do_bo = bo_qua(v.get("pmid"), v.get("doi"), bool(ma)) if bo_qua else None
        if ly_do_bo:
            bc["bo_qua_theo_bac_si"].append(f"{'PMID ' + v['pmid'] if v.get('pmid') else 'DOI ' + str(v.get('doi'))} "
                                            f"({ly_do_bo})")
            continue
        if not ma:
            bc["khong_co_ban_ghi"].append(f"PMID {v['pmid']}" if v.get("pmid") else f"DOI {v['doi']}")
            continue
        bc["co_ban_ghi"] += 1
        for m in ma:
            if m not in da_ma:
                da_ma.add(m)
                cap.append((m, v))
    cu = endnote.doc_truong([m for m, _ in cap], "Abstract") if cap else {}
    can_ghi: list[tuple[str, str]] = []
    for m, v in cap:
        if m not in cu:
            bc["loi"].append(f"{m}: không đọc được Abstract — bỏ qua (không ghi đè thứ chưa đọc được)")
            continue
        tt, lech = tom_tat_cho(v, tom_tat_abs or {}, tach_goc(cu[m]), kho)
        if lech:
            tu_choi = [x for x in lech if x.startswith("⛔")]
            dc = ("toàn văn PMC" if (_muc_kho(v, tom_tat_abs or {}) or {}).get("nguon") == "toan_van_pmc"
                  else "abstract gốc")
            bc["tom_tat_lech_so"].append(f"{m}: " + (tu_choi[0] if tu_choi else f"số không có trong {dc} ({', '.join(lech[:5])})")
                                         + " — không in tóm tắt máy")
        bc["tom_tat_may"] += bool(tt)
        dinh_danh = f"PMID {v['pmid']}" if v.get("pmid") else f"DOI {v['doi']}"
        # «Chưa tóm tắt» = kho KHÔNG cho ra tóm tắt dùng được (vắng mục, hoặc mục không có trường hợp lệ nào — TT-08), trừ khi
        # mục có mà lệch số (đã báo ở tom_tat_lech_so). Trước đó chỉ xét khoá định danh có mặt ⇒ mục khoá sai lọt khỏi cả hai danh sách.
        # Mục kho «bo_qua» (cố ý không tóm tắt — 17/10/2026) sang danh sách riêng: không mời phiên sau soạn đè quyết định đã ghi.
        if (tom_tat_abs is not None and tt is None and not lech
                and not any(x["vai"] == "muc" for x in v["ngu_canh"])):
            ds_ra = "tham_khao_bo_qua" if _bo_qua(_muc_kho(v, tom_tat_abs)) else "tham_khao_chua_tom_tat"
            if dinh_danh not in bc[ds_ra]:
                bc[ds_ra].append(dinh_danh)
        moi = ghep_abstract(cu[m], khoi_tieng_viet(v, kho, tt))
        if chuan_dong(moi) == chuan_dong(cu[m]):
            bc["khong_doi"] += 1
        else:
            can_ghi.append((m, moi))
    bc["se_ghi"] = len(can_ghi)
    if not ap_dung or not can_ghi:
        return bc
    bc["sao_luu"] = str((sao_luu or (lambda: sao_luu_thu_vien(endnote.thu_vien)))())
    for i in range(0, len(can_ghi), 25):
        for m, loi in endnote.ghi_truong(can_ghi[i:i + 25], "Abstract").items():
            if loi:
                bc["loi"].append(f"{m}: {loi}")
            else:
                bc["da_ghi"] += 1
    return bc


def ghi_thu_vien(endnote, *, dashboards: list[Path], kho: Path | None, ap_dung: bool, doc_data, tom_tat_abs: dict,
                 sao_luu=None, bo_qua=None) -> dict:
    """Ghi tóm tắt máy cho bài trong thư viện KHÔNG thuộc dashboard nào (24/10/2026 — bác sĩ: chứng cứ chưa đạt chuẩn thì
    tóm tắt tiếng Việt chi tiết vào Abstract). Chỉ xét mục CÓ trong kho `tom_tat_abs`; mục có định danh nằm trong bất kỳ
    dashboard nào thuộc `ghi_tom_tat` (khối dashboard thắng) ⇒ bỏ qua ở đây. Số lệch / nguồn bị từ chối ⇒ KHÔNG ghi bản ghi
    đó (khối cũ giữ nguyên). `bo_qua(pmid, doi, co_ban_ghi)` như `ghi_tom_tat` (danh sách loại trừ của bác sĩ, thùng rác).
    Chạy khô (ap_dung=False): chỉ đếm. Ghi: sao lưu trước, ghi từng lô 25 bản ghi rồi đọc lại."""
    ds = ngu_canh(sorted(map(Path, dashboards)), doc_data) if dashboards else {}
    co_pm = {str(v["pmid"]) for v in ds.values() if v.get("pmid")}
    co_doi = {str(v["doi"]).lower() for v in ds.values() if v.get("doi")}
    bc: dict = {"muc_kho": 0, "thuoc_dashboard": 0, "co_ban_ghi": 0, "khong_co_ban_ghi": [], "khong_doi": 0, "se_ghi": 0,
                "da_ghi": 0, "loi": kiem_kho_tom_tat(tom_tat_abs or {}), "sao_luu": None, "tom_tat_lech_so": [],
                "bo_qua_theo_bac_si": [], "bo_qua_kho": 0}
    theo_pm: dict[str, dict] = {}
    theo_doi: dict[str, dict] = {}
    for k, tt in (tom_tat_abs or {}).items():
        if _bo_qua(tt):
            bc["bo_qua_kho"] += 1
            continue
        loai, _, gt = str(k).partition(" ")
        if loai == "PMID":
            if gt in co_pm:
                bc["thuoc_dashboard"] += 1
                continue
            theo_pm[gt] = tt
        elif loai == "DOI":
            if gt.lower() in co_doi:
                bc["thuoc_dashboard"] += 1
                continue
            theo_doi[gt.lower()] = tt
    bc["muc_kho"] = len(theo_pm) + len(theo_doi)
    ma_pm = endnote.tim_khop(list(theo_pm), "Accession Number") if theo_pm else {}
    ma_doi = endnote.tim_khop(list(theo_doi), "DOI") if theo_doi else {}
    cap: list[tuple[str, str, str | None, str | None, dict]] = []
    da_ma: set[str] = set()
    for nguon, bang, ma_bang in (("PMID", theo_pm, ma_pm), ("DOI", theo_doi, ma_doi)):
        for gt, tt in bang.items():
            ma = ma_bang.get(gt) or []
            pmid, doi = (gt, None) if nguon == "PMID" else (None, gt)
            ly_do = bo_qua(pmid, doi, bool(ma)) if bo_qua else None
            if ly_do:
                bc["bo_qua_theo_bac_si"].append(f"{nguon} {gt} ({ly_do})")
                continue
            if not ma:
                bc["khong_co_ban_ghi"].append(f"{nguon} {gt}")
                continue
            bc["co_ban_ghi"] += 1
            for m in ma:
                if m not in da_ma:
                    da_ma.add(m)
                    cap.append((m, f"{nguon} {gt}", pmid, doi, tt))
    cu = endnote.doc_truong([m for m, *_ in cap], "Abstract") if cap else {}
    can_ghi: list[tuple[str, str]] = []
    for m, dinh_danh, pmid, _doi, tt in cap:
        if m not in cu:
            bc["loi"].append(f"{m}: không đọc được Abstract — bỏ qua (không ghi đè thứ chưa đọc được)")
            continue
        dung, lech = kiem_tom_tat_may(tt, tach_goc(cu[m]), pmid, kho)
        if dung is None:
            if lech:
                tu_choi = [x for x in lech if x.startswith("⛔")]
                bc["tom_tat_lech_so"].append(f"{m} ({dinh_danh}): " + (tu_choi[0] if tu_choi else
                                             f"số không có trong văn bản đối chiếu ({', '.join(lech[:5])})") + " — không ghi")
            continue
        moi = ghep_abstract(cu[m], khoi_thu_vien(dinh_danh, dung, kho, pmid))
        if chuan_dong(moi) == chuan_dong(cu[m]):
            bc["khong_doi"] += 1
        else:
            can_ghi.append((m, moi))
    bc["se_ghi"] = len(can_ghi)
    if not ap_dung or not can_ghi:
        return bc
    bc["sao_luu"] = str((sao_luu or (lambda: sao_luu_thu_vien(endnote.thu_vien)))())
    for i in range(0, len(can_ghi), 25):
        for m, loi in endnote.ghi_truong(can_ghi[i:i + 25], "Abstract").items():
            if loi:
                bc["loi"].append(f"{m}: {loi}")
            else:
                bc["da_ghi"] += 1
    return bc


def main(argv: list[str] | None = None) -> int:
    """Cửa dòng lệnh nhỏ (TT-08, 15/10/2026): `--mau` in khuôn kho `tom-tat-abstract-vi.json` cho phiên Claude soạn; `--kiem <tệp>`
    kiểm khuôn một kho đã có (mã 0 đạt · 1 có lỗi khuôn · 2 không đọc được). Ghi vào EndNote đi qua `nap_endnote_chu_de.py`."""
    import argparse  # noqa: PLC0415
    import sys  # noqa: PLC0415
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Tóm tắt thực hành tiếng Việt cho EndNote — khuôn kho tóm tắt máy")
    nhom = ap.add_mutually_exclusive_group(required=True)
    nhom.add_argument("--mau", action="store_true", help=f"in khuôn JSON hợp lệ của kho {TEP_TOM_TAT_ABS}")
    nhom.add_argument("--kiem", type=Path, metavar="THU_MUC_HOAC_TEP",
                      help=f"kiểm khuôn kho {TEP_TOM_TAT_ABS} (thư mục EBM-Dashboards hoặc chính tệp)")
    nhom.add_argument("--don-sao-luu", action="store_true",
                      help=f"dọn kho sao lưu thư viện EndNote theo luật giữ–xoá ba tầng ({GIU_TOI_DA_TRONG_GIO_SAO_LUU} bản "
                           f"mới nhất trong {GIU_HET_GIO_SAO_LUU}h "
                           f"+ mốc mỗi ngày trong {GIU_NGAY_SAO_LUU} ngày + mốc mỗi tháng cũ + sàn {GIU_IT_NHAT_SAO_LUU}); "
                           "chạy khô nếu không có --ap-dung")
    ap.add_argument("--giu-ngay", type=int, default=GIU_NGAY_SAO_LUU, metavar="N",
                    help=f"số ngày giữ bản MỚI NHẤT của mỗi ngày — tầng ② (mặc định {GIU_NGAY_SAO_LUU})")
    ap.add_argument("--giu-gio", type=int, default=GIU_HET_GIO_SAO_LUU, metavar="H",
                    help=f"khung giờ của tầng ① — giữ tới --toi-da-trong-gio bản mới nhất (mặc định {GIU_HET_GIO_SAO_LUU})")
    ap.add_argument("--toi-da-trong-gio", type=int, default=GIU_TOI_DA_TRONG_GIO_SAO_LUU, metavar="N",
                    help=f"trần số bản giữ trong khung --giu-gio (mặc định {GIU_TOI_DA_TRONG_GIO_SAO_LUU})")
    ap.add_argument("--ap-dung", action="store_true",
                    help="thật sự dọn: DỜI bản cũ vào Thùng rác (hoàn tác được); chỉ dùng với --don-sao-luu")
    ap.add_argument("--xoa-han", action="store_true",
                    help="xoá HẲN thay vì dời vào Thùng rác (không hoàn tác được)")
    a = ap.parse_args(argv)
    if a.don_sao_luu:
        bc = don_sao_luu_cu(giu_ngay=a.giu_ngay, giu_het_gio=a.giu_gio, giu_toi_da_trong_gio=a.toi_da_trong_gio,
                            ap_dung=a.ap_dung, xoa_han=a.xoa_han)
        gb = bc["byte"] / 1073741824
        print(f"Kho: {bc['goc']}")
        print(f"  xét {bc['xet']} bản sao lưu thư viện · giữ {bc['giu']} · "
              f"{('ĐÃ XOÁ HẲN' if bc['xoa_han'] else 'ĐÃ DỜI') if bc['ap_dung'] else 'sẽ dọn'} "
              f"{len(bc['xoa'])} · thu hồi {gb:.2f} GB")
        if bc["ap_dung"] and not bc["xoa_han"] and bc["xoa"]:
            print(f"  → đã dời vào {bc['noi_cho_xoa']} — dung lượng trả lại khi bác sĩ dọn Thùng rác")
        if bc["bo_qua_khong_khop"]:
            print(f"  bỏ qua {bc['bo_qua_khong_khop']} mục không phải sao lưu thư viện (không đụng tới)")
        for x in bc["loi"]:
            print(f"  ✗ {x}")
        if not bc["ap_dung"] and bc["xoa"]:
            print("  → chạy thật: thêm --ap-dung")
        return 1 if bc["loi"] else 0
    if a.mau:
        print(json.dumps(MAU_KHO_TOM_TAT, ensure_ascii=False, indent=2))
        return 0
    thu_muc = a.kiem if a.kiem.is_dir() else a.kiem.parent
    if not (thu_muc / TEP_TOM_TAT_ABS).is_file():
        print(f"⚪ KHÔNG ĐO ĐƯỢC — không thấy {thu_muc / TEP_TOM_TAT_ABS}")
        return 2
    try:
        kho_tt = nap_tom_tat_abstract(thu_muc)
    except (OSError, ValueError) as e:
        print(f"✗ {TEP_TOM_TAT_ABS} không đọc được: {e}")
        return 2
    loi = kiem_kho_tom_tat(kho_tt)
    bo = [k for k, v in kho_tt.items() if _bo_qua(v)]
    rong = [k for k, v in kho_tt.items() if not _bo_qua(v) and not any(_gon(v.get(f)) for f in KHOA_TRUONG_TOM_TAT)]
    for x in loi:
        print(f"✗ {x}")
    for k in rong:
        print(f"🟡 «{k}»: không có trường hợp lệ nào có nội dung — tính là «chưa tóm tắt»")
    print(f"{'✓' if not loi else '✗'} {len(kho_tt)} mục · {len(loi)} lỗi khuôn · {len(rong)} mục rỗng · {len(bo)} mục cố ý "
          "bỏ qua (bo_qua). Cần bác sĩ kiểm chứng.")
    return 1 if loi else 0


if __name__ == "__main__":
    raise SystemExit(main())
