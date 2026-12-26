# 26/12/2026 — Hồ sơ đã về kho riêng mà câu của hồ sơ vẫn nằm ở hai kho công khai

**Bối cảnh.** Bác sĩ quyết 23/12/2026: «Đồng ý, tạo kho riêng». Tệp hồ sơ hai đề tài thật rời kho công khai ngay hôm đó,
pre-commit chặn tệp quay lại. Không ai đo CÂU của hồ sơ chép sang tệp khác.

**Đo 26/12/2026** (chuỗi từ 14 từ liên tiếp trùng hồ sơ, sau khi trừ chữ mẫu của hệ và chữ của bài báo được trích):
- Kho gốc: 64 đoạn ở 21 tệp, gồm 13 gói trình bác sĩ, 7 nhật ký, 1 báo cáo kiểm toán.
- Repo y khoa: 164 đoạn, hầu hết ở phép thử, tệp mẫu và chú thích trong mã.

**Nguyên nhân gốc.** Khi sửa một lỗi có thật, người viết chép luôn câu làm lộ lỗi vào phép thử, chú thích và nhật ký. Chốt cũ
hỏi «tệp này có thuộc `exports/<đề tài>/` không» nên không thấy.

**Sửa.**
- Repo y khoa: thay bằng câu tự đặt giữ đúng cấu trúc làm lộ lỗi; đột biến liên quan vẫn bị bắt.
- Kho gốc: nhật ký và báo cáo kiểm toán diễn đạt lại. 13 gói bác sĩ đã đọc và quyết thì không sửa một chữ: thôi theo dõi ở
  đây, vẫn ở đúng chỗ trên đĩa, lưu ở nhánh `goc` của kho riêng (`ho_so_rieng.py chup-goi`), danh mục kèm băm ở
  `audit/GOI-O-KHO-RIENG.md`.
- Chốt mới `tools/kiem_chep_ho_so.py` (repo y khoa) ở pre-commit của cả hai kho và ở `kiem_nhanh_truoc_day.py`. Chỉ in tệp,
  dòng, số từ; không in chữ của hồ sơ. CI không đo phần này vì máy CI không có kho riêng.

**Bẫy khi thôi theo dõi một tệp phải còn trên đĩa.**
1. `git rm --cached` chỉ giữ tệp ở cây làm lệnh đó. Cây khác tua nhanh tới commit ấy thì git XOÁ tệp. Diễn tập trên bản sao:
   `tu_keo_repo.py` bản cũ (tự chạy đầu mỗi phiên) xoá cả 13/13 gói.
2. Bỏ tệp khỏi chỉ mục trước khi tua nhanh chưa đủ: lúc đó `.gitignore` trên đĩa còn là bản cũ nên git thấy tệp chưa theo dõi
   và từ chối cả lần kéo. `tu_keo_repo.py` nay nêu tên tệp trong một `core.excludesFile` chỉ dùng cho đúng lệnh đó.
3. git chỉ bỏ khoảng trắng cuối dòng `.gitignore`; dòng thụt đầu dòng là một mẫu khác.
4. Cây nào còn chạy bản `tu_keo_repo.py` cũ, hoặc `git pull` tay, mà kéo tới commit này thì vẫn mất 13 tệp trên đĩa. Vì vậy
   công cụ kéo đi ở một PR riêng, vào cây chính TRƯỚC, phần gỡ tệp gộp sau: bị ngắt ở đâu thì lượt tự kéo nào cũng giữ đủ
   tệp. Máy Windows dùng chung cây OneDrive nên nhận công cụ mới qua OneDrive trước khi kéo. Lấy lại một tệp đã mất:
   `git --git-dir ~/.ebm-git/ho-so-de-tai.git show goc:audit/<tệp> > audit/<tệp>`, hoặc từ lịch sử của kho gốc.

**Kiểm.** `tools/test_tu_keo_repo_ho_so_roi_kho_20261223.py`, `tools/test_hook_chep_ho_so_20261226.py`. Đột biến tay 23 chỗ ở
`tu_keo_repo.py`, hook, `.gitignore`: lượt đầu lọt 4 (hai điều kiện thừa trong mã, hai ca thử còn thiếu), sửa xong bắt đủ
23/23. Diễn tập kéo bằng bản mới: 13/13 gói còn đúng băm.

**Giới hạn.** Không bắt câu ngắn dưới 14 từ hay câu diễn đạt lại. Lịch sử cũ của hai kho trên GitHub vẫn còn các bản đã chép;
xoá khỏi lịch sử là quyết định riêng của bác sĩ. Cần bác sĩ kiểm chứng.
