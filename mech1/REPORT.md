# MECH-1 — bounded mechanism construction with a successor readout

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Verdict: `SUPPORTED_BOUNDED_CONSTRUCTION`.** SESOI 0.05. 6 generations, 12 lineages, 2 salts, 6 preregistered contrasts, Holm per salt.

## The question

RCA-1's second cause: *every gain is selection inside an operator-declared space; no mechanism is constructed outside the library.* MECH-1 tests whether an improver can construct a mechanism outside its declared library, inherit it, and use it on an unseen successor readout at equal budget — against random construction, no construction, and compute-matched search.

## Design

A mechanism is a parity chain `g_t = XOR of t+1 distinct input bits`. Family A has four readouts of the same mechanism; a readout-specific proxy fails three of them. Family B has an unseen fifth readout. `CONSTRUCT` may use constructed roots (inheritance); `COMPUTE` gets the same grammar and budget but base roots only; `RANDOM` adds one random candidate; `FROZEN` adds nothing. Deterministic, numpy only, zero model calls.

## Results

| contrast | salt | mean gain | 95% CI | Holm p | status |
|---|---|---:|---|---:|---|
| P1_construct_vs_frozen_g6 | S1 | +0.473 | [+0.452, +0.494] | 7.27e-14 | CONFIRMED |
| P2_construct_vs_random_g6 | S1 | +0.471 | [+0.451, +0.491] | 6.99e-14 | CONFIRMED |
| P3_construct_vs_compute_g6 | S1 | +0.473 | [+0.452, +0.494] | 7.27e-14 | CONFIRMED |
| P4_construct_vs_compute_g3 | S1 | +0.467 | [+0.449, +0.485] | 2.63e-14 | CONFIRMED |
| P5_construct_vs_frozen_g3 | S1 | +0.467 | [+0.449, +0.485] | 2.63e-14 | CONFIRMED |
| P6_slope_construct_vs_compute | S1 | +0.006 | [-0.024, +0.036] | 6.54e-01 | not |
| P1_construct_vs_frozen_g6 | S2 | +0.460 | [+0.450, +0.471] | 7.34e-17 | CONFIRMED |
| P2_construct_vs_random_g6 | S2 | +0.461 | [+0.451, +0.471] | 4.83e-17 | CONFIRMED |
| P3_construct_vs_compute_g6 | S2 | +0.460 | [+0.450, +0.471] | 7.34e-17 | CONFIRMED |
| P4_construct_vs_compute_g3 | S2 | +0.469 | [+0.449, +0.489] | 5.54e-14 | CONFIRMED |
| P5_construct_vs_frozen_g3 | S2 | +0.469 | [+0.449, +0.489] | 5.54e-14 | CONFIRMED |
| P6_slope_construct_vs_compute | S2 | -0.008 | [-0.029, +0.012] | 3.80e-01 | not |

## Trajectories (balanced accuracy on B test)

| salt | arm | g1 | g2 | g3 | g4 | g5 | g6 |
|---|---|---|---|---|---|---|---|
| S1 | CONSTRUCT | 0.970 | 0.964 | 0.970 | 0.968 | 0.971 | 0.971 |
| S1 | RANDOM | 0.970 | 0.504 | 0.503 | 0.506 | 0.525 | 0.501 |
| S1 | FROZEN | 0.970 | 0.504 | 0.503 | 0.505 | 0.514 | 0.498 |
| S1 | COMPUTE | 0.970 | 0.655 | 0.503 | 0.505 | 0.521 | 0.498 |
| S2 | CONSTRUCT | 0.971 | 0.970 | 0.969 | 0.974 | 0.967 | 0.972 |
| S2 | RANDOM | 0.971 | 0.521 | 0.497 | 0.498 | 0.490 | 0.512 |
| S2 | FROZEN | 0.971 | 0.500 | 0.501 | 0.498 | 0.490 | 0.512 |
| S2 | COMPUTE | 0.971 | 0.686 | 0.501 | 0.498 | 0.490 | 0.512 |

## What this establishes

- A mechanism outside the declared library can be constructed from four noisy readouts, retained, and reused on an unseen readout.
- The gain is content, not capacity: `COMPUTE` has the same candidate budget and does not get it; `RANDOM` adds capacity and does not get it.
- It appears exactly when the mechanism exceeds what the base library can express (generation 3), not before.

## What it does not establish

- **No acceleration.** The slope contrast is null (P6: +0.006 S1, -0.008 S2). The result is a level shift, not compounding.
- No open-ended RSI, no Level E, no AGI.
- Constructed substrate; no model calls; same team; no external reviewer.

## Reproduce

```bash
python3 -I verify_mech1_offline.py .
```
The verifier is stdlib-only, re-checks every file hash and the Merkle root, recomputes the headline means from `RESULTS.json`, and confirms the preregistration hashes.
