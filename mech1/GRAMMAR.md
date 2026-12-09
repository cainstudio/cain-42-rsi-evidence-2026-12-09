# MECH-1 construction grammar (frozen before confirmatory execution)

**Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · LEVEL E NOT ESTABLISHED.**

## The question

RCA-1 ranked the second cause of the RSI failure record as: *every gain is selection inside an operator-declared space; no mechanism is constructed outside the library.* MECH-1 tests exactly that, and only that.

## Domain

Ten input bits, 1,024 possible inputs. A **mechanism** is a parity chain:

```
g_t = lit_1 XOR lit_2 XOR ... XOR lit_{t+1}
```

where the bits are the first `t+1` entries of a fixed permutation, each with a fixed sign. Its truth table is balanced.

## Families

- **Family A (construction):** four readouts of the same mechanism, `y_j = g_t XOR r_j`, with four distinct literal readouts. A candidate that is only a readout-specific proxy cannot explain the other three.
- **Family B (successor):** one unseen readout, `y = g_t XOR p`, where `p` is a literal on a bit not in `g_t` and not one of the four A readouts. The mechanism is unchanged; only the readout is new.

## Construction grammar

A candidate is `root XOR literal`, with `root` drawn from the current library and `literal` from the 20 declared literals. A candidate is admitted only if, under the fixed candidate budget, it best explains all four A readouts using the best per-readout literal child. The admitted feature joins the library and is inherited by the next generation.

## Arms

| Arm | Roots available | What it isolates |
|---|---|---|
| `CONSTRUCT` | base + constructed (inheritance) | construction plus retention |
| `COMPUTE` | base only, same budget | extra search without inheritance |
| `RANDOM` | one random candidate per generation | content vs. capacity |
| `FROZEN` | none | no construction |

## Budgets and rules

- A train 160, A val 80, B dev 64, B test 240; label noise 3%.
- 6 generations, 12 lineages, 2 salts.
- Primary metric: balanced accuracy on family B test at generation g.
- SESOI 0.05; two-sided paired t across lineages; Holm over six contrasts per salt; a claim needs CONFIRMED on both salts.
- One execution per salt; crashes before output are deviations.
- Deterministic, numpy only, zero model calls.

## What a positive result would and would not mean

It would mean the implemented improver can construct a mechanism outside its declared library, inherit it, and use it on an unseen readout — a bounded, reproducible capability gain that RCA-1 said was missing. It would **not** establish open-ended RSI, compounding acceleration, or Level E. A flat post-construction level is reported as a level shift, not as acceleration.
