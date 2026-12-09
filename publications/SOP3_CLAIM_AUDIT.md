# SOP-3 claim audit — what the sealed record supports

**Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · THIRD-ORDER NOT TESTED.**

The proposed sentence was:

> When tasks share hidden structure, CAIN-42's improver rewrites its own search procedure and beats the strongest fixed method — including one with 4× the compute — and the gain compounds. Sealed, preregistered, failures included.

Three clauses are supported. One is not. The sentence conflates **SOP-3** (a human-designed memory rule) with **SOP-4** (self-rewrite).

## Clause by clause

| Clause | Status | Evidence |
|---|---|---|
| **When tasks share hidden structure** | **SUPPORTED** | SOP-3 `H1` LEARN vs dev-selected fixed: +0.2363, CI [0.2348, 0.2378]. `H5` NULL family: +0.00027, p=0.731 — no gain without structure. |
| **the improver rewrites its own search procedure** | **NOT SUPPORTED as stated** | SOP-3's limitation: *"The fix is human-designed … The system did not find this fix. SOP-4 tests whether the system can rewrite the rule itself."* SOP-4 verdict: **`NOT_SUPPORTED`** (self-rewrite beat its starting rule, `H1`; did **not** beat random search, `H2`). |
| **beats the strongest fixed method — including one with 4× the compute** | **SUPPORTED** | SOP-3 `H10`: LEARN 0.99979 vs `BEST_FIXED_4X` 0.79841, diff **+0.20138**, 95% CI [0.19981, 0.20295], Holm p=0. |
| **the gain compounds** | **SUPPORTED** | SOP-3 `H4`: LEARN generation 6 − generation 1 = **+0.15575**, CI [0.14841, 0.16309]; best fixed = +0.00193, p=0.354. |
| **Sealed, preregistered, failures included** | **MOSTLY SUPPORTED** | SOP-3 has a frozen preregistration, a sealed bundle (Merkle `271c8734…`), and an offline verifier at 33/33. SOP-1, 2, 4 and 5 are published failures (`NOT_SUPPORTED`). The SOP-3 limitations line *"Not sealed or published"* is stale; the bundle exists. Not externally reviewed. |

## Corrected claim

> **Under shared hidden structure, a human-designed long-run evidence memory lets the CAIN-42 learner compound its second-order gain and beat the strongest fixed improver, including one given 4× the compute (+0.201, 95% CI 0.200–0.203). The system did not invent the rule itself: self-rewrite beat its starting rule but not random search (SOP-4: NOT_SUPPORTED). Preregistered, sealed, failures included.**

Shorter, honest tagline:

> **When tasks share hidden structure, CAIN-42's learner compounds its improvement and beats a fixed improver with 4× the compute — using a human-designed memory rule, not a self-invented one.**

## What must not be published

The sentence as written says the improver **rewrote its own search procedure and** beat the strongest fixed method and compounded. That is a conjunction across two different studies. The big 4× win and the compounding are SOP-3, whose rule was written by the experimenter. The self-rewrite study is SOP-4, and its overall verdict is `NOT_SUPPORTED`. Publishing the conjunction would overstate both.

## Sources

- `artifacts/sop3/SOP3_REPORT.json` — `SECOND_ORDER_SUPPORTED_UNDER_SHARED_STRUCTURE`
- `artifacts/sop3/bundle/` — preregistration, freeze, rows, manifest, Merkle `271c8734e5656453ec84d1b6070e5fe87833f8e9005d61076ac060ab3eb46dce`, verifier 33/33
- `artifacts/sop3/SOP3_LIMITATIONS.md` — human-designed fix; constructed domain; thin H11
- `artifacts/sop4/SOP4_REPORT.json` — `NOT_SUPPORTED`
- `artifacts/sop1/SOP1_REPORT.json`, `artifacts/sop2/SOP2_REPORT.json`, `artifacts/sop5/SOP5_REPORT.json` — published failures

## Scope

Constructed deceptive two-bit trap blocks with a hidden pairing. Two salts, 80 worlds per family, zero model calls, one host. No external reviewer. This is a second-order result under shared structure, not open-ended RSI, not Level E, not AGI.
