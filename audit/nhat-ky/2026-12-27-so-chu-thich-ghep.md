# 27/12/2026 — Số chú thích ghép («20 21», «3–5») vẫn dính vào chữ sau bản vá số mũ (BH215)

**Hiện tượng.** Sau khi gộp bản vá số mũ (PR gốc 1007), đọc thử bốn bản đọc sâu vừa sinh lại thì một bài của BMJ ghi «TSH assays.20 21». Bản cũ hơn ghi «TSH assays. 20 21», nên bản vá làm chỗ này xấu đi.

**Nguyên nhân.** Bài đặt cả dãy số trong một thẻ, `<xref ref-type="bibr">20 21</xref>`, không có thẻ `<sup>`. Luật nhận số chú thích chỉ nhận thẻ mang đúng một số. Đo cả kho 4.922 tệp XML: 2.961 thẻ như vậy đứng dính sau chữ. Bộ phép thử không có ca nào mang hai số trong một thẻ. Phép so «không mất chữ» vẫn xanh, vì chữ đủ mà chỉ sai dạng.

**Dò tiếp ra thêm năm dạng cùng loại:**
- Danh sách dài trong ngoặc vuông, mỗi số một thẻ, không có dấu cách: luật chỉ nhìn lại 12 mảnh chữ nên từ số thứ bảy bị nâng nhầm, «[1,2,3,4,5,6,⁷,⁸]». 1.104 chỗ ở 208 bài.
- Hai thẻ mũ sát nhau không có dấu ngăn: «outcome.³⁰³¹» thay vì «³⁰,³¹».
- Số chỉ cách chữ bằng dấu xuống dòng do XML tự ngắt («et al⏎32»), hoặc bằng một khoảng trắng ở bài trích dẫn bằng số mũ («in RA 22. The»).
- Số mũ thập phân của công thức: «(SCr)−1.154 × (Age)−0.203» của MDRD đọc phẳng trông như phép trừ, nay là «(SCr)⁻¹·¹⁵⁴».
- «1½» viết bằng `<sup>1/2</sup>` thành «11/2», nay là «1 1/2».

**Cách vá.** Một hàm `chu_thich_mu` xét cả cây XML một lần và trả về các thẻ được in nhỏ phía trên. Các số nối nhau bằng dấu phân cách là một dãy và theo số đứng đầu dãy, nên không cần nhìn lại bao nhiêu mảnh chữ. Số cách chữ một khoảng trắng chỉ nhận khi cả bài trích dẫn chủ yếu bằng số mũ. Bộ dựng PDF từ XML dùng chung hàm này; ba công cụ đọc từng đoạn thì tính một lần cho cả bài rồi đưa vào.

**Đo sau khi vá, cùng 4.922 tệp.** 1.893 bài đổi ở 12.597 chỗ, không bài nào mất hay đổi chữ. Đọc mẫu từng kiểu đổi bắt thêm ba lỗi do chính luật mới tạo ra («2018 ⁹⁷», «NMO.15–18,e24», «[29,³⁶,³⁸,46]»), đã sửa. Không còn ngoặc nào lẫn số thường với số mũ, trừ «(10⁹)» là số mũ thật.

**Kiểm hồi quy.** `tools/test_so_mu_20261227.py`, `tools/test_so_mu_cong_cu_20261227.py`, chốt BH215. Đột biến 36/36 bị bắt.

**Bài học.** Phép so «không mất chữ» không nói gì về dạng của chữ. Sau khi đổi một bộ đọc, phải đọc mẫu của từng kiểu đổi trên kho thật trước khi gộp.

**Còn lại.** Hai bài của tạp chí Hàn Quốc ghi `<sup>1) ,2)</sup>` giữ nguyên số thường, cách chữ một khoảng trắng.
