# 03/12/2026 — Làm mới hòm việc quá trần 300 giây rồi thất bại im lặng; hòm thư mất mục «Việc chờ bác sĩ» không báo

Bác sĩ (nguyên văn, 03/12/2026): «Làm A,B mở CAPA cho P1;Tiếp tục nâng cấp».

## Sự cố

- Sau khi gộp #598, `python3 tools/hom_viec_mot_cua.py --lam-moi` không in gì và không ghi bảng. `state/hom-viec.json`
  vẫn là bản 20:18 sinh từ HEAD cũ 4cbe1547, nên các bản vá vừa gộp không hiện trên bảng.
- Chiều cùng ngày đã gặp đúng hiện tượng này: lượt nền không ghi bảng, phải chạy tay. Lúc đó chưa tìm ra gốc.
- Đo trực tiếp: `tu_de_xuat_viec.py --gon --json` chạy **305 giây**, mã 0, trên máy thật với nhiều phiên cùng chạy.
  Đo lại trên cây chính sau khi gộp #598 (629734e9): **323 giây**, mã 0. Thời gian đang tăng dần theo số giác quan.

## Nguyên nhân gốc

- `hom_viec_mot_cua.lam_moi` gọi lượt sinh bảng với `timeout=300`. Quá trần ⇒ `TimeoutExpired` (lớp con của
  `SubprocessError`) bị bắt chung với lỗi khác và trả mã 2 **không in gì**. Mã lỗi khác 0 hay bảng không đọc được
  cũng im lặng như vậy.
- Thời gian sinh bảng tăng dần theo số giác quan. Phép đo `buoc_dang_mo` thêm ở #598 (~9 giây) chỉ là giọt cuối; trần
  300 giây đã sát mép từ trước. Khoá chống chạy chồng sống 10 phút, mà trần chỉ dùng một nửa.
- `dung_hom_thu.py` gọi `tu_de_xuat_viec.py --gon` cũng với trần 300 giây và `except: pass`. Quá trần thì mục «V. Việc chờ
  bác sĩ» biến mất khỏi hòm thư, trông giống như không còn việc.

## Cách vá

- `hom_viec_mot_cua.GIAY_TOI_DA_SINH_BANG = 540`. Trần này lớn hơn 1,5 × số đo lớn nhất (323 giây) và nhỏ hơn hạn khoá 600 giây, nên
  không lượt nào chạy chồng. Chốt test giữ cả hai quan hệ.
- `lam_moi` thất bại thì in `❌ làm mới hòm việc thất bại: …` ra stderr, gồm:
  - quá trần;
  - mã lỗi kèm dòng cuối stderr;
  - mã 0 nhưng bảng không đọc được;
  - lỗi hệ điều hành.
  Khoá vẫn được nhả, bảng cũ giữ nguyên.
- `dung_hom_thu.py`:
  - tách hàm thuần `khoi_viec_cho_bac_si(chay)`, dùng cùng trần 540 giây (chốt test giữ hai số bằng nhau);
  - lỗi hoặc quá trần ⇒ mục V. ghi «⚪ CHƯA ĐO ĐƯỢC (…) — không có nghĩa là không còn việc», không biến mất.

## Kiểm

- `tools/test_hom_viec_lam_moi_qua_tran_20261203.py`: 12 test.
- Đột biến 11/11 bị bắt:
  - trần về 300; trần vượt hạn khoá; không dùng hằng;
  - im lặng ở mã lỗi, ở quá trần, ở lỗi hệ điều hành; bỏ dòng cuối stderr;
  - hòm thư lệch trần; hòm thư im lặng; `main` không gọi hàm mới; hòm thư lấy cả dòng 🤖.
- Các bộ test hòm việc và hòm thư liên quan: 65 đạt.
- Bảng thật sinh trên cây chính sau #598: 6 dòng 👤 «Kiểm máy API» → 2 dòng 🤖 ⏳; «C1a: bước tiếp là G2» → 🤖 ⏳;
  #495 vào nhóm 👤 «PR mang nội dung y khoa cần bác sĩ duyệt»; việc của bác sĩ 18 → 11.
- Thời gian sinh bảng vẫn tăng theo số giác quan. Khi vượt 540 giây, `lam_moi` sẽ báo ❌ rõ ràng thay vì im lặng; lúc đó
  phải giảm thời gian sinh bảng (đo giác quan chậm nhất), không nâng trần quá hạn khoá.
