#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BẢN SAO ĐỌC MỘT CHIỀU của kho chứng cứ sang Obsidian — 01/12/2026.

Bác sĩ giao: «Hoàn thiện vấn đề kết nối Obsidian … giúp hệ thống nghiên cứu y khoa và cập nhật chứng cứ y khoa ngày
càng hoàn thiện hơn». Công cụ này dựng một VAULT SINH TỰ ĐỘNG từ các dashboard chứng cứ ĐÃ QUA CỔNG, để bác sĩ đọc bằng
liên kết ngược (backlink) và đồ thị — thứ mà 249 trang HTML rời nhau không cho thấy.

GIÁ TRỊ THẬT (đo 01/12/2026 bằng chính công cụ này trên kho sống: 249 dashboard, 247 được xuất — 2 bị loại vì là bản giả/mẫu hoặc công cụ, liệt kê ở «Không xuất»)
  • 247 bản dashboard = 117 CHỦ ĐỀ (lát cắt: cùng tên bỏ ngày) + 130 bản cũ nối tiếp. 2550 hồ sơ nguồn (PMID/DOI); 274 nguồn được
    bản HIỆN HÀNH của ≥ 2 chủ đề cùng trích. Trong đó 139 nguồn mang `decision` hoặc `gradeLevel` (không kể `na`) KHÁC nhau giữa
    các bản hiện hành: 111 khác `decision`, 73 khác mức chứng cứ (45 khác cả hai); thêm 10 nguồn chỉ đổi qua các bản cập nhật
    (bản hiện hành không còn lệch). Không trang HTML nào cho thấy điều đó; ghi chú «04 Bằng chứng/PMID n» đặt các bản cạnh nhau
    (luật CLAUDE.md §6: hai bản ngược nhau ⇒ chỉ ĐẶT CẠNH, không đoán bên nào đúng, không đổi `decision`). Số đo thay đổi theo
    kho — chạy lại công cụ để có số mới. (Bản đầu của công cụ này từng báo «1384 nguồn ≥ 2 chủ đề / 149 lệch» vì đếm cả bản cũ
    của cùng một chủ đề như thể là chủ đề khác — đã đính chính: hai bản nối tiếp của MỘT chủ đề không phải «hai chủ đề».)
  • SƠ ĐỒ CHỨNG CỨ (Mermaid, lõi Obsidian, không plugin): mỗi ghi chú chủ đề có sơ đồ câu hỏi → nhóm quyết định → nguồn (màu = mức
    chứng cứ; viền đỏ = đã rút/quan ngại — mục đã rút LUÔN được vẽ dù vượt trần 10 mục/nhóm); mỗi hồ sơ nguồn lệch có sơ đồ «cùng
    nguồn, các chủ đề hiện hành»; bản nối tiếp mới có «Thay đổi so với bản trước» (sơ đồ + bảng nguồn thêm/bớt/đổi quyết định hoặc
    mức chứng cứ). Sơ đồ chỉ TRÌNH BÀY dữ liệu dashboard, không phán nâng/hạ. Đã kiểm parse 751/751 khối bằng mermaid.js 11.17.2
    và 12.4.0 (kèm mẫu hỏng đối chứng bị từ chối).
  • Chuỗi bản nối tiếp theo QUY ƯỚC `tools/dang_ky_chu_de.py::tach_ten` (cùng lát cắt, khác ngày): bản có ngày LỚN NHẤT trong tên tệp
    là «hiện hành», bản cũ gắn tag `ebm/ban-cu` và khung «Đã có bản nối tiếp MỚI HƠN». Lát cắt khác nhau của cùng chủ đề gốc là
    BỔ SUNG cho nhau, không bao giờ gắn nhãn «bản cũ». Chỉ mục «Cập nhật nối tiếp» liệt kê chủ đề có ≥ 2 bản.
  • Chỉ mục «Cần kiểm rút bài» / «Độ tươi» / «Không xuất» nói THẲNG phần chưa đo được, không im lặng như xanh.
  • LỚP «NGHIÊN CỨU» (02/12/2026, bác sĩ: «Kết nối Obsidian với hệ thống nghiên cứu y khoa và cập nhật chứng cứ y khoa đã đạt trạng
    thái hoàn thiện tốt nhất»; đo trước đó: vault không có một chữ nào về hệ G0–G10): mỗi đề tài thật ở `exports/<mã>/` của repo y
    khoa có ghi chú `02 Nghiên cứu/<mã>.md` (sơ đồ 11 cổng, cổng đang mở, việc chờ ký CHỈ nêu VAI, tài liệu tham khảo ↔ hồ sơ nguồn
    «04 Bằng chứng/PMID n» hai chiều) và chỉ mục «Đề tài nghiên cứu». Trạng thái cổng đo bằng `buoc_dang_mo.py --json` (tiến trình con
    chỉ đọc) — xem `tools/obsidian_nghien_cuu.py`. Máy không có repo y khoa ⇒ «không đo được», GIỮ NGUYÊN lớp lần trước, không bịa.
  • THỨ TỰ ĐỌC thư mục gốc (02/12/2026, bác sĩ: «Sắp xếp như vậy không khoa học»): Obsidian xếp theo TÊN nên thư mục có tiền tố số
    — 01 Chỉ mục · 02 Nghiên cứu · 03 Chủ đề · 04 Bằng chứng · «Ghi chú của tôi» (của bác sĩ, không đánh số, nằm cuối). Vault sinh
    trước đó còn tên cũ: lượt `--ap-dung` đầu tiên đổi tên thư mục bằng MỘT lệnh `rename` mỗi thư mục (xem `doi_ten_thu_muc`), đổi
    khoá manifest theo, giữ nguyên mã băm; có cả tên cũ lẫn tên mới ⇒ DỪNG (`XungDotThuMuc`), không đụng gì.

RANH GIỚI — đọc kỹ trước khi sửa (đây là chỗ công cụ này dễ gây hại nhất)
  1. MỘT CHIỀU: hệ → vault. Công cụ KHÔNG đọc ngược gì từ vault, KHÔNG ghi vào dashboard, sổ cái, `EBM_MASTER`, sổ xác
     minh nguồn. Ghi chú bác sĩ tự viết trong vault không phải chứng cứ đã qua cổng và không bao giờ đi ngược vào hệ.
     Lớp «Nghiên cứu» cũng chỉ ĐỌC: không ghi vào repo y khoa, `exports/`, sổ cái, `study_meta.json`; không chép chữ ký/khoá/dữ liệu thô/PII.
  2. KHÔNG tự phán: không đổi `decision`, không nâng/hạ `gradeLevel`; `na` ≠ «chứng cứ yếu».
  3. RÚT BÀI bất đối xứng (CLAUDE.md §6): dương tính từ sổ/nền Retraction Watch ⇒ nêu NGAY; «đã kiểm» chỉ khi sổ có dấu vết
     kiểm CÒN HẠN; mọi trường hợp còn lại là «CHƯA KIỂM rút bài» — tuyệt đối không viết «chưa bị rút». Sổ hỏng/không đọc
     được ⇒ TOÀN BỘ thành «chưa kiểm» kèm cảnh báo ở trang đầu, không bao giờ trượt về xanh.
  4. CHỈ dashboard qua cổng liêm chính `verify_dashboard.py` (ngoại tuyến) mới được xuất; FAIL/không đo được/giả-mẫu/công cụ
     ⇒ KHÔNG xuất và được LIỆT KÊ ở «01 Chỉ mục/Không xuất» (không vứt âm thầm). Kết quả cổng cache theo băm dashboard + băm cổng,
     hết hạn sau 7 ngày.
  5. VAULT PHẢI NẰM NGOÀI mọi cây đồng bộ đám mây: OneDrive, iCloud (Desktop & Documents), Dropbox, Google Drive. Lý do đo
     được 01/12/2026: `~/Documents` của máy này BẬT iCloud Drive; hàng nghìn tệp nhỏ sinh lại sẽ làm đám mây đồng bộ rồi (iCloud
     còn «tối ưu dung lượng» đẩy tệp thành chỉ-trên-mây); OneDrive từng bật hộp «Remove» vì tệp tạo-rồi-xoá. Vault sinh được
     TÁI SINH trên mỗi máy ⇒ không cần đồng bộ. Mặc định `~/Obsidian-EBM` (Windows: `%USERPROFILE%\\Obsidian-EBM`).
     NGOẠI LỆ có điều kiện (02/12/2026, bác sĩ chọn đặt vault trong OneDrive dù biết nguy cơ): CHỈ cây OneDrive, CHỈ thư mục bác sĩ
     tự khai ở `~/.ebm-obsidian-vault.json` (kèm chữ `duyet`); công cụ không tự tạo tệp khai, mặc định vẫn từ chối.
  6. KHÔNG mất dữ liệu của bác sĩ: chỉ ghi đè/xoá tệp CÓ TRONG manifest và còn nguyên băm; tệp bị sửa tay được sao lưu sang
     `_ban-sua-tay/` (đuôi `.bak`, Obsidian không đánh chỉ mục) rồi mới ghi đè; tệp lạ trùng tên KHÔNG bị đụng; thư mục
     `Ghi chú của tôi/` không bao giờ bị ghi/xoá; van an toàn: số chủ đề xuất giảm quá nửa ⇒ không xoá (nghi mất đồng bộ).
     Tệp hệ đã sinh (có trong manifest) mà nay VẮNG trên đĩa = bác sĩ hoặc OneDrive đã dời/xoá ⇒ KHÔNG tự tạo lại (21/12/2026);
     muốn có lại thì `--tao-lai-tep-vang`.
     TÊN TỆP (23/12/2026): hai tệp mới mang cặp tên mà OneDrive trên Mac nhầm là một làm nó ngừng đồng bộ (`ten_tep_onedrive.py`) ⇒ tên
     trang và thẻ mới được tách khi đặt; tên nào còn nhầm thì mỗi lượt chỉ tạo một tệp (`cho_tach`).
     Bản ghi BÓNG ngoài OneDrive (21/12/2026): vault nằm trong cây đồng bộ thì manifest được chép thêm ra `~/.ebm-obsidian-bong/`;
     OneDrive lùi `.ebm-manifest.json` về bản cũ (reset 20/12/2026) ⇒ gộp lại bản ghi bóng mới hơn, nên tệp hệ vắng vẫn là «vắng»
     (không tạo lại hàng loạt) và tệp hệ còn trên đĩa không thành «tệp lạ». Tệp hệ VỪA XOÁ (mồ côi, ghi ngày ở `da_xoa`) mà trong
     30 ngày (Thùng rác OneDrive) bộ sinh cần lại ⇒ CHƯA tạo lại. Tệp lạ khớp ĐÚNG băm một manifest sao lưu ⇒ `--nhan-tu-manifest`.
  7. KHÔNG PII, KHÔNG toàn văn nhà xuất bản (Wiley/Elsevier cấm TDM): chỉ nội dung dashboard đã qua cổng + liên kết nguồn.
  8. KHÔNG tự đăng ký vault vào cài đặt ứng dụng Obsidian — bác sĩ mở một lần: Obsidian → «Mở thư mục làm vault».

CÁCH DÙNG
    python3 tools/xuat_obsidian.py --khoi-tao        # tạo vault + cấu hình đồ thị (ẩn bản cũ) + Canvas khởi đầu (chỉ nếu chưa có)
    python3 tools/xuat_obsidian.py                   # chạy THỬ: tính và báo cáo, KHÔNG ghi vault
    python3 tools/xuat_obsidian.py --ap-dung         # sinh/cập nhật bản sao
    python3 tools/xuat_obsidian.py --kiem            # (hook/tu_sua_chua) 0 = mới hoặc chưa bật · 1 = đã cũ
    python3 tools/xuat_obsidian.py --phong-nen       # phóng lượt --ap-dung ở NỀN (có khoá, ngoài OneDrive)
    python3 tools/xuat_obsidian.py --ap-dung --tao-lai-tep-vang   # tạo lại tệp hệ sinh đã bị dời/xoá khỏi vault (mặc định KHÔNG)
    python3 tools/xuat_obsidian.py --ap-dung --nhan-tu-manifest <manifest sao lưu>   # nhận lại tệp lạ khớp ĐÚNG băm bản ghi đó

Mã thoát: 0 xong/ổn/chưa bật · 1 đã cũ (--kiem) · 2 dùng sai (vault không hợp lệ…) · 3 không đo được (thiếu dữ liệu/cổng/đang có
lượt khác). Chạy cả macOS lẫn Windows: `Path`, `sys.executable`, UTF-8, tệp ghi newline="\\n".
"""
from __future__ import annotations

import argparse
import contextlib
import dataclasses
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

REPO = Path(__file__).resolve().parents[1]

PHIEN_BAN_KHUON = 12                      # đổi khuôn ghi chú ⇒ tăng số này để ép sinh lại toàn bộ (4: chuẩn trình bày toàn hệ trinh_bay_chuan; 5: chuẩn v1.2 không cắt đoạn trong ngoặc — 06/12/2026; 6: tên tổng hợp đọc được thay mã slug, cắt chữ ở ranh giới từ, trang chuyên khoa bố cục khoa học — 16/12/2026; 7: tín hiệu rút bài đã giải (rút và đăng lại · bác sĩ ký xem xét) tách khỏi «đã rút», hàng tình trạng rút bài từng khuyến cáo, vấn đề liên quan — 17/12/2026; 8: lớp nguồn — tên bài gốc, trích dẫn chuẩn, bản mới hơn, đính chính, thẩm định; một bài một hồ sơ; hồ sơ nguồn theo bản hiện hành; dấu «*» đơn; khoảng tin cậy đúng mức — 22/12/2026; 9: chỗ chưa chắc thành câu hỏi lâm sàng, chứng cứ mạnh đến đâu thay bảng đếm sáu khâu, thay đổi và chủ đề liên quan bằng câu chữ — 22/12/2026; 10: bảng chỉ cho dữ liệu ngắn so được theo cột, chữ đọc thành câu thì thành thẻ, cửa ra `TBO.doi_bang_qua_kho` — 23/12/2026; 11: con số của từng khuyến cáo «Áp dụng» theo sổ đã đối chiếu với bài gốc, tình trạng rà định kỳ theo sổ độ phủ — 25/12/2026; 12: chữ hiện đúng ở cả chế độ soạn, cửa ra `TBO.cua_ra_chu` — 25/12/2026)
TEN_MANIFEST = ".ebm-manifest.json"
# THỨ TỰ ĐỌC của thư mục gốc (02/12/2026, bác sĩ: «Sắp xếp như vậy không khoa học»): Obsidian xếp danh sách tệp theo TÊN
# nên chữ cái đầu quyết định thứ tự (Bằng chứng, Chỉ mục, Chủ đề… = vần a-b-c, không theo logic). Tiền tố số = thứ tự đọc,
# đi từ ĐIỀU HƯỚNG → ỨNG DỤNG → TỔNG HỢP → NGUỒN GỐC: 01 Chỉ mục (bảng canh, nơi bắt đầu tìm) · 02 Nghiên cứu (đề tài G0–G10
# dùng chứng cứ) · 03 Chủ đề (chứng cứ tổng hợp theo chủ đề) · 04 Bằng chứng (hồ sơ nguồn PMID/DOI). «Ghi chú của tôi» KHÔNG
# đánh số: của BẠN, và chữ cái đứng sau chữ số nên luôn nằm cuối. `00 Bắt đầu.md` là tệp (Obsidian xếp thư mục trước tệp).
THU_MUC_CHI_MUC = "01 Chỉ mục"
THU_MUC_CHU_DE = "03 Chủ đề"
THU_MUC_BANG_CHUNG = "04 Bằng chứng"
THU_MUC_CUA_TOI = "Ghi chú của tôi"
THU_MUC_BAN_SUA_TAY = "_ban-sua-tay"
TEN_TRANG_DAU = "00 Bắt đầu.md"
HAN_CONG_NGAY = 7                         # kết quả cổng cache tối đa 7 ngày
HAN_KHOA_GIAY = 20 * 60                    # khoá không ai chạm quá mức này là của lượt đã chết
NHIP_KHOA_GIAY = 60                       # lượt đang chạy chạm khoá mỗi nhịp, nên chạy lâu mấy cũng không bị coi là đã chết
TRAN_BAN_SUA_TAY = 20                     # quá số tệp này trong một lượt thì không phải tay người sửa: bản lưu để ngoài OneDrive
DAU_KHOA = "%d-%s" % (os.getpid(), os.urandom(4).hex())      # dấu của tiến trình này trong tệp khoá
NGUONG_GIAM = 0.5                         # số chủ đề xuất giảm dưới 50% bản trước ⇒ không xoá bản cũ
SO_LUONG_CONG_SONG_SONG = 4
THU_MUC_KHOA = Path(os.environ.get("EBM_KHOA_DIR") or (Path.home() / ".claude" / "ebm-khoa"))
TEP_KHOA = THU_MUC_KHOA / "obsidian-ban-sao.khoa"

CUNG_CO_KIEM_CHUNG = "Cần bác sĩ kiểm chứng"

GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp", "na": "Không phân hạng", "": ""}
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc chọn lọc", "notyet": "Chưa đủ thay đổi", "": ""}
STRENGTH = {"strong": "Mạnh", "weak": "Yếu/có điều kiện", "conditional": "Có điều kiện", "": ""}

# Sơ đồ chứng cứ (Mermaid — Obsidian vẽ sẵn, KHÔNG cần plugin). Giới hạn để sơ đồ đọc được và không làm chậm Obsidian.
SO_MUC_TOI_DA_NHOM = 10                   # tối đa mục vẽ trong MỘT nhóm quyết định (nhóm lớn hơn ghi «vẽ k»); mục ĐÃ RÚT luôn được vẽ
# Chỉ thị Mermaid (nút rộng hơn ⇒ nhãn ít dòng ⇒ sơ đồ thấp hơn: đo 01/12 trên mermaid 12.4.0, sơ đồ lớn nhất 9352 → ~4400 px).
# Bản Mermaid không hiểu chỉ thị chỉ vẽ to hơn, không lỗi (đã kiểm parse trên 11.17.2 và 12.4.0).
MM_CHI_THI = '%%{init: {"flowchart": {"wrappingWidth": 320, "nodeSpacing": 14, "rankSpacing": 40, "padding": 8}}}%%'
# Hồ sơ nguồn: ít nút nên nhãn hẹp hơn, chữ to hơn (đo 22/12/2026: 10,8 → 12,8 px, sơ đồ chỉ cao thêm khoảng 30 px). Ghi chú chủ đề giữ
# 320: nhóm rộng nhất vẫn quá khổ dù thu hẹp, và sơ đồ sẽ cao thêm hơn 100 px.
MM_CHI_THI_NGUON = '%%{init: {"flowchart": {"wrappingWidth": 220, "nodeSpacing": 14, "rankSpacing": 40, "padding": 8}}}%%'
SO_THAY_DOI_TOI_DA = 25                   # tối đa dòng liệt kê/vẽ cho mỗi loại thay đổi giữa hai bản
MM_LOP_HANG = {"high": "g_cao", "mod": "g_vua", "low": "g_thap", "vlow": "g_rthap", "na": "g_na", "": "g_na"}
MM_KIEU = (
    "classDef g_cao fill:#a5d6a7,stroke:#1b5e20,color:#111",
    "classDef g_vua fill:#bbdefb,stroke:#0d47a1,color:#111",
    "classDef g_thap fill:#fff59d,stroke:#f57f17,color:#111",
    "classDef g_rthap fill:#ffcc80,stroke:#e65100,color:#111",
    "classDef g_na fill:#e0e0e0,stroke:#616161,color:#111",
    "classDef rut fill:#ffcdd2,stroke:#b71c1c,stroke-width:4px,color:#111",
    "classDef nhom fill:#eceff1,stroke:#37474f,color:#111",
    "classDef goc fill:#d1c4e9,stroke:#4527a0,color:#111",
    "classDef can_doc fill:#fff59d,stroke:#f57f17,stroke-width:3px,color:#111",
)
CHU_THICH_SO_DO = ("*Màu = mức chứng cứ: xanh lá = Cao · xanh dương = Trung bình · vàng = Thấp · cam = Rất thấp · xám = Không phân hạng "
                   "(không có nghĩa là yếu). Viền đỏ dày = nguồn đã rút/có quan ngại. Sơ đồ chỉ TRÌNH BÀY dữ liệu dashboard — "
                   "không đổi quyết định hay mức chứng cứ.*")

# Dấu hiệu dashboard GIẢ/MẪU — cùng danh sách với EBM_MASTER/tools/notebooklm_export.py (nguồn cũ, ngoài git).
DAU_HIEU_GIA = [
    "dân số: mock", "population:'mock", 'population:"mock', "mock'", 'mock"',
    "mẫu để kiểm", "kiểm cấu trúc", "bản dựng lại", "placeholder", "lorem",
    "dữ liệu mẫu", "câu hành động tiếng việt mẫu",
]

# Thứ tự = mức NẶNG (gom_hub lấy mã đứng trước). Hai mã «đã giải» (17/12/2026, bác sĩ: «Các chứng cứ trên Obsidian đã được trình
# bày một cách tốt nhất, đúng chuẩn chứng cứ y khoa cho thực hành lâm sàng»): tín hiệu DƯƠNG vẫn được nêu (bất đối xứng giữ nguyên)
# nhưng không in «không dùng» cho trích dẫn vẫn dùng được — cùng cách với cổng liêm chính và bản đọc chứng cứ
# (`build_ban_doc_chung_cu.khoi_rut_bai`): «rút và đăng lại bản sửa» ⇒ đối chiếu số liệu bản đã sửa; «thông báo rút là của bản đính
# chính» CHỈ hạ khi bác sĩ đã ký sổ `rut-bai-da-xem-xet.json`, chữ ký kiểm bằng ĐÚNG hàm của cổng (thiếu/không nạp được ⇒ «đã rút»).
MA_RUT = ("da-rut", "quan-ngai", "rut-va-thay", "rut-da-xem-xet", "da-kiem-con-han", "chua-kiem-rut-bai")
MA_RUT_CHAN = ("da-rut", "quan-ngai")            # tín hiệu dương CHƯA giải: không dùng / đọc lại trước khi dùng
MA_RUT_DA_GIAI = ("rut-va-thay", "rut-da-xem-xet")   # tín hiệu dương ĐÃ có cách giải — vẫn nêu, không chặn
NHAN_RUT = {
    "da-rut": "ĐÃ BỊ RÚT",
    "quan-ngai": "CÓ QUAN NGẠI (Expression of Concern)",
    "rut-va-thay": "RÚT VÀ ĐĂNG LẠI BẢN SỬA (Retraction and Replacement) — đối chiếu số liệu với bản đã sửa",
    "rut-da-xem-xet": "CỜ RÚT BÀI ĐÃ ĐƯỢC BÁC SĨ XEM XÉT — thông báo rút thuộc một bản đính chính, không phải bài chính",
    "da-kiem-con-han": "Đã kiểm rút bài (còn hạn trong sổ)",
    "chua-kiem-rut-bai": "CHƯA KIỂM rút bài",
}
LOI_CHUA_KIEM = ("sổ không có dấu vết kiểm còn hạn cho định danh này; không có nghĩa là bài còn nguyên vẹn — "
                 "kiểm bằng `tools/so_xac_minh_nguon.py` trước khi dựa vào")


# ───────────────────────────── tiện ích chung ─────────────────────────────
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


def sha16(x) -> str:
    """Băm SHA-256 rút gọn 16 ký tự (chuỗi hoặc bytes)."""
    if isinstance(x, str):
        x = x.encode("utf-8")
    return hashlib.sha256(x).hexdigest()[:16]


def bay_gio_iso() -> str:
    return dt.datetime.now().replace(microsecond=0).isoformat()


def nap_module(duong: Path, ten: str):
    """Nạp một tệp .py theo đường dẫn (không đụng sys.path). Lỗi ⇒ ném ngoại lệ cho caller quyết."""
    spec = importlib.util.spec_from_file_location(ten, str(duong))
    if spec is None or spec.loader is None:
        raise ImportError("không nạp được " + str(duong))
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


# Chuẩn trình bày TOÀN HỆ (06/12/2026): nguồn DUY NHẤT `sync/skills/cap-nhat-chung-cu-y-khoa/tools/trinh_bay_chuan.py` — cùng cấu
# trúc kết luận, thẻ mục, tên trường, chữ hoa nhấn mạnh và ngày với dashboard, Word, Markdown. BẮT BUỘC (không có bản dự phòng: thiếu
# nguồn chuẩn thì vault lệch kênh khác — đúng lỗi bác sĩ đã nêu).
TBC = nap_module(Path(__file__).resolve().parents[1] / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "trinh_bay_chuan.py",
                 "trinh_bay_chuan_obsidian")

# Khuôn trình bày dùng chung của vault (23/12/2026): bảng chỉ cho dữ liệu ngắn so được theo cột, chữ đọc thành câu thì thành thẻ; cửa ra
# `doi_bang_qua_kho` chạy trên mọi ghi chú. BẮT BUỘC như chuẩn trình bày toàn hệ: thiếu nó thì vault trở lại các bảng không đọc được.
TBO = nap_module(Path(__file__).with_name("obsidian_trinh_bay.py"), "obsidian_trinh_bay")

# Diễn giải chứng cứ thành lập luận lâm sàng (22/12/2026): một nơi tính, mọi trang dùng chung. Không nạp được ⇒ các lớp dựa vào nó tắt và báo.
try:
    DG = nap_module(Path(__file__).with_name("dien_giai_khoang_trong.py"), "dien_giai_khoang_trong")
except Exception:  # noqa: BLE001 — cùng một xử lý: tắt lớp, nói ra
    DG = None

# Con số của từng khuyến cáo «Áp dụng» (25/12/2026, bác sĩ: «Phải rõ ràng vì đó là chứng cứ y khoa»): sổ đã đọc và đối chiếu với bài gốc.
try:
    CSK = nap_module(Path(__file__).with_name("con_so_khuyen_cao.py"), "con_so_khuyen_cao")
except Exception:  # noqa: BLE001
    CSK = None

# Lớp «Nghiên cứu» (02/12/2026): nối hệ nghiên cứu G0–G10 vào vault. Không nạp được ⇒ lớp này TẮT và lượt sinh báo rõ,
# KHÔNG làm sập phần chứng cứ (KN-09: lỗi phải lộ ra, kết nối phụ không chặn dây chuyền).
try:
    NC = nap_module(Path(__file__).with_name("obsidian_nghien_cuu.py"), "obsidian_nghien_cuu")
except Exception:  # noqa: BLE001 — mọi lỗi nạp đều dẫn tới cùng một xử lý: tắt lớp, nói ra
    NC = None

# Khung nhìn Bases (02/12/2026): bảng sống sắp xếp/lọc được, đọc các thuộc tính đã có. Không nạp được ⇒ TẮT khung nhìn, lượt sinh vẫn chạy.
try:
    BS = nap_module(Path(__file__).with_name("obsidian_bases.py"), "obsidian_bases")
except Exception:  # noqa: BLE001
    BS = None


# Bản đồ tổng quan (02/12/2026): bản đồ chủ đề/đề tài (Canvas), liên kết «Chủ đề liên quan»/«Thường được trích cùng».
# Không nạp được ⇒ TẮT lớp này, lượt sinh vẫn chạy.
try:
    BD = nap_module(Path(__file__).with_name("obsidian_ban_do.py"), "obsidian_ban_do")
except Exception:  # noqa: BLE001
    BD = None


# Bản tóm tắt chứng cứ tiếng Việt (02/12/2026): trình bày lại NGUYÊN VĂN `TomTatChungCu/_nguon/<khoá>.json` (đã qua cổng + kiểm chéo)
# ngay trong hồ sơ nguồn. Không nạp được ⇒ TẮT lớp này, lượt sinh vẫn chạy và báo rõ.
try:
    TT = nap_module(Path(__file__).with_name("obsidian_tom_tat.py"), "obsidian_tom_tat")
except Exception:  # noqa: BLE001
    TT = None

# Đồng bộ ba nơi (02/12/2026): trang «Đồng bộ ba nơi» + thuộc tính `dong_bo_endnote` của hồ sơ nguồn «Áp dụng», trình bày ảnh chụp
# `state/doi-chieu-ba-noi.json` (`tools/doi_chieu_ba_noi.py`). Lượt dựng vault KHÔNG đo EndNote — chỉ đọc ảnh chụp. Không nạp được ⇒
# TẮT lớp này, lượt sinh vẫn chạy.
try:
    DC = nap_module(Path(__file__).with_name("doi_chieu_ba_noi.py"), "doi_chieu_ba_noi")
    DBN = nap_module(Path(__file__).with_name("obsidian_dong_bo.py"), "obsidian_dong_bo")
except Exception:  # noqa: BLE001
    DC = DBN = None

# Thay đổi gần đây (03/12/2026): MỘT dòng thời gian cho bản cập nhật chứng cứ + chữ ký cổng (`tools/obsidian_thay_doi.py`, hàm
# thuần). Không nạp được ⇒ TẮT trang này, lượt sinh vẫn chạy.
try:
    TD = nap_module(Path(__file__).with_name("obsidian_thay_doi.py"), "obsidian_thay_doi")
except Exception:  # noqa: BLE001
    TD = None

# Việc đang chờ (03/12/2026): gương MỘT CHIỀU của hòm việc + lượt Research Governor (`tools/obsidian_viec_cho.py`). Không nạp được
# ⇒ TẮT trang này, lượt sinh vẫn chạy.
try:
    VC = nap_module(Path(__file__).with_name("obsidian_viec_cho.py"), "obsidian_viec_cho")
except Exception:  # noqa: BLE001
    VC = None

# Bản đồ vấn đề và khoảng trống (05/12/2026): đọc lại các trường dashboard để chỉ ra chỗ đã rõ/chưa rõ, xếp hạng khoảng trống,
# khung đề xuất nghiên cứu theo luật + chứng cứ ứng viên (`tools/obsidian_khoang_trong.py`, hàm thuần). Không nạp được ⇒ TẮT lớp này.
try:
    KT = nap_module(Path(__file__).with_name("obsidian_khoang_trong.py"), "obsidian_khoang_trong")
except Exception:  # noqa: BLE001
    KT = None

# Dòng chảy chứng cứ (05/12/2026): mô hình sáu khâu tạo → thẩm định → khuyến cáo → điểm khám → người bệnh → nghiên cứu, đo trên
# kho thật + hàng lấp khoảng trống theo thẩm quyền (`tools/obsidian_dong_chay.py`, hàm thuần). Không nạp được ⇒ TẮT lớp này.
try:
    DCC = nap_module(Path(__file__).with_name("obsidian_dong_chay.py"), "obsidian_dong_chay")
except Exception:  # noqa: BLE001
    DCC = None

# Bản đồ chuyên khoa EndNote (05/12/2026): chuyên khoa (bộ nhóm EndNote) → vấn đề (nhóm) → vấn đề con (mục chủ đề) → khoảng trống /
# áp dụng được (`tools/obsidian_chuyen_khoa.py`, hàm thuần); cây do `tools/cay_chuyen_khoa_endnote.py` chụp từ BẢN SAO thư viện (không
# ghi EndNote). Cần lớp khoảng trống; không nạp được ⇒ TẮT lớp này.
try:
    CK = nap_module(Path(__file__).with_name("obsidian_chuyen_khoa.py"), "obsidian_chuyen_khoa") if KT is not None else None
    CAY_CK = nap_module(Path(__file__).with_name("cay_chuyen_khoa_endnote.py"), "cay_chuyen_khoa_endnote") if CK is not None else None
except Exception:  # noqa: BLE001
    CK = CAY_CK = None
if CAY_CK is None:
    CK = None

# Hồ sơ vấn đề lâm sàng (05/12/2026): mỗi chủ đề hiện hành MỘT trang đọc theo sáu khâu nghiên cứu → độ tin cậy → khuyến cáo →
# phòng khám → người bệnh → câu hỏi còn mở, chỉ ra chỗ chuỗi bị đứt; trang đầu liệt kê vấn đề theo chuyên khoa của cây nhóm
# EndNote (`tools/obsidian_van_de.py`, hàm thuần). Không nạp được ⇒ TẮT lớp này, trang đầu giữ bố cục cũ.
try:
    VD = nap_module(Path(__file__).with_name("obsidian_van_de.py"), "obsidian_van_de")
except Exception:  # noqa: BLE001
    VD = None

# Thẻ khám nhanh (23/12/2026, bác sĩ duyệt «Thẻ khám nhanh một màn hình cho mỗi vấn đề»): cờ đỏ → nên làm → không nên → khuyến cáo đang áp
# dụng ngay (`tools/obsidian_the_kham.py`, hàm thuần). Cần lớp hồ sơ vấn đề. Tiện ích tra cứu (`tools/obsidian_tien_ich.py`): tên gọi khác
# của bệnh, đưa bản cũ xuống cuối, mẫu ghi chú. Không nạp được ⇒ TẮT đúng lớp đó, lượt sinh vẫn chạy.
try:
    TK = nap_module(Path(__file__).with_name("obsidian_the_kham.py"), "obsidian_the_kham") if VD is not None else None
except Exception:  # noqa: BLE001
    TK = None
try:
    TI = nap_module(Path(__file__).with_name("obsidian_tien_ich.py"), "obsidian_tien_ich")
except Exception:  # noqa: BLE001
    TI = None
# Lối vào theo lý do khám (23/12/2026): triệu chứng → dấu hiệu nguy hiểm → thẻ khám, kèm danh sách vấn đề hệ chưa có hồ sơ
# (`tools/obsidian_ly_do_kham.py`, hàm thuần; dữ liệu nối `sync/ly-do-kham.json`). Cần lớp hồ sơ vấn đề.
try:
    LK = nap_module(Path(__file__).with_name("obsidian_ly_do_kham.py"), "obsidian_ly_do_kham") if VD is not None else None
except Exception:  # noqa: BLE001
    LK = None
GOC_MA = Path(__file__).resolve().parents[1]
# Hình ảnh thật kèm khuyến cáo (25/12/2026): ảnh nhúng trong trang, phần nối vào từng vấn đề, chép tệp ảnh (`tools/obsidian_hinh_anh.py`).
HA = nap_module(Path(__file__).with_name("obsidian_hinh_anh.py"), "obsidian_hinh_anh")
TEP_HINH_ANH = GOC_MA / "sync" / HA.TEN_TEP_NOI
DUONG_HINH_ANH = "%s/%s.md" % (HA.THU_MUC, HA.TEN_TRANG)
TEP_LY_DO_KHAM = GOC_MA / "sync" / "ly-do-kham.json"
TEP_NGAN_HANG_CO_DO = GOC_MA / "clinical_runtime" / "safety_net_templates.json"
# Tên tệp mà OneDrive trên Mac nhầm là một (23/12/2026): hai tệp MỚI mang cặp tên đó làm nó tự ngắt (`tools/ten_tep_onedrive.py`).
TTO = nap_module(Path(__file__).with_name("ten_tep_onedrive.py"), "ten_tep_onedrive")
TEP_TEN_GOI = Path(__file__).resolve().parents[1] / "sync" / (TI.TEN_TEP_TEN_GOI if TI is not None else "ten-goi-van-de.json")

# Bản đồ kết nối chứng cứ (20/12/2026, bác sĩ: «…xây dựng bản đồ kết nối chứng cứ đã hoàn thiện và thể hiện được tính tư duy logic và
# khoa học» · «Đưa vào hệ thống»): chuỗi lập luận câu hỏi → chứng cứ → thẩm định → quyết định → trạng thái tri thức → thực hành /
# câu hỏi mở → nghiên cứu ↺ của TỪNG vấn đề (canvas) + bản đồ tổng nối các vấn đề chung nguồn + trang kiểm tra logic
# (`tools/obsidian_ket_noi.py`, hàm thuần). Cần lớp hồ sơ vấn đề và lớp khoảng trống; không nạp được ⇒ TẮT lớp này, lượt sinh vẫn chạy.
try:
    KN = nap_module(Path(__file__).with_name("obsidian_ket_noi.py"), "obsidian_ket_noi")
except Exception:  # noqa: BLE001
    KN = None

# Máy chủ ghi vault + bản xung đột OneDrive (12/12/2026, nhóm A — bác sĩ: «Làm cả A đến F»): vault trong OneDrive mà khoá chống chạy
# song song chỉ là khoá CỤC BỘ từng máy ⇒ chỉ máy chủ khai ở `.ebm-vault-may-chu.json` được ghi; máy khác hạ xuống chạy khô và báo
# (`tools/obsidian_may_chu.py`, cờ `EBM_VAULT_MAY_CHU`: bao mặc định · chan khi bác sĩ duyệt · tat). Bản xung đột chỉ được LIỆT KÊ.
# Không nạp được ⇒ phép xét TẮT (hành vi cũ) và lượt sinh báo rõ.
try:
    MC = nap_module(Path(__file__).with_name("obsidian_may_chu.py"), "obsidian_may_chu")
except Exception:  # noqa: BLE001
    MC = None

# Sức khoẻ vault (22/12/2026): sau khi ghi, nhờ Obsidian đang mở tính lại liên kết (`tools/obsidian_suc_khoe.py`). Không nạp được ⇒ bỏ qua.
try:
    SK = nap_module(Path(__file__).with_name("obsidian_suc_khoe.py"), "obsidian_suc_khoe")
except Exception:  # noqa: BLE001
    SK = None

# Bộ quét PII TẤT ĐỊNH tại biên ghi vault (12/12/2026, nhóm C — bác sĩ: «Làm cả A đến F»): quét MỌI ghi chú ngay trước khi ghi
# (`tools/obsidian_quet_pii.py`, cờ `EBM_VAULT_QUET_PII`: bao mặc định · chan sau khi bác sĩ xem tỷ lệ báo nhầm · tat). Chỉ nêu
# LOẠI + số dòng, không chép giá trị. Không nạp được ⇒ trang «Không xuất» ghi ⚪ «không quét được», lượt sinh vẫn chạy.
try:
    QP = nap_module(Path(__file__).with_name("obsidian_quet_pii.py"), "obsidian_quet_pii")
except Exception:  # noqa: BLE001
    QP = None
DUONG_KHONG_XUAT = "%s/Không xuất.md" % THU_MUC_CHI_MUC

# SỔ VÒNG KHOẢNG TRỐNG (12/12/2026, nhóm G1·G6·G7 — bác sĩ: «với các khoảng trống cũng phải tự động hoàn thiện giúp tôi» · «Ghép G
# vào»): mỗi khoảng trống một khoá ổn định, trạng thái TÍNH LẠI từ dữ liệu (`tools/vong_khoang_trong.py`). Cờ `EBM_VONG_KHOANG_TRONG`
# TẮT mặc định ⇒ vault và manifest y hệt trước. Không nạp được ⇒ lớp TẮT, lượt sinh vẫn chạy.
try:
    VKT = nap_module(Path(__file__).with_name("vong_khoang_trong.py"), "vong_khoang_trong")
except Exception:  # noqa: BLE001
    VKT = None
DUONG_VONG = "%s/Vòng khoảng trống.md" % THU_MUC_CHI_MUC

# SỔ KHOẢNG TRỐNG HỢP NHẤT (13/12/2026, I0 — bác sĩ: bản đồ vấn đề, khoảng trống, vòng khoảng trống và mọi vấn đề phải đồng bộ cùng
# nhau): MỘT ảnh chụp mỗi lượt nối nhóm khoảng trống (lớp KT) với mục của sổ vòng bằng mã ổn định; mọi trang của họ khoảng trống
# mang cùng dấu ảnh chụp, lệch ⇒ KHÔNG ghi lượt này, báo 🔴 (`tools/so_khoang_trong.py`). Cờ `EBM_SO_KHOANG_TRONG_HOP_NHAT` TẮT mặc
# định ⇒ vault, manifest, state y hệt trước. Không nạp được ⇒ lớp TẮT, lượt sinh vẫn chạy.
try:
    SKT = nap_module(Path(__file__).with_name("so_khoang_trong.py"), "so_khoang_trong")
except Exception:  # noqa: BLE001
    SKT = None


def so_hop_nhat_bat(env: dict | None = None, home: Path | None = None) -> bool:
    """Cờ sổ khoảng trống hợp nhất (cần cả lớp khoảng trống lẫn sổ vòng nạp được)."""
    return SKT is not None and VKT is not None and KT is not None and SKT.bat(env, home)[0]


def vong_bat(env: dict | None = None, home: Path | None = None) -> bool:
    """Sổ vòng chạy khi cờ của nó BẬT hoặc sổ hợp nhất BẬT (trang «Vòng khoảng trống» là một trang của họ khoảng trống)."""
    return VKT is not None and (VKT.bat(env, home)[0] or so_hop_nhat_bat(env, home))


# HÒM THƯ CLAUDE DUET (13/12/2026, I2+I3): gói trích dẫn từ kênh Claude Duet đã nhận qua `tools/nhan_hop_thu_duet.py` — sổ
# `state/hop-thu-duet.json`, hoặc sổ TẠM của giao dịch nhận (biến `EBM_HOP_THU_DUET_SO`) — sinh thư mục «05 Claude Duet/» trong
# CÙNG lượt sinh vault. Cờ `EBM_HOP_THU_DUET` TẮT mặc định ⇒ vault, manifest y hệt trước. Không nạp được ⇒ lớp TẮT.
try:
    HTD = nap_module(Path(__file__).with_name("nhan_hop_thu_duet.py"), "nhan_hop_thu_duet")
except Exception:  # noqa: BLE001
    HTD = None


def hop_thu_bat(env: dict | None = None, home: Path | None = None) -> bool:
    return HTD is not None and HTD.bat(env, home)[0]


def chuan_bi_hop_thu(goc: Path) -> dict | None:
    """Sổ hòm thư Claude Duet cho lượt này: {"so", "loi", "van_tay"}; None khi cờ TẮT. Sổ hỏng ⇒ so None + lời báo (trang ghi ⚪)."""
    if not hop_thu_bat():
        return None
    so, loi = HTD.doc_so(HTD.duong_so(goc))
    return {"so": so, "loi": loi, "van_tay": HTD.van_tay_so(so, loi)}


# LỚP NGUỒN (22/12/2026, bác sĩ: «Hãy hoàn thiện Obsidian để những chứng cứ được tốt nhất ở tất cả các mặt từ độ tin cậy,trình bày đúng
# theo chuẩn,bố cục»): trích dẫn chuẩn từ PubMed, bản mới hơn của nguồn, đính chính, kết luận thẩm định phương pháp. Đọc kho
# `state/trich-dan-nguon.json` + sổ `data/huong-dan-ban-ke-nhiem.json`, KHÔNG gọi mạng. Không nạp được ⇒ lớp TẮT, lượt sinh vẫn chạy.
try:
    NG = nap_module(Path(__file__).with_name("obsidian_nguon.py"), "obsidian_nguon")
except Exception:  # noqa: BLE001
    NG = None

DUONG_DOC_LAI = "%s/%s.md" % (THU_MUC_CHI_MUC, NG.TEN_TRANG if NG is not None else "Nguồn cần đọc lại")
DUONG_THANG = "%s/%s.md" % (THU_MUC_CHI_MUC, NG.TEN_THANG if NG is not None else "Viết tắt và thang phân hạng")
TRANG_THAI_TOM_TAT = ("co", "chua-co", "khong-do-duoc")


def khung_nhin_bases() -> dict[str, str]:
    """Các tệp `.base` của vault ({đường dẫn: văn bản}); rỗng khi mô-đun khung nhìn không nạp được."""
    if BS is None:
        return {}
    return BS.dung_khung_nhin(THU_MUC_CHI_MUC, THU_MUC_CHU_DE, THU_MUC_BANG_CHUNG, NC.THU_MUC if NC is not None else None,
                              co_nhom=BD is not None, co_dong_bo=lop_dong_bo_bat(), thu_muc_van_de=VD.THU_MUC if VD is not None else None,
                              thu_muc_cua_toi=THU_MUC_CUA_TOI if TI is not None else None)


def doc_chu_hinh_anh() -> str:
    """Chữ nguyên văn của tệp nối vấn đề với hình ảnh; "" khi chưa có tệp."""
    try:
        return TEP_HINH_ANH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def doc_chu_ten_goi() -> str:
    """Nội dung tệp tên gọi khác của bệnh (đi cùng mã, trong git); vắng hoặc không đọc được ⇒ ""."""
    try:
        return TEP_TEN_GOI.read_text(encoding="utf-8") if TI is not None else ""
    except (OSError, UnicodeDecodeError):
        return ""


def doc_ly_do_kham() -> tuple | None:
    """(dữ liệu nối, ngân hàng cờ đỏ, vân tay) của lối vào theo lý do khám; một trong hai tệp vắng hoặc hỏng ⇒ None. Hai tệp đi cùng mã nên
    phải đọc được cả hai: thiếu ngân hàng cờ đỏ mà vẫn dựng thì mọi trang sẽ nói «chưa có danh sách dấu hiệu nguy hiểm»."""
    if LK is None:
        return None
    try:
        chu, nh = TEP_LY_DO_KHAM.read_text(encoding="utf-8"), TEP_NGAN_HANG_CO_DO.read_text(encoding="utf-8")
        dl, ngan_hang = LK.doc_du_lieu(chu), json.loads(nh)
    except (OSError, ValueError):
        return None
    return (dl, ngan_hang, sha16(chu + nh)) if dl is not None and isinstance(ngan_hang, dict) and ngan_hang.get("hoi_chung") else None


def dau_ly_do_kham(ldk: tuple | None) -> dict | None:
    """Dấu ghi vào manifest: khuôn trang và vân tay dữ liệu nối cùng ngân hàng cờ đỏ — đổi một trong hai thì lượt nền tự dựng lại."""
    return {"phien_ban": LK.PHIEN_BAN, "van_tay": ldk[2]} if ldk else None


def lop_dong_bo_bat() -> bool:
    """Lớp «Đồng bộ ba nơi» chỉ bật khi CẢ hai mô-đun nạp được (trình bày cần nhãn trạng thái của `doi_chieu_ba_noi`)."""
    return DBN is not None and DC is not None


# Tên thư mục TRƯỚC khi đánh số thứ tự đọc → tên mới. Vault sinh trước 02/12/2026 còn tên cũ: lượt ghi đầu tiên đổi tên cả thư mục
# bằng MỘT thao tác `rename` (không chép/xoá từng tệp ⇒ OneDrive thấy một lần đổi tên, không phải ~2.800 tệp mất rồi hiện).
THU_MUC_TEN_CU = {"Chỉ mục": THU_MUC_CHI_MUC, "Chủ đề": THU_MUC_CHU_DE, "Bằng chứng": THU_MUC_BANG_CHUNG}
if NC is not None:
    THU_MUC_TEN_CU["Nghiên cứu"] = NC.THU_MUC


class XungDotThuMuc(Exception):
    """Có cả thư mục tên cũ lẫn tên mới: không biết bên nào là bản thật ⇒ DỪNG, không đụng gì."""


def ke_hoach_doi_ten(vault: Path, mf: dict) -> list[tuple[str, str]]:
    """Các cặp (tên cũ, tên mới) của thư mục CẦN đổi tên. Chỉ tính thư mục do HỆ sinh (manifest có tệp trong đó): thư mục trùng
    tên của người khác, liên kết tượng trưng, hay thư mục không do hệ sinh ⇒ KHÔNG đụng. Có cả hai tên ⇒ `XungDotThuMuc`."""
    tep = mf.get("tep") or {}
    kq: list[tuple[str, str]] = []
    for cu, moi in THU_MUC_TEN_CU.items():
        d_cu = vault / cu
        if d_cu.is_symlink() or not d_cu.is_dir():
            continue
        if not any(k.startswith(cu + "/") for k in tep):
            continue
        if (vault / moi).exists():
            raise XungDotThuMuc("đã có cả «%s» lẫn «%s» trong vault — hệ không biết bên nào là bản thật, KHÔNG đổi tên, "
                                "KHÔNG ghi. Dời một bên đi rồi chạy lại." % (cu, moi))
        kq.append((cu, moi))
    return kq


def doi_ten_thu_muc(vault: Path, mf: dict, ap_dung: bool) -> tuple[dict, list[tuple[str, str]]]:
    """Đưa vault cũ về tên thư mục theo thứ tự đọc. Trả (manifest đã đổi khoá, các cặp thư mục cần/đã đổi tên).
    • `ap_dung`: đổi tên thật (mỗi thư mục MỘT lệnh `rename`, cùng ổ ⇒ nguyên tử), rồi đổi khoá manifest theo.
    • Chạy thử: không đụng đĩa, trả manifest GỐC khi còn thư mục chờ đổi (số đếm của lượt thử không tính việc đổi tên).
    • Manifest còn khoá tên cũ mà KHÔNG có thư mục thật để đổi tên (bác sĩ đổi tên bằng Obsidian, lượt trước chết giữa chừng sau khi
      đổi tên, hay tên cũ chỉ là liên kết tượng trưng) ⇒ chỉ đổi khoá manifest: tệp nằm (hoặc sẽ được ghi) ở tên mới, còn thứ nằm
      sau tên cũ KHÔNG còn bị coi là của hệ ⇒ không bị quét xoá.
    Mã băm tệp giữ NGUYÊN ⇒ tệp bác sĩ đã sửa tay vẫn được nhận ra và vẫn được lưu `.bak` trước khi ghi đè."""
    ke_hoach = ke_hoach_doi_ten(vault, mf)
    if ke_hoach and not ap_dung:
        return mf, ke_hoach
    for cu, moi in ke_hoach:
        os.rename(vault / cu, vault / moi)
    tep = {}
    for rel, h in (mf.get("tep") or {}).items():
        giu = True
        for cu, moi in THU_MUC_TEN_CU.items():
            if rel.startswith(cu + "/"):
                rel_moi = moi + rel[len(cu):]
                # Tệp VẪN nằm sau tên cũ (liên kết tượng trưng…) mà tên mới chưa có ⇒ hệ chưa từng ghi ở tên mới và cũng chưa ai
                # xoá nó ⇒ KHÔNG phải «tệp vắng» (21/12/2026): bỏ khoá để lượt này ghi mới ở tên mới.
                giu = (vault / rel_moi).exists() or not (vault / rel).exists()
                rel = rel_moi
                break
        if giu:
            tep[rel] = h
    return dict(mf, tep=tep), ke_hoach


def tham_chieu_duong_dan_cu(vault: Path) -> list[str]:
    """Chỉ ĐỌC `Ghi chú của tôi/`: ghi chú/canvas của bác sĩ còn trỏ bằng ĐƯỜNG DẪN vào tên thư mục cũ (`[[Chỉ mục/…]]`,
    `"file":"Chỉ mục/…"`) sẽ gãy sau khi đổi tên. Hệ KHÔNG sửa hộ (thư mục đó của bác sĩ) — chỉ nêu tên tệp để bác sĩ sửa
    (đổi tên thư mục BẰNG Obsidian thì Obsidian tự sửa các liên kết đó). Liên kết chỉ có TÊN ghi chú (`[[PMID 123]]`) không gãy."""
    thu_muc = vault / THU_MUC_CUA_TOI
    if not thu_muc.is_dir():
        return []
    mau = re.compile(r"(?:\"file\"\s*:\s*\"|\[\[|\]\()(%s)/" % "|".join(re.escape(c) for c in THU_MUC_TEN_CU))
    gay: list[str] = []
    for p in sorted(thu_muc.rglob("*")):
        if p.suffix not in (".md", ".canvas") or not p.is_file():
            continue
        try:
            if mau.search(p.read_text(encoding="utf-8")):
                gay.append(p.relative_to(vault).as_posix())
        except (OSError, UnicodeDecodeError):
            continue
    return gay


_DAU_HIEU_DONG_BO = ("onedrive", "cloudstorage", "mobile documents", "dropbox", "google drive", "googledrive", "icloud")
# Dấu hiệu của riêng cây OneDrive (macOS: ~/Library/CloudStorage/OneDrive-…). CHỈ cây OneDrive mới được miễn, và chỉ khi bác sĩ
# khai (xem `doc_khai_vault`); iCloud/Dropbox/Google Drive, `~/Documents`, `~/Desktop` và cây repo/dữ liệu vẫn LUÔN bị từ chối.
_DAU_HIEU_ONEDRIVE = ("onedrive", "cloudstorage")
TEN_TEP_KHAI_VAULT = ".ebm-obsidian-vault.json"


def doc_khai_vault(home: Path | None = None) -> dict | None:
    """Lời khai vault của bác sĩ ở `~/.ebm-obsidian-vault.json` (theo máy, NGOÀI mọi cây đồng bộ). Chỉ ĐỌC; thiếu/hỏng/sai kiểu ⇒ None.
    Khuôn: {"vault": "<đường dẫn>", "cho_phep_onedrive": true, "duyet": "<nguyên văn lời bác sĩ>", "ngay": "YYYY-MM-DD"}.
    Công cụ KHÔNG tự tạo tệp này: nó là chữ của bác sĩ cho phép đặt vault trong OneDrive, không phải cấu hình sinh tự động."""
    nha = Path(home) if home else Path.home()
    try:
        d = json.loads((nha / TEN_TEP_KHAI_VAULT).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict) or not isinstance(d.get("vault"), str) or not d["vault"].strip():
        return None
    return d


def vault_mac_dinh(home: Path | None = None) -> Path:
    """Vault dùng khi không có `--vault`: biến môi trường `EBM_OBSIDIAN_VAULT` → lời khai của bác sĩ → `~/Obsidian-EBM`.
    Chỉ CHỌN đường dẫn; hợp lệ hay không do `vault_hop_le` phán."""
    nha = Path(home) if home else Path.home()
    env = os.environ.get("EBM_OBSIDIAN_VAULT")
    if env:
        return Path(env).expanduser()
    khai = doc_khai_vault(nha)
    if khai:
        return Path(khai["vault"]).expanduser()
    return nha / "Obsidian-EBM"


def _khai_cho_onedrive(r: Path, home: Path | None) -> bool:
    """Bác sĩ đã khai đúng thư mục `r` được đặt trong OneDrive? Đòi ĐỦ: cùng đường dẫn · `cho_phep_onedrive` đúng kiểu `true` ·
    có chữ `duyet` (nguyên văn lời bác sĩ). Thiếu bất kỳ điều kiện nào ⇒ không miễn (đóng theo mặc định)."""
    khai = doc_khai_vault(home)
    if not khai or khai.get("cho_phep_onedrive") is not True or not str(khai.get("duyet") or "").strip():
        return False
    try:
        return Path(khai["vault"]).expanduser().resolve() == r
    except (OSError, ValueError, RuntimeError):
        return False


def vault_hop_le(vault: Path, goc: Path | None = None, home: Path | None = None) -> tuple[bool, str]:
    """Vault phải NGOÀI cây đồng bộ đám mây và NGOÀI repo/cây dữ liệu. Trả (hợp lệ, lý do nếu không).
    Ngoại lệ DUY NHẤT (02/12/2026, bác sĩ chuyển vault vào OneDrive): thư mục được bác sĩ khai trong `~/.ebm-obsidian-vault.json`
    (`doc_khai_vault`) thì được đặt trong cây OneDrive; mọi cây đồng bộ khác và các rào còn lại giữ nguyên."""
    r = Path(vault).expanduser().resolve()
    thanh = [p.lower() for p in r.parts]
    cho_onedrive = _khai_cho_onedrive(r, home)
    for dau in _DAU_HIEU_DONG_BO:
        if cho_onedrive and dau in _DAU_HIEU_ONEDRIVE:
            continue
        if any(dau in p for p in thanh):
            return False, "đường dẫn chứa «%s» — cây đồng bộ đám mây (hàng nghìn tệp nhỏ sinh lại sẽ làm đám mây đồng bộ rồi)" % dau
    nha = Path(home).resolve() if home else Path.home().resolve()
    for ten in ("Documents", "Desktop"):
        d = nha / ten
        if r == d or d in r.parents:
            return False, "nằm trong ~/%s — máy có thể bật iCloud Drive/OneDrive cho thư mục này" % ten
    for g in (REPO, goc):
        if g is not None:
            g = Path(g).resolve()
            if r == g or g in r.parents or r in g.parents:
                return False, "trùng hoặc lồng với cây dữ liệu/repo %s" % g
    return True, ""


def vault_dung_chung(vault: Path) -> bool:
    """Vault nằm trong một cây đồng bộ đám mây (OneDrive…) — tức nhiều máy cùng thấy ⇒ cần MỘT máy chủ ghi (nhóm A, 12/12/2026).
    Vault cục bộ (`~/Obsidian-EBM`) mỗi máy tự sinh lại nên không cần máy chủ."""
    try:
        thanh = [p.lower() for p in Path(vault).expanduser().resolve().parts]
    except (OSError, RuntimeError):
        thanh = [p.lower() for p in Path(vault).parts]
    return any(dau in p for dau in _DAU_HIEU_DONG_BO for p in thanh)


def xet_may_chu(vault: Path):
    """Phán quyết máy chủ ghi vault cho lượt này (`obsidian_may_chu.KetQua`); mô-đun không nạp được ⇒ None (hành vi cũ)."""
    if MC is None:
        return None
    return MC.xet(vault, vault_dung_chung(vault))


def quet_ban_xung_dot(vault: Path, mf: dict, mc=None) -> list | None:
    """Bản xung đột OneDrive trong vault (chỉ đọc tên tệp). Lỗi/không nạp được ⇒ None (⚪ «không quét được», KHÔNG phải «không có»)."""
    if MC is None:
        return None
    try:
        return MC.quet_xung_dot(vault, MC.ten_may_biet(getattr(mc, "may_chu", None)), set((mf.get("tep") or {}).keys()))
    except Exception:  # noqa: BLE001 — kết nối phụ: không làm sập lượt sinh, nói ra «không quét được»
        return None


def cay_chinh_tu_git() -> Path | None:
    """Gốc cây CHÍNH khi chạy từ worktree: git config ebm.cayChinh (cùng quy ước các công cụ khác)."""
    try:
        r = subprocess.run(["git", "-C", str(REPO), "config", "--get", "ebm.cayChinh"], capture_output=True, text=True,
                           timeout=10, encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    cay = Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None
    return cay if cay is not None and cay.is_dir() else None


def goc_du_lieu(chi_dinh: str | None = None) -> Path:
    """Thư mục chứa `EBM-Dashboards/` (ngoài git): tham số → repo này → cây chính (worktree)."""
    if chi_dinh:
        return Path(chi_dinh).expanduser().resolve()
    if (REPO / "EBM-Dashboards").is_dir():
        return REPO
    return cay_chinh_tu_git() or REPO


def lam_sach_ten_tep(s: str, toi_da: int = 90) -> str:
    """Tên tệp an toàn cho macOS + Windows + liên kết Obsidian (bỏ `\\/:*?"<>|#^[]`, ký tự điều khiển, đuôi chấm/khoảng trắng)."""
    s = unicodedata.normalize("NFC", str(s or ""))
    s = re.sub(r'[\\/:*?"<>|#^\[\]\x00-\x1f]', "", s)
    s = re.sub(r"\s+", " ", s).strip().rstrip(". ")
    if len(s) > toi_da:
        s = s[:toi_da].rstrip(". ")
    if re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", s or ""):
        s = "_" + s
    return s or "khong-ten"


def yaml_gia_tri(v) -> str:
    """Giá trị YAML tối thiểu: chuỗi/danh sách ⇒ JSON (hợp lệ YAML), bool/int giữ nguyên."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return json.dumps(v, ensure_ascii=False)


def khung_yaml(truong: dict) -> str:
    dong = ["---"]
    for k, v in truong.items():
        dong.append("%s: %s" % (k, yaml_gia_tri(v)))
    dong.append("---")
    return "\n".join(dong)


RE_SAO_DON = re.compile(r"(?<![\\*])\*(?!\*)")


def esc_md(s) -> str:
    """Chống chữ trong dữ liệu làm vỡ liên kết `[[ ]]` hoặc bảng; giữ nguyên nội dung đọc được. Dấu «*» ĐƠN («HLA-B*58:01») thoát thành
    «\\*»: hai dấu trên một dòng bị hiểu là in nghiêng và biến mất (đo 22/12/2026: 189 tên alen ở 22 ghi chú). «**…**» và dấu đã thoát
    giữ nguyên ⇒ gọi hai lần không đổi. Cùng luật ở mọi mô-đun obsidian_*."""
    s = str(s if s is not None else "").replace("\r\n", "\n").replace("\r", "\n")
    return RE_SAO_DON.sub(r"\\*", s.replace("[[", "[\\[").replace("]]", "]\\]"))


def o_bang(s) -> str:
    """Ô bảng Markdown: không xuống dòng, không dấu gạch đứng."""
    return esc_md(s).replace("\n", " ").replace("|", "¦").strip()


def thang_tag(s: str) -> str:
    """Tag Obsidian hợp lệ (không khoảng trắng, không `#`, không `/` lồng)."""
    s = re.sub(r"[\\/:*?\"<>|#^\[\]\s]+", "-", unicodedata.normalize("NFC", str(s or "")).strip())
    return s.strip("-").lower() or "khac"


def chuan_pmid(v) -> str:
    s = re.sub(r"(?i)^pmid[:\s]*", "", str(v or "").strip())
    return s if re.fullmatch(r"\d{1,9}", s) else ""


def chuan_doi(v) -> str:
    s = str(v or "").strip()
    s = re.sub(r"(?i)^(https?://(dx\.)?doi\.org/|doi:\s*)", "", s).strip().lower()
    return s if re.fullmatch(r"10\.\d{4,9}/\S+", s) else ""


_NGAY_VI = re.compile(r"^(?:ngày\s+)?(\d{1,2})\s+tháng\s+(\d{1,2})\s*,?\s+năm\s+(\d{4})\b", re.IGNORECASE)


def doc_ngay(s) -> dt.date | None:
    """Ngày từ `meta.updated` của dashboard: ISO `2026-06-08`, `08/06/2026`, hoặc chữ Việt «08 tháng 6 năm 2026» (7 dashboard ghi
    kiểu này — trước 02/12/2026 bị coi «không rõ» ở trang Độ tươi). Không đọc được ⇒ None (KHÔNG đoán)."""
    s = str(s or "").strip()
    for dang in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(s[:10], dang).date()
        except ValueError:
            continue
    m = _NGAY_VI.match(s)
    if m:
        try:
            return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            return None
    return None


def ngay_iso(s) -> str:
    """Ngày chuẩn ISO của `meta.updated` (thuộc tính `cap_nhat_ngay` cho Bases); không đọc được ⇒ chuỗi rỗng."""
    d = doc_ngay(s)
    return d.isoformat() if d else ""


def so_thang_giua(a: dt.date, b: dt.date) -> int:
    return max(0, (b.year - a.year) * 12 + (b.month - a.month) - (1 if b.day < a.day else 0))


# ───────────────────────────── nguồn rút bài (đọc, không ghi) ─────────────────────────────
@dataclass
class NguonRut:
    """Kết quả tra rút bài cho một tập định danh. Bất đối xứng: dương tính ⇒ nêu; còn lại KHÔNG bao giờ là «sạch»."""
    duong_tinh: dict = field(default_factory=dict)   # {(loai, gia_tri): 'retracted'|'expression_of_concern'}
    giai: dict = field(default_factory=dict)         # {(loai, gia_tri): 'rut-va-thay'|'rut-da-xem-xet'} — chỉ cho bản ghi 'retracted'
    da_kiem: set = field(default_factory=set)        # {(loai, gia_tri)} có dấu vết kiểm còn hạn
    ghi: dict = field(default_factory=dict)          # {(loai, gia_tri): ghi chú về bản ghi dương tính}
    loi: str = ""                                    # ≠ "" ⇒ không đọc được nguồn: mọi thứ là «chưa kiểm»

    def tra(self, pmid: str, doi: str) -> tuple[str, str]:
        """(mã, ghi chú) cho một mục — mã thuộc MA_RUT."""
        khoa = [("pmid", pmid)] if pmid else []
        if doi:
            khoa.append(("doi", doi))
        if not khoa:
            return "chua-kiem-rut-bai", self.loi or "mục không có PMID/DOI (chỉ có URL) nên không kiểm được rút bài"
        # Tín hiệu DƯƠNG TÍNH xét trước `loi`: sổ xác minh hỏng không được che điều bản ghi PubMed đã nêu.
        tt = [self.duong_tinh[k] for k in khoa if k in self.duong_tinh]
        ghi = " ".join(self.ghi[k] for k in khoa if k in self.ghi)
        if "retracted" in tt:
            # Hạ xuống mã «đã giải» CHỈ khi MỌI định danh mang tín hiệu rút đều đã có cách giải; một định danh rút thật ⇒ «đã rút».
            giai = [self.giai.get(k) for k in khoa if self.duong_tinh.get(k) == "retracted"]
            if giai and all(giai):
                return ("rut-va-thay" if "rut-va-thay" in giai else "rut-da-xem-xet"), ghi
            return "da-rut", ghi
        if tt:
            return "quan-ngai", ghi
        if self.loi:
            return "chua-kiem-rut-bai", self.loi
        if any(k in self.da_kiem for k in khoa):
            return "da-kiem-con-han", ""
        return "chua-kiem-rut-bai", LOI_CHUA_KIEM


def ham_kiem_so_ky_rut_bai():
    """Hàm kiểm sổ ký rút bài CỦA CHÍNH CỔNG (`verify_dashboard._da_xem_xet_thong_bao_dinh_chinh`), hoặc None.

    Không chép luật: dùng lại bộ nạp của bản đọc chứng cứ (`build_ban_doc_chung_cu._ham_kiem_so_ky_rut_bai`) — điều kiện hợp lệ của
    một chữ ký (vân tay tập thông báo, người ký, ngày thật, lý do đủ dài) chỉ sống ở cổng. Không nạp được ⇒ None ⇒ mọi mục CHƯA KÝ."""
    try:
        bd = nap_module(REPO / "tools" / "build_ban_doc_chung_cu.py", "ebm_obs_ban_doc")
        ham = bd._ham_kiem_so_ky_rut_bai()
        return ham if callable(ham) else None
    except Exception:   # noqa: BLE001 — fail-closed: không kiểm được chữ ký = chưa ký
        return None


def _da_ky_xem_xet(kiem_ky, goc: Path, bg: dict) -> dict | None:
    """Bản ghi chữ ký hợp lệ cho `bg` (sổ `rut-bai-da-xem-xet.json` của EBM-Dashboards), hoặc None. Lỗi bất kỳ ⇒ None."""
    if kiem_ky is None:
        return None
    try:
        xem = kiem_ky(goc / "EBM-Dashboards" / "_ban_sao_obsidian.html", bg)
    except Exception:   # noqa: BLE001
        return None
    return xem if isinstance(xem, dict) and xem else None


def nap_nguon_rut(cac_dinh_danh: list[str], goc: Path, dung_rw: bool = True) -> NguonRut:
    """Đọc sổ xác minh nguồn + nền Retraction Watch ngoại tuyến bằng CHÍNH hàm của cổng (một nguồn sự thật)."""
    duong_so = goc / "EBM-Dashboards" / ".so-xac-minh-nguon.json"
    try:
        so = nap_module(REPO / "tools" / "so_xac_minh_nguon.py", "ebm_obs_so")
        so.SO = duong_so
        ids = sorted({x for x in cac_dinh_danh if x})
        ra = NguonRut()
        kiem_ky = None
        for bg in so.dinh_danh_da_rut(ids):
            k = (str(bg.get("loai", "")).lower(), str(bg.get("gia_tri", "")).strip().lower())
            ra.duong_tinh[k] = "retracted" if bg.get("tinh_trang") == "retracted" else "expression_of_concern"
            if ra.duong_tinh[k] == "retracted":
                if bg.get("rut_va_thay"):
                    ra.giai[k] = "rut-va-thay"
                elif bg.get("sua_loi_bi_rut"):
                    kiem_ky = kiem_ky or ham_kiem_so_ky_rut_bai()
                    xem = _da_ky_xem_xet(kiem_ky, goc, bg)
                    if xem:
                        ra.giai[k] = "rut-da-xem-xet"
                        bg = dict(bg, _xem=xem)
            phan = []
            if bg.get("rut_va_thay"):
                phan.append("bản gốc bị rút và ĐÃ ĐƯỢC THAY — trích đúng bản đã thay.")
            if bg.get("_xem"):
                x = bg["_xem"]
                phan.append("Thông báo rút (%s) là của một BẢN ĐÍNH CHÍNH bị rút, không phải bài chính — bác sĩ %s đã xem xét ngày %s: %s"
                            % (", ".join(str(i) for i in (bg.get("thong_bao_ids") or [])) or "?", x.get("da_xem_boi") or "?",
                               x.get("ngay") or "?", str(x.get("ly_do") or "").strip()))
            elif bg.get("sua_loi_bi_rut"):
                phan.append("Thông báo rút có thể là của một BẢN ĐÍNH CHÍNH — CHƯA có chữ ký xem xét hợp lệ trong sổ «rut-bai-da-xem-xet» "
                            "nên vẫn coi là đã rút (mẫu chờ ký: `python3 tools/mau_ky_rut_bai.py`).")
            if bg.get("kiem_luc"):
                phan.append("Kiểm ngày %s." % bg["kiem_luc"])
            if bg.get("nguon"):
                phan.append("Nguồn xác minh: %s." % bg["nguon"])
            ra.ghi[k] = " ".join(phan)
        pv = so.pham_vi_kiem_rut_bai(ids)
        for dd in pv.get("co", []):
            loai = "pmid" if re.fullmatch(r"\d{1,9}", dd) else "doi"
            ra.da_kiem.add((loai, dd.strip().lower()))
        rw = None
        if dung_rw:
            try:
                rw = so.rut_bai_retraction_watch_ngoai_tuyen([x for x in ids if re.fullmatch(r"\d{1,9}", x)])
            except Exception:   # noqa: BLE001 — thiếu nền = không thêm dương tính, KHÔNG phải «sạch»
                rw = None
        for bg in rw or []:
            k = (str(bg.get("loai", "pmid")).lower(), str(bg.get("gia_tri", "")).strip().lower())
            ra.duong_tinh[k] = "retracted" if bg.get("tinh_trang") == "retracted" else "expression_of_concern"
            # Retraction Watch là phán quyết ĐỘC LẬP với sổ: «retract and replace» của nó cũng giải được; một phán quyết rút
            # thường của nó ⇒ bỏ mọi cách giải từ sổ (chữ ký xem xét chỉ đúng khi RW im lặng — điều kiện của cổng).
            if ra.duong_tinh[k] == "retracted" and bg.get("rut_va_thay"):
                ra.giai.setdefault(k, "rut-va-thay")
            else:
                ra.giai.pop(k, None)
        return ra
    except Exception as e:   # noqa: BLE001 — sổ hỏng/vắng module ⇒ mọi mục «chưa kiểm», nói rõ ở trang đầu
        return NguonRut(loi="không đọc được sổ rút bài (%s: %s) — coi như CHƯA KIỂM toàn bộ" % (type(e).__name__, str(e)[:120]))


# ───────────────────────────── đọc dashboard + cổng ─────────────────────────────
@dataclass
class ChuDe:
    slug: str
    tep: str
    sha: str
    data: dict
    cong_ma: int = 0
    data_goc: dict | None = None   # dữ liệu dashboard NGUYÊN VĂN (trước khi bỏ nhãn đơn vị) — chỉ để đo, không hiện lên vault


def slug_chu_de(ten_tep: str) -> str:
    s = re.sub(r"\.html?$", "", ten_tep)
    s = re.sub(r"^WebDashboard_", "", s)
    s = re.sub(r"^EBM_(VanDeCuThe_)?", "", s)
    return lam_sach_ten_tep(s) or "capnhat"


def doc_dashboard(duong: Path) -> tuple[dict | None, str]:
    """Bóc khối `const DATA` bằng chính hàm của bản đọc (một nguồn). Hỏng ⇒ (None, lý do)."""
    try:
        bd = nap_module(REPO / "tools" / "build_ban_doc_chung_cu.py", "ebm_obs_bd")
        d = bd.extract_data(duong.read_text(encoding="utf-8"))
    except SystemExit as e:
        return None, "không đọc được khối DATA: %s" % str(e)[:120]
    except (OSError, UnicodeDecodeError, ValueError, ImportError) as e:
        return None, "không đọc được dashboard: %s" % str(e)[:120]
    return (d, "") if isinstance(d, dict) else (None, "khối DATA không phải đối tượng")


# Trường mô tả BÀI BÁO GỐC chứ không mô tả dashboard — không quét dấu hiệu giả ở đây (17/12/2026): lời lý giải AMSTAR-2 nêu đúng sự
# thật «số đăng ký PROSPERO trong bài là placeholder 'XXXX'» từng làm hai chủ đề thật (Cấp cứu ban đầu · Đau cân cơ) bị loại khỏi vault.
TRUONG_MO_TA_BAI_GOC = ("critical_appraisal",)


def la_mau_gia(data: dict) -> bool:
    """Dashboard GIẢ/MẪU khi khối DATA mang dấu hiệu mẫu — quét mọi trường TRỪ phần thẩm định bài gốc (`TRUONG_MO_TA_BAI_GOC`)."""
    sach = dict(data)
    if isinstance(data.get("items"), list):
        sach["items"] = [{k: v for k, v in it.items() if k not in TRUONG_MO_TA_BAI_GOC} if isinstance(it, dict) else it
                         for it in data["items"]]
    blob = json.dumps(sach, ensure_ascii=False).lower()
    return any(m in blob for m in DAU_HIEU_GIA)


def chay_cong(duong_dash: Path, goc: Path, han_giay: int = 180) -> dict:
    """Chạy cổng liêm chính NGOẠI TUYẾN trên một dashboard. {'ma': int|None, 'loi': [...], 'ly_do': str}."""
    vd = goc / "EBM-Dashboards" / "tools" / "verify_dashboard.py"
    if not vd.exists():
        return {"ma": None, "loi": [], "ly_do": "thiếu EBM-Dashboards/tools/verify_dashboard.py"}
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([sys.executable, "-B", str(vd), str(duong_dash)], cwd=str(goc), capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=han_giay, env=env)
    except subprocess.TimeoutExpired:
        return {"ma": None, "loi": [], "ly_do": "cổng quá giờ (%ds)" % han_giay}
    except OSError as e:
        return {"ma": None, "loi": [], "ly_do": "không chạy được cổng: %s" % str(e)[:100]}
    loi = [ln.strip() for ln in (r.stdout or "").splitlines() if "✗" in ln][:3]
    return {"ma": r.returncode, "loi": loi, "ly_do": ""}


def cong_con_han(rec: dict | None, sha: str, sha_cong: str, bay_gio: dt.datetime) -> bool:
    """Kết quả cổng đã cache còn dùng được? (cùng băm dashboard, cùng băm cổng, chưa quá HAN_CONG_NGAY, có mã thật)."""
    if not rec or rec.get("sha") != sha or rec.get("verify_sha") != sha_cong or rec.get("cong_ma") is None:
        return False
    try:
        luc = dt.datetime.fromisoformat(str(rec.get("cong_luc")))
    except ValueError:
        return False
    return (bay_gio - luc).days < HAN_CONG_NGAY


# Bước dọn trùng của hub (`EBM_MASTER/tools/dedupe.py`) dời bản dashboard cũ sang `EBM_MASTER/BACKUPS/duplicates_<ngày>/EBM-Dashboards__<tên>`.
# Đợt dời trước mốc này đã rời vault từ lâu ⇒ không đưa trở lại.
DOI_TRUNG_TU = "20261222"
_RE_TEP_DA_DOI = re.compile(r"EBM-Dashboards__(WebDashboard_.+\d{8}\.html)")


def tep_dashboard(goc: Path) -> dict[str, Path]:
    """{tên tệp: đường dẫn} của mọi dashboard dựng vault: `EBM-Dashboards/` và bản cũ đã bị dọn trùng dời sang BACKUPS.

    Đo 22/12/2026: dọn trùng dời 276/605 bản ⇒ chủ đề xuất còn 54%, vừa trên `NGUONG_GIAM`, nên vault trong OneDrive sẽ bị xoá một loạt
    276 ghi chú, và `ngay_nguon_doi` mất lịch sử nên ngày của nguồn trông mới hơn thật. Bản đã dời CHỈ là lịch sử: phải có bản MỚI HƠN cùng
    lát cắt còn ở `EBM-Dashboards/`, nên không bao giờ thành bản hiện hành."""
    cac = {p.name: p for p in sorted((goc / "EBM-Dashboards").glob("WebDashboard_*.html"))}
    moi_nhat: dict[str, str] = {}
    for ten in cac:
        moi_nhat[lat_cat(ten)] = max(moi_nhat.get(lat_cat(ten), ""), ngay_trong_ten(ten))
    for thu_muc in sorted((goc / "EBM_MASTER" / "BACKUPS").glob("duplicates_*")):
        if not DOI_TRUNG_TU <= thu_muc.name[len("duplicates_"):] <= "99999999":
            continue
        for p in sorted(thu_muc.glob("EBM-Dashboards__WebDashboard_*.html")):
            m = _RE_TEP_DA_DOI.fullmatch(p.name)
            if m and m[1] not in cac and ngay_trong_ten(m[1]) < moi_nhat.get(lat_cat(m[1]), ""):
                cac[m[1]] = p
    return dict(sorted(cac.items()))


def la_ban_da_doi(tep: Path) -> bool:
    return tep.parent.name.startswith("duplicates_")


def thu_thap(goc: Path, nguon_cu: dict, bay_gio: dt.datetime, ham_cong=chay_cong) -> tuple[list[ChuDe], list[dict], dict]:
    """Đọc mọi dashboard; trả (các chủ đề ĐƯỢC xuất, danh sách KHÔNG xuất kèm lý do, bản ghi nguồn mới cho manifest)."""
    thu_muc = goc / "EBM-Dashboards"
    vd = thu_muc / "tools" / "verify_dashboard.py"
    sha_cong = sha16(vd.read_bytes()) if vd.exists() else ""
    buoc: list[dict] = []
    for ten, tep in tep_dashboard(goc).items():
        try:
            tho = tep.read_bytes()
        except OSError as e:
            buoc.append({"tep": tep, "ten": ten, "loi": "không đọc được tệp: %s" % str(e)[:80]})
            continue
        buoc.append({"tep": tep, "ten": ten, "sha": sha16(tho)})
    can_cong = []
    for b in buoc:
        if "loi" in b:
            continue
        data, loi = doc_dashboard(b["tep"])
        b["data"], b["loi"] = data, loi
        if data is None:
            continue
        if data.get("meta", {}).get("kind") == "cong-cu" or not data.get("items"):
            b["loi"] = "công cụ hỗ trợ/không có thẻ chứng cứ — không thuộc kho chứng cứ"
        elif la_mau_gia(data):
            b["loi"] = "dashboard giả/mẫu (placeholder) — không đưa vào kho lâm sàng"
        elif la_ban_da_doi(b["tep"]) and (nguon_cu.get(b["ten"]) or {}).get("sha") == b["sha"] and nguon_cu[b["ten"]].get("cong_ma") is not None:
            # Bản lịch sử không đổi một byte: giữ kết quả cổng lần đo cuối, kèm đúng ngày và đúng bản cổng đã đo. Đo lại ở BACKUPS sẽ báo đỏ
            # giả vì cổng tìm sổ chữ ký rút bài cạnh tệp.
            cu = nguon_cu[b["ten"]]
            b["cong"] = {"ma": cu["cong_ma"], "loi": cu.get("cong_loi", []), "luc": cu.get("cong_luc"), "verify_sha": cu.get("verify_sha")}
        elif cong_con_han(nguon_cu.get(b["ten"]), b["sha"], sha_cong, bay_gio):
            b["cong"] = {"ma": nguon_cu[b["ten"]]["cong_ma"], "loi": nguon_cu[b["ten"]].get("cong_loi", []),
                         "luc": nguon_cu[b["ten"]]["cong_luc"]}
        else:
            can_cong.append(b)
    if can_cong:
        with ThreadPoolExecutor(SO_LUONG_CONG_SONG_SONG) as ex:
            for b, kq in zip(can_cong, ex.map(lambda x: ham_cong(x["tep"], goc), can_cong)):
                b["cong"] = {"ma": kq["ma"], "loi": kq.get("loi", []), "luc": bay_gio.replace(microsecond=0).isoformat(),
                             "ly_do": kq.get("ly_do", "")}
    duoc: list[ChuDe] = []
    khong: list[dict] = []
    nguon_moi: dict = {}
    da_dung: set[str] = set()
    for b in buoc:
        rec = {"sha": b.get("sha", "")}
        cong = b.get("cong")
        if cong is not None:
            rec.update({"cong_ma": cong["ma"], "cong_luc": cong["luc"], "cong_loi": cong.get("loi", []),
                        "verify_sha": cong.get("verify_sha", sha_cong)})
        if b.get("loi"):
            khong.append({"tep": b["ten"], "ly_do": b["loi"]})
            rec["trang_thai"] = "khong-xuat"
        elif cong is None or cong["ma"] is None:
            ly = (cong or {}).get("ly_do") or "cổng chưa đo được"
            khong.append({"tep": b["ten"], "ly_do": "cổng liêm chính CHƯA ĐO ĐƯỢC (%s) — không xuất" % ly})
            rec["trang_thai"] = "khong-xuat"
        elif cong["ma"] != 0:
            khong.append({"tep": b["ten"], "ly_do": "cổng liêm chính FAIL (mã %s): %s" % (cong["ma"], " | ".join(cong.get("loi", [])) or "xem verify_dashboard.py")})
            rec["trang_thai"] = "khong-xuat"
        else:
            slug = slug_chu_de(b["ten"])
            if slug in da_dung:
                slug = lam_sach_ten_tep("%s-%s" % (slug, b["sha"][:6]))
            da_dung.add(slug)
            duoc.append(ChuDe(slug=slug, tep=b["ten"], sha=b["sha"], data=b["data"], cong_ma=0))
            rec["trang_thai"] = "xuat"
            rec["slug"] = slug
        nguon_moi[b["ten"]] = rec
    return duoc, khong, nguon_moi


# ───────────────────────────── dựng ghi chú ─────────────────────────────
def dinh_danh_muc(it: dict) -> tuple[str, str]:
    return chuan_pmid(it.get("pmid")), chuan_doi(it.get("doi"))


def khoa_hub(pmid: str, doi: str) -> tuple[str, str] | None:
    if pmid:
        return ("PMID", pmid)
    if doi:
        return ("DOI", doi)
    return None


def doi_ve_pmid(cac_chu_de: list[ChuDe], kho: dict | None = None) -> dict[str, str]:
    """{DOI: PMID} của các mục CHỈ ghi DOI mà DOI đó ứng đúng một PMID — bảng gộp mà `dien_pmid_tu_doi` dùng. Manifest ghi lại
    (`gop_doi`) để công cụ đối chiếu ngoài vault biết hồ sơ «DOI …» của bài đó nay là hồ sơ «PMID …», không báo thiếu giả."""
    bang: dict[str, set] = {}
    chi_doi: set = set()
    for cd in cac_chu_de:
        for it in cd.data.get("items") or []:
            p, d = dinh_danh_muc(it)
            if p and d:
                bang.setdefault(d, set()).add(p)
            elif d:
                chi_doi.add(d)
    for p, b in (kho or {}).items():
        d = chuan_doi((b or {}).get("doi"))
        if d and chuan_pmid(p):
            bang.setdefault(d, set()).add(chuan_pmid(p))
    return {d: next(iter(bang[d])) for d in sorted(chi_doi) if len(bang.get(d, ())) == 1}


def ho_so_da_gop(mf: dict) -> dict[str, str]:
    """{tên hồ sơ «DOI …» đã gộp: tên hồ sơ «PMID …» đang có} theo manifest — chỉ khi hồ sơ PMID đó CÓ thật trong vault."""
    tep = (mf or {}).get("tep") or {}
    ra = {}
    for d, p in ((mf or {}).get("gop_doi") or {}).items():
        moi = ten_hub("PMID", str(p))
        if "%s/%s.md" % (THU_MUC_BANG_CHUNG, moi) in tep:
            ra[ten_hub("DOI", str(d))] = moi
    return ra


RE_KHOI_RAO = re.compile(r"(^```.*?^```[ \t]*$)", re.S | re.M)


def gon_dong_trong(van: str) -> str:
    """Nhiều dòng trống liền nhau ⇒ một dòng trống, NGOÀI khối mã/sơ đồ (đo 22/12/2026: 616 ghi chú có khoảng trống đôi)."""
    if "\n\n\n" not in van:
        return van
    manh = RE_KHOI_RAO.split(van)
    return "".join(x if i % 2 else re.sub(r"\n{3,}", "\n\n", x) for i, x in enumerate(manh))


def dien_pmid_tu_doi(cac_chu_de: list[ChuDe], kho: dict | None = None) -> list[ChuDe]:
    """MỘT BÀI MỘT HỒ SƠ (22/12/2026): mục chỉ ghi DOI mà DOI đó ứng ĐÚNG MỘT PMID (theo mục khác của kho dashboard, hoặc theo kho trích
    dẫn PubMed `kho` {pmid: {doi…}}) ⇒ điền PMID vào BẢN SAO trong bộ nhớ, để mọi phép tra (hồ sơ nguồn, rút bài, lệch giữa chủ đề, so
    hai bản nối tiếp) thấy cùng một bài. Đo: 10 bài có hai hồ sơ, 2 chỗ lệch bị giấu (KDIGO 2022: Áp dụng ↔ Cân nhắc). DOI ứng nhiều PMID ⇒
    không gộp. Dashboard không đổi; chủ đề không có gì để điền trả về nguyên đối tượng."""
    mot = doi_ve_pmid(cac_chu_de, kho)
    ra = []
    for cd in cac_chu_de:
        items = cd.data.get("items") or []
        moi = [({**it, "pmid": mot[dinh_danh_muc(it)[1]]} if not dinh_danh_muc(it)[0] and dinh_danh_muc(it)[1] in mot else it) for it in items]
        if all(a is b for a, b in zip(moi, items)):
            ra.append(cd)
        else:
            ra.append(ChuDe(slug=cd.slug, tep=cd.tep, sha=cd.sha, data={**cd.data, "items": moi}, cong_ma=cd.cong_ma,
                            data_goc=cd.data_goc if cd.data_goc is not None else cd.data))
    return ra


def ten_hub(loai: str, gia_tri: str) -> str:
    return lam_sach_ten_tep("%s %s" % (loai, gia_tri.replace("/", "_")), toi_da=110)


def lap_ten_hub(cac_khoa) -> dict:
    """{khoá hub: tên tệp duy nhất}. Hai định danh chỉ khác ký tự bị lọc (`# ^ [ ] |`…) KHÔNG làm sập lượt: thêm hậu tố băm."""
    ra: dict = {}
    da: set = set()
    for k in sorted(cac_khoa):
        ten = ten_hub(*k)
        if ten in da:
            ten = lam_sach_ten_tep("%s-%s" % (ten, sha16("%s|%s" % k)[:6]), toi_da=120)
        da.add(ten)
        ra[k] = ten
    return ra


def tat_ca_dinh_danh(cac_chu_de: list[ChuDe]) -> list[str]:
    ds: set[str] = set()
    for cd in cac_chu_de:
        for it in cd.data.get("items") or []:
            p, d = dinh_danh_muc(it)
            if p:
                ds.add(p)
            if d:
                ds.add(d)
    return sorted(ds)


def _num(x) -> str:
    return str(int(x)) if isinstance(x, float) and x == int(x) else str(x)


# Ô `ci` mở đầu bằng một khoảng số («0.59–0.95», «1,02 đến 1,37») mới được gắn nhãn khoảng tin cậy. Đo 05/12/2026: 162 mục không có
# ước lượng điểm ghi văn mô tả kết cục vào `ci` («8,83 so với 10,38 tử vong/1.000 người-năm; p=0,03…») — gắn nhãn lên văn đó là trình
# bày sai số liệu.
_SO_KTC = r"([-−]?\d+(?:[.,]\d+)?)\s*(%?)"
RE_DAU_KHOANG_TIN_CAY = re.compile(r"^\s*" + _SO_KTC + r"\s*(?:[-–—→]|to\b|đến|tới)\s*" + _SO_KTC)
# Mức tin cậy mà NGUỒN ghi (đo 22/12/2026: 97,5% · 96% · 95,3% · 90% · khoảng khả tín Bayes) — trước đây mọi khoảng đều bị in «95% CI».
_CHU_KTC = r"(?:KTC|CrI|\bCI\b|khoảng tin cậy|khoảng khả tín)"
RE_MUC_KTC = re.compile(r"(?i)" + _CHU_KTC + r"[^()\d%]{0,20}(\d{2}(?:[.,]\d+)?)\s*%|(\d{2}(?:[.,]\d+)?)\s*%\s*" + _CHU_KTC)
RE_BAYES = re.compile(r"(?i)\bCrI\b|bayes|khoảng khả tín")
RE_CHI_NHAN_KTC = re.compile(r"(?i)^\s*(?:\d{2}(?:[.,]\d+)?\s*%\s*)?" + _CHU_KTC + r"(?:\s+tin cậy)?(?:\s+bayes)?(?:\s*\d{2}(?:[.,]\d+)?\s*%)?\s*$")


def so_vi(x, chac: bool = True) -> str:
    """Số theo cách viết tiếng Việt (dấu phẩy thập phân), KHÔNG thêm hay bớt chữ số. Chuỗi «1.234» không chắc là thập phân hay hàng
    nghìn (`chac` False) ⇒ giữ nguyên. Dấu trừ dùng «−»."""
    t = _num(x).strip()
    if not re.fullmatch(r"[-−]?\d+(?:[.,]\d+)?", t):
        return t
    if not chac and re.fullmatch(r"[-−]?[1-9]\d*\.\d{3}", t):
        return t.replace("-", "−")
    return t.replace(".", ",").replace("-", "−")


def _bang_so(t: str, so) -> bool:
    try:
        return so is not None and abs(float(t.replace(",", ".").replace("−", "-")) - float(so)) < 1e-9
    except (TypeError, ValueError):
        return False


def _nhan_ktc(*chu: str) -> str:
    """«KTC 95%» mặc định; mức khác hoặc khoảng khả tín Bayes («CrI») khi chính nguồn ghi ở thước đo hay ngay sau khoảng."""
    van = " ".join(chu)
    m, b = RE_MUC_KTC.search(van), RE_BAYES.search(van)
    muc = (m.group(1) or m.group(2)).replace(".", ",") + "%" if m else ("" if b else "95%")
    return ("CrI" if b else "KTC") + ((" " + muc) if muc else "")


def _uoc_luong(e: dict):
    """Ước lượng điểm: `hr` (khuôn thường gặp) hoặc `value`."""
    return e.get("hr") if e.get("hr") is not None else e.get("value")


def hieu_so(e) -> str:
    """Hiệu số định lượng của một mục: «<thước đo> = <ước lượng> (KTC 95% <khoảng>)». Không có ước lượng điểm ⇒ «<kết cục>: <mô tả>» —
    nhãn khoảng tin cậy chỉ gắn khi ô `ci` thật sự mở đầu bằng một khoảng số; tên kết cục (`measure`) không bao giờ bị bỏ; chữ đứng sau
    khoảng số đặt RA NGOÀI ngoặc, nguyên văn. Có `lo`/`hi` mà `ci` không mở đầu bằng khoảng số ⇒ in khoảng từ `lo`/`hi`, không gán mức mà
    dashboard không ghi, rồi mới tới chữ của `ci`. Dạng `value` + `outcome` (đo 22/12/2026: 16 mục) ⇒ kèm tên kết cục vì `measure` chỉ là «RR»."""
    if not isinstance(e, dict):
        return ""
    val, ci = _uoc_luong(e), re.sub(r"\s+", " ", str(e.get("ci") or "")).strip()
    do = re.sub(r"\s+", " ", str(e.get("measure") or "")).strip()
    if val is None and not ci:
        return ""
    k = RE_DAU_KHOANG_TIN_CAY.match(ci)
    khoang = duoi = ""
    if k:
        a, pa, b, pb = k.groups()
        chac_a = _bang_so(a, e.get("lo")) or "," in a or bool(re.fullmatch(r"[-−]?0\.\d+", b))
        chac_b = _bang_so(b, e.get("hi")) or "," in b or bool(re.fullmatch(r"[-−]?0\.\d+", a))
        a_, b_ = so_vi(a, chac_a or chac_b) + pa, so_vi(b, chac_a or chac_b) + pb
        con = ci[k.end():].strip()
        ngoac = re.match(r"^\(((?:[^()]|\([^()]*\))*)\)", con)
        trong = ngoac.group(1).strip() if ngoac else ""
        khoang = "%s %s" % (_nhan_ktc(do, trong if RE_CHI_NHAN_KTC.match(trong) else ""),
                            (a_ + " đến " + b_) if "−" in a_ + b_ else (a_ + "–" + b_))
        if ngoac:
            con = con[ngoac.end():].strip()
            duoi = "" if RE_CHI_NHAN_KTC.match(trong) else "; " + trong
        if con:
            duoi += con if con[0] in ";.," else " " + con
    elif val is not None and e.get("lo") is not None and e.get("hi") is not None:
        a_, b_ = so_vi(e["lo"]), so_vi(e["hi"])
        khoang, duoi = "khoảng " + ((a_ + " đến " + b_) if "−" in a_ + b_ else (a_ + "–" + b_)), ("; " + ci) if ci else ""
        if e.get("hr") is None:
            kc = re.sub(r"\s+", " ", str(e.get("outcome") or e.get("label") or "")).strip()
            duoi += ("; kết cục: " + kc) if kc else ""
    do_ngan = re.sub(r"\s*\(([^()]*)\)", lambda m: "" if RE_CHI_NHAN_KTC.match(m.group(1)) else m.group(0), do).strip() if khoang else do
    if val is not None:
        dau = "%s = %s" % (do_ngan or do or str(e.get("type") or "").strip() or "Hiệu số", so_vi(val))
        return dau + (" (%s)%s" % (khoang, duoi) if khoang else ("; " + ci if ci else ""))
    nd = (khoang + duoi) if khoang else ci
    return "%s: %s" % (do_ngan or do, nd) if do else nd


def _cac_so(t: str) -> set:
    return {round(abs(float(x.replace(",", "."))), 6) for x in re.findall(r"\d+(?:[.,]\d+)?", t)}


def hieu_qua_day_du(it: dict) -> str:
    """Chữ «Hiệu quả trên kết cục» của một khuyến cáo: văn của dashboard; văn đó THIẾU bất kỳ con số nào của hiệu số có cấu trúc (ước lượng
    điểm, hai cận, hay số nằm trong chữ của ô `ci`; so theo giá trị) ⇒ đặt hiệu số thành câu riêng ở TRƯỚC, không trộn vào câu có thể đang
    nói về nghiên cứu khác. Đo 22/12/2026: 77 khuyến cáo thiếu ước lượng hoặc cận (12 đang «Áp dụng ngay»); thêm 30 khuyến cáo có kết quả
    chính chỉ ghi trong ô `ci` («16.5% (5.0–26.7%; p=0.006)», «tử vong tim mạch riêng HR 0,93 (0,78–1,11)»)."""
    van, e = chu_hieu_qua(it), it.get("effect") if isinstance(it.get("effect"), dict) else {}
    hs = hieu_so(e)
    if not van or not hs:
        return van or hs
    ci = str(e.get("ci") or "")
    can = [_uoc_luong(e), ci] + ([] if RE_DAU_KHOANG_TIN_CAY.match(ci.strip()) else [e.get("lo"), e.get("hi")])
    if _cac_so(" ".join(str(x) for x in can if x is not None)) <= _cac_so(van):
        return van
    return "%s. %s" % (hs.rstrip(". "), van)


def chu_hieu_qua(it: dict) -> str:
    """Văn mô tả hiệu quả của mục: `effectText` cấp mục và `effect.effectText` lồng (đo 05/12/2026: 29 mục chỉ ghi ở dạng lồng). Cả hai cùng
    có mà nói khác nhau ⇒ in CẢ HAI, bản lồng trước: đo 22/12/2026, 9 mục có kết quả chính của thử nghiệm (HR, p) ở bản lồng còn bản cấp mục
    chỉ là số tuyệt đối máy tính thêm hoặc ghi chú đặt cạnh."""
    e = it.get("effect") if isinstance(it, dict) else None
    a, b = (re.sub(r"\s+", " ", str(x or "")).strip() for x in (it.get("effectText") if isinstance(it, dict) else None,
                                                               e.get("effectText") if isinstance(e, dict) else None))
    if not a or not b or a in b:
        return b or a
    return a if b in a else "%s %s" % (b if b[-1] in ".!?…" else b + ".", a)


def goc_so_lieu(it: dict) -> str:
    """Hiệu số của mục là kết cục CHÍNH hay PHỤ, đo trên kết cục nào, và nằm ở chỗ nào của bài (`effect.outcome_role` · `outcome` ·
    `source_location`): thứ người đọc cần để tự kiểm con số và để không đọc kết cục phụ hay phân tích hậu nghiệm như bằng chứng chính.
    Đo 22/12/2026: 623 khuyến cáo có ghi, trước đó không trang nào in. Không ghi ⇒ ""."""
    e = it.get("effect") if isinstance(it, dict) and isinstance(it.get("effect"), dict) else {}
    vai, kc, vt = (re.sub(r"\s+", " ", str(e.get(k) or "")).strip(" .") for k in ("outcome_role", "outcome", "source_location"))
    if re.match(r"(?i)(?:chính|phụ|an toàn)(?!\w)", vai):
        vai = "kết cục " + vai
    dau = "%s: %s" % (vai or "kết cục", kc) if kc else vai
    return ". ".join(x[:1].upper() + x[1:] for x in (dau, ("vị trí trong nguồn: " + vt) if vt else "") if x)


def dong_ds(xs) -> str:
    return "\n".join("- " + TBC.md_nhan_manh(x, esc_md) for x in xs) if xs else "- —"


def _dong_truong(ten: str, chinh, dau: str = "") -> list:
    """Dòng Markdown của MỘT trường thẻ mục theo chuẩn: 1 đoạn ⇒ «- **Tên:** nội dung»; nhiều đoạn ⇒ mỗi câu một dòng con."""
    chinh = TBO.noi_trich(chinh)
    if not chinh:
        return []
    if len(chinh) == 1:
        return ["- %s**%s:** %s" % (dau, ten, TBC.md_nhan_manh(TBC.hoa_dau(chinh[0]), esc_md))]
    return ["- %s**%s:**" % (dau, ten)] + ["    - " + TBC.md_nhan_manh(TBC.hoa_dau(c), esc_md) for c in chinh]


TRAN_BI_DANH = 60                         # bí danh dài hơn làm «Mở nhanh» của Obsidian khớp mờ sai (mô phỏng 22/12/2026, 81 từ khoá)


def chuyen_khoa(meta: dict) -> str:
    return str(meta.get("eyebrow", "")).split("·")[0].strip() or "Chưa phân loại"


# ───────────────────────────── phiên bản nối tiếp (lát cắt) ─────────────────────────────
def lat_cat(tep: str) -> str:
    """Lát cắt = tên dashboard BỎ NGÀY — đúng quy ước `tools/dang_ky_chu_de.py::tach_ten`: hai tệp cùng lát cắt khác ngày là
    PHIÊN BẢN NỐI TIẾP (bản mới thay bản cũ); lát cắt KHÁC nhau của cùng chủ đề gốc (vd COPD tổng quát vs COPD đối tượng đặc biệt)
    là BỔ SUNG cho nhau — không được dán nhãn «có bản mới hơn» lên nhau."""
    return re.sub(r"_?\d{8}(?=\.html?$)", "", tep)


def ngay_trong_ten(tep: str) -> str:
    m = re.search(r"(\d{8})\.html?$", tep)
    return m.group(1) if m else ""


def _ngay_dep(d8: str) -> str:
    return "%s-%s-%s" % (d8[:4], d8[4:6], d8[6:]) if len(d8) == 8 else "không rõ ngày"


@dataclass
class PhienBan:
    lat_cat: str
    thu_tu: int                         # 1 = cũ nhất
    tong: int
    hien_hanh: bool                     # bản có ngày LỚN NHẤT trong TÊN tệp (quy ước đặt tên của kho, không phán chất lượng)
    ban_truoc: str = ""                 # slug bản liền trước ("" nếu là bản đầu)
    ban_hien_hanh: str = ""
    so_sanh: dict | None = None         # so với bản liền trước


def khoa_muc(it: dict) -> str:
    pmid, doi = dinh_danh_muc(it)
    k = khoa_hub(pmid, doi)
    if k:
        return "%s:%s" % k
    t = re.sub(r"\s+", " ", str(it.get("title", ""))).strip().lower()
    return ("t:" + t) if t else ""


def _gom_muc(cd: ChuDe) -> dict:
    ra: dict[str, dict] = {}
    for it in cd.data.get("items") or []:
        k = khoa_muc(it)
        if not k:
            continue
        r = ra.setdefault(k, {"title": str(it.get("title", "")), "hub": khoa_hub(*dinh_danh_muc(it)), "dec": set(), "grade": set(), "muc": []})
        r["muc"].append(it)
        r["dec"].add(str(it.get("decision", "")))
        g = str(it.get("gradeLevel", ""))
        if g not in ("", "na"):                     # `na` ≠ «yếu»: không tính vào so sánh mức chứng cứ
            r["grade"].add(g)
    return ra


def _nhan_dec(xs: set) -> str:
    return " / ".join(sorted(DEC.get(x, x) or "chưa ghi" for x in xs)) or "chưa ghi"


def _nhan_hang(xs: set) -> str:
    return " / ".join(sorted(GRADE.get(x, x) for x in xs)) if xs else GRADE["na"]


def so_sanh_ban(cu: ChuDe, moi: ChuDe) -> dict:
    """Điều gì đổi giữa hai bản NỐI TIẾP của cùng một lát cắt. Chỉ TRÌNH BÀY, không đánh giá bản nào đúng, không nói «nâng/hạ»."""
    a, b = _gom_muc(cu), _gom_muc(moi)

    def dong(k, r):
        return {"k": k, "title": r["title"], "hub": r["hub"], "dec": _nhan_dec(r["dec"]), "hang": _nhan_hang(r["grade"]), "muc": r["muc"]}

    them = sorted((dong(k, b[k]) for k in b if k not in a), key=lambda r: (r["title"], r["k"]))
    bo = sorted((dong(k, a[k]) for k in a if k not in b), key=lambda r: (r["title"], r["k"]))
    doi = []
    for k in b:
        if k not in a:
            continue
        doi_dec = a[k]["dec"] != b[k]["dec"]
        doi_hang = bool(a[k]["grade"]) and bool(b[k]["grade"]) and a[k]["grade"] != b[k]["grade"]
        if doi_dec or doi_hang:
            doi.append({"k": k, "title": b[k]["title"], "hub": b[k]["hub"], "doi_dec": doi_dec, "doi_hang": doi_hang,
                        "dec_cu": _nhan_dec(a[k]["dec"]), "dec_moi": _nhan_dec(b[k]["dec"]),
                        "hang_cu": _nhan_hang(a[k]["grade"]), "hang_moi": _nhan_hang(b[k]["grade"]), "muc": b[k]["muc"]})
    doi.sort(key=lambda r: (not r["doi_dec"], r["title"], r["k"]))
    chung = sum(1 for k in b if k in a)
    return {"so_cu": len(cu.data.get("items") or []), "so_moi": len(moi.data.get("items") or []),
            "ngay_cu": _ngay_dep(ngay_trong_ten(cu.tep)), "ngay_moi": _ngay_dep(ngay_trong_ten(moi.tep)),
            "them": them, "bo": bo, "doi": doi, "giu": chung - len(doi), "bo_sung": _bo_sung_noi_dung(a, b)}


def _bo_sung_noi_dung(a: dict, b: dict) -> list:
    """Nguồn giữ nguyên nhưng hồ sơ đầy hơn: đếm theo điều người đọc dùng được, không theo tên trường. [(số nguồn, chữ)]."""
    def co(r, f) -> bool:
        return any(f(it) for it in r["muc"])
    phep = (("phần an toàn", lambda it: bool(str(it.get("safety") or "").strip())),
            ("đánh giá nguy cơ sai lệch hoặc chất lượng nghiên cứu", lambda it: bool(it.get("rob") or it.get("critical_appraisal"))),
            ("lợi ích tuyệt đối cho người bệnh", lambda it: DG is not None and DG.loi_ich({**it, "effectText": chu_hieu_qua(it)})[1] == "tuyet_doi"),
            ("nội dung đọc từ toàn văn (trước đó chỉ có tóm tắt)", lambda it: str(it.get("appraisalCompleteness") or "") == "full"))
    ra = [(sum(1 for k in b if k in a and co(b[k], f) and not co(a[k], f)), chu) for chu, f in phep]
    return [x for x in ra if x[0]]


def chuoi_phien_ban(cac_chu_de: list[ChuDe]) -> dict[str, PhienBan]:
    nhom: dict[str, list[ChuDe]] = {}
    for cd in cac_chu_de:
        nhom.setdefault(lat_cat(cd.tep), []).append(cd)
    ra: dict[str, PhienBan] = {}
    for lc, ds in nhom.items():
        ds = sorted(ds, key=lambda c: (ngay_trong_ten(c.tep), c.tep))
        for i, cd in enumerate(ds):
            ra[cd.slug] = PhienBan(lat_cat=lc, thu_tu=i + 1, tong=len(ds), hien_hanh=(i == len(ds) - 1),
                                   ban_truoc=ds[i - 1].slug if i else "", ban_hien_hanh=ds[-1].slug,
                                   so_sanh=so_sanh_ban(ds[i - 1], cd) if i else None)
    return ra


# ───────────────────────────── sơ đồ Mermaid ─────────────────────────────
def mm_nhan(s, toi_da: int = 70) -> str:
    """Nhãn nút Mermaid an toàn: bỏ mọi ký tự có nghĩa cú pháp (nháy, ngoặc, gạch đứng, `;`, `#`, `%%`, `<`/`>`), rút gọn."""
    t = unicodedata.normalize("NFC", str(s if s is not None else ""))
    t = re.sub(r"[\x00-\x1f\x7f]", " ", t)
    for x, y in (('"', "'"), ("`", "'"), ("\\", "/"), ("|", "/"), ("<", "‹"), (">", "›"), ("[", "("), ("]", ")"),
                 ("{", "("), ("}", ")"), (";", ","), ("#", "")):
        t = t.replace(x, y)
    t = re.sub(r"%+", "%", t)                       # «%%» mở bình luận Mermaid; gộp MỌI chuỗi % liên tiếp (replace một lần để sót «%%%»)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > toi_da:
        t = _cat_tu(t, toi_da)
    return t or "—"


def _khoi_mm(dong: list[str], lop: dict[str, list[str]], chi_thi: str = "") -> str:
    ra = ["```mermaid", chi_thi or MM_CHI_THI] + dong
    for ten, ids in lop.items():
        if ids:
            ra.append("  class %s %s" % (",".join(ids), ten))
    ra.extend("  " + k for k in MM_KIEU)
    ra.append("```")
    return "\n".join(ra)


def _chon_ve(ms: list[dict], toi_da: int) -> list[dict]:
    """Chọn mục để vẽ trong một nhóm. Mục ĐÃ RÚT/CÓ QUAN NGẠI luôn được vẽ (không bao giờ bị giấu sau trần); chỗ còn lại theo thứ tự dashboard."""
    if len(ms) <= toi_da:
        return list(ms)
    rut = [m for m in ms if m.get("ma") in MA_RUT_CHAN]
    con = [m for m in ms if m.get("ma") not in MA_RUT_CHAN]
    chon = rut + con[:max(0, toi_da - len(rut))]
    return sorted(chon, key=lambda m: m["idx"])


def mm_chu_de(cau_hoi: str, muc: list[dict]) -> str:
    """Câu hỏi → nhóm quyết định → mục (màu theo mức chứng cứ; viền đỏ nếu đã rút/có quan ngại). `muc`: {idx,nhan,title,grade,dec,ma}."""
    nhom: dict[str, list[dict]] = {}
    for m in muc:
        nhom.setdefault(m["dec"], []).append(m)
    uu_tien = ("apply", "consider", "notyet")
    thu_tu = [d for d in uu_tien if d in nhom] + sorted(d for d in nhom if d not in uu_tien)
    dong = ["flowchart LR", '  q["%s"]' % mm_nhan("Câu hỏi: " + str(cau_hoi), 90)]
    lop: dict[str, list[str]] = {"goc": ["q"], "nhom": [], "g_cao": [], "g_vua": [], "g_thap": [], "g_rthap": [], "g_na": [], "rut": []}
    for j, d in enumerate(thu_tu, 1):
        ms = nhom[d]
        ve = _chon_ve(ms, SO_MUC_TOI_DA_NHOM)
        ten = DEC.get(d, d) or "Chưa ghi quyết định"
        dong.append('  d%d["%s"]' % (j, mm_nhan("%s · %d mục%s" % (ten, len(ms), (" (vẽ %d)" % len(ve)) if len(ve) < len(ms) else ""), 60)))
        dong.append("  q --> d%d" % j)
        lop["nhom"].append("d%d" % j)
        for m in ve:
            nid = "i%d_%d" % (j, m["idx"])
            rut = m["ma"] in MA_RUT_CHAN
            nhan = "%s%s · %s<br/>%s" % ("⚠ " if rut else "", mm_nhan(m.get("nhan") or m["idx"], 20), mm_nhan(m["title"], 64), mm_nhan(GRADE.get(m["grade"], m["grade"]) or GRADE["na"], 30))
            dong.append('  %s["%s"]' % (nid, nhan))
            dong.append("  d%d --> %s" % (j, nid))
            lop["rut" if rut else MM_LOP_HANG.get(m["grade"], "g_na")].append(nid)
    return _khoi_mm(dong, lop)


def mm_hub(ten: str, tieu_de: str, rows: list[dict], ten_vd: dict | None = None) -> str:
    """Một nguồn → nhóm quyết định → các vấn đề (CHỈ bản hiện hành) trích nguồn đó. Nhiều khuyến cáo của CÙNG vấn đề, cùng quyết định, cùng
    mức chứng cứ ⇒ MỘT nút. `ten_vd`: {slug: tên trang vấn đề} — chữ của nút; thiếu ⇒ câu hỏi rút gọn (không in mã dashboard)."""
    nhom: dict[str, dict] = {}
    for r in rows:
        nhom.setdefault(r["dec"], {}).setdefault((r.get("lc", r["slug"]), r["grade"]), r)
    uu_tien = ("apply", "consider", "notyet")
    thu_tu = [d for d in uu_tien if d in nhom] + sorted(d for d in nhom if d not in uu_tien)
    dong = ["flowchart LR", '  s(["%s"])' % mm_nhan("%s · %s" % (ten, tieu_de) if tieu_de else ten, 80)]
    lop: dict[str, list[str]] = {"goc": ["s"], "nhom": [], "g_cao": [], "g_vua": [], "g_thap": [], "g_rthap": [], "g_na": []}
    for j, d in enumerate(thu_tu, 1):
        rs = list(nhom[d].values())
        ve = rs[:SO_MUC_TOI_DA_NHOM]
        so = len({r.get("lc", r["slug"]) for r in rs})
        dong.append('  d%d["%s"]' % (j, mm_nhan("%s · %d vấn đề%s" % (DEC.get(d, d) or "Chưa ghi quyết định", so,
                                                                     (" (vẽ %d)" % len(ve)) if len(ve) < len(rs) else ""), 60)))
        dong.append("  s --> d%d" % j)
        lop["nhom"].append("d%d" % j)
        for k, r in enumerate(ve, 1):
            nid = "t%d_%d" % (j, k)
            dong.append('  %s["%s<br/>%s"]' % (nid, mm_nhan((ten_vd or {}).get(r["slug"]) or r["q"] or r["slug"], 60),
                                               mm_nhan(GRADE.get(r["grade"], r["grade"]) or GRADE["na"], 30)))
            dong.append("  d%d --> %s" % (j, nid))
            lop[MM_LOP_HANG.get(r["grade"], "g_na")].append(nid)
    return _khoi_mm(dong, lop, MM_CHI_THI_NGUON)


def _dong_doi(r: dict, ten_map: dict | None) -> tuple:
    """(khuyến cáo + liên kết, nguồn) của một dòng thay đổi — khuyến cáo nói nguyên văn, bấm được tới chi tiết khi còn ở bản này."""
    ma = str((r["muc"][0] if r.get("muc") else {}).get("id") or "").strip()
    ten = (ten_map or {}).get(r["hub"]) if r["hub"] else None
    return ma, DG.cham(esc_md(r["title"])) if DG is not None else esc_md(r["title"]), (" Nguồn: [[%s]]." % ten) if ten else ""


def _ly_do_ghi(r: dict) -> str:
    """Lý do do người soạn dashboard ghi (vế nói về phương pháp/chứng cứ trong `flag`, `gradeSource`). Không ghi ⇒ rỗng."""
    if DG is None or not r.get("muc"):
        return ""
    it = r["muc"][0]
    for tr in ("flag", "gradeSource"):
        chu = DG.chon_ve(str(it.get(tr) or ""), None, 220)
        if chu:
            return DG.cham(esc_md(chu))
    return ""


def thay_doi_so_voi_ban_truoc(pb: PhienBan, ten_map: dict | None) -> list[str]:
    """Khuyến cáo nào đổi, đổi từ gì sang gì, vì nguồn nào (bác sĩ 22/12/2026: sơ đồ «+0 nguồn mới» và bảng số «không thể hiểu là đang trình
    bày gì»). Không đổi gì ⇒ một câu. Không đánh giá bản nào đúng, không nói «nâng/hạ»."""
    ss = pb.so_sanh or {}
    L = ["## Thay đổi so với bản trước", ""]
    truoc = "[[%s]] (%s)" % (pb.ban_truoc, ss["ngay_cu"])
    bs = "; ".join("%d nguồn có thêm %s" % x for x in ss.get("bo_sung") or [])
    if not (ss["doi"] or ss["them"] or ss["bo"]):
        return L + ["Không khuyến cáo nào đổi so với bản trước %s: cùng nguồn, cùng quyết định, cùng độ chắc chắn.%s" % (
            truoc, (" Hồ sơ đầy đủ hơn: %s." % bs) if bs else ""), ""]
    y = []
    if ss["doi"]:
        y.append("đổi quyết định hoặc độ chắc chắn ở %d nguồn" % len(ss["doi"]))
    if ss["them"]:
        y.append("thêm chứng cứ từ %d nguồn" % len(ss["them"]))
    if ss["bo"]:
        y.append("không còn dùng %d nguồn" % len(ss["bo"]))
    L += ["So với bản trước %s, bản này %s. Các khuyến cáo khác giữ nguyên.%s" % (truoc, "; ".join(y), (" Hồ sơ đầy đủ hơn: %s." % bs) if bs else ""), ""]
    if ss["doi"]:
        L += ["### Khuyến cáo đổi quyết định hoặc độ chắc chắn", ""]
        for r in ss["doi"][:SO_THAY_DOI_TOI_DA]:
            ma, chu, ng = _dong_doi(r, ten_map)
            doi = []
            if r["doi_dec"]:
                doi.append("quyết định từ «%s» thành «%s»" % (r["dec_cu"], r["dec_moi"]))
            if r["doi_hang"]:
                doi.append("độ chắc chắn từ «%s» thành «%s»" % (r["hang_cu"], r["hang_moi"]))
            L.append("- %s%s" % ((DG.lien_muc(ma) + " ") if ma and DG is not None else "", chu))
            L.append("    - *Đổi:* %s.%s" % ("; ".join(doi), ng))
            L.append("    - *Lý do:* %s" % (_ly_do_ghi(r) or "hồ sơ không ghi; đọc nguồn trước khi đổi cách làm theo bản này."))
        L += _con_nua(len(ss["doi"])) + [""]
    if ss["them"]:
        L += ["### Chứng cứ mới đưa vào", ""]
        for r in ss["them"][:SO_THAY_DOI_TOI_DA]:
            ma, chu, ng = _dong_doi(r, ten_map)
            L.append("- %s%s *Dùng thế nào:* %s; độ chắc chắn: %s.%s" % (
                (DG.lien_muc(ma) + " ") if ma and DG is not None else "", chu, r["dec"].lower(), r["hang"].lower(), ng))
        L += _con_nua(len(ss["them"])) + [""]
    if ss["bo"]:
        L += ["### Nguồn không còn dùng", ""]
        for r in ss["bo"][:SO_THAY_DOI_TOI_DA]:
            _, chu, ng = _dong_doi(r, ten_map)
            L.append("- %s Bản trước ghi «%s».%s" % (chu, r["dec"].lower(), ng))
        L += _con_nua(len(ss["bo"])) + [""]
    return L


def _con_nua(n: int) -> list:
    return ["- Còn %d nguồn khác." % (n - SO_THAY_DOI_TOI_DA)] if n > SO_THAY_DOI_TOI_DA else []


# Mã miền nguy cơ sai lệch của dashboard ⇒ lời (đo 22/12/2026: 516 mục in «Tổng thể=h», không chú giải nên không đọc được).
ROB_CHU = {"l": "nguy cơ thấp", "s": "có quan ngại", "h": "nguy cơ cao"}
ROB_MIEN = {"d1": "phân bổ ngẫu nhiên", "d2": "lệch khỏi can thiệp dự kiến", "d3": "dữ liệu kết cục thiếu", "d4": "đo lường kết cục",
            "d5": "chọn kết quả để báo cáo", "overall": "tổng thể"}
MUC_DOC_CHU = {"full": "thẩm định trên toàn văn", "partial": "thẩm định trên tóm tắt — **chưa đọc toàn văn**"}
RE_O_TRONG = re.compile(r"[—–\-.\s]*")      # dashboard ghi «—» cho trường không áp dụng: coi là trống
RE_KIEM_RUT = re.compile(r"(?i)^\s*(?:đã kiểm|kiểm)\s+rút bài\b")     # dòng nhật ký lẫn trong `references`, không phải tài liệu
PHUONG_PHAP = (("frame", "Khung câu hỏi"), ("eligibility", "Tiêu chuẩn chọn"), ("searchSources", "Nguồn đã tìm"),
               ("searchStrategy", "Cách tìm"), ("searchDate", "Ngày tìm"), ("recordCounts", "Số bản ghi"),
               ("sourceHierarchy", "Thứ bậc nguồn"), ("appraisal", "Cách thẩm định"), ("reporting", "Chuẩn báo cáo"),
               ("sourceVerification", "Xác minh nguồn"), ("currency", "Độ cập nhật"), ("lastVerified", "Lần đối chiếu nguồn gần nhất"),
               ("provenanceUnknownLyDo", "Phần không dựng lại được"))
EXTRA_ETD = {"benefits": "Lợi ích — từ chứng cứ", "harms": "Tác hại — từ chứng cứ"}


def chu_rob(rob: dict) -> str:
    """«tổng thể: nguy cơ cao; phân bổ ngẫu nhiên: nguy cơ thấp; …» — mã l/s/h và d1–d5 đổi ra lời; mã lạ giữ nguyên."""
    ds = [(str(k), str(v)) for k, v in rob.items()]
    ds.sort(key=lambda kv: kv[0].strip().casefold() not in ("overall", "tổng thể"))
    return "; ".join("%s: %s" % (ROB_MIEN.get(k.strip().casefold(), k), ROB_CHU.get(v.strip().casefold(), v)) for k, v in ds)


def _gia_tri_chu(v) -> list[str]:
    """Giá trị bất kỳ của khối `standards` ⇒ danh sách câu chữ (danh sách, từ điển, chuỗi); rỗng ⇒ []."""
    if isinstance(v, dict):
        return ["%s: %s" % (k, x) for k, x in v.items() if str(x or "").strip()]
    if isinstance(v, (list, tuple)):
        return [str(x) for x in v if str(x or "").strip()]
    return [str(v)] if str(v or "").strip() else []


def khoi_phuong_phap(st) -> list[str]:
    """Khung gập «Phương pháp tìm và đối chiếu» từ khối `standards` của dashboard (PRISMA-S: nguồn, cách tìm, ngày). Chữ nguyên văn;
    dashboard không ghi trường nào ⇒ []. Đo 22/12/2026: 533/596 dashboard có mà vault không hiện ở đâu."""
    if not isinstance(st, dict):
        return []
    L = []
    for khoa, nhan in PHUONG_PHAP:
        ds = _gia_tri_chu(st.get(khoa))
        if not ds:
            continue
        if len(ds) == 1:
            L.append("> - **%s:** %s" % (nhan, TBC.md_nhan_manh(re.sub(r"\s+", " ", ds[0]).strip(), esc_md)))
        else:
            L.append("> - **%s:**" % nhan)
            L.extend(">     - %s" % TBC.md_nhan_manh(re.sub(r"\s+", " ", x).strip(), esc_md) for x in ds)
    return ["> [!note]- Phương pháp tìm và đối chiếu"] + L + [""] if L else []


def _dau_hieu_hub(nguon, pmid: str, doi: str) -> tuple:
    """(bản mới hơn của CHÍNH tài liệu, thông báo PubMed) của một hồ sơ nguồn; lớp nguồn tắt ⇒ ([], {}). Bản mới của hướng dẫn mà bài chỉ
    nhắc tới thuộc về KHUYẾN CÁO (`soi_nguon`), không thuộc hồ sơ của bài."""
    if NG is None or nguon is None:
        return [], {}
    return nguon.ban_moi(pmid, doi), nguon.thong_bao(pmid, doi)


def _ref_cua_bai(refs, pmid: str, doi: str) -> str:
    """Chuỗi `references` nói về CHÍNH bài này (nhắc đúng một PMID trùng, hoặc chứa DOI); không có ⇒ ""."""
    for r in refs if isinstance(refs, list) else []:
        r = str(r)
        pm = set(re.findall(r"(?i)pmid:?\s*(\d{6,9})", r))
        if (pmid and pm == {pmid}) or (not pm and doi and doi in r.lower()):
            return r
    return ""


def _dat_neo_muc(than: list, tu: int, ma: str) -> None:
    """Gắn mã khối (`^item-09`) vào dòng gạch đầu dòng ĐẦU TIÊN của khuyến cáo ⇒ mọi chỗ khác trong vault bấm «ITEM-09» là tới đúng khuyến
    cáo. Neo theo mã của dashboard, không theo tiêu đề: sửa lời tiêu đề không làm gãy liên kết."""
    neo = DG.neo_muc(ma) if DG is not None else ""
    if not neo:
        return
    for j in range(tu, len(than)):
        if than[j].startswith("- "):
            than[j] += " ^" + neo
            return


def render_chu_de(cd: ChuDe, nguon_rut: NguonRut, ten_map: dict | None = None, pb: PhienBan | None = None,
                  lien_quan: list | None = None, nhom: str | None = None, khoang_trong: list | None = None,
                  dong_chay: list | None = None, lop_nguon=None, trang_vd: str = "", ck: str = "") -> tuple[str, dict]:
    """Ghi chú một chủ đề (trung thành với dashboard) + sơ đồ chứng cứ + (nếu có bản trước) phần thay đổi so với bản trước.
    `lop_nguon`: lớp nguồn (`NG.LopNguon`) — trích dẫn PubMed, bản mới hơn, đính chính; None ⇒ không thêm. `trang_vd`: tên trang hồ sơ vấn đề
    của bản HIỆN HÀNH cùng lát cắt (trang nên đọc ở phòng khám). `ck`: chuyên khoa theo cây nhóm EndNote (cùng trang vấn đề)."""
    meta, summ, etd = cd.data.get("meta", {}) or {}, cd.data.get("summary", {}) or {}, cd.data.get("etd", {}) or {}
    items = cd.data.get("items") or []
    q = str(meta.get("question") or cd.slug)
    dem = {m: 0 for m in MA_RUT}
    duong_tinh: list[tuple[str, str, str, str]] = []
    than: list[str] = []
    muc_so_do: list[dict] = []
    for idx, it in enumerate(items, 1):
        dau_muc = len(than)
        pmid, doi = dinh_danh_muc(it)
        ma, ghi = nguon_rut.tra(pmid, doi)
        dem[ma] += 1
        hub = khoa_hub(pmid, doi)
        nhan_muc = str(it.get("id") or "").strip() or "Mục %d" % idx      # MÃ mà kết luận và trang vấn đề dẫn chiếu, không phải số thứ tự
        if ma in MA_RUT_CHAN + MA_RUT_DA_GIAI:
            duong_tinh.append((nhan_muc, str(it.get("title", "")), ma, ghi))
        muc_so_do.append({"idx": idx, "nhan": str(it.get("id") or "").strip(), "title": str(it.get("title", "")), "grade": str(it.get("gradeLevel", "")),
                          "dec": str(it.get("decision", "")), "ma": ma})
        than.append("### %s — %s" % (esc_md(nhan_muc), TBC.md_nhan_manh(it.get("title") or "(không tiêu đề)", esc_md)))
        # thẻ mục chuẩn — cùng tên/thứ tự trường với dashboard và Word; văn hiệu quả gồm cả bản lồng trong `effect` (`chu_hieu_qua`)
        the = TBC.the_muc({**it, "effectText": chu_hieu_qua(it)})
        chinh = {k: c for k, _, c in the["truong"] if any(not RE_O_TRONG.fullmatch(x) for x in c)}
        nguon = ", ".join(x for x in (str(it.get("source", "")), str(it.get("org", "")), str(it.get("dateVersion", "") or "")) if x)
        if nguon:
            than.append("- **Nguồn:** %s" % esc_md(nguon))
        ids = []
        if pmid:
            ids.append("PMID %s" % pmid)
        if doi:
            ids.append("DOI %s" % doi)
        if hub:
            than.append("- **Định danh:** %s — hồ sơ: [[%s]]" % (" · ".join(ids), (ten_map or {}).get(hub) or ten_hub(*hub)))
        elif it.get("url"):
            than.append("- **Tài liệu gốc:** %s" % ((VD.lien_url(it["url"]) if VD is not None else "") or esc_md(it["url"])))
        sn = soi_nguon(it, lop_nguon)
        tb = sn["tb"]
        mo = NG.BKN.con_mo(sn["moi"]) if sn["moi"] else []
        if mo:
            than.append("- ⚠️ **Nguồn đã có bản mới hơn:** %s. Mục này còn viết theo bản cũ." % "; ".join(NG._dong_ban_moi(x) for x in mo))
        if len(mo) < len(sn["moi"]):
            than.append("- **Bản mới hơn của nguồn:** %s." % "; ".join(NG._dong_ban_moi(x) for x in sn["moi"] if x not in mo))
        if tb.get("sua"):
            than.append("- **Đính chính đã công bố:** %s" % "; ".join(x.replace("\\|", "|") for x in NG.dong_dinh_chinh(tb)))
        if it.get("design"):
            than.append("- **Thiết kế:** %s" % (VD.loai_bang_chung(it["design"]).replace("\\|", "|") if VD is not None else esc_md(it["design"])))
        if it.get("population"):
            than.append("- **Quần thể:** %s" % TBC.md_nhan_manh(it["population"], esc_md))
        khung = [(k, _pico_mot(it, c)) for k, c in zip(VD.nhan_khung(it.get("frameLabels")), "ICO")] if VD is not None else []
        if any(x for _, x in khung):
            than.append("- " + " · ".join("**%s:** %s" % (k.replace("\\|", "|"), TBC.md_nhan_manh(x, esc_md)) for k, x in khung if x))
        g_ = GRADE.get(it.get("gradeLevel", ""), it.get("gradeLevel", ""))
        d_ = DEC.get(it.get("decision", ""), it.get("decision", ""))
        gd = " · ".join(x for x in (("**GRADE:** %s" % g_) if g_ else "", ("**Quyết định:** %s" % d_) if d_ else "") if x)
        if gd:
            than.append("- " + esc_md(gd))
        eff = hieu_so(it.get("effect"))
        if eff:
            than.append("- **Hiệu số:** %s" % esc_md(eff))
        than.extend(_dong_truong(TBC.ten_truong("effectText", it), chinh.get("effectText")))
        if goc_so_lieu(it):
            than.append("- **Nguồn gốc số liệu:** %s" % TBC.md_nhan_manh(goc_so_lieu(it), esc_md))
        than.extend(_dong_truong(TBC.ten_truong("gradeSource"), chinh.get("gradeSource")))
        than.extend(_dong_truong(TBC.ten_truong("gradeBy"), chinh.get("gradeBy")))
        if it.get("appraisalCompleteness") in MUC_DOC_CHU:
            lech_doc = VD is not None and VD.lech_muc_doc(it["appraisalCompleteness"], str(it.get("gradeSource") or ""))
            than.append("- **Mức đọc nguồn:** %s%s" % (MUC_DOC_CHU[it["appraisalCompleteness"]], (". " + VD.CAU_LECH_MUC_DOC) if lech_doc else ""))
        if NG is not None and NG.tham_dinh(it):
            than.append("- **Thẩm định phương pháp:** %s" % NG.chu_tham_dinh(NG.tham_dinh(it)))
        if it.get("normativeBasis"):
            co_so = str((VD.CHUAN_MUC if VD is not None else {}).get(it["normativeBasis"], it["normativeBasis"]))
            than.append("- **Cơ sở của khuyến cáo:** %s" % esc_md(co_so[:1].upper() + co_so[1:]))
        than.extend(_dong_truong(TBC.ten_truong("action"), chinh.get("action")))
        than.extend(_dong_truong(TBC.ten_truong("monitoring"), chinh.get("monitoring")))
        than.extend(_dong_truong(TBC.ten_truong("vn"), chinh.get("vn")))
        than.extend(_dong_truong(TBC.ten_truong("safety"), chinh.get("safety"), "⚠️ "))
        than.extend(_dong_truong(TBC.ten_truong("flag"), chinh.get("flag"), "⚠️ "))
        rob = it.get("rob")
        if isinstance(rob, dict) and rob:
            than.append("- **Nguy cơ sai lệch theo miền:** %s" % esc_md(chu_rob(rob)))
        elif isinstance(rob, str) and rob:
            than.append("- **RoB:** %s" % esc_md(rob))
        than.append("- **Rút bài:** %s%s" % (NHAN_RUT[ma], (" — " + ghi) if ghi else ""))
        than.extend("- **PubMed:** " + x.replace("\\|", "|") for x in (NG.dong_thong_bao(tb) if tb else ()))
        tl = [str(r) for r in (it.get("references") or []) if str(r or "").strip()]
        td = sn["trich_dan"]
        if td:
            than.append("- *Tài liệu:* %s%s" % (esc_md(td), (" *Dashboard ghi thêm:* " + esc_md(sn["du"])) if sn["du"] else ""))
        khac = [r for r in tl if not RE_KIEM_RUT.match(r) and not (td and r == sn["ref"])]
        than.extend("- *Tài liệu:* %s" % esc_md(r) for r in dict.fromkeys(
            (NG.chuan_tai_lieu(r, lop_nguon) or r) if NG is not None else r for r in khac) if r != td)
        than.extend("- *Lịch sử thẩm định:* %s" % esc_md(r) for r in tl if RE_KIEM_RUT.match(r))
        if the["cho_bac_si"]:
            than.append("- ⚑ **%s:**" % TBC.TIEU_DE_CHO_BAC_SI)
            than.extend("    - " + TBC.noi_doan(g["noi_dung"], lambda c: TBC.md_nhan_manh(TBC.hoa_dau(c), esc_md))
                        for g in the["cho_bac_si"])
        hinh = TBC.hinh_anh_muc(it)
        if hinh["anh"] or hinh["dau_hieu"]:
            than += ["", "**%s**" % HA.TIEU_DE_LOP, ""] + HA.khoi_day_du(hinh, lambda c: TBC.md_nhan_manh(str(c), esc_md),
                                                                          TBC.TIEU_DE_DAU_HIEU, TBC.TIEU_DE_BOI_CANH)
        if the["doi_chieu"]:
            # Khung gập (callout «-»): ghi chú vận hành gom một chỗ, mặc định thu gọn — tương đương <details> trên dashboard.
            than.append("")
            than.append("> [!note]- %s (%d)" % (TBC.TIEU_DE_DOI_CHIEU, len(the["doi_chieu"])))
            than.extend("> " + x if x else ">" for x in TBC.md_ghi_chu_muc({"cho_bac_si": [], "doi_chieu": the["doi_chieu"]}, esc_md)[2:])
        than.append("")
        _dat_neo_muc(than, dau_muc, str(it.get("id") or ""))
    dong_mo_ta = chuyen_khoa(meta)
    cs = ck or dong_mo_ta
    tieu_de_sach = TBC.van_ban_thuong(TBC.tach_tieu_de(q)[0])     # tiêu đề chỉ nêu chủ đề (ghi chú phiên bản ⇒ lịch sử cập nhật)
    truong = {
        "ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "chu-de", "title": tieu_de_sach,
        "chuyen_khoa": cs, **({"dong_mo_ta": dong_mo_ta} if ck and dong_mo_ta != ck else {}), "cap_nhat": str(meta.get("updated", "")), "cap_nhat_ngay": ngay_iso(meta.get("updated")),
        "nguon_dashboard": cd.tep, "dashboard_sha": cd.sha,
        "cong_lien_chinh": "PASS-ngoai-tuyen", "so_muc": len(items),
        "so_muc_apply": sum(1 for it in items if it.get("decision") == "apply"),
        "rut_bai_dau_hieu": dem["da-rut"] + dem["quan-ngai"], "rut_bai_da_giai": dem["rut-va-thay"] + dem["rut-da-xem-xet"],
        "chua_kiem_rut_bai": dem["chua-kiem-rut-bai"],
        "can_bac_si_kiem_chung": True,
    }
    if nhom:
        truong["nhom_chu_de"] = nhom                 # nhóm chung nguồn (bản đồ tổng quan) — để Bases/Search nhóm theo
    tags = ["ebm/chu-de", "ebm/khoa/" + thang_tag(cs)] + (["ebm/da-rut"] if any(x[2] in MA_RUT_CHAN for x in duong_tinh) else [])
    # Bí danh: chỉ bản HIỆN HÀNH và chỉ khi ngắn. Đo 22/12/2026: 418 bản cũ mang cùng tên bệnh làm bí danh nên «Mở nhanh» ra bản cũ trước
    # trang đang dùng; câu hỏi dài làm khớp mờ sai.
    if (pb is None or pb.hien_hanh) and len(tieu_de_sach) <= TRAN_BI_DANH:
        truong["aliases"] = [tieu_de_sach]
    if pb is not None:
        truong.update({"lat_cat": pb.lat_cat, "ban_thu": pb.thu_tu, "so_ban_cua_chu_de": pb.tong, "ban_hien_hanh": pb.hien_hanh,
                       "ban_truoc": ("[[%s]]" % pb.ban_truoc) if pb.ban_truoc else "",
                       "ban_hien_hanh_la": "[[%s]]" % pb.ban_hien_hanh})
        if not pb.hien_hanh:
            tags.append("ebm/ban-cu")
    truong["tags"] = tags
    fm = khung_yaml(truong)
    L = [fm, "", "# %s" % esc_md(TBC.van_ban_thuong(TBC.tach_tieu_de(q)[0]))]
    if meta.get("eyebrow") and TBC.tach_eyebrow(meta["eyebrow"])[0]:
        L.append("*%s*" % esc_md(TBC.van_ban_thuong(TBC.tach_eyebrow(meta["eyebrow"])[0])))
    L += ["", "> [!warning] %s" % CUNG_CO_KIEM_CHUNG,
         "> Bản sao ĐỌC, sinh tự động từ dashboard `%s` đã qua cổng liêm chính (ngoại tuyến). Không thay dashboard gốc; "
         "chỉ ĐỀ XUẤT — bác sĩ duyệt mới áp dụng. Sửa nội dung phải sửa ở dashboard rồi sinh lại." % cd.tep, ""]
    if pb is not None and not pb.hien_hanh:
        L.extend(["> [!info] Đã có bản nối tiếp MỚI HƠN",
                  "> Theo ngày trong tên tệp, bản hiện hành của chủ đề này là [[%s]]. Bản này giữ nguyên để so sánh; phần «Thay đổi so với "
                  "bản trước» ở bản mới cho biết điều gì đã đổi. Đừng áp dụng từ bản cũ khi chưa so.%s" % (
                      pb.ban_hien_hanh, (" Đọc để khám bệnh: [[%s]]." % trang_vd) if trang_vd else ""), ""])
    elif trang_vd:
        L.extend(["**Đọc để khám bệnh:** [[%s]]. Trang này là hồ sơ chứng cứ đầy đủ, dùng để tra chi tiết nguồn." % trang_vd, ""])
    for loai, tieu, nhom in (("danger", "CÓ NGUỒN ĐÃ RÚT / CÓ QUAN NGẠI — đọc trước khi dùng chủ đề này", MA_RUT_CHAN),
                             ("info", "Tín hiệu rút bài ĐÃ ĐƯỢC GIẢI — trích dẫn vẫn dùng được, đọc ghi chú", MA_RUT_DA_GIAI)):
        ds = [x for x in duong_tinh if x[2] in nhom]
        if ds:
            L.append("> [!%s] %s" % (loai, tieu))
            for nhan_muc, tieu_de, ma, ghi in ds:
                L.append("> - %s (%s): %s%s" % (esc_md(nhan_muc), NHAN_RUT[ma], _cat_tu(esc_md(tieu_de), 160), (" — " + esc_md(ghi)) if ghi else ""))
            L.append("")
    pico = meta.get("pico")
    if isinstance(pico, dict):
        pl = " · ".join("%s: %s" % (k, TBC.md_nhan_manh(pico[k], esc_md)) for k in ("P", "I", "C", "O") if pico.get(k))
        if pl:
            L.append("")
            L.append("**Câu hỏi PICO** — %s" % pl)
    L.append("")
    for khoa, tieu in TBC.MUC_TOM_TAT:          # tên mục thống nhất mọi kênh
        v = summ.get(khoa)
        if not v:
            continue
        L.extend(["## " + tieu, ""])
        if khoa == "conclusion" and isinstance(v, str):
            L.extend(TBC.md_ket_luan(v, q, str(meta.get("eyebrow") or ""), esc_md, "###"))
        else:
            L.extend([TBC.md_nhan_manh(v, esc_md) if isinstance(v, str) else dong_ds(v), ""])
    if muc_so_do:
        L.extend(["## Sơ đồ chứng cứ", "", mm_chu_de(q, muc_so_do), "", CHU_THICH_SO_DO, ""])
    if dong_chay:
        L.extend(dong_chay)          # «Chứng cứ của chủ đề mạnh đến đâu» — việc nên làm và chứng cứ đứng sau; chỉ bản hiện hành
    if khoang_trong:
        L.extend(khoang_trong)       # «Chỗ chưa chắc của chứng cứ và cách xử trí lúc này» — chỉ bản hiện hành
    if pb is not None and pb.so_sanh:
        L.extend(thay_doi_so_voi_ban_truoc(pb, ten_map))
    if lien_quan:
        L.extend(lien_quan)
    L.append("## Bằng chứng chi tiết")
    L.append("")
    L.extend(than)
    if etd:
        L.append("## Evidence-to-Decision (GRADE EtD)")
        khoa_etd = (("problem", "Vấn đề"),) + tuple(EXTRA_ETD.items()) + (
                       ("desirable", "Lợi ích mong muốn"), ("undesirable", "Tác hại/bất lợi"),
                       ("certainty", "Độ chắc chắn chứng cứ"), ("values", "Giá trị & ưu tiên BN"),
                       ("balance", "Cân bằng lợi ích–tác hại"), ("resources", "Nguồn lực/chi phí"), ("equity", "Công bằng"),
                       ("acceptability", "Chấp nhận được"), ("feasibility", "Khả thi"))
        # khoá lạ của khung EtD vẫn in kèm tên khoá: danh sách đóng từng làm mất «benefits»/«harms» của 18 dashboard mà không ai thấy
        la = tuple((k, k) for k in etd if k not in dict(khoa_etd) and k not in ("recommendation", "strength") and isinstance(etd[k], str))
        for k, lab in khoa_etd + la:
            if etd.get(k):
                L.append("- **%s:** %s" % (lab, TBC.md_nhan_manh(etd[k], esc_md)))
        if etd.get("recommendation"):
            stg = STRENGTH.get(etd.get("strength", ""), etd.get("strength", ""))
            L.append("- **Khuyến cáo:** %s%s" % (TBC.md_nhan_manh(etd["recommendation"], esc_md), (" (Độ mạnh: %s)" % stg) if stg else ""))
        L.append("")
    L.extend(khoi_phuong_phap(cd.data.get("standards") or meta.get("standards")))
    L.extend(["---", "*Bản sao đọc một chiều của kho chứng cứ EBM. %s. Không PII. Quay lại: [[%s]]*" % (CUNG_CO_KIEM_CHUNG, TEN_TRANG_DAU[:-3])])
    return "\n".join(L).rstrip() + "\n", dem


@dataclass
class HoSoHub:
    loai: str
    gia_tri: str
    pmid: str = ""
    doi: str = ""
    dong: list = field(default_factory=list)       # mỗi dòng: xem `gom_hub`
    rut: str = ""
    ghi_rut: str = ""


def gom_hub(cac_chu_de: list[ChuDe], nguon_rut: NguonRut, pb: dict | None = None) -> dict[tuple[str, str], HoSoHub]:
    """Gom mọi mục theo định danh (PMID, hoặc DOI khi không có PMID). Mã rút bài lấy loại NẶNG nhất trong các bản.
    Mỗi dòng mang `lc` (lát cắt), `cur` (thuộc bản HIỆN HÀNH của lát cắt) và `q` (câu hỏi của chủ đề)."""
    pb = pb if pb is not None else chuoi_phien_ban(cac_chu_de)
    hub: dict[tuple[str, str], HoSoHub] = {}
    thu_tu = {m: i for i, m in enumerate(MA_RUT)}
    for cd in cac_chu_de:
        for idx, it in enumerate(cd.data.get("items") or [], 1):
            pmid, doi = dinh_danh_muc(it)
            k = khoa_hub(pmid, doi)
            if k is None:
                continue
            h = hub.setdefault(k, HoSoHub(loai=k[0], gia_tri=k[1]))
            h.pmid, h.doi = h.pmid or pmid, h.doi or doi
            p_ = pb.get(cd.slug)
            h.dong.append({"slug": cd.slug, "title": str(it.get("title", "")), "source": str(it.get("source", "")),
                           "year": str(it.get("dateVersion", "") or ""), "grade": str(it.get("gradeLevel", "")),
                           "dec": str(it.get("decision", "")), "grade_source": str(it.get("gradeSource", "")),
                           "lc": p_.lat_cat if p_ else cd.slug, "cur": p_.hien_hanh if p_ else True,
                           "q": str((cd.data.get("meta") or {}).get("question") or cd.slug),
                           "idx": idx, "ma": str(it.get("id") or ""), "pop": str(it.get("population") or ""),
                           "design": str(it.get("design") or ""), "refs": it.get("references") or [],
                           "hh": p_.ban_hien_hanh if p_ else cd.slug, "ngay": ngay_trong_ten(cd.tep),
                           "td": NG.tham_dinh(it) if NG is not None else None})
            ma, ghi = nguon_rut.tra(pmid, doi)
            if not h.rut or thu_tu[ma] < thu_tu[h.rut]:
                h.rut, h.ghi_rut = ma, ghi
    for h in hub.values():
        h.dong.sort(key=lambda r: (r["slug"], r["title"]))
    return hub


def _lech_cua(rows: list[dict]) -> dict:
    if len(rows) < 2:
        return {"lech_decision": False, "lech_hang": False, "khac_co_so": False}
    decs = {r["dec"] for r in rows}
    thuc = {r["grade"] for r in rows} - {"na", ""}
    return {"lech_decision": len(decs) > 1, "lech_hang": len(thuc) > 1,
            "khac_co_so": ("na" in {r["grade"] for r in rows}) and bool(thuc)}


def hang_hien_hanh(h: HoSoHub) -> list[dict]:
    return [r for r in h.dong if r.get("cur", True)]


def danh_gia_lech(h: HoSoHub) -> dict:
    """Lệch giữa các bản HIỆN HÀNH: chỉ ĐẶT CẠNH. `na` không phải «yếu»: `na` lẫn hạng thật là «khác cơ sở phân hạng», không phải lệch.
    Khác biệt chỉ nằm ở BẢN CŨ của cùng một chủ đề là lịch sử cập nhật (`doi_qua_cac_ban`), không phải hai chủ đề nói ngược nhau."""
    d = _lech_cua(hang_hien_hanh(h))
    tat = _lech_cua(h.dong)
    d["doi_qua_cac_ban"] = bool(tat["lech_decision"] or tat["lech_hang"]) and not (d["lech_decision"] or d["lech_hang"])
    return d


def trang_thai_tom_tat(kho, h: HoSoHub):
    """(bản tóm tắt | None, trạng thái «co»/«chua-co»/«khong-do-duoc»). Kho không đo được ⇒ «khong-do-duoc», KHÔNG phải «chưa có»."""
    if TT is None or kho is None or not kho.do_duoc:
        return None, "khong-do-duoc"
    ban = kho.tra(h.pmid, h.doi)
    return ban, ("co" if ban is not None else "chua-co")


def _am_ngay(d8) -> int:
    """Khoá sắp «mới trước» từ ngày tám chữ số trong tên dashboard; không có ⇒ đứng sau."""
    return -int(d8) if re.fullmatch(r"\d{8}", str(d8 or "")) else 0


def _thong_nhat(xs) -> str:
    """Giá trị CHUNG của mọi hàng (so sau khi gộp khoảng trắng); có hàng khác hoặc trống hết ⇒ "" (không chọn hộ một bên)."""
    ds = {re.sub(r"\s+", " ", str(x or "")).strip() for x in xs} - {""}
    return next(iter(ds)) if len(ds) == 1 else ""


def _lien_the(r: dict, vd_neo: dict | None) -> str:
    """«[[<trang vấn đề>#<thẻ>\\|ITEM-NN]] — » trỏ thẳng tới thẻ khuyến cáo; không có trang vấn đề ⇒ mã trơn hoặc ""."""
    x = (vd_neo or {}).get((r["slug"], r.get("idx")))
    if x:
        return "[[%s#%s\\|%s]] — " % x
    return "%s — " % o_bang(r["ma"]) if r.get("ma") else ""


def _dau_trang_hub(h: HoSoHub, ten: str, bai: dict | None, nguon, hang: list[dict], con_dung: bool, co_ap_dung: bool) -> list[str]:
    """Tiêu đề + thông tin nhận dạng của hồ sơ nguồn. Quần thể và loại bằng chứng chỉ in khi MỌI hàng ghi giống nhau; kết luận thẩm định
    gộp trùng. Mô-đun lớp nguồn không nạp ⇒ bố cục tối thiểu (mã, tên mục, liên kết)."""
    if NG is None:
        lk = (["[PubMed](https://pubmed.ncbi.nlm.nih.gov/%s/)" % h.pmid] if h.pmid else []) + (["[DOI](https://doi.org/%s)" % h.doi] if h.doi else [])
        return ["# %s" % ten, "**%s**" % esc_md(hang[0]["title"] or "(không tiêu đề)")] + ([" · ".join(lk)] if lk else []) + [""]
    ref = next((x for x in (_ref_cua_bai(r.get("refs"), h.pmid, h.doi) for r in hang) if x), "")
    dx = (nguon.da_xet.get(h.pmid) if (nguon is not None and co_ap_dung) else None) or {}
    L = NG.dau_hub(ten, h.pmid, h.doi, bai, nguon.trich_dan(h.pmid, h.doi) if nguon is not None else "",
                   [r["title"] or "(không tiêu đề)" for r in hang], ref, quan_the=_thong_nhat(r.get("pop") for r in hang),
                   thiet_ke=VD.loai_bang_chung(_thong_nhat(r.get("design") for r in hang)).replace("\\|", "|") if VD is not None else "",
                   con_dung=con_dung, da_xet=dx if dx.get("ket_luan") in ("da_so_giu", "da_cap_nhat") else None)
    td = list(dict.fromkeys(NG.chu_tham_dinh(r["td"]) for r in hang if r.get("td")))
    if len(td) == 1:
        L += ["**Thẩm định phương pháp:** " + td[0], ""]
    elif td:
        L += ["**Thẩm định phương pháp:**", ""] + ["- " + x for x in td] + [""]
    return L


def render_hub(h: HoSoHub, ten_map: dict | None = None, de_tai_trich: list | None = None, cung_trich: list | None = None,
               kho_tom_tat=None, dong_bo: dict | None = None, co_dong_bo: bool = False, goc_pdf: str | None = None,
               mo_nhanh: dict | None = None, nguon=None, vd_neo: dict | None = None, ho_so_cua=None) -> str:
    """Hồ sơ MỘT nguồn. Đầu trang (22/12/2026): tên bài gốc, trích dẫn NLM/ICMJE, liên kết, «kho dùng nguồn này để nói gì» — lấy từ các hàng
    HIỆN HÀNH; rồi cảnh báo; bảng khuyến cáo hiện hành (bấm thẳng tới thẻ); bản cũ gập lại. `nguon`: lớp nguồn (`NG.LopNguon`), None ⇒
    tiêu đề là mã, trích dẫn lấy ở `references` của dashboard. `vd_neo`: {(slug, số mục): (tên trang vấn đề, neo, mã)}. `ho_so_cua`:
    hàm (pmid, doi) → tên hồ sơ nguồn có trong vault.
    `de_tai_trich`: mã các đề tài nghiên cứu (hệ G0–G10) trích nguồn này — liên kết NGƯỢC; None/rỗng ⇒ không thêm gì.
    `kho_tom_tat`: kho bản tóm tắt tiếng Việt (`obsidian_tom_tat.KhoTomTat`); None ⇒ không đo được, không in phần tóm tắt.
    `co_dong_bo`: lớp đồng bộ ba nơi bật; `dong_bo`: hàng đối chiếu của nguồn này (None ⇒ «chưa đo»). Chỉ nguồn «Áp dụng» (hoặc có
    hàng đối chiếu) mới mang thuộc tính `dong_bo_endnote` + dòng «EndNote:». `goc_pdf`: thư mục PDF của thư viện EndNote (ảnh chụp
    đối chiếu) — có thì thêm dòng «Mở nhanh» (toàn văn + tóm tắt tiếng Việt đã gắn trong EndNote, số bản ghi), 03/12/2026.
    `mo_nhanh`: lối mở của hồ sơ NGOÀI Áp dụng (`DBN.mo_nhanh_theo_hub`) — mọi hồ sơ có bản ghi EndNote đều có dòng «Mở nhanh»."""
    lech = danh_gia_lech(h)
    ten = (ten_map or {}).get((h.loai, h.gia_tri)) or ten_hub(h.loai, h.gia_tri)
    co_lech = lech["lech_decision"] or lech["lech_hang"]
    da_rut = h.rut in MA_RUT_CHAN
    tags = ["ebm/bang-chung"] + (["ebm/lech"] if co_lech else []) + (["ebm/da-rut"] if da_rut else [])
    cur = hang_hien_hanh(h)
    co_ap_dung = any(r["dec"] == "apply" for r in cur)
    ban_tt, tt_tom_tat = trang_thai_tom_tat(kho_tom_tat, h)
    if tt_tom_tat == "co":
        tags.append("ebm/tom-tat-tieng-viet")
    co_dong_en = DBN is not None and co_dong_bo and (co_ap_dung or dong_bo is not None)
    tt_dong_bo = ((dong_bo or {}).get("trang_thai") or DBN.CHUA_DO) if co_dong_en else None
    if tt_dong_bo == "rut_bai_con_apply":
        tags.append("ebm/endnote-rut-bai")
    bai = nguon.bai(h.pmid, h.doi) if (NG is not None and nguon is not None) else None
    moi, tb = _dau_hieu_hub(nguon, h.pmid, h.doi)
    if moi:
        tags.append("ebm/co-ban-moi")
    if tb.get("sua"):
        tags.append("ebm/co-dinh-chinh")
    fm = khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "bang-chung",
                     "pmid": h.pmid, "doi": h.doi, **(NG.truong_hub(bai, bool(moi), bool(tb.get("sua"))) if nguon is not None and NG is not None else {}),
                     "so_ban": len(h.dong), "so_chu_de": len({r.get("lc", r["slug"]) for r in h.dong}),
                     "so_chu_de_hien_hanh": len({r.get("lc", r["slug"]) for r in cur}), "con_dung": bool(cur),
                     "lech_decision": lech["lech_decision"], "lech_hang": lech["lech_hang"],
                     "doi_qua_cac_ban": lech["doi_qua_cac_ban"],
                     "khac_co_so_phan_hang": lech["khac_co_so"], "rut_bai": h.rut, "co_ap_dung": co_ap_dung,
                     "tom_tat_tieng_viet": tt_tom_tat, **({"dong_bo_endnote": tt_dong_bo} if co_dong_en else {}),
                     "can_bac_si_kiem_chung": True, "tags": tags})
    moi_truoc = sorted(cur or h.dong, key=lambda r: (_am_ngay(r.get("ngay")), r["slug"], r.get("idx", 0)))
    dau = _dau_trang_hub(h, ten, bai, nguon, moi_truoc, bool(cur), co_ap_dung)
    L = [fm, "", dau[0], ""]
    if h.rut in MA_RUT_CHAN:
        L.extend(["> [!danger] %s" % NHAN_RUT[h.rut],
                  "> Sổ xác minh nguồn, nền Retraction Watch hoặc bản ghi PubMed nêu tín hiệu này. Không dùng làm căn cứ; xem chi tiết bằng "
                  "`python3 tools/so_xac_minh_nguon.py --bao-cao`." + ((" " + esc_md(h.ghi_rut)) if h.ghi_rut else ""), ""])
    if NG is not None and nguon is not None:
        L.extend(NG.khung_hub({"rut": tb.get("rut") or [], "la_thong_bao": tb.get("la_thong_bao") or []}, [], h.rut,
                              MA_RUT_CHAN + MA_RUT_DA_GIAI))
    if not cur:
        hh = sorted({r.get("hh", r["slug"]) for r in h.dong})
        L.extend(["> [!info] Không còn bản hiện hành nào dùng nguồn này",
                  "> Nguồn chỉ nằm ở bản cũ. Bản đang dùng của các chủ đề đó: %s." % ", ".join("[[%s]]" % x for x in hh), ""])
    L.extend(dau[1:])
    if h.rut in MA_RUT_CHAN:
        pass
    elif h.rut in MA_RUT_DA_GIAI:
        L.extend(["> [!info] %s" % NHAN_RUT[h.rut],
                  "> Tín hiệu rút bài vẫn được nêu (không bao giờ bị giấu), nhưng đã có cách giải hợp lệ — cùng cách đọc với cổng liêm "
                  "chính và bản đọc chứng cứ." + ((" " + esc_md(h.ghi_rut)) if h.ghi_rut else ""), ""])
    else:
        L.append("**Rút bài:** %s%s" % (NHAN_RUT[h.rut], (" — " + h.ghi_rut) if h.ghi_rut else ""))
        L.append("")
    if NG is not None and nguon is not None:
        L.extend(NG.khung_hub({k: v for k, v in tb.items() if k in ("dang_lai", "sua")}, moi, h.rut, MA_RUT_CHAN + MA_RUT_DA_GIAI, ho_so_cua))
    if co_dong_en:
        L.extend([DBN.dong_hub(dong_bo, DC.NHAN), ""])
    if DBN is not None and co_dong_bo:
        # nguồn Áp dụng: lối mở trong hàng đối chiếu; mọi hồ sơ khác (hoặc Áp dụng chưa có hàng): lối mở của ảnh chụp (03/12/2026)
        mo = DBN.dong_mo(dong_bo if dong_bo is not None else mo_nhanh, goc_pdf)
        if mo:
            L.extend([mo, ""])
    if co_lech:
        pham_vi = "giữa các chủ đề" if len({r.get("lc", r["slug"]) for r in cur}) >= 2 else "giữa các mục trong cùng một chủ đề"
        khac = " và ".join(x for x, on in (("**quyết định**", lech["lech_decision"]), ("**mức chứng cứ**", lech["lech_hang"])) if on)
        L.extend(["> [!warning] Khác nhau giữa các bản",
                  "> Cùng một nguồn nhưng %s khác nhau %s. Có thể do bối cảnh/PICO khác — hệ chỉ ĐẶT CẠNH, không đoán bên nào "
                  "đúng, không đổi `decision`/`gradeLevel`. Bác sĩ so từng mục." % (khac, pham_vi), ""])
    elif lech["doi_qua_cac_ban"]:
        L.extend(["> [!info] Đã đổi qua các bản cập nhật",
                  "> Các bản HIỆN HÀNH không nói ngược nhau; quyết định/mức chứng cứ chỉ khác ở bản CŨ của cùng một chủ đề (cột «Bản»). "
                  "Mở bản mới của chủ đề đó, phần «Thay đổi so với bản trước».", ""])
    elif lech["khac_co_so"]:
        L.extend(["> [!info] Khác cơ sở phân hạng",
                  "> Một số chủ đề ghi «Không phân hạng» (nguồn quy phạm không dùng GRADE), số khác ghi hạng GRADE. "
                  "`na` không có nghĩa là chứng cứ yếu.", ""])
    if TT is not None and tt_tom_tat != "khong-do-duoc":
        L.extend(TT.dau_hub(ban_tt, rut=da_rut, co_ap_dung=co_ap_dung))
    if len(cur) >= 2:
        L.extend(["## Sơ đồ — cùng nguồn, các chủ đề hiện hành", "",
                  mm_hub(NG.ten_hien_hub(ten, bai) if NG is not None and bai else ten, "" if bai else moi_truoc[0]["title"], cur,
                         {r["slug"]: vd_neo[(r["slug"], r["idx"])][0] for r in cur if (r["slug"], r.get("idx")) in (vd_neo or {})}),
                  "", CHU_THICH_SO_DO, ""])
    L.append("## Được trích trong %d chủ đề" % len({r.get("lc", r["slug"]) for r in h.dong}))
    L.append("")
    if cur:
        # Mỗi lần trích một thẻ (23/12/2026): chữ khuyến cáo và cơ sở phân hạng là câu, trong bảng năm cột mỗi cột chỉ còn vài chữ
        for r in moi_truoc:
            L.extend(TBO.the("%s%s" % (_lien_the(r, vd_neo), o_bang(r["title"])), [
                ("Chủ đề", "[[%s]]" % r["slug"]),
                ("", TBO.cap_ngan([("Quyết định", o_bang(DEC.get(r["dec"], r["dec"]))), ("Mức chứng cứ", o_bang(GRADE.get(r["grade"], r["grade"])))])),
                ("Cơ sở phân hạng", o_bang(r["grade_source"]))]))
    cu = sorted((r for r in h.dong if not r.get("cur", True)), key=lambda r: (_am_ngay(r.get("ngay")), r["slug"], r.get("idx", 0)))
    if cu:
        L.append("> [!note]- Các bản cũ (%d)" % len(cu))
        L.extend("> - [[%s]] — %s · %s — %s" % (r["slug"], GRADE.get(r["grade"], r["grade"]) or GRADE["na"], DEC.get(r["dec"], r["dec"]) or "chưa ghi quyết định",
                                               _cat_tu(esc_md(r["title"]), 160)) for r in cu)
        L.append("")
    if L[-1] == "":
        L.pop()
    if de_tai_trich and NC is not None:
        L.append("")
        L.extend(NC.phan_hub_nguoc(de_tai_trich))
    if cung_trich:
        L.append("")
        L.extend(cung_trich)
    if ban_tt is not None and not da_rut:
        L.append("")
        L.extend(TT.phan_hub(ban_tt, vi_tri=TT.vi_tri_tu_hub(cur), nhan_rut=NHAN_RUT[h.rut]))
    L.extend(["", "*Ghi chú riêng của bạn: tạo trong `%s/` và đặt liên kết `[[%s]]` — ghi chú sẽ hiện ở «Liên kết ngược». Hệ không bao giờ ghi vào thư mục đó. %s.*" % (THU_MUC_CUA_TOI, ten, CUNG_CO_KIEM_CHUNG)])
    return re.sub(r"\n{3,}", "\n\n", "\n".join(L)).rstrip() + "\n"


def bang_md(tieu_de: list[str], hang: list[list[str]]) -> list[str]:
    ra = ["| " + " | ".join(tieu_de) + " |", "|" + "|".join("---" for _ in tieu_de) + "|"]
    ra.extend("| " + " | ".join(h) + " |" for h in hang)
    return ra


def _chan_chi_muc(ten: str, loai: str, mo_ta: str) -> list[str]:
    return [khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": loai, "tags": ["ebm/chi-muc"]}), "",
            "# %s" % ten, mo_ta, ""]


def _dong_khung_nhin(co_de_tai: bool) -> list[str]:
    """Dòng liên kết tới các khung nhìn Bases ở trang đầu (rỗng khi mô-đun khung nhìn không nạp được)."""
    if BS is None:
        return []
    ra = (["- [[%s]] — lọc và sắp xếp các vấn đề theo chuyên khoa, có khuyến cáo áp dụng ngay, có nguồn đã ra bản mới, còn câu hỏi mở." % BS.TEN_BANG_VAN_DE]
          if VD is not None else [])
    ra += ["- [[%s]] — bảng SỐNG, bấm cột để sắp xếp, đổi khung nhìn ở thanh trên: chủ đề cũ nhất · quá %d tháng chưa cập nhật · có mục "
          "«Áp dụng ngay» · đã rút/quan ngại · chưa kiểm rút bài · theo chuyên khoa. Tuổi tính theo NGÀY HÔM NAY lúc mở." % (BS.TEN_BANG_CHU_DE, BS.THANG_TRE),
          "- [[%s]] — nguồn lệch quyết định/mức chứng cứ giữa các chủ đề, đã rút/quan ngại, được nhiều chủ đề cùng trích, đã có bản mới hơn, đã có đính chính." % BS.TEN_BANG_NGUON]
    if co_de_tai and NC is not None:
        ra.append("- [[%s]] — đề tài nghiên cứu: cổng đang mở, lần đo cách hôm nay bao nhiêu ngày, đề tài không đo được." % BS.TEN_BANG_DE_TAI)
    ra.append("  *Muốn giữ khung nhìn riêng: nhân bản tệp `.base` sang `%s/` (hệ không bao giờ ghi vào đó; sửa trực tiếp tệp ở đây sẽ bị ghi lại "
              "bản chuẩn ở lần sinh sau, bản sửa lưu `.bak`).*" % THU_MUC_CUA_TOI)
    return ra


def _cuoi() -> list[str]:
    return ["", "---", "*%s. Quay lại: [[%s]]*" % (CUNG_CO_KIEM_CHUNG, TEN_TRANG_DAU[:-3])]


def dung_chi_muc(cac_chu_de: list[ChuDe], khong: list[dict], hub: dict, dem_rut: dict, nguon_rut: NguonRut,
                 hom_nay: dt.date, ten_map: dict | None = None, pb: dict | None = None,
                 de_tai: list | None = None, co_lop_cu: bool = False, co_ban_do: bool = False,
                 co_dong_bo: bool = False, co_chuyen_khoa: bool = False, co_dong_chay: bool = False,
                 van_de: tuple | None = None, xung_dot: list | None = None, co_quet_xung_dot: bool = False,
                 co_ket_noi: bool = False, doc_lai: list | None = None, do_duoc_nguon: bool = False,
                 co_vong: bool = False, co_so_an_ban: bool = True, ten_the: dict | None = None, co_ly_do: bool = False,
                 co_hinh: bool = False) -> dict[str, str]:
    """Các trang chỉ mục + trang đầu. Mọi thứ tất định theo dữ liệu (không in giờ chạy) để chạy lại không đổi tệp.
    `de_tai` (lớp nghiên cứu đã đo) hiện số đề tài ở bảng số liệu; `co_lop_cu` giữ liên kết tới chỉ mục đề tài khi lượt này
    không đo được lớp đó nhưng lần trước đã có. `doc_lai` (hàng của `hang_doc_lai`; None ⇒ không sinh trang «Nguồn cần đọc lại» và «Viết
    tắt và thang phân hạng»), `do_duoc_nguon`: kho trích dẫn có đọc được không; `co_so_an_ban`: sổ ấn bản hướng dẫn hằng năm có đọc
    được không."""
    ra: dict[str, str] = {}
    ten_map = ten_map or {}
    pb = pb if pb is not None else chuoi_phien_ban(cac_chu_de)

    def tn(h) -> str:
        return ten_map.get((h.loai, h.gia_tri)) or ten_hub(h.loai, h.gia_tri)

    lech = [(h, danh_gia_lech(h)) for h in hub.values()]
    lech = [(h, d) for h, d in lech if d["lech_decision"] or d["lech_hang"]]
    lech.sort(key=lambda hd: (len({r.get("lc", r["slug"]) for r in hang_hien_hanh(hd[0])}) < 2,
                              not ({"apply", "notyet"} <= {r["dec"] for r in hang_hien_hanh(hd[0])}), hd[0].loai, hd[0].gia_tri))
    L = _chan_chi_muc("Lệch giữa các chủ đề", "chi-muc-lech",
                      "Các nguồn mà **quyết định** hoặc **mức chứng cứ** (không kể «Không phân hạng») khác nhau giữa các chủ đề — CHỈ tính "
                      "các bản HIỆN HÀNH (khác biệt do cập nhật nối tiếp nằm ở [[Cập nhật nối tiếp]]). "
                      "Hệ chỉ ĐẶT CẠNH, không đoán bên nào đúng, không đổi `decision`/`gradeLevel` — đây là danh sách để bác sĩ so. "
                      "Lệch GIỮA các chủ đề đứng trước (lệch trong cùng một chủ đề — hai mục cùng nguồn — ở dưới); trong mỗi nhóm, "
                      "cặp «Áp dụng ngay» ↔ «Chưa đủ thay đổi» đứng trước.")
    L.extend(bang_md(["Nguồn", "Số mục hiện hành", "Số chủ đề", "Quyết định gặp", "Mức chứng cứ gặp"], [
        ["[[%s]]" % tn(h), str(len(hang_hien_hanh(h))), str(len({r.get("lc", r["slug"]) for r in hang_hien_hanh(h)})),
         o_bang(", ".join(sorted({DEC.get(r["dec"], r["dec"]) for r in hang_hien_hanh(h)}))),
         o_bang(", ".join(sorted({GRADE.get(r["grade"], r["grade"]) for r in hang_hien_hanh(h)})))] for h, _ in lech])
             if lech else ["Không có nguồn nào lệch."])
    L.extend(_cuoi())
    ra["%s/Lệch giữa các chủ đề.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    L = _chan_chi_muc("Cần kiểm rút bài", "chi-muc-rut-bai",
                      "**Dương tính trước**: mục đã bị rút/có quan ngại. Phần còn lại: số mục CHƯA KIỂM rút bài theo chủ đề — "
                      "«chưa kiểm» không có nghĩa là bài còn nguyên vẹn.")
    if nguon_rut.loi:
        L.extend(["> [!danger] Không đọc được nguồn rút bài", "> " + nguon_rut.loi, ""])
    duong = [h for h in hub.values() if h.rut in MA_RUT_CHAN]
    L.append("## Đã rút / có quan ngại (%d)" % len(duong))
    if duong:
        for h in sorted(duong, key=lambda x: (x.loai, x.gia_tri)):
            L.append("- [[%s]] — %s — trong: %s" % (tn(h), NHAN_RUT[h.rut], ", ".join("[[%s]]" % s for s in sorted({r["slug"] for r in h.dong}))))
    else:
        L.append("- Không có định danh nào được sổ/nền ghi nhận là đã rút (KHÔNG có nghĩa các mục còn lại đã kiểm).")
    giai = [h for h in hub.values() if h.rut in MA_RUT_DA_GIAI]
    if giai:
        L.extend(["", "## Tín hiệu rút bài đã được giải (%d)" % len(giai), "",
                  "Vẫn liệt kê để còn rà lại được: «rút và đăng lại bản sửa» (đối chiếu số liệu với bản đã sửa) hoặc thông báo rút thuộc "
                  "một bản đính chính mà bác sĩ đã ký xem xét (sổ `rut-bai-da-xem-xet.json`, chữ ký kiểm bằng hàm của cổng)."])
        for h in sorted(giai, key=lambda x: (x.loai, x.gia_tri)):
            L.append("- [[%s]] — %s — trong: %s" % (tn(h), NHAN_RUT[h.rut], ", ".join("[[%s]]" % s for s in sorted({r["slug"] for r in h.dong}))))
    L.extend(["", "## Số mục chưa kiểm rút bài theo chủ đề", ""])
    L.extend(bang_md(["Chủ đề", "Chưa kiểm", "Tổng mục"], [
        ["[[%s]]" % cd.slug, str(dem_rut[cd.slug]["chua-kiem-rut-bai"]), str(len(cd.data.get("items") or []))]
        for cd in sorted(cac_chu_de, key=lambda c: (-dem_rut[c.slug]["chua-kiem-rut-bai"], c.slug))]))
    L.extend(_cuoi())
    ra["%s/Cần kiểm rút bài.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    dong_tuoi = []
    for cd in cac_chu_de:
        if not pb[cd.slug].hien_hanh:
            continue                                  # độ tươi của một chủ đề = độ tươi của BẢN HIỆN HÀNH
        d = doc_ngay((cd.data.get("meta") or {}).get("updated"))
        dong_tuoi.append((d, cd))
    doi_nguon = ngay_nguon_doi(cac_chu_de)
    dong_tuoi.sort(key=lambda x: (doi_nguon.get(x[1].slug, "9999"), x[0] is None, x[0] or dt.date.max, x[1].slug))
    L = _chan_chi_muc("Độ tươi", "chi-muc-do-tuoi",
                      "Chủ đề (bản HIỆN HÀNH) xếp theo lần gần nhất mà DANH MỤC NGUỒN thật sự đổi, CŨ NHẤT trước. Một bản cập nhật mới có thể "
                      "không thêm nguồn nào, nên cột đó nói đúng độ mới của chứng cứ hơn ngày cập nhật. 🟡 = ngày cập nhật đã quá 12 tháng (nên "
                      "chạy lại cập nhật chứng cứ cho chủ đề). Tuổi tính theo `meta.updated` của dashboard, không phải ngày xuất bản của từng nguồn.")
    L.extend(bang_md(["Chủ đề", "Danh mục nguồn đổi lần gần nhất", "Cập nhật", "Tuổi (tháng)", "Cần cập nhật"], [
        ["[[%s]]" % cd.slug, doi_nguon.get(cd.slug) or "không rõ", str((cd.data.get("meta") or {}).get("updated", "")) or "không rõ",
         str(so_thang_giua(d, hom_nay)) if d else "không rõ",
         "🟡" if (d and so_thang_giua(d, hom_nay) >= 12) else ("⚪" if d is None else "")] for d, cd in dong_tuoi]))
    L.extend(_cuoi())
    ra["%s/Độ tươi.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    chuoi = sorted((cd for cd in cac_chu_de if pb[cd.slug].hien_hanh and pb[cd.slug].tong >= 2),
                   key=lambda c: (-int(ngay_trong_ten(c.tep) or 0), -len((pb[c.slug].so_sanh or {}).get("doi", [])), c.slug))
    L = _chan_chi_muc("Cập nhật nối tiếp", "chi-muc-cap-nhat-noi-tiep",
                      "Các chủ đề đã có từ 2 bản nối tiếp (cùng tên dashboard, khác ngày) — bản MỚI NHẤT theo ngày trong tên tệp là bản hiện hành. "
                      "Mở bản hiện hành, phần «Thay đổi so với bản trước», để xem sơ đồ và bảng nguồn thêm/bớt/đổi quyết định hoặc mức chứng cứ. "
                      "Hệ chỉ TRÌNH BÀY, không đánh giá bản nào đúng, không đổi `decision`/`gradeLevel`.")
    L.extend(bang_md(["Chủ đề (bản hiện hành)", "Số bản", "Ngày", "Thêm", "Không còn", "Đổi quyết định/mức", "Giữ"], [
        ["[[%s]]" % cd.slug, str(pb[cd.slug].tong), (pb[cd.slug].so_sanh or {}).get("ngay_moi", ""),
         str(len((pb[cd.slug].so_sanh or {}).get("them", []))), str(len((pb[cd.slug].so_sanh or {}).get("bo", []))),
         str(len((pb[cd.slug].so_sanh or {}).get("doi", []))), str((pb[cd.slug].so_sanh or {}).get("giu", 0))] for cd in chuoi])
             if chuoi else ["Chưa có chủ đề nào có từ 2 bản nối tiếp."])
    L.append("")
    L.append("Chủ đề chỉ có MỘT bản: %d." % sum(1 for cd in cac_chu_de if pb[cd.slug].tong == 1))
    L.extend(_cuoi())
    ra["%s/Cập nhật nối tiếp.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    L = _chan_chi_muc("Không xuất", "chi-muc-khong-xuat",
                      "Dashboard KHÔNG được đưa vào vault và lý do — để không có chủ đề nào biến mất âm thầm. "
                      "Sửa tại nguồn (dashboard) rồi sinh lại; không sửa ở vault.")
    L.extend(bang_md(["Dashboard", "Lý do"], [["`%s`" % k["tep"], _cat_tu(o_bang(k["ly_do"]), 300)] for k in sorted(khong, key=lambda x: x["tep"])])
             if khong else ["Không có — mọi dashboard đều đã xuất."])
    if co_quet_xung_dot and MC is not None:
        L.extend(MC.dong_chi_muc(xung_dot))      # bản xung đột OneDrive: CHỈ liệt kê (nhóm A, 12/12/2026)
    L.extend(_cuoi())
    ra["%s/Không xuất.md" % THU_MUC_CHI_MUC] = "\n".join(L) + "\n"

    co_doc_lai = NG is not None and doc_lai is not None
    if co_doc_lai:
        L = _chan_chi_muc(NG.TEN_TRANG, "chi-muc-nguon-can-doc-lai", "") + NG.trang_doc_lai(doc_lai, do_duoc_nguon, DEC, GRADE,
                                                                                                           co_so=co_so_an_ban, nhan_rut=NHAN_RUT)
        ra[DUONG_DOC_LAI] = re.sub(r"\n{3,}", "\n\n", "\n".join(L + [""] + _cuoi())) + "\n"
        L = _chan_chi_muc(NG.TEN_THANG, "chi-muc-thang-phan-hang", "") + NG.trang_thang()
        ra[DUONG_THANG] = re.sub(r"\n{3,}", "\n\n", "\n".join(L + [""] + _cuoi())) + "\n"

    hien = [cd for cd in cac_chu_de if pb[cd.slug].hien_hanh]
    nhom: dict[str, list[ChuDe]] = {}
    for cd in hien:
        nhom.setdefault(chuyen_khoa(cd.data.get("meta") or {}), []).append(cd)
    n_muc = sum(len(cd.data.get("items") or []) for cd in cac_chu_de)
    n_chung = sum(1 for h in hub.values() if len({r.get("lc", r["slug"]) for r in hang_hien_hanh(h)}) >= 2)
    n_doi_ban = sum(1 for h in hub.values() if danh_gia_lech(h)["doi_qua_cac_ban"])
    moi_nhat = max((d for d, _ in dong_tuoi if d), default=None)
    L = [khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "trang-dau", "tags": ["ebm/trang-dau"]}), "",
         ("# Kho chứng cứ EBM — đọc theo vấn đề lâm sàng" if van_de is not None else "# Kho chứng cứ EBM — bản sao đọc"), ""]
    if van_de is not None:
        # chế độ vấn đề (vòng 3, bác sĩ 05/12/2026): KHÔNG callout — trình xem Markdown chuẩn hiện thô `[!warning]`; mục lục bấm được
        L.extend(["> **%s.** Vault này do hệ sinh tự động, một chiều, từ các dashboard đã qua cổng liêm chính; không sửa ở đây. Hệ chỉ "
                  "đề xuất — bác sĩ duyệt mới áp dụng cho người bệnh. Ghi chú riêng của bạn đặt trong `%s/`." % (CUNG_CO_KIEM_CHUNG, THU_MUC_CUA_TOI),
                  "", VD.muc_luc_trang_dau(), ""])
    else:
        L.extend(["> [!warning] %s" % CUNG_CO_KIEM_CHUNG,
                  "> Vault này do hệ **sinh tự động, một chiều** từ các dashboard đã qua cổng liêm chính. Không sửa ở đây: nội dung nằm ở "
                  "dashboard gốc, sinh lại bằng `python3 tools/xuat_obsidian.py --ap-dung`. Chỉ ĐỀ XUẤT; bác sĩ duyệt mới áp dụng cho bệnh "
                  "nhân. Ghi chú riêng của bạn đặt trong `%s/`." % THU_MUC_CUA_TOI, ""])
    if nguon_rut.loi:
        L.extend(["> **Không đọc được nguồn rút bài:** " + nguon_rut.loi, ""] if van_de is not None else
                 ["> [!danger] Không đọc được nguồn rút bài", "> " + nguon_rut.loi, ""])
    so_lieu = (bang_md(["Mục", "Giá trị"], [["Chủ đề (mỗi chủ đề = một tên dashboard, có thể nhiều bản nối tiếp)", str(len(hien))],
                                         ["Bản dashboard đã xuất (mọi bản nối tiếp)", str(len(cac_chu_de))],
                                         ["Dashboard không xuất", str(len(khong))],
                                         ["Mục chứng cứ (mọi bản)", str(n_muc)], ["Hồ sơ nguồn (PMID/DOI)", str(len(hub))],
                                         ["Nguồn được bản hiện hành của ≥ 2 chủ đề cùng trích", str(n_chung)],
                                         ["Nguồn khác nhau giữa các bản hiện hành", str(len(lech))],
                                         ["Nguồn chỉ đổi qua các bản cập nhật (bản hiện hành không còn lệch)", str(n_doi_ban)],
                                         ["Nguồn đã rút/có quan ngại", str(len(duong))],
                                         ["Dữ liệu mới nhất đến ngày", moi_nhat.isoformat() if moi_nhat else "không rõ"]]
                                        + ([["Đề tài nghiên cứu (hệ G0–G10) đã soi", "%d (đo được %d)" % (len(de_tai), sum(1 for d in de_tai if d.do_duoc))]]
                                           if de_tai is not None else
                                           ([["Đề tài nghiên cứu (hệ G0–G10)", "⚪ lượt này không đo được — các ghi chú đề tài giữ nguyên bản lần trước"]]
                                            if co_lop_cu else []))))
    co_de_tai = de_tai is not None or co_lop_cu
    bat_dau = ((["- [[%s]] — **toàn cảnh**: các chủ đề xếp thành nhóm chung nguồn, nguồn cầu nối, đề tài nghiên cứu chạm tới phần nào (có bản đồ Canvas)."
                 % BD.TEN_TRANG] if co_ban_do and BD is not None else [])
             + (["- [[%s]] — **chuỗi lập luận**: mỗi vấn đề một sơ đồ câu hỏi → chứng cứ → thẩm định → quyết định → thực hành / câu "
                 "hỏi mở → nghiên cứu ↺; bản đồ tổng nối các vấn đề chung nguồn; trang kiểm tra logic." % KN.TEN_TRANG]
                if co_ket_noi and KN is not None else [])
             + (["- [[%s]] — **quản lý kho**: hồ sơ nào còn thiếu trường gì, lệnh nào bổ sung, việc nào chờ duyệt." % DCC.TEN_TRANG]
                if co_dong_chay and DCC is not None else [])
             + (["- [[%s]] — **câu hỏi lâm sàng chưa có lời giải chắc chắn**: đã biết gì, vì sao chưa chắc, xử trí lúc này; khung đề tài "
                 "nghiên cứu ở [[%s]]." % (KT.TEN_TRANG, KT.TEN_TRANG_DE_XUAT)] if KT is not None else [])
             + (["- [[%s]] — **theo cây nhóm EndNote**: chuyên khoa → từng vấn đề (nhóm) → vấn đề con; mỗi chuyên khoa một trang với "
                 "việc nên làm, câu hỏi chưa có lời giải, chỗ giao thoa liên chuyên khoa và nhóm chưa có chủ đề."
                 % CK.TEN_TRANG] if co_chuyen_khoa and CK is not None else [])
             + (["- [[%s]] — đề tài nghiên cứu thật: cổng G0–G10 đang ở đâu, chờ ai ký, trích nguồn nào (nối với kho chứng cứ hai chiều)."
                 % NC.TEN_CHI_MUC] if co_de_tai and NC is not None else [])
             + (["- [[%s]] — nguồn «Áp dụng ngay» ↔ EndNote: có bản ghi chưa, có toàn văn, gắn ★, gắn «đã rút», có tóm tắt tiếng Việt "
                 "chưa; tự làm mới sau mỗi lần hệ ghi EndNote." % DBN.TEN_TRANG] if co_dong_bo and DBN is not None else [])
             + (["- [[%s]] — **có gì mới**: một dòng thời gian cho chủ đề mới, bản cập nhật nối tiếp và chữ ký cổng của đề tài."
                 % TD.TEN_TRANG] if TD is not None else [])
             + (["- [[%s]] — **đang chờ gì**: gói ký theo thứ tự, việc chờ bác sĩ, ⏳ chờ tới lượt, giờ đo — gương một chiều của hòm việc "
                 "và Research Governor (quyết định vẫn trong chat)." % VC.TEN_TRANG] if VC is not None else [])
             + (["- [[%s]] — khuyến cáo mà nguồn đã có bản mới hơn, đã có đính chính, bị thẩm định xấu hoặc trích dẫn sai."
                 % NG.TEN_TRANG, "- [[%s]] — nghĩa của mức chứng cứ, thang của từng hội, chữ viết tắt." % NG.TEN_THANG] if co_doc_lai else [])
             + (["- [[%s]] — câu hỏi chưa chắc nào đang chờ duyệt, đang tìm chứng cứ, đã có lời giải." % DUONG_VONG[len(THU_MUC_CHI_MUC) + 1:-3]] if co_vong else [])
             + ["- [[Cập nhật nối tiếp]] — sau mỗi lần cập nhật chứng cứ: chủ đề nào có bản mới, thêm/bớt/đổi gì.",
              "- [[Lệch giữa các chủ đề]] — cùng một nguồn, quyết định/mức chứng cứ khác nhau (bản hiện hành): bác sĩ so.",
              "- [[Cần kiểm rút bài]] — đã rút trước, số mục chưa kiểm theo chủ đề.",
              "- [[Độ tươi]] — chủ đề cũ nhất cần cập nhật.",
              "- [[Không xuất]] — dashboard bị loại và lý do."]
             + _dong_khung_nhin(co_de_tai))
    cach_dung = [("1. **Đọc một vấn đề:** mở hồ sơ vấn đề ở bảng «Vấn đề lâm sàng theo chuyên khoa» — đọc «Hôm nay "
                  "ở phòng khám», rồi mở thẻ của khuyến cáo định dùng; cần chi tiết nguồn thì theo liên kết «chi tiết đầy đủ»."
                  if van_de is not None else
                  "1. **Đọc một chủ đề:** xem «Sơ đồ chứng cứ» trước (câu hỏi → nhóm quyết định → nguồn; màu = mức chứng cứ, viền đỏ = đã rút/quan ngại), rồi mới đọc chi tiết."),
              "2. **Sau mỗi lần cập nhật chứng cứ:** mở [[Cập nhật nối tiếp]] → vào bản hiện hành → «Thay đổi so với bản trước» (khuyến cáo nào đổi, vì nguồn nào). Bản cũ có khung «Đã có bản nối tiếp mới hơn».",
              "3. **So giữa các chủ đề:** [[Lệch giữa các chủ đề]] → hồ sơ nguồn → «Sơ đồ — cùng nguồn». Hệ chỉ đặt cạnh; đọc lại nguồn rồi mới quyết.",
              "4. **Đồ thị (Graph view):** bộ lọc `-tag:#ebm/ban-cu` ẩn bản cũ; `tag:#ebm/lech` chỉ nguồn lệch; «Local graph» (ghi chú → biểu tượng đồ thị) cho thấy một nguồn nối với chủ đề nào. Màu: đỏ = lệch, xám đậm = đã rút.",
              ("5. **Ghi chú của bạn:** tạo trong `%s/`, gõ hai dấu ngoặc vuông mở rồi tên hồ sơ nguồn (ví dụ PMID 40500141) → ghi chú của bạn hiện ở «Liên kết ngược» của nguồn. "
               "Vẽ tay: Canvas `%s/Bản đồ của tôi.canvas` (kéo ghi chú từ danh sách tệp vào).") % (THU_MUC_CUA_TOI, THU_MUC_CUA_TOI),
              ("6. **An toàn:** chỉ dùng plugin lõi (Graph, Backlinks, Canvas, Properties, Search, Tags, Bases). Không bật Obsidian Sync/iCloud "
               "cho vault này; không sửa ghi chú sinh tự động (sẽ bị ghi đè; bản sửa được lưu ở `%s/`).") % THU_MUC_BAN_SUA_TAY]
    if van_de is not None:
        ds_vd, ten_vd = van_de
        n_moi = sum(1 for r in doc_lai or [] if r["moi"] and NG.BKN.con_mo(r["moi"])) if co_so_an_ban else 0
        L.extend(["## " + VD.TIEU_DE_MUON, ""]
                 + (["- **Người bệnh có một triệu chứng, chưa rõ bệnh gì** → [[%s]]: dấu hiệu nguy hiểm cần loại trước, rồi các bệnh cần nghĩ tới."
                     % LK.TEN_TRANG] if co_ly_do else [])
                 + [
                  "- **Có một người bệnh với vấn đề X** → %s bấm tên bệnh ở phần «%s» ngay dưới → đọc «Hôm nay ở phòng khám», rồi thẻ của "
                  "khuyến cáo định dùng." % ("cần nhanh: bấm «thẻ» cạnh tên bệnh (cờ đỏ, nên làm, không nên trong một màn hình); cần kỹ:" if ten_the else "",
                                              VD.TIEU_DE_TRA_NHANH)]
                 + (["- **Cần chụp gì, đọc phim hay vừa nhận phiếu trả** → [[%s]]: X-quang, siêu âm, cắt lớp vi tính, cộng hưởng từ theo triệu chứng và "
                     "theo bệnh, kèm ảnh thật." % HA.TEN_TRANG] if co_hinh else [])
                 + (["- **Muốn ghi lại một ca, một câu hỏi hoặc một điều cần nhớ** → [[00 Cách dùng mẫu]]."] if TI is not None else [])
                 + (["- **Khuyến cáo nào dựa trên nguồn đã cũ hoặc cần đọc lại** → [[%s]]%s." % (
                     NG.TEN_TRANG, (" (%d khuyến cáo có nguồn đã ra bản mới)" % n_moi) if n_moi else "")] if co_doc_lai else [])
                 + (["- **Mức chứng cứ, nhóm khuyến cáo hoặc chữ viết tắt nghĩa là gì** → [[%s]]." % NG.TEN_THANG] if co_doc_lai else [])
                 + (["- **Vấn đề nào hệ chưa có hồ sơ, phải tra ngoài** → [[%s]]." % LK.TEN_CHUA_CO] if co_ly_do else [])
                 + (["- **Điều gì y học chưa biết chắc, xử trí thế nào trong lúc chờ** → [[%s]]." % KT.TEN_TRANG, "- **Nên nghiên cứu gì** → [[%s]]." % KT.TEN_TRANG_DE_XUAT] if KT is not None else [])
                 + (["- **Có gì mới** → [[%s]]." % TD.TEN_TRANG] if TD is not None else [])
                 + (["- **Đề tài nghiên cứu của tôi đang ở đâu** → [[%s]]." % NC.TEN_CHI_MUC] if co_de_tai and NC is not None else [])
                 + (["- **Một vấn đề được lập luận từ chứng cứ thế nào, nối với vấn đề nào** → [[%s]]." % KN.TEN_TRANG]
                    if co_ket_noi and KN is not None else [])
                 + [""])
        L.extend(VD.phan_tra_nhanh(ds_vd, ten_vd, ten_the))
        L.extend(VD.phan_van_de(ds_vd, ten_vd))
        L.extend(VD.phan_cach_doc())
        L.extend(["## " + VD.TIEU_DE_PHU_LUC, "",
                  "*Dành cho việc quản lý kho; đọc vấn đề lâm sàng thì dùng phần trên.*", "", "### Số liệu kho"])
        L.extend(so_lieu)
        L.extend(["", "### Các trang tổng hợp", ""] + bat_dau + ["", "### Cách dùng tốt nhất", ""] + cach_dung + [""])
        L.extend(["---", "*%s. Không PII.*" % CUNG_CO_KIEM_CHUNG])
        ra[TEN_TRANG_DAU] = "\n".join(L).rstrip() + "\n"
        return ra
    L.append("## Số liệu")
    L.extend(so_lieu)
    L.extend(["", "## Bắt đầu từ đâu", ""] + bat_dau + ["", "## Cách dùng tốt nhất", ""] + cach_dung
             + ["", "## Chủ đề theo chuyên khoa (bản hiện hành)", ""])
    for ck in sorted(nhom):
        L.append("### %s (%d)" % (esc_md(ck), len(nhom[ck])))
        for cd in sorted(nhom[ck], key=lambda c: c.slug):
            L.append("- [[%s]] — %s%s" % (cd.slug, _cat_tu(esc_md((cd.data.get("meta") or {}).get("question", "")), 110),
                                          (" · %d bản" % pb[cd.slug].tong) if pb[cd.slug].tong > 1 else ""))
        L.append("")
    L.extend(["---", "*%s. Không PII.*" % CUNG_CO_KIEM_CHUNG])
    ra[TEN_TRANG_DAU] = "\n".join(L).rstrip() + "\n"
    return ra


def khoa_cua_tham_khao(r: dict) -> tuple[str, str] | None:
    """Khoá hub của một tài liệu tham khảo của đề tài (`{"pmid","doi"}` thô) — CÙNG chuẩn hoá với hồ sơ nguồn."""
    return khoa_hub(chuan_pmid(r.get("pmid")), chuan_doi(r.get("doi")))


def lap_tra(hub: dict, ten_map: dict):
    """Hàm tra cho lớp nghiên cứu: tài liệu tham khảo → hồ sơ nguồn trong vault (nếu có) + rút bài + chủ đề HIỆN HÀNH chung nguồn.
    Rút bài BẤT ĐỐI XỨNG: không có hồ sơ ⇒ «chưa kiểm ở đây», KHÔNG BAO GIỜ «chưa bị rút»."""
    theo_doi = {h.doi: k for k, h in hub.items() if h.doi}      # bài chỉ ghi DOI nay nằm ở hồ sơ PMID của chính bài đó (22/12/2026)

    def tra(r: dict) -> dict:
        k = khoa_cua_tham_khao(r)
        h = hub.get(k) if k else None
        if h is None and theo_doi.get(chuan_doi(r.get("doi"))):
            k = theo_doi[chuan_doi(r.get("doi"))]
            h = hub[k]
        if h is None and chuan_pmid(r.get("pmid")) and chuan_doi(r.get("doi")):
            # TLTK mang cả PMID lẫn DOI mà hồ sơ nguồn chỉ có khoá DOI (mục chứng cứ ghi DOI, không ghi PMID): thử khoá phụ —
            # cùng luật với `doi_chieu_ba_noi` (khớp BẤT KỲ định danh nào), không thì báo «chưa có hồ sơ» oan.
            kd = khoa_hub("", chuan_doi(r.get("doi")))
            if hub.get(kd) is not None:
                k, h = kd, hub[kd]
        if h is None:
            return {"ten": None, "rut_ma": "", "rut_duong": False, "chu_de": [],
                    "rut_nhan": "chưa kiểm ở đây (nguồn chưa có hồ sơ trong kho chứng cứ của vault)"}
        return {"ten": ten_map.get(k) or ten_hub(*k), "rut_ma": h.rut, "rut_nhan": NHAN_RUT[h.rut],
                "rut_duong": h.rut in MA_RUT_CHAN, "chu_de": sorted({x["slug"] for x in hang_hien_hanh(h)})}
    return tra


def gop_trich_doi(trich: dict, hub: dict) -> dict:
    """Đề tài trích một bài bằng DOI trong khi hồ sơ nguồn của bài đó mang khoá PMID (`dien_pmid_tu_doi`) ⇒ cộng mã đề tài vào khoá PMID,
    để liên kết ngược không rơi mất khi hai hồ sơ của một bài được gộp."""
    ra = dict(trich)
    for k, h in hub.items():
        them = trich.get(("DOI", h.doi)) if (k[0] == "PMID" and h.doi) else None
        if them:
            ra[k] = sorted(set(ra.get(k) or []) | set(them))
    return ra


def trich_theo_hub(de_tai: list | None, de_tai_cu: dict | None) -> dict:
    """{khoá hub: [mã đề tài trích]} — từ lớp vừa đo; không đo được lớp thì dùng bản ghi của manifest lần trước."""
    ra: dict = {}
    if de_tai is not None:
        for d in de_tai:
            for r in d.tham_khao:
                k = khoa_cua_tham_khao(r)
                if k:
                    ra.setdefault(k, set()).add(d.ma)
                if k and k[0] == "PMID" and chuan_doi(r.get("doi")):
                    # khoá phụ DOI: hồ sơ nguồn chỉ mang khoá DOI vẫn nhận liên kết ngược (cùng luật `lap_tra`)
                    ra.setdefault(khoa_hub("", chuan_doi(r.get("doi"))), set()).add(d.ma)
    else:
        for ma, rec in (de_tai_cu or {}).items():
            for k in (rec or {}).get("khoa") or []:
                if isinstance(k, (list, tuple)) and len(k) == 2:
                    ra.setdefault((str(k[0]), str(k[1])), set()).add(ma)
    return {k: sorted(v) for k, v in ra.items()}


DUONG_BAN_DO_TRANG = "%s/%s.md" % (THU_MUC_CHI_MUC, BD.TEN_TRANG if BD is not None else "Bản đồ tổng quan")
DUONG_KET_NOI_TRANG = "%s/%s.md" % (THU_MUC_CHI_MUC, KN.TEN_TRANG if KN is not None else "Bản đồ kết nối chứng cứ")
DUONG_BAN_DO_CHU_DE = "%s/%s.canvas" % (THU_MUC_CHI_MUC, BD.TEN_CANVAS_CHU_DE if BD is not None else "Bản đồ chủ đề")
DUONG_BAN_DO_DE_TAI = "%s/%s.canvas" % (NC.THU_MUC if NC is not None else "02 Nghiên cứu",
                                       BD.TEN_CANVAS_DE_TAI if BD is not None else "Bản đồ đề tài")


def ban_do_tong_quan(cac_chu_de: list[ChuDe], hub: dict, pb: dict, ten_map: dict, de_tai: list | None, de_tai_cu: dict | None,
                     hom_nay: dt.date, kho_tom_tat=None):
    """Dựng bản đồ tổng quan từ dữ liệu ĐÃ có (chỉ bản hiện hành của chủ đề). Hàm thuần; không đụng đĩa.
    `kho_tom_tat`: kho bản tóm tắt tiếng Việt — nguồn có bản được đánh dấu 🇻🇳 trên sơ đồ trích dẫn (không đo được ⇒ không đánh dấu)."""
    chu_de = [BD.ChuDeBD(slug=cd.slug, cau_hoi=str((cd.data.get("meta") or {}).get("question") or cd.slug))
              for cd in cac_chu_de if pb[cd.slug].hien_hanh]
    nguon = []
    for k, h in sorted(hub.items()):
        cur = hang_hien_hanh(h)
        if cur:
            nguon.append(BD.NguonBD(ten=ten_map[k], tieu_de=cur[0]["title"], rut=h.rut in MA_RUT_CHAN,
                                    dong=tuple((r["slug"], r["dec"], r["grade"]) for r in cur),
                                    tom_tat=trang_thai_tom_tat(kho_tom_tat, h)[1] == "co"))
    dt_bd = None
    if NC is not None and de_tai is not None:
        tra = lap_tra(hub, ten_map)
        dt_bd = []
        for d in de_tai:
            theo: dict = {}
            for _, t in NC.tra_hop_nhat(d, tra, hom_nay):
                if t.get("ten"):
                    theo.setdefault(t["ten"], (t["ten"], bool(t.get("rut_duong")), tuple(t.get("chu_de") or ())))
            dt_bd.append(BD.DeTaiBD(ma=NC.ten_tep(d.ma), khau=d.khau_dang_mo, do_duoc=d.do_duoc, so_tltk=len(d.tham_khao),
                                    nguon=tuple(theo[t] for t in sorted(theo))))
    return BD.dung_ban_do(chu_de, nguon, dt_bd, co_de_tai=(dt_bd is not None) or bool(de_tai_cu))


def tep_ban_do(kq) -> dict[str, str]:
    """Các tệp của bản đồ tổng quan: trang chỉ mục + canvas chủ đề + sơ đồ trích dẫn từng nhóm (+ canvas đề tài khi lớp nghiên cứu
    đo được)."""
    L = [khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "chi-muc-ban-do", "tags": ["ebm/chi-muc"]}), ""]
    L.extend(kq.than_trang)
    L.extend(_cuoi())
    ra = {DUONG_BAN_DO_TRANG: "\n".join(L) + "\n", DUONG_BAN_DO_CHU_DE: kq.canvas_chu_de}
    for ten, van in sorted(kq.canvas_nhom.items()):
        ra["%s/%s/%s.canvas" % (THU_MUC_CHI_MUC, BD.THU_MUC_NHOM, ten)] = van
    if kq.canvas_de_tai is not None:
        ra[DUONG_BAN_DO_DE_TAI] = kq.canvas_de_tai
    return ra


DUONG_KHOANG_TRONG = "%s/%s.md" % (THU_MUC_CHI_MUC, KT.TEN_TRANG if KT is not None else "Bản đồ vấn đề và khoảng trống")
# Cả hai trang ở «01 Chỉ mục»: lớp này dựng từ dashboard chứng cứ (luôn có), còn «02 Nghiên cứu» chỉ tồn tại khi có repo y khoa
# (lớp G0–G10; máy không có repo thì thư mục đó không được sinh, và lượt không đo được sẽ giữ nguyên tệp có tiền tố đó).
DUONG_DE_XUAT = "%s/%s.md" % (THU_MUC_CHI_MUC,
                              KT.TEN_TRANG_DE_XUAT if KT is not None else "Khoảng trống và đề xuất nghiên cứu")
DUONG_CHUYEN_KHOA = "%s/%s.md" % (THU_MUC_CHI_MUC, CK.TEN_TRANG if CK is not None else "Bản đồ chuyên khoa EndNote")
_RE_NAM = re.compile(r"(19|20)\d{2}")
_RE_TEN_DASH = re.compile(r"^WebDashboard_(.+)_(\d{8})\.html$")   # khoá dashboard của phiếu tháng (cap_nhat_thang_thu_muc_endnote)


def vao_khoang_trong(cac_chu_de: list[ChuDe], pb: dict, nguon_rut: NguonRut, ten_map: dict, nhom_cua: dict | None = None) -> list:
    """Đầu vào THUẦN của lớp khoảng trống: CHỈ bản hiện hành; mỗi mục mang đúng các trường dashboard (quyết định, mức, PICO,
    thiết kế, hiệu số, căn cứ chuẩn mực, nhãn «[CẦN…]» của `vn`) + khoá hồ sơ nguồn + cờ rút bài của lượt dựng. Thứ tự mục =
    thứ tự trong dashboard (cùng số thứ tự với «Bằng chứng chi tiết»)."""
    ra = []
    for cd in sorted(cac_chu_de, key=lambda c: c.slug):
        if not pb[cd.slug].hien_hanh:
            continue
        meta, etd = cd.data.get("meta", {}) or {}, cd.data.get("etd", {}) or {}
        # Cờ «chưa có dữ liệu trong nước» đo trên chữ GỐC: vault đã bỏ nhãn đơn vị khỏi chữ hiện, nhưng khoảng trống bối cảnh Việt
        # Nam (loại `boi_canh` của hợp đồng G0) vẫn là một khoảng trống nghiên cứu thật.
        goc_items = (cd.data_goc if cd.data_goc is not None else cd.data).get("items") or []
        muc = []
        for idx, it in enumerate(cd.data.get("items") or [], 1):
            pmid, doi = dinh_danh_muc(it)
            k = khoa_hub(pmid, doi)
            ma, _ = nguon_rut.tra(pmid, doi)
            vn_goc = str((goc_items[idx - 1] if idx <= len(goc_items) and isinstance(goc_items[idx - 1], dict) else {}).get("vn") or "")
            nam = _RE_NAM.search(str(it.get("dateVersion") or ""))
            hs = hieu_so(it.get("effect")) or _cat_tu(chu_hieu_qua(it), 120)
            muc.append(KT.MucVao(slug=cd.slug, idx=idx, tieu_de=str(it.get("title") or "(không tiêu đề)"),
                                 dec=str(it.get("decision") or ""), grade=str(it.get("gradeLevel") or ""),
                                 pico=KT.pico_tu_dashboard(it.get("pico")), thiet_ke=str(it.get("design") or ""),
                                 khoa=k, ten_nguon=(ten_map or {}).get(k, "") if k else "", nam=nam.group(0) if nam else "",
                                 hieu_so=hs, ci_qua_moc=KT.ci_qua_moc(it.get("effect")), chuan_muc=bool(it.get("normativeBasis")),
                                 rut=ma in MA_RUT_CHAN, vn_can_xac_nhan="[CẦN" in vn_goc, ma=str(it.get("id") or "").strip(),
                                 chi_tiet={**it, "effectText": chu_hieu_qua(it)}))
        ra.append(KT.ChuDeVao(slug=cd.slug, cau_hoi=str(meta.get("question") or cd.slug), nhom=(nhom_cua or {}).get(cd.slug, ""),
                              chac_chan=str(etd.get("certainty") or "") if isinstance(etd, dict) else "", muc=tuple(muc),
                              tom_tat=cd.data.get("summary") if isinstance(cd.data.get("summary"), dict) else None))
    return ra


def loc_ung_vien(kts: list, chu_de: dict, da_xem: dict | None) -> None:
    """Gắn `ung_vien_moi` cho mỗi khoảng trống: bài mới hơn CÒN PHẢI ĐỌC, đã bỏ bài hồ sơ hiện hành trích rồi và bài có kết luận trong sổ đã xem
    (`tim_chung_cu_khoang_trong.phan_ung_vien` — cùng luật với hàng chờ bản nối tiếp). Không nạp được lớp vòng ⇒ để None (trang nêu mọi ứng viên)."""
    if VKT is None:
        return
    T = VKT._tim()
    T.gan_trich_va_khoa(kts, chu_de, VKT.phan_muc)
    for g in kts:
        ds = (g.ung_vien or {}).get("ung_vien") or []
        s = g.chinh.slug
        khoa = [k for ten, k in (g.khoa_vong or {}).items() if ten.rsplit("#", 1)[0] == s]
        g.ung_vien_moi = T.phan_ung_vien(ds, (g.da_trich or {}).get(s), khoa, da_xem)[0]


def lop_khoang_trong(cac_chu_de: list[ChuDe], pb: dict, nguon_rut: NguonRut, ten_map: dict, kq_bd, trich: dict,
                     ung_vien: dict | None, da_xem: dict | None = None) -> dict:
    """{chu_de: [ChuDeVao], kts: [KhoangTrong], muc: {slug: [dòng mục trong ghi chú chủ đề]}} — hàm thuần."""
    vao = vao_khoang_trong(cac_chu_de, pb, nguon_rut, ten_map, kq_bd.nhom if kq_bd is not None else None)
    kts = KT.gom_khoang_trong(vao, {k: tuple(v) for k, v in (trich or {}).items()}, ung_vien)
    loc_ung_vien(kts, chu_de_vong(cac_chu_de, pb), da_xem)
    return {"chu_de": vao, "kts": kts, "muc": {cd.slug: KT.muc_chu_de(cd) for cd in vao}}


def tep_khoang_trong(kt: dict, ung_vien: dict | None, ten_de_tai=None) -> dict[str, str]:
    """Hai trang của lớp khoảng trống: bản đồ (01 Chỉ mục) + đề xuất nghiên cứu (02 Nghiên cứu)."""
    ra = {}
    for duong, loai, than in ((DUONG_KHOANG_TRONG, "chi-muc-khoang-trong", KT.trang_tong_quan(kt["chu_de"], kt["kts"])),
                              (DUONG_DE_XUAT, "de-xuat-nghien-cuu", KT.trang_de_xuat(kt["chu_de"], kt["kts"], ung_vien, ten_de_tai))):
        L = [khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": loai, "so_khoang_trong": len(kt["kts"]),
                         "tags": ["ebm/chi-muc"]}), ""]
        L.extend(than)
        L.extend(_cuoi())
        ra[duong] = "\n".join(L) + "\n"
    return ra


def doc_cay_chuyen_khoa(goc: Path) -> dict | None:
    """Ảnh chụp cây chuyên khoa EndNote (`<goc>/state/endnote-cay-chuyen-khoa.json`); vắng/hỏng/sai khuôn ⇒ None (lớp TẮT)."""
    if CAY_CK is None:
        return None
    try:
        return CAY_CK.doc_tep(Path(goc))
    except Exception:  # noqa: BLE001
        return None


def doc_phieu_thang(goc: Path) -> dict | None:
    """Phiếu tháng thư mục EndNote MỚI NHẤT (`EBM-Dashboards/derivatives/CAP-NHAT-THANG-THU-MUC_YYYY-MM.json`); vắng/hỏng ⇒ None. Phiếu lập lúc
    không đọc được thư viện thì không thư mục nào có mã: lùi về phiếu trước nó (trang ghi rõ ngày rà), không để mọi vấn đề thành «thư mục mới»."""
    if CK is None:
        return None
    dau = None
    for p in sorted((Path(goc) / "EBM-Dashboards" / "derivatives").glob(CK.TIEN_TO_PHIEU + "*.json"), reverse=True):
        try:
            ph = CK.kiem_phieu(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            ph = None
        if ph is not None and ph["nhom"]:
            return ph
        dau = dau or ph
    return dau


def van_tay_chuyen_khoa(goc: Path) -> str:
    """Vân tay NỘI DUNG lớp chuyên khoa (cây + phiếu tháng); chưa có ảnh chụp ⇒ "" (lớp tắt, vault không cũ vì nó)."""
    cay = doc_cay_chuyen_khoa(goc)
    if cay is None:
        return ""
    return CK.van_tay_lop(CAY_CK.van_tay(cay), doc_phieu_thang(goc))


def khoa_sang_slug(cac_chu_de: list, pb: dict) -> dict:
    """Khoá dashboard của phiếu tháng (phần giữa `WebDashboard_<khoá>_<YYYYMMDD>.html`) → slug bản HIỆN HÀNH của chủ đề."""
    ra = {}
    for cd in sorted(cac_chu_de, key=lambda c: c.tep):
        m = _RE_TEN_DASH.match(cd.tep)
        if m and cd.slug in pb:
            ra[m.group(1)] = pb[cd.slug].ban_hien_hanh
    return ra


def gan_ten_doc(cay: dict, cac_chu_de: list, ten_trang: dict | None) -> dict:
    """Bản sao cây nhóm EndNote mang `ten_doc` = tên trang đặt sẵn, cho nhóm mà tên là câu hỏi (thường bị cắt «…») của chủ đề có tên đó. Tên nhóm thật
    trong EndNote (`ten`) giữ nguyên: phần chi tiết vẫn chỉ đúng nhóm bác sĩ thấy trong EndNote."""
    def gon(s) -> str:
        return re.sub(r"\s+", " ", str(s or "")).strip().casefold()
    hoi = {gon((cd.data.get("meta") or {}).get("question")): ten_trang[HA.goc_slug(cd.slug)]
           for cd in cac_chu_de if HA.goc_slug(cd.slug) in (ten_trang or {})}
    if not hoi:
        return cay

    def ten_doc(ten: str) -> str:
        t = gon(CK.ten_hien({"ten": ten}))
        dau = t.rstrip("… ")
        return next((x for h, x in hoi.items() if h and (h == t or (t.endswith("…") and len(dau) >= 30 and h.startswith(dau)))), "")
    return {**cay, "nhom": [{**n, "ten_doc": ten_doc(n.get("ten", ""))} for n in cay.get("nhom") or []]}


def tep_chuyen_khoa(cay: dict, phieu: dict | None, kt: dict, k2s: dict, de_tai: dict | None = None, hinh: dict | None = None) -> dict[str, str]:
    """Trang tổng «Bản đồ chuyên khoa EndNote» + một trang mỗi chuyên khoa (thư mục con của «01 Chỉ mục»). `de_tai` = {mã: tên
    ghi chú đề tài} để nối nhóm EndNote mang mã đề tài về trang đề tài."""
    ra = {}
    for rel, (loai, ten_ck, than) in CK.cac_trang(cay, phieu, kt["chu_de"], kt["kts"], k2s, KT, de_tai=de_tai, da_xet=CK.doc_da_xet(),
                                                      hinh=hinh).items():
        truong = {"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": loai}
        if ten_ck:
            truong["chuyen_khoa"] = ten_ck
        truong["tags"] = ["ebm/chi-muc"]
        L = [khung_yaml(truong), ""]
        L.extend(than)
        L.extend(_cuoi())
        ra["%s/%s" % (THU_MUC_CHI_MUC, rel)] = "\n".join(L) + "\n"
    return ra


def doc_ung_vien(goc: Path) -> dict | None:
    """Tệp ứng viên chứng cứ của lớp khoảng trống (`<goc>/state/khoang-trong-ung-vien.json`); vắng/hỏng/sai khuôn ⇒ None."""
    if KT is None:
        return None
    try:
        return KT.kiem_ung_vien(json.loads((Path(goc) / "state" / KT.TEN_TEP_UNG_VIEN).read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return None


DUONG_DONG_BO = "%s/%s.md" % (THU_MUC_CHI_MUC, DBN.TEN_TRANG if DBN is not None else "Đồng bộ ba nơi")


DUONG_THAY_DOI = "%s/%s.md" % (THU_MUC_CHI_MUC, TD.TEN_TRANG if TD is not None else "Thay đổi gần đây")


DUONG_VIEC_CHO = "%s/%s.md" % (THU_MUC_CHI_MUC, VC.TEN_TRANG if VC is not None else "Việc đang chờ")


def doc_viec_cho(goc: Path) -> tuple:
    """(hòm việc, lượt governor) của cây dữ liệu `goc` — CHỈ ĐỌC; mô-đun không nạp được ⇒ (None, None)."""
    if VC is None:
        return None, None
    return VC.doc_hom_viec(goc), VC.doc_governor(goc)


def van_tay_viec_cho(goc: Path) -> str | None:
    """Vân tay trang «Việc đang chờ» (mức ngày) theo hai bản chụp HIỆN TẠI; mô-đun không nạp được ⇒ None."""
    if VC is None:
        return None
    hv, gv = doc_viec_cho(goc)
    return VC.van_tay(hv, gv, thu_muc_chi_muc=THU_MUC_CHI_MUC)


def trang_viec_cho(viec_cho: tuple | None, de_tai: list | None, so_kt: dict | None = None, vong: dict | None = None) -> str:
    """Trang «Việc đang chờ». `viec_cho` = (hòm việc, governor) đã đọc (`doc_viec_cho`); None ⇒ cả hai ⚪ «không đo được».
    Liên kết sang ghi chú đề tài CHỈ khi lớp nghiên cứu đo được lượt này (không đặt liên kết tới ghi chú có thể không tồn tại).
    `so_kt` (sổ khoảng trống hợp nhất BẬT, 13/12/2026): thêm mục «Khoảng trống chứng cứ» + thuộc tính đếm, đọc từ CHÍNH ảnh chụp mà
    các trang khác của họ khoảng trống dùng; `vong` cho số khung PICO [DỰ THẢO] / khoảng trống đã lấp chưa đồng bộ."""
    hv, gv = viec_cho if viec_cho is not None else (None, None)
    if hv is None:
        hv = VC.Nguon(VC.TEP_HOM_VIEC.as_posix(), None, "không được đưa vào lượt dựng")
    if gv is None:
        gv = VC.Nguon((Path(VC.TEN_REPO_Y_KHOA) / VC.TEP_GOVERNOR).as_posix(), None, "không được đưa vào lượt dựng")
    co_ghi_chu = {d.ma for d in de_tai} if (NC is not None and de_tai is not None) else set()
    tt = {"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": VC.LOAI,
          "do_duoc_hom_viec": hv.du_lieu is not None, "do_ngay_hom_viec": VC.ngay_do(hv, VC.KHOA_LUC_HOM_VIEC),
          "do_duoc_governor": gv.du_lieu is not None, "do_ngay_governor": VC.ngay_do(gv, VC.KHOA_LUC_GOVERNOR),
          **VC.dem(hv, gv), "tags": ["ebm/chi-muc"]}
    if so_kt is not None:
        tt[SKT.TRUONG_NHOM] = so_kt["dem"]["nhom_mo"]
        tt[SKT.TRUONG_MUC] = so_kt["dem"]["muc_mo"]
    L = [khung_yaml(tt), "", "# %s" % VC.TEN_TRANG,
         "Việc đang chờ của bác sĩ và của hệ nghiên cứu: gói ký theo thứ tự, việc chờ bác sĩ, ⏳ chờ tới lượt, việc máy đang lo, chỗ "
         "chưa đo được — kèm giờ đo của từng nguồn.", ""]
    if so_kt is not None:
        so_v = (vong or {}).get("so") or {}
        chua_db = sum(1 for r in (so_v.get("muc") or {}).values() if r.get("trang_thai") == "da_lap" and not r.get("thay_boi"))
        L += SKT.khoi_viec_cho(so_kt, Path(DUONG_VONG).stem, Path(DUONG_KHOANG_TRONG).stem,
                               len(((vong or {}).get("hang_cho") or {}).get("du_thao") or []), chua_db)
    L += VC.dung_trang(hv, gv, thu_muc_chi_muc=THU_MUC_CHI_MUC,
                       ten_ghi_chu_de_tai=lambda ma: NC.ten_tep(ma) if ma in co_ghi_chu else None)
    L += _cuoi()
    return "\n".join(L).rstrip() + "\n"


DUONG_DONG_CHAY = "%s/%s.md" % (THU_MUC_CHI_MUC, DCC.TEN_TRANG if DCC is not None else "Dòng chảy chứng cứ")


def doc_dong_chay(goc: Path) -> tuple | None:
    """(sổ cái, gói triển khai) đã đọc — CHỈ ĐỌC. Lớp tắt ⇒ None."""
    if DCC is None:
        return None
    return DCC.doc_so_cai(goc), DCC.doc_trien_khai(goc)


def van_tay_dong_chay(goc: Path) -> str | None:
    return DCC.van_tay(goc) if DCC is not None else None


def vao_dong_chay(cac_chu_de: list[ChuDe], pb: dict, hub: dict, nguon_rut: NguonRut, dong_chay: tuple | None,
                  kt: dict | None, trich: dict, de_tai: list | None) -> dict:
    """Dựng đầu vào của lớp dòng chảy từ lượt xuất (hàm thuần). Chỉ chủ đề HIỆN HÀNH. Trả {cds, de_tai, kts, so_lech, goi_chu_de,
    so_cai, trien_khai}. Sổ cái/gói không có trong `dong_chay` ⇒ ⚪ (không phải 0)."""
    so_cai, tk = dong_chay if dong_chay is not None else (None, None)
    the = so_cai.the_theo_tep if so_cai is not None else None
    hien = [cd for cd in cac_chu_de if pb.get(cd.slug) is None or pb[cd.slug].hien_hanh]
    lat_hien = {lat_cat(cd.tep): cd for cd in hien}
    goi_chu_de: dict = {}
    if tk is not None and tk.loi is None and so_cai is not None:
        for g in tk.goi:
            tep = so_cai.tep_cua_the.get(g.ma)
            cd = lat_hien.get(lat_cat(tep)) if tep else None
            if cd is not None:
                goi_chu_de[g.ma] = cd.slug
    goi_theo_slug: dict = {}
    for ma, slug in sorted(goi_chu_de.items()):
        goi_theo_slug.setdefault(slug, []).append(ma)
    kt_theo_slug: dict = {}
    if kt is not None:
        for g in kt["kts"]:
            for s_ in {m.slug for m in g.muc}:
                kt_theo_slug[s_] = kt_theo_slug.get(s_, 0) + 1
    co_ghi_chu = {d.ma for d in de_tai} if (NC is not None and de_tai is not None) else set()
    cds = []
    for cd in hien:
        items = cd.data.get("items") or []
        muc, dt_cd = [], set()
        for i, it in enumerate(items, 1):
            pmid, doi = dinh_danh_muc(it)
            ma, _ = nguon_rut.tra(pmid, doi)
            muc.append(DCC.muc_tu_dashboard(it, i, ma))
            k = khoa_hub(pmid, doi)
            dt_cd.update(x for x in (trich.get(k) or []) if x in co_ghi_chu)
        meta, summ, etd = cd.data.get("meta") or {}, cd.data.get("summary") or {}, cd.data.get("etd")
        ngay = ngay_trong_ten(cd.tep)
        cu = (sum(n for t, n in the.items() if t != cd.tep and lat_cat(t) == lat_cat(cd.tep) and ngay_trong_ten(t) < ngay)
              if the is not None else None)
        cds.append(DCC.ChuDeDC(slug=cd.slug, tep=cd.tep, cau_hoi=str(meta.get("question") or cd.slug), muc=tuple(muc),
                               co_etd=isinstance(etd, dict) and any(bool(v) for v in etd.values()),
                               co_co_do=bool(summ.get("redFlags")) if isinstance(summ, dict) else False,
                               the_ban_nay=(the.get(cd.tep, 0) if the is not None else None), the_ban_cu=cu,
                               goi=tuple(goi_theo_slug.get(cd.slug, ())),
                               so_kt=(kt_theo_slug.get(cd.slug, 0) if kt is not None else None),
                               de_tai=tuple(sorted(NC.ten_tep(x) for x in dt_cd)) if dt_cd else ()))
    dts = None
    if NC is not None and de_tai is not None:
        dts = [DCC.DeTaiDC(ten=NC.ten_tep(d.ma), ma=d.ma, do_duoc=bool(d.do_duoc), khau_dang_mo=str(d.khau_dang_mo or ""),
                           capa_mo=tuple(sorted(str(c.get("ma") or "") for c in ((d.qms or {}).get("capa") or [])
                                                if isinstance(c, dict) and str(c.get("trang_thai") or "") != "DONG")))
               for d in de_tai]
    kts = [DCC.KtDC(hang=g.hang, co_de_tai=bool(g.de_tai)) for g in kt["kts"]] if kt is not None else None
    nhieu = [h for h in hub.values() if len({r["slug"] for r in hang_hien_hanh(h)}) >= 2]
    so_lech = (sum(1 for h in nhieu if (lambda d: d["lech_decision"] or d["lech_hang"])(danh_gia_lech(h))), len(nhieu))
    return {"cds": cds, "de_tai": dts, "kts": kts, "so_lech": so_lech, "goi_chu_de": goi_chu_de, "so_cai": so_cai, "trien_khai": tk}


def trang_dong_chay(dc: dict, slug_co: set) -> str:
    """Trang «Dòng chảy chứng cứ» ở «01 Chỉ mục». `slug_co`: slug có ghi chú chủ đề (liên kết chỉ tới ghi chú có thật)."""
    tt, than = DCC.trang(dc["cds"], de_tai=dc["de_tai"], kts=dc["kts"], trien_khai=dc["trien_khai"], so_cai=dc["so_cai"],
                         so_lech=dc["so_lech"], ten_chu_de=lambda s: s if s in slug_co else None,
                         ten_trang_kt=KT.TEN_TRANG if KT is not None and dc["kts"] is not None else None,
                         ten_trang_de_xuat=KT.TEN_TRANG_DE_XUAT if KT is not None and dc["kts"] is not None else None,
                         ten_goi_chu_de=dc["goi_chu_de"], top=KT.TOP_DE_XUAT if KT is not None else DCC.TOP_UU_TIEN)
    truong = {"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, **tt}
    return "\n".join([khung_yaml(truong), ""] + than + _cuoi()).rstrip() + "\n"


def trang_thay_doi(cac_chu_de: list[ChuDe], pb: dict, de_tai: list | None) -> str:
    """Trang «Thay đổi gần đây»: chủ đề mới/bản nối tiếp (ngày trong tên tệp) + chữ ký cổng (bản ghi sổ cái). Hàm thuần."""
    chu_de = []
    for cd in cac_chu_de:
        p_ = pb.get(cd.slug)
        ss = (p_.so_sanh if p_ else None) or {}
        chu_de.append({"slug": cd.slug, "ngay8": ngay_trong_ten(cd.tep),
                       "tieu_de": str(((cd.data.get("meta") or {}).get("question")) or ""),
                       "thu_tu": p_.thu_tu if p_ else 1, "tong": p_.tong if p_ else 1, "ban_truoc": p_.ban_truoc if p_ else "",
                       "them": len(ss.get("them") or []), "bo": len(ss.get("bo") or []), "doi": len(ss.get("doi") or [])})
    su_kien = TD.su_kien_chu_de(chu_de)
    co_de_tai = NC is not None and de_tai is not None
    if co_de_tai:
        su_kien += TD.su_kien_ky([{"ten": NC.ten_tep(d.ma), "su_kien_ky": getattr(d, "su_kien_ky", [])} for d in de_tai])
    dau = _chan_chi_muc(TD.TEN_TRANG, "chi-muc-thay-doi-gan-day",
                        "Dòng thời gian chung: chủ đề mới, bản cập nhật chứng cứ nối tiếp, chữ ký cổng G0–G10 của đề tài thật — "
                        "mới nhất trước.")
    return TD.dung_trang(su_kien, dau, _cuoi(), co_de_tai=co_de_tai)


def lap_tra_doi_chieu(hub: dict, cac_chu_de: list[ChuDe]):
    """(khoá_hub_cua, slug_cua): khoá đối chiếu ba nơi («pmid:…»/«doi:…») → khoá hồ sơ nguồn của vault (PMID trước, DOI khi hồ sơ chỉ
    có DOI — CÙNG chuẩn hoá `chuan_pmid`/`chuan_doi`); tên tệp dashboard → slug chủ đề của lượt này (không có ⇒ None)."""
    theo: dict[str, tuple[str, str]] = {}
    for k, h in hub.items():
        if h.doi:
            theo.setdefault("doi:" + h.doi, k)
        if h.pmid:
            theo["pmid:" + h.pmid] = k

    def khoa_hub_cua(khoa) -> tuple[str, str] | None:
        loai, _, gt = str(khoa or "").partition(":")
        if loai == "pmid":
            return theo.get("pmid:" + chuan_pmid(gt))
        if loai == "doi":
            return theo.get("doi:" + chuan_doi(gt))
        return None

    tep_slug = {cd.tep: cd.slug for cd in cac_chu_de}

    def slug_cua(ten_dash) -> str | None:
        # ảnh chụp có thể ghi tên tệp hoặc đường dẫn; dashboard không còn trong lượt này ⇒ None (in tên trần, không bịa liên kết)
        return tep_slug.get(Path(str(ten_dash or "")).name)

    return khoa_hub_cua, slug_cua


def trang_dong_bo(anh: dict | None, hub: dict, ten_map: dict, cac_chu_de: list[ChuDe], kho_tom_tat=None) -> str:
    """Trang «Đồng bộ ba nơi» (chỉ trình bày ảnh chụp; `anh` None ⇒ ⚪ CHƯA ĐO ĐƯỢC)."""
    khoa_hub_cua, slug_cua = lap_tra_doi_chieu(hub, cac_chu_de)

    def ten_cua(khoa):
        k = khoa_hub_cua(khoa)
        return ten_map.get(k) if k else None

    def tom_tat_cua(khoa):
        k = khoa_hub_cua(khoa)
        return trang_thai_tom_tat(kho_tom_tat, hub[k])[1] if k else ("khong-do-duoc" if kho_tom_tat is None or not kho_tom_tat.do_duoc
                                                                      else "chua-co")

    try:
        tt, than = DBN.thuoc_tinh(anh, ten_cua), DBN.trang(anh, ten_cua, tom_tat_cua, slug_cua, DC.NHAN)
    except Exception as e:  # noqa: BLE001 — ảnh chụp là dữ liệu ngoài: hỏng thì trang nói «hỏng», lượt dựng vault KHÔNG sập (KN-09)
        tt = {"do_duoc": False, "anh_chup_hong": True}
        than = DBN.trang(None, ten_cua, tom_tat_cua, slug_cua, DC.NHAN, loi="%s: %s" % (type(e).__name__, e))
    L = [khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "chi-muc-dong-bo", **tt, "tags": ["ebm/chi-muc"]}), ""]
    L.extend(than)
    L.extend(_cuoi())
    return "\n".join(L).rstrip() + "\n"


TEN_CHI_MUC_CO_DINH = (("Lệch giữa các chủ đề", "Cần kiểm rút bài", "Độ tươi", "Cập nhật nối tiếp", "Không xuất")
                       + ((NG.TEN_TRANG, NG.TEN_THANG) if NG is not None else ()))


def _chuoi_ds(xs) -> tuple:
    """Danh sách chữ của dashboard (summary.doNow/dontDo/redFlags) — bỏ phần tử rỗng, giữ nguyên văn."""
    return tuple(str(x) for x in (xs if isinstance(xs, list) else []) if str(x).strip())


def ngay_nguon_doi(cac_chu_de: list[ChuDe]) -> dict:
    """{slug bản mới nhất của mỗi lát cắt: ngày ISO của bản gần nhất mà TẬP NGUỒN (PMID/DOI/địa chỉ web) thật sự khác bản liền trước}.

    Đo 22/12/2026: 174/176 bản hiện hành mang ngày 15–20/12 nhưng 106/108 chủ đề có nhiều bản không đổi nguồn nào ở bản mới nhất ⇒ ngày của
    bản làm chứng cứ trông mới hơn thật. Mọi bản như nhau, hoặc chỉ có một bản ⇒ ngày của bản đầu. Tên tệp không có ngày ⇒ bỏ qua."""
    chuoi: dict = {}
    for cd in cac_chu_de:
        chuoi.setdefault(lat_cat(cd.tep), []).append(cd)
    ra = {}
    for ds in chuoi.values():
        ds = sorted(ds, key=lambda c: (ngay_trong_ten(c.tep), c.slug))
        tap = [frozenset(x for x in ((khoa_hub(*dinh_danh_muc(it)) or str(it.get("url") or "")) for it in c.data.get("items") or []) if x)
               for c in ds]
        i = next((n for n in range(len(ds) - 1, 0, -1) if tap[n] != tap[n - 1]), 0)
        d8 = ngay_trong_ten(ds[i].tep)
        if re.fullmatch(r"\d{8}", d8 or ""):
            ra[ds[-1].slug] = "%s-%s-%s" % (d8[:4], d8[4:6], d8[6:])
    return ra


def soi_nguon(it: dict, nguon) -> dict:
    """Mọi điều lớp nguồn biết về MỘT mục: bản mới hơn, thông báo PubMed, trích dẫn chuẩn, chuỗi trích dẫn của dashboard và chỗ nó khác
    PubMed, phần chữ dashboard ghi thêm (`du`), thẩm định phương pháp. `moi` gồm cả bản mới mà dashboard ĐÃ ghi đối chiếu (khoá
    `da_doi_chieu`) — nơi báo động lọc bằng `BKN.con_mo`. Lớp tắt hoặc không có kho ⇒ các trường rỗng."""
    pmid, doi = dinh_danh_muc(it)
    lop = NG is not None and nguon is not None
    co = lop and bool(pmid or doi)
    ref, td = _ref_cua_bai(it.get("references"), pmid, doi), nguon.trich_dan(pmid, doi) if co else ""
    tb = nguon.thong_bao(pmid, doi) if co else {}
    return {"moi": nguon.ban_moi_muc(it, pmid, doi) if lop else [], "tb": tb, "sua": tb.get("sua") or [], "trich_dan": td, "ref": ref,
            "du": NG.phan_du(ref, nguon.bai(pmid, doi), td) if co and ref else "",
            "lech": NG.lech_trich_dan(ref, nguon.bai(pmid, doi), nguon.pmid_cua(pmid, doi)) if co and ref else [],
            "tham_dinh": NG.tham_dinh(it) if NG is not None else None}


def _pico_mot(it: dict, chu: str) -> str:
    """Phần tử đầu của `pico.<chu>` (bản dành cho người bệnh Việt Nam đứng thứ hai, thường là «—»); trống hoặc gạch ngang ⇒ ""."""
    v = (it.get("pico") or {}).get(chu) if isinstance(it.get("pico"), dict) else None
    v = (v[0] if v else "") if isinstance(v, list) else v
    t = str(v or "").strip()
    return "" if re.fullmatch(r"[—–\-.\s]*", t) else t


def vao_van_de(cac_chu_de: list[ChuDe], pb: dict, nguon_rut: NguonRut, ten_map: dict, kt: dict | None, dc: dict | None,
               mo_hinh_ck: dict | None, nguon=None) -> list:
    """Đầu vào THUẦN của lớp hồ sơ vấn đề: mỗi chủ đề HIỆN HÀNH một `VD.VanDe`, mục chép đúng trường dashboard + hồ sơ nguồn + mã
    rút bài của lượt dựng; hai khối «chứng cứ mạnh đến đâu», «chỗ chưa chắc» dựng ở lớp dòng chảy và lớp khoảng trống; chuyên khoa theo cây nhóm EndNote (`mo_hinh_ck`)."""
    kts_theo: dict = {}
    kt_theo = {c.slug: c for c in kt["chu_de"]} if kt is not None else {}
    if kt is not None:
        for g in kt["kts"]:
            da: set = set()
            for m in g.muc:
                if m.slug not in da:
                    da.add(m.slug)
                    kts_theo.setdefault(m.slug, []).append((g.hang, tuple(g.loai), m.idx, m.tieu_de))
    dc_theo = {c.slug: c for c in (dc or {}).get("cds") or []}
    diem = VD.diem_chuyen_khoa(mo_hinh_ck)
    nguon_doi = ngay_nguon_doi(cac_chu_de)
    ho_so_cua = ham_ho_so(ten_map)
    ra = []
    for cd in sorted(cac_chu_de, key=lambda c: c.slug):
        if not pb[cd.slug].hien_hanh:
            continue
        meta, summ, etd = cd.data.get("meta") or {}, cd.data.get("summary") or {}, cd.data.get("etd")
        summ = summ if isinstance(summ, dict) else {}
        muc = []
        for idx, it in enumerate(cd.data.get("items") or [], 1):
            pmid, doi = dinh_danh_muc(it)
            k = khoa_hub(pmid, doi)
            ma, ghi_rut = nguon_rut.tra(pmid, doi)
            sn = soi_nguon(it, nguon)
            mo = NG.BKN.con_mo(sn["moi"]) if sn["moi"] else []
            tl = tuple(str(x) for x in (it.get("references") or []) if isinstance(x, (str, int, float)))
            chuan = tuple((x, y) for x, y in ((x, NG.chuan_tai_lieu(x, nguon)) for x in tl if x != sn["ref"]) if y) if NG is not None else ()
            muc.append(VD.Muc(idx=idx, tieu_de=str(it.get("title") or ""), nguon=str(it.get("source") or ""),
                              to_chuc=str(it.get("org") or ""), nam=str(it.get("dateVersion") or ""), thiet_ke=str(it.get("design") or ""),
                              quan_the=str(it.get("population") or ""), ho_so=(ten_map or {}).get(k, "") if k else "",
                              co_dinh_danh=bool(pmid or doi), rut=ma, ghi_rut=ghi_rut, grade=str(it.get("gradeLevel") or ""),
                              grade_by=str(it.get("gradeBy") or ""), chuan_muc=str(it.get("normativeBasis") or ""),
                              dec=str(it.get("decision") or ""), hanh_dong=str(it.get("action") or ""), boi_canh=str(it.get("vn") or ""),
                              loi_ich=hieu_qua_day_du(it), goc_so=goc_so_lieu(it), an_toan=str(it.get("safety") or ""), theo_doi=str(it.get("monitoring") or ""),
                              canh_bao=str(it.get("flag") or ""),
                              ma=str(it.get("id") or ""), pmid=pmid, doi=doi,
                              tai_lieu=tl, trich_dan_khac=chuan, trich_dan=sn["trich_dan"], ghi_them=sn["du"],
                              ban_moi=NG.dong_bang(mo, ho_so_cua) if mo else (),
                              ban_moi_da_xet=NG.dong_bang([x for x in sn["moi"] if x not in mo], ho_so_cua) if len(mo) < len(sn["moi"]) else (),
                              thong_bao=NG.dong_thong_bao(sn["tb"]) if sn["tb"] else (),
                              dinh_chinh=NG.dong_dinh_chinh(sn) if sn["sua"] else (), lech_trich_dan=tuple(sn["lech"]),
                              tham_dinh=NG.chu_tham_dinh(sn["tham_dinh"]).replace("|", "\\|") if sn["tham_dinh"] else "",
                              can_cu=str(it.get("gradeSource") or ""), can_thiep=_pico_mot(it, "I"), so_sanh=_pico_mot(it, "C"),
                              ket_cuc=_pico_mot(it, "O"), nhan_khung=VD.nhan_khung(it.get("frameLabels")),
                              muc_doc=str(it.get("appraisalCompleteness") or ""), url=str(it.get("url") or ""),
                              hinh=TBC.hinh_anh_muc(it) if "images" in it or "imaging" in it else None))
        pico = meta.get("pico") if isinstance(meta.get("pico"), dict) else {}
        pico_t = tuple((x, " · ".join(map(str, pico[x])) if isinstance(pico[x], list) else str(pico[x]))
                       for x in ("P", "I", "C", "O") if pico.get(x))
        etd = etd if isinstance(etd, dict) else {}
        khoa_etd = [k for k, _ in VD.ETD] + [k for k in etd if k not in dict(VD.ETD) and isinstance(etd[k], str)]   # khoá lạ vẫn hiện
        etd_t = tuple((k, str(etd[k])) for k in khoa_etd if str(etd.get(k) or "").strip())
        ck, ck_phu = VD.chon_chuyen_khoa(diem.get(cd.slug), "%s %s" % (cd.slug, meta.get("eyebrow") or ""), slug=cd.slug)
        ban_cu = tuple(c.slug for c in sorted((c for c in cac_chu_de if c.slug != cd.slug and lat_cat(c.tep) == lat_cat(cd.tep)),
                                              key=lambda c: (ngay_trong_ten(c.tep), c.slug), reverse=True))
        cdc = dc_theo.get(cd.slug)
        ra.append(VD.VanDe(slug=cd.slug, cau_hoi=str(meta.get("question") or cd.slug), pico=pico_t, cap_nhat=str(meta.get("updated") or ""),
                           ket_luan=str(summ.get("conclusion") or ""), nen_lam=_chuoi_ds(summ.get("doNow")),
                           khong_nen=_chuoi_ds(summ.get("dontDo")), co_do=_chuoi_ds(summ.get("redFlags")), etd=etd_t, muc=tuple(muc),
                           chuyen_khoa=ck, ck_phu=ck_phu, so_ban=pb[cd.slug].tong, ban_cu=ban_cu,
                           kts=tuple(sorted(kts_theo.get(cd.slug, []))), de_tai=tuple(cdc.de_tai) if cdc is not None else (),
                           the_so_cai=cdc.the_ban_nay if cdc is not None else None, co_kt=kt is not None, nguon_doi=nguon_doi.get(cd.slug, ""),
                           do_manh=tuple(DCC.than_do_manh(cdc)) if cdc is not None else (),
                           chua_chac=tuple(KT.than_chua_chac(kt_theo[cd.slug])) if cd.slug in kt_theo else ()))
    return ra


def neo_the(vd_ds: list, vd_ten: dict) -> dict:
    """{(slug, số mục): (tên trang vấn đề, tiêu đề thẻ, mã)} — để hồ sơ nguồn và trang chỉ mục trỏ thẳng tới thẻ khuyến cáo."""
    return {(v.slug, m.idx): (vd_ten[v.slug], VD.tieu_de_the(m), VD.ma_hien(m)) for v in vd_ds for m in v.muc}


def ham_ho_so(ten_map: dict | None):
    """Hàm (pmid, doi) → tên hồ sơ nguồn có trong vault; không có ⇒ ""."""
    def ho_so_cua(pmid: str, doi: str) -> str:
        k = khoa_hub(chuan_pmid(pmid), chuan_doi(doi))
        return (ten_map or {}).get(k, "") if k else ""
    return ho_so_cua


# Quan hệ của PubMed báo chính bài này bị rút hoặc có quan ngại ⇒ (tình trạng, cách giải) cùng mã với sổ xác minh nguồn.
RUT_PUBMED = {"RetractionIn": ("retracted", ""), "RetractedandRepublishedIn": ("retracted", "rut-va-thay"),
              "ExpressionOfConcernIn": ("expression_of_concern", "")}


def gop_rut_pubmed(nguon_rut: NguonRut, nguon) -> NguonRut:
    """Bản sao của `nguon_rut` cộng tín hiệu rút bài mà bản ghi PubMed nêu và sổ xác minh/Retraction Watch chưa có — để MỌI trang (thẻ khuyến
    cáo, sơ đồ, khoảng trống, số đếm) cùng thấy, không chỉ hồ sơ nguồn. Chỉ THÊM: tín hiệu «đã rút» đang có, kể cả bản đã được bác sĩ ký xem
    xét, giữ nguyên; PubMed không ghi gì KHÔNG phải là «sạch»."""
    if NG is None or nguon is None or not nguon.kho:
        return nguon_rut
    ra = dataclasses.replace(nguon_rut, duong_tinh=dict(nguon_rut.duong_tinh), giai=dict(nguon_rut.giai), ghi=dict(nguon_rut.ghi))
    for pmid, b in nguon.kho.items():
        for loai, noi, ma in b.get("bt") or []:
            if loai not in RUT_PUBMED:
                continue
            tt, giai = RUT_PUBMED[loai]
            khoa = [("pmid", pmid)] + ([("doi", chuan_doi(b["doi"]))] if chuan_doi(b.get("doi")) else [])
            cu = {ra.duong_tinh.get(k) for k in khoa}
            if "retracted" in cu or tt in cu:
                continue
            k = khoa[0]
            ra.duong_tinh[k] = tt
            if giai:
                ra.giai[k] = giai
            ra.ghi[k] = "%s: %s%s." % (NG.TDN.QUAN_HE[loai][1], noi.rstrip(". "), (" (PMID %s)" % ma) if ma else "")
    return ra


def hang_doc_lai(cac_chu_de: list[ChuDe], pb: dict, ten_map: dict, vd_neo: dict, nguon, nguon_rut: NguonRut | None = None) -> list[dict]:
    """Các khuyến cáo HIỆN HÀNH mà nguồn có việc cần đọc lại (đầu vào của `NG.trang_doc_lai`): bị rút, có quan ngại, đăng lại hoặc là
    thông báo rút bài khác · có bản mới hơn · có đính chính · trích dẫn lệch PubMed · thẩm định phương pháp xấu. Cờ rút bài mà bác sĩ đã ký
    xem xét không liệt kê lại."""
    ra = []
    for cd in cac_chu_de:
        if not pb[cd.slug].hien_hanh:
            continue
        for idx, it in enumerate(cd.data.get("items") or [], 1):
            sn = soi_nguon(it, nguon)
            ma_rut, ghi_rut = nguon_rut.tra(*dinh_danh_muc(it)) if nguon_rut is not None else ("", "")
            ma_rut = ma_rut if ma_rut in MA_RUT_CHAN + ("rut-va-thay",) else ""
            tb = NG.dong_thong_bao(sn["tb"]) if sn["tb"] else ()
            if not (ma_rut or tb or sn["moi"] or sn["sua"] or sn["lech"] or (sn["tham_dinh"] or {}).get("xau")) or (cd.slug, idx) not in vd_neo:
                continue
            ten, neo, ma = vd_neo[(cd.slug, idx)]
            k = khoa_hub(*dinh_danh_muc(it))
            ra.append({"rut": ma_rut, "ghi_rut": ghi_rut if ma_rut else "", "thong_bao": tb,
                       "ten_bai": str((nguon.bai(*dinh_danh_muc(it)) or {}).get("ten") or "") if nguon is not None else "",
                       "vd": ten, "neo": neo, "ma": ma, "tieu_de": str(it.get("title") or ""), "dec": str(it.get("decision") or ""),
                       "grade": str(it.get("gradeLevel") or ""), "ho_so": ten_map.get(k, "") if k else "", **sn})
    return ra


RE_LIEN_TRAN = re.compile(r"(?<!!)\[\[([^\[\]|#^\n\\]+)\]\]")


def ten_hien_chu_de(cac_chu_de: list, pb: dict, vd_ten: dict | None = None) -> dict:
    """{slug: chữ HIỂN THỊ đọc được} cho mọi liên kết tới ghi chú chủ đề (16/12/2026, bác sĩ: trình bày «rất khó để tiếp cận» —
    ô bảng toàn mã «HoiChungDauVungPhucHop_CRPS_20261216»). Bản hiện hành = tên hồ sơ vấn đề (`VD.dat_ten`, đã duy nhất) hoặc câu
    hỏi rút gọn; bản CŨ = tên bản hiện hành + «(bản dd/mm/yyyy)» (ngày trong tên tệp). Chỉ đổi CHỮ hiển thị, đích liên kết giữ nguyên."""
    ten: dict = {}
    for cd in cac_chu_de:
        q = re.sub(r"\s+", " ", str((cd.data.get("meta") or {}).get("question") or "")).strip()
        t = (vd_ten or {}).get(cd.slug) or ((VD.tieu_de_ngan(q) if VD is not None else _cat_tu(q, 80)) if q else "")
        ten[cd.slug] = t or cd.slug
    ra: dict = {}
    for cd in cac_chu_de:
        t = ten[cd.slug]
        p = pb.get(cd.slug)
        if p is not None and not p.hien_hanh and p.ban_hien_hanh in ten:
            t = ten[p.ban_hien_hanh]
            m = re.search(r"_(\d{4})(\d{2})(\d{2})$", cd.slug)
            t += (" (bản %s/%s/%s)" % (m.group(3), m.group(2), m.group(1))) if m else " (bản cũ)"
        ra[cd.slug] = re.sub(r"\s+", " ", t).replace("|", "/").replace("[", "(").replace("]", ")").strip()
    return ra


def gan_ten_lien_ket(text: str, ten: dict) -> str:
    """`[[slug]]` (chưa có bí danh) ⇒ `[[slug|tên đọc được]]` (trong dòng bảng: `[[slug\\|tên]]`). Bỏ qua phần đầu YAML, khối mã,
    nhúng `![[…]]`, mã nội dòng, liên kết đã có bí danh/neo. Luỹ đẳng (chạy lại không đổi). Một chỗ cho MỌI ghi chú của vault."""
    if not ten or "[[" not in text:
        return text
    L = text.split("\n")
    dau = 0
    if L and L[0].strip() == "---":
        for j in range(1, len(L)):
            if L[j].strip() == "---":
                dau = j + 1
                break
    ra, trong_khoi = [], False
    for k, dong in enumerate(L):
        if k < dau:
            ra.append(dong)
            continue
        if dong.lstrip().startswith(("```", "~~~")):
            trong_khoi = not trong_khoi
            ra.append(dong)
            continue
        if trong_khoi or "[[" not in dong:
            ra.append(dong)
            continue
        # dòng bảng (kể cả bảng trong khung chú thích «> |») ⇒ gạch đứng của bí danh phải thoát «\\|»
        ngan = "\\|" if dong.lstrip().lstrip(">").lstrip().startswith("|") else "|"
        # mã nội dòng `…` giữ nguyên (đoạn lẻ sau khi tách theo «`» là bên trong mã)
        doan = dong.split("`")
        for j in range(0, len(doan), 2):
            doan[j] = RE_LIEN_TRAN.sub(lambda m: ("[[%s%s%s]]" % (m.group(1), ngan, ten[m.group(1).strip()]))
                                       if m.group(1).strip() in ten else m.group(0), doan[j])
        ra.append("`".join(doan))
    return "\n".join(ra)


def lien_trang_dau(ten: str, duong: str) -> str:
    """Chữ liên kết mà TRANG ĐẦU dùng để trỏ tới ghi chú `duong` (tên hiển thị `ten`): chế độ hồ sơ vấn đề ⇒ liên kết Markdown chuẩn
    (đường dẫn từ gốc vault, mã hoá — `VD.doi_lien_ket`); bố cục cũ (mô-đun vấn đề không nạp) ⇒ `[[ten]]`. Một chỗ cho test mọi lớp."""
    if VD is None:
        return "[[%s]]" % ten
    return VD.lien_md(ten, VD.ma_hoa_duong(duong))


def vao_ket_noi(van_de: list, ten: dict, kt: dict, de_tai: list | None, trich: dict) -> tuple:
    """Đầu vào THUẦN của lớp bản đồ kết nối: (VanDeKN…, DeTaiKN… | None). Chép trường của `VD.VanDe` đã dựng (không đọc lại
    Markdown); trạng thái tri thức = `KT.trang_thai` của CÙNG mục lớp khoảng trống; tầng thiết kế = `VD._loai_thiet_ke` (cùng luật
    với hồ sơ vấn đề); chỗ đứt sáu khâu = `VD.cho_dut`. Đề tài: số nguồn chung theo khoá hub đã chuẩn hoá (`trich`, kể cả khoá DOI
    phụ); `de_tai` None (lớp nghiên cứu không đo được) ⇒ None."""
    tt: dict = {}
    for cdv in kt["chu_de"]:
        for m in cdv.muc:
            tt[(cdv.slug, m.idx)] = KT.trang_thai(m)
    nhan_khau = {k: "%s %s" % (so, t) for k, so, t, _ in VD.KHAU}
    nhan_loai = {k: v[1] for k, v in KT.LOAI.items()}
    ds, khoa_vd = [], {}
    for v in van_de:
        muc, khoa = [], set()
        for m in v.muc:
            kh = khoa_hub(m.pmid, m.doi) if (m.pmid or m.doi) else None
            if kh:
                khoa.add(kh)
                if m.pmid and m.doi:
                    khoa.add(khoa_hub("", m.doi))
            thieu = tuple(t for t, gt in (("Nguồn", m.nguon), ("Thiết kế", m.thiet_ke), ("Quần thể", m.quan_the),
                                          ("GRADE", m.grade), ("Quyết định", m.dec)) if not str(gt or "").strip())
            muc.append(KN.MucKN(so=m.idx, ma=VD.ma_hien(m), tieu_de=m.tieu_de, tang=VD._loai_thiet_ke(m.thiet_ke), grade=m.grade,
                                dec=m.dec, trang_thai=tt.get((v.slug, m.idx), "khac"), ho_so=m.ho_so,
                                khoa=("pmid:" + m.pmid) if m.pmid else (("doi:" + m.doi.lower()) if m.doi else ""), rut=m.rut,
                                co_hieu_so=bool(str(m.loi_ich or "").strip()), neo=VD.tieu_de_the(m), thieu=thieu))
        khoa_vd[v.slug] = khoa
        dut = VD.cho_dut(v)
        thieu_khau = tuple((nhan_khau[k], x[2]) for k in sorted(dut) for x in dut[k] if x[0] == VD.DUT)
        etd = tuple((k, VD.STRENGTH.get(t, t) if k == "strength" else t) for k, t in v.etd)
        ds.append(KN.VanDeKN(slug=v.slug, ten=ten[v.slug], cau_hoi=v.cau_hoi, chuyen_khoa=v.chuyen_khoa, cap_nhat=v.cap_nhat,
                             pico=v.pico, ket_luan=tuple(VD.tach_cau(v.ket_luan)), nen_lam=v.nen_lam, khong_nen=v.khong_nen,
                             co_do=v.co_do, etd=etd, muc=tuple(muc),
                             khau_dut=tuple(nhan_khau[k] for k in VD.khau_theo_muc(dut, VD.DUT)),
                             khau_cho=tuple(nhan_khau[k] for k in VD.khau_theo_muc(dut, VD.CHO)), thieu=thieu_khau,
                             cau_hoi_mo=tuple((h, td, " · ".join(nhan_loai.get(x, x) for x in loai)) for h, loai, _i, td in v.kts),
                             so_ban=v.so_ban))
    if de_tai is None:
        return ds, None
    dts = []
    for d in de_tai:
        cua = {k for k, ma in trich.items() if d.ma in ma}
        chung = tuple(sorted((s, len(ks & cua)) for s, ks in khoa_vd.items() if ks & cua))
        dts.append(KN.DeTaiKN(ten=NC.ten_tep(d.ma), tieu_de=str(d.tieu_de or ""), khau=str(d.khau_dang_mo or ""), chung=chung))
    return ds, dts


def tep_ket_noi(kq) -> dict[str, str]:
    """Các tệp của lớp bản đồ kết nối: trang giải thích + trang kiểm tra (khung YAML chung) + canvas tổng + canvas từng vấn đề."""
    tm = THU_MUC_CHI_MUC
    goc = {"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON}
    trang = [khung_yaml(dict(goc, loai="chi-muc-ket-noi", **kq.so_lieu, can_bac_si_kiem_chung=True, tags=["ebm/chi-muc"])), ""]
    kiem = [khung_yaml(dict(goc, loai="kiem-tra-logic", du_lieu_den=kq.so_lieu["du_lieu_den"], can_bac_si_kiem_chung=True,
                            tags=["ebm/chi-muc"])), ""]
    ra = {DUONG_KET_NOI_TRANG: "\n".join(trang + list(kq.than_trang) + _cuoi()) + "\n",
          "%s/%s.md" % (tm, KN.TEN_KIEM): "\n".join(kiem + list(kq.than_kiem) + _cuoi()) + "\n",
          KN.duong_tong(tm): kq.canvas_tong}
    for ten, van in sorted(kq.canvas_lap_luan.items()):
        ra[KN.duong_lap_luan(tm, ten)] = van
    return ra


def ban_do_lien(van_de: list, ten: dict, chu_de=(), hub=None, ten_map: dict | None = None):
    """Đích liên kết có thật trong vault cho chữ của trang vấn đề (`VD.BanDoLien`): thẻ khuyến cáo của mọi trang vấn đề, ghi chú chủ đề kể
    cả bản cũ, hồ sơ nguồn theo PMID."""
    return VD.BanDoLien(the={v.slug: (ten[v.slug], VD.the_theo_ma(v.muc)) for v in van_de}, chu_de=frozenset(chu_de),
                        ho_so={h.pmid: ten_map[k] for k, h in (hub or {}).items() if h.pmid and k in (ten_map or {})})


def ten_the_kham(van_de: list, ten: dict, ten_co=()) -> dict:
    """{mã hồ sơ: tên thẻ khám nhanh}; lớp thẻ tắt ⇒ {}. `ten_co`: tên thẻ đang có trong vault (giữ nguyên); thẻ còn lại mà OneDrive trên Mac
    nhầm với một thẻ khác thì tách tên."""
    return TTO.tach_ten({v.slug: TK.ten_the(ten[v.slug]) for v in van_de if TK.co_the(v, VD)}, ten_co) if TK is not None else {}


def ten_co_trong(tep_co, thu_muc: str) -> set:
    """Tên (bỏ đuôi) của các tệp nằm ngay trong `thu_muc`, lấy từ tập đường dẫn tương đối `tep_co`."""
    return {Path(r).stem for r in tep_co if r.rpartition("/")[0] == thu_muc}


def tep_the_kham(van_de: list, ten: dict, ten_the: dict, bd=None) -> dict[str, str]:
    """Các thẻ khám nhanh ở «00 Thẻ khám nhanh» (một thẻ mỗi vấn đề có danh sách việc làm)."""
    ra = {}
    for v in van_de:
        if v.slug in ten_the:
            L = [khung_yaml(TK.truong_yaml(v, PHIEN_BAN_KHUON, VD)), ""] + TK.the(v, ten[v.slug], VD, bd, TEN_TRANG_DAU[:-3])
            ra["%s/%s.md" % (TK.THU_MUC, ten_the[v.slug])] = "\n".join(L).rstrip() + "\n"
    return ra


def gan_nhan_hinh(van_de: list, khai: dict | None) -> list:
    """Bản sao các `VanDe` mang tên đặt sẵn của bảng hình ảnh (`nhan`, kèm tên mở nhanh) và lý do «không cần hình ảnh» — chạy TRƯỚC khi đặt tên trang.
    `khai` = {"bang": `HA.doc_bang`, "khong_can": `HA.doc_khong_can`}."""
    bang, khong = (khai or {}).get("bang") or {}, (khai or {}).get("khong_can") or {}
    ra = []
    for v in van_de:
        k = HA.goc_slug(v.slug)
        b = bang.get(k)
        ra.append(dataclasses.replace(v, nhan=b["ten"], ten_goi=tuple(dict.fromkeys((*v.ten_goi, *b["ten_khac"])))) if b else
                  dataclasses.replace(v, hinh_khong=khong[k]) if k in khong else v)
    return ra


def tep_hinh_anh(van_de: list, ten: dict, khai: dict | None) -> dict[str, str]:
    """Trang chung «00 Chẩn đoán hình ảnh» ở đầu thư mục ảnh; không có bảng hình ảnh nào ⇒ không sinh trang."""
    if not any(HA.la_bang(v.slug) or HA.goc_slug(v.slug) in ((khai or {}).get("bang") or {}) for v in van_de):
        return {}
    L = [khung_yaml({"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "chi-muc", "aliases": ["X-quang", "siêu âm", "CT", "MRI", "hình ảnh"],
                     "tags": ["ebm/chi-muc"]}), ""]
    return {DUONG_HINH_ANH: "\n".join(L + HA.trang_chung(van_de, ten, (khai or {}).get("bang") or {}, (khai or {}).get("khong_can") or {}, VD)) + "\n"}


def gan_hinh_anh(van_de: list, ten: dict, noi: dict | None) -> list:
    """Bản sao các `VanDe` có hình ảnh nối vào (`hinh`), và mục hình ảnh biết mình dùng cho vấn đề nào (`cho_van_de`). Chỗ nối gãy (bảng chưa có,
    mục đổi mã, mục không có ảnh) bỏ qua ở trang; trục «hình ảnh» của `so_do_phu_van_de.py` nêu tên chỗ gãy."""
    xuoi, nguoc, _gay = HA.noi_van_de(van_de, noi or {})
    if not xuoi:
        return van_de
    return [dataclasses.replace(
        v, hinh=tuple((ten[s], m) for s, m in xuoi.get(v.slug, ()) if s in ten),
        muc=tuple(dataclasses.replace(m, cho_van_de=tuple(ten[x] for x in nguoc[(v.slug, m.ma)] if x in ten)) if (v.slug, m.ma) in nguoc else m
                  for m in v.muc)) for v in van_de]


def tep_van_de(van_de: list, ten: dict, mo_hinh_ck: dict | None, co_lap_luan: bool = False, bd=None,
               ten_the: dict | None = None) -> dict[str, str]:
    """Các trang hồ sơ vấn đề ở «00 Vấn đề lâm sàng» (một trang mỗi chủ đề hiện hành). `bd`: đích liên kết của cả vault (`ban_do_lien`).
    `van_de` đã mang hình ảnh nối vào (`gan_hinh_anh`)."""
    ten_ck = {c["ten"]: c["trang"] for c in (mo_hinh_ck or {}).get("chuyen_khoa") or [] if c.get("trang")}
    ra = {}
    van_de = VD.gan_lien_quan(van_de, ten) if hasattr(VD, "gan_lien_quan") else van_de
    for v in van_de:
        L = [khung_yaml(VD.truong_yaml(v, PHIEN_BAN_KHUON)), ""]
        L.extend(VD.trang(v, ten[v.slug], ten_kt=KT.TEN_TRANG if KT is not None else "",
                          ten_de_xuat=KT.TEN_TRANG_DE_XUAT if KT is not None else "", ten_ck=ten_ck, ten_trang_dau=TEN_TRANG_DAU[:-3],
                          lap_luan=KN.duong_lap_luan(THU_MUC_CHI_MUC, ten[v.slug]) if co_lap_luan else "", bd=bd,
                          ten_the=(ten_the or {}).get(v.slug, "")))
        ra["%s/%s.md" % (VD.THU_MUC, ten[v.slug])] = "\n".join(L).rstrip() + "\n"
    return ra


def bo_nhan_don_vi_vault(cac_chu_de: list[ChuDe], kho_tom_tat=None) -> list[ChuDe]:
    """Vòng 4 (bác sĩ 05/12/2026: «Bỏ dòng xác nhận tại đơn vị với tất cả vấn đề tương tự»): bỏ họ nhãn «[CẦN … đơn vị / Việt
    Nam / tại cơ sở …]» khỏi chữ HIỆN trên vault — dữ liệu dashboard của mọi chủ đề và bản tóm tắt tiếng Việt trong hồ sơ nguồn.
    Dashboard, bản đọc, PDF/Word giữ nguyên (vault là gương đọc). Chủ đề trả về là BẢN SAO mang `data` đã lọc và `data_goc` nguyên
    văn (phép đo khoảng trống «chưa có dữ liệu trong nước» vẫn chạy trên chữ gốc). Luật bỏ ở MỘT nơi:
    `obsidian_van_de.bo_nhan_don_vi_data`; không nạp được mô-đun ⇒ trả nguyên (lượt sinh đã báo mô-đun hỏng). Gọi lại không đổi
    gì (luật bất biến khi áp lần hai)."""
    if VD is None:
        return list(cac_chu_de)
    if kho_tom_tat is not None and getattr(kho_tom_tat, "do_duoc", False):
        da_loc: set[int] = set()            # một bản có thể nằm ở cả bảng PMID lẫn bảng DOI ⇒ lọc mỗi đối tượng một lần
        for ban in list(kho_tom_tat.theo_pmid.values()) + list(kho_tom_tat.theo_doi.values()):
            if id(ban) not in da_loc:
                da_loc.add(id(ban))
                ban.tt = VD.bo_nhan_don_vi_data(ban.tt)
    return [ChuDe(slug=cd.slug, tep=cd.tep, sha=cd.sha, data=VD.bo_nhan_don_vi_data(cd.data), cong_ma=cd.cong_ma,
                  data_goc=cd.data_goc if cd.data_goc is not None else cd.data) for cd in cac_chu_de]


def gan_con_so(cac_chu_de: list[ChuDe], pb: dict, con_so: dict | None) -> list[ChuDe]:
    """Gắn vào BẢN SAO từng mục «Áp dụng» của bản hiện hành dòng số liệu đã đọc duyệt (`_con_so`, dựng ở `con_so_khuyen_cao.gan`), để mọi
    trang in cùng một câu. Tính trên chữ NGUYÊN VĂN của dashboard (`data_goc`): khoá của sổ là vân tay chữ gốc. Mục quan sát có câu «trên
    1.000 người» từ tỷ lệ thô thì thêm câu báo cuối ô kết quả, ở mọi bản."""
    if CSK is None:
        return list(cac_chu_de)
    def goc_cua(cd):
        return (cd.data_goc if cd.data_goc is not None else cd.data).get("items") or []
    kq = CSK.gan(sorted((cd.slug, goc_cua(cd)) for cd in cac_chu_de if pb[cd.slug].hien_hanh), con_so)
    ra = []
    for cd in cac_chu_de:
        goc_items, items = goc_cua(cd), []
        for i, it in enumerate(cd.data.get("items") or []):
            g = goc_items[i] if i < len(goc_items) else None
            if isinstance(it, dict) and isinstance(g, dict):
                them, bao = (kq.get(cd.slug) or [None] * len(goc_items))[i], CSK.bao_so_tho(g)
                it = {**it, **({"_con_so": them} if them else {}), **({"effectText": "%s %s" % (chu_hieu_qua(it), bao)} if bao else {})}
            items.append(it)
        ra.append(dataclasses.replace(cd, data={**cd.data, "items": items}, data_goc=cd.data_goc if cd.data_goc is not None else cd.data))
    return ra


def chuan_bi_vong(goc: Path, env: dict | None = None, home: Path | None = None) -> dict | None:
    """Đầu vào sổ vòng khoảng trống khi cờ BẬT (None khi tắt/không nạp được): sổ + hàng chờ lần trước, tập PMID bác sĩ đã duyệt
    «ap_dung» ở thẻ tuần (None = sổ duyệt không đọc được ⇒ ⚪), bộ kiểm Robinson (None ⇒ ⚪ chưa kiểm khuôn), khoá F."""
    if not vong_bat(env, home):
        return None
    st = Path(goc) / "state"
    return {"so_cu": VKT.doc_so(st / VKT.TEN_TEP), "hang_cho_cu": VKT.doc_json(st / VKT.TEN_TEP_HANG_CHO),
            "da_duyet": VKT.pmid_da_duyet(st / "duyet-the-tuan.jsonl", Path(goc) / "queue"), "kiem": VKT._kiem_robinson(),
            "khoa_kdd": getattr(NC, "khoa_on_dinh_kdd", None) if NC is not None else None,
            "hop_nhat": {} if so_hop_nhat_bat(env, home) else None,
            "da_xem": VKT.doc_so_da_xem(Path(goc))}


def van_tay_vong(goc: Path) -> str:
    """Vân tay đầu vào RIÊNG của sổ vòng (sổ duyệt thẻ tuần + gói tuần + sổ ứng viên đã xem) — ứng viên/đối chiếu ba nơi đã có vân
    tay của lớp mình."""
    ds = ([Path(goc) / "state" / "duyet-the-tuan.jsonl"] + sorted((Path(goc) / "queue").glob("tuan-*.md"))
          + [Path(goc) / "state" / "ung-vien-khoang-trong-da-xem.json"])
    phan = []
    for x in ds:
        try:
            phan.append("%s:%s" % (x.name, sha16(x.read_bytes())))
        except OSError:
            phan.append("%s:-" % x.name)
    return sha16("|".join(phan))


def ck_theo_slug(mo_hinh_ck: dict | None) -> dict:
    """{slug bản hiện hành: [chuyên khoa EndNote]} — CÙNG luật nối «nhóm EndNote ↔ chủ đề» của trang «Bản đồ chuyên khoa EndNote»
    (`obsidian_chuyen_khoa.dung_mo_hinh`: nhóm `lien`); nhóm chưa xếp chuyên khoa không tính."""
    ra: dict = {}
    for c in (mo_hinh_ck or {}).get("chuyen_khoa") or []:
        if c.get("chua_xep"):
            continue
        for n in c.get("nhom") or []:
            for s in n.get("lien") or []:
                ra.setdefault(s, set()).add(c.get("ten") or "")
    return {s: sorted(v - {""}) for s, v in ra.items()}


def chu_de_vong(cac_chu_de: list[ChuDe], pb: dict) -> dict:
    """{slug: {lat_cat, hien_hanh, tep, items}} của mọi chủ đề đã qua cổng — đầu vào CHUNG của sổ vòng và sổ hợp nhất."""
    return {cd.slug: {"lat_cat": pb[cd.slug].lat_cat, "hien_hanh": pb[cd.slug].hien_hanh, "tep": cd.tep,
                      "items": cd.data.get("items") or []} for cd in cac_chu_de if cd.slug in pb}


def trang_vong(vong: dict, cac_chu_de: list[ChuDe], pb: dict, kt: dict | None, ung_vien: dict | None, anh_doi_chieu: dict | None,
               hom_nay: dt.date, ck_cua_slug: dict | None = None, hop_nhat: bool = False) -> str:
    """Dựng sổ + hàng chờ G7 (điền vào `vong`) và trả trang vault «Vòng khoảng trống». `kt` None ⇒ sổ None (⚪, không ghi `state/`).
    `hop_nhat` (sổ hợp nhất BẬT, 13/12/2026): `so_khoang_trong` cùng đơn vị với «Bản đồ vấn đề và khoảng trống» (số NHÓM còn mở),
    `so_muc_khoang_trong` = số MỤC còn mở tự đếm trên sổ vòng, `so_muc_lich_su` = mọi mục của sổ (kể cả đã đóng/⚪)."""
    so = hc = None
    if kt is not None:
        chu_de = chu_de_vong(cac_chu_de, pb)
        so = VKT.giu_ngay(VKT.dung_so(kt["kts"], chu_de, ung_vien, vong.get("da_duyet"), anh_doi_chieu, vong.get("so_cu"), hom_nay,
                                      khoa_kdd=vong.get("khoa_kdd"), ck_cua_slug=ck_cua_slug, da_xem=vong.get("da_xem")),
                          vong.get("so_cu"))
        hc = VKT.giu_ngay(VKT.hang_cho_governor(so, vong.get("kiem")), vong.get("hang_cho_cu"))
    vong["so"], vong["hang_cho"] = so, hc
    d = VKT.dem(so) if so is not None else {}
    tt = {"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "vong-khoang-trong", "so_khoang_trong": sum(d.values()),
          "tags": ["ebm/chi-muc"]}
    if hop_nhat and kt is not None and so is not None:
        tt = {"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON, "loai": "vong-khoang-trong", "so_khoang_trong": len(kt["kts"]),
              "so_nhom_khoang_trong": len(kt["kts"]),
              "so_muc_khoang_trong": sum(1 for r in so["muc"].values() if r.get("con_trong") and not r.get("thay_boi")),
              "so_muc_lich_su": sum(d.values()), "tags": ["ebm/chi-muc"]}
    L = [khung_yaml(tt), ""]
    L.extend(VKT.trang_vault(so, hc))
    L.extend(_cuoi())
    return "\n".join(L) + "\n"


def duong_ho_khoang_trong(co_van_de: bool) -> dict:
    """Đường dẫn các trang thuộc họ khoảng trống — cùng một bảng cho đóng dấu và đối chiếu (`so_khoang_trong.kiem_trang`)."""
    return {"ban_do": DUONG_KHOANG_TRONG, "de_xuat": DUONG_DE_XUAT, "vong": DUONG_VONG,
            "viec_cho": DUONG_VIEC_CHO if VC is not None else None,
            "trang_dau": TEN_TRANG_DAU if co_van_de else None, "van_de_thu_muc": VD.THU_MUC if co_van_de else None}


def van_tay_so_hop_nhat(goc: Path, ung_vien=None) -> str:
    """Vân tay đầu vào MỘT cho cả họ khoảng trống (thay HAI vân tay riêng `khoang_trong` · `vong_khoang_trong` khi cờ bật)."""
    return sha16("%s|%s" % (KT.van_tay_ung_vien(ung_vien if ung_vien is not None else doc_ung_vien(goc)), van_tay_vong(goc)))


def dung_ban_sao(cac_chu_de: list[ChuDe], khong: list[dict], nguon_rut: NguonRut, hom_nay: dt.date,
                 de_tai: list | None = None, de_tai_cu: dict | None = None, kho_tom_tat=None,
                 anh_doi_chieu: dict | None = None, viec_cho: tuple | None = None,
                 ung_vien: dict | None = None, chuyen_khoa: tuple | None = None,
                 dong_chay: tuple | None = None, xung_dot: list | None = None,
                 co_quet_xung_dot: bool = False, vong: dict | None = None, nguon=None, ten_goi: dict | None = None,
                 tep_co=frozenset(), ly_do_kham: tuple | None = None, con_so: dict | None = None,
                 hinh_noi: dict | None = None, hinh_khai: dict | None = None, ten_trang: dict | None = None) -> dict[str, str]:
    """TOÀN BỘ nội dung vault: {đường dẫn tương đối: văn bản}. Hàm thuần — cùng đầu vào cho cùng đầu ra.
    `de_tai`: lớp nghiên cứu đã đo (None = không đo được/không có); `de_tai_cu`: phần `de_tai` của manifest lần trước,
    chỉ để giữ liên kết NGƯỢC ở hồ sơ nguồn khi lượt này không đo được lớp nghiên cứu. `kho_tom_tat`: kho bản tóm tắt tiếng Việt
    (None = không đo được ⇒ hồ sơ nguồn không có phần tóm tắt, thuộc tính `tom_tat_tieng_viet: khong-do-duoc`).
    `anh_doi_chieu`: ảnh chụp đối chiếu ba nơi (`doi_chieu_ba_noi.doc_anh_chup`); None ⇒ trang «Đồng bộ ba nơi» ghi ⚪ chưa đo.
    `viec_cho`: (hòm việc, lượt governor) đã đọc (`doc_viec_cho`); None ⇒ trang «Việc đang chờ» ghi ⚪ không đo được.
    `ung_vien`: tệp ứng viên chứng cứ của lớp khoảng trống (`doc_ung_vien`); None ⇒ trang đề xuất ghi «chưa có lượt tìm».
    `dong_chay`: (sổ cái, gói triển khai) đã đọc (`doc_dong_chay`); None ⇒ khâu ④/⑤ của trang «Dòng chảy chứng cứ» ghi ⚪.
    `xung_dot` + `co_quet_xung_dot` (12/12/2026): bản xung đột OneDrive (`quet_ban_xung_dot`) liệt kê ở «Không xuất»; `xung_dot=None`
    khi đã bật quét ⇒ ⚪ «không quét được»; `co_quet_xung_dot=False` ⇒ trang giữ nguyên bố cục cũ.
    `vong` (12/12/2026, G1): đầu vào sổ vòng khoảng trống (`chuan_bi_vong`); None ⇒ lớp TẮT (không trang, không sổ). Hàm ĐIỀN
    `vong["so"]` / `vong["hang_cho"]` (None khi lớp khoảng trống không chạy) để `_chay_chinh` ghi `state/` — vault vẫn là hàm thuần.
    `vong["hop_nhat"]` (13/12/2026, I0): dict rỗng khi cờ sổ hợp nhất BẬT (`chuan_bi_vong`; None ⇒ tắt). Hàm ĐIỀN
    `vong["hop_nhat"]["so"]` (ảnh chụp; None khi lớp khoảng trống/sổ vòng không chạy), dựng lại «Việc đang chờ» từ ảnh chụp và đóng
    dấu ảnh chụp vào mọi trang của họ khoảng trống; đối chiếu (`so_khoang_trong.kiem_trang`) do `_chay_chinh` làm trên văn bản cuối
    cùng (sau bộ quét PII).
    `nguon` (22/12/2026): lớp nguồn (`NG.nap`) — trích dẫn PubMed, bản mới hơn, đính chính, sổ đã xét; None ⇒ các trang không có phần đó.
    `ten_goi` (23/12/2026): {mã hồ sơ bỏ ngày: (tên khác…)} — bí danh của trang vấn đề và thẻ khám.
    `ly_do_kham` (23/12/2026): kết quả của `doc_ly_do_kham`; None ⇒ không có trang tìm theo lý do khám.
    `tep_co` (23/12/2026): đường dẫn tương đối các tệp hệ ĐANG có trong vault (`tep_he_dang_co`) — trang và thẻ đó giữ nguyên tên, chỉ trang và
    thẻ mới bị tách tên khi OneDrive trên Mac nhầm nó với một tên khác.
    `con_so` (25/12/2026): sổ con số đã đọc và đối chiếu (`con_so_khuyen_cao.doc_so`); None ⇒ dòng số liệu mang nhãn trung tính «chưa đối chiếu».
    `hinh_noi` (25/12/2026): {vấn đề: các mục hình ảnh} (`obsidian_hinh_anh.doc_noi`); None ⇒ trang vấn đề không có phần hình ảnh.
    `hinh_khai` (26/12/2026): {"bang": tên và «khi nào mở» của từng bảng hình ảnh, "khong_can": lý do không cần chụp}, cùng tệp `sync/`.
    `ten_trang` (26/12/2026): {mã hồ sơ bỏ ngày: tên trang đặt sẵn} (`TI.doc_ten_trang`), thay tên máy cắt từ câu hỏi."""
    ra: dict[str, str] = {}
    cac_chu_de = dien_pmid_tu_doi(bo_nhan_don_vi_vault(cac_chu_de, kho_tom_tat), nguon.kho if nguon is not None else None)
    nguon_rut = gop_rut_pubmed(nguon_rut, nguon)
    pb = chuoi_phien_ban(cac_chu_de)
    cac_chu_de = gan_con_so(cac_chu_de, pb, con_so)
    hub = gom_hub(cac_chu_de, nguon_rut, pb)
    ten_map = lap_ten_hub(hub.keys())
    co_dong_bo = lop_dong_bo_bat()
    hang_dong_bo: dict = {}
    mo_nhanh_hub: dict = {}
    # thư mục PDF của thư viện EndNote — lối «mở toàn văn» từ hồ sơ nguồn và ghi chú đề tài (03/12/2026)
    goc_pdf = ((anh_doi_chieu or {}).get("endnote") or {}).get("thu_muc_pdf") if co_dong_bo else None
    if co_dong_bo and anh_doi_chieu:
        khoa_hub_cua, _ = lap_tra_doi_chieu(hub, cac_chu_de)
        mo_nhanh_hub = DBN.mo_nhanh_theo_hub(anh_doi_chieu, khoa_hub_cua)
        # cột Obsidian tính lại theo CHÍNH lượt dựng này (ảnh chụp đo vault của lần trước) — cùng luật với trang «Đồng bộ ba nơi»
        for r in DBN.hang_hien(anh_doi_chieu, lambda khoa: ten_map.get(khoa_hub_cua(khoa)) if khoa_hub_cua(khoa) else None):
            k = khoa_hub_cua(r.get("khoa"))
            if k is not None:
                hang_dong_bo[k] = r
    dem_rut: dict[str, dict] = {}
    kq_bd = ban_do_tong_quan(cac_chu_de, hub, pb, ten_map, de_tai, de_tai_cu, hom_nay, kho_tom_tat) if BD is not None else None
    trich = gop_trich_doi(trich_theo_hub(de_tai, de_tai_cu), hub) if NC is not None else {}
    kt = lop_khoang_trong(cac_chu_de, pb, nguon_rut, ten_map, kq_bd, trich, ung_vien,
                          da_xem=(vong or {}).get("da_xem")) if KT is not None else None
    dc = vao_dong_chay(cac_chu_de, pb, hub, nguon_rut, dong_chay, kt, trich, de_tai) if DCC is not None else None
    muc_dc = {c.slug: DCC.muc_chu_de(c) for c in dc["cds"]} if dc is not None else {}
    if dc is not None:
        ra[DUONG_DONG_CHAY] = trang_dong_chay(dc, {cd.slug for cd in cac_chu_de})
    if co_dong_bo:
        ra[DUONG_DONG_BO] = trang_dong_bo(anh_doi_chieu, hub, ten_map, cac_chu_de, kho_tom_tat)
    if TD is not None:
        ra[DUONG_THAY_DOI] = trang_thay_doi(cac_chu_de, pb, de_tai)
    if VC is not None:
        ra[DUONG_VIEC_CHO] = trang_viec_cho(viec_cho, de_tai)
    if NC is not None and de_tai is not None:
        ra.update(NC.dung_lop(de_tai, hom_nay, lap_tra(hub, ten_map),
                              endnote_cua=(lambda ma: DBN.endnote_de_tai(anh_doi_chieu, ma)) if co_dong_bo else None,
                              bo_sung_cua=(lambda ma: DBN.bo_sung_de_tai(anh_doi_chieu, ma)) if co_dong_bo else None))
    ra.update(khung_nhin_bases())
    if kq_bd is not None:
        ra.update(tep_ban_do(kq_bd))
    if kt is not None:
        ten_dt = {d.ma: NC.ten_tep(d.ma) for d in de_tai} if (NC is not None and de_tai is not None) else {}
        ra.update(tep_khoang_trong(kt, ung_vien, ten_dt.get))
        # `chuyen_khoa` = (ảnh chụp cây, phiếu tháng); không có ảnh chụp ⇒ lớp TẮT (không sinh trang)
        if CK is not None and chuyen_khoa is not None and chuyen_khoa[0] is not None:
            ra.update(tep_chuyen_khoa(gan_ten_doc(chuyen_khoa[0], cac_chu_de, ten_trang), chuyen_khoa[1], kt, khoa_sang_slug(cac_chu_de, pb), de_tai=ten_dt,
                                      hinh=HA.noi_du_lieu({cd.slug: cd.data.get("items") or [] for cd in cac_chu_de if pb[cd.slug].hien_hanh}, hinh_noi)))
    co_ck = bool(CK is not None and kt is not None and chuyen_khoa is not None and chuyen_khoa[0] is not None)
    van_de = None
    mo_hinh_ck = None
    vd_ten: dict = {}
    vd_the: dict = {}
    co_kn = False
    if VD is not None:
        if co_ck:
            ten_dt = {d.ma: NC.ten_tep(d.ma) for d in de_tai} if (NC is not None and de_tai is not None) else {}
            mo_hinh_ck = CK.dung_mo_hinh(chuyen_khoa[0], chuyen_khoa[1], kt["chu_de"], kt["kts"], khoa_sang_slug(cac_chu_de, pb), KT,
                                         de_tai=ten_dt)
        vd_ds = vao_van_de(cac_chu_de, pb, nguon_rut, ten_map, kt, dc, mo_hinh_ck, nguon)
        if TI is not None and ten_goi:
            vd_ds = [dataclasses.replace(v, ten_goi=TI.ten_goi_cua(v.slug, ten_goi)) for v in vd_ds]
        vd_ds = [dataclasses.replace(v, nhan=(ten_trang or {}).get(HA.goc_slug(v.slug), "")) for v in vd_ds]
        vd_ds = gan_nhan_hinh(vd_ds, hinh_khai)
        # tên trang hồ sơ phải DUY NHẤT trong cả vault (liên kết Obsidian phân giải theo tên) ⇒ dựng SAU mọi lớp khác
        da_dung = ({Path(k).stem for k in ra} | {TEN_TRANG_DAU[:-3], HA.TEN_TRANG} | set(TEN_CHI_MUC_CO_DINH) | set(ten_map.values())
                   | {cd.slug for cd in cac_chu_de}
                   | ({KN.TEN_TRANG, KN.TEN_KIEM} if KN is not None else set())
                   | (LK.ten_co_dinh(ly_do_kham[0]) if ly_do_kham else set()))
        vd_ten = VD.dat_ten(vd_ds, da_dung, ten_co_trong(tep_co, VD.THU_MUC))
        vd_ds = gan_hinh_anh(vd_ds, vd_ten, hinh_noi)       # trước MỌI trang: trang đầu, thẻ khám, lý do khám và trang hình ảnh cùng thấy một dữ liệu
        co_kn = KN is not None and kt is not None
        bd = ban_do_lien(vd_ds, vd_ten, (cd.slug for cd in cac_chu_de), hub, ten_map)
        vd_the = ten_the_kham(vd_ds, vd_ten, ten_co_trong(tep_co, TK.THU_MUC) if TK is not None else ())
        ra.update(tep_van_de(vd_ds, vd_ten, mo_hinh_ck, co_lap_luan=co_kn, bd=bd, ten_the=vd_the))
        ra.update(tep_hinh_anh(vd_ds, vd_ten, hinh_khai))
        ra.update(tep_the_kham(vd_ds, vd_ten, vd_the, bd))
        if ly_do_kham:
            ra.update(LK.tep(ly_do_kham[0], vd_ds, vd_ten, vd_the, ly_do_kham[1], VD, khung_yaml, THU_MUC_CHI_MUC, PHIEN_BAN_KHUON))
        van_de = (vd_ds, vd_ten)
    # Ghi chú chủ đề và hồ sơ nguồn dựng SAU trang vấn đề: chúng trỏ tới tên trang và thẻ khuyến cáo của trang đó (22/12/2026).
    vd_neo = neo_the(vd_ds, vd_ten) if van_de is not None else {}
    ck_vd = {v.slug: v.chuyen_khoa for v in vd_ds} if van_de is not None else {}
    for cd in cac_chu_de:
        hh = pb[cd.slug].ban_hien_hanh or cd.slug
        van, dem = render_chu_de(cd, nguon_rut, ten_map, pb.get(cd.slug),
                                 lien_quan=kq_bd.lien_quan.get(cd.slug) if kq_bd else None,
                                 nhom=kq_bd.nhom.get(cd.slug) if kq_bd else None,
                                 khoang_trong=kt["muc"].get(cd.slug) if kt else None,
                                 dong_chay=muc_dc.get(cd.slug), lop_nguon=nguon, trang_vd=vd_ten.get(hh, ""), ck=ck_vd.get(hh, ""))
        ra["%s/%s.md" % (THU_MUC_CHU_DE, cd.slug)] = van
        dem_rut[cd.slug] = dem

    ho_so_cua = ham_ho_so(ten_map)
    for k, h in sorted(hub.items()):
        ra["%s/%s.md" % (THU_MUC_BANG_CHUNG, ten_map[k])] = render_hub(h, ten_map, trich.get(k),
                                                                       kq_bd.cung_trich.get(ten_map[k]) if kq_bd else None,
                                                                       kho_tom_tat=kho_tom_tat, dong_bo=hang_dong_bo.get(k),
                                                                       co_dong_bo=co_dong_bo, goc_pdf=goc_pdf,
                                                                       mo_nhanh=mo_nhanh_hub.get(k), nguon=nguon, vd_neo=vd_neo,
                                                                       ho_so_cua=ho_so_cua)
    ra.update(dung_chi_muc(cac_chu_de, khong, hub, dem_rut, nguon_rut, hom_nay, ten_map, pb,
                           de_tai=de_tai if NC is not None else None, co_lop_cu=bool(de_tai_cu), co_ban_do=kq_bd is not None,
                           co_dong_bo=co_dong_bo, co_chuyen_khoa=co_ck, co_dong_chay=dc is not None, van_de=van_de,
                           xung_dot=xung_dot, co_quet_xung_dot=co_quet_xung_dot, co_ket_noi=co_kn,
                           doc_lai=hang_doc_lai(cac_chu_de, pb, ten_map, vd_neo, nguon, nguon_rut) if van_de is not None and NG is not None else None,
                           do_duoc_nguon=nguon is not None and nguon.kho is not None,
                           co_so_an_ban=nguon is None or nguon.co_so, co_vong=vong is not None and VKT is not None, ten_the=vd_the,
                           co_ly_do=van_de is not None and bool(ly_do_kham), co_hinh=DUONG_HINH_ANH in ra))
    ten_hien = ten_hien_chu_de(cac_chu_de, pb, vd_ten)
    doi_may = VD.doi_ten_truong if VD is not None else (lambda t: t)
    if co_kn:
        # SAU tên trang vấn đề và tên hiển thị chủ đề, TRƯỚC khi đổi liên kết của trang đầu (để `[[Bản đồ kết nối chứng cứ]]` thành
        # liên kết Markdown như mọi lớp khác); thẻ canvas qua CÙNG cửa ra chữ với ghi chú .md
        kn_vd, kn_dt = vao_ket_noi(vd_ds, vd_ten, kt, de_tai if NC is not None else None, trich)
        ra.update(tep_ket_noi(KN.dung_lop(kn_vd, kn_dt, thu_muc=THU_MUC_CHI_MUC, ten_de_xuat=KT.TEN_TRANG_DE_XUAT,
                                          nhan_trang_thai={**{k: (x[0], x[1]) for k, x in KT.LOAI.items()}, **KT.KHAC},
                                          chu=lambda t: doi_may(TBC.chuan_hoa_md(gan_ten_lien_ket(t, ten_hien))))))
    # Liên kết tới hồ sơ nguồn cũng mang tên đọc được («Pitt B và cs., 2014 (PMID 24716680)»); thẻ canvas ở trên giữ mã cho gọn.
    ten_hien_md = {**ten_hien, **({ten_map[k]: NG.ten_hien_hub(ten_map[k], nguon.bai(h.pmid, h.doi)) for k, h in hub.items()
                                   if nguon.bai(h.pmid, h.doi)} if NG is not None and nguon is not None else {})}
    if van_de is not None:
        # hồ sơ vấn đề + trang đầu: `[[…]]` ⇒ liên kết Markdown chuẩn (bấm được ở mọi trình xem; Obsidian phân giải đường dẫn tương đối)
        mau = TI.tep_mau(khung_yaml) if TI is not None else {}      # chỉ mượn TÊN tệp để `[[00 Cách dùng mẫu]]` đổi được; nội dung thêm sau cửa ra
        duong = VD.ban_do_duong({**ra, **mau})
        dau = (VD.THU_MUC + "/", HA.THU_MUC + "/") + ((TK.THU_MUC + "/",) if TK is not None else ()) + (LK.tien_to(THU_MUC_CHI_MUC) if ly_do_kham else ())
        for rel in [k for k in ra if k.startswith(dau)] + [TEN_TRANG_DAU]:
            ra[rel] = VD.doi_lien_ket(gan_ten_lien_ket(ra[rel], ten_hien_md), rel, duong)
    if vong is not None and VKT is not None:
        if co_ck and mo_hinh_ck is None:
            ten_dt = {d.ma: NC.ten_tep(d.ma) for d in de_tai} if (NC is not None and de_tai is not None) else {}
            mo_hinh_ck = CK.dung_mo_hinh(chuyen_khoa[0], chuyen_khoa[1], kt["chu_de"], kt["kts"], khoa_sang_slug(cac_chu_de, pb), KT,
                                         de_tai=ten_dt)
        ra[DUONG_VONG] = trang_vong(vong, cac_chu_de, pb, kt, ung_vien, anh_doi_chieu, hom_nay,
                                   ck_cua_slug=ck_theo_slug(mo_hinh_ck) if co_ck else None,
                                   hop_nhat=vong.get("hop_nhat") is not None)
    so_hop_nhat = (vong or {}).get("hop_nhat") if VKT is not None else None
    if so_hop_nhat is not None:
        so_hop_nhat["so"] = None
        if SKT is not None and kt is not None and vong is not None and vong.get("so") is not None:
            so_kt = SKT.dung_so(kt["kts"], vong["so"], chu_de_vong(cac_chu_de, pb), VKT.phan_muc, khoa_kdd=vong.get("khoa_kdd"),
                                hom_nay=hom_nay)
            so_hop_nhat["so"] = so_kt
            if VC is not None:
                ra[DUONG_VIEC_CHO] = trang_viec_cho(viec_cho, de_tai, so_kt=so_kt, vong=vong)
            duong_ho = duong_ho_khoang_trong(van_de is not None)
            for rel in SKT.ho_trang(duong_ho, ra):
                ra[rel] = SKT.dong_dau(ra[rel], so_kt, day_du=rel in (DUONG_KHOANG_TRONG, DUONG_DE_XUAT))
    # CỬA RA CHUNG (chuẩn trình bày toàn hệ, 06/12/2026): MỌI ghi chú .md do hệ sinh — kể cả chữ viết cứng trong mã các mô-đun
    # obsidian_* — qua `TBC.chuan_hoa_md` (chữ hoa nhấn mạnh ⇒ chữ thường in đậm, ngày ISO ⇒ dd/mm/yyyy), không sửa từng chuỗi. Tên trường
    # và mã của dashboard ⇒ nhãn tiếng Việt cũng ở đây, SAU mọi luật nhận diện ghi chú theo chữ gốc (`TBC.the_muc`, `lech_muc_doc`).
    # Bước cuối, khi mọi chữ hiển thị đã chốt: bảng nào còn quá khổ đọc thì thành thẻ (23/12/2026, `TBO.doi_bang_qua_kho`).
    # Sau cùng là cửa ra CHỮ (25/12/2026, `TBO.cua_ra_chu`): thẻ màu, dấu «<», dấu câu thừa hiện đúng ở cả chế độ soạn lẫn chế độ đọc.
    # Trang đề tài, chỉ mục đề tài, việc đang chờ: mã trạng thái và mã vai của công cụ ⇒ tiếng Việt (`TBO.doc_ma`), trước khi bảng thành thẻ.
    for rel in [k for k in ra if k == DUONG_VIEC_CHO or (
            NC is not None and k.endswith(".md") and (k == NC.DUONG_CHI_MUC or k.startswith(NC.THU_MUC + "/")))]:
        ra[rel] = TBO.doc_ma(ra[rel])
    for rel in [k for k in ra if k.endswith(".md")]:
        ra[rel] = gon_dong_trong(TBO.cua_ra_chu(TBO.doi_bang_qua_kho(TBC.chuan_hoa_md(doi_may(gan_ten_lien_ket(ra[rel], ten_hien_md))))))
    if TI is not None:
        ra.update(TI.tep_mau(khung_yaml))     # SAU cửa ra: `{{date:YYYY-MM-DD}}` là cú pháp của plugin «Mẫu», không phải chữ để chuẩn hoá
    return ra


def ap_quet_pii(ban_moi: dict[str, str], che_do: str) -> tuple[dict[str, str], dict | None]:
    """BIÊN GHI VAULT (nhóm C, 12/12/2026): quét PII mọi ghi chú `.md` sắp ghi, liệt kê ở «Không xuất» (chỉ loại + số dòng);
    chế độ `chan` ⇒ bỏ ghi chú dính PII khỏi bản ghi (bản cũ trong vault bị gỡ như mọi tệp sinh mồ côi). Trả (bản sau xử lý, kết quả);
    kết quả None = không quét được (mô-đun không nạp được/lỗi) ⇒ trang ghi ⚪. `tat` ⇒ (bản nguyên vẹn, {}) và không thêm khối nào.
    Hàm thuần theo đầu vào: chạy lại cùng đầu vào cho cùng đầu ra (KN-11)."""
    if che_do == "tat":
        return ban_moi, {}
    ra = dict(ban_moi)
    try:
        ket = QP.quet_ban(ra, {DUONG_KHONG_XUAT}) if QP is not None else None
    except Exception:  # noqa: BLE001 — không quét được ⇒ nói ra, không im lặng như sạch
        ket = None
    if che_do == "chan" and ket:
        for rel in ket:
            ra.pop(rel, None)
    if DUONG_KHONG_XUAT in ra:
        khoi = TBC.chuan_hoa_md("\n".join(QP.dong_chi_muc(ket, che_do))) if QP is not None else (
            "\n## Ghi chú nghi chứa PII (bộ quét tại biên ghi vault)\n\n⚪ Không nạp được bộ quét PII — KHÔNG có nghĩa là không có.")
        trang = ra[DUONG_KHONG_XUAT]
        i = trang.rfind("\n---\n")
        ra[DUONG_KHONG_XUAT] = gon_dong_trong(
            (trang[:i] + "\n" + khoi.rstrip("\n") + "\n" + trang[i:]) if i >= 0 else (trang.rstrip("\n") + "\n" + khoi + "\n"))
    return ra, ket


def nap_lop_nguon(goc: Path):
    """Lớp nguồn; mô-đun vắng hoặc nạp vấp lỗi bất ngờ ⇒ None (lượt sinh vẫn chạy như trước khi có lớp này)."""
    try:
        return NG.nap(goc) if NG is not None else None
    except Exception as e:   # noqa: BLE001 — lớp phụ hỏng không được làm dừng cả bản sao; chốt KN-09 ở `_chay_chinh` quyết định có ghi không
        print("⚠ Lớp «Nguồn» không nạp được: %s: %s" % (type(e).__name__, str(e)[:160]), file=sys.stderr)
        return None


def loi_mat_nguon(cu: dict, dem: dict, lop_nguon) -> str:
    """KN-09 cho lớp nguồn: lượt này MẤT số đo mà vault đang có ⇒ câu giải thích (không ghi). `cu` = khoá `trich_dan` của manifest, `dem` =
    `dem_nguon` của bản vừa dựng. Hồ sơ mới chưa có trích dẫn không tính là mất."""
    if lop_nguon is not None and not lop_nguon.co_so and int(cu.get("co_ban_moi") or 0) > 0:
        return ("Không đọc được sổ ấn bản data/huong-dan-ban-ke-nhiem.json — lần trước vault nêu %d khuyến cáo có nguồn đã ra bản mới; KHÔNG ghi "
                "để khỏi xoá cảnh báo đó." % int(cu["co_ban_moi"]))
    co_cu, co = int(cu.get("co") or 0), int(dem.get("co") or 0)
    if co_cu - co > max(20, co_cu // 50):
        return ("Kho trích dẫn PubMed hụt: lần trước %d hồ sơ nguồn có trích dẫn, lượt này còn %d; KHÔNG ghi để khỏi xoá chúng khỏi vault. Tải bù: "
                "python3 tools/trich_dan_nguon.py --bo-sung (kho thật sự nhỏ lại thì chạy với --chap-nhan-giam)." % (co_cu, co))
    return ""


def dem_nguon(ban_moi: dict, kho: dict | None) -> dict:
    """Số đo cho giác quan hòm việc (khỏi đọc lại 600 dashboard): hồ sơ PMID chưa có bản ghi PubMed, và số khuyến cáo dựa vào nguồn đã có
    bản mới hơn (lấy đúng con số đang in ở trang «Nguồn cần đọc lại»)."""
    dau = THU_MUC_BANG_CHUNG + "/PMID "
    ds = [r[len(dau):-3] for r in ban_moi if r.startswith(dau)]
    co = sum(1 for p in ds if p in (kho or {}))
    ra = {"thieu": len(ds) - co, "co": co}
    return {**ra, **(NG.dem_doc_lai(ban_moi.get(DUONG_DOC_LAI, "")) if NG is not None else {})}


def dem_tom_tat(ban_moi: dict[str, str]) -> dict[str, int]:
    """Đếm trên CHÍNH các hồ sơ nguồn vừa dựng (không đếm lại từ kho): có bản (`co`), đang hiện đầy đủ (`hien` — trừ bài đã rút),
    nguồn đỡ mục «Áp dụng» mà CHƯA có bản (`ap_dung_chua_co`)."""
    d = {"co": 0, "hien": 0, "ap_dung_chua_co": 0}
    if TT is None:
        return d
    for rel, van in ban_moi.items():
        if not rel.startswith(THU_MUC_BANG_CHUNG + "/"):
            continue
        dau = van.split("\n---\n", 1)[0]
        if '\ntom_tat_tieng_viet: "co"' in dau:
            d["co"] += 1
            if "\n## %s\n" % TT.TEN_MUC in van:
                d["hien"] += 1
        elif '\ntom_tat_tieng_viet: "chua-co"' in dau and "\nco_ap_dung: true" in dau:
            d["ap_dung_chua_co"] += 1
    return d


# ───────────────────────────── ghi vault an toàn ─────────────────────────────
def doc_manifest(vault: Path) -> dict:
    try:
        m = json.loads((vault / TEN_MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return m if isinstance(m, dict) else {}


# ── Bản ghi BÓNG của manifest, NGOÀI cây đồng bộ (21/12/2026) ──
# Đo thật: hàng tải lên của OneDrive đứng từ 06:15 ngày 20/12/2026; một phiên khác reset OneDrive lúc 09:45 ⇒ `.ebm-manifest.json`
# trong vault lùi về bản trên máy chủ (cũ hơn), trong khi tệp nội dung 09:38 được chép trả từ bản sao lưu lúc 17:01 (không kèm
# manifest). Hệ quả: (1) tệp hệ còn trên đĩa mà manifest không có ⇒ «tệp lạ», hệ không bao giờ ghi đè ⇒ «Bản đồ kết nối chứng cứ»
# đứng yên ở dữ liệu 20/12, `--kiem` báo cũ mãi; (2) tệp hệ vắng mà manifest không có ⇒ bị coi là MỚI và tạo lại, trái với việc bác sĩ
# đã dời nó đi. Bản ghi bóng nằm ngoài OneDrive nên không bị lùi theo.
# ĐÍNH CHÍNH 23/12/2026: tạo lại tệp vừa xoá KHÔNG phải nguyên nhân làm OneDrive tự ngắt (nhánh `HandleRecycledFile` chỉ là tệp OneDrive
# chưa có trong CSDL). Nguyên nhân là hai tên tiếng Việt khác nhau mà macOS không xếp được thứ tự: `tools/ten_tep_onedrive.py`.
TEN_THU_MUC_BONG = ".ebm-obsidian-bong"
CHO_TACH_GIO = 6          # tệp mới có tên OneDrive nhầm với tệp khác: chờ chừng này giờ cho tệp trước lên xong rồi mới tạo
HAN_THUNG_RAC_NGAY = 30   # Thùng rác OneDrive cá nhân tự xoá mục sau 30 ngày; trong hạn đó không tạo lại đúng đường dẫn hệ vừa xoá


def duong_manifest_bong(vault: Path, home: Path | None = None) -> Path | None:
    """Tệp bản ghi bóng của `vault`, hoặc None khi không dùng bóng. Chỉ vault trong cây đồng bộ (`vault_dung_chung`) mới cần: vault
    cục bộ không bị đám mây lùi bản. `EBM_OBSIDIAN_BONG` = thư mục bóng (ép bật; test dùng thư mục tạm). Dưới pytest không có biến
    đó ⇒ None (không bao giờ ghi vào thư mục nhà thật)."""
    env = os.environ.get("EBM_OBSIDIAN_BONG")
    if env:
        thu_muc = Path(env).expanduser()
    elif os.environ.get("PYTEST_CURRENT_TEST") or not vault_dung_chung(vault):
        return None
    else:
        thu_muc = (Path(home) if home else Path.home()) / TEN_THU_MUC_BONG
    return thu_muc / ("%s.json" % hashlib.sha256(_khoa_vault(vault).encode("utf-8")).hexdigest()[:16])


def _khoa_vault(vault: Path) -> str:
    try:
        return str(Path(vault).expanduser().resolve())
    except (OSError, RuntimeError):
        return str(vault)


def doc_manifest_bong(vault: Path) -> dict:
    """Bản ghi bóng đọc được và ĐÚNG vault này; thiếu/hỏng/sai khuôn/khác vault ⇒ {} (không dùng)."""
    p = duong_manifest_bong(vault)
    if p is None:
        return {}
    try:
        m = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(m, dict) or not isinstance(m.get("tep"), dict) or m.get("vault") != _khoa_vault(vault):
        return {}
    return m


def ghi_manifest_bong(vault: Path, manifest: dict) -> bool:
    """Chép phần cần để nhận diện tệp hệ (`tao_luc`, `tep`, `da_xoa`) ra bản ghi bóng. Chỉ ghi khi nội dung đổi; lỗi ghi ⇒ False,
    không ném (bóng là lưới đỡ, không được làm hỏng lượt sinh)."""
    p = duong_manifest_bong(vault)
    if p is None or not isinstance(manifest.get("tep"), dict) or not manifest["tep"]:
        return False
    ban = {"vault": _khoa_vault(vault), "tao_luc": manifest.get("tao_luc"), "tep": manifest["tep"]}
    if manifest.get("da_xoa"):
        ban["da_xoa"] = manifest["da_xoa"]
    if doc_manifest_bong(vault) == ban:
        return False
    try:
        ghi_nguyen_tu(p, json.dumps(ban, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    except OSError:
        return False
    return True


def _thoi_diem(x) -> dt.datetime | None:
    try:
        return dt.datetime.fromisoformat(str(x))
    except (TypeError, ValueError):
        return None


def hop_nhat_bong(mf: dict, bong: dict) -> tuple[dict, int]:
    """Gộp bản ghi bóng vào manifest đọc từ vault KHI bóng MỚI HƠN (manifest trong vault đã bị đám mây lùi bản). Trả (manifest gộp, số
    khoá tệp thêm từ bóng). Băm của bóng thắng; băm cũ của vault giữ ở `_bang_khac` — tệp trên đĩa khớp bất kỳ bản ghi nào của hệ
    vẫn là tệp hệ chưa sửa. Không gộp khi: vault CHƯA có manifest (bác sĩ dọn vault để sinh lại từ đầu), bóng cũ hơn hoặc bằng (máy
    khác ghi sau, hoặc bình thường), thời điểm không đọc được."""
    if not mf.get("tep") or not bong.get("tep"):
        return mf, 0
    t_mf, t_bong = _thoi_diem(mf.get("tao_luc")), _thoi_diem(bong.get("tao_luc"))
    if t_mf is None or t_bong is None or t_bong <= t_mf:
        return mf, 0
    tep = dict(mf["tep"])
    khac = {k: list(v) for k, v in (mf.get("_bang_khac") or {}).items()}
    them = 0
    for rel, h in bong["tep"].items():
        if not isinstance(rel, str) or not isinstance(h, str):
            continue
        if rel not in tep:
            them += 1
        elif tep[rel] != h:
            khac.setdefault(rel, []).append(tep[rel])
        tep[rel] = h
    moi = dict(mf)
    moi["tep"] = tep
    moi["_bang_khac"] = khac
    da_xoa = dict(bong.get("da_xoa") or {})
    da_xoa.update(mf.get("da_xoa") or {})
    if da_xoa:
        moi["da_xoa"] = da_xoa
    return moi, them


def doc_ban_ghi_ngoai(duong: str | Path) -> dict | None:
    """Manifest của hệ ở chỗ khác (bản sao lưu vault). Đọc được và có `tep` là đối tượng ⇒ dict; còn lại ⇒ None."""
    try:
        m = json.loads(Path(duong).expanduser().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return m if isinstance(m, dict) and isinstance(m.get("tep"), dict) else None


def nhan_theo_ban_ghi(vault: Path, mf: dict, ban_ghi: dict) -> tuple[dict, list[str]]:
    """Nhận lại tệp LẠ khi nó khớp ĐÚNG TỪNG BYTE (băm) với bản ghi của hệ ở `ban_ghi` cho cùng đường dẫn — tức chính hệ đã ghi đúng
    tệp đó. Chỉ thêm khoá cho tệp ĐANG có trên đĩa; khoá của `ban_ghi` mà tệp vắng KHÔNG thêm (không biến bản sao lưu cũ thành danh
    sách «vắng»). Ghi chú của bác sĩ trùng tên không bao giờ khớp băm tệp hệ ⇒ không bao giờ bị nhận."""
    tep = dict(mf.get("tep") or {})
    nhan: list[str] = []
    for rel, h in sorted((ban_ghi.get("tep") or {}).items()):
        if rel in tep or not isinstance(rel, str) or not isinstance(h, str):
            continue
        try:
            b = _trong_vault(vault, rel).read_bytes()
        except (OSError, ValueError):
            continue
        if sha16(b) == h:
            tep[rel] = h
            nhan.append(rel)
    if not nhan:
        return mf, []
    moi = dict(mf)
    moi["tep"] = tep
    return moi, nhan


def _doc_da_xoa(raw, hom_nay: dt.date) -> dict:
    """`da_xoa` của manifest ⇒ chỉ mục CÒN HẠN (dưới HAN_THUNG_RAC_NGAY ngày), khuôn {rel: {"ngay": ISO, "bam": sha16}}."""
    ra: dict = {}
    for rel, v in (raw or {}).items() if isinstance(raw, dict) else ():
        if not isinstance(rel, str) or not isinstance(v, dict):
            continue
        try:
            ngay = dt.date.fromisoformat(str(v.get("ngay")))
        except ValueError:
            continue
        if 0 <= (hom_nay - ngay).days < HAN_THUNG_RAC_NGAY:
            ra[rel] = {"ngay": ngay.isoformat(), "bam": str(v.get("bam") or "")}
    return ra


def ghi_nguyen_tu(duong: Path, noi_dung: str) -> None:
    duong.parent.mkdir(parents=True, exist_ok=True)
    tam = duong.with_name("." + duong.name + ".tmp")
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        f.write(noi_dung)
    os.replace(tam, duong)


def _trong_vault(vault: Path, rel: str) -> Path:
    """Đường dẫn tuyệt đối của `rel`, ném lỗi nếu thoát khỏi vault (chống `..` / tuyệt đối trong tên)."""
    d = (vault / rel).resolve()
    goc = vault.resolve()
    if goc not in d.parents:
        raise ValueError("đường dẫn thoát khỏi vault: " + rel)
    return d


def ten_ban_luu(rel: str, dau_thoi_gian: str) -> str:
    """Tên bản lưu KHÔNG DẤU: cả loạt bản lưu là tệp mới cùng một thư mục, giữ tên tiếng Việt thì OneDrive trên Mac nhầm hai tên là một
    rồi ngừng đồng bộ (`ten_tep_onedrive.py`; ca thật 23/12/2026). Sáu ký tự băm giữ hai đường dẫn chỉ khác dấu khỏi đè nhau."""
    s = unicodedata.normalize("NFD", rel.replace("/", "__").replace("đ", "d").replace("Đ", "D"))
    s = re.sub(r"\s+", " ", re.sub(r"[^ -~]", "", s)).strip()
    return "%s.%s.%s.bak" % (s[:120], sha16(rel)[:6], dau_thoi_gian)


def thu_muc_ban_luu(vault: Path, thu_tu: int, dau_thoi_gian: str) -> Path:
    """Nơi cất bản lưu thứ `thu_tu` của lượt. Quá TRAN_BAN_SUA_TAY ⇒ cạnh bản ghi bóng, ngoài OneDrive (vault không dùng bóng thì vẫn để
    trong vault): hàng trăm tệp cùng «bị sửa» là hai lượt ghi chen nhau hoặc đám mây lùi bản, đổ hết vào OneDrive chỉ làm nó nghẽn."""
    bong = duong_manifest_bong(vault)
    if thu_tu <= TRAN_BAN_SUA_TAY or bong is None:
        return vault / THU_MUC_BAN_SUA_TAY
    return bong.parent / "ban-sua-tay" / dau_thoi_gian


def sao_luu_sua_tay(vault: Path, rel: str, dau_thoi_gian: str, thu_tu: int = 1) -> None:
    nguon = _trong_vault(vault, rel)
    dich = thu_muc_ban_luu(vault, thu_tu, dau_thoi_gian) / ten_ban_luu(rel, dau_thoi_gian)
    dich.parent.mkdir(parents=True, exist_ok=True)
    dich.write_bytes(nguon.read_bytes())


def don_thu_muc_rong(vault: Path, da_xoa: list[Path]) -> int:
    """Xoá thư mục cha của CHÍNH các tệp lượt này vừa xoá khi nó đã RỖNG HẲN, đi ngược lên tới (không gồm) gốc vault. Trả số thư mục
    đã xoá. `os.rmdir` tự từ chối thư mục còn bất kỳ tệp nào (kể cả tệp ẩn, ghi chú của bác sĩ) ⇒ không bao giờ xoá nội dung.

    Vì sao (20/12/2026): bộ sinh trước đây chỉ xoá tệp, để lại thư mục rỗng."""
    goc = vault.resolve()
    so = 0
    for cha in sorted({d.parent for d in da_xoa}, key=lambda x: len(x.parts), reverse=True):
        c = cha
        while True:
            try:
                rc = c.resolve()
            except OSError:
                break
            if rc == goc or goc not in rc.parents:
                break
            try:
                c.rmdir()
            except OSError:
                break                                    # còn tệp/thư mục con hoặc không xoá được ⇒ dừng nhánh này
            so += 1
            c = c.parent
    return so


def nhom_theo_thu_muc(ds: list, toi_da: int = 4) -> str:
    """«01 Chỉ mục/Sơ đồ lập luận (176) · 03 Chủ đề (2)» — gom danh sách đường dẫn tương đối theo thư mục cha, đông nhất trước."""
    dem: dict = {}
    for rel in ds:
        cha = rel.rsplit("/", 1)[0] if "/" in rel else "(gốc vault)"
        dem[cha] = dem.get(cha, 0) + 1
    cap = sorted(dem.items(), key=lambda x: (-x[1], x[0]))
    chu = " · ".join("%s (%d)" % c for c in cap[:toi_da])
    return chu + (" · … và %d thư mục nữa" % (len(cap) - toi_da) if len(cap) > toi_da else "")


def tep_he_dang_co(vault: Path, mf: dict) -> frozenset:
    """Đường dẫn tương đối các tệp hệ đã ghi (manifest) mà CÒN trên đĩa. Tệp bị dời đi không tính: hộp thoại của OneDrive bảo người dùng
    «rename or move one of the files», nên tệp đã dời phải được sinh lại bằng tên khác, không phải tên cũ."""
    return frozenset(r for r in (mf.get("tep") or {}) if (vault / r).exists())


def xep_cho_tach(vault: Path, se_tao: list, cho_cu: dict, bay_gio: dt.datetime) -> dict:
    """{đường dẫn: giờ bắt đầu chờ (ISO)} — các tệp CHƯA được tạo ở lượt này vì OneDrive trên Mac nhầm tên của nó với một tệp khác cùng thư
    mục (23/12/2026). Hai tệp như vậy cùng được thêm trong một mẻ làm OneDrive tự ngắt ⇒ mỗi lượt chỉ tạo một; tệp kia chờ
    `CHO_TACH_GIO` giờ cho tệp trước lên xong. Tên trang và thẻ đã tách từ khâu đặt tên; đây là lưới đỡ cho mọi tên khác."""
    theo_thu_muc: dict = {}
    for rel in se_tao:
        cha, _, ten = rel.rpartition("/")
        theo_thu_muc.setdefault(cha, []).append(ten)
    ra: dict = {}
    for cha, moi in sorted(theo_thu_muc.items()):
        try:
            dang_co = [p.name for p in (vault / cha).iterdir()]
        except OSError:
            dang_co = []
        nham: dict = {}
        for a, b, _ in TTO.cap_de_nham(moi + dang_co):
            nham.setdefault(a, set()).add(b)
            nham.setdefault(b, set()).add(a)
        co, tao = {unicodedata.normalize("NFC", t) for t in dang_co}, set()
        for ten in sorted(moi):
            doi_thu = nham.get(unicodedata.normalize("NFC", ten), set())
            if not doi_thu:
                continue
            rel = (cha + "/" if cha else "") + ten
            tu = _doc_gio(cho_cu.get(rel)) or bay_gio
            if doi_thu & tao or (doi_thu & co and bay_gio - tu < dt.timedelta(hours=CHO_TACH_GIO)):
                ra[rel] = tu.replace(microsecond=0).isoformat()
            else:
                tao.add(unicodedata.normalize("NFC", ten))
    return ra


def _doc_gio(s) -> dt.datetime | None:
    try:
        return dt.datetime.fromisoformat(s).replace(tzinfo=None)
    except (TypeError, ValueError):
        return None


def ban_onedrive_doi_ten(vault: Path, rel: str, la_ban_he, da_dung: set[str]) -> str:
    """Tệp hệ VẮNG trên đĩa: trả đường dẫn bản «<tên tệp> (2026-12-25 16:16:33 +0000)» nằm ngay cạnh nếu nội dung của nó đúng là bản hệ
    ghi lần cuối (`la_ban_he(băm)`); không có ⇒ "". Đó là bằng chứng OneDrive đổi tên tệp vừa ghi, không phải bác sĩ dời hay xoá.

    Ca thật 25/12/2026 23:16: hai trang vấn đề (sốt xuất huyết Dengue, sỏi thận–niệu quản) biến mất khỏi vault theo cách này; đuôi tệp không
    còn là `.md` nên Obsidian cũng không hiện. Mỗi bản đổi tên chỉ dùng làm bằng chứng MỘT lần (`da_dung`): bác sĩ xoá trang sau khi nó
    được tạo lại thì hệ tôn trọng. Chỉ ĐỌC bản đổi tên, không xoá, không đổi tên nó."""
    if MC is None:
        return ""
    cha, ten = _trong_vault(vault, rel).parent, unicodedata.normalize("NFC", Path(rel).name)
    try:
        ds = sorted(os.listdir(cha))
    except OSError:
        return ""
    for t in ds:
        if not any(g == ten and kieu == "thoi_diem" for g, kieu in MC._goc_cua(unicodedata.normalize("NFC", t), [])):
            continue
        rel_t = unicodedata.normalize("NFC", (Path(rel).parent / t).as_posix())
        try:
            if rel_t not in da_dung and la_ban_he(sha16((cha / t).read_bytes())):
                return rel_t
        except OSError:
            continue
    return ""


def ghi_ban_sao(vault: Path, ban_moi: dict[str, str], manifest_cu: dict, ap_dung: bool, cho_phep_giam: bool,
                dau_thoi_gian: str, tao_lai_vang: bool = False, hom_nay: dt.date | None = None,
                bay_gio: dt.datetime | None = None, tranh_nham_ten: bool | None = None) -> dict:
    """Ghi/cập nhật/xoá theo manifest. Trả thống kê. KHÔNG bao giờ đụng tệp không thuộc manifest.

    Tệp VẮNG (21/12/2026): có trong manifest (hệ đã ghi) mà nay không còn trên đĩa ⇒ bác sĩ hoặc OneDrive đã dời/xoá. KHÔNG tạo lại
    (trừ khi `tao_lai_vang`), giữ băm cũ trong manifest để hệ vẫn nhận là tệp của mình khi nó được đặt lại. Ca thật: bác sĩ dời
    «01 Chỉ mục/Sơ đồ lập luận» ra iCloud, lượt nền tạo lại cả 176 tệp trái ý bác sĩ (`audit/nhat-ky/2026-12-21-onedrive-tep-tai-che-so-do-lap-luan.md`,
    phần nguyên nhân OneDrive đính chính ở `2026-12-23-onedrive-so-ten-tieng-viet-nham.md`). NGOẠI LỆ có bằng chứng (25/12/2026): chính
    OneDrive đổi tên tệp vừa ghi (`ban_onedrive_doi_ten`) ⇒ tạo lại, ghi ở `doi_ten`.

    Băm KHÁC đã biết (`_bang_khac`, từ bản ghi bóng): tệp trên đĩa khớp MỘT bản ghi bất kỳ của hệ ⇒ vẫn là tệp hệ chưa sửa (không
    sao lưu `.bak` vô ích sau khi OneDrive lùi manifest). Tệp hệ VỪA XOÁ (`da_xoa`, 21/12/2026): lượt ghi thật xoá tệp mồ côi nào thì
    ghi ngày + băm; trong HAN_THUNG_RAC_NGAY ngày mà bộ sinh cần lại đúng đường dẫn đó ⇒ CHƯA tạo lại (`cho_thung_rac`), trừ khi
    `tao_lai_vang`; quá hạn ⇒ tạo như tệp mới; OneDrive khôi phục đúng bản đã xoá (khớp băm) ⇒ nhận là tệp hệ.

    `tranh_nham_ten` (23/12/2026; None ⇒ bật khi vault nằm trong cây đồng bộ): tệp mới có tên OneDrive trên Mac nhầm với một tệp cùng thư
    mục thì chờ lượt sau (`xep_cho_tach`, ghi ở `cho_tach`)."""
    bay_gio = (bay_gio or dt.datetime.now()).replace(tzinfo=None)
    hom_nay = hom_nay or bay_gio.date()
    tep_cu: dict = dict(manifest_cu.get("tep") or {})
    khac: dict = manifest_cu.get("_bang_khac") or {}
    da_xoa_cu = _doc_da_xoa(manifest_cu.get("da_xoa"), hom_nay)
    kq = {"moi": 0, "doi": 0, "giu": 0, "sua_tay_da_luu": 0, "tep_la_bo_qua": [], "xoa": 0, "xoa_bi_chan": 0, "xoa_thu_muc": 0,
          "loi": [], "vang": [], "tao_lai": [], "cho_thung_rac": [], "da_xoa": {}, "cho_tach": {}, "doi_ten": {}}
    da_dung = {str(x) for x in manifest_cu.get("doi_ten_da_dung") or []}
    tep_moi: dict = {}
    if vault_dung_chung(vault) if tranh_nham_ten is None else tranh_nham_ten:
        se_tao = [r for r in ban_moi if (tao_lai_vang or (r not in tep_cu and r not in da_xoa_cu)) and not _trong_vault(vault, r).exists()]
        kq["cho_tach"] = xep_cho_tach(vault, se_tao, manifest_cu.get("cho_tach") or {}, bay_gio) if se_tao else {}

    def cua_he(rel: str, bam: str) -> bool:
        return bam == tep_cu.get(rel) or bam in (khac.get(rel) or ())

    for rel, van in sorted(ban_moi.items()):
        d = _trong_vault(vault, rel)
        h = sha16(van)
        if d.exists():
            try:
                tren_dia = sha16(d.read_bytes())
            except OSError as e:
                kq["loi"].append("%s: %s" % (rel, e))
                continue
            if tren_dia == h:
                kq["giu"] += 1
                tep_moi[rel] = h
                continue
            if rel not in tep_cu:
                if not (rel in da_xoa_cu and tren_dia == da_xoa_cu[rel]["bam"]):
                    kq["tep_la_bo_qua"].append(rel)      # tệp lạ trùng tên: KHÔNG đụng
                    continue
                # chính bản hệ vừa xoá được OneDrive/bác sĩ đặt lại nguyên vẹn ⇒ tệp hệ, ghi đè tại chỗ (không xoá–tạo)
            elif not cua_he(rel, tren_dia):
                kq["sua_tay_da_luu"] += 1                # bác sĩ đã sửa tay: lưu bản sửa trước khi ghi đè
                if ap_dung:
                    sao_luu_sua_tay(vault, rel, dau_thoi_gian, kq["sua_tay_da_luu"])
            kq["doi"] += 1
        elif rel in tep_cu and rel not in kq["cho_tach"] and (
                ban_dt := ban_onedrive_doi_ten(vault, rel, lambda b, r=rel: cua_he(r, b), da_dung)):
            kq["doi_ten"][rel] = ban_dt                  # OneDrive đổi tên tệp hệ vừa ghi ⇒ tạo lại, không coi là bác sĩ xoá
            kq["moi"] += 1
        elif rel in tep_cu and not tao_lai_vang:
            kq["vang"].append(rel)                       # bác sĩ/OneDrive đã dời hoặc xoá: KHÔNG tạo lại cùng đường dẫn
            tep_moi[rel] = tep_cu[rel]
            continue
        elif rel in da_xoa_cu and not tao_lai_vang:
            kq["cho_thung_rac"].append(rel)              # hệ vừa xoá < 30 ngày: Thùng rác OneDrive còn bản cũ ⇒ chưa tạo lại
            continue
        elif rel in kq["cho_tach"]:                      # tên OneDrive nhầm với tệp cùng thư mục: chờ lượt sau
            if rel in tep_cu:
                tep_moi[rel] = tep_cu[rel]
            continue
        else:
            if rel in tep_cu or rel in da_xoa_cu:
                kq["tao_lai"].append(rel)
            kq["moi"] += 1
        tep_moi[rel] = h
        if ap_dung:
            try:
                ghi_nguyen_tu(d, van)
            except OSError as e:
                kq["loi"].append("%s: %s" % (rel, e))
                tep_moi.pop(rel, None)
    mo_coi = [rel for rel in tep_cu if rel not in ban_moi]
    chu_de_cu = [r for r in tep_cu if r.startswith(THU_MUC_CHU_DE + "/")]
    chu_de_moi = [r for r in ban_moi if r.startswith(THU_MUC_CHU_DE + "/")]
    giam_manh = bool(chu_de_cu) and len(chu_de_moi) < NGUONG_GIAM * len(chu_de_cu)
    da_xoa: list[Path] = []
    for rel in sorted(mo_coi):
        if giam_manh and not cho_phep_giam:
            kq["xoa_bi_chan"] += 1
            tep_moi[rel] = tep_cu[rel]                   # giữ nguyên trong manifest, chưa xoá
            continue
        d = _trong_vault(vault, rel)
        if not d.exists():
            continue
        try:
            sua = not cua_he(rel, sha16(d.read_bytes()))
            if ap_dung:
                if sua:
                    kq["sua_tay_da_luu"] += 1
                    sao_luu_sua_tay(vault, rel, dau_thoi_gian, kq["sua_tay_da_luu"])
                d.unlink()
                da_xoa.append(d)
                kq["da_xoa"][rel] = {"ngay": hom_nay.isoformat(), "bam": tep_cu[rel]}
            kq["xoa"] += 1
        except OSError as e:
            kq["loi"].append("%s: %s" % (rel, e))
            tep_moi[rel] = tep_cu[rel]
    kq["xoa_thu_muc"] = don_thu_muc_rong(vault, da_xoa)     # `da_xoa` chỉ có tệp khi `ap_dung` (chạy thử không xoá gì)
    for rel, v in da_xoa_cu.items():                         # mang tiếp mục còn hạn; đã có lại trong manifest ⇒ bỏ
        if rel not in tep_moi and rel not in kq["da_xoa"]:
            kq["da_xoa"][rel] = v
    kq["tep_moi"] = tep_moi
    kq["doi_ten_da_dung"] = sorted(x for x in da_dung | set(kq["doi_ten"].values()) if _trong_vault(vault, x).exists())
    kq["giam_manh_bi_chan"] = giam_manh and not cho_phep_giam
    return kq


CAU_HINH_DO_THI = {
    "collapse-filter": True, "search": "-tag:#ebm/ban-cu", "showTags": False, "showAttachments": False, "hideUnresolved": False,
    "showOrphans": True, "collapse-color-groups": False,
    "colorGroups": [
        {"query": "tag:#ebm/da-rut", "color": {"a": 1, "rgb": 4210752}},
        {"query": "tag:#ebm/lech", "color": {"a": 1, "rgb": 14042437}},
        {"query": "tag:#ebm/chu-de", "color": {"a": 1, "rgb": 4886745}},
        {"query": "tag:#ebm/bang-chung", "color": {"a": 1, "rgb": 4170858}},
        {"query": "tag:#ebm/de-tai", "color": {"a": 1, "rgb": 11032055}},
    ],
    "collapse-display": True, "showArrow": False, "textFadeMultiplier": 0, "nodeSizeMultiplier": 1,
    "lineSizeMultiplier": 1, "collapse-forces": True, "centerStrength": 0.52, "repelStrength": 10, "linkStrength": 1,
    "linkDistance": 250, "scale": 1, "close": False,
}

# Canvas khởi đầu cho BẠN vẽ tay (JSON Canvas 1.0 — lõi Obsidian, không plugin). Đặt trong `Ghi chú của tôi/` nên hệ không bao giờ ghi lại.
CANVAS_KHOI_DAU = {
    "nodes": [
        {"id": "huong-dan", "type": "text", "x": -300, "y": -160, "width": 420, "height": 270,
         "text": ("# Bản đồ của tôi\n\nCanvas của BẠN — hệ không bao giờ ghi vào đây.\n\n"
                  "1. Viết câu hỏi lâm sàng vào thẻ bên phải.\n"
                  "2. Kéo ghi chú «Chủ đề» và hồ sơ nguồn «Bằng chứng» từ danh sách tệp vào canvas.\n"
                  "3. Nối bằng mũi tên, thêm thẻ nhận định riêng.\n\n"
                  "Canvas chỉ là nơi vẽ ý, KHÔNG phải chứng cứ đã qua cổng. Cần bác sĩ kiểm chứng.")},
        {"id": "cau-hoi", "type": "text", "x": 200, "y": -100, "width": 320, "height": 140,
         "text": "**Câu hỏi lâm sàng của tôi**\n\n(viết tại đây)"},
        {"id": "tong-quan", "type": "file", "file": TEN_TRANG_DAU, "x": -300, "y": 160, "width": 360, "height": 320},
        {"id": "noi-tiep", "type": "file", "file": THU_MUC_CHI_MUC + "/Cập nhật nối tiếp.md", "x": 120, "y": 160, "width": 400, "height": 320},
    ],
    "edges": [{"id": "e1", "fromNode": "cau-hoi", "fromSide": "bottom", "toNode": "noi-tiep", "toSide": "top",
               "label": "sau cập nhật: xem thay đổi"}],
}
DOC_TOI = ("# Ghi chú của tôi\n\nThư mục này của BẠN. Hệ sinh bản sao chứng cứ KHÔNG BAO GIỜ ghi, sửa hay xoá gì ở đây.\n\n"
           "- Viết ghi chú riêng và đặt liên kết tới hồ sơ nguồn, ví dụ `[[PMID 40500141]]` — ghi chú của bạn sẽ hiện ở «Liên kết ngược» "
           "của hồ sơ đó.\n- Nội dung bạn viết ở đây KHÔNG phải chứng cứ đã qua cổng và không đi ngược vào hệ.\n"
           "- Sửa tay các ghi chú sinh tự động sẽ bị ghi đè ở lần sinh sau (bản sửa của bạn được lưu `.bak` trong `_ban-sua-tay/`).\n")


# Khung «Thuộc tính» (frontmatter) của ghi chú DO HỆ SINH — bác sĩ 06/12/2026: «Phần này không cần thiết phải hiện như vậy» (ảnh khung
# Thuộc tính của hồ sơ suy tim: ebm_sinh_tu_dong, ebm_khuon, dashboard_sha, ban_thu…). Ẩn bằng MỘT đoạn CSS của vault, CHỈ trên ghi chú
# có thuộc tính `ebm_sinh_tu_dong` (Obsidian gắn `data-property-key` cho từng dòng thuộc tính — đo bằng `obsidian eval` 06/12/2026,
# Chrome 150 hỗ trợ `:has`; chế độ Live Preview có luật CSS riêng của Obsidian thắng độ ưu tiên ⇒ cần `!important`, đo 06/12/2026).
# Ghi chú riêng của bác sĩ vẫn hiện thuộc tính; dữ liệu frontmatter GIỮ NGUYÊN (Bases, tìm kiếm, bộ ghi
# dùng tiếp) — không ghi lại tệp ghi chú nào.
TEN_DOAN_CSS_AN_THUOC_TINH = "ebm-an-thuoc-tinh"
KHOA_GHI_CHU_HE_SINH = "ebm_sinh_tu_dong"
CSS_AN_THUOC_TINH = (
    "/* Sinh bởi tools/xuat_obsidian.py — ẩn khung «Thuộc tính» của ghi chú DO HỆ SINH (có thuộc tính %s).\n"
    "   Ghi chú của bác sĩ không bị ảnh hưởng. Muốn hiện lại: Cài đặt → Giao diện → Đoạn CSS → tắt «%s». */\n"
    ".metadata-container:has(.metadata-property[data-property-key=\"%s\"]) { display: none !important; }\n"
    # Tên tệp hiện thành tiêu đề (inline title) lặp ngay tiêu đề «#» của ghi chú hệ sinh, và với hồ sơ nguồn là một mã số (22/12/2026)
    "/* Ẩn luôn tên tệp in lặp phía trên tiêu đề của các ghi chú đó. */\n"
    ".view-content:has(.metadata-property[data-property-key=\"%s\"]) .inline-title { display: none !important; }\n"
    # Mã neo khối («^vd-1», «^item-02») là đích của hàng nghìn liên kết nên phải giữ trong tệp; chế độ đọc tự ẩn, chế độ soạn in ra cuối dòng
    # (bác sĩ 25/12/2026, ảnh trang chuyên khoa: «Lỗi định dạng»; đo cùng ngày: 29.124 neo «^item-…», 265 neo «^vd-…»).
    "/* Ẩn mã neo của liên kết (^vd-1, ^item-02) ở cuối dòng trong chế độ soạn; liên kết vẫn chạy. */\n"
    ".view-content:has(.metadata-property[data-property-key=\"%s\"]) .cm-blockid { display: none !important; }\n"
    % (KHOA_GHI_CHU_HE_SINH, TEN_DOAN_CSS_AN_THUOC_TINH, KHOA_GHI_CHU_HE_SINH, KHOA_GHI_CHU_HE_SINH, KHOA_GHI_CHU_HE_SINH)) + (TK.CSS if TK is not None else "")


# Phông chữ — bác sĩ 23/12/2026: «Font chữ bị lỗi,định dạng là font Times New Roman cho tất cả». Đo phông THẬT đã vẽ trên Obsidian 1.x
# (`CSS.getPlatformFontsForNode`, 23/12/2026): chọn Times New Roman trong Cài đặt → Giao diện vẫn còn hai chỗ lọt. (1) ĐỒ THỊ viết cứng
# `ui-sans-serif, -apple-system…` trong mã Obsidian, không đọc cài đặt nào ⇒ khai một phông TÊN `ui-sans-serif` trỏ về Times New Roman
# (Chrome coi đó là tên phông thường, không phải từ khoá). (2) Ký hiệu Times New Roman KHÔNG có hình chữ (⇒ ₂ ⊕ ∅ ①…) bị vẽ bằng
# phông hệ thống không chân ⇒ mượn STIX Two Math (macOS) / Cambria Math (Windows), phông có chân cùng dáng; `unicode-range` chỉ kể đúng
# các khối đó, KHÔNG gồm biểu tượng màu. Máy/vault chưa chọn phông trong Cài đặt cũng ra Times New Roman (biến `…-theme`).
TEN_DOAN_CSS_PHONG = "ebm-phong-chu"
PHONG_CHU = "Times New Roman"
KHOA_PHONG_CAI_DAT = ("interfaceFontFamily", "textFontFamily", "monospaceFontFamily")
PHONG_KY_HIEU = "EBM ky hieu"
DAI_KY_HIEU = "U+2010-2011, U+2070-209F, U+2190-21FF, U+2200-22FF, U+2460-24FF, U+25EF, U+25FB, U+2605-2606, U+2691, U+2713, U+27F0-27FF"
_KIEU_PHONG = (("100 500", "normal", "Times New Roman", "TimesNewRomanPSMT"),
               ("600 900", "normal", "Times New Roman Bold", "TimesNewRomanPS-BoldMT"),
               ("100 500", "italic", "Times New Roman Italic", "TimesNewRomanPS-ItalicMT"),
               ("600 900", "italic", "Times New Roman Bold Italic", "TimesNewRomanPS-BoldItalicMT"))
CSS_PHONG = (
    "/* Sinh bởi tools/xuat_obsidian.py — MỌI chữ trong vault là Times New Roman (bác sĩ 23/12/2026), kể cả đồ thị và ký hiệu.\n"
    "   Muốn đổi phông: Cài đặt → Giao diện → chọn phông khác; tắt hẳn: Đoạn CSS → tắt «%s». */\n" % TEN_DOAN_CSS_PHONG
    + "".join('@font-face { font-family: "%s"; font-weight: %s; font-style: %s; src: local("%s"), local("%s"); }\n' % (ten, dam, kieu, a, b)
              for ten in ("ui-sans-serif", "ui-monospace") for dam, kieu, a, b in _KIEU_PHONG)
    + '@font-face { font-family: "%s"; src: local("STIX Two Math"), local("STIXTwoMath-Regular"), local("STIXTwoMath"), local("Cambria Math"); '
      "ascent-override: 90%%; descent-override: 22%%; line-gap-override: 0%%; unicode-range: %s; }\n" % (PHONG_KY_HIEU, DAI_KY_HIEU)
    + "body {\n" + "".join('  --font-%s-theme: "%s", "%s";\n' % (v, PHONG_CHU, PHONG_KY_HIEU) for v in ("interface", "text", "monospace")) + "}\n"
    + TBC.CSS_SO_MU)                                # Times New Roman của macOS thiếu ⁰⁴–⁹⁻⁺: «10⁹», «10⁻³» từng lệch cỡ giữa các chữ số


def _dam_bao_doan_css(vault: Path, ten: str, noi_dung: str, mac_dinh: dict | None = None) -> list[str]:
    """Bảo đảm MỘT đoạn CSS của hệ có mặt; trả danh sách thay đổi (rỗng = không chạm tệp nào). Đoạn CSS là tệp CỦA HỆ ⇒ lệch thì ghi lại.
    Chỉ BẬT đoạn CSS (thêm vào `enabledCssSnippets` của `appearance.json`, giữ mọi khoá khác) và đặt các khoá `mac_dinh` còn TRỐNG ở lần
    ĐẦU tạo tệp: bác sĩ tắt đoạn CSS hay chọn giá trị khác trong Cài đặt thì các lượt sau KHÔNG đổi lại. `appearance.json` hỏng/không phải
    đối tượng ⇒ không sửa (trả dòng ⚪ để bật tay)."""
    doi: list[str] = []
    rel_css = ".obsidian/snippets/%s.css" % ten
    css = vault / rel_css
    try:
        cu = css.read_text(encoding="utf-8")
    except OSError:
        cu = None
    if cu != noi_dung:
        ghi_nguyen_tu(css, noi_dung)
        doi.append(rel_css)
    if cu is not None:
        return doi
    ap = vault / ".obsidian" / "appearance.json"
    try:
        cau_hinh = json.loads(ap.read_text(encoding="utf-8")) if ap.exists() else {}
    except (OSError, ValueError):
        cau_hinh = None
    ds = cau_hinh.get("enabledCssSnippets", []) if isinstance(cau_hinh, dict) else None
    if not isinstance(ds, list):
        return doi + ["⚪ .obsidian/appearance.json không đọc được — không sửa; bật tay: Cài đặt → Giao diện → Đoạn CSS → «%s»" % ten]
    moi = {**cau_hinh, **{k: v for k, v in (mac_dinh or {}).items() if not cau_hinh.get(k)}}
    if ten not in ds:
        moi["enabledCssSnippets"] = list(ds) + [ten]
    if moi != cau_hinh:
        ghi_nguyen_tu(ap, json.dumps(moi, ensure_ascii=False, indent=2) + "\n")
        doi.append(".obsidian/appearance.json (bật đoạn CSS «%s»)" % ten)
    return doi


def dam_bao_an_thuoc_tinh(vault: Path) -> list[str]:
    """Đoạn CSS ẩn khung «Thuộc tính» của ghi chú do hệ sinh (luật bật/tắt: `_dam_bao_doan_css`)."""
    return _dam_bao_doan_css(vault, TEN_DOAN_CSS_AN_THUOC_TINH, CSS_AN_THUOC_TINH)


def dam_bao_phong_chu(vault: Path) -> list[str]:
    """Mọi chữ của vault là Times New Roman: đoạn CSS phông + ba ô phông trong Cài đặt nếu còn trống (luật bật/tắt: `_dam_bao_doan_css`)."""
    return _dam_bao_doan_css(vault, TEN_DOAN_CSS_PHONG, CSS_PHONG, dict.fromkeys(KHOA_PHONG_CAI_DAT, PHONG_CHU))


def slug_ban_cu(cac_chu_de: list[ChuDe], pb: dict) -> list[str]:
    """Mã các bản KHÔNG còn hiện hành trong số dashboard được xuất."""
    return sorted(cd.slug for cd in cac_chu_de if cd.slug in pb and (pb[cd.slug].ban_hien_hanh or cd.slug) != cd.slug)


def dam_bao_loai_tru(vault: Path, bo_loc: str, da_tung_them: bool) -> tuple[list[str], bool]:
    """Đưa ghi chú bản cũ vào danh sách loại trừ của Obsidian (`userIgnoreFilters`): xuống cuối «Mở nhanh», không hiện khi tìm toàn vault;
    không đụng tệp ghi chú nào. Trả (danh sách thay đổi, đã từng thêm chưa — ghi vào manifest để tôn trọng việc bác sĩ gỡ). `app.json` hỏng ⇒
    dòng ⚪, không sửa."""
    ap = vault / ".obsidian" / "app.json"
    try:
        moi, co = TI.cap_nhat_loai_tru(json.loads(ap.read_text(encoding="utf-8")) if ap.exists() else {}, THU_MUC_CHU_DE, bo_loc, da_tung_them)
    except (OSError, ValueError) as e:
        return ["⚪ .obsidian/app.json không đọc được (%s) — không sửa; bản cũ chưa được đưa xuống cuối" % type(e).__name__], da_tung_them
    if moi is None:
        return [], da_tung_them or co
    ghi_nguyen_tu(ap, json.dumps(moi, ensure_ascii=False, indent=2) + "\n")
    return [".obsidian/app.json (ghi chú bản cũ xuống cuối «Mở nhanh»)"], da_tung_them or co


def dam_bao_thu_muc_mau(vault: Path) -> list[str]:
    """Chỉ cho plugin lõi «Mẫu» nơi để mẫu — CHỈ khi bác sĩ chưa có cấu hình nào của plugin đó."""
    p = vault / ".obsidian" / "templates.json"
    if TI is None or p.exists():
        return []
    ghi_nguyen_tu(p, json.dumps({"folder": TI.THU_MUC_MAU}, ensure_ascii=False, indent=2) + "\n")
    return [".obsidian/templates.json (thư mục mẫu «%s»)" % TI.THU_MUC_MAU]


def khoi_tao(vault: Path) -> list[str]:
    """Tạo vault nếu chưa có: thư mục + `Ghi chú của tôi/Đọc tôi.md` + cấu hình đồ thị + đoạn CSS ẩn thuộc tính của ghi chú do hệ
    sinh. KHÔNG ghi đè tệp đã có (trừ đoạn CSS của hệ)."""
    da_tao: list[str] = []
    vault.mkdir(parents=True, exist_ok=True)
    dich = vault / THU_MUC_CUA_TOI / "Đọc tôi.md"
    if not dich.exists():
        ghi_nguyen_tu(dich, DOC_TOI)
        da_tao.append("%s/Đọc tôi.md" % THU_MUC_CUA_TOI)
    cv = vault / THU_MUC_CUA_TOI / "Bản đồ của tôi.canvas"
    if not cv.exists():
        ghi_nguyen_tu(cv, json.dumps(CANVAS_KHOI_DAU, ensure_ascii=False, indent=2) + "\n")
        da_tao.append("%s/Bản đồ của tôi.canvas" % THU_MUC_CUA_TOI)
    dt_ = vault / ".obsidian" / "graph.json"
    if not dt_.exists():
        ghi_nguyen_tu(dt_, json.dumps(CAU_HINH_DO_THI, ensure_ascii=False, indent=2) + "\n")
        da_tao.append(".obsidian/graph.json")
    da_tao.extend(dam_bao_an_thuoc_tinh(vault))
    da_tao.extend(dam_bao_phong_chu(vault))
    return da_tao


# ───────────────────────────── khoá nền + kiểm cũ ─────────────────────────────
def khoa_dang_chay(tep: Path | None = None, bay_gio: float | None = None) -> bool:
    tep = tep or TEP_KHOA
    try:
        return (bay_gio if bay_gio is not None else time.time()) - tep.stat().st_mtime < HAN_KHOA_GIAY
    except OSError:
        return False


def lay_khoa(tep: Path | None = None) -> bool:
    """Khoá nguyên tử, NGOÀI cây OneDrive (cùng chỗ các khoá nền khác). False nếu lượt khác đang giữ còn hiệu lực."""
    tep = tep or TEP_KHOA
    tep.parent.mkdir(parents=True, exist_ok=True)
    if tep.exists() and not khoa_dang_chay(tep):
        try:
            tep.unlink()
        except OSError:
            pass
    try:
        fd = os.open(str(tep), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(DAU_KHOA)
    return True


def con_giu_khoa(tep: Path | None = None) -> bool:
    try:
        return (tep or TEP_KHOA).read_text(encoding="utf-8") == DAU_KHOA
    except (OSError, ValueError):
        return False


def nhan_khoa(tep: Path | None = None) -> None:
    """Lượt nền nhận khoá do cha tạo: ghi dấu của chính nó để biết khi khoá đã sang tay lượt khác."""
    tep = tep or TEP_KHOA
    try:
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(DAU_KHOA, encoding="utf-8")
    except OSError:
        pass


def nha_khoa(tep: Path | None = None) -> None:
    """Chỉ gỡ khoá mang dấu của chính lượt này. Gỡ khoá của lượt khác là mở cửa cho lượt thứ ba chen vào."""
    tep = tep or TEP_KHOA
    if not con_giu_khoa(tep):
        return
    try:
        tep.unlink()
    except OSError:
        pass


@contextlib.contextmanager
def giu_nhip_khoa():
    """Chạm khoá mỗi NHIP_KHOA_GIAY khi còn giữ nó. Ca thật 23/12/2026: máy nặng, một lượt chạy 2 giờ; khoá tính theo tuổi hết hạn sau
    20 phút nên lượt khác chen vào, mỗi bên coi tệp bên kia ghi là «bác sĩ sửa tay» và đẻ 1.447 bản lưu."""
    dung = threading.Event()

    def nhip() -> None:
        while not dung.wait(NHIP_KHOA_GIAY):
            if con_giu_khoa():
                with contextlib.suppress(OSError):
                    os.utime(TEP_KHOA)

    threading.Thread(target=nhip, daemon=True).start()
    try:
        yield
    finally:
        dung.set()


def vi_sao_khong_duoc_ghi(vault: Path, moc: dict) -> str:
    """Hỏi lại NGAY TRƯỚC khi ghi: máy ngủ hay treo giữa chừng thì nhịp cũng ngừng, nên giữ được khoá lúc đầu chưa đủ. Rỗng ⇒ được ghi."""
    if not con_giu_khoa():
        return "khoá đã sang tay một lượt khác trong lúc lượt này tính"
    if doc_manifest(vault) != moc:
        return "bản ghi của vault đã đổi trong lúc lượt này tính"
    return ""


def phong_nen(vault: Path, goc: Path, spawner=None, tep_khoa: Path | None = None) -> bool:
    """Phóng `--ap-dung` ở NỀN (tách khỏi hook, hook chỉ có 60 giây). Trả True nếu đã phóng."""
    tep_khoa = tep_khoa or TEP_KHOA
    try:
        if not lay_khoa(tep_khoa):             # tạo nguyên tử: hai hook mở cùng lúc thì chỉ một bên phóng
            return False
    except OSError:
        return False
    lenh = [sys.executable, str(Path(__file__).resolve()), "--ap-dung", "--im", "--trong-nen", "--vault", str(vault), "--goc-du-lieu", str(goc)]
    if spawner is not None:
        spawner(lenh)
        return True
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL, "cwd": str(REPO)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x08000000 | 0x00004000   # DETACHED | NO_WINDOW | BELOW_NORMAL_PRIORITY
    else:
        kw["start_new_session"] = True
        kw["preexec_fn"] = lambda: os.nice(10)                         # lượt nền nhường CPU cho việc của bác sĩ
    try:
        subprocess.Popen(lenh, **kw)
    except OSError:
        nha_khoa(tep_khoa)
        return False
    return True


def doc_anh_doi_chieu(goc: Path) -> dict | None:
    """Ảnh chụp đối chiếu ba nơi CỦA cây dữ liệu `goc` (`<goc>/state/doi-chieu-ba-noi.json`); không có/không đọc được ⇒ None."""
    if DC is None:
        return None
    try:
        return DC.doc_anh_chup(Path(goc) / "state" / DC.TEP_ANH_CHUP.name)
    except Exception:  # noqa: BLE001
        return None


def van_tay_doi_chieu(goc: Path) -> str | None:
    return DC.van_tay_noi_dung(doc_anh_doi_chieu(goc)) if DC is not None else None


def phong_doi_chieu_neu_cu(goc: Path, phong=None, can=None) -> bool:
    """Sau một lượt GHI vault ở cây chính: ảnh chụp đối chiếu thiếu/cũ/lệch dữ liệu nguồn ⇒ phóng đo lại ở nền (đường ③; xong nó tự
    phóng làm mới vault nếu nội dung đổi). Chỉ khi `goc` là CHÍNH repo này (worktree không đo vào `state/` của mình); không chạy dưới
    pytest; nuốt mọi lỗi (KN-09). `phong`/`can` (test) thay `DC.phong_nen`/`DC.can_phong_lai`."""
    try:
        if DC is None or (phong is None and DC._dang_kiem_thu()):
            return False
        if Path(goc).resolve() != DC.REPO.resolve():
            return False
        if not (can or DC.can_phong_lai)(goc):
            return False
        return bool((phong or DC.phong_nen)())
    except Exception:  # noqa: BLE001
        return False


def _chua_co(vault: Path, mo_ta: str, rel: str) -> str:
    """Lý do «chưa có» của `da_cu`; tệp lại CÓ trên đĩa (không thuộc manifest) thì nói ra — đó là tệp LẠ, chạy lại không sửa được."""
    ly_do = "%s chưa có (%s)" % (mo_ta, rel)
    if (vault / rel).exists():
        ly_do += (" — tệp CÓ trên đĩa nhưng không thuộc manifest (tệp LẠ, hệ không ghi đè); tệp hệ mất bản ghi vì OneDrive lùi "
                  "manifest ⇒ --nhan-tu-manifest <manifest sao lưu>")
    return ly_do


def khuon_moi_hon(mf: dict) -> str:
    """Vault do bản mã MỚI HƠN dựng (cây làm việc chưa cập nhật, worktree cũ) ⇒ câu giải thích; không ⇒ "". Mã cũ ghi đè thì xoá các trang
    nó không biết, và 30 ngày sau bản mới vẫn chưa tạo lại chúng (đo trên bản sao vault 22/12/2026: 45 trang)."""
    for ten, co, nay in (("khuôn ghi chú", (mf or {}).get("phien_ban_khuon"), PHIEN_BAN_KHUON),
                         ("khuôn hồ sơ vấn đề", ((mf or {}).get("van_de") or {}).get("phien_ban"), VD.PHIEN_BAN if VD is not None else None),
                         ("bố cục sơ đồ lập luận", ((mf or {}).get("ket_noi") or {}).get("phien_ban"), KN.PHIEN_BAN if KN is not None else None),
                         ("khuôn thẻ khám nhanh", ((mf or {}).get("the_kham") or {}).get("phien_ban"), TK.PHIEN_BAN if TK is not None else None),
                         ("khuôn trang lý do khám", ((mf or {}).get("ly_do_kham") or {}).get("phien_ban"), LK.PHIEN_BAN if LK is not None else None)):
        if isinstance(co, int) and isinstance(nay, int) and co > nay:
            return "vault do bản mã mới hơn dựng (%s %d, mã đang chạy %d) — cập nhật cây làm việc rồi chạy lại" % (ten, co, nay)
    return ""


def da_cu(vault: Path, goc: Path, bay_gio: dt.datetime) -> tuple[bool, str]:
    """So băm dashboard + cổng + sổ rút bài + khuôn với manifest. Trả (cũ?, lý do). Nhanh (không chạy cổng)."""
    mf = doc_manifest(vault)
    if not mf:
        return True, "chưa có manifest (chưa sinh lần nào)"
    try:
        if ke_hoach_doi_ten(vault, mf):
            return True, "thư mục còn tên cũ — cần đổi theo thứ tự đọc (01 Chỉ mục · 02 Nghiên cứu · 03 Chủ đề · 04 Bằng chứng)"
    except XungDotThuMuc as e:
        return True, str(e)
    if khuon_moi_hon(mf):
        return False, khuon_moi_hon(mf)
    if mf.get("phien_ban_khuon") != PHIEN_BAN_KHUON:
        return True, "khuôn ghi chú đã đổi"
    # Tệp LẠ đã ghi nhận (`la`) và tệp hệ vừa xoá còn trong hạn chờ Thùng rác (`da_xoa`): bộ ghi không tạo chúng nên chạy lại không đổi được
    # gì — không tính là cũ (giác quan hòm việc báo tệp lạ; tệp chờ hết hạn thì tự được tính là thiếu).
    la = {r for r in (mf.get("la") or []) if isinstance(r, str)} | set(_doc_da_xoa(mf.get("da_xoa"), bay_gio.date()))
    cho_tach = mf.get("cho_tach") if isinstance(mf.get("cho_tach"), dict) else {}
    for r, tu in sorted(cho_tach.items()):
        if (_doc_gio(tu) or dt.datetime.min) + dt.timedelta(hours=CHO_TACH_GIO) <= bay_gio.replace(tzinfo=None):
            return True, "tệp chờ tạo vì trùng tên theo cách OneDrive so đã đủ %d giờ (%s)" % (CHO_TACH_GIO, r)
    la |= set(cho_tach)
    tep_mf = dict(mf.get("tep") or {})
    for r in la:
        tep_mf.setdefault(r, "")
    for rel, van in khung_nhin_bases().items():
        if rel not in la and tep_mf.get(rel) != sha16(van):
            return True, "khung nhìn Bases chưa có hoặc đã đổi (%s)" % rel
    if BD is not None and DUONG_BAN_DO_TRANG not in tep_mf:
        return True, _chua_co(vault, "bản đồ tổng quan", DUONG_BAN_DO_TRANG)
    if KT is not None:
        for duong in (DUONG_KHOANG_TRONG, DUONG_DE_XUAT):
            if duong not in tep_mf:
                return True, _chua_co(vault, "lớp vấn đề và khoảng trống", duong)
        if KT.van_tay_ung_vien(doc_ung_vien(goc)) != (mf.get("khoang_trong") or {}).get("van_tay", ""):
            return True, "kết quả tìm chứng cứ ứng viên cho khoảng trống đã đổi"
    if CK is not None:
        vt_ck = van_tay_chuyen_khoa(goc)
        if vt_ck and DUONG_CHUYEN_KHOA not in tep_mf:
            return True, _chua_co(vault, "bản đồ chuyên khoa EndNote", DUONG_CHUYEN_KHOA)
        if vt_ck != (mf.get("chuyen_khoa") or {}).get("van_tay", ""):
            return True, "cây chuyên khoa EndNote hoặc phiếu tháng thư mục đã đổi"
    if TD is not None and DUONG_THAY_DOI not in tep_mf:
        return True, _chua_co(vault, "trang thay đổi gần đây", DUONG_THAY_DOI)
    if vong_bat():
        if DUONG_VONG not in tep_mf:
            return True, _chua_co(vault, "sổ vòng khoảng trống", DUONG_VONG)
        if van_tay_vong(goc) != (mf.get("vong_khoang_trong") or {}).get("van_tay"):
            return True, "sổ duyệt thẻ tuần hoặc gói tuần đã đổi (vòng khoảng trống)"
    if so_hop_nhat_bat():
        if van_tay_so_hop_nhat(goc) != (mf.get("so_khoang_trong") or {}).get("van_tay"):
            return True, "sổ khoảng trống hợp nhất chưa có hoặc đầu vào của nó đã đổi"
    if hop_thu_bat():
        if chuan_bi_hop_thu(goc)["van_tay"] != (mf.get("hop_thu_duet") or {}).get("van_tay"):
            return True, "sổ hòm thư Claude Duet chưa có hoặc đã đổi (%s)" % HTD.THU_MUC_VAULT
    if VD is not None and (mf.get("van_de") or {}).get("phien_ban") != VD.PHIEN_BAN:
        return True, "lớp hồ sơ vấn đề lâm sàng chưa có hoặc đã đổi khuôn (%s)" % VD.THU_MUC
    if TK is not None and (mf.get("the_kham") or {}).get("phien_ban") != TK.PHIEN_BAN:
        return True, "thẻ khám nhanh chưa có hoặc đã đổi khuôn (%s)" % TK.THU_MUC
    ldk = doc_ly_do_kham()
    if ldk is not None and mf.get("ly_do_kham") != dau_ly_do_kham(ldk):
        return True, "trang tìm theo lý do khám chưa có, hoặc dữ liệu nối (sync/%s) hay ngân hàng cờ đỏ đã đổi" % TEP_LY_DO_KHAM.name
    if (mf.get("hinh_anh") or "") != (sha16(doc_chu_hinh_anh()) if doc_chu_hinh_anh() else ""):
        return True, "bảng nối hình ảnh với vấn đề lâm sàng đã đổi (sync/%s)" % HA.TEN_TEP_NOI
    if TI is not None and mf.get("ten_goi") != sha16(doc_chu_ten_goi()):
        return True, "danh sách tên gọi khác của bệnh đã đổi (sync/%s)" % TI.TEN_TEP_TEN_GOI
    if KN is not None and VD is not None and KT is not None and DUONG_KET_NOI_TRANG not in tep_mf:
        return True, _chua_co(vault, "bản đồ kết nối chứng cứ", DUONG_KET_NOI_TRANG)
    if KN is not None and VD is not None and KT is not None and (mf.get("ket_noi") or {}).get("phien_ban") != KN.PHIEN_BAN:
        return True, "bố cục sơ đồ lập luận đã đổi (%s/%s)" % (THU_MUC_CHI_MUC, KN.THU_MUC_LAP_LUAN)
    if DCC is not None:
        if DUONG_DONG_CHAY not in tep_mf:
            return True, _chua_co(vault, "trang dòng chảy chứng cứ", DUONG_DONG_CHAY)
        if van_tay_dong_chay(goc) != (mf.get("dong_chay") or {}).get("van_tay"):
            return True, "sổ cái EBM_MASTER hoặc gói triển khai đã đổi (dòng chảy chứng cứ)"
    if VC is not None:
        if DUONG_VIEC_CHO not in tep_mf:
            return True, _chua_co(vault, "trang việc đang chờ", DUONG_VIEC_CHO)
        # vân tay mức NGÀY: hòm việc làm mới mỗi phiên mà nội dung y hệt trong cùng ngày thì không ghi vault
        if van_tay_viec_cho(goc) != (mf.get("viec_cho") or {}).get("van_tay"):
            return True, "việc đang chờ (hòm việc/Research Governor) đã đổi hoặc sang ngày đo mới"
    if lop_dong_bo_bat():
        if DUONG_DONG_BO not in tep_mf:
            return True, _chua_co(vault, "trang đồng bộ ba nơi", DUONG_DONG_BO)
        # Ảnh chụp đối chiếu: so vân tay NỘI DUNG (không kể giờ đo, cột Obsidian) — đo lại 6 giờ/lần mà kết quả y hệt thì không ghi vault
        if van_tay_doi_chieu(goc) != (mf.get("doi_chieu") or {}).get("van_tay"):
            return True, "kết quả đối chiếu EndNote ↔ hệ ↔ Obsidian đã đổi"
    thu_muc = goc / "EBM-Dashboards"
    cac = tep_dashboard(goc)
    nguon = mf.get("nguon") or {}
    if set(cac) != set(nguon):
        return True, "danh sách dashboard đổi (thêm/bớt)"
    vd = thu_muc / "tools" / "verify_dashboard.py"
    sha_cong = sha16(vd.read_bytes()) if vd.exists() else ""
    for ten, p in cac.items():
        try:
            if sha16(p.read_bytes()) != nguon[ten].get("sha"):
                return True, "dashboard %s đã đổi" % ten
        except OSError:
            return True, "không đọc được %s" % ten
        if nguon[ten].get("verify_sha") not in (None, sha_cong) and sha_cong and not la_ban_da_doi(p):
            return True, "cổng liêm chính đã đổi"
    so = thu_muc / ".so-xac-minh-nguon.json"
    try:
        sha_so = sha16(so.read_bytes())
    except OSError:
        sha_so = ""
    if sha_so != mf.get("so_rut_sha", ""):
        return True, "sổ xác minh nguồn (rút bài) đã đổi"
    if TT is not None:
        # Kho tóm tắt tiếng Việt: vân tay RẺ (tên·cỡ·mtime). Không đo được (chưa khai EndNote/OneDrive chưa tải) ⇒ KHÔNG tính là cũ.
        try:
            vt = TT.van_tay(TT.thu_muc_mac_dinh())
        except Exception:  # noqa: BLE001
            vt = None
        if vt is not None and vt != (mf.get("tom_tat") or {}).get("van_tay"):
            return True, "kho tóm tắt chứng cứ tiếng Việt (TomTatChungCu) đã đổi"
    if CSK is not None:
        # Sổ con số: đọc thêm hay đối chiếu thêm câu nào thì vault phải theo. Sổ thiếu/hỏng ⇒ không đo được, KHÔNG tính là cũ.
        vt_cs = CSK.van_tay(CSK.doc_so(goc))
        if vt_cs and vt_cs != (mf.get("con_so") or {}).get("van_tay"):
            return True, "sổ con số của khuyến cáo (EBM-Dashboards/%s) đã đổi" % CSK.TEN_SO
    if NG is not None:
        # Lớp nguồn: vân tay NỘI DUNG kho trích dẫn + sổ ấn bản + sổ đã xét. Kho thiếu ⇒ không đo được, KHÔNG tính là cũ.
        try:
            vt_ng = NG.van_tay(NG.nap(goc))
        except Exception:  # noqa: BLE001
            vt_ng = ""
        if vt_ng and vt_ng != (mf.get("trich_dan") or {}).get("van_tay"):
            return True, "kho trích dẫn PubMed, sổ ấn bản hướng dẫn hoặc sổ nguồn đã xét đã đổi"
    for ten, rec in nguon.items():
        if la_ban_da_doi(cac[ten]):
            continue                       # bản lịch sử: kết quả cổng không hết hạn (xem `thu_thap`)
        try:
            luc = dt.datetime.fromisoformat(str(rec.get("cong_luc")))
        except ValueError:
            continue
        if (bay_gio - luc).days >= HAN_CONG_NGAY:
            return True, "kết quả cổng đã quá %d ngày" % HAN_CONG_NGAY
    if NC is not None:
        # Lớp nghiên cứu: so dấu vân tay thư mục đề tài (rẻ, không chạy công cụ đo). Máy không có repo y khoa ⇒ không đo được,
        # KHÔNG tính là cũ (không báo đỏ giả). Lỗi bất ngờ ở đây cũng không làm sập `--kiem`.
        try:
            cu_nc, vi_sao = NC.da_cu(goc, mf.get("de_tai"), bay_gio)
        except Exception:  # noqa: BLE001
            cu_nc, vi_sao = False, ""
        if cu_nc:
            return True, "lớp nghiên cứu: " + vi_sao
    return False, ""


def _giu_lop_nghien_cuu(vault: Path, mf: dict, ban_moi: dict) -> int:
    """Lượt này KHÔNG đo được lớp nghiên cứu (máy không có repo y khoa): giữ nguyên các tệp lớp này của lần trước thay vì xoá
    (không đo được ≠ đã hết). Chỉ giữ tệp còn NGUYÊN băm của lần sinh trước (tệp bác sĩ sửa tay thì theo luật chung)."""
    n = 0
    for rel, h in (mf.get("tep") or {}).items():
        if rel in ban_moi or not (rel.startswith(NC.TIEN_TO) or rel == NC.DUONG_CHI_MUC):
            continue
        try:
            b = _trong_vault(vault, rel).read_bytes()
        except (OSError, ValueError):
            continue
        if sha16(b) == h:
            ban_moi[rel] = b.decode("utf-8")
            n += 1
    return n


# ───────────────────────────── điều phối ─────────────────────────────
def chay(a, bay_gio: dt.datetime | None = None, ham_cong=chay_cong) -> int:
    """Điều phối. Lượt nền (`--trong-nen`) do cha tạo khoá — nhả ở MỌI đường thoát, kể cả thoát sớm."""
    with giu_nhip_khoa():
        if getattr(a, "trong_nen", False):
            nhan_khoa()
            try:
                return _chay_chinh(a, bay_gio, ham_cong)
            finally:
                nha_khoa()
        return _chay_chinh(a, bay_gio, ham_cong)


def _chay_chinh(a, bay_gio: dt.datetime | None = None, ham_cong=chay_cong) -> int:
    bay_gio = bay_gio or dt.datetime.now()
    hom_nay = dt.date.fromisoformat(a.hom_nay) if a.hom_nay else bay_gio.date()
    vault = Path(a.vault).expanduser() if a.vault else vault_mac_dinh()
    goc = goc_du_lieu(a.goc_du_lieu)

    def noi(s: str) -> None:
        if not a.im:
            print(s)

    ok, ly_do = vault_hop_le(vault, goc)
    if not ok:
        if a.kiem:
            noi("⚪ Obsidian: vault %s không hợp lệ (%s) — bỏ qua" % (vault, ly_do))
            return 0
        print("✗ Vault không hợp lệ: %s\n  Chọn thư mục NGOÀI cây đồng bộ (mặc định ~/Obsidian-EBM): --vault <đường dẫn>\n"
              "  (muốn đặt trong OneDrive: bác sĩ tự khai thư mục ở ~/%s)" % (ly_do, TEN_TEP_KHAI_VAULT), file=sys.stderr)
        return 2

    # MÁY CHỦ GHI VAULT (nhóm A, 12/12/2026): máy lạ/tệp đánh dấu hỏng ⇒ mọi đường GHI hạ xuống chạy khô và báo; chế độ chặn ⇒ mã 3.
    mc = xet_may_chu(vault)
    if mc is not None and mc.loi_co:
        noi("  ⚠ %s" % mc.loi_co)
    if a.khoi_tao:
        if mc is not None and not mc.duoc_ghi:
            print(mc.thong_diep, file=sys.stderr)
            return 3 if mc.chan else 0
        da_tao = khoi_tao(vault)
        noi("✓ Vault: %s" % vault)
        for t in da_tao:
            noi("  + %s" % t)
        noi("→ Mở Obsidian → «Mở thư mục làm vault» (Open folder as vault) → chọn %s (một lần). Rồi chạy: python3 tools/xuat_obsidian.py --ap-dung" % vault)
        return 0

    if a.kiem or a.phong_nen:
        if not vault.is_dir():
            noi("⚪ Obsidian: chưa bật (không có %s; tạo bằng --khoi-tao) — bỏ qua" % vault)
            return 0
        if not (goc / "EBM-Dashboards").is_dir():
            noi("⚪ Obsidian: máy này không có EBM-Dashboards — không có gì để sao")
            return 0
        if mc is not None and not mc.duoc_ghi:
            # máy này không được ghi vault ⇒ không phóng lượt làm mới, không báo «cũ» (máy chủ lo); hòm việc nêu trạng thái
            noi("⚪ Obsidian: %s" % mc.thong_diep.lstrip("⚠✗ "))
            return 0
        cu, vi_sao = da_cu(vault, goc, bay_gio)
        if a.kiem:
            if cu and khoa_dang_chay():
                noi("⏳ Obsidian: bản sao đang được làm mới ở nền")
                return 0
            if cu:
                noi("🟡 Obsidian: bản sao đã cũ — %s (làm mới bằng --phong-nen hoặc --ap-dung)" % vi_sao)
                return 1
            return 0
        if cu and phong_nen(vault, goc):
            noi("⏳ Obsidian: đã phóng lượt làm mới ở nền (%s)" % vi_sao)
        elif cu:
            noi("⏳ Obsidian: có lượt khác đang chạy — bỏ qua")
        return 0

    if not vault.is_dir():
        print("✗ Chưa có vault %s — chạy `python3 tools/xuat_obsidian.py --khoi-tao` trước." % vault, file=sys.stderr)
        return 2
    thu_muc = goc / "EBM-Dashboards"
    if not thu_muc.is_dir() or not list(thu_muc.glob("WebDashboard_*.html")):
        print("⚪ Không thấy dashboard nào ở %s — không đo được, KHÔNG xoá gì ở vault." % thu_muc, file=sys.stderr)
        return 3
    if not (thu_muc / "tools" / "verify_dashboard.py").exists():
        print("⚪ Thiếu EBM-Dashboards/tools/verify_dashboard.py (OneDrive chưa đồng bộ xong?) — không đo được cổng, "
              "KHÔNG xuất và KHÔNG xoá gì ở vault.", file=sys.stderr)
        return 3

    bi_ha = False
    if a.ap_dung and mc is not None and not mc.duoc_ghi:
        print(mc.thong_diep, file=sys.stderr)
        a.ap_dung = False                       # hạ xuống CHẠY KHÔ: không ghi một byte nào vào vault
        bi_ha = True
    giu_khoa = False
    if a.ap_dung:
        if a.trong_nen:
            giu_khoa = False                   # cha đã tạo khoá; `chay` nhả ở finally
        elif lay_khoa():
            giu_khoa = True
        else:
            print("⏳ Đang có một lượt khác — bỏ qua", file=sys.stderr)
            return 3
    try:
        mf_tren_dia = doc_manifest(vault)        # bản NGUYÊN VĂN trên đĩa: so sánh "manifest có đổi không" phải dùng bản này
        moi_hon = khuon_moi_hon(mf_tren_dia)
        if moi_hon and not a.chap_nhan_giam:
            print("⚪ KHÔNG ghi: %s (cố ý quay về khuôn cũ thì thêm --chap-nhan-giam)." % moi_hon, file=sys.stderr)
            return 3
        try:
            mf, doi_ten = doi_ten_thu_muc(vault, mf_tren_dia, a.ap_dung)
        except XungDotThuMuc as e:
            print("✗ %s" % e, file=sys.stderr)
            return 3
        except OSError as e:
            print("✗ Không đổi tên được thư mục (OneDrive đang khoá? Obsidian đang giữ?): %s — KHÔNG ghi gì thêm." % e, file=sys.stderr)
            return 3
        moc = doc_manifest(vault)                # sau bước đổi tên thư mục (bước đó có thể đã ghi manifest)
        mf, so_bong = hop_nhat_bong(mf, doc_manifest_bong(vault))
        nhan_lai: list[str] = []
        if getattr(a, "nhan_tu_manifest", None):
            ban_ghi = doc_ban_ghi_ngoai(a.nhan_tu_manifest)
            if ban_ghi is None:
                print("✗ Không đọc được manifest ở %s (thiếu tệp, hỏng JSON hoặc không có khoá «tep»)" % a.nhan_tu_manifest, file=sys.stderr)
                return 2
            mf, nhan_lai = nhan_theo_ban_ghi(vault, mf, ban_ghi)
        kho_tt = TT.nap_kho(TT.thu_muc_mac_dinh()) if TT is not None else None
        so_tt_cu = int((mf.get("tom_tat") or {}).get("so") or 0)
        if (kho_tt is None or not kho_tt.do_duoc) and so_tt_cu > 0:
            # Lần trước vault CÓ bản tóm tắt; lượt này không đọc được kho ⇒ ghi tiếp sẽ XOÁ chúng khỏi mọi hồ sơ nguồn. Không đo được
            # ≠ đã hết: dừng, không ghi gì, nói rõ (KN-09).
            print("⚪ Không đọc được kho tóm tắt chứng cứ tiếng Việt (%s) — lần trước vault có %d bản; KHÔNG ghi để khỏi xoá tóm tắt "
                  "khỏi vault. Chờ OneDrive tải xong thư mục EndNote/TomTatChungCu rồi chạy lại." % (
                      kho_tt.loi if kho_tt is not None else "không nạp được tools/obsidian_tom_tat.py", so_tt_cu), file=sys.stderr)
            return 3
        lop_nguon = nap_lop_nguon(goc)
        vt_nguon = NG.van_tay(lop_nguon) if NG is not None else ""
        if not vt_nguon and (mf.get("trich_dan") or {}).get("van_tay"):
            # cùng luật KN-09 với kho tóm tắt: lần trước vault CÓ tên bài và trích dẫn; lượt này không đọc được kho ⇒ ghi tiếp là xoá chúng
            print("⚪ Không đọc được kho trích dẫn PubMed (%s) — lần trước vault đã có trích dẫn; KHÔNG ghi để khỏi xoá chúng khỏi vault. Tạo "
                  "lại kho: python3 tools/trich_dan_nguon.py --bo-sung" % (
                      "state/trich-dan-nguon.json" if NG is not None else "không nạp được tools/obsidian_nguon.py"), file=sys.stderr)
            return 3
        ldk = doc_ly_do_kham()
        if ldk is None and mf.get("ly_do_kham"):
            # cùng luật KN-09: lần trước vault CÓ lớp này; lượt này không đọc được dữ liệu nối ⇒ ghi tiếp là gỡ hết các trang lý do khám
            print("⚪ Không đọc được dữ liệu của trang tìm theo lý do khám (sync/%s hoặc clinical_runtime/%s) — KHÔNG ghi để khỏi gỡ các trang đó "
                  "khỏi vault. Lấy lại tệp: git checkout -- sync/%s clinical_runtime/%s" % (
                      (TEP_LY_DO_KHAM.name, TEP_NGAN_HANG_CO_DO.name) * 2), file=sys.stderr)
            return 3
        con_so = CSK.doc_so(goc) if CSK is not None else None
        if con_so is None and (mf.get("con_so") or {}).get("van_tay"):
            # cùng luật KN-09: lần trước vault CÓ con số đã đối chiếu; lượt này không đọc được sổ ⇒ ghi tiếp là đổi chúng thành «chưa đối chiếu»
            print("⚪ Không đọc được sổ con số của khuyến cáo (%s) — lần trước vault đã có; KHÔNG ghi để khỏi mất kết quả đối chiếu khỏi vault. "
                  "Chờ OneDrive tải xong EBM-Dashboards rồi chạy lại." % (
                      "EBM-Dashboards/" + CSK.TEN_SO if CSK is not None else "không nạp được tools/con_so_khuyen_cao.py"), file=sys.stderr)
            return 3
        duoc, khong, nguon_moi = thu_thap(goc, mf.get("nguon") or {}, bay_gio, ham_cong)
        nguon_rut = nap_nguon_rut(tat_ca_dinh_danh(duoc), goc)
        de_tai = NC.thu_thap(goc) if NC is not None else None       # None = lớp nghiên cứu không đo được lượt này
        anh_dc = doc_anh_doi_chieu(goc)
        viec_cho = doc_viec_cho(goc)
        ung_vien = doc_ung_vien(goc)
        cay_ck = doc_cay_chuyen_khoa(goc)
        phieu_ck = doc_phieu_thang(goc) if cay_ck is not None else None
        vt_dc = van_tay_dong_chay(goc)
        dong_chay = doc_dong_chay(goc)
        xung_dot = quet_ban_xung_dot(vault, mf, mc)
        vong = chuan_bi_vong(goc)
        chu_ten_goi = doc_chu_ten_goi()
        chu_hinh_anh = doc_chu_hinh_anh()
        skt = (vong or {}).get("hop_nhat")       # I0: dict rỗng khi cờ sổ hợp nhất BẬT (dung_ban_sao điền «so»), None khi tắt
        ban_moi = dung_ban_sao(duoc, khong, nguon_rut, hom_nay, de_tai, mf.get("de_tai"), kho_tom_tat=kho_tt, anh_doi_chieu=anh_dc,
                               viec_cho=viec_cho, ung_vien=ung_vien, chuyen_khoa=(cay_ck, phieu_ck), dong_chay=dong_chay,
                               xung_dot=xung_dot, co_quet_xung_dot=MC is not None, vong=vong, nguon=lop_nguon,
                               tep_co=tep_he_dang_co(vault, mf), ly_do_kham=ldk, con_so=con_so, hinh_noi=HA.doc_noi(chu_hinh_anh),
                               hinh_khai={"bang": HA.doc_bang(chu_hinh_anh), "khong_can": HA.doc_khong_can(chu_hinh_anh)},
                               ten_trang=TI.doc_ten_trang(chu_ten_goi) if TI is not None else None,
                               ten_goi=TI.doc_ten_goi(chu_ten_goi) if TI is not None else None)
        htd = chuan_bi_hop_thu(goc)          # I2+I3: None khi cờ hòm thư Claude Duet TẮT
        if htd is not None:
            # cùng lượt, cùng cửa ra chung (chuẩn trình bày) và cùng biên quét PII bên dưới như mọi ghi chú khác
            chu_de_vault = {Path(r).stem for r in ban_moi if r.startswith(THU_MUC_CHU_DE + "/") and r.endswith(".md")}
            for rel, van in HTD.dung_trang(htd["so"], chu_de_vault, htd["loi"],
                                           dau={"ebm_sinh_tu_dong": True, "ebm_khuon": PHIEN_BAN_KHUON}).items():
                ban_moi[rel] = TBO.cua_ra_chu(TBC.chuan_hoa_md(van))
        che_do_pii, loi_co_pii = QP.doc_che_do() if QP is not None else ("bao", "")
        ban_moi, ket_pii = ap_quet_pii(ban_moi, che_do_pii)     # BIÊN GHI VAULT: quét PII ngay trước khi ghi (nhóm C)
        if skt is not None and skt.get("so") is not None:
            # I0: đối chiếu họ khoảng trống trên VĂN BẢN CUỐI (sau PII). Lệch ⇒ không ghi gì lượt này — bộ ghi xoá tệp sinh mồ côi,
            # nên bỏ riêng trang chỉ mục là xoá trang và trộn hai ảnh chụp; giữ nguyên vault + state cũ, báo 🔴, mã 3.
            loi_skt = SKT.kiem_trang(skt["so"], ban_moi, duong_ho_khoang_trong(VD is not None),
                                     bo_qua=set(ket_pii or {}) if che_do_pii == "chan" else set())
            if loi_skt:
                print("🔴 Sổ khoảng trống hợp nhất LỆCH (ảnh %s) — KHÔNG ghi lượt này (vault, manifest, state giữ nguyên):" % skt["so"]["anh"],
                      file=sys.stderr)
                for x in loi_skt[:8]:
                    print("  ✗ %s" % x, file=sys.stderr)
                if len(loi_skt) > 8:
                    print("  … và %d lỗi nữa" % (len(loi_skt) - 8), file=sys.stderr)
                return 3
        loi_nguon = "" if a.chap_nhan_giam else loi_mat_nguon(mf.get("trich_dan") or {}, dem_nguon(ban_moi, lop_nguon.kho if lop_nguon else None),
                                                              lop_nguon)
        if loi_nguon:
            print("⚪ " + loi_nguon, file=sys.stderr)
            return 3
        dem_tt = dem_tom_tat(ban_moi)
        so_giu_nc = _giu_lop_nghien_cuu(vault, mf, ban_moi) if (NC is not None and de_tai is None) else 0
        ly_do = vi_sao_khong_duoc_ghi(vault, moc) if a.ap_dung else ""
        if ly_do:
            print("⏳ KHÔNG ghi: %s — lượt sau dựng lại" % ly_do, file=sys.stderr)
            return 3
        kq = ghi_ban_sao(vault, ban_moi, mf, a.ap_dung, a.chap_nhan_giam, bay_gio.strftime("%Y%m%d-%H%M%S"),
                         tao_lai_vang=bool(getattr(a, "tao_lai_tep_vang", False)), hom_nay=bay_gio.date(), bay_gio=bay_gio)
        # Ảnh chép SAU ghi chú, theo đúng trang của lượt này (trang bị biên quét PII bỏ thì ảnh của nó cũng không vào vault)
        dong_anh = HA.dong_ket_qua(HA.chep(vault, thu_muc, HA.anh_can(ban_moi), a.ap_dung, bool(getattr(a, "tao_lai_tep_vang", False))))
        if dong_anh:
            noi("  🖼 " + dong_anh)
        if a.ap_dung:
            doi_ch, an_cu = (dam_bao_loai_tru(vault, TI.bo_loc_ban_cu(THU_MUC_CHU_DE, slug_ban_cu(duoc, chuoi_phien_ban(duoc))), bool(mf.get("an_ban_cu")))
                             if TI is not None else ([], bool(mf.get("an_ban_cu"))))
            for x in dam_bao_an_thuoc_tinh(vault) + dam_bao_phong_chu(vault) + doi_ch + dam_bao_thu_muc_mau(vault):
                noi("  ⚙ %s" % x)
            so_p = thu_muc / ".so-xac-minh-nguon.json"
            try:
                sha_so = sha16(so_p.read_bytes())
            except OSError:
                sha_so = ""
            manifest = {"phien_ban_khuon": PHIEN_BAN_KHUON, "tao_luc": bay_gio.replace(microsecond=0).isoformat(),
                        "nguon": nguon_moi, "so_rut_sha": sha_so, "tep": kq["tep_moi"]}
            if kq["vang"]:
                manifest["vang"] = sorted(kq["vang"])        # không dấu thời gian ⇒ chạy lại không đổi manifest (KN-11)
            if kq["da_xoa"]:
                manifest["da_xoa"] = kq["da_xoa"]            # ngày XOÁ (không phải ngày chạy) ⇒ chạy lại vẫn không đổi
            if kq["cho_tach"]:
                manifest["cho_tach"] = kq["cho_tach"]        # giờ BẮT ĐẦU chờ, không phải giờ chạy
            if kq["doi_ten_da_dung"]:
                manifest["doi_ten_da_dung"] = kq["doi_ten_da_dung"]   # bản OneDrive đổi tên đã dùng làm bằng chứng tạo lại
            if kq["tep_la_bo_qua"]:
                manifest["la"] = sorted(kq["tep_la_bo_qua"])  # cho giác quan hòm việc thấy tệp lạ (lượt nền in vào hư không)
            if NC is not None and de_tai is not None:
                manifest["de_tai"] = NC.muc_manifest(de_tai, khoa_cua_tham_khao, bay_gio)
            elif mf.get("de_tai"):
                manifest["de_tai"] = mf["de_tai"]                    # không đo được ⇒ giữ nguyên bản ghi lần trước
            if kho_tt is not None and kho_tt.do_duoc:
                manifest["tom_tat"] = {"van_tay": TT.van_tay(kho_tt.thu_muc), "so": dem_tt["co"]}
            if vt_nguon:
                manifest["trich_dan"] = {"van_tay": vt_nguon, **dem_nguon(ban_moi, lop_nguon.kho)}
            gop = doi_ve_pmid(duoc, lop_nguon.kho if lop_nguon is not None else None)
            if gop:
                manifest["gop_doi"] = gop
            if lop_dong_bo_bat():
                manifest["doi_chieu"] = {"van_tay": DC.van_tay_noi_dung(anh_dc)}
            if VC is not None:
                manifest["viec_cho"] = {"van_tay": VC.van_tay(viec_cho[0], viec_cho[1], thu_muc_chi_muc=THU_MUC_CHI_MUC)}
            if KT is not None:
                manifest["khoang_trong"] = {"van_tay": KT.van_tay_ung_vien(ung_vien)}
            if DCC is not None:
                manifest["dong_chay"] = {"van_tay": vt_dc}
            if con_so is not None:
                manifest["con_so"] = {"van_tay": CSK.van_tay(con_so)}
            if VD is not None:
                manifest["van_de"] = {"phien_ban": VD.PHIEN_BAN}
            if TK is not None:
                manifest["the_kham"] = {"phien_ban": TK.PHIEN_BAN}
            if ldk is not None:
                manifest["ly_do_kham"] = dau_ly_do_kham(ldk)
            if TI is not None:
                manifest["ten_goi"] = sha16(chu_ten_goi)
            if chu_hinh_anh:
                manifest["hinh_anh"] = sha16(chu_hinh_anh)
            if an_cu:
                manifest["an_ban_cu"] = True         # đã từng thêm bộ lọc ⇒ bác sĩ gỡ thì lượt sau không thêm lại
            if KN is not None:
                manifest["ket_noi"] = {"phien_ban": KN.PHIEN_BAN}
            if CK is not None:
                manifest["chuyen_khoa"] = {"van_tay": (CK.van_tay_lop(CAY_CK.van_tay(cay_ck), phieu_ck)
                                                       if cay_ck is not None else "")}
            if skt is not None and skt.get("so") is not None:
                manifest["so_khoang_trong"] = {"van_tay": van_tay_so_hop_nhat(goc, ung_vien), "anh": skt["so"]["anh"]}
                if not kq["loi"]:
                    duong_so = goc / "state" / SKT.TEN_TEP
                    VKT.ghi_nguyen_tu(duong_so, VKT.giu_ngay(skt["so"], SKT.doc_so(duong_so)))
            if htd is not None:
                manifest["hop_thu_duet"] = {"van_tay": htd["van_tay"]}
            if vong is not None:
                manifest["vong_khoang_trong"] = {"van_tay": van_tay_vong(goc)}
                if vong.get("so") is not None and not kq["loi"]:
                    # CHỈ lượt GHI thật của máy chủ vault (lượt bị hạ xuống chạy khô không tới đây); sổ không đổi ⇒ không chạm tệp
                    VKT.ghi_nguyen_tu(goc / "state" / VKT.TEN_TEP, vong["so"])
                    VKT.ghi_nguyen_tu(goc / "state" / VKT.TEN_TEP_HANG_CHO, vong["hang_cho"])
            # Chỉ ghi khi NỘI DUNG thật sự đổi (không kể `tao_luc`): chạy lại không đổi gì thì không chạm tệp nào
            # (đỡ làm Obsidian đánh chỉ mục lại và đỡ ghi đĩa vô ích).
            if {k: v for k, v in manifest.items() if k != "tao_luc"} != {k: v for k, v in mf_tren_dia.items() if k != "tao_luc"}:
                ghi_nguyen_tu(vault / TEN_MANIFEST, json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
                ghi_manifest_bong(vault, manifest)
            else:
                ghi_manifest_bong(vault, mf_tren_dia)        # bóng = đúng bản trên đĩa (kể cả `tao_luc`) ⇒ lượt sau không gộp vô cớ
    finally:
        if giu_khoa:
            nha_khoa()
    phong_dc = phong_doi_chieu_neu_cu(goc) if (a.ap_dung and not kq["loi"]) else False
    # Obsidian đang mở không tự tính lại liên kết của vài sơ đồ sau một lượt ghi lớn (đo 22/12/2026: 1.072 lượt báo gãy giả) ⇒ nhờ nó
    # đọc lại. Không mở ứng dụng, không ghi tệp, chỉ khi chính vault này đang mở; lỗi ở đây không ảnh hưởng lượt ghi.
    lam_moi = SK.lam_moi_lien_ket(vault) if SK is not None and a.ap_dung and (kq["moi"] or kq["doi"] or kq["xoa"]) else None
    tieu = "ĐÃ GHI" if a.ap_dung else "CHẠY THỬ (không ghi)"
    # Chạy thử khi còn thư mục chờ đổi tên: các số mới/đổi/giữ/xoá đo trên đĩa CHƯA đổi tên (mọi tệp hiện «mới», mọi tệp cũ hiện «xoá») —
    # in ra sẽ gây hiểu nhầm nặng («xoá 2805») nên KHÔNG in; nói thẳng là chưa tính được.
    so_tep = ("mới/đổi/giữ/xoá CHƯA tính được (còn đổi tên thư mục)" if (doi_ten and not a.ap_dung)
              else "mới %d · đổi %d · giữ %d · xoá %d" % (kq["moi"], kq["doi"], kq["giu"], kq["xoa"])
                 + (" · dọn %d thư mục rỗng" % kq["xoa_thu_muc"] if kq.get("xoa_thu_muc") else "")
                 + (" · vắng %d (không tạo lại)" % len(kq["vang"]) if kq.get("vang") else "")
                 + (" · chờ thùng rác %d" % len(kq["cho_thung_rac"]) if kq.get("cho_thung_rac") else "")
                 + (" · chờ tách tên %d" % len(kq["cho_tach"]) if kq.get("cho_tach") else ""))
    noi("Obsidian %s: %d chủ đề xuất · %d không xuất · %d hồ sơ nguồn · %s" % (
        tieu, len(duoc), len(khong), sum(1 for k in ban_moi if k.startswith(THU_MUC_BANG_CHUNG + "/")), so_tep))
    if doi_ten:
        cap = " · ".join("%s → %s" % c for c in doi_ten)
        if a.ap_dung:
            noi("  ✓ Đã đổi tên %d thư mục theo thứ tự đọc: %s" % (len(doi_ten), cap))
        else:
            noi("  ⏳ Chạy thử: SẼ đổi tên %d thư mục theo thứ tự đọc (%s) — mỗi thư mục MỘT lệnh rename, tệp giữ nguyên" % (len(doi_ten), cap))
    gay = tham_chieu_duong_dan_cu(vault)
    if gay:
        noi("  ⚠ %d tệp trong «%s/» còn trỏ bằng ĐƯỜNG DẪN vào tên thư mục cũ nên sẽ gãy: %s — thư mục đó của bác sĩ, hệ KHÔNG sửa hộ "
            "(đổi tên thư mục bằng Obsidian thì Obsidian tự sửa liên kết)" % (len(gay), THU_MUC_CUA_TOI, ", ".join(gay[:3])))
    if nguon_rut.loi:
        noi("  ⚠ %s" % nguon_rut.loi)
    if vong is not None:
        if vong.get("so") is None:
            noi("  ⚪ Vòng khoảng trống: lớp khoảng trống không chạy — KHÔNG dựng sổ, KHÔNG ghi state/")
        else:
            d_v = VKT.dem(vong["so"])
            noi("  Vòng khoảng trống (%s): %s · %d khung PICO [DỰ THẢO]" % (
                "đã ghi state/" if (a.ap_dung and not kq["loi"]) else "chạy thử, không ghi state/",
                " · ".join("%s %d" % (VKT.NHAN[t].split(" ")[0], d_v[t]) for t in VKT.TRANG_THAI + (VKT.KHONG_DO,)),
                len((vong.get("hang_cho") or {}).get("du_thao") or [])))
    if skt is not None:
        if skt.get("so") is None:
            noi("  ⚪ Sổ khoảng trống hợp nhất: lớp khoảng trống/sổ vòng không chạy — KHÔNG dựng sổ, KHÔNG đối chiếu, KHÔNG ghi state/")
        else:
            d_s = skt["so"]["dem"]
            noi("  Sổ khoảng trống hợp nhất (ảnh %s, %s): %d nhóm mở · %d mục mở · sổ vòng %d mục — họ trang khoảng trống cùng ảnh "
                "chụp ✓" % (skt["so"]["anh"], "đã ghi state/" if (a.ap_dung and not kq["loi"]) else "chạy thử, không ghi state/",
                            d_s["nhom_mo"], d_s["muc_mo"], d_s["muc_so_vong"]))
    if TT is None:
        noi("  ⚠ Lớp «Tóm tắt tiếng Việt» TẮT: không nạp được tools/obsidian_tom_tat.py")
    elif kho_tt is None or not kho_tt.do_duoc:
        noi("  ⚪ Tóm tắt tiếng Việt: không đo được kho (%s) — hồ sơ nguồn ghi «khong-do-duoc», không phải «chưa có»" % (
            kho_tt.loi if kho_tt is not None else "?"))
    else:
        noi("  Tóm tắt tiếng Việt: %d hồ sơ nguồn có bản đầy đủ · %d nguồn «Áp dụng» CHƯA có · %d ẩn vì đã rút/quan ngại · kho %d bản%s" % (
            dem_tt["hien"], dem_tt["ap_dung_chua_co"], dem_tt["co"] - dem_tt["hien"], kho_tt.so_tep,
            (" · ⚠ %d tệp hỏng/trùng: %s" % (len(kho_tt.hong) + len(kho_tt.trung), "; ".join((kho_tt.hong + kho_tt.trung)[:2])))
            if (kho_tt.hong or kho_tt.trung) else ""))
    if NG is None:
        noi("  ⚠ Lớp «Nguồn» TẮT: không nạp được tools/obsidian_nguon.py")
    elif not vt_nguon:
        noi("  ⚪ Lớp «Nguồn»: chưa có kho trích dẫn PubMed — hồ sơ nguồn không có tên bài, tác giả; tạo bằng "
            "`python3 tools/trich_dan_nguon.py --bo-sung`")
    else:
        co_ho_so = [v for k, v in ban_moi.items() if k.startswith(THU_MUC_BANG_CHUNG + "/")]
        noi("  Lớp «Nguồn»: %d/%d hồ sơ có tên bài gốc · %d nguồn đã có bản mới hơn · %d nguồn có đính chính" % (
            sum(1 for v in co_ho_so if "\nten_goc: " in v), len(co_ho_so), sum(1 for v in co_ho_so if "\nco_ban_moi: true" in v),
            sum(1 for v in co_ho_so if "\nco_dinh_chinh: true" in v)))
    if DC is None or DBN is None:
        noi("  ⚠ Lớp «Đồng bộ ba nơi» TẮT: không nạp được tools/doi_chieu_ba_noi.py hoặc tools/obsidian_dong_bo.py")
    elif anh_dc is None:
        noi("  ⚪ Đồng bộ ba nơi: chưa có ảnh chụp đối chiếu — trang «%s» ghi «chưa đo được» (không phải «đồng bộ»)%s" % (
            DBN.TEN_TRANG, " · đã phóng lượt đo ở nền" if phong_dc else ""))
    else:
        tt_dc = DBN.thuoc_tinh(anh_dc, lambda _k: None)
        noi("  Đồng bộ ba nơi: ảnh chụp đo lúc %s · %d nguồn «Áp dụng»%s%s" % (
            str(anh_dc.get("do_luc") or "?").replace("T", " "), tt_dc["tong_ap_dung"],
            "" if tt_dc["endnote_do_duoc"] else " · ⚪ EndNote không đo được", " · đã phóng lượt đo lại ở nền" if phong_dc else ""))
    if NC is None:
        noi("  ⚠ Lớp «Nghiên cứu» TẮT: không nạp được tools/obsidian_nghien_cuu.py — không đo được hệ nghiên cứu lượt này")
    elif de_tai is None:
        noi("  ⚪ Lớp «Nghiên cứu» không đo được (máy này không có medical-ebm-automation) — giữ nguyên %d tệp lần trước" % so_giu_nc)
    else:
        n_do = sum(1 for d in de_tai if d.do_duoc)
        noi("  Nghiên cứu: %d đề tài · đo được %d%s" % (len(de_tai), n_do, ("" if n_do == len(de_tai) else
            " · ⚪ %d KHÔNG đo được: %s" % (len(de_tai) - n_do, ", ".join(d.ma for d in de_tai if not d.do_duoc)))))
    if loi_co_pii:
        noi("  ⚠ %s" % loi_co_pii)
    if che_do_pii == "tat":
        noi("  ⚠ Quét PII tại biên ghi vault TẮT (EBM_VAULT_QUET_PII=tat)")
    elif ket_pii is None:
        noi("  ⚪ Không quét được PII lượt này (không nạp được tools/obsidian_quet_pii.py) — KHÔNG có nghĩa là không có")
    elif ket_pii:
        noi("  ⚠ Quét PII (%s): %d ghi chú nghi chứa PII%s — chỉ nêu loại: %s · xem «%s/Không xuất»" % (
            che_do_pii, len(ket_pii), " — ĐÃ KHÔNG xuất" if che_do_pii == "chan" else " — vẫn xuất (chế độ báo)",
            "; ".join("%s: %s" % (r, QP.tom_loai(f)) for r, f in list(sorted(ket_pii.items()))[:3]), THU_MUC_CHI_MUC))
    else:
        noi("  Quét PII (%s): 0 ghi chú khớp mẫu PII" % che_do_pii)
    if lam_moi is not None:
        noi("  Liên kết trong Obsidian: " + ("%d tệp chờ làm mới → %d" % (lam_moi[0]["truoc"], lam_moi[0]["sau"]) if lam_moi[0]
                                             else "⚪ không làm mới được (%s)" % lam_moi[1]))
    if MC is None:
        noi("  ⚠ Phép xét máy chủ ghi vault TẮT: không nạp được tools/obsidian_may_chu.py")
    elif mc is not None and mc.trang_thai == "may_chu":
        noi("  Máy chủ ghi vault: máy này (%s)" % (mc.may_nay.get("ten_may") or "?"))
    elif mc is not None and mc.thong_diep and not bi_ha:
        noi("  %s" % mc.thong_diep)
    if xung_dot is None and MC is not None:
        noi("  ⚪ Không quét được bản xung đột OneDrive lượt này (không có nghĩa là không có)")
    elif xung_dot:
        noi("  ⚠ %d bản xung đột OneDrive trong vault (CHỈ liệt kê — không xoá, không đổi tên): %s · xem «%s/Không xuất»" % (
            len(xung_dot), ", ".join(x["rel"] for x in xung_dot[:3]), THU_MUC_CHI_MUC))
    if kq["sua_tay_da_luu"]:
        noi("  ✓ %d tệp đã bị sửa tay — bản sửa được lưu `.bak` trong %s/ rồi mới ghi đè" % (kq["sua_tay_da_luu"], THU_MUC_BAN_SUA_TAY))
        if kq["sua_tay_da_luu"] > TRAN_BAN_SUA_TAY and duong_manifest_bong(vault) is not None:
            noi("  ⚠ Nhiều hơn tay người sửa trong một lượt: có thể hai lượt ghi chen nhau hoặc OneDrive lùi bản. Bản lưu từ tệp thứ %d để "
                "ngoài OneDrive: %s" % (TRAN_BAN_SUA_TAY + 1, duong_manifest_bong(vault).parent / "ban-sua-tay"))
    if so_bong:
        noi("  ⟲ Manifest trong vault CŨ hơn bản ghi bóng ngoài OneDrive (đám mây lùi bản?) — đã gộp %d khoá tệp hệ: tệp vắng vẫn "
            "không tạo lại, tệp hệ còn trên đĩa không thành tệp lạ" % so_bong)
    if nhan_lai:
        noi("  ✓ Nhận lại %d tệp khớp ĐÚNG băm bản ghi %s (ghi đè TẠI CHỖ, không xoá–tạo): %s" % (
            len(nhan_lai), a.nhan_tu_manifest, nhom_theo_thu_muc(nhan_lai)))
    if kq["tep_la_bo_qua"]:
        noi("  ⚠ %d tệp LẠ trùng tên KHÔNG bị đụng: %s — tệp hệ mất bản ghi (OneDrive lùi manifest) thì đối chiếu một manifest sao "
            "lưu bằng --nhan-tu-manifest <tệp>; ghi chú của bác sĩ thì đổi tên" % (
                len(kq["tep_la_bo_qua"]), ", ".join(kq["tep_la_bo_qua"][:3])))
    if kq["cho_thung_rac"]:
        noi("  ⏳ %d tệp hệ đã xoá trong %d ngày qua nay cần lại — CHƯA tạo lại (Thùng rác OneDrive còn bản cũ), "
            "tự tạo khi quá hạn hoặc chạy với --tao-lai-tep-vang: %s" % (
                len(kq["cho_thung_rac"]), HAN_THUNG_RAC_NGAY, nhom_theo_thu_muc(kq["cho_thung_rac"])))
    if kq["cho_tach"]:
        noi("  ⏳ %d tệp mới CHƯA tạo: OneDrive trên Mac nhầm tên của nó với một tệp cùng thư mục và sẽ ngừng đồng bộ nếu hai tệp cùng "
            "lên một lúc — tự tạo sau %d giờ: %s" % (len(kq["cho_tach"]), CHO_TACH_GIO, ", ".join(sorted(kq["cho_tach"])[:3])))
    if kq["vang"]:
        noi("  ⏸ %d tệp hệ đã sinh nay VẮNG trong vault (bác sĩ hoặc OneDrive đã dời/xoá) — KHÔNG tự tạo lại: %s. Muốn có lại thì "
            "chạy với --tao-lai-tep-vang"
            % (len(kq["vang"]), nhom_theo_thu_muc(kq["vang"])))
    if kq["doi_ten"]:
        noi("  ↻ %d tệp bị OneDrive đổi tên ngay sau khi hệ ghi, đã được tạo lại đúng tên: %s (bản đổi tên vẫn nằm cạnh, không xoá)" % (
            len(kq["doi_ten"]), ", ".join(sorted(kq["doi_ten"])[:3])))
    if kq["tao_lai"]:
        noi("  ↻ %d tệp vắng đã được TẠO LẠI theo --tao-lai-tep-vang: %s — theo dõi OneDrive vài phút" % (
            len(kq["tao_lai"]), nhom_theo_thu_muc(kq["tao_lai"])))
    if kq["giam_manh_bi_chan"]:
        noi("  ⚠ Số chủ đề xuất giảm quá %d%% so với lần trước — KHÔNG xoá bản cũ (nghi dữ liệu chưa đồng bộ đủ); "
            "chắc chắn thì thêm --chap-nhan-giam" % int(100 * (1 - NGUONG_GIAM)))
    for k in khong[:5]:
        noi("  ✗ không xuất %s: %s" % (k["tep"], k["ly_do"][:140]))
    if len(khong) > 5:
        noi("  … và %d dashboard nữa (xem «%s/Không xuất»)" % (len(khong) - 5, THU_MUC_CHI_MUC))
    for e in kq["loi"][:3]:
        noi("  ✗ lỗi ghi: %s" % e)
    if bi_ha and mc is not None and mc.chan:
        return 3                                 # chế độ chặn: máy lạ/tệp đánh dấu hỏng là LỖI lộ ra, không phải «xong»
    return 3 if kq["loi"] else 0


def lap_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Bản sao đọc một chiều của kho chứng cứ sang Obsidian (xem docstring).")
    ap.add_argument("--vault", default=None, help="thư mục vault (mặc định $EBM_OBSIDIAN_VAULT, rồi lời khai ~/.ebm-obsidian-vault.json, rồi ~/Obsidian-EBM)")
    ap.add_argument("--goc-du-lieu", default=None, help="thư mục chứa EBM-Dashboards/ (mặc định: repo này hoặc cây chính)")
    ap.add_argument("--khoi-tao", action="store_true", help="tạo vault + cấu hình đồ thị (không ghi đè tệp đã có)")
    ap.add_argument("--ap-dung", action="store_true", help="THẬT SỰ ghi vault (mặc định chỉ chạy thử)")
    ap.add_argument("--kiem", action="store_true", help="0 = mới hoặc chưa bật · 1 = đã cũ")
    ap.add_argument("--phong-nen", action="store_true", help="phóng --ap-dung ở nền nếu bản sao đã cũ")
    ap.add_argument("--trong-nen", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--im", action="store_true", help="không in gì")
    ap.add_argument("--chap-nhan-giam", action="store_true", help="cho phép xoá bản cũ dù số chủ đề giảm mạnh")
    ap.add_argument("--tao-lai-tep-vang", action="store_true",
                    help="tạo lại tệp hệ đã sinh mà nay vắng trong vault (mặc định KHÔNG tạo lại: bác sĩ/OneDrive đã dời hoặc xoá)")
    ap.add_argument("--nhan-tu-manifest", default=None, metavar="TỆP",
                    help="nhận lại tệp lạ khớp ĐÚNG băm bản ghi của hệ trong manifest này (vd manifest của bản sao lưu vault)")
    ap.add_argument("--hom-nay", default=None, help=argparse.SUPPRESS)
    return ap


def main(argv: list[str] | None = None) -> int:
    return chay(lap_parser().parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
