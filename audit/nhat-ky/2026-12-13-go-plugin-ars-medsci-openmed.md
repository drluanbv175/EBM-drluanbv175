# 13/12/2026 — Gỡ hẳn ba plugin academic-research-skills · openmed-skills · medsci-project

**Lời bác sĩ (nguyên văn, 13/12/2026):** «Đồng ý bỏ cả ba và xoá sạch để giải phóng dung lượng».

## Bối cảnh
- Khoảng 08:57 sáng 13/12, cả ba plugin biến mất khỏi `~/.claude/plugins/installed_plugins.json`. Hook SessionStart báo
  «BIẾN MẤT khỏi kho», và pre-commit repo gốc fail-closed: `verify_plugin_orchestration.py` đỏ ở 9 binding `source-command-ars-*`,
  chặn mọi commit (kể cả commit nhật ký của PR #736).
- Đã đo trên 11 GB bản ghi phiên Mac (`~/.claude/projects`):
  - ARS có 4 lần gọi skill và 3 lần gọi lệnh, tất cả trong một phiên 31/07–03/08/2026; từ 03/08 không có lần nào.
  - openmed-skills và medsci-project chưa từng được gọi lần nào.
  - Việc nào của ba plugin cũng đã có chủ chuẩn theo `_PLUGIN-ROUTING-CONTRACT.md`.
- Bác sĩ hỏi có nên cài lại ARS không. Khuyến nghị là không: cài lại chỉ làm hệ phình to. Bác sĩ duyệt gỡ cả ba.

## Đã làm
- **Dọn máy:** gỡ ba marketplace bằng `claude plugin marketplace remove`, xoá cache, data và manifest cài đặt. Xoá hai bản clone ở
  gốc cây OneDrive, đã kiểm trước là sạch và khớp origin. Gỡ liên kết treo `~/workspace/medsci-skills`. Giải phóng ≈ 603 MB.
- **Registry:** bỏ 3 provider và 11 binding ARS. `unbound_providers` còn mattpocock-skills · humanizer · healthcare.
  Ba capability protocol_design · research_question · independent_review không còn worker plugin nào, owner tự làm.
- **Sổ khai** `sync/plugin-manifest.json`: ba mục đặt `can_o_may: []` và ghi lý do gỡ kèm số đo. Tám mục medsci-* trùng ghi chú
  thêm rằng cả họ đã gỡ.
- **Mốc kho plugin Mac:** ghi lại bằng `--ghi-moc`. `worker_inventory.py` bỏ ba gốc provider.
- **Router:** `PLUGIN_IDS`/`PLUGIN_CUES` bỏ ba plugin. Catalog dựng lại còn 4 plugin và 50 skill, khớp từng mục bản cũ trừ ba plugin.
- **Lệnh `/…` tiếng Việt** (`tools/vietnamize/lenh_viet.json` sinh `sync/commands-vi/`):
  - 9 lệnh từng gọi skill medsci nay chuyển sang chủ chuẩn: `binh-duyet`, `nop-bai-phan-hoi`, `hieu-dinh-song-ngu`,
    `quan-ly-du-lieu`, `humanizer`, và bộ công cụ `ve_bieu_do.py`.
  - `/khu-dinh-danh` bỏ skill openmed, chuyển sang `quan-ly-du-lieu` và `deidentify_research_dataset.py`.
  - `/trich-xuat-benh-an` bỏ phương án OpenMed.
  - Sửa luôn 2 lệnh treo từ đợt gỡ aipoch 24/10/2026: `dang-ky-tong-quan`, `lam-bang-mot`.
- **Bảng tra nhanh** (`build_danh_muc.py`, `viec-hay-lam.json`) trỏ lệnh tiếng Việt thay cho `/medsci-*:*`. Đã dựng lại `DANH-MUC-CONG-CU.md`.
- **Tài liệu sync:** bỏ `sync/fix-medsci-root.{sh,ps1,cmd}` và sửa ba tài liệu sync nhắc tới chúng.
- **Doctrine:** cập nhật `_PLUGIN-ROUTING-CONTRACT.md`, `dieu-phoi-nghien-cuu.md`, `.claude/agents/README.md` và `tools/orchestrator/README.md`.

## Bài học và chốt mới
1. **Bất biến «/ars-full chỉ là stage_worker»** được tổng quát hoá trong `verify_plugin_orchestration.py`: mọi worker của
   `research_lifecycle` không được là `pipeline_worker` và phải có `allowed_stages`.
2. **Ngưỡng đoán «catalog router ≥ 100 skill»** giả định 7–9 plugin, nên gỡ có chủ ý làm nó đỏ giả. Đã thay bằng bất biến cấu trúc
   chặt hơn: catalog phủ đúng `PLUGIN_IDS`, mỗi plugin có ≥ 1 skill, không có skill ngoài `PLUGIN_IDS`. Áp ở cả verify lẫn test router.
3. **`sinh_lenh_viet.py` chỉ kiểm đích lúc sinh**, nên lệnh đã sinh cứ treo khi plugin biến mất. Lệnh `aipoch` treo 7 tuần không ai bắt.
   Chốt mới `tools/vietnamize/test_lenh_viet_dich_phan_giai_20261213.py` kiểm hai điều, ngoại tuyến:
   - mọi đích phân giải được về agent, skill nguồn, hoặc skill của plugin router;
   - tệp lệnh khớp từng byte bản sinh từ bảng. Trước đó `ve-hinh-bai-bao` đã bị sửa tay lệch khỏi bảng.

## Kiểm đột biến
- `verify_plugin_orchestration.py`: 6/6 đột biến bị bắt (pipeline_worker, bỏ stage, catalog mất plugin, `PLUGIN_IDS` thừa,
  skill ngoài `PLUGIN_IDS`, `PLUGIN_IDS` không đọc được).
- `test_orchestrator.py`: 2/2 (khai lại provider openmed, thêm lại worker ARS).
- Test router: 1/1. Test lệnh tiếng Việt: 3/3.
- Mọi tệp đã phục hồi; nền xanh trước và sau mỗi đột biến.

## Còn mở
- Chưa rõ ai hoặc cái gì gỡ ba plugin lúc 08:57. Bác sĩ đã duyệt gỡ hẳn, nên không truy tiếp.
- Mốc Windows và Cloud trong `moc_chuan_plugin.json` là ảnh chụp riêng từng máy và chưa ghi lại (bác sĩ không dùng Windows).
  Đây là cùng lệ với aipoch và codex.
