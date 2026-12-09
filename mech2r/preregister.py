"""Freeze the MECH-2 preregistration after the pilot."""
import hashlib, json, time
from pathlib import Path

H = Path(__file__).resolve().parent


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


CONTRASTS = [
    {"id": "P1_meta_vs_fixed_bacc_g6", "a": "META", "b": "FIXED", "field": "bacc", "gen": 6},
    {"id": "P2_meta_vs_random_bacc_g6", "a": "META", "b": "RANDOM", "field": "bacc", "gen": 6},
    {"id": "P3_meta_vs_fixed_success_g6", "a": "META", "b": "FIXED", "field": "success", "gen": 6},
    {"id": "P4_meta_vs_fixed_evals_g6", "a": "META", "b": "FIXED", "field": "evals", "gen": 6, "reverse": True},
    {"id": "P5_meta_evals_learning_gain", "a": "META", "b": "META", "field": "evals", "gen": 6, "baseline_gen": 3},
    {"id": "P6_meta_vs_oracle_evals_g6", "a": "META", "b": "ORACLE", "field": "evals", "gen": 6, "reverse": True},
]

prereg = {
    "schema": "cain42.mech2r.preregistration.v1",
    "study": "MECH-2R",
    "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
    "frozen_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "question": "Does the improver get better at improving: can it learn the hidden transition rule that generates the next mechanism, and use it to construct future mechanisms at a fixed budget where a fixed process fails?",
    "design": {
        "generations": 6,
        "lineages_per_salt": 256,
        "salts": {"S1": list(range(3000, 3256)), "S2": list(range(4000, 4256))},
        "pilot_seeds_excluded": list(range(6)),
        "arms": ["META", "FIXED", "RANDOM", "ORACLE"],
        "primary_metric": "balanced accuracy on family B test at generation 6",
        "sesoi": 0.05,
        "alpha": 0.05,
        "test": "two-sided paired Student-t across 12 lineages (df=11)",
        "multiple_testing": "Holm over the six contrasts within each salt",
        "verdict": "CONFIRMED needs mean paired gain > SESOI and Holm p < 0.05; a claim needs CONFIRMED on both salts",
        "power_rule": "if MDE(80%) for P1 > SESOI on either salt, the primary is BLOCKED_UNDERPOWERED",
        "api_budget_usd": 0.0,
        "model_calls": 0,
    },
    "grammar_sha256": sha(H / "GRAMMAR.json"),
    "grammar_md_sha256": sha(H / "GRAMMAR.md"),
    "code": {f: sha(H / f) for f in ("core.py", "run.py", "analyse.py")},
    "pilot_sha256": sha(H / "PILOT.json") if (H / "PILOT.json").exists() else None,
    "salt_commitments": {"S1": hashlib.sha256(b"MECH-2 S1 2026-12-09").hexdigest(),
                         "S2": hashlib.sha256(b"MECH-2 S2 2026-12-09").hexdigest()},
    "salt_note": "Deterministic seed blocks, not a public random beacon. Declared before the sealed run; no external beacon is claimed.",
    "contrasts": CONTRASTS,
    "exclusions": "none; one execution per salt; crashes before output are reported as deviations",
    "authorship": "Substrate, grammar and controls written by the AI coding session running the campaign. No mathematical novelty is claimed.",
}
(H / "PREREGISTRATION.json").write_text(json.dumps(prereg, indent=1) + "\n")
print("frozen", prereg["frozen_at_utc"], "grammar", prereg["grammar_sha256"][:16])
