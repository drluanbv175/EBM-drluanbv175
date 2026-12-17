# 16/12/2026 — Khoảng trống có nguồn chỉ DOI không bao giờ được tìm ứng viên

**Bối cảnh:** bác sĩ hỏi 16/12/2026 «Việc kiểm ra hoàn thiện chứng cứ và khoảng trống sao vấn chưa hoàn thiện,việc thực hiện phải đảm bảo đồng bộ đồng thời hệ thống,Obsidian và Endnote».

**Đo:** `hang_cho_ban_noi_tiep.py` báo «⚪ chưa tìm 8» trên 830 khoảng trống. Truy từng mục: 7 khoảng trống từ dashboard tin tuần/quản lý dược (Uptodate W24–W30, EMA PRAC, VA/DoD trong SleepPsychiatry) không có PMID lẫn DOI (khoá nguồn rỗng — tin phê duyệt/dự thảo, không có bản ghi PubMed để lần liên kết); 1 khoảng trống ViemGanB (TDF so với ETV và nguy cơ HCC) có nguồn khoá `DOI:10.1001/jamaoncol.2018.4070`. `tim_chung_cu_khoang_trong.chon_nguon` bỏ mọi khoá không bắt đầu bằng «PMID:» và chỉ in «chưa tìm theo DOI» — lượt `--top 1000` báo «✓ Mọi nguồn ưu tiên đã tìm» trong khi khoảng trống đó chưa bao giờ được tìm.

**Nguyên nhân gốc:** bộ tìm ứng viên khoá theo PMID (lần liên kết PubMed `elink`), không có bước phân giải DOI → PMID; kết quả ghi dưới khoá «PMID:…» trong khi hàng chờ tra theo khoá nguồn của khoảng trống («DOI:…»).

**Khắc phục:** `chon_nguon_doi` chọn nguồn chỉ DOI theo cùng hạn tìm 30 ngày; `doi_sang_pmid` phân giải HAI CHIỀU (`"<doi>"[aid]` ra đúng một PMID và DOI của bản ghi esummary trùng — cùng luật `nap_endnote_de_tai.phan_giai_pmid`; không hỏi được ⇒ None, khác «không có» ""); `gan_ket_qua_doi` chép (bản sao sâu) kết quả sang khoá «DOI:…», bỏ khoá PMID phụ; DOI không phân giải được ⇒ bản ghi `do_duoc: False` có lý do (hàng chờ báo ⚪ có lời, `gop_ket_qua` không để nó đè bản cũ tốt). Đo thật trên kho: DOI → PMID 30267080 ⇒ 7 phân tích gộp 2020–2024 (36648567, 33658397, 36572349, 32180249, 33883516, 37739894, 38991458), có cặp kết luận ngược chiều — vào hàng chờ dạng CANDIDATE, không đổi `decision`/`gradeLevel`.

**Phòng tái diễn:** `tools/test_kt_tim_theo_doi_20261216.py` (14 test, không gọi mạng; đột biến 12/12 bắt). 7 khoảng trống không định danh vẫn là ⚪ «chưa tìm» đúng nghĩa: không có bản ghi PubMed để lần — theo dõi bằng lượt quét giám sát theo chủ đề, không bằng bộ tìm theo nguồn.
