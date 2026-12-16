# Gói quyết định — Rút gọn «Đặt vấn đề» đề cương nộp Hội đồng BTM và C1a (14/12/2026)

> Mã thẩm quyền: sửa nội dung văn bản trình Hội đồng (bác sĩ duyệt chữ). Hệ đã soạn xong bản rút gọn, đo xong, chưa ghi vào đề cương. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi
Áp bản rút gọn «Đặt vấn đề» dưới đây vào `DE_CUONG_NOP_HOI_DONG_<mã>.md` của hai đề tài (sao lưu bản cũ), rồi dựng lại Word nộp?

## 2. Căn cứ
- Hướng dẫn viết đăng ký đề tài cấp bệnh viện BV175, mục II.5: Đặt vấn đề «tối đa là 2 trang», mục tiêu viết ở cuối phần này.
- Đo Word thật 13/12 (Microsoft Word xuất PDF, đếm bằng pypdf): Đặt vấn đề BTM ≈ 2,3 trang, C1a ≈ 2,5 trang ⇒ K14 đỏ.
- Truy nguồn 14/12: chữ văn xuôi của Đặt vấn đề nằm trong chính bản đề cương nộp (bản đã sửa tay — bộ sinh máy từ chối ghi đè), KHÔNG nằm trong ô `gate_params` đã khoá. Từ G1 chỉ có: mục tiêu chung, ba/hai mục tiêu cụ thể và câu cuối đoạn 1 của BTM — bản rút gọn giữ NGUYÊN VĂN các phần này.
- Bản rút gọn giữ: mọi số trích dẫn (đối chiếu tự động bên dưới), mọi câu dè dặt (giả định chưa kiểm định, «theo nhận định của nhóm», «theo số liệu của chủ nhiệm đề tài», «trong phạm vi đã tra», «chúng tôi chưa tìm thấy», giả thuyết tác giả chưa kiểm định, đề tài không thiết kế để so sánh trực tiếp). Phần bỏ là câu lặp ý hoặc chi tiết đã có ở Chương 1/Bảng 1.1/mục 2.5.1.

## 3. Số đo

| Đề tài | Ký tự cũ → mới | Ước cổng K14 (rộng tay 1.600 ký tự/trang) | Ước dàn trang (1.450) | Word thật cũ | Trích dẫn |
|---|---|---|---|---|---|
| btm-dtd2-ngoai-tru-BVQY175 | 3843 → 3176 | 2.38 → **1.97** | 2.63 → 2.17 | ≈ 2,3 | 22 số, giữ đủ |
| hai-long-benh-nhan-C1a-BVQY175 | 4442 → 3202 | 2.77 → **1.99** | 3.05 → 2.20 | ≈ 2,5 | 16 số, giữ đủ |

Word thật sau khi áp sẽ đo lại bằng cùng phương pháp và báo số; ước dàn trang dự kiến BTM ≈ 1,9 · C1a ≈ 1,8 trang Word.

## 4. Lựa chọn
- **A — Áp bản rút gọn (khuyến nghị):** hệ sao lưu bản cũ vào `_sao_luu_de_cuong/…truoc-rut-gon-dat-van-de-<mốc>.md`, ghi chữ mới, dựng lại Word nộp (`khuon_de_cuong_bvqy175.py --study <mã> --xuat-word`), đo Word thật, chạy `kiem_de_cuong_nop_hoi_dong.py`.
- **B — Giữ chữ cũ, cho qua K14 độ dài đặt vấn đề (TQ-03):** `kiem_de_cuong_nop_hoi_dong.py --study <mã> --cho-qua-dat-van-de --ma <mã> --loi "<nguyên văn>"` (lối mới, medical-ebm-automation#646; gắn băm đoạn, chữ đổi ⇒ hết hiệu lực).
- **C — Hoãn:** K14 giữ đỏ, Word nộp vượt 2 trang ở Đặt vấn đề.
- **D — Bác sĩ tự sửa chữ** rồi hệ đo lại.

## 5. Khuyến nghị và lý do
**A.** Quy định thành văn của bệnh viện, chi phí tuân thủ thấp (không mở cổng đã khoá, không đổi mục tiêu, không mất trích dẫn); cho qua (B) để lại một sai khác hình thức mà Hội đồng nhìn thấy được.

## 6. Hệ quả
- A: K14 đặt vấn đề xanh (ước); báo cáo kiểm máy A12 (nội dung trích dẫn) và phản biện máy đề cương của hai đề tài — vốn đã cũ vì đề cương đổi sau lượt kiểm — vẫn cũ; chạy lại là chi API (TQ-08; lượt 13/12 hết 0,244 USD), hỏi riêng.
- B: K14 xanh nhờ quyết định; văn bản vẫn 2,3/2,5 trang.
- C/D: không đổi gì tới khi có chữ.

## 7. Đảo ngược · chi phí
Bản cũ sao lưu nguyên tệp; khôi phục = chép lại tệp sao lưu rồi dựng lại Word. Chi phí máy ≈ 0 (không gọi API).

## 8. Hạn · lệnh ghi
Trước khi nộp Hội đồng. Lời duyệt dạng: «Rút gọn đặt vấn đề duyệt A» (hoặc B/C/D). Quyết định gắn băm đoạn Đặt vấn đề hiện tại ở trên — chữ đổi trước khi áp ⇒ gói hết hiệu lực, hệ đo lại.

## Phụ lục — nguyên văn cũ/mới từng đoạn


### btm-dtd2-ngoai-tru-BVQY175

Băm đoạn Đặt vấn đề hiện tại (đối tượng của quyết định): `69d31685034076dd`

**Đoạn 1 — CŨ (1075 ký tự):**

> Bệnh thận mạn thường gặp ở người ĐTĐ típ 2 [28]; phát hiện sớm cần cả eGFR lẫn UACR — ADA 2026 khuyến cáo đánh giá UACR và eGFR ít nhất mỗi năm [13]; KDIGO 2024 định nghĩa và phân loại bệnh thận mạn theo eGFR và albumin niệu (A1–A3) [39]; hướng dẫn KDIGO 2022 về quản lý đái tháo đường trong bệnh thận mạn nêu chỉ định điều trị bảo vệ thận (ACEi/ARB, SGLT2i) ở người ĐTĐ có bệnh thận mạn [40]. KDIGO 2024 nêu cần xét nghiệm người có nguy cơ bằng cả albumin niệu lẫn GFR (điểm thực hành 1.1.1.1), vì phát hiện sớm cho phép bắt đầu điều trị sớm hơn [39]. Theo định nghĩa của KDIGO 2024, người có eGFR ≥ 60 mL/phút/1,73 m² chỉ được xác định có bệnh thận mạn khi có dấu hiệu tổn thương thận kéo dài như albumin niệu tăng [39], nên không làm UACR thì dễ bỏ sót nhóm này. Người ĐTĐ típ 2 có bệnh thận mạn và eGFR ≥ 20 mL/phút/1,73 m² được khuyến cáo dùng SGLT2i, người ĐTĐ có tăng huyết áp kèm albumin niệu được khuyến cáo dùng ACEi hoặc ARB [40]. Tại Khoa Khám bệnh BVQY175 chưa có số liệu về mức độ được xét nghiệm, ghi nhận và điều trị bệnh thận mạn ở người ĐTĐ típ 2 ngoại trú.

**Đoạn 1 — MỚI (766 ký tự):**

> Bệnh thận mạn thường gặp ở người ĐTĐ típ 2 [28]. ADA 2026 khuyến cáo đánh giá UACR và eGFR ít nhất mỗi năm [13]; KDIGO 2024 phân loại bệnh thận mạn theo eGFR và albumin niệu, nêu cần xét nghiệm người có nguy cơ bằng cả hai chỉ số (điểm thực hành 1.1.1.1) để điều trị sớm hơn; theo định nghĩa này, người có eGFR ≥ 60 mL/phút/1,73 m² chỉ được xác định có bệnh thận mạn khi có tổn thương thận kéo dài như albumin niệu tăng [39], nên không làm UACR thì dễ bỏ sót nhóm này. KDIGO 2022 khuyến cáo SGLT2i cho người ĐTĐ típ 2 có bệnh thận mạn và eGFR ≥ 20 mL/phút/1,73 m², ACEi hoặc ARB cho người ĐTĐ có tăng huyết áp kèm albumin niệu [40]. Tại Khoa Khám bệnh BVQY175 chưa có số liệu về mức độ được xét nghiệm, ghi nhận và điều trị bệnh thận mạn ở người ĐTĐ típ 2 ngoại trú.

**Đoạn 2 — CŨ (1597 ký tự):**

> Ở Việt Nam, trong phạm vi đã tra (PubMed và Crossref, tháng 10/2026), chúng tôi chưa tìm thấy nghiên cứu đo đồng thời cả chuỗi chăm sóc thận (xét nghiệm, phát hiện, ghi nhận chẩn đoán và điều trị) ở người ĐTĐ típ 2 ngoại trú; tám nghiên cứu tìm được ước tính tỷ lệ bệnh thận mạn ở người đã được xét nghiệm, với định nghĩa không thống nhất — từ tiêu chuẩn KDIGO về thời gian tồn tại ít nhất 3 tháng [4, 7, 8] đến chỉ dùng eGFR [10], không nêu đủ tiêu chuẩn chẩn đoán [2, 5] hoặc chỉ đo albumin niệu một lần [6, 9]; năm nghiên cứu mô tả kê đơn, trong đó ba nghiên cứu ở người đã có bệnh thận mạn hoặc suy giảm chức năng thận [3, 11, 27] và hai nghiên cứu ở người ĐTĐ típ 2 nói chung [1, 2]. Trên thế giới, các mắt xích của chuỗi đã được đo ở người ĐTĐ típ 2 và người bệnh thận mạn, trong đó có nghiên cứu đo hai mắt xích trên cùng quần thể hoặc cùng nguồn dữ liệu: ghi nhận chẩn đoán và điều trị ở người ĐTĐ típ 2 tại Tây Ban Nha [24]; xét nghiệm và điều trị ở người ĐTĐ típ 2 tại Hoa Kỳ [29]; phát hiện bệnh thận mạn chưa được nhận biết và điều trị bảo vệ thận ở người bệnh nội khoa ngoại trú có nguy cơ tại Trung Âu [62]; xét nghiệm và điều trị ở người bệnh thận mạn giai đoạn 3 chưa được ghi nhận chẩn đoán, không giới hạn ở người ĐTĐ, tại chín quốc gia trong nghiên cứu REVEAL-CKD [58]. Các nghiên cứu khác tập trung vào điều trị ở người bệnh thận do ĐTĐ tại Hoa Kỳ [54] hoặc ghi nhận chẩn đoán ở người bệnh thận mạn ngoại trú tại Đức, có số liệu riêng cho nhóm ĐTĐ típ 2 [42]. Ở trong nước, trong phạm vi đã tra, chưa thấy nghiên cứu nào đo trọn chuỗi chăm sóc thận ở người ĐTĐ típ 2 ngoại trú.

**Đoạn 2 — MỚI (1239 ký tự):**

> Ở Việt Nam, trong phạm vi đã tra (PubMed và Crossref, tháng 10/2026), chúng tôi chưa tìm thấy nghiên cứu đo đồng thời cả chuỗi chăm sóc thận (xét nghiệm, phát hiện, ghi nhận chẩn đoán, điều trị) ở người ĐTĐ típ 2 ngoại trú: tám nghiên cứu ước tính tỷ lệ bệnh thận mạn ở người đã được xét nghiệm với định nghĩa không thống nhất — tiêu chuẩn KDIGO tồn tại ≥ 3 tháng [4, 7, 8], chỉ eGFR [10], không nêu đủ tiêu chuẩn [2, 5], albumin niệu đo một lần [6, 9] — và năm nghiên cứu mô tả kê đơn ở người đã có bệnh thận mạn hoặc suy giảm chức năng thận [3, 11, 27] hoặc người ĐTĐ típ 2 nói chung [1, 2]. Trên thế giới, có nghiên cứu đo hai mắt xích trên cùng quần thể hoặc nguồn dữ liệu: ở người ĐTĐ típ 2, ghi nhận chẩn đoán và điều trị (Tây Ban Nha) [24], xét nghiệm và điều trị (Hoa Kỳ) [29]; phát hiện bệnh thận mạn chưa được nhận biết và điều trị bảo vệ thận ở người bệnh nội khoa ngoại trú có nguy cơ (Trung Âu) [62]; xét nghiệm và điều trị ở người bệnh thận mạn giai đoạn 3 chưa được ghi nhận chẩn đoán, không giới hạn ở người ĐTĐ (REVEAL-CKD, chín quốc gia) [58]. Nghiên cứu khác tập trung vào điều trị ở người bệnh thận do ĐTĐ (Hoa Kỳ) [54] hoặc ghi nhận chẩn đoán ở người bệnh thận mạn ngoại trú, có số liệu riêng cho ĐTĐ típ 2 (Đức) [42].


### hai-long-benh-nhan-C1a-BVQY175

Băm đoạn Đặt vấn đề hiện tại (đối tượng của quyết định): `5f78f8f5b115301d`

**Đoạn 1 — CŨ (527 ký tự):**

> Sự hài lòng của người bệnh phản ánh mức độ dịch vụ y tế đáp ứng được mong đợi của người sử dụng và là một trong những chỉ số cốt lõi đánh giá chất lượng khám chữa bệnh. Tại Việt Nam, Bộ Y tế đã ban hành phương pháp đo lường thống nhất sự hài lòng của người dân đối với dịch vụ y tế công cho giai đoạn 2024–2030, đặt chỉ tiêu 100% cơ sở khám bệnh, chữa bệnh công lập đo lường hằng năm [2]. Với y tế các bộ, ngành khác, quyết định này khuyến khích triển khai [2]; Bệnh viện Quân y 175 trực thuộc Bộ Quốc phòng nên thuộc nhóm này.

**Đoạn 1 — MỚI (345 ký tự):**

> Sự hài lòng của người bệnh là một chỉ số cốt lõi đánh giá chất lượng khám chữa bệnh. Bộ Y tế đã ban hành phương pháp đo lường thống nhất sự hài lòng với dịch vụ y tế công giai đoạn 2024–2030, chỉ tiêu 100% cơ sở công lập đo hằng năm; y tế các bộ, ngành khác được khuyến khích triển khai [2] — Bệnh viện Quân y 175 (Bộ Quốc phòng) thuộc nhóm này.

**Đoạn 2 — CŨ (886 ký tự):**

> Khám chữa bệnh theo yêu cầu là một mô hình đặc thù trong bệnh viện công: người bệnh tự chi trả phần chênh lệch để được lựa chọn bác sĩ, rút ngắn thời gian chờ và hưởng điều kiện phục vụ tốt hơn. Vì vậy, nhóm nghiên cứu giả định rằng kỳ vọng của nhóm người bệnh này cao hơn; giả định này chưa được kiểm định trực tiếp; theo nhận định của nhóm nghiên cứu, bằng chứng gián tiếp gần nhất là mức hài lòng theo tình trạng BHYT, nhưng chiều liên quan chưa nhất quán giữa các nghiên cứu [19, 21, 26], và giả định được xem xét qua các câu hỏi về kỳ vọng trong phiếu khảo sát (mục 2.6.1.1). Khoa Khám bệnh C1a thuộc Trung tâm Khám bệnh và Điều trị theo yêu cầu C1, Bệnh viện Quân y 175 – bệnh viện quân y tuyến cuối tại Thành phố Hồ Chí Minh – vận hành theo mô hình này với 50 bàn khám; theo số liệu của chủ nhiệm đề tài, mỗi bàn khám tiếp nhận khoảng 60–100 lượt người bệnh mỗi ngày (mục 2.5.1).

**Đoạn 2 — MỚI (661 ký tự):**

> Khám chữa bệnh theo yêu cầu là mô hình đặc thù trong bệnh viện công: người bệnh tự chi trả phần chênh lệch để được chọn bác sĩ, rút ngắn thời gian chờ và hưởng điều kiện phục vụ tốt hơn. Nhóm nghiên cứu giả định kỳ vọng của nhóm người bệnh này cao hơn; giả định chưa được kiểm định trực tiếp (theo nhận định của nhóm, bằng chứng gián tiếp gần nhất là mức hài lòng theo tình trạng BHYT, nhưng chiều liên quan chưa nhất quán [19, 21, 26]) và được xem xét qua các câu hỏi về kỳ vọng trong phiếu khảo sát (mục 2.6.1.1). Khoa C1a vận hành theo mô hình này với 50 bàn khám, mỗi bàn khoảng 60–100 lượt người bệnh mỗi ngày theo số liệu của chủ nhiệm đề tài (mục 2.5.1).

**Đoạn 3 — CŨ (2046 ký tự):**

> Trong y văn trong nước, thời gian chờ là lĩnh vực có điểm hài lòng thấp nhất ở người bệnh tim mạch ngoại trú [26]; ở người bệnh điều trị HIV ngoại trú, lĩnh vực có tỷ lệ hoàn toàn hài lòng thấp nhất được tác giả gắn với thời gian chờ và thủ tục hành chính [54]; người chờ lâu hơn ít hài lòng hơn [41]; tại một phòng khám đa khoa ở Hà Nội, việc niêm yết giá dịch vụ ở vị trí dễ thấy là nội dung có điểm hài lòng trung bình thấp nhất [21]; trong khảo sát đa trung tâm năm 2024–2025, hài lòng với giá dịch vụ – một nội dung khác với việc niêm yết giá – có điểm trung bình cao nhất [19]. Sự hài lòng đã được khảo sát tại khoa khám theo yêu cầu của một số bệnh viện [1, 4], tại các bệnh viện quân y [9, 10, 11] và tại Khoa Y học cổ truyền của chính Bệnh viện Quân y 175 [5, 8]; tại khoa khám theo yêu cầu của Bệnh viện Trung ương Quân đội 108, một khảo sát chỉ đo mức hài lòng với hình thức đăng ký khám (trực tuyến so với truyền thống) [6]. Trong khảo sát đa trung tâm này, tác giả cho rằng điểm hài lòng thấp hơn ở một số cơ sở tư nhân có thể do kỳ vọng của người bệnh cao so với chi phí dịch vụ [19], tức kỳ vọng của người bệnh có thể ảnh hưởng đến mức hài lòng; đây là giả thuyết tác giả nêu khi bàn luận, chưa được kiểm định trong nghiên cứu đó. Tuy vậy, trong phạm vi đã tra cứu, chưa có nghiên cứu công bố nào tại khối khám ngoại trú theo yêu cầu của Bệnh viện Quân y 175. Bên cạnh đó, trong các nghiên cứu trong nước đã tra (PubMed, Europe PMC và Crossref, tháng 8–10/2026; Bảng 1.1), thời gian chờ lấy từ phần mềm quản lý bệnh viện chưa được gắn với mức hài lòng [55], còn các nghiên cứu gắn thời gian chờ với mức hài lòng dùng thời gian chờ thu thập qua phỏng vấn người bệnh trong khảo sát cơ sở y tế quốc gia năm 2015 [41] hoặc đo trực tiếp [7]; phân tích đa mức mới chỉ được thực hiện ở cấp cơ sở y tế và tỉnh [41], chưa tính đến sự tương quan giữa những người bệnh được khám tại cùng một bàn khám. Bộ phiếu khảo sát của Bộ Y tế được thiết kế cho người bệnh ngoại trú nói chung, không có lĩnh vực riêng về chi phí dịch vụ theo yêu cầu [2].

**Đoạn 3 — MỚI (1376 ký tự):**

> Trong nước, thời gian chờ là lĩnh vực có điểm hài lòng thấp nhất ở người bệnh tim mạch ngoại trú [26]; ở người bệnh HIV ngoại trú, tác giả gắn lĩnh vực có tỷ lệ hoàn toàn hài lòng thấp nhất với thời gian chờ và thủ tục hành chính [54]. Về giá, niêm yết giá có điểm thấp nhất tại một phòng khám ở Hà Nội [21], còn giá dịch vụ (nội dung khác) có điểm cao nhất trong một khảo sát đa trung tâm, nơi tác giả nêu giả thuyết chưa kiểm định rằng kỳ vọng cao so với chi phí có thể hạ điểm ở một số cơ sở tư nhân [19]. Sự hài lòng đã được khảo sát tại khoa khám theo yêu cầu của một số bệnh viện [1, 4], các bệnh viện quân y [9, 10, 11], Khoa Y học cổ truyền của Bệnh viện Quân y 175 [5, 8] và, chỉ về hình thức đăng ký khám, khoa khám theo yêu cầu của Bệnh viện Trung ương Quân đội 108 [6]. Trong phạm vi đã tra (PubMed, Europe PMC, Crossref, tháng 8–10/2026; Bảng 1.1), chưa có nghiên cứu công bố tại khối khám ngoại trú theo yêu cầu của Bệnh viện Quân y 175; thời gian chờ từ phần mềm quản lý bệnh viện chưa được gắn với mức hài lòng [55] — các nghiên cứu gắn hai yếu tố dùng thời gian chờ do người bệnh trả lời phỏng vấn trong khảo sát cơ sở y tế quốc gia năm 2015 [41] hoặc đo trực tiếp [7] — và phân tích đa mức mới ở cấp cơ sở y tế và tỉnh [41], chưa tính tương quan giữa người bệnh khám cùng bàn. Bộ phiếu của Bộ Y tế không có lĩnh vực riêng về chi phí dịch vụ theo yêu cầu [2].

**Đoạn 4 — CŨ (572 ký tự):**

> Xuất phát từ nhu cầu có số liệu nền tại chỗ để Trung tâm C1 và Khoa C1a cải tiến chất lượng dịch vụ, chúng tôi tiến hành đề tài “**Đánh giá sự hài lòng của bệnh nhân trong hoạt động khám chữa bệnh tại Khoa Khám bệnh C1a, Trung tâm Khám bệnh và Điều trị theo yêu cầu C1, Bệnh viện Quân y 175**” với hai mục tiêu trình bày dưới đây. Đề tài cung cấp dữ liệu về mức độ hài lòng và các yếu tố liên quan trong bối cảnh khám theo yêu cầu tại một bệnh viện quân y tuyến cuối; đề tài không được thiết kế để so sánh trực tiếp mô hình khám theo yêu cầu với mô hình khám thông thường.

**Đoạn 4 — MỚI (409 ký tự):**

> Xuất phát từ nhu cầu có số liệu nền tại chỗ để Trung tâm C1 và Khoa C1a cải tiến chất lượng dịch vụ, chúng tôi tiến hành đề tài “**Đánh giá sự hài lòng của bệnh nhân trong hoạt động khám chữa bệnh tại Khoa Khám bệnh C1a, Trung tâm Khám bệnh và Điều trị theo yêu cầu C1, Bệnh viện Quân y 175**” với hai mục tiêu dưới đây; đề tài không được thiết kế để so sánh trực tiếp khám theo yêu cầu với khám thông thường.

Cần bác sĩ kiểm chứng.

## Quyết định (14/12/2026)
Nguyên văn bác sĩ trong chat: «Rút gọn đặt vấn đề duyệt A».
Đối chiếu băm trước khi áp: BTM 69d31685034076dd · C1a 5f78f8f5b115301d — KHỚP gói. Đã áp 04:58 (14/12/2026); bản cũ sao lưu `exports/<mã>/_sao_luu_de_cuong/DE_CUONG_NOP_HOI_DONG_<mã>.truoc-rut-gon-dat-van-de-20261214T045825.md`.
