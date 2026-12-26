# Gói trình bác sĩ để ở kho riêng

Từ 26/12/2026, mười ba tệp dưới đây không còn nằm ở repo công khai, vì chúng chép nguyên văn những đoạn dài của hồ sơ hai
đề tài thật (bác sĩ 23/12/2026: «Đồng ý, tạo kho riêng»). Nội dung không sửa một chữ: đây là những gói bác sĩ đã đọc và
quyết định, có gói mang băm trong sổ duyệt.

Nơi đọc:

- Trên máy: đúng đường dẫn cũ trong cây chính (OneDrive). `.gitignore` nêu đích danh từng tệp nên `tools/tu_keo_repo.py`
  để chúng ở lại trên đĩa khi kéo bản mới.
- Kho riêng tư: nhánh `goc`, cùng đường dẫn. Lấy lại một tệp lỡ mất, chạy ở gốc repo này:
  `git --git-dir ~/.ebm-git/ho-so-de-tai.git show goc:audit/<tệp> > audit/<tệp>`

Mọi con trỏ cũ tới các tệp này (nhật ký, tài liệu khoá cổng, sổ khoá hệ thống ở repo y khoa) vẫn đúng đường dẫn; bảng này
là nơi đối chiếu băm.

| Tệp | Nội dung | sha256 |
|---|---|---|
| `audit/GOI-DUYET-COMET-G0-HAI-DE-TAI_20261210.md` | Gói duyệt bộ kết cục cốt lõi (COMET) ở G0 của hai đề tài | `8863f357b2d3d8a8c6d7b67e381f4afa3a6800a6a776e80805fd28bbed4292bd` |
| `audit/GOI-KY-CONG-VA-KHOA-HE-THONG_20261214.md` | Gói ký các cổng của hai đề tài và khoá hệ thống v2 | `449287a4fad45196efd96f5d03c144dbe3085e4484f9dd318671f1baa9c77c1b` |
| `audit/GOI-QUYET-DINH-DOT-CHUAN-HIEU-LUC-TIEN-CUU_20261216.md` | Chốt nội dung G0 trước khi khoá; sổ đợt chuẩn; hiệu lực của chuẩn mới | `aada00c9f7e5f1d991a25bea233b7d5b64fb94e23421118eb515022c4e74c947` |
| `audit/GOI-QUYET-DINH-HDKH-BTM-SAU-VONG-KIN_20261212.md` | BTM: quyết định sau vòng kín của Hội đồng Khoa học máy | `d8785b35adda6bb2687d767b222e9c5180bd2d6419d8f37cd86763c4059f7d33` |
| `audit/GOI-QUYET-DINH-LOI-RA-KHOA_20261214.md` | Lối ra của khoá cổng, khoá đề tài và khoá hệ thống | `b89aa2042426e64df388465067adc5940e1eefb1c35738fabae754994a5211c6` |
| `audit/GOI-QUYET-DINH-RUT-GON-DAT-VAN-DE_20261214.md` | Rút gọn phần đặt vấn đề của hai đề cương nộp Hội đồng | `7f2462807b853f3228cf85c8ba0adb4fe00024acfa1f0acf80ce4bf5ee90e3e2` |
| `audit/GOI-QUYET-DINH-TQ04-G3V2-BTM_20261212.md` | BTM: quyết định TQ-04 và bảng G3 v2 | `647abbb1cd11b9499b85ab69bd855a89a0e32ac4dae6373ed76ae991ce36c03a` |
| `audit/GOI-QUYET-DINH_20261202.md` | Gói quyết định của bác sĩ ngày 02/12/2026 | `6880ef212437498a3eb61ce63ca5eeb7bb4b1c2a59a81b1b20091152c13e8903` |
| `audit/KHOA-CONG-G0-HAI-DE-TAI_20261208.md` | Hoàn thiện và khoá cổng G0 của hai đề tài | `66bbf58150e7d353999aba886b2955651385282b34dfb1ab1c8e14a884bc4746` |
| `audit/NGUYEN-TAC-DUYET_DU-THAO_20261201.md` | Bản dự thảo bộ nguyên tắc duyệt; băm ghi ở `sync/nguyen-tac-duyet.json` | `5382a629a7250e55acef18460ad25e75a8d22b98baeec53b200d266da486c085` |
| `audit/goi-quyet-dinh-20261202/b15_g3_dong_bo_btm.py` | Kịch bản ghi của gói 02/12/2026, mục B15 | `fafeb4daf4c21f0fb9672f2c847c1ed0f090357bfa73443be6dac7e0c281c1d7` |
| `audit/goi-quyet-dinh-20261202/b6_ten_hoi_dong_btm.py` | Kịch bản ghi của gói 02/12/2026, mục B6 | `037040050a2f46a62cfc987de70183a52f9473ff4825b8f99c92918995dbc7b3` |
| `audit/goi-quyet-dinh-20261202/sap_btm_sua_nhap_11.py` | Kịch bản ghi của gói 02/12/2026, bản sửa nháp 11 của SAP BTM | `a2ec9be367944f3ee003cd7440a416600cd056a39e1464f05665ae5acb8e1203` |

Lịch sử cũ của repo công khai trên GitHub vẫn còn các bản này. Xoá hẳn khỏi lịch sử là một quyết định riêng của bác sĩ.
