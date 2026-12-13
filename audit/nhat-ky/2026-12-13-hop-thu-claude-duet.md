# 13/12/2026 — Hòm thư Claude Duet (I2+I3): một lượt nhận = một giao dịch, trang «05 Claude Duet/» trong vault

**Yêu cầu:** việc «Kiểm Obsidian và EndNote» (12/12/2026), mục 3 — `tools/nhan_hop_thu_duet.py`, schema `ebm.hop_thu_duet/1`,
thư mục sinh `05 Claude Duet/`, hòm thư `Claude AI/EBM-HopThu-Duet/vao/`, cờ `EBM_HOP_THU_DUET`; gói thiếu chủ đề hoặc mã khoảng
trống/vấn đề ⇒ từ chối; một lượt = một giao dịch (lô → EndNote khoá, chạy khô → đối chiếu ba nơi → sinh lại vault một lần); test
schema, PII, PMID giả, trùng, idempotent. Giới hạn của bác sĩ: nhánh riêng, PR NHÁP, cờ mới TẮT mặc định, không ghi vault hay
EndNote trong việc này, luôn chạy khô trước, không PII trong log.

## Vấn đề
- Trước đây KHÔNG có kênh vào cho trích dẫn gửi từ phiên Claude khác (Claude Duet): trích dẫn chỉ vào hệ qua dashboard đã qua cổng.
  Một kênh vào không có cổng sẽ là cửa hậu cho PMID bịa, PII và bản ghi trùng; một kênh ghi ba nơi (sổ · EndNote · vault) không có
  giao dịch sẽ để ba nơi lệch nhau khi một bước hỏng giữa chừng.

## Cách làm
- `tools/nhan_hop_thu_duet.py` (cờ TẮT mặc định; biến môi trường thắng, vắng ⇒ khoá `hop_thu_duet` của `~/.ebm-obsidian-vault.json`;
  cờ sai giá trị ⇒ 🔴 mã 2, không đoán). Chạy khô mặc định, `--ap-dung` mới ghi. Hòm thư CHỈ ĐỌC (không xoá/dời tệp nào).
- Cổng từng gói (hàm thuần): schema ĐÓNG (trường lạ ⇒ từ chối), khuôn mã gói `DUET-YYYYMMDD-…`, PMID/DOI theo khuôn, ≤ 50 trích dẫn,
  trần độ dài; thiếu chủ đề hoặc thiếu CẢ mã khoảng trống lẫn mã vấn đề ⇒ từ chối; chủ đề/mã không có trong vault/sổ, hoặc thuộc
  chủ đề khác ⇒ từ chối; KHÔNG đo được danh mục (vault chưa có manifest, chưa có sổ khoảng trống hợp nhất I0) ⇒ CHỜ, không từ chối oan.
  Mã vấn đề = tên hồ sơ «00 Vấn đề lâm sàng/<tên>», gắn chủ đề qua trường `chu_de` của chính trang đó.
- PII: mọi chữ tự do qua `obsidian_quet_pii.quet`; nghi PII ⇒ từ chối, lý do CHỈ nêu loại, không chép giá trị; không nạp được bộ
  quét ⇒ CHỜ. Tên tệp trong hòm thư chỉ hiện dưới dạng băm 8 hex.
- Xác minh định danh (PubMed esummary · Crossref, thử lại 429/5xx, `misuse.ncbi` ⇒ không thử lại): giả ⇒ từ chối; PMID–DOI lệch bản
  ghi PubMed ⇒ từ chối; không tra được ⇒ CHỜ. Trùng: cùng mã cùng nội dung trong lượt ⇒ bỏ qua; cùng mã khác nội dung ⇒ từ chối;
  đã nhận cùng băm ⇒ không nhận lại; trùng nội dung khác mã ⇒ từ chối.
- Giao dịch: khoá lượt (ngoài OneDrive) → khoá ghi EndNote (tiến trình khác giữ khoá / giao dịch treo ⇒ HUỶ cả lượt, mã 2, không
  ghi gì) → kế hoạch EndNote CHẠY KHÔ (đọc `sdb.eni` chỉ-đọc qua `doi_chieu_ba_noi.doc_endnote`: có · chỉ trong thùng rác · sẽ nhập ·
  không đo được) → đối chiếu ba nơi (gói ↔ EndNote ↔ hồ sơ «04 Bằng chứng») → sổ mới ghi vào tệp TẠM → `xuat_obsidian.py` sinh lại
  vault MỘT lần đọc đúng sổ tạm (`EBM_HOP_THU_DUET_SO`) → chỉ khi vault trả 0 mới `os.replace` vào `state/hop-thu-duet.json`; vault
  lỗi ⇒ mã 3, sổ không đổi. Sổ hỏng ⇒ mã 2, không ghi đè. Sổ không có giờ chạy ⇒ chạy lại cùng đầu vào cho cùng sổ (KN-11).
- `xuat_obsidian.py`: khi cờ bật, trang «05 Claude Duet/Hòm thư Claude Duet» + một trang mỗi gói đã nhận được thêm vào `ban_moi`
  SAU `dung_ban_sao`, TRƯỚC biên quét PII; manifest giữ `hop_thu_duet.van_tay` (= vân tay sổ) để `da_cu` biết khi nào sinh lại;
  tắt cờ ⇒ cả thư mục sinh bị gỡ như mọi tệp sinh mồ côi. Trang ghi «ứng viên — chưa qua cổng», «Rút bài: CHƯA KIỂM», «Cần bác sĩ
  kiểm chứng»; không bao giờ «chưa bị rút».

## Hai lỗi bắt được khi chạy khô trên dữ liệu thật (đã sửa trước khi mở PR)
- **Cầu định danh EndNote.** Cảm biến `endnote_suc_khoe.tra_dinh_danh` nhận PMID/DOI TRẦN; bản đầu đưa thẳng khoá `pmid:…` xuống ⇒
  không bao giờ khớp ⇒ PMID 10023943 (vault ghi `dong_bo_endnote: dong_bo`) bị báo «thiếu EndNote». Test cũ KHÔNG bắt được vì cảm
  biến giả trả khoá theo đúng cái sai của công cụ (fixture sai). Sửa: `doc_endnote_theo_khoa` bóc tiền tố rồi trả lại theo khoá;
  cảm biến giả nay theo đúng hợp đồng (khoá trần), thêm chốt hợp đồng chạy `tra_dinh_danh` THẬT trên `sdb.eni` giả.
- **Mã vấn đề.** Hồ sơ «00 Vấn đề lâm sàng» mang tên đọc được («An toàn người bệnh ngoại trú»), không phải slug chủ đề; bản đầu tra mã
  vấn đề trong danh mục CHỦ ĐỀ ⇒ gói gửi đúng tên hồ sơ sẽ bị từ chối oan. Sửa: `doc_van_de_vault` đọc (chỉ đọc) trường `chu_de` của
  từng hồ sơ theo manifest; trang không đọc được/thiếu `chu_de` ⇒ không đo được ⇒ gói CHỜ.

## Kiểm hồi quy
- `tools/test_hop_thu_duet_20261213.py` — 43 test. Đột biến 32/32 bị bắt (mô-đun + hai điểm nối `xuat_obsidian`), nguồn phục hồi
  đúng byte.
- Bộ hồi quy Obsidian/khoảng trống (34 tệp test + I0 + `test_hoan_thien_sau_ag` + hòm thư): 8183 passed · 58 skipped · 0 failed
  (lượt trước hai bản vá); lượt sau hai bản vá (cầu định danh EndNote + mã vấn đề) 8186 passed, 58 skipped, 61 subtests, 0 failed, 455 giây, rc=0.
- Chốt: 19 chốt thêm vào KN-02/03/04/05/08/09/11 cả hai cột (`sync/nguyen-tac-ket-noi.json`, chỉ THÊM, chèn theo dòng giữ định dạng
  tay); `nguyen_tac_ket_noi.py kiem --chay`: 24/24 ✅ · 0 🔴 · khoá v2 giữ · 246 chốt pytest · 274 passed.
- Chạy khô trên dữ liệu thật 13/12/2026 (không ghi; `state/hop-thu-duet.json` vẫn vắng sau lượt): hòm thư thật chưa có ⇒ «hòm thư
  trống», mã 0. Hòm thư THỬ (4 gói giả, không PII thật, qua `EBM_HOP_THU_DUET_DIR`) + mạng PubMed thật + bước vault chạy khô: 1 nhận
  (PMID 10023943, đối chiếu ba nơi «đồng bộ») · PMID 999999999 từ chối «không có thật» · thiếu mã từ chối · số điện thoại giả từ chối
  «nghi PII (loại: sdt)» không chép giá trị; mã 1; vault chạy thử «mới 2 · đổi 0 · xoá 0» (chỉ mục + trang gói).

## Còn hở (nói thật)
- Bước EndNote chỉ là KẾ HOẠCH chạy khô: chưa nối nạp thật (`nap_endnote_chu_de.py` không nhận đầu vào hòm thư) — nạp thật là việc
  có người (KN-04/KN-08).
- Không kiểm rút bài cho trích dẫn của gói (trang ghi «CHƯA KIỂM»).
- Chưa có giác quan hòm việc (KN-06) và chưa có đường kích hoạt tự động cho bản thân công cụ nhận (KN-05: chỉ phần trang vault nối
  vào `xuat_obsidian`); thêm lịch nền là TQ-09.
- Mã khoảng trống cần sổ hợp nhất I0 (`state/so-khoang-trong.json`, chỉ có khi cờ I0 bật) — thiếu ⇒ gói mang mã KT CHỜ.
