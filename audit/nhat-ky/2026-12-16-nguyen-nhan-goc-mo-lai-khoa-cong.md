# 16/12/2026 — Nguyên nhân gốc của việc mở lại cổng đã khoá: 29 lần, năm nhóm, chốt tại nguồn

**Việc bác sĩ giao (qua phiên điều phối, 16/12/2026):** tìm nguyên nhân gốc khiến cổng đã khoá liên tục bị mở lại, rồi
dựng cơ chế để «đã khoá» đứng vững. Nguyên văn bác sĩ: «Tất cả vấn đề được thực hiện từng phiên riêng rẽ để hoàn thiện hệ
thống tốt nhất». Tệp này nối tiếp `2026-12-16-khoa-cong-mo-lai-loi-noi-dung-g0.md`. Tệp đó phân tích 25 lần mở; tệp này
đếm lại đủ 29 lần và chia theo chốt lẽ ra đã phải bắt lỗi TRƯỚC khi khoá.

## Số đo (ảnh chụp 16/12/2026, chỉ đọc cây chính)

Lệnh: `python3 tools/so_khoa.py tan-suat --json` (repo y khoa). Đếm từng sự kiện, không ước tính.
- **Tổng:** 29 lần mở cổng trong 13 đợt (đề tài × CAPA). C1a có 15 lần (6 CAPA), BTM có 14 lần (7 CAPA).
- **Nhóm khai trong sổ:** chuan_doi 6 · loi_noi_dung 19 · sua_sau_khoa 1 · khac 3.

Cột «nhóm gốc» là cách chia theo CƠ CHẾ HỎNG ở đầu nguồn, gồm năm nhóm:
- **N1:** phép đo đã có nhưng chạy NGOÀI chuẩn khoá, hoặc chạy SAU khi đã khoá;
- **N2:** luật đã chốt nhưng chưa có phép đo tất định;
- **N3:** chuẩn cổng đổi mà không đo tác động lên khoá cũ;
- **N4:** ghi ngoài quy trình, hoặc worktree không thấy sổ khoá;
- **N5:** lỗi thiết kế chỉ người phát hiện được sau khoá.

| # | Cổng | Đề tài | Mở lúc (UTC) | CAPA | Nhóm khai | Nhóm gốc | Chốt lẽ ra phải bắt TRƯỚC khi khoá (nay đã có) |
|---|---|---|---|---|---|---|---|
| 1 | G1 | C1a | 02/12 05:22 | CAPA-20261202-01 | sua_sau_khoa (LH-02) | N4 | chặn ghi cổng khoá `so_khoa.chan_ghi_cong_khoa` + `so_khoa.py du-bao` (02/12) |
| 2 | G0 | BTM | 02/12 07:59 | CAPA-20261202-01 | khac | N4 | như trên — quyết định bác sĩ áp từ worktree không thấy sổ khoá |
| 3 | G1 | BTM | 02/12 07:59 | CAPA-20261202-01 | khac | N4 | như trên |
| 4 | G3 | BTM | 02/12 07:59 | CAPA-20261202-01 | khac | N4 | như trên |
| 5 | G1 | BTM | 03/12 11:08 | CAPA-20261203-01 | loi_noi_dung (LH-01) | N1 | TN-QC-10 chạy ngoài cổng ⇒ trục ma_tran của `chuan_khoa` + G1-AUTO-08 |
| 6 | G0 | C1a | 03/12 12:12 | CAPA-20261203-01 | loi_noi_dung (LH-01) | N1 | toàn văn/rút bài TLTK chỉ chạy ở G10 ⇒ trục trich_dan của `chuan_khoa` (03/12) |
| 7 | G1 | C1a | 03/12 12:12 | CAPA-20261203-01 | loi_noi_dung (LH-01) | N1 | như trên |
| 8 | G3 | C1a | 03/12 12:12 | CAPA-20261203-01 | loi_noi_dung (LH-01) | N1 | như trên |
| 9 | G0 | C1a | 09/12 21:55 | CAPA-20261209-01 | chuan_doi | N3 | `dot_chuan.py tac-dong` (16/12) + chốt mở vì chuẩn đổi (yk #686) |
| 10 | G1 | C1a | 09/12 21:55 | CAPA-20261209-01 | chuan_doi | N3 · **mở thừa** | chốt mở vì chuẩn đổi: G1 không thuộc đợt G0 ⇒ từ chối (yk #686) |
| 11 | G3 | C1a | 09/12 21:55 | CAPA-20261209-01 | chuan_doi | N3 · **mở thừa** | như trên |
| 12 | G0 | BTM | 09/12 21:55 | CAPA-20261209-01 | chuan_doi | N3 | `dot_chuan.py tac-dong` + chốt mở vì chuẩn đổi (yk #686) |
| 13 | G1 | BTM | 09/12 21:55 | CAPA-20261209-01 | chuan_doi | N3 · **mở thừa** | chốt mở vì chuẩn đổi: khâu hạ nguồn ⇒ từ chối (yk #686) |
| 14 | G3 | BTM | 09/12 21:55 | CAPA-20261209-01 | chuan_doi | N3 · **mở thừa** | như trên |
| 15 | G3 | BTM | 12/12 09:03 | CAPA-20261212-01 | loi_noi_dung | N5 | HĐKH thấy biến lặp sau khoá ⇒ `bien_phai_sinh` vào chuẩn khoá G3 (12/12) |
| 16 | G0 | C1a | 14/12 10:44 | CAPA-20261214-01 | loi_noi_dung (LH-05) | N2 | bảng G0 dựng từ tóm tắt ⇒ `doi_chieu_nguon_g0` (#677) + `g0_tong_hop.loi_ly_do_noi_chon` (#675) |
| 17 | G1 | C1a | 14/12 10:44 | CAPA-20261214-01 | loi_noi_dung (LH-05) | N2 | như trên |
| 18 | G0 | BTM | 14/12 11:14 | CAPA-20261214-01 | loi_noi_dung (LH-05) | N2 | như trên |
| 19 | G1 | BTM | 14/12 11:14 | CAPA-20261214-01 | loi_noi_dung (LH-05) | N2 | như trên |
| 20 | G0 | C1a | 14/12 14:11 | CAPA-20261214-02 | loi_noi_dung (LH-01) | N1 | khoá lại 12:38Z trước lượt kiểm máy 13:22Z ⇒ `chuan_khoa` đọc sổ phân xử kiểm máy (14/12, mốc 14:26:53Z) |
| 21 | G1 | C1a | 14/12 14:11 | CAPA-20261214-02 | loi_noi_dung (LH-01) | N1 | như trên |
| 22 | G0 | BTM | 14/12 14:11 | CAPA-20261214-02 | loi_noi_dung (LH-01) | N1 | khoá lại 12:49Z trước lượt kiểm máy 13:22Z ⇒ như trên |
| 23 | G1 | BTM | 14/12 14:11 | CAPA-20261214-02 | loi_noi_dung (LH-01) | N1 | như trên |
| 24 | G0 | C1a | 14/12 23:10 | CAPA-20261214-02 | loi_noi_dung (LH-01) | N2 | kiểm máy không tất định ⇒ `doi_chieu_nguon_g0` (#677) |
| 25 | G1 | C1a | 14/12 23:10 | CAPA-20261214-02 | loi_noi_dung (LH-01) | N2 | như trên |
| 26 | G0 | C1a | 16/12 06:57 | CAPA-20261216-01 | loi_noi_dung (LH-01) | N2 | cách đo · n · cặp số · nhãn lệch nguồn ⇒ `doi_chieu_nguon_g0` (#677) + #675 |
| 27 | G1 | C1a | 16/12 06:57 | CAPA-20261216-01 | loi_noi_dung (LH-01) | N2 | như trên |
| 28 | G0 | BTM | 16/12 06:57 | CAPA-20261216-01 | loi_noi_dung (LH-01) | N2 | như trên |
| 29 | G1 | BTM | 16/12 06:57 | CAPA-20261216-01 | loi_noi_dung (LH-01) | N2 | như trên |

**Tổng theo nhóm gốc:** N1 8 · N2 10 · N3 6 · N4 4 · N5 1 = 29. Bốn trên 29 lần là **mở thừa**: khoá lại mà không sinh
phiên bản mới, tức nội dung không đổi. Cả bốn là G1/G3 của CAPA-20261209-01. Ở C1a, bốn lần này còn kéo theo 3 quyết
định «cho qua» của bác sĩ lúc khoá lại (sự kiện QUYET_DINH_BAC_SI ngày 13/12).

## Chốt đã có còn hiệu lực không (đo lại, không suy)

**N1, N2 — chạy lại phép đo trên bản lưu G0.** Đã chạy `doi_chieu_nguon_g0.do_tac_dong` trên bản lưu bất biến của mọi
phiên bản G0:

| Đề tài | Phiên bản bị mở lại về sau | Kết quả | Số lệch | Khoá hiện hành |
|---|---|---|---|---|
| C1a | v1 → v6 | KHÔNG ĐẠT | 14, 14, 14, 9, 8, 5 | v7: ĐẠT |
| BTM | v1 → v4 | KHÔNG ĐẠT | 24, 24, 12, 3 | v5: ĐẠT |

Kết luận: chốt đã gộp sẽ từ chối khoá **10/10** phiên bản G0 về sau bị mở lại, và vẫn cho qua khoá hiện hành.

**N4 — không tái diễn.** Từ 02/12 không có sự kiện KHOA_BI_PHA nào. Có một lưu ý: `du-bao` chỉ chạy ở pre-commit, không
chạy trong CI. Lúc viết tệp này, pre-commit của repo y khoa đã chạy `du-bao` trên commit thật («🟢 dự báo phá khoá»).

**N5:** chưa đủ số để đo tái diễn, chỉ có 1 lần.

## Cái còn thiếu, đã vá tại nguồn hôm nay

**N3 và «mở thừa»:** sổ đợt chuẩn `dot_chuan.py` có từ sáng 16/12 nhưng là TỰ NGUYỆN. Không có gì buộc một lần mở «vì
chuẩn đổi» phải đi qua phép đo tác động, và khâu hạ nguồn vẫn mở «kéo theo» được. Bản vá ở PR yk #686, PR cặp agent ở
repo gốc:
- **CLI bắt buộc khai nhóm:** `so_khoa.py mo` buộc `--nhom-mo`. Không khai thì chốt bị vòng qua và `tan-suat` lại phải
  phân nhóm hồi cứu.
- **Mở vì chuẩn đổi phải có đợt và phép đo:** `--nhom-mo chuan_doi` phải kèm `--dot DC-…`. Chỉ mở khi phép đo của đợt,
  chạy trên BẢN LƯU phiên bản đang khoá, ra KHONG_DAT. Các trường hợp sau đều bị từ chối và khoá được giữ:
  - đạt chuẩn mới;
  - chưa đo được (đợt không có phép đo, phép đo hỏng, kết quả lạ);
  - đợt còn dự thảo;
  - cổng không thuộc đợt (khâu hạ nguồn).
  Kết quả đo ghi vào sự kiện `MO_KHOA`.
- **Đo «mở thừa» trong tần suất:** `tan-suat` có thêm trường `doi_noi_dung` và mục «Mở thừa». Đo lại trên dữ liệu thật
  ra đúng 4 lần.
- **Thử khô trên khoá thật:**
  - C1a G0 v7 và BTM G0 v5 ⇒ ĐẠT ⇒ từ chối mở;
  - v6 / v4 cũ ⇒ KHÔNG ĐẠT ⇒ cho mở;
  - G1 ⇒ từ chối vì là khâu hạ nguồn;
  - đợt DC-20261208 chưa có phép đo ⇒ từ chối.

**Ranh giới:** P-13 nguyên vẹn. Chốt chỉ quyết có MỞ hay không, không sửa phiên bản đã khoá. Không đụng `exports/`, sổ
khoá, sổ cái hay CAPA của đề tài; khoá hiện có không bị ảnh hưởng.

## Quan sát chưa thành luật (để phiên sau không đo lại từ đầu)

**Khoá G0 hiện hành dựa trên báo cáo kiểm máy CŨ.** C1a v7 khoá lúc 10:11Z, BTM v5 lúc 10:16Z ngày 16/12. Cả hai dựa
trên báo cáo kiểm máy lượt 15/12 08:07 / 08:09, và báo cáo này cũ theo `tep_sha256` so với nội dung đã khoá. Lý do lọt:
`duyet_kiem_may_api.muc_chua_sua` chỉ chặn mục «may_dung + chua_sua», không chặn báo cáo cũ hay báo cáo chưa phân xử.

**Vì sao chưa dựng luật:** độ chính xác máy đã phân xử thấp (C1a 0 %, BTM 14 %). Phép đo tất định `doi_chieu_nguon_g0`
đã phủ 10/10 phiên bản lọt khoá. Muốn chạy lại kiểm máy thì phải chi Claude API, mà việc đó cần bác sĩ duyệt. Vì vậy đây
mới là quan sát, chưa phải luật.

## Kiểm hồi quy

- **Test:** 26 test mới ở `tests/test_so_khoa_mo_chuan_doi_20261216.py`, cộng 581 test so_khoa / dot_chuan / buoc_dang_mo /
  capa / chuan_khoa / governor / qms. Tất cả xanh.
- **Đột biến:** 15/15 bị bắt, mã `MCD-*` ở `config/dot_bien/mo-vi-chuan-doi-20261216.json`.
- **Kiểm soát thay đổi khoá hệ thống:** TD-20261216-v1-52. `khoa_he_thong.py kiem-thay-doi` cho kết quả 🟢 CO_KIEM_SOAT.
- **Bẫy:** khi sửa `doi_noi_dung_sau_mo`, mốc «khoá sau lần mở» phải so CHẶT (`khoa_luc > luc_mo`). Phiên bản khoá cùng
  giây với lần mở chính là phiên bản bị mở. Đột biến MCD-MO-THUA-CHAT canh lỗi này.

Cần bác sĩ kiểm chứng.
