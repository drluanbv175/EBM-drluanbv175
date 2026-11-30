# 30/11/2026 — Hòm việc báo «7 PR chờ gộp» 11 giờ sau khi đã gộp; chỉ mục bộ nhớ phình mà máy tự sửa không dời gì

## Triệu chứng (đo 30/11/2026, phiên bác sĩ hỏi «đã hoàn thiện… một cách tốt nhất chưa»)
- Hook mở phiên lúc 15:37 in: «🟠 👤 7 PR chờ bác sĩ gộp — gốc: #518 #520 #521 #522 #523 #524 · y khoa: #301».
  `gh pr view` cho thấy cả 7 PR ĐÃ GỘP từ 04:28 sáng hôm đó, `gh pr list` của hai repo đều rỗng.
  Bảng `state/hom-viec.json` được sinh lúc 04:15, tức trước khi gộp 13 phút.
- `chi_muc_bo_nho.py` báo 🟡 MEMORY.md 13.494/13.000 ký tự, nhưng kèm «0 mục dự án đã đóng ≥ 14 ngày nên dời». Vì vậy mục
  chỉ mục bộ nhớ của `tu_sua_chua.py` không có gì để làm, và chỉ mục cứ phình theo số phiên.

## Nguyên nhân
1. `hom_viec_mot_cua.py --doc --lam-moi-nen` chỉ làm mới khi bảng vắng hoặc cũ hơn `HAN_GIO = 12` giờ. Bảng 11,4 giờ được
   coi là tươi, dù mã đã đổi: gộp PR, rồi `tu_keo_repo.py` kéo về. Hook hòm việc chạy SONG SONG với hook `tu_sua_chua`
   (nơi kéo repo), nên không tự thấy lần kéo của chính phiên đó.
2. `chi_muc_bo_nho.py` dời mục đã đóng ở một tuổi cố định 14 ngày. Mỗi phiên thêm dòng nhanh hơn tốc độ các mục đủ tuổi,
   nên ngưỡng cảnh báo bị chạm mà công cụ không có hành động nào.

## Cách vá
- `hom_viec_mot_cua.py`:
  - `--lam-moi` ghi `dau_head`, tức HEAD cây chính hai repo, đo TRƯỚC khi sinh bảng.
  - `--doc` so `dau_head` với HEAD hiện tại (git cục bộ, không mạng). Lệch ⇒ nói rõ «⚠ mã đã đổi sau khi sinh bảng» và
    phóng làm mới ở nền.
  - Hạn tuổi 12 → 6 giờ, bằng `chot_hoi_quy_nen.py`.
  - Bảng cũ chưa có `dau_head`, hoặc repo không đo được ⇒ không suy là «đã đổi».
- `tu_keo_repo.py`: kéo được mã mới ⇒ gọi `sau_khi_keo` một lần (`main` truyền `phong_hom_viec_nen`), phóng làm mới hòm việc
  ngay trong phiên đã kéo. Module được nạp ở đầu tệp, ngoài `try`, nên tên sai sẽ vỡ to.
- `chi_muc_bo_nho.py`: không chỉ định `--tuoi` ⇒ tuổi TỰ CO 14 → 7 ngày khi đã chạm ngưỡng cảnh báo dòng hoặc ký tự.
  Luật GIỮ/DỞ không đổi; `--tuoi` chỉ định vẫn thắng.

## Kiểm hồi quy
- Test mới `tools/test_hom_viec_lam_moi_khi_ma_doi_20261130.py`.
- Thêm phép thử vào `test_tu_keo_repo_20261129.py` và `test_chi_muc_bo_nho_20261129.py`.
- Fixture `test_khoa_nen_ngoai_onedrive_20261129.py` chặn `dau_head`, vì phép thử đó chỉ kiểm chỗ đặt khoá và giả lập
  duy nhất lời gọi `tu_de_xuat_viec`. Assertion không đổi.
- 17 tệp test liên quan: 297 passed. Đột biến: 10/10 bị bắt, phục hồi xanh. BH154 xanh trên mã mới.

## Ghi kèm — nén sớm 40% CÓ hiệu lực, chỉ số hiển thị gây hiểu lầm
`get_usage` của app vẫn báo `autoCompactsAtPercent: 97`, dù `~/.claude/settings.json` có
`env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=40` và tiến trình phiên đã nhận biến (`echo` trong Bash ra 40).

Đo đúng chỗ là `compact_boundary.preTokens` trong jsonl phiên (cửa sổ 1.000.000 token):

| Giai đoạn | Mức token lúc nén |
|---|---|
| Trước 29/11 | ~967.000 |
| Sau 29/11 11:00 | 392.709 · 392.691 · 393.700 (≈ 40%) |

Muốn biết ngưỡng nén thật thì đọc `preTokens`, đừng đọc `autoCompactsAtPercent`.
