# 02/12/2026 — Ba gói trình bác sĩ «chưa đủ bốn trụ» (NTD-00) là do lỗi của hệ, gói thứ tư là việc đã xong mà sổ chưa cập nhật

**Sự cố.** Bác sĩ giao: «Research Governor Agent đã được xây dựng với các nguyên tắc và sẽ thay tôi chịu trách nhiều điều
phối cả hệ thống nghiên cứu.Tiếp tục nâng cấp và hoàn thiện các vấn đề còn lại». Lượt đo
`python3 tools/nguyen_tac_duyet.py tat-ca` ngày 02/12/2026 báo 4 dòng 👤 ở hòm việc có gói «chưa sẵn sàng quyết».
Agent rà từng dòng. Cả bốn đều không phải do thiếu quyết định của bác sĩ:

1. **Cổng G3 · BTM đang chặn (TQ-03).** Tiêu chí «phần agent của cổng hoàn chỉnh» chỉ nhận kết luận
   `AGENT_XONG_CHO_NGUOI`. Trong khi đó `hoi_dong_cong.py trach-nhiem --study btm-dtd2-ngoai-tru-BVQY175 --gate G3` trả
   `DAT_TIEU_CHI`, 27/27 tiêu chí, mã 0 (G3 không có vai ký). Chính `hoi_dong_cong.ma_thoat_trach_nhiem` coi CẢ HAI kết
   luận là «hoàn chỉnh».
2. **9 thư mục EndNote cần bản nối tiếp (TQ-08).** Dòng việc không nêu lý do phải chạy và không nêu phạm vi chạy, dù
   phiếu tháng `CAP-NHAT-THANG-THU-MUC_2026-12.json` có đủ: 7 thư mục có guideline/đồng thuận mới, 2 chỉ có ≥ 5 tổng
   quan/RCT mới; 14 lát `--topic`.
3. **2 thư mục chưa có watchlist (TQ-04).** Cả hai đề xuất ở `watchlist.de-xuat.json → _de_xuat_thu_muc_endnote` đang ở
   trạng thái `CHUA_SOAN_TRUY_VAN`. Tức là phần của máy chưa xong (NTD-02), nhưng dòng vẫn trình 👤.
4. **1 câu điểm-khám ngoài giám sát (TQ-04, «duyệt nạp hub» dashboard Gan–mật–tụy 29/11).** Hub đã nạp 37 thẻ của dashboard
   này ngày 30/11. Câu PBC nay khớp EVID-2026-4063. Hai câu còn trượt (`khop_yeu`) vì khác từ vựng chứ không thiếu thẻ:
   - «tăng áp lực tĩnh mạch cửa carvedilol» trượt; «tăng áp cửa carvedilol» khớp EVID-2026-4056;
   - «bù dịch viêm tuỵ cấp» trượt; «viêm tụy cấp dịch truyền» và «viêm tụy cấp Ringer lactate» khớp EVID-2026-4066.

   Việc «chờ bác sĩ» trong sổ rà `state/ngoai-giam-sat-da-ra.json` đã cũ. Phần còn lại là việc của hệ.

**Nguyên nhân gốc.**
- (1) Tiêu chí viết lại tập «hoàn chỉnh» bằng tay thay vì bám hợp đồng mã thoát của công cụ nguồn.
- (2) và (3) Bộ sinh dòng việc của phiếu tháng có trước NTD-00 (01/12/2026). Nó chưa được nâng theo bốn trụ, và trình mọi
  đề xuất như việc của bác sĩ.
- (4) Sổ rà là ghi chép tay. Không có gì tự đo lại mục `cho_nguoi` khi điều kiện của nó đã thoả.

**Cách vá** (repo gốc):
- `tools/nguyen_tac_duyet.py`:
  - `KET_LUAN_AGENT_XONG = ("DAT_TIEU_CHI", "AGENT_XONG_CHO_NGUOI")`.
  - Mã thoát phải khớp kết luận (0 ⇔ hoàn chỉnh); lệch, `KHONG_DO_DUOC` hoặc JSON không phải đối tượng ⇒ «chưa đo được».
- `tools/cap_nhat_thang_thu_muc_endnote.py`:
  - Dòng (a) nêu lý do (dashboard CŨ so với chứng cứ mới, tách ưu tiên/theo dõi), lấy từ chính phiếu. Thư mục đã làm bản
    nối tiếp rơi khỏi cả số đếm lẫn phạm vi.
  - Dòng (a) nêu phạm vi: số lát và lệnh `--topic` cụ thể.
  - Dòng (b): còn đề xuất chưa có truy vấn ⇒ 🤖 «phiên Claude soạn truy vấn theo tầng + đo sản lượng trước khi trình».
    Đã soạn hết ⇒ 👤. Tệp đề xuất vắng/hỏng ⇒ giữ dòng 👤 cũ, không giấu việc.
- Dữ liệu (ngoài git): mục sổ rà 29/11 được cập nhật theo số đo 02/12. Hai lượt tra thử của agent (21:40:37, 21:40:39,
  đều `khop_yeu`) ghi vào sổ rà kèm lý do, để không bị đọc là lượt khám thật.

**Kiểm hồi quy.**
- `tools/test_ntd00_hoan_thien_goi_20261202.py`: 18 test, gồm hợp đồng xuyên repo với `hoi_dong_cong.ma_thoat_trach_nhiem`.
  Test này chạy thật ở máy có đủ hai repo và bỏ qua có lý do khi CI gốc không có repo y khoa.
- Fixture cũ trả mã 0 cho `AGENT_CON_VIEC` đã sửa thành mã thật.
- Đột biến 12/12 bị bắt, phục hồi xanh. 155 test liên quan xanh. `khoa_nguyen_tac.py`: 🔒 7 · 🔴 0.
- Trên dữ liệu thật: gói TQ-08 phiếu tháng và gói TQ-03 G3 BTM đều «sẵn sàng quyết», dòng (b) thành 🤖.

**Bài học.**
- Một chốt đọc kết luận của công cụ khác phải bám đúng tập giá trị và mã thoát mà công cụ đó định nghĩa. Không viết lại tập
  đó bằng tay.
- «Gói chưa đủ bốn trụ» trước hết là câu hỏi cho hệ, không phải cho bác sĩ. Phải rà xem phần máy đã xong chưa, việc có còn
  thật không, rồi mới hoàn thiện gói.
- Tra thử `tra_diem_kham.py` để đo thì gọi thẳng `tra_chi_tiet` (không ghi sổ). `--demo` chạy 5 câu mẫu, không phải chế độ
  «không ghi» cho câu tuỳ ý.

Cần bác sĩ kiểm chứng.
