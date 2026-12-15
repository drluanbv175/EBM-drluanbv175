# Khoá hệ cổng G8 — Bình duyệt trước nộp (08/12/2026)

> Phạm vi: **khoá HỆ** cổng G8 của `medical-ebm-automation`, gồm bộ chấm `tools/g8_quality_gate.py` và guardrail của `tools/run_g8_auto.py`. G8 của hai đề tài thật **chưa tới lượt**: đo sống 08/12/2026 cho kết quả `CHUA_CHAY` vì chưa có bản thảo G7. Vì vậy báo cáo này không khoá G8 cho đề tài nào.
> Sản phẩm giao: PR [drluanbv175/medical-ebm-automation#577](https://github.com/drluanbv175/medical-ebm-automation/pull/577) (nhánh `claude/g8-khoa-he-20261208`, commit `7c9bf8c5` + `59119b51`).
> Cần bác sĩ kiểm chứng.

## Tóm tắt một dòng
Đã sửa một lỗi thật làm G8 cho qua **thử nghiệm can thiệp chưa đăng ký** (biến thể một nhánh và can thiệp không ngẫu nhiên), trái ICMJE. Sau đó mọi dòng quyết định của G8 đều có test bắt đột biến: **154/154 đột biến G8M bị bắt**, cả 154 đã vào sổ đột biến định kỳ chạy trên CI.

---

## 1. Mục tiêu của cổng G8 là gì?
G8 là **cổng cứng bình duyệt trước nộp**, đúng vai `INDEPENDENT_PEER_REVIEWER` (`tools/gate_contract.py`). Cổng bảo đảm hai điều trước khi bản thảo G7 rời tay nhóm nghiên cứu:

- **(a) Người phản biện thật** đã đọc bản thảo, khai xung đột lợi ích (COI), tính độc lập, việc dùng AI và cam kết bảo mật, rồi kết luận **cho phép nộp**. Đây là các tiêu chí G8-HUMAN-01…06.
- **(b) Máy kiểm phần kiểm được**: 15 tiêu chí G8-AUTO-00…13 và 12b.

| Nhóm tiêu chí tự động | Nội dung kiểm | Căn cứ |
|---|---|---|
| AUTO-00 | Guardrail liêm chính R1–R7: có nguồn, không PII, không vượt cổng, GRADE phải có nguồn, không điền cứng kết quả, có nhãn [CẦN], có disclaimer | Luật hệ |
| AUTO-01, 02 | Có gói tiền nộp A9 và có bản thảo G7 | Hợp đồng artifact |
| AUTO-03 | Cổng kiểm chứng trích dẫn A12 đạt thật | Chống trích dẫn ma |
| AUTO-04 | Bản thảo không còn vệt công cụ nội bộ hoặc ô mẫu | Hợp đồng chữ giữ chỗ |
| AUTO-05 | Kết cục chính trong bản thảo khớp kết cục chính của SAP | Cochrane RoB, miền báo cáo chọn lọc |
| AUTO-06 | Khai báo dùng AI | ICMJE (1/2026) Mục V |
| AUTO-07 | Đăng ký tiến cứu; không lấy ngày IRB thay ngày đăng ký | ICMJE §III.L.1 |
| AUTO-08 | Tuyên bố chia sẻ dữ liệu đủ 5 trường | ICMJE §III.L.3 |
| AUTO-09 | Cover letter có đủ nội dung bắt buộc | ICMJE §IV.B |
| AUTO-10 | Checklist chuẩn báo cáo đạt ngưỡng | EQUATOR, CONSORT 2025 |
| AUTO-11 | Thiết kế không lệch giữa G1 và G2 | — |
| AUTO-12, 12b | Chữ ký ràng buộc đúng băm của bản thảo và của bản nhận xét hiện tại | ICH E6(R3), truy vết |
| AUTO-13 | G7 đã `PASS_G7_CONFIRMED` (chấm sống) | Thứ tự cổng |

Hợp đồng `G8-2026.2` có 5 trạng thái:
1. `BLOCKED`
2. `DRAFT_NEEDS_HUMAN_COMPLETION`
3. `READY_FOR_INDEPENDENT_REVIEW`
4. `PENDING_REAL_REVIEW_SIGNATURE`
5. `PASS_G8_REVIEW_RECORDED`

Trạng thái cuối **cố ý không mang chữ «ĐỘC LẬP»**: chữ ký HMAC chỉ chứng minh người cầm khoá đã ký đúng băm, không chứng minh người đó độc lập với chủ nhiệm.

## 2. Cổng đã tạo ra đầu ra nào?
**Đầu ra của cổng theo hợp đồng** (khi một đề tài tới lượt):
- `G8_A9_PRESUBMISSION_<mã>.md`: gói tự kiểm toàn pipeline, có nhúng băm bản thảo và bản nhận xét.
- `G8_PEER_REVIEW_REPORT_<mã>.md`: bản nhận xét do **người phản biện** điền; máy không sinh nội dung.
- `G8_QUALITY_REPORT.md`, cùng `G8_checkpoint.json` được làm mới.

**Đầu ra của đợt khoá hệ này** (PR #577):
1. **Sửa lỗi thật ở G8-AUTO-07/08.** Một nguồn phân loại chung `bien_the_thiet_ke.la_thu_nghiem_icmje` thay cho phép thử cũ «mã chuỗi == rct».
2. **`tests/test_g8_khoa_he_20261208.py`**: 78 test, ngoại tuyến.
   - Phần A kiểm phân loại thử nghiệm theo ICMJE.
   - Phần B có mỗi test nhắm đúng một đột biến từng sống sót bộ test cũ.
3. **`config/dot_bien_dinh_ky.json`**: thêm 154 mục `G8M-*`. 1317 mục cũ giữ nguyên byte. CI `dot-bien-dinh-ky` chạy lại cả sổ mỗi khi sổ đổi.
4. **`tools/gia_lap_bien_the_kho.py`**: kịch bản ITS và trước–sau khai `interventional=false` đúng hồ sơ (hồi cứu, hoặc chương trình do phòng khám triển khai; đề tài không phân bổ can thiệp).

**Đầu ra G8 của hai đề tài thật:** chưa có, vì chưa tới lượt (xem câu 10).

## 3. Output có đáp ứng mục tiêu nghiên cứu không?
- **Ở mức hệ: có, và tốt hơn trước.** Trước bản sửa, một đề tài **thử nghiệm một nhánh** hay **bán thực nghiệm** chưa đăng ký vẫn PASS AUTO-07/08 với dòng chữ «thiết kế quan sát». Bản thảo như vậy bị tạp chí theo ICMJE từ chối xem xét, và lỗi không sửa được vì **đăng ký hồi cứu không thay được đăng ký tiến cứu**. Bản sửa đóng đúng lỗ này.
- **Ở mức hai đề tài thật:** cả C1a và BTM đều là thiết kế `cross_sectional`, không có biến thể (đọc `study_meta.json` ngày 08/12). Với thiết kế quan sát, ICMJE chỉ **khuyến khích** đăng ký, nên bản sửa không đổi kết quả AUTO-07/08 của hai đề tài. G8 không trả lời câu hỏi nghiên cứu. Vai của nó là bảo vệ **tính hợp lệ của bản báo cáo**: kết cục không bị đổi lén, trích dẫn có thật, khai báo đủ, có phản biện thật.

## 4. Có bằng chứng nào chứng minh output đúng?
| Bằng chứng | Kết quả | Tái lập |
|---|---|---|
| Kiểm đột biến bằng trình chạy riêng: 155 ứng viên phủ mọi dòng quyết định của AUTO-00…13/12b, HUMAN-01…06, trạng thái, mã thoát, `_present`, `evaluate_study`, guardrail R1–R7, `decide_g8_status` và mã mới | Mã mới: 16/16 bị bắt. Tầng 1 (bộ test cũ) để 41 mục cũ sống sót; sau khi thêm test mới, cả 41 đều bị bắt. 155/155 bị bắt. Một mục nhắm dòng đã thay được bỏ khỏi sổ, còn 154 | Câu 9 |
| Công cụ sổ chính thức `tools/kiem_dot_bien_dinh_ky.py --chi <154 mã G8M>`, đo trên worktree tạm của HEAD | 154/154 bị bắt — «KẾT: mọi đột biến bị bắt», mã 0 (sau commit 36a70f24) | Câu 9 |
| Bộ test chạm G8 (40 tệp + tệp khoá hệ + test biến thể/phân công) | 1163 đạt · 1 bỏ qua · 0 lỗi | `pytest` |
| Test biến thể thiết kế + G8 (20 tệp) · sổ biến thể khó/K17/K18 | 646 đạt · 167 đạt | `pytest` |
| Giả lập trọn vòng 4 kịch bản biến thể (ITS, trước–sau, một nhánh, bán thực nghiệm), đúng môi trường CI | 4/4 kịch bản chạy trọn tới `PASS_G10_RELEASE_PACKAGE_LOCKED`, 0 ô lỗi máy; `kiem_gia_lap_16.py --kich-ban cohort_quasi|cohort_its|cohort_truoc_sau|cohort_mot_nhanh` đều mã 0. Lượt đầu của «một nhánh» dừng ở G8 vì fixture kế thừa `interventional: False` — đã sửa fixture (36a70f24, khai đúng là thử nghiệm), không nới luật; chạy lại đạt | Câu 9 |
| CI của PR #577 | Đầu PR 8d125f6e: 48/49 kiểm đạt, 0 đỏ. `offline-ci-hermetic` (cho ra `ci-ok`, check bắt buộc của nhánh nền) và `dot-bien-dinh-ky` (chạy mọi đột biến của sổ) đều đạt. Kiểm còn lại là `gia-lap-16-kich-ban` (không bắt buộc), vẫn xếp hàng khi PR tự gộp; lượt trên commit gộp a3fb3874 đang chờ trên GitHub Actions. Bốn kịch bản biến thể đã chạy cục bộ đúng môi trường CI (dòng trên) | GitHub Actions |
| `tieu_chuan_hoan_thien.py` · `ruff` | Công cụ 6/6, agent 64/64, điều phối 13/13 · ruff sạch | — |
| Căn cứ ICMJE: trang *Clinical Trial Registration* (Updated January 2026), đọc nguyên văn 08/12/2026 | Thử nghiệm là nghiên cứu phân bổ **tiến cứu** người tham gia vào can thiệp, «with or without concurrent comparison or control groups» | URL ghi trong mã (`ICMJE_NGUON_DINH_NGHIA`) |

**Một bằng chứng giả đã được phát hiện và loại bỏ.** Lượt giả lập đầu báo «4 passed in 3.77s». Đọc lại báo cáo thì cả bốn dừng ngay ở Phần A (`phan_a:khong_do_duoc`) vì thiếu biến `GIA_LAP_NEN_G0_DIR`, tức là chưa chạy tới G8. Lượt đó **không được tính**. Kết quả trong bảng trên là của lượt chạy lại với đúng biến môi trường của CI.

## 5. Có nguy cơ, sai lệch hoặc thiếu sót nào chưa xử lý không?
Có. Bốn mục dưới đây nêu đúng nguyên trạng. Mục (a) và (b) có gốc ở **khâu trước**, nên theo nguyên tắc «sửa đúng khâu rồi khoá» không vá ở G8.

- **(a) Chuẩn báo cáo từng mục (K18) chưa được cổng G7 chặn.**
  - AUTO-10 của G8 chỉ đọc điểm checklist tổng (≥ 60%) do `run_g8_auto` tự chấm, không phải bộ kiểm từng mục K18.
  - Bộ chấm G7 dùng K18 chỉ để đánh dấu phụ lục, không chặn.
  - Đo trong phiên: bản thảo e2e của 8 thiết kế thiếu 12–23 mục chuẩn báo cáo mà vẫn qua G8 máy.
  - Lưới đỡ hiện có: phản biện người (HUMAN-01/06).
  - Đề xuất: phiên riêng nối K18 chế độ nộp vào **G7**.
  - **Cập nhật 09/12/2026:** đã làm ở PR yk #589 (G7-AUTO-04 chấm K18 chế độ nộp; 134/134 đột biến bị bắt) + gốc #691 dạy agent. #589 gộp sau #567.
- **(b) G2 và kiểm nhất quán xuyên cổng chưa xét biến thể can thiệp.**
  - `g2_quality_gate.WHO_DESIGN_TYPE` (TRDS mục 15) và `nhat_quan_xuyen_cong.THIET_KE_CAN_THIEP = {"rct","non_randomized"}` cùng nguyên nhân gốc với lỗi G8 vừa sửa.
  - Hệ quả: một đề tài một nhánh có thể được G2 ghi là «quan sát» khi lập hồ sơ đăng ký. G8 nay bắt được, nhưng **bắt ở G8 là quá muộn**, vì đăng ký hồi cứu không sửa được.
  - Đề xuất: phiên riêng sửa ở **G2**, dùng chung `la_thu_nghiem_icmje`.
  - **Cập nhật 09/12/2026:** đã làm ở PR yk #586 (nguồn chung `bien_the_thiet_ke.phan_loai_de_tai` cho G2, nhất quán xuyên cổng và G8; 466/466 đột biến; giả lập 4 biến thể khoá được G10). #586 gộp sau #572.
- **(c) Câu chữ HUMAN-03 viết theo khung HMAC cả khi khoá là `ed1`.** Đây là chiều an toàn (nói thấp hơn mức bảo đảm thật, không nói quá). Chưa sửa.
- **(d) Năng lực chuyên môn của người phản biện** (COPE: người phản biện phải đủ chuyên môn) chưa được máy kiểm. Máy chỉ kiểm khai COI, độc lập, AI và bảo mật. HUMAN-04 chỉ là **chỉ dấu**: người ký G8 khác người ký các cổng khác. Với khoá HMAC đối xứng, điều này không chứng minh được tính độc lập. `ed1` chưa bắt buộc.

Không phát hiện sai lệch nào khác trong phạm vi đã đo.

## 6. Nếu nghiên cứu tiếp tục với output hiện tại sẽ phát sinh vấn đề gì?
- **Với hai đề tài thật, ngay bây giờ: không phát sinh gì ở G8**, vì G8 chưa chạy. Việc chặn tiến độ nằm ở khâu trước:
  - C1a: G0 đang mở theo CAPA-20261203-01.
  - BTM: G2 đang mở, thiếu G2-AUTO-05, G2-HUMAN-01/02.
- **Khi hai đề tài tới G8:** với thiết kế cắt ngang, AUTO-07/08 chỉ nhắc đăng ký, không chặn. Nguy cơ còn lại là (a): bản thảo thiếu mục STROBE vẫn qua phần máy. Khi đó phản biện người phải bắt.
- **Với một đề tài mới thuộc biến thể can thiệp** (một nhánh, bán thực nghiệm, hoặc trước–sau/ITS mà PI khai là can thiệp): G8 nay cho REVIEW nếu chưa đăng ký tiến cứu. Nếu không sửa (b) ở G2 thì lỗi chỉ lộ ra ở G8, khi đã quá muộn để đăng ký đúng hạn.

## 7. Có thay đổi nào ảnh hưởng đến các cổng khác không?
- `tools/bien_the_thiet_ke.py` là sổ dùng chung của G1/G3/G4/G6/G10. Bản sửa **chỉ thêm** hằng số và hàm mới, không đổi hàm cũ. Kiểm bằng 646 test biến thể và giả lập trọn vòng.
- `tools/gia_lap_bien_the_kho.py`: chỉ đổi dữ liệu giả lập của 2 kịch bản.
- Trạng thái G8 chỉ đổi theo **chiều chặt hơn**, ở đúng một trường hợp: biến thể thử nghiệm chưa đăng ký, trước PASS nay REVIEW. G9/G10 đọc trạng thái G8 nên cũng chặt hơn theo, không lỏng hơn.
- Pre-commit báo «dự báo phá khoá: thay đổi không chạm cổng nào đang khoá ở cây chính». Không đụng sổ cái, khoá hay chữ ký.
- Hai thay đổi **nên làm ở cổng khác** (G7 K18, G2 phân loại) được nêu ở câu 5, chưa thi công trong PR này.

## 8. Có vi phạm tiêu chuẩn, quy định hoặc nguyên tắc đạo đức nào không?
- **Lỗi cũ là một vi phạm tiềm tàng ICMJE §III.L.1** (cho qua thử nghiệm không đăng ký). **Đã sửa.**
- Thay đổi trong PR không vi phạm luật vận hành nào:
  - Agent không ký cổng, không sửa sổ cái hay khoá, không dùng `--no-verify`, không sửa hook được bảo vệ.
  - Không có dữ liệu bệnh nhân; quét bí mật/PII của pre-commit sạch.
  - Commit và comment viết bằng tiếng Việt.
- Giới hạn đã khai minh bạch trong `scope_statement` của bộ chấm: chữ ký HMAC không chứng minh độc lập, đúng nguyên tắc «không nói quá mức bảo đảm» (ICH E6(R3), COPE).

## 9. Có thể tái lập kết quả của cổng này không?
Có. Bộ chấm tất định và chạy ngoại tuyến; chấm sống G7 qua `cong_song`. Chạy trong `medical-ebm-automation/`:

```bash
python3 tools/g8_quality_gate.py --study <mã-đề-tài>
```
```bash
python -B -m pytest -q -p no:cacheprovider tests/test_g8_khoa_he_20261208.py tests/test_g8_quality_gate.py
```
```bash
python -B tools/kiem_dot_bien_dinh_ky.py --chi G8M-A00,G8M-A01,G8M-LNC-BIEN-THE
```
Giả lập một kịch bản biến thể, đúng môi trường CI (`gia-lap-16.yml`):
```bash
PYTHONIOENCODING=utf-8 USE_MOCK_SOURCES=true GIA_LAP_TRON_VONG=1 GIA_LAP_NEN_G0_DIR=$PWD/tests/fixtures/gia_lap_nen_g0 GIA_LAP_A12_KHO=$PWD/tests/fixtures/gia_lap_a12/a12_theo_pmid.json python -B -m pytest "tests/test_gia_lap_tron_vong_20261115.py::test_gia_lap_bien_the_kho[cohort_quasi]" -q -s -p no:cacheprovider
```
Thiếu `GIA_LAP_NEN_G0_DIR` thì lượt giả lập dừng ở Phần A mà pytest vẫn báo «passed». Phải đọc `state/gia-lap-tron-vong/<mã>.json` (trường `dung`) trước khi kết luận.

## 10. Cổng đã sẵn sàng khoá chưa?
- **Khoá HỆ G8:** **ĐÃ KHOÁ.** PR #577 tự gộp vào nhánh nền `feat/r1-1-2-design-gap-remediation` lúc 22:06 UTC ngày 08/12/2026 (05:06 ngày 09/12 giờ Việt Nam), commit a3fb3874. Từ đây luật biến thể thử nghiệm theo ICMJE và 154 đột biến G8M nằm trong sổ định kỳ. Mọi thay đổi sau này của bộ chấm G8 phải giữ 154/154 bị bắt (CI `dot-bien-dinh-ky`). Hai việc nối tiếp đã có PR riêng: G2 + nhất quán xuyên cổng dùng chung nguồn phân loại (#586), và G7 chặn bản thảo thiếu mục chuẩn báo cáo trước khi tới G8 (#589).
- **Khoá G8 từng đề tài: chưa, và chưa thể.** Lý do không phải ở G8:
  - G8 chỉ chạy khi G7 đã `PASS_G7_CONFIRMED` (AUTO-13), tức sau khi G0…G7 khoá theo thứ tự.
  - Cổng còn đòi **bản nhận xét của người phản biện thật** và chữ ký đúng vai `INDEPENDENT_PEER_REVIEWER` (HUMAN-01…06). Máy không sinh, không ký thay.
  - Khi tới lượt, hệ chuẩn bị **gói ký G8**: A9, bản thảo, mẫu nhận xét, khối khai báo người phản biện.
  - Trạng thái hiện tại:

| Đề tài | Khâu đang mở | G8 |
|---|---|---|
| C1a | G0 (CAPA-20261203-01) | chưa tới lượt |
| BTM | G2 | chưa tới lượt |

---
*Nguồn số đo: lệnh chạy ngày 08/12/2026 trên worktree `~/.ebm-worktrees/yk-g8-khoa-he-20261208` và cây chính (`buoc_dang_mo.py`, chỉ đọc). Cần bác sĩ kiểm chứng.*
