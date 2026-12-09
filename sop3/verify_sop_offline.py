#!/usr/bin/env python3
"""Standalone verifier for the SOP-1 / SOP-2 evidence bundles. Imports no CAIN code.

Usage: python3 verify_sop_offline.py [BUNDLE_DIR]

Checks: signed manifest and file hashes, Merkle root, salt commitments, preregistration hash in the
freeze record, every row's shape and budget, every hypothesis and the verdict recomputed from the rows,
and the signed hash-chained memory of the learning improver (signatures, chain, and agreement with
the LEARN rows). Engine source is withheld; this is record-level verification.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
FAILS, PASSES = [], []


def check(name, ok):
    (PASSES if ok else FAILS).append(name)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def load(n):
    return json.loads((D / n).read_text())


# ---- t distribution (Numerical Recipes incomplete beta) -------------------------------------
def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        de = d * c
        h *= de
        if abs(de - 1.0) < 3e-14:
            break
    return h


def _betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1 - x) / b


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * _betai(df / 2, 0.5, x)
    return 1 - p if t >= 0 else p


def t_ppf(q, df):
    lo, hi = -50.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def paired(xs, ys):
    n = len(xs)
    d = [a - b for a, b in zip(xs, ys)]
    m = sum(d) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in d) / (n - 1)) if n > 1 else 0.0
    se = sd / math.sqrt(n)
    df = n - 1
    if se > 0:
        t = m / se
        p = 2 * (1 - t_cdf(abs(t), df))
        half = t_ppf(0.975, df) * se
    else:
        p = 1.0 if m == 0 else 0.0
        half = 0.0
    return {"mean_diff": m, "ci95": [m - half, m + half], "p": p}


# ---- manifest ---------------------------------------------------------------------------------
man = load("MANIFEST.json")
body = {k: v for k, v in man.items() if k != "signature"}
try:
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
        bytes.fromhex(man["signature"]), canon(body))
    check("manifest_signature", True)
except Exception:
    check("manifest_signature", False)
present = True
for name, h in man["files"].items():
    p = D / name
    if not p.exists() or sha(p.read_bytes()) != h:
        present = False
check("manifest_files_match", present)
leaves = sorted(man["files"].items())
level = [sha(f"{n}:{h}".encode()) for n, h in leaves]
while len(level) > 1:
    level = [sha((level[i] + (level[i + 1] if i + 1 < len(level) else level[i])).encode())
             for i in range(0, len(level), 2)]
root = level[0] if level else ""
check("merkle_root", root == man["merkle_root"] == (D / "MERKLE_ROOT.txt").read_text().strip())

study = man["study"]
P = study.replace("-", "")  # SOP1 / SOP2
pre, frz = load(f"{P}_PREREGISTRATION.json"), load(f"{P}_FREEZE.json")
rep, rows, mem = load(f"{P}_REPORT.json"), load(f"{P}_ROWS.json"), load(f"{P}_MEMORY.json")
sel = load(f"{P}_DEV_SELECTION.json")["selection"]
salts = load(f"{P}_SALTS_REVEALED.json")["salts"]
check("prereg_hash_in_freeze", sha((D / f"{P}_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
check("salt_commitments", [sha(s.encode()) for s in salts] == pre["salt_commitments"])

T = pre["tasks_per_world"]
LATE = (8, T)
G1, GL = (0, 8), (T - 8, T)
B = pre["budget_evals_per_task"]
SESOI = pre["sesoi"]
FAM = ("SHARED", "DRIFT", "NULL")
check("rows_shape", all(len(r["f"]) == T and len(r["evals"]) == T and all(0 <= v <= 1 for v in r["f"]) for r in rows))
mult = {"BEST_FIXED_2X": 2, "BEST_FIXED_4X": 4}
check("budget_respected", all(max(r["evals"]) <= B * mult.get(r["arm"], 1) for r in rows))
nworld = {(r["family"], r["arm"]) for r in rows}
check("worlds_per_cell", all(sum(1 for r in rows if (r["family"], r["arm"]) == k) == 80 for k in nworld))


def mean(v):
    return sum(v) / len(v)


def pw(fam, arm, sl, salt_id=None):
    return {(r["salt_id"], r["world"]): mean(r["f"][sl[0]:sl[1]]) for r in rows
            if r["family"] == fam and r["arm"] == arm and (salt_id is None or r["salt_id"] == salt_id)}


def con(fam, a, b, sl=LATE, salt_id=None):
    x, y = pw(fam, a, sl, salt_id), pw(fam, b, sl, salt_id)
    k = sorted(x)
    s = paired([x[i] for i in k], [y[i] for i in k])
    s["p1"] = s["p"] / 2 if s["mean_diff"] > 0 else 1 - s["p"] / 2
    return s


fixed = sorted({r["arm"] for r in rows if r["arm"].startswith(("blind", "probe"))})
hind = max(fixed, key=lambda n: mean(list(pw("SHARED", n, LATE).values())))
bf = {f: sel[f]["best_fixed"]["name"] for f in FAM}
sup = {"H1": ("SHARED", "LEARN", bf["SHARED"]), "H2": ("SHARED", "LEARN", "RANDLINK"),
       "H3": ("SHARED", "LEARN", "FIRST_ORDER"), "H6": ("DRIFT", "LEARN", bf["DRIFT"]),
       "H7": ("SHARED", "LEARN", hind), "H9": ("SHARED", "LEARN", "BEST_FIXED_2X")}
if "H10" in pre["hypotheses"]:
    sup["H10"] = ("SHARED", "LEARN", "BEST_FIXED_4X")
if "H11" in pre["hypotheses"]:
    sup["H11"] = ("DRIFT", "LEARN", "LEARN_V1")
check("holm_family_matches_prereg", sorted(sup) == sorted(pre["holm_family"]))
res = {h: con(*v) for h, v in sup.items()}
order = sorted(res, key=lambda h: res[h]["p1"])
run, adj = 0.0, {}
for i, h in enumerate(order):
    run = max(run, min(1.0, (len(order) - i) * res[h]["p1"]))
    adj[h] = run
got = {}
for h in sup:
    got[h] = adj[h] < 0.05 and res[h]["mean_diff"] >= SESOI
lg, fg = paired(*[[pw("SHARED", "LEARN", s)[k] for k in sorted(pw("SHARED", "LEARN", s))] for s in (GL, G1)]), \
    paired(*[[pw("SHARED", bf["SHARED"], s)[k] for k in sorted(pw("SHARED", bf["SHARED"], s))] for s in (GL, G1)])
got["H4"] = lg["mean_diff"] >= SESOI and lg["ci95"][0] > 0 and fg["mean_diff"] < SESOI
got["H5"] = con("NULL", "LEARN", bf["NULL"])["ci95"][0] > -SESOI
got["H8"] = all(con("SHARED", "LEARN", bf["SHARED"], salt_id=s)["mean_diff"] >= SESOI
                and con("SHARED", "LEARN", bf["SHARED"], salt_id=s)["ci95"][0] > 0 for s in (0, 1))
for h, v in got.items():
    check(f"{h}_recomputed_matches_report", v == rep["hypotheses"][h]["supported"])
for h in sup:
    check(f"{h}_mean_matches", abs(res[h]["mean_diff"] - rep["hypotheses"][h]["mean_diff"]) < 1e-9)
verdict = "SECOND_ORDER_SUPPORTED_UNDER_SHARED_STRUCTURE" if all(got.values()) else "NOT_SUPPORTED"
check("verdict_recomputed", verdict == rep["verdict"])
check("no_model_calls", rep.get("model_calls") == 0 and rep.get("api_usd") == 0.0)

# ---- signed memory ------------------------------------------------------------------------------
pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(mem["public_key"]))
prev, chain_ok, sig_ok = "", True, True
for e in mem["entries"]:
    b = canon(e["body"])
    if e["body"]["prev"] != prev or e["hash"] != sha(prev.encode() + b + bytes.fromhex(e["sig"])):
        chain_ok = False
    try:
        pub.verify(bytes.fromhex(e["sig"]), b)
    except Exception:
        sig_ok = False
    if e["body"].get("grants_authority") is not False or e["body"].get("executable") is not False:
        chain_ok = False
    prev = e["hash"]
check("memory_chain", chain_ok and prev == mem["head"])
check("memory_signatures", sig_ok)
learn = {(r["salt_id"], r["family"], r["world"]): r["f"] for r in rows if r["arm"] == "LEARN"}
agree = len(mem["entries"]) == len(learn) * T and all(
    learn[(e["body"]["salt_id"], e["body"]["family"], e["body"]["world"])][e["body"]["task"]] == e["body"]["f"]
    for e in mem["entries"])
check("memory_matches_learn_rows", agree)

print(json.dumps({"study": study, "passed": len(PASSES), "failed": FAILS, "verdict": rep["verdict"]}, indent=1))
print(f"{study} {'VERIFIED' if not FAILS else 'NOT VERIFIED'}: {len(PASSES)}/{len(PASSES) + len(FAILS)}")
sys.exit(1 if FAILS else 0)
