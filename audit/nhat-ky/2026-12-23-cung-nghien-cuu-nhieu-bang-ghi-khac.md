# 23/12/2026 — Cùng một nghiên cứu mà các bảng chứng cứ ghi khác nhau (BH200)

**Hiện tượng.** Rà tay 192 bảng hiện hành thấy 46 nghiên cứu được các bảng khác chủ đề ghi khác mức chứng cứ hoặc khác quyết định. Ví dụ thử
nghiệm OPTION-DM (PMID 36007534): bảng biến chứng thần kinh do đái tháo đường ghi mức cao, áp dụng; bảng đau thần kinh ghi không phân hạng, cân
nhắc. Cùng lúc, 6 mục còn dẫn hướng dẫn đã có bản mới (tim mạch châu Âu 2023, gan Hoa Kỳ 2018, ung thư gan Hàn Quốc 2022).

**Nguyên nhân gốc.** `dang_ky_chu_de.py` chỉ so các bản trong CÙNG chủ đề gốc và chỉ so `decision`. Không nơi nào giữ quan hệ «bản hướng dẫn nào thay
bản nào»; ghép theo độ giống tiêu đề thử trên kho cho 91 cặp, phần lớn sai. Mỗi lần soạn mục trên một nghiên cứu đã có, người soạn viết lại từ đầu.

**Sửa.**
- `tools/kiem_nhat_quan_lien_bang.py`: so mọi bảng hiện hành (2 giây), góc nhìn một bảng cho bộ năm, `--ho-so <PMID>` để dùng lại nội dung.
- `sync/ho-huong-dan.json`: 89 họ hướng dẫn, 180 PMID, tiêu đề gốc đã đối chiếu PubMed ngày 23/12/2026.
- Tự chạy: `tu_sua_chua.py` đo lại ở nền khi bảng đổi và hỏi PubMed mỗi 7 ngày; hòm việc đọc ảnh chụp; bộ năm có bước ④-sexies.
- Chỉ báo. Không đổi `decision` hay `gradeLevel` của mục nào.

**Bẫy đã gặp khi dựng.**
- Hỏi PubMed theo mẫu tiêu đề trả 26 bài thì 25 bài là bình luận, tóm lược, bản dịch hoặc bản đồng xuất bản. Chỉ nhận khi tiêu đề mang năm mới hơn, là
  «critical/focused update», hoặc bài không ghi năm mà PubMed gán loại hướng dẫn và ra sau bản đang khai.
- Câu «chưa có bản thay thế» ở căn cứ xếp mức KHÔNG phải lý do giữ bản cũ: nó sai ngay khi có bản mới, nên mục vẫn phải bị báo.
- Lời duyệt «không phải mâu thuẫn» của một chủ đề không được phủ bảng ngoài chủ đề đó.
- PMID nhớ từ trí nhớ sai một bài (22890468 là KDIGO tổn thương thận cấp, không phải KDIGO thiếu máu): mọi PMID của sổ đều phải đối chiếu tiêu đề gốc.

- Tên viết tắt nằm trong chữ khác: «Canada 2025» bị đọc thành «ADA 2025», «Angina 2024» có thể thành «GINA». Mẫu nay đòi ranh giới từ.
- Một tổ chức có hai bộ hướng dẫn: tiêu chuẩn béo phì của ADA không phải bản cũ của tiêu chuẩn đái tháo đường (khoá `bo_khi`).
  Hai lỗi này làm 8 trong 10 mục của hai bảng mới bị báo nhầm; hai mục còn lại đúng là dẫn chương 8 bản 2026.

**Kiểm.** 48 test; 28 đột biến đều đỏ đúng chỗ (27 ở test, 1 ở BH200).
