"""MECH-1 analysis: paired contrasts, Holm, MDE, verdict. Writes ANALYSIS.json."""
import json, math
from pathlib import Path
import numpy as np
from scipy import stats as st

H = Path(__file__).resolve().parent
R = json.loads((H / "RESULTS.json").read_text())
PR = json.loads((H / "PREREGISTRATION.json").read_text())
SESOI = PR["design"]["sesoi"]
GEN = PR["design"]["generations"]
ARMS = PR["design"]["arms"]


def series(lineage, arm):
    return np.asarray(lineage[arm], float)


def paired(a, b):
    d = np.asarray(a, float) - np.asarray(b, float)
    n = len(d); m = float(d.mean()); sd = float(d.std(ddof=1))
    if sd < 1e-12:
        return {"n": n, "mean": m, "sd": 0.0, "lo": m, "hi": m, "t": float("inf") if m else 0.0,
                "p": 0.0 if m else 1.0, "mde80": 0.0}
    se = sd / math.sqrt(n); t = m / se
    q = st.t.ppf(.975, n - 1); q80 = st.t.ppf(.80, n - 1)
    return {"n": n, "mean": m, "sd": sd, "lo": m - q * se, "hi": m + q * se,
            "t": float(t), "p": float(2 * st.t.sf(abs(t), n - 1)),
            "mde80": float((q + q80) * se)}


def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); out = [0.0] * m; prev = 0.0
    for k, i in enumerate(order):
        adj = min(1.0, (m - k) * ps[i]); adj = max(adj, prev); out[i] = adj; prev = adj
    return out


def contrast_values(salt, c):
    lin = salt["lineages"]
    if c["gen"] == "slope":
        a = [series(lin[s], c["a"])[-1] - series(lin[s], c["a"])[2] for s in lin]
        b = [series(lin[s], c["b"])[-1] - series(lin[s], c["b"])[2] for s in lin]
    else:
        g = c["gen"] - 1
        a = [series(lin[s], c["a"])[g] for s in lin]
        b = [series(lin[s], c["b"])[g] for s in lin]
    return a, b


out = {"schema": "cain42.mech1.analysis.v1", "study": "MECH-1",
       "status_line": PR["status_line"], "sesoi": SESOI,
       "preregistration_sha256": json.loads((H / "RESULTS.json").read_text())["preregistration_sha256"],
       "salts": {}, "overall": None}

for salt_name, salt in R["salts"].items():
    rows = []
    for c in PR["contrasts"]:
        a, b = contrast_values(salt, c); s = paired(a, b)
        rows.append({"id": c["id"], "a": c["a"], "b": c["b"], "gen": c["gen"], **s})
    adj = holm([r["p"] for r in rows])
    for r, p in zip(rows, adj):
        r["p_holm"] = float(p)
        r["confirmed"] = bool(r["mean"] > SESOI and p < 0.05)
    out["salts"][salt_name] = {"rows": rows}

# arm trajectories
for salt_name, salt in R["salts"].items():
    traj = {a: [] for a in ARMS}
    for g in range(GEN):
        traj_g = {a: float(np.mean([series(l, a)[g] for l in salt["lineages"].values()])) for a in ARMS}
        for a in ARMS:
            traj[a].append(round(traj_g[a], 4))
    out["salts"][salt_name]["trajectories"] = traj

# verdict
def row(salt, cid):
    return next(r for r in out["salts"][salt]["rows"] if r["id"] == cid)

p1 = [row(s, "P1_construct_vs_frozen_g6") for s in out["salts"]]
p2 = [row(s, "P2_construct_vs_random_g6") for s in out["salts"]]
p3 = [row(s, "P3_construct_vs_compute_g6") for s in out["salts"]]
mde_bad = any(r["mde80"] > SESOI for r in p1)
core_conf = all(r["confirmed"] for r in p1 + p2 + p3)
p1_conf = all(r["confirmed"] for r in p1)
if mde_bad:
    verdict = "BLOCKED_UNDERPOWERED"
elif core_conf:
    verdict = "SUPPORTED_BOUNDED_CONSTRUCTION"
elif p1_conf:
    verdict = "PARTIAL"
else:
    verdict = "NOT_SUPPORTED"

out["overall"] = {
    "verdict": verdict,
    "P1_P2_P3_confirmed_both_salts": core_conf,
    "P1_confirmed_both_salts": p1_conf,
    "MDE80_P1": [round(r["mde80"], 4) for r in p1],
    "scope": "Bounded construction and inheritance on a constructed parity substrate. Not open-ended RSI, not Level E, not acceleration.",
}
(H / "ANALYSIS.json").write_text(json.dumps(out, indent=1) + "\n")

print(f"{'contrast':34s} {'salt':4s} {'mean':>7s} {'95% CI':>17s} {'p_holm':>9s}  conf")
for s in out["salts"]:
    for r in out["salts"][s]["rows"]:
        print(f"{r['id']:34s} {s:4s} {r['mean']:+7.3f} [{r['lo']:+.3f},{r['hi']:+.3f}] {r['p_holm']:9.4f}  {r['confirmed']}")
print("trajectories")
for s in out["salts"]:
    for a, v in out["salts"][s]["trajectories"].items():
        print(f"  {s} {a:10s} " + " ".join(f"{x:.3f}" for x in v))
print("VERDICT:", verdict, "| MDE80 P1:", out["overall"]["MDE80_P1"])
