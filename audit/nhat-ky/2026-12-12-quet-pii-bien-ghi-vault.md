# 12/12/2026 — Bộ quét PII tất định tại biên ghi vault Obsidian (nhóm C)

**Lời bác sĩ (nguyên văn):** «Làm cả A đến F» (12/12/2026 08:46). Nguồn đề xuất: phiên cloud rà cổng kết nối 12/12.

## Vấn đề (đo 12/12/2026, chỉ đọc)
- Bất biến «KHÔNG PII» (CLAUDE.md §1, §5.4; KN-02) ở `tools/xuat_obsidian.py` dựa vào nguồn: dashboard đã qua cổng. Chưa có lớp
  kiểm nào TẠI BIÊN ghi vault ⇒ một dashboard lọt số điện thoại/CCCD vào `action` sẽ được chép nguyên văn sang vault (nằm
  trong OneDrive, đồng bộ nhiều máy) mà không ai thấy.

## Cách vá
- Mô-đun mới `tools/obsidian_quet_pii.py` — hàm THUẦN, tất định, không mạng:
  - mẫu: CCCD 12 số · CMND 9 số · SĐT VN `0[35789]…`/`+84…` · email · mã bệnh án/mã BN/số hồ sơ (có nhãn) · ngày/năm sinh (có nhãn);
  - vùng LOẠI TRỪ thay bằng dấu cách cùng độ dài (giữ số dòng) trước khi khớp: liên kết wiki `[[…]]`, đích liên kết Markdown,
    URL/`file://`, DOI (nhận cặp ngoặc tròn cân, kiểu Lancet `S0140-6736(24)…`), PMID/PMCID, NCT, ISRCTN, ChiCTR, EudraCT/CTIS,
    ISSN, ISBN, mã WOS/Scopus/EID/Embase/Accession, mã trong dấu `…`, mã tài trợ/dự án đứng sau từ khoá tài trợ ≤ 40 ký tự;
    khoá máy trong khung YAML đầu tệp (băm/mã/định danh);
  - đầu ra CHỈ có LOẠI + số dòng — không bao giờ chép giá trị khớp.
- `tools/xuat_obsidian.py::ap_quet_pii` gọi NGAY TRƯỚC khi ghi (sau `dung_ban_sao`, trước `ghi_ban_sao`): danh sách ghi chú nghi PII
  vào «01 Chỉ mục/Không xuất» (khối riêng, trước chân trang); dòng tóm tắt in số ghi chú + loại. Không quét được (mô-đun vắng/lỗi)
  ⇒ ⚪ «KHÔNG có nghĩa là không có», không bao giờ coi là sạch.

## Cờ — mặc định chế độ BÁO
`EBM_VAULT_QUET_PII` = `bao` (mặc định: vẫn xuất, chỉ liệt kê để đo tỷ lệ báo nhầm) · `chan` (ghi chú dính PII KHÔNG xuất; bản cũ
trong vault bị gỡ như mọi tệp sinh mồ côi, sửa tay vẫn được lưu `_ban-sua-tay/`) · `tat` (không quét). Giá trị lạ ⇒ `bao` + báo cờ
hỏng. Chuyển sang `chan` cần lời bác sĩ.

## Số đo báo nhầm (dữ liệu thật, chỉ đọc)
- 3108 ghi chú vault thật (bỏ «Ghi chú của tôi», `_ban-sua-tay`): bản đầu 2 báo nhầm, đều «CMND» và đều là mã tài trợ 9 số (DFG
  trong hồ sơ PMID 42240165; thoả thuận tài trợ EU trong hồ sơ PMID 40527546) ⇒ thêm loại trừ ngữ cảnh tài trợ ⇒ **0**.
  Không báo nhầm nào với PMID/DOI.
- Chạy khô `xuat_obsidian.py` (không `--ap-dung`) trên toàn bộ dữ liệu thật: 267 chủ đề · 2581 hồ sơ nguồn ⇒
  «Quét PII (bao): 0 ghi chú khớp mẫu PII»; mã 0.

## Kiểm
- `tools/test_quet_pii_bien_vault_20261212.py` — 11 test: bộ mẫu PII GIẢ (số bịa, `example.com`) bắt đủ mọi loại; định danh tài liệu
  (PMID 9–12 số, DOI có ngoặc, NCT, ISRCTN, ChiCTR, EudraCT, ISSN, ISBN-10 bắt đầu bằng 09, URL, backtick, mã tài trợ, WOS/Scopus,
  số liệu lâm sàng) ⇒ 0; số dòng đúng, không chép giá trị; tích hợp: báo vẫn xuất + liệt kê, chặn không xuất, tắt không quét;
  chạy lại 0 tệp đổi (KN-11); bộ quét lỗi ⇒ ⚪ không phải sạch.
- Kiểm đột biến 26/26 (lần đầu 23/26: DOI có ngoặc, ISBN, backtick lọt vì bộ mẫu thiếu ca ⇒ thêm ca thật, không nới assertion).
- Bộ Obsidian cũ: 691 passed. `python3 tools/nguyen_tac_ket_noi.py kiem --chay`: 24/24 ✅ · 0 🔴 · 153 chốt · 170 passed.
- 6 chốt thêm vào KN-02·obsidian (bánh cóc chỉ thêm).

## Hoàn tác
`EBM_VAULT_QUET_PII=tat` (tức thì, không cần sửa mã) hoặc revert commit. Chế độ mặc định `bao` không đổi nội dung vault ngoài
khối mới ở trang «Không xuất».

## Giới hạn còn lại
- Mẫu tất định: tên người, địa chỉ, ngày sinh KHÔNG có nhãn thì không bắt (cố ý — bắt theo ngữ cảnh sẽ báo nhầm hàng loạt).
- Chỉ quét biên ghi Obsidian; EndNote và bộ năm có chốt PII riêng (`kiem_bi_mat_truoc_commit.py`, cổng dashboard).
