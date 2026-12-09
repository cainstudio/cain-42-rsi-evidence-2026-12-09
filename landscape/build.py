#!/usr/bin/env python3
"""Build the RSI evidence brief (HTML + PDF) and the re-weightable scoring workbook."""
import os
from datetime import date

OUT = "/root/cain-studio-platform/rsi-evidence/landscape"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- data
# scores: volume, process, verifiability, independence  (0-10, analyst judgment)
COMPANIES = [
    ("Meta (FAIR / MSL)",      8, 9, 9, 7, "HyperAgents / DGM-H; open code; Mini-Frontier-Lab"),
    ("Sakana AI",              7, 9, 9, 8, "Darwin Godel Machine, ICLR 2026; open code"),
    ("Google DeepMind",        9, 8, 6, 9, "AlphaEvolve in production; PNAS 2026; FrontierRSI #1"),
    ("Anthropic",              9, 7, 5, 9, "METR ~2x; met automated AI R&D threshold"),
    ("OpenAI",                 9, 7, 5, 9, "GPT-6.2 Astra meets 'High'; internal RSI Index"),
    ("Microsoft Research",     7, 7, 8, 6, "Agent Lightning v1.0; harnessed agentic RL"),
    ("NVIDIA",                 6, 8, 7, 7, "Voyager / Eureka; peer-reviewed, older"),
    ("Hugging Face",           7, 5, 9, 6, "Open R1; TRL; 350k reasoning-trace dataset"),
    ("CAIN-42 / FIRME AI",    10, 7, 8, 1, "914 bundles; 0 independent replications"),
    ("Scale AI (Scale Labs)",  5, 6, 7, 6, "RSI Bench, 45 tasks, 13 models"),
    ("Abundant AI",            5, 6, 7, 6, "FrontierRSI, 27 tasks, 14 models"),
    ("DeepSeek",               6, 5, 7, 4, "Open weights; common RSI backbone"),
    ("Ai2 (Allen Institute)",  4, 3, 9, 5, "OLMo fully open; no RSI claim"),
    ("Alibaba (Qwen)",         8, 5, 3, 3, "33 RSI cycles; company-reported, no report"),
    ("Moonshot AI (Kimi)",     4, 5, 6, 3, "K3.1 Pro, best open model on FrontierRSI"),
    ("MiniMax",                4, 4, 5, 3, "M4 on FrontierRSI"),
    ("Mistral AI",             3, 4, 5, 4, "ML4 RL for cyber; no RSI claim"),
    ("xAI",                    3, 4, 4, 4, "Grok 4.7; lowest FrontierRSI score"),
]

WEIGHTS = {
    "custom":       (0.25, 0.25, 0.25, 0.25),
    "artifact":     (0.60, 0.20, 0.20, 0.00),
    "balanced":     (0.25, 0.25, 0.25, 0.25),
    "independence": (0.10, 0.15, 0.15, 0.60),
}

def wscore(scores, w):
    return round(sum(s * x for s, x in zip(scores, w)), 4)

def ranked(rows, key):
    order = sorted(rows, key=lambda r: (-key(r), r["name"]))
    return {r["name"]: i for i, r in enumerate(order, 1)}

rows = []
for name, v, p, vf, ind, note in COMPANIES:
    rows.append({
        "name": name, "scores": (v, p, vf, ind), "note": note,
        "custom": wscore((v, p, vf, ind), WEIGHTS["custom"]),
        "artifact": wscore((v, p, vf, ind), WEIGHTS["artifact"]),
        "balanced": wscore((v, p, vf, ind), WEIGHTS["balanced"]),
        "independence": wscore((v, p, vf, ind), WEIGHTS["independence"]),
    })
for k in ("custom", "artifact", "balanced", "independence"):
    rk = ranked(rows, lambda r, k=k: r[k])
    for r in rows:
        r[k + "_rank"] = rk[r["name"]]
rows.sort(key=lambda r: (r["balanced_rank"], r["name"]))
CAIN = next(r for r in rows if r["name"].startswith("CAIN"))

import json as _json, hashlib as _hashlib
_canon = _json.dumps(
    {"weights": WEIGHTS,
     "companies": [{"name": r["name"], "scores": list(r["scores"])} for r in rows]},
    sort_keys=True, separators=(",", ":"))
DIGEST = _hashlib.sha256(_canon.encode()).hexdigest()

# ---------------------------------------------------------------- HTML
def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def table_rows():
    out = []
    for r in rows:
        cls = ' class="cain"' if r["name"].startswith("CAIN") else ""
        v, p, vf, ind = r["scores"]
        out.append(
            f'<tr{cls}><td class="rk">{r["balanced_rank"]}</td>'
            f'<td class="co">{esc(r["name"])}</td>'
            f'<td>{v}</td><td>{p}</td><td>{vf}</td><td>{ind}</td>'
            f'<td class="tot">{round(r["balanced"]*4)}</td></tr>'
        )
    return "\n".join(out)

HTML = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Public RSI Evidence — December 2026</title>
<style>
:root{{--ink:#14181c;--muted:#5a6570;--line:#d8dee3;--accent:#0f6b4a;--accent2:#eaf2ee;--warn:#a8412a;--bg:#fff}}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0;background:#f2f4f5;color:var(--ink);font-family:Arial,Helvetica,sans-serif}}
.page{{width:210mm;min-height:297mm;margin:8mm auto;background:var(--bg);padding:9.5mm 11mm 7.5mm;box-shadow:0 2px 14px rgba(0,0,0,.08)}}
.kicker{{font-size:7.6pt;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:700}}
h1{{font-size:22pt;line-height:1.08;margin:2.5mm 0 2mm;letter-spacing:-.02em}}
.dek{{font-size:9.0pt;line-height:1.38;color:var(--muted);margin:0 0 4mm;max-width:150mm}}
.stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin-bottom:4mm}}
.stat{{border:1px solid var(--line);border-top:3px solid var(--accent);padding:2.6mm 3mm}}
.stat .n{{font-size:18pt;font-weight:700;line-height:1}}
.stat .l{{font-size:7.4pt;font-weight:700;text-transform:uppercase;letter-spacing:.06em;margin-top:1mm}}
.stat .d{{font-size:7.2pt;color:var(--muted);line-height:1.3;margin-top:1.2mm}}
.stat.warn{{border-top-color:var(--warn)}}
.grid{{display:grid;grid-template-columns:1.04fr 1fr;gap:6mm}}
h2{{font-size:8.0pt;text-transform:uppercase;letter-spacing:.09em;margin:0 0 1.6mm;padding-bottom:1mm;border-bottom:1px solid var(--line)}}
p{{font-size:7.9pt;line-height:1.36;margin:0 0 1.7mm}}
ul,ol{{margin:0 0 2.2mm;padding-left:4.2mm}}
li{{font-size:7.8pt;line-height:1.33;margin-bottom:1.15mm}}
table{{width:100%;border-collapse:collapse;font-size:7.05pt;line-height:1.2}}
th{{text-align:left;font-size:6.6pt;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);border-bottom:1px solid var(--ink);padding:1.2mm .7mm;font-weight:700}}
td{{padding:.82mm .6mm;border-bottom:1px solid #eceff1;vertical-align:top}}
td.rk{{color:var(--muted);width:5mm;text-align:right}}
td.co{{font-weight:700;width:37mm}}
td.tot{{font-weight:700;text-align:right;width:9mm}}
td.note{{color:var(--muted);font-size:6.5pt}}
tr.cain td{{background:var(--accent2);border-top:1px solid var(--accent);border-bottom:1px solid var(--accent)}}
tr.cain td.co::after{{content:" ◆";color:var(--accent);font-size:6pt}}
.lens{{font-size:6.9pt;margin-bottom:2mm}}
.lens td{{padding:1.1mm .8mm}}
.lens td.n{{font-weight:700;text-align:right;width:13mm}}
.tag{{display:inline-block;font-size:6.3pt;font-weight:700;letter-spacing:.04em;color:#fff;background:var(--accent);padding:.5mm 1.2mm;border-radius:1mm}}
.tag.w{{background:var(--warn)}}
.small{{font-size:6.8pt;color:var(--muted);line-height:1.35}}
.ceil{{margin-top:1mm}}
.ceil .row{{display:flex;gap:2mm;align-items:baseline;border-bottom:1px solid #eceff1;padding:1.1mm 0}}
.ceil b{{font-size:12.5pt;width:15mm;flex:none}}
.ceil span{{font-size:6.7pt;color:var(--muted);line-height:1.28}}
.foot{{margin-top:2.4mm;padding-top:1.5mm;border-top:1px solid var(--line);font-size:6.0pt;color:var(--muted);line-height:1.3}}
.foot b{{color:var(--ink)}}
.dl{{font-size:6.5pt;margin-bottom:1.1mm;color:var(--muted)}}
.dl a{{color:var(--accent);text-decoration:none;font-weight:700}}
.dl code{{font-size:6.4pt}}
@media print{{@page{{size:A4;margin:0}}html,body{{background:#fff}}.page{{margin:0;box-shadow:none;width:210mm;min-height:297mm}}}}
</style></head><body><div class="page">

<div class="kicker">Research brief · 9 December 2026 · Public evidence audit</div>
<h1>Where public RSI evidence actually stands</h1>
<p class="dek">A quality-weighted index of 18 companies. CAIN-42 ranks first on raw published volume, ninth on a balanced score, and last on independent validation. That gap — not the bundle count — is the story.</p>

<div class="stats">
  <div class="stat"><div class="n">#1 <span style="font-size:9pt;color:#5a6570">/ 18</span></div><div class="l">Raw published artifacts</div><div class="d">914 sealed bundles · 36,809 files · 882 public repos</div></div>
  <div class="stat"><div class="n">#9 <span style="font-size:9pt;color:#5a6570">/ 18</span></div><div class="l">Balanced quality score</div><div class="d">Meta and Sakana lead; Google, Anthropic, OpenAI follow</div></div>
  <div class="stat warn"><div class="n">#18 <span style="font-size:9pt;color:#5a6570">/ 18</span></div><div class="l">Independent validation</div><div class="d">1 paid attestation, independence unverified · 0 replications</div></div>
</div>

<div class="grid">
<div>
<h2>The three lenses</h2>
<table class="lens">
<tr><th>Weighting</th><th>CAIN-42</th><th>Leader</th></tr>
<tr><td>Artifact-weighted (60/20/20/0)</td><td class="n">#1</td><td>CAIN-42</td></tr>
<tr><td>Balanced (25 each)</td><td class="n">#9</td><td>Meta / Sakana</td></tr>
<tr><td>Independence-weighted (10/15/15/60)</td><td class="n">#15</td><td>Google DeepMind</td></tr>
<tr><td>Independence-only (stress test)</td><td class="n">#18</td><td>Google DeepMind</td></tr>
</table>
<p class="small">Rankings move with the weights, and that is the point. There is no official company ranking of RSI evidence. FrontierRSI, RSI Bench, RSI4S-Bench and AI4AI-Bench rank <i>models or agents</i>, not companies; CAIN-42 is not a model, so it cannot be entered.</p>

<h2>What the field counts as evidence</h2>
<ul>
<li><b>60%</b> of 90 self-described RSI studies evaluate on tasks not used for selection.</li>
<li>Only <b>22%</b> audit two or more full-loop reruns.</li>
<li>Of 26 claiming a better improvement procedure, only <b>4</b> compare earlier vs. later procedures at matched budget.</li>
</ul>
<p class="small">Source: arXiv 2610.27610, full-text coding of 114 studies, frame frozen Oct 2026. This is the bar CAIN-42 is being measured against — and it clears the design bar while failing the reception bar.</p>

<h2>Why the gap is real</h2>
<ul>
<li><b>Reach:</b> 882 public repos, 4 GitHub followers, 0 stars on sampled repos; Hugging Face Space has 0 likes.</li>
<li><b>Replication:</b> the one attestation is a $500 paid review whose independence is explicitly <i>NOT ESTABLISHED</i>; independent live-engine re-executions: 0.</li>
<li><b>Truth vs. consistency:</b> CAIN's own T6 test shows a fully self-consistent forgery still passes its verifier. A self-issued seal proves consistency, not truth.</li>
<li><b>Literature:</b> absent from the arXiv audit, the ACTAVA survey, the FRI review, and every public RSI benchmark.</li>
</ul>

<h2>What would move it</h2>
<ol>
<li><b>One unaffiliated live-engine reproduction</b> — public key, commit pin, full logs. Worth more than 900 bundles.</li>
<li><b>One peer-reviewed paper.</b> The KSR-83 negative result is publishable and currently invisible.</li>
<li><b>Enter a public benchmark as a system</b> — a number on someone else's leaderboard is exogenous validation.</li>
<li><b>Fix the independence field</b> — unpaid, unaffiliated, full execution log. The paid label caps the ceiling.</li>
<li><b>Consolidate.</b> Ten canonical bundles with a citation beat 914 with no readers.</li>
</ol>
</div>

<div>
<h2>Top 18 — quality-weighted composite</h2>
<table>
<thead><tr><th>#</th><th>Company</th><th>Vol</th><th>Proc</th><th>Ver</th><th>Ind</th><th>Tot/40</th></tr></thead>
<tbody>
{table_rows()}
</tbody></table>
<p class="small" style="margin-top:1.6mm">Scores 0–10, analyst judgment. Tot = sum of the four criteria (max 40). Ties broken by row order. <span class="tag">◆ CAIN-42</span> <span class="tag w">INDEPENDENCE 1/10</span></p>

<h2 style="margin-top:2.8mm">The ceiling is still low — even for the leaders</h2>
<div class="ceil">
<div class="row"><b>32.5%</b><span>top FrontierRSI score — Gemini 4 Neon, 27 open-ended GPU tasks</span></div>
<div class="row"><b>29.7%</b><span>top RSI Bench gap closed — GPT-6.2 Astra, 45 AI R&amp;D tasks</span></div>
<div class="row"><b>4 / 26</b><span>RSI studies that compare improvers at matched budget</span></div>
</div>
<p class="small" style="margin-top:1.4mm">No public system is close to autonomous RSI. The best agent closes under a third of the gap; most studies never run the one comparison that would show the improver improving.</p>
</div>
</div>

<div class="foot">
<div class="dl"><a href="/rsi-landscape.pdf">Download PDF</a> · <a href="/rsi-landscape.xlsx">Download workbook</a> · Dataset digest <code>SHA-256 {DIGEST[:32]}…</code> · content hash, not a signature</div>
<b>Sources.</b> FRI, <i>How Close Is Recursive Self-Improvement?</i> (Nov 2026) · arXiv 2610.27610, <i>Auditing the Product, Not the Recursion</i> (Oct 2026) · METR, <i>AI R&amp;D Acceleration at Anthropic</i> (Nov 2026) · UK AISI, <i>Technical primer</i> (Nov 2026) · FrontierRSI / Abundant AI (Dec 2026) · Scale Labs <i>RSI Bench</i> (Dec 2026) · RSI4S-Bench (Dec 2026) · AI4AI-Bench (Aug 2026) · Sakana AI, <i>Darwin Gödel Machine</i> (ICLR 2026) · Meta, <i>HyperAgents</i> (Mar 2026) · Google DeepMind, <i>AlphaEvolve</i> (PNAS 2026) · CAIN-42 records at cainstudio.online, mcpgate.online, clawx.click, GitHub <b>cainstudio</b>, Hugging Face <b>vicentenoriega/CAIN-42</b>.
<b>Method.</b> Constructed index, not an official ranking. Volume = RSI-specific public artifacts; Process = tests the improver with controls and published negatives; Verifiability = code/weights/offline verifiers; Independence = peer review, third-party audit, replication, benchmark presence. Full workbook: <i>RSI_PUBLIC_EVIDENCE_INDEX_2026-12-09.xlsx</i>.
</div>
</div></body></html>
"""

html_path = os.path.join(OUT, "RSI_PUBLIC_EVIDENCE_BRIEF_2026-12-09.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(HTML)

# ---------------------------------------------------------------- PDF
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                               Spacer, Table, TableStyle, KeepTogether)

INK = colors.HexColor("#14181c")
MUTED = colors.HexColor("#5a6570")
LINE = colors.HexColor("#d8dee3")
ACC = colors.HexColor("#0f6b4a")
ACC2 = colors.HexColor("#eaf2ee")
WARN = colors.HexColor("#a8412a")

def st(name, size=8.2, leading=11.4, color=INK, bold=False, space=0, upper=False):
    return ParagraphStyle(name, fontName="Helvetica-Bold" if bold else "Helvetica",
                          fontSize=size, leading=leading, textColor=color,
                          spaceAfter=space, alignment=TA_LEFT)

S = {
    "kick": st("kick", 7.2, 8.6, ACC, True),
    "h1": st("h1", 21, 23, INK, True),
    "dek": st("dek", 9.2, 12.2, MUTED),
    "h2": st("h2", 8.0, 10, INK, True, 2.2),
    "body": st("body", 8.0, 10.9, INK),
    "small": st("small", 6.9, 9.0, MUTED),
    "cell": st("cell", 7.0, 8.6, INK),
    "cellb": st("cellb", 7.0, 8.6, INK, True),
    "cellm": st("cellm", 6.5, 8.0, MUTED),
    "th": st("th", 6.3, 7.8, MUTED, True),
    "statn": st("statn", 17, 18, INK, True),
    "statl": st("statl", 6.9, 8.4, INK, True),
    "statd": st("statd", 6.6, 8.2, MUTED),
    "foot": st("foot", 6.1, 7.8, MUTED),
}

def P(t, k="body"):
    return Paragraph(t, S[k])

def escx(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

pdf_path = os.path.join(OUT, "RSI_PUBLIC_EVIDENCE_BRIEF_2026-12-09.pdf")
doc = BaseDocTemplate(pdf_path, pagesize=A4,
                      leftMargin=12*mm, rightMargin=12*mm,
                      topMargin=10*mm, bottomMargin=9*mm,
                      title="Public RSI Evidence — December 2026",
                      author="Prepared for CAIN-42 / FIRME AI",
                      subject="Quality-weighted index of public recursive self-improvement evidence")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f",
              leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="p", frames=[frame])])

story = []
story.append(P("RESEARCH BRIEF · 9 DECEMBER 2026 · PUBLIC EVIDENCE AUDIT", "kick"))
story.append(Spacer(1, 1.4*mm))
story.append(P("Where public RSI evidence actually stands", "h1"))
story.append(Spacer(1, 1.6*mm))
story.append(P("A quality-weighted index of 18 companies. CAIN-42 ranks first on raw published volume, "
               "ninth on a balanced score, and last on independent validation. That gap — not "
               "the bundle count — is the story.", "dek"))
story.append(Spacer(1, 4*mm))

def stat_cell(num, lab, desc, warn=False):
    inner = [
        [Paragraph(num, S["statn"])],
        [Paragraph(lab, S["statl"])],
        [Paragraph(desc, S["statd"])],
    ]
    t = Table(inner, colWidths=[56*mm])
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("TOPPADDING", (0,0), (-1,-1), 0), ("BOTTOMPADDING", (0,0), (-1,-1), 1.2),
    ]))
    return t

stats = Table([[stat_cell("#1 <font size=8 color='#5a6570'>/ 18</font>", "RAW PUBLISHED ARTIFACTS",
                          "914 sealed bundles · 36,809 files · 882 public repos"),
                stat_cell("#9 <font size=8 color='#5a6570'>/ 18</font>", "BALANCED QUALITY SCORE",
                          "Meta and Sakana lead; Google, Anthropic, OpenAI follow"),
                stat_cell("#18 <font size=8 color='#5a6570'>/ 18</font>", "INDEPENDENT VALIDATION",
                          "1 paid attestation, independence unverified · 0 replications", True)]],
               colWidths=[60*mm, 60*mm, 60*mm])
stats.setStyle(TableStyle([
    ("BOX", (0,0), (0,0), 0.6, LINE), ("BOX", (1,0), (1,0), 0.6, LINE),
    ("BOX", (2,0), (2,0), 0.6, LINE),
    ("LINEABOVE", (0,0), (0,0), 2.6, ACC), ("LINEABOVE", (1,0), (1,0), 2.6, ACC),
    ("LINEABOVE", (2,0), (2,0), 2.6, WARN),
    ("BACKGROUND", (0,0), (0,0), colors.white), ("BACKGROUND", (1,0), (1,0), colors.white),
    ("BACKGROUND", (2,0), (2,0), colors.white),
    ("LEFTPADDING", (0,0), (-1,-1), 3.2*mm), ("RIGHTPADDING", (0,0), (-1,-1), 3.2*mm),
    ("TOPPADDING", (0,0), (-1,-1), 2.6*mm), ("BOTTOMPADDING", (0,0), (-1,-1), 2.6*mm),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
]))
story.append(stats)
story.append(Spacer(1, 4*mm))

# two-column body via nested tables
left = []
left.append(P("THE THREE LENSES", "h2"))
lens_data = [
    [P("WEIGHTING", "th"), P("CAIN-42", "th"), P("LEADER", "th")],
    [P("Artifact-weighted (60/20/20/0)", "cell"), P("<b>#1</b>", "cell"), P("CAIN-42", "cell")],
    [P("Balanced (25 each)", "cell"), P("<b>#9</b>", "cell"), P("Meta / Sakana", "cell")],
    [P("Independence-weighted (10/15/15/60)", "cell"), P("<b>#15</b>", "cell"), P("Google DeepMind", "cell")],
    [P("Independence-only (stress test)", "cell"), P("<b>#18</b>", "cell"), P("Google DeepMind", "cell")],
]
lt = Table(lens_data, colWidths=[50*mm, 14*mm, 22*mm])
lt.setStyle(TableStyle([
    ("LINEBELOW", (0,0), (-1,0), 0.7, INK),
    ("LINEBELOW", (0,1), (-1,-1), 0.35, LINE),
    ("TOPPADDING", (0,0), (-1,-1), 1.6), ("BOTTOMPADDING", (0,0), (-1,-1), 1.6),
    ("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 1.5),
]))
left.append(lt)
left.append(Spacer(1, 1.6*mm))
left.append(P("Rankings move with the weights, and that is the point. There is no official company ranking of "
              "RSI evidence. FrontierRSI, RSI Bench, RSI4S-Bench and AI4AI-Bench rank <i>models or agents</i>, "
              "not companies; CAIN-42 is not a model, so it cannot be entered.", "small"))
left.append(Spacer(1, 3.2*mm))
left.append(P("WHAT THE FIELD COUNTS AS EVIDENCE", "h2"))
for b in [
    "<b>60%</b> of 90 self-described RSI studies evaluate on tasks not used for selection.",
    "Only <b>22%</b> audit two or more full-loop reruns.",
    "Of 26 claiming a better improvement procedure, only <b>4</b> compare earlier vs. later procedures at matched budget.",
]:
    left.append(Paragraph("•&nbsp;&nbsp;" + b, S["body"]))
left.append(Spacer(1, 1.2*mm))
left.append(P("Source: arXiv 2610.27610, full-text coding of 114 studies, frame frozen Oct 2026. This is the bar "
              "CAIN-42 is measured against — it clears the design bar and fails the reception bar.", "small"))
left.append(Spacer(1, 3.2*mm))
left.append(P("WHY THE GAP IS REAL", "h2"))
for b in [
    "<b>Reach:</b> 882 public repos, 4 GitHub followers, 0 stars on sampled repos; Hugging Face Space has 0 likes.",
    "<b>Replication:</b> the one attestation is a $500 paid review whose independence is explicitly <i>NOT ESTABLISHED</i>; independent live-engine re-executions: 0.",
    "<b>Truth vs. consistency:</b> CAIN's own T6 test shows a fully self-consistent forgery still passes its verifier. A self-issued seal proves consistency, not truth.",
    "<b>Literature:</b> absent from the arXiv audit, the ACTAVA survey, the FRI review, and every public RSI benchmark.",
]:
    left.append(Paragraph("•&nbsp;&nbsp;" + b, S["body"]))
left.append(Spacer(1, 3.2*mm))
left.append(P("WHAT WOULD MOVE IT", "h2"))
for i, b in enumerate([
    "<b>One unaffiliated live-engine reproduction</b> — public key, commit pin, full logs. Worth more than 900 bundles.",
    "<b>One peer-reviewed paper.</b> The KSR-83 negative result is publishable and currently invisible.",
    "<b>Enter a public benchmark as a system</b> — a number on someone else's leaderboard is exogenous validation.",
    "<b>Fix the independence field</b> — unpaid, unaffiliated, full execution log. The paid label caps the ceiling.",
    "<b>Consolidate.</b> Ten canonical bundles with a citation beat 914 with no readers.",
], 1):
    left.append(Paragraph(f"{i}.&nbsp;&nbsp;" + b, S["body"]))

# right column: 18-row table
right = []
right.append(P("TOP 18 — QUALITY-WEIGHTED COMPOSITE", "h2"))
hdr = [P("#", "th"), P("COMPANY", "th"), P("V", "th"), P("P", "th"), P("Vf", "th"),
       P("I", "th"), P("TOT/40", "th")]
data = [hdr]
cain_row_idx = None
for i, r in enumerate(rows, 1):
    v, p, vf, ind = r["scores"]
    if r["name"].startswith("CAIN"):
        cain_row_idx = i
        name = Paragraph("<b>CAIN-42 ◆</b>", S["cellb"])
    else:
        name = Paragraph(escx(r["name"]), S["cell"])
    data.append([P(str(r["balanced_rank"]), "cell"), name,
                 P(str(v), "cell"), P(str(p), "cell"), P(str(vf), "cell"),
                 P(str(ind), "cell"), P(f"<b>{round(r['balanced']*4)}</b>", "cell")])
tbl = Table(data, colWidths=[6*mm, 30*mm, 6.5*mm, 6.5*mm, 6.5*mm, 6.5*mm, 8*mm])
ts = [
    ("LINEBELOW", (0,0), (-1,0), 0.7, INK),
    ("LINEBELOW", (0,1), (-1,-1), 0.3, colors.HexColor("#eceff1")),
    ("TOPPADDING", (0,0), (-1,-1), 1.15), ("BOTTOMPADDING", (0,0), (-1,-1), 1.15),
    ("LEFTPADDING", (0,0), (-1,-1), 0.6), ("RIGHTPADDING", (0,0), (-1,-1), 0.6),
    ("ALIGN", (2,0), (-1,-1), "RIGHT"),
]
if cain_row_idx:
    ts += [("BACKGROUND", (0,cain_row_idx), (-1,cain_row_idx), ACC2),
           ("LINEABOVE", (0,cain_row_idx), (-1,cain_row_idx), 0.7, ACC),
           ("LINEBELOW", (0,cain_row_idx), (-1,cain_row_idx), 0.7, ACC)]
tbl.setStyle(TableStyle(ts))
right.append(tbl)
right.append(Spacer(1, 1.2*mm))
right.append(P("Scores 0–10, analyst judgment. Tot = sum of the four criteria (Vol, Proc, Ver, Ind), max 40. "
              "Ties broken by row order. CAIN-42's independence score is 1/10.", "small"))
right.append(Spacer(1, 2.4*mm))
right.append(P("WHAT EACH AXIS MEASURES", "h2"))
right.append(P("<b>Volume</b> — RSI-specific public artifacts, not general AI output. <b>Process</b> — does the "
               "work test the improver itself, with controls and published negatives? <b>Verifiability</b> — can "
               "an outsider re-run it (code, weights, offline verifiers)? <b>Independence</b> — peer review, "
               "third-party audit, replication, benchmark presence.", "small"))

body = Table([[left, right]], colWidths=[88*mm, 98*mm])
body.setStyle(TableStyle([
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("LEFTPADDING", (0,0), (0,0), 0), ("RIGHTPADDING", (0,0), (0,0), 5*mm),
    ("LEFTPADDING", (1,0), (1,0), 0), ("RIGHTPADDING", (1,0), (1,0), 0),
    ("TOPPADDING", (0,0), (-1,-1), 0), ("BOTTOMPADDING", (0,0), (-1,-1), 0),
]))
story.append(body)

story.append(Spacer(1, 4*mm))
story.append(P("THE CEILING IS STILL LOW — EVEN FOR THE LEADERS", "h2"))
story.append(Spacer(1, 1.4*mm))

def ceil_cell(num, lab, desc):
    t = Table([[Paragraph(num, S["statn"])],
               [Paragraph(lab, S["statl"])],
               [Paragraph(desc, S["statd"])]], colWidths=[57*mm])
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("TOPPADDING", (0,0), (-1,-1), 0), ("BOTTOMPADDING", (0,0), (-1,-1), 1.2),
    ]))
    return t

ceil = Table([[ceil_cell("32.5%", "TOP FRONTIERRSI SCORE", "Gemini 4 Neon · 27 open-ended GPU tasks"),
               ceil_cell("29.7%", "TOP RSI BENCH GAP CLOSED", "GPT-6.2 Astra · 45 AI R&amp;D tasks"),
               ceil_cell("4 / 26", "MATCHED-BUDGET IMPROVER TESTS", "Only 4 of 26 RSI studies meet this bar")]],
             colWidths=[62*mm, 62*mm, 62*mm])
ceil.setStyle(TableStyle([
    ("BOX", (0,0), (0,0), 0.5, LINE), ("BOX", (1,0), (1,0), 0.5, LINE),
    ("BOX", (2,0), (2,0), 0.5, LINE),
    ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#fbfcfc")),
    ("LEFTPADDING", (0,0), (-1,-1), 3*mm), ("RIGHTPADDING", (0,0), (-1,-1), 2.5*mm),
    ("TOPPADDING", (0,0), (-1,-1), 2.2*mm), ("BOTTOMPADDING", (0,0), (-1,-1), 2.2*mm),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
]))
story.append(ceil)
story.append(Spacer(1, 1.6*mm))
story.append(P("No public system is close to autonomous RSI: the best agent closes under a third of the gap, and "
               "most published RSI studies never run the one comparison that would show the improver improving.",
               "small"))

story.append(Spacer(1, 2*mm))
foot = ("<b>Sources.</b> FRI, <i>How Close Is Recursive Self-Improvement?</i> (Nov 2026) · arXiv 2610.27610, "
        "<i>Auditing the Product, Not the Recursion</i> (Oct 2026) · METR, <i>AI R&amp;D Acceleration at "
        "Anthropic</i> (Nov 2026) · UK AISI, <i>Technical primer</i> (Nov 2026) · FrontierRSI / Abundant AI "
        "(Dec 2026) · Scale Labs <i>RSI Bench</i> (Dec 2026) · RSI4S-Bench (Dec 2026) · AI4AI-Bench (Aug 2026) · "
        "Sakana AI, <i>Darwin Gödel Machine</i> (ICLR 2026) · Meta, <i>HyperAgents</i> (Mar 2026) · Google "
        "DeepMind, <i>AlphaEvolve</i> (PNAS 2026) · CAIN-42 records at cainstudio.online, mcpgate.online, "
        "clawx.click, GitHub <b>cainstudio</b>, Hugging Face <b>vicentenoriega/CAIN-42</b>. "
        "<b>Method.</b> Constructed index, not an official ranking. Full workbook: "
        "<i>RSI_PUBLIC_EVIDENCE_INDEX_2026-12-09.xlsx</i>. <b>Dataset digest (SHA-256):</b> "
        f"{DIGEST} — content hash, not a signature.")
ft = Table([[Paragraph(foot, S["foot"])]], colWidths=[186*mm])
ft.setStyle(TableStyle([
    ("LINEABOVE", (0,0), (-1,0), 0.5, LINE),
    ("TOPPADDING", (0,0), (-1,-1), 2*mm), ("BOTTOMPADDING", (0,0), (-1,-1), 0),
    ("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 0),
]))
story.append(ft)

doc.build(story)
print("WROTE", html_path)
print("WROTE", pdf_path)

# ---------------------------------------------------------------- XLSX
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

wb = Workbook()
wb.properties.title = "Public RSI Evidence Index — Dec 2026"
wb.properties.creator = "Prepared for CAIN-42 / FIRME AI"
wb.calculation.fullCalcOnLoad = True

FONT = "Arial"
NAVY = "14181C"; GREEN = "0F6B4A"; LGREEN = "EAF2EE"
GREY = "5A6570"; LGREY = "F2F4F5"; BORDER = "D8DEE3"
YELLOW = "FFF2CC"; BLUE_IN = "0000FF"

thin = Side(style="thin", color=BORDER)

def style_header(cell, size=10):
    cell.font = Font(name=FONT, bold=True, size=size, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor=NAVY)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def section(cell, text):
    cell.value = text
    cell.font = Font(name=FONT, bold=True, size=10, color=GREEN)
    cell.alignment = Alignment(horizontal="left", vertical="center")

# ---- Read Me
ws = wb.active
ws.title = "Read Me"
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 38
for c in "BCDEF":
    ws.column_dimensions[c].width = 17

ws.merge_cells("A1:F1")
ws["A1"] = "PUBLIC RSI EVIDENCE INDEX — DECEMBER 2026"
ws["A1"].font = Font(name=FONT, bold=True, size=18, color="FFFFFF")
ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
ws["A1"].alignment = Alignment(vertical="center", indent=1)
ws.row_dimensions[1].height = 30

ws.merge_cells("A2:F2")
ws["A2"] = "A re-weightable scoring model. Constructed index — not an official ranking."
ws["A2"].font = Font(name=FONT, italic=True, size=10, color=GREY)
ws["A2"].alignment = Alignment(indent=1)

ws["A4"] = "Purpose"
section(ws["A4"], "Purpose")
ws.merge_cells("A5:F5")
ws["A5"] = ("Ranks 18 companies by the public evidence they have published on recursive self-improvement (RSI). "
            "Scores are analyst judgments on four 0–10 axes. Change the yellow weights on the Model sheet and the "
            "rankings recalculate; the three preset lenses show how sensitive the answer is to what you value.")
ws["A5"].alignment = Alignment(wrap_text=True, vertical="top")
ws["A5"].font = Font(name=FONT, size=10)
ws.row_dimensions[5].height = 48

ws["A7"] = "How to use"
section(ws["A7"], "How to use")
for i, t in enumerate([
    "1. Go to the Model sheet. Yellow cells (B6:E9) are the weights; they must sum to 100% per column.",
    "2. Blue cells (B14:E31) are the 0–10 scores. Edit any score to see the ranking move.",
    "3. Column F/G is your custom weighting. Columns H–M are three preset lenses.",
    "4. To re-sort, select the table and use Data → Sort on the score column you care about.",
], start=8):
    ws[f"A{i}"] = t
    ws.merge_cells(f"A{i}:F{i}")
    ws[f"A{i}"].font = Font(name=FONT, size=9.5)
    ws[f"A{i}"].alignment = Alignment(wrap_text=True, vertical="top")

ws["A13"] = "CAIN-42 snapshot"
section(ws["A13"], "CAIN-42 snapshot")
for j, h in enumerate(["Lens", "CAIN rank", "Leader"], start=1):
    c = ws.cell(row=14, column=j, value=h)
    style_header(c, 9)
for i, (lab, key, leader) in enumerate([
    ("Artifact-weighted (60/20/20/0)", "I", "CAIN-42"),
    ("Balanced (25 each)", "K", "Meta / Sakana"),
    ("Independence-weighted (10/15/15/60)", "M", "Google DeepMind"),
], start=15):
    ac = ws.cell(row=i, column=1, value=lab)
    ac.font = Font(name=FONT, size=9.5)
    ac.alignment = Alignment(wrap_text=True, vertical="center")
    f = (f'=INDEX(Model!${key}$15:${key}$32,MATCH("CAIN-42 / FIRME AI",'
         f'Model!$A$15:$A$32,0))')
    c = ws.cell(row=i, column=2, value=f)
    c.font = Font(name=FONT, bold=True, size=10)
    c.alignment = Alignment(horizontal="center")
    ws.cell(row=i, column=3, value=leader).font = Font(name=FONT, size=9.5)
# stress test row
ws.cell(row=18, column=1, value="Independence-only (stress test)").font = Font(name=FONT, size=9.5)
ws.cell(row=18, column=1).alignment = Alignment(wrap_text=True, vertical="center")
ws.cell(row=18, column=2,
        value=('=RANK(INDEX(Model!$E$15:$E$32,MATCH("CAIN-42 / FIRME AI",'
               'Model!$A$15:$A$32,0)),Model!$E$15:$E$32,0)')).font = Font(name=FONT, bold=True, size=10)
ws.cell(row=18, column=2).alignment = Alignment(horizontal="center")
ws.cell(row=18, column=3, value="Google DeepMind").font = Font(name=FONT, size=9.5)

ws["A20"] = "Legend"
section(ws["A20"], "Legend")
ws["A21"] = "Yellow cells = editable weights. Blue text = analyst score (0–10). Black = formula. Green = link."
ws.merge_cells("A21:F21")
ws["A21"].font = Font(name=FONT, size=9.5)
ws["A21"].alignment = Alignment(wrap_text=True)

ws["A23"] = "Caveat"
section(ws["A23"], "Caveat")
ws.merge_cells("A24:F24")
ws["A24"] = ("There is no official ranking of companies by RSI evidence. This workbook is a transparent, "
             "re-weightable construct built from the public record as of 9 Dec 2026. FrontierRSI, RSI Bench, "
             "RSI4S-Bench and AI4AI-Bench rank models or agents, not companies. Scores are judgment, not measurement; "
             "the value is in the sensitivity, not the decimal places.")
ws["A24"].alignment = Alignment(wrap_text=True, vertical="top")
ws["A24"].font = Font(name=FONT, size=9.5)
ws.row_dimensions[24].height = 58

ws["A26"] = "Dataset digest"
section(ws["A26"], "Dataset digest")
ws.merge_cells("A27:F27")
ws["A27"] = f"SHA-256 {DIGEST}  (content hash, not a signature)"
ws["A27"].font = Font(name=FONT, size=9, color=GREY)
ws["A27"].alignment = Alignment(wrap_text=True)

# ---- Model
ms = wb.create_sheet("Model")
ms.sheet_view.showGridLines = False
widths = {"A": 27, "B": 8.5, "C": 8.5, "D": 8.5, "E": 8.5,
          "F": 9.5, "G": 9.5, "H": 9.5, "I": 9.5, "J": 9.5,
          "K": 9.5, "L": 9.5, "M": 9.5, "N": 46}
for k, v in widths.items():
    ms.column_dimensions[k].width = v

ms.merge_cells("A1:N1")
ms["A1"] = "PUBLIC RSI EVIDENCE INDEX — SCORING MODEL"
ms["A1"].font = Font(name=FONT, bold=True, size=16, color="FFFFFF")
ms["A1"].fill = PatternFill("solid", fgColor=NAVY)
ms["A1"].alignment = Alignment(vertical="center", indent=1)
ms.row_dimensions[1].height = 28

ms.merge_cells("A2:N2")
ms["A2"] = "Edit yellow weights and blue scores. Ranks recalculate automatically (full recalc on open)."
ms["A2"].font = Font(name=FONT, italic=True, size=9.5, color=GREY)
ms["A2"].alignment = Alignment(indent=1)

ms.merge_cells("A4:N4")
section(ms["A4"], "WEIGHTS — each column must sum to 100%")

whead = ["Criterion", "Custom", "Artifact-weighted", "Balanced", "Independence-weighted"]
for j, h in enumerate(whead, start=1):
    c = ms.cell(row=5, column=j, value=h)
    style_header(c, 9)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ms.row_dimensions[5].height = 32

crit = ["Volume", "Process", "Verifiability", "Independence"]
for i, name in enumerate(crit, start=6):
    ms.cell(row=i, column=1, value=name).font = Font(name=FONT, size=10, bold=True)

for j, key in zip("BCDE", ["custom", "artifact", "balanced", "independence"]):
    for i, w in enumerate(WEIGHTS[key], start=6):
        c = ms[f"{j}{i}"]
        c.value = w
        c.number_format = "0%"
        c.font = Font(name=FONT, size=10, color="7F6000")
        c.fill = PatternFill("solid", fgColor=YELLOW)
        c.alignment = Alignment(horizontal="center")
        c.border = Border(left=thin, right=thin, top=thin, bottom=thin)

ms["A10"] = "Sum"
ms["A10"].font = Font(name=FONT, bold=True, size=10)
for j in "BCDE":
    c = ms[f"{j}10"]
    c.value = f"=SUM({j}6:{j}9)"
    c.number_format = "0%"
    c.font = Font(name=FONT, bold=True, size=10)
    c.alignment = Alignment(horizontal="center")
ms["A11"] = "Check"
ms["A11"].font = Font(name=FONT, bold=True, size=10)
for j in "BCDE":
    c = ms[f"{j}11"]
    c.value = f'=IF(ABS({j}10-1)<0.000001,"OK","FIX")'
    c.font = Font(name=FONT, size=9, color=GREEN)
    c.alignment = Alignment(horizontal="center")

ms.merge_cells("A13:N13")
section(ms["A13"], "SCORES (0–10) AND RANKINGS")

headers = ["Company", "Vol", "Proc", "Verif", "Indep",
           "Custom /40", "Rank", "Artifact /40", "Rank", "Balanced /40", "Rank",
           "Indep /40", "Rank", "Note"]
for j, h in enumerate(headers, start=1):
    c = ms.cell(row=14, column=j, value=h)
    style_header(c, 8)
ms.row_dimensions[14].height = 34

start = 15
for i, r in enumerate(rows, start=start):
    v, p, vf, ind = r["scores"]
    c = ms.cell(row=i, column=1, value=r["name"])
    c.font = Font(name=FONT, size=9.5, bold=r["name"].startswith("CAIN"),
                  color=GREEN if r["name"].startswith("CAIN") else "000000")
    for j, val in enumerate([v, p, vf, ind], start=2):
        c = ms.cell(row=i, column=j, value=val)
        c.font = Font(name=FONT, size=9.5, color=BLUE_IN)
        c.alignment = Alignment(horizontal="center")
        c.border = Border(left=thin, right=thin, top=thin, bottom=thin)

    formulas = {
        6: f"=4*(B{i}*$B$6+C{i}*$B$7+D{i}*$B$8+E{i}*$B$9)",
        7: f"=RANK(F{i},$F$15:$F$32,0)+COUNTIF($F$15:F{i},F{i})-1",
        8: f"=4*(B{i}*$C$6+C{i}*$C$7+D{i}*$C$8+E{i}*$C$9)",
        9: f"=RANK(H{i},$H$15:$H$32,0)+COUNTIF($H$15:H{i},H{i})-1",
        10: f"=4*(B{i}*$D$6+C{i}*$D$7+D{i}*$D$8+E{i}*$D$9)",
        11: f"=RANK(J{i},$J$15:$J$32,0)+COUNTIF($J$15:J{i},J{i})-1",
        12: f"=4*(B{i}*$E$6+C{i}*$E$7+D{i}*$E$8+E{i}*$E$9)",
        13: f"=RANK(L{i},$L$15:$L$32,0)+COUNTIF($L$15:L{i},L{i})-1",
    }
    for j, f in formulas.items():
        c = ms.cell(row=i, column=j, value=f)
        c.font = Font(name=FONT, size=9.5, bold=(j in (7, 9, 11, 13)))
        c.number_format = "0" if j in (7, 9, 11, 13) else "0.0"
        c.alignment = Alignment(horizontal="center")

    c = ms.cell(row=i, column=14, value=r["note"])
    c.font = Font(name=FONT, size=8.5, color=GREY)
    c.alignment = Alignment(wrap_text=True, vertical="center")

    if r["name"].startswith("CAIN"):
        for j in range(1, 15):
            ms.cell(row=i, column=j).fill = PatternFill("solid", fgColor=LGREEN)

# zebra for readability (skip CAIN row)
for i in range(start, start + len(rows)):
    if ms.cell(row=i, column=1).value.startswith("CAIN"):
        continue
    if (i - start) % 2 == 1:
        for j in range(1, 15):
            if ms.cell(row=i, column=j).fill.fgColor.rgb in (None, "00000000"):
                ms.cell(row=i, column=j).fill = PatternFill("solid", fgColor=LGREY)

dv = DataValidation(type="whole", operator="between", formula1="0", formula2="10",
                    allow_blank=False, showErrorMessage=True,
                    errorTitle="Score out of range", error="Enter a whole number from 0 to 10.")
ms.add_data_validation(dv)
dv.add(f"B{start}:E{start + len(rows) - 1}")

ms.conditional_formatting.add(
    f"J{start}:J{start + len(rows) - 1}",
    ColorScaleRule(start_type="num", start_value=0, start_color="F8D7DA",
                   mid_type="num", mid_value=20, mid_color="FFF3CD",
                   end_type="num", end_value=40, end_color="D4EDDA"))

note_row = start + len(rows) + 1
ms.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=14)
ms.cell(row=note_row, column=1, value="Scores are weighted sums on a 0-40 scale (4 x the 0-10 weighted average). Change yellow weights or blue scores and every rank recalculates.").font = Font(name=FONT, italic=True, size=9, color=GREY)
ms.cell(row=note_row, column=1).alignment = Alignment(wrap_text=True, vertical="top")
ms.freeze_panes = f"B{start}"
ms.auto_filter.ref = f"A14:N{start + len(rows) - 1}"
ms.print_title_rows = "13:14"
ms.page_setup.orientation = "landscape"
ms.page_setup.fitToWidth = 1
ms.page_setup.fitToHeight = 0
ms.sheet_properties.pageSetUpPr.fitToPage = True

# ---- Sources
ss = wb.create_sheet("Sources")
ss.sheet_view.showGridLines = False
ss.column_dimensions["A"].width = 34
ss.column_dimensions["B"].width = 62
ss.column_dimensions["C"].width = 60
ss.merge_cells("A1:C1")
ss["A1"] = "SOURCES AND DEFINITIONS"
ss["A1"].font = Font(name=FONT, bold=True, size=14, color="FFFFFF")
ss["A1"].fill = PatternFill("solid", fgColor=NAVY)
ss["A1"].alignment = Alignment(vertical="center", indent=1)
ss.row_dimensions[1].height = 26

for j, h in enumerate(["Source", "What it provides", "Link"], start=1):
    c = ss.cell(row=3, column=j, value=h)
    style_header(c, 9)

SOURCES = [
    ("FRI — How Close Is RSI?", "Evidence review; OpenAI/Anthropic thresholds; METR update",
     "https://forecastingresearch.org/research/recursive-self-improvement"),
    ("arXiv 2610.27610", "Full-text audit of 114 studies (90 self-described RSI)", "https://arxiv.org/abs/2610.27610"),
    ("METR — Anthropic assessment", "Nov 2026 high-access audit; ~2x acceleration", "https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/"),
    ("METR — Economics of RSI", "Definitions and feedback-effect model", "https://metr.org/notes/2026-07-22-economics-of-recursive-self-improvement/"),
    ("UK AISI — Technical primer", "Government framing of AI R&D automation", "https://www.aisi.gov.uk/blog/technical-primer-how-ai-is-being-used-to-build-ai"),
    ("FrontierRSI (Abundant AI)", "27 GPU tasks; 14 models; top 32.5%", "https://www.frontier-rsi.org/"),
    ("Scale Labs — RSI Bench", "45 tasks; 13 models; top 29.7% gap closed", "https://labs.scale.com/blog/rsi-bench"),
    ("RSI4S-Bench (PKU)", "48 projects; L3/L4/L5; Gemini-4-Argon leads", "https://arxiv.org/abs/2612.10785"),
    ("AI4AI-Bench (Einsia/Tsinghua)", "10 training-algorithm repos; 290 cells", "https://arxiv.org/abs/2608.20318"),
    ("Sakana AI — Darwin Gödel Machine", "ICLR 2026; 20→50% SWE-bench; open code", "https://sakana.ai/dgm/"),
    ("Meta — HyperAgents", "DGM-H; editable meta-level; open code", "https://arxiv.org/abs/2603.19461"),
    ("Google DeepMind — AlphaEvolve", "Deployed self-improving coding agent; PNAS 2026", "https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms"),
    ("CAIN-42 public record", "Product, enforcement, evidence portals", "https://cainstudio.online"),
    ("CAIN-42 GitHub", "882 public repos; 4 followers", "https://github.com/cainstudio"),
    ("CAIN-42 Hugging Face", "Paper library Space; 0 likes", "https://huggingface.co/spaces/vicentenoriega/CAIN-42"),
]
for i, (a, b, c) in enumerate(SOURCES, start=4):
    ss.cell(row=i, column=1, value=a).font = Font(name=FONT, size=9.5, bold=True)
    ss.cell(row=i, column=2, value=b).font = Font(name=FONT, size=9.5)
    cc = ss.cell(row=i, column=3, value=c)
    cc.font = Font(name=FONT, size=9, color="0563C1", underline="single")
    cc.hyperlink = c
    cc.alignment = Alignment(wrap_text=True)
    for j in range(1, 4):
        ss.cell(row=i, column=j).alignment = Alignment(wrap_text=True, vertical="top")

r0 = 4 + len(SOURCES) + 1
ss.cell(row=r0, column=1, value="Axis definitions").font = Font(name=FONT, bold=True, size=11, color=GREEN)
defs = [
    ("Volume", "RSI-specific public artifacts (papers, bundles, repos, datasets, model cards) — not general AI output."),
    ("Process", "Does the work test the improver itself: matched budget, controls, reruns, published negatives?"),
    ("Verifiability", "Can an outsider re-run it: code, weights, data, offline verifiers?"),
    ("Independence", "Peer review, third-party audit, external replication, presence in public benchmarks."),
]
for i, (a, b) in enumerate(defs, start=r0 + 1):
    ss.cell(row=i, column=1, value=a).font = Font(name=FONT, size=9.5, bold=True)
    ss.merge_cells(start_row=i, start_column=2, end_row=i, end_column=3)
    cell = ss.cell(row=i, column=2, value=b)
    cell.font = Font(name=FONT, size=9.5)
    cell.alignment = Alignment(wrap_text=True, vertical="top")

xlsx_path = os.path.join(OUT, "RSI_PUBLIC_EVIDENCE_INDEX_2026-12-09.xlsx")
wb.save(xlsx_path)
print("WROTE", xlsx_path)

# ---------------------------------------------------------------- verification
print("\nPYTHON REPLICATION OF THE FORMULAS")
for key in ("artifact", "balanced", "independence"):
    print(f"{key:12s} CAIN={next(r[key+'_rank'] for r in rows if r['name'].startswith('CAIN'))}/18")
print("independence-only stress rank:",
      sorted(rows, key=lambda r: (-r['scores'][3], r['name'])).index(
          next(r for r in rows if r['name'].startswith('CAIN'))) + 1, "/18")
print("\nTop 5 balanced:")
for r in rows[:5]:
    print(f"  {r['balanced_rank']}. {r['name']} {r['balanced']:.2f}")
