# 22/12/2026 — PR đỏ vì GitHub không cấp máy macOS, không phải vì mã

**Bác sĩ:** «PR đỏ và Endnote vẫn bị lỗi», rồi «PR vẫn đỏ lại».

**Hiện tượng.** PR #879 đỏ ba lần liền, #881 đỏ một lần. Mỗi lần ba lane Linux/Windows đều xanh; chỉ `kiem-ket-noi-macos` «cancelled»
sau đúng 15 phút và `ci-ok` đỏ theo. Job không có tên máy, không chạy bước nào; chú thích của GitHub: «The job was not acquired by
Runner of type hosted even after multiple attempts», kèm «Due to capacity constraints, jobs targeting macOS arm64 runners may
experience longer queue times».

**Đo (63 job macOS gần nhất, tối 22/12).** 52 job đã kết thúc và không bị lượt mới thay: 34 nhận được máy (chờ trung vị 10,1 phút), 18 bị
huỷ vì không có máy (35%). Lần đo đầu trong ngày chỉ lấy 12 lượt nên ra «3/12» — mẫu nhỏ, thấp hơn thực tế.

**Nguyên nhân gốc.** `ci-ok` cố ý coi huỷ/bỏ qua là đỏ (đúng: không kiểm được ≠ đạt), nhưng không nơi nào phân biệt «chưa được chạy» với
«chạy và hỏng», nên cứ thiếu máy là phải có người bấm chạy lại.

**Sửa.** `tools/don_luot_ci_phi.py` (đã tự chạy nền mỗi phiên qua `tu_sua_chua.py`) thêm bước chạy lại riêng job thiếu máy. Điều kiện: lượt
đứng đúng đầu PR đang mở; MỌI job hỏng ngoài job tổng hợp đều chưa từng có máy và mang đúng câu chú thích trên; chưa quá 6 lần chạy. Một
job hỏng thật ⇒ không chạy lại. Quá trần ⇒ báo, mã 1. Không đổi workflow, không nới `ci-ok`, không đụng cài đặt GitHub, không thêm việc vào
nhịp launchd (thêm là TQ-09).

**Giới hạn.** Chỉ chạy khi có phiên Claude mở trên máy (tối đa một lượt mỗi 20 phút), nên PR vẫn có thể đỏ tạm. Lượt trên `master` đỏ vì
thiếu máy không được chạy lại (chỉ xét PR đang mở).
