# CAIN-42 RSI evidence — consolidated index (9 December 2026)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This index names every new RSI record added in this campaign, what it supports, and what it does not. The failures are listed beside the positives.

## Records

| Record | Verdict | Evidence |
|---|---|---|
| Public RSI evidence landscape | Constructed index, not an official ranking | `rsi-evidence/landscape/` — 18 companies, 4 axes; CAIN-42 #1 on artifacts, #9 balanced, #18 on independent validation |
| **MECH-1** — construction with a successor readout | `SUPPORTED_BOUNDED_CONSTRUCTION` | `rsi-evidence/mech1/REPORT.md` — +0.473/+0.460 on an unseen readout; slope null |
| **MECH-2** — process learning, 12 lineages | `BLOCKED_UNDERPOWERED` | `rsi-evidence/mech2/REPORT.md` — effect large, MDE 0.20/0.17 > 0.05 |
| **MECH-2R** — process learning, 256 lineages | `SUPPORTED_BOUNDED_PROCESS_LEARNING` | `rsi-evidence/mech2r/REPORT.md` — +0.340/+0.353; MDE 0.037/0.036; 1.0 evaluation vs 10.6 for exhaustive search |
| **MECH-3** — real-surface string construction | `CEILING_NO_SEPARATION` | `experiments/mech3/PILOT_REAL_SURFACE.json` — 32 calls, $0.0257; all arms solve |
| **MECH-4** — real-surface code repair | `NO_DISCRIMINATING_RANGE` | `experiments/mech4/PILOT_CODE_REPAIR.json` — 64 calls, $0.0426; ceiling and floor |
| **MECH-5** — HumanEval baseline | `CEILING` | `experiments/mech5/PILOT_HUMANEVAL.json` — 10/10, $0.0085 |
| **MECH-6** — real-surface MBPP library | `NO_LIBRARY_SIGNAL_UNDERPOWERED` | `experiments/mech6/PILOT_MBPP.json` — baseline 13/20 = 0.65; LIB = FROZEN = RANDOM = 8/10; 2× compute 9/10 |
| **MECH-7** — real-surface MBPP repair library | `NO_REPAIR_LIBRARY_SIGNAL_UNDERPOWERED` | `experiments/mech7/PILOT_REPAIR.json` — REPAIR 9/10, FROZEN 9/10; identical per-task outcomes |
| **MECH-8** — powered MBPP repair campaign | `BLOCKED_BY_API_BUDGET` | `experiments/mech8/BLOCKED_API_BUDGET.json` — one arm survived; API credit exhausted; not a null, not a claim |
| **SOP-3** — second-order under shared structure | `SECOND_ORDER_SUPPORTED_UNDER_SHARED_STRUCTURE` | `artifacts/sop3/` — H10 +0.201 vs 4× fixed; H4 +0.156 vs +0.002 |
| **SOP-4** — self-rewrite | `NOT_SUPPORTED` | `artifacts/sop4/` — self-rewrite beat its starting rule but not random search |
| SOP-1, SOP-2, SOP-5 | `NOT_SUPPORTED` | published failures in `artifacts/sop1`, `sop2`, `sop5` |

The corrected SOP-3 claim and its clause-by-clause audit are in `publications/SOP3_CLAIM_AUDIT.md`.

## What the record supports

- A mechanism outside the declared library can be constructed, inherited, and reused on an unseen readout — on a constructed parity substrate (MECH-1).
- The improver can learn a hidden transition rule from its own successful constructions and construct future mechanisms at one tenth of the exhaustive evaluation budget — on the same constructed substrate, powered at 256 lineages × 2 salts (MECH-2R).
- Under shared hidden structure, SOP-3's learner compounds its second-order gain and beats the best fixed improver given 4× the compute — with a **human-designed** memory rule.

## What the record does not support

- **Open-ended RSI.** Not established; not establishable on a finite substrate.
- **Compounding in the MECH line.** MECH-1's slope was null; MECH-2R's gain is a one-time learned rule retained, then flat.
- **General Level E.** SOP-3 is second-order under shared structure on a constructed domain, with a human-designed fix. SOP-4, the self-rewrite study, is `NOT_SUPPORTED`.
- **Real-surface Level E.** MECH-3/4/5 are ceiling or floor; HumanEval is 10/10. MBPP has range (0.65) but the solution library shows no signal (LIB = FROZEN = RANDOM = 8/10; 2× compute 9/10) and the pilot is underpowered.
- **Real-surface library transfer.** An accumulated library of the model's own successful MBPP solutions did not improve later tasks at n=10.
- **Real-surface repair transfer.** A one-sentence repair lesson did not change any MBPP task outcome: REPAIR 9/10, FROZEN 9/10, identical per-task results.
- **Powered real-surface repair.** MECH-8 could not be completed: the API balance reached zero after one surviving arm. The unpaired console counts (S1 REPAIR 119 vs FROZEN 121) are not a paired test and are not evidence.
- **Independent review.** All of the above is same-team; no external reviewer, no independent reproduction.

## Cost and seals

- MECH-1, MECH-2, MECH-2R: 0 model calls, $0. Sealed bundles with manifests and Merkle roots in `rsi-evidence/mech1|mech2|mech2r/`.
- MECH-3/4/5/6/7: pilots, not sealed, not evidence. 192 model calls total, **$0.1546**.
- MECH-8: powered campaign blocked by API budget; **$0.6531** spent, one arm survived. Not evidence.
- SOP-3: preregistered, sealed bundle, Merkle `271c8734e5656453ec84d1b6070e5fe87833f8e9005d61076ac060ab3eb46dce`, verifier 33/33.

## One-line position

**Bounded construction and bounded process learning are established on constructed substrates; open-ended RSI, compounding, general Level E, and real-surface Level E are not.**
