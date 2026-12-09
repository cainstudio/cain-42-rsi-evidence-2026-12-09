"""MECH-1 core: can an improver construct a mechanism outside its library, inherit it,
and use it on a successor readout at equal budget?

Substrate (declared and frozen in GRAMMAR.json):
  10 input bits. A mechanism is g_t = XOR of t+1 distinct literals, a parity chain.
  Family A has FOUR readouts of the same mechanism: y_j = g_t XOR r_j. A candidate
  mechanism that is only a readout-specific proxy fails the other three readouts.
  Family B is an unseen fifth readout: y = g_t XOR p. The successor must reuse g_t.

Construction grammar: candidate = root XOR literal, root in the current library.
  CONSTRUCT may use constructed roots (inheritance -> the chain can grow).
  COMPUTE may use only base roots (same candidate budget, no inheritance).
  RANDOM adds one random candidate. FROZEN adds nothing.

Deterministic, numpy only, no model calls.
"""
from __future__ import annotations
import hashlib
import numpy as np

BITS = 10
N = 1 << BITS
LITS = [(b, s) for b in range(BITS) for s in (1, -1)]
NOISE = 0.03
A_TRAIN, A_VAL, B_DEV, B_TEST = 160, 80, 64, 240
A_READOUTS = 4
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
    for i in range(BITS):
        for j in range(i + 1, BITS):
            feats.append((X[:, i] & X[:, j]).astype(bool)); names.append(f"and{i},{j}")
    feats.append(np.zeros(N, bool)); names.append("const0")
    feats.append(np.ones(N, bool)); names.append("const1")
    return np.stack(feats), names


BASE, BASE_NAMES = base_features()
BASE = BASE.astype(bool)
N_BASE = len(BASE)


def g_chain(seed, t):
    r = rng("chain", seed)
    perm = [int(b) for b in r.permutation(BITS)]
    signs = rng("signs", seed).integers(0, 2, BITS)
    bits = perm[:t + 1]
    idx = [2 * b + int(signs[b]) for b in bits]
    g = LITV[idx[0]].copy()
    for k in idx[1:]:
        g = g ^ LITV[k]
    return g, set(bits)


def readouts(seed, t):
    return [int(x) for x in rng("readouts", seed, t).choice(len(LITS), A_READOUTS, replace=False)]


def a_labels(seed, t, j):
    g, _ = g_chain(seed, t)
    r = readouts(seed, t)[j]
    y = (g ^ LITV[r]).astype(np.uint8)
    return y ^ (rng("noise", seed, t, "A", j).random(N) < NOISE).astype(np.uint8)


def b_labels(seed, t):
    g, bits = g_chain(seed, t)
    used = set(readouts(seed, t))
    free = [i for i, (b, _) in enumerate(LITS) if b not in bits and i not in used]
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


def fit(roots, children, y, idx):
    R = roots[:, idx]; C = children[:, idx]
    acc = bacc(R[:, None, :] ^ C[None, :, :], y[idx])
    i, j = np.unravel_index(int(np.argmax(acc)), acc.shape)
    return int(i), int(j), float(acc[i, j])


def construct(seed, t, lib, arm):
    if arm == "FROZEN":
        return None
    if arm == "RANDOM":
        r = rng("construct", seed, t, arm)
        return lib[int(r.integers(0, len(lib)))] ^ LITV[int(r.integers(0, len(LITS)))]
    roots = list(range(len(LITS)))
    if arm == "CONSTRUCT" and len(lib) > N_BASE:
        roots.append(len(lib) - 1)
    roots += list(range(len(LITS), min(len(lib), len(LITS) + 10)))
    roots = sorted({i for i in roots if i < len(lib)})
    cand = np.stack([lib[i] ^ LITV[l] for i in roots for l in range(len(LITS))])

    tr = draw(seed, t, "A", "train", A_TRAIN); va = draw(seed, t, "A", "val", A_VAL)
    Ytr = np.stack([a_labels(seed, t, j)[tr] for j in range(A_READOUTS)])
    Yva = np.stack([a_labels(seed, t, j)[va] for j in range(A_READOUTS)])

    # score(c) = mean over the four readouts of the best child on train
    pred = cand[:, None, None, tr] ^ LITV[None, :, None, tr]          # C x 20 x 1 x n
    pred = np.broadcast_to(pred, (cand.shape[0], len(LITS), A_READOUTS, len(tr)))
    acc = bacc(pred, Ytr[None, None, :, :])                             # C x 20 x tasks
    score = acc.max(axis=1).mean(axis=1)                                # best child per readout
    order = np.argsort(-score, kind="stable")[:20]

    best, bestv = 0, -1.0
    for k in order:
        pv = cand[k][None, None, va] ^ LITV[:, None, va]               # 20 x 1 x n
        pv = np.broadcast_to(pv, (len(LITS), A_READOUTS, len(va)))
        v = float(bacc(pv, Yva[None, :, :]).max(axis=0).mean())
        if v > bestv:
            best, bestv = int(k), v
    return cand[best]


def successor(seed, t, lib):
    y = b_labels(seed, t)
    roots = np.stack(lib)
    dev = draw(seed, t, "B", "dev", B_DEV); te = draw(seed, t, "B", "test", B_TEST)
    i, j, _ = fit(roots, LITV, y, dev)
    return float(bacc(roots[i][te] ^ LITV[j][te], y[te]))


def lineage(seed, gens=6):
    out = {}
    for arm in ("CONSTRUCT", "RANDOM", "FROZEN", "COMPUTE"):
        lib = [BASE[k].copy() for k in range(N_BASE)]
        accs = []
        for t in range(1, gens + 1):
            if arm == "COMPUTE":
                sub = [BASE[k].copy() for k in range(N_BASE)]
                f = construct(seed, t, sub, "CONSTRUCT")
            else:
                f = construct(seed, t, lib, arm)
            if f is not None:
                lib.append(f)
            accs.append(successor(seed, t, lib))
        out[arm] = accs
    return out
