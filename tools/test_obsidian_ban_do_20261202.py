"""Kiểm `tools/obsidian_ban_do.py` — bản đồ tổng quan của vault Obsidian (02/12/2026).

Bác sĩ: «Obsidian có thể tạo sơ đồ liên kết giữa các vấn đề, giữa các trích dẫn để tôi có cái nhìn tổng quát áp dụng cho
thực hành lâm sàng và cho nghiên cứu y khoa». Mỗi nhóm test bám MỘT cam kết trong docstring của module:
  • gom nhóm TẤT ĐỊNH, số nguyên, đúng cấu trúc (hai cụm rời ⇒ hai nhóm; chung 1 nguồn không đủ gom);
  • nguồn NỀN (quá nhiều chủ đề cùng trích) không dùng để nối/gom nhưng KHÔNG bị ẩn;
  • cờ 🟠 chỉ cho cặp ĐỐI NGHỊCH «Áp dụng ngay» ↔ «Chưa đủ thay đổi» (chênh nhẹ chỉ đếm, không tô); `na` không phải «yếu»;
  • rút bài: dương tính lan tới MỌI chủ đề trích nguồn đó (kể cả qua nguồn nền);
  • Canvas hợp lệ JSON Canvas 1.0: id duy nhất, cạnh trỏ nút có thật, nút nằm trong khung của nhóm, khung không chồng nhau;
    và ĐÚNG TỪNG BYTE kiểu Obsidian tự ghi (đo thật: tệp kiểu khác bị Obsidian ghi lại ngay khi mở ⇒ `.bak` vô ích mỗi lượt);
  • xếp lưới: nhóm có đường nối nằm ở ô KỀ nhau — mỗi quy tắc có một đồ thị nhỏ nhất bắt nó + mốc hồi quy 300 đồ thị;
  • chỉ bản HIỆN HÀNH vào bản đồ; tích hợp vault: trang + 2 canvas + mục «Chủ đề liên quan»/«Thường được trích cùng»,
    trang đầu có liên kết; module không nạp được ⇒ lượt sinh vẫn chạy, không mục nào xuất hiện nửa vời;
  • `da_cu` báo «cũ» khi vault chưa có trang bản đồ (để lượt nền đầu tiên sau khi gộp tự dựng).
Dữ liệu giả hoàn toàn, không mạng, không đụng vault thật.

Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_obsidian_ban_do_20261202.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import random
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[1]


def _tran(t: str) -> str:
    """Bỏ bí danh liên kết wiki (`[[x|tên]]`, `[[x\\|tên]]` → `[[x]]`): từ 16/12/2026 `xuat_obsidian.gan_ten_lien_ket` gắn tên đọc
    được cho liên kết chủ đề; khẳng định ở đây kiểm ĐÍCH liên kết, tên hiển thị có chốt riêng ở
    `test_obsidian_trinh_bay_khoa_hoc_20261216.py`."""
    return re.sub(r"\[\[([^\[\]|\\\n]+)\\?\|[^\[\]\n]*\]\]", r"[[\1]]", t)


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


B = _nap("obsidian_ban_do_dut", "obsidian_ban_do.py")
X = _nap("xuat_obsidian_ban_do_dut", "xuat_obsidian.py")
HOM_NAY = dt.date(2026, 12, 2)


# ───────────────────────────── dữ liệu giả ─────────────────────────────
def cd(*slugs):
    return [B.ChuDeBD(slug=s, cau_hoi="Câu hỏi %s" % s) for s in slugs]


def ng(ten, *dong, rut=False, tieu_de=None):
    """dong: (slug, decision, grade) hoặc chỉ slug (⇒ consider, mod)."""
    d = tuple((x, "consider", "mod") if isinstance(x, str) else x for x in dong)
    return B.NguonBD(ten=ten, tieu_de=tieu_de or ("Tiêu đề " + ten), rut=rut, dong=d)


def hai_cum():
    """Hai cụm rời: {A, B, C} chung nhiều nguồn; {D, E} chung 2 nguồn; C–D chung đúng 1 nguồn (không đủ gom)."""
    chu_de = cd("A", "B", "C", "D", "E", "F")
    nguon = [ng("N1", "A", "B", "C"), ng("N2", "A", "B", "C"), ng("N3", "A", "B"),
             ng("N4", "D", "E"), ng("N5", "D", "E"),
             ng("N6", "C", "D"),
             ng("N7", "F")]
    return chu_de, nguon


# ───────────────────────────── gom nhóm ─────────────────────────────
def test_gom_cum_hai_cum_roi_va_mot_canh_yeu():
    nut = list("ABCDE")
    w = {("A", "B"): 3, ("A", "C"): 2, ("B", "C"): 2, ("D", "E"): 2, ("C", "D"): 1}
    assert B.gom_cum(nut, w) == [["A", "B", "C"], ["D", "E"]]


def test_gom_cum_tat_dinh_khi_doi_thu_tu_dau_vao():
    nut = ["n%02d" % i for i in range(20)]
    rng = random.Random(7)
    w = {}
    for i in range(20):
        for j in range(i + 1, 20):
            if (i // 5 == j // 5 and rng.random() < 0.8) or rng.random() < 0.05:
                w[(nut[i], nut[j])] = rng.randint(1, 4)
    chuan = B.gom_cum(nut, w)
    for hat in range(5):
        r = random.Random(hat)
        nut2 = nut[:]
        r.shuffle(nut2)
        muc = list(w.items())
        r.shuffle(muc)
        assert B.gom_cum(nut2, dict(muc)) == chuan
    phu = sorted(s for c in chuan for s in c)
    assert phu == sorted(nut), "mỗi nút đúng MỘT cộng đồng"


def test_gom_cum_khong_canh_moi_nut_rieng_va_bo_canh_hong():
    assert B.gom_cum(["B", "A"], {}) == [["A"], ["B"]]
    assert B.gom_cum(["A", "B"], {("A", "A"): 5, ("A", "B"): 0, ("A", "Z"): 3}) == [["A"], ["B"]]


def test_gom_cum_khong_gop_khi_khong_tang_modularity():
    # hai cạnh rời bằng nhau: gộp cả bốn làm GIẢM modularity ⇒ phải dừng ở hai cặp
    assert B.gom_cum(list("ABCD"), {("A", "B"): 1, ("C", "D"): 1}) == [["A", "B"], ["C", "D"]]


# ───────────────────────────── phân tích ─────────────────────────────
def test_phan_tich_nhom_rieng_le_va_nguong_chung_hai_nguon():
    bd = B.phan_tich(*hai_cum())
    assert [c.thanh_vien and sorted(c.thanh_vien) for c in bd.cum] == [["A", "B", "C"], ["D", "E"]]
    assert [c.so for c in bd.cum] == [1, 2], "đánh số theo cỡ giảm dần"
    assert bd.le == ["F"] and bd.nhom_cua["F"] == B.NHOM_RIENG
    assert bd.nhom_cua["A"] == "Nhóm 01" and bd.nhom_cua["D"] == "Nhóm 02"
    assert bd.canh[("C", "D")]["n"] == 1 and bd.canh[("A", "B")]["n"] == 3
    assert [x["ten"] for x in bd.cau_noi] == ["N6"] and bd.canh_cum == [], "đường nối giữa hai nhóm cần ≥ 2 nguồn chung"


def test_phan_tich_bo_qua_chu_de_khong_trong_danh_sach_ban_cu():
    chu_de = cd("A", "B")
    bd = B.phan_tich(chu_de, [ng("N1", "A", "B", "CU_BAN_CU"), ng("N2", "A", "B", "CU_BAN_CU")])
    assert set(bd.chu_de) == {"A", "B"} and all("CU_BAN_CU" not in k for k in bd.canh)


def test_nguon_nen_khong_noi_nhung_duoc_liet_ke_va_van_lan_rut_bai():
    nhieu = ["T%02d" % i for i in range(B.TRAN_NGUON_NEN + 1)]
    bd = B.phan_tich(cd(*nhieu), [ng("NEN", *nhieu, rut=True), ng("P", "T00", "T01")])
    assert set(bd.canh) == {("T00", "T01")} and bd.canh[("T00", "T01")]["n"] == 1, "nguồn nền không tạo cạnh"
    assert bd.cum == [] and bd.nen == [("NEN", B.TRAN_NGUON_NEN + 1)]
    assert bd.cap_cung_trich == {}, "nguồn nền không vào cặp «thường được trích cùng»"
    assert bd.rut == set(nhieu), "nguồn đã rút: MỌI chủ đề trích nó đều mang cờ đỏ, kể cả khi là nguồn nền"
    van = "\n".join(B.than_trang(bd, None, False))
    assert "## Nguồn nền" in van and "[[NEN]]" in van


def test_doi_nghich_chi_apply_notyet_chenh_nhe_chi_dem():
    chu_de = cd("A", "B", "C")
    nguon = [ng("N1", ("A", "apply", "mod"), ("B", "notyet", "mod")),
             ng("N2", ("A", "apply", "mod"), ("C", "consider", "mod")),
             ng("N3", ("B", "consider", "high"), ("C", "consider", "na"))]
    bd = B.phan_tich(chu_de, nguon)
    assert bd.canh[("A", "B")]["nghich"] == 1 and bd.canh[("A", "B")]["khac"] == 1
    assert bd.canh[("A", "C")]["nghich"] == 0 and bd.canh[("A", "C")]["khac"] == 1, "Áp dụng ↔ Cân nhắc là chênh nhẹ"
    assert bd.canh[("B", "C")]["khac"] == 0, "`na` lẫn hạng thật là khác CƠ SỞ phân hạng, không phải lệch"
    assert bd.nghich == {"A", "B"}


def test_doi_nghich_trong_cung_chu_de_van_tinh():
    # một chủ đề tự ghi cả «Áp dụng» lẫn «Chưa đủ» cho cùng nguồn: cặp với chủ đề khác vẫn là đối nghịch
    bd = B.phan_tich(cd("A", "B"), [ng("N1", ("A", "apply", "mod"), ("A", "notyet", "mod"), ("B", "consider", "mod"))])
    assert bd.canh[("A", "B")]["nghich"] == 1


def test_cau_noi_va_duong_noi_giua_nhom():
    chu_de, nguon = hai_cum()
    nguon = nguon + [ng("N8", "A", "D"), ng("N9", ("B", "apply", "mod"), ("E", "notyet", "mod"))]
    bd = B.phan_tich(chu_de, nguon)
    ten = [x["ten"] for x in bd.cau_noi]
    assert set(ten) == {"N6", "N8", "N9"}
    n9 = next(x for x in bd.cau_noi if x["ten"] == "N9")
    assert n9["nghich"] is True and n9["so_cum"] == 2
    assert bd.canh_cum == [{"a": 1, "b": 2, "n": 3, "nghich": 1, "rut": False}]


def test_duong_noi_giua_nhom_chi_giu_hai_duong_manh_nhat_cua_moi_nhom():
    # 4 nhóm (P, Q, R, S) hai-chủ-đề, nối nội bộ rất chặt (12 nguồn); giữa nhóm: PQ 5 · PR 4 · QR 4 · PS 3 · QS 3 · RS 2.
    # Đường RS KHÔNG thuộc 2 đường mạnh nhất của R (PR, QR) lẫn của S (PS, QS) ⇒ bị lược; mọi đường khác được giữ.
    ten = "PQRS"
    chu_de = cd(*["%s%d" % (g, t) for g in ten for t in range(2)])
    nguon = []
    for g in ten:
        nguon += [ng("%s_noi_%02d" % (g, k), g + "0", g + "1") for k in range(12)]
    for (a, b), n in ((("P", "Q"), 5), (("P", "R"), 4), (("Q", "R"), 4), (("P", "S"), 3), (("Q", "S"), 3), (("R", "S"), 2)):
        nguon += [ng("%s%s_%d" % (a, b, k), a + "0", b + "0") for k in range(n)]
    bd = B.phan_tich(chu_de, nguon)
    assert [sorted(c.thanh_vien) for c in bd.cum] == [["P0", "P1"], ["Q0", "Q1"], ["R0", "R1"], ["S0", "S1"]]
    giu = {(e["a"], e["b"]): e["n"] for e in bd.canh_cum}
    assert giu == {(1, 2): 5, (1, 3): 4, (2, 3): 4, (1, 4): 3, (2, 4): 3}, giu


def test_cap_cung_trich_doi_xung_va_can_hai_chu_de_chung():
    chu_de = cd("A", "B", "C")
    bd = B.phan_tich(chu_de, [ng("P", "A", "B", "C"), ng("Q", "A", "B"), ng("R", "A", "C"), ng("S", "C")])
    assert bd.cap_cung_trich["P"] == [("Q", 2), ("R", 2)]
    assert bd.cap_cung_trich["Q"] == [("P", 2)] and "S" not in bd.cap_cung_trich
    van = B.dong_cung_trich(bd, "P")
    assert van[0] == "## Thường được trích cùng" and "```mermaid" in van
    assert van.index("```mermaid") < next(i for i, d in enumerate(van) if d.startswith("| Nguồn |")), "sơ đồ trước bảng"
    assert any("[[Q]]" in d and "Tiêu đề Q" in d for d in van)
    assert B.dong_cung_trich(bd, "S") == [], "nguồn chỉ một chủ đề, không cặp trích cùng: không thêm mục"


# ───────────────────────────── Canvas chủ đề ─────────────────────────────
def _hop_le_canvas(van: str) -> dict:
    c = json.loads(van)
    assert set(c) == {"nodes", "edges"}
    ids = [n["id"] for n in c["nodes"]]
    assert len(ids) == len(set(ids)), "id nút trùng"
    for n in c["nodes"]:
        assert n["type"] in ("text", "group", "file", "link")
        assert all(isinstance(n[k], int) for k in ("x", "y", "width", "height")), "toạ độ phải là số nguyên"
        assert n["width"] > 0 and n["height"] > 0
        if "color" in n:
            assert n["color"] in {"1", "2", "3", "4", "5", "6"}
        if n["type"] == "text":
            assert isinstance(n["text"], str) and n["text"]
    eids = [e["id"] for e in c["edges"]]
    assert len(eids) == len(set(eids)) and not (set(eids) & set(ids))
    for e in c["edges"]:
        assert e["fromNode"] in ids and e["toNode"] in ids, "cạnh trỏ nút không có"
        for s in ("fromSide", "toSide"):
            assert e.get(s, "top") in ("top", "right", "bottom", "left")
        if "color" in e:
            assert e["color"] in {"1", "2", "3", "4", "5", "6"}
    assert van == B.json_canvas(c["nodes"], c["edges"]), "canvas phải đúng định dạng Obsidian tự ghi (nếu không Obsidian ghi lại tệp)"
    return c


def test_json_canvas_dung_tung_byte_nhu_obsidian_tu_ghi():
    """Hai chuỗi mong đợi CHÉP NGUYÊN từ tệp Obsidian thật ghi lại khi mở canvas (đo 02/12/2026, scratchpad thu_dinh_dang_canvas.py):
    một dòng/nút, thụt tab, mảng rỗng `[]`, không có dòng trống cuối tệp; tệp đúng kiểu này mở/ghi đè khi đang mở đều giữ nguyên byte."""
    nut = [{"id": "b1", "type": "group", "x": 0, "y": 0, "width": 400, "height": 200, "label": "Nhóm thử", "color": "4"},
           {"id": "b2", "type": "text", "text": "🟠 [[X]]\ncâu hỏi «có nháy»", "x": 24, "y": 44, "width": 300, "height": 96, "color": "2"}]
    canh = [{"id": "e1", "fromNode": "b2", "fromSide": "right", "toNode": "b1", "toSide": "left", "label": "2 nguồn chung"}]
    assert B.json_canvas(nut, canh) == (
        '{\n\t"nodes":[\n\t\t{"id":"b1","type":"group","x":0,"y":0,"width":400,"height":200,"label":"Nhóm thử","color":"4"},\n\t\t'
        '{"id":"b2","type":"text","text":"🟠 [[X]]\\ncâu hỏi «có nháy»","x":24,"y":44,"width":300,"height":96,"color":"2"}\n\t],\n\t'
        '"edges":[\n\t\t{"id":"e1","fromNode":"b2","fromSide":"right","toNode":"b1","toSide":"left","label":"2 nguồn chung"}\n\t]\n}')
    mot = [{"id": "a1", "type": "text", "text": "Thử A — không cạnh\nxuống dòng", "x": 0, "y": 0, "width": 300, "height": 96}]
    assert B.json_canvas(mot, []) == (
        '{\n\t"nodes":[\n\t\t{"id":"a1","type":"text","text":"Thử A — không cạnh\\nxuống dòng","x":0,"y":0,"width":300,"height":96}\n\t],'
        '\n\t"edges":[]\n}')


# ───────────────────────────── xếp lưới nhóm ─────────────────────────────
def _bd_luoi(n: int, canh: list):
    return SimpleNamespace(cum=[SimpleNamespace(so=i) for i in range(1, n + 1)],
                           canh_cum=[{"a": a, "b": b, "n": w} for a, b, w in canh])


def _so_khong_ke(o: dict, bd) -> int:
    return sum(1 for e in bd.canh_cum
               if max(abs(o[e["a"]][0] - o[e["b"]][0]), abs(o[e["a"]][1] - o[e["b"]][1])) > 1)


@pytest.mark.parametrize("ten, n, canh", [
    # ba đồ thị nhỏ nhất (tìm trong 20.000 đồ thị ngẫu nhiên, 02/12/2026) mà bỏ MỘT quy tắc thì có đường nối không kề
    ("chỉ xếp kề được nhờ cải thiện cục bộ", 5, [(2, 5, 5), (1, 4, 3), (1, 2, 2), (3, 4, 2)]),
    ("nhóm đầu phải chọn ô nhiều chỗ trống", 6, [(3, 5, 6), (5, 6, 6), (1, 4, 5), (1, 5, 5), (2, 3, 3), (2, 6, 3)]),
    ("mỗi nhóm phải kéo về gần láng giềng", 6, [(1, 5, 6), (1, 4, 5), (3, 6, 4), (3, 4, 3), (2, 3, 2), (3, 5, 2)]),
    ("thành phần lớn đặt trước", 6, [(1, 2, 6), (5, 6, 5), (2, 6, 4), (1, 3, 2), (3, 5, 2)]),
    ("gốc là nhóm nối mạnh nhất", 7, [(1, 6, 6), (1, 3, 5), (3, 4, 5), (3, 7, 5), (2, 4, 3), (2, 5, 2), (5, 6, 2)]),
    ("chi phí cải thiện phải nhân trọng số", 7, [(2, 5, 6), (2, 3, 5), (1, 5, 4), (6, 7, 4), (5, 7, 3), (2, 4, 2), (3, 6, 2)]),
    ("sao: tâm 4 lá + 2 nhóm không nối", 7, [(1, 2, 5), (1, 3, 4), (1, 4, 3), (1, 5, 2)]),
])
def test_dat_luoi_moi_duong_noi_giua_hai_o_ke(ten, n, canh):
    bd = _bd_luoi(n, canh)
    o = B._dat_luoi(bd)
    assert set(o) == set(range(1, n + 1)) and len(set(o.values())) == n, "mỗi nhóm một ô riêng"
    assert _so_khong_ke(o, bd) == 0, ten


def test_dat_luoi_nhom_khong_noi_lap_o_theo_thu_tu_doc():
    assert B._dat_luoi(_bd_luoi(4, [])) == {1: (0, 0), 2: (1, 0), 3: (2, 0), 4: (0, 1)}
    assert B._dat_luoi(_bd_luoi(0, [])) == {}


def test_dat_luoi_tat_dinh_khi_doi_thu_tu_dau_vao():
    bd = _bd_luoi(7, [(1, 2, 5), (1, 3, 4), (2, 3, 3), (4, 5, 2), (5, 6, 2)])
    chuan = B._dat_luoi(bd)
    for hat in range(5):
        r = random.Random(hat)
        cum, canh = bd.cum[:], bd.canh_cum[:]
        r.shuffle(cum)
        r.shuffle(canh)
        assert B._dat_luoi(SimpleNamespace(cum=cum, canh_cum=canh)) == chuan


def test_dat_luoi_khong_te_hon_moc_do_02_12():
    """Mốc hồi quy: 300 đồ thị ngẫu nhiên (lược ≤ 2 đường mạnh nhất/nhóm như `phan_tich`) — đo 02/12/2026 có 108 đường nối
    không kề (chỉ tham lam: 282). Sửa thuật toán làm TỆ hơn mốc ⇒ đỏ; tốt hơn thì hạ mốc theo số đo mới."""
    tong = 0
    for hat in range(300):
        r = random.Random(hat)
        n = r.randint(1, 16)
        canh = [(a, b, r.randint(2, 6)) for a in range(1, n + 1) for b in range(a + 1, n + 1)
                if r.random() < r.choice((0.05, 0.15, 0.3))]
        canh.sort(key=lambda e: (-e[2], e[0], e[1]))
        dem, giu = {}, []
        for a, b, w in canh:
            if dem.get(a, 0) < 2 or dem.get(b, 0) < 2:
                giu.append((a, b, w))
                dem[a], dem[b] = dem.get(a, 0) + 1, dem.get(b, 0) + 1
        bd = _bd_luoi(n, giu)
        tong += _so_khong_ke(B._dat_luoi(bd), bd)
    assert tong <= 108, tong


def _trong(n, g) -> bool:
    return g["x"] <= n["x"] and g["y"] <= n["y"] and n["x"] + n["width"] <= g["x"] + g["width"] and n["y"] + n["height"] <= g["y"] + g["height"]


def _chong(a, b) -> bool:
    return not (a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"] or a["y"] + a["height"] <= b["y"] or b["y"] + b["height"] <= a["y"])


def _du_lieu_lon(so_cum=6, moi=7, so_le=9):
    chu_de, nguon = [], []
    for g in range(so_cum):
        tv = ["K%dS%02d" % (g, i) for i in range(moi - g % 3)]
        chu_de += tv
        for k in range(3):
            nguon.append(ng("K%d_N%d" % (g, k), *tv))
    le = ["LE%02d" % i for i in range(so_le)]
    chu_de += le
    for g in range(so_cum - 1):
        for k in range(2):
            nguon.append(ng("CAU%d_%d" % (g, k), "K%dS00" % g, "K%dS00" % (g + 1)))
    nguon.append(ng("RUT", "K0S01", "LE00", rut=True))
    nguon.append(ng("NGHICH", ("K1S01", "apply", "mod"), ("K2S01", "notyet", "low")))
    return cd(*chu_de), nguon


def test_canvas_chu_de_hop_le_moi_chu_de_mot_nut_trong_dung_khung():
    bd = B.phan_tich(*_du_lieu_lon())
    c = _hop_le_canvas(B.canvas_chu_de(bd))
    nhom = [n for n in c["nodes"] if n["type"] == "group"]
    van = [n for n in c["nodes"] if n["type"] == "text" and n["text"].startswith(("[[", "🔴", "🟠"))]
    assert len(nhom) == len(bd.cum) + (1 if bd.le else 0)
    slug_nut = {}
    for n in van:
        m = re.search(r"\[\[([^\]]+)\]\]", n["text"])
        slug_nut[m.group(1)] = n
    assert set(slug_nut) == set(bd.chu_de) and len(van) == len(bd.chu_de), "mỗi chủ đề hiện ĐÚNG một lần"
    for i, a in enumerate(nhom):
        for b in nhom[i + 1:]:
            assert not _chong(a, b), "hai khung nhóm chồng nhau"
    for c_ in bd.cum:
        g = next(n for n in nhom if n["label"].startswith(c_.nhan + " "))
        for s in c_.thanh_vien:
            assert _trong(slug_nut[s], g), "%s nằm ngoài khung %s" % (s, c_.nhan)
    g_le = next(n for n in nhom if n["label"].startswith(B.NHOM_RIENG))
    assert all(_trong(slug_nut[s], g_le) for s in bd.le)
    for i, a in enumerate(van):
        for b in van[i + 1:]:
            assert not _chong(a, b), "hai nút chủ đề chồng nhau"
    assert slug_nut["K0S01"].get("color") == B.MAU_RUT and slug_nut["LE00"].get("color") == B.MAU_RUT
    assert slug_nut["K1S01"].get("color") == B.MAU_LECH and "🟠" in slug_nut["K1S01"]["text"]
    assert "color" not in slug_nut["K0S03"]
    assert any(n["text"].startswith("# Bản đồ chủ đề") for n in c["nodes"] if n["type"] == "text"), "thiếu chú giải"
    id_nhom = {n["id"] for n in nhom}
    slug_cua_id = {n["id"]: s for s, n in slug_nut.items()}
    for e in c["edges"]:
        assert e.get("toEnd") == "none", "quan hệ «chung nguồn» đối xứng: không mũi tên"
        if {e["fromNode"], e["toNode"]} <= id_nhom:
            continue
        a, b = slug_cua_id[e["fromNode"]], slug_cua_id[e["toNode"]]
        assert bd.nhom_cua[a] == bd.nhom_cua[b] != B.NHOM_RIENG, "đường chủ đề–chủ đề chỉ nối hai chủ đề CÙNG một nhóm thật"
    # nút 📎 mở sơ đồ trích dẫn: mỗi nhóm một nút, nằm trong khung của nhóm, không đè nút chủ đề
    lk = [n for n in c["nodes"] if n["type"] == "text" and n["text"].startswith("📎 ")]
    assert len(lk) == len(B.danh_sach_so_do(bd))
    for c_ in bd.cum:
        g = next(n for n in nhom if n["label"].startswith(c_.nhan + " "))
        n_lk = next(n for n in lk if ("— %s]]" % c_.nhan) in n["text"])
        assert _trong(n_lk, g) and ("[[%s.canvas|" % B.ten_canvas_nhom(c_)) in n_lk["text"]
    for a in lk:
        assert not any(_chong(a, b) for b in van), "nút 📎 đè lên nút chủ đề"


def test_canvas_chu_de_duong_noi_chu_de_dung_tap_cap_dung_mau_dung_so():
    """Đường chủ đề–chủ đề = ĐÚNG tập cặp cùng nhóm chung ≥ 2 nguồn (không thiếu, không thừa); nhãn = số nguồn chung;
    đỏ khi trong nguồn chung có nguồn đã rút, cam khi đối nghịch, còn lại xám."""
    chu_de = cd("A", "B", "C", "D", "E")
    nguon = [ng("N1", "A", "B"), ng("N2", "A", "B"), ng("N3", "A", "B", rut=True),
             ng("N4", ("B", "apply", "mod"), ("C", "notyet", "mod")), ng("N5", "B", "C"),
             ng("N6", "A", "C"), ng("N7", "A", "C"),
             ng("N8", "D", "E"), ng("N9", "D", "E"), ng("N10", "C", "D")]
    bd = B.phan_tich(chu_de, nguon)
    assert bd.canh[("A", "B")]["rut"] == 1 and bd.canh[("A", "C")]["rut"] == 0
    c = _hop_le_canvas(B.canvas_chu_de(bd))
    ten = {n["id"]: re.search(r"\[\[([^\]]+)\]\]", n["text"]).group(1) for n in c["nodes"]
           if n["type"] == "text" and n["text"].startswith(("[[", "🔴", "🟠"))}
    cd_cd = {tuple(sorted((ten[e["fromNode"]], ten[e["toNode"]]))): e for e in c["edges"] if e["fromNode"] in ten}
    mong = {k for k, e in bd.canh.items() if e["n"] >= B.NGUONG_CHUNG and bd.nhom_cua[k[0]] == bd.nhom_cua[k[1]] != B.NHOM_RIENG}
    assert set(cd_cd) == mong and ("C", "D") not in cd_cd, "C–D chung 1 nguồn: không vẽ"
    assert cd_cd[("A", "B")]["label"] == "3" and cd_cd[("A", "B")]["color"] == B.MAU_RUT
    assert cd_cd[("B", "C")]["color"] == B.MAU_LECH and "color" not in cd_cd[("A", "C")]
    # CÙNG nhóm nhưng chỉ chung 1 nguồn (A–C) ⇒ không vẽ đường
    bd2 = B.phan_tich(cd("A", "B", "C"), [ng("M1", "A", "B"), ng("M2", "A", "B"), ng("M3", "B", "C"), ng("M4", "B", "C"), ng("M5", "A", "C")])
    assert bd2.nhom_cua["A"] == bd2.nhom_cua["C"] != B.NHOM_RIENG, "dữ liệu thử: A và C phải cùng một nhóm"
    c2 = _hop_le_canvas(B.canvas_chu_de(bd2))
    ten2 = {n["id"]: re.search(r"\[\[([^\]]+)\]\]", n["text"]).group(1) for n in c2["nodes"]
            if n["type"] == "text" and n["text"].startswith(("[[", "🔴", "🟠"))}
    assert {tuple(sorted((ten2[e["fromNode"]], ten2[e["toNode"]]))) for e in c2["edges"] if e["fromNode"] in ten2} == {("A", "B"), ("B", "C")}, \
        "A–C cùng nhóm nhưng chung 1 nguồn: không vẽ"


def test_canvas_chu_de_canh_tam_giac_noi_day_dinh_khong_vong_ngang():
    """Hồi quy (Obsidian thật 02/12): nhóm 3 chủ đề xếp tam giác; cạnh nút trên ↔ nút dưới-chéo phải đi đáy→đỉnh, không ra phía bên
    rồi cong vòng ngược (so |dx| với |dy| thô trên nút rộng gấp 3 lần cao)."""
    bd = B.phan_tich(cd("A", "B", "C"), [ng("N%d" % i, *ab) for i, ab in enumerate((("A", "B"),) * 3 + (("A", "C"),) * 3 + (("B", "C"),) * 2)])
    c = _hop_le_canvas(B.canvas_chu_de(bd))
    nut = {n["id"]: n for n in c["nodes"]}
    for e in c["edges"]:
        a, b = nut[e["fromNode"]], nut[e["toNode"]]
        if abs(a["y"] - b["y"]) >= B.NUT_CAO:
            assert {e["fromSide"], e["toSide"]} == {"top", "bottom"}, e


def test_vi_tri_vong_khong_chong_va_tat_dinh():
    assert B._vi_tri_vong(0)[0] == [] and B._vi_tri_vong(1) == ([(0, 0)], B.NUT_RONG, B.NUT_CAO)
    for n in range(2, 16):
        goc, rong, cao = B._vi_tri_vong(n)
        assert len(goc) == n and goc == B._vi_tri_vong(n)[0]
        assert min(x for x, _ in goc) == 0 and min(y for _, y in goc) == 0
        assert rong == max(x for x, _ in goc) + B.NUT_RONG and cao == max(y for _, y in goc) + B.NUT_CAO
        for i, a in enumerate(goc):
            for b in goc[i + 1:]:
                assert abs(a[0] - b[0]) >= B.NUT_RONG + B.KHE or abs(a[1] - b[1]) >= B.NUT_CAO + B.KHE, (n, a, b)


def test_thu_tu_vong_cap_noi_manh_nam_ke_nhau():
    # chuỗi mạnh A–B(9)–C(8)–D(7); A–D chỉ 2 ⇒ quanh vòng A, B, C, D (dây cung ngắn cho cặp mạnh)
    nguon = []
    for (a, b), w in {("A", "B"): 9, ("B", "C"): 8, ("C", "D"): 7, ("A", "D"): 2}.items():
        nguon += [ng("%s%s%d" % (a, b, k), a, b) for k in range(w)]
    bd = B.phan_tich(cd("A", "B", "C", "D"), nguon)
    assert B._thu_tu_vong(bd, ["A", "D", "C", "B"]) == ["A", "B", "C", "D"], "xếp theo độ nối, không theo thứ tự vào"
    assert B._thu_tu_vong(bd, []) == []
    # cặp chung 1 nguồn KHÔNG có đường vẽ ⇒ không được kéo hai chủ đề lại kề nhau (hoà ⇒ giữ thứ tự vào)
    mot = SimpleNamespace(canh={("A", "C"): {"n": 1}, ("B", "C"): {"n": 1}})
    assert B._thu_tu_vong(mot, ["A", "B", "C"]) == ["A", "B", "C"]


def test_canvas_chu_de_tat_dinh_khi_doi_thu_tu_dau_vao():
    chu_de, nguon = _du_lieu_lon()
    chuan = B.canvas_chu_de(B.phan_tich(chu_de, nguon))
    for hat in range(4):
        r = random.Random(hat)
        a, b = chu_de[:], nguon[:]
        r.shuffle(a)
        r.shuffle(b)
        assert B.canvas_chu_de(B.phan_tich(a, b)) == chuan


def test_canvas_rong_van_hop_le():
    bd = B.phan_tich([], [])
    c = _hop_le_canvas(B.canvas_chu_de(bd))
    assert [n["type"] for n in c["nodes"]] == ["text"] and c["edges"] == []


def test_nhan_nut_khong_lam_gay_lien_ket():
    bd = B.phan_tich([B.ChuDeBD("A", "Câu [[gãy]] | có\nxuống dòng " + "x" * 300)], [])
    t = json.loads(B.canvas_chu_de(bd))["nodes"][1]["text"]
    assert t.startswith("[[A]]\n") and "[[gãy]]" not in t and "\n" not in t[len("[[A]]\n"):]
    assert len(t) <= len("[[A]]\n") + B.TRAN_CAU_HOI


# ───────────────────────────── sơ đồ trích dẫn từng nhóm ─────────────────────────────
def _du_lieu_so_do():
    """Nhóm {A, B, C} + nhóm {D, E}; X riêng lẻ nối ra qua NX; Y riêng lẻ không nối ai; một nguồn nền."""
    nhieu = ["T%02d" % i for i in range(B.TRAN_NGUON_NEN + 1)]
    chu_de = cd("A", "B", "C", "D", "E", "X", "Y", *nhieu)
    nguon = [ng("S1", ("A", "apply", "mod"), ("B", "consider", "mod"), ("C", "notyet", "mod")),
             ng("S2", "A", "B"), ng("S3", "B", "C"), ng("S4", "A", "C"),
             ng("CAU", ("A", "apply", "mod"), ("D", "apply", "mod"), rut=True),
             ng("DE1", "D", "E"), ng("DE2", "D", "E"),
             ng("NX", ("X", "consider", "mod"), ("E", "apply", "mod")),
             ng("CHI_A", "A"), ng("Y1", "Y"),
             ng("NEN", "A", "B", *nhieu)]
    for i in range(0, len(nhieu) - 1, 2):
        nguon += [ng("TT%d_%d" % (i, k), nhieu[i], nhieu[i + 1]) for k in range(2)]
    return chu_de, nguon


def test_chon_nguon_dung_dieu_kien_va_bo_nguon_nen():
    bd = B.phan_tich(*_du_lieu_so_do())
    nhom_abc = next(c for c in bd.cum if "A" in c.thanh_vien)
    chon, tong = B._chon_nguon(bd, nhom_abc.thanh_vien)
    ten = [t for t, _, _ in chon]
    assert set(ten) == {"S1", "S2", "S3", "S4", "CAU"} and tong == 5
    assert "NEN" not in ten and "CHI_A" not in ten, "nguồn nền và nguồn chỉ một chủ đề trong nhóm, không nối ra: không vẽ"
    assert ten[0] == "CAU", "nguồn đã rút luôn được ưu tiên khi cắt trần"
    assert dict((t, (tr, ngo)) for t, tr, ngo in chon)["CAU"] == (["A"], ["D"])


def test_chon_nguon_cat_tran_va_noi_ro():
    tv = ["A", "B"]
    nguon = [ng("P%03d" % i, "A", "B") for i in range(B.TOI_DA_NGUON_NHOM + 7)] + [ng("Z_RUT", "A", "B", rut=True)]
    bd = B.phan_tich(cd(*tv), nguon)
    chon, tong = B._chon_nguon(bd, tv)
    assert len(chon) == B.TOI_DA_NGUON_NHOM and tong == B.TOI_DA_NGUON_NHOM + 8 and chon[0][0] == "Z_RUT"
    sd = B.danh_sach_so_do(bd)[0]
    van = "\n".join(n["text"] for n in json.loads(B.canvas_nhom(bd, sd, {}))["nodes"])
    assert "Vẽ %d/%d nguồn" % (B.TOI_DA_NGUON_NHOM, B.TOI_DA_NGUON_NHOM + 8) in van, "cắt trần phải nói rõ"


def test_danh_sach_so_do_rieng_le_chi_khi_co_nguon_noi_ra():
    bd = B.phan_tich(*_du_lieu_so_do())
    ds = B.danh_sach_so_do(bd)
    assert [sd.so for sd in ds][-1] == 0 and ds[-1].ten == B.TEN_CANVAS_LE
    le = ds[-1]
    assert le.chu_de == ["X"] and [t for t, _, _ in le.nguon] == ["NX"], "Y không nối ai: không vẽ"
    assert len({sd.ten for sd in ds}) == len(ds), "tên tệp canvas trùng"
    bd2 = B.phan_tich(cd("A", "B", "Y"), [ng("S1", "A", "B"), ng("S2", "A", "B"), ng("Y1", "Y")])
    assert [sd.so for sd in B.danh_sach_so_do(bd2)] == [1], "không chủ đề lẻ nào nối ra ⇒ không dựng sơ đồ riêng lẻ"


def test_ten_canvas_nhom_an_toan_lam_lien_ket():
    c = B.Cum(so=3, thanh_vien=[], dai_dien=['Ten/xau:co*ky?tu"<cam>|#^[x]_' + "z" * 60 + "_20261102"])
    t = B.ten_canvas_nhom(c)
    assert t.startswith("Nhóm nguồn — ") and not re.search(r'[\\/:*?"<>|#^\[\]…]', t)
    assert t.endswith("z" * 60), "không cắt (hai nhóm trùng 40 ký tự đầu sẽ ghi đè nhau); bỏ hậu tố ngày"
    assert B.ten_canvas_nhom(B.Cum(so=9, thanh_vien=[], dai_dien=["A_20261101"])) == B.ten_canvas_nhom(
        B.Cum(so=1, thanh_vien=[], dai_dien=["A_20260601"])), "nhóm đổi thứ hạng hay có bản mới ⇒ tên tệp KHÔNG đổi (22/12/2026)"
    assert B.ten_canvas_nhom(B.Cum(so=4, thanh_vien=[])) == "Nhóm 04"


def test_canvas_nhom_ba_cot_mau_theo_quyet_dinh_va_dau_hieu():
    chu_de, nguon = _du_lieu_so_do()
    nguon = [B.NguonBD(ten=n.ten, tieu_de=n.tieu_de, rut=n.rut, dong=n.dong, tom_tat=(n.ten == "S2")) for n in nguon]
    kq = B.dung_ban_do(chu_de, nguon)
    bd = kq.ban_do
    sd = next(s for s in B.danh_sach_so_do(bd) if "A" in s.chu_de)
    c = _hop_le_canvas(kq.canvas_nhom[sd.ten])
    theo = {}
    for n in c["nodes"]:
        m = re.search(r"\[\[([^\]|]+)\]\]", n["text"])
        if m and not n["text"].startswith("#"):
            theo.setdefault(m.group(1), n)
    assert {theo[s]["x"] for s in ("A", "B", "C")} == {B.COT_NHOM_X[0]}
    assert {theo[t]["x"] for t in ("S1", "S2", "S3", "S4", "CAU")} == {B.COT_NHOM_X[1]}
    assert theo["D"]["x"] == B.COT_NHOM_X[2], "chủ đề nhóm khác ở cột phải"
    assert theo["CAU"]["text"].startswith("🔴 [[CAU]]") and theo["CAU"]["color"] == B.MAU_RUT
    assert theo["S2"]["text"].startswith("🇻🇳 [[S2]]") and "🇻🇳" not in theo["S3"]["text"]
    dich = kq.ban_do.nhom_cua["D"]
    assert ("↗ [[%s.canvas|%s]]" % (next(s.ten for s in B.danh_sach_so_do(bd) if "D" in s.chu_de), dich)) in theo["D"]["text"]
    canh = {(e["fromNode"], e["toNode"]): e for e in c["edges"]}
    mau = lambda a, b: canh[(theo[a]["id"], theo[b]["id"])].get("color")  # noqa: E731
    assert mau("A", "S1") == B.MAU_AP_DUNG and mau("B", "S1") == B.MAU_CAN_NHAC and mau("C", "S1") is None
    assert mau("CAU", "D") == B.MAU_AP_DUNG, "màu đường sang cột phải theo quyết định của chủ đề NGOÀI nhóm"
    assert all(e.get("toEnd") == "none" for e in c["edges"])
    for cot in B.COT_NHOM_X:
        nut = sorted((n for n in c["nodes"] if n["x"] == cot and not n["text"].startswith("#")), key=lambda n: n["y"])
        assert all(a["y"] + a["height"] <= b["y"] for a, b in zip(nut, nut[1:])), "nút trong một cột chồng nhau"


def test_canvas_nhom_cam_khi_mot_chu_de_ghi_ca_hai_thai_cuc():
    bd = B.phan_tich(cd("A", "B"), [ng("P1", ("A", "apply", "mod"), ("A", "notyet", "mod"), ("B", "consider", "mod")), ng("P2", "A", "B")])
    sd = B.danh_sach_so_do(bd)[0]
    c = json.loads(B.canvas_nhom(bd, sd, {}))
    id_a = next(n["id"] for n in c["nodes"] if n["text"].startswith("🟠 [[A]]") or n["text"].startswith("[[A]]"))
    id_p1 = next(n["id"] for n in c["nodes"] if "[[P1]]" in n["text"])
    assert next(e for e in c["edges"] if (e["fromNode"], e["toNode"]) == (id_a, id_p1))["color"] == B.MAU_LECH


def test_xep_doc_day_xuong_khi_chong_va_cot_trai_khong_chong():
    assert B._xep_doc([("b", 10), ("a", 0), ("c", 500)], 100) == {"a": 0, "b": 100, "c": 500}
    # bốn chủ đề cùng trích đúng hai nguồn ⇒ cùng muốn một độ cao ⇒ phải đẩy xuống, không chồng
    bd = B.phan_tich(cd("A", "B", "C", "D"), [ng("P1", "A", "B", "C", "D"), ng("P2", "A", "B", "C", "D")])
    c = json.loads(B.canvas_nhom(bd, B.danh_sach_so_do(bd)[0], {}))
    trai = sorted((n for n in c["nodes"] if n["x"] == B.COT_NHOM_X[0] and not n["text"].startswith("#")), key=lambda n: n["y"])
    assert len(trai) == 4 and all(a["y"] + a["height"] <= b["y"] for a, b in zip(trai, trai[1:]))


def test_canvas_nhom_cat_tran_chu_de_ngoai_va_noi_ro(monkeypatch):
    monkeypatch.setattr(B, "TOI_DA_NGOAI_NHOM", 1)
    bd = B.phan_tich(cd("A", "B", "X1", "X2"),
                     [ng("P1", "A", "B"), ng("P2", "A", "B"), ng("Q1", "A", "X1"), ng("Q2", "A", "X2"), ng("Q3", "B", "X2")])
    sd = next(s for s in B.danh_sach_so_do(bd) if s.so == 1)
    c = json.loads(B.canvas_nhom(bd, sd, {}))
    phai = [n for n in c["nodes"] if n["x"] == B.COT_NHOM_X[2]]
    assert [re.search(r"\[\[([^\]|]+)\]\]", n["text"]).group(1) for n in phai] == ["X2"], "vượt trần: giữ chủ đề ngoài chung NHIỀU nguồn nhất"
    assert {e["toNode"] for e in c["edges"]} & {n["id"] for n in phai} == {phai[0]["id"]}
    assert "1/2 chủ đề ngoài" in next(n["text"] for n in c["nodes"] if n["text"].startswith("#")), "cắt trần phải nói rõ"


def test_trong_tam_go_duong_cat_nhau():
    # đồ thị PHẲNG (a1–p · a2–q,r · a3–s) đưa vào lộn thứ tự (đang có đường cắt): sau sắp trọng tâm KHÔNG còn cặp đường nào cắt nhau
    ke_trai = {"a1": ["p"], "a2": ["q", "r"], "a3": ["s"]}
    ke_giua = {"p": ["a1"], "q": ["a2"], "r": ["a2"], "s": ["a3"]}
    vt0, vg0 = {"a3": 0, "a1": 1, "a2": 2}, {"r": 0, "s": 1, "p": 2, "q": 3}
    canh0 = [(vt0[s], vg0[t]) for s, ts in ke_trai.items() for t in ts]
    assert any((a[0] - b[0]) * (a[1] - b[1]) < 0 for i, a in enumerate(canh0) for b in canh0[i + 1:]), "dữ liệu thử phải có đường cắt"
    trai, giua = B._trong_tam(["a3", "a1", "a2"], ["r", "s", "p", "q"], ke_trai, ke_giua)
    vt, vg = {s: i for i, s in enumerate(trai)}, {t: i for i, t in enumerate(giua)}
    canh = [(vt[s], vg[t]) for s, ts in ke_trai.items() for t in ts]
    assert not any((a[0] - b[0]) * (a[1] - b[1]) < 0 for i, a in enumerate(canh) for b in canh[i + 1:])
    assert B._trong_tam(["a3", "a1", "a2"], ["r", "s", "p", "q"], ke_trai, ke_giua) == (trai, giua)


def test_so_do_tat_dinh_khi_doi_thu_tu_dau_vao():
    chu_de, nguon = _du_lieu_so_do()
    chuan = B.dung_ban_do(chu_de, nguon)
    for hat in range(3):
        r = random.Random(hat)
        a, b = chu_de[:], nguon[:]
        r.shuffle(a)
        r.shuffle(b)
        kq = B.dung_ban_do(a, b)
        assert kq.canvas_nhom == chuan.canvas_nhom and kq.canvas_chu_de == chuan.canvas_chu_de
        assert kq.lien_quan == chuan.lien_quan and kq.cung_trich == chuan.cung_trich


# ───────────────────────────── Mermaid ở chủ đề / nguồn ─────────────────────────────
def _mm_khoi(L: list) -> list:
    van = "\n".join(L)
    return van.split("```mermaid\n", 1)[1].split("```", 1)[0].splitlines()


def test_nhan_mm_ten_xau_rut_gon_va_khong_gan_lien_ket():
    assert B._nhan_mm_ghi_chu("PMID 123") == ("PMID 123", True)
    nhan, bam = B._nhan_mm_ghi_chu('Ten (xau) "co" [ngoac]_20261102')
    assert bam is False and not re.search(r'["\[\]{}()|<>#%;]', nhan)
    bd = B.phan_tich(cd("A", "B"), [ng("N1", "A", "B"), ng("N(x)", "A", "B")])
    mm = _mm_khoi(B.so_do_mm_nguon(bd, "N1"))
    assert next(d for d in mm if "internal-link" in d).strip() == "class S0 internal-link", "tên có ngoặc: không gắn liên kết (sơ đồ gãy)"


def _kieu_mm(L):
    return {int(m.group(1)): m.group(2) for m in (re.match(r"\s+linkStyle (\d+) stroke:(#\w+)", d) for d in L) if m}


def test_so_do_mm_nguon_hinh_sao_trich_cung_tran_va_khong_ve_lai_chu_de():
    # P được 3 chủ đề trích; mỗi Q_i được đúng 2 trong 3 chủ đề ấy trích cùng ⇒ P có TOI_DA + 2 cặp trích cùng
    n = B.TOI_DA_LIEN_QUAN_MM + 2
    nguon = [ng("P", "A", "B", "C")] + [ng("Q%02d" % i, "A", "B") for i in range(n)]
    bd = B.phan_tich(cd("A", "B", "C"), nguon)
    mm = _mm_khoi(B.so_do_mm_nguon(bd, "P"))
    canh = [d for d in mm if "chủ đề chung|" in d]
    assert mm[1].strip() == 'S0(("P"))' and len(canh) == B.TOI_DA_LIEN_QUAN_MM
    assert sum(d.strip().startswith("S0 ") for d in canh) == 3 and sum(d.strip().endswith(" S0") for d in canh) == 3, "sao cân hai phía"
    assert any('NK["… và %d nguồn khác"]' % (n - B.TOI_DA_LIEN_QUAN_MM) in d for d in mm) and "    S0 -.- NK" in mm
    assert not any(re.search(r'"(A|B|C)"', d) for d in mm), "phía chủ đề đã có ở «Sơ đồ — cùng nguồn» của hồ sơ nguồn: không vẽ lại"
    assert next(d for d in mm if "internal-link" in d).strip() == "class S0,%s internal-link" % ",".join(
        "N%d" % i for i in range(1, B.TOI_DA_LIEN_QUAN_MM + 1))
    assert B.so_do_mm_nguon(B.phan_tich(cd("A"), [ng("Q", "A")]), "Q") == []
    assert B.so_do_mm_nguon(B.phan_tich(cd("A", "B"), [ng("Q", "A", "B")]), "Q") == [], "hai chủ đề nhưng không cặp trích cùng: rỗng"


def test_so_do_mm_nguon_nguon_trich_cung_da_rut_to_do():
    bd = B.phan_tich(cd("A", "B"), [ng("P", "A", "B"), ng("R", "A", "B", rut=True)])
    mm = _mm_khoi(B.so_do_mm_nguon(bd, "P"))
    assert "    N1 ---|2 chủ đề chung| S0" in mm and '    N1["R"]' in mm
    assert _kieu_mm(mm).get(0) == B.MAU_HEX[B.MAU_RUT], "nguồn trích cùng đã rút: đường đỏ"
    assert 0 not in _kieu_mm(_mm_khoi(B.so_do_mm_nguon(bd, "R"))), "nguồn trích cùng chưa rút: đường xám"


def test_dong_lien_quan_va_cung_trich_co_lien_ket_so_do_nhom():
    kq = B.dung_ban_do(*_du_lieu_so_do())
    sd_a = next(s for s in B.danh_sach_so_do(kq.ban_do) if "A" in s.chu_de)
    a = "\n".join(kq.lien_quan["A"])
    assert ("[[%s.canvas|chủ đề này và từng nguồn dùng chung]]" % sd_a.ten) in a and "[[%s]]" % B.TEN_TRANG in a
    assert "```mermaid" not in a and "| " not in a and "Nhóm 0" not in a, "đọc bằng câu: không sơ đồ số nguồn, không bảng đếm, không mã nhóm"
    assert ".canvas" not in "\n".join(kq.lien_quan["Y"]), "chủ đề không nằm trên sơ đồ nào: không liên kết giả"
    cau = "\n".join(kq.cung_trich["CAU"])
    sd_d = next(s for s in B.danh_sach_so_do(kq.ban_do) if "D" in s.chu_de)
    assert ("[[%s.canvas|" % sd_a.ten) in cau and ("[[%s.canvas|" % sd_d.ten) in cau, "nguồn cầu nối có trên sơ đồ của CẢ hai nhóm"
    assert "## Thường được trích cùng" not in cau and "```mermaid" not in cau, "CAU không có cặp trích cùng: chỉ có liên kết sơ đồ nhóm"
    assert "CHI_A" not in kq.cung_trich and "NEN" not in kq.cung_trich, \
        "nguồn nền: không trên sơ đồ nhóm, không cặp trích cùng — phía chủ đề do «Sơ đồ — cùng nguồn» của hồ sơ nguồn lo"
    s1 = kq.cung_trich["S1"]
    assert s1[0].startswith("📎 ") and "## Thường được trích cùng" in s1


def test_than_trang_liet_ke_so_do_nhom():
    kq = B.dung_ban_do(*_du_lieu_so_do())
    van = "\n".join(kq.than_trang)
    for sd in B.danh_sach_so_do(kq.ban_do):
        assert "[[%s.canvas|" % sd.ten in van
    assert "> 📎 [[%s.canvas|" % B.danh_sach_so_do(kq.ban_do)[0].ten in van


# ───────────────────────────── Canvas đề tài ─────────────────────────────
def test_canvas_de_tai_ba_cot_rut_bai_do_va_nguon_nen_khong_noi_chu_de():
    nhieu = ["T%02d" % i for i in range(B.TRAN_NGUON_NEN + 1)]
    chu_de = cd("A", "B", *nhieu)
    nguon = [ng("P1", "A", "B"), ng("P2", "A", rut=True), ng("NEN", *nhieu)]
    bd = B.phan_tich(chu_de, nguon)
    dt_ = [B.DeTaiBD(ma="DT1", khau="G2", do_duoc=True, so_tltk=10,
                     nguon=(("P1", False, ("A", "B")), ("P2", True, ("A",)), ("NEN", False, tuple(nhieu)))),
           B.DeTaiBD(ma="DT0", khau="", do_duoc=False, so_tltk=3, nguon=())]
    c = _hop_le_canvas(B.canvas_de_tai(bd, dt_))
    theo_text = {re.search(r"\[\[([^\]]+)\]\]", n["text"]).group(1): n for n in c["nodes"] if "[[" in n["text"]}
    assert theo_text["P2"]["color"] == B.MAU_RUT and theo_text["DT1"]["color"] == B.MAU_RUT
    assert "⚪ không đo được" in theo_text["DT0"]["text"], "không đo được ≠ ổn: phải nói ra"
    id_nen = theo_text["NEN"]["id"]
    assert not any(e["fromNode"] == id_nen for e in c["edges"]), "nguồn nền không nối tới từng chủ đề"
    assert "nguồn nền" in theo_text["NEN"]["text"]
    cd_ids = {theo_text[s]["id"] for s in ("A", "B")}
    noi = {(e["fromNode"], e["toNode"]) for e in c["edges"]}
    assert (theo_text["P1"]["id"], theo_text["A"]["id"]) in noi and (theo_text["P1"]["id"], theo_text["B"]["id"]) in noi
    assert all(theo_text[s]["x"] > theo_text["P1"]["x"] > theo_text["DT1"]["x"] for s in ("A", "B"))
    assert cd_ids and not any(s in theo_text for s in nhieu), "chủ đề chỉ nối qua nguồn nền thì không vẽ"


def test_canvas_de_tai_tran_so_nguon_va_noi_ro():
    chu_de = cd("A")
    nguon = [ng("P%03d" % i, "A") for i in range(B.TOI_DA_NGUON_DE_TAI + 5)]
    bd = B.phan_tich(chu_de, nguon)
    d = B.DeTaiBD(ma="DT", khau="G1", do_duoc=True, so_tltk=99, nguon=tuple(("P%03d" % i, i == 44, ("A",)) for i in range(B.TOI_DA_NGUON_DE_TAI + 5)))
    c = _hop_le_canvas(B.canvas_de_tai(bd, [d]))
    nut_ng = [n for n in c["nodes"] if re.match(r"(🔴 )?\[\[P\d{3}\]\]", n["text"])]
    assert len(nut_ng) == B.TOI_DA_NGUON_DE_TAI
    assert any("P044" in n["text"] for n in nut_ng), "nguồn đã rút luôn được ưu tiên vẽ"
    dt_nut = next(n for n in c["nodes"] if "[[DT]]" in n["text"])
    assert "vẽ %d/%d nguồn" % (B.TOI_DA_NGUON_DE_TAI, B.TOI_DA_NGUON_DE_TAI + 5) in dt_nut["text"]


def test_dung_ban_do_khong_co_de_tai_thi_khong_dung_canvas_de_tai():
    chu_de, nguon = hai_cum()
    assert B.dung_ban_do(chu_de, nguon, None).canvas_de_tai is None
    assert B.dung_ban_do(chu_de, nguon, []).canvas_de_tai is None
    kq = B.dung_ban_do(chu_de, nguon, None, co_de_tai=True)
    van = "\n".join(kq.than_trang)
    assert "[[%s.canvas]]" % B.TEN_CANVAS_DE_TAI in van and "⚪ Lượt này không đo được" in van


# ───────────────────────────── mục liên quan · trang ─────────────────────────────
def test_dong_lien_quan_noi_dung_chung_chung_cu_ve_viec_gi():
    """Bác sĩ 22/12/2026: «Nhóm 19», tên tệp và bảng số nguồn chung «không thể hiểu là đang trình bày gì» ⇒ mỗi chủ đề phải nói cùng dựa
    vào chứng cứ nào (tiêu đề nguồn, bấm được)."""
    bd = B.phan_tich(*hai_cum())
    a = B.dong_lien_quan(bd, "A")
    assert a[0] == "## Chủ đề liên quan"
    ten = [d for d in a if d.startswith("- **[[")]
    assert ten == ["- **[[B]]**", "- **[[C]]**"], "nhiều nguồn chung hơn đứng trước"
    b = a[a.index("- **[[B]]**") + 1]
    assert b.startswith("    - *Cùng dựa vào:* ") and all("Tiêu đề %s ([[%s]])" % (n, n) in b for n in ("N1", "N2", "N3"))
    assert "nguồn khác" not in b
    f = "\n".join(B.dong_lien_quan(bd, "F"))
    assert "Chưa chủ đề nào khác trong kho dùng chung chứng cứ với trang này." in f and "không có nghĩa là không liên quan về lâm sàng" in f
    assert B.dong_lien_quan(bd, "KHONG_CO") == [], "bản cũ/chủ đề ngoài bản đồ: không thêm mục"


def test_dong_lien_quan_nhieu_nguon_chung_noi_con_bao_nhieu_nguon():
    n = B.TOI_DA_NGUON_NEU_TEN + 2
    bd = B.phan_tich(cd("A", "B"), [ng("N%d" % i, "A", "B") for i in range(n)])
    d = next(x for x in B.dong_lien_quan(bd, "A") if "Cùng dựa vào" in x)
    assert d.count("([[N") == B.TOI_DA_NGUON_NEU_TEN and d.endswith(" và 2 nguồn khác.")


def test_ten_nguon_dung_chung_khong_bao_gio_cat_giua_cau():
    dai = "AVATAR theo dõi dài hạn: phẫu thuật thay van sớm ở hẹp chủ nặng thật sự không triệu chứng giảm biến cố gộp; giảm tử vong mọi nguyên nhân sau 63 tháng"
    assert B._y_dau(dai) == dai.split(";")[0]
    khong_cho_cat = "Phẫu thuật thay van sớm (ở hẹp chủ nặng; không triệu chứng) " + "giảm biến cố gộp và tử vong " * 5
    assert B._y_dau(khong_cho_cat) == khong_cho_cat.strip(), "dấu ; trong ngoặc không phải ranh giới vế; không cắt được thì để nguyên"
    bd = B.phan_tich(cd("A", "B"), [ng("N1", "A", "B", tieu_de=dai)])
    van = "\n".join(B.dong_lien_quan(bd, "A"))
    assert "…" not in van and "giảm biến cố gộp ([[N1]])" in van


def test_dong_lien_quan_hai_chu_de_ket_luan_khac_nhau_thi_neu_ro_ai_ghi_gi():
    bd = B.phan_tich(cd("A", "B", "C"), [ng("AN", "A", "B"), ng("DN", ("A", "apply", "mod"), ("B", "notyet", "mod")),
                                         ng("KM", ("A", "apply", "mod"), ("C", "consider", "mod")), ng("N2", "A", "C")])
    L = B.dong_lien_quan(bd, "A")
    iB, iC = L.index("- **[[B]]**"), L.index("- **[[C]]**")
    vB = "\n".join(L[iB + 1:iC] if iB < iC else L[iB + 1:])
    vC = "\n".join(L[iC + 1:iB] if iC < iB else L[iC + 1:])
    assert "🟠 *Kết luận ngược nhau:* [[DN]] trang này ghi «áp dụng ngay», trang kia ghi «chưa đủ để đổi thực hành»" in vB
    assert "xem hai bên có nói về cùng nhóm người bệnh và cùng kết cục không" in vB, "đặt cạnh, không phán bên nào đúng"
    assert vB.index("([[DN]])") < vB.index("([[AN]])"), "nguồn hai bên dùng khác nhau được nêu tên trước, không theo thứ tự chữ cái"
    assert "*Dùng ở mức khác nhau:* [[KM]]" in vC and "ngược nhau" not in vC


def test_dong_lien_quan_cat_bot_va_noi_con_bao_nhieu():
    slugs = ["Z%02d" % i for i in range(B.TOI_DA_LIEN_QUAN + 3)]
    bd = B.phan_tich(cd("A", *slugs), [ng("N%02d" % i, "A", s) for i, s in enumerate(slugs)])
    van = B.dong_lien_quan(bd, "A")
    assert sum(1 for d in van if d.startswith("- **[[Z")) == B.TOI_DA_LIEN_QUAN
    assert "Còn 3 chủ đề khác dùng chung ít nguồn hơn." in van


def test_than_trang_co_du_phan_va_mermaid_an_toan():
    chu_de, nguon = _du_lieu_lon()
    nguon = nguon + [ng("XAU", "K0S00", "K3S00", tieu_de='Tiêu đề "xấu" [có] (ngoặc) | ống # % ;')]
    bd = B.phan_tich(chu_de, nguon)
    dt_ = [B.DeTaiBD(ma="DT1", khau="G2", do_duoc=True, so_tltk=4, nguon=(("RUT", True, ("K0S01", "LE00")),))]
    L = B.than_trang(bd, dt_, True)
    van = "\n".join(L)
    for p in ("## Mở nhanh", "## Các nhóm chủ đề", "## Chủ đề riêng lẻ", "## Nguồn cầu nối", "## Cặp trích dẫn đi cùng nhau",
              "## Đề tài nghiên cứu", "## Cách đọc và giới hạn"):
        assert p in van, p
    assert "[[%s.canvas]]" % B.TEN_CANVAS_CHU_DE in van and "[[%s.canvas]]" % B.TEN_CANVAS_DE_TAI in van
    mm = van.split("```mermaid\n", 1)[1].split("```", 1)[0]
    so_canh = 0
    for d in mm.splitlines():
        m = re.match(r'\s+N\d+\["(.*)"\]$', d)
        if m:
            assert not re.search(r'["\[\]{}()|#%;]', m.group(1).replace("<br/>", "")), d
        if re.match(r"\s+N\d+ ---\|", d):
            so_canh += 1
        m2 = re.match(r"\s+linkStyle (\d+) ", d)
        if m2:
            assert int(m2.group(1)) < so_canh
    assert so_canh == len(bd.canh_cum)
    assert "| [[DT1]] | G2 | 4 | 1 | 2 | 🔴 1 |" in van
    assert "gần nhất:" in van, "chủ đề riêng lẻ phải chỉ hàng xóm gần nhất (nếu có)"


def test_mm_bo_ky_tu_cu_phap():
    assert B._mm('a"b[c]d{e}f(g)h|i#j%k;l\\m`n') == "a b c d e f g h i j k l m n"
    assert len(B._mm("x" * 200, 20)) == 20


# ───────────────────────────── tích hợp vault ─────────────────────────────
def _chu_de_that(slug, tep, items, q=None):
    return X.ChuDe(slug=slug, tep=tep, sha="s" + slug, data={"meta": {"question": q or ("Câu hỏi " + slug), "updated": "2026-11-01"},
                                                            "summary": {}, "items": items})


def _muc(pmid, dec="consider", grade="mod", title="Mục"):
    return {"title": title + " " + pmid, "pmid": pmid, "decision": dec, "gradeLevel": grade, "source": "S"}


def _kho():
    return [
        _chu_de_that("Tim_20261001", "WebDashboard_Tim_20261001.html", [_muc("101"), _muc("102"), _muc("103")]),
        _chu_de_that("Tim_20261101", "WebDashboard_Tim_20261101.html", [_muc("101", "apply"), _muc("102"), _muc("104")]),
        _chu_de_that("Than_20261101", "WebDashboard_Than_20261101.html", [_muc("101", "notyet"), _muc("102"), _muc("105")]),
        _chu_de_that("Phoi_20261101", "WebDashboard_Phoi_20261101.html", [_muc("106"), _muc("107")]),
    ]


def test_dung_ban_sao_co_trang_canvas_muc_lien_quan_va_tat_dinh():
    ds = _kho()
    a = X.dung_ban_sao(ds, [], X.NguonRut(), HOM_NAY)
    assert a == X.dung_ban_sao(list(reversed(ds)), [], X.NguonRut(), HOM_NAY), "đổi thứ tự dashboard không được đổi tệp nào"
    assert X.DUONG_BAN_DO_TRANG in a and X.DUONG_BAN_DO_CHU_DE in a and X.DUONG_BAN_DO_DE_TAI not in a
    _hop_le_canvas(a[X.DUONG_BAN_DO_CHU_DE])
    tim = _tran(a["%s/Tim_20261101.md" % X.THU_MUC_CHU_DE])
    assert "## Chủ đề liên quan" in tim and "[[Than_20261101]]" in tim.split("## Chủ đề liên quan", 1)[1].split("## Bằng chứng chi tiết")[0]
    assert tim.index("## Chủ đề liên quan") < tim.index("## Bằng chứng chi tiết")
    assert 'nhom_chu_de: "Nhóm 01"' in tim
    cu = a["%s/Tim_20261001.md" % X.THU_MUC_CHU_DE]
    assert "## Chủ đề liên quan" not in cu and "nhom_chu_de" not in cu, "bản CŨ không vào bản đồ"
    assert X.lien_trang_dau("Bản đồ tổng quan", X.DUONG_BAN_DO_TRANG) in a[X.TEN_TRANG_DAU]
    hub = a["%s/PMID 101.md" % X.THU_MUC_BANG_CHUNG]
    assert "## Thường được trích cùng" in hub and "[[PMID 102]]" in hub.split("## Thường được trích cùng", 1)[1]
    trang = a[X.DUONG_BAN_DO_TRANG]
    assert trang.startswith("---\n") and 'loai: "chi-muc-ban-do"' in trang and "[[00 Bắt đầu]]" in trang
    assert "🟠" in trang, "Tim «Áp dụng» ↔ Thận «Chưa đủ» với PMID 101 là đối nghịch"
    phoi = a["%s/Phoi_20261101.md" % X.THU_MUC_CHU_DE]
    assert 'nhom_chu_de: "%s"' % B.NHOM_RIENG in phoi


def test_dung_ban_sao_ghi_so_do_nhom_va_danh_dau_tom_tat_tieng_viet():
    ds = _kho()
    a = X.dung_ban_sao(ds, [], X.NguonRut(), HOM_NAY)
    so_do = [r for r in a if r.startswith("%s/%s/" % (X.THU_MUC_CHI_MUC, B.THU_MUC_NHOM))]
    assert so_do and all(r.endswith(".canvas") for r in so_do)
    for r in so_do:
        _hop_le_canvas(a[r])
    tim = a["%s/Tim_20261101.md" % X.THU_MUC_CHU_DE]
    ten = so_do[0].rsplit("/", 1)[1][:-len(".canvas")]
    assert "[[%s.canvas|chủ đề này và từng nguồn dùng chung]]" % ten in tim, "chủ đề trỏ tới ĐÚNG tệp sơ đồ đã ghi"
    assert "🇻🇳 [[" not in "".join(a[r] for r in so_do), "không đo được kho tóm tắt ⇒ không đánh dấu"
    pb = X.chuoi_phien_ban(ds)
    hub = X.gom_hub(ds, X.NguonRut(), pb)
    ten_map = X.lap_ten_hub(hub.keys())
    kho = X.TT.KhoTomTat(do_duoc=True, theo_pmid={"101": object()})
    kq = X.ban_do_tong_quan(ds, hub, pb, ten_map, None, None, HOM_NAY, kho)
    assert kq.ban_do.nguon["PMID 101"].tom_tat is True and kq.ban_do.nguon["PMID 102"].tom_tat is False
    assert any("🇻🇳 [[PMID 101]]" in v for v in kq.canvas_nhom.values())
    assert X.ban_do_tong_quan(ds, hub, pb, ten_map, None, None, HOM_NAY, X.TT.KhoTomTat()).ban_do.nguon["PMID 101"].tom_tat is False, \
        "kho không đo được ≠ có bản"


def test_dung_ban_sao_noi_kho_tom_tat_that_vao_so_do_nhom(tmp_path):
    """Đi trọn đường thật: kho TomTatChungCu trên đĩa → nap_kho → dung_ban_sao ⇒ 🇻🇳 trên sơ đồ nhóm KHỚP mục tóm tắt ở hồ sơ nguồn."""
    tm = tmp_path / "TomTatChungCu"
    (tm / "_nguon").mkdir(parents=True)
    (tm / "_nguon" / "PMID-101.json").write_text(json.dumps(
        {"phien_ban_khuon": 2, "khoa": "PMID-101", "pmid": "101", "doi": "", "loai_thiet_ke": "rct", "thiet_ke_mo_ta": "Thử nghiệm ngẫu nhiên"},
        ensure_ascii=False), encoding="utf-8")
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, kho_tom_tat=X.TT.nap_kho(tm))
    so_do = "".join(v for r, v in a.items() if r.startswith("%s/%s/" % (X.THU_MUC_CHI_MUC, B.THU_MUC_NHOM)))
    assert "🇻🇳 [[PMID 101]]" in so_do and "🇻🇳 [[PMID 102]]" not in so_do
    assert "## Tóm tắt chứng cứ tiếng Việt" in a["%s/PMID 101.md" % X.THU_MUC_BANG_CHUNG]
    assert "## Tóm tắt chứng cứ tiếng Việt" not in a["%s/PMID 102.md" % X.THU_MUC_BANG_CHUNG]


def test_khong_nap_duoc_module_ban_do_thi_khong_co_gi_nua_voi(monkeypatch):
    monkeypatch.setattr(X, "BD", None)
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY)
    assert X.DUONG_BAN_DO_TRANG not in a and X.DUONG_BAN_DO_CHU_DE not in a
    assert "Bản đồ tổng quan]" not in a[X.TEN_TRANG_DAU]   # «X]» bắt cả [[X]] lẫn [X](…)
    assert not any("## Chủ đề liên quan" in v or "## Thường được trích cùng" in v or "nhom_chu_de" in v for v in a.values())


def test_canvas_de_tai_vao_thu_muc_nghien_cuu_khi_lop_do_duoc(monkeypatch):
    if X.NC is None:
        pytest.skip("lớp nghiên cứu không nạp được")
    d = X.NC.DeTai(ma="DT-THU", do_duoc=True, khau_dang_mo="G3", tham_khao=[{"pmid": "101", "doi": ""}, {"pmid": "999", "doi": ""}])
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), HOM_NAY, de_tai=[d])
    assert X.DUONG_BAN_DO_DE_TAI in a and X.DUONG_BAN_DO_DE_TAI.startswith(X.NC.TIEN_TO)
    c = _hop_le_canvas(a[X.DUONG_BAN_DO_DE_TAI])
    van = "\n".join(n["text"] for n in c["nodes"])
    assert "[[DT-THU]]" in van and "[[PMID 101]]" in van and "PMID 999" not in van, "TLTK không có hồ sơ thì không vẽ, không bịa"
    assert "TLTK: 2 · có hồ sơ trong kho: 1" in van
    assert "| [[DT-THU]] | G3 | 2 | 1 | 2 | — |" in a[X.DUONG_BAN_DO_TRANG]


def test_da_cu_bao_cu_khi_chua_co_trang_ban_do(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards").mkdir(parents=True)
    mf = {"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tao_luc": "2026-12-02T10:00:00", "nguon": {}, "so_rut_sha": "",
          "tep": {rel: X.sha16(van) for rel, van in X.khung_nhin_bases().items()}}
    if X.DBN is not None:
        mf["tep"][X.DUONG_DONG_BO] = "0" * 16          # trang «Đồng bộ ba nơi» có sẵn: phép thử này chỉ xét trang bản đồ
    if X.TD is not None:
        mf["tep"][X.DUONG_THAY_DOI] = "0" * 16         # trang «Thay đổi gần đây» có sẵn (03/12/2026): cùng lý do
    if X.VC is not None:                               # trang «Việc đang chờ» có sẵn, khớp bản chụp (03/12/2026): cùng lý do
        mf["tep"][X.DUONG_VIEC_CHO] = "0" * 16
        mf["viec_cho"] = {"van_tay": X.van_tay_viec_cho(goc)}
    if X.DCC is not None:                              # trang «Dòng chảy chứng cứ» có sẵn, khớp sổ cái/gói triển khai (05/12/2026)
        mf["tep"][X.DUONG_DONG_CHAY] = "0" * 16
        mf["dong_chay"] = {"van_tay": X.van_tay_dong_chay(goc)}
    if X.KT is not None:                               # trang «Bản đồ vấn đề và khoảng trống» + «Khoảng trống và đề xuất nghiên cứu» (05/12/2026): thiếu trang ⇒ «cũ», cùng lý do
        mf["tep"][X.DUONG_KHOANG_TRONG] = mf["tep"][X.DUONG_DE_XUAT] = "0" * 16
    if X.VD is not None:                               # lớp «Hồ sơ vấn đề lâm sàng» có sẵn, đúng khuôn hiện hành (05/12/2026)
        mf["van_de"] = {"phien_ban": X.VD.PHIEN_BAN}
        mf["ket_noi"] = {"phien_ban": X.KN.PHIEN_BAN}
        mf["the_kham"], mf["ten_goi"] = {"phien_ban": X.TK.PHIEN_BAN}, X.sha16(X.doc_chu_ten_goi())   # thẻ khám nhanh, tên gọi khác (23/12/2026)
        mf["ly_do_kham"] = X.dau_ly_do_kham(X.doc_ly_do_kham())   # tìm theo lý do khám (23/12/2026)
        mf["hinh_anh"] = X.sha16(X.doc_chu_hinh_anh()) if X.doc_chu_hinh_anh() else ""   # bảng nối hình ảnh (25/12/2026)
    if X.KN is not None:                               # trang «Bản đồ kết nối chứng cứ» có sẵn (20/12/2026): cùng lý do
        mf["tep"][X.DUONG_KET_NOI_TRANG] = "0" * 16
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, dt.datetime(2026, 12, 2, 11, 0, 0))
    assert cu is True and "bản đồ tổng quan" in vi_sao
    mf["tep"][X.DUONG_BAN_DO_TRANG] = "0" * 16
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    assert X.da_cu(vault, goc, dt.datetime(2026, 12, 2, 11, 0, 0)) == (False, "")


def test_khung_nhin_bases_co_nhom_theo_nhom_chung_cu():
    bs = _nap("obsidian_bases_ban_do_dut", "obsidian_bases.py")
    van = bs.bang_canh_chu_de("03 Chủ đề")
    assert "Theo nhóm chứng cứ (chung nguồn)" in van and "property: note.nhom_chu_de" in van
    assert 'note.nhom_chu_de:\n    displayName: "Nhóm chứng cứ"' in van
