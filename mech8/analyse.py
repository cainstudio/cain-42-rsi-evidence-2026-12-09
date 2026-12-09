"""MECH-8 analysis: paired pass rates, McNemar exact, Holm, MDE, verdict."""
import json, math
from pathlib import Path
import numpy as np
from scipy import stats as st

H = Path(__file__).resolve().parent
R = json.loads((H / "RESULTS.json").read_text())
PR = json.loads((H / "PREREGISTRATION.json").read_text())
SESOI = PR["design"]["sesoi"]
START = 10
N = 140


def pairs(salt):
    a = [x["pass"] for x in salt["REPAIR"]["tasks"]][START:START + N]
    b = [x["pass"] for x in salt["FROZEN"]["tasks"]][START:START + N]
    b01 = sum(x and not y for x, y in zip(a, b))   # REPAIR only
    b10 = sum(y and not x for x, y in zip(a, b))   # FROZEN only
    return a, b, b01, b10


def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); out = [0.0] * m; prev = 0.0
    for k, i in enumerate(order):
        adj = min(1.0, (m - k) * ps[i]); adj = max(adj, prev); out[i] = adj; prev = adj
    return out


out = {"schema": "cain42.mech8.analysis.v1", "study": "MECH-8",
       "status_line": PR["status_line"], "sesoi": SESOI, "salts": {}, "overall": None}

for salt_name, salt in R["salts"].items():
    a, b, b01, b10 = pairs(salt)
    diff = (b01 - b10) / N
    discord = b01 + b10
    p = float(st.binomtest(b01, discord, 0.5, alternative="greater").pvalue) if discord else 1.0
    se = math.sqrt(max(discord / N - diff ** 2, 0) / N) if N else 0.0
    mde = (st.norm.ppf(.975) + st.norm.ppf(.8)) * se
    out["salts"][salt_name] = {
        "n": N, "repair_pass": int(sum(a)), "frozen_pass": int(sum(b)),
        "b01_repair_only": b01, "b10_frozen_only": b10, "diff": diff,
        "p": p, "mde80": mde,
        "repair_rate": sum(a) / N, "frozen_rate": sum(b) / N,
    }

ps = [out["salts"][s]["p"] for s in out["salts"]]
adj = holm(ps)
for s, q in zip(out["salts"], adj):
    o = out["salts"][s]; o["p_holm"] = float(q)
    o["confirmed"] = bool(o["diff"] >= SESOI and q < 0.05)

conf = all(out["salts"][s]["confirmed"] for s in out["salts"])
mde_bad = any(out["salts"][s]["mde80"] > SESOI for s in out["salts"])
if mde_bad:
    verdict = "BLOCKED_UNDERPOWERED"
elif conf:
    verdict = "SUPPORTED_REAL_SURFACE_REPAIR_TRANSFER"
elif all(out["salts"][s]["diff"] < SESOI for s in out["salts"]):
    verdict = "NOT_SUPPORTED"
else:
    verdict = "PARTIAL"

out["overall"] = {
    "verdict": verdict,
    "scope": "Powered real-surface test of a one-sentence repair library on MBPP. Not open-ended RSI, not Level E, not AGI.",
    "confirmed_both_salts": conf,
}
(H / "ANALYSIS.json").write_text(json.dumps(out, indent=1) + "\n")

print(f"{'salt':4s} {'REPAIR':>7s} {'FROZEN':>7s} {'b01':>4s} {'b10':>4s} {'diff':>7s} {'p_holm':>8s} {'MDE':>6s}")
for s, o in out["salts"].items():
    print(f"{s:4s} {o['repair_pass']:7d} {o['frozen_pass']:7d} {o['b01_repair_only']:4d} {o['b10_frozen_only']:4d} {o['diff']:+7.3f} {o['p_holm']:8.4f} {o['mde80']:6.3f}")
print("VERDICT:", verdict)
