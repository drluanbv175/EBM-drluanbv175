"""B15 + đồng bộ G3 §8 — BTM. CHỈ chạy sau khi bác sĩ duyệt gói (TQ-04: bảng G3 người soạn, chủ nhiệm đã duyệt 28/10).

(1) `ngay_trich`: cận dưới 2026-11-01 sớm hơn mọi T0 có thể (hồ sơ nộp Hội đồng 14/12/2026 ⇒ T0 ≥ 14/12/2026) ⇒ phép kiểm
    khoảng không bắt được ngày trích trước T0. Đổi cận dưới thành 2026-12-14 ở từ điển REDCap, bảng G3 và Phụ lục D đề cương,
    ghi chú «không sớm hơn T0» (đối chiếu ngày T0 thật ở bước làm sạch G5).
(2) G3 §8 (nguồn của Phụ lục E đề cương): tên nhóm mã I13, R80 theo ICD-10 WHO và dòng ATC A10BD (viên phối hợp thuốc hạ
    glucose uống) + câu chú thích viên phối hợp — đề cương đã sửa ở K21 (B17, B18), G3 §8 còn bản cũ.
Dùng: python b15_g3_dong_bo_btm.py <gốc repo y khoa> [--ap-dung]   (mặc định CHẠY KHÔ)
"""
import csv
import io
import sys
from pathlib import Path

S = "btm-dtd2-ngoai-tru-BVQY175"


def thay(van: str, cu: str, moi: str, ten: str) -> str:
    assert van.count(cu) == 1, f"{ten}: đếm {van.count(cu)} ≠ 1"
    return van.replace(cu, moi)


def main() -> int:
    goc = Path(sys.argv[1]) / "exports" / S
    ap = "--ap-dung" in sys.argv
    # (1a) từ điển REDCap
    csv_p = goc / "_bo-bien-rieng.csv"
    hang = list(csv.reader(io.StringIO(csv_p.read_text(encoding="utf-8"))))
    i = next(k for k, h in enumerate(hang) if h and h[0] == "ngay_trich")
    assert hang[i][8] == "2026-11-01" and hang[i][9] == "2027-12-31", hang[i]
    hang[i][8] = "2026-12-14"
    hang[i][6] = "Không sớm hơn ngày Hội đồng Y đức phê duyệt (T0)"
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(hang)
    # (1b)+(2) bảng G3
    g3_p = goc / f"G3_BO_BIEN_SO_{S}.md"
    g3 = g3_p.read_text(encoding="utf-8")
    g3 = thay(g3, "| `ngay_trich` | Ngày trích hồ sơ | ngày | 2026-11-01 – 2027-12-31 |",
              "| `ngay_trich` | Ngày trích hồ sơ | ngày | 2026-12-14 – 2027-12-31 (không sớm hơn T0) |", "G3 ngay_trich")
    g3 = thay(g3, "| Suy tim | Suy tim; bệnh tim do tăng huyết áp có suy tim | I50, I11.0, I13.0, I13.2 | ICD-10 (WHO) |",
              "| Suy tim | Suy tim; bệnh tim do tăng huyết áp có suy tim; bệnh tim và thận do tăng huyết áp có suy tim |"
              " I50, I11.0, I13.0, I13.2 | ICD-10 (WHO) |", "G3 §8 I13")
    g3 = thay(g3, "| Suy thận không xác định; bệnh thận do tăng huyết áp; protein niệu | N19, I12, I13, R80 | ICD-10 (WHO) |",
              "| Suy thận không xác định; bệnh thận do tăng huyết áp; bệnh tim và thận do tăng huyết áp; protein niệu đơn độc |"
              " N19, I12, I13, R80 | ICD-10 (WHO) |", "G3 §8 R80")
    g3 = thay(g3, "| Thuốc | Insulin | A10A | ATC (WHO) |",
              "| Thuốc | Insulin | A10A | ATC (WHO) |\n| Thuốc | Phối hợp thuốc hạ glucose uống (đánh dấu mọi nhóm thành phần)"
              " | A10BD | ATC (WHO) |", "G3 §8 A10BD")
    g3 = thay(g3, "Mã ICD-10 theo bảng WHO mà eHospital đang dùng. Mã LOINC",
              "Mã ICD-10 theo bảng WHO mà eHospital đang dùng; viên phối hợp (A10BD, C09B, C09D) được tính cho mọi nhóm thành"
              " phần. Mã LOINC", "G3 §8 chú thích")
    # (1c) Phụ lục D đề cương
    dc_p = goc / f"DE_CUONG_NOP_HOI_DONG_{S}.md"
    dc = thay(dc_p.read_text(encoding="utf-8"),
              "| ngay_trich | Ngày trích hồ sơ | Ngày tháng | 01/11/2026–31/12/2027 |",
              "| ngay_trich | Ngày trích hồ sơ | Ngày tháng | 14/12/2026–31/12/2027 (không sớm hơn T0) |", "ĐC Phụ lục D")
    print("đủ 7 chỗ khớp đúng 1 lần: csv ngay_trich · G3 ngay_trich · G3 §8 I13 · R80 · A10BD · chú thích · Phụ lục D")
    if not ap:
        print("CHẠY KHÔ — thêm --ap-dung sau khi bác sĩ duyệt gói B15/G3.")
        return 0
    csv_p.write_text(buf.getvalue(), encoding="utf-8", newline="\n")
    g3_p.write_text(g3, encoding="utf-8", newline="\n")
    dc_p.write_text(dc, encoding="utf-8", newline="\n")
    print("ĐÃ ÁP — tiếp: thêm luật làm sạch G5 «ngay_trich ≥ T0 (Sổ khung mẫu)» · sinh lại .docx/.xlsx G3 và đề cương · "
          "đọc lại K21 đơn vị Phụ lục D · doi_chieu_bien_de_cuong.py · nhat_quan_xuyen_cong.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
