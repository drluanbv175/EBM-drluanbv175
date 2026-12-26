# 26/12/2026 — Đóng phiếu CAPA thì hòm việc mời trả tiền đọc lại một đề cương còn sắp đổi

**Hiện tượng.** Một đề tài đóng phiếu CAPA cuối cùng trong khi một gói sửa đề cương còn chờ bác sĩ duyệt. Dòng mời gọi Claude API đọc
lại đề cương (kiểm trích dẫn, phản biện máy, bình duyệt độc lập) sẽ hiện lại ngay.

**Nguyên nhân.** Cảm biến kiểm máy chỉ coi «đề cương đang sửa» là còn phiếu CAPA mở. Cảm biến bình duyệt độc lập không xét điều kiện
nào. Không cảm biến nào biết sổ quyết định chờ, nơi ghi các câu mà bác sĩ đồng ý là sẽ mở khâu ra sửa.

**Hệ quả nếu để nguyên.** Trả tiền cho một lượt đọc trên bản sắp cũ, rồi phải trả lần nữa sau khi khoá lại.

**Sửa.** `tools/quyet_dinh_cho.py::hoan_dong_chi_api`: đề tài còn câu có `cham_khau` hoặc còn phiếu CAPA mở thì mọi dòng mời chi gộp
thành một dòng ⏳ nêu đúng thứ còn chờ; hết chờ thì dòng mời tự hiện lại. Phiếu CAPA không đọc được thì giữ nguyên dòng.

**Chốt giữ.** `tools/test_quyet_dinh_cho_20261226.py` mục 4: dòng thử do chính hai cảm biến sinh ra, nên đổi khuôn câu ở đó thì phép
thử đỏ. Tám đột biến đều bị bắt.

**Bổ sung 27/12/2026.** Hòm việc sinh lại bằng bản đã gộp vẫn mời họp Hội đồng Khoa học cho cùng đề tài: đó là dòng của Research
Governor nên khuôn câu cũ không nhận ra. Nay dòng này cũng chờ, chỉ khi nó là việc duy nhất của nhóm; nhóm còn việc khác của bác sĩ
thì giữ nguyên để không che việc đó.
