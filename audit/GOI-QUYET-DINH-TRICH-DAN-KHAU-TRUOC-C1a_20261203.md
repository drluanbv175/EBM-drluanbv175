# Gói quyết định — trích dẫn ở các khâu TRƯỚC của đề tài C1a sau khi thay 11 TLTK (03/12/2026)

> Đề tài: `hai-long-benh-nhan-C1a-BVQY175`. Gói theo NTD-00 (đủ thông tin · tiêu chí rõ · đánh giá khách quan · xem
> xét tác động), 8 thành phần. Thuộc danh mục thẩm quyền của bác sĩ: mở lại khâu đã khoá (G1, G3) và ký lại SAP.
> Máy đã làm xong phần của mình ở khâu đề cương nộp (PR y khoa #490). Cần bác sĩ kiểm chứng.

## 1. Câu hỏi
Đề cương nộp đã thay 11 TLTK không lấy được toàn văn (PR #490). Bốn văn bản ở các khâu TRƯỚC vẫn dẫn nguồn đã bỏ. Có
sửa các văn bản này cho khớp danh mục mới không, và sửa theo cách nào?

## 2. Căn cứ (đo sống 03/12/2026, worktree PR #490)
- `tools/nhat_quan_xuyen_cong.py --study hai-long-benh-nhan-C1a-BVQY175`: trục `trich_dan_tong_quan` 🟡. Nguồn đã bỏ
  khỏi đề cương nộp nhưng văn bản khâu trước còn dẫn:

| Khâu | Văn bản | Nguồn còn dẫn | Trạng thái khâu |
|---|---|---|---|
| G1 | `G1_A2_PROTOCOL_DESIGN_…md` | Thach 2023 (PMID 34445940) | ĐÃ KHOÁ (sổ khoá) |
| G3 | `study_meta.json → gate_params.G3.*_source` | Campbell 2005 (PMID 16279131) — căn cứ ICC | ĐÃ KHOÁ |
| G4 | `G4_A5_SAP_FINAL_…md` (v1.5, nháp) | Eldridge 2006 (doi:10.1093/ije/dyl129), Maxwell & Cole 2007 (PMID 17402810), Imai 2010 (PMID 20954780), VanderWeele 2016 (PMID 26653405) | chưa ký sổ cái |
| G10 | `DE_CUONG_THONG_NHAT_…md` + bản cũ (`De-cuong_…`, `Bai-bao-giao-thuc_…`, `_bang-doi-chieu-nguon.md`) | Thach 2023; doi:10.1080/00185868.2021.1969871 | sinh lại được |

- Luật toàn văn của bác sĩ (18/11/2026): «tất cả trích dẫn cho nghiên cứu … phải luôn là toàn văn, nếu không phải toàn văn
  và không thể lấy được toàn văn thì loại bỏ». Lời bác sĩ 03/12/2026: «Tôi không thể đăng nhập, tìm các nguồn và tài liệu
  tham khảo khác phù hợp đủ tiêu chuẩn giúp tôi».
- Quyết định cũ phải đặt cạnh: 18/11/2026 «Riêng với đề tài C1a hãy giữ lại trích dẫn đủ tiêu chuẩn của nghiên cứu y khoa
  chuẩn» (`GIU_TRICH_DAN_CHUAN_…json`). Hồ sơ PI G10 ngày 20/11 có lựa chọn (iv) «loại khỏi đề cương». Lời 03/12 là lựa
  chọn MỚI HƠN cho đúng 11 nguồn này; với các nguồn khác, quyết định 18/11 giữ nguyên.
- NGUYÊN TẮC TỔNG: sửa tại nguồn của khâu → kiểm bằng chốt của khâu → khoá → mới sinh lại khâu sau.
- Mọi nguồn thay đã có toàn văn mở, đã kiểm rút bài: sổ `KIEM_RUT_BAI_TRICH_DAN_<C1a>.json` 63/63 «ok» (PubMed 43 ·
  Crossref 20), ngày 03/12/2026.
- **Ghi chú phương pháp cho thống kê viên** (gắn với SAP §5, phân tích thăm dò trung gian):
  - Tingley 2014, J Stat Softw 59(5), Bảng 1 (DOI 10.18637/jss.v059.i05): khi mô hình kết cục là thứ bậc (`polr`),
    gói `mediation` chỉ ước lượng được bằng bootstrap phi tham số (`boot = TRUE`).
  - SAP C1a dòng 161 ghi mô phỏng quasi-Bayes «cùng thuật toán Imai 2010 mà gói `mediation` cài đặt» ⇒ hai chỗ không
    khớp; ngoài ra KTC của phân tích trung gian cần tính đến gom cụm theo bàn khám.

## 3. Lựa chọn
- **A — sửa tại nguồn từng khâu (khuyến nghị):**
  - SAP sửa đổi v1.6, chỉ đổi phần trích dẫn (Eldridge → Rutterford 2015, Maxwell & Cole → Goldsmith 2018, Imai 2010 →
    Tingley 2014, VanderWeele 2016 → Smith & VanderWeele 2019, đúng như đề cương nộp), kèm ghi chú polr/bootstrap ở trên.
  - Mở lại G1 và G3 có kiểm soát thay đổi (CAPA): thay Thach trong A2 và Campbell trong `*_source` bằng nguồn đã dùng ở
    đề cương nộp ([19, 21, 26] và Singh 2015), chạy quality gate, khoá lại.
  - Sinh lại đề cương thống nhất G10.
- **B — chỉ SAP v1.6 + G10**, giữ nguyên G1/G3 đã khoá.
- **C — hoãn** tới trước khi trình gói G2 (IRB).
- **D — không sửa**: giữ nguồn cũ ở các khâu trước.

## 4. Khuyến nghị
**A.** Đây là cách duy nhất đưa trục `trich_dan_tong_quan` về 🟢 mà không lách: lỗi nằm ở khâu nào thì sửa tại nguồn khâu
đó rồi khoá lại.

## 5. Hệ quả
- A: G1 và G3 mở rồi khoá lại, có vết trong sổ khoá và CAPA; thống kê viên đọc và ký lại SAP v1.6; G10 sinh lại; trục
  về 🟢. Nội dung khoa học của G1/G3 không đổi, chỉ đổi nguồn dẫn.
- B: trục vẫn 🟡 (A2 và G3 còn dẫn Thach, Campbell, hai nguồn không có toàn văn), trái luật toàn văn 18/11.
- C: nếu trình G2 trước khi sửa, hồ sơ IRB sẽ mang văn bản lệch với đề cương nộp.
- D: trái luật toàn văn 18/11 và trái lời 03/12.

## 6. Đảo ngược · chi phí
- Đảo ngược được: mọi thay đổi qua git + PR; mở khoá có bản ghi `MO_KHOA` trong sổ khoá, khoá lại bằng `so_khoa.py chup`.
- Chi phí máy: chạy lại `run_g1_auto.py`, `run_g3_auto.py`, quality gate G1/G3, sinh lại G10 — 0 USD API.
- Chi phí người: thống kê viên đọc phần SAP thay đổi (trích dẫn + ghi chú phương pháp).

## 7. Hạn
Trước khi trình gói G2 (IRB) — bước tiếp theo của C1a theo hòm việc.

## 8. Lệnh ghi
Bác sĩ nói, ví dụ: «duyệt gói trích dẫn khâu trước C1a: A». Khi đó hệ sẽ:
1. `python3 tools/capa.py mo --study hai-long-benh-nhan-C1a-BVQY175 --vai bac_si --ma <tham chiếu lời duyệt> --tu-tep <phiếu CAPA>`
   (phạm vi `khau_phai_mo_lai: [G1, G3]`, nguyên nhân gốc: nguồn không lấy được toàn văn).
2. `python3 tools/so_khoa.py mo --study hai-long-benh-nhan-C1a-BVQY175 --cong G1 --capa <mã CAPA> --ly-do "thay nguồn không có toàn văn theo lời bác sĩ 03/12" --vai bac_si --ma <tham chiếu>`
   rồi lặp lại cho G3.
3. Sửa tại nguồn → quality gate → khoá lại → soạn SAP v1.6 làm gói ký cho thống kê viên → sinh lại G10 → mở PR.

Chọn B, C hoặc D thì hệ chỉ ghi lời bác sĩ và giữ nguyên trạng thái các khâu.

Cần bác sĩ kiểm chứng.
