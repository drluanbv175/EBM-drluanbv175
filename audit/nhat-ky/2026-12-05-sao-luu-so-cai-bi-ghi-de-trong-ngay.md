# 05/12/2026 — Bản sao lưu sổ cái trước khi ghi bị ghi đè khi chạy nhiều lệnh nạp cùng ngày

**Bối cảnh.** Bác sĩ duyệt nguyên văn ngày 05/12/2026: «duyệt K07 A» — nạp nối tiếp 10 chủ đề sạch vào sổ cái EBM_MASTER
(Cổng B). Máy chạy tuần tự 8 lệnh `ingest_dashboard.py … --noi-tiep --ap-dung --today 2026-12-05`; mỗi lệnh chạy khô lại và so
với gói quyết định trước khi ghi.

## Nguyên nhân gốc

Cầu nạp sao lưu sổ cái trước mỗi lần ghi vào `BACKUPS/EBM_MASTER_<ngày>_<nhãn>.json`. Tên tệp chỉ gồm ngày và nhãn
(`pre-noi-tiep` hoặc `pre-ingest`), nên lần ghi thứ hai trong cùng ngày ĐÈ lên bản của lần đầu.

Sau loạt 8 lệnh, `EBM_MASTER_20261205_pre-noi-tiep.json` chỉ còn trạng thái trước lần ghi CUỐI (băm `71f33ce6e1941fcb`).
Trạng thái trước cả loạt (băm `c6a1499fad5887db`) đã mất khỏi `BACKUPS/`. Gói quyết định hứa «đảo ngược: phục hồi từ
`EBM_MASTER/BACKUPS/`», nên đường đảo ngược của Cổng B đã hỏng âm thầm.

Lần này trạng thái trước loạt được cứu nhờ một bản chép tay ở thư mục tạm, chép lúc chẩn đoán một chỗ lệch khác. Bản đó đã lưu
vào `BACKUPS/EBM_MASTER_20261205_truoc-k07-nhom-a.json`. Nhờ vậy không mất dữ liệu.

Chỗ yếu của quy trình: test cũ chỉ kiểm «có tệp sao lưu». Không test nào chạy hai lần ghi cùng ngày rồi đối chiếu nội dung bản
sao lưu với sổ trước loạt.

## Cách vá

- `sync/ebm-master-tools/ingest_dashboard.py`: hàm mới `ten_sao_luu_khong_de`.
  - Tên gốc chưa có thì dùng tên gốc.
  - Tên gốc đã có thì thêm hậu tố «-2», «-3»…; nhãn khác nhau đếm riêng.
  - Không bao giờ ghi đè.
- Cầu nạp in tên tệp sao lưu sau mỗi lần ghi, để người chạy biết chính xác đường đảo ngược.
- Lần ghi đầu trong ngày giữ nguyên tên cũ, nên mọi chỗ đang tra tên đó vẫn đúng.

## Kiểm hồi quy

- `tools/test_ingest_sao_luu_khong_de_20261205.py` gồm 3 test:
  - nạp thường hai lần cùng ngày;
  - chuỗi `--noi-tiep --ap-dung` cùng ngày;
  - đếm hậu tố.

  Mỗi test đối chiếu NỘI DUNG từng bản sao lưu với sổ ngay trước lần ghi tương ứng.
- Đột biến 5 luật, bị bắt 5/5, phục hồi thì xanh:
  - luôn dùng tên gốc;
  - hậu tố không kiểm tồn tại;
  - bỏ dùng hàm mới;
  - không in tên;
  - hậu tố bắt đầu sai.
- Test cũ của cầu nạp (`test_ingest_ngay_mac_dinh_20261103`, `test_ingest_noi_tiep_20261018`, `test_dong_bo_cong_cu_hub_20261018`)
  vẫn đạt.
