# 15/12/2026 — EndNote mở hộp thoại «Database Is Read-Only» khi OneDrive đồng bộ thư viện; giác quan kẹt ghi chưa thấy nguyên nhân

Mã BH: **BH190** (mới). Liên quan: giác quan kẹt ghi (PR #776, `2026-12-14-endnote-ket-ghi-lan-hai-khong-giac-quan.md`),
BH189 (cờ kẹt chỉ do backend thật ghi, `2026-12-14-endnote-ket-ghi-bao-nham-tu-chot-hoi-quy.md`), sự cố 13/12
(`2026-12-13-gan-endnote-phien-ket-ghi.md`).

## Đo được (15/12/2026 sáng)

Ảnh chụp, không phải hiện trạng:

- 05:25 (phiên chính): EndNote 2025, PID 5662, khởi động lại lúc 04:56, đang mở một hộp thoại modal.
  - Cửa sổ 1: subrole AXDialog, AXModal=true, tên rỗng, một nút OK.
  - Chữ đọc qua System Events: «EndNote, Service Error: Database Is Read-Only».
- Trong lúc hộp thoại mở, AppleScript `import` chạy không lỗi mà không lưu: ChamSocMat 0/25, DauCanCo 0/1. Gọi `osascript`
  trực tiếp cũng ra 0.
- Thư viện nằm ở `OneDrive-Personal/EndNote/My EndNote Library.enl`; `os.access W_OK` = True; `sync_safety_check.py` báo
  ⚠️ THẬN TRỌNG (OneDrive đang tải).
- Khoảng 05:36: bác sĩ bấm OK. Sau đó lệnh nhập lưu bình thường trong CÙNG phiên PID 5662: ChamSocMat 25/25, COPD 2/2;
  thư viện 4.248 → 4.276 bản ghi (phiên «Cập nhật vấn đề EndNote và Obsidian» đo). Phiên chính đặt lại cờ bằng `--dat-lai`.
- 05:38:56: `sdb.eni` và `pdb.eni` đổi, rồi EndNote bật hộp thoại modal thứ hai cùng khuôn: AXDialog, AXModal=true, tên
  rỗng, nút OK. `lsof` chỉ thấy PID 5662 mở `.enl`/`sdb.eni`/`pdb.eni`; `sync_safety_check.py` ⚠️ (OneDrive đang tải).
  Phiên này đo lại lúc khoảng 05:45 (chỉ đọc), vẫn thấy hộp thoại đó. Lần này chữ KHÁC:
  «Database error. Please verify that no other user has this library open simultaneously with write access. If
  this error persists after restarting EndNote, then the library may be damaged. To repair it, please use the "Recover
  Library" command on the "Tools" menu.»
- Khoảng 05:53 và lúc 05:59:51, hộp thoại đã đóng; phép đo mới báo 🟢 (`do_hop_thoai`: `mo=false`, `khac=[]`).
- 14/12 lúc 04:50 cũng đã gặp đúng lỗi «Database Is Read-Only».

Trước bản vá, giác quan (`tools/endnote_ket_ghi.py`, `endnote_suc_khoe`, hòm việc) chỉ biết «kẹt ghi» qua dấu hiệu đọc lại
sau ghi. Vì vậy:

- chưa có lượt ghi phát hiện thì giác quan im;
- có rồi thì chỉ nói chung chung «⌘Q rồi mở lại», không nêu nguyên nhân, không nhắc bấm OK hay chờ OneDrive.

## Nguyên nhân gốc

- **Phía EndNote/OneDrive:** EndNote không ghi được cơ sở dữ liệu `sdb.eni` trong lúc OneDrive đang đồng bộ thư mục thư
  viện, nên báo lỗi bằng một hộp thoại modal. `W_OK` của hệ tệp vẫn True, nên phép thử quyền tệp không thấy lỗi này.
- **Phía hệ (thứ sửa được):** giác quan không có cảm biến nào nhìn vào chính tín hiệu mà EndNote đưa ra — cái hộp thoại.
  Hệ quả trái hai nguyên tắc:
  - KN-06: hỏng im lặng không ai thấy, kể cả khi bằng chứng đang hiện trên màn hình;
  - KN-04: cửa ghi vẫn cho ghi dù trạng thái đích đo được là «không ghi được».

## Cách vá

1. `tools/endnote_ket_ghi.py` thêm `do_hop_thoai()`, một phép đo CHỈ ĐỌC qua System Events:
   - dùng `ps` để biết tên tiến trình, rồi kịch bản kiểm `application "<tên>" is running` TRƯỚC khi đọc;
   - không `tell` EndNote, không bấm, không gõ, không đóng (KN-08);
   - quá giờ 8 giây trong AppleScript, 15 giây ở `subprocess`;
   - đệm 5 giây theo phiên EndNote, vì cửa ghi gọi trước MỖI lệnh ghi;
   - thiếu quyền Trợ năng, System Events lỗi, `ps` lỗi hay đầu ra sai khuôn ⇒ `do_duoc: False`;
   - KHÔNG đo (`do_duoc: None`) khi dưới pytest, ngoài macOS, hoặc khi `EBM_ENDNOTE_HOP_THOAI=0`. Test luôn tiêm bộ chạy giả.
2. Phân loại theo chữ của hộp thoại modal:
   - «read-only» ⇒ `nguyen_nhan = thu_vien_chi_doc`;
   - «database error» hay «write access» ⇒ `loi_csdl_ghi`;
   - hộp thoại modal khác chỉ được liệt kê (`hop_thoai.khac`), không kết luận, vì chưa đo nó có chặn ghi không (lời khuyên
     «đóng cửa sổ phụ» đã bị bác bỏ 13/12).
3. `danh_gia()` phủ phép đo hộp thoại lên trạng thái nhớ:
   - Hộp thoại lỗi đang mở ⇒ `ket_ghi` 🔴 ngay, kể cả khi tệp nhớ nói «không» hay phiên cũ đã khởi động lại. Kèm cách chữa
     theo số đo: bác sĩ bấm OK → chờ OneDrive xanh (`sync_safety_check.py`) → ⌘Q → mở lại → chạy lại lượt ghi.
     Riêng `loi_csdl_ghi`: mở lại mà vẫn lỗi thì đo cấu trúc bằng `endnote_suc_khoe.py` trước khi tính tới Recover Library.
   - Không đo được hộp thoại khi EndNote đang chạy ⇒ `khong_do_duoc` ⚪, không bao giờ «không kẹt».
   - Hộp thoại đã đóng ⇒ không giữ «kẹt» và không ghi tệp trạng thái. Lý do là số đo ~05:36: bấm OK xong ghi được trong cùng
     phiên; giữ «kẹt» tới khi khởi động lại sẽ chặn ghi oan. Kẹt không kèm hộp thoại vẫn do lượt ghi phát hiện như bản
     14/12, với `nguyen_nhan = chua_ro`.
4. Cửa ghi `khoa_ghi_endnote.kiem_ket_ghi` ném `EndNoteDangKetGhi` kèm `nguyen_nhan` và `cach_chua`. Từ đó
   `EndNoteMac._truoc_khi_ghi` → `EndNoteBoQuaGhi` báo đúng cách chữa của hộp thoại, không còn chỉ «⌘Q».
5. `endnote_suc_khoe.tinh_trang()` và hòm việc `giac_quan_endnote` hiện 🔴 ưu tiên 0, kèm lệnh
   `python3 tools/sync_safety_check.py  ·  python3 tools/endnote_ket_ghi.py`.
6. `chot_hoi_quy_bai_hoc.cach_ly_trang_thai_that()` đặt `EBM_ENDNOTE_HOP_THOAI=0` cho cả lượt chốt, cùng họ với BH189.
   Số đo phát lại đầu ra hộp thoại «Read-Only» thật qua bộ chạy giả:
   - không cách ly ⇒ BH169 ĐỎ giả, «lệnh ghi của EndNoteMac chạy khi máy chủ chưa giữ khoá»;
   - có cách ly ⇒ BH169 xanh.
7. Đã dạy agent cùng lúc: `.claude/rules/chung-cu-chi-tiet.md` (mục EndNote) nêu lệnh, nguyên nhân, cách chữa, và rằng máy
   chỉ đọc hộp thoại, không bấm thay.

## Kiểm hồi quy

- `tools/test_endnote_hop_thoai_chi_doc_20261215.py`: 36 test, ngoại tuyến, `osascript` và `ps` đều giả lập.
- Chốt mới **BH190** trong `tools/chot_hoi_quy_bai_hoc.py`.
- Sổ `sync/nguyen-tac-ket-noi.json` thêm chốt vào ô EndNote của KN-04, KN-06, KN-08, KN-09, KN-10. Khoá phiên bản 2 vẫn
  24/24 ✅.
- Kiểm đột biến (`python -B`, `PYTHONPYCACHEPREFIX` ngoài OneDrive, nền xanh trước, sao lưu và `cmp` trước, khôi phục sau
  mỗi phép): **24/24 bị bắt**. Phục hồi xanh. Các phép gồm:
  - `strip()` trần nuốt trường rỗng cuối — lỗi có thật, gặp khi đo lần đầu: Python coi \x1c–\x1f là khoảng trắng;
  - mẫu read-only / database error hỏng;
  - bỏ nhánh hộp thoại mở; «không đo được» thành «không kẹt»;
  - bỏ các rào pytest / macOS / biến cách ly;
  - bỏ kiểm `is running`; thêm `click button "OK"`; `tell` thẳng EndNote;
  - gửi lệnh khi EndNote không chạy; mọi cửa sổ thành hộp thoại; giữ trường của phiên cũ;
  - cách chữa mất bước bấm OK; bỏ mã lỗi System Events; đệm 0 giây; kẹt do lượt ghi không gắn `chua_ro`;
  - cửa ghi bỏ cách chữa hay bỏ nhánh hộp thoại; `EndNoteBoQuaGhi` / `_truoc_khi_ghi` bỏ cách chữa;
  - hòm việc bỏ lệnh đo đồng bộ; lượt chốt không tắt phép đo sống.
- Đo thật bằng `python3 tools/endnote_ket_ghi.py` (tệp cờ tạm) khi hộp thoại «Database error… write access» đang mở: báo 🔴
  «lỗi cơ sở dữ liệu khi ghi ⇒ KẸT GHI», mã 1. Sau khi hộp thoại đóng: 🟢, mã 0.

## Còn mở / không làm

- Máy KHÔNG bấm OK, không đóng hộp thoại, không thoát EndNote (KN-08). Ba bước chữa đều do bác sĩ làm.
- Chưa đo riêng việc ghi có mất hay không khi hộp thoại «Database error … write access» mở. Hệ vẫn chặn ghi như với
  «Read-Only», theo KN-04, và lời báo nói rõ là «chưa đo riêng».
- Nguyên nhân phía OneDrive (đồng bộ thư viện EndNote đang mở) là cấu hình bác sĩ đã chọn (thư viện trong OneDrive,
  19/10/2026). Đổi nơi đặt thư viện thuộc thẩm quyền bác sĩ (TQ-09), không làm ở đây.
