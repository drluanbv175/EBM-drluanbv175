# 17/12/2026 — Vault Obsidian in «Nguồn đã bị rút — không dùng» cho nguồn có tín hiệu rút ĐÃ GIẢI

**Bối cảnh.** Bác sĩ 17/12/2026: «Tất cả vấn đề hiện có đồng bộ hệ thống,Obsidian và Endnote hãy cho tôi đánh giá * Đã đầy đủ cho thực hành lâm sàng * Các chứng cứ trên Obsidian đã được trình bày một cách tốt nhất,đúng chuẩn chứng cứ y khoa cho thực hành lâm sàng * Cho tôi đề xuất và hoàn thiện tốt nhất với đề xuất cho tôi».

**Số đo (ảnh chụp 17/12/2026, vault thật khuôn 6).** Ba nơi đồng bộ 319/319 (EndNote 4493 bản ghi, ★297). Vault: 122 trang vấn đề · 412 chủ đề · 2661 hồ sơ nguồn · 3771 khuyến cáo hiện hành (894 áp dụng · 2441 cân nhắc · 436 chưa đủ). Mọi mục có PMID/DOI đều «đã kiểm còn hạn»; 197 mục «chưa kiểm» đều là nguồn KHÔNG có PMID/DOI (165 «Áp dụng ngay»: MHRA, nhãn FDA…) và trang vấn đề im lặng về điều này. Hai tín hiệu rút dương:
- `TienLuongSuyTim_20261215` ITEM-11 — guideline CCS/CHFS 2025 (PMID 41110921, «Áp dụng ngay», GRADE Cao): thông báo rút 41422828 là của một BẢN ĐÍNH CHÍNH; bác sĩ đã ký xem xét ở `EBM-Dashboards/rut-bai-da-xem-xet.json`; cổng liêm chính và bản đọc chứng cứ cho dùng.
- `ViemGanB_DieuTri_20261207` ITEM-05 — DOI 10.1001/jamaoncol.2018.4070 «rút và đăng lại bản sửa», dashboard trích bản đã thay.

Vault vẫn in «Nguồn đã bị rút — không dùng khuyến cáo này» cho cả hai, khâu ① «Đứt», sinh khoảng trống «cần chứng cứ thay thế», gắn tag `ebm/da-rut`.

**Nguyên nhân gốc.** `NguonRut.tra` chỉ có bốn mã (`da-rut · quan-ngai · da-kiem-con-han · chua-kiem-rut-bai`): mọi bản ghi `retracted` của sổ xác minh thành «đã rút», bỏ qua hai cờ sổ đã có (`rut_va_thay`, `sua_loi_bi_rut`) và sổ ký mà cổng (`verify_dashboard._da_xem_xet_thong_bao_dinh_chinh`) lẫn bản đọc (`build_ban_doc_chung_cu.khoi_rut_bai`) đều đọc. Ba cửa ra đọc cùng một sự thật theo ba cách.

**Cách vá (PR nhánh `claude/obsidian-rut-lien-quan-20261217`).**
1. Thêm mã `rut-va-thay` và `rut-da-xem-xet`. Mã thứ hai CHỈ khi chữ ký hợp lệ theo ĐÚNG hàm cổng (không chép luật). Không nạp được hàm, không ký, vân tay lệch, hay Retraction Watch báo rút thường ⇒ vẫn «đã rút». Một định danh rút thật thắng định danh đã giải.
2. Hai mã này vẫn được NÊU (`[!info]` ở chủ đề và hồ sơ nguồn, mục «Tín hiệu rút bài đã được giải» ở chỉ mục) nhưng không chặn: `MA_RUT_CHAN` = `da-rut`/`quan-ngai` dùng cho khâu ①, khoảng trống, tag, sơ đồ, bản đồ.
3. Hàng «Tình trạng rút bài của nguồn» ở MỌI khuyến cáo trang vấn đề (bất đối xứng: «chưa kiểm» không bao giờ thành «không bị rút»; nguồn không PMID/DOI nói rõ phải đối chiếu bản hiện hành tại tài liệu gốc).
4. «Vấn đề liên quan»: trang vấn đề chung ≥ 2 nguồn PMID/DOI được trỏ nhau, đánh dấu trang «mới hơn trang này» (vd bệnh thận mạn có 5 trang không trỏ nhau).
5. `PHIEN_BAN_KHUON` 6→7, `obsidian_van_de.PHIEN_BAN` 4→5 ⇒ vault sinh lại toàn bộ.

**Kiểm.** `tools/test_obsidian_rut_da_giai_lien_quan_20261217.py` 24 test (gồm cổng THẬT với sổ ký dựng trong tmp: khớp vân tay ⇒ ký; thêm thông báo ⇒ hết hiệu lực); đột biến 18/18 bắt (2 đột biến lọt ở lượt đầu ⇒ thêm test bộ nạp fail-closed và câu chữ «Chưa kiểm được»). Toàn bộ test Obsidian 771 passed, 3 skipped. Vault thử (thư mục tạm, cùng dữ liệu thật): 0 liên kết gãy; 85/122 trang vấn đề có «Vấn đề liên quan»; 3771 hàng tình trạng rút bài (197 «Chưa kiểm được — không PMID/DOI»); «Tiên lượng suy tim» không còn «không dùng», khâu ① không đứt.

**Bài học.** Một trạng thái chứng cứ (ở đây: rút bài đã giải) phải đọc bằng MỘT hàm cho mọi cửa ra; cửa ra mới chép lại luật tự viết sẽ lệch. Khi thêm cờ vào sổ xác minh, rà MỌI cửa ra trình bày trạng thái rút bài (cổng `verify_dashboard`, bản đọc `build_ban_doc_chung_cu`, vault `xuat_obsidian` — đo 17/12: chỉ vault gọi thẳng `so_xac_minh_nguon.dinh_danh_da_rut`).
