# MECH-2R — powered replication: does the improver get better at improving?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Verdict: `SUPPORTED_BOUNDED_PROCESS_LEARNING`.** SESOI 0.05. 256 lineages, 2 salts, 6 contrasts, Holm per salt.

The preregistered primary is powered: MDE(80%) for P1 is 0.037 / 0.036, below the 0.05 SESOI. 256 lineages per salt.

## The question

MECH-1 established construction and inheritance but its slope was null: a level shift. MECH-2 tests the process: can the improver learn the hidden rule that generates the next mechanism, and use it to construct future mechanisms at a fixed budget where a fixed process fails?

## Design

`g_t = g_{t-1} XOR lit_t`, with `lit_t` following a hidden arithmetic sequence of step 1, 3, 7 or 9. Generations 2-3 are calibration at K=20; generations 4-6 are the test at K=5. `META` learns the step from its own successful constructions and predicts the next literal; `FIXED` uses a static order; `RANDOM` shuffles; `ORACLE` searches all 20. Family B is an unseen readout. Zero model calls.

## Results

| contrast | salt | mean gain | 95% CI | Holm p | status |
|---|---|---:|---|---:|---|
| P1_meta_vs_fixed_bacc_g6 | S1 | +0.340 | [+0.314, +0.366] | 5.95e-72 | CONFIRMED |
| P2_meta_vs_random_bacc_g6 | S1 | +0.324 | [+0.296, +0.351] | 9.72e-66 | CONFIRMED |
| P3_meta_vs_fixed_success_g6 | S1 | +0.961 | [+0.937, +0.985] | 7.16e-181 | CONFIRMED |
| P4_meta_vs_fixed_evals_g6 | S1 | +3.918 | [+3.856, +3.980] | 4.66e-229 | CONFIRMED |
| P5_meta_evals_learning_gain | S1 | +9.297 | [+8.632, +9.962] | 1.01e-77 | CONFIRMED |
| P6_meta_vs_oracle_evals_g6 | S1 | +9.609 | [+8.901, +10.318] | 2.39e-75 | CONFIRMED |
| P1_meta_vs_fixed_bacc_g6 | S2 | +0.353 | [+0.328, +0.378] | 2.90e-78 | CONFIRMED |
| P2_meta_vs_random_bacc_g6 | S2 | +0.343 | [+0.317, +0.368] | 2.03e-74 | CONFIRMED |
| P3_meta_vs_fixed_success_g6 | S2 | +0.965 | [+0.942, +0.988] | 1.05e-186 | CONFIRMED |
| P4_meta_vs_fixed_evals_g6 | S2 | +3.930 | [+3.872, +3.988] | 4.94e-237 | CONFIRMED |
| P5_meta_evals_learning_gain | S2 | +9.449 | [+8.710, +10.188] | 4.33e-71 | CONFIRMED |
| P6_meta_vs_oracle_evals_g6 | S2 | +9.590 | [+8.889, +10.290] | 3.80e-76 | CONFIRMED |

## Trajectories

| salt | arm | B g2 | B g3 | B g4 | B g5 | B g6 | evals g2 | g3 | g4 | g5 | g6 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S1 | META | 0.962 | 0.970 | 0.971 | 0.970 | 0.970 | 10.48 | 10.31 | 1.02 | 1.00 | 1.02 |
| S1 | FIXED | 0.962 | 0.970 | 0.693 | 0.666 | 0.630 | 10.48 | 10.31 | 4.61 | 4.79 | 4.93 |
| S1 | RANDOM | 0.962 | 0.970 | 0.713 | 0.673 | 0.647 | 10.13 | 10.65 | 4.53 | 4.80 | 4.88 |
| S1 | ORACLE | 0.962 | 0.970 | 0.971 | 0.970 | 0.970 | 10.48 | 10.31 | 11.09 | 10.14 | 10.62 |
| S2 | META | 0.959 | 0.970 | 0.971 | 0.970 | 0.967 | 10.95 | 10.45 | 1.00 | 1.00 | 1.00 |
| S2 | FIXED | 0.959 | 0.970 | 0.703 | 0.660 | 0.614 | 10.95 | 10.45 | 4.59 | 4.83 | 4.93 |
| S2 | RANDOM | 0.959 | 0.970 | 0.707 | 0.667 | 0.624 | 11.05 | 10.53 | 4.51 | 4.82 | 4.90 |
| S2 | ORACLE | 0.959 | 0.970 | 0.971 | 0.970 | 0.967 | 10.95 | 10.45 | 10.50 | 10.78 | 10.59 |

## What the data says

- `META` learns the step after calibration and constructs the next mechanism in **1.0 evaluation** on both salts.
- `FIXED` and `RANDOM` fail at the same K=5 budget from generation 4; their successor accuracy falls to ~0.5-0.7.
- `ORACLE` reaches the same accuracy but needs 7.7-11.8 evaluations.
- The efficiency gain is real and large (P3-P6 all confirmed). The preregistered primary (P1, successor accuracy at 12 lineages) is `SUPPORTED_BOUNDED_PROCESS_LEARNING`.

## What it does not establish

- No open-ended RSI, no sustained acceleration, no general Level E.
- A one-time learned transition that is then retained is learning, not compounding.
- Constructed parity substrate; same team; no external reviewer.

## Reproduce

```bash
python3 -I verify_mech2_offline.py .
```
