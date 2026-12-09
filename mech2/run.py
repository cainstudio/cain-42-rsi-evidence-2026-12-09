"""MECH-2 runner.  python3 run.py pilot | python3 run.py sealed"""
import json, sys, time, hashlib
from pathlib import Path
import core

H = Path(__file__).resolve().parent
PILOT_SEEDS = list(range(6))
SALT_SEEDS = {"S1": list(range(1000, 1012)), "S2": list(range(2000, 2012))}
ARMS = ["META", "FIXED", "RANDOM", "ORACLE"]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(seeds):
    out = {}
    for s in seeds:
        out[str(s)] = core.lineage(s, 6)
        print(f"  lineage {s}: " + " ".join(f"{a}=" + ",".join(f"{x:.2f}" for x in v["bacc"]) for a, v in out[str(s)].items()), flush=True)
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "pilot"
    t0 = time.time()
    if mode == "pilot":
        res = {"schema": "cain42.mech2.pilot.v1", "study": "MECH-2", "salt": "pilotA",
               "seeds": PILOT_SEEDS, "arms": ARMS, "generations": 6, "lineages": run(PILOT_SEEDS),
               "wall_seconds": round(time.time() - t0, 2)}
        (H / "PILOT.json").write_text(json.dumps(res, indent=1) + "\n")
        print(f"PILOT written in {res['wall_seconds']}s"); return
    if mode != "sealed":
        raise SystemExit("usage: run.py pilot|sealed")
    p = H / "PREREGISTRATION.json"
    if not p.exists():
        raise SystemExit("PREREGISTRATION.json missing")
    d = json.loads(p.read_text())
    for f, h in d["code"].items():
        if sha(H / f) != h:
            raise SystemExit(f"code changed after freeze: {f}")
    if sha(H / "GRAMMAR.json") != d["grammar_sha256"]:
        raise SystemExit("grammar changed after freeze")
    res = {"schema": "cain42.mech2.results.v1", "study": "MECH-2",
           "preregistration_sha256": sha(p), "arms": ARMS, "generations": 6, "salts": {}}
    for salt, seeds in SALT_SEEDS.items():
        print(f"[{salt}] {len(seeds)} lineages")
        res["salts"][salt] = {"seeds": seeds, "lineages": run(seeds)}
    res["wall_seconds"] = round(time.time() - t0, 2)
    (H / "RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"RESULTS written in {res['wall_seconds']}s")


if __name__ == "__main__":
    main()
