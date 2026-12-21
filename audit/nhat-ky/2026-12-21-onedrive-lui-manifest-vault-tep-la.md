# 21/12/2026 — OneDrive lùi manifest của vault ⇒ «Bản đồ kết nối chứng cứ» kẹt thành tệp lạ, đứng ở dữ liệu 20/12

**Bổ sung cho** `2026-12-21-onedrive-tep-tai-che-so-do-lap-luan.md` (PR #846). PR đó chặn tạo lại tệp hệ VẮNG. Nhưng nó chỉ nhận
ra tệp vắng khi khoá của tệp còn trong `.ebm-manifest.json`, mà chính manifest này nằm trong OneDrive và có thể bị lùi bản.

Bác sĩ 21/12/2026, nguyên văn: «đừng để lỗi đồng bộ Onedrive» · «Kiểm tra lại kết nối Obsidian với hệ thống đã được hoàn thiện
sau đồng bộ chưa».

## Đo (chỉ đọc, 21/12/2026 13:00–13:35)

- `xuat_obsidian.py --kiem` trả 🟡 mã 1, mọi lượt đều báo «bản đồ kết nối chứng cứ chưa có (01 Chỉ mục/Bản đồ kết nối chứng
  cứ.md)». Thật ra tệp vẫn có trên đĩa.
- Ba tệp hệ có trên đĩa nhưng manifest hiện hành KHÔNG có khoá. Bộ ghi coi chúng là «tệp lạ trùng tên» và không bao giờ ghi đè:
  - `01 Chỉ mục/Bản đồ kết nối chứng cứ.md`
  - `01 Chỉ mục/Bản đồ kết nối chứng cứ.canvas`
  - `03 Chủ đề/Uptodate_20261220.md`
  - Cả ba sinh lúc 20/12 09:38, frontmatter `ebm_sinh_tu_dong: true`, `du_lieu_den: 2026-12-20`.
- Băm của cả ba trùng TỪNG BYTE với băm ở manifest sao lưu `~/EBM-sao-luu-20261220/…/.ebm-manifest.json` (20/12 09:40:39):
  `dd0423f84d916d68` · `e409d5e1e43b3c38` · `4484d46c651d6c0d`. Vậy đây chắc chắn là tệp chính hệ đã ghi.
- **Chuỗi nguyên nhân:**
  - Hàng tải lên OneDrive đứng từ 06:15 ngày 20/12.
  - Một phiên khác reset OneDrive lúc 09:45. Manifest trong vault lùi về bản trên máy chủ (trước 06:15).
  - Lúc 17:01, `khoi-phuc.log` chép trả 222 tệp nội dung từ bản sao lưu. Manifest KHÔNG nằm trong số đó.
  - Kết quả: tệp nào có nội dung trùng lượt sinh sau thì được nhận lại (nhánh «giữ»). Tệp nào nội dung đã khác (dữ liệu đổi từ
    20/12) thì kẹt vĩnh viễn ở nhánh «lạ».
- **Vì sao không giác quan nào thấy:**
  - Lượt nền in cảnh báo «tệp LẠ» vào `DEVNULL`.
  - `tao_luc` của manifest vẫn được làm mới, nên tín hiệu «bản sao cũ ≥ 48 giờ» không bao giờ bật.
  - Nhịp nền 30 phút chạy lại bộ sinh, mỗi lượt vài phút CPU, mà không ghi được gì.
- **Cùng cơ chế, nguy cơ nặng hơn:** tệp hệ VẮNG mà manifest đã lùi mất khoá sẽ bị coi là MỚI và tạo lại cùng tên. Đó đúng là
  điều kiện `HandleRecycledFile` ⇒ `FoundSameNamesUnderFolder` ⇒ OneDrive tự ngắt. PR #846 chỉ chặn khi khoá còn trong manifest.
- **Một đường chưa canh:** bộ sinh xoá tệp mồ côi (vd dashboard rời kho) rồi trong 30 ngày lại cần đúng đường dẫn đó. Thùng rác
  OneDrive cá nhân còn giữ bản cũ suốt 30 ngày, nên đây vẫn là điều kiện «tái chế». Chưa đo được lần nào xảy ra thật; chặn theo
  nguyên tắc phòng ngừa.
- Phép đo phụ:
  - Ma trận KN 24/24 ✅, `nguyen_tac_ket_noi.py kiem --chay` 409 passed, `doi_chieu_ba_noi.py --kiem` mã 0.
  - OneDrive: 4624/4624 tệp vault `fileStatus 2` (đã đồng bộ), 0 thay đổi treo.
  - Cả hai chốt KN đều không bắt được kẹt này.
  - Thư mục `~/Library/Logs/OneDrive/Personal` biến mất lúc 12:33 khi OneDrive vẫn chạy. Chưa rõ do đâu; nhật ký `.odl` không còn
    đọc được.

## Sửa (tại nguồn: `tools/xuat_obsidian.py`)

- **Bản ghi BÓNG ngoài OneDrive.** Chỉ áp cho vault nằm trong cây đồng bộ (`vault_dung_chung`).
  - Sau mỗi lượt ghi, chép `tao_luc` · `tep` · `da_xoa` ra `~/.ebm-obsidian-bong/<băm đường dẫn vault>.json`.
  - Khi đọc: bóng MỚI HƠN manifest trong vault (tức vault đã bị lùi) ⇒ gộp. Băm của bóng thắng; băm cũ giữ ở `_bang_khac`.
  - Vault chưa có manifest, bóng cũ hơn/bằng (máy khác ghi sau), hay giờ hỏng ⇒ không gộp.
  - Dưới pytest mà không có `EBM_OBSIDIAN_BONG` ⇒ không bao giờ ghi vào thư mục nhà thật.
- **Tệp khớp bất kỳ băm nào của hệ là tệp hệ chưa sửa.** Không lưu `.bak` vô ích sau khi manifest bị lùi.
- **`da_xoa` (ngày + băm).** Tệp mồ côi mà lượt ghi thật đã xoá, nếu trong 30 ngày bộ sinh cần lại ⇒ CHƯA tạo lại (`⏳ chờ thùng
  rác`). Quá hạn ⇒ tạo như tệp mới; `--tao-lai-tep-vang` ⇒ tạo ngay. OneDrive khôi phục đúng bản đã xoá (khớp băm) ⇒ nhận là tệp
  hệ, ghi đè tại chỗ.
- **`--nhan-tu-manifest <tệp>`.** Nhận lại tệp lạ khớp ĐÚNG băm bản ghi của hệ trong một manifest khác (bản sao lưu).
  - Chỉ thêm khoá cho tệp đang có trên đĩa. Bản sao lưu cũ không biến thành danh sách «vắng».
  - Ghi chú của bác sĩ không bao giờ khớp băm tệp hệ.
- **Lộ kẹt ra:**
  - Manifest ghi `la` (tệp lạ). Giác quan `tu_de_xuat_viec.giac_quan_obsidian` xếp 🛎.
  - `--kiem` không tính tệp lạ đã ghi nhận là «cũ», nên hết chạy nền vô ích.
  - Lý do «… chưa có» nói rõ khi tệp CÓ trên đĩa.

## Chốt

- `tools/test_obsidian_manifest_bong_20261221.py` (35 test), cộng 2 test ở `tools/test_obsidian_giac_quan_hom_viec_20261201.py`.
  Test `test_obsidian_dong_chay_20261205.py::test_main_ghi_van_tay_da_cu_va_chay_lai_khong_doi` đổi kỳ vọng: tệp còn trên đĩa ⇒ lý
  do phải nói «tệp LẠ».
- Đột biến 29/29 bị bắt, trên `xuat_obsidian.py` và `tu_de_xuat_viec.py`. Chạy `python -B`, `PYTHONPYCACHEPREFIX` ngoài OneDrive.
- 1207 test Obsidian · kết nối · hòm việc xanh.

## Phát hiện thêm: lớp Nghiên cứu sinh rồi xoá ghi chú của đề tài TẠM (đo 13:27–13:49)

- So hai bản chép cơ sở dữ liệu đồng bộ của OneDrive (13:27: 4624 tệp vault · 13:49: 4599, đều `fileStatus 2`): lượt nền 13:37
  đã XOÁ 25 ghi chú `02 Nghiên cứu/PYTEST-*.md` (19) và `TEST-*.md` (6), vd `PYTEST-BLOCK-_with_effect_size_passes`,
  `PYTEST-G2-ARTIFACT-GUARD`, `TEST-VONG15-NI-CLI`, `TEST-VONG16-G3-CHECKPOINT-FIELDS`.
- **Nguyên nhân:** bộ test repo y khoa (và canary `CANARY-WIRING-*`, `ZZCANARY-*`) tạo đề tài TẠM trong `exports/` thật rồi tự dọn.
  Thư mục tạm có `study_meta.json` nhưng không mang `study_kind`, nên `obsidian_nghien_cuu.liet_ke_de_tai` coi là đề tài thật.
  Lượt nền rơi đúng lúc test chạy ⇒ sinh ghi chú; lượt sau ⇒ xoá; lần test kế ⇒ tạo LẠI đúng tên đó. Đây là đúng điều kiện
  `HandleRecycledFile` ⇒ OneDrive tự ngắt. `da_xoa` của bản vá trên không biết 25 lần xoá này vì chúng xảy ra trước nó.
- **Sửa tại nguồn:** `obsidian_nghien_cuu.la_de_tai_thu` bỏ mọi thư mục mang tiền tố `PYTEST-` · `TEST-` · `CANARY-` ·
  `ZZCANARY-` (không phân biệt hoa thường; chỉ ở ĐẦU tên, nên `hai-long-test-…` vẫn là đề tài thật). `doi_chieu_ba_noi` dùng cùng
  hàm liệt kê nên ảnh chụp ba nơi cũng hết dao động theo test. 25 tên đã xoá không bao giờ được sinh lại.
- **Chốt:** 2 test ở `tools/test_obsidian_nghien_cuu_20261202.py` (thư mục tạm đủ `study_meta` + sổ cái vẫn bị bỏ; xuất hiện giữa
  hai lượt KHÔNG làm `da_cu` báo cũ; `thu_thap` không đo nó). Đột biến 8/8 bị bắt.
- Ngoài phạm vi vault, chưa sửa: hòm việc vẫn đọc «PYTEST-BLOCK-…: 4 mục chưa đo được» từ một nguồn khác của repo y khoa — đó là
  dòng chữ, không tạo/xoá tệp trong OneDrive.

## Bài học

1. **Manifest nằm TRONG cây đồng bộ thì không phải nguồn sự thật bền.** Đám mây có thể lùi nó về bản cũ (reset, xung đột). Luật an
   toàn dựa trên «khoá có trong manifest» cần một bản ghi nằm ngoài cây đó.
2. **Chép trả từ bản sao lưu phải gồm cả manifest**, hoặc chạy `--nhan-tu-manifest <manifest của bản sao lưu>` ngay sau khi chép.
3. **Cảnh báo in ở lượt nền là cảnh báo không ai đọc.** Mỗi trạng thái kẹt phải để lại dấu trong tệp mà giác quan đọc được.
4. **«Đã kiểm 24/24» của ma trận KN không nói bản sao đang tươi.** Phải đo `--kiem` VÀ đọc lý do của nó.
5. **Thư mục tạm của bộ test trong cây dữ liệu thật là «đề tài» với mọi bộ đọc không biết nó là tạm.** Lớp sinh tệp trong
   OneDrive phải lọc theo tiền tố tạm, không chỉ theo cờ `study_kind`.
