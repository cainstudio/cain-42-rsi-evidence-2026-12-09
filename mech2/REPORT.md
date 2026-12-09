# MECH-2 — does the improver get better at improving?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Verdict: `BLOCKED_UNDERPOWERED`.** SESOI 0.05. 12 lineages, 2 salts, 6 contrasts, Holm per salt.

The preregistered primary is blocked by its own power rule: MDE(80%) for P1 is 0.200 / 0.166, above the 0.05 SESOI. The observed effect is large and significant, but at 12 lineages the design cannot rule out an effect smaller than the SESOI. That is a power failure, not a null result.

## The question

MECH-1 established construction and inheritance but its slope was null: a level shift. MECH-2 tests the process: can the improver learn the hidden rule that generates the next mechanism, and use it to construct future mechanisms at a fixed budget where a fixed process fails?

## Design

`g_t = g_{t-1} XOR lit_t`, with `lit_t` following a hidden arithmetic sequence of step 1, 3, 7 or 9. Generations 2-3 are calibration at K=20; generations 4-6 are the test at K=5. `META` learns the step from its own successful constructions and predicts the next literal; `FIXED` uses a static order; `RANDOM` shuffles; `ORACLE` searches all 20. Family B is an unseen readout. Zero model calls.

## Results

| contrast | salt | mean gain | 95% CI | Holm p | status |
|---|---|---:|---|---:|---|
| P1_meta_vs_fixed_bacc_g6 | S1 | +0.305 | [+0.162, +0.448] | 2.01e-03 | CONFIRMED |
| P2_meta_vs_random_bacc_g6 | S1 | +0.270 | [+0.118, +0.422] | 3.50e-03 | CONFIRMED |
| P3_meta_vs_fixed_success_g6 | S1 | +0.917 | [+0.733, +1.100] | 1.42e-06 | CONFIRMED |
| P4_meta_vs_fixed_evals_g6 | S1 | +3.917 | [+3.733, +4.100] | 2.97e-13 | CONFIRMED |
| P5_meta_evals_learning_gain | S1 | +7.500 | [+3.477, +11.523] | 3.50e-03 | CONFIRMED |
| P6_meta_vs_oracle_evals_g6 | S1 | +10.000 | [+6.226, +13.774] | 4.55e-04 | CONFIRMED |
| P1_meta_vs_fixed_bacc_g6 | S2 | +0.395 | [+0.276, +0.514] | 5.98e-05 | CONFIRMED |
| P2_meta_vs_random_bacc_g6 | S2 | +0.393 | [+0.275, +0.511] | 5.98e-05 | CONFIRMED |
| P3_meta_vs_fixed_success_g6 | S2 | +1.000 | [+1.000, +1.000] | 0.00e+00 | CONFIRMED |
| P4_meta_vs_fixed_evals_g6 | S2 | +4.000 | [+4.000, +4.000] | 0.00e+00 | CONFIRMED |
| P5_meta_evals_learning_gain | S2 | +11.000 | [+6.071, +15.929] | 9.26e-04 | CONFIRMED |
| P6_meta_vs_oracle_evals_g6 | S2 | +6.667 | [+3.598, +9.736] | 9.26e-04 | CONFIRMED |

## Trajectories

| salt | arm | B g2 | B g3 | B g4 | B g5 | B g6 | evals g2 | g3 | g4 | g5 | g6 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S1 | META | 0.964 | 0.970 | 0.968 | 0.971 | 0.971 | 11.00 | 8.50 | 1.00 | 1.00 | 1.00 |
| S1 | FIXED | 0.964 | 0.970 | 0.765 | 0.532 | 0.666 | 11.00 | 8.50 | 4.50 | 5.00 | 4.92 |
| S1 | RANDOM | 0.964 | 0.970 | 0.684 | 0.571 | 0.701 | 11.25 | 9.17 | 4.33 | 4.92 | 5.00 |
| S1 | ORACLE | 0.964 | 0.970 | 0.968 | 0.971 | 0.971 | 11.00 | 8.50 | 9.33 | 11.83 | 11.00 |
| S2 | META | 0.970 | 0.969 | 0.973 | 0.967 | 0.972 | 14.00 | 12.00 | 1.00 | 1.00 | 1.00 |
| S2 | FIXED | 0.970 | 0.969 | 0.691 | 0.765 | 0.577 | 14.00 | 12.00 | 4.58 | 5.00 | 5.00 |
| S2 | RANDOM | 0.970 | 0.969 | 0.662 | 0.726 | 0.579 | 11.33 | 8.08 | 5.00 | 5.00 | 4.75 |
| S2 | ORACLE | 0.970 | 0.969 | 0.973 | 0.967 | 0.972 | 14.00 | 12.00 | 10.00 | 11.33 | 7.67 |

## What the data says

- `META` learns the step after calibration and constructs the next mechanism in **1.0 evaluation** on both salts.
- `FIXED` and `RANDOM` fail at the same K=5 budget from generation 4; their successor accuracy falls to ~0.5-0.7.
- `ORACLE` reaches the same accuracy but needs 7.7-11.8 evaluations.
- The efficiency gain is real and large (P3-P6 all confirmed). The preregistered primary (P1, successor accuracy at 12 lineages) is `BLOCKED_UNDERPOWERED`.

## What it does not establish

- No open-ended RSI, no sustained acceleration, no general Level E.
- A one-time learned transition that is then retained is learning, not compounding.
- Constructed parity substrate; same team; no external reviewer.

## Reproduce

```bash
python3 -I verify_mech2_offline.py .
```
