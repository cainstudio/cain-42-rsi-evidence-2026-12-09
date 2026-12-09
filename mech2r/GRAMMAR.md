# MECH-2 construction grammar (frozen before confirmatory execution)

**Status: AGI NOT ESTABLISHED · RSI EXPERIMENTAL · LEVEL E NOT ESTABLISHED.**

## The question

MECH-1 showed the improver can construct a mechanism outside its library and inherit it, but the gain was a level shift, not a better improvement process. MECH-2 asks the process question directly: **does the improver get better at improving?** Can it learn the hidden rule that generates the next mechanism, and use that knowledge to construct future mechanisms at a fixed budget where a fixed process fails?

## Domain

Ten input bits. A mechanism is a parity chain:

```
g_t = g_{t-1} XOR lit_t
lit_t = (lit_2 + (t-2)*step) mod 20
```

`step` is hidden (1, 3, 7 or 9). The improver knows `g_{t-1}` and must find `lit_t`; after two successful constructions it can infer `step` and predict the next literal.

## Families

- **Family A:** four readouts `y_j = g_t XOR r_j`, with four distinct **positive** literals. Positive children break the complement symmetry: `g_t` and `NOT g_t` cannot both be explained.
- **Family B:** an unseen fifth positive-literal readout. The mechanism is unchanged; only the readout is new.

## Arms

| Arm | Literal order | What it isolates |
|---|---|---|
| `META` | predicted next literal first, then the rest | learned transition rule |
| `FIXED` | 0..19 | static process |
| `RANDOM` | random permutation | capacity without learning |
| `ORACLE` | all 20, no budget | exhaustive upper bound |

## Budgets

- Generations 2–3: calibration, K=20 (all arms can succeed and META can learn the step).
- Generations 4–6: test, K=5.
- Success: candidate balanced accuracy on A validation ≥ 0.85.
- 12 lineages, 2 salts, SESOI 0.05, Holm over six contrasts per salt; a claim needs CONFIRMED on both salts.
- Deterministic, numpy only, zero model calls.

## What a positive result would and would not mean

It would mean the improver learned a hidden transition rule from its own construction history and used it to construct future mechanisms at one fifth of the evaluation budget — a bounded, reproducible process improvement, the closest honest thing to a Level E candidate on a constructed substrate. It would **not** establish open-ended RSI, sustained acceleration, or general Level E. A one-time drop in evaluations that is then retained is reported as learning, not compounding.
