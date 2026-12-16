# GÓI QUYẾT ĐỊNH — Mở rộng lấp MỌI khoảng trống thực hành lâm sàng & nghiên cứu sau thí điểm T · 05/12/2026

> Lời bác sĩ (nguyên văn, 05/12/2026): «Giải quyết với tất cả khoảng trống cho thực hành lâm sàng và nghiên cứu y khoa» ·
> «Chỉ chạy API Claude khi các công cụ khác không thể thực hiện được tác vụ».
> Số đo từ trang vault `01 Chỉ mục/Dòng chảy chứng cứ.md` sinh lúc 18:53 ngày 05/12/2026: 117 chủ đề hiện hành · 3.615 mục · 874 mục «Áp dụng».
> Gói này bám NTD-00: đủ thông tin · tiêu chí rõ · đánh giá khách quan · xem xét tác động. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Thí điểm T đã chứng minh đường **trong phiên** chạy được với chi API 0 USD. Câu hỏi: lấp khoảng 2.900 đơn vị khoảng trống mức mục còn lại (K02/K03/K05/K10/K11/K15, kèm K01) bằng cách nào, theo thứ tự nào? Cụ thể: có mở **Workflow nhiều agent** để tăng tốc không (CLAUDE.md §0.6: phải hỏi bác sĩ trước)?

## 2. Căn cứ (đo sống 05/12/2026)

| Mã | Khoảng trống | Trước thí điểm | Sau thí điểm | Đường lấp |
|---|---|---|---|---|
| K02 | NC gốc/SR chưa có `rob`/`critical_appraisal` | 1.837/1.905 | **1.828** | 🤖 trong phiên |
| K03 | Mục áp dụng chưa khai `appraisalCompleteness` | 242/874 | **229** | 🤖 trong phiên |
| K05 | Chủ đề chưa có khối EtD | 27/117 | **26** | 🤖 trong phiên |
| K10 | Mục áp dụng từ nghiên cứu chưa có hiệu số | 32/122 | 32 | 🤖 trong phiên |
| K11 | Mục áp dụng chỉ có hiệu số tương đối | 88/874 | **83** | 🤖 trong phiên |
| K15 | Khuyến cáo/nhãn chưa kèm hiệu số của chứng cứ nền | 692/752 | 692 | 🤖 trong phiên (nặng nhất: phải tìm thử nghiệm nền) |
| K01 | Thiết kế ngoài bảng họ của cổng | 44/3.615 | 44 | 🤖 bản nối tiếp, chỉ sửa `design` |

**Thí điểm T:** 14/14 đơn vị qua `kiem`, 2 bản nối tiếp qua cổng `--online` PASS, bộ năm suy tim 5/5. Không đổi `decision`/`gradeLevel`.
- Công cụ: `tools/tham_dinh_trong_phien.py` (PR #634).
- Tốc độ đo được: 14 đơn vị trong một phiên, kể cả thời gian dựng công cụ. Không phải dựng nữa thì ước **20–30 đơn vị/phiên**.

**Chủ đề lấp trước (nhiều mục áp dụng thiếu nhất):**
- K03: SuyTim_TongHop (21), BenhMachMauNao_HopNhat (18), VKDT_TongHop (17), ViemGanB_DieuTri (15), DauDau_20261112 (10).
- K11: COPD_NguyCoTimPhoi (7), BenhMachMauNao_HopNhat (5), COPD_TimMachNoiTiet (5), SuyTim_TongHop (5).
- K10: MachMauNao_TiepCanTongQuat (7).

## 3. Lựa chọn

| Mã | Lựa chọn | Phạm vi · tốc độ | Chi phí |
|---|---|---|---|
| **P1** | Trong phiên, từng đợt theo chủ đề | Đợt 1 = mọi mục ÁP DỤNG (K03 229 + K11 83 + K10 32 + K05 26 ≈ **370 đơn vị** ≈ 13–19 phiên); đợt 2 = K02 còn lại ≈ 1.800; đợt 3 = K15 692 | 0 USD API; token của phiên |
| **P2** | P1 + **Workflow nhiều agent**, mỗi agent một chủ đề, mỗi làn ≤ 8 agent. Agent chỉ viết JSON nhận định; phiên chính chạy `kiem` rồi `ap-dung` | Đợt 1 ≈ 40 chủ đề ≈ 5 làn | Token phiên Claude Code tăng mạnh (ước thô 0,3–0,6 triệu token/agent; đo thật ở làn đầu); KHÔNG phải Claude API |
| **P2a** | P1 + **một làn Workflow thử 4 agent** (4 chủ đề đứng đầu K03) để đo token/chất lượng thật rồi trình lại | 4 chủ đề ≈ 70 đơn vị | Như P2 nhưng có trần 4 agent |
| **P3** | API Batch (Sonnet 5.5; giá hệ dùng để ước 2/10 USD mỗi triệu token vào/ra; Batch −50%) | Đợt 1 ≈ 15–90 USD; toàn bộ ≈ 120–740 USD (sàn đo thật 0,25 USD/việc) | **Bị loại theo lời dặn 05/12** vì P1/P2 làm được |
| **P4** | Hoãn | 0 | 0 |

## 4. Khuyến nghị của hệ

**P1 chạy ngay** (thuộc thẩm quyền máy, đúng lời dặn «giải quyết tất cả») **+ P2a**. P2a đo token và chất lượng thật của Workflow trên 4 chủ đề rồi mới quyết mở rộng. Lý do:
- Chỉ riêng P1 thì đợt 1 cần khoảng 15 phiên; toàn bộ hơn 100 phiên.
- Workflow chưa có số đo token thật trong hệ này. Theo §0.6 thì đo trước, không mở hàng loạt.

## 5. Hệ quả · đảo ngược · chi phí · hạn

- **Hệ quả:** mỗi đợt ghi BẢN NỐI TIẾP. Bản trước giữ nguyên. Mỗi mục mang cờ «Thẩm định máy trong phiên (ngày) — chưa qua người kiểm».
  - Mỗi bản phải qua `verify_dashboard.py --online`, rồi xuất bộ năm bằng `--khong-api`.
  - Sau mỗi đợt có một lượt `tham-dinh-dau-ra` chọn mẫu.
  - Ghi sổ cái (Cổng B) chỉ chạy khô.
- **Đảo ngược:** dùng lại bản trước (vẫn trên đĩa); vault là gương một chiều nên tự sinh lại. `decision`/`gradeLevel`/`gradeSource` không bao giờ bị đổi (`ap-dung` không chạm trường này).
- **Chi phí:** P1 0 USD API. P2/P2a tốn token phiên (đo ở P2a). P3 ước ở §3.
- **Hạn:** không có hạn cứng. Nên xong đợt 1 trước lượt cập nhật tháng 01/2027 để khỏi chồng phiên bản.

## 6. Lệnh ghi (mỗi đơn vị)

```
python3 tools/tham_dinh_trong_phien.py trich --dash <dashboard> --tep <toàn văn> --item ITEM-xx --cong-cu rob2|amstar2|agree2 [--k11]
python3 tools/tham_dinh_trong_phien.py kiem --dash <dashboard> --ket-qua <kq.json>
python3 tools/tham_dinh_trong_phien.py ap-dung --dash <dashboard> --ket-qua <kq.json> --ngay YYYYMMDD --ghi
python3 tools/xuat_goi_cap_nhat.py EBM-Dashboards/<bản nối tiếp>.html --online --khong-api
```

## 7. Các khoảng trống không ở mức mục — trạng thái và lệnh

| Mã | Trạng thái 05/12 | Việc tiếp |
|---|---|---|
| K04 rút bài 195/3.615 | 🤖 đang chạy `tools/so_xac_minh_nguon.py --vong 3` (2.873 DOI) | Đo lại vault sau lượt |
| K06 lệch giữa chủ đề 67/274 | Chỉ ĐẶT CẠNH (không đoán bên đúng) | Trang vault đã liệt kê; bác sĩ so |
| K07 thẻ trỏ bản cũ 31/117 | Nhóm A 8/10 đã ghi. **2 chủ đề lệch** (BenhMachMauNao_HopNhat_20261114, MachMauNao_DongMachCanh_20261114): +2 mới thay vì +3, vì mục «Hẹp ĐM cảnh không triệu chứng ≥70%: tái thông» đã có thẻ EVID-2026-4448 (nạp hôm nay từ BenhDMCanh_DuPhongDotQuy_20261114). Cập nhật tại chỗ, không đổi và biến mất khớp gói (33/17/0 · 26/5/0) | Duyệt ghi hai lệnh ở `GOI-QUYET-DINH-K07-…_20261205.md` dòng 174/178. Nhóm B (25 chủ đề) cần đọc §6 của gói K07 |
| K12 số nền 3/3 | Bảng `implementation/CHI-SO-TAC-DONG.md` (CI-1…CI-4), cột Baseline trống | Đếm nền 2 tuần đầu tại phòng khám (số liệu thật của đơn vị) rồi điền cột Baseline |
| K13 đề tài 25/25 | Khung đề xuất sẵn ở trang vault «Khoảng trống nghiên cứu» | Bác sĩ chốt đề tài, hệ chạy G0–G10 |
| K14 CAPA 2/2 | BTM: CAPA-20261203-01 đã xong mọi khắc phục/phòng ngừa, còn quyết G0/G3 mở lại hay ghi `ly_do_khong_mo` (chip «Phân loại lại G3…»). C1a: G0 mở theo CAPA, cần PI xác nhận G0-HUMAN-07 | `buoc_dang_mo.py --study <mã>` · `capa.py kiem --study <mã>` |

Cần bác sĩ kiểm chứng.
