#!/usr/bin/env python3
"""Offline check of the RSI census bundle: file hashes, signature, and every published total recomputed from its rows. No CAIN code.
It checks that the census adds up. It cannot check that each classification is the right judgment."""
import hashlib, json, sys
from collections import Counter
from pathlib import Path
d = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
J = lambda n: json.loads((d / n).read_text()); sha = lambda b: hashlib.sha256(b).hexdigest(); C = []
def ck(n, ok): C.append((n, bool(ok)))
m = J("MANIFEST.json"); sig = m.pop("signature")
have = {p.name for p in d.iterdir() if p.is_file()} - {"MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json"}
ck("file set", have == set(m["files"])); ck("file hashes", all((d / n).is_file() and sha((d / n).read_bytes()) == h for n, h in m["files"].items()))
lv = [sha(f"{n}:{h}".encode()) for n, h in sorted(m["files"].items())]
while len(lv) > 1: lv = [sha((lv[i] + (lv[i + 1] if i + 1 < len(lv) else lv[i])).encode()) for i in range(0, len(lv), 2)]
ck("merkle", lv[0] == m["merkle_root"] == (d / "MERKLE_ROOT.txt").read_text().strip())
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(m["public_key"])).verify(bytes.fromhex(sig), json.dumps(m, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()); ck("signature", True)
except Exception: ck("signature", False)
R, L, F, V, B = J("REPORT.json"), J("RSI_EVIDENCE_LEDGER.json"), J("FOLDERS.json"), J("REVERIFY.json"), J("BASELINE.json")
cl = Counter(r["classification"] for r in L["rows"]); fo = Counter(r["classification"] for r in F["rows"]); nu = Counter(r["classification"] for r in F["rows"] if r["new_unit"])
ck("ledger counts", dict(cl) == R["sealed_ledger"]["counts"] == B["counts"]); ck("ledger size, unique", len(L["rows"]) == R["sealed_ledger"]["total"] == len({r["bundle"] for r in L["rows"]}))
ck("folder counts", dict(fo) == R["folders"]["counts"]); ck("folders size, unique", len(F["rows"]) == R["folders"]["total"] == len({r["folder"] for r in F["rows"]}))
ck("no duplicate adds a unit", all(not r["new_unit"] for r in F["rows"] if r["classification"] == "DUPLICATE")); ck("no sealed bundle counted twice", all(r["sealed_bundle"] not in {x["bundle"] for x in L["rows"]} for r in F["rows"] if r["new_unit"] and r["sealed_bundle"]))
ck("combined", dict(cl + nu) == R["combined"]["counts"] and sum((cl + nu).values()) == R["combined"]["total"])
ck("verified", R["verified"] == sum(v for k, v in (cl + nu).items() if k.startswith("VERIFIED"))); ck("partially verified", R["partially_verified"] == (cl + nu)["PARTIALLY VERIFIED RSI EVIDENCE"])
ck("reverify counts", dict(Counter(r["status"] for r in V["rows"])) == R["reverify"]["counts"] and len(V["rows"]) == R["reverify"]["total"] == len({r["bundle"] for r in V["rows"]}))
ck("ledger frozen before RGN-2", sha((d / "RSI_EVIDENCE_LEDGER.json").read_bytes()) == R["ledger_sha256"]); ck("status line", R["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED")
bad = [n for n, o in C if not o]; print(f"{len(C) - len(bad)}/{len(C)} checks passed" + (f"; FAILED: {bad}" if bad else "")); sys.exit(bool(bad))
