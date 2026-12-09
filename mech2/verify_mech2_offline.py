#!/usr/bin/env python3
"""MECH-2 offline verifier. stdlib only.  python3 -I verify_mech2_offline.py ."""
import hashlib, json, sys
from pathlib import Path

B = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
OK = True


def check(name, cond, detail=""):
    global OK
    print(f"{'PASS' if cond else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")
    OK = OK and bool(cond)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(lines):
    layer = [hashlib.sha256(x.encode()).digest() for x in lines]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] + (layer[i + 1] if i + 1 < len(layer) else layer[i])).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


man = json.loads((B / "MANIFEST.json").read_text())
for rel, h in man["files"].items():
    check(f"hash {rel}", (B / rel).is_file() and sha(B / rel) == h)
lines = [l for l in (B / "MANIFEST.sha256").read_text().splitlines() if l.strip()]
check("manifest lines", len(lines) == len(man["files"]))
check("merkle root", merkle(lines) == (B / "MERKLE_ROOT.txt").read_text().strip())

pr = json.loads((B / "PREREGISTRATION.json").read_text())
for f, h in pr["code"].items():
    check(f"prereg hash {f}", sha(B / f) == h)
check("prereg grammar hash", sha(B / "GRAMMAR.json") == pr["grammar_sha256"])

R = json.loads((B / "RESULTS.json").read_text())
A = json.loads((B / "ANALYSIS.json").read_text())
SESOI = pr["design"]["sesoi"]


def val(lin, arm, field, gen):
    return float(lin[arm][field][gen - 2])


def mean(xs):
    return sum(xs) / len(xs)


def diff(salt, c):
    out = []
    for s in salt["lineages"]:
        lin = salt["lineages"][s]
        if c.get("baseline_gen"):
            out.append(val(lin, c["a"], c["field"], c["baseline_gen"]) - val(lin, c["a"], c["field"], c["gen"]))
        elif c.get("reverse"):
            out.append(val(lin, c["b"], c["field"], c["gen"]) - val(lin, c["a"], c["field"], c["gen"]))
        else:
            out.append(val(lin, c["a"], c["field"], c["gen"]) - val(lin, c["b"], c["field"], c["gen"]))
    return mean(out)


by_id = {c["id"]: c for c in pr["contrasts"]}
for salt_name, salt in R["salts"].items():
    for r in A["salts"][salt_name]["rows"]:
        m = diff(salt, by_id[r["id"]])
        check(f"{salt_name} mean {r['id']}", abs(m - r["mean"]) < 1e-6, f"{m:+.4f}")
        want = (r["mean"] > SESOI and r["p_holm"] < 0.05)
        check(f"{salt_name} verdict {r['id']}", bool(r["confirmed"]) == want)
check("overall verdict", A["overall"]["verdict"] in
      {"SUPPORTED_BOUNDED_PROCESS_LEARNING", "PARTIAL", "NOT_SUPPORTED", "BLOCKED_UNDERPOWERED"},
      A["overall"]["verdict"])
check("zero model calls", pr["design"]["model_calls"] == 0)
check("scope bounded", "Not open-ended" in A["overall"]["scope"])

print("\nRESULT:", "PASS" if OK else "FAIL")
print("NOTE: record-level integrity only; no external anchor, no independent re-execution.")
raise SystemExit(0 if OK else 1)
