# 26/12/2026 — Skill tự động trọn vòng: lưu thẳng lên tài khoản, tự gộp PR chuẩn, dò chuẩn mới

Bác sĩ: «Sao không tự động giúp tôi»; «Tải lên và phải hoàn thiện những vấn đề tự động vào hệ thống».
- **Lưu lên tài khoản.** Trang claude.ai chặn công cụ trình duyệt bấm và tải tệp. Skill tài khoản là plugin riêng mang đúng tên skill, nên công cụ
  SavePlugin của Claude Code thay đúng bản cũ: tám skill lưu ngày 26/12/2026 giữ nguyên mã plugin, mã skill, không sinh bản trùng. Mô tả plugin dài quá 500
  ký tự bị từ chối. Nay `dong_goi_skill_tai_khoan.py --thu-muc-luu` dựng sẵn thư mục, `--da-luu` ghi sổ. Bác sĩ vẫn phải bấm đồng ý: đó là chốt của ứng dụng.
- **Cảnh báo «cũ» giả.** claude.ai tự ghi lại phần đầu SKILL.md, nên 22 skill cùng nội dung bị báo cũ. Nay chỉ khác vỏ thì tính là đã mới.
- **Tự gộp PR chuẩn.** `cap_nhat_skill_theo_chuan.py --gop`: chỉ PR do chính nó mở, CI xanh, chỉ chạm tệp máy sinh, không còn câu chữ cũ.
- **Dò chuẩn mới.** `do_chuan_moi.py` mỗi tuần hỏi PubMed 51 họ chuẩn; chỉ ra ứng viên. Thử ngược với sổ giả giữ CONSORT 2010: bắt được CONSORT 2025.
  Không phủ ICH, WMA, WHO, ICMJE và văn bản Việt Nam.
Chốt: `tools/test_skill_tu_dong_tron_vong_20261226.py`; 20 đột biến đều bị bắt.
