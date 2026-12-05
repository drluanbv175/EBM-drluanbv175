# 05/12/2026 — Công cụ đo, hòm việc và CAPA chưa tôn trọng khâu đang mở (kiểm toán hệ nghiên cứu, việc M1–M4)

**Nguồn:** báo cáo kiểm toán toàn hệ nghiên cứu 05/12/2026 (`BAO-CAO-DANH-GIA-HE-NGHIEN-CUU_20261205.md`, worktree
phiên kiểm toán). Bác sĩ yêu cầu «Làm tiếp tục các bước đề xuất nâng cấp». Bốn khoảng hở cùng một gốc: NGUYÊN TẮC TỔNG
(a) «sửa tại nguồn khâu đang mở → kiểm → khoá → mới sinh lại khâu sau» và P-13 (bác sĩ 03/12/2026, nguyên văn «Một cổng
đã khóa không bao giờ bị chỉnh sửa trực tiếp; nó chỉ được thay thế bằng một phiên bản mới thông qua quy trình thay đổi
có kiểm soát.») có ở `buoc_dang_mo` và `so_khoa`, nhưng các công cụ đọc kết quả của chúng chưa tôn trọng.

## Nguyên nhân gốc

Luật «khâu đang mở» được thi hành ở nơi SINH (cổng, sổ khoá) nhưng không được dạy cho nơi ĐỌC (đo nhất quán, hòm việc,
vòng đời CAPA). Mỗi nơi đọc tự suy lại trạng thái theo cách riêng ⇒ lệch nhau.

| Việc | Repo | Triệu chứng đo được | Hậu quả |
|---|---|---|---|
| M1 | y khoa | `nhat_quan_xuyen_cong` báo lệch cứng ở khâu SAU khâu đang mở như việc phải làm ngay (vd BTM: SAP G4 chưa có hợp đồng khi G1 đang mở) | mời sửa khâu sau trước khâu gốc — đúng điều (a) cấm |
| M2 | gốc | `tu_de_xuat_viec` ghi mọi «VỠ KHOÁ» là 👤 «mở lại bước đã khoá là quyền bác sĩ» | trái danh mục thẩm quyền ĐÓNG TQ-01…15 (NTD-01); NTD-01 dán thêm «[ngoài danh mục — hệ làm]» ⇒ hai nhãn ngược nhau trên một dòng |
| M3 | gốc | dòng «C1a: G0 chờ PI chốt» viết cứng, căn cứ là đường dẫn khuôn ngoặc nhọn | mời PI chốt G0 đang MỞ CÓ KIỂM SOÁT bởi CAPA-20261203-01; căn cứ không mở được (NTD-00 «đủ thông tin») |
| M4 | y khoa | CAPA-20261203-01 (BTM) khai `khau_phai_mo_lai` G0, G1, G3 nhưng vết chỉ có MO_KHOA cho G1 | `_khau_con_mo` chỉ nhìn khâu ĐANG mở ⇒ CAPA tới được đánh giá hiệu lực/đóng mà phiên bản cũ nằm nguyên |

## Đã sửa (tại nguồn)

- **M1 (y khoa):** `nhat_quan_xuyen_cong.gan_cho_khau_mo` gắn `cho_khau_mo` cho trục có hành động chỉ khi MỌI cổng nguồn
  thật đều ở vị trí «chưa tới lượt» theo `buoc_dang_mo`; không đổi mức đo, tổng hay G10. `kiem_chi_tiet_he_nghien_cuu`
  hiện trục đó là ⏸ TRẮNG kèm lệnh `buoc_dang_mo`; Research Governor chuyển nó sang `cho_toi_luot` và truyền vị trí khâu
  đã đo qua `--khau-mo-json` (không chạy lại `buoc_dang_mo`). Đọc khâu hỏng ⇒ không hoãn trục nào (báo thừa, không giấu).
- **M2 (gốc):** dòng VỠ KHOÁ và dòng tái diễn lỗi hệ thống là 🤖 ưu tiên 1 theo đường P-13 (`so_khoa mo` → sửa tại nguồn →
  khoá vN+1); phần người nêu đúng chỗ (PI xác nhận CAPA nghiêm trọng, tiêu chí người trên phiên bản mới khi tới lượt).
- **M3 (gốc):** `viec_g0_c1a` đọc khâu từ `buoc_dang_mo` (đo MỘT lần cho cả dòng G0 và dòng cổng cứng): G0 mở bởi CAPA
  ⇒ 🤖; G0 là khâu cần hoàn thiện ⇒ 👤 TQ-01 với đường dẫn THẬT (chỉ nêu tệp có trên đĩa); khâu cần hoàn thiện ở sau G0
  ⇒ ⚪ «hai phép đo lệch», không báo đỏ giả.
- **M4 (y khoa):** `capa.khau_chua_mo_theo_capa` (thuần): khâu trong `khau_phai_mo_lai`, có trong sổ khoá, mà vết không
  có MO_KHOA của CHÍNH CAPA. Chặn `chuyen → CHO_DANH_GIA_HIEU_LUC` và `dong`; `kiem_so`: DANG_KHAC_PHUC vàng,
  CHO_DANH_GIA/DONG đỏ, sổ hỏng vàng «chưa đo được»; `ds` gắn «⛔ chưa mở lại G…» trong 160 ký tự đầu để Governor ④ thấy.
  Không miễn khâu khoá trong lúc CAPA mở (bản đó có thể dựng trên bản cũ — đã thử ngoại lệ này và gỡ vì báo xanh giả);
  khâu không phải làm lại thì người bỏ khỏi danh sách kèm `ly_do_khong_mo`.

## Kiểm hồi quy

- M1: 38 test (`tests/test_nhat_quan_ton_trong_khau_mo_20261205.py`), tích hợp với `buoc_dang_mo.phan_tich` thật.
- M2/M3: `tools/test_hom_viec_tham_quyen_capa_20261205.py` + ba test cũ cập nhật; 10/10 đột biến thủ công đỏ, phục hồi
  xanh; 455 test hòm việc/NTD/governor của repo gốc đạt.
- M4: 11 test (`tests/test_capa_khau_chua_mo_lai_20261205.py`); 8 đột biến định kỳ `M4-CAPA-*` đều bị bắt (một đột biến
  sống sót lần đầu — test chỉ kiểm ở MO khi danh sách còn rỗng — đã bổ sung kiểm ở DA_PHAN_TICH). Fixture
  `test_capa_tac_dong_khau_20261203` đi thẳng tới CHO_DANH_GIA không mở khâu nào ⇒ sửa fixture cho hợp lệ, không nới
  assertion.
- Đo chỉ-đọc trên dữ liệu thật (05/12/2026, không gọi công cụ cổng, không đọc sổ cái): chỉ BTM CAPA-20261203-01
  (DANG_KHAC_PHUC) thiếu G0, G3 ⇒ vàng; ba CAPA đã đóng sạch ⇒ không đỏ giả. Việc mở lại G0/G3 thuộc làn CAPA của BTM.

## M8 — lượt CI theo lịch bị huỷ 02/12 (đóng bằng nguyên nhân gốc, không sửa mã)

Báo cáo kiểm toán ghi «lượt huỷ 02/12 chưa rõ nguyên nhân, log 404». Đo lại bằng mốc giờ `gh run list` (05/12/2026):
lượt lịch `gia-lap-16` 46913853168 tạo 15:22:50Z khi lượt push 46911616532 (15:11:50–15:45:59Z) đang chạy CÙNG nhóm
concurrency `gia-lap-16-refs/heads/feat/r1-1-2-design-gap-remediation` (`cancel-in-progress` chỉ bật cho pull_request)
⇒ lượt lịch nằm chờ. 15:37:36Z lượt push mới 46916888794 vào cùng nhóm ⇒ GitHub huỷ lượt đang CHỜ lúc 15:37:38Z (cách 2
giây; `jobs: []` vì chưa từng chạy). Lượt thay thế chạy đủ 16 kịch bản trên HEAD mới hơn và **xanh** ⇒ không mất độ
phủ. Cảm biến CI của hòm việc đã bỏ qua lượt huỷ từ 29/11 (`tools/test_tu_de_xuat_ci_bo_luot_huy_20261129.py`). Tách
nhóm concurrency cho lượt lịch là thay đổi GitHub Actions — không cần, và ngoài thẩm quyền agent (CLAUDE.md §0.5).

## Bài học

Thêm một luật ở nơi SINH trạng thái thì phải rà mọi nơi ĐỌC trạng thái đó trong cùng đợt (đo nhất quán, hòm việc,
Governor, vòng đời CAPA) — cùng họ với «thêm luật ở cổng thì dạy agent cùng lúc».
