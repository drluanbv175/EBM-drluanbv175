"""Kiểm `tools/obsidian_ket_noi.py` — bản đồ kết nối chứng cứ của vault Obsidian (20/12/2026).

Bác sĩ: «…xây dựng bản đồ kết nối chứng cứ đã hoàn thiện và thể hiện được tính tư duy logic và khoa học» · «Đưa vào hệ thống».
Mỗi nhóm test bám MỘT cam kết trong docstring của module:
  • canvas đúng từng byte kiểu Obsidian tự ghi (cùng `obsidian_ban_do.json_canvas`), id duy nhất, cạnh trỏ nút có thật, màu hợp lệ;
  • chuỗi lập luận: mỗi mục ITEM là MỘT thẻ, có ĐÚNG một cạnh tới ô quyết định của chính nó; ô trạng thái dùng phân loại của lớp khoảng
    trống; ◻ «Áp dụng ngay» vào thực hành, ◻ khác vào cân nhắc; câu hỏi mở nối sang nghiên cứu và vòng ↺ về câu hỏi;
  • luật đối nghịch: chỉ nghiên cứu gốc tính là đối nghịch/lệch (⚡, cạnh đỏ, B3/B4); văn bản nhiều khuyến cáo đếm riêng (B3b);
  • rút bài: thẻ mục và thẻ vấn đề tô đỏ;
  • đề tài: cạnh vấn đề ↔ đề tài chỉ khi ≥ 2 nguồn chung; lớp nghiên cứu không đo được ⇒ ⚪, không bịa «0 đề tài»;
  • tích hợp vault: `dung_ban_sao` sinh trang + canvas; hồ sơ vấn đề và trang đầu có liên kết; mọi liên kết wiki của lớp trỏ tệp có
    thật; TẤT ĐỊNH và không phụ thuộc ngày chạy (KN-11); mô-đun không nạp được ⇒ không mục nào xuất hiện nửa vời; `da_cu` báo cũ khi
    vault chưa có trang (lượt nền đầu tiên sau khi gộp tự dựng — KN-05).
Dữ liệu giả hoàn toàn, không mạng, không đụng vault thật.

Chạy: ~/.ebm-venv/bin/python -B -m pytest -p no:cacheprovider tools/test_obsidian_ket_noi_20261220.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    spec = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


K = _nap("obsidian_ket_noi_dut", "obsidian_ket_noi.py")
B = _nap("obsidian_ban_do_kn_dut", "obsidian_ban_do.py")
KT = _nap("obsidian_khoang_trong_kn_dut", "obsidian_khoang_trong.py")
VD = _nap("obsidian_van_de_kn_dut", "obsidian_van_de.py")
X = _nap("xuat_obsidian_kn_dut", "xuat_obsidian.py")
TM = "01 Chỉ mục"


# ───────────────────────────── dữ liệu giả ─────────────────────────────
def mu(so, dec="consider", grade="mod", tang="thử nghiệm ngẫu nhiên", khoa=None, tt="khac", rut="da-kiem-con-han", hs=True,
       hieu_so=True):
    khoa = "pmid:%d" % (100 + so) if khoa is None else khoa
    return K.MucKN(so=so, ma="ITEM-%02d" % so, tieu_de="Mục %d" % so, tang=tang, grade=grade, dec=dec, trang_thai=tt,
                   ho_so=("PMID %s" % khoa.split(":")[1]) if (khoa and hs) else "", khoa=khoa, rut=rut, co_hieu_so=hieu_so,
                   neo="Khuyến cáo ITEM-%02d" % so)


def vd(slug, *muc, ck="Tim mạch", **kw):
    return K.VanDeKN(slug=slug, ten="Vấn đề " + slug, cau_hoi="Câu hỏi " + slug, chuyen_khoa=ck, cap_nhat=kw.pop("cap_nhat", "2026-11-01"),
                     pico=(("P", "Người lớn"), ("I", "Thuốc A"), ("C", "Giả dược"), ("O", "Tử vong")), muc=tuple(muc), **kw)


def _hop_le(van: str) -> dict:
    c = json.loads(van)
    assert set(c) == {"nodes", "edges"}
    ids = [n["id"] for n in c["nodes"]]
    assert len(ids) == len(set(ids)), "id nút trùng"
    for n in c["nodes"]:
        assert n["type"] in ("text", "group")
        assert all(isinstance(n[k], int) for k in ("x", "y", "width", "height")) and n["width"] > 0 and n["height"] > 0
        assert n.get("color", "1") in {"1", "2", "3", "4", "5", "6"}
        if n["type"] == "text":
            assert n["text"]
    eids = [e["id"] for e in c["edges"]]
    assert len(eids) == len(set(eids)) and not (set(eids) & set(ids))
    for e in c["edges"]:
        assert e["fromNode"] in ids and e["toNode"] in ids, "cạnh trỏ nút không có"
        assert e.get("color", "1") in {"1", "2", "3", "4", "5", "6"}
    assert van == B.json_canvas(c["nodes"], c["edges"]), "canvas phải đúng định dạng Obsidian tự ghi"
    return c


def _nut(c: dict, chua: str) -> dict:
    ds = [n for n in c["nodes"] if n["type"] == "text" and chua in n["text"]]
    assert len(ds) == 1, (chua, len(ds))
    return ds[0]


def _chong(a: dict, b: dict) -> bool:
    return a["x"] < b["x"] + b["width"] and b["x"] < a["x"] + a["width"] and a["y"] < b["y"] + b["height"] and b["y"] < a["y"] + a["height"]


# ───────────────────────────── canvas ─────────────────────────────
def test_json_canvas_cung_dinh_dang_voi_ban_do_tong_quan():
    nut = [{"id": "a", "type": "text", "text": "«x» [[Y]]\nz", "x": 0, "y": 0, "width": 10, "height": 10, "color": "2"}]
    canh = [{"id": "e", "fromNode": "a", "fromSide": "right", "toNode": "a", "toSide": "left", "label": "1"}]
    assert K.json_canvas(nut, canh) == B.json_canvas(nut, canh)
    assert K.json_canvas([], []) == B.json_canvas([], [])


def test_xep_cot_giu_thu_tu_va_khong_chong():
    y = K.xep_cot([("a", 100, 80), ("b", 110, 80), ("c", 0, 40)], cach=20)
    assert y["c"] < y["a"] < y["b"]
    assert y["b"] >= y["a"] + 80 + 20 and y["a"] >= y["c"] + 40 + 20


# ───────────────────────────── chuỗi lập luận một vấn đề ─────────────────────────────
def _mot_van_de():
    return vd("A", mu(1, "apply", "high", tt="ro"), mu(2, "apply", "na", tang="hướng dẫn/đồng thuận", tt="khac"),
              mu(3, "consider", "na", tang="quan sát", tt="khac"), mu(4, "consider", "low", tt="bat_dinh"),
              mu(5, "notyet", "low", tt="chua_du"), mu(6, "apply", "high", tt="rut", rut="da-rut"),
              nen_lam=("Làm X",), etd=(("balance", "Lợi vượt hại"),), cau_hoi_mo=((1, "Mục 4", "Còn bất định"),),
              ket_luan=("Câu một.", "Câu hai."))


def test_moi_muc_mot_the_va_dung_mot_canh_toi_o_quyet_dinh_cua_no():
    v = _mot_van_de()
    kq = K.dung_lop([v], [], thu_muc=TM)
    c = _hop_le(kq.canvas_lap_luan[v.ten])
    o_dec = {d: _nut(c, "## ④ %s —" % K.DEC_TEN[d]) for d in ("apply", "consider", "notyet")}
    for m in v.muc:
        the = _nut(c, "**%s**" % m.ma)
        ra = [e for e in c["edges"] if e["fromNode"] == the["id"]]
        assert len(ra) == 1, m.ma
        assert ra[0]["toNode"] == o_dec[m.dec]["id"], "mục %s phải nối đúng ô «%s»" % (m.ma, K.DEC_TEN[m.dec])
    the = [n for n in c["nodes"] if n["type"] == "text"]
    for i, a in enumerate(the):
        for b in the[i + 1:]:
            assert not _chong(a, b), "thẻ chồng nhau: %r / %r" % (a["text"][:30], b["text"][:30])


def test_o_trang_thai_dung_phan_loai_cua_lop_khoang_trong_va_dau_ra():
    v = _mot_van_de()
    kq = K.dung_lop([v], [], thu_muc=TM)
    c = _hop_le(kq.canvas_lap_luan[v.ten])
    ids = {n["id"]: n for n in c["nodes"]}
    th, etd, mo = _nut(c, "## ⑥ Thực hành hôm nay"), _nut(c, "## ⑥ Cân nhắc lợi – hại"), _nut(c, "## ⑥ Câu hỏi còn mở")

    def ra_cua(o):
        return {ids[e["toNode"]]["text"].split("\n")[0] for e in c["edges"] if e["fromNode"] == o["id"]}
    o_khac = _nut(c, "## ⑤ ◻")
    assert "Mục: 02, 03" in o_khac["text"]
    assert ra_cua(o_khac) == {th["text"].split("\n")[0], etd["text"].split("\n")[0]}, "◻ Áp dụng ⇒ thực hành; ◻ khác ⇒ cân nhắc"
    assert ra_cua(_nut(c, "## ⑤ ⚖")) == {mo["text"].split("\n")[0]}
    assert ra_cua(_nut(c, "## ⑤ 🔴")) == {mo["text"].split("\n")[0]}
    assert ra_cua(_nut(c, "## ⑤ ✅")) == {th["text"].split("\n")[0]}
    g = _nut(c, "## ⑦ Nghiên cứu")
    b = _nut(c, "## ① Câu hỏi lâm sàng")
    assert any(e["fromNode"] == mo["id"] and e["toNode"] == g["id"] for e in c["edges"]), "câu hỏi mở → nghiên cứu"
    assert any(e["fromNode"] == g["id"] and e["toNode"] == b["id"] and "↺" in e.get("label", "") for e in c["edges"]), "vòng ↺ về câu hỏi"
    assert K.dau_ra(mu(1, "apply", tt="khac")) == "TH" and K.dau_ra(mu(1, "consider", tt="khac")) == "ETD"
    assert K.dau_ra(mu(1, "apply", "low", tt="ap_dung_yeu")) == "TH" and K.dau_ra(mu(1, tt="chua_du")) == "MO"


def test_the_muc_mau_theo_grade_va_rut_bai_to_do():
    v = _mot_van_de()
    c = _hop_le(K.dung_lop([v], [], thu_muc=TM).canvas_lap_luan[v.ten])
    assert _nut(c, "**ITEM-01**")["color"] == "4"
    assert "color" not in _nut(c, "**ITEM-02**"), "không phân hạng ⇒ không màu (không có nghĩa là yếu)"
    assert _nut(c, "**ITEM-06**")["color"] == "1" and "⛔ nguồn đã rút" in _nut(c, "**ITEM-06**")["text"]
    assert "[[Vấn đề A#Khuyến cáo ITEM-01|chi tiết]]" in _nut(c, "**ITEM-01**")["text"]
    tong = _hop_le(K.dung_lop([v], [], thu_muc=TM).canvas_tong)
    assert _nut(tong, "### [[Vấn đề A]]")["color"] == "1", "vấn đề có nguồn đã rút ⇒ thẻ đỏ"
    v2 = vd("B", mu(1), khau_dut=("② Độ chắc chắn",))
    v3 = vd("C", mu(1), khau_cho=("④ Phòng khám",))
    v4 = vd("D", mu(1))
    assert [K.mau_van_de(x) for x in (v2, v3, v4)] == ["2", "3", "4"]


# ───────────────────────────── luật đối nghịch ─────────────────────────────
def _hai_van_de(tang_rct="thử nghiệm ngẫu nhiên"):
    a = vd("A", mu(1, "apply", khoa="pmid:1", tang=tang_rct), mu(2, "apply", khoa="pmid:2", tang="hướng dẫn/đồng thuận"),
           mu(3, "apply", khoa="pmid:3"))
    b = vd("B", mu(1, "notyet", khoa="pmid:1", tang=tang_rct), mu(2, "notyet", khoa="pmid:2", tang="hướng dẫn/đồng thuận"),
           mu(3, "consider", khoa="pmid:3"), ck="Thận")
    return a, b


def test_doi_nghich_chi_tinh_nghien_cuu_goc_van_ban_dem_rieng():
    a, b = _hai_van_de()
    pt = K.phan_tich([a, b])
    assert pt.cap[("A", "B")] == 3
    assert pt.doi_nghich == Counter({("A", "B"): 1}), "chỉ PMID 1 (RCT) là đối nghịch"
    assert pt.doi_nghich_vb == Counter({("A", "B"): 1}), "hướng dẫn: khác khuyến cáo, đếm riêng"
    assert pt.lech == {"pmid:1", "pmid:3"}, "lệch = nghiên cứu gốc khác quyết định (kể cả Áp dụng ↔ Cân nhắc); KHÔNG gồm hướng dẫn"
    kq = K.dung_lop([a, b], [], thu_muc=TM)
    ca = _hop_le(kq.canvas_lap_luan[a.ten])
    assert "⚡" in _nut(ca, "**ITEM-01**")["text"] and "⚡" not in _nut(ca, "**ITEM-02**")["text"]
    tong = _hop_le(kq.canvas_tong)
    canh = [e for e in tong["edges"] if "đối nghịch" in e.get("label", "")]
    assert len(canh) == 1 and canh[0]["color"] == "1" and canh[0]["label"] == "⚡ 1 đối nghịch · 3 chung"
    kiem = "\n".join(kq.than_kiem)
    assert re.search(r"\| B3 \| [^|]+\| 1 cặp \|", kiem) and re.search(r"\| B3b \| [^|]+\| 1 cặp \|", kiem)
    assert "| 2 nguồn (thêm 1 văn bản nhiều khuyến cáo, không tính) |" in kiem


def test_hai_huong_dan_khac_quyet_dinh_khong_ra_canh_do():
    a, b = _hai_van_de(tang_rct="nhãn thuốc/cơ quan quản lý")
    a = vd("A", *a.muc, mu(9, "apply", khoa="pmid:9", tang="khác"))
    b = vd("B", *b.muc, mu(9, "notyet", khoa="pmid:9", tang="khác"), ck="Thận")
    pt = K.phan_tich([a, b])
    assert not pt.doi_nghich, "chỉ nghiên cứu gốc mới tính đối nghịch — thiết kế «khác» cũng không"
    assert pt.doi_nghich_vb[("A", "B")] == 2 and "pmid:9" not in pt.lech
    tong = _hop_le(K.dung_lop([a, b], [], thu_muc=TM).canvas_tong)
    assert not [e for e in tong["edges"] if e.get("color") == "1"]


def test_canh_ban_do_tong_theo_nguong_chuyen_khoa():
    def chung(slug, n, ck):
        return vd(slug, *[mu(i, khoa="pmid:%d" % i) for i in range(1, n + 1)], ck=ck)
    # cùng chuyên khoa: 4 nguồn chung < 5 ⇒ không cạnh; khác chuyên khoa: 3 nguồn ⇒ cạnh tím; cùng chuyên khoa 5 ⇒ cạnh xám
    t1 = _hop_le(K.dung_lop([chung("A", 4, "Tim"), chung("B", 4, "Tim")], [], thu_muc=TM).canvas_tong)
    assert not [e for e in t1["edges"] if "chung" in e.get("label", "") and "nguồn chung với" not in e["label"]]
    t2 = _hop_le(K.dung_lop([chung("A", 3, "Tim"), chung("B", 3, "Thận")], [], thu_muc=TM).canvas_tong)
    cn = [e for e in t2["edges"] if e.get("label") == "3 chung"]
    assert len(cn) == 1 and cn[0]["color"] == "6"
    t3 = _hop_le(K.dung_lop([chung("A", 5, "Tim"), chung("B", 5, "Tim")], [], thu_muc=TM).canvas_tong)
    assert [e for e in t3["edges"] if e.get("label") == "5 chung" and "color" not in e]


# ───────────────────────────── đề tài ─────────────────────────────
def test_de_tai_noi_khi_du_hai_nguon_chung_va_khong_do_duoc_thi_noi_ra():
    a, b = _hai_van_de()
    d = K.DeTaiKN(ten="DT1", tieu_de="Đề tài một", khau="G2", chung=(("A", 2), ("B", 1)))
    kq = K.dung_lop([a, b], [d], thu_muc=TM)
    tong = _hop_le(kq.canvas_tong)
    o_dt = _nut(tong, "## 🔬 DT1")
    vao = [e for e in tong["edges"] if e["toNode"] == o_dt["id"]]
    assert len(vao) == 1 and vao[0]["label"] == "2 nguồn chung với đề tài", "B chỉ 1 nguồn chung ⇒ không cạnh"
    assert "🔬 Đề tài [[DT1]] (cổng G2) — 1 nguồn chung" in _nut(_hop_le(kq.canvas_lap_luan[b.ten]), "## ⑦")["text"]
    kq0 = K.dung_lop([a, b], None, thu_muc=TM)
    assert "⚪ Lớp nghiên cứu không đo được" in kq0.canvas_tong
    assert "⚪ Lớp nghiên cứu không đo được" in _nut(_hop_le(kq0.canvas_lap_luan[a.ten]), "## ⑦")["text"]
    assert "đề tài chưa đo được" in "\n".join(kq0.than_trang) and "0 đề tài" not in "\n".join(kq0.than_trang)


# ───────────────────────────── trang kiểm tra ─────────────────────────────
def test_phep_kiem_b_dem_dung_luat():
    v = vd("A", mu(1, "apply", "low"), mu(2, "apply", "vlow", tang="hướng dẫn/đồng thuận"), mu(3, "notyet", "high"),
           mu(4, "apply", "na"), mu(5, "notyet", "", tang="quan sát"), mu(6, "apply", "na", tang="hướng dẫn/đồng thuận"),
           mu(7, "apply", "high", hieu_so=False), mu(8, "consider", khoa="", hs=False), mu(9, "consider", "na", tang="quan sát"),
           khau_dut=("② Độ chắc chắn",))
    L, so = K.than_kiem([v], K.phan_tich([v]), thu_muc=TM)
    assert so["b1"] == 2, "Áp dụng trên Thấp/Rất thấp (mọi tầng)"
    assert so["b2"] == 1
    assert so["b5"] == 2, "chỉ nghiên cứu gốc, quyết định Áp dụng/Chưa đủ, GRADE trống hoặc na"
    assert so["b6"] == 1 and so["b7"] == 1 and so["b8"] == 1
    van = "\n".join(L)
    assert "> [!note]- B1 · Áp dụng trên chứng cứ thấp (2)" in van
    assert "**B7 theo tầng thiết kế:** RCT 1" in van


# ───────────────────────────── trang giải thích ─────────────────────────────
def test_trang_giai_thich_co_du_phan_va_mermaid_an_toan():
    a, b = _hai_van_de()
    kq = K.dung_lop([a, b], [], thu_muc=TM)
    van = "\n".join(kq.than_trang)
    for p in ("## 1. Logic của bản đồ", "## 2. Cách đọc màu và ký hiệu", "## 3. Toàn kho theo chuyên khoa",
              "## 4. Từng vấn đề → sơ đồ lập luận", "## 5. Nguồn cầu nối", "## 6. Giới hạn"):
        assert p in van, p
    mm = van.split("```mermaid\n", 1)[1].split("```", 1)[0]
    for d in mm.splitlines():
        m = re.match(r'\s+\w+\["(.*)"\]$', d)
        if m:
            assert not re.search(r'["\[\]{}()|#%;]', m.group(1).replace("<br/>", "")), d
    assert "[[%s/Sơ đồ lập luận/Vấn đề A · sơ đồ.canvas\\|🗺]]" % TM in van, "liên kết trong ô bảng phải thoát «|»"
    assert kq.so_lieu["du_lieu_den"] == "2026-11-01"


def test_nhan_trang_thai_mac_dinh_khop_lop_khoang_trong_va_tang_khop_ho_so_van_de():
    kt = {**{k: (x[0], x[1]) for k, x in KT.LOAI.items()}, **KT.KHAC}
    assert K.NHAN_TRANG_THAI == kt
    assert {k for k, _, _ in K.TRANG_THAI} == set(kt)
    mau = ["Guideline ESC 2025", "Consensus", "Meta-analysis", "Systematic review", "RCT", "Thử nghiệm ngẫu nhiên", "Cohort",
           "Case-control", "FDA label", "Cơ quan quản lý", "Mô tả", ""]
    assert {VD._loai_thiet_ke(x) for x in mau} <= set(K.TANG_TEN)


# ───────────────────────────── tích hợp vault ─────────────────────────────
def _chu_de(slug, items, q=None, updated="2026-11-01"):
    return X.ChuDe(slug=slug, tep="WebDashboard_%s.html" % slug, sha="s" + slug,
                   data={"meta": {"question": q or ("Câu hỏi " + slug), "updated": updated,
                                  "pico": {"P": "Người lớn", "I": "Thuốc A", "C": "Giả dược", "O": "Tử vong"}},
                         "summary": {"conclusion": "Câu một. Câu hai.", "doNow": ["Làm X"]}, "items": items})


def _m(i, pmid, dec="consider", grade="mod", design="RCT"):
    return {"id": "ITEM-%02d" % i, "title": "Mục %s" % pmid, "pmid": pmid, "decision": dec, "gradeLevel": grade, "source": "S",
            "design": design, "population": "NL"}


def _kho():
    return [_chu_de("Tim_20261101", [_m(1, "101", "apply"), _m(2, "102"), _m(3, "104", "notyet", "low"),
                                     _m(4, "201", "apply", "na", "Guideline ESC 2025")], updated="2026-11-05"),
            _chu_de("Than_20261101", [_m(1, "101", "notyet"), _m(2, "102"), _m(3, "105"), _m(4, "201", "notyet", "na", "Guideline ESC 2025")]),
            _chu_de("Phoi_20261101", [_m(1, "106"), _m(2, "107")])]


RE_LK = re.compile(r"\[\[([^\[\]|#\n\\]+)(?:#[^\[\]|\n\\]+)?(?:\\?\|[^\[\]\n]*)?\]\]")


def test_dung_ban_sao_sinh_lop_tat_dinh_lien_ket_dung():
    ds = _kho()
    a = X.dung_ban_sao(ds, [], X.NguonRut(), dt.date(2026, 12, 20))
    assert a == X.dung_ban_sao(list(reversed(ds)), [], X.NguonRut(), dt.date(2026, 12, 20)), "đổi thứ tự dashboard không được đổi tệp nào"

    def cua_lop(ra):
        return {k: v for k, v in ra.items() if k.startswith(TM + "/" + K.TEN_TRANG) or k.startswith(TM + "/" + K.TEN_KIEM)
                or k.startswith("%s/%s/" % (TM, K.THU_MUC_LAP_LUAN))}
    lop = cua_lop(a)
    # «Độ tươi» của lớp cũ tính tuổi theo ngày chạy (đúng thiết kế); tệp CỦA LỚP NÀY thì không được phụ thuộc ngày chạy (KN-11)
    assert lop == cua_lop(X.dung_ban_sao(ds, [], X.NguonRut(), dt.date(2027, 3, 1)))
    so_vd = len([k for k in a if k.startswith(VD.THU_MUC + "/")])
    assert so_vd == 3 and len([k for k in lop if "/%s/" % K.THU_MUC_LAP_LUAN in k]) == so_vd, "mỗi vấn đề một sơ đồ lập luận"
    assert X.DUONG_KET_NOI_TRANG in lop and "%s/%s.md" % (TM, K.TEN_KIEM) in lop and K.duong_tong(TM) in lop
    # OneDrive và ổ macOS không phân biệt hoa/thường, gộp NFC/NFD: hai đường trùng khoá ⇒ «A File Can't Be Synced»
    # (bác sĩ báo 20/12/2026 trên bản dựng tay). Mọi tệp vault sinh ra phải khác nhau theo khoá đó.
    khoa = Counter(unicodedata.normalize("NFC", k).casefold() for k in a)
    assert not [k for k, n in khoa.items() if n > 1], "đường dẫn trùng khi bỏ hoa/thường + chuẩn hoá Unicode"
    for k, v in lop.items():
        if k.endswith(".canvas"):
            _hop_le(v)
    trang = a[X.DUONG_KET_NOI_TRANG]
    assert trang.startswith("---\n") and 'loai: "chi-muc-ket-noi"' in trang and "so_doi_nghich: 1" in trang
    assert "dữ liệu đến 05/11/2026" in trang, "ngày neo vào dữ liệu mới nhất, đã qua cửa ra chung (dd/mm/yyyy)"
    # mọi liên kết wiki của lớp trỏ tệp có thật (theo tên ghi chú, hoặc đường dẫn đầy đủ có đuôi)
    ten = {Path(p).stem for p in a if p.endswith(".md")} | set(a) | {p[:-3] for p in a if p.endswith(".md")}
    for k, v in lop.items():
        chu = "\n".join(n.get("text", "") for n in json.loads(v)["nodes"]) if k.endswith(".canvas") else v
        for dich in RE_LK.findall(chu):
            assert dich in ten, "%s: liên kết hỏng [[%s]]" % (k, dich)
    # hồ sơ vấn đề → sơ đồ lập luận; trang đầu → trang giải thích
    ho_so = a["%s/Câu hỏi Tim_20261101.md" % VD.THU_MUC]
    assert "[🗺 Sơ đồ lập luận](../01%20Chỉ%20mục/Sơ%20đồ%20lập%20luận/Câu%20hỏi%20Tim_20261101%20·%20sơ%20đồ.canvas)" in ho_so
    assert K.duong_lap_luan(TM, "Câu hỏi Tim_20261101") in a
    assert X.lien_trang_dau(K.TEN_TRANG, X.DUONG_KET_NOI_TRANG) in a[X.TEN_TRANG_DAU]
    # thẻ canvas qua cửa ra chữ chung: liên kết chủ đề có tên đọc được
    tong = json.loads(a[K.duong_tong(TM)])
    assert any("[[Tim_20261101|" in n.get("text", "") for n in tong["nodes"])
    # trang của lớp được trỏ bằng ĐƯỜNG DẪN — ghi chú riêng trùng tên trong «Ghi chú của tôi» không làm liên kết mơ hồ
    assert "[[%s/%s|" % (TM, K.TEN_TRANG) in a[K.duong_tong(TM)] and "[[%s/%s|" % (TM, K.TEN_KIEM) in trang
    assert not re.search(r"\[\[(%s|%s)[|\]]" % (re.escape(K.TEN_TRANG), re.escape(K.TEN_KIEM)), "".join(lop.values()))
    kiem = a["%s/%s.md" % (TM, K.TEN_KIEM)]
    assert re.search(r"\| B3 \| [^|]+\| 1 cặp \|", kiem) and re.search(r"\| B3b \| [^|]+\| 1 cặp \|", kiem)


def test_mo_dun_khong_nap_duoc_thi_khong_muc_nao_nua_voi(monkeypatch):
    monkeypatch.setattr(X, "KN", None)
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), dt.date(2026, 12, 20))
    assert not [k for k in a if K.TEN_TRANG in k or K.TEN_KIEM in k or K.THU_MUC_LAP_LUAN in k]
    assert "Sơ đồ lập luận" not in "".join(v for k, v in a.items() if k.startswith(VD.THU_MUC + "/"))
    assert K.TEN_TRANG not in a[X.TEN_TRANG_DAU]
    assert len([k for k in a if k.startswith(VD.THU_MUC + "/")]) == 3, "lớp hồ sơ vấn đề vẫn chạy"


def test_khong_co_lop_khoang_trong_thi_lop_tat(monkeypatch):
    monkeypatch.setattr(X, "KT", None)
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), dt.date(2026, 12, 20))
    assert not [k for k in a if K.THU_MUC_LAP_LUAN in k or K.TEN_TRANG in k]


def test_da_cu_bao_cu_khi_chua_co_trang_ket_noi(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    goc = tmp_path / "goc"
    (goc / "EBM-Dashboards").mkdir(parents=True)
    mf = {"phien_ban_khuon": X.PHIEN_BAN_KHUON, "tao_luc": "2026-12-20T10:00:00", "nguon": {}, "so_rut_sha": "", "tep": {}}
    src = Path(X.__file__).read_text(encoding="utf-8")
    chot = 'if KN is not None and VD is not None and KT is not None and DUONG_KET_NOI_TRANG not in tep_mf:'
    assert chot in src, "da_cu phải có chốt trang bản đồ kết nối"
    # chạy thật: manifest thiếu trang ⇒ cũ với lý do của lớp này (đặt các trang lớp trước là có sẵn)
    mf["tep"] = {rel: X.sha16(van) for rel, van in X.khung_nhin_bases().items()}
    for ten in ("DUONG_DONG_BO", "DUONG_THAY_DOI", "DUONG_VIEC_CHO", "DUONG_DONG_CHAY", "DUONG_KHOANG_TRONG", "DUONG_DE_XUAT",
                "DUONG_BAN_DO_TRANG"):
        if hasattr(X, ten):
            mf["tep"][getattr(X, ten)] = "0" * 16
    if X.VC is not None:
        mf["viec_cho"] = {"van_tay": X.van_tay_viec_cho(goc)}
    if X.DCC is not None:
        mf["dong_chay"] = {"van_tay": X.van_tay_dong_chay(goc)}
    mf["van_de"] = {"phien_ban": X.VD.PHIEN_BAN}
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    cu, vi_sao = X.da_cu(vault, goc, dt.datetime(2026, 12, 20, 11, 0, 0))
    assert cu is True and "bản đồ kết nối chứng cứ" in vi_sao
    mf["tep"][X.DUONG_KET_NOI_TRANG] = "0" * 16
    (vault / X.TEN_MANIFEST).write_text(json.dumps(mf), encoding="utf-8")
    assert X.da_cu(vault, goc, dt.datetime(2026, 12, 20, 11, 0, 0)) == (False, "")


def test_tich_hop_trang_thai_tri_thuc_lay_tu_lop_khoang_trong():
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), dt.date(2026, 12, 20))
    c = _hop_le(a[K.duong_lap_luan(TM, "Câu hỏi Tim_20261101")])
    o = _nut(c, "## ⑤ ⛔")
    assert "Chưa đủ để đổi thực hành — 1" in o["text"] and "Mục: 03" in o["text"], "«Chưa đủ» + GRADE Thấp ⇒ ⛔ của lớp khoảng trống"
    assert "Mục: 02, 04" in _nut(c, "## ⑤ ◻")["text"], "«Cân nhắc» GRADE TB và hướng dẫn «Áp dụng» không phân hạng ⇒ ◻"
    assert "**ITEM-04** · HD · GRADE **Không phân hạng**" in _nut(c, "**ITEM-04**")["text"], "tầng theo luật hồ sơ vấn đề"


def test_tich_hop_de_tai_dem_nguon_chung_qua_khoa_hub():
    if X.NC is None:
        import pytest
        pytest.skip("lớp nghiên cứu không nạp được")
    d = X.NC.DeTai(ma="DT-THU", do_duoc=True, khau_dang_mo="G3",
                   tham_khao=[{"pmid": "101", "doi": ""}, {"pmid": "102", "doi": ""}, {"pmid": "999", "doi": ""}])
    a = X.dung_ban_sao(_kho(), [], X.NguonRut(), dt.date(2026, 12, 20), de_tai=[d])
    tong = _hop_le(a[K.duong_tong(TM)])
    o_dt = _nut(tong, "## 🔬 DT-THU")
    vao = sorted(e["label"] for e in tong["edges"] if e["toNode"] == o_dt["id"])
    assert vao == ["2 nguồn chung với đề tài", "2 nguồn chung với đề tài"], "Tim và Thận cùng trích PMID 101 + 102; Phổi không"
    assert "Cổng đang mở: **G3**" in o_dt["text"]


def test_the_canvas_qua_cua_ra_chu_chung():
    """Thẻ canvas đi qua CÙNG cửa ra chữ với ghi chú .md (chuẩn trình bày toàn hệ): chữ hoa nhấn mạnh ⇒ chữ thường in đậm."""
    ds = _kho()
    ds[2] = _chu_de("Phoi_20261101", [dict(_m(1, "106"), title="Thuốc X KHÔNG giảm tử vong"), _m(2, "107")])
    a = X.dung_ban_sao(ds, [], X.NguonRut(), dt.date(2026, 12, 20))
    c = _hop_le(a[K.duong_lap_luan(TM, "Câu hỏi Phoi_20261101")])
    t = _nut(c, "**ITEM-01**")["text"]
    assert "KHÔNG" not in t and "**không**" in t, t


def test_ten_so_do_khac_ten_van_de_va_trong_tran_byte():
    """Sơ đồ lập luận mang đuôi riêng — không trùng tên bất kỳ ghi chú/canvas khác (OneDrive kẹt hàng chờ vì trùng tên bản dựng tay
    cũ, 20/12/2026) — và tên tệp không vượt 255 byte kể cả khi tên vấn đề dài toàn ký tự tiếng Việt 3 byte."""
    assert K.duong_lap_luan("01 Chỉ mục", "Tiên lượng suy tim") == "01 Chỉ mục/%s/Tiên lượng suy tim · sơ đồ.canvas" % K.THU_MUC_LAP_LUAN
    assert K.ten_so_do("Tiên lượng suy tim") != "Tiên lượng suy tim"
    # Không gian tên đã bỏ (OneDrive kẹt `FoundSameNamesUnderFolder` ở đó, 20/12/2026) — không được dùng lại.
    assert K.THU_MUC_LAP_LUAN not in ("Lập luận theo vấn đề", "Lập luận") and K.DUOI_SO_DO.strip() not in ("", "— lập luận")
    assert not set("()[]|#") & set(K.DUOI_SO_DO + K.THU_MUC_LAP_LUAN), "ngoặc/ký tự đặc biệt gãy liên kết Markdown và nhãn Mermaid"
    dai = "Ước lượng " + "ửễ" * 60
    ten = K.duong_lap_luan("01 Chỉ mục", dai).rsplit("/", 1)[1]
    assert len(ten.encode("utf-8")) <= K.TRAN_BYTE_TEN and ten.endswith(K.DUOI_SO_DO + ".canvas"), ten
    assert K.ten_so_do("Kết thúc bằng chấm. ") == "Kết thúc bằng chấm" + K.DUOI_SO_DO
