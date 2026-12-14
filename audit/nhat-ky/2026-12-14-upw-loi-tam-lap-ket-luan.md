# 14/12/2026 — Unpaywall: lỗi tạm LẶP ở vị trí OA không bao giờ thành kết luận ⇒ 5 PMID kẹt mãi ở dòng ① ngoài làn Chrome

**Hiện tượng.** `python3 tools/lan_chrome.py hang-cho` liên tục in «① Chưa vào làn Chrome — 5 bài: 5 chưa hỏi kết nối máy». Năm
PMID là 35347488, 35604435, 38148269, 39179115 và 41930660. Lệnh gợi ý `gom_toan_van_dashboard.py --pmid … --unpaywall` đã chạy ba
lượt: hai lượt ngày 13/12 và một lượt ngày 14/12. Ở cả ba lượt, API Unpaywall đều trả lời và chỉ ra vị trí OA ở kho lưu trữ đại
học, nhưng tải mọi vị trí đều gặp URLError/HTTPError. Kết quả: +0 toàn văn, dòng ① không đổi.

**Nguyên nhân gốc.** `tang_unpaywall` coi URLError/5xx/429 ở vị trí OA là lỗi TẠM và không ghi sổ «Unpaywall đã hỏi»
(`upw-da-thu.txt`). Vì sổ không có dòng nào cho các PMID này, cổng `phien_uy_quyen_chrome.ket_noi_may` không bao giờ thấy «đã hỏi
Unpaywall» và giữ bài ngoài làn Chrome mãi. Điều đó trái lời bác sĩ 13/12: «…làn Chrome chỉ thực hiện khi các kết nối khác không thể
có được trích dẫn và toàn văn». Kết nối máy hỏng lặp nhiều ngày chính là trường hợp «không thể có được». Lỗi cùng họ với
`2026-12-13-upw-http-4xx-ket-luan.md` (4xx) và `upw-api-404` (API 404); hai bản vá đó chỉ phủ lỗi dứt khoát, không phủ lỗi tạm lặp.

**Sửa tại nguồn.** `tools/gom_toan_van_dashboard.py` có thêm sổ riêng `upw-loi-tam.txt` và hàm `ghi_so_loi_tam`.
- **Ghi sổ:** mỗi lượt, PMID mà API Unpaywall đã trả vị trí OA nhưng MỌI vị trí đều hỏng vì lỗi tạm được ghi một dòng «PMID ngày».
- **Thành kết luận:** lỗi lặp ở ≥ `LOI_TAM_SO_NGAY` = 2 ngày khác nhau trong 30 ngày thì ghi kết luận `loi_tam_lap` vào sổ «Unpaywall
  đã hỏi», và cổng làn Chrome nhận bài.
- **Chưa đủ để kết luận:**
  - Một ngày nhiều lượt không đủ, vì có thể chỉ là sự cố mạng hoặc VPN trong ngày đó.
  - Lỗi của chính API Unpaywall (422/429/5xx) hay của NCBI khi tra DOI KHÔNG được đếm, vì khi đó chưa thật sự hỏi được Unpaywall.
- **Dọn sổ lỗi tạm:**
  - Dòng quá 30 ngày rơi khỏi sổ.
  - PMID có kết luận chắc thì xoá dòng lỗi tạm của nó.
- **Sổ lỗi tạm hỏng:** chỉ in cảnh báo; bài không bao giờ tự thành kết luận.

**Kiểm hồi quy.**
- `tools/test_upw_loi_tam_lap_20261214.py`: 12 test, gồm:
  - một ngày nhiều lượt;
  - hai ngày → làn Chrome nhận;
  - dòng quá hạn;
  - kết luận chắc thì xoá dòng;
  - lỗi API không đếm;
  - vị trí 4xx lẫn lỗi tạm;
  - lỗi tạm rồi 4xx;
  - sổ hỏng;
  - chỉ kết luận PMID lỗi trong lượt này.
- Kiểm đột biến bắt được 8/8. Đột biến N8 lúc đầu lọt; đã thêm test «chỉ kết luận PMID lỗi trong lượt này».
- 137 test gom/kết nối máy hiện có vẫn xanh.

**Đo sau.** Năm PMID trên chỉ thành kết luận sau HAI ngày có lượt gom lỗi KỂ TỪ KHI mã này chạy, vì sổ lỗi tạm bắt đầu rỗng. Ba lượt
13–14/12 xảy ra trước bản vá nên không được tính.
