# 25/12/2026 — Hình kết quả nói ngược bảng hoặc không đọc được mà mọi cổng đều xanh

**Phát hiện.** Sau khi đọc chữ của 59 bài giả lập (`2026-12-25-bai-dat-moi-cong-ma-van-sai.md`), ghép mỗi loại hình một ví dụ rồi nhìn thì ra lỗi mà quét chữ không
thấy. Lượt đo đầu tiên bằng máy: 54/512 hình của 59 bài còn chữ đè lên chữ hoặc đè lên dữ liệu.

| Lỗi | Vì sao không chốt nào thấy |
|---|---|
| Cùng một bài, hình rừng và đường Kaplan–Meier lấy hai nhóm tham chiếu ngược nhau: tỷ số nguy cơ 0,84 cạnh 1,34 | Mỗi hình tự lấy nhóm của người đứng đầu tệp làm tham chiếu; không phép thử nào so chiều của hai hình |
| Bảng báo cáo ca gọi cả dòng thời gian theo tên mốc cuối | Con số đúng, chỉ tên sai |
| Câu đứng liền dưới bảng bị nuốt vào ô cuối của bảng (9 chỗ ở 4 bài) | Bản Markdown nhìn vẫn đúng; chỉ bản dựng ra mới thấy |
| Thang màu tương quan in vạch 0,75 thành «0,8»; sơ đồ thiết kế in cửa sổ thiếu một ngày | Phép thử soi số liệu đi kèm hình, không soi chữ in trên hình |
| Hình rừng in khoảng tin cậy khác bài: cận 1,095 thành «1,09», cận 1,003 thành «1,00», hiệu số nguy cơ 0,025 thành «0,03» | Hình in cứng hai chữ số lẻ và làm tròn trên trị nhị phân; bản nộp có luật làm tròn riêng |
| Hình ROC và hình hiệu chuẩn in khoảng tin cậy 0,437–0,762 trong khi bài in 0,43–0,77 | Hình tự tính bằng cách DeLong, bảng kết quả dùng cách Hanley–McNeil; hai nơi không nói với nhau |
| Mặt phẳng chi phí – hiệu quả in ICER trung bình của các lần lặp; bảng và bài in ước lượng điểm | Hai con số đều «đúng» theo cách tính của nó, không phép thử nào hỏi hình và bảng có cùng một số không |
| Hình tác hại vẽ OR kèm khoảng tin cậy, bài báo hiệu số nguy cơ theo SAP §15 | Hình lấy thước đo của mô hình, không đọc mục SAP |
| «HR» trên hình Kaplan–Meier là HR chưa hiệu chỉnh, không nói rõ | Nhãn viết tắt; người đọc tưởng là HR của bảng |
| Số đếm 12000 trên hình, bài in 12.000 | Mỗi hình tự đổi số thành chữ |
| Nhãn trục mất hai đầu, chú giải đè lên đường, tiêu đề cột đè nhau | Chưa từng có phép đo hình đã vẽ |
| 46 sơ đồ của đề cương tràn chữ khỏi ô trên máy Linux | Hình chỉ được nhìn ở phông Times trên Mac; máy khác dùng phông rộng hơn |

**Nguyên nhân gốc.** Phép thử về hình hỏi «có tệp không, số liệu đi kèm có khớp không». Không ai hỏi hình đã vẽ có đọc được không, và nó có nói cùng một điều với bảng không.

**Cách vá** (repo y khoa, [PR 782](https://github.com/drluanbv175/medical-ebm-automation/pull/782)). Đo hình ngay tại cửa ghi chung: hộp chữ sau khi vẽ, chữ với chữ, chữ với nét, chữ với khung, vạch với vạch; dời hoặc ngắt nhãn rồi đo lại;
còn lỗi thì in cảnh báo, và bài giả lập có cảnh báo đó là đỏ. Nhóm tham chiếu, tên mốc, tên thước đo lấy từ một nguồn cho cả bảng lẫn hình. Agent phân tích thống kê học luật:
máy đo được chữ đè, không đo được hình nói sai, nên vẫn phải mở từng hình cạnh bảng.

Hình không tính lại con số nào đã có trong bảng: ước lượng và khoảng tin cậy in qua `bieu_do_chung.bo_ba` (cùng luật làm tròn với bản nộp), AUC lấy từ tệp kết quả G6; dữ liệu đang vẽ cho AUC khác bảng thì dừng, không vẽ.

**Lỗi tìm thêm nhờ bắt hình khớp bảng.** Hai người cùng giá trị ở mọi yếu tố phải cùng hạng khi tính thống kê C. Phép nhân ma trận cho họ hai số khác nhau ở bit cuối, tuỳ cách xếp ma trận và tuỳ
máy, nên hạng trùng bị tách. Đo trên mô hình toàn biến phân loại: 277/598 hình logistic lệch bảng ở chữ số lẻ thứ tư, và chỉ số C của Cox trong bảng lệch ở 56/120 mẫu thử, có mẫu lệch 0,001.
Nay mọi chỗ xếp hạng đều làm tròn điểm tuyến tính còn mười chữ số lẻ trước.

**Năm lần tự làm sai trong lúc vá, ghi lại để khỏi lặp.**

- Phép đo bản đầu bỏ sót chữ nằm vắt qua đường trục và đo sai chiều hai chữ dọc cạnh nhau, nên báo «0 lỗi» khi hình vẫn hỏng. Chỉ lộ khi viết phép thử bằng hình cố ý làm hỏng. Phép đo mới phải được thử bằng ca hỏng dựng sẵn, không chỉ chạy trên hình thật rồi thấy số 0.
- Lỗi đo được mà hình không có tệp số liệu đi kèm thì bị nuốt, không in ở đâu cả. Phép đo phải có một chỗ báo không phụ thuộc hình thuộc loại nào.
- Chỉnh cho đẹp ở phông Times rồi mới thử phông của Linux, nên phải sửa lại cách chia cột và ngắt dòng. Từ đầu phải vẽ ở cả hai phông.
- Phép đo coi cả ô chữ là một hộp, nên không thấy hai dòng trong cùng một ô chạm dấu nhau (biểu đồ ước lượng, giãn dòng đặt 1,05). Lộ ra khi mở hình của một đột biến còn sống sót. Đột biến sống sót phải mở kết quả ra nhìn rồi mới sửa phép thử; nay phép thử đo khoảng hở mực giữa từng cặp dòng.
- Phép thử tìm R lúc nạp tệp làm CI đỏ (đã ghi ở tệp trên). Bộ kiểm nhanh trước khi đẩy nay nạp cả bộ phép thử trong điều kiện giấu R và SPSS.
- PR 952 của repo này đỏ ở cả ba lane vì một phép thử quét cả cây mã, trong khi 290 phép thử «liên quan» chạy ở máy đều đạt. Bộ kiểm nhanh có thêm bước `quet_cay` chạy đúng mười phép thử quét cây (khoảng 10 giây).

**Mẹo dùng lại.** Cho matplotlib một bộ nhớ phông không có Times (`MPLCONFIGDIR` riêng) thì máy Mac vẽ ra đúng hình như máy chạy CI, không phải sửa mã.

**Kiểm hồi quy.** 167 đột biến mới đều bị bắt, 303 đột biến cũ của các tệp vừa đổi đo lại vẫn bị bắt; 513 hình của 59 bài vẽ lại ở phông Times và DejaVu, không hình nào còn chữ đè; so hơn 8.800 con số trên hình với bài, không còn chỗ lệch; 22 lượt giả lập trọn G0–G10 ở điều kiện máy CI đều khoá gói.
