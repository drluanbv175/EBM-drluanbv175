# 21/12/2026 — PR chậm hàng giờ: trần 20 job đồng thời + lượt cũ bị huỷ vẫn giữ nhóm concurrency

**Lời bác sĩ:** «Tác vụ PR rất chậm» → «Giải quyết công cụ huỷ hẳn lượt CI phí»; gói quyết định sức chứa: «C — Giữ nguyên».

## Số đo (17:10–17:25, ảnh chụp)

| Hạng mục | Số đo |
|---|---|
| Job đang chạy / xếp hàng (cả hai repo) | 20 / 374 — đúng trần GitHub Free 20 job, dùng CHUNG hai repo |
| githubstatus.com | Actions bình thường (không phải sự cố nền tảng) |
| Một lần đẩy PR repo y khoa | ≈ 74 job, ≈ 646 phút-máy: gia-lap 60 job/≈404 · dot-bien 7/≈117 · offline-ci 7/≈125 |
| Check bắt buộc của nhánh nền | chỉ `ci-ok` (offline-ci), `strict=false` |
| Nhu cầu trong ngày | ≈ 14.000 phút-máy (22 lượt gia-lap · 18 dot-bien · 24 offline-ci) |
| Sức chứa gói Free | 1.200 phút-máy/giờ ⇒ cầu > cung |

## Nguyên nhân gốc

1. **Sức chứa:** trần 20 job đồng thời của tài khoản, chung cho hai repo. Check bắt buộc của PR này xếp sau ma trận
   gia-lap 60 job của PR khác. Bác sĩ chọn GIỮ NGUYÊN sức chứa và phạm vi kiểm (không nâng gói, gia-lap vẫn chạy trên PR).
2. **Bẫy khuếch đại:** workflow dùng `concurrency` + `cancel-in-progress`, job tổng hợp (`ci-ok`, `gia-lap-ok`,
   `dot-bien`) chạy `if: always()`. Đẩy commit mới ⇒ lượt cũ bị huỷ nhưng job tổng hợp của nó vẫn CHỜ MÁY; nhóm
   concurrency giữ lượt MỚI ở «pending» tới khi đó. Ca thật: PR#735 (3 lượt mới «pending» sau 3 lượt cũ), PR#726/#730
   đã gộp mà job tổng hợp vẫn chiếm chỗ trong hàng.

Không vá bằng `!cancelled()`: job bị bỏ qua (skipped) được GitHub tính là QUA check bắt buộc ⇒ lượt bị huỷ trên đúng
đầu PR có thể cho gộp mà chưa kiểm.

## Cách vá

- Tay (21/12 ~17:20): `force-cancel` 5 lượt phí ⇒ 3 lượt mới của PR#735 rời «pending» vào hàng ngay.
- `tools/don_luot_ci_phi.py`: chỉ PHÍ khi (a) mọi PR cùng nhánh đã MERGED/CLOSED, hoặc (b) `head_sha` ≠ đầu PR đang mở.
  GIỮ lượt đầu hiện hành, push nhánh nền, lịch, chạy tay, fork, nhánh chưa có PR. Lấy LƯỢT trước rồi mới lấy PR (không coi
  nhầm lượt của commit mới là đầu cũ); đọc lại từng PR ngay trước khi huỷ; chạy khô mặc định; xác nhận ≤ 30 giây; lỗi
  mạng ⇒ mã 3 «chưa đo được».
- Nối dây `tools/tu_sua_chua.py`: kiểm KHÔNG mạng (`--kiem-nhanh`, đọc `state/don-luot-ci-phi.json`), có việc thì
  `--phong-nen` (hook SessionStart chỉ 60 giây). Chu kỳ 20 phút; lượt trước lỗi thì luôn báo, không ẩn sau «đang dọn».

## Kiểm hồi quy

- `tools/test_don_luot_ci_phi_20261221.py`: 26 test ngoại tuyến (gh giả theo đúng khuôn đầu ra).
- Đột biến 18/18 bắt, phục hồi xanh: so đầu PR · luật nhánh nền · sự kiện khác · fork · thứ tự lượt/PR · đọc lại PR ·
  hạn xác nhận · «chưa đo được» thành sạch · ẩn lỗi lượt trước · chu kỳ · thiếu pending/waiting · lọc PR fork · PR đóng ·
  ưu tiên PR mở · nhả khoá (2) · tu_sua_chua chạy mạng trong hook · cancel thường thay force-cancel.
- Test cũ chạm `tu_sua_chua`/`VIEC_MAY`: 525 passed, 2 skipped.
- Chạy khô thật 17:40: 29 lượt chưa xong · 0 PHÍ (đã dọn tay trước đó) · giữ: đầu hiện hành 25 · nhánh nền 2 · sự kiện khác 2.
