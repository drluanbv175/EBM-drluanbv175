# 26/12/2026 — Hồ sơ đang mở, chờ duyệt thì không có phiên bản nào được lưu

**Sai thế nào.** Hồ sơ đề tài thật lưu phiên bản bằng `tools/ho_so_rieng.py chup` (repo y khoa) sau năm chốt. Hồ sơ mở qua
CAPA để sửa rồi nằm chờ người có thẩm quyền duyệt thì chốt đỏ là đúng. Nhưng khi ấy công cụ không lưu gì: đo ngày 26/12,
49 trên 283 tệp đã sửa từ ngày 23/12 chỉ có trên đĩa, trong khi việc duyệt có thể kéo dài nhiều tuần. Hỏng một tệp là lùi
về bản trước lượt sửa.

**Vì sao.** Công cụ chỉ có một loại bản lưu là bản đạt. «Chưa đạt» và «chưa được lưu» bị coi là một.

**Đã sửa.** `chup --nhap` lưu vào nhánh `nhap` của chính kho riêng tư: chốt bí mật và dữ liệu định danh vẫn chặn cứng, bốn
chốt còn lại ghi kèm vào lời commit, nhánh `main` không đổi, `kiem` vẫn báo chưa chụp. `lay` lấy bản nháp khi nó mới hơn
`main` và nói rõ, để tệp lỡ mất không âm thầm lùi về trước lượt sửa. Lần đẩy hỏng vì mất mạng thì lần chạy sau đẩy nốt.

**Kiểm hồi quy.** `tests/test_ho_so_rieng_20261223.py` (phần `chup --nhap`), 16 đột biến `HSRN-*` trong
`config/dot_bien/kho-rieng-ban-nhap-20261226.json`; chạy khô trên hồ sơ thật: 49 tệp, chốt bí mật đạt, kho riêng không đổi.
