# GÓI QUYẾT ĐỊNH (TQ-11) — Chốt nội dung G0 trước khoá · Sổ đợt chuẩn cổng · Luật hiệu lực của chuẩn mới

Ngày lập: 16/12/2026 · Phiên: khoá cổng ổn định (con của phiên «Hệ thống nghiên cứu y khoa»).
Nhánh: `claude/khoa-cong-on-dinh-20261216` ở cả hai repo — PR y khoa drluanbv175/medical-ebm-automation#677 + PR gốc cặp (KHÔNG tự gộp vì là luật cổng).
Lời bác sĩ giao việc (nguyên văn): «Giải quyết từng vấn đề theo từng phiên riêng một cách hoàn chỉnh cho tôi để không bị
quên làm quá trình hoàn thiện bị nhầm lẫn».

Thẩm quyền: TQ-11. Gói này đụng LUẬT KHOÁ đã được bác sĩ duyệt ngày 03/12/2026: chuẩn khoá có đo, bốn bước, R-26…R-28.
Gói KHÔNG sửa bộ nguyên tắc đã khoá: `khoa_nguyen_tac.py` vẫn 🔒 8 khoá · 🔴 0, `nguyen_tac_cong.py` không đổi.
Phần đổi luật hiệu lực (câu hỏi B) CHƯA áp — chờ bác sĩ.

**QUYẾT ĐỊNH BÁC SĨ (ghi nguyên văn, 2026-12-16):**
- Câu A: «Phân xử nhãn trước» (chọn đường A1) rồi «Duyệt theo đề xuất» — trả lời bảng 8 nhãn: nhãn 1, 2, 4–8 theo bản ghi; nhãn 3 (PMID 40295132) giữ «gián tiếp» vì mẫu gồm người chăm sóc trả lời thay trẻ, không có số riêng cho người lớn tự trả lời.
- Câu bổ sung (2026-12-16, nguyên văn «Duyệt cả hai») — trả lời câu hỏi «duyệt (1) sửa luật G0-AUTO-09 để tính cả nguồn trực tiếp có DOI, và (2) cho phép lưu PDF bài doi:10.59354/ydth175.2023.227 để neo nguồn». Thi công (1): đợt chuẩn `DC-20261216-G0-DOI-TRUC-TIEP` (yk #677, TD-20261216-v1-48) — `tong_hop` được dẫn `doi:10.…` của bài trực tiếp chỉ có DOI; luật NỚI, đo 10 bản lưu G0 thật đều DAT, 0 khoá hiện hành bị ảnh hưởng; 4/4 đột biến bị bắt.
- Câu B: bác sĩ CHƯA nói «duyệt B1» ⇒ theo mục 8 của câu B, B2 áp khi cặp PR này được gộp (đây là suy theo gói, KHÔNG phải lời bác sĩ).
- Thi công (2026-12-16): CAPA-20261216-01 ở mỗi đề tài; mở C1a G0 v7 + G1 v6, BTM G0 v5 + G1 v5 với nguyên nhân `loi_he_thong` LH-01 (nhãn sai so với thang đã chốt 18/11, không phải quyết định mới); sửa bảng; C1a `doi_chieu_nguon_g0.py kiem` mã 0, G0/G1 PASS; đợt `DC-20261216-G0-NOI-DUNG` chuyển `hieu_luc` (yk #677 commit a5b61c04). BTM còn 2 nguồn chưa đo và luật G0-AUTO-09 chỉ đếm PMID trực tiếp (BTM chỉ còn 2 nguồn trực tiếp có DOI trong nước) ⇒ G0 BTM chưa khoá lại.

---

## Số đo căn cứ (đo sống 16/12/2026)

| Phép đo | Lệnh | Kết quả |
|---|---|---|
| Nguyên nhân gốc của các lần mở khoá | `python3 tools/so_khoa.py tan-suat` | 25 lần mở cổng trong 11 đợt (xem bảng dưới) |
| Tái hiện lỗi lịch sử trên bản lưu bất biến (fixture) | `pytest tests/test_doi_chieu_nguon_g0_20261216.py` | C1a v3 bắt ĐÚNG 4 nguồn của CAPA-20261214-01/-02; BTM v2 bắt ĐÚNG 3 nguồn; bản đã sửa không báo đỏ giả |
| Kiểm đột biến | `python3 tools/kiem_dot_bien_dinh_ky.py --chi <36 mã>` | 36/36 bị bắt (shard `config/dot_bien/khoa-on-dinh-noi-dung-g0-20261216.json`, gồm 3 đột biến bộ đọc toàn văn ngoại tuyến) + đột biến cũ KM-CK-NGUON-THAT vẫn bắt (37/37) |
| Sổ bản ghi nguồn phủ đủ | `python3 tools/doi_chieu_nguon_g0.py kiem --study <mã>` | C1a 57/57 nguồn có bản ghi; BTM 84/84 |
| Bảng G0 hiện hành (= bản đang khoá) | như trên | C1a v6: **6 lệch** · 0 chưa đo; BTM v4: **2 lệch** · 2 chưa đo |
| Mọi bản lưu G0 | `… kiem --ban-luu vN` | C1a v1–v6: 15·15·15·10·9·6 lệch; BTM v1–v4: 23·23·11·2 lệch |
| Tác động đợt lên khoá hiện hành | `python3 tools/dot_chuan.py tac-dong --dot DC-20261216-G0-NOI-DUNG` | 🔴 2/2 khoá G0 hiện hành không đạt: C1a G0 v6, BTM G0 v4 |

Phân bố 25 lần mở khoá theo nguyên nhân:

| Nguyên nhân | Số lần | Tỷ lệ | Ghi chú |
|---|---|---|---|
| `loi_noi_dung` | 15 | 60% | trung vị khoá → mở 25,9 giờ |
| `chuan_doi` | 6 | 24% | |
| `khac` | 3 | 12% | |
| `sua_sau_khoa` | 1 | 4% | |

24/25 lần mở xảy ra trong vòng 168 giờ sau lần khoá trước. Bốn CAPA lặp cùng nhóm ở cả hai đề tài: 03-01, 09-01, 14-01, 14-02.

**Quy trình lập bản ghi nguồn:**
- Bản ghi lập MÙ: người lập không nhìn nhãn hay ô bảng; lệnh `khung` chỉ cho nhóm và tiêu đề.
- Mọi câu neo được kiểm lại là có thật trong toàn văn được phép đọc hoặc trong tóm tắt PubMed có dấu băm.
- Khi đối chiếu, 5 bản ghi bị phân xử là SAI. Đã sửa bản ghi, KHÔNG sửa bảng:

| Nguồn | Bản ghi sai | Đã sửa thành | Căn cứ |
|---|---|---|---|
| 22548036 | `khac` | `hep_hon` | Bài có đo hài lòng khi so sánh công và tư |
| 35880766 | khái niệm gần | `khac` | Theo phân xử CAPA-20261214-02 |
| 42485647 | — | Delphi tạo bộ chỉ số | Áp 21/11 (3) chứ không phải (4) |
| 41916900 | khác khái niệm | `hep_hon` | Bài đo tỷ lệ làm UACR |
| 41358900 (ADA mục 9) | — | ⚪ | Không có toàn văn được phép để neo |

- Một dương tính giả của chính công cụ đã được vá: «mà bài tự khai» từng bị đọc là cách đo tự báo cáo (BTM 39487060).

---

## Phát hiện cần bác sĩ phân xử — nhãn mức liên quan của bảng ĐANG KHOÁ lệch thang 18/11 + 21/11

Máy KHÔNG sửa bảng đã khoá (P-13). Mỗi dòng dưới đây có:
- nhãn bảng ghi;
- nhãn máy suy từ bản ghi có câu neo;
- căn cứ trong thang.

Thang 18/11 (nguyên văn trong `g0_tong_hop.DINH_NGHIA_LIEN_QUAN`): «KHÁC NƯỚC hay khác bối cảnh VẪN là trực tiếp».

**C1a (G0 v6):**

| # | Nguồn | Bảng | Máy suy | Câu neo / căn cứ |
|---|---|---|---|---|
| 1 | PMID 32992600 — tổng quan hệ thống, hài lòng người bệnh ngoại trú ở bệnh viện tuyến ba Trung Quốc | gián tiếp | trực tiếp | toàn văn: 35 nghiên cứu, «45,930 outpatients». Bảng chỉ ghi lý do «bối cảnh Trung Quốc» |
| 2 | PMID 40995744 — phân tích gộp tỷ lệ hài lòng của người bệnh ngoại trú tại bệnh viện công Ethiopia | gián tiếp | trực tiếp | toàn văn: «pooled prevalence of patient satisfaction was 61.95%» |
| 3 | PMID 40295132 — cắt ngang, chăm sóc ban đầu Sierra Leone (n=290) | gián tiếp | trực tiếp | Bảng ghi «bối cảnh khác». Lưu ý: mẫu có người chăm sóc trả lời thay trẻ ⇒ bác sĩ có thể xếp «quần thể rộng hơn không có số riêng» ⇒ gián tiếp |
| 4 | PMID 39944421 — bệnh viện tuyến ba Ấn Độ (n=1298) | gián tiếp | trực tiếp | Bảng ghi «bối cảnh quần đảo Andaman» — trái thang 18/11 |
| 5 | PMID 16162387 — hai phòng khám tư tại TP.HCM (n=194) | gián tiếp | trực tiếp | tóm tắt: «comparing patients' satisfaction with outpatient care» |
| 6 | doi:10.52163/yhc.v64i6.841 — Đống Đa, đo bằng thang SERVQUAL | trực tiếp | gián tiếp | Ví dụ gián tiếp của thang 18/11: «chất lượng dịch vụ SERVPERF thay vì mức hài lòng chung». Bài vẫn báo «hài lòng chung 62,3%» suy từ SERVQUAL ⇒ bác sĩ có thể giữ «trực tiếp» kèm lý do |

**BTM (G0 v4):**

| # | Nguồn | Bảng | Máy suy | Câu neo / căn cứ |
|---|---|---|---|---|
| 7 | PMID 40667713 — Úc, chăm sóc ban đầu | trực tiếp | gián tiếp | Theo 21/11 (2): tỷ lệ kê SGLT2i tính trên MỌI người BTM, ở mọi mức eGFR. Mẫu số này khác «BTM có eGFR ≥ 20» của kết cục phụ 3b |
| 8 | doi:10.52389/ydls.v0i0.879 — BV 108, giám sát HbA1c và chọn thuốc hạ glucose | gián tiếp | không | Bài không đo xét nghiệm thận hay thuốc bảo vệ thận ⇒ khác khái niệm theo 18/11. Bảng dùng nguồn này như «tiền lệ phương pháp», một vai trò mà thang không có |

**BTM — 2 nguồn chưa đo được (⚪). Máy không đoán:**
- **PMID 41358900 (ADA 2026 mục 9):** tóm tắt PubMed chỉ là đoạn giới thiệu chung; kho chưa có toàn văn được phép đọc. Cần gom bản OA hoặc PMC rồi neo đoạn khuyến cáo SGLT2i ở BTM.
- **doi:10.59354/ydth175.2023.227 (Tạp chí Y dược thực hành 175):** toàn văn không được phép đọc và không có tóm tắt. Cần bản được phép đọc.

Nhận xét gốc: 5/6 lệch của C1a cùng một kiểu — nguồn khác nước bị ghi «gián tiếp». CAPA-20261214-02 không quét được kiểu lỗi này vì phạm vi CAPA chỉ gồm các mục kiểm máy đã nêu. Đây đúng là loại «lỗi nội dung lọt khoá» (60% nguyên nhân mở lại) mà chốt mới chặn được TRƯỚC khoá.

---

## Câu hỏi A — Gộp chốt nội dung G0 và kích hoạt đợt `DC-20261216-G0-NOI-DUNG`?

1. **Câu hỏi:** có đưa `doi_chieu_nguon_g0.py` vào chuẩn khoá G0 không? Nếu có, `so_khoa chup` sẽ từ chối khoá khi bảng lệch nguồn 🔴 hoặc chưa đo ⚪. Kèm theo, có kích hoạt đợt chuẩn và xử lý 2 khoá G0 hiện hành không đạt bằng MỘT CAPA có chủ đích không?
2. **Căn cứ:**
   - Số đo ở trên: 15/25 lần mở khoá là lỗi nội dung.
   - Tái hiện đúng lỗi CAPA-20261214-01/-02 trên bản lưu bất biến.
   - 36/36 đột biến bị bắt (+ KM-CK-NGUON-THAT).
   - Sổ bản ghi phủ 100% nguồn của hai bảng.
3. **Lựa chọn:**
   - **A1 — Duyệt, xử lý MỘT lần.** Bác sĩ phân xử 8 nhãn (giữ nhãn bảng kèm lý do, hoặc theo bản ghi). Hệ gom 2 nguồn ⚪ qua làn OA. Mở MỘT CAPA cho G0 của hai đề tài. Sửa bảng ở phiên bản mới. `doi_chieu_nguon_g0.py kiem` mã 0. Sau đó mới gộp PR, đặt đợt `hieu_luc`, rồi khoá lại C1a G0 v7 và BTM G0 v5 cùng lượt.
   - **A2 — Gộp nhưng chốt chỉ tư vấn**, không chặn khoá. Phải sửa mã để bỏ việc gộp vào trục trích dẫn.
   - **A3 — Hoãn:** PR để mở, khoá hiện tại giữ nguyên.
   - **A4 — Không:** đóng PR.
4. **Khuyến nghị: A1.**
   - Chốt chặn ngay đúng loại lỗi chiếm 60% số lần mở lại.
   - Gộp 8 nhãn vào một CAPA, thay cho cảnh lộ dần thành nhiều lần mở.
   - Nếu chọn A2, lỗi nội dung tiếp tục lọt khoá.
   - Nếu chọn A3, khoá đề tài C1a sẽ được ghi trên một bảng còn 6 nhãn trái thang đã chốt.
5. **Hệ quả:**
   - A1 mở G0 (và theo dây chuyền G1) của cả hai đề tài thêm MỘT lần, có chủ đích và có danh sách sẵn.
   - **Khoá đề tài C1a** (phiên khác đang làm) nên đợi quyết định này. Sau khi gộp, `khoa_de_tai` sẽ không nhận C1a G0 v6 là KHOA_DAT.
   - Từ đây, mọi bảng G0 mới phải có bản ghi nguồn có câu neo cho mọi nguồn. Đã dạy `tong-quan-y-van`, `dieu-phoi-g0`, `khoang-trong-nghien-cuu` và `dieu-phoi-nghien-cuu`.
6. **Đảo ngược / chi phí:**
   - Đảo ngược bằng revert PR. Dữ liệu đề tài không đổi; sổ bản ghi nằm ngoài nội dung khoá (không có tiền tố `G0_`).
   - Chi phí API: 0 USD. Tóm tắt lấy qua PubMed E-utilities miễn phí.
   - Chi phí người: phân xử 8 nhãn (mỗi nhãn một dòng: «giữ / theo bản ghi»).
7. **Hạn:** không có hạn quy định. Thứ tự phụ thuộc: nên quyết trước khi ghi khoá đề tài C1a.
8. **Lệnh ghi (sau lời bác sĩ):**
   - Bác sĩ nói, ví dụ: «duyệt A1; nhãn 1–5 theo bản ghi, nhãn 6 giữ trực tiếp vì …, nhãn 7–8 theo bản ghi».
   - Phiên ghi nguyên văn vào tệp CAPA rồi chạy lần lượt:
     ```
     python3 tools/capa.py mo --study <mã> --vai bac_si --ma <mã-tham-chiếu> --tu-tep <tệp-CAPA>
     python3 tools/so_khoa.py mo --study <mã> --cong G0 --capa <CAPA> --ly-do "<…>" --vai bac_si --ma <…> --nguyen-nhan quyet_dinh_bac_si --loi-bac-si "<nguyên văn>" --nhom-mo loi_noi_dung
     ```
   - Sửa bảng ở phiên bản mới. `python3 tools/doi_chieu_nguon_g0.py kiem --study <mã>` phải ra mã 0.
   - Đổi đợt `DC-20261216-G0-NOI-DUNG` sang `hieu_luc` kèm ngày duyệt, ngay trong PR này.
   - Bác sĩ bấm Merge cặp PR. Sau đó `so_khoa.py chup --ghi` khoá lại.

## Câu hỏi B — Luật hiệu lực của chuẩn mới đối với khoá ĐÃ có

1. **Câu hỏi:** khi một chuẩn cổng đổi, khoá làm TRƯỚC ngày hiệu lực của đợt có còn bị coi là «hết đạt» không? Câu hỏi này ảnh hưởng `chuan_khoa kiem-toan` và điều kiện (b) của `khoa_de_tai`.
2. **Căn cứ:**
   - 6/25 lần mở khoá (24%) là do chuẩn đổi, rải thành nhiều lần mở.
   - Tiền lệ hiệu lực tiến cứu cục bộ: `g0_quality_gate._mien_chuan_moi`, chuẩn G0-2026.2, hiệu lực 08/12/2026. Tuy vậy đợt đó vẫn được xử lý bằng mở lại qua CAPA-20261209-01, theo lời bác sĩ «(b) Duyệt (i)+(ii)+(iii)».
3. **Lựa chọn:**
   - **B1 — Hiệu lực tiến cứu tổng quát:** khoá trước ngày hiệu lực giữ nguyên; chỉ khoá mới phải đạt. Cần sửa `khoa_de_tai`/`chuan_khoa` (chưa thi công).
   - **B2 — Giữ luật hiện hành** (chuẩn mới áp cho mọi khoá), nhưng BẮT BUỘC đợt + `tac-dong` trước khi kích hoạt. Mọi khoá không đạt gom vào MỘT CAPA có chủ đích; kích hoạt = bác sĩ gộp PR. **ĐÃ THI CÔNG** trong PR này, không đổi luật cũ.
   - **B3 — Hoãn.**
   - **B4 — Không dùng sổ đợt.**
4. **Khuyến nghị: B2.**
   - Giữ đúng NGUYÊN TẮC TỔNG («chỉ chuyển sang bước tiếp theo khi bước hiện tại đã đạt chuẩn xác định trước»).
   - Biến nhiều lần mở rải rác thành một lần có danh sách.
   - B1 cho phép khoá đề tài mang lỗi đã biết.
5. **Hệ quả:**
   - B2: mỗi PR đổi chuẩn cổng phải thêm đợt vào `config/dot_chuan_cong.json` và đính kèm kết quả `tac-dong`. Luật tầng 2 đã ghi điều này.
   - B1: số lần mở giảm, nhưng đề tài có thể khoá với khoá cũ không đạt chuẩn hiện hành.
6. **Đảo ngược / chi phí:**
   - B2 đảo ngược bằng cách bỏ đợt khỏi sổ; không đổi dữ liệu.
   - B1 cần sửa luật khoá và chạy lại kiểm đột biến của `khoa_de_tai`/`chuan_khoa`.
7. **Hạn:** không có.
8. **Lệnh ghi:**
   - B2: bác sĩ gộp PR là đủ (đợt kích hoạt theo câu hỏi A).
   - B1: bác sĩ nói nguyên văn «duyệt B1». Phiên mở việc sửa luật trong một PR riêng, kèm gói chữ ký mới.

---

## Quan hệ với PR khác

- **yk #675** (phiên khoá đề tài C1a):
  - Thêm mốc LH-01 cho lần mở 14/12 23:10Z (kiểm lý do vị trí).
  - PR này KHÔNG thêm mốc LH-01, để khỏi trùng.
  - Phạm vi khác nhau: chốt nội dung rộng ở đây, kiểm lý do hẹp ở #675.
  - Có thể xung đột ở `runtime/manifests/agent_source_manifest.csv` và `config/khoa_he_thong.json` ⇒ gộp sau sẽ sinh lại manifest.
- **Mục kiểm soát thay đổi:**
  - Mã `TD-20261216-v1-46`, ghi lại ngày 16/12/2026 sau khi tàu gộp yk #682 vá cách cấp số (số lớn nhất trên sổ hợp vết + 1).
  - Mã cũ `TD-20261215-v1-41` đã bỏ: sự kiện của nó ghi nhầm vào vết của worktree, vết cây chính 0 sự kiện.
  - Sự kiện mới là #86 ở vết cây chính; đối chiếu sổ ↔ vết bắt buộc 0 lỗi; `kiem-thay-doi` CO_KIEM_SOAT.
  - Nếu gộp sau PR khác mang mục TD (vd yk #679, v1-42), hợp sổ theo mã, giữ mọi mục.
- **Gốc #789/#790:** cùng đụng `tong-quan-y-van.md` và `dieu-phoi-nghien-cuu.md`, nhưng khác khúc. Khối dạy mới đặt cách xa các khúc đó.

Cần bác sĩ kiểm chứng.
