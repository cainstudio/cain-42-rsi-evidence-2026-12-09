# Public RSI Evidence — December 2026

Three deliverables, all built from the same 18-company, 4-axis dataset.

| File | What it is |
|---|---|
| `RSI_PUBLIC_EVIDENCE_BRIEF_2026-12-09.html` | Print-ready one-page brief (A4). Self-contained CSS, no external assets. |
| `RSI_PUBLIC_EVIDENCE_BRIEF_2026-12-09.pdf` | Same brief rendered to a single A4 PDF. |
| `RSI_PUBLIC_EVIDENCE_INDEX_2026-12-09.xlsx` | Re-weightable scoring model. Edit yellow weights / blue scores; ranks recalc. |

## The result

- **Artifact-weighted:** CAIN-42 #1 of 18.
- **Balanced:** CAIN-42 #9 of 18 (Meta and Sakana lead).
- **Independence-weighted:** CAIN-42 #15 of 18.
- **Independence-only stress test:** CAIN-42 #18 of 18.

## Method

Four 0–10 axes: Volume (RSI-specific public artifacts), Process (tests the improver,
with controls and published negatives), Verifiability (code/weights/offline verifiers),
Independence (peer review, third-party audit, replication, benchmark presence).

Scores are analyst judgment, not measurement. This is a constructed index, not an
official ranking. There is no official company ranking of RSI evidence; FrontierRSI,
RSI Bench, RSI4S-Bench and AI4AI-Bench rank models or agents.

Sources: FRI (Nov 2026), arXiv 2610.27610 (Oct 2026), METR (Nov 2026), UK AISI
(Nov 2026), FrontierRSI (Dec 2026), Scale Labs RSI Bench (Dec 2026), RSI4S-Bench
(Dec 2026), AI4AI-Bench (Aug 2026), Sakana DGM (ICLR 2026), Meta HyperAgents
(Mar 2026), Google DeepMind AlphaEvolve (PNAS 2026), CAIN-42 public records.

## Rebuilding

From this directory:

```bash
python build.py
```

Needs `openpyxl`, `reportlab` and `weasyprint`. The workbook is recalculated with
LibreOffice (`soffice`) after generation; `recalc.py` from the xlsx skill does this
and reports zero formula errors.

The HTML/PDF/XLSX in this folder are byte-identical to the copies served at
`cainstudio.online/rsi-landscape.*` and `clawx.click/rsi-landscape.*`.
