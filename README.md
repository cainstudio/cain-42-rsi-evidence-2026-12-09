# CAIN-42 RSI evidence — 9 December 2026

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**

This repository holds the new RSI records from the 9 December 2026 campaign: the public-evidence landscape, MECH-1 through MECH-5, and the SOP-3 claim audit. Failures are listed beside the positives.

<!-- CAIN-RSI-CENSUS:BEGIN -->
## RSI census and KSR-81R re-run (11 December 2026)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

We sorted every recursive self-improvement study by what it shows (OMEGA-000002202, [signed bundle](https://clawx.click/evidence/rsi-census-2026-12-11/)):

| Result | Entries |
|---|---:|
| **Verified RSI** | **0** |
| **Partially verified RSI** (E172, IOP-2, SOP-3, SOP-6) | **4** |
| Supporting evidence (ordinary improvement) | 74 |
| Related, but not proof of RSI | 135 |
| Inconclusive | 106 |
| Failed | 92 |
| Blocked or never finished | 23 |
| Invalid | 9 |
| Duplicate (adds nothing) | 9 |
| **Total** | **452** |

FIRME AI CORPORATION classified its own studies. Rechecking 771 sealed bundles: 749 passed, 17 failed, 2 timed out, 3 were missing.

**KSR-81R re-run: REPRODUCED (reviewer-reported).** 40/40 seeds and 14/14 primary claims on a separate device, and the supplied log matches our record for all 40 seeds. The signed report is pending, so independence is not confirmed. It covers one experiment, not all of CAIN-42. [Details](https://clawx.click/ksr81r-rerun.html)

<!-- KSR81R-CORRECTION-2026-12-15:BEGIN -->
> **Correction, 15 December 2026: KSR-81R shows no second-order gain at equal compute.** Its compute-matched and larger-budget controls (P7, P8) and its compounding contrast (P13) used arms that reset their library every generation. With the library kept (KSR-143R, 40 fresh seeds, 1.001x compute), the recursive arm led by **+0.0433** (95% interval +0.0208 to +0.0659), below the study's 0.05 bar. The original files and numbers are unchanged. [Details](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/blob/main/corrections-2026-12-15/README.md#3-ksr-81r)
<!-- KSR81R-CORRECTION-2026-12-15:END -->
<!-- CAIN-RSI-CENSUS:END -->

## Records

| Record | Verdict | File |
|---|---|---|
| Public RSI evidence landscape (18 companies) | Constructed index, not an official ranking | [`landscape/RSI_PUBLIC_EVIDENCE_BRIEF_2026-12-09.pdf`](landscape/RSI_PUBLIC_EVIDENCE_BRIEF_2026-12-09.pdf) |
| **MECH-1** — construction with a successor readout | `SUPPORTED_BOUNDED_CONSTRUCTION` | [`mech1/REPORT.md`](mech1/REPORT.md) |
| **MECH-2** — process learning, 12 lineages | `BLOCKED_UNDERPOWERED` | [`mech2/REPORT.md`](mech2/REPORT.md) |
| **MECH-2R** — process learning, 256 lineages | `SUPPORTED_BOUNDED_PROCESS_LEARNING` | [`mech2r/REPORT.md`](mech2r/REPORT.md) |
| **MECH-3** — real-surface string construction | `CEILING_NO_SEPARATION` | [`mech3/PILOT_REAL_SURFACE.json`](mech3/PILOT_REAL_SURFACE.json) |
| **MECH-4** — real-surface code repair | `NO_DISCRIMINATING_RANGE` | [`mech4/PILOT_CODE_REPAIR.json`](mech4/PILOT_CODE_REPAIR.json) |
| **MECH-5** — HumanEval baseline | `CEILING` (10/10) | [`mech5/PILOT_HUMANEVAL.json`](mech5/PILOT_HUMANEVAL.json) |
| **MECH-6** — real-surface MBPP library | `NO_LIBRARY_SIGNAL_UNDERPOWERED` | [`mech6/PILOT_MBPP.json`](mech6/PILOT_MBPP.json) |
| **MECH-7** — real-surface MBPP repair library | `NO_REPAIR_LIBRARY_SIGNAL_UNDERPOWERED` | [`mech7/PILOT_REPAIR.json`](mech7/PILOT_REPAIR.json) |
| **MECH-8** — powered MBPP repair campaign | `BLOCKED_BY_API_BUDGET` | [`mech8/BLOCKED_API_BUDGET.json`](mech8/BLOCKED_API_BUDGET.json) |
| **SOP-3** — second-order under shared structure | `SECOND_ORDER_SUPPORTED_UNDER_SHARED_STRUCTURE` | [`sop3/SOP3_REPORT.json`](sop3/SOP3_REPORT.json) |
| **SOP-4** — self-rewrite | `NOT_SUPPORTED` | [`sop4/SOP4_REPORT.json`](sop4/SOP4_REPORT.json) |
| SOP-3 claim audit | Corrected claim and clause table | [`publications/SOP3_CLAIM_AUDIT.md`](publications/SOP3_CLAIM_AUDIT.md) |
| Consolidated index | This campaign, one page | [`publications/RSI_EVIDENCE_2026-12-09.md`](publications/RSI_EVIDENCE_2026-12-09.md) |

## What the record supports

- A mechanism outside the declared library can be constructed, inherited, and reused on an unseen readout — on a constructed parity substrate (MECH-1).
- The improver can learn a hidden transition rule from its own successful constructions and construct future mechanisms at one tenth of the exhaustive evaluation budget — on the same constructed substrate, powered at 256 lineages × 2 salts (MECH-2R).
- Under shared hidden structure, SOP-3's learner compounds its second-order gain and beats the best fixed improver given 4× the compute — with a **human-designed** memory rule (+0.201, 95% CI 0.200–0.203; compounding +0.156 vs +0.002).

## What the record does not support

- **Open-ended RSI.** Not established; not establishable on a finite substrate.
- **Compounding in the MECH line.** MECH-1's slope was null; MECH-2R's gain is a one-time learned rule retained, then flat.
- **General Level E.** SOP-3 is second-order under shared structure on a constructed domain, with a human-designed fix. SOP-4, the self-rewrite study, is `NOT_SUPPORTED`.
- **Real-surface Level E.** MECH-3/4/5 are ceiling or floor; HumanEval is 10/10. MBPP has range (0.65), but the solution library shows no signal (LIB = FROZEN = RANDOM = 8/10; 2× compute 9/10) and the pilot is underpowered.
- **Real-surface repair transfer.** A one-sentence repair lesson did not change any MBPP task outcome: REPAIR 9/10, FROZEN 9/10, identical per-task results.
- **Powered real-surface repair.** MECH-8 could not be completed: the API balance reached zero after one surviving arm. The unpaired console counts (S1 REPAIR 119 vs FROZEN 121) are not a paired test and are not evidence.
- **Independent review.** All of the above is same-team; no external reviewer, no independent reproduction.

## Seals and cost

- MECH-1, MECH-2, MECH-2R: 0 model calls, $0. Sealed bundles with manifests, Merkle roots and stdlib verifiers in their directories.
- MECH-3/4/5/6/7: pilots, not sealed, not evidence. 192 model calls total, **$0.1546**.
- MECH-8: powered campaign blocked by API budget; **$0.6531** spent, one arm survived. Not evidence.
- SOP-3: preregistered, sealed bundle, Merkle `271c8734e5656453ec84d1b6070e5fe87833f8e9005d61076ac060ab3eb46dce`, verifier 33/33.

## One-line position

**Bounded construction and bounded process learning are established on constructed substrates; open-ended RSI, compounding, general Level E, and real-surface Level E are not.**
