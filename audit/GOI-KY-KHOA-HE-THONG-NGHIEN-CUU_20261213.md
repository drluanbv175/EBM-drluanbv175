# GÓI KÝ TQ-11 — Khoá hệ thống nghiên cứu (Research Lock) v1 · 13/12/2026

> Bác sĩ, nguyên văn (10/12/2026): «Hoàn thiện hệ thống nghiên cứu với các vấn đề còn lại sau khi khóa các cổng và sau đó
> Khóa hệ thống nghiên cứu (Study Lock / Research Lock).»
>
> ⛔ **13/12 13:45 — GÓI TẠM HẾT HIỆU LỰC, ĐỪNG DUYỆT BẢN NÀY.** Repo gốc gộp #749/#750 lúc 13:09 (đổi
> `.claude/agents/_CONNECTOR-CHUNG-CU.md`) ⇒ đo lại trên 5ef37b6f: (6) 🔴 lệch byte, (9) trục truy vết 🔴. Đường về 9/9:
> yk #635 (bản sao trùng byte nguồn, sha 3db9ac56; đã bật tự gộp) → `ci-ok` của commit gộp → lượt đột biến toàn sổ
> 49077470642 (phóng trước trên đầu nhánh 84afacc8, vùng khoá trùng commit gộp) → đo lại → trình lại với mã commit MỚI.
>
> Đo 13/12 12:56 (05:56Z) trên HEAD 5ef37b6f (sau yk #632 + #633): 🟢 DAT — 9/9 (đã hết hiệu lực như trên).
>
> Gói này thay bản nháp `GOI-KY-KHOA-HE-THONG-NGHIEN-CUU_20261210.md` (lúc đó còn 🔴, 8 điều kiện). «Khoá hệ thống» là khoá
> **bộ máy nghiên cứu** dùng chung (công cụ cổng, cấu hình chuẩn, agent, bộ kiểm, CI) — KHÔNG khoá đề tài, KHÔNG ký cổng.
> Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Có ghi **phiên bản khoá v1** của hệ thống nghiên cứu trên commit **5ef37b6f** (nhánh `feat/r1-1-2-design-gap-remediation`,
repo y khoa — sau khi gộp yk #632 + #633) không?

> **Cập nhật 13/12 ~10:00:** gốc #737 (gỡ ba plugin) đã gộp ⇒ ba tệp agent nguồn đổi ⇒ trên 0994a7cf điều kiện (6) và
> (1) GS-02 🔴 cho tới khi bản sao yk #632 (đã đối chiếu: trùng byte nguồn gốc) gộp. Commit khoá vì vậy là commit SAU #632;
> vì `.claude/agents` thuộc vùng khoá nên phải chạy lại đột biến toàn sổ trên commit đó.

## 2. Căn cứ — đo sống `python3 tools/khoa_he_thong.py kiem`

| # | Điều kiện | Kết quả | Số đo |
|---|---|---|---|
| 1 | Bốn lớp hệ Research Governor | 🟢 | kiểm chứng hệ thống 30 · giám sát agent 6 · quy chuẩn 8 · yêu cầu hoàn thiện của bác sĩ 27 — 0 🤖 · 0 👤 · 0 ⚪ |
| 2 | Tiêu chuẩn hoàn thiện | 🟢 | agent 64/64 · điều phối 13/13 · công cụ 6/6 |
| 3 | Nguyên tắc đã khoá bằng lời bác sĩ | 🟢 | 8/8 bộ |
| 4 | Không còn CAPA hệ thống mở | 🟢 | 3/3 DONG/HUY (CAPA-20261212-01 đóng 13/12 sau lượt tuần 07:50 PASS) |
| 5 | Sổ đột biến hợp lệ | 🟢 | 4037 đột biến, không trùng mã |
| 6 | Bản sao agent trùng byte | 🟢 | 100/100 bản sao trùng byte nguồn (sau yk #632) |
| 7 | Cây sạch ở vùng khoá, HEAD = nhánh theo dõi | 🟢 | HEAD 5ef37b6f = origin, vùng khoá sạch |
| 8 | `ci-ok` của HEAD | 🟢 | success — lượt offline-ci 49066363471 trên 5ef37b6f |
| 9 | Năm trục (khoa học · đạo đức · chất lượng · truy vết · tái lập) | 🟢 | cả năm trục 🟢; chất lượng = lượt đột biến toàn sổ 49064197270 success (4037 đột biến, chạy trên 483fcb7e — vùng khoá trùng byte 5ef37b6f vì #633 chỉ đổi `exports/`) |

Thêm (không tính vào kết luận khoá hệ thống):
- Lớp quy chuẩn: 92 chuẩn quốc tế, Q1–Q8 🟢 (`lop_quy_chuan.py kiem`).
- Khoá đề tài BTM: G0 v2 · G1 v2 · G3 v2 🟢 DAT (`chuan_khoa.py kiem-toan`, sau khi đọc lại 12 câu đổi ngày 13/12 — PR yk #633).
- C1a: G0/G1/G3 đang mở có kiểm soát (CAPA-20261203-01 + CAPA-20261209-01) — đề tài, không thuộc khoá hệ thống.

## 3. Lựa chọn

- **A — Khoá v1** trên commit đạt 9/9, và cho gộp PR ghi bản khoá.
- **B — Hoãn** tới ngày bác sĩ chọn.
- **C — Không khoá** (giữ hệ ở chế độ sửa tự do như hiện nay).

## 4. Khuyến nghị

**A.** Đủ chín điều kiện thì không còn khâu nào máy làm thêm được; hoãn chỉ để hệ tiếp tục đổi không kiểm soát.

## 5. Hệ quả

- Máy ghi `config/khoa_he_thong.json` (số phiên bản, commit, kết quả chín điều kiện, băm đánh giá, **lời bác sĩ nguyên
  văn**) và `config/khoa_he_thong/v1.tsv` (băm mọi tệp trong vùng khoá: tools · config · scripts · .claude/agents ·
  runtime · tests · workflow CI · .githooks · requirements · pytest.ini · ruff.toml + bao đóng import `app/`). Vết kiểm
  toán ghi một sự kiện KHOA_HE_THONG.
- **Từ lúc khoá:** mọi PR hệ thống chạm vùng khoá phải kèm mục `khoa_he_thong.py them-thay-doi` (lý do + căn cứ + CAPA
  nếu có). Thiếu mục ⇒ CI đỏ «thay đổi ngoài kiểm soát». `dieu-phoi-nghien-cuu` đã có lời dạy `them-thay-doi`.
- Không ký cổng, không đổi gate_params, không mở/đóng đề tài; hai đề tài tiếp tục theo khoá đề tài riêng.
- Hai PR đang xếp hàng SAU khoá (đã có lời bác sĩ, không trình lại): yk #623 lịch hội thảo («gộp sau khi ghi khoá
  xong») và yk #634 chia làn Windows CI 3 mảnh («Đồng ý chia làn Windows CI thành 3 mảnh chạy song song»). Mỗi PR chạm
  vùng khoá sẽ kèm mục `them-thay-doi` — đây là lần đầu dùng quy trình kiểm soát thay đổi sau khoá.

## 6. Đảo ngược · chi phí

- Chi phí 0 USD.
- Phiên bản khoá **không xoá, không sửa** (sửa tay ⇒ đối chiếu vết đỏ). Muốn đổi hệ: khai thay đổi rồi ghi v2. Muốn bỏ
  khoá: một PR gỡ, có lời bác sĩ.

## 7. Hạn · hiệu lực của lời duyệt

- Không có hạn cứng.
- Lời duyệt gắn với commit được trình: **5ef37b6f**. Nếu một PR khác gộp vào nhánh nền trước khi ghi, HEAD đổi ⇒
  đo lại chín điều kiện (ci-ok mới; đổi vùng khoá thì chạy lại đột biến toàn sổ) và trình lại.

## 8. Lệnh ghi (máy chạy sau lời bác sĩ)

```
python3 tools/khoa_he_thong.py ghi --loi-bac-si "<lời bác sĩ nguyên văn>"
```

Sau đó: commit hai tệp `config/` lên nhánh riêng → PR → gộp (lời A gồm cả cho gộp PR này) .

**Câu trả lời gợi ý:** «TQ-11 khoá hệ thống v1 trên 5ef37b6f: duyệt A» (hoặc «… B tới <ngày>» / «… C»).

Cần bác sĩ kiểm chứng.
