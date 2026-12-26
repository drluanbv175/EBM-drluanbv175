#!/usr/bin/env python3
"""Trang chuyên khoa: vấn đề liên quan bấm tới được, câu hỏi chưa chắc nêu đủ chữ kèm đề xuất (26/12/2026).

Bác sĩ, nguyên văn (kèm ảnh hai dòng «Liên chuyên khoa: … (6 bản ghi chung)» và «Câu hỏi chưa có lời giải chắc chắn: 2 …, 4 …»): «Tạo Hyperlink tạo
kết nối vấn đề một cách liên tục;Phải rõ ràng là câu hỏi gì và phải đề xuất hay giải quyết triệt để không để nửa vời như vậy»."""
from __future__ import annotations

import dataclasses
import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _nap(ten: str, tep: str):
    s = importlib.util.spec_from_file_location(ten, REPO / "tools" / tep)
    m = importlib.util.module_from_spec(s)
    sys.modules[ten] = m
    s.loader.exec_module(m)
    return m


G = _nap("_goc_ck_1226", "test_obsidian_chuyen_khoa_20261205.py")
CK, KT, X = G.CK, G.KT, G.X
RE_LIEN = re.compile(r"\[\[([^\]|#\\]*)(?:#\^?([^\]|\\]+))?(?:\\?\|([^\]]*))?\]\]")


def _chu_de():
    """Như dữ liệu của test gốc, thêm mã khuyến cáo và tên hồ sơ nguồn (dữ liệu thật luôn có)."""
    return [dataclasses.replace(cd, muc=tuple(dataclasses.replace(
        m, ma="ITEM-%02d" % m.idx, ten_nguon="PMID %s" % m.khoa[1] if m.khoa[1] != "333" else "", chi_tiet={"action": "Việc nên làm cho %s." % m.khoa[1]})
        for m in cd.muc)) for cd in G.CHU_DE]


def _trang(chu_de=None, ung_vien=None, cay=None):
    cds = chu_de or _chu_de()
    kts = KT.gom_khoang_trong(cds, {}, ung_vien)
    tr = CK.cac_trang(cay or G._cay(), G._phieu(), cds, kts, G.K2S, KT)
    return {Path(k).stem: "\n".join(v[2]) for k, v in tr.items()}, kts


def _khoi(t: str, dau: str) -> str:
    """Phần thân của một vấn đề: từ tiêu đề «### … dau» tới tiêu đề kế tiếp."""
    return re.split(r"\n#{2,3} ", t.split(dau + "\n", 1)[1], maxsplit=1)[0]


def test_lien_chuyen_khoa_bam_duoc_va_noi_ro_cai_gi_noi():
    tr, _ = _trang()
    b = _khoi(tr["Chuyên khoa · Tim mạch"], "### 5.2 Suy tim")
    assert "[[Chuyên khoa · Thận|Thận]]: [[Chuyên khoa · Thận#^vd-1|CKD]]" in b, "tên chuyên khoa và tên vấn đề đều bấm được"
    assert "Cùng câu hỏi chưa chắc: [[SuyTim_20261201#^item-02|" in b, "nêu câu hỏi hai vấn đề cùng vướng"
    assert "2 bài dùng chung: [[PMID 222]]; [PMID 333](https://pubmed.ncbi.nlm.nih.gov/333/)" in b, "không có hồ sơ trong vault thì trỏ PubMed"
    assert "bản ghi chung" not in b


def test_moi_cau_hoi_hien_mot_lan_doc_tu_tren_xuong_la_lap_luan():
    tr, kts = _trang()
    b = _khoi(tr["Chuyên khoa · Tim mạch"], "### 5.2 Suy tim")
    p = b.split("**Những điều chưa chắc, và nên làm gì lúc này (2 câu hỏi)**", 1)[1]
    the = re.findall(r"(?m)^\d+\. \*\*(.+\?)\*\* \^vd-2-cau-(\d)\n((?:    - .*\n)+)", p)
    assert [n for _c, n, _t in the] == ["1", "2"]
    for cau, _n, than in the:
        vt = [than.index("**%s:**" % x) for x in ("Đã biết", "Vì sao chưa chắc", "Xử trí lúc này", "Căn cứ")]
        assert vt == sorted(vt) and re.search(r"\*\*Xử trí lúc này:\*\* .*Việc nên làm cho (222|555)\.", than)
    assert p.split("**Chứng cứ này còn mới không")[0].count("^vd-2-cau-") == 2, "mỗi câu hỏi hiện đúng một lần"
    ten = KT.DG.NHOM
    assert "*%s (1).* %s" % ten["chua_doi"] in p and "*%s (1).* %s" % ten["can_nhac"] in p, "mỗi nhóm nói luôn phải hiểu và làm thế nào"
    assert "kết quả thật có thể khác nhiều" not in b, "câu khuôn không lặp ở từng câu hỏi"
    assert "Hồ sơ cần bổ sung" not in b and "Quyết định sẽ đổi khi" not in b
    for g in kts:
        assert KT.dien_giai(g.chinh).cau_hoi in "\n".join(tr.values())


def _g(slug, i, pmid, dec="consider", **k):
    m = dataclasses.replace(G.M(slug, i, pmid, dec, "low"), ma="ITEM-%02d" % i, **{"chi_tiet": {"action": "Làm %s." % pmid}, **k})
    return KT.gom_khoang_trong([G.CD(slug, [m])], {}, None)[0]


MH = {"ma_cua": {"S_20261201": frozenset({"ITEM-40"})}, "cd": {}}


def test_cau_cua_chinh_van_de_truoc_chu_de_lien_quan_gap_lai():
    ds = [(_g("L_20261201", 1, "71"), {}), (_g("S_20261201", 2, "72"), {})]
    x = {"lien": {"S_20261201": ("gắn", 3), "L_20261201": ("chung", 9)}}
    t = "\n".join(CK.dong_cau_hoi(ds, x, MH, KT, "vd-1"))
    truoc, sau = t.split("> [!note]- Câu hỏi của chủ đề liên quan (1): [[L_20261201]]")
    assert "(1 câu hỏi)" in truoc and "Làm 72." in truoc and "Làm 71." not in truoc
    assert "[[L_20261201#^item-01|" in sau and "Làm 71." in sau and all(d.startswith(">") for d in sau.strip().split("\n"))
    khong_gan = "\n".join(CK.dong_cau_hoi(ds, {"lien": {}}, MH, KT, "vd-1"))
    assert "(1 câu hỏi)" in khong_gan and "chủ đề liên quan (1)" in khong_gan, "chưa có bản tổng hợp chính thì lấy bản góp nhiều câu nhất"


def test_ma_muc_thanh_so_muc_bam_duoc_va_het_chu_noi_bo():
    g = _g("S_20261201", 2, "72", chi_tiet={"action": "Đổi thuốc (ITEM-40, ITEM-99); chuyển sớm (bước vận hành của dashboard)."})
    t = "\n".join(CK.dong_cau_hoi([(g, {})], {"lien": {}}, MH, KT, ""))
    assert "[[S_20261201#^item-40|mục 40]], ITEM-99" in t and "dashboard" not in t and "do hệ gợi ý, không phải chữ của nguồn" in t
    assert "^" not in t.split("\n")[4].split("**")[-1], "không có neo của vấn đề thì không đặt mã khối"


def test_cau_hoi_dung_mot_minh_van_hieu():
    q = KT.DG.cau_hoi
    p = {"P": "Người lupus", "I": "Duy trì prednison", "C": "Ngưng", "O": "Đợt cấp"}
    assert q(p, "t") == "Với người lupus: duy trì prednison so với ngưng thì đợt cấp khác nhau thế nào?"
    assert q({**p, "O": "Giảm đợt cấp"}, "t").endswith("so với ngưng có giúp giảm đợt cấp không?")
    assert q({**p, "C": "(ca bệnh — không có nhóm so sánh)"}, "t") == "Với người lupus: duy trì prednison ảnh hưởng thế nào tới đợt cấp?"
    assert "so với giả dược hoặc không có nhóm chứng" in q({**p, "C": "Giả dược hoặc không có nhóm chứng"}, "t"), "có nhóm so sánh thật thì phải giữ"
    assert q({**p, "P": ""}, "t").startswith("Duy trì prednison so với")
    assert q(p, "t", "PROGRESS").endswith("báo trước điều gì về đợt cấp?") and "nguy cơ đợt cấp" in q(p, "t", "PECO")


def test_tra_loi_bo_cau_soan_ho_so_giu_moi_canh_bao():
    bo, giu = CK.RE_CAU_HO_SO.search, ("Bản 14/11/2026 (lô 9): nhãn FDA ticagrelor cảnh báo ngưng thở khi ngủ.", "Bản 05/11/2026: chưa đổi kết luận về ALA.")
    assert bo("Bản 22/12/2026 thêm ITEM-25…ITEM-30, đều ở mức «cân nhắc» hoặc «chưa đủ»; quyết định của các mục cũ giữ nguyên.") and bo("Cần bác sĩ kiểm chứng.")
    assert not any(bo(x) for x in giu)


def test_moi_neo_duoc_tro_toi_deu_co_that():
    tr, _ = _trang()
    dich = 0
    for ten, t in tr.items():
        for trang, neo, _al in RE_LIEN.findall(t):
            if neo.startswith("vd-") and (trang or ten) in tr:
                dich += 1
                assert re.search(r"(?m) \^%s$" % re.escape(neo), tr[trang or ten]), (ten, trang, neo)
    assert dich > 15
    for t in tr.values():
        ma = re.findall(r"(?m) \^(vd-[\w-]+)$", t)
        assert len(ma) == len(set(ma)), "mã khối không được trùng trong một trang"


def test_di_tiep_truoc_sau_va_ve_bang():
    t = _trang()[0]["Chuyên khoa · Tim mạch"]
    dau, cuoi = _khoi(t, "### 5.1 Rung nhĩ"), _khoi(t, "### 5.2 Suy tim")
    assert "**Vấn đề sau:** [[#^vd-2|Suy tim]] · [[#1. Các vấn đề|Về bảng các vấn đề]]" in dau and "Vấn đề trước" not in dau
    assert "**Vấn đề trước:** [[#^vd-1|Rung nhĩ]]" in cuoi and "Vấn đề sau" not in cuoi


def test_trang_tong_moi_van_de_bam_duoc():
    t = _trang()[0][CK.TEN_TRANG]
    giao = t.split("## 4. Giao thoa liên chuyên khoa")[1].split("## 5.")[0]
    assert "| [[Chuyên khoa · Tim mạch#^vd-2\\|Suy tim]] ([[Chuyên khoa · Tim mạch\\|Tim mạch]]) | [[Chuyên khoa · Thận#^vd-1\\|CKD]]" in giao
    assert "[[Chuyên khoa · %s#^vd-2\\|Một bài lẻ]]" % CK.CHUA_XEP in t.split("## 3. Vấn đề chưa có tổng hợp chứng cứ")[1].split("## 4.")[0]


def _uv(pmid):
    return {"pmid": pmid, "tieu_de": "New trial [x]", "loai": "RCT", "nam": 2026, "rut": "✓ không phát hiện rút bài"}


def _ket(**k):
    return {"ket": {"PMID:222": {"do_duoc": True, "do_luc": "2026-12-26", "ung_vien": [], **k}}}


def _g222(uv):
    return next(g for g in KT.gom_khoang_trong(_chu_de(), {}, uv) if g.chinh.khoa[1] == "222")


def test_bai_moi_phai_doc_khong_noi_qua_dieu_da_do():
    f = KT.bai_moi_phai_doc
    tt, c = f(_g222(_ket(ung_vien=[_uv("901")])))
    assert tt == "co" and "[New trial (x)](https://pubmed.ncbi.nlm.nih.gov/901/) (thử nghiệm ngẫu nhiên, 2026)" in c and "chưa thẩm định, chưa dùng cho người bệnh" in c
    nhieu = f(_g222(_ket(ung_vien=[_uv(str(p)) for p in range(901, 906)])))[1]
    assert "[mở cả 5 bài trên PubMed](https://pubmed.ncbi.nlm.nih.gov/?term=901+902+903+904+905)" in nhieu and "/904/" not in nhieu
    assert "rút bài: chưa kiểm" in f(_g222(_ket(ung_vien=[{**_uv("901"), "rut": ""}])))[1] and "rút bài" not in c
    assert f(_g222(None)) == ("chua", "") and f(_g222(_ket(do_duoc=False))) == ("chua", ""), "không hỏi được nguồn không phải là đã tìm"
    assert f(_g222(_ket())) == ("het", "")
    g = _g222(_ket(ung_vien=[_uv("901")]))
    g.ung_vien_moi = []
    assert f(g) == ("het", "")
    assert f(dataclasses.replace(g, loai=("rut",)))[0] == "rut"


def test_loc_ung_vien_bo_bai_da_trich():
    cd = {"SuyTim_20261201": {"lat_cat": "SuyTim", "hien_hanh": True, "tep": "x", "items": [{"id": "ITEM-01", "pmid": "111"}, {"id": "ITEM-02", "pmid": "222"}]}}
    for vao, con in ((["901", "111"], ["901"]), (["111"], [])):
        g = _g222(_ket(ung_vien=[_uv(p) for p in vao]))
        X.loc_ung_vien([g], cd, None)
        assert [u["pmid"] for u in g.ung_vien_moi] == con, "bài hồ sơ đã trích không được mời đọc lại, kể cả khi đó là bài duy nhất"


def test_ly_do_ra_soat_goi_ten_chu_de_khong_goi_ma_may():
    mh = {"k2s": {"DauLung": "DauLung_20261223"}, "ma_cua": {"DauLung_20261223": frozenset({"ITEM-01"})}}
    assert CK._ly_do_phieu("DauLung: M1 7 guideline cũ (ITEM-01, ITEM-99)", mh, KT) == \
        "[[DauLung_20261223]]: 7 guideline cũ ([[DauLung_20261223#^item-01|ITEM-01]], ITEM-99)"
    assert CK._ly_do_phieu("Khac: M1 x*", mh, KT) == "Khac: M1 x\\*"


# ───────────────────────────── mở đầu đọc liền mạch, chứng cứ mới gọi đích danh (26/12/2026, tin nhắn thứ hai) ─────────────────────────────
def _mh_lat(da_xet=None, moi=("901",), cu=("ITEM-01",)):
    cds = [dataclasses.replace(cd, cau_hoi="Suy tim: ai cần nhập viện, thuốc nào trước", tom_tat={
        "conclusion": "Cho thuốc ngay (ITEM-01). Bản 22/12/2026 thêm ITEM-02, đều ở mức «cân nhắc»; quyết định của các mục cũ giữ nguyên. Đo lại sau 3 ngày.", "doNow": ["Đo phù (ITEM-02)"], "dontDo": ["Không chờ"], "redFlags": ["Khó thở khi nằm"]})
        if cd.slug.startswith("SuyTim") else cd for cd in _chu_de()]
    cay = G._cay()
    cay["nhom"][0]["ten"] = "EBM · Suy tim: ai cần nhập…"
    ph = CK.kiem_phieu({"thang": "2026-12", "sinh_luc": "2026-12-26", "thu_muc": [{"group_id": 1, "nhom": "a", "khoa": ["EBM_SuyTim"], "ly_do": ["SuyTim: M1 1 guideline"],
         "lat_cat": [{"khoa": "EBM_SuyTim", "lat": "SuyTim", "watchlist": "Tim mạch", "do": {"m1_ds": list(cu)},
                      "ung_vien": {"rct": [{"pmid": p, "tieu_de": "Trial %s." % p, "ngay": "2026 Nov"} for p in moi]}}]}]})
    kts = KT.gom_khoang_trong(cds, {}, None)
    tr = CK.cac_trang(cay, ph, cds, kts, G.K2S, KT, da_xet=da_xet)
    return "\n".join(tr["%s/Chuyên khoa · Tim mạch.md" % CK.THU_MUC_CON][2])


XET = {"bai_moi": {"SuyTim": {"901": {"ngay": "2026-12-26", "ket_luan": "nói về bệnh khác"}}},
       "van_ban": {"111": {"ngay": "2026-12-26", "thay": "khong_thay", "ket_luan": "không thấy bản thay thế"}}}
DAU = "### 5.1 Suy tim: ai cần nhập viện, thuốc nào trước"


def test_mo_dau_la_cau_hoi_day_du_va_cau_tra_loi():
    b = _khoi(_mh_lat(), DAU)
    assert b.lstrip().startswith("**Trả lời ngắn.** Cho thuốc ngay ([[SuyTim_20261201#^item-01|mục 1]]). ^vd-1\n\n- Đo lại sau 3 ngày.\n- Đọc đầy đủ: [[SuyTim_20261201]].")
    vi_tri = [b.index(x) for x in ("**Trả lời ngắn.**", "**Nên làm:**", "**Không nên làm:**", "**Dấu hiệu nguy hiểm:**", "**Những việc có chứng cứ chắc", "**Những điều chưa chắc",
                                   "**Chứng cứ này còn mới không:**", "**Tài liệu của vấn đề:**")]
    assert vi_tri == sorted(vi_tri), "người bệnh trước, việc của hồ sơ sau"


def test_chung_cu_moi_goi_dich_danh_khong_ma_may():
    b = _khoi(_mh_lat(), DAU)
    assert "[Trial 901](https://pubmed.ncbi.nlm.nih.gov/901/) (thử nghiệm ngẫu nhiên, 2026)" in b and "Bài mới chưa xét (1)" in b
    assert "[[PMID 111]], nền của [[SuyTim_20261201#^item-01|ITEM-01]]. Chưa kiểm có bản thay thế" in b
    assert "SuyTim: M1" not in b and "(≥ 5)" not in b


def test_da_xet_thi_noi_ket_luan_va_het_bao_can_cap_nhat():
    t = _mh_lat(XET)
    b = _khoi(t, DAU)
    assert "nói về bệnh khác (xét ngày 26/12/2026)" in b and "Đã kiểm ngày 26/12/2026: không thấy bản thay thế." in b
    assert CK.PHIEU_DA_XET[1] in t and "chưa xét" not in b and CK.PHIEU["a"][1] not in t


def test_nhan_khong_xanh_gia():
    a, cu = CK.PHIEU["a"][1], CK.PHIEU_VAN_BAN_CU[1]
    assert a in _mh_lat() and a in _mh_lat(XET, moi=("901", "902")), "còn một bài chưa xét thì vẫn báo"
    assert cu in _mh_lat({**XET, "van_ban": {}}) and cu in _mh_lat({**XET, "van_ban": {"111": {"thay": "chua_ro"}}})
    assert a in _mh_lat({**XET, "van_ban": {"111": {"thay": "co_ban_moi"}}}), "đã có bản mới thì phải cập nhật"
    assert cu in _mh_lat(None, moi=()), "chỉ có văn bản cũ thì không gọi là có chứng cứ mới"


def test_so_da_xet_hong_thi_rong(tmp_path):
    p = tmp_path / "x.json"
    assert CK.doc_da_xet(p) == {"bai_moi": {}, "van_ban": {}}
    p.write_text("{hỏng", encoding="utf-8")
    assert CK.doc_da_xet(p) == {"bai_moi": {}, "van_ban": {}}
    that = CK.doc_da_xet()
    assert that["bai_moi"] and all(re.fullmatch(r"\d{4}-\d\d-\d\d", r["ngay"]) and r["ket_luan"] for d in that["bai_moi"].values() for r in d.values())
    assert all(r["thay"] in ("khong_thay", "co_ban_moi", "chua_ro") and r["ket_luan"] for r in that["van_ban"].values())


def test_viec_lam_noi_dua_tren_chung_cu_nao_thay_ma_muc():
    b = _khoi(_mh_lat(), DAU)
    dong = next(x for x in b.split("\n") if "Đo phù" in x)
    assert re.fullmatch(r"- \*\*Nên làm:\*\* Đo phù\. \*Căn cứ:\* \[\[SuyTim_20261201#\^item-02\|[^\]]*độ chắc chắn[^\]]*\]\]\.", dong), dong
    mh = {"ma_cua": {"S": frozenset({"ITEM-01"})}, "cd": {"S": _chu_de()[0]}}
    assert "ITEM-77" in CK._viec_co_can_cu("Việc (ITEM-77)", "S", mh, KT), "mã không có trong hồ sơ thì giữ nguyên, không bịa căn cứ"


def test_hai_cau_cung_nguon_de_xuat_khac_thi_noi_ra():
    def g(ma, viec, cau="thuốc giãn cơ", pmid="77"):
        m = dataclasses.replace(G.M("S_20261201", int(ma[-1]), pmid, "consider", "low"), ma=ma, chi_tiet={"action": viec},
                                pico=(("P", "người lớn"), ("I", cau), ("C", "giả dược"), ("O", "đau")))
        return KT.gom_khoang_trong([G.CD("S_20261201", [m])], {}, None)[0]
    chu = lambda *gs: "\n".join(CK.dong_cau_hoi([(x, {}) for x in gs], {"lien": {}}, MH, KT, "vd-1"))  # noqa: E731
    assert chu(g("ITEM-01", "Tối đa 2 tuần."), g("ITEM-02", "Kê 5 ngày.")).count("đề xuất ghi khác") == 2
    assert "đề xuất ghi khác" not in chu(g("ITEM-01", "Kê 5 ngày."), g("ITEM-02", "Kê 5 ngày."))
    assert "đề xuất ghi khác" not in chu(g("ITEM-01", "Tối đa 2 tuần."), g("ITEM-02", "Kê 5 ngày.", pmid="78"))
