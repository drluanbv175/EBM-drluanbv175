# 27/12/2026 — Số chú thích ghép, số in nhỏ bằng CSS, số gõ thẳng trong chữ vẫn dính vào chữ sau bản vá số mũ (BH215)

**Hiện tượng.** Sau khi gộp bản vá số mũ (PR gốc 1007), đọc thử bốn bản đọc sâu vừa sinh lại thì một bài của BMJ ghi «TSH assays.20 21». Bản cũ hơn ghi «TSH assays. 20 21», nên bản vá làm chỗ này xấu đi.

**Nguyên nhân.** Bài đặt cả dãy số trong một thẻ, `<xref ref-type="bibr">20 21</xref>`, không có thẻ `<sup>`; luật chỉ nhận thẻ mang đúng một số. Đo cả kho 4.922 tệp XML: 2.961 thẻ như vậy đứng dính sau chữ. Bộ phép thử không có ca nào mang hai số trong một thẻ. Phép so «không mất chữ» vẫn xanh, vì chữ đủ mà chỉ sai dạng.

**Đọc từng kiểu thẻ của kho thì ra thêm các dạng cùng loại.**

Tệp XML:
- Danh sách dài trong ngoặc vuông, mỗi số một thẻ, không có dấu cách: luật chỉ nhìn lại 12 mảnh chữ nên từ số thứ bảy bị nâng nhầm, «[1,2,3,4,5,6,⁷,⁸]». 1.104 chỗ ở 208 bài.
- Hai thẻ mũ sát nhau không có dấu ngăn: «outcome.³⁰³¹» thay vì «³⁰,³¹».
- Số chỉ cách chữ bằng dấu xuống dòng do XML tự ngắt («et al⏎32», «I⏎²»), hoặc bằng một khoảng trắng ở bài trích dẫn bằng số mũ («in RA 22. The»).
- Số không có thẻ mũ nhưng dấu ngăn lại có: `2<sup>–</sup>4` thành «²⁻4».
- Số mũ thập phân của công thức: «(SCr)−1.154 × (Age)−0.203» của MDRD đọc phẳng trông như phép trừ, nay là «(SCr)⁻¹·¹⁵⁴».
- «1½» viết bằng `<sup>1/2</sup>` thành «11/2», nay là «1 1/2».
- Công thức chỉ có dạng LaTeX hiện nguyên mã lệnh, nay đọc thành «d²/2 × β».
- Mục tham khảo chỉ có các ô rời dính thành một chuỗi, nay ghép theo kiểu Vancouver.
- Nhóm tạp chí BMJ trên PMC làm rơi hai dấu ngăn của trích dẫn có dãy: «17 20–22 32» còn hai thẻ «1720» và «22 32», đọc thành tài liệu 1720. `tra_dau_ngan` trả lại 125 khoảng trắng và 415 dấu gạch ở 51 bài.

Tệp HTML (2.136 trang lưu từ web):
- BMJ, Wiley, ScienceDirect, OUP in nhỏ số tham khảo bằng CSS, trong mã không có `<sup>`: 59.287 số dính chữ ở 580 bài.
- Trang của Elsevier đặt cả mục tham khảo trong một hộp ẩn ngay sau số, nên giữa câu có «pain15 15. Andersson, HI…»: 18.866 hộp ở 204 bài.
- LWW đặt số tham khảo trong nút bấm.
- Nhà xuất bản gõ thẳng số vào chữ («abdominal pain.18 On the other hand»): 34 chỗ ở 22 bài, gồm cả XML.
- ScienceDirect chỉ in nhỏ số đầu của dãy, các số máy tự giãn ra («164, 166, 167, 168») thì để chữ thường.
- BMJ, JAMA, OUP ngăn hai số bằng kiểu CSS, nên bỏ thẻ xong hai số dính nhau: «SPIRIT-AI. ¹⁸¹⁹²⁰», «PTSD. ⁵⁷⁵⁸». 624 chỗ ở 23 bài, cả ở số nơi công tác của tác giả.
- Số cuối dính vào câu sau («(12%).⁹For patients», 220 chỗ ở 62 bài), hoặc cách dấu ngăn một khoảng trắng («³⁷³ ,³⁷⁴»).
- «chained equations.24», «Table S426»: luật cũ thấy chữ «equations», «Table» thì coi số liền sau là số phương trình, số bảng, dù liên kết trỏ tới tài liệu tham khảo.
- Số hiệu tài trợ «No.060» và số tệp phụ lục «files 2, 3» bị in nhỏ nhầm.
- Chú thích HTML `<!-- … -->` lọt vào chữ của 55 bài.
- Nhà xuất bản đặt nhầm chỉ số dưới thành số mũ: «CHA²DS²-VASc», «CO²», «VO²max», «vitamin B¹²» ở bảy bài, gồm cả XML.

Chú thích cuối bảng (XML): nhãn đứng riêng một dòng, «a» rồi xuống dòng mới tới «Not specified.»: 9.471 chú thích ở 1.894 bài. Nay là «ᵃ Not specified.».

**Cách vá.** `chu_thich_mu` xét cả cây XML một lần và trả về các thẻ được in nhỏ phía trên. Các số nối nhau bằng dấu phân cách là một dãy và theo số đứng đầu dãy, nên không cần nhìn lại bao nhiêu mảnh chữ. Số cách chữ một khoảng trắng chỉ nhận khi cả bài trích dẫn chủ yếu bằng số mũ. `sua_so_mu_html` làm cùng việc cho HTML; khoảng cách và dấu phẩy giữa các số do một hàm lo (`sap_day_so`), thay cho ba biểu thức tìm–thay chồng lên nhau trước đó. Bộ dựng bản in PDF dùng chung hai hàm này; ba công cụ đọc từng đoạn thì tính một lần cho cả bài rồi đưa vào.

**Suy đoán đầu về dấu ngăn của BMJ sai, câu văn quanh số chỉ ra.** Thấy «1214» trỏ tới tài liệu 12, tôi đoán rơi dấu gạch «12–14» và viết luật theo đó; phép đo ra 120 chỗ, không chỗ nào vô lý nếu chỉ nhìn số. Đọc câu quanh một chỗ thì lộ: «three systematic reviews, two RCTs and three non-randomised studies» dẫn «1694 95 109 117» rồi «120». Đọc là «16 94 95 109 117–120» mới đủ 8 bài: trong thẻ rơi khoảng trắng, dấu gạch rơi ở giữa hai thẻ. Ba câu có đếm bài khác («moderate for 49», «weak for four», «A total of 10 literatures») đều khớp cách đọc thứ hai. Luật chỉ chạy khi cả bài theo đúng lối ấy; năm bài khác của nhóm BMJ và các tạp chí rơi mọi dấu ngăn thì không biết được là «,» hay «–» nên để dấu phẩy.

**Đo sau khi vá.**
- XML, thân bài không kể danh mục tham khảo và công thức: 4.922/4.922 tệp đủ chữ như XML thô, không thừa, không thiếu. Danh mục: 342.620 mục, một mục khác là công thức LaTeX được đọc lại thành «β».
- HTML: 1.219 trong 2.136 bài đổi. Bỏ dấu phẩy, khoảng trắng và hạ số mũ rồi so với trang gốc: 0 bài mất hay thêm chữ. Không còn hai số tham khảo nào dính nhau, trừ hai chỗ chính nhà xuất bản gõ liền («3641», «1414»).
- XML 5.058 bài: chữ đổi ở bốn bài, đều là chỉ số dưới được trả về đúng («CHA2DS2-VASc»).
- Bản in so với chữ rút ra: 66 bài còn chỗ khác nhau: khác ở phần không đem so (tên nhóm tác giả, ghi nguồn hình, chữ mô tả hình), không phải số sai dạng.
- Đọc mẫu từng kiểu đổi bắt thêm các lỗi do chính luật mới tạo ra («2018 ⁹⁷», «NMO.15–18,e24», «[29,³⁶,³⁸,46]», hai ô bảng «5⁵», «¹» nối thành «5⁵⁻¹», thẻ mũ lồng nhau), đã sửa.

**Bản in PDF có thêm hai lỗi trình bày.** Bản in từ HTML mang cả thực đơn, nút «Download PDF», «Share» của trang web (99 trong 594 bản), nay bỏ. Lần đầu tôi bỏ mọi nút bấm và làm mất 38 tên tác giả, vì Elsevier đặt tên tác giả trong nút; đọc lại danh sách nút bị bỏ mới thấy, nay chỉ bỏ nút có nhãn điều khiển. Dòng có số mũ từng cao hơn dòng khác, nay bằng nhau.

**Lỗi thứ ba của bản in: chữ cả bài bị co nhỏ.** Chỉ một bảng, hoặc một địa chỉ web dài, rộng hơn trang giấy là Chrome co chữ của cả bài cho vừa. Đo cỡ chữ của 4.230 bản in: 378 bản có chữ thân bài dưới 8,4 pt, nhỏ nhất 5,7 pt, trong khi mẫu là 10,5 pt. Nay chỉ thu nhỏ riêng bảng quá rộng; bảng phải thu quá một phần tư thì sang trang ngang. In lại 70 bài lấy ngẫu nhiên: 70/70 đúng cỡ chữ. Lỗi này có từ ngày đầu của bộ in mà không ai thấy, vì phép kiểm chỉ hỏi «có đủ chữ không».

**Kiểm hồi quy.** `tools/test_so_mu_20261227.py`, `tools/test_so_mu_cong_cu_20261227.py`, chốt BH215. Đột biến: 168/168 bị bắt ở đợt đầu, 61/61 ở các luật thêm sau (lượt đầu sót bốn: hai đoạn mã thừa đã bỏ, hai ca thử còn thiếu đã thêm).

**Bài học.** Phép so «không mất chữ» không nói gì về dạng của chữ. Sau khi đổi một bộ đọc, phải đọc mẫu của từng kiểu đổi trên kho thật trước khi gộp; luật nào bỏ chữ thì phải đọc cả danh sách bị bỏ; luật nào điền chữ thì phải đối chứng với câu văn quanh nó, vì số hợp lệ chưa phải số đúng. Muốn biết còn kiểu lỗi nào thì kiểm kê theo nguyên nhân (mỗi loại liên kết của kho, số nào được in nhỏ, số nào không) thay vì tìm lại đúng những mẫu lỗi đã biết: cách ấy lộ ra «equations.24», «No.060» và hai số dính nhau.

**Còn lại.** Hai bài của tạp chí Hàn Quốc ghi `<sup>1) ,2)</sup>` giữ nguyên số thường, cách chữ một khoảng trắng.

**Bổ sung tối 27/12/2026, bản in PDF.** Số hàng nghìn có dấu cách không còn gãy ở cuối dòng. Hai liên kết khác đích đứng sát nhau được ngăn ra. Mỗi tệp phụ lục một dòng, đề mục Abstract không lặp. Nhãn của giao diện web («Download full-size image», «Empty Cell», dãy PubMed · Google Scholar · Crossref) bị bỏ khỏi bản in từ HTML. Cổng tóm tắt không còn coi số trang viết trong câu là số liệu. Kiểm đột biến 56/56 bị bắt. Phép thử in thật bỏ qua khi máy chặn hộp cát của Chrome (Ubuntu của GitHub). Danh mục tham khảo của Oxford, BMJ, NEJM, Lancet in từ HTML nằm đúng một dòng mỗi tài liệu, đề mục JAMA đậm trở lại. Các bản PDF cũ trong kho chưa in lại.
