"""B6 — thống nhất tên hội đồng đạo đức trong đề cương nộp BTM và study_meta theo administrative.irb_name.

CHỈ chạy sau khi bác sĩ duyệt gói B6 (TQ-01) — trường G0/G1/G2/ho_so_don_vi của study_meta là trường PI.
Căn cứ: study_meta BTM administrative.irb_name = «Hội đồng Y đức Bệnh viện Quân y 175»; đề cương C1a dùng đúng tên này
(20 lần); đề cương BTM dùng «Hội đồng Đạo đức (BVQY175)» (16 lần, 17 đơn vị K21) ⇒ hai tên cho một hội đồng.
Dùng: python b6_ten_hoi_dong_btm.py <gốc repo y khoa> [--ap-dung]   (mặc định CHẠY KHÔ: chỉ in số chỗ sẽ đổi)
"""
import json
import sys
from pathlib import Path

S = "btm-dtd2-ngoai-tru-BVQY175"
THAY = [  # thứ tự quan trọng: cụm dài trước
    ("Hồ sơ Hội đồng Khoa học, Đạo đức và công bố", "Hồ sơ Hội đồng Khoa học, Hội đồng Y đức và công bố"),
    ("Nộp Hội đồng Khoa học, Đạo đức", "Nộp Hội đồng Khoa học và Hội đồng Y đức Bệnh viện Quân y 175"),
    ("Hội đồng Đạo đức BVQY175", "Hội đồng Y đức Bệnh viện Quân y 175"),
    ("sau khi Hội đồng duyệt, chủ nhiệm", "sau khi Hội đồng Y đức duyệt, chủ nhiệm"),
    ("Hội đồng Đạo đức", "Hội đồng Y đức"),
]


def doi(s: str) -> tuple[str, int]:
    n = 0
    for cu, moi in THAY:
        n += s.count(cu)
        s = s.replace(cu, moi)
    return s, n


def main() -> int:
    goc = Path(sys.argv[1]) / "exports" / S
    ap = "--ap-dung" in sys.argv
    md_p = goc / f"DE_CUONG_NOP_HOI_DONG_{S}.md"
    md, n_md = doi(md_p.read_text(encoding="utf-8"))
    meta_p = goc / "study_meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    dem = {"n": 0, "truong": []}

    def di(o, duong=""):
        if isinstance(o, dict):
            return {k: di(v, f"{duong}.{k}") for k, v in o.items()}
        if isinstance(o, list):
            return [di(v, f"{duong}[{i}]") for i, v in enumerate(o)]
        if isinstance(o, str) and not duong.startswith(".administrative"):
            moi, n = doi(o)
            if n:
                dem["n"] += n
                dem["truong"].append(duong)
            return moi
        return o

    meta_moi = di(meta)
    print(f"đề cương: {n_md} chỗ · study_meta: {dem['n']} chỗ ở {len(dem['truong'])} trường")
    for t in dem["truong"]:
        print("  ·", t)
    if not ap:
        print("CHẠY KHÔ — thêm --ap-dung sau khi bác sĩ duyệt gói B6.")
        return 0
    md_p.write_text(md, encoding="utf-8", newline="\n")
    meta_p.write_text(json.dumps(meta_moi, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("ĐÃ ÁP — tiếp: sinh lại .docx (sinh_de_cuong_nop_hoi_dong.xuat_word) · đọc lại K21 các đơn vị đổi · "
          "nhat_quan_xuyen_cong.py · kiem_chuan_de_cuong_theo_muc.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
