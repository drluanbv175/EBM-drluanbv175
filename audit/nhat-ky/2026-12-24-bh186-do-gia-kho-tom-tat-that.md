# 24/12/2026 — Chốt BH186 đỏ giả vì phép thử đọc kho tóm tắt thật

- **Thấy gì:** lượt chốt hồi quy nền lúc 22:51 báo BH186 tái phát, «chạy lại làm đổi 1 tệp (`.ebm-manifest.json`)». Chạy riêng hai lượt sau đó đều xanh.
- **Nguyên nhân:** phép thử dựng vault và dữ liệu trong thư mục tạm, nhưng lớp tóm tắt của `tools/xuat_obsidian.py` vẫn đọc kho `TomTatChungCu` thật cạnh thư viện EndNote (`obsidian_tom_tat.thu_muc_mac_dinh`). Lúc đó một lượt dựng 40 bản tóm tắt đang ghi vào kho, nên dấu vân tay kho khác nhau giữa hai lượt sinh vault thử.
- **Sửa:** phép thử khai `EBM_TOM_TAT_THU_MUC` rỗng để tắt lớp này. Mã sinh vault không đổi: kho đổi thật thì manifest vẫn phải đổi.
- **Kiểm:** cho dấu vân tay kho đổi giữa hai lượt thì mã cũ đỏ đúng câu trên, mã mới xanh.
