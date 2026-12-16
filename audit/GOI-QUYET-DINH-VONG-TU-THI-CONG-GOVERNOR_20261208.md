# GÓI QUYẾT ĐỊNH — Vòng tự thi công cho Research Governor · 08/12/2026

> Việc 9 của `audit/DOI-CHIEU-YEU-CAU-HOAN-THIEN-HE-NGHIEN-CUU_20261207.md` (YC-12 🟡). Thẩm quyền: duyệt thiết kế; phần nới
> quyền lượt lịch nền thuộc **TQ-09**. Máy chưa xây gì. Gói này là dự thảo thiết kế. Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Có cho Research Governor (`dieu-phoi-nghien-cuu`) **tự nhận và tự làm** những việc 🤖 an toàn nằm ngoài 15 loại thẩm quyền
của bác sĩ không? Nếu có thì làm ở đâu: trong phiên Claude, hay cả trong lượt lịch nền không có người?

## 2. Căn cứ (đo 08/12/2026)

- Lời bác sĩ ngày 01/12/2026 (nguyên văn, đã ghi trong `config/research_governor.json → vai.loi_bac_si`): «Agent này sẽ thay
  tôi chịu trách nhiều điều phối cả hệ thống nghiên cứu.»
- Hiến chương `config/research_governor.json` (repo y khoa): 13 nguyên tắc · 28 yêu cầu · 21 chức năng. Mục
  `tham_quyen.duoc` đã cho phép: mở CAPA, mở khoá có kiểm soát theo CAPA, sửa tại nguồn trong worktree, sinh lại khâu sau,
  mở PR, gộp PR hệ thống khi CI xanh. Mục `tham_quyen.khong` có 9 điều cấm, gồm ký cổng, ghi sổ cái hay con dấu, ghi xác
  nhận người, cho qua cổng chặn, đổi nguyên tắc, đổi `decision`/`gradeLevel`, đụng khoá riêng, gộp PR chạm vùng cần duyệt.
- Nhịp duy nhất hiện nay: tác vụ lịch `ebm-governor-nghien-cuu-tuan` (`30 18 * * 0`, Chủ nhật 18:30), lệnh
  `governor_nghien_cuu.py luot --ghi`. Theo `sync/quyen-lich-nen.json`, lượt này **chỉ đo và báo**: cấm cờ
  `--ghi/--ap-dung/--write` với công cụ con, không khai `approve_gate`, `so_khoa chup`, `capa xac-nhan-pi`, `cho-qua`.
- Lượt gần nhất (`state/governor/luot-gan-nhat.json`, 06/12/2026 11:41 UTC): **9 việc hệ** (BTM 4, C1a 5), 4 khoá vỡ
  chuẩn (BTM), 18 việc chờ tới lượt, 1 việc chờ người, 0 gói ký. Ví dụ việc hệ: chấm sống lại G3 sau khi G1 sửa có kiểm
  soát; đo tiếp 5 cặp chưa đọc ở TN-KQ-10; đối chiếu 2 vế số liệu toàn văn C1a. Không việc nào trong số đó đã được máy tự
  làm — Governor phát hiện, xếp thứ tự, dựng gói, rồi chờ.
- Hòm việc (`tu_de_xuat_viec.py`, đo 08/12 05:50 bằng bản vá việc 6): 38 việc, trong đó 🤖 «máy tự lo» và 🛎 «chưa ai chạy»
  là những việc máy làm được nhưng cần một phiên mở ra chạy.

## 3. Dự thảo thiết kế (VTC-1…VTC-10)

**Phạm vi tự làm — ba loại, khai trong hiến chương ở khoá mới `tu_thi_cong.loai_duoc`:**

| Loại | Việc | Ví dụ từ lượt 06/12 | Gộp |
|---|---|---|---|
| A — đo lại | chạy lại chốt chỉ đọc của khâu để cập nhật trạng thái | `so_khoa.py kiem`, `cham_diem_nghien_cuu.py`, `tam_nguyen_tac_de_cuong.py` | không có PR |
| B — sinh lại tất định | sinh lại khâu sau từ khâu trước đã khoá, sửa máy móc, đồng bộ agent | `tu_sua_chua.py --ap-dung`, `dong_bo_agent_y_khoa.py`, bộ sinh G-sau từ G-trước | PR hệ thống, tự gộp khi CI xanh |
| C — sửa tại nguồn trong khâu đang mở theo CAPA | sửa đề cương/TLTK/bảng đúng phạm vi CAPA đã mở | 2 vế số liệu toàn văn C1a | **PR nháp**, KHÔNG tự gộp (TQ-12) |

**Ràng buộc:**

- **VTC-1 — Danh sách cho phép đóng:** chỉ chạy lệnh khớp mẫu đã khai trong `tu_thi_cong.loai_duoc`. Việc lạ ⇒ không làm,
  đưa vào hòm việc.
- **VTC-2 — Bộ chặn thẩm quyền trước mỗi việc:** đối chiếu 15 loại TQ (`sync/nguyen-tac-duyet.json`) và 9 điều cấm của
  hiến chương. Chạm một điều ⇒ không làm, chuyển dòng 👤 kèm gói 8 thành phần.
- **VTC-3 — Vùng cấm ghi kiểm bằng máy, không bằng lời hứa:** diff của mỗi việc không được chạm `approval_ledger*.json`,
  `*.seal.json`, `study_meta.json → gate_params/nguoi_duyet`, khoá công, `.claude/hooks/`, nguồn nguyên tắc đã khoá. Chạm ⇒
  huỷ worktree, ghi sự cố.
- **VTC-4 — Chạy thử mặc định:** `thi-cong` không cờ chỉ in kế hoạch; `--ap-dung` mới làm, trong worktree
  `~/.ebm-worktrees`, commit tiếng Việt, mở PR.
- **VTC-5 — Trần mỗi lượt:** tối đa 5 việc; một chốt đỏ ⇒ dừng cả lượt; `sync_safety_check.py` 🔴 ⇒ không bắt đầu.
- **VTC-6 — Đánh giá lại sau sửa:** chạy lại `luot` cho đề tài vừa làm; việc chỉ tính xong khi biến mất khỏi lượt mới.
- **VTC-7 — Vết kiểm toán ALCOA+:** mỗi việc một dòng `state/governor/thi-cong/<ngày>.jsonl` (lúc, việc, lệnh, băm
  trước/sau, mã thoát, PR).
- **VTC-8 — 0 USD:** không gọi Claude API, không mở Workflow hay nhiều agent. Việc tốn phí ⇒ gói chi (TQ-08).
- **VTC-9 — Công tắc tắt:** `thi-cong --tat` đặt cờ; lượt sau thấy cờ thì chỉ đo.
- **VTC-10 — Chốt và đột biến:** chốt cho VTC-1/2/3/5/9; mỗi chốt có đột biến làm đỏ đúng chỗ rồi phục hồi xanh.

## 4. Lựa chọn

| Mã | Lựa chọn |
|---|---|
| **A** | Duyệt VTC-1…10, **chỉ chạy trong phiên Claude** (phiên mở ra thấy dòng 🛎 thì chạy `thi-cong --ap-dung`). Lượt lịch Chủ nhật giữ nguyên chỉ đo |
| **B** | Như A, và thêm bước `thi-cong --ap-dung` loại A/B vào lượt lịch Chủ nhật — phải nới `sync/quyen-lich-nen.json` cho tác vụ đó (git commit/push, `gh pr create/merge`) |
| **C** | Duyệt có sửa (ghi rõ VTC nào đổi thành gì) |
| **D** | Hoãn — Governor tiếp tục chỉ phát hiện và dựng gói |
| **E** | Không làm |

## 5. Khuyến nghị của hệ

**A, xét lại B sau 4 lượt.** Lý do: (1) A khép đúng khoảng hở YC-12 («không tự nhận việc 🤖 rồi làm») mà không nới quyền của
lượt chạy không người — quyền phiên Claude đã có sẵn và bác sĩ thấy được; (2) loại C để PR nháp nên không vượt TQ-12;
(3) B đổi quyền của một tác vụ chạy khi không có ai nhìn, nên cần số liệu trước: đề xuất tiêu chí xét B là 4 lượt A liên
tiếp, 0 lần bộ chặn VTC-2/3 phải huỷ việc, 0 PR hệ thống bị hoàn tác.

## 6. Hệ quả · đảo ngược · chi phí · hạn

- **Nếu duyệt A:** repo y khoa thêm khoá `tu_thi_cong` vào hiến chương (chức năng, không đổi tầng nguyên tắc), lệnh
  `governor_nghien_cuu.py thi-cong [--ap-dung|--tat]`, chốt VTC-1/2/3/5/9 kèm đột biến, dạy `dieu-phoi-nghien-cuu` và 11
  điều phối cổng. YC-12 đo lại. Việc hệ của lượt 06/12 (9 việc) là lô thử đầu tiên.
- **Nếu B:** thêm thay đổi `sync/quyen-lich-nen.json` và SKILL.md của tác vụ lịch (nguồn git `sync/scheduled-tasks/`).
- **Nếu hoãn/không:** YC-12 giữ 🟡; việc hệ tiếp tục chờ một phiên làm tay.
- **Đảo ngược:** `thi-cong --tat` có hiệu lực ngay; gỡ hẳn bằng một PR. PR hệ thống đã gộp hoàn tác bằng `git revert`.
- **Chi phí:** 0 USD. **Hạn:** không có hạn cứng; nên có trước khi CAPA-20261203-01 của C1a tới hạn (20/12/2026), vì
  phần việc hệ của CAPA đó là lô thử phù hợp.

## 7. Lệnh ghi (máy chạy SAU khi có lời duyệt nguyên văn)

```bash
# repo y khoa — nhánh làm việc, PR riêng
# 1) ghi lời duyệt nguyên văn + ngày vào config/research_governor.json → tu_thi_cong.loi_duyet; khai loai_duoc theo bản duyệt
~/.ebm-venv/bin/python tools/governor_nghien_cuu.py hien-chuong     # hiến chương vẫn truy nguyên đủ
~/.ebm-venv/bin/python tools/governor_nghien_cuu.py thi-cong        # chạy thử: in kế hoạch, không làm gì
python3 tools/kiem_dot_bien_dinh_ky.py --chi <mã đột biến VTC>
```

Cách trả lời gọn: «duyệt A» · «duyệt B» · «duyệt, sửa VTC-x thành …» · «hoãn» · «không».

Cần bác sĩ kiểm chứng.
