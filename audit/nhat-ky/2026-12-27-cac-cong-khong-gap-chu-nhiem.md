# 27/12/2026 — Các cổng không gặp chủ nhiệm: hòm việc vẫn mời ký rời từng cổng

Bác sĩ (nguyên văn): «Tất cả phải qua điều phối tổng,điều phối tổng sẽ xử lí và chịu trách nhiệm trước chủ nhiệm đề tài;Các
cổng không gặp trực tiếp chủ nhiệm đề tài».

**Sót đo được.** Agent, nút xác thực và bản đồ 3D đã đổi theo, nhưng hòm việc vẫn sinh một dòng mời ký cho mỗi cổng, mỗi dòng một
lệnh trình ký. Lúc đổi không ai thấy, vì các dòng đó đang nằm dưới nhãn «⏳ chưa tới lượt»: chốt xong hai quyết định đang chờ là một
đề tài hiện lại ba dòng (G2, G2, G4).

**Nguyên nhân.** Tìm chỗ phải đổi theo những gì đang hiện trên màn hình, không theo các hàm sinh ra dòng mời ký.

**Sửa tại nguồn.** `quyet_dinh_cho.gop_moi_ky` đứng sau `hoan_dong_ky`: mỗi đề tài còn một dòng do điều phối tổng trình, lệnh chỉ để xem
(`ky_mot_lan.py`, không `--ky`), bước hiện tại là cổng thấp nhất. G2 là việc của Hội đồng Đạo đức, G8 là việc của người phản biện, nên hai
cổng này không mời chủ nhiệm ký. Hồ sơ nộp chưa dựng thì là việc của hệ. 14 đột biến đều bị bắt (`test_quyet_dinh_cho_20261226.py`, mục 3b).
