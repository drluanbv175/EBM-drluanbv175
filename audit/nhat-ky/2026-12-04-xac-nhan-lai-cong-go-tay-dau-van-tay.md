# 04/12/2026 — Xác nhận lại cổng sau CAPA phải gõ tay dấu vân tay vào study_meta.json: thêm gói ký `xac_nhan_lai_cong.py`

Bác sĩ (nguyên văn, 04/12/2026): «Gộp tất cả các PR khi cxanh và tiếp tục nâng cấp giúp tôi».

## Sự cố

- Gộp y khoa #491 (CAPA-20261203-01, BTM) thêm R10–R13 vào sổ rủi ro G1, nên dấu vân tay nội dung G1 đổi từ
  bf5ea4ffe3612398 thành 01bae922182beffc. G1-HUMAN-08 về REVIEW: đúng thiết kế xác nhận gắn dấu (CHUNG-C, 04/10/2026).
- Governor chỉ ghi «👤 chờ người [PI]» kèm lệnh `hoi_dong_cong.py trach-nhiem`, tức là một bảng trách nhiệm chứ không
  phải gói ký. Muốn xác nhận lại, PI phải tự mở `study_meta.json`, gõ tay chuỗi hex 16 ký tự cùng giờ ISO-8601. Việc
  này dễ sai, và không để lại bản ghi «xác nhận lại vì sao, từ dấu nào sang dấu nào».
- Bốn cổng dùng cùng cơ chế này (G0-HUMAN-07, G1-HUMAN-08, G3-HUMAN-06, G4-HUMAN-08). Mỗi CAPA sửa nội dung một cổng
  đã chốt đều gặp lại tình huống trên.

## Nguyên nhân gốc

- Bộ chấm in dấu hiện tại trong lời hướng dẫn, nhưng không có làn nào biến dòng hướng dẫn đó thành gói ký có rào thẩm
  quyền. C1a có các nút «Chot GN C1a.command» riêng cho từng đề tài, BTM thì không có; không có công cụ chung cho mọi
  đề tài.

## Cách vá

- **Repo y khoa:**
  - Công cụ mới `tools/xac_nhan_lai_cong.py`.
    - Chế độ xem (agent chạy được) chấm sống cổng bằng `evaluate_study` của chính bộ chấm. Gói in ra gồm tiêu chí, lý
      do REVIEW, dấu cũ → dấu hiện tại, và tài liệu phải đọc lại kèm SHA-256.
    - Gói cũng nêu DỰ KIẾN sau khi xác nhận, bằng cách chấm thử trên bản sao tạm. Dự kiến không PASS nghĩa là còn điều
      kiện khác chưa đạt, nên công cụ không mời ký.
    - `--xac-nhan` chỉ chạy được ở terminal có người: stdin không phải terminal thì mã 3, giống `trinh_ky_cong.py`.
      Người ký phải gõ đúng `DONG-Y`. Công cụ ghi đúng hai trường `reviewed_at` và `dau_van_tay_chot`, chấm lại trên tệp
      thật; chưa PASS thì hoàn nguyên nguyên byte. PASS thì ghi lại báo cáo chất lượng và nối biên nhận vào
      `exports/<mã>/XAC_NHAN_LAI_CONG.jsonl`.
    - Dấu luôn lấy từ bộ chấm. Hai nguồn trong báo cáo lệch nhau thì báo «không đo được», không ghi.
  - Governor: việc 👤 của bốn tiêu chí trên giờ trỏ tới lệnh gói ký, không còn trỏ tới bảng trách nhiệm.
  - Đăng ký công cụ vào `config/phan_cong_cong_cu.json`: chủ `dieu-phoi-nghien-cuu`, dùng phụ là điều phối G0/G1/G3/G4.
- **Repo gốc:** dạy `dieu-phoi-nghien-cuu`, thêm vào mục «Xác nhận của người gắn DẤU VÂN TAY».

## Kiểm

- `tests/test_xac_nhan_lai_cong_20261204.py`: 16 test.
  - Phần lớn dùng bộ chấm giả cùng luật `cong_song.xac_nhan_gan_noi_dung`.
  - Một test chạy bộ chấm G1 THẬT trên bản sao tạm của BTM: dấu cũ thì REVIEW, xác nhận xong thì PASS; ngoài hai
    trường xác nhận, study_meta không đổi.
- Đột biến 10/10 bị bắt, phục hồi xanh: bỏ rào terminal · DONG-Y không phân biệt hoa thường · bỏ hoàn nguyên · bỏ chấm
  thử · bỏ kiểm hai nguồn dấu · ghi thêm cờ xác nhận · chấm thử trên tệp thật · bỏ biên nhận · governor luôn trả lệnh
  mặc định · governor bỏ khớp cổng.
- Chạy chế độ xem trên BTM thật (04/12/2026): G1-HUMAN-08 REVIEW, dấu bf5ea4ffe3612398 → 01bae922182beffc, dự kiến
  PASS. Cây làm việc không bị ghi.
