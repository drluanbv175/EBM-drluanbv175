# 05/12/2026 — Hoàn thiện kết nối EndNote · Obsidian: mục «đã bị phủ định» bị xếp nhầm khoảng trống, nhóm đề tài hiện «chưa nối», TLTK đề tài không có hồ sơ

**Bối cảnh.** Bác sĩ yêu cầu, nguyên văn ngày 05/12/2026:

> «Giải quyết các vấn đề còn lại giúp cho vấn đề kết nối Endnote và Obsidian được hoàn thiện»

Cùng ngày, bác sĩ chọn qua hộp hỏi:
- 12 bản ghi thừa trong nhóm đề tài: «Dời (Recommended)»;
- hồ sơ TLTK: «Làm N7 (Recommended)».

Phần EndNote đã xong trong phiên có người, bằng giao diện; KHÔNG dùng `delete record`:
- 11 bản ghi C1a dời sang nhóm 176 «NC · hai-long-benh-nhan-C1a-BVQY175 · TLTK đã thay»;
- 1 bản ghi BTM dời sang nhóm 177;
- sau đó bỏ khỏi nhóm 135/133 bằng Groups › Remove References From Group.

Đo lại trên `sdb.eni`:
- nhóm 133 = 62, 135 = 59, 176 = 11, 177 = 1;
- đối chiếu ba nơi `so_thua` = 0 cho cả hai đề tài;
- 10 bản ghi 9731–9740 được gắn tag «Nghiên cứu khoa học».

Sau lượt đồng bộ EndNote (`sdb.eni` 11:22), `gan_tag_endnote.py` vẫn báo «✓ Mọi bản ghi đã đủ tag theo luật».

PR này vá ba lỗ hổng còn lại ở phía vault.

## (b) Lớp khoảng trống: mục tự ghi «đã bị … phủ định» bị xếp ⛔ «chưa đủ»

- **Đo:** mục «Tín hiệu lợi ích của statin từ nghiên cứu quan sát cũ — đã bị STATCOPE phủ định» xuất hiện ở hai chủ đề COPD (cùng một mục chép sang).
  - Mục mang `decision = notyet` và `gradeLevel = low`.
  - Mức Thấp ở đây là mức của tín hiệu quan sát cũ. Câu hỏi đã có thử nghiệm trả lời.
  - Luật #617 xếp mọi «Chưa đủ thay đổi» mức Thấp vào ⛔ ⇒ một câu hỏi đã có thử nghiệm trả lời lại hiện như khoảng trống nghiên cứu.
- **Đo phạm vi** (exporter chạy khô, cả kho):
  - regex «(đã )?bị … (phủ định|bác bỏ) / refuted» chỉ khớp đúng 2 mục đó;
  - không mục «Áp dụng»/«Cân nhắc» nào bị ảnh hưởng.
- **Vá:** thêm tín hiệu văn bản thứ hai `RE_TU_NEU_PHU_DINH` (do người soạn dashboard viết, không phải máy suy).
  - Chỉ đọc khi `notyet`, và chỉ khi tiêu đề KHÔNG đồng thời tự ghi «chưa đủ chứng cứ» ⇒ ✋ `ro_khong`.
  - Bắt buộc có «đã bị»: «có thể bị phủ định», hay «phủ định» đứng một mình, KHÔNG phải tín hiệu.
  - Mục rút bài vẫn 🔴.

## (a) Bản đồ chuyên khoa: nhóm EndNote của đề tài hiện «chưa có chủ đề nào trên hệ»

- **Đo:** nhóm «NC · hai-long-benh-nhan-C1a-BVQY175», nhóm mới 176/177 và nhóm BTM nằm trong «Chưa xếp chuyên khoa».
  - Nhóm C1a hiện ở «Vấn đề chưa có chủ đề nào trên hệ», với việc tiếp theo là «dựng dashboard».
  - Đó là nhóm TLTK của đề tài, không cần dashboard.
- **Vá:** tên nhóm mang NGUYÊN mã đề tài ⇒ nối về trang đề tài.
  - Khớp nguyên token `(?<![\w-])mã(?![\w-])`; mã có hậu tố «-v2» hay nằm trong từ dài hơn thì không khớp.
  - `_co_noi` tính cả đề tài. Ô «Chủ đề trên hệ» ghi «đề tài [[…]]». Việc tiếp theo trỏ trang đề tài.
  - Nhóm 11 «Đánh giá sự hài lòng tại khoa khám bệnh» KHÔNG mang mã ⇒ không đoán theo nội dung.
- Exporter truyền `{mã: tên ghi chú}`. Không có lớp nghiên cứu thì hành vi như cũ.
- **Kết quả trên vault thử** (đo tươi 05/12):
  - 0 nhóm «NC · …» trong «chưa nối»;
  - số nhóm «chưa nối» còn 7.

## (c) N7: TLTK của đề tài không có hồ sơ trên vault

- **Đo:** trang đề tài C1a ghi «0/56 nguồn có hồ sơ trong kho chứng cứ».
  - TLTK đề tài phần lớn không phải nguồn của dashboard chứng cứ.
  - Bấm vào một TLTK chỉ ra «PMID n» trần.
- **Vá:** mỗi TLTK có PMID/DOI một ghi chú ổn định `02 Nghiên cứu/Tài liệu tham khảo/TLTK · PMID n` (hoặc `TLTK · DOI …`, ký tự cấm thay «_»).
  - Gộp theo định danh giữa hai đề tài. Đề tài chỉ ghi DOI mà đề tài kia ghi cả PMID thì cùng một hồ sơ.
  - Việc TRA (hồ sơ kho · biên nhận A12 · nền Retraction Watch) dùng định danh đầy đủ, để cùng một bài không mang hai nhãn rút bài khác nhau chỉ vì cách ghi. Phép thử bắt được lỗi này ở lượt đầu.
  - Nội dung: tác giả đầu · năm · tiêu đề · **tạp chí** (cột `secondary_title`, đọc thêm vào cảm biến chỉ-đọc `tra_dinh_danh(tac_gia=True)`; mặc định đầu ra y hệt bản cũ) · định danh · đề tài trích + số [n] · rút bài theo hồ sơ từng đề tài (bất đối xứng; không nhãn ⇒ «chưa kiểm rút bài») · ô EndNote (mở toàn văn) · hồ sơ kho chứng cứ nếu có · chủ đề liên quan.
  - KHÔNG chép tóm tắt/toàn văn NXB; KHÔNG in ngày chạy (KN-11).
  - Nằm dưới `02 Nghiên cứu/` ⇒ lượt không đo được lớp nghiên cứu vẫn giữ (`_giu_lop_nghien_cuu`).
- **Kết quả trên vault thử** (đối chiếu + cây đo tươi bằng mã nhánh, chỉ đọc thư viện):
  - 114 hồ sơ (C1a 56 + BTM 62, chung 4), 113 có tạp chí; tệp thiếu là một cuốn sách;
  - 141 trang đổi/mới, 0 liên kết gãy;
  - chạy lại chỉ đổi «Đồng bộ ba nơi» (giờ đo, đúng thiết kế) và manifest.

## Kiểm hồi quy

- Test mới:
  - `tools/test_ket_noi_hoan_thien_20261205.py` (tạp chí + N7);
  - ca mới trong `test_obsidian_khoang_trong_20261205.py` (b);
  - ca mới trong `test_obsidian_chuyen_khoa_20261205.py` (a).
- Đột biến, `pytest tools/` và ruff: số ở PR.

## Giới hạn còn lại

- 2 bản ghi trong nhóm «_Cho thung rac 20261114 …» chờ bác sĩ tự chuyển vào thùng rác (máy không xoá).
- Hồ sơ TLTK chỉ nối được tài liệu có PMID/DOI. TLTK không định danh (sách, văn bản quy phạm) vẫn chỉ đếm ở trang đề tài.
- Tạp chí chỉ hiện sau lượt đối chiếu ba nơi chạy bằng mã đã gộp. Ảnh chụp cũ không có trường này ⇒ hồ sơ ghi tác giả/năm/tiêu đề, không có tạp chí.
