#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_derivatives.py — TỰ ĐỘNG sinh 3 sản phẩm phái sinh từ một dashboard đã PASS cổng liêm chính.

Đầu ra (vào derivatives/ CẠNH dashboard — từ 19/10/2026 không theo thư mục đang đứng; --outdir để ghi chỗ khác):
  <slug>_to-dan-nguoi-benh.md   — BẢN NHÁP tờ dặn người bệnh (model/bác sĩ rà ngôn ngữ phổ thông, BỎ liều)
  <slug>_slide-outline.md       — dàn ý slide (FAITHFUL: giữ hiệu số + GRADE + PMID) → nạp skill slide ra .pptx
  <slug>_kich-ban-tiktok.md     — BẢN NHÁP kịch bản TikTok (rà ngôn ngữ; video thật: skill tao-video-tiktok)

Cách dùng (trong EBM-Dashboards/):
    python3 tools/make_derivatives.py WebDashboard_EBM_<...>.html

LƯU Ý LIÊM CHÍNH: tờ dặn & TikTok là BẢN NHÁP — rà lại để bỏ liều/thuật ngữ trước khi phát/đăng.
"""
import sys, os, re, argparse

# Windows: stdout mặc định là cp1252 → mọi print() tiếng Việt hoặc ký hiệu (✓ ⚠ →)
# ném UnicodeEncodeError và GIẾT tiến trình, thường SAU KHI công việc đã xong. Đo thật
# ngày 12/08/2026 trên dây chuyền cập nhật chứng cứ: bản Word 82 KB đã ghi ra đĩa nhưng
# tool thoát mã 1 ở đúng dòng print cuối ⇒ caller đọc mã thoát, tưởng hỏng, bỏ luôn 2
# bước sau. Cùng lớp lỗi đã vá cho tools/vietnamize/.
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


GRADE = {"high": "Cao", "mod": "Trung bình", "low": "Thấp", "vlow": "Rất thấp", "na": "Không phân hạng"}
DEC = {"apply": "Áp dụng ngay", "consider": "Cân nhắc", "notyet": "Chưa đủ"}


def block(html):
    i = html.find("const DATA")
    return html[i:html.find("HẾT KHỐI DATA", i)] if i != -1 else html


# VÁ 2026-09-04 (Workflow đối kháng đa-agent vòng 3, HIGH) — meta()/arr()/items() trước đây
# dùng `['\"]([^'\"]*)['\"]`: DỪNG ở dấu nháy loại KIA nằm bên trong chuỗi, y hệt bug đã vá ở
# verify_dashboard.py::field() ngày 12/08/2026 (xem docstring của hàm đó). Ca thật:
# `title:'Chống chỉ định "tuyệt đối" ở bệnh nhân suy gan nặng, trừ khi đã ghép gan'` bị cắt
# cụt thành "Chống chỉ định " — cả mệnh đề ngoại lệ lâm sàng biến mất, không báo lỗi. `arr()`
# còn tệ hơn: cùng lỗi khiến MỘT bullet bị TÁCH thành HAI bullet rời rạc, mất luôn liên từ
# điều kiện. Dùng lại CHÍNH quy ước đã chứng minh đúng ở field(): bám đúng dấu nháy MỞ, cho
# phép dấu nháy loại kia nằm trong, có xử lý ký tự thoát.
_QUOTED_VALUE = r"""(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")"""


def _lay_gia_tri_nhay(m):
    if not m:
        return ""
    return m.group(1) if m.group(1) is not None else m.group(2)


def meta(b, name):
    return _lay_gia_tri_nhay(re.search(name + r"\s*:\s*" + _QUOTED_VALUE, b))


def arr(b, name):
    m = re.search(name + r"\s*:\s*\[(.*?)\]", b, re.S)
    if not m:
        return []
    return [_lay_gia_tri_nhay(x) for x in re.finditer(_QUOTED_VALUE, m.group(1))]


def _field(name, chunk):
    return _lay_gia_tri_nhay(re.search(name + r"\s*:\s*" + _QUOTED_VALUE, chunk))


def items(b):
    ipos = b.find("items:")
    seg = b[ipos:] if ipos != -1 else b
    starts = [m.start() for m in re.finditer(r"\{\s*id\s*:\s*['\"]", seg)]
    out = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(seg)
        ch = seg[s:e]
        f = lambda n: _field(n, ch)  # noqa: E731 — tiện dụng cho 6 field ngay dưới, dùng lại chunk
        out.append({
            "title": f("title"), "source": f("source"), "pmid": f("pmid"),
            "effectText": f("effectText"), "grade": f("gradeLevel"), "decision": f("decision"),
        })
    return out


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import trinh_bay_chuan as TBC  # noqa: E402 — nguồn chuẩn trình bày toàn hệ (06/12/2026), cùng thư mục
except ImportError:  # bản chạy ngoài git (EBM-Dashboards/tools, EBM_MASTER/skill_assets) chưa có tệp ⇒ nạp từ nguồn chuẩn của repo
    _d = os.path.dirname(os.path.abspath(__file__))
    while True:
        _nguon = os.path.join(_d, "sync", "skills", "cap-nhat-chung-cu-y-khoa", "tools")
        if os.path.isfile(os.path.join(_nguon, "trinh_bay_chuan.py")):
            sys.path.append(_nguon)
            break
        _cha = os.path.dirname(_d)
        if _cha == _d:
            break
        _d = _cha
    import trinh_bay_chuan as TBC  # noqa: E402


def y_ket_luan(conclusion):
    """Các ý CHÍNH của kết luận theo chuẩn (đoạn mở + ý đánh số; KHÔNG gồm lịch sử cập nhật / giới hạn — sản phẩm phái sinh chỉ cần
    thông điệp hiện hành). Chữ hoa nhấn mạnh ⇒ in đậm Markdown."""
    k = TBC.cau_truc_ket_luan(conclusion or "")
    return [TBC.md_nhan_manh(c) for c in k["mo_dau"]] + [" ".join(TBC.md_nhan_manh(TBC.hoa_dau(c)) for c in khoi) for khoi in k["y"]]


def slug_of(path):
    s = os.path.basename(path)
    s = re.sub(r"^WebDashboard_EBM_(VanDeCuThe_)?", "", s)
    s = re.sub(r"\.html$", "", s)
    return s or "capnhat"


def li(xs):
    return "\n".join("- " + TBC.md_nhan_manh(x) for x in xs) if xs else "- —"


def so(xs):
    return "\n".join("%d. %s" % (i, x) for i, x in enumerate(xs, 1)) if xs else "—"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--outdir", default=None,
                    help="mặc định: thư mục derivatives/ CẠNH dashboard (không theo thư mục đang đứng)")
    a = ap.parse_args()
    # VÁ 19/10/2026: mặc định cũ "derivatives" tương đối thư mục hiện hành — chạy từ gốc repo đã tạo thư mục derivatives/
    # ở gốc, tách khỏi bộ năm trong EBM-Dashboards/derivatives/. Neo theo vị trí dashboard.
    if a.outdir is None:
        a.outdir = os.path.join(os.path.dirname(os.path.abspath(a.file)), "derivatives")

    html = open(a.file, encoding="utf-8").read()
    b = block(html)
    q = TBC.van_ban_thuong(TBC.tach_tieu_de(meta(b, "question") or "Vấn đề lâm sàng")[0])   # tiêu đề chỉ nêu chủ đề
    upd = TBC.ngay_vn(meta(b, "updated") or "")
    conclusion = meta(b, "conclusion")
    y_kl = y_ket_luan(conclusion)
    doNow, dontDo, redFlags = arr(b, "doNow"), arr(b, "dontDo"), arr(b, "redFlags")
    its = items(b)
    os.makedirs(a.outdir, exist_ok=True)
    slug = slug_of(a.file)

    # 1) Tờ dặn người bệnh (BẢN NHÁP)
    patient = """# Tờ dặn người bệnh — {q}
*Ngày: {upd}*

> **Bản nháp tự động** — rà lại **ngôn ngữ phổ thông**, **bỏ liều & thuật ngữ kỹ thuật**, trước khi in/phát.

**Tóm tắt**
{conclusion}

**Bạn nên làm**
{do}

**Đi khám ngay nếu**
{rf}

**Lưu ý**
{dont}

---
*Thông tin tham khảo — **không thay thế tư vấn của bác sĩ của bạn**.*
""".format(q=q, upd=upd, conclusion=so(y_kl), do=li(doNow), rf=li(redFlags), dont=li(dontDo))

    # 2) Dàn ý slide (FAITHFUL — giữ kỹ thuật + PMID)
    rows = []
    for i, it in enumerate(its, 1):
        eff_chinh = TBC.phan_doan(it["effectText"])["chinh"] if it["effectText"] else []
        eff = (" — " + " ".join(TBC.md_nhan_manh(c) for c in eff_chinh)) if eff_chinh else ""
        gr = GRADE.get(it["grade"], it["grade"] or "")
        dc = DEC.get(it["decision"], it["decision"] or "")
        pm = (" · PMID " + it["pmid"]) if it["pmid"] else ""
        rows.append("{i}. **{t}**{eff} — *GRADE {gr} · {dc}*{pm} ({src})".format(
            i=i + 2, t=TBC.van_ban_thuong(it["title"]), eff=eff, gr=gr, dc=dc, pm=pm, src=it["source"]))
    slide = """# Dàn ý slide — {q}
*Nạp vào skill dao-tao-slide-tai-lieu-y-khoa để xuất .pptx. Giữ số liệu + PMID.*

1. **Tiêu đề:** Cập nhật chứng cứ — {q} ({upd})
2. **Tóm tắt thực hành:**
{conclusion}
{rows}
{nslide}. **Cờ đỏ / chuyển tuyến:** {rf}
{nslide2}. **Tài liệu tham khảo (Vancouver) + disclaimer “Cần bác sĩ kiểm chứng”**

*Mọi số liệu trích đúng nguồn từ bản cập nhật đã PASS cổng liêm chính.*
""".format(q=q, upd=upd, conclusion="\n".join("    - " + x for x in y_kl) or "    - —", rows="\n".join(rows),
           nslide=len(its) + 3, nslide2=len(its) + 4, rf="; ".join(redFlags) or "—")

    # 3) Kịch bản TikTok (BẢN NHÁP)
    pts = doNow[:3]
    tiktok = """# Kịch bản TikTok — {q} (~45s)
*Giọng: HoaiMy · Phụ đề động: bật · Overlay: "Thông tin tham khảo — không thay tư vấn bác sĩ"*

> **Bản nháp tự động** — rà ngôn ngữ đời thường, **bỏ liều**. Video thật: skill `tao-video-tiktok`.

**[Hook]** {hook}

**[Nội dung]**
{pts}

**[Cảnh báo + chốt]** Đi khám ngay nếu: {rf} 👉 Hỏi bác sĩ của bạn.

---
*Bác sĩ duyệt trước khi đăng. Không dùng PII/ảnh bệnh nhân thật.*
""".format(q=q, hook=(lambda h: (h[:90] + "…") if len(h) > 90 else h)(TBC.van_ban_thuong(y_kl[0].replace("**", ""))) if y_kl else q,
           pts="\n".join("• " + x for x in pts) or "• —", rf="; ".join(redFlags[:2]) or "—")

    written = []
    for suffix, content in [("to-dan-nguoi-benh", patient), ("slide-outline", slide), ("kich-ban-tiktok", tiktok)]:
        path = os.path.join(a.outdir, "%s_%s.md" % (slug, suffix))
        # CỬA RA Markdown (chuẩn trình bày toàn hệ, 06/12/2026): cả tiêu đề, nhãn viết cứng lẫn chữ dữ liệu theo nguồn chuẩn.
        open(path, "w", encoding="utf-8").write(TBC.chuan_hoa_md(content))
        written.append(path)
        print("  + " + path)
    print("Đã sinh %d sản phẩm phái sinh. Slide=faithful; tờ dặn & TikTok = BẢN NHÁP cần rà ngôn ngữ phổ thông." % len(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
