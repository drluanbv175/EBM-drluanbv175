# GÓI QUYẾT ĐỊNH — Bắt buộc chữ ký `ed1` · Triệu tập Hội đồng Khoa học máy (có phí) · 08/12/2026

> Việc 10 của `audit/DOI-CHIEU-YEU-CAU-HOAN-THIEN-HE-NGHIEN-CUU_20261207.md`. Hai quyết định độc lập. Phần I thuộc lớp bảo
> mật cổng G (đổi luật chấm chữ ký); phần II thuộc **TQ-08** (chi tiền). Máy chưa đổi gì, chưa gọi API. Cần bác sĩ kiểm
> chứng.

## Phần I — Bắt buộc chữ ký Ed25519 (`ed1`) cho phê duyệt cổng của đề tài thật

### I.1 Câu hỏi

Có đổi `ledger_approved()` để bản ghi phê duyệt cổng của đề tài thật **chỉ được tính khi ký `ed1`** (khoá bất đối xứng theo
vai), không nhận chữ ký HMAC `v4` nữa không?

### I.2 Căn cứ (đo 08/12/2026, repo y khoa)

- Khoá công Ed25519 đã phát cho **5/5 vai**: `config/gate_ed25519_pubkeys/` có `PI.pub`, `IRB.pub`, `STATISTICIAN.pub`,
  `DATA_MANAGER.pub`, `INDEPENDENT_PEER_REVIEWER.pub`.
- Sổ cái C1a (`exports/hai-long-benh-nhan-C1a-BVQY175/approval_ledger.json`): **11/11 bản ghi ký `ed1:role`**, 0 bản `v4`.
  BTM chưa có sổ cái (0 bản ghi).
- `ledger_approved()` (`tools/gate_contract.py`) hiện nhận cả `v4` (HMAC theo vai) lẫn `ed1`; `sign_approval()` đã ưu tiên
  ký `ed1` khi vai có khoá riêng trên máy (nâng cấp B, 15/08/2026).
- Con dấu niêm phong C1a (`approval_ledger.seal.json`) ký **HMAC `v4:shared`** — đi đường `sign_approval()` với vai rỗng khi
  máy có khoá chung. CLAUDE.md ghi: chưa ép `ed1` vì ép sai chỗ sẽ làm hỏng con dấu niêm phong. Vì vậy phạm vi đề xuất dưới
  đây **không đụng con dấu**.
- Giới hạn nói rõ: `ed1` cho phép bất kỳ ai kiểm chữ ký mà không cần giữ bí mật, và người chỉ có khoá HMAC chung không còn
  giả được phê duyệt. `ed1` không chứng minh các vai do những người khác nhau ký.

### I.3 Lựa chọn

| Mã | Lựa chọn |
|---|---|
| **A** | Bắt buộc `ed1` cho **bản ghi phê duyệt** của đề tài thật (`study_kind` ≠ `synthetic_test`); bản ghi `v4` của đề tài thật ⇒ `ledger_approved()` trả False kèm lý do. Con dấu niêm phong giữ HMAC như cũ. Đề tài giả lập giữ nguyên |
| **B** | A, và chuyển con dấu niêm phong sang `ed1` (niêm phong lại bằng khoá riêng của một vai — dùng khoá riêng là TQ-07 nên bác sĩ tự chạy lệnh niêm phong lại) |
| **C** | Hoãn — giữ nhận cả `v4` và `ed1` |
| **D** | Không làm |

### I.4 Khuyến nghị của hệ

**A.** Đo trước tác động: C1a 11/11 đã là `ed1` ⇒ **0 cổng bị chặn thêm**; BTM chưa có bản ghi. Vậy A khoá chặt luật về sau
mà không phải ký lại gì. B làm thêm phần con dấu nhưng phải động tới khoá riêng và tệp con dấu — nên tách thành bước sau.

### I.5 Hệ quả · đảo ngược · chi phí · hạn

- **Nếu duyệt A:** `gate_contract.py` thêm điều kiện (6) ở `ledger_approved()`; `approve_gate.py` từ chối ghi bản ghi `v4`
  cho đề tài thật (nói rõ vai nào thiếu khoá riêng `ed1` trên máy); chốt mới + đột biến (bản ghi `v4` đề tài thật phải đỏ,
  đề tài giả lập phải xanh, con dấu `v4:shared` vẫn xanh); `verify_hard_gate_count_consistency.py` và pytest đầy đủ; dạy
  `dieu-phoi-nghien-cuu` và 11 điều phối cổng. PR này chạm luật cổng ⇒ **không tự gộp**, trình bác sĩ gộp (TQ-12).
- **Nếu hoãn/không:** giữ nguyên; mục «`ed1` chưa bắt buộc» ở §2 bản đối chiếu giữ nguyên.
- **Đảo ngược:** một PR đảo điều kiện (6). **Chi phí:** 0 USD. **Hạn:** nên có trước lần ký cổng thật tiếp theo (C1a G0 v2).

## Phần II — Triệu tập Hội đồng Khoa học máy (`hoi_dong_khoa_hoc.py`, có phí)

### II.1 Câu hỏi

Có chi tiền Claude API để Hội đồng Khoa học máy chấm đề cương hai đề tài thật không, và chấm lúc nào?

### II.2 Căn cứ (đo 08/12/2026, `hoi_dong_khoa_hoc.py uoc-tinh`, 0 gọi API)

| Đề tài | Tài liệu | Chi phí điển hình | Trần ước tối đa |
|---|---|---|---|
| C1a (`hai-long-benh-nhan-C1a-BVQY175`) | ≈ 149 186 token | ≈ 1,05 USD | 3,86 USD |
| BTM (`btm-dtd2-ngoai-tru-BVQY175`) | ≈ 104 570 token | ≈ 0,91 USD | 3,24 USD |

- Hội đồng: 6 thành viên chấm độc lập + chủ tịch, Claude Opus 5.5, Batch API (−50%) và cache phần tài liệu; mọi nhận xét
  phải trích nguyên văn có số dòng, máy kiểm lại; kết luận do luật tất định. Vai trò tư vấn: không mở hay chặn cổng.
- Ma trận 8 nguyên tắc BTM còn 20 ô ⚪, tất cả vì Hội đồng Khoa học chưa họp hoặc khâu chưa tới.
- **Cả hai đề tài đang có CAPA-20261203-01 mở, đề cương đang sửa.** Hòm việc đã xếp các kiểm máy API «⏳ chưa tới lượt»
  cho tới khi CAPA đóng. Chấm bây giờ là chấm bản sắp thay.

### II.3 Lựa chọn

| Mã | Lựa chọn |
|---|---|
| **A** | Duyệt trước, chạy khi CAPA đóng: mỗi đề tài một lượt, trần 4 USD/đề tài (tổng ≤ 8 USD); hòm việc tự trình lại đúng lúc CAPA đóng để bác sĩ xác nhận lệnh chạy |
| **B** | Chạy ngay trên bản hiện tại (≈ 1,96 USD điển hình, trần 7,10 USD) |
| **C** | Hoãn — chưa duyệt chi |
| **D** | Không dùng Hội đồng Khoa học máy |

### II.4 Khuyến nghị của hệ

**A.** Chi trên bản đã khoá lại thì biên bản còn giá trị; chi bây giờ thì bản sửa CAPA làm biên bản hết hiệu lực (băm đổi).
Trần 4 USD/đề tài cao hơn trần ước tối đa của cả hai đề tài.

### II.5 Hệ quả · đảo ngược · chi phí · hạn

- **Nếu duyệt A:** máy ghi lời duyệt và trần vào sổ duyệt; khi CAPA đóng, hòm việc trình dòng chạy; chạy
  `hop --goi-api` rồi `bien-ban --ap-dung`; 20 ô ⚪ của ma trận được đo.
- **Nếu hoãn/không:** 20 ô ⚪ giữ ⚪ («chưa đo được», không bao giờ xanh).
- **Đảo ngược:** chưa nộp batch thì huỷ được; đã nộp thì tiền đã chi. **Hạn:** sau khi CAPA-20261203-01 đóng (hạn CAPA C1a
  20/12/2026, BTM 02/01/2027).

## Lệnh ghi (máy chạy SAU khi có lời duyệt nguyên văn)

```bash
# Phần I — repo y khoa, nhánh làm việc, PR riêng (không tự gộp)
~/.ebm-venv/bin/python -B -m pytest -q tests/ -k "gate_contract or approve_gate or ledger"
python3 tools/verify_hard_gate_count_consistency.py
# Phần II — chỉ sau khi CAPA đóng và bác sĩ xác nhận dòng chạy
python3 tools/api_khi_can.py --chay --duyet "<lời bác sĩ>"   # rồi: hoi_dong_khoa_hoc.py hop --study <mã> --goi-api
```

Cách trả lời gọn: «I: duyệt A · II: duyệt A» · «I: hoãn · II: B» · «không».

Cần bác sĩ kiểm chứng.
