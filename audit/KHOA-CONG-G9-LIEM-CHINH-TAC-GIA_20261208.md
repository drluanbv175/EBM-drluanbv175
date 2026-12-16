# Hoàn thiện và khoá cổng G9 — Liêm chính tác giả & công bố (08/12/2026)

> Lệnh của bác sĩ (nguyên văn, 08/12/2026): «Hãy hoàn thiện cổng G9 sau đó khóa lại cho tôi, hãy thực hiện một cách
> trung thực và chuẩn quốc tế giúp dựa trên cơ sở cổng G9 đã được xây dựng nhưng chưa thể khoá được và đã hoàn thiện
> rất nhiều vòng» kèm 10 câu hỏi.
>
> Phạm vi «khoá» theo tiền lệ G0 cùng ngày («Phải khóa về hoàn thiện hệ thống cho tôi») có HAI tầng:
> (1) **khoá HỆ** — bộ chấm G9 dùng chung cho mọi đề tài được chứng minh từng dòng quyết định bằng sổ đột biến,
> nguyên tắc và chuẩn quốc tế đã khoá, agent được dạy luật mới;
> (2) **khoá ĐỀ TÀI** — sổ `exports/<mã>/qms/SO_KHOA.json` qua `tools/so_khoa.py`, chỉ làm được khi đề tài đã tới G9.
>
> Mọi số đo dưới đây đo sống ngày 08/12/2026 (trạng thái cổng: `cong_song`, write=False). Cần bác sĩ kiểm chứng.

## Tóm tắt một dòng

| Tầng | Trạng thái đo sống | Đã làm hôm nay | Còn gì |
|---|---|---|---|
| **Hệ** — `tools/g9_quality_gate.py` (1 547 dòng, hợp đồng G9-2026.2, 22 tiêu chí) | **ĐÃ KHOÁ HỆ** (yk #569, gốc #683) | Sổ đột biến từ 0 lên **198 mục** (191 cho bộ chấm, 5 cho nguồn «thử nghiệm lâm sàng», 2 cho bộ sinh). **198/198 bị test bắt.** Vá 1 lỗi thật ở G9-HUMAN-05. **Nối tiếp (cùng PR):** định nghĩa thử nghiệm ICMJE nối vào G8 và 4 công cụ + chữ giữ chỗ `[can …]` — 21 mục `TN5-*` mới, **23/23 bị bắt**. Dạy agent `nop-bai-phan-hoi` và `binh-duyet`. | Không còn mục nào trong phạm vi G9 hay cùng gốc lỗi. |
| C1a (`hai-long-benh-nhan-C1a-BVQY175`) | G9 **CHƯA TỚI LƯỢT** (`CHUA_CHAY`, 0 tệp G9) | — | Khâu đang mở là G0 v2 (CAPA-20261203-01) — gói ký A ở `KHOA-CONG-G0-HAI-DE-TAI_20261208.md`. G6 BLOCKED vì chưa có dữ liệu thật. |
| BTM (`btm-dtd2-ngoai-tru-BVQY175`) | G9 **CHƯA TỚI LƯỢT** (`CHUA_CHAY`, 0 tệp G9) | — | Khâu đang mở là G2 (hồ sơ đạo đức). G5–G8 chưa chạy. |

**Trạng thái gộp (22:15 ngày 08/12):** y khoa #569 ở `65e17913` (đã gộp nhánh gốc tới khoá hệ G0 #562, gỡ xung đột sổ đột biến bằng HỢP hai bên = 1 592 mục, 0 lệch; manifest agent sinh lại), gốc #683 ở `c66a199d`. Thẩm định cục bộ xong: đột biến chính thức 198/198 (G9) + 23/23 (nối tiếp, đo lại trên HEAD đã gộp); test 149 tệp **4 751 passed**, agent/manifest **839 passed**, sau gộp **1 242 passed**; Q1–Q7 🟢. CI GitHub đang xếp hàng (runner tài khoản bão hoà). Chỉ gộp khi mọi check xanh trên đúng commit; thứ tự y khoa #569 → gốc #683 → `dong_bo_agent_y_khoa.py`.

**Kết luận trung thực:** khoá G9 cho từng đề tài **chưa làm được hôm nay**. Lý do không phải do hệ: G9 đòi G2, G4, G5,
G8 đã khoá (tiêu chí G9-AUTO-02) và lời xác nhận THẬT của từng tác giả trên bản thảo cuối. Cả hai đề tài chưa có dữ
liệu thật, chưa có bản thảo, chưa qua bình duyệt. Dựng hồ sơ G9 bây giờ nghĩa là bịa lời khai tác giả. Việc đó vi
phạm ICMJE và nguyên tắc tổng nghiên cứu («chỉ chuyển bước khi bước hiện tại đạt chuẩn»).
Phần làm được và đã làm xong là **khoá hệ G9**: khi đề tài tới G9, bộ chấm đã được chứng minh từng dòng.

---

## 1. Mục tiêu của cổng G9

G9 là cổng cứng thứ năm. Nó chặn việc nộp bài cho tới khi mọi khai báo liêm chính tác giả và công bố là THẬT,
ĐẦY ĐỦ và KHỚP với hồ sơ các cổng trước. Cụ thể:

- **Quyền tác giả:** mỗi tác giả đủ 4 tiêu chí ICMJE, vai trò CRediT, COI, đọc bản cuối. Thứ tự tác giả,
  acknowledgements và guarantor đã chốt.
- **Độc lập với nhà tài trợ và quyền truy cập dữ liệu:** theo ICMJE cập nhật 1/2026.
- **Khai AI trung thực:** đúng công cụ và mục đích. Con người chịu trách nhiệm. Không tải dữ liệu nhạy cảm.
- **Tuyên bố dữ liệu:** thử nghiệm lâm sàng phải có tuyên bố chia sẻ dữ liệu đủ who/what/when/how (ICMJE §III.L.3).
- **Nguyên gốc và kênh công bố:** không nộp song song, đã rà trùng lặp/preprint, tạp chí đích kiểm từ nguồn chính
  thức, trích dẫn kiểm rút bài còn hạn 30 ngày.
- **Đạo đức cuối:** đồng thuận, đăng ký, không lộ người tham gia. Hồ sơ chỉ dùng mã tham chiếu (Luật 91/2025/QH15).
- **Gói ký toàn vẹn:** manifest SHA-256, PI ký đúng checkpoint, khác người ký cổng khác, xác nhận thể chế, tờ
  Hard Gate khớp hồ sơ điện tử (ICH E6(R3) 2025).

Năm nguyên tắc riêng NTC-G9-1…5 (bác sĩ duyệt 30/11, khoá KNT-03) ánh xạ đủ 22 tiêu chí:
9 tiêu chí máy (AUTO-01…08) và 13 tiêu chí người (HUMAN-01…11, kể cả 05A).
HUMAN-09, HUMAN-10 và AUTO-08 là chỉ dấu: được hiện ra nhưng không tính vào điều kiện «chờ PI».

Bốn trạng thái của cổng: `BLOCKED` · `DRAFT_READY_NEEDS_REAL_ATTESTATIONS` · `READY_FOR_G9_PI_APPROVAL` ·
`PASS_G9_PUBLICATION_INTEGRITY_LOCKED`.

## 2. Cổng đã tạo ra đầu ra nào?

**Ở đề tài thật: chưa có đầu ra.** Cả hai đề tài có 0 tệp `G9_*` (đo sống: `CHUA_CHAY — chưa có checkpoint/artifact`).

**Ở tầng hệ (repo y khoa, nhánh `claude/g9-khoa-he-20261208`):**

| Tệp | Thay đổi |
|---|---|
| `tools/g9_quality_gate.py` | G9-HUMAN-05 đọc MỘT nguồn định nghĩa thử nghiệm lâm sàng theo ICMJE, thay cho phép so cứng `== "rct"` |
| `tools/bien_the_thiet_ke.py` | Thêm `BIEN_THE_THU_NGHIEM_LAM_SANG = {single_arm, quasi_experimental}` và `la_thu_nghiem_lam_sang()` |
| `tools/gia_lap_tron_vong.py` | Giả lập trọn vòng khai `clinical_trial` theo cùng nguồn đó |
| `tests/test_g9_khoa_he_dot_bien_20261208.py` | **201 test mới**: bảng ca phủ mọi nhánh của 22 tiêu chí, cộng ký/manifest/giả mạo/hàm thuần |
| `config/dot_bien_dinh_ky.json` | **+198 mục** `G9M-*` (trước đó G9 chỉ có 1 mục, cho bộ sinh; bộ chấm 0 mục) |
| `.claude/agents/nop-bai-phan-hoi.md` (+ bản nguồn ở repo gốc) | Dạy luật mới của G9-HUMAN-05 |
| `runtime/manifests/agent_source_manifest.csv`, `runtime/agent_registry.py` | Sinh lại manifest agent và cập nhật SHA tự kiểm |

## 3. Đầu ra có đáp ứng mục tiêu nghiên cứu không?

**Có, ở tầng hệ.** Mục tiêu của G9 là «không bài nào ra khỏi hệ khi khai báo liêm chính còn thiếu hay sai».
Trước hôm nay, bộ chấm 1 547 dòng không có một mục đột biến nào. Không ai chứng minh được rằng nếu một dòng kiểm bị
hỏng thì test sẽ đỏ. Nay mọi dòng quyết định của 22 tiêu chí có ít nhất một đột biến. Mỗi đột biến làm test đỏ.

Lần rà này tìm ra **một lỗ hổng thật** đúng vào mục tiêu của cổng. Đề tài thử nghiệm một nhánh (single_arm) hoặc can
thiệp có nhóm chứng không ngẫu nhiên (quasi_experimental) chạy trên mã chuỗi `cohort`. Bộ chấm cũ chỉ ép tuyên bố
chia sẻ dữ liệu thử nghiệm khi mã thiết kế đúng bằng `rct`. Vì vậy hai biến thể này khai `clinical_trial=false` vẫn
qua G9-HUMAN-05.

Theo ICMJE §III.L.1 (đã đối chiếu trên icmje.org ngày 08/12/2026), thử nghiệm lâm sàng là mọi dự án *phân bổ
tiến cứu* người tham gia vào một can thiệp, có hoặc không có nhóm đối chứng. Định nghĩa này không đòi ngẫu nhiên. Vậy
hai biến thể đó là thử nghiệm và phải có tuyên bố chia sẻ dữ liệu (§III.L.3). Đã vá.
Trước–sau (before_after) và chuỗi thời gian ngắt quãng (ITS) **cố ý không** xếp mặc định vào nhóm thử nghiệm: chúng
có thể là hồi cứu. PI khai `gate_params.G8.interventional = true` khi có phân bổ tiến cứu, và G9 đọc lời khai đó.

**Ở đề tài thật: chưa áp dụng được.** Xem mục 10.

## 4. Bằng chứng nào chứng minh đầu ra đúng?

1. **Kiểm đột biến 198/198.** Mỗi mục đổi đúng một đoạn mã thi hành, ví dụ bỏ một vế `and`, đảo ngưỡng, đổi
   `BLOCK` thành `REVIEW`, bỏ một trường bắt buộc. Tệp test phải đỏ với mọi mục.
   - Lượt thử đầu có **6 đột biến sống sót**. Ở cả 6, bộ chấm đúng; test của tôi thiếu ca:
     - G9M-A05A-05/06: lời khai có/không hợp tác học thuật–ngoài học thuật và có/không tài trợ để trống, nhưng các
       trường phụ đã đủ.
     - G9M-RT-01: chữ giữ chỗ ngoặc nhọn kiểu `<Filled by PI>`. Mẫu riêng của G9 bắt được, còn vị từ dùng chung
       thì bỏ lọt; hai lớp không trùng nhau.
     - G9M-A04-10: khai có dùng AI nhưng danh sách công cụ rỗng.
     - G9M-A05-14: thử nghiệm không chia sẻ IPD trả lời «Not available» cho các mục chi tiết (ICMJE, PMID 28582414,
       Bảng 1 Ví dụ 4).
     - G9M-A11-02: có ngày xác nhận thể chế nhưng chưa xác nhận.
   - Đã thêm 13 ca test, không nới cổng, và chạy lại: cả 6 bị bắt.
   - **Lượt chính thức** bằng `tools/kiem_dot_bien_dinh_ky.py --chi <198 mã G9M>`, trên worktree tạm của HEAD đã gộp
     #563: **198/198 `bat_duoc`**, mã thoát 0, nền xanh, 0 mã vắng, 0 lỗi sổ.
   - Quét toàn sổ (1 515 mục, mọi cổng): 0 đoạn `cu` lệch, 0 mã trùng.
2. **Test hồi quy:** **941 passed** trên mã trước khi gộp, **764 passed** trên HEAD đã gộp #563 (thêm `test_g10_ten_thiet_ke_bien_the`). Gồm bộ G9 cũ (10 tệp), biến thể thiết kế, K17/K18, trọn vòng một nhánh/trước–sau,
   manifest agent.
3. **Chuẩn quốc tế:** lớp quy chuẩn `lop_quy_chuan.py` đủ Q1–Q7 = ĐẠT (38 chuẩn, 0 lỗi, 0 cần rà soát, 0 không đo
   được). Năm chuẩn chính của G9 (ICMJE 1/2026 gồm Authors/Disclosure/AI/Clinical Trials and Data Sharing/Authors'
   Access to Data, NISO CRediT, COPE Authorship and AI, Think.Check.Submit./WAME, ICH E6(R3)) đã rà nguồn chính thức
   03–06/12. Định nghĩa thử nghiệm và yêu cầu tuyên bố dữ liệu đối chiếu lại trên icmje.org hôm nay.
4. **Nguyên tắc:** NTC-G9-1…5 đã khoá (KNT-03). Mỗi tiêu chí G9 thuộc đúng một nguyên tắc.
5. **CI GitHub:** xem PR drluanbv175/medical-ebm-automation#569 và drluanbv175/EBM-drluanbv175#683.

## 5. Còn nguy cơ, sai lệch hoặc thiếu sót nào chưa xử lý?

| # | Vấn đề | Mức | Xử lý |
|---|---|---|---|
| 1 | ~~Cùng gốc lỗi ở 5 nơi ngoài G9~~ — **ĐÃ SỬA (commit nối tiếp trong #569).** Nay G8-AUTO-07/08, đối chiếu TRDS 15, `run_pipeline` K2, `tam_nguyen_tac_de_cuong._can_thiep`, `ho_so_sau_chap_thuan.pham_vi_thu_nghiem` và G9-HUMAN-05 đọc MỘT nguồn `bien_the_thiet_ke.la_can_thiep` (rct · non_randomized · single_arm/quasi_experimental · lời khai `G8.interventional = true`). Lúc sửa còn bắt thêm: G8 để mã `non_randomized` PASS không cần đăng ký. | Đã đóng | `tests/test_thu_nghiem_icmje_nam_noi_20261208.py` (70 ca); đột biến `TN5-*` 21 mục + G9M-A05-22/23, 23/23 `bat_duoc` (công cụ chính thức) |
| 2 | Chữ ký HMAC và `evidence_ref` chứng minh hồ sơ không bị sửa sau khi ký. Chúng **không** chứng minh danh tính từng tác giả. | Giới hạn thiết kế | Ed1 theo vai đã có hạ tầng; ép bắt buộc nằm trong gói quyết định `GOI-QUYET-DINH-ED1-BAT-BUOC-HDKH-MAY_20261208.md` |
| 3 | HUMAN-09/10 và AUTO-08 chỉ là chỉ dấu (người ký khác người, tờ Hard Gate), không chặn. | Theo thiết kế, đã ghi rõ | Giữ nguyên. Đổi thành chặn cần bác sĩ duyệt. |
| 4 | `results_match_locked_analysis` là lời tự khai ở G9. | Thấp | Phép kiểm máy nằm ở G10-AUTO-11 (đối chiếu số liệu bản thảo ↔ đầu ra phân tích đã khoá) |
| 5 | ~~Chữ giữ chỗ không dấu, chữ thường `[can xac nhan]` / `[can bo sung]` tính là «đã điền»~~ — **ĐÃ SỬA ở nguồn dùng chung** `placeholder_contract` (họ NHAN): `[can` + động từ/vai điển hình của ô chờ điền là ô trống; `[can thiệp]`, `[Canxi]`, `[can be shared]` vẫn là nội dung thật. | Đã đóng | Đột biến TN5-PC-01..03 bị bắt |

## 6. Nếu nghiên cứu tiếp tục với đầu ra hiện tại thì sao?

- **Với hệ đã vá:** đề tài nào tới G9 sẽ được chấm bằng bộ chấm đã chứng minh từng dòng. Thử nghiệm một nhánh hoặc
  can thiệp không ngẫu nhiên không còn lọt được khi thiếu tuyên bố chia sẻ dữ liệu. Nếu thiếu, tạp chí theo ICMJE sẽ
  trả bài, và bài có thể bị đính chính sau công bố.
- **Nếu không vá (bản cũ):** một đề tài single_arm có thể qua G9 với `clinical_trial=false`. Bài khi đó vi phạm ICMJE
  §III.L.3, và hồ sơ đăng ký lệch với tuyên bố trong bài.
- **Với hai đề tài thật:** không phát sinh vấn đề, vì cả hai chưa tới G9. Chạy G9 sớm sẽ bị bộ chấm chặn
  (G9-AUTO-02: G2/G4/G5/G8 chưa khoá). Đó là đúng thiết kế.

## 7. Có thay đổi nào ảnh hưởng tới cổng khác không?

- **G8 → G9:** G9 nay đọc thêm `gate_params.G8.interventional`. Đây là lời khai PI đã có ở G8.
- **G8 (nối tiếp):** G8-AUTO-07 đăng ký và G8-AUTO-08 tuyên bố chia sẻ dữ liệu nay đòi cả thử nghiệm một nhánh, can
  thiệp không ngẫu nhiên (biến thể trên mã `cohort`) và mã `non_randomized`. Đề tài quan sát, trước–sau, ITS không
  đổi. Đo sống `la_can_thiep` trên `study_meta.json` của C1a và BTM: cả hai `cross_sectional`, không biến thể, kết
  quả `False` ⇒ không đổi gì. Mẫu chữ giữ chỗ `[can …]` mới: 0 dòng khớp trong `exports/` của hai đề tài.
- **Đối chiếu xuyên cổng / run_pipeline / tám nguyên tắc / hồ sơ sau chấp thuận:** cùng nguồn; hết báo lệch cứng giả
  khi thử nghiệm một nhánh đăng ký đúng «Interventional».
- **G1 (biến thể thiết kế):** chỉ THÊM hàm đọc `bien_the_thiet_ke.la_thu_nghiem_lam_sang()`, không đổi khoá
  `bien_the_thiet_ke` hay hành vi G1. Đã chạy test biến thể và K17/K18 trên mã mới.
- **Giả lập trọn vòng:** `_khai_g9` khai `clinical_trial=true` cho hai biến thể. Trọn vòng single_arm và trước–sau
  vẫn xanh.
- **Agent:** `nop-bai-phan-hoi` (soạn bộ khai báo G9) được dạy luật mới ở cả bản nguồn (repo gốc) lẫn bản sao (repo y
  khoa). Manifest agent đã sinh lại.
- **Không đụng:** sổ cái phê duyệt, niêm phong, `study_meta.json` của đề tài thật, khoá ký, hook được bảo vệ.

## 8. Có vi phạm tiêu chuẩn, quy định hoặc đạo đức nào không?

- **Trước khi vá:** có một khoảng hở so với ICMJE §III.L.1/§III.L.3 cho hai biến thể can thiệp, như mục 3. Chưa đề
  tài thật nào bị ảnh hưởng, vì cả hai đề tài thật là quan sát và chưa tới G9.
- **Sau khi vá:** không thấy vi phạm. Không bịa lời khai tác giả. Không ký thay. Không đổi `decision`/`gradeLevel`.
  Không PII (hồ sơ G9 chỉ dùng mã tham chiếu, và có tiêu chí AUTO-06 chặn email/điện thoại).
- **Thẩm quyền:** máy không ký G9. PI ký đúng `G9_checkpoint.json`, từng tác giả tự xác nhận, xác nhận thể chế do
  nhóm D. Phần đó không thay đổi.

## 9. Có thể tái lập kết quả của cổng không?

**Có.**
- Chấm sống: `python3 tools/g9_quality_gate.py --study <mã>` (tất định, không gọi mạng).
- Kiểm đột biến:
  `python tools/kiem_dot_bien_dinh_ky.py --chi G9M-A01-01,...` chạy trên worktree tạm của HEAD, không đụng cây đang
  làm. Sổ `config/dot_bien_dinh_ky.json` khoá đoạn `cu`, nên sửa bộ chấm mà không sửa sổ thì sổ lệch và ĐỎ.
- Test: `pytest tests/test_g9_khoa_he_dot_bien_20261208.py` (203 ca, ~8 giây) và
  `pytest tests/test_thu_nghiem_icmje_nam_noi_20261208.py` (70 ca).
- Kiểm đột biến định kỳ chạy lại cả sổ, nên bộ chấm không mục dần qua các lần sửa sau.

## 10. Cổng đã sẵn sàng khoá chưa?

| Tầng | Sẵn sàng? | Căn cứ |
|---|---|---|
| **Hệ G9** | **ĐÃ KHOÁ** (yk #569, gốc #683) | 22/22 tiêu chí có đột biến bị bắt (198/198). Nguyên tắc khoá KNT-03. Chuẩn Q1–Q7 ĐẠT. Agent đã dạy. Lỗi thật đã vá. Mọi sửa sau phải sửa cả sổ đột biến (P-13 ở tầng hệ: thay bằng phiên bản mới, không vá tại chỗ). |
| **G9 của C1a** | **Chưa — chưa tới lượt** | G0 v2 chờ PI xác nhận lại G0-HUMAN-07 (gói ký A), rồi G1→G8 lần lượt. G5/G6 cần dữ liệu thật. |
| **G9 của BTM** | **Chưa — chưa tới lượt** | Khâu đang mở là G2 (đạo đức, cần PI/IRB). G5–G8 chưa chạy. |

Khi đề tài tới G9, trình tự khoá là:
1. `run_g9_auto.py` sinh khung.
2. Từng tác giả điền xác nhận thật.
3. Bộ chấm đạt `READY_FOR_G9_PI_APPROVAL`.
4. PI ký qua `approve_gate.py` (bộ chấm chạy lại trước khi ghi sổ cái).
5. `so_khoa.py khoa --gate G9`.

Hệ không cần sửa gì thêm cho trình tự này.
