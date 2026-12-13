# 13/12/2026 — Bản OA ở vị trí «doi.org» của Unpaywall không được xét giấy phép cấp NXB ⇒ bài OA hợp lệ rơi xuống hàng chờ làn Chrome

## Hiện tượng
Bác sĩ yêu cầu «Giải quyết hết hàng chờ Chrome». Chạy tầng 2 Unpaywall (`gom_toan_van_dashboard.py --pmid … --unpaywall`) trên
32 bài dashboard còn trong hàng chờ làn Chrome (ngoài AUA cấm AI). Hai bài của NXB **đã đọc điều khoản** vẫn bị từ chối:
- PMID 40170209 — East Asian Arch Psychiatry, DOI 10.12809/eaap2507. Hong Kong Academy of Medicine Press có trong
  `GIAY_PHEP_MO_CAP_NXB` (CC BY-NC-ND, miền easap.asia, đọc 11/11/2026).
- PMID 42923524 — Am J Transl Res, DOI 10.62347/SMMI7857. e-Century có trong `GIAY_PHEP_MO_CAP_NXB` (CC BY-NC, miền e-century.us).

Cả hai báo: «chua_kiem: NXB chưa có trong DIEU_KHOAN_NXB/GIAY_PHEP_MO_CAP_NXB và bản OA không mang giấy phép mở». Bảng
`lan_chrome.py hang-cho` xếp chúng vào miền «chưa kiểm điều khoản».

## Nguyên nhân gốc
- Với bài Gold OA, Unpaywall thường ghi vị trí NXB chỉ là `https://doi.org/<DOI>`, không kèm `license`. Đo 13/12: EASAP,
  e-Century và MMWR (CDC) đều như vậy.
- `quyet_dinh_unpaywall` xét giấy phép cấp NXB **theo MIỀN của URL**. Đây là cố ý: bản ở kho khác không được hưởng giấy phép
  của NXB.
- Hệ quả: miền `doi.org` không bao giờ khớp miền của NXB nào, nên giấy phép cấp NXB không bao giờ áp dụng được cho vị trí
  doi.org.
- `vi_tri_oa_duoc_luu` đưa URL doi.org vào cổng nguyên dạng, không phân giải ra URL đích.

## Hiệu chỉnh
- `vi_tri_oa_duoc_luu(..., phan_giai_doi=...)` thay URL doi.org bằng URL đích **đã đăng ký** của DOI. Việc thay làm **trước**
  khi xét cổng và trước khi tải.
- Phân giải qua API handle của doi.org (`doc_toan_van_co_nguoi.tra_doi_dich`), không tải trang NXB.
- `tang_unpaywall` truyền bộ phân giải mặc định `_phan_giai_doi_mac_dinh`.
- Cổng **không nới**:
  - URL đích trên miền NXB «cấm» vẫn bị chặn và không bao giờ được mở.
  - URL đích trên miền lạ vẫn «chua_kiem».
  - Phân giải lỗi, rỗng hoặc không phải http(s) thì giữ doi.org, nên cổng đóng như cũ.

## Đánh giá lại sau sửa
- `tools/test_upw_vi_tri_doi_org_20261213.py`: 8 ca ngoại tuyến, kể cả dây chuyền thật `tang_unpaywall`.
- Kiểm đột biến 6/6 bị bắt:
  - bỏ thay URL;
  - bỏ truyền bộ phân giải ở dây chuyền;
  - bỏ kiểm scheme;
  - bỏ rào lỗi ở bộ phân giải mặc định;
  - bỏ rào lỗi ở chỗ gọi;
  - phân giải cả vị trí không phải doi.org.
- Chạy thật mã mới 13/12 12:30:
  - 40170209 → HTML 2740 từ (định danh: có DOI);
  - 42923524 → PDF 1624 KB (định danh: có DOI).
  - Cả hai qua cổng định danh và cổng toàn văn như mọi bản Unpaywall.

## Phòng tái diễn
Mọi bài Gold OA có vị trí NXB là doi.org (EASAP, e-Century, và NXB mới khi được thêm vào `GIAY_PHEP_MO_CAP_NXB`) nay đi dây
chuyền OA tự động, không còn xếp vào hàng chờ làn Chrome.

Cần bác sĩ kiểm chứng.
