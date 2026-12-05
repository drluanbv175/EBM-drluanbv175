# 05/12/2026 — Dự báo phá khoá báo «PHÁ KHOÁ» giả khi tệp nội dung cổng ở cây chính nằm ngoài git

**Phát hiện:** commit merge `origin/feat/r1-1-2-design-gap-remediation` vào nhánh G6 khối 1 (worktree
`~/.ebm-worktrees/yk-g6-khoi1-0512`) bị pre-commit repo y khoa chặn. `so_khoa.py du-bao --staged` báo G1 của
`btm-dtd2-ngoai-tru-BVQY175` «sẽ PHÁ KHOÁ». Merge này chỉ mang về đúng nội dung G1 của cây chính: 5 tệp G1 trùng byte
với origin.

**Nguyên nhân gốc:** G1 BTM vừa khoá phiên bản v2 trên cây chính (2026-12-05T03:03:11Z). Dấu khoá
(`so_khoa.noi_dung_khoa`) tính trên 13 tệp `G1_*`. Hai trong số đó là `G1_KINH_TE_Y_TE_…` và `G1_DE_XUAT_MT4_…`
(sinh ngày 19/11), nằm dưới luật `/exports/` của `.gitignore` nên chưa từng vào git. Mọi worktree đều vắng hai tệp này,
nên dấu khoá tính trên worktree luôn khác dấu đã khoá ⇒ báo đỏ giả.
Thay đổi đi qua git không thể làm đổi tệp ngoài git khi gộp vào cây chính. Vì vậy dự báo cần lấy chính bản ở cây chính
cho những tệp đó.

**Cách vá** (PR y khoa drluanbv175/medical-ebm-automation#520, `tools/so_khoa.py`):
- `tep_ngoai_git(cay_chinh, study)` dùng `git ls-files -z` để liệt kê tệp git đang theo dõi. Tệp có ở cây chính mà
  không được theo dõi là tệp ngoài git.
- `phu_ngoai_git(...)` chỉ lấp chỗ VẮNG ở worktree bằng bản cây chính, và theo đúng luật `tep_noi_dung` (bỏ `.bak`,
  checkpoint, QUALITY_REPORT).
- `noi_dung_khoa(..., phu=...)` dùng các tệp lấp chỗ đó khi tính dấu dự báo.
- Fail-closed ở ba chỗ:
  - Tệp git ĐANG theo dõi không bao giờ được phủ: sửa hoặc xoá vẫn chặn.
  - `git ls-files` lỗi ⇒ không phủ (báo thừa) và kèm ghi chú.
  - Chạy ngay trên cây chính ⇒ không phủ gì.

**Kiểm hồi quy:**
- `tests/test_so_khoa_du_bao_tep_ngoai_git_20261205.py` có 7 test. Trong đó một test đối chứng tái hiện đúng hành vi cũ
  (🔴 giả).
- Đột biến 4/4 bị bắt: phủ cả tệp theo dõi · bỏ điều kiện «vắng» · git lỗi vẫn phủ · phủ trên cây chính.
- Đo trên tình huống thật: `du_bao_repo(<worktree G6>)` cho `do: []`.

**Bài học:** chốt nào so nội dung worktree với một dấu tính ở cây chính đều phải hỏi tập tệp của hai bên có cùng một
nguồn hay không. Tệp ngoài git là phần git không chở được, nên bên worktree phải lấy bản cây chính chứ không coi là vắng.
Chỉ phủ chỗ vắng thì sửa thật vẫn bị bắt.
