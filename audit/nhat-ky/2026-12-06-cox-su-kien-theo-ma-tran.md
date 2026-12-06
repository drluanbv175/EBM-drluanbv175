# 06/12/2026 — Cox G6 lấy nhầm biến thời gian làm cột biến cố: cột biến cố nay theo ma trận (vai «su_kien»)

**Phạm vi:** repo y khoa — `tools/run_g6_auto.py` (sinh script G6), `tools/cau_noi_spss.py` (cú pháp SPSS xem trước),
`tools/chay_sap_g6.py` (kiểm đặc tả), `tools/run_stats_analysis.py` (bộ máy chạy). Việc tách từ phần B M2 của
`audit/DANH-GIA-CONG-G6-PHAN-TICH-THONG-KE_20261205.md` (mục «Còn mở» của `2026-12-06-canh-tranh-tron-vong.md`); bác sĩ
giao làm ngay trong phiên: «Thực hiện tác vụ này tại đây: "Sửa Cox G6 lấy nhầm biến thời gian làm biến cố"».

## Nguyên nhân gốc

Ma trận mục tiêu–biến của đề tài sống còn khai kết cục chính là BIẾN THỜI GIAN (kiểu `thoi_gian_den_su_kien`) và chỉ
báo biến cố ở vai `su_kien` — đây là bố cục BẮT BUỘC (agent `bien-so-nghien-cuu`: khai biến cố nhị phân làm kết cục
chính bị G3-AUTO-19 chặn). Nhưng `run_g6_auto.ap_vai_tro_ma_tran` chỉ đọc vai `thoi_gian`, gán kết cục chính vào
`outcome`, và mọi đường Cox/Kaplan–Meier dùng `outcome` làm cột biến cố. Đo 06/12/2026 bằng `run_g6_auto.main()` trên
bố cục biến của kịch bản `thuan_tap_song_con` (bản chưa vá, HEAD 4e3aa3b3): `03_analysis.R` sinh
`Surv(time = df$thoi_gian_den_gay, event = df$thoi_gian_den_gay)` (cả công thức MI), CLI Python mặc định
`--outcome thoi_gian_den_gay`, cú pháp SPSS xem trước `COXREG thoi_gian_den_gay /STATUS=thoi_gian_den_gay(1)` và
`KM … /STATUS=thoi_gian_den_gay(1)` (chỉ người có thời gian đúng 1 tháng bị tính là biến cố); vai `su_kien`
(`gay_xuong`) bị bỏ qua. Sau bản vá cùng phép đo: `Surv(time = df$thoi_gian_den_gay, event = df$gay_xuong)`,
`/STATUS=gay_xuong(1)`. Lỗi không lộ ở trọn vòng vì ước lượng chính thức đi qua `G6_DAC_TA_SAP.json` do kịch bản soạn
tay (`time`/`event` đúng) — tức là mọi đề tài sống còn THẬT nhận script R/Python/SPSS sai cột biến cố, và không có chốt
nào chặn một đặc tả khai `event` trùng `time` (biến thời gian làm cột biến cố ⇒ mọi giá trị > 0 là «biến cố», HR vô
nghĩa mà vẫn chạy ra số).

## Cách vá (sửa tại nguồn khâu G6, mọi đường)

1. `run_g6_auto.ap_su_kien_cox` (gọi ngay sau vai trò ma trận, chỉ cho thiết kế Cox — `_is_cox_like`; bỏ qua nguy cơ
   cạnh tranh và phân tích đặc thù): nhận ba bố cục — (1) kết cục chính là biến thời gian + vai `su_kien`; (2) SAP §2 gọi
   kết cục chính là chính biến `su_kien`, ma trận gọi là biến thời gian; (3) bố cục cũ (kết cục chính là chỉ báo, vai
   `thoi_gian` riêng) giữ nguyên. Ghi `su_kien_col` + `time_col`; `outcome` (hợp đồng SAP/ma trận) không đổi.
2. DỪNG kèm việc tiếp (G6 không đoán theo tên biến) khi: kết cục chính là biến thời gian mà ma trận thiếu vai `su_kien`
   (kể cả không có ma trận mà kết cục trùng biến thời gian dò được); ma trận khai hai biến thời gian khác nhau; biến
   `su_kien` vắng trong từ điển G5; Choices của biến ngoài mã 0/1 hoặc thiếu mã 1.
3. Một hàm chung `_cot_bien_co(v)` cho mọi đường: khuôn R thuần tập và RCT (`Surv()`, công thức MI), CLI Python Cox,
   độ nhạy Cox, cú pháp SPSS xem trước, khối A7 (lệnh chạy, bảng vai trò biến có dòng «Chỉ báo biến cố»), danh sách biến
   R nạp (`bien_can_cho_r`), kiểm định danh R, checkpoint (`variables_detected.su_kien_col`).
4. Chốt ở nơi chạy thật: `chay_sap_g6.py kiem` báo LỖI khi `event` trùng `time`; `run_stats_analysis.py` DỪNG trước khi
   mở dữ liệu khi `--event` trùng `--time`.
5. Dạy agent cùng lúc: `phan-tich-thong-ke` (cột biến cố theo ma trận, soạn đặc tả `time`/`event`) và
   `bien-so-nghien-cuu` (dòng `su_kien` là nguồn cột biến cố; điều kiện G6 dừng).

## Kiểm hồi quy

`tests/test_g6_cox_su_kien_20261206.py` (31 ca, gồm một ca đầu–cuối `run_g6_auto.main()` trên thuần tập Cox dựng tay);
20 mục đột biến `COX-SK-*` trong `config/dot_bien_dinh_ky.json` (đo 06/12/2026 trên bản sao: 20/20 bị bắt). Trọn vòng
`cohort_cox` (kịch bản `thuan_tap_song_con`, chế độ CI `USE_MOCK_SOURCES=true GIA_LAP_A12_CHI_KHO=1`, đo 06/12/2026 sau
bản vá): G2–G10 PASS, G10 `PASS_G10_RELEASE_PACKAGE_LOCKED`, 0 ô lỗi máy, nhất quán xuyên cổng sau G10 26/26 trục khớp,
`kiem_gia_lap_16.py --kich-ban cohort_cox` 1/1 đạt; N 4300; `03_analysis.R` của đề tài giả lập
`Surv(time = df$thoi_gian_den_gay, event = df$gay_xuong)`, cú pháp SPSS `/STATUS=gay_xuong(1)`, checkpoint G6
`su_kien_col = gay_xuong`. Đây là giả lập — không phải đề tài thật, không ký cổng nào. Cần bác sĩ kiểm chứng.
