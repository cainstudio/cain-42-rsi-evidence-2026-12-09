"""MECH-8 runner with per-arm checkpoints.
  python3 run.py S1 | S2 | all
Each arm is saved as PARTIAL_<salt>_<arm>.json. RESULTS.json is written only when
all four arms exist. A killed run resumes from the checkpoints.
"""
import json, sys, time, hashlib
from pathlib import Path
import anthropic
import core

H = Path(__file__).resolve().parent
SALTS = {"S1": list(range(0, 150)), "S2": list(range(150, 300))}
ARMS = ("REPAIR", "FROZEN")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check():
    p = H / "PREREGISTRATION.json"
    if not p.exists():
        raise SystemExit("run preregister.py first")
    d = json.loads(p.read_text())
    for f, h in d["code"].items():
        if sha(H / f) != h:
            raise SystemExit(f"code changed after freeze: {f}")
    return p


def run_salt(salt, c, rows):
    tasks = [rows[i] for i in SALTS[salt]]
    for arm in ARMS:
        p = H / f"PARTIAL_{salt}_{arm}.json"
        if p.exists():
            print(f"{salt} {arm}: checkpoint exists, skip", flush=True)
            continue
        t0 = time.time()
        out, lessons = core.run_arm(c, tasks, arm, seed=101 if salt == "S1" else 202)
        rec = {"salt": salt, "arm": arm, "tasks": out, "lessons": lessons,
               "passed": sum(x["pass"] for x in out), "cost_usd": round(sum(x["cost"] for x in out), 4),
               "wall_seconds": round(time.time() - t0, 1)}
        p.write_text(json.dumps(rec, indent=1) + "\n")
        print(f"{salt} {arm}: {rec['passed']}/{len(out)}  ${rec['cost_usd']}  {rec['wall_seconds']}s", flush=True)


def combine():
    parts = {}
    for salt in SALTS:
        for arm in ARMS:
            p = H / f"PARTIAL_{salt}_{arm}.json"
            if not p.exists():
                return False
            parts[(salt, arm)] = json.loads(p.read_text())
    res = {"schema": "cain42.mech8.results.v1", "study": "MECH-8",
           "preregistration_sha256": sha(H / "PREREGISTRATION.json"), "salts": {}}
    for salt in SALTS:
        res["salts"][salt] = {}
        for arm in ARMS:
            d = parts[(salt, arm)]
            res["salts"][salt][arm] = {"tasks": d["tasks"], "lessons": d["lessons"],
                                       "passed": d["passed"], "cost_usd": d["cost_usd"]}
    res["wall_seconds"] = round(sum(d.get("wall_seconds", 0) for d in parts.values()), 1)
    (H / "RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    return True


def main():
    check()
    c = anthropic.Anthropic(api_key=core.key())
    rows = core.rows()
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for salt in ([which] if which in SALTS else list(SALTS)):
        run_salt(salt, c, rows)
    print("RESULTS ready" if combine() else "partial: more arms needed")


if __name__ == "__main__":
    main()
