"""SAP BTM sửa nháp 11 (đề cương L395 đã sửa ở commit 4fb583ce) — đồng bộ hồ sơ tập và sơ đồ chọn E14 (02/12/2026).

Căn cứ: SAP §1 (người chỉ có E14 không vào khung mẫu); SOP-TR-01 mục trích thử (tối đa 20 hồ sơ tập);
đề cương 2.6.1 bước 2 («thêm tối đa 10 hồ sơ tập nếu cần trích thử vòng hai») và bảng kinh phí («10 hồ sơ tập
(tối đa 20)»); Hình 3.1 đề cương (ô E14 bên cạnh, trước khung mẫu E11). SAP chưa ký (PHẦN 5 DRAFT), G4 chưa có
dấu xác nhận, chưa có hợp đồng SAP ⇒ không lời duyệt nào hết hiệu lực.
"""
import sys
from pathlib import Path

# Dùng: python sap_btm_sua_nhap_11.py <gốc repo y khoa> [--ap-dung]   (mặc định CHẠY KHÔ)

goc = Path(sys.argv[1])
S = goc / "exports/btm-dtd2-ngoai-tru-BVQY175"
sap = S / "G4_A5_SAP_FINAL_btm-dtd2-ngoai-tru-BVQY175.md"


def thay(van, cu, moi, ten):
    assert van.count(cu) == 1, f"{ten}: đếm {van.count(cu)}"
    return van.replace(cu, moi)


v = sap.read_text(encoding="utf-8")
v = thay(v, "chọn theo thứ tự ngẫu nhiên từ khung mẫu eHospital (SOP-TR-01). Không tính 10 hồ sơ tập trích.",
         "chọn theo thứ tự ngẫu nhiên từ khung mẫu eHospital (SOP-TR-01). Không tính các hồ sơ tập trích (10 hồ sơ;"
         " tối đa 20 nếu phải trích thử vòng hai theo SOP-TR-01).", "SAP §1")
v = thay(v, "**Hình 1, Sơ đồ chọn (STROBE, RECORD):** khung mẫu → chỉ E14 (đếm riêng) → hồ sơ đã mở → loại theo lý do"
            " → hồ sơ tập → N phân tích.",
         "**Hình 1, Sơ đồ chọn (STROBE, RECORD):** người có mã E11 hoặc chỉ có mã E14 → [ô bên: người chỉ có mã E14,"
         " đếm riêng, không vào khung mẫu] → khung mẫu (E11) → hồ sơ đã mở → loại theo lý do → hồ sơ tập → N phân tích.",
         "SAP §11 Hình 1")
dong11 = ("| 1.0 (sửa nháp 11) | 2026-12-02 | Máy (chưa ký) | Đồng bộ với đề cương nộp Hội đồng và SOP-TR-01 sau lượt đọc"
          " từng câu (K21): §1 «không tính các hồ sơ tập trích» ghi đủ 10 hồ sơ và tối đa 20 khi trích thử vòng hai (SOP-TR-01;"
          " đề cương 2.6.1 bước 2); §11 Hình 1 đặt người chỉ có mã E14 ở ô bên trước khung mẫu E11 cho khớp §1 «không vào"
          " khung mẫu» và Hình 3.1 của đề cương. Không đổi kết cục, mô hình, biến, phân tích hay cỡ mẫu. |")
mo10 = "| 1.0 (sửa nháp 10) | 2026-11-22 | Máy (chưa ký) |"
i = v.index(mo10)
j = v.index("\n", i)
v = v[:j + 1] + dong11 + "\n" + v[j + 1:]

if "--ap-dung" not in sys.argv:
    print("CHẠY KHÔ — 2 chỗ SAP + 1 dòng lịch sử khớp; thêm --ap-dung khi thống kê viên/PI duyệt trong gói ký G4.")
    raise SystemExit(0)
sap.write_text(v, encoding="utf-8", newline="\n")
print("ĐÃ ÁP — tiếp: hop_dong_sap.py ghi (cần sổ cái đề tài) · cập nhật sha256_sap trong G6_DAC_TA_SAP.json · "
      "xuat_docx_chuan.py --file SAP · chay_sap_g6.py kiem · g4_quality_gate.py")
