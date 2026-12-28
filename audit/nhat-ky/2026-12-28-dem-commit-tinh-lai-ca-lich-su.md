# 28/12/2026 — Hòm việc quá 120 giây vì mỗi lượt tính lại mã bản vá của cả lịch sử (YC-21)

**Triệu chứng.** Lượt sinh bảng hòm việc lúc 12:24 mất 123,8 giây, quá ngưỡng 120 của YC-21, nên điều kiện «lop_he» của bản khoá đỏ. Đây là lỗi đầu tiên mà phép đo của tác vụ tuần
(`2026-12-28-bao-tri-va-loi-he-nghien-cuu-tuan.md`) nêu ra.

**Nguyên nhân gốc.** Lấy mẫu ngăn xếp một lượt 60 giây: 48 giây là `dem_commit_chua_co_tren_remote`. Hàm này so commit cục bộ với nhánh chính bằng mã bản vá, và mỗi lượt lại tính mã
của mọi commit từ mốc chung (khoảng 2.000 ở kho gốc, 2.500 ở kho y khoa), rồi trộn thử lại từng commit merge (280 lệnh). Mỗi tuần thêm commit nên mỗi tuần chậm thêm; lần tối ưu
08/12 giảm số lệnh chứ chưa bỏ phần tính lại.

**Vá.** Hai kết quả ấy bất biến theo SHA. Nay nhớ trong `ebm-nho-bat-bien.json` ở thư mục git chung của từng kho (ngoài OneDrive, mọi worktree dùng chung), mỗi lượt chỉ tính commit
mới. Khoá của bộ nhớ gồm phiên bản git, cấu hình `diff.*` và việc kho có bị cắt nông không; đổi một thứ, tệp hỏng hay tệp lạ thì tính lại từ đầu.

| Kho | Trước | Lượt đầu sau vá | Các lượt sau |
|---|---|---|---|
| gốc | 11,9–23,8 giây | 20,1 giây | 3,2 giây |
| y khoa | 29,0–33,8 giây | 39,8 giây | 2,5 giây |

Kết quả trên hai kho thật giống hệt bản cũ (số commit, tên nhánh, bốn danh sách chi tiết), đo cùng lúc trên cùng trạng thái.

**Lỗi thứ hai lộ ra khi viết phép thử.** `_merge_sach` coi đầu ra rỗng là «trộn sạch», mà lệnh quá giờ cũng trả rỗng, nên một commit merge có thể chưa đẩy bị bỏ khỏi số đếm. Nay git phải in
đúng mã commit thì mới tính là đã chạy xong; lỗi hay quá giờ thì giữ commit trong số đếm và không nhớ.

**Kiểm.** `tools/test_tu_de_xuat_viec_20261228_nho_bat_bien.py` (10 phép thử, so với `git cherry` thật) cùng 46 phép thử cũ của phép đếm này; 24 lỗi giả cài vào đều bị bắt. Số đo là ảnh chụp
ngày 28/12/2026. Cần bác sĩ kiểm chứng.
