"""MECH-2 core: does the improver get better at improving?

A hidden arithmetic sequence of literals generates the next mechanism:
  g_t = g_{t-1} XOR lit_t,  lit_t = (lit_2 + (t-2)*step) mod 20.
The improver does not know `step`. It must learn it from past successful
constructions and use it to construct future mechanisms under a fixed budget.

Arms:
  META    learns the literal transition and predicts the next literal
  FIXED   static literal order 0..19
  RANDOM  random order
  ORACLE  full search (no budget), upper bound

Generations 2-3 are calibration (full budget, all arms can succeed). The test
phase is generations 4-6 at K=5 evaluations. Family B is an unseen readout.

Deterministic, numpy only, no model calls.
"""
from __future__ import annotations
import hashlib
import numpy as np

BITS = 10
N = 1 << BITS
LITS = [(b, s) for b in range(BITS) for s in (1, -1)]
POS = list(range(0, len(LITS), 2))   # positive literals: break the complement symmetry
NOISE = 0.03
A_TRAIN, A_VAL, B_DEV, B_TEST = 160, 80, 64, 240
A_READOUTS = 4
K_TEST = 5
SESOI = 0.05


def rng(*k):
    h = hashlib.sha256("|".join(map(str, k)).encode()).digest()
    return np.random.Generator(np.random.PCG64(int.from_bytes(h[:8], "big")))


X = np.stack([(np.arange(N, dtype=np.uint16) >> b) & 1 for b in range(BITS)], axis=1).astype(np.uint8)
LITV = np.stack([(X[:, b].astype(bool) if s > 0 else ~X[:, b].astype(bool)) for b, s in LITS])


def base_features():
    feats, names = [], []
    for i, (b, s) in enumerate(LITS):
        feats.append(LITV[i]); names.append(f"lit{b}{'+' if s > 0 else '-'}")
    for i in range(BITS):
        for j in range(i + 1, BITS):
            feats.append(X[:, i] ^ X[:, j]); names.append(f"xor{i},{j}")
    feats.append(np.zeros(N, bool)); names.append("const0")
    return np.stack(feats), names


BASE, BASE_NAMES = base_features()
BASE = BASE.astype(bool)
N_BASE = len(BASE)


def hidden(seed):
    r = rng("hidden", seed)
    a, b = r.choice(len(LITS), 2, replace=False)
    g1 = LITV[a] ^ LITV[b]
    lit2 = int(r.integers(0, len(LITS)))
    step = int(r.choice([1, 3, 7, 9]))
    return g1, lit2, step, [int(a), int(b)]


def true_g(seed, t):
    g1, lit2, step, _ = hidden(seed)
    g = g1
    used = []
    for k in range(2, t + 1):
        l = (lit2 + (k - 2) * step) % len(LITS)
        used.append(l)
        g = g ^ LITV[l]
    return g, used


def readouts(seed, t):
    return [int(x) for x in rng("readouts", seed, t).choice(POS, A_READOUTS, replace=False)]


def a_labels(seed, t, j):
    g, _ = true_g(seed, t)
    y = (g ^ LITV[readouts(seed, t)[j]]).astype(np.uint8)
    return y ^ (rng("noise", seed, t, "A", j).random(N) < NOISE).astype(np.uint8)


def b_labels(seed, t):
    g, used = true_g(seed, t)
    used = set(used) | set(readouts(seed, t))
    free = [i for i in POS if i not in used]
    p = int(rng("p", seed, t).choice(free))
    y = (g ^ LITV[p]).astype(np.uint8)
    return y ^ (rng("noise", seed, t, "B").random(N) < NOISE).astype(np.uint8)


def draw(seed, t, which, split, n):
    return rng("draw", seed, t, which, split).choice(N, n, replace=False)


def bacc(pred, t):
    pred = np.asarray(pred, dtype=bool); t = np.asarray(t, dtype=bool)
    tp = (pred & t).sum(-1); fn = (~pred & t).sum(-1)
    tn = (~pred & ~t).sum(-1); fp = (pred & ~t).sum(-1)
    return 0.5 * (tp / np.maximum(tp + fn, 1) + tn / np.maximum(tn + fp, 1))


def cand_score(cand, seed, t, idx):
    Y = np.stack([a_labels(seed, t, j)[idx] for j in range(A_READOUTS)])
    p = cand[None, None, idx] ^ LITV[POS][:, None, idx]
    p = np.broadcast_to(p, (len(POS), A_READOUTS, len(idx)))
    return float(bacc(p, Y).max(axis=0).mean())


def construct(seed, t, g_prev, arm, state):
    K = 20 if t <= 3 else K_TEST
    if arm == "FIXED":
        order = list(range(len(LITS)))
    elif arm == "RANDOM":
        order = [int(x) for x in rng("order", seed, t, arm).permutation(len(LITS))]
    elif arm == "META" and state.get("step") is not None and state.get("last") is not None:
        pred = (state["last"] + state["step"]) % len(LITS)
        order = [pred] + [i for i in range(len(LITS)) if i != pred]
    else:
        order = list(range(len(LITS)))
    idx = draw(seed, t, "A", "val", A_VAL)
    best, bestl, evals = None, None, 0
    for l in order[: (None if arm == "ORACLE" else K)]:
        c = g_prev ^ LITV[l]
        s = cand_score(c, seed, t, idx)
        evals += 1
        if best is None or s > best[0]:
            best, bestl = (s, c), l
        if s >= 0.85:
            return c, l, evals, True
    return best[1], bestl, evals, False


def successor(seed, t, lib):
    y = b_labels(seed, t)
    roots = np.stack(lib)
    dev = draw(seed, t, "B", "dev", B_DEV); te = draw(seed, t, "B", "test", B_TEST)
    R = roots[:, dev]; C = LITV[POS][:, dev]
    acc = bacc(R[:, None, :] ^ C[None, :, :], y[dev])
    i, j = np.unravel_index(int(np.argmax(acc)), acc.shape)
    return float(bacc(roots[i][te] ^ LITV[POS][j][te], y[te]))


def lineage(seed, gens=6):
    g1, lit2, step, _ = hidden(seed)
    out = {}
    for arm in ("META", "FIXED", "RANDOM", "ORACLE"):
        lib = [BASE[k].copy() for k in range(N_BASE)] + [g1.copy()]
        g = g1
        state = {"last": None, "step": None}
        accs, succ, evals = [], [], []
        for t in range(2, gens + 1):
            c, l, e, ok = construct(seed, t, g, arm, state)
            if l is not None and state["last"] is not None and ok:
                state["step"] = (l - state["last"]) % len(LITS)
            if l is not None:
                state["last"] = l
            lib.append(c)
            g = c
            accs.append(successor(seed, t, lib))
            succ.append(1.0 if ok else 0.0)
            evals.append(float(e))
        out[arm] = {"bacc": accs, "success": succ, "evals": evals}
    return out
