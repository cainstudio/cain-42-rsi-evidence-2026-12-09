#!/usr/bin/env python3
"""MECH-1 offline verifier. stdlib only.  python3 -I verify_mech1_offline.py .
Checks every file hash, the Merkle root, the preregistration hashes, and recomputes
the headline means and verdict consistency. A record-level verifier: it proves the
bundle is internally consistent, not that the substrate is the world."""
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
files = man["files"]
check("manifest file count", man["file_count"] == len(files), str(len(files)))
for rel, h in files.items():
    p = B / rel
    check(f"hash {rel}", p.is_file() and sha(p) == h)

lines = [l for l in (B / "MANIFEST.sha256").read_text().splitlines() if l.strip()]
check("manifest.sha256 line count", len(lines) == len(files), f"{len(lines)} vs {len(files)}")
root = merkle(lines)
check("merkle root", root == (B / "MERKLE_ROOT.txt").read_text().strip(), root[:16])

pr = json.loads((B / "PREREGISTRATION.json").read_text())
for f, h in pr["code"].items():
    check(f"prereg hash {f}", sha(B / f) == h)
check("prereg grammar hash", sha(B / "GRAMMAR.json") == pr["grammar_sha256"])

R = json.loads((B / "RESULTS.json").read_text())
A = json.loads((B / "ANALYSIS.json").read_text())
SESOI = pr["design"]["sesoi"]


def series(lineage, arm):
    return [float(x) for x in lineage[arm]]


def mean(xs):
    return sum(xs) / len(xs)


def contrast(salt, c):
    lin = salt["lineages"]
    if c["gen"] == "slope":
        a = [series(lin[s], c["a"])[-1] - series(lin[s], c["a"])[2] for s in lin]
        b = [series(lin[s], c["b"])[-1] - series(lin[s], c["b"])[2] for s in lin]
    else:
        g = c["gen"] - 1
        a = [series(lin[s], c["a"])[g] for s in lin]
        b = [series(lin[s], c["b"])[g] for s in lin]
    return mean([x - y for x, y in zip(a, b)])


by_id = {c["id"]: c for c in pr["contrasts"]}
for salt_name, salt in R["salts"].items():
    for r in A["salts"][salt_name]["rows"]:
        m = contrast(salt, by_id[r["id"]])
        check(f"{salt_name} mean {r['id']}", abs(m - r["mean"]) < 1e-6, f"{m:+.4f}")
        want = (r["mean"] > SESOI and r["p_holm"] < 0.05)
        check(f"{salt_name} verdict {r['id']}", bool(r["confirmed"]) == want)

check("overall verdict present", A["overall"]["verdict"] in
      {"SUPPORTED_BOUNDED_CONSTRUCTION", "PARTIAL", "NOT_SUPPORTED", "BLOCKED_UNDERPOWERED"},
      A["overall"]["verdict"])
check("zero model calls", pr["design"]["model_calls"] == 0)
check("scope is bounded", "Not open-ended" in A["overall"]["scope"])

print("\nRESULT:", "PASS" if OK else "FAIL")
print("NOTE: record-level integrity only; no external anchor, no independent re-execution.")
raise SystemExit(0 if OK else 1)
