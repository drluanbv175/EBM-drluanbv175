# 04/12/2026 — CI giả lập PLS-SEM đỏ giả vì pak tải gói R chậm; nay cache thư viện R

**Phát hiện:** CI của PR y khoa #502 (Q3 chuỗi điều khoản). `gia-lap-ok` đỏ vì job
`gia-lap (cross_sectional_pls_sem)` bị GitHub huỷ ở mốc `timeout-minutes: 40` («The operation was canceled»).
Trước lúc bị huỷ, không bước kiểm nào báo thất bại.

## Nguyên nhân gốc (đo trên log CI, 04/12/2026)

- Bước «Cài R + seminr/cSEM» dùng `pak::pkg_install` tải 146,91 MB gói nhị phân từ Posit Package Manager. Mỗi lượt
  tải lại từ đầu vì job không có cache.
- Thời gian tải:

  | Lượt | Thời gian tải gói R |
  |---|---|
  | lượt xanh trước của chính nhánh | 36 giây |
  | lượt xanh trên nhánh nền | 1m10s |
  | lượt đỏ | **26m49s** |

- Bản thân kịch bản cần khoảng 14 phút, nên phần còn lại của 40 phút không đủ. Mạng phía GitHub chậm, mã không lỗi.
  Chạy lại riêng job hỏng (`gh run rerun 47251305732 --failed`) thì xanh.
- Lớp sâu hơn: mỗi lượt CI phụ thuộc hoàn toàn vào tốc độ tải từ một kho ngoài. Một job đỏ vì hết giờ lại không chỉ
  ra bước nào chậm.

## Đã sửa (repo y khoa, PR #503)

`.github/workflows/gia-lap-16.yml`, chỉ áp cho kịch bản `r: true`:

1. **Cài R (apt) và định khoá cache.** Khoá gồm `/etc/os-release`, `RUNNER_ARCH`, phiên bản R, băm
   (`cau_noi_r.GOI_CAN`, `EBM_KHO_CRAN`) và tháng UTC.
2. **Khôi phục cache** (`actions/cache/restore`), chỉ khi khớp **đúng** khoá. Không dùng `restore-keys`: với
   `upgrade = FALSE`, pak sẽ giữ nguyên gói cũ của khoá gần đúng rồi lưu lại dưới khoá mới, nên gói bị đóng băng
   mãi.
3. **Cài gói qua pak.** Cache khớp thì bỏ qua. `pak::sysreqs_fix_installed(library = lib)` luôn chạy, vì các thư viện
   hệ thống (libglpk, libv8…) không nằm trong cache. Bước này có mốc riêng 20 phút, để mạng chậm làm đỏ đúng bước này.
4. **Kiểm** bằng `cau_noi_r.py cai-goi --ap-dung` và `pls_sem.py kiem`. Phép kiểm giữ nguyên như trước.
5. **Lưu cache** (`actions/cache/save`), chỉ khi chưa khớp khoá **và** bước kiểm đã đạt.

Job vẫn giữ 40 phút; không nới thời hạn để che lỗi. `actions/cache` v6.1.0 được ghim bằng SHA.

## Kiểm hồi quy

- `tests/test_ci_cache_thu_vien_r_20261204.py` (6 ca):
  - thứ tự bước, khớp đúng khoá, điều kiện lưu, nhánh bỏ pak;
  - `sysreqs_fix_installed` nằm ngoài khối if/else;
  - mọi action ghim SHA;
  - chạy thật bước định khoá bằng bash, với shim thay sudo, Rscript và python. Khoá đổi khi đổi R, GOI_CAN, kho, hệ
    điều hành hay kiến trúc, và khoá tất định.
- Sổ đột biến thêm 11 mục `KC-CI-RCACHE-*`. Bắt được 11/11. Cả sổ (145 mục) không lệch mã.

## Bài học

- Job giả lập đỏ vì hết giờ thì đọc thời gian bước cài R trong log **trước khi** nghi mã.
- Đo 04/12/2026: runner `ubuntu-latest` nay là Ubuntu 26.04 (resolute), cài R 4.5.2. Trong khi đó `EBM_KHO_CRAN`
  vẫn trỏ kho nhị phân `__linux__/noble` (24.04). Hiện vẫn chạy được, nhưng nhãn hệ đã lệch; khoá cache có
  `os-release`, nên khi đổi kho hay đổi runner thì cache tự tách.

Cần bác sĩ kiểm chứng.
