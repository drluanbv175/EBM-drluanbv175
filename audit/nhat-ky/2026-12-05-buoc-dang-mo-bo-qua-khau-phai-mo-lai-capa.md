# 05/12/2026 — `buoc_dang_mo` coi khâu CAPA khai «phải mở lại» là đã khoá; chốt thứ tự cho ký cổng sau (việc N2)

**Nguồn phát hiện:** đánh giá trạng thái hệ nghiên cứu chiều 05/12/2026, sau khi gộp các bản vá M1–M7 bước 2. Đo chỉ
đọc trên đề tài thật `btm-dtd2-ngoai-tru-BVQY175`: ba công cụ kể ba chuyện khác nhau về cùng một CAPA.

## Hiện trạng đo được

CAPA-20261203-01 của BTM ở `DANG_KHAC_PHUC`. `anh_huong.khau_phai_mo_lai` = G0, G1, G3; người không bớt khâu nào
(không có `ly_do_khong_mo`). Vết kiểm toán chỉ có MO_KHOA của CAPA này cho G1; G1 đã khoá lại v2 hôm 05/12.

| Công cụ | Kết luận |
|---|---|
| `capa.py kiem` (luật M4) | 🟡 CAPA chưa mở phiên bản mới cho G0, G3 |
| `buoc_dang_mo.py` | G0 ✅ đã khoá, G1 ✅ đã khoá, khâu đang mở G2 |
| `approve_gate.py` (chốt thứ tự dùng `buoc_dang_mo.khau_truoc_chua_khoa`) | cho ký G2 |

Hệ quả: hệ có thể trình ký G2 trên phiên bản G0 mà CAPA đã kết luận phải làm lại. Điều này trái P-13 (bác sĩ
03/12/2026: «Một cổng đã khóa không bao giờ bị chỉnh sửa trực tiếp; nó chỉ được thay thế bằng một phiên bản mới thông
qua quy trình thay đổi có kiểm soát.»).

## Nguyên nhân gốc

`buoc_dang_mo` (bản 03/12) đọc sổ khoá cho hai tín hiệu: cổng đang mở bởi CAPA (`mo_boi_capa`) và chuẩn khoá từ chối
(`tu_choi`). Nó không đọc CAPA. Luật M4 sáng 05/12 (`capa.khau_chua_mo_theo_capa`) chỉ nối vào vòng đời CAPA (chặn
chuyển trạng thái) và `capa kiem`/`capa ds`. Nó không nối vào công cụ đo khâu đang mở, nên chốt thứ tự của
`approve_gate` cũng không thấy luật này.

## Cách vá (repo y khoa, `tools/buoc_dang_mo.py`)

- **Bộ đo mới `_phai_mo_lai_that`:** trả `{cổng: mã CAPA}`.
  - Chỉ xét CAPA thuộc `capa.KHAU_PHAI_DA_MO` (DANG_KHAC_PHUC, CHO_DANH_GIA_HIEU_LUC, DONG) — cùng tập `capa kiem`.
  - Đếm khâu bằng chính `capa.khau_chua_mo_theo_capa`: khâu nằm trong danh sách, có trong sổ khoá, vết chưa có MO_KHOA
    của chính CAPA đó.
  - Bản ghi CAPA hỏng hoặc vết kiểm toán hỏng ⇒ ném lỗi.
- **`_ap_so_khoa`:** khâu có trong bản đồ đó ⇒ chưa khoá. Đọc CAPA lỗi ⇒ cổng chấm sống PASS thành «không đo được»
  (mã 2, fail-closed).
- **`phan_tich`:** trường mới `phai_mo_lai_capa`. Khâu đó là KHÂU CẦN HOÀN THIỆN, ghi chú nêu đúng lệnh
  `so_khoa.py mo --cong GN --capa <mã>`. Khâu không phải làm lại thì người bỏ khỏi danh sách kèm `ly_do_khong_mo[GN]`.
  Gói ký phía sau bị chặn.
- **Thứ tự ưu tiên:** đang mở bởi CAPA > phải mở lại > chuẩn khoá từ chối.
- **`khau_truoc_chua_khoa`:** cùng luật, nên `approve_gate` từ chối ký cổng sau.
- **`da_khoa_song`** giữ nguyên ⇒ `so_khoa.chup` không đổi hành vi.
- **Bản in:** dòng «KHÂU CẦN HOÀN THIỆN» dùng ghi chú sổ khoá/CAPA. Trước đây khâu đang mở bởi CAPA (lỗi có từ 03/12)
  in câu sai nghĩa «chưa đạt chuẩn (DAT_TIEU_CHI, 0 việc)». Khâu phải mở lại thì bản in không bảo sửa thẳng nguồn.
- **Agent `dieu-phoi-nghien-cuu`** (repo gốc + bản cặp y khoa) học luật mới; manifest y khoa sinh lại.
- **Thông báo cổng (`nguyen_tac_cong.thong_bao`):** đo lại BTM sau vá, thông báo báo G0 và G1 bị chặn CHỈ vì «CAPA
  CAPA-20261203-01 … còn mở» ⇒ hòm việc sẽ xin bác sĩ quyết «cho qua» cho đúng việc HỆ phải làm. Luật 03/12
  (`chi_chan_vi_capa_mo_khoa`) chỉ gom CAPA đang MỞ khâu. Nay mã CAPA trong `phai_mo_lai_capa` cũng vào tập «CAPA giữ
  khâu» (tách nhiều mã); lý do chặn khác (khoá bị phá, CAPA khác) vẫn báo.

Đối chiếu chỉ đọc trên BTM sau vá (`--goc` trỏ cây chính): khâu đang mở = G0, ghi chú nêu
`so_khoa.py mo --study btm-dtd2-ngoai-tru-BVQY175 --cong G0 --capa CAPA-20261203-01 …`. G1 khoá ngoài thứ tự, G2–G4
chưa được làm tiếp. Kết luận nay khớp `capa kiem`.

## Kiểm hồi quy

- `tests/test_buoc_dang_mo_doc_capa_mo_lai_20261205.py` (18 ca). Có ba phần:
  - **Bộ đo tiêm vào:** vị trí khâu, gói ký, ưu tiên, «không đo được», chốt thứ tự, bản in.
  - **CAPA + sổ khoá + vết kiểm toán thật trong thư mục tạm:** đúng hình dạng CAPA-20261203-01 (mở G1, khoá lại v2 ⇒
    còn G0, G3); chỉ tính từ DANG_KHAC_PHUC; tôn trọng `ly_do_khong_mo`; CAPA hỏng và vết hỏng ném lỗi; trọn đường
    `phan_tich` + `khau_truoc_chua_khoa` với bộ đọc thật.
  - **Thông báo cổng:** cổng chặn chỉ vì CAPA phải mở lại không bị báo; tách nhiều mã CAPA.
- 15 đột biến (`N2-BDM-*` ×13, `N2-NTC-*` ×2) ghi vào sổ định kỳ `config/dot_bien_dinh_ky.json`, đều bị bắt; rà toàn
  sổ 439 mục, mọi `cu` khớp đúng 1 lần.
- Chạy rộng 104 tệp test chạm `buoc_dang_mo`, sổ khoá, CAPA, `approve_gate`, governor, gói ký: 2041 đạt, 1 bỏ qua.
  Sau phần thông báo: 293 test thông báo/governor/hòm việc/nguyên tắc cổng đạt.

## Phòng tái diễn

Một luật mới về trạng thái khâu (sổ khoá, CAPA, chuẩn khoá) phải nối vào **mọi nơi** đọc trạng thái khâu:
- vòng đời CAPA;
- `buoc_dang_mo` — kéo theo chốt thứ tự `approve_gate`, gói ký, governor;
- `capa kiem`;
- `nguyen_tac_cong.thong_bao` — nơi quyết việc nào trình bác sĩ, việc nào là của hệ.

Nối thiếu một nơi thì các công cụ lại kể ba chuyện khác nhau. Test của bản vá này so trực tiếp kết quả
`_phai_mo_lai_that` với `capa.khau_chua_mo_theo_capa`.
