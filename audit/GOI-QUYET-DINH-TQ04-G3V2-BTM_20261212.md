# Gói quyết định TQ-04 + xác nhận bảng G3 v2 — btm-dtd2-ngoai-tru-BVQY175 (12/12/2026)

Khắc phục #3 của CAPA-20261212-01 (QĐ-2 phương án (a), bác sĩ 12/12/2026). Máy đã làm xong phần của máy: bộ biến v2, công cụ dạng dài (yk PR #627), tài liệu đồng bộ. Gói này trình MỘT lần hai việc thuộc thẩm quyền chủ nhiệm/thống kê viên: (1) duyệt công thức biến phái sinh (TQ-04); (2) xác nhận bảng bộ biến G3 v2 (PI). Sau hai việc này máy khoá G3 v2 bằng `so_khoa.py chup --ghi`.

## 1. Câu hỏi

Chủ nhiệm có duyệt 14 công thức biến phái sinh dưới đây và xác nhận bảng `G3_BO_BIEN_SO_btm-dtd2-ngoai-tru-BVQY175.md` bản máy soạn v2 không?

## 2. Căn cứ

- QĐ-2 (a): ghi mọi kết quả creatinin/UACR năm 2026 dạng dài; thêm mã giả danh bác sĩ phụ trách chính. Sổ `exports/btm-dtd2-ngoai-tru-BVQY175/hoi_dong_khoa_hoc/QUYET_DINH_CHU_NHIEM_HDKH_20261212.md`.
- Công cụ: `tools/bien_phai_sinh.py` hiểu nhóm lặp (`lap_k «1-creat»`, `ho(…, 1, "creat")`). Bộ máy tính mọi kết quả, không còn trần 6 ô creatinin, 4 ô UACR.
- Kiểm máy (mã worktree #627 chạy trên dữ liệu thật): ma trận mục tiêu–biến ĐẠT, 0 vấn đề. Gói CVI: 44 trường + 18 biến phái sinh, đọc được bằng `pha_phat_trien_cong_cu.py cvi`.

## 3. Nội dung cần duyệt

### 3a. Tám công thức đổi theo QĐ-2 — dấu cũ HẾT HIỆU LỰC

Logic KHÔNG đổi. Chỉ đổi cận trên của dãy kết quả: cố định 6 (creatinin) hoặc 4 (UACR) ⇒ mọi kết quả của nhóm lặp «creat»/«uacr».

| Biến | Nhãn | Thay đổi | Dấu mới |
|---|---|---|---|
| `egfr_k` | eGFR tại từng kết quả creatinin | `lap_k` «1-6» ⇒ «1-creat»; công thức giữ nguyên `ckd_epi_2021(…)` | `e80e411d183a` |
| `uacr_mg_g_k` | UACR đổi về mg/g tại từng kết quả | `lap_k` «1-4» ⇒ «1-uacr»; công thức giữ nguyên | `424c866c084c` |
| `egfr_cuoi` | eGFR của kết quả creatinin gần nhất | `ho(…, 1, 6)` ⇒ `ho(…, 1, "creat")` | `25f0cbf5d91c` |
| `nhom_a` | Nhóm albumin niệu theo KDIGO | `ho(…, 1, 4)` ⇒ `ho(…, 1, "uacr")` | `05b0d917cefa` |
| `egfr_thap_xn` | eGFR dưới 60 đã xác nhận (2 lần cách ≥ 90 ngày) | `ho(…, 1, 6)` ⇒ `ho(…, 1, "creat")` | `fff8f0eabb49` |
| `alb_xn` | Albumin niệu đã xác nhận (2 lần cách ≥ 90 ngày) | `ho(…, 1, 4)` ⇒ `ho(…, 1, "uacr")` | `decf9409d338` |
| `phan_loai_btm` | Phân loại bệnh thận mạn theo xét nghiệm | cả hai họ creat/uacr sang nhóm lặp | `252c36945a7c` |
| `chi_dinh_raasi_1lan` | Chỉ định ACEi/ARB — albumin niệu một lần | `ho(…, 1, 4)` ⇒ `ho(…, 1, "uacr")` | `481cc4f001d5` |

### 3b. Sáu công thức chưa từng được duyệt (có từ v1)

Đây là các biến cho phân tích độ nhạy và nhóm nhỏ. Công thức không đổi trong v2.

| Biến | Nhãn | Công thức | Dấu |
|---|---|---|---|
| `chi_dinh_raasi_alb` | Chỉ định ACEi/ARB — albumin niệu xác nhận, không đòi tăng huyết áp | `alb_xn == 1` | `a5228b8ec929` |
| `dn11_kham_cuoi_dtd` | Quần thể ĐN11 — lượt khám cuối có ít nhất một nhóm thuốc hạ glucose | `so_nhom_ha_glucose >= 1` | `48e52370afa5` |
| `nhom_doi_tuong_2` | Nhóm đối tượng 2 mức (quân nhân / khác) | `nhom(nhom_doi_tuong, [2], [1, 2])` | `5bd3e782b060` |
| `phong_kham_2` | Nhóm phòng khám theo dõi chính 2 mức (nội tiết / khác) | `nhom(phong_kham_chinh, [2], [1, 2])` | `584d276b7e21` |
| `dung_raasi_nd` | Đang dùng ACEi/ARB — tính cả thuốc ngoài đơn | `trong(raasi, [1, 2, 3]) or thuoc_ngoai_don___1 == 1` | `fc6e4b3ccbff` |
| `dung_sglt2i_nd` | Đang dùng SGLT2i — tính cả thuốc ngoài đơn | `thuoc_ha_glucose___4 == 1 or thuoc_ngoai_don___2 == 1` | `200e32f2ae92` |

### 3c. Bảng bộ biến G3 v2

- 62 trường nhập trong 7 biểu mẫu, gồm hai form lặp `ket_qua_creat` (creat_ngay, creat_gt) và `ket_qua_uacr` (uacr_ngay, uacr_gt).
- Thêm `ma_bs_chinh`. Ma trận gán vai trò «cụm» cho trường này ở MT3. Cách ước lượng sai số chuẩn chốt ở SAP G4 theo QĐ-3.
- `phong_kham_chinh` = nhóm phòng (QĐ-4).
- 40 biến phái sinh.
- Dấu nội dung bảng: `83ac4cad3627cbaf` (máy soạn 12/12/2026; đo lại bằng lệnh ở mục 8; bảng đổi ⇒ dấu đổi ⇒ phải đọc lại).
- Giả lập trên bản sao (không đụng `study_meta.json` thật): sau khi thay bảng mà PI chưa xác nhận, `doi_chieu_bien_de_cuong` báo 38 biến phái sinh «ngoài bộ biến đã duyệt» (V5). Lý do: bảng máy soạn chưa phải nguồn người duyệt. Giả lập PI xác nhận ⇒ còn 0 lệch, 2 mục «cần xem» cho PI đọc: đặt cạnh định nghĩa với công thức của hai trường máy tự tính `du_tieu_chuan` và `bmi`.

## 4. Lựa chọn

- (a) Duyệt cả 14 công thức và xác nhận bảng v2.
- (b) Duyệt 8 công thức ở 3a và xác nhận bảng. Sáu công thức ở 3b để lại tới G4.
- (c) Không duyệt. Ghi rõ biến nào và lý do. Máy sửa tại nguồn rồi trình lại.
- (d) Hoãn.

## 5. Khuyến nghị

(a). Tám công thức ở 3a chỉ đổi cận trên của dãy kết quả, đúng QĐ-2. Sáu công thức ở 3b ngắn, không phụ thuộc nhóm lặp; duyệt luôn để G4/G6 không phải trình lại.

## 6. Hệ quả

- Duyệt xong và PI xác nhận bảng ⇒ máy chạy `so_khoa.py chup --ghi` khoá G3 v2. v1 vẫn giữ ở `qms/luu_tru/G3/v1`.
- Sau đó G2 sinh lại theo thứ tự đã chọn (bác sĩ: «Thứ tự G3 v2 chọn (a) làm trước khi G2 khoá»).
- Chưa duyệt ⇒ G3 chưa khoá ⇒ G2 chưa sinh lại. Phân tích dừng ở mọi biến chưa duyệt.

## 7. Đảo ngược và chi phí

- Duyệt ghi một chuỗi «VAI:tham chiếu:ngày:dấu» vào cột `nguoi_duyet`. Sửa công thức sau đó ⇒ dấu đổi ⇒ hết hiệu lực tự động.
- Không tốn API.

## 8. Hạn và lệnh ghi

Hạn: trước khi gửi phiếu chấm CVI (QĐ-1 lùi nộp tới khi CVI chấm xong).

Lệnh chủ nhiệm/thống kê viên TỰ chạy trong `medical-ebm-automation/`. Agent không ghi cột `nguoi_duyet` và không ghi `gate_params.G3.bo_bien_so_duyet`.

1. Duyệt công thức. Chạy khô trước, rồi thêm `--ap-dung`:

   `python3 tools/bien_phai_sinh.py duyet --study btm-dtd2-ngoai-tru-BVQY175 --vai PI --tham-chieu PI-BTM-01 --bien egfr_k,uacr_mg_g_k,egfr_cuoi,nhom_a,egfr_thap_xn,alb_xn,phan_loai_btm,chi_dinh_raasi_1lan,chi_dinh_raasi_alb,dn11_kham_cuoi_dtd,nhom_doi_tuong_2,phong_kham_2,dung_raasi_nd,dung_sglt2i_nd`

2. Xác nhận bảng: ghi `study_meta.json → gate_params.G3.bo_bien_so_duyet = {"reviewed_at": "<ISO-8601, giờ đã qua>", "dau_van_tay": "83ac4cad3627cbaf"}`. Dấu bảng in bởi `python3 tools/bang_bien_g3.py trang-thai --study btm-dtd2-ngoai-tru-BVQY175`.

## 9. Quyết định

- Lời bác sĩ (nguyên văn, chat 12/12/2026 ~19:25): «Phướng án a và gộp khi xanh».
- Nghĩa: chọn (a) — duyệt cả 14 công thức ở 3a + 3b và xác nhận bảng G3 v2 dấu `83ac4cad3627cbaf`; gộp PR dữ liệu yk #628 khi CI xanh.
- Gắn với: gói này trước khi thêm mục 9 (sha256 `e1b29def2cbe51d1…`) · bảng G3 dấu `83ac4cad3627cbaf` · 14 dấu công thức ở 3a/3b. Một trong các đối tượng đổi ⇒ quyết định hết hiệu lực, trình lại.
- Ghi vào hệ: bác sĩ (vai PI) TỰ chạy hai lệnh ở mục 8 — agent không ghi cột `nguoi_duyet` và không ghi `gate_params`. Chạy khô lệnh 1 lúc 19:20: đúng 14 biến, đúng 14 dấu ở trên.

## 10. Đính chính sau duyệt (12/12/2026 ~20:10)

- Bác sĩ đã chạy cả hai lệnh lúc 19:54: 14 công thức DA_DUYET (198 dòng kể cả bản lặp k); bảng G3 DA_DUYET dấu `83ac4cad3627cbaf`.
- **Gói này thiếu một hệ quả:** bảng máy soạn v2 ĐÃ BỎ MẤT phần người soạn của bảng v1 đã duyệt — bốn cột «Nhóm · Vai trò · Mã chuẩn · Lý do» của từng trường, mục «Quy tắc trích chung», «Vai trò biến ở MT3 và lưu ý cho G4», «Kiểm chống thiếu và chống thừa», «Bảng ánh xạ tên xét nghiệm trên eHospital» (còn ô chủ nhiệm điền), «Danh mục mã dùng để trích» (Phụ lục E) và «Điểm cần chủ nhiệm quyết» (B1–B10). Mục 3c không nói điều này ⇒ trụ «đủ thông tin» của NTD-00 chưa đạt khi trình.
- Lộ ra ở CI PR #628: `test_xlsx_bo_bien_that_khop_nguon_tung_o[btm…]` đỏ; đo lại sau khi duyệt, `sinh_bo_bien_xlsx` vẫn từ chối (bảng thiếu bốn cột, thiếu hai mục).
- Nguyên nhân gốc và sửa tại nguồn: PR yk #629 — bảng máy soạn kế thừa NGUYÊN VĂN phần người soạn từ bản lưu bất biến v1 (19 test, 9/9 đột biến). Thử trên bản sao: bảng mới 312 dòng, xlsx dựng được 0 lỗi.
- Hệ quả cho quyết định ở mục 9: **14 công thức giữ nguyên hiệu lực** (dấu công thức không đổi). **Xác nhận bảng phải làm lại** — bảng sinh lại có nội dung khác ⇒ dấu khác. Trình tự: PI gỡ xác nhận cũ ⇒ máy soạn lại bảng có phần kế thừa ⇒ PI đọc (nhất là mục kế thừa: B1 «6 ô» đã bị QĐ-2 thay, B6 đã bị QĐ-4 thay; `ma_bs_chinh` chưa có Nhóm/Vai trò/Mã chuẩn/Lý do) ⇒ PI xác nhận dấu mới.

## 11. Bảng G3 soạn lại có phần kế thừa — trình PI duyệt lại (12/12/2026 20:22)

- PI đã gỡ xác nhận cũ (dấu `83ac4cad3627cbaf`, reviewed_at 19:54:41). Bảng soạn lại bằng mã của PR yk #629; bản trước ở scratchpad g3v2/truoc_ke_thua.
- **Dấu nội dung mới: `29bb92a0d611b088`** · 310 dòng · bản Word dựng lại. Kiểm: trạng thái CHUA_DUYET (máy soạn); bộ sinh xlsx dựng đủ 5 trang tính, 0 lỗi (chạy không đòi duyệt).
- Mục 1–6 do máy sinh từ bộ biến v2; mục 2 có thêm bốn cột Nhóm · Vai trò · Mã chuẩn · Lý do lấy từ v1. Mục 7–14 chép NGUYÊN VĂN bảng v1 (SHA-256 974e057a…): ghi chú duyệt, quy tắc trích, vai trò biến MT3, kiểm thiếu/thừa, ánh xạ tên xét nghiệm eHospital, Phụ lục E mã, điểm B1–B10.
- **Điểm PI cần đọc:** (1) bốn trường dạng dài `creat_ngay`, `creat_gt`, `uacr_ngay`, `uacr_gt` mang bốn cột của ô 1 ở v1; (2) `ma_bs_chinh` bốn cột để «—» — vai trò đã ghi ở QĐ-2 (F05a) và ma trận (biến cụm, MT3); để nguyên không chặn xlsx; (3) mục 14 dòng B1 «6 ô creatinin, 4 ô UACR» đã được QĐ-2 (dạng dài) thay; dòng B6 «phòng có nhiều lượt nhất» đã được QĐ-4 (nhóm phòng) thay — hai dòng giữ nguyên văn như lịch sử, quyết định hiện hành nằm ở sổ QUYET_DINH_CHU_NHIEM_HDKH_20261212.md; (4) mục 12 còn ô [CẦN CHỦ NHIỆM ĐIỀN] như ở v1 (điền cùng quy trình trích, không chặn duyệt bảng).
- PI sửa tay bảng ⇒ dấu đổi ⇒ lệnh xác nhận phải dùng dấu mới (`bang_bien_g3.py trang-thai`).

Cần bác sĩ kiểm chứng.
