# 05/12/2026 — Trước–sau không nhóm chứng chạy trọn vòng G0→G10 (M7 bước 3): 12 khoảng hở sửa tại nguồn

**Phạm vi:** kịch bản giả lập `cohort_truoc_sau` (`ZZCANARY-THUAN-TAP-TRUOC-SAU`, biến thể `before_after` của
`tools/bien_the_thiet_ke.py`, mã chuỗi `cohort`) ở repo y khoa. Năm lượt trọn vòng (ts1–ts5); mỗi khoảng hở một lượt
bắt được được sửa ở NGUỒN của khâu đó, có test và đột biến, rồi mới chạy lại.

**Kết quả lượt ts5 (chế độ CI: `USE_MOCK_SOURCES=true GIA_LAP_A12_CHI_KHO=1`, đo 05/12/2026):** G2–G10 PASS, G10
`PASS_G10_RELEASE_PACKAGE_LOCKED`, G10-AUTO-03 PASS, 0 ô lỗi máy, đề cương nộp mã 0, K1–K7 đạt, G6 vẽ đủ 5 biểu đồ.
Đây là giả lập — không phải đề tài thật, không ký cổng nào.

## Khoảng hở và cách vá

1. **SAP G4 mang câu của thiết kế có nhóm** (§3/§4/§5/§6/§9: so sánh đặc điểm nền giữa các nhóm, «complete case + MI»,
   hỏi liệt kê biến đa biến, gán đa trị) — mâu thuẫn với phân tích chính ghép cặp không hiệu chỉnh. Vá: câu lấy từ sổ
   biến thể (`bien_the_thiet_ke.sap_g4`); §6 «phân tích chính là complete case (ca đầy đủ) cho dữ liệu thiếu» (cụm «dữ
   liệu thiếu» cùng dòng cho K17 STROBE 12c / TREND 11; câu cũ «không gán đa trị» làm hợp đồng SAP đọc thành gán đa trị).
2. **G4-AUTO-04 đòi EPV/VIF cho mọi thiết kế** ⇒ bộ giả lập phải chèn «EPV ≈ 62 biến cố / 1 tham số». Vá: biến thể
   không có mô hình đa biến được miễn CHỈ khi §5 mang trọn lời khai của sổ (bất kể dấu câu bộ văn phong đổi).
3. **Đề cương nộp in «Nhóm phơi nhiễm / không phơi nhiễm»** và bỏ trống TREND 2004 mục 4/8/9. Vá:
   `khoi_can_thiep_truoc_sau` — mục 8 (phân bổ) từ sổ (`de_cuong_nop`), mục 4/9 là khai báo của PI ở G1 (chưa khai ⇒
   «………», K17 báo đúng mục); STROBE 8 lấy câu đo lường của sổ. TREND chỉ kiểm chứng trên văn bản trước–sau ⇒ miễn
   «chưa đo được» RIÊNG biến thể này.
4. **G7 §2 Giới thiệu:** `_cite(pmids[3:], 2)` đánh số lại từ [1]; ≤ 3 PMID ⇒ nhãn dính chữ («thế giớichưa có thông tin»).
5. **G6 khuôn Cox/logistic cho thiết kế không có biến phơi nhiễm** (`make_run_analysis_cli` sập khi `exposure=None`; ITS
   nhận CLI Cox ra HR vô nghĩa). Vá: `run_g6_auto._dac_thu` + `ap_cap_truoc_sau` — cặp lần đo THEO MA TRẬN (vai
   `do_truoc`, MT-13), không phơi nhiễm, không hiệp biến; CLI Python chỉ dẫn đường tới `chay_sap_g6`.
6. **Khung đề cương (`khung_bieu_bang`) và sổ sơ đồ luồng G6** chia «nhóm phơi nhiễm / không phơi nhiễm» của mã chuỗi;
   sổ ghi «Loại khỏi phân tích: thiếu dữ liệu kết cục chính» thay vì «không có lần đo sau». Vá: khuôn riêng
   `ve_bieu_do.MAU_SO_DO_LUONG["truoc_sau"]` (ghép cặp / hai mẫu) là nguồn CHUNG của G6, khung đề cương, đề cương nộp và
   bộ giả lập; bảng mục tiêu in hai lần đo + hiệu sau − trước, bảng chéo McNemar.
7. **K9 (hình bắt buộc):** tên sơ đồ ghép cặp không khớp tên hình bắt buộc. Vá: «Sơ đồ chọn đối tượng nghiên cứu và theo
   dõi qua hai lần đo (theo TREND)».
8. **STROBE 14c:** không tóm tắt thời gian theo dõi. Vá: `_ngay_hai_lan_do` — ngày lúc vào (biến ngày KHÔNG nhánh đầu
   tiên của từ điển) và ngày lần sau CÙNG logic nhánh với kết cục lần sau (đọc «Branching Logic»); chỉ khi ghép cặp.
   Kịch bản khai `ngay_do_sau` cùng nhánh tái khám, bộ sinh đặt trong cửa sổ 6 tháng ± 14 ngày, mất dấu để trống.
9. **STROBE 15:** bảng mục tiêu nhị phân không nêu SỐ NGƯỜI có kết cục. Vá: nhãn hàng «số người có kết cục, n (%)» +
   ghi chú cuối bảng.
10. **G0 bị soạn lại sau G2 (G10-AUTO-03 FAIL).** Nguyên nhân gốc: `gia_lap_van_ban_tac_tu.TU_THIET_KE` thiếu thuật ngữ
    before-after/pre-post/ITS ⇒ khối thiết kế của truy vấn PubMed bị tính là KHÁI NIỆM ⇒ tổng hợp G0 đòi bài khớp cả
    khối thiết kế ⇒ 0 bài trực tiếp ⇒ G0 phải soạn lại sau khi G2 đã khoá. Vá: thêm thuật ngữ thiết kế; PMID 19321009 xếp
    trực tiếp từ nền G0.
11. **Bản thảo G7 in «năm None»** ⇒ bộ kiểm ô lỗi máy (Q5) chặn G7. Chuỗi: số phát hành theo quý chỉ có
    `PubDate/MedlineDate` («2024 Jan-Mar 01»); `PubMedClient._parse_efetch` chỉ đọc `PubDate/Year` (hai bộ phân tích khác
    cùng tệp đã lùi về `MedlineDate`) ⇒ nền G0 `"year": null` ⇒ `build_pmid_meta` làm `str(None)`. Vá ba lớp: connector lùi
    về năm ĐẦU của `MedlineDate` (không đoán khi không có năm), `build_pmid_meta` không biến None thành chuỗi, G7 §2/tham
    khảo dùng ô chờ «[CẦN năm xuất bản — tra PubMed]» / «[Năm]». Hai bài đối chiếu PubMed 05/12/2026: PMID 37267122
    (DOI 10.1097/NCQ.0000000000000726, năm 2024) và PMID 42265816 (DOI 10.1097/JAC.0000000000000556, năm 2026) — sửa năm
    trong fixture nền G0 theo PubMed, không đoán.
12. **Sổ đột biến định kỳ:** thay đổi `bien_the_thiet_ke` (`_theo_ghep`) và `run_g6_auto._nhan_hiep_bien(paired=…)` làm 8
    mục cũ mất chỗ neo (KC-ITS-A7-HIEP-BIEN, KC-ITS-BT-{TUONG-TAC,NHIEU,NHAN,BAN-THAO}, KC-ITS-HINH-BT,
    M7-G6-SAP4-{CHON,GHEP}) — neo lại vào dòng thi hành mới, cùng phép đột biến. Sổ không nhận `moi` rỗng ⇒ đột biến «xoá
    dòng» viết thành dòng chú thích tương đương.

## Sự cố công cụ trong lúc vá

- **Script vá cắt rỗng tệp nguồn trên Python 3.14:** `write_text(…)` với tham số sai làm tệp bị mở ghi (cắt rỗng) TRƯỚC
  khi Python báo lỗi tham số. Khôi phục từ bản sao lưu trong scratchpad. Luật làm việc: script vá luôn sao lưu trước,
  ghi bằng `newline="\n"` đúng chữ ký, kiểm mỗi phép thay khớp đúng 1 lần.

## Kiểm hồi quy

- Test (repo y khoa): `tests/test_truoc_sau_tron_vong_20261205.py` (40 hàm), `tests/test_truoc_sau_gia_lap_20261205.py`
  (22), `tests/test_pubmed_medline_date_20261205.py` (4, ngoại tuyến — XML tự dựng theo cấu trúc efetch).
- Đột biến: 46 mục mới `M7B3-*` trong `config/dot_bien_dinh_ky.json`, `tools/kiem_dot_bien_dinh_ky.py --chi …` trên
  worktree tạm của HEAD: «mọi đột biến bị bắt» (05/12/2026).

## Khoảng hở có từ trước — CHƯA sửa trong lượt này (ghi nhận, không phải đạt)

- `gia_lap_van_ban_tac_tu.khoi_khai_niem` bỏ khối khi số thuật ngữ thiết kế/bối cảnh × 2 ≥ tổng (tức ≥ một nửa), trong
  khi docstring ghi «phần lớn». Đột biến `<` → `<=` ở ngưỡng SỐNG SÓT với 152 test sẵn có ⇒ không có test biên. Cần quyết
  định ngưỡng đúng (một nửa hay quá nửa) rồi thêm test biên — không tự chọn trong lượt này.
- `khung_bieu_bang._ngay_hai_lan_do` lấy biến ngày KHÔNG nhánh ĐẦU TIÊN làm ngày lúc vào — bộ biến có ngày không nhánh
  khác đứng trước (vd ngày lập phiếu) sẽ cho thời gian theo dõi sai. Agent `bien-so-nghien-cuu` đã được dạy giới hạn này.
