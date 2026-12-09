# 09/12/2026 — Khoá hệ cổng G0–G10 chậm vì mọi PR sửa agent xung đột ở MỘT dòng hằng SHA của registry y khoa

**Bối cảnh (09/12/2026):** đợt khoá hệ cổng G0–G10 mở song song hơn chục PR y khoa, mỗi PR dạy một agent. Hằng
`MANIFEST_SELF_CHECK_SHA256` (SHA-256 của cả manifest agent) nằm ở MỘT dòng của `runtime/agent_registry.py`, kèm dòng
nhật ký chú thích nối thêm mỗi lần sinh lại. Sửa BẤT KỲ agent nào ⇒ đổi manifest ⇒ đổi đúng dòng đó ⇒ mỗi PR gộp xong
làm mọi PR còn lại xung đột. Mỗi lần gỡ phải chạy lại trọn CI (hàng đợi đã nghẽn). Gỡ tạm hôm đó bằng tàu gộp yk #591:
gom 9 PR, gỡ xung đột một lần, chạy CI một lần, gộp bằng merge commit để GitHub tự đánh dấu các PR thành phần.

**Nguyên nhân gốc:** kiểm toàn vẹn ghim vào MỘT giá trị gộp của cả tập. Mọi thay đổi ở bất kỳ phần tử nào cũng chạm
cùng một dòng. Cộng thêm, các dòng CSV liền kề của manifest cũng xung đột khi hai PR sửa hai agent đứng cạnh nhau.

**Vá (repo y khoa, nhánh `claude/bo-diem-nong-sha-registry-20261209`):** bỏ hằng ghim. Manifest có DẠNG CHUẨN TẮC:
tiêu đề, rồi mỗi agent một dòng trống cộng một dòng, LF. Tự kiểm = so TỪNG BYTE với bản sinh lại từ agent source
(`build_canonical_manifest()`, `manifest_lech_chuan_tac()`). Lệch thì báo đúng agent lệch: «lệch sha/size», «thiếu dòng»,
«dòng thừa» hoặc «chỉ lệch định dạng». `regenerate_agent_manifest.py --check` so byte nên vẫn bắt CRLF.
`schedule_runner.check_manifest_integrity()` và `verify_manifest_registry.py` dùng cùng hàm. Dòng trống giữa các agent
làm `git merge-file` gộp sạch hai PR sửa hai agent khác nhau, kể cả hai agent liền kề. Chỉ thêm hoặc xoá agent liền
kề mới còn xung đột manifest; ca đó hiếm và lệnh dưới tự sinh lại.

**Vá (repo gốc, `tools/dong_bo_agent_y_khoa.py`):** chạy được cả hai bố cục trong giai đoạn chuyển tiếp:
- `cap_nhat_sau_sinh_lai()`: còn hằng thì cập nhật SHA như cũ; hết hằng thì không đụng registry, không nối dòng nhật ký.
- `--go-xung-dot`: khi chỉ manifest xung đột thì lấy theo MERGE_HEAD, sinh lại, `--check` rồi `git add`. Còn hằng ghim
  thì trả mã 1 và không đụng tệp.
- Tầng 2 `dong-bo-may-cloud.md` cập nhật cùng PR.

**Đánh đổi đã cân:** ca duy nhất không còn bắt là «quên dán tay mã băm mới». Ca đó vốn chỉ là nghi thức: mã băm do
chính lệnh sinh lại in ra. Mọi giả mạo thật đều bị bắt bằng so byte: sửa sha, sửa size, thêm hoặc bớt dòng, đảo thứ tự,
CRLF, bỏ dòng trống, khoảng trắng cuối, đổi tiêu đề.

**Kiểm hồi quy:**
- Y khoa: `tests/test_agent_manifest_khong_diem_nong_20261209.py` 22 ca, gồm guard AST cấm phép gán hằng ghim, 10 ca
  giả mạo và `git merge-file` ba cặp agent. 7 đột biến ở mảnh `config/dot_bien/bo-diem-nong-sha-registry-20261209.json`
  bị bắt 7/7.
- Gốc: `tools/test_dong_bo_agent_khong_hang_ghim_20261209.py` 5 ca + 17 ca cũ (22/22). Đột biến R1–R7 bị bắt 7/7.
- Diễn tập đầu-cuối trên mã y khoa thật:
  - (A) hai agent liền kề (`hieu-dinh-song-ngu` · `huong-dan-lam-sang`) gộp SẠCH, `--check` PASS.
  - (B) PR bố cục cũ (còn hằng) gộp nhánh bố cục mới thì `--go-xung-dot` trả mã 0, registry hết hằng, `--check` PASS.

**Luật rút ra:** kiểm toàn vẹn một TẬP thì so từng phần tử hoặc so với bản sinh lại tất định. Không ghim một giá trị gộp
vào tệp mà PR nào cũng phải sửa: đó là điểm nóng xung đột, giống tệp nhật ký chung trước 01/10/2026.
