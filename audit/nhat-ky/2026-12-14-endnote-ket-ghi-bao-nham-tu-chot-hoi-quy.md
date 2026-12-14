# 14/12/2026 — Cờ «EndNote KẸT GHI» bị chốt hồi quy BH165 ghi nhầm (EndNote giả chạy ngoài pytest)

Mã BH: **BH189** (mới). Liên quan: BH165, BH169, giác quan kẹt ghi thêm cùng ngày (PR #776,
`2026-12-14-endnote-ket-ghi-lan-hai-khong-giac-quan.md`).

## Đo được (14/12/2026 tối)

- `~/.ebm-endnote-ket-ghi.json` ghi `ket_ghi: true` hai lần, lúc 20:05:42 và 20:29:57. Tệp ghi `nguon: "nhap"` và
  `chi_tiet` «nhập 2 trích dẫn, 0 bài vào thư viện (WebDashboard_EBM_VanDeCuThe_THA_20261019.html)». Mẫu là PMID 39210715 ·
  40811497. `lenh_chay_lai` trỏ vào một thư mục tạm `/var/folders/.../T/tmp…/`.
- Các dữ kiện trên khớp đúng với chốt `bh165_nhap_endnote_dem_that_va_cong_cu_neo_dashboard` trong
  `tools/chot_hoi_quy_bai_hoc.py`. Chốt đó dùng EndNote GIẢ `_EnImLang` có lệnh nhập im lặng, dựng dashboard THA trong thư
  mục tạm, rồi gọi `nap_chu_de(..., ap_dung=True)`.
- Hậu quả:
  - hòm việc hiện 🔴 «👤 EndNote đang KẸT GHI»;
  - cửa ghi `khoa_ghi_endnote.cho_phep_ghi` chặn ghi thật (`EndNoteDangKetGhi`);
  - chốt BH169 đỏ theo lúc 20:30, báo «lệnh ghi của EndNoteMac chạy khi máy chủ chưa giữ khoá». Lý do là cửa ghi trong chốt
    đó đọc cờ kẹt THẬT và ném lỗi trước khi lệnh giả lập chạy.
- Phiên chính đã đặt lại cờ lúc 20:50 bằng `python3 tools/endnote_ket_ghi.py --dat-lai "…"`.

## Nguyên nhân gốc

1. Các điểm báo trong `tools/nap_endnote_chu_de.py` không phân biệt EndNote thật với EndNote giả. Có năm điểm:
   - `gan_tep`;
   - `them_tep`;
   - `ghi_truong` (cả lô không khớp, hoặc có bản khớp);
   - `nap_chu_de` (nhập mà 0 bài vào, hoặc có bài vào).

   Cả năm gọi `bao_ket_ghi` / `bao_ghi_duoc` với BẤT KỲ đối tượng `endnote` nào được truyền vào.
2. Rào duy nhất là «no-op dưới pytest» của `endnote_ket_ghi.duong_dan_tep()`. Lượt nền `chot_hoi_quy_nen.py --chay` chạy
   chốt NGOÀI pytest, nên rào này không có tác dụng.
3. Chiều ngược lại nguy hiểm không kém. Một EndNote giả nhập THÀNH CÔNG sẽ gọi `bao_ghi_duoc` và XOÁ cờ kẹt thật. Kết quả là
   xanh giả đúng lúc phiên EndNote của bác sĩ đang kẹt.

Trạng thái kẹt ghi là một sự thật về PHIÊN EndNote của bác sĩ. Vì vậy chỉ lệnh đã đi tới EndNote thật mới được kết luận về nó.

## Cách vá

1. **Chặn tại nguồn** (`nap_endnote_chu_de.py`):
   - `bao_ket_ghi(endnote, …)` và `bao_ghi_duoc(endnote, …)` nay BẮT BUỘC nhận đối tượng EndNote. Cả năm điểm gọi đều truyền
     `self` hoặc `endnote`.
   - Hai hàm này chỉ tác động khi `la_backend_that(endnote)` đúng. Điều kiện là thể hiện của lớp `EndNoteMac` GỐC, và
     `_chay` (cửa duy nhất gửi AppleScript) còn nguyên: không bị lớp con thay, không bị vá ở mức lớp, không bị gán đè trên
     thể hiện.
   - Lớp gốc và `_chay` gốc được chụp lúc nạp mô-đun (`_LOP_ENDNOTE_THAT`, `_CHAY_THAT`). Nhờ vậy, test thay tên
     `EndNoteMac` của mô-đun (như `test_endnote_danh_muc_de_tai_hang_cho_20261025.py`) cũng không lừa được cửa kiểm.
   - Cửa kiểm không dựa vào tên cửa sổ hay tên thư viện.
2. **Phòng thủ ở lượt chốt** (`chot_hoi_quy_bai_hoc.py`):
   - `main()` chạy MỌI chốt trong `cach_ly_trang_thai_that()`. Khối này trỏ `EBM_ENDNOTE_KET_GHI_TEP` và
     `EBM_ENDNOTE_CHO_VAO_NHOM` vào thư mục tạm, rồi trả lại giá trị cũ khi ra.
   - Kết quả: chốt chạy ngoài pytest không ghi, không xoá, cũng không ĐỌC cờ thật. Phần «đọc» là phần đã làm BH169 đỏ giả.
   - BH165 cũng tự bọc lời gọi `nap_chu_de` trong khối cách ly, nên gọi lẻ hàm chốt vẫn an toàn.

## Kiểm hồi quy

- **Chốt BH189** (`bh189_ket_ghi_endnote_chi_do_backend_that`) kiểm hành vi ngoại tuyến, dùng tệp cờ tạm:
  1. EndNote giả nhập im lặng ⇒ không ghi cờ;
  2. cờ kẹt có sẵn + EndNote giả nhập thành công ⇒ cờ giữ nguyên;
  3. EndNoteMac có `_chay` bị thay (lớp con, hoặc gán trên thể hiện) ghi cả lô không khớp ⇒ không ghi cờ;
  4. đối chứng dương: EndNoteMac với `_chay` nguyên vẫn được báo kẹt, rồi hết kẹt;
  5. `main()` chạy vòng `BAI_HOC` trong `cach_ly_trang_thai_that()`, khớp dòng thi hành bằng AST.
- **Kiểm đột biến chốt BH189:** 7/7 đột biến bị bắt đúng chỗ, phục hồi thì xanh. Các đột biến đã thử:
  - bỏ cửa ở `bao_ket_ghi`;
  - bỏ cửa ở `bao_ghi_duoc`;
  - bỏ kiểm `_chay` của lớp;
  - bỏ kiểm `_chay` trên thể hiện;
  - `la_backend_that` luôn False;
  - `main()` bỏ khối cách ly;
  - khối cách ly không đặt biến.
- **Test pytest** (`tools/test_endnote_ket_ghi_20261214.py` §⑥) thêm 6 test, chạy ở chế độ «ngoài pytest» (xoá
  `PYTEST_CURRENT_TEST`):
  - EndNote giả nhập im lặng hoặc nhập được ⇒ không ghi, không xoá cờ;
  - EndNoteMac có `_chay` bị thay ⇒ không ghi;
  - `la_backend_that` phân loại đúng, kể cả khi vá ở mức lớp và khi thay tên `EndNoteMac`;
  - đối chứng dương với `_chay` nguyên (chỉ thay `subprocess.run`);
  - BH189 xanh dưới pytest và trả lại biến môi trường.

  Các test ②/② bis cũ dùng EndNote giả để kiểm LOGIC phát hiện, nay khai rõ fixture `coi_la_that`. Kiểm đột biến pytest:
  - năm đột biến của cửa kiểm, mỗi đột biến làm 2–3 test đỏ;
  - hai đột biến «so với tên toàn cục» (M8, M9) cũng bị bắt.
- **Trọn bộ** `python3 tools/chot_hoi_quy_bai_hoc.py` trên worktree: 150/188 ✓, 38 ⚪ ngoài phạm vi bản sao trần, 0 tái
  phát. BH165, BH169 và BH189 cùng xanh. Lượt này chạy SAU khi cờ thật đã ở trạng thái kẹt THẬT lúc 21:01 (mô tả ở phần
  dưới), và BH169 vẫn xanh nhờ khối cách ly.
- **Test EndNote liên quan:** 445 đạt, 2 bỏ qua.
- **Tệp thật không đổi:** băm `~/.ebm-endnote-ket-ghi.json` và `~/.ebm-endnote-cho-vao-nhom.json` giữ nguyên qua mọi lượt chốt,
  test và đột biến.

## Ghi chú (ảnh chụp lúc đo)

Lúc 21:01:39 tệp cờ thật chuyển sang `ket_ghi: true`. Nguồn là lượt nạp THẬT của phiên chính:
`nap_endnote_chu_de.py --file …ChamSocMat_BanDau_NgoaiTru_20261214.html --ap-dung`, PID 9689, EndNote thật PID 58706.
Lượt đó nhập 25 trích dẫn, 0 bài vào thư viện. Đây là tín hiệu thật (đúng việc giác quan phải làm), không phải báo nhầm, nên
không đặt lại.
