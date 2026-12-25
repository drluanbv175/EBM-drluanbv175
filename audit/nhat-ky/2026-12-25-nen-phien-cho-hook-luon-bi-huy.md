# 25/12/2026 — Nén phiên bắt bác sĩ chờ hơn bốn phút, một phần tư là chờ hook luôn bị huỷ (BH209)

**Lời bác sĩ (25/12/2026):** «Nén phiên sao quá lâu», «Giữa các phiên nén hãy bàn giao một cách chi tiết để không quên», «Ngưỡng nào phù hợp và tốt nhất cho tôi»,
«Mất thời gian cho nén phiên quá;Hãy xử lí tối ưu nhất giúp tôi».

**Đo trên nhật ký phiên thật** (`python3 tools/ban_giao_nen_phien.py --do --ngay 10`, chỉ đọc):

| Chỉ số, 10 ngày tới 25/12/2026 | Số đo |
|---|---|
| Số lần nén | 1.216 lần ở 59 phiên |
| Tổng thời gian chờ | 65,7 giờ |
| Mỗi lần nén, trung vị | 167 giây = viết tóm tắt 126 + chờ hook 60 |
| Phiên dài nhất, 48 kỳ gần nhất | 254 giây mỗi lần; chờ nén chiếm 27% thời gian của phiên |
| Hook sinh gương Cloud | 60 giây mỗi lần, bị huỷ 757 trên 758 lần |
| Độ dài bản tóm tắt | trung vị 31.824 ký tự; ở phiên dài 38–49 nghìn |

**Nguyên nhân gốc.**

1. Mọi hook `SessionStart` khai không có `matcher` nên chạy lại ở MỖI lần nén. Bước sinh gương Cloud mất hơn 60 giây, đúng bằng hạn của hook, nên lần nào cũng chờ trọn 60 giây rồi
   bị huỷ. Hook chạy song song, vì vậy một hook chậm quyết định thời gian chờ của cả nhóm.
2. Bản tóm tắt chép lại tin cũ của bác sĩ, luật trong CLAUDE.md và chi tiết đã nằm trong tệp. Thời gian viết tỉ lệ với độ dài.
3. Ngưỡng nén 40%: sau khi nén, phần nền (hệ thống, luật, danh sách công cụ) đã chiếm khoảng 210 nghìn trên 981 nghìn, nên mỗi kỳ chỉ còn khoảng 170 nghìn để làm việc.

**Vá.**

- `sync/hooks-sessionstart.json` có hai nhóm. Lúc nén chỉ chạy ba công cụ đọc nhanh (đĩa, mạng, dung lượng). Mười hai hook còn lại mang `matcher` «startup|resume|clear|fork».
- `tools/xuat_trang_thai_cloud.py --nen` sinh gương ở tiến trình tách rời, có khoá ngoài OneDrive. Gương không mất: lượt `day_do_song_cloud` vẫn đẩy ở nền như trước.
- Hook `PreCompact` gọi `tools/ban_giao_nen_phien.py --truoc-nen`: chép NGUYÊN VĂN mọi tin bác sĩ và mười bản tóm tắt gần nhất ra `~/.claude/ebm-ban-giao/<mã phiên>/`, rồi dặn bản tóm tắt
  tối đa 15.000 ký tự, liệt kê điều phải giữ. Chép hỏng thì lời dặn không nói là đã chép.
- Ngưỡng nén 40% ⇒ 50% (`sync/cau-hinh-nguoi-dung.json`).

**Phương án đã so.**

| Phương án | Vì sao chọn hoặc bỏ |
|---|---|
| Bỏ hẳn việc nén | Không được: cửa sổ có hạn, hết chỗ thì phiên dừng |
| Ngưỡng 60% trở lên | Bỏ: mỗi lượt gửi lại nhiều ngữ cảnh hơn, token tăng, lợi thêm ít |
| Ngưỡng 50% | Chọn: phần làm việc mỗi kỳ từ khoảng 170 lên 270 nghìn |
| Tăng hạn của hook gương Cloud | Bỏ: càng chờ lâu hơn |
| Xoá hook gương Cloud | Bỏ: Cloud mất ảnh chụp trạng thái chứng cứ |
| Chỉ rút ngắn tóm tắt, không chép tin ra tệp | Bỏ: có nguy cơ mất lời bác sĩ |

**Kiểm.** 21 đột biến ở mã, hook và cấu hình đều bị bắt, phục hồi thì xanh. Ba đột biến ban đầu sống sót vì dữ liệu giả bị bộ lọc thô loại sớm, chưa chạm tới luật cần thử; đã sửa dữ liệu giả cho giống
nhật ký thật. Chốt BH209 kiểm hành vi: tập hook chạy lúc nén, phóng nền không chồng lượt, chép tin rồi mới nói là đã chép.

**Giới hạn.** Hiệu quả thật phải đo ở các lần nén sau khi gộp. Mức kỳ vọng khoảng 80–90 giây mỗi lần là ước tính từ độ dài, chưa phải số đo.

**Bài học.** Hook chạy song song thì thời gian chờ là của hook chậm nhất. Một hook vượt hạn 757 lần mà không ai biết, vì bị huỷ không để lại lỗi nào trước mắt người dùng; phải đo từ nhật ký phiên.
