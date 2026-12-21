# 21/12/2026 — OneDrive tự ngắt vì bộ sinh vault TẠO LẠI sơ đồ lập luận bác sĩ vừa dời ra ngoài (đính chính chẩn đoán 20/12)

**Đính chính cho** `2026-12-20-onedrive-ngat-o-trung-ten-thu-muc-so-do.md`. Tệp đó kết luận lỗi «bám THƯ MỤC "Lập luận theo vấn
đề"» và sửa bằng không gian tên mới «Sơ đồ lập luận». Kết luận đó sai: sáng 21/12 lỗi tái phát y hệt trong thư mục mới.

Bác sĩ, nguyên văn: «Hệ thống cập nhật chứng cứ cho thực hành lâm sàng với Obsidian bị lỗi phần lập bẩn đồ chỉ dẫn khiến Onedrive
lỗõi đồng bộ nên phải đưa ra ngoài.Hãy kiểm tra và chỉnh sửa lại» — rồi chỉ rõ «sơ đồ lập luận».

## Đo (chỉ đọc; nhật ký OneDrive giải mã bằng `general.keystore` cục bộ, bản chép `SyncEngineDatabase.db`)

- **Chiều tối 20/12:** bác sĩ chép 176 sơ đồ sang iCloud Drive (`Sơ đồ lập luận`, mtime tệp 20/12 09:38) và bỏ khỏi vault.
- **07:39 ngày 21/12:** nhịp nền `canh_dia_onedrive.nhip_ket_noi` phóng lượt làm mới vault (`state/canh-dia-onedrive.json`). Bộ sinh
  thấy 176 tệp có trong manifest mà vắng trên đĩa ⇒ coi là «mới», TẠO LẠI đúng đường dẫn vừa xoá. Cả 176 tệp hiện có cùng thời điểm
  tạo 07:53:09 (tức bị tạo lại ít nhất thêm một lần trong lúc OneDrive bật–tắt), khớp băm manifest và trùng từng byte bản iCloud.
- 07:47–07:57, OneDrive khởi động 5 lần, 4 lần tự tắt. Chuỗi mỗi lần: `DriveChangeGenerator::HandleRecycledFile` →
  `AddDriveChange … FileAddition … FileAddition` (cùng một tệp) → `disconnectDrive` → `SyncError::Error::FoundSameNamesUnderFolder`.
  - Tệp gây lỗi giải mã được: «Tiên lượng người loãng xương hoặc đã gãy xương do yếu xương theo dõi ngoại trú · sơ đồ.canvas» (ba lần),
    «Thừa cân — béo phì và bệnh đồng mắc ở người lớn ngoại trú · sơ đồ.canvas».
  - Đây CHÍNH là tệp đã gây lỗi ngày 20/12 ở thư mục cũ ⇒ lỗi không bám thư mục.
- `HandleRecycledFile` trong nhật ký hôm nay: 1.169/1.188 lượt nằm ở `01 Chỉ mục/Sơ đồ lập luận`. OneDrive coi tệp tạo lại là tệp
  «tái chế» (vừa bị xoá, còn trong Thùng rác), khôi phục bản cũ VÀ thêm bản mới ⇒ hai mục cùng tên.
- Không liên quan tệp tạm `.<tên>.tmp` của `ghi_nguyen_tu`: nhật ký không ghi nhận tệp tạm nào của vault.
- **Từ 07:57:** OneDrive chạy liền hơn 4 giờ, không lỗi; CSDL có đúng 176 tệp trong `Sơ đồ lập luận`, cùng trạng thái đã đồng bộ,
  không cặp trùng tên. Thư mục hiện nằm lại trong vault và vẫn còn bản bác sĩ ở iCloud (trùng từng byte).

## Kết luận

Điều kiện gây lỗi là **xoá rồi tạo lại đúng đường dẫn** trong cây OneDrive khi bản đã xoá còn trong Thùng rác. Nó xảy ra cả ba lần:
- bản dựng tay chuyển vào Thùng rác rồi bộ sinh ghi cùng tên;
- đổi tên thư mục/đuôi (bộ sinh xoá hàng loạt rồi tạo hàng loạt);
- bác sĩ dời thư mục ra ngoài rồi lượt nền tạo lại.

Tên thư mục và đuôi tệp không phải nguyên nhân.

## Sửa (tại nguồn)

- `tools/xuat_obsidian.py::ghi_ban_sao`: tệp có trong manifest mà VẮNG trên đĩa ⇒ KHÔNG tạo lại.
  - Giữ băm cũ trong manifest, nên hệ vẫn nhận tệp khi bác sĩ đặt lại.
  - Manifest ghi danh sách `vang`, không kèm dấu thời gian, nên chạy lại không đổi tệp nào (KN-11).
  - Báo cáo in «vắng N (không tạo lại)» và dòng ⏸ gom theo thư mục.
- Cờ `--tao-lai-tep-vang`: chỉ tạo lại khi bác sĩ yêu cầu, kèm cảnh báo OneDrive.
- Tệp chưa từng sinh (vấn đề mới, vault mới) vẫn được tạo như cũ.
- `doi_ten_thu_muc`: khoá manifest tên cũ mà tệp VẪN nằm sau tên cũ (liên kết tượng trưng) và tên mới chưa có ⇒ bỏ khoá để
  ghi mới ở tên mới (đường dẫn chưa từng có trong OneDrive). Tệp không còn ở đâu cả ⇒ giữ khoá ⇒ là «vắng».
- `tools/obsidian_ket_noi.py`: thêm khối đính chính cạnh chú thích sai. Không đổi tên thư mục hay đuôi lần nữa: đổi tên chính là
  xoá + tạo hàng loạt.

## Chốt

- `tools/test_obsidian_tep_vang_20261221.py`, 10 test (đơn vị `ghi_ban_sao`, `doi_ten_thu_muc` + trọn lượt `chay` + cờ dòng
  lệnh); test cũ `test_lien_ket_tuong_trung_ten_cu_khong_bi_dung` giữ ca liên kết tượng trưng.
- Đột biến 13/13 bị bắt:
  - bỏ luật vắng; bỏ giữ băm; bỏ `continue`; bỏ điều kiện cờ;
  - điểm gọi không truyền cờ; manifest không ghi `vang`;
  - bỏ đếm tạo lại; bỏ dòng báo; bỏ số tóm tắt; không ghi danh sách vắng;
  - đổi khoá tên cũ: luôn giữ; bỏ vế «tên mới đã có»; bỏ vế «tên cũ không còn».
- Giới hạn đã biết: một khung nhìn Bases vắng mà khuôn của nó đổi ⇒ `da_cu` báo «cũ» mỗi nhịp, lượt nền chạy mà không ghi gì
  (vô hại). Hết khi bác sĩ đặt lại tệp hoặc chạy `--tao-lai-tep-vang`.

## Bài học

1. Trước khi đổi tên để «né» một lỗi OneDrive, đo xem tệp lỗi có đi qua `HandleRecycledFile` không. Có ⇒ nguyên nhân là xoá–tạo
   lại, và đổi tên chỉ lặp lại điều kiện gây lỗi.
2. Bộ sinh tự làm mới nền không được «tự chữa» tệp mà người dùng đã dời đi. Vắng ≠ hỏng.
