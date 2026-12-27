# 27/12/2026 — Canh đĩa báo đỏ giả «sắp cạn» mỗi khi có việc chép vài GiB (BH149)

**Đo được.** Đọc lại nhật ký phiên từ 21 đến 27/12: máy in 55 dòng «đĩa giảm», trong đó 40 dòng 🔴 nói đĩa sẽ cạn trong
chưa đầy 2 giờ. Không lần nào đĩa cạn: chỗ trống thấp nhất từng in ra là 15 GiB, ngưỡng đỏ là 10 GiB. Ca rõ nhất là sáng
27/12: trống 21,3 GiB, xuống 15,5 rồi tự về 19,4 trong khoảng 10 phút, trùng lúc chép dự phòng thư viện EndNote. Dòng đỏ còn
khuyên bác sĩ mở OneDrive → Sync Issues, trong khi nhật ký OneDrive lúc đó chỉ 57 MB.

**Nguyên nhân.** Có ba lỗi riêng.

- `phan_loai` lấy chỗ trống của hai lần đo cách nhau vài phút rồi nhân ra «cạn sau X giờ». Chép xong là hết giảm, nhưng một cặp
  mẫu không cho biết điều đó.
- Mọi 🔴 in cùng một lời khuyên về OneDrive, dù nguyên nhân là gì.
- Lệnh gửi thông báo chỉ được chờ 10 giây. Lúc máy nặng tải nó mất từ 9 đến hơn 10 giây, nên có thông báo bị rơi.

**Đã vá** (`tools/canh_dia_onedrive.py`).

- State giữ thêm hàng mốc chỗ trống đĩa (`lich_su_dia`: cách nhau ít nhất 4 phút, giữ 3 giờ).
- 🔴 «sắp cạn» chỉ khi đĩa giảm từ 150 MB/phút ở MỌI khoảng đo liên tiếp suốt 30 phút và theo đà đó cạn trong chưa đầy 2 giờ. Còn
  lâu mới cạn thì 🟡. Mới giảm một đoạn ngắn thì hook im; gõ lệnh bằng tay thì có dòng «chưa báo động».
- Hai lần đo cách nhau quá 11 phút (máy ngủ, lỡ nhịp) thì chỉ 🟡 «chưa biết còn giảm tiếp không».
- Mốc của ổ có dung lượng khác bị bỏ qua: `state/` nằm trong OneDrive nên máy kia cũng ghi vào đây.
- Lời khuyên theo nguyên nhân. Nhật ký phình thì mới dẫn tới OneDrive; đĩa hết chỗ vì việc khác thì dẫn tới
  `canh_dung_luong_may.py --bao-cao`. Chưa đọc hết thư mục nhật ký thì không nói «không phải do OneDrive».
- Hạn chờ thông báo là 60 giây. Ghi state trước rồi mới gửi, để phiên mở ra trong lúc chờ không bị đè mất mẫu mới hơn.
- Nhịp nền EndNote · Obsidian vẫn nhường khi đĩa đang giảm nhanh, kể cả lúc chưa báo động, vì nhịp đó có thể chép cả thư viện.

**Vì sao 30 phút.** Bản nháp dùng 15 phút, vẫn sai. Nhịp đo cách nhau 5 phút nên một lần chép 10 phút có thể chạm tới ba khoảng đo.
Mô phỏng mọi pha của nhịp đo, chép 600 MB/phút, đĩa trống lúc đầu 21,4 GiB:

| Lần chép dài | 7 phút | 9 phút | 11 phút | 13 phút | 15 phút | 17 phút | 19 phút |
|---|---|---|---|---|---|---|---|
| Mốc 15 phút: báo oan | 0% | 30% | 70% | 100% | 100% | 100% | 100% |
| Mốc 20 phút: báo oan | 0% | 0% | 0% | 10% | 50% | 90% | 100% |
| Mốc 30 phút: báo oan | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

Sáu khoảng 5 phút liền nhau đều giảm thì việc chép phải dài hơn 20 phút.

**Đổi lại.** Đĩa giảm thật thì máy báo muộn hơn, sau khoảng 30 phút thay vì ở ngay lần đo thứ hai. Trống 21,4 GiB và giảm 300
MB/phút: báo ở phút 29, còn chạm 10 GiB ở phút 39. Giảm từ 600 MB/phút thì ngưỡng 10 GiB (phút 19) tới trước. Hai ngưỡng tĩnh, 🟡
dưới 20 GiB và 🔴 dưới 10 GiB, giữ nguyên và không phụ thuộc đà giảm.

**Kiểm.** `tools/test_canh_dia_onedrive.py` có 102 phép thử: ca 27/12, lần chép 10 và 20 phút ở cả năm pha của nhịp đo, giảm đủ 30
phút, nhịp trễ, lỡ nhịp, máy khác, mốc hỏng, lời khuyên, thông báo chậm, chạy trọn `main()`. 38 đột biến đều bị bắt, bản đối chứng
xanh; chín đột biến làm đỏ cả BH149, gồm quay về một cặp mẫu và quay về mốc 15 phút. Phát lại 451 lần đo có thật trong tuần qua luật
mới: không lần nào ra «kéo dài». Dữ liệu này thưa, nên bằng chứng chính là mô phỏng và phép thử theo pha.

**Giới hạn.** Công cụ biết đĩa vơi chứ không biết ai làm vơi. Một việc tải hay chép dài hơn 20 phút liên tục vẫn có thể ra 🔴.
Đà giảm ngắt quãng (có một khoảng đo dưới 150 MB/phút) thì tính lại từ đầu; lúc đó chỉ còn hai ngưỡng tĩnh.
