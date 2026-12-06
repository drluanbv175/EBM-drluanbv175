# 05/12/2026 — K18 đo bản thảo bắt chéo và bậc thang theo CONSORT 2025 của mã chuỗi, bỏ qua chuẩn của biến thể

**Phát hiện:** 05/12/2026, chip bác sĩ giao «Cho K18 bản thảo áp chuẩn của biến thể thiết kế», đo trên hai kịch bản
trọn vòng `rct_bat_cheo` và `rct_buoc_thang`.

**Nguyên nhân gốc:** `tieu_chi_ban_thao.chuan_ap_dung_ban_thao` (repo y khoa) gọi `K.chuan_ap_dung(thiet_ke, md)` mà
không truyền mã biến thể. K17 (đề cương) đã cộng chuẩn riêng của biến thể, còn K18 (bài báo) thì chưa. Vì vậy bản thảo
của thử nghiệm bắt chéo chỉ được đo theo CONSORT 2025, không theo CONSORT crossover 2019 (Dwan 2019, PMID 31366597).
Bản thảo bậc thang cũng vậy: không đo theo CONSORT-SW 2018 (Hemming 2018, PMID 30413417). Chuỗi hệ quả:
- G1 chép nhãn «Thử nghiệm Ngẫu nhiên Đối chứng (RCT)» của mã chuỗi, nên tóm tắt và §1 không nêu thiết kế bắt
  chéo/bậc thang (mục 1b của hai chuẩn);
- sơ đồ luồng dùng khuôn RCT song song, chỉ có hộp theo NHÓM. Chương Kết quả vì thế không báo được số người theo
  từng trình tự và từng giai đoạn (bắt chéo 13a/13b) hay theo điều kiện (bậc thang 13a). Với bậc thang, sổ sàng lọc
  còn ghi «phân bổ ngẫu nhiên» từng người, trong khi bậc thang ngẫu nhiên hoá thứ tự chuyển của CỤM;
- G7 không có tiến độ chuyển thực tế (bậc thang 14a), cũng không có kết cục từng giai đoạn của từng trình tự (bắt
  chéo 17a).
K18 không báo thiếu những mục trên vì chuẩn của biến thể chưa từng nằm trong danh sách chuẩn áp dụng.

**Cách vá (repo y khoa):**
- `chuan_ap_dung_ban_thao(…, bien_the)` nối qua G7 (phụ lục bảng kiểm), `go_khung_ban_thao_g7`,
  `kiem_ban_thao_tap_chi`, `hoi_dong_khoa_hoc`, `gia_lap_tron_vong._chuan_bao_cao` và `kiem_gia_lap_16`. Chuẩn cơ sở
  chưa có tiêu chí K18 thì ghi «chưa đo» và `kiem_gia_lap_16` tính là trượt, không bao giờ đạt.
- `_GHI_DE` cho hai chuẩn: bắt chéo 1b, 13a, 13b, 16, 17a; bậc thang 1b, 13a, 14a, 16, 17a. Mục 1b theo bảng kiểm tóm
  tắt. Các mục kết quả đòi SỐ thật, nên câu kế hoạch chép sang Kết quả không còn đạt.
- `bien_the_thiet_ke`: `nhan_thiet_ke`, `mau_so_do_luong` (crossover · stepped_wedge), nhãn nhánh và câu phân bổ của
  sơ đồ luồng. `ve_bieu_do.MAU_SO_DO_LUONG_BIEN_THE` có hộp theo trình tự × giai đoạn (bắt chéo) và theo điều kiện
  (bậc thang).
- G7: khối bắt chéo và khối bậc thang. Khối bậc thang có sơ đồ thiết kế kèm câu dẫn văn xuôi, tiêu chuẩn chọn người
  trong cụm, tiến độ thực tế do tác giả khai ở `step_schedule_actual` (ô [CẦN] khi vắng), mẫu số ITT và hiệu ứng thời
  gian theo giai đoạn. G6 bắt chéo báo kết cục từng giai đoạn của từng trình tự, chỉ khi công thức nửa hiệu đã duyệt.
- Giả lập bậc thang có lời khai tiến độ và câu Kết quả/kết luận đúng thiết kế.
- CONSORT 2025 22a (số theo nhánh) và 25 (Bảng 1) chấm theo ĐƠN VỊ của chuẩn biến thể. Trọn vòng `rct_buoc_thang`
  lần đầu trượt hai mục này: mẫu chung đòi «theo từng nhóm», trong khi CONSORT-SW 2018 mục 13a/15 báo theo điều kiện
  hoặc trình tự được phân bổ, còn CONSORT crossover 2019 mục 13a/15 báo theo trình tự và giai đoạn.
  `_CONSORT_BIEN_THE` thay yếu tố đơn vị của 22a, 25 theo nguyên văn chuẩn biến thể. Bậc thang còn đòi số NHẬN điều
  kiện theo lịch. Bảng thay chỉ áp khi biến thể được khai: RCT song song vẫn đòi «nhóm», mẫu chung không nới.

**Điểm yếu chốt lộ ra khi viết test (đã vá tại nguồn, không nới assertion):**
- «kèm KTC 95%» không có số vẫn đạt yếu tố «có KTC số» ⇒ `_KTC_CO_SO` thêm lookahead loại «95 %» đứng một mình.
- Số người của mục 13a bắt chéo khớp cả câu mất theo dõi ⇒ mẫu đòi động từ đúng bước (được phân bổ · nhận can thiệp ·
  được phân tích) cùng câu với trình tự và giai đoạn.
- Số quan sát và số cụm của 1b bậc thang khớp hai con số không liên quan ⇒ hai số phải gắn nhau, khoảng giữa không
  chứa chữ số, và có thêm mẫu «… quan sát được phân tích ở … cụm».
- Dòng in đậm cả dòng không đánh số là TÊN MỤC với K18 (`la_tieu_de_nhan_manh`). Tiêu đề bảng sơ đồ bậc thang vì thế
  không phải bằng chứng cho 3a ⇒ G7 thêm câu dẫn văn xuôi; luật K18 giữ nguyên.
- CONSORT 2025 24a (can thiệp như thực tế đã nhận) đạt GIẢ ở cả hai biến thể. Bậc thang: sổ sàng lọc không có hộp
  «Nhận can thiệp…» nên G7 không in khối can thiệp đã triển khai, và 24a lấy câu mẫu số của mục 16 («… không lọc theo
  tuân thủ») làm bằng chứng. Bắt chéo: khối in «người ở NHÓM can thiệp trước» và chỉ có giai đoạn 1. ⇒ Mẫu 24a loại
  «tuân thủ» đứng sau «lọc theo»/«bất kể». Khối G7 nhận cả hộp «Nhận điều kiện theo lịch đã phân bổ» và gắn đơn vị
  của biến thể: bậc thang báo theo điều kiện, bắt chéo báo theo trình tự và đủ hai giai đoạn.
- Test 22/11 `test_g7_bac_thang_khong_nhan_ra_trinh_tu_thi_o_can` đỏ sau khi có khối G7 bậc thang (phần tóm tắt
  nay là ô [CẦN], không còn rỗng). Assertion được viết lại theo đúng ý định gốc: số cụm theo trình tự là ô [CẦN],
  không chép nhãn «cụm vào nhóm». Assertion không bị nới.

**Kiểm hồi quy:** `tests/test_k18_bien_the_20261205.py` có 43 ca: chuẩn áp dụng theo biến thể; bản thảo đủ yếu tố
là đạt, bỏ từng yếu tố là thiếu; câu kế hoạch chép sang Kết quả không đạt; mẫu sơ đồ luồng; khối G7 bậc thang có và
vắng lời khai; bắt chéo theo giai đoạn chỉ khi công thức nửa hiệu đã duyệt; CONSORT 2025 22a/25/24a theo đơn vị của
biến thể; câu mẫu số không làm bằng chứng cho 24a. Sổ `config/dot_bien_dinh_ky.json` có 21 đột biến định kỳ K18BT-*.
Ở cấp hàm, bản thảo bậc thang đạt trọn CONSORT-SW 2018 và bản thảo bắt chéo đạt 14/14 mục. Trọn vòng trên commit
4ddce12f của repo y khoa: `rct_buoc_thang` và `rct_bat_cheo` đều khoá gói G10, 0 ô lỗi máy. 24a của cả hai lấy
bằng chứng từ khối G7 «Can thiệp theo từng điều kiện/trình tự như đã triển khai». `cohort_its` vẫn đạt. Bắt chéo
còn ⚪ CONSORT-ROUTINE 2021, là chuẩn có điều kiện chưa có tiêu chí K18 (cảnh báo, không tính là đạt).

**Dạy agent:** `viet-ban-thao` (K18 theo biến thể; CONSORT 2025 22a/25/24a theo đơn vị biến thể; lệnh
`ve_bieu_do.py mau-so-do-luong --bien-the`), `binh-duyet` (soát theo chuẩn của biến thể), `dieu-phoi-g7` (định tuyến
mục thiếu của chuẩn biến thể), `phan-tich-thong-ke` (kết cục từng giai đoạn của từng trình tự trong thử nghiệm bắt
chéo).

**Còn mở, có chủ đích:** CONSORT-ROUTINE 2021 (PMID 33926904) và các chuẩn biến thể khác chưa có tiêu chí K18 hiện
báo «chưa đo» (trượt). Mỗi chuẩn cần bộ `_GHI_DE` riêng.
