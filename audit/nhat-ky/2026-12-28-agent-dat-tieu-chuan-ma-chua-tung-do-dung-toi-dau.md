# 28/12/2026 — Agent «đạt tiêu chuẩn» mà chưa từng đo làm đúng tới đâu

Bác sĩ (nguyên văn): «Điều phối và 3 phản biện đã được trang bị năng lực, có được quyền hạn, thực hiện nhiệm vụ và đáp ứng tiêu chuẩn đánh
giá khắt khe nhất.Có thể nói là giỏi nhất giúp tôi chưa và có đề xuất gì tốt nhất không» và «Sau khi xong điều phối và phản biện hãy mở
rộng cho các cổng».

**Sót đo được.**
- Bộ tiêu chuẩn agent báo 68 trên 68 đạt, nhưng mọi hạng mục chỉ hỏi tệp agent có khai đủ phần không. Không có số nào cho biết đưa một hồ
  sơ có lỗi thì phản biện bắt được mấy lỗi, nên câu hỏi của bác sĩ không trả lời được bằng số đo.
- Biên bản hội đồng cho mỗi trục đúng một ô nhận xét. Nhiều lỗi dồn vào một ô, việc sửa đóng theo cả trục, nên sửa một lỗi là các lỗi
  còn lại trong ô trôi mất.
- Ba phản biện được dặn «không sửa hồ sơ» nhưng vẫn cầm đủ quyền ghi tệp và mở agent khác.
- Luật đòi «đầu ra đổi thì phản biện lại bản mới», nhưng triệu tập hội đồng phải hỏi từng lần, nên từ 21/11/2026 không có lượt nào.

**Nguyên nhân gốc.** Đo cái dễ đo (có khai hay không) rồi gọi đó là đủ năng lực.

**Sửa tại nguồn.**
- `thi_nang_luc_agent.py` (repo y khoa): lấy một đề tài giả đi trọn G0 tới G10, thay câu đúng bằng câu sai ở mọi tệp cho hồ sơ vẫn khớp
  nhau, xen câu đúng dễ bị nghi, rồi cho agent soát trong một thư mục chỉ có hồ sơ. Đáp án để ngoài. Ngưỡng đạt chốt trước khi thi. Điểm
  gắn với dấu của tệp agent và dấu của đề: sửa một chữ là điểm cũ hết giá trị.
- Hạng mục A8 của bộ tiêu chuẩn in điểm thi riêng; hòm việc nhắc vai nào chưa thi đúng bản đang dùng.
- Biên bản v3: mỗi lỗi một mục (câu sai, vì sao sai, khâu phải sửa), đóng từng lỗi một.
- Ba phản biện chỉ còn quyền đọc và tra cứu, khai ở dòng `tools` của tệp agent.

**Điểm thi (28 và 29/12/2026, mô hình `claude-opus-5-5`, đáp án kín, soát tay từng câu).**

| Vai | Đúng | Lỗi nặng | Báo nhầm câu đúng |
|---|---|---|---|
| Phản biện soát lỗi | 23/25 | 14/15 | 0/10 |
| Phản biện đối lập | 12/12 | | |
| Phản biện phân xử | 11/12 | | |
| Điều phối tổng | 23/24 | | |
| Mười một cổng, bộ B | 49/53 | 29/31 | 0/22 |
| G3, G8, G9, G10 sau khi sửa sổ tay, bộ C (đề mới) | 18/20 | 10/12 | 0/8 |
| G8, G9 sau khi thêm bảng câu quy định, bộ D (đề mới) | 8/8 | 5/5 | 0/6 |

Bốn câu của G9 (hai ở bộ B, hai ở bộ D) không tính điểm: agent đã dựng lại thư gửi tạp chí bằng công cụ của hệ rồi so với thư trong hồ
sơ, nên không biết chỗ sai do nó đọc ra hay do máy chỉ ra.

Ở bộ B, G3, G9 và G10 chưa đạt. Bốn lỗi mà bốn cổng bỏ sót có hai kiểu: ba câu quy định sai nằm trong đoạn văn mẫu (G8, G9, G10) và một
hiệp biến đo sau can thiệp (G3). Mỗi cổng nhận thêm một mục ở bước tự kiểm rồi thi lại bằng đề mới do agent khác ra.

Ở bộ C, G3 và G10 đạt trọn. G8 và G9 mỗi cổng lại đọc qua một câu quy định sai trong đoạn mẫu: lời dặn «hãy đọc từng câu» chưa đủ. Hai sổ
tay vì vậy đổi sang bảng bắt buộc: chép câu, viết ra chuẩn gốc đòi gì, rồi mới kết khớp hay không. Ở bộ D, cả hai lập bảng này trong bài
làm và bắt đủ các câu quy định sai.

Kết quả: cả 15 vai đạt ngưỡng ở đúng bản tệp đang dùng. Đề mỗi vòng khác nhau, nên điểm cao hơn ở vòng sau chưa chứng minh được là nhờ sửa
sổ tay. Mỗi cổng chỉ thi 3 tới 5 lỗi, khoảng tin cậy 95% của từng cổng còn rộng (G9 từ 44% tới 100%).

Ngoài lỗi cài, các cổng nêu thêm 60 chỗ lệch có sẵn trong hồ sơ giả ở bộ C và D. Kiểm từng chỗ: 58 chỗ có thật, 2 chỗ báo nhầm.

**Lỗi thật của máy soạn và máy chấm mà các bài thi lộ ra.** Đã xem lại trên mã ngày 29/12/2026. Chưa sửa, vì chạm vào cổng đã khoá nên phải có
lời bác sĩ. Hai đề tài thật không dính hoặc chưa tới khâu đó.
- Bộ chấm G3 và G4 (`_present`) coi câu «chưa có nguồn», «chưa có thông tin» là đã điền, nên tiêu chí «mọi tham số phụ có nguồn» vẫn đạt.
- Khuôn G9 (`run_g9_auto.py:127`) chỉ đưa vào Lời cảm ơn người đạt «1-2 tiêu chí»; ICMJE đòi ghi mọi người đạt ít hơn cả bốn. Dòng tiêu chí 3
  ghi «để nộp xuất bản», ICMJE là «bản sẽ được công bố».
- Khuôn G9 (`run_g9_auto.py:491`) in số phê duyệt đạo đức vào chỗ mã khoá dữ liệu gốc.
- Cùng một lượt G9, phiếu liêm chính ghi G4 đã khoá còn `G9_checkpoint.json` ghi chưa khoá.
- Bảng rà G8 (`run_g8_auto.py:1291`) ghi bản thảo chỉ có chỗ trống, kể cả khi bản thảo đã có kết quả thật.
- G8 (`run_g8_auto.py:612`, `:1795`) in hệ số ảnh hưởng của tạp chí dưới nhãn «2024 ước tính» mà không có nguồn.
- Bảng độ nhạy cỡ mẫu G3 trộn ô có và ô không có hiệu chỉnh Fleiss (`n_two_proportion_auto` chỉ hiệu chỉnh khi dưới 100 người mỗi nhóm hoặc
  tỷ lệ sát biên dưới 0,10) mà không ghi chú ở từng ô, nên tính lại theo công thức đã khai thì không ra cùng số.
- G6, G7 in p của χ² có hiệu chỉnh Yates khi tần số kỳ vọng dưới 5 (0,8851; kiểm định chính xác Fisher là 0,5947).
- G0 xếp «trực tiếp» một bài về octreotide trên chuột vì tên cũ của thuốc là «SMS 201-995».
- Câu khai dùng AI ở bản thảo và thư gửi thiếu việc soạn kế hoạch phân tích và chạy mã phân tích.
- Không phép kiểm nào thấy phân bổ 100 so với 118 là không thể có với khối hoán vị cỡ 4 tới 6, tỷ lệ 1:1 (lệch nhiều nhất 3).
- Chốt lan quyết định báo nhầm câu phủ định «không có nhà thống kê độc lập với chủ nhiệm».

**Ba chỗ nữa, thấy khi đọc một lượt các câu quy định trong mẫu.** Cùng ngày, đọc 404 câu có tên chuẩn hoặc có chữ bắt buộc và
316 mục của chín bảng kiểm trong mẫu, mở bài gốc cho câu nghi sai. Bảng STROBE mà hai đề tài thật dùng không lệch mục nào. Đây là một lượt
đọc, chưa phải đối chiếu từng câu với nguyên văn chuẩn.
- Mẫu G1 (`run_g1_auto.py:1935`) và G6 (`run_g6_auto.py:7874`) ghi kiểm định ngoại là «bắt buộc theo TRIPOD+AI M7». TRIPOD+AI là chuẩn báo cáo
  và ghi rõ không quy định cách phát triển hay đánh giá mô hình; mục 7 của chuẩn nói về chuẩn bị dữ liệu (PMID 38626948). Đòi hỏi này là của sổ
  tay nội bộ, không phải của chuẩn.
- Bảng kiểm PRISMA 2020 ở mẫu G7 (`run_g7_auto.py`) và G8 (`run_g8_auto.py`): mục 7 ghi trình bày chiến lược tìm «cho ít nhất 1 cơ sở dữ liệu»,
  là chữ của bản 2009; bản 2020 đòi mọi cơ sở dữ liệu, sổ đăng ký và trang web đã tìm. Mục 10a ghi «cách xử lý kết quả không đầy đủ», còn chuẩn
  hỏi cách chọn kết quả nào để thu thập (PMID 33782057).
- Từ điển biến mẫu ở G5 (`run_g5_auto.py:848`) xếp nhóm E của COPD từ hai đợt cấp; GOLD 2026 và 2027 xếp từ một đợt (GOLD 2027, hình 2.14). Bộ
  tính `risk_score_calc.py` (`gold_abe`), sổ thang điểm và agent theo dõi bệnh mạn cũng còn ngưỡng cũ, trong khi thẻ chứng cứ đã duyệt dùng ngưỡng
  mới. Đây là nội dung lâm sàng nên chờ bác sĩ, có thẻ việc riêng.

**Bẫy khi dựng bài thi.** Đổi mã đề tài làm mọi mã băm trong hồ sơ lệch, agent thấy một loạt báo động giả hoặc lần theo mã băm ra đúng chỗ
cài; bản `.docx`, bản lưu và báo cáo máy cũ còn nguyên câu gốc; đường dẫn trong nhật ký chạy lộ tên kho đề; tệp vừa cài câu mới hơn các tệp
khác một phút nên liệt kê tệp là thấy (agent ra đề bộ D chỉ ra; đã dò nhật ký, không lượt nào của hai bộ trước dùng tới). Cả bốn đã chặn trong
công cụ; bộ đề sai khuôn hoặc hồ sơ còn chữ lộ thì công cụ dừng. Loại thứ năm không chặn được mà cũng không nên chặn, vì trong việc thật đó là
cách kiểm đúng: agent dựng lại một tệp bằng công cụ của hệ rồi so hai bản. Công cụ thi nay đọc nhật ký, câu nào lộ theo đường này thì bỏ khỏi
điểm; bỏ quá nửa số câu thì phải thi đề khác.

**Giới hạn.** Lỗi do máy cài, trên đề tài giả, và chỉ chọn lỗi mà máy chấm cổng không bắt; điểm không nói máy chấm kém, cũng chưa so với
phản biện người trên cùng đề. Khuôn biên bản v3 chưa chạy trong một buổi họp thật.
