# Chuẩn chung của mọi tác vụ cập nhật chứng cứ

Bác sĩ 23/12/2026, nguyên văn: «Hãy đảm bảo việc cập nhật rà soát và bổ sung tất cả các vấn đề trong hệ thống chứng cứ,trong Obsidian
và trong Endnote;Việc cập nhật phải đảm bảo đồng bộ hệ thống,Obsidian và Endnote;Mỗi chứng cứ cập nhật phải đúng chuẩn của hệ thống đã
được xậy dựng;Các tác vụ tuần và các tác vụ liên quan về cập nhật chứng cứ luôn phải thống nhất với tác vụ tháng».

Chủ chung của hệ chứng cứ là Điều phối tổng `dieu-phoi-chung-cu` (bác sĩ 27/12/2026): thay bác sĩ giải quyết và chịu trách nhiệm trước bác sĩ.
Việc nào Điều phối tổng tự quyết, việc nào bác sĩ xác thực: mục `uy_quyen` trong `sync/hien-chuong-chung-cu.json`.

Ba tác vụ lịch của hệ chứng cứ theo tệp này: tuần `goi-duyet-tuan-ebm`, tháng `cap-nhat-thang-ebm`, rút bài `kiem-rut-bai-kho-thang`.
Ngày giờ từng tác vụ ở `sync/lich-nen-ky-vong.json`. SKILL của tác vụ nói thứ tự bước; tệp này nói phạm vi, chủ việc và chuẩn. Hai nơi nói khác nhau
thì dừng ở việc đó và báo, không tự chọn. Kiểm: `python3 tools/kiem_thong_nhat_nhip_chung_cu.py` (chốt BH199, chạy trong CI).

## 1. Phạm vi: «tất cả các vấn đề» là gì

Một vấn đề được tính khi có ở ÍT NHẤT một trong ba nơi: dashboard hiện hành, vault Obsidian, thư mục EndNote có bài thật. Sổ độ phủ
`EBM-Dashboards/derivatives/SO-DO-PHU-VAN-DE.md` ghi mỗi vấn đề một dòng với chín mặt:

| Mặt | Đủ khi | Thiếu thì ai bù |
|---|---|---|
| Giám sát | có chủ đề đang bật trong danh sách giám sát | bác sĩ duyệt đề xuất giám sát |
| Quét | chủ đề đó có lượt quét đạt trong 35 ngày | lượt tuần quét cả danh sách; lượt tháng quét bù |
| Obsidian | vault dựng từ đúng bản này | máy tự làm mới ở nền |
| EndNote | mọi nguồn «Áp dụng» và «Cân nhắc» có bản ghi còn sống | phiên có người, lệnh sẵn trong sổ |
| Toàn văn PDF | mọi nguồn «Áp dụng» có PDF toàn văn trong EndNote | phiên có người: gom, in PDF từ kho, gắn vào bản ghi |
| Bản tiếng Việt | mọi nguồn «Áp dụng» tin cậy cao có bản tiếng Việt chi tiết cạnh PDF | phiên có người, từng bài, bản mới nhất trước |
| Chuẩn | đạt mục 3 dưới đây trên đúng bản này | sửa tại dashboard trong phiên có người |
| Bản đọc, Word | không cũ hơn nội dung | lượt tuần xuất lại tối đa 5 bản; phần dư ghi số |
| Hình ảnh | có ảnh thật kèm dấu hiệu, tệp đúng hồ sơ, bài nguồn ảnh không bị rút; hoặc đã ghi vì sao vấn đề không cần hình | phiên có người thêm ảnh rồi nối ở `sync/hinh-anh-theo-van-de.json` |

Hai chiều ngược cũng phải báo: thư mục EndNote có bài mà hệ chưa có vấn đề, và vấn đề chỉ còn trong Obsidian. Sổ còn nêu thẻ gói tuần bác sĩ
đã duyệt ✓ mà chưa có trong dashboard hiện hành nào: duyệt xong mà không vào bảng thì vấn đề vẫn chưa được bổ sung.

Mọi thư mục EndNote có bài đều phải có dòng trong phiếu rà định kỳ `EBM-Dashboards/derivatives/CAP-NHAT-THANG-THU-MUC_<tháng>.md` (bác sĩ 25/12/2026,
nguyên văn: «- **Tình trạng cập nhật:** ⚪ Chưa được rà soát định kỳ hãy đưa vào tác vụ tháng để không tất cả các vấn đề luôn được cập nhật định kỳ»).
Trang chuyên khoa trong Obsidian lấy dòng «Tình trạng cập nhật» từ phiếu này. Lệnh `python3 tools/doi_chieu_ba_noi.py --ghi` của lượt tuần và lượt tháng tự
đo lại phiếu khi có thư mục chưa vào phiếu, khi có lượt quét mới hơn phiếu, hoặc khi phiếu quá 6 ngày. Số «chưa vào phiếu» phải bằng 0; khác 0 thì nêu
tên từng thư mục.

## 1b. Chẩn đoán hình ảnh đi cùng mọi vấn đề

Bác sĩ 26/12/2026, nguyên văn: «Vấn đề chẩn đoán hình ảnh cho thực hành lâm sàng chưa thấy cập nhật động bộ vào hệ thống,Obsidian và Endnote,chưa có sự
kết nối liền mạch với các vấn đề ,các chuyên khoa;Các tác vụ cập nhật đã bổ sung đồng bộ chưa rõ sao». Vì vậy mỗi báo cáo có một phần riêng về hình ảnh.
Lệnh `python3 tools/doi_chieu_ba_noi.py --ghi` in khối «CHẨN ĐOÁN HÌNH ẢNH — bác sĩ mở được ở đâu»; báo cáo chép nguyên khối, không tóm lại.

| Tác vụ | Làm gì với hình ảnh | Chữ phải có trong SKILL |
|---|---|---|
| goi-duyet-tuan-ebm | quét chủ đề giám sát của mọi bảng hình ảnh cùng cả danh sách; bài mới về hình ảnh vào thẻ như mọi bài khác; đo lối vào ở từng nơi | «## Chẩn đoán hình ảnh» |
| cap-nhat-thang-ebm | như lượt tuần, thêm: nêu tên vấn đề chưa xét cần hay không cần chụp; chạy `python3 tools/do_phu_hinh_anh_theo_benh.py` và chép dòng đầu cùng tên bệnh còn thiếu; đo trước và sau khi làm | «## Chẩn đoán hình ảnh» |
| kiem-rut-bai-kho-thang | tái kiểm bài nguồn của mọi ảnh thật; nguồn bị rút thì nêu bảng và tên ảnh | «bài nguồn của ảnh» |

Bốn điều phải đủ để một bảng hình ảnh được gọi là đã đồng bộ:
1. Tên mở đầu bằng «Chẩn đoán hình ảnh — …», khai ở `sync/hinh-anh-theo-van-de.json` khoá `bang`; Obsidian, EndNote và mặt tiền dùng cùng tên đó.
2. Obsidian: có trang «00 Chẩn đoán hình ảnh», trang vấn đề, thẻ khám, trang lý do khám và trang chuyên khoa đều dẫn tới hình ảnh của vấn đề.
3. EndNote: nhóm mang đúng tên, nằm trong một bộ chuyên khoa, bài mang thẻ «Chẩn đoán hình ảnh».
4. Mỗi vấn đề hoặc nối tới ảnh thật (khoá `noi`), hoặc ghi vì sao không cần (khoá `khong_can`).

Lượt lịch chỉ đo và nêu tên chỗ thiếu; thêm ảnh, nối vấn đề, đổi tên nhóm EndNote là việc của phiên có người.

## 2. Chủ việc: mỗi việc một chủ, một lệnh

Mọi lệnh mà từ hai tác vụ trở lên cùng được gõ phải có dòng ở đây. «Cũng gõ» là tác vụ được gõ cùng lệnh đó, viết y hệt.

| Việc | Lệnh | Chủ | Cũng gõ |
|---|---|---|---|
| Kiểm an toàn đồng bộ | `python3 tools/sync_safety_check.py` | mọi tác vụ | goi-duyet-tuan-ebm, cap-nhat-thang-ebm, kiem-rut-bai-kho-thang |
| Tiền kiểm quyền tuần và tháng | `python3 tools/quyen_lich_nen.py --tac-vu cap-nhat-thang-ebm,goi-duyet-tuan-ebm` | goi-duyet-tuan-ebm | cap-nhat-thang-ebm |
| Thu thập an toàn thuốc | `bash medical-ebm-automation/scripts/weekly_safety.sh` | goi-duyet-tuan-ebm | cap-nhat-thang-ebm |
| Quét cả danh sách giám sát | `python3 EBM-Dashboards/tools/surveillance_scan.py --json-report state/tuan.json` | goi-duyet-tuan-ebm | cap-nhat-thang-ebm |
| Bảng việc còn lại toàn hệ | `python3 tools/tu_de_xuat_viec.py` | goi-duyet-tuan-ebm | cap-nhat-thang-ebm |
| Đặt cạnh chứng cứ mới hơn | `python3 tools/dat_canh_chung_cu_moi.py --top 100` | cap-nhat-thang-ebm | goi-duyet-tuan-ebm |
| Làm mới Obsidian | `python3 tools/xuat_obsidian.py --phong-nen` | cap-nhat-thang-ebm | goi-duyet-tuan-ebm |
| Sức khoẻ EndNote | `python3 tools/endnote_suc_khoe.py` | cap-nhat-thang-ebm | goi-duyet-tuan-ebm |
| Đối chiếu ba nơi và sổ từng vấn đề | `python3 tools/doi_chieu_ba_noi.py --ghi` | cap-nhat-thang-ebm | goi-duyet-tuan-ebm |
| Kiểm rút bài của thẻ sắp trình | `~/.ebm-venv/bin/python medical-ebm-automation/tools/check_citation_retraction.py *` | goi-duyet-tuan-ebm | |
| Xuất lại bản đọc và Word | `python3 tools/xuat_goi_cap_nhat.py EBM-Dashboards/*.html --online --khong-endnote` | goi-duyet-tuan-ebm | |
| Phiếu theo thư mục EndNote, quét bù | `python3 tools/cap_nhat_thang_thu_muc_endnote.py --quet --toi-da * --hoan-thien --ghi` | cap-nhat-thang-ebm | |
| Tìm ứng viên cho khoảng trống | `python3 tools/tim_chung_cu_khoang_trong.py --phong-ngay --top 1000` | cap-nhat-thang-ebm | |
| Hàng chờ bản nối tiếp | `python3 tools/hang_cho_ban_noi_tiep.py --ghi` | cap-nhat-thang-ebm | |
| Đề xuất giám sát cho khoảng trống | `python3 tools/de_xuat_watchlist_khoang_trong.py --ghi` | cap-nhat-thang-ebm | |
| Tái kiểm rút bài cả kho | `python3 tools/chu_trinh_chung_cu.py --vong 3 --ghi-log state/kiem-rut-bai-kho.log` | kiem-rut-bai-kho-thang | |
| Rút bài toàn thư viện EndNote | `~/.ebm-venv/bin/python tools/kiem_rut_bai_endnote.py` | kiem-rut-bai-kho-thang | |

## 3. Một chứng cứ được tính là đã cập nhật khi đủ cả mười điều

1. Có PMID hoặc DOI phân giải được, tiêu đề khớp bài. Không có định danh thì dừng ở hàng ứng viên.
2. Trạng thái rút bài đã TRA bằng công cụ và còn hạn 30 ngày. Không tra được thì ghi «chưa kiểm», không ghi «chưa bị rút».
3. Mức chứng cứ giữ như nguồn công bố; không ai tự nâng `gradeLevel`.
4. Con số chép đúng như nguồn báo cáo, không quy đổi HR, RR, OR. Câu số liệu của mục «Áp dụng» đã đối chiếu với bài gốc và nằm trong sổ
   `EBM-Dashboards/so-con-so-khuyen-cao.json` (bác sĩ 25/12/2026); nguồn không có con số thì nêu cơ sở áp dụng, không để trống, không ước đoán.
5. Mục «Áp dụng» có bằng chứng đã đọc toàn văn; chỉ đọc tóm tắt thì tối đa «Cân nhắc».
6. Dashboard qua cổng `verify_dashboard.py` và phép kiểm bảng đọc phải hiểu (BH196), trên đúng bản đang dùng.
7. Bộ năm xuất từ đúng bản đó bằng `tools/xuat_goi_cap_nhat.py`.
8. Ba nơi cùng nói một điều: vault dựng từ đúng bản đó, nguồn có bản ghi trong EndNote, chủ đề có giám sát.
9. Nguồn «Áp dụng» có PDF toàn văn trong EndNote; nguồn «Áp dụng» tin cậy cao có thêm bản tiếng Việt chi tiết đã qua kiểm chéo (bác sĩ 24/12/2026).
10. Chứng cứ nói về một dấu hiệu hình ảnh thì có ảnh thật đi kèm (bác sĩ 25/12/2026): bài nguồn cho dùng lại, ảnh đã mở xem và khớp chú thích
    gốc, đủ mười một ô về dấu hiệu, phân loại và bối cảnh người bệnh. Cổng `verify_dashboard.py` chặn khi thiếu.

Lượt lịch chỉ làm được phần đo và phần CANDIDATE của danh sách này. Bác sĩ duyệt rồi thì phiên có người đi trọn mười điều.

## 4. Số dùng chung

| Số | Giá trị | Nơi giữ số thật |
|---|---|---|
| Cửa sổ «đã quét» (ngày) | 35 | `tools/cap_nhat_thang_thu_muc_endnote.py` · `CUA_SO_UNG_VIEN_NGAY` |
| Trần quét bù mỗi lượt tháng (chủ đề) | 8 | `tools/cap_nhat_thang_thu_muc_endnote.py` · `TRAN_QUET` |
| Hạn ảnh chụp ba nơi (giờ) | 24 | `tools/so_do_phu_van_de.py` · `HAN_ANH_CHUP_GIO` |
| Trần thẻ mỗi gói | 7 | SKILL tuần, bước 3 |
| Hạn phiếu rà định kỳ (ngày) | 6 | `tools/cap_nhat_thang_thu_muc_endnote.py` · `HAN_PHIEU_NGAY` |

## 5. Cách nói trong mọi báo cáo

- «Không đo được» giữ dấu ⚪, không đọc thành đủ, không đọc thành thiếu.
- «0 ứng viên» không phải «không có chứng cứ mới».
- Mỗi khoảng lệch một dòng: số, ai làm, lệnh. Nhóm bằng 0 vẫn ghi 0.
- Vấn đề còn thiếu được nêu tên hoặc trỏ tới sổ độ phủ, không gộp thành «còn vài việc».

## 6. Ranh giới chung của lượt lịch

Không ghi EndNote. Không dựng hay sửa dashboard. Không đổi `decision`, `gradeLevel`. Không sửa `EBM-Dashboards/watchlist.json`. Không tự mở agent,
Workflow hay làn Chrome. Không tự duyệt thẻ. Không PII. Cần bác sĩ kiểm chứng.
