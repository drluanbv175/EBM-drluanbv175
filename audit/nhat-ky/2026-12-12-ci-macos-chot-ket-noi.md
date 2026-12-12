# 12/12/2026 — Lane CI macOS cho bộ chốt §6.6 kết nối ngoài: bài st_flags chưa từng chạy thật trên CI

## Vấn đề

- `.github/workflows/kiem-tinh-da-nen.yml` có ba lane (ubuntu 3.11 · windows 3.12 · ubuntu 3.14) — KHÔNG lane nào chạy macOS.
  Lane «ubuntu + 3.14» chỉ phủ BẢN Python của máy Mac, không phủ HỆ ĐIỀU HÀNH Mac.
- Hệ quả đo được: `tools/test_endnote_ket_noi_20261019.py::test_tep_chua_tai_dem_co_dataless` (đếm tệp EndNote «chỉ còn trên
  mây» bằng `os.stat_result.st_flags | SF_DATALESS` — thuộc tính chỉ macOS/BSD có) tự `pytest.skip` khi nền tảng thiếu
  `st_flags` ⇒ skip ở cả ba lane từ ngày viết (19/10/2026). «skipped» không làm CI đỏ nên không ai thấy.
- Không thể khai bài này vào sổ chốt `sync/nguyen-tac-ket-noi.json`: sổ được chạy THẬT ở cả ba lane Linux/Windows qua bài
  `tools/test_nguyen_tac_ket_noi_20261202.py::test_chot_that_cua_he_khong_bi_bo_qua_tren_moi_truong_dang_chay` (chốt bị bỏ
  qua ⇒ đỏ) — khai vào là ba lane đỏ oan. Phải có lane macOS canh riêng.

## Cách làm

1. **Job mới `kiem-ket-noi-macos`** (`runs-on: macos-latest`, Python 3.14 = máy Mac thật 3.14.6, `timeout-minutes: 10`,
   hành động ghim SHA y như job `kiem-tinh`, chỉ `pip install pytest`). HẸP có chủ ý — không chạy cả `pytest tools/` (ba lane
   kia đã chạy):
   - bước 1: `python tools/nguyen_tac_ket_noi.py kiem --chay` — bộ chốt §6.6 chạy thật; chốt đỏ HOẶC bị bỏ qua ⇒ mã 1.
   - bước 2 (`shell: python`): gọi CHÍNH `nguyen_tac_ket_noi.chay_chot_test` (một nguồn cho phép đo «bỏ qua = đỏ») trên bài
     st_flags, thêm điều kiện phải có `1 passed` (xfail / không thu được bài cũng đỏ).
2. **`ci-ok`** `needs: [kiem-tinh, kiem-ket-noi-macos]` và đòi `needs.kiem-ket-noi-macos.result == success` (huỷ/bỏ qua là đỏ).
   `concurrency` cấp workflow giữ nguyên nên job mới cũng bị huỷ lượt cũ trên nhánh, không bao giờ huỷ trên master.
3. **Chốt mới** `tools/test_ci_macos_chot_ket_noi_20261212.py` (5 hàm, 9 test) — khai THÊM vào ô `ma_tran.KN-10.endnote.chot`
   (không đụng ô khác, không sửa chốt cũ, không sửa bản khoá `sync/khoa-dat-chuan-ket-noi.json`, không sửa chữ §6.6):
   job macOS có thật / có trần / Python 3.14 / ghim SHA · chạy đúng `kiem --chay`, không chạy cả `tools/`, không nuốt lỗi ·
   bài canh có thật và đúng là bài dựa `st_flags` · **chạy THẬT đoạn mã của bước st_flags** trong repo giả với bài giả
   pass/skip/xfail/đỏ/vắng — chỉ «pass» được mã 0 · `ci-ok` đợi job macOS và đòi success. Đọc workflow bằng văn bản (runner
   trần không có PyYAML), chỉ khớp DÒNG THI HÀNH (bỏ dòng chú thích; chú thích cuối dòng bị cắt).
4. **Test cũ** `tools/test_kiem_tinh_da_nen_workflow_20261002.py::test_co_tran_thoi_gian_cho_job_va_job_tong_ket`: (a) nhận
   `needs: [kiem-tinh, …]`; (b) cắt khối `kiem-tinh` tới tiêu đề job KẾ TIẾP thay vì tới `ci-ok` — đo 12/12: với cách cắt cũ,
   job macOS nằm giữa làm `timeout-minutes` của nó che việc job `kiem-tinh` mất trần (xanh giả); cách cắt mới bắt được (M21).

## Kiểm hồi quy + đột biến (đo 12/12/2026, worktree bản sao trần, venv chỉ có pytest, HOME giả — giả lập runner)

- Giả lập lane macOS trên MacBook (Python 3.14.6): bước 1 `kiem --chay` = 24/24 ✅, 0 🔴, **145 chốt pytest / 163 test pass,
  0 skip** (trước khi thêm chốt: 140 chốt / 154 test); bước 2: `1 chốt pytest: 1 passed` — bài st_flags CHẠY THẬT, mã 0.
- `python3 tools/nguyen_tac_ket_noi.py kiem --chay` theo đường bác sĩ (venv `~/.ebm-venv`): 24/24 ✅, 0 🔴, 145 chốt / 163 test.
- Bộ phân tích văn bản của chốt khớp PyYAML (`run` của 3 bước trùng từng dòng).
- Đột biến **21/21 đỏ đúng chỗ**, phục hồi xanh (17/17), băm workflow trước = sau:

| # | Đột biến | Bài đỏ |
|---|---|---|
| M01 | xoá job macOS | cả 9 test chốt mới |
| M02 | bỏ bước skip-là-đỏ st_flags | `bai_st_flags_duoc_canh…` + `buoc_st_flags…[*]` |
| M03 | bước st_flags luôn `sys.exit(0)` | `buoc_st_flags…[skip,xfail,do,vang]` (riêng `[pass]` xanh) |
| M04 | bỏ điều kiện «PASS thật» | `buoc_st_flags…[xfail]` |
| M05 | `ci-ok` needs bỏ job macOS | `ci_ok_doi_job_macos…` (sổ: `kiem --chay` 🔴 mã 1) |
| M06 | `ci-ok` không đòi macOS success | `ci_ok_doi_job_macos…` |
| M07 | `ci-ok` bỏ `if: always()` | `ci_ok_doi_job_macos…` + test cũ |
| M08 | `runs-on` macos → ubuntu | cả 9 test chốt mới |
| M09 | chạy cả `pytest tools/` thay bộ §6.6 | `job_macos_chay_bo_chot…` |
| M10 | bỏ `--chay` | `job_macos_chay_bo_chot…` |
| M11 | thêm `\|\| true` | `job_macos_chay_bo_chot…` |
| M12 | `continue-on-error` ở bước §6.6 | `job_macos_chay_bo_chot…` |
| M13 | lệnh §6.6 chỉ còn trong chú thích cuối dòng | `job_macos_chay_bo_chot…` |
| M14 | lệnh §6.6 chỉ còn trong dòng chú thích | `job_macos_chay_bo_chot…` |
| M15 | bỏ `timeout-minutes` job macOS | `co_dung_mot_job_macos…` |
| M16 | checkout không ghim SHA | `co_dung_mot_job_macos…` + test cũ ghim SHA |
| M17 | Python 3.14 → 3.12 | `co_dung_mot_job_macos…` |
| M18 | bước st_flags chạy bằng bash | `bai_st_flags_duoc_canh…` + `buoc_st_flags…[*]` |
| M19 | bước canh nhầm sang bài khác | `bai_st_flags_duoc_canh…` + `buoc_st_flags…[*]` |
| M20 | `continue-on-error` cả job macOS | `co_dung_mot_job_macos…` |
| M21 | (test cũ) bỏ trần job `kiem-tinh` | test cũ `co_tran_thoi_gian…` |

## Cờ / chế độ

Không có cờ: job CI chạy ở mọi push (cùng `on:` với ba lane cũ), không đọc biến môi trường bật/tắt, không đổi hành vi
công cụ nào trên máy bác sĩ. Repo công khai ⇒ phút runner macOS chuẩn không tính phí; job vẫn hẹp để lượt CI nhanh.

## Rủi ro còn lại

- Chốt mới nằm NGOÀI bản khoá đạt chuẩn (`sync/khoa-dat-chuan-ket-noi.json` v1 khoá 08/12): bánh cóc chỉ đỏ khi mất chốt
  ĐÃ khoá — gỡ 5 dòng chốt mới khỏi ô KN-10 sẽ không đỏ cho tới khi bác sĩ khoá lại phiên bản mới (`khoa --loi`).
- `macos-latest` đổi phiên bản macOS theo GitHub; chốt chỉ đòi «macOS thật», không ghim phiên bản hệ điều hành.

## Cách hoàn tác

`git revert <commit>` — hoặc tay: (1) xoá job `kiem-ket-noi-macos` khỏi `.github/workflows/kiem-tinh-da-nen.yml` và trả
`ci-ok` về `needs: [kiem-tinh]` + bỏ dòng `KET_QUA_MACOS`; (2) bỏ 5 dòng `tools/test_ci_macos_chot_ket_noi_20261212.py::…`
khỏi `ma_tran.KN-10.endnote.chot` của `sync/nguyen-tac-ket-noi.json`; (3) xoá `tools/test_ci_macos_chot_ket_noi_20261212.py`;
(4) trả `tools/test_kiem_tinh_da_nen_workflow_20261002.py` về bản trước. Kiểm lại: `python3 tools/nguyen_tac_ket_noi.py kiem --chay`.
Cần bác sĩ kiểm chứng.
