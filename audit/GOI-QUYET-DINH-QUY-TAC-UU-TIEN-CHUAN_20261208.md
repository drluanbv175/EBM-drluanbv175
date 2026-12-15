# GÓI QUYẾT ĐỊNH — Regulatory Layer: quy tắc ưu tiên khi hai chuẩn mâu thuẫn · 08/12/2026

> Việc 8 của `audit/DOI-CHIEU-YEU-CAU-HOAN-THIEN-HE-NGHIEN-CUU_20261207.md` (YC-19C 🟡). Thẩm quyền: **TQ-11** (nguyên
> tắc mới). Máy chưa ghi gì vào `config/lop_quy_chuan.json`; gói này là dự thảo. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Khi hai chuẩn trong sổ quy chuẩn đòi hai điều khác nhau cho cùng một việc (ví dụ luật Việt Nam, ICH, yêu cầu tạp chí),
hệ áp chuẩn nào — và có gắn chốt máy để mọi chuẩn trong sổ đều mang bậc ưu tiên không?

## 2. Căn cứ (đo 08/12/2026)

- Lời bác sĩ (YC-19C, nguyên văn): «Regulatory Layer (quy tắc ưu tiên chuẩn).»
- `config/lop_quy_chuan.json` (repo y khoa): **38 chuẩn**, Q1–Q7 🟢 (`python3 tools/lop_quy_chuan.py kiem`). Mỗi chuẩn
  có `ma`, `phien_ban`, `nguon`, `ap_dung_cong`, `dieu_khoan`, `ngay_ra_soat`… nhưng **không có trường bậc ưu tiên**,
  và sổ **không có khoá** `quy_tac_uu_tien`. Phép đo YC-19C đòi đúng hai thứ đó.
- Helsinki 2024 §10 (đọc trực tiếp trang WMA ngày 08/12/2026): nhà nghiên cứu phải xem xét chuẩn đạo đức, pháp lý,
  quy định của quốc gia nơi nghiên cứu và chuẩn quốc tế áp dụng; «No national or international ethical, legal or
  regulatory requirement should reduce or eliminate any of the protections for research participants set forth in this
  Declaration.» (WMA, 2024).
- Ba văn bản pháp luật Việt Nam đang có trong sổ: Luật 91/2025/QH15 (bảo vệ dữ liệu cá nhân, hiệu lực 01/01/2026),
  NĐ 356/2025/NĐ-CP, TT 43/2024/TT-BYT (Hội đồng đạo đức). Đề tài thật của hệ thực hiện tại BVQY175 ⇒ chịu pháp luật
  Việt Nam.

## 3. Dự thảo quy tắc (QTU-1…QTU-6)

**Bậc chuẩn** (gắn cho từng chuẩn ở trường `bac_uu_tien`):

| Bậc | Nhóm | Chuẩn trong sổ hiện nay |
|---|---|---|
| 1 | Pháp luật Việt Nam bắt buộc | LUAT-91-2025 · ND-356-2025 · TT-43-2024-BYT |
| 2 | Nguyên tắc đạo đức nền về bảo vệ người tham gia | HELSINKI-2024 · CIOMS-2016 |
| 3 | Hướng dẫn quản lý/kỹ thuật thử nghiệm và hồ sơ điện tử | ICH-E6R3 · ICH-E6R3-ANNEX2 · ICH-E8R1 · ICH-E9-1998 · ICH-E9R1 · CFR-21-PART-11 · FDA-ESERS-CI-2024 · EU-GMP-ANNEX-11 · ALCOA-PLUS-EMA-2023 · WHO-TRDS-1.3.1 · WHO-ICTRP |
| 4 | Liêm chính và đạo đức xuất bản | ICMJE-2026 · COPE · SINGAPORE-2010 · CREDIT-NISO |
| 5 | Chuẩn phương pháp và báo cáo | SPIRIT-2025 · CONSORT-2025 · STROBE-2007 · STARD-2015 · TRIPOD-AI-2024 · PRISMA-2020 · GRAMMS-2008 · COSMIN-2010 · SAP-GAMBLE-2017 · SAMPL-2015 · ASA-P-2016 · SPIN-BOUTRON · EQUATOR · TOP-2025 · FAIR-2016 · GRADE-2008 · FINER · REWARD-2014 |

**Quy tắc:**

- **QTU-1 — Đáp ứng đồng thời trước:** nếu làm được cùng lúc yêu cầu của mọi chuẩn áp dụng thì làm cả hai; khi hai
  yêu cầu cùng chiều nhưng khác mức, áp **mức chặt hơn** (ví dụ thời hạn lưu trữ dài hơn, bảo vệ dữ liệu rộng hơn).
- **QTU-2 — Không hạ bảo vệ người tham gia:** không chuẩn nào được dùng làm lý do giảm một biện pháp bảo vệ người tham
  gia đã có (Helsinki 2024 §10).
- **QTU-3 — Xung đột thật thì bậc nhỏ hơn thắng và DỪNG trình:** chỉ khi làm theo chuẩn này buộc vi phạm chuẩn kia mới
  gọi là xung đột thật. Khi đó bậc nhỏ hơn thắng (pháp luật Việt Nam trước), cổng liên quan ghi «xung đột chuẩn» và
  trình bác sĩ/Hội đồng đạo đức — máy không tự chọn rồi đi tiếp.
- **QTU-4 — Trong cùng bậc, chuẩn chuyên biệt thắng chuẩn chung:** chuẩn đúng thiết kế/giai đoạn thắng chuẩn tổng quát
  (SPIRIT cho đề cương, CONSORT cho báo cáo RCT; phần mở rộng thắng lõi trong phạm vi của nó).
- **QTU-5 — Cùng tổ chức, phiên bản hiện hành thắng bản cũ:** bản cũ chỉ dùng để đọc nghiên cứu lịch sử (CONSORT 2025
  thay 2010; ICH E9(R1) bổ sung E9 về estimand).
- **QTU-6 — Hướng dẫn của tạp chí đích:** áp ở G7–G9 như yêu cầu bổ sung ở bậc 4–5; không được hạ yêu cầu bậc 1–3.

## 4. Lựa chọn

| Mã | Lựa chọn |
|---|---|
| **A** | Duyệt nguyên văn QTU-1…QTU-6 và bảng bậc §3; máy gắn chốt (Q8) |
| **B** | Duyệt có sửa (ghi rõ dòng sửa); máy gắn chốt theo bản sửa |
| **C** | Hoãn — giữ nguyên; xung đột chuẩn tiếp tục xử lý từng ca, không có luật chung |
| **D** | Không làm — bác sĩ quyết từng ca khi gặp |

## 5. Khuyến nghị của hệ

**A.** Lý do: (1) QTU-2 lấy nguyên văn tinh thần Helsinki 2024 §10 — đã có trong sổ và đã được đọc lại hôm nay;
(2) QTU-3 không trao cho máy quyền tự chọn khi xung đột thật — máy chỉ phát hiện, ghi, và dừng trình, nên không vượt
thẩm quyền; (3) QTU-4/5 chỉ ghi lại cách hệ ĐANG làm ngầm (K17 chọn chuẩn theo thiết kế; sổ đã ghi phiên bản hiện hành),
biến nó thành luật kiểm được.

## 6. Hệ quả · đảo ngược · chi phí · hạn

- **Nếu duyệt:** `config/lop_quy_chuan.json` thêm khoá `quy_tac_uu_tien` (QTU-1…6, băm khoá kèm lời duyệt) và trường
  `bac_uu_tien` cho 38 chuẩn; `tools/lop_quy_chuan.py` thêm **Q8**: đỏ khi một chuẩn thiếu bậc hoặc bậc ngoài 1–5, khi
  văn bản quy tắc lệch băm đã duyệt, khi chuẩn mới vào sổ mà chưa xếp bậc. Kèm đột biến chứng minh Q8 bắt được. YC-19C
  đo lại tự động. Dạy agent `dao-duc-dang-ky`, `quan-ly-du-lieu`, `nop-bai-phan-hoi`, `dieu-phoi-nghien-cuu` cùng lúc.
- **Nếu hoãn/không:** YC-19C 🟡 giữ nguyên; không có gì hỏng.
- **Đảo ngược:** sửa bằng một lời duyệt mới (băm đổi ⇒ chốt đỏ tới khi duyệt lại). **Chi phí:** 0 USD.
- **Hạn:** không có hạn cứng; nên có trước khi đề tài thật đầu tiên vào G5 (Luật 91 và Part 11/Annex 11 cùng áp ở G5).

## 7. Lệnh ghi (máy chạy SAU khi có lời duyệt nguyên văn)

```bash
# repo y khoa — nhánh làm việc, PR riêng
# 1) ghi quy_tac_uu_tien + bac_uu_tien theo bản đã duyệt; thêm Q8 vào tools/lop_quy_chuan.py; thêm đột biến Q8 vào config/dot_bien_dinh_ky.json
python3 tools/lop_quy_chuan.py kiem
python3 tools/kiem_dot_bien_dinh_ky.py --chi <mã đột biến Q8>
```

Cách trả lời gọn: «duyệt A» · «duyệt, sửa QTU-x thành …» · «hoãn» · «không».

Cần bác sĩ kiểm chứng.
