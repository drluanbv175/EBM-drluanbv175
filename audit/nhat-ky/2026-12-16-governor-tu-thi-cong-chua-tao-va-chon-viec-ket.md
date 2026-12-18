# 16/12/2026 — Vòng tự thi công Governor không chạy: tác vụ chưa tạo bị cảm biến xếp ⚪, bộ chọn kẹt ở việc repo gốc

**Triệu chứng.** Đánh giá hệ nghiên cứu 16/12 ghi «Governor chỉ đo (thiếu tác vụ tự thi công)». Cảm biến lịch nền in
«⚪ ebm-governor-tu-thi-cong: máy này không có bản chạy của tác vụ … — Cloud/bản sao trần/máy không chạy lịch».
Vòng YC-12 được bác sĩ duyệt 12/12/2026 («Duyệt cả ba»), thử 12/12/2026 → 09/01/2027, kỳ đầu 13/12. Đến 16/12 vòng chưa
chạy lượt nào, mà không chốt nào báo đỏ.

## Đo sống 16/12/2026

- `list_scheduled_tasks`: 7 tác vụ trên máy, KHÔNG có `ebm-governor-tu-thi-cong`. Không có thư mục
  `~/.claude/scheduled-tasks/ebm-governor-tu-thi-cong`, cũng không có `state/governor-tu-thi-cong.log`.
- Phần máy đã sẵn: SKILL nguồn git đủ, `quyen_lich_nen.py --tac-vu ebm-governor-tu-thi-cong` 🟢 (mã 0), lệnh
  `governor_nghien_cuu.py tu-thi-cong` có trên cây y khoa (#618 đã gộp 12/12), hiến chương khai `nhip.tu_thi_cong` với lời
  duyệt nguyên văn. Chỉ thiếu tác vụ trong app. Hiến chương ghi «tác vụ lịch trên máy bác sĩ do bác sĩ bật» ⇒ thuộc TQ-09.
- Chạy khô `tu-thi-cong`: chọn GS-02 (bản sao agent lệch nguồn), lệnh `python3 ../tools/dong_bo_agent_y_khoa.py`. Đây là
  việc hệ DUY NHẤT `lop-he` trả về.

## Nguyên nhân gốc

1. **Cảm biến (gốc).** Nhánh «không log, không bản chạy» của `kiem_lich_nen.kiem()` (14/11) luôn ra ⚪ «máy không chạy
   lịch», kể cả trên chính máy đang chạy các tác vụ anh em đã khai. Ghi chú sổ kỳ vọng viết «chưa bật thì cảm biến báo kỳ
   lỡ», nhưng mã không làm vậy. Hòm việc xếp mục này vào ⚪ «chưa đo được», nên không có việc 👤 nào nhắc tạo tác vụ.
2. **Bộ chọn việc (y khoa).** `chon_viec_tu_thi_cong` không biết rào «phần sửa nằm ở REPO GỐC ⇒ không thi công» của SKILL
   bước 4. Nó chọn GS-02 (lệnh `../tools/…`), tác nhân sẽ từ chối, và vì «mỗi lượt tối đa một việc» nên mọi việc xếp sau
   bị «để lượt sau» mãi. Kể cả khi tác vụ được tạo, vòng vẫn kẹt.
3. **Lượt Governor tuần 13/12 không trọn** — đã vá trước đó (gốc #792, bác sĩ đổi Folder 16/12 06:38; lượt bù 16/12 06:43
  mã 1). Mức 🟠 của kỳ 13/12 GIỮ có chủ ý (test 14/11 `…van_cam_va_noi_ca_hai`: lượt bù có thể là chạy tay). Chỉ lời bị sai:
  thông điệp không nói lượt bù đã trọn.

## Cách vá

- Gốc `tools/kiem_lich_nen.py`: không log, không bản chạy, NHƯNG có bản chạy hoặc mục sổ app của ít nhất một tác vụ ANH EM
  khai trong cùng sổ ⇒ mức 🔴 «thieu_tac_vu» (chưa tạo/đã xoá; máy không tự tạo — TQ-09). Không có anh em đã khai ⇒ vẫn ⚪
  như thiết kế 14/11 (test `test_may_khong_chay_lich_thieu_log_van_khong_do` giữ nguyên). Lượt không trọn có lượt bù TRỌN
  trước kỳ kế ⇒ vẫn 🟠, lời nói rõ «lượt bù đã TRỌN … KHÔNG cần Run now lại; tự hết khi kỳ kế trọn ĐÚNG HẸN».
- Gốc `tools/tu_de_xuat_viec.py`: mức «thieu_tac_vu» ⇒ việc 👤 (TQ-09) kèm đường SKILL, không phải 🛎 «Run now».
- Gốc SKILL `ebm-governor-tu-thi-cong`: chốt «thư mục làm việc sai ⇒ dừng» như Governor tuần; đọc `ngoai_vong` của phiếu
  vào báo cáo cuối (không vào alerts); tách rào repo gốc (🤖 báo cáo) khỏi rào vùng cần duyệt (👤 alerts).
- Y khoa `governor_nghien_cuu.py` (PR drluanbv175/medical-ebm-automation#684, TD-20261216-v1-50): việc có lệnh `../`
  ⇒ `ngoai_vong` (không chọn, không 👤, không chiếm suất); `.claude/hooks/` vào vùng cấm.
- Tạo tác vụ trong app: gói quyết định `audit/GOI-QUYET-DINH-TAO-TAC-VU-TU-THI-CONG-GOVERNOR_20261216.md` (TQ-09, không commit
  theo lệ audit).

## Kiểm hồi quy

- Gốc: 11 test mới `tools/test_kiem_lich_nen_chua_tao_20261216.py`; 881 test lịch nền/hòm việc/Governor xanh; đột biến tay
  9/9 bị bắt (nhánh anh em, sổ app, ngoài sổ, mức 🔴, lời chưa tạo, hòm việc TQ-09, lời đã bù, bù phải trọn, bù trước kỳ kế).
- Y khoa: 17 test mới; 140 test Governor xanh; đột biến 6/6 mới + 3/3 YC-12 cũ bị bắt.
- Đo trên log thật sau vá (16/12): 🔴 «thieu_tac_vu» ebm-governor-tu-thi-cong kỳ 13/12 20:30. Governor tuần kỳ 13/12 vẫn 🟠
  với lời «lượt bù 16/12 06:43 đã TRỌN (mã 1)». Không còn ⚪ «máy không chạy lịch» cho tác vụ đã duyệt.

**Bài học.** Khi «không đo được» xuất hiện trên chính máy có đủ nguyên liệu để đo (ở đây: các tác vụ anh em đang chạy), đó
là gãy âm thầm, không phải ⚪. Rào của tác nhân (SKILL) phải có bản sao ở bộ chọn tất định. Nếu không, bộ chọn trao việc mà
tác nhân chắc chắn từ chối, và vòng đứng yên.
