#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_links_html.py — Sinh EBM_LIENKET.html ("Bản đồ liên kết chứng cứ") từ EBM_MASTER.json.

LIÊN KẾT mọi vấn đề (thuốc · bệnh · nhóm BN · chuyên khoa), nổi bật "ÁP DỤNG NGAY", tra cứu TỨC THÌ;
bấm thẻ → CỬA SỔ CHỨNG CỨ cho thực hành: khung câu hỏi THÍCH ỨNG (PICO / Chẩn đoán / Tiên lượng / PECO…)
· hiệu số · grading nguồn · HÀNH ĐỘNG · THEO DÕI · AN TOÀN/cờ đỏ · áp dụng VN · nguồn · tham khảo —
kéo nội dung ĐẦY ĐỦ từ mọi dashboard trong WEB_DASHBOARDS/ (khớp theo tiêu đề, không cần history).

Font + bảng màu ĐỒNG BỘ chuẩn hub (ROUTINE_ADDENDUM.md): Times New Roman · nền #faf9f5 · chữ #141413.

  python3 tools/gen_links_html.py          # đọc ./EBM_MASTER.json → ghi ./EBM_LIENKET.html
"""
import json, os, re, sys


HERE = os.path.dirname(os.path.abspath(__file__))
HUB = os.path.dirname(HERE)


def configure_utf8_stdio():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

DRUGS = {
    "SGLT2i": ["sglt2", "dapagliflozin", "empagliflozin", "canagliflozin", "gliflozin"],
    "Finerenone": ["finerenone"],
    "RAASi (ACEi/ARB)": ["acei", "arb", "raasi", "ức chế men chuyển", "chẹn thụ thể", "ramipril", "losartan", "telmisartan", "enalapril", "perindopril", "ace inhibitor"],
    "Statin": ["statin", "atorvastatin", "rosuvastatin"],
    "Metformin": ["metformin"],
    "GLP-1 RA": ["glp-1", "glp1", "semaglutide", "liraglutide", "dulaglutide"],
    "Insulin": ["insulin"],
    "Gabapentinoid": ["gabapentin", "pregabalin"],
    "SNRI/TCA": ["duloxetine", "amitriptyline", "venlafaxine", "nortriptyline"],
    "Opioid": ["opioid", "tramadol", "morphine", "codeine", "oxycodone"],
    "NSAID": ["nsaid", "ibuprofen", "naproxen", "diclofenac", "kháng viêm không steroid"],
    "Kháng sinh": ["kháng sinh", "antibiotic", "amoxicillin", "azithromycin", "cephalosporin", "doxycycline"],
    "Kháng đông (DOAC)": ["doac", "warfarin", "rivaroxaban", "apixaban", "dabigatran", "kháng đông", "edoxaban"],
    "Lợi tiểu/MRA": ["lợi tiểu", "furosemide", "spironolactone", " mra", "eplerenone"],
    "ICS/LABA/LAMA": ["ics", "laba", "lama", "budesonide", "formoterol", "tiotropium", "corticoid hít", "salmeterol"],
    "Chẹn beta": ["chẹn beta", "beta-blocker", "bisoprolol", "metoprolol", "carvedilol"],
}
DISEASES = {
    "Đái tháo đường": ["đái tháo đường", "tiểu đường", "đtđ", "diabetes", " dtd", "hba1c"],
    "Bệnh thận mạn": ["bệnh thận", "thận mạn", "ckd", "egfr", "albumin niệu", "kdigo"],
    "Suy tim": ["suy tim", "heart failure", "hfref", "hfpef"],
    "Tăng huyết áp": ["tăng huyết áp", "huyết áp", "hypertension"],
    "COPD/Hen": ["copd", "hen phế quản", "asthma", "gold 20"],
    "Thần kinh/Đột quỵ": ["đột quỵ", "thần kinh", "stroke", "neuropathy", "dpn", "dspn"],
    "Rung nhĩ": ["rung nhĩ", "atrial fibrillation", "cha2ds2"],
    "Rối loạn lipid": ["lipid", "cholesterol", "ldl"],
}
GROUPS = {
    "Người cao tuổi": ["người cao tuổi", "cao tuổi", "lão khoa", "beers", "stopp", "frailty", "té ngã"],
    "Đa thuốc": ["đa thuốc", "polypharmacy", "đa bệnh"],
    "Thai kỳ": ["thai kỳ", "mang thai", "pregnan"],
    "Bệnh gan": ["bệnh gan", "suy gan", "hepatic"],
}


def match(text, table):
    t = " " + text.lower() + " "
    return [label for label, al in table.items() if any(a in t for a in al)]


def norm(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())


def card_text(c):
    parts = [str(c.get("topic", "")), str(c.get("recommendation", "")), str(c.get("certainty", "")),
             str(c.get("vietnam_context", "")), str(c.get("pico_question", ""))]
    src = c.get("source") or {}
    if isinstance(src, dict):
        parts.append(str(src.get("title", "")) + " " + str(src.get("agency", "")))
    ca = c.get("critical_appraisal") or {}
    if isinstance(ca, dict):
        parts.append(str(ca.get("effect_estimate", "")))
    return " ".join(parts)


def dash_file(c):
    for h in (c.get("history") or []):
        m = re.search(r"(WebDashboard_EBM_[\w.\-]+\.html)", str(h.get("change", "")))
        if m:
            return m.group(1)
    return ""


def refs(c):
    pmid = doi = ""
    for r in (c.get("references") or []):
        r = str(r)
        if r.upper().startswith("PMID:") and not pmid:
            pmid = r.split(":", 1)[1].strip()
        if r.upper().startswith("DOI:") and not doi:
            doi = r.split(":", 1)[1].strip()
    return pmid, doi


def infer_frame(rich, txt, design):
    """Tự bổ sung khung phù hợp với loại nghiên cứu (ngoài PICO) nếu nguồn chưa khai báo."""
    fr = rich.get("frame", "")
    fl = rich.get("frameLabels", {}) or {}
    if fr or fl:
        return fr, fl
    t = (txt + " " + design).lower()
    if any(k in t for k in ["độ nhạy", "độ đặc hiệu", "độ chính xác", "quadas", "index test", "sn/sp", "likelihood ratio", "lr+", "auc"]) and "điều trị đau" not in t:
        return "Chẩn đoán", {"P": "P", "I": "Index test", "C": "Chuẩn vàng", "O": "Độ chính xác"}
    if any(k in t for k in ["tiên lượng", "prognos", "c-statistic", "progress", "yếu tố tiên lượng"]):
        return "Tiên lượng", {"P": "P", "I": "Yếu tố TL", "C": "So sánh", "O": "Kết cục·Thời gian"}
    if any(k in t for k in ["phơi nhiễm", "exposure", "peco", "tác hại của", "nguyên nhân gây"]):
        return "PECO", {"P": "P", "I": "Phơi nhiễm", "C": "C", "O": "O"}
    if any(k in t for k in ["tỷ lệ hiện mắc", "tần suất", "prevalence", "cocopop"]):
        return "Tần suất", {"P": "Quần thể", "I": "Bệnh", "C": "Bối cảnh", "O": "Tỷ lệ"}
    return "", {}


def parse_items(path):
    """Đọc DATA của một dashboard → {norm(title): {action,monitoring,vn,safety,flag,gradeSource,effDisp,pico[],refs[],frame,frameLabels,design,decision}}."""
    try:
        html = open(path, encoding="utf-8").read()
    except Exception:
        return {}
    i = html.find("const DATA")
    if i < 0:
        return {}
    j = html.find("HẾT KHỐI DATA", i)
    block = html[i:j] if j > 0 else html[i:i + 90000]
    ipos = block.find("items:")
    seg = block[ipos:] if ipos >= 0 else block
    starts = [m.start() for m in re.finditer(r"\{\s*id\s*:\s*['\"]", seg)]
    out = {}
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(seg)
        ch = seg[s:e]

        def f(n):
            m = re.search(n + r"\s*:\s*['\"]((?:[^'\"\\]|\\.)*)['\"]", ch)
            return m.group(1) if m else ""

        title = f("title")
        if not title:
            continue
        eff = f("effectText")
        if not eff:
            m = re.search(r"effect\s*:\s*\{[^}]*?hr\s*:\s*([0-9.]+)[^}]*?ci\s*:\s*['\"]([^'\"]*)['\"]", ch)
            if m:
                eff = "HR %s (95%% CI %s)" % (m.group(1), m.group(2))
        pico = []
        pb = re.search(r"pico\s*:\s*\{(.*?)\}", ch, re.S)
        if pb:
            for lab in ["P", "I", "C", "O"]:
                mm = re.search(lab + r"\s*:\s*\[\s*['\"]((?:[^'\"\\]|\\.)*)['\"]\s*,\s*['\"](match|mis)['\"]", pb.group(1))
                if mm:
                    pico.append([lab, mm.group(1), mm.group(2) == "match"])
        fl = {}
        flm = re.search(r"frameLabels\s*:\s*\{([^}]*)\}", ch)
        if flm:
            for kk in ["P", "I", "C", "O"]:
                m2 = re.search(kk + r"\s*:\s*['\"]([^'\"]*)['\"]", flm.group(1))
                if m2:
                    fl[kk] = m2.group(1)
        rf = re.findall(r"['\"]([^'\"]*?(?:PMID|et al\.)[^'\"]*?)['\"]", ch)
        out[norm(title)] = {
            "action": f("action"), "monitoring": f("monitoring"), "vn": f("vn"),
            "safety": f("safety"), "flag": f(r"\bflag"), "gradeSource": f("gradeSource"), "effDisp": eff,
            "pico": pico, "refs": rf[:6], "frame": f("frame"), "frameLabels": fl,
            "design": f("design"), "decision": f("decision"),
        }
    return out


def build(master="EBM_MASTER.json", out="EBM_LIENKET.html"):
    data = json.load(open(master, encoding="utf-8"))
    cards = data.get("evidence_cards", [])
    WEBD = "WEB_DASHBOARDS"
    # Chỉ mục TOÀN CỤC: mọi item của mọi dashboard, khớp theo tiêu đề (không cần history)
    glob = {}
    if os.path.isdir(WEBD):
        for fnm in sorted(os.listdir(WEBD)):
            if not fnm.endswith(".html"):
                continue
            for tn, item in parse_items(os.path.join(WEBD, fnm)).items():
                if tn not in glob:
                    item = dict(item); item["_file"] = fnm
                    glob[tn] = item
    rows = []
    for c in cards:
        txt = card_text(c)
        src = c.get("source") or {}
        agency = src.get("agency", "") if isinstance(src, dict) else ""
        pmid, doi = refs(c)
        ca = c.get("critical_appraisal") or {}
        pico = c.get("pico") or {}
        if not isinstance(pico, dict):
            pico = {}
        topic = c.get("topic") or c.get("pico_question") or "(không tiêu đề)"
        rich = glob.get(norm(topic), {})
        prac = c.get("practice") or {}
        design = rich.get("design") or (ca.get("design") if isinstance(ca, dict) else "") or ""
        frame, flabels = infer_frame(rich or {"frame": c.get("frame", ""), "frameLabels": c.get("frameLabels") or {}}, txt, design)
        pico_full = rich.get("pico") or [x for x in [
            ["P", pico.get("population", ""), True], ["I", pico.get("intervention", ""), True],
            ["C", pico.get("comparison", ""), True], ["O", pico.get("outcome", ""), True]] if x[1]]
        refs_full = rich.get("refs") or [str(r) for r in (c.get("references") or [])]
        rec = c.get("recommendation") or ""
        oa = c.get("operational_assessment") or ""
        action = rich.get("action") or prac.get("action") or (rec if norm(rec) != norm(topic) else "") or oa
        note = "" if (rich or prac.get("action")) else "Thẻ chưa có dashboard nguồn đầy đủ (chấm điểm tự động / import). Chạy chủ đề qua skill cập nhật chứng cứ để có PICO · Hành động · hiệu số đầy đủ."
        rows.append({
            "id": c.get("id", ""),
            "specialty": c.get("specialty") or "Khác",
            "decision": c.get("decision") or rich.get("decision") or "consider",
            "grade": c.get("gradeLevel") or "na",
            "topic": topic,
            "agency": agency,
            "design": design,
            "frame": frame, "frameLabels": flabels,
            "effect": rich.get("effDisp") or (ca.get("effect_estimate") if isinstance(ca, dict) else "") or "",
            "grading": rich.get("gradeSource") or c.get("certainty") or "",
            "action": action,
            "note": note,
            "monitoring": rich.get("monitoring") or prac.get("monitoring") or "",
            "safety": rich.get("safety") or prac.get("safety") or "",
            "flag": rich.get("flag") or prac.get("flag") or "",
            "vn": rich.get("vn") or c.get("vietnam_context") or "",
            "pico": pico_full,
            "pmid": pmid, "doi": doi, "year": str(c.get("date_source", "")),
            "refs": refs_full,
            "drugs": match(txt, DRUGS), "diseases": match(txt, DISEASES), "groups": match(txt, GROUPS),
            "file": dash_file(c) or rich.get("_file", ""),
        })
    # VÁ 2026-07-27: json.dumps() KHÔNG escape "<", mà khối JSON này được chèn vào GIỮA
    # khối <script> (xem TEMPLATE: "const CARDS=/*CARDS*/[]/*END*/"). Một trường chứa
    # "</script>" đóng sớm khối script → phần sau bị đọc như HTML. Cùng lớp lỗi đã vá ở
    # build_library.py/assemble_dashboard.py — tái diễn ở đây vì đợt quét trước không phủ.
    payload = (json.dumps(rows, ensure_ascii=False)
               .replace("<", "\\u003c")
               .replace(">", "\\u003e")
               .replace(" ", "\\u2028")
               .replace(" ", "\\u2029"))
    updated = (data.get("meta") or {}).get("updated", "") or (data.get("meta") or {}).get("date", "")
    nrich = sum(1 for r in rows if r["action"] or r["monitoring"] or r["pico"])
    html = TEMPLATE.replace("/*CARDS*/[]/*END*/", payload).replace("%UPDATED%", str(updated))
    open(out, "w", encoding="utf-8").write(html)
    print("Đã sinh %s — %d thẻ (%d áp dụng ngay; %d thẻ có khung+nội dung thực hành)." %
          (out, len(rows), sum(1 for r in rows if r["decision"] == "apply"), nrich))


TEMPLATE = r"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>EBM · Bản đồ liên kết chứng cứ</title><style>
:root{--bg:#faf9f5;--surface:#ffffff;--s2:#f4f2ec;--ink:#141413;--ink2:#3f3e3a;--muted:#6e6c64;--faint:#9a988e;--line:#e6e3da;--line2:#d6d2c6;--primary:#6a9bcc;--accent:#6a9bcc;--apply:#788c5d;--consider:#b07d2b;--notyet:#d97757;--danger:#c0392b;--serif:"Times New Roman",Times,Georgia,serif;--mono:ui-monospace,Menlo,Consolas,monospace}
*{box-sizing:border-box;margin:0;padding:0}body{font-family:var(--serif);background:var(--bg);color:var(--ink);font-size:14px}
.top{display:flex;align-items:center;gap:12px;padding:11px 16px;background:var(--surface);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20;flex-wrap:wrap}
.hublink{display:inline-flex;align-items:center;gap:6px;background:var(--primary);color:#fff;font-weight:700;font-size:12px;padding:6px 11px;border-radius:8px;text-decoration:none;white-space:nowrap;font-family:system-ui,Arial}
.hublink:hover{filter:brightness(.96)}
.logo{width:27px;height:27px;border-radius:7px;background:linear-gradient(135deg,var(--primary),#788c5d);color:#fff;display:grid;place-items:center;font-weight:800}
.top h1{font-size:16px}.top .sub{font-size:11px;color:var(--muted)}
.search{flex:1;display:flex;align-items:center;gap:7px;background:var(--s2);border:1px solid var(--line2);border-radius:9px;padding:7px 11px;max-width:430px}
.search input{flex:1;border:0;background:transparent;outline:none;font-size:14px;font-family:var(--serif)}
.kpi{font-family:var(--mono);font-size:11px;color:var(--muted);white-space:nowrap}
.facets{padding:9px 16px;background:var(--surface);border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:7px}
.frow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.flab{font-size:9.5px;font-weight:800;text-transform:uppercase;letter-spacing:.5px;color:var(--faint);width:78px;flex-shrink:0}
.chip{font-size:12px;color:var(--ink2);background:var(--s2);border:1px solid var(--line2);border-radius:20px;padding:3px 11px;cursor:pointer;user-select:none;white-space:nowrap}
.chip:hover{border-color:var(--primary)}.chip.on{background:#eaf2fa;border-color:var(--primary);color:#2f6094;font-weight:700}
.chip .n{font-family:var(--mono);font-size:9px;opacity:.7;margin-left:3px}
.chip.dapply.on{background:#eef2e6;border-color:var(--apply);color:#4f5e3a}
.chip.clear{color:var(--primary);border-style:dashed}
.wrap{padding:12px 16px 50px}
.grp{margin-bottom:18px}
.grp .gh{font-size:12px;font-weight:800;color:#2f6094;text-transform:uppercase;letter-spacing:.4px;margin:6px 0 9px;display:flex;align-items:center;gap:8px}
.grp .gh .gn{font-family:var(--mono);font-size:10px;color:var(--muted);background:var(--s2);border-radius:10px;padding:1px 8px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(335px,1fr));gap:10px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:11px;padding:11px 13px;display:flex;flex-direction:column;gap:7px;cursor:pointer;transition:box-shadow .12s,border-color .12s}
.card:hover{border-color:var(--primary);box-shadow:0 2px 10px rgba(20,20,19,.08)}
.card.apply{border-left:3px solid var(--apply)}
.crow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.badge{font-size:10px;font-weight:700;padding:2px 8px;border-radius:6px;display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.d-apply{background:#eef2e6;color:#4f5e3a}.d-consider{background:#f6ead2;color:#8a611f}.d-notyet{background:#fbe7df;color:#b0532f}
.g-high{background:#eef2e6;color:#4f5e3a}.g-mod{background:#f6ead2;color:#8a611f}.g-low{background:#fbe7df;color:#b0532f}.g-vlow{background:#f6dcd8;color:#a32d22}.g-na{background:var(--s2);color:var(--muted)}
.spec{background:#eaf2fa;color:#2f6094}
.frm{background:#efeae0;color:#6b5a36}
.ctit{font-weight:700;font-size:13.5px;line-height:1.35;color:var(--ink)}
.crec{font-size:12.5px;color:var(--ink2);line-height:1.45;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.tags{display:flex;flex-wrap:wrap;gap:4px}
.tag{font-size:10.5px;border-radius:6px;padding:1px 7px;cursor:pointer;border:1px solid transparent;white-space:nowrap}
.tag.drug{background:#eef2e6;color:#4f5e3a;border-color:#cdd8bd}.tag.dis{background:#eaf2fa;color:#2f6094;border-color:#c4d8ea}.tag.grp{background:#f3eaf3;color:#7a3f78;border-color:#e3cce3}
.tag:hover{filter:brightness(.97);text-decoration:underline}
.src{font-size:10.5px;color:var(--muted);display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:1px}
.openhint{font-size:10px;color:var(--faint);font-style:italic}
.empty{padding:40px;text-align:center;color:var(--muted)}
.foot{padding:9px 16px;color:var(--faint);font-size:11px;border-top:1px solid var(--line);background:var(--surface)}
.overlay{display:none;position:fixed;inset:0;background:rgba(20,20,19,.42);z-index:40}
.drawer{position:fixed;top:0;right:0;height:100vh;width:510px;max-width:95vw;background:var(--surface);border-left:1px solid var(--line);box-shadow:-8px 0 30px rgba(20,20,19,.18);z-index:50;transform:translateX(100%);transition:transform .18s ease;overflow:auto}
.drawer.open{transform:translateX(0)}
.dh{position:sticky;top:0;background:var(--surface);border-bottom:1px solid var(--line);padding:13px 16px;display:flex;gap:10px;align-items:flex-start;z-index:2}
.dh .eb{font-size:9.5px;font-weight:800;color:var(--primary);text-transform:uppercase;letter-spacing:.6px;margin-bottom:4px}
.dh .dt{font-size:15px;font-weight:800;line-height:1.3;flex:1}
.dh .x{cursor:pointer;font-size:16px;color:var(--muted);border:1px solid var(--line);border-radius:7px;width:28px;height:28px;display:grid;place-items:center;flex-shrink:0}
.dh .x:hover{background:var(--s2);color:var(--ink)}
.db{padding:6px 16px 30px}
.dsec{padding:11px 0;border-bottom:1px solid var(--line)}
.dsec h4{font-size:10px;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);font-weight:800;margin-bottom:7px;display:flex;align-items:center;gap:6px}
.dsec .dv{font-size:13px;color:var(--ink2);line-height:1.55}
.dsec.act h4{color:var(--apply)}.dsec.saf h4{color:var(--danger)}
.actbox{background:#f1f4ea;border:1px solid #cdd8bd;border-radius:10px;padding:10px 12px;font-size:13px;color:var(--ink2);line-height:1.55}
.safbox{background:#fbeee9;border:1px solid #f0cbbe;border-radius:10px;padding:10px 12px;font-size:12.5px;color:var(--ink2);line-height:1.5}
.pr{display:grid;grid-template-columns:64px 1fr;gap:9px;margin-bottom:6px;font-size:12.5px;align-items:start}
.pr .pk{font-size:9.5px;font-weight:800;color:#fff;border-radius:4px;text-align:center;padding:2px 4px;white-space:nowrap;overflow:hidden}
.pr .pkP{background:var(--primary)}.pr .pkI{background:#5b8b3e}.pr .pkC{background:var(--muted)}.pr .pkO{background:#2f9c8e}
.pr .pv{color:var(--ink2)}.pr .ok{color:var(--apply);font-size:10px;font-weight:700}.pr .no{color:var(--notyet);font-size:10px;font-weight:700}
.dapplybox{background:#f3f0e8;border:1px solid #e0d8c6;border-radius:10px;padding:10px 12px}
.dref{font-size:11.5px;color:var(--ink2);line-height:1.5;padding-left:13px;text-indent:-13px;margin-bottom:4px}
.dsrc a{display:inline-flex;align-items:center;gap:5px;font-size:11.5px;background:var(--s2);border:1px solid var(--line2);border-radius:7px;padding:5px 10px;margin:3px 6px 0 0;color:var(--ink2);text-decoration:none}
.dsrc a:hover{border-color:var(--primary)}
</style></head><body>
<div class="top"><span class="logo">⊕</span>
<div><h1>Bản đồ liên kết chứng cứ EBM</h1><div class="sub">Bấm THẺ → cửa sổ chứng cứ cho thực hành (khung thích ứng) · bấm TAG → mọi vấn đề liên quan · Cập nhật %UPDATED%</div></div>
<div class="search">⌕<input id="q" placeholder="Tìm: bệnh, thuốc, chủ đề, PMID…" oninput="render()"/></div>
<span class="kpi" id="kpi"></span>
<a class="hublink" href="../Antifacts.html" target="_blank" title="Trung tâm EBM theo chuyên khoa — cập nhật chứng cứ + thang điểm">🛡️ Antifacts ↗</a></div>
<div class="facets" id="facets"></div>
<div class="wrap"><div id="rows"></div></div>
<div class="foot">⚠ Cần bác sĩ kiểm chứng · mỗi thẻ kèm PMID/DOI · không PII. Khung câu hỏi & nội dung thực hành kéo từ dashboard nguồn; sinh tự động từ <span style="font-family:var(--mono)">EBM_MASTER.json</span>.</div>
<div class="overlay" id="ov" onclick="closeDrawer()"></div>
<aside class="drawer" id="drawer"></aside>
<script>
const CARDS=/*CARDS*/[]/*END*/;
const DECL={apply:["Áp dụng ngay","d-apply"],consider:["Cân nhắc","d-consider"],notyet:["Chưa đủ","d-notyet"]};
const GRDL={high:["GRADE Cao","g-high"],mod:["GRADE TB","g-mod"],low:["GRADE Thấp","g-low"],vlow:["GRADE Rất thấp","g-vlow"],na:["GRADE —","g-na"]};
/* VÁ 2026-07-27 (workflow kiểm định bảo mật 6 góc nhìn) — XSS THẬT, nguy hiểm vì
   NGỤY TRANG: hàm này TÊN là ESC nhưng bản cũ `s=>String(s==null?"":s)` KHÔNG escape
   gì hết, chỉ đổi sang chuỗi. Nó được dùng 16 chỗ trong các mẫu `innerHTML` bên dưới
   (tiêu đề thẻ, chủ đề, id, khuyến cáo…) — toàn dữ liệu có NGUỒN NGOÀI (trích từ
   PubMed/guideline qua dashboard). Một tiêu đề chứa <img src=x onerror=...> là chạy
   được mã. Người đọc code thấy chữ "ESC(" sẽ tưởng đã an toàn — đúng kiểu lỗi khó
   phát hiện nhất. Nay escape thật. */
const ESC=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let F={decision:new Set(),specialty:new Set(),grade:new Set(),drugs:new Set(),diseases:new Set(),groups:new Set()},q="";

function uniq(key){const m={};CARDS.forEach(c=>{(Array.isArray(c[key])?c[key]:[c[key]]).forEach(v=>{if(v)m[v]=(m[v]||0)+1});});return Object.entries(m).sort((a,b)=>b[1]-a[1]);}
function chip(group,val,label,count,extra){const on=F[group].has(val)?"on":"";return `<span class="chip ${extra||''} ${on}" onclick="tg('${group}',${JSON.stringify(val)})">${label}<span class="n">${count}</span></span>`;}
function buildFacets(){
  const dec=uniq("decision"),spec=uniq("specialty"),dr=uniq("drugs"),di=uniq("diseases"),gr=uniq("groups");
  const F1=`<div class="frow"><span class="flab">Quyết định</span>`+["apply","consider","notyet"].filter(k=>dec.find(x=>x[0]==k)).map(k=>chip("decision",k,DECL[k][0],(dec.find(x=>x[0]==k)||[0,0])[1],k=='apply'?'dapply':'')).join("")+`</div>`;
  const F2=`<div class="frow"><span class="flab">Bệnh</span>`+di.map(([v,n])=>chip("diseases",v,v,n)).join("")+`</div>`;
  const F3=`<div class="frow"><span class="flab">Thuốc/Nhóm</span>`+dr.map(([v,n])=>chip("drugs",v,v,n)).join("")+`</div>`;
  const F4=`<div class="frow"><span class="flab">Nhóm BN</span>`+gr.map(([v,n])=>chip("groups",v,v,n)).join("")+`</div>`;
  const F5=`<div class="frow"><span class="flab">Chuyên khoa</span>`+spec.map(([v,n])=>chip("specialty",v,v,n)).join("")+` <span class="chip clear" onclick="clearAll()">✕ Xóa lọc</span></div>`;
  document.getElementById("facets").innerHTML=F1+F2+F3+F4+F5;
}
function tg(g,v){F[g].has(v)?F[g].delete(v):F[g].add(v);closeDrawer();buildFacets();render();}
function clearAll(){Object.values(F).forEach(s=>s.clear());q=document.getElementById("q").value="";buildFacets();render();}

function pass(c){
  for(const g of ["decision","specialty","grade"]) if(F[g].size&&!F[g].has(c[g])) return false;
  for(const g of ["drugs","diseases","groups"]) if(F[g].size&&![...F[g]].every(v=>(c[g]||[]).includes(v))) return false;
  if(q){const s=(c.topic+" "+c.action+" "+c.agency+" "+c.pmid+" "+(c.drugs||[]).join(" ")+" "+(c.diseases||[]).join(" ")).toLowerCase();if(!s.includes(q))return false;}
  return true;
}
function tagHtml(c){
  return (c.diseases||[]).map(v=>`<span class="tag dis" onclick="event.stopPropagation();tg('diseases',${JSON.stringify(v)})">${v}</span>`).join("")
    +(c.drugs||[]).map(v=>`<span class="tag drug" onclick="event.stopPropagation();tg('drugs',${JSON.stringify(v)})">${v}</span>`).join("")
    +(c.groups||[]).map(v=>`<span class="tag grp" onclick="event.stopPropagation();tg('groups',${JSON.stringify(v)})">${v}</span>`).join("");
}
function srcLinks(c){
  return (c.pmid?`<a href="https://pubmed.ncbi.nlm.nih.gov/${c.pmid}/" target="_blank" onclick="event.stopPropagation()">PMID ${c.pmid}</a>`:"")
    +(c.doi?`<a href="https://doi.org/${c.doi}" target="_blank" onclick="event.stopPropagation()">DOI</a>`:"")
    +(c.file?`<a href="WEB_DASHBOARDS/${c.file}" target="_blank" onclick="event.stopPropagation()">Mở dashboard đầy đủ ↗</a>`:"");
}
function cardHtml(c){
  const d=DECL[c.decision]||DECL.consider,g=GRDL[c.grade]||GRDL.na;
  const prev=c.action||c.effect||"";
  return `<div class="card ${c.decision=='apply'?'apply':''}" onclick="openCard('${c.id}')">
    <div class="crow"><span class="badge ${d[1]}">${d[0]}</span><span class="badge ${g[1]}">${g[0]}</span><span class="badge spec">${ESC(c.specialty)}</span>${c.frame?`<span class="badge frm">${ESC(c.frame)}</span>`:""}${c.design?`<span class="badge" style="background:#f0eee7;color:#5b594f">${ESC(c.design)}</span>`:""}</div>
    <div class="ctit">${ESC(c.topic)}</div>
    ${prev?`<div class="crec">${ESC(prev)}</div>`:""}
    <div class="tags">${tagHtml(c)}</div>
    <div class="src">${[c.agency,c.year].filter(Boolean).join(" · ")} <span class="openhint">· bấm để mở cửa sổ chứng cứ ↗</span></div>
  </div>`;
}
function render(){
  q=document.getElementById("q").value.trim().toLowerCase();
  const arr=CARDS.filter(pass);
  arr.sort((a,b)=>({apply:0,consider:1,notyet:2}[a.decision]-{apply:0,consider:1,notyet:2}[b.decision]) || a.specialty.localeCompare(b.specialty));
  document.getElementById("kpi").textContent=arr.length+" / "+CARDS.length+" thẻ · "+arr.filter(c=>c.decision=='apply').length+" áp dụng ngay";
  const groups={};arr.forEach(c=>{(groups[c.specialty]=groups[c.specialty]||[]).push(c);});
  const keys=Object.keys(groups).sort();
  document.getElementById("rows").innerHTML = arr.length? keys.map(k=>`<div class="grp"><div class="gh">${ESC(k)}<span class="gn">${groups[k].length} thẻ · ${groups[k].filter(c=>c.decision=='apply').length} áp dụng</span></div><div class="cards">${groups[k].map(cardHtml).join("")}</div></div>`).join("") : `<div class="empty">Không có thẻ khớp bộ lọc.</div>`;
}

/* ===== CỬA SỔ CHỨNG CỨ CHO THỰC HÀNH (khung thích ứng) ===== */
function picoRow(p,FL){const k=p[0],v=p[1],ok=p[2],lbl=(FL&&FL[k])||k;return `<div class="pr"><span class="pk pk${k}">${ESC(lbl)}</span><span class="pv">${ESC(v)} ${ok?'<span class="ok">✓ khớp</span>':'<span class="no">⚠ lệch</span>'}</span></div>`;}
function openCard(id){
  const c=CARDS.find(x=>x.id===id);if(!c)return;
  const d=DECL[c.decision]||DECL.consider,g=GRDL[c.grade]||GRDL.na;
  const FL=c.frameLabels||{};
  const pico=(c.pico||[]).map(p=>picoRow(p,FL)).join("");
  const frameName=c.frame||"PICO";
  const dr=document.getElementById("drawer");
  dr.innerHTML=`<div class="dh"><div><div class="eb">⊕ Chứng cứ cho thực hành · ${ESC(c.id)}</div><div class="dt">${ESC(c.topic)}</div></div><span class="x" onclick="closeDrawer()">✕</span></div>
  <div class="db">
    <div class="crow" style="margin:8px 0">${`<span class="badge ${d[1]}">${d[0]}</span><span class="badge ${g[1]}">${g[0]}</span><span class="badge spec">${ESC(c.specialty)}</span>`+(c.frame?`<span class="badge frm">Khung ${ESC(c.frame)}</span>`:"")+(c.design?`<span class="badge" style="background:#f0eee7;color:#5b594f">${ESC(c.design)}</span>`:"")}</div>
    ${c.note?`<div style="margin:8px 0;padding:8px 11px;background:#fbeee9;border:1px solid #f0cbbe;border-radius:8px;font-size:12px;color:#8a4a32">ⓘ ${ESC(c.note)}</div>`:""}
    ${pico?`<div class="dsec"><h4>◧ Đối chiếu ${ESC(frameName)}</h4>${pico}</div>`:""}
    ${c.effect?`<div class="dsec"><h4>Σ Hiệu số / chỉ số (đúng như nguồn)</h4><div class="dv" style="font-weight:700;color:var(--ink)">${ESC(c.effect)}</div></div>`:""}
    ${c.grading?`<div class="dsec"><h4>⚖ Độ chắc chắn / grading nguồn</h4><div class="dv">${ESC(c.grading)}</div></div>`:""}
    ${c.action?`<div class="dsec act"><h4>➤ Hành động thực hành</h4><div class="actbox">${ESC(c.action)}</div></div>`:""}
    ${c.monitoring?`<div class="dsec"><h4>🔎 Theo dõi</h4><div class="dv">${ESC(c.monitoring)}</div></div>`:""}
    ${c.safety?`<div class="dsec saf"><h4>⚑ An toàn / chuyển tuyến</h4><div class="safbox">${ESC(c.safety)}</div></div>`:""}
    ${c.flag?`<div class="dsec"><h4>⚠ Lưu ý</h4><div class="dv">${ESC(c.flag)}</div></div>`:""}
    ${c.vn?`<div class="dsec"><h4>★ Áp dụng tại Việt Nam</h4><div class="dapplybox dv">${ESC(c.vn)}</div></div>`:""}
    <div class="dsec"><h4>🔗 Nguồn & truy xuất</h4><div class="dv">${[c.agency,c.year].filter(Boolean).join(" · ")}</div><div class="dsrc">${srcLinks(c)||'<span style="color:var(--faint)">—</span>'}</div></div>
    <div class="dsec"><h4>🧩 Liên kết (bấm để xem mọi vấn đề liên quan)</h4><div class="tags">${tagHtml(c)||'<span style="color:var(--faint)">—</span>'}</div></div>
    ${(c.refs&&c.refs.length)?`<div class="dsec"><h4>📚 Tài liệu tham khảo</h4>${c.refs.map(r=>`<div class="dref">${ESC(r)}</div>`).join("")}</div>`:""}
    <div style="padding:12px 0;color:var(--faint);font-size:11px">⚠ Cần bác sĩ kiểm chứng · đối chiếu toàn văn & bối cảnh bệnh nhân · không PII</div>
  </div>`;
  document.getElementById("ov").style.display="block";dr.classList.add("open");
}
function closeDrawer(){document.getElementById("ov").style.display="none";document.getElementById("drawer").classList.remove("open");}
document.addEventListener("keydown",e=>{if(e.key==="Escape")closeDrawer();});

buildFacets();render();
</script></body></html>"""


def main():
    configure_utf8_stdio()

    args = sys.argv[1:]
    master = args[0] if len(args) >= 1 else os.path.join(HUB, "EBM_MASTER.json")
    out = args[1] if len(args) >= 2 else os.path.join(HUB, "EBM_LIENKET.html")
    if not os.path.exists(master):
        print("Không thấy %s" % master); return 1
    build(master, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
