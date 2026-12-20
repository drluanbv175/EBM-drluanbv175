# 20/12/2026 — OneDrive tự ngắt ổ mỗi lần khởi động vì thư mục sơ đồ lập luận (đính chính chẩn đoán của PR #837)

**Đính chính cho** `2026-12-20-onedrive-ket-ten-so-do-lap-luan.md` (PR #837). Tệp đó kết luận rằng lỗi do tên trùng với bản dựng tay
cũ, và sửa bằng đuôi « — lập luận». Đổi đuôi KHÔNG gỡ được lỗi. Bác sĩ báo lại «Lỗi chưa được khắc phục», «đã bấm OK rất nhiều
lần», và chỉ hướng: «Do việc lập bản đồ kết nối chứng cứ với các file đặt tên làm đồng bộ bị lỗi,chỉnh sửa lại vấn đề đó và đồng
bộ lại sẽ được».

## Đo (chỉ đọc; bản chép CSDL và nhật ký OneDrive)

- **Ứng dụng OneDrive bật–tắt liên tục** từ 06:17. `~/Library/Logs/OneDrive/Personal/OneDrive-*.log` ghi 29 cặp «started up» →
  «OneDrive shutting down», mỗi lượt sống 40 giây – 3 phút. Đây không phải sập: đó là `applicationWillTerminate`. Vì thế hàng tải
  lên đứng ở `max(lastChange)` = 06:15:43.
- **Nguyên nhân tắt** nằm trong `SyncEngine-*.odl`, giải nén `.odlgz` bằng zlib từ byte 256. Chuỗi luôn là
  `DriveChangeFolders::AddDriveChange … FileAddition #… FileAddition #…` → `disconnectDrive` → `UnexpectedFailure` →
  `SyncError::Error::FoundSameNamesUnderFolder` → tắt app. Nghĩa là có hai lần «thêm tệp» cho cùng MỘT đường dẫn.
- **Đường dẫn bị che** đã giải mã bằng khoá cục bộ `~/Library/Logs/OneDrive/Personal/general.keystore` (AES-CBC, IV 0, UTF-16LE).
  Ở cả bốn lượt đọc được, lỗi đều nằm trong `Obsidian Vault/01 Chỉ mục/Lập luận theo vấn đề/`:
  - trước PR #837: «Tiên lượng người loãng xương hoặc đã gãy xương do yếu xương theo dõi ngoại trú.canvas»;
  - sau PR #837: cùng tên đó, mang đuôi « — lập luận.canvas»;
  - lượt kế tiếp: «Thuốc điều trị ĐTĐ típ 2 & béo phì — lập luận.canvas».
- Trên đĩa, thư mục không có cặp tên nào trùng, kể cả khi bỏ hoa/thường và chuẩn hoá NFC. Trong `dbfs.db` và
  `SyncEngineDatabase.db` cũng không. Chỗ trùng chỉ tồn tại trong hàng chờ nội bộ của OneDrive. `dbfs.db` còn 184 mục của bản dựng
  tay đã chuyển vào Thùng rác treo `pending=1`.
- **Kết luận:** lỗi bám THƯ MỤC «Lập luận theo vấn đề», không bám đuôi tên. Cơ chế bên trong OneDrive vẫn không đọc được; đây là
  suy luận từ nhật ký và hai CSDL.
- **Thử tạm dời thư mục ra ngoài OneDrive** (08:19) thì bị lượt tự làm mới nền (`xuat_obsidian.py --trong-nen`, PPID 1) sinh lại
  lúc 08:23. Hàng chờ đứng yên suốt 10 lượt mở lại, mà lượt nào cũng bật hộp thoại cho bác sĩ.

## Sửa (tại nguồn: bộ sinh, không vá tay vault)

- `tools/obsidian_ket_noi.py`: sơ đồ lập luận chuyển sang không gian tên MỚI, chưa từng dùng: `01 Chỉ mục/Sơ đồ lập luận/<tên vấn
  đề> · sơ đồ.canvas`.
  - Mã nút canvas suy từ đường dẫn (`_id(khoa, …)`), nên nội dung tệp cũng khác mọi bản cũ.
  - Đuôi không có ngoặc: «(» «)» gãy liên kết Markdown và bị chốt nhãn Mermaid cấm.
- `tools/xuat_obsidian.py`: thêm `don_thu_muc_rong`.
  - Sau khi xoá tệp mồ côi, `rmdir` thư mục cha của chính các tệp đó khi đã rỗng hẳn, đi ngược lên nhưng không quá gốc vault.
  - `os.rmdir` tự từ chối thư mục còn tệp, nên không bao giờ xoá nội dung.
  - Trước đây bộ sinh để lại thư mục rỗng, tức thư mục hỏng «Lập luận theo vấn đề» sẽ còn nằm lại trong OneDrive.
- Bản sao 176 sơ đồ cũ: `~/.ebm-worktrees/_lap-luan-tam-20261220` (ngoài OneDrive; sinh lại được).

## Chốt

- `test_ten_so_do_khac_ten_van_de_va_trong_tran_byte` khoá không gian tên đã bỏ: không «Lập luận theo vấn đề», không « — lập luận»,
  không ngoặc.
- `test_xoa_mo_coi_don_thu_muc_rong_nhung_giu_thu_muc_con_tep`, `test_don_thu_muc_rong_khong_bao_gio_xoa_goc_vault`.
- Đột biến 6/6 bị bắt:
  - đuôi cũ; thư mục cũ; đuôi có ngoặc;
  - bỏ `rmdir`; bỏ chặn gốc vault; không ghi tệp đã xoá.
- Đột biến thứ 7 (bỏ `if ap_dung`) tương đương mã gốc, nên điều kiện thừa đã được bỏ.
- Bộ test Obsidian 913 passed; `verify_claude_code_repo_alignment.py` 0 FAIL.

## Bài học

1. **Hộp thoại «A File Can't Be Synced» trên Mac** có thể là triệu chứng của vòng `FoundSameNamesUnderFolder` → `disconnectDrive` →
   tắt app. Đếm «started up / shutting down» trong `OneDrive-*.log` trước khi kết luận «OneDrive đang tải chậm».
2. **Tên tệp trong `SyncEngine-*.odl` đọc được** bằng `general.keystore` cục bộ. Đo ĐÚNG đường dẫn bị lỗi trước khi đổi tên. PR #837
   đổi tên theo suy đoán, và suy đoán sai.
3. **Gỡ kẹt bằng cách dời/xoá tay trong vault** sẽ bị lượt tự làm mới nền đảo ngược. Phải sửa ở bộ sinh (gộp vào master) rồi mới
   ghi vault.
4. **Không dựng bản tay** cùng tên, cùng nội dung với sản phẩm của bộ sinh trong cùng cây OneDrive. Bản dựng tay 20/12 là điểm khởi
   đầu của chuỗi lỗi.
