# 22/12/2026 — EndNote treo giao dịch hơn 3 giờ mà giác quan báo xanh (nhật ký chưa đồng bộ)

**Mã:** mở rộng BH177 (sự cố gốc: `2026-11-03-endnote-giao-dich-treo-cuon-lai.md`). Số đo là ẢNH CHỤP ngày 22/12/2026, đo chỉ đọc.

## Đo được

| Phép đo | Kết quả |
|---|---|
| `sdb.nal` | tạo 13:55:56, sửa lần cuối 14:01:23, 365 768 byte = header 512 byte + 89 trang gốc |
| Checksum trang trong nhật ký | 89/89 đúng |
| So với `sdb.eni` trên đĩa lúc 17:03 | 89/89 trang còn y nguyên bản gốc, số trang 13 993 khớp header ⇒ giao dịch chưa ghi gì xuống |
| 28 byte đầu nhật ký | 12 byte 0 (magic + số bản ghi), rồi checksum, 13 993 trang, sector 512, trang 4096 |
| `giao_dich_mo` / `endnote_suc_khoe.py` | False / «🟢 không có giao dịch ghi treo» |
| Hệ quả | hơn 20 lượt nạp EndNote của hai loạt bộ năm chạy song song bị bỏ; mỗi lượt chờ tới 15 phút rồi mới bỏ |

## Nguyên nhân gốc

SQLite chỉ điền magic vào đầu nhật ký khi nhật ký được đồng bộ xuống đĩa, tức là khi sắp ghi trang dở vào tệp db. Giao dịch nhỏ,
chưa tràn bộ đệm, giữ 12 byte 0 suốt thời gian mở. `giao_dich_mo` chỉ nhận magic nên coi đó là «header đã xoá = đã commit». Fixture
của BH177 là giao dịch đã tràn bộ đệm nên không lộ. Cổng chờ `do_ranh` thì đúng (có tệp là bận), nên các lượt ghi bị bỏ mà không ai
biết phải khởi động lại EndNote.

Vì sao EndNote giữ giao dịch: chưa rõ. Lúc 13:55:54 một phiên bắt đầu ghi Abstract; `pdb.eni` (chỉ mục PDF) đang bị EndNote giữ khoá ghi.

## Vá

- `endnote_suc_khoe.giao_dich_chua_dong_bo`: 12 byte 0 mà phần còn lại của header hợp lệ ⇒ giao dịch đang mở. 28 byte 0 ⇒ đã commit.
- `giao_dich_treo` tính tuổi cho cả hai dạng ⇒ `endnote_suc_khoe.py` 🔴, hòm việc ưu tiên 0, khoá ghi từ chối NGAY (không chờ 15 phút).
- `giao_dich_mo` giữ nguyên nghĩa: ở dạng chưa đồng bộ, `sdb.eni` trên đĩa vẫn là trạng thái đã commit, các phép đọc và sao lưu còn đúng.

## Kiểm

Fixture là giao dịch SQLite thật chưa tràn bộ đệm, thêm header đo thật. Chốt BH177 thêm nhánh này. Chạy trên thư viện thật: 🔴 đúng mốc 13:55.

Lượt chốt đầu tiên sau khi vá có BH169 đỏ: `EndNoteMac` giả của chốt không khai `thu_vien`, nên khoá ghi đo sang thư viện thật đang
treo. Đã khai thư viện tạm cho fixture, giữ nguyên điều kiện kiểm; chạy lại trọn bộ khi EndNote thật vẫn đang treo thì xanh.
