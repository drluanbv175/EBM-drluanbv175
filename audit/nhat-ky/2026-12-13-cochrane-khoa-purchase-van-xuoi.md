# 13/12/2026 — Khoá «Purchase» của Cochrane báo khoá nhầm bài đọc được (chữ «purchase» trong văn xuôi)

## Hiện tượng
Làn Chrome, phiên 20261213-095203: PMID 37702300 (CD000254.pub5, «Antioxidant vitamin and mineral supplements for slowing the
progression of age-related macular degeneration») hiện đủ 124 788 ký tự thân bài trên Chrome của bác sĩ nhưng bộ lưu trả
«khoá trong thân bài: purchase» — không tạo nút tải, bài kẹt trong hàng chờ.

## Nguyên nhân gốc
Khoá `cochrane_library.khoa` là `\bPurchase\b` với cờ `i` trên TOÀN văn bản vùng bài. Bản vá 11/11/2026 (ranh giới từ) chỉ chặn
«purchased»/«purchasers»; câu văn xuôi «readily available for purchase without prescription» vẫn khớp. Khoá đang dò một TỪ, trong
khi dấu tường phí thật là một CỤM («Purchase this review…», «Purchase PDF») hoặc nút «Purchase» đứng riêng một dòng.

## Hiệu chỉnh
Khoá chỉ khớp cụm tường phí `\bPurchase (?:this|the full|access|options|PDF)\b` hoặc dòng chỉ có «Purchase»; «Sign in to read»,
«Get access», «Subscribe to» giữ nguyên. Sàn 12 000 ký tự thân bài vẫn chặn trang chỉ có tóm tắt.

## Đánh giá lại sau sửa
`tools/test_lan_chrome_dau_tai_khoan_20261110.py` thêm 5 ca (câu thật của PMID 37702300, «Cost of purchase…», nút dòng riêng,
«Purchase PDF», «Purchase access…»): 51/51 test làn Chrome xanh; đột biến 3/3 bị bắt (về khoá cũ · bỏ nhánh nút dòng riêng · bỏ
nhánh cụm tường phí).

Cần bác sĩ kiểm chứng.
