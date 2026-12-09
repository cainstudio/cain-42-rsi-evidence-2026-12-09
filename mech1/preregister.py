"""Freeze the MECH-1 preregistration after the pilot. Writes PREREGISTRATION.json."""
import hashlib, json, time
from pathlib import Path

H = Path(__file__).resolve().parent


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


CONTRASTS = [
    {"id": "P1_construct_vs_frozen_g6", "a": "CONSTRUCT", "b": "FROZEN", "gen": 6},
    {"id": "P2_construct_vs_random_g6", "a": "CONSTRUCT", "b": "RANDOM", "gen": 6},
    {"id": "P3_construct_vs_compute_g6", "a": "CONSTRUCT", "b": "COMPUTE", "gen": 6},
    {"id": "P4_construct_vs_compute_g3", "a": "CONSTRUCT", "b": "COMPUTE", "gen": 3},
    {"id": "P5_construct_vs_frozen_g3", "a": "CONSTRUCT", "b": "FROZEN", "gen": 3},
    {"id": "P6_slope_construct_vs_compute", "a": "CONSTRUCT", "b": "COMPUTE", "gen": "slope"},
]

prereg = {
    "schema": "cain42.mech1.preregistration.v1",
    "study": "MECH-1",
    "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
    "frozen_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "question": "Can an improver construct a mechanism outside its declared library, inherit it, and use it on an unseen successor readout at equal budget, better than random construction, no construction, and compute-matched search?",
    "design": {
        "generations": 6,
        "lineages_per_salt": 12,
        "salts": {"S1": list(range(1000, 1012)), "S2": list(range(2000, 2012))},
        "pilot_seeds_excluded": list(range(6)),
        "arms": ["CONSTRUCT", "RANDOM", "FROZEN", "COMPUTE"],
        "primary_metric": "balanced accuracy on family B test",
        "sesoi": 0.05,
        "alpha": 0.05,
        "test": "two-sided paired Student-t across 12 lineages (df=11)",
        "multiple_testing": "Holm over the six contrasts within each salt",
        "verdict": "CONFIRMED needs mean paired gain > SESOI and Holm p < 0.05; a claim needs CONFIRMED on both salts",
        "power_rule": "if MDE(80%) for P1 > SESOI on either salt, the primary is BLOCKED_UNDERPOWERED",
        "api_budget_usd": 0.00,
        "model_calls": 0,
    },
    "grammar_sha256": sha(H / "GRAMMAR.json"),
    "grammar_md_sha256": sha(H / "GRAMMAR.md"),
    "code": {f: sha(H / f) for f in ("core.py", "run.py", "analyse.py")},
    "pilot_sha256": sha(H / "PILOT.json") if (H / "PILOT.json").exists() else None,
    "salt_commitments": {
        "S1": hashlib.sha256(b"MECH-1 S1 2026-12-09").hexdigest(),
        "S2": hashlib.sha256(b"MECH-1 S2 2026-12-09").hexdigest(),
    },
    "salt_note": "Deterministic seed blocks, not a public random beacon. Declared before the sealed run; no external beacon is claimed.",
    "contrasts": CONTRASTS,
    "exclusions": "none; one execution per salt; crashes before output are reported as deviations",
    "authorship": "Substrate, grammar and controls written by the AI coding session running the campaign. No mathematical novelty is claimed.",
}

(H / "PREREGISTRATION.json").write_text(json.dumps(prereg, indent=1) + "\n")
print("frozen", prereg["frozen_at_utc"])
print("grammar", prereg["grammar_sha256"][:16])
print("pilot", (prereg["pilot_sha256"] or "none")[:16])
