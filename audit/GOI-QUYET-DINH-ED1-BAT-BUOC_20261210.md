# GÓI QUYẾT ĐỊNH YC-22 — Bắt buộc chữ ký `ed1` cho phê duyệt cổng cứng · 10/12/2026 · thẩm quyền TQ-11

> Gói riêng cho YC-22 (việc 10, `config/yeu_cau_hoan_thien.json`). Thay phần I của
> `audit/GOI-QUYET-DINH-ED1-BAT-BUOC-HDKH-MAY_20261208.md`; số liệu đo lại hôm nay. Máy chưa đổi gì trong luật cổng.
> Cần bác sĩ kiểm chứng.

## 1. Câu hỏi

Có sửa `ledger_approved()` (`tools/gate_contract.py`) để phê duyệt cổng của **đề tài thật** chỉ được tính khi ký `ed1`
(khoá Ed25519 bất đối xứng theo vai)? Khi đó chữ ký HMAC `v4` của đề tài thật sẽ không còn được nhận.

## 2. Căn cứ (đo 10/12/2026 trên cây chính repo y khoa, chỉ đọc)

- Khoá công Ed25519 đã có đủ **5/5 vai** trong `config/gate_ed25519_pubkeys/`: `PI.pub`, `IRB.pub`, `STATISTICIAN.pub`,
  `DATA_MANAGER.pub`, `INDEPENDENT_PEER_REVIEWER.pub`.
- Sổ cái C1a có **11 bản ghi, cả 11 đều ký `ed1:role`** và 0 bản ký `v4`. BTM chưa có sổ cái.
- Con dấu niêm phong C1a là `approval_ledger.seal.json`, ký `v4:shared` lúc 18/11/2026, `record_count` 11. CLAUDE.md §4 ghi:
  nếu ép `ed1` vào cả con dấu khi khoá riêng còn trên Mac thì con dấu hỏng. Vì vậy các lựa chọn A/B dưới đây không đụng con dấu.
- Hiện tại `ledger_approved()` nhận cả `v4` lẫn `ed1`. `sign_approval()` đã ưu tiên ký `ed1` khi vai có khoá riêng trên máy.
- Chốt đo của YC-22 là chuỗi `EBM_ED1_BAT_BUOC` phải nằm ở một dòng thi hành của `tools/gate_contract.py`. Hôm nay chuỗi này
  chưa có.
- Giới hạn cần nói rõ: `ed1` cho phép ai cũng kiểm được chữ ký mà không cần giữ bí mật, và người chỉ giữ khoá HMAC chung
  không giả được phê duyệt nữa. Nhưng `ed1` **không** chứng minh các vai do những người khác nhau ký. Bác sĩ đang kiêm mọi vai.

## 3. Lựa chọn

| Mã | Lựa chọn |
|---|---|
| **A** | Bắt buộc `ed1` cho mọi bản ghi phê duyệt của đề tài thật (`study_kind` ≠ `synthetic_test`). Thêm cờ `EBM_ED1_BAT_BUOC`, **BẬT mặc định**. Đề tài thật có bản ghi `v4` ⇒ `ledger_approved()` trả False, kèm lý do. Con dấu niêm phong vẫn HMAC; đề tài giả lập giữ nguyên |
| **B** | Như A nhưng cờ **TẮT mặc định**: máy chỉ cảnh báo, bác sĩ tự bật bằng biến môi trường khi muốn ép |
| **C** | Như A, cộng thêm chuyển con dấu niêm phong sang `ed1`. Phải niêm phong lại bằng khoá riêng của một vai, mà khoá riêng là TQ-07, nên bác sĩ tự chạy lệnh |
| **Hoãn** | Giữ nhận cả `v4` lẫn `ed1`. YC-22 ở «chờ bác sĩ» tới ngày bác sĩ hẹn |
| **Không** | Không làm. YC-22 đóng theo quyết định, ghi rõ «chưa xây» |

## 4. Khuyến nghị của hệ

**A.** Đo tác động: C1a 11/11 bản ghi đã là `ed1` ⇒ **0 cổng bị chặn thêm**. BTM chưa có bản ghi nào, nên từ lần ký đầu
tiên sẽ ký thẳng `ed1`. A khoá luật cho mọi lần ký về sau mà không ai phải ký lại. B để lại đường lùi về HMAC, tức vẫn còn
đúng lỗ hổng YC-22 muốn đóng. C động tới khoá riêng và tệp con dấu nên tách thành bước sau, khi cần.

## 5. Hệ quả

- **Nếu duyệt A:**
  - `gate_contract.py` thêm điều kiện ở `ledger_approved()`, đọc cờ `EBM_ED1_BAT_BUOC` (mặc định bật).
  - `approve_gate.py` từ chối ghi bản ghi `v4` cho đề tài thật, và nói rõ vai nào chưa có khoá riêng `ed1` trên máy.
  - Thêm chốt và đột biến cho ba trường hợp: bản ghi `v4` của đề tài thật phải ĐỎ; đề tài giả lập phải XANH; con dấu
    `v4:shared` phải XANH.
  - Chạy pytest đầy đủ và `verify_hard_gate_count_consistency.py`.
  - Dạy `dieu-phoi-nghien-cuu` và 11 điều phối cổng.
  - PR này chạm luật cổng nên **không tự gộp**. Hệ trình bác sĩ gộp theo §0.5.
- **Nếu B:** cùng mã như A nhưng cờ tắt mặc định. YC-22 vẫn đạt chốt đo, nhưng mức bảo vệ thực tế không đổi tới khi bác sĩ
  bật cờ.
- **Nếu hoãn hoặc không:** không có gì hỏng. Ký cổng vẫn chạy như hiện nay. Khoá hệ thống (`khoa_he_thong.py`) vẫn chờ YC-22
  đóng theo một trong hai cách: xây, hoặc quyết định «không làm».

## 6. Đảo ngược · chi phí

- **Đảo ngược:** một PR gỡ điều kiện mới, hoặc đặt `EBM_ED1_BAT_BUOC=0` trong môi trường (với A, đặt biến này để tắt). Không
  mất dữ liệu nào.
- **Chi phí:** 0 USD. Không gọi Claude API.

## 7. Hạn

Nên chốt trước lần ký cổng thật tiếp theo (C1a G2/G4 hoặc BTM G2). Không có hạn cứng.

## 8. Lệnh ghi (máy chạy SAU khi có lời duyệt nguyên văn)

```bash
# repo y khoa — nhánh làm việc mới từ origin/feat/r1-1-2-design-gap-remediation, PR riêng (không tự gộp)
# 1) ghi quyết định vào config/yeu_cau_hoan_thien.json → YC-22.duyet.da_duyet {ngay, loi_bac_si nguyên văn}
# 2) thi công điều kiện ed1 trong tools/gate_contract.py + approve_gate.py + test + đột biến
python3 tools/yeu_cau_hoan_thien.py kiem
python3 tools/verify_hard_gate_count_consistency.py
python3 tools/kiem_dot_bien_dinh_ky.py --chi <mã đột biến ED1-*>
```

Cách trả lời gọn: «YC-22 duyệt A» · «YC-22 duyệt B» · «YC-22 hoãn tới <ngày>» · «YC-22 không».

Cần bác sĩ kiểm chứng.
