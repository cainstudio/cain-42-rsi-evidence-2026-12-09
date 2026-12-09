"""MECH-2 analysis: paired contrasts, Holm, MDE, verdict. Writes ANALYSIS.json."""
import json, math
from pathlib import Path
import numpy as np
from scipy import stats as st

H = Path(__file__).resolve().parent
R = json.loads((H / "RESULTS.json").read_text())
PR = json.loads((H / "PREREGISTRATION.json").read_text())
SESOI = PR["design"]["sesoi"]
ARMS = PR["design"]["arms"]


def val(lineage, arm, field, gen):
    return float(lineage[arm][field][gen - 2])


def paired(d):
    d = np.asarray(d, float); n = len(d); m = float(d.mean()); sd = float(d.std(ddof=1))
    if sd < 1e-12:
        return {"n": n, "mean": m, "sd": 0.0, "lo": m, "hi": m,
                "t": float("inf") if m > 0 else (float("-inf") if m < 0 else 0.0),
                "p": 0.0 if abs(m) > 1e-12 else 1.0, "mde80": 0.0}
    se = sd / math.sqrt(n); t = m / se
    q = st.t.ppf(.975, n - 1); q80 = st.t.ppf(.80, n - 1)
    return {"n": n, "mean": m, "sd": sd, "lo": m - q * se, "hi": m + q * se,
            "t": float(t), "p": float(2 * st.t.sf(abs(t), n - 1)), "mde80": float((q + q80) * se)}


def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); out = [0.0] * m; prev = 0.0
    for k, i in enumerate(order):
        adj = min(1.0, (m - k) * ps[i]); adj = max(adj, prev); out[i] = adj; prev = adj
    return out


def diffs(salt, c):
    lin = salt["lineages"]
    out = []
    for s in lin:
        if c.get("baseline_gen"):
            out.append(val(lin[s], c["a"], c["field"], c["baseline_gen"]) - val(lin[s], c["a"], c["field"], c["gen"]))
        elif c.get("reverse"):
            out.append(val(lin[s], c["b"], c["field"], c["gen"]) - val(lin[s], c["a"], c["field"], c["gen"]))
        else:
            out.append(val(lin[s], c["a"], c["field"], c["gen"]) - val(lin[s], c["b"], c["field"], c["gen"]))
    return out


out = {"schema": "cain42.mech2.analysis.v1", "study": "MECH-2",
       "status_line": PR["status_line"], "sesoi": SESOI,
       "preregistration_sha256": R["preregistration_sha256"], "salts": {}, "overall": None}

for salt_name, salt in R["salts"].items():
    rows = []
    for c in PR["contrasts"]:
        s = paired(diffs(salt, c))
        rows.append({"id": c["id"], "a": c["a"], "b": c["b"], "field": c["field"],
                     "gen": c["gen"], **s})
    adj = holm([r["p"] for r in rows])
    for r, p in zip(rows, adj):
        r["p_holm"] = float(p)
        r["confirmed"] = bool(r["mean"] > SESOI and p < 0.05)
    out["salts"][salt_name] = {"rows": rows}

for salt_name, salt in R["salts"].items():
    traj = {}
    for arm in ARMS:
        traj[arm] = {
            "bacc": [round(float(np.mean([val(l, arm, "bacc", g) for l in salt["lineages"].values()])), 4) for g in range(2, 7)],
            "success": [round(float(np.mean([val(l, arm, "success", g) for l in salt["lineages"].values()])), 4) for g in range(2, 7)],
            "evals": [round(float(np.mean([val(l, arm, "evals", g) for l in salt["lineages"].values()])), 2) for g in range(2, 7)],
        }
    out["salts"][salt_name]["trajectories"] = traj


def row(salt, cid):
    return next(r for r in out["salts"][salt]["rows"] if r["id"] == cid)


p1 = [row(s, "P1_meta_vs_fixed_bacc_g6") for s in out["salts"]]
p2 = [row(s, "P2_meta_vs_random_bacc_g6") for s in out["salts"]]
p3 = [row(s, "P3_meta_vs_fixed_success_g6") for s in out["salts"]]
mde_bad = any(r["mde80"] > SESOI for r in p1)
core = all(r["confirmed"] for r in p1 + p2 + p3)
if mde_bad:
    verdict = "BLOCKED_UNDERPOWERED"
elif core:
    verdict = "SUPPORTED_BOUNDED_PROCESS_LEARNING"
elif all(r["confirmed"] for r in p1):
    verdict = "PARTIAL"
else:
    verdict = "NOT_SUPPORTED"

out["overall"] = {
    "verdict": verdict,
    "P1_P2_P3_confirmed_both_salts": core,
    "MDE80_P1": [round(r["mde80"], 4) for r in p1],
    "scope": "Bounded process learning on a constructed parity substrate: the improver learns a hidden transition rule and uses it to construct future mechanisms at a fixed budget. Not open-ended RSI, not sustained acceleration, not general Level E.",
}
(H / "ANALYSIS.json").write_text(json.dumps(out, indent=1) + "\n")

print(f"{'contrast':38s} {'salt':4s} {'mean':>8s} {'95% CI':>18s} {'p_holm':>9s}  conf")
for s in out["salts"]:
    for r in out["salts"][s]["rows"]:
        print(f"{r['id']:38s} {s:4s} {r['mean']:+8.3f} [{r['lo']:+.3f},{r['hi']:+.3f}] {r['p_holm']:9.4f}  {r['confirmed']}")
for s in out["salts"]:
    for a, v in out["salts"][s]["trajectories"].items():
        print(f"{s} {a:8s} bacc {v['bacc']} succ {v['success']} evals {v['evals']}")
print("VERDICT:", verdict, "| MDE80 P1:", out["overall"]["MDE80_P1"])
