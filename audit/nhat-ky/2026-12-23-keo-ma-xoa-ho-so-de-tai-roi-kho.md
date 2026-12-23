# 23/12/2026 — Kéo mã thường sẽ xoá hồ sơ đề tài trên đĩa khi hồ sơ rời kho công khai

**Bối cảnh.** Đo toàn diện 23/12: hai repo để công khai, trong đó có 283 tệp hồ sơ của hai đề tài thật. Bác sĩ quyết: «Đồng ý, tạo
kho riêng». Hồ sơ kèm lịch sử đã chép sang một kho riêng tư; bước sau là gỡ khỏi kho công khai bằng PR.

**Nguy cơ tìm ra khi thử trên bản sao.** `git merge --ff-only` qua commit gỡ hồ sơ làm git XOÁ 283 tệp đó khỏi đĩa. Cây chính nằm
trong OneDrive nên việc xoá lan sang máy kia. Cây chính lại được kéo tự động ở đầu mỗi phiên và mỗi 15 phút
(`tools/nhip_tu_keo_nen.py`), nên việc xoá sẽ tự xảy ra trong 15 phút sau khi gộp mà không ai bấm gì.

**Nguyên nhân gốc.** Với git, «thôi theo dõi» và «xoá» là cùng một thay đổi. `.gitignore` không giữ tệp đang được theo dõi.

**Cách vá.** `tools/tu_keo_repo.py` mục 8: so cây `exports/` của HEAD và bản mới; đề tài nào không còn tệp nào ở bản mới thì bỏ đúng
các tệp đó khỏi CHỈ MỤC trước khi tua nhanh. Không ghi một byte nào vào cây làm việc. Git từ chối vì lý do khác thì trả chỉ mục như
cũ. Không đo được thì không kéo. Đề tài còn ở trong kho mà bản mới xoá vài tệp thì vẫn xoá như thường, để số liệu cũ không nằm lại.

**Kiểm.** `tools/test_tu_keo_repo_ho_so_roi_kho_20261223.py` 10 ca, trong đó có ca đối chứng chứng minh kéo thường thật sự xoá tệp;
9/9 đột biến bị bắt đúng chỗ rồi phục hồi xanh.

**Giới hạn.** Máy nào còn chạy bản cũ của công cụ, hoặc người gõ `git pull` tay, thì vẫn bị xoá. Git chỉ xoá tệp trùng bản đã commit
(tệp đang sửa dở thì git từ chối cả lượt kéo), nên mọi tệp bị xoá kiểu này đều lấy lại được từ kho riêng.
