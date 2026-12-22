# 22/12/2026 — EndNote treo giao dịch vì chính công cụ của hệ mở thẳng thư viện để đọc

**Mã:** BH177 (nguyên nhân gốc) · nối tiếp `2026-11-03-endnote-giao-dich-treo-cuon-lai.md`, nơi còn ghi «vì sao thì chưa rõ».

## Diễn biến (đo ngày 22/12/2026)

| Thời điểm | Sự việc |
|---|---|
| 13:55:56 | EndNote mở giao dịch và không chốt được; treo tới 17:52. |
| 17:52:53 | EndNote sập lúc thoát ⇒ cuộn lại. Dòng `sync` của 14 bài đã đẩy lên trong lúc treo mất theo ⇒ Sync kéo về 22 bản trùng. |
| 18:18:15 | Lượt nạp thứ 5 ghi Abstract cuối cùng của chủ đề; bước đọc tag chạy ngay sau báo «database is locked». Giao dịch treo lần hai. |

## Bằng chứng

- `F_GETLK` trên `sdb.eni`: EndNote giữ PENDING + RESERVED + SHARED. SQLite chỉ dừng ở trạng thái này khi COMMIT xin khoá EXCLUSIVE mà
  còn tiến trình khác giữ SHARED.
- 12 byte đầu `sdb.nal` là 0: COMMIT hỏng ngay ở bước xin khoá, trước khi nhật ký được đồng bộ.
- Mô phỏng hai tiến trình SQLite (một bên ghi, một bên đọc `mode=ro` giữa câu SELECT) để lại đúng cả hai dấu vết. Bên đọc đi hẳn rồi thì
  COMMIT lần hai thành công; EndNote không gọi lần hai.

## Nguyên nhân gốc

`mode=ro` chỉ có nghĩa «không ghi», không có nghĩa «không khoá». Bốn chỗ mở thẳng tệp thật: `endnote_suc_khoe._ket_noi` (mười nơi gọi),
điều kiện ③ của `do_ranh` (vòng chờ của mỗi phiên đo 10 giây một lần), `nap_endnote_chu_de.doc_thung_rac`, và `backup()` trong
`tom_tat_endnote_vi.sao_luu_thu_vien` (giữ khoá suốt lượt chép 57 MB, luôn sát lệnh ghi). Càng nhiều phiên cùng chờ thì càng dễ trúng.

## Vá

- `_ket_noi` và `ban_sao_csdl` cùng đi qua `_mo_ban_chep`: chép tệp rồi mở bản chép; đóng kết nối thì dọn thư mục tạm.
- `do_ranh` ③: `khoa_ghi_sqlite` HỎI khoá bằng `F_GETLK`, phép `SELECT` dùng `immutable=1`.
- `sao_luu_thu_vien`: chép byte (`_chep_yen`), tệp đổi giữa chừng thì chép lại.
- `doc_thung_rac` dùng `_ket_noi`.

## Kiểm hồi quy

`tools/test_endnote_doc_khong_khoa_20261222.py` (tái hiện sự cố bằng hai tiến trình; quét AST mọi chỗ `sqlite3.connect` trong công cụ
EndNote) và nhánh mới của `BH177`. Fixture khoá trong `test_endnote_cho_ranh_20261215.py` chuyển sang tiến trình khác vì `F_GETLK` không
thấy khoá của chính tiến trình hỏi — EndNote thật cũng là tiến trình khác.

## Bẫy

- Lời khuyên «Sync trước rồi thoát» cứu được dữ liệu khi giao dịch treo lâu, nhưng Sync trong lúc treo sinh bản trùng sau khi cuộn lại.
- Máy chủ MCP và phiên mở trước bản vá vẫn chạy mã cũ trong bộ nhớ tới khi mở lại.
