# 23/12/2026 — Lane CI macOS chuyển sang máy Intel vì GitHub thiếu máy arm64

Tiếp theo `2026-12-22-ci-do-vi-thieu-may-macos.md`. Bác sĩ hai lần báo «PR đỏ» trong khi mã không lỗi.

## Số đo (GitHub API, 717 lượt `kiem-tinh-da-nen`, 12/12 tới tối 23/12/2026)

565 lần chạy job `kiem-ket-noi-macos`, tính cả các lần chạy lại. Phân loại bằng chú thích của GitHub trên từng job:

| Kết cục | Số lần | Dấu hiệu |
|---|---|---|
| Xanh | 409 | chờ máy trung vị 4,6 phút, p90 47 phút, lâu nhất 504 phút |
| Huỷ vì không có máy | 122 | «The job was not acquired by Runner of type hosted even after multiple attempts»; từ lúc tạo tới lúc huỷ trung vị 17,8 phút, lâu nhất 250 phút |
| Huỷ vì có commit mới | 30 | «Canceling since a higher priority waiting request…», hoặc bị huỷ mà không có câu thiếu máy |
| Đỏ thật | 1 | bước chạy trả mã 1 |
| Chưa xong lúc đo | 3 | |

- Riêng 22–23/12 (giờ UTC): 86 lần thiếu máy, 91 lần xanh, 1 lần đỏ thật. Tức 86/178 (48 %) lần không bị commit mới thay là không được cấp máy.
- Cả 122 lần đó có mọi lane Linux/Windows xanh, thuộc 90 lượt; 50 lần nằm trên `master`, nơi công cụ chạy lại tự động không xét tới.
- Trong chính các lượt đó, lane ubuntu 3.11 chỉ chờ trung vị 0,3 phút. Đỉnh số job macOS chạy cùng lúc là 3, dưới trần 5 của gói Free.
  Vậy nghẽn ở kho máy arm64 của GitHub, không ở trần của tài khoản. GitHub cũng ghi trên job: «Due to capacity constraints, jobs
  targeting macOS arm64 runners may experience longer queue times».

## Tài liệu GitHub (đọc 23/12/2026)

- Máy chuẩn cho repo công khai: Intel là `macos-15-intel`, `macos-26-intel`; arm64 là `macos-latest`, `macos-15`, `macos-26`.
  Miễn phí cho repo công khai. <https://docs.github.com/en/actions/reference/runners/github-hosted-runners>
- Trần cùng lúc của gói Free: 20 job, trong đó tối đa 5 job macOS. <https://docs.github.com/en/actions/reference/limits>
- `macos-26-intel` phát hành chính thức 26/02/2026; bài không nêu ngày ngừng.
  <https://github.blog/changelog/2026-02-26-macos-26-is-now-generally-available-for-github-hosted-runners/>
- Ảnh macOS 15 (gồm `macos-15-intel`) ngừng hẳn 29/11/2027. <https://github.com/actions/runner-images/issues/15456>
- Thông báo 19/09/2025 nói GitHub thôi hỗ trợ Intel trên macOS sau khi bỏ ảnh macOS 15. Chưa thấy nguồn nào nói riêng cho
  `macos-26-intel`, nên lấy 29/11/2027 làm mốc phải xem lại sớm nhất.
  <https://github.blog/changelog/2025-09-19-github-actions-macos-13-runner-image-is-closing-down/>

## Sửa

- `runs-on: macos-latest` thành `macos-26-intel`. Cùng macOS 26, cùng Python 3.14, giữ nguyên mọi bước và mọi chốt. `ci-ok` không đổi:
  huỷ hay bỏ qua vẫn là đỏ.
- `tools/test_ci_macos_chot_ket_noi_20261212.py`: đúng một job macOS, đúng nhãn đã chọn, và nhãn macOS không được đứng ở chỗ nào khác
  (kể cả trong ma trận). Chặt hơn bản cũ, vốn chỉ đếm job mang nhãn `macos-latest`.
- Không chọn «chỉ chạy khi PR đụng tệp kết nối»: bớt phạm vi kiểm. Không chọn «chỉ ghi rõ lý do đỏ»: PR vẫn đỏ.

## Kiểm hồi quy và đột biến

Bản gốc xanh trước và sau (9/9). 13/13 đột biến đỏ đúng chỗ: về `macos-latest` · `macos-26` (arm64) · `macos-15-intel` · ubuntu · ubuntu
với nhãn đúng chỉ còn trong chú thích · thêm job macOS thứ hai · thêm `macos-latest` vào ma trận · `ci-ok` bỏ job macOS khỏi `needs` ·
`ci-ok` chỉ chặn `failure` · `ci-ok` bỏ `always()` · bỏ `--chay` · `continue-on-error` cả job · `if: false` ở bước chốt.
`nguyen_tac_ket_noi.py kiem --chay` ở máy: mã 0, 409 phép thử xanh.

## Giới hạn

- Máy Mac của bác sĩ là arm64, CI nay là x86_64. `tools/*.py` không có chỗ nào đọc kiến trúc CPU (đã grep `platform.machine`, `arm64`,
  `x86_64`, `/opt/homebrew`), nhưng một lỗi chỉ có trên arm64 sẽ không lộ ở lane này.
- Kho máy Intel cũng có thể thiếu về sau. Khi đó job vẫn đỏ, và `tools/don_luot_ci_phi.py` vẫn chạy lại như cũ.
- Nhánh mở trước bản sửa còn dùng nhãn cũ cho tới khi nhập `master`.

## Hoàn tác

Trả `runs-on` về `macos-latest` và `NHAN_MAC` trong phép thử về cùng giá trị.
