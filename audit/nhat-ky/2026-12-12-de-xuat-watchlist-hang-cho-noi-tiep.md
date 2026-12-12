# 12/12/2026 — Khoảng trống ⛔/⚖ tự sinh đề xuất watchlist (G4) và hàng chờ bản nối tiếp (G5)

## Vấn đề

Lời bác sĩ 12/12/2026 (nguyên văn): «Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên
khoa đã được đồng bộ giữa hệ thống với Endnote và Obsidian;Nhưng với những chứng cứ được cập nhật
hãy xây dựng tính tự động,với các khoảng trống cũng phải tự động hoàn thiện giúp tôi.Hãy cho đề
xuất thực hiện vấn đề trên một cách tốt nhất» · «Ghép G vào».

Các khoảng trống ⛔ (chưa đủ) / ⚖ (bất định) đã hiện ở hub Obsidian (`obsidian_khoang_trong.py`),
và đã có tìm ứng viên SR/MA/guideline (`tim_chung_cu_khoang_trong.py`). Còn thiếu hai khâu:

1. **Không ai kiểm** khoảng trống có truy vấn watchlist nào canh không. Thiếu thì chứng cứ mới về
   đúng khoảng trống đó không bao giờ tới hệ.
2. **Ứng viên mới hơn nguồn không đi tiếp đâu cả.** Không có hàng chờ bản nối tiếp, không có ước
   tính chi phí, không có chỗ để bác sĩ đặt trần.

## Cách vá

- **G4 — `tools/de_xuat_watchlist_khoang_trong.py`.** Đối chiếu từng chủ đề có khoảng trống ⛔/⚖
  với watchlist. Chỉ tin ánh xạ người đã khai (BH28): `chu_de_resolver.resolve` →
  `watchlist`/`khong_can`/`khong_ro`; máy không đoán theo tên.
  - Chủ đề gốc chưa canh ⇒ soạn đề xuất 4 tầng (guideline · sr_ma · rct · moi_vao_pubmed/edat) vào
    khoá RIÊNG `_de_xuat_khoang_trong` của `EBM-Dashboards/watchlist.de-xuat.json`, nhãn «chờ bác sĩ
    duyệt». Khuôn giống `_de_xuat_thu_muc_endnote`, nên qua được `kiem_tung_chu_de` của
    `ap_dung_de_xuat_watchlist.py`.
  - Từ khoá lấy từ tiêu đề PubMed tiếng Anh đã tra. Thiếu tiêu đề thì tách từ `source` theo luật
    viết trong docstring. Không tách được ⇒ `CHUA_SOAN_TRUY_VAN`, không bịa truy vấn.
  - Ánh xạ trỏ mục watchlist ĐANG TẮT ⇒ chỉ báo «bật lại là quyết định của bác sĩ», không soạn
    chủ đề mới. Lý do: `ap_dung` sẽ từ chối, và không âm thầm đổi ánh xạ người đã khai.
  - Gốc đã có đề xuất đang chờ ở `_de_xuat_thu_muc_endnote` ⇒ không đề xuất trùng.
- **`ap_dung_de_xuat_watchlist.py`:** thêm `--khoa {_de_xuat_thu_muc_endnote,_de_xuat_khoang_trong}`,
  mặc định giữ hành vi cũ. Luật áp dụng giữ nguyên: đo sản lượng 90 ngày > 3, lỗi một mục ⇒ không
  ghi gì.
- **G5 — `tools/hang_cho_ban_noi_tiep.py`.** Ghi `state/hang-cho-ban-noi-tiep.json`, mỗi chủ đề một
  phiếu: khoảng trống · ứng viên SR/MA/guideline có năm > năm nguồn và rút bài «✓» · ước tính
  token.
  - Ước tính token: chưa có số đo theo lượt ⇒ ⚪, `so_do: null`. Kèm số tham khảo
    `UOC_TINH_NOI_TIEP` (0,5–0,8 triệu/chủ đề) và nguồn của số đó.
  - `tran_ngan_sach: null` — «chờ bác sĩ đặt».
  - KHÔNG chạy agent, KHÔNG gọi API, không mạng. Tệp ứng viên thiếu ⇒ ⚪, không phải «0 phiếu».
  - Không ghi giờ chạy vào tệp, nên chạy lại cho cùng kết quả (luỹ đẳng). Giữ trần và quyết định
    bác sĩ đã đặt.
- Cả hai mặc định CHẠY KHÔ; `--ghi` mới ghi. Ghi nguyên tử; không đổi ⇒ không ghi. G4 sao lưu
  `.bak-<giờ>-truoc-khoang-trong` và chỉ đụng khoá riêng. `watchlist.json` không bao giờ bị ghi.

## Cờ

- `EBM_DE_XUAT_WATCHLIST_KHOANG_TRONG` (G4) · `EBM_HANG_CHO_NOI_TIEP` (G5): mặc định chỉ báo/chạy khô.
- Tắt hẳn (không đọc, không ghi): đặt cờ = `tat` (hoặc `0`/`off`/`false`/`no`).
- Chưa nối vào lượt tự động nào (`tu_sua_chua.py`, tác vụ tháng). Gọi tay hoặc nối sau khi bác sĩ
  duyệt.

## Số đo (12/12/2026, dữ liệu thật cây chính, chạy khô, không ghi)

- **G4:** 739 khoảng trống ⛔/⚖ trên 110 chủ đề.
  - Đã canh 99 · cố ý không canh (bản tin gộp) 9 · chưa canh 2 · ⚪ không đối chiếu được 0.
  - Hai chủ đề chưa canh: GanMatTuy_TienBo_20261129 (10 khoảng trống) và
    RoiLoanTuongTacNaoRuot_VanDong_20261129 (5). Cả hai đã có đề xuất chờ duyệt ở
    `_de_xuat_thu_muc_endnote` ⇒ **0 đề xuất mới**.
  - Ánh xạ trỏ mục tắt: 0.
- **G5:** tệp ứng viên lượt 2026-12-05, 797 khoảng trống.
  - Có ứng viên đủ điều kiện 11 · ⚪ chưa tìm 778.
  - Ứng viên bị loại: không phải SR/MA/guideline 14 · không mới hơn 0 · chưa rõ rút bài 0.
  - **9 phiếu**, token ⚪ (tham khảo ≈ 4,5–7,2 triệu), trần «chờ bác sĩ đặt».
- md5 `watchlist.json` và `watchlist.de-xuat.json` trước = sau. `state/hang-cho-ban-noi-tiep.json`
  không được tạo.

## Kiểm + đột biến

- `tools/test_de_xuat_watchlist_hang_cho_20261212.py`: 23 test, dữ liệu giả, không mạng (chặn
  `subprocess`/`socket` trong test G5). Cùng ba tệp test watchlist/sản lượng/phiếu tháng: 114 passed,
  1 skipped (test cũ cần EBM-Dashboards thật).
- Kiểm đột biến: **24/24 bị bắt** (đỏ đúng test) rồi phục hồi xanh. Phủ:
  - G4: luật đối chiếu · mục tắt · khong_can · edat · ngoặc · chống trùng · nguồn thiếu ⇒ ⚪ · giữ
    khoá khác · không ghi watchlist.json · luỹ đẳng · giữ mục đã đo · không bịa truy vấn · cờ tắt.
  - `ap_dung`: `--khoa`.
  - G5: năm mới hơn · rút bài ✓ · loại RCT · không tự đặt trần · không phóng agent · không ghi giờ
    chạy · giữ trần bác sĩ · tệp thiếu ⇒ ⚪ · không bịa token.
- Thêm 3 chốt vào ô `KN-01.obsidian` của `sync/nguyen-tac-ket-noi.json` (chỉ thêm).
  `nguyen_tac_ket_noi.py kiem --chay`: 24/24 ✅, 0 🔴, 143 chốt, 157 passed.

## Hoàn tác

- Revert PR. Hai công cụ mới không được gọi từ đâu khác, và `--khoa` mặc định giữ hành vi cũ của
  `ap_dung_de_xuat_watchlist.py`.
- Đã lỡ `--ghi`: xoá khoá `_de_xuat_khoang_trong` trong `watchlist.de-xuat.json`, hoặc chép lại bản
  `.bak-…-truoc-khoang-trong`; xoá `state/hang-cho-ban-noi-tiep.json`.
- Ô KN-01.obsidian: bớt chốt ⇒ khoá đạt chuẩn báo 🔴. Muốn bỏ phải đi đường khoá phiên bản mới.
