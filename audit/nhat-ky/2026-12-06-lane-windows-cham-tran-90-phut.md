# 06/12/2026 — Lane Windows của offline-ci chạm trần 90 phút: vá 4 nguồn lãng phí, nhưng tốc độ máy chạy CI quyết định phần lớn

**Repo:** `medical-ebm-automation`. **PR vá:** drluanbv175/medical-ebm-automation#545 (gộp 06/12/2026, 9c1bcb2a).
**Số đo ngày 06–07/12/2026**, lấy từ artifact JUnit `offline-ci-results-windows` / `offline-ci-results`. Đây là ảnh
chụp, không phải hiện trạng.

## Sự cố

Lượt CI của PR #544 trên lane `offline-hermetic-tests (windows-latest)` bị huỷ đúng phút 90 (`timeout-minutes: 90`),
không test nào trượt ⇒ `ci-ok` đỏ, PR kẹt. Lượt nền 47644271552 (4a860cf7): tổng thời gian test theo JUnit là Windows
70,7 phút, Ubuntu 47,4 phút. Ngày 23/11, lane Windows còn ở mức 45–55 phút.

## Nguyên nhân gốc đo được (cProfile + JUnit)

1. **SQLite tạm của test:** `init_db()` = 30 câu DDL tự commit ⇒ 30 vòng tạo/fsync/xoá `-journal`. Windows ~3,5 s/test,
   Ubuntu ~0,3 s.
2. **Giãn nhịp quay bận:** test vá `time.sleep` rỗng nhưng `_throttle` chờ theo `time.monotonic` thật ⇒ vòng lặp
   quay bận 0,5 s mỗi lượt gọi (`test_fallback_verification` + `test_scite_public`: ~115 s/lane).
3. **`tools/moi_truong_venv.py`** parse lại cùng tệp 4.661 lần (~150 s Windows).
4. **`tieu_chuan_hoan_thien.nhac()`** dựng và quét regex cả khi tên vắng mặt (~130–155 s/lane cùng `phan_cong`).

## Cách vá (tại nguồn, không nâng timeout)

`tests/sqlite_tam_nhanh.py` (journal RAM + `synchronous=OFF` CHỈ cho DB dưới thư mục tạm) · `tests/dong_ho_ao.py`
(sleep giả cộng vào monotonic) · đệm cây import theo `(tệp, mtime_ns, size)` · lọc chuỗi con trước regex. Có 11 test
mới và 7 đột biến LANE-* (cả 7 bị bắt). So với bản cũ: 0 lệch trên 36 điểm vào và trên 24.300 cặp của `nhac()`.
Cố ý không đụng: `timeout-minutes`/workflow (thẩm quyền GitHub Actions), khoá ký trong
`gate_contract._read_key`, `nhap_lieu_cuc_bo` (synchronous=FULL theo ALCOA+).

## Kết quả đo trên CI — trung thực

Các họ test đã vá nhỏ lại ở MỌI lượt sau khi gộp (giây, Windows | Ubuntu):

| Họ | Trước (47644271552) | PR #545 (47665538983) | Sau gộp (47671291881) | ef462a1b (47676725152) |
|---|---|---|---|---|
| fallback + scite | 116 \| 113 | 10 \| 5 | 16 \| 4 | 15 \| 4 |
| moi_truong_venv | 152 \| 132 | 3 \| 2 | 4 \| 2 | 4 \| 2 |
| tieu_chuan + phan_cong | 156 \| 132 | 34 \| 43 | 58 \| 33 | 56 \| 33 |

Nhưng tổng thời gian lane thì dao động mạnh vì tốc độ máy chạy CI:

| Lượt | Windows (phút test) | Ubuntu | Trung vị tỉ lệ thời gian từng test của Windows so với lượt #545 |
|---|---|---|---|
| Trước (4a860cf7) | 70,7 | 47,4 | 1,29 |
| PR #545 (94443f28) | **46,6** | 54,9 | 1,00 |
| Sau gộp (9c1bcb2a, cùng cây) | **83,0** | 40,0 | 1,93 |
| ef462a1b | 72,5 | 40,3 | 1,65 |
| fix/g6-cox (c77ed198) | 57,1 | 33,1 | 1,33 |

- Cùng một cây mã (94443f28 và 9c1bcb2a): Windows lúc 46,6, lúc 83,0 phút. Tỉ lệ thời gian từng test giữa các lượt
  chạy từ ×1,3 đến ×1,9 ⇒ máy chạy Windows nhanh chậm khác nhau, không phải do mã.
- Quy về cùng tốc độ máy với lượt #545: bản vá bớt khoảng 8 phút việc thật (54,1 → 45,7 phút-tương-đương, ~15%). Ở lượt
  máy chậm (×1,93), bản cũ ước ~104 phút (chắc chắn quá trần); bản vá ra 83,0 phút — **vẫn chỉ cách trần 7 phút**.
- Ubuntu cũng dao động 33–62 phút mà không có thay đổi mã tương ứng.

## Bài học

- **Một lượt CI không phải phép đo hiệu năng.** Đánh giá một bản vá tốc độ phải (a) so họ test đã vá qua nhiều lượt và
  (b) quy về cùng tốc độ máy bằng trung vị tỉ lệ thời gian từng test chung, không so tổng thời gian của hai lượt.
  Mô tả PR #545 ước «70,7 → ~59 phút», lượt của chính nó ra 46,6 — cả hai con số đều không phải hiện trạng.
- Tốc độ máy chạy CI chiếm phần lớn biến thiên. Vá nguồn lãng phí là cần nhưng chưa đủ giữ khoảng an toàn với trần
  90 phút; bộ test còn tăng (16.567 → 16.819 test trong một ngày).
- Phương án bền (chia lane Windows thành nhiều shard song song, hoặc đổi trần) là thay đổi workflow GitHub Actions —
  thẩm quyền của bác sĩ, trình kèm số đo trên.
