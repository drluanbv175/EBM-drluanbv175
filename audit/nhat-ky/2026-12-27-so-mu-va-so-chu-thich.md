# 27/12/2026 — Số mũ và số chú thích bị làm phẳng ở mọi công cụ đọc bài, và bộ kiểm trình bày hồ sơ nghiên cứu báo nhầm quá nửa (BH215)

**Lời bác sĩ, nguyên văn:** «số chú thích hoặc số mũ đôi phải đúng chuẩn định dạng»; «Tất cả vấn đề chỉnh bày phải đúng chuẩn định dạng,đúng chuẩn tất cả cho cả hệ nghiên cứu y khoa và chứng cứ y khoa cho thực hành lâm sàng».

**Hiện tượng.** Một trang Obsidian ghi «giảm tiểu cầu (<50 × 109/L)». Mọi công cụ đọc bài đều làm phẳng chữ: `extract_text()` của PDF, `itertext()` của XML và phép bỏ thẻ HTML biến «10⁹/L» thành «109/L», «treatment.²⁰ Prognosis» thành «treatment.20 Prognosis», «0.85²⁰» thành «0.8520». Hậu quả không chỉ là xấu: phép so số lấy nhầm số chú thích làm số liệu, câu dính nhau nên bản đọc sâu bỏ sót câu. Bản chữ thuần của PubMed cũng mất số mũ ngay từ nguồn.

**Cách vá.**
- Một bộ đọc chung `tools/so_mu.py`, trùng byte ở hai repo. PDF: `pypdf` trả từng mảnh chữ kèm cỡ và vị trí, mảnh nhỏ hơn và nhô lên so với chữ kề là số mũ; đưa ký tự mũ về số thường mà không trùng chữ rút thường thì trả chữ rút thường, nên không mất chữ. XML, HTML: thẻ `<sup>` và số tham khảo dính sau chữ.
- Một bảng ký hiệu `KY_HIEU` ở cửa ra cho chữ đã gõ dính, bản Python và bản JavaScript sinh từ cùng một chỗ. Chỉ nhận mẫu mà cách đọc khác là vô nghĩa.
- DATA của dashboard và sổ cái không đổi: chỉ đổi cách đọc bài và cách in ra.
- Kết quả gọi API đã trả phí vẫn dùng được: khoá bộ đệm tính theo cách rút chữ cũ.

**Đo trên kho thật.** Kho Obsidian dựng thử 6.713 tệp: 0 chỗ còn thiếu số mũ, 116.916 liên kết không gãy cái nào. Bộ năm của 247 dashboard hiện hành: 958/985 tệp đạt, 27 tệp sinh lại là hết. Dashboard đã xuất nhúng sẵn vỏ cũ, nên thêm lệnh `dong_bo_khoi_trinh_bay.py --dashboard --ap-dung`: thử trên bản chép 518 tệp, dựng mọi thẻ và mọi mục trước và sau, 53 tệp đổi 234 dòng hiển thị, tất cả là số mũ và ngày, DATA giữ nguyên từng ký tự, còn 0 chỗ thiếu số mũ. Trang trung tâm không mở kho chính mà mở bản sao ở `EBM_MASTER/WEB_DASHBOARDS`; nơi đó có 107 bản cũ chưa từng có khối chuẩn, chèn khối vào thì trang vẫn hiện kiểu cũ mà bộ kiểm lại báo đạt, nên lệnh nêu tên để thay cả vỏ. Hai bảng ký hiệu cũ và mới so trên 6.933 tệp, kết quả giống hệt.

**Phần hồ sơ nghiên cứu.** Đo hai đề tài thật trên bản chép ra 962 lỗi trình bày. Đọc từng loại thì quá nửa là bộ kiểm báo nhầm: số mục «2.2» ở cột «Vị trí» bị coi là số thập phân, gói câu hỏi bảo vệ (tự ghi là không nộp) bị chấm như văn bản nộp, «Phụ lục I» của một Thông tư bị coi là phụ lục thiếu. Sửa bộ kiểm còn 259, ở 25 trong 136 tệp, đều là tệp viết tay và bản Word cũ. Đề cương nộp, mẫu chính thức và hồ sơ nộp IRB của cả hai đề tài: 0 lỗi; số mũ viết dính: 0. Nếu sửa tài liệu theo bộ kiểm cũ thì cửa ra đã đổi «2.2» thành «2,2» trong bảng đối chiếu chuẩn báo cáo.

**Còn sót ở các hàm bỏ thẻ HTML, tìm ra trước khi gộp.** BH215 chỉ dò `extract_text()` và `itertext()`, nên không thấy những nơi tự bỏ thẻ bằng biểu thức chính quy. Đo kho ứng viên thật (36.895 bản ghi): 561 tóm tắt bài mất số mũ, 24 tên bài hiện nguyên thẻ «<sup>18</sup>F-FDG» vì Europe PMC mã hoá thẻ hai lần. Đường dự phòng Europe PMC khi nạp EndNote biến «10⁹/L» thành «10 9 /L», và một phép thử cũ đang chốt đúng cái sai đó. Vá ở hàm làm sạch chung của repo y khoa, các lane hướng dẫn, abstract theo DOI, đường nạp EndNote (PubMed, Europe PMC, Crossref), phép so cụm điều kiện và phép rà tên bài trong kho toàn văn. So hàm cũ với hàm mới trên 54.439 tên bài và tóm tắt: 602 chỗ đổi, đều chỉ là dạng ký tự.

Cũng ở các hàm đó: biểu thức `<[^>]+>` coi «eGFR <90 and >30» là một thẻ và xoá ngưỡng số, còn lại «eGFR 30». Thẻ thật luôn mở đầu bằng chữ, nên biểu thức mới đòi một chữ cái sau dấu «<».

Bảng ký hiệu thêm các dạng hiếm gặp khi đo («P = 3.1 × 10-21», «cm²/m2», «hr-1», «[18F]-FDG»): 43 chỗ đổi thêm trên 42.982 nguồn chữ, đọc từng chỗ, không chỗ nào sai. Khuôn dashboard nhúng ở repo y khoa đã cũ hơn bản chuẩn, chép lại cùng lượt.

**Mã mục «I2» không phải thống kê I².** Mẫu «ô bảng chỉ có I2» đổi luôn cột mã mục của bảng kiểm ACCORD (I1, I2, I3): bộ kiểm báo lỗi giả, kịch bản giả lập đồng thuận Delphi ở CI của repo y khoa đỏ, và bản Word in mã mục thành «I²». Nay ô «I2» ở đầu hàng chỉ được đổi khi ô kế bên là số; «I2» đứng một mình, «mục I2», «ACCORD I2» giữ nguyên. Đo trước khi siết: dashboard, vault Obsidian và hồ sơ đề tài không có ô nào chỉ ghi «I2», nên không chỗ nào đang đúng bị mất.

**Hai bẫy gặp khi làm.**
- Bảng ký hiệu chậm khi một dòng có dấu hiệu thì dò cả tệp: 700 tệp mất 13,8 giây, dò theo cụm dòng còn 2,75 giây, kết quả giống hệt.
- «{tau2}» trong khuôn câu là tên biến của chương trình; đổi thành «{tau²}» làm hỏng bộ sinh cỡ mẫu. Mẫu τ, χ nay không nhận tên nằm trong ngoặc nhọn hoặc nháy.

**Kiểm hồi quy.** `tools/test_so_mu_20261227.py`, `tools/test_so_mu_cong_cu_20261227.py`, chốt BH215 ở repo gốc; `tests/test_so_mu_va_bo_kiem_trinh_bay_20261227.py` ở repo y khoa. Đột biến: 30/30 ở mô đun số mũ, 50/50 ở nơi gọi của hệ chứng cứ (lượt đầu lọt 19 vì thiếu phép thử), 29/29 ở lệnh áp cho dashboard và phép kiểm bản sao ở trung tâm, 49/49 ở phần hồ sơ nghiên cứu và bản ghi các nguồn, 27/27 ở mẫu ký hiệu thêm và đường nạp EndNote; bản không bẻ thì xanh. BH215 nêu tên mọi công cụ còn đọc bài bằng `extract_text()` hay `itertext()` mà không qua `so_mu` và không ghi lý do miễn.

**Còn lại.** Chỉ số dưới (CO2, SpO2) vẫn viết liền theo lệ y văn tiếng Việt.
