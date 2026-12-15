# Hoàn thiện và khoá cổng G3 — Cỡ mẫu & bộ biến số (08/12/2026)

> Lời bác sĩ (nguyên văn, 08/12/2026): «Hãy hoàn thiện cổng G3 sau đó khóa lại cho tôi,hãy thực hiện một cách trung thực và chuẩn quốc tế gíup dựa trên cơ sở cổng G3 đã được xây dựng nhưng chưa thể khoá được và đã hoàn thiện rất nhiều vòng»
>
> Phạm vi: hai đề tài thật `btm-dtd2-ngoai-tru-BVQY175` (BTM) và `hai-long-benh-nhan-C1a-BVQY175` (C1a), cộng khoá mức HỆ cho bộ chấm G3 (`tools/g3_quality_gate.py` + guardrail R1–R7 của `tools/run_g3_auto.py`). Mọi số dưới đây đo sống ngày 08/12/2026.

## 0. Kết quả một dòng

| Đối tượng | Trạng thái khoá | Căn cứ đo |
|---|---|---|
| BTM — G3 | **🟢 ĐÃ KHOÁ, phiên bản v1 (khoá 02/12/2026 12:35:31Z; chấm sống lại và xác nhận khoá 08/12/2026 11:32Z sau khi đóng CAPA), đạt chuẩn 4 trục** | `so_khoa.py kiem`: nguyên vẹn G0, G1, G3 · `chuan_khoa.py kiem-toan`: DAT (G0 v1 · G1 v2 · G3 v1) · `g3_quality_gate.py --no-write`: PASS_G3_CONFIRMED (20/20 máy, 7/7 người) · hết cờ `can_cham_lai_vi`, sổ `tu_choi` rỗng |
| C1a — G3 | **🟢 ĐÃ KHOÁ v2 (thay v1) lúc 08/12/2026 12:54Z** — cùng G0 v2 và G1 v2, sau khi PI xác nhận lại G0 lúc 19:47:47 (+07). Kiểm toán khoá: CON_VIEC_MO vì CAPA-20261203-01 còn mở (khắc phục G4 SAP + G10 chưa xong) | `so_khoa kiem`: nguyên vẹn G0, G1, G3 · `chuan_khoa kiem --capa-mo`: DAT 4 trục cả ba cổng · chấm sống PASS_G3_CONFIRMED · xem §6 |
| Hệ — bộ chấm G3 | **🟡 Sổ đột biến M1 đã soạn và đo xong (120/122 bị bắt); chờ PR #571 gộp, CI đang chạy** | xem §4 |

## 1. Việc đã làm trong phiên

1. Đo lại G3 hai đề tài từ mã sống (cây đã `git fetch`, HEAD c00d33c9).
2. BTM: đo nội dung G3 không đổi (dấu `5197d24ea530be82` trùng dấu khoá v1), tái lập N trên bản sao tạm với G1 v2 (N = 385, mọi tham số trùng bản khoá), chấm sống PASS, chuẩn khoá DAT trong ngữ cảnh CAPA. Chặn khoá duy nhất là CAPA-20261203-01 còn mở (`nguyen_tac_cong._capa_chan`). Phiên Research Governor đã đóng CAPA (11:30Z) sau khi ghi `ly_do_khong_mo[G3]` có bằng chứng (cùng kết luận với phép đo của phiên này) và chạy đánh giá hiệu lực (stt 43–46 của `VET_KIEM_TOAN.jsonl`); `so_khoa.py chup` chấm sống lại và khoá G3 (11:32Z, vai `he_thong`). Phiên này kiểm lại kết quả sau khoá (bảng §0).
3. C1a: đo chuỗi khâu trước — G0-HUMAN-07 chờ PI xác nhận lại theo dấu nội dung mới (`a37e40de3900af6e`, khác dấu lúc xác nhận `d33688f542ce7146`) ⇒ G1-AUTO-01 ⇒ G3-AUTO-01. G1-HUMAN-08: dấu nội dung G1 đổi `bc3d57b0d6e08644` → `290d121ede21ed84` do khắc phục G1 của CAPA (bỏ Thach 2023, thêm Dibba 2025); PI đã xác nhận lại lúc 2026-12-08T19:25:57+07:00 qua `tools/xac_nhan_lai_cong.py` (ghi ở `XAC_NHAN_LAI_CONG.jsonl`), chạy khô `--gate G1` trả PASS. Không có việc sửa nội dung G3 nào còn tồn.
4. Mức hệ: viết sổ đột biến cho mọi dòng quyết định của bộ chấm G3 (§4).

## 2. Mười câu hỏi — đề tài BTM (`btm-dtd2-ngoai-tru-BVQY175`)

**1. Mục tiêu của cổng?** Xác định cỡ mẫu đủ để trả lời mục tiêu chính với độ chính xác định trước, tham số có nguồn, tái lập được; và chốt bộ biến số phục vụ đúng các mục tiêu (nguyên tắc NTC-G3-1..5: nguồn thật · công thức đúng thiết kế · tái lập N · đủ lực không thừa · bộ biến phục vụ mục tiêu).

**2. Output?** 7 tệp đang khoá: `G3_A4_SAMPLE_SIZE_…md` (kế hoạch cỡ mẫu, bảng độ nhạy p × d), `G3_BO_BIEN_SO_…md` + 4 tệp quyết định bộ biến (28/10, 15/11, 18/11, 22/11), `G3_XAC_NHAN_CHU_NHIEM_20261028.md`; cùng `gate_params.G3` trong `study_meta.json` và `G3_checkpoint.json`.

**3. Đáp ứng mục tiêu nghiên cứu?** Có, cho MT1 (tỷ lệ được xét nghiệm đủ UACR + creatinin, biến XN_DU): cắt ngang ước lượng một tỷ lệ, Lwanga & Lemeshow/Cochran, p = 0,50, d = 0,05, α = 0,05 ⇒ n = 1,96² × 0,25 / 0,05² = 384,2 → **385**; bỏ cuộc 0% (hồi cứu hồ sơ). MT2 mô tả dùng cùng N. MT3 (yếu tố liên quan) là **thăm dò**, không được tính lực: SAP §5 khai EPV có thể chỉ khoảng 8 nếu tỷ lệ thật là 24,9% như y văn, và chủ nhiệm đã chọn ngày 20/11/2026 «Giữ mô hình 12 tham số», báo EPV thực tế và diễn giải thận trọng.

**4. Bằng chứng output đúng?** (a) tính lại số học khớp 385; (b) bảng độ nhạy trong A4 khớp công thức (p 0,10: 554/139/35 · p 0,30: 1291/323/81 · p 0,50: 1537/385/97 với d 0,025/0,05/0,10); (c) chạy lại `run_g3_auto.py` trên bản sao tạm ra cùng N; (d) bộ chấm 27/27 tiêu chí PASS, dấu vân tay hiện tại `e86410f1846a5b43` trùng dấu chủ nhiệm xác nhận 28/10/2026; (e) nguồn tham khảo của p: PMID 38922613 (24,9%), PMID 33722396 (43,3%) — p = 0,50 là lựa chọn thận trọng của chủ nhiệm (nguyên văn «p 50%, d 5%»), cho N lớn nhất.

**5. Nguy cơ / sai lệch / thiếu sót chưa xử lý?** Không còn mục chặn. Ba điểm đã khai minh bạch, không phải lỗi: (i) N chỉ cấp độ chính xác cho MT1; MT3 thăm dò, EPV có thể dưới 10 (đã có quy tắc trong SAP §5); (ii) α = 0,05 là quy ước; «power 0,8» trong checkpoint là giá trị máy, không vào công thức độ chính xác; (iii) p = 0,50 thận trọng nên nếu tỷ lệ thật ~25% thì KTC thực tế hẹp hơn ±5% (lợi về độ chính xác).

**6. Nếu tiếp tục với output hiện tại?** Không phát sinh vấn đề cho MT1–MT2. Với MT3, kết quả hồi quy phải trình bày là thăm dò kèm EPV thực tế — đúng như SAP đã khoá quy tắc.

**7. Ảnh hưởng cổng khác?** CAPA-20261203-01 chỉ sửa sổ rủi ro G1 (R10–R13, G1 v1 → v2); G3 không tiêu thụ sổ rủi ro (đo: grep `risk_register`/A13b trong bộ chấm, bộ tính và các tệp G3 = 0). G3 giữ v1, không đổi nội dung ⇒ G4 (SAP dùng N = 385) không bị ảnh hưởng. Chuẩn khoá xuyên cổng DAT.

**8. Vi phạm tiêu chuẩn / quy định / đạo đức?** Không. Khối cỡ mẫu có giải thích cách đi đến cỡ mẫu theo STROBE mục 10 (đọc tay; G3-AUTO-10 PASS nhưng chốt máy này chỉ kiểm có nhắc chuẩn STROBE, không chấm nội dung mục 10); không PII (guardrail R2 sạch); không tự gán trạng thái duyệt (R3); nguồn có định danh thật. G3 không tác động người tham gia; đạo đức thuộc G2.

**9. Tái lập?** Có — tính tay, chạy lại bộ tính, và bộ chấm tự tính lại các ràng buộc số (G3-AUTO-09) đều ra cùng N.

**10. Sẵn sàng khoá?** **Đã khoá** (v1 khoá 02/12/2026 12:35:31Z; chấm sống lại và xác nhận khoá 08/12/2026 11:32Z), kiểm toán khoá DAT.

**Phần dư của khuôn sinh trong A4 (không chặn khoá, khai minh bạch):** tệp `G3_A4_SAMPLE_SIZE_…md` vẫn mang tiêu đề «(DRAFT)», dòng trạng thái «DRAFT — CHỜ BÁC SĨ XÁC NHẬN», ô «[CẦN BÁC SĨ XÁC NHẬN]» ở dòng tỷ lệ không trả lời và hai ô kiểm `[ ]` chưa đánh dấu; `G3_checkpoint.json` có `confirmed_n = null`. Xác nhận thật của chủ nhiệm nằm ở `study_meta.json → gate_params.G3` (dấu vân tay `e86410f1846a5b43`, trùng nội dung hiện tại) — bộ chấm đọc ở đó. Nếu muốn làm sạch các chữ này thì phải sửa ở bộ sinh A4 rồi ra phiên bản mới qua CAPA (P-13), không vá tay tệp đã khoá.

## 3. Mười câu hỏi — đề tài C1a (`hai-long-benh-nhan-C1a-BVQY175`)

**1. Mục tiêu?** Như §2; riêng C1a là khảo sát cắt ngang lấy mẫu theo cụm (bàn khám), nên phải hiệu chỉnh hệ số thiết kế.

**2. Output?** Bản nháp v2 (mở có kiểm soát bởi CAPA-20261203-01): `G3_A4_SAMPLE_SIZE_…md`, bộ biến, `gate_params.G3`, `G3_checkpoint.json`. So với v1 chỉ đổi NGUỒN trích dẫn của ICC/DE (Singh 2015 PMID 25888958 thay dẫn trực tiếp Campbell; Rutterford 2015 PMID 26174515 cho công thức DE cụm không đều) và bỏ câu dẫn Scott & Holt 1982 không đối chiếu được, thay bằng «giả định thận trọng của nhóm, [CẦN THỐNG KÊ VIÊN KIỂM]». v2 cũng bỏ dẫn Eldridge 2006 và câu ngưỡng «CV 0,14 < 0,23» (đo: grep hai chuỗi trong A4 v2 = 0). Con số không đổi.

**3. Đáp ứng mục tiêu?** Có cho mục tiêu chính (mức hài lòng chung, biến SHLNBChung_TrucTiep): p = 0,50, d = 0,05 ⇒ 385; DE = 1 + ((CV² + 1)·m − 1)·ICC = 1 + ((0,14² + 1)·20 − 1)·0,02 = **1,38784** ⇒ 535 (≈ 27 cụm × 20); bù 15% phiếu hỏng ⇒ **630** (cần 32 cụm × 20). Tỷ lệ bù 15% là giả định của nhóm nghiên cứu, PI chấp nhận ngày 14/10/2026, sẽ đối chiếu với số liệu thử nghiệm trước khi khoá SAP. N kế hoạch 1.000 (50 bàn × 20) > 630 ⇒ đủ, n hiệu dụng ≈ 612 sau DE và phiếu hỏng. Mục tiêu phân tích yếu tố liên quan dùng DE làm chặn trên (đã ghi [CẦN THỐNG KÊ VIÊN KIỂM]).

**4. Bằng chứng?** Tính lại số học khớp (385 × 1,38784 = 534,3 → 535; 535 / 0,85 = 629,4 → 630); bộ chấm G3-AUTO-12 tự tính lại DE với CV và đối chiếu DE của checkpoint (khớp); ICC 0,02 có nguồn (Adams 2004 PMID 15485730, trung vị 0,010, IQR 0–0,032; Singh 2015); G3-AUTO-09 khớp. Mọi tiêu chí G3 ngoài AUTO-01 PASS.

**5. Nguy cơ chưa xử lý?** (i) Câu DE là chặn trên cho hệ số hồi quy cấp cá nhân — giả định của nhóm, chờ thống kê viên kiểm khi khoá SAP (G4); (ii) ICC/CV là giá trị lập kế hoạch, cần ước lượng lại từ dữ liệu thật (đã ghi trong A4). Không có mục nào làm N hiện tại sai.

**6. Nếu tiếp tục với output hiện tại?** Không thể đi tiếp: G4 chấm sống G3, G3 chấm sống G1, G1 chấm sống G0 — chuỗi dừng ở G0-HUMAN-07 cho tới khi PI xác nhận lại (G1-HUMAN-08 đã xác nhận lại 19:25:57 +07 ngày 08/12). Nội dung G3 đã sẵn sàng.

**7. Ảnh hưởng cổng khác?** CAPA C1a còn hai khắc phục chưa xong ở khâu sau: G4 (SAP sửa nguồn: Eldridge ⇒ Rutterford 2015; Maxwell & Cole ⇒ Goldsmith 2018 PMID 27647810) và G10 (sinh lại đề cương thống nhất). Không ảnh hưởng con số G3. PR #562 (chuẩn G0-2026.2, phiên khác, đang mở) nếu gộp sẽ thêm yêu cầu cho G0 của C1a (T4 v2, COMET HUMAN-09) trước khi G0 khoá lại được.

**8. Vi phạm?** Không. Thay trích dẫn không đối chiếu được bằng nguồn đã đọc toàn văn là đúng hướng liêm chính (CAPA trích dẫn khâu trước).

**9. Tái lập?** Có (số học + bộ chấm tự tính lại DE).

**10. Sẵn sàng khoá?** Nội dung G3 sẵn sàng; khoá **chưa được** vì thứ tự khâu: G0 → G1 phải khoá phiên bản v2 trước (P-13, sửa đúng khâu rồi khoá). Gói ký dưới đây.

### Gói ký C1a (8 thành phần)

| Thành phần | Nội dung |
|---|---|
| Câu hỏi | PI xác nhận lại PICO G0 (G0-HUMAN-07) theo dấu nội dung mới sau CAPA trích dẫn, để G0 v2 → G1 v2 → G3 v2 lần lượt tự đạt và khoá? |
| Căn cứ | G0-HUMAN-07: dấu lúc xác nhận `d33688f542ce7146` ≠ hiện tại `a37e40de3900af6e` (nội dung G0 đổi do bỏ Thach 2023 và sửa nguồn — CAPA-20261203-01, các khắc phục G0 đã xong). G1-HUMAN-08 ĐÃ xác nhận lại 2026-12-08T19:25:57+07:00 (dấu `290d121ede21ed84`); G1 chỉ còn G1-AUTO-01 (chờ G0). G3: mọi tiêu chí khác PASS. |
| Lựa chọn | (a) xác nhận lại G0 bây giờ; (b) hoãn tới khi PR #562 có quyết định (tránh xác nhận G0 hai lần nếu chuẩn G0-2026.2 được gộp); (c) không xác nhận — G0/G1/G3 C1a giữ trạng thái mở. |
| Khuyến nghị | (b) nếu bác sĩ định duyệt PR #562 trong vài ngày tới; ngược lại (a). Máy không chọn thay. |
| Hệ quả | (a)/(b): G0 v2 → G1 v2 → G3 v2 khoá theo thứ tự, mở đường G4 (còn khắc phục SAP của CAPA). (c): C1a dừng trước G4; CAPA quá hạn xử lý 20/12/2026. |
| Đảo ngược / chi phí | Xác nhận là thao tác của PI qua công cụ có rào TTY; đổi lại cần CAPA mới. Chi phí: vài phút đọc lại bản tóm tắt G0. |
| Hạn | Trước 20/12/2026 (hạn xử lý CAPA-20261203-01 của C1a). |
| Lệnh ghi (PI tự chạy trong Terminal, gõ DONG-Y) | `python3 tools/xac_nhan_lai_cong.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G0 --xac-nhan` → máy khoá G0 v2 (`so_khoa.py chup --ghi`) → G1-AUTO-01 tự đạt, máy khoá G1 v2 → G3-AUTO-01 tự đạt, máy khoá G3 v2. (Bước G1 của PI đã xong lúc 19:25:57 +07 ngày 08/12.) |

## 4. Khoá mức hệ — sổ đột biến bộ chấm G3 (M1)

**Vì sao cần:** một cổng chỉ «khoá» thật khi mỗi dòng quyết định của bộ chấm đều có phép thử đỏ lên nếu dòng đó bị gỡ hay làm yếu đi. Nếu không, một lần sửa mã sau này có thể âm thầm làm G3 cho qua một cỡ mẫu sai mà không ai biết.

**Đã làm:**
- Soạn 122 đột biến, mỗi đột biến đổi đúng MỘT dòng quyết định. Phạm vi: G3-AUTO-00..19, G3-HUMAN-01..07, ba nhánh kết luận trạng thái, các hàm phụ (`_present`, `source_kind`, dấu vân tay, so giá trị có dung sai) và guardrail R1–R7 của `run_g3_auto.py`.
- **Trước khi vá:** trên bộ test G3 cũ, lượt đo dở 17 ứng viên đầu đã có **8 sống sót**. Đó là các nhánh «G1 chấm sống» của G3-AUTO-01 (G1 bị chặn, G1 không đo được, thiết kế mơ hồ), nhánh thiết kế ghim bị từ chối, và nhánh thiết kế không có tập effect hợp lệ. Bộ test cũ chạy chậm (~40 s mỗi lượt, 67 tệp > 10 phút khi máy tải cao) nên lượt đo đầy đủ trên bộ test cũ không chạy hết.
- **Sau khi vá:** thêm `tests/test_g3_khoa_he_dot_bien_20261208.py`, gồm 114 test ngoại tuyến trên dữ liệu tổng hợp, chạy ~4 s, mỗi test nhắm một dòng. Kết quả **120/122 đột biến bị bắt**. Công cụ chính thức `kiem_dot_bien_dinh_ky.py --chi` chạy lại 7 mục đại diện và bắt cả 7.
- **Hai đột biến tương đương bị loại kèm lý do:** G3M-H06-THOI-DIEM và G3M-ISO-TUONG-LAI. `cong_song.xac_nhan_gan_noi_dung` ở cùng dòng đã đòi `reviewed_at` là ISO-8601 và không ở tương lai, nên không có đầu vào nào làm hai bản khác kết quả.
- Nạp 120 mục `G3M-*` vào sổ `config/dot_bien_dinh_ky.json` trên nhánh PR (sổ có 1.437 mục, chỉ thêm). Khi PR #571 gộp, lượt đột biến định kỳ sẽ chạy lại các mục này; trước lúc đó sổ trên nhánh chính chưa có chúng. Không đổi mã cổng, không nới chốt nào.
- PR: [drluanbv175/medical-ebm-automation#571](https://github.com/drluanbv175/medical-ebm-automation/pull/571) (nhánh `claude/g3-khoa-he-dot-bien-20261208`, commit đã rebase trên `7bd076f3`).

## 5. Ranh giới

Phiên này không ký cổng, không ghi xác nhận người, không sửa `decision`/`gradeLevel`, không ghi vào CAPA/SO_KHOA/VET của BTM (phiên Research Governor làm phần đó; phiên này kiểm lại kết quả). Báo cáo này không commit (thư mục `audit/`).

**Phát hiện phụ (công cụ, không phải nội dung đề tài):** `tools/chuan_khoa.py` không tự chạy lại bằng venv `~/.ebm-venv` như `tools/g3_quality_gate.py` (hàm `moi_truong_venv`). Chạy bằng `python3` hệ thống thì trả CHUA_DAT sai; chạy bằng `~/.ebm-venv/bin/python` mới ra DAT. Mọi phép đo chuẩn khoá trong báo cáo này đều chạy bằng venv.

_Báo cáo thẩm định độc lập (tham-dinh-dau-ra) đã trả về 2 lỗi đỏ và 7 điểm cần xem; bản này đã sửa cả 9 điểm._

## 6. Cập nhật 08/12/2026 ~20:00 — C1a đã khoá, sửa công cụ venv

Bác sĩ chọn (nguyên văn): «Xác nhận G0 ngay» và «Thực hiện tác vụ này tại đây: “chuan_khoa.py tự chạy lại bằng ~/.ebm-venv”».

1. **Chặn một lỗi ghi sai trước khi PI xác nhận.** Tab terminal đầu tiên chạy `python3` hệ thống. Đo thấy: nếu gõ DONG-Y ở đó, công cụ chấm lại G0 ngay trong tiến trình và GHI báo cáo với G0-AUTO-08 REVIEW («không nạp được từ điển VI→EN: ModuleNotFoundError»). Tab đó đã đóng trước khi có ai gõ (kiểm `study_meta` và `XAC_NHAN_LAI_CONG.jsonl`: chưa ghi gì) và mở lại bằng `~/.ebm-venv/bin/python`.
2. **PI xác nhận lại G0-HUMAN-07** lúc 2026-12-08T19:47:47+07:00 (dấu `a37e40de3900af6e`), ghi qua `tools/xac_nhan_lai_cong.py`. Bản ghi này đến từ một lần chạy ngoài tab của máy; tab của máy lúc đó vẫn đang chờ nên đã đóng để tránh ghi trùng. Báo cáo G0 ghi lúc đó đạt PASS_G0_CONFIRMED, mọi tiêu chí PASS (không bị hạ cấp).
3. **Khoá:** `chuan_khoa kiem --capa-mo CAPA-20261203-01` DAT 4 trục cho G0, G1, G3 ⇒ sao lưu `qms/` ⇒ `so_khoa.py chup --ghi --vai he_thong --ma so_khoa`: G0 v2 (12:54:12Z), G1 v2 (12:54:36Z), G3 v2 thay v1; v1 giữ trong `qms/luu_tru/`. Đo sau: `so_khoa kiem` 🟢 nguyên vẹn 3 cổng; chạy khô `chup` «sổ đã khớp»; `phien-ban` v2 HIEN_HANH; G1 và G3 chấm sống PASS_*_CONFIRMED.
   - **Bất thường cần ghi:** lệnh `chup --ghi` trả mã 2 và không in tóm tắt, dù sổ, vết kiểm toán (3 bản ghi KHOA, không trùng) và bản lưu v2 đều đã ghi đủ. Mã 2 trong `so_khoa.py` là `MA_THOAT_CONG_KHOA`. Không tái hiện được vì lần chạy sau sổ đã khớp. Trạng thái cuối đã đo độc lập như trên.
   - `G3_QUALITY_REPORT.json` trong thư mục đề tài vẫn là bản ghi lúc 09:18 (DRAFT_NEEDS_HUMAN_PARAMETERS). Khoá dựa trên chấm sống, không dựa trên tệp này; G3 đã khoá nên công cụ không ghi đè.
4. **Kiểm toán khoá C1a:** CON_VIEC_MO. Lý do: ba cổng đã khoá lại nhưng CAPA-20261203-01 còn ở DANG_KHAC_PHUC vì còn khắc phục G4 (SAP sửa nguồn) và G10. Hạn CAPA: 20/12/2026.
5. **Hồ sơ git:** PR [#581](https://github.com/drluanbv175/medical-ebm-automation/pull/581) (2 trường `gate_params.G0` + báo cáo/checkpoint G0), xếp chồng trên #573 (G1). Sổ `qms/` nằm ngoài git.
6. **Sửa gốc lỗi venv:** PR [#580](https://github.com/drluanbv175/medical-ebm-automation/pull/580). 11 công cụ QMS (chuan_khoa, so_khoa, xac_nhan_lai_cong, capa, governor_nghien_cuu, nguyen_tac_cong, cua_vao_cong, tieu_chuan_hoan_thien, trinh_ky_cong, dung_goi_ky, he_chat_luong) tự chạy lại bằng `~/.ebm-venv` khi thiếu thư viện. Đo sau vá: `python3` hệ thống ra DAT / «đang khoá G0, G1, G3» như venv. 5/5 đột biến `VENV-QMS-*` bị bắt; 263 test đạt.

**Cần bác sĩ kiểm chứng.**
