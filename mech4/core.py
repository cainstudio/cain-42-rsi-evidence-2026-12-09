"""MECH-4 calibration pilot: real code repair with an accumulated repair library.

A buggy find_index is shown with three failing tests; the model must return a
corrected function. Hidden tests decide success. Arms differ only in context:
  LIB      the lineage's previous successful repairs
  FROZEN   no previous repairs
  RANDOM   two random earlier repairs from the lineage
  ORACLE   the reference fix (upper bound, not a claim arm)

One model call per generation per arm. Deterministic evaluator, no model grading.
"""
from __future__ import annotations
import os, random, re, signal, time
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parents[2]
MODEL = "claude-haiku-4-5-20251001"
MAX_TOKENS = 500

REF = '''def find_index(arr, x):
    lo, hi = 0, len(arr) - 1
    ans = -1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == x:
            ans = mid
            hi = mid - 1
        elif arr[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return ans
'''

COMMON = '''def find_index(arr, x):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == x:
            return mid
        if arr[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
'''
BUGS = [
    COMMON,
    COMMON.replace("mid = (lo + hi) // 2", "mid = (lo + hi + 1) // 2"),
    COMMON.replace("while lo <= hi:", "while lo < hi:"),
    COMMON.replace("return -1", "return 0"),
]

TESTS = [
    ([1, 3, 5, 7, 9], 7, 3), ([1, 3, 5, 7, 9], 1, 0), ([1, 3, 5, 7, 9], 9, 4),
    ([1, 1, 1, 1, 1], 1, 0), ([2, 2, 4, 4, 4], 2, 0), ([2, 2, 4, 4, 4], 4, 2),
    ([1, 2, 2, 2, 3], 2, 1), ([0, 0, 0, 9], 0, 0), ([5, 5, 6, 6], 6, 2),
    ([1, 1, 2, 3, 3, 3], 3, 3), ([7, 7, 7], 7, 0), ([1, 1, 1, 2], 2, 3),
]

SAFE = {"len": len, "range": range}


def key():
    k = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not k:
        for line in (ROOT / ".env").read_text(errors="replace").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'"); break
    return k


def prompt(buggy, visible, library):
    tests = "\n".join(f"  assert find_index({a!r}, {x!r}) == {e!r}" for a, x, e in visible)
    lib = ""
    if library:
        lib = "\nEarlier fixes in this campaign (reference only):\n" + "\n\n".join(library) + "\n"
    return f"""Fix this Python function so it returns the index of x in the sorted list arr, or -1.

```python
{buggy}
```

Failing tests:
{tests}
{lib}
Return only the corrected function, no prose, no imports."""


def call(client, p):
    r = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS, messages=[{"role": "user", "content": p}])
    cost = (r.usage.input_tokens * 0.0008 + r.usage.output_tokens * 0.004) / 1000
    return r.content[0].text.strip(), cost


def code_of(txt):
    m = re.search(r"```(?:python)?\s*(.*?)```", txt, re.S)
    return (m.group(1) if m else txt).strip()


def run_code(code):
    ns = {"__builtins__": SAFE}
    try:
        signal.alarm(2)
        exec(code, ns)
        f = ns.get("find_index")
        if not callable(f):
            return None
        f([1, 3, 5], 3)
        return f
    except Exception:
        return None
    finally:
        signal.alarm(0)


def grade(f):
    if f is None:
        return 0
    ok = 0
    for a, x, e in TESTS:
        try:
            if f(list(a), x) == e:
                ok += 1
        except Exception:
            pass
    return ok / len(TESTS)


def lineage(client, seed, gens=4):
    r = random.Random(seed)
    out = {}
    for arm in ("LIB", "FROZEN", "RANDOM", "ORACLE"):
        history = []
        succ = []; cost = 0.0; calls = 0
        for t in range(1, gens + 1):
            buggy = BUGS[(t - 1) % len(BUGS)]
            visible = TESTS[:3]
            if arm == "LIB":
                library = history[-2:]
            elif arm == "RANDOM":
                library = r.sample(history, min(2, len(history))) if history else []
            elif arm == "ORACLE":
                library = [REF]
            else:
                library = []
            txt, c = call(client, prompt(buggy, visible, library))
            cost += c; calls += 1
            f = run_code(code_of(txt))
            acc = grade(f)
            succ.append(1.0 if acc >= 1.0 else 0.0)
            if acc >= 1.0:
                history.append(code_of(txt))
        out[arm] = {"success": succ, "cost": round(cost, 4), "calls": calls}
    return out


if __name__ == "__main__":
    c = anthropic.Anthropic(api_key=key())
    t0 = time.time(); total = 0.0; calls = 0
    for seed in (21, 22):
        r = lineage(c, seed, 4)
        print("seed", seed, {a: v["success"] for a, v in r.items()}, "cost", round(sum(v["cost"] for v in r.values()), 4))
        total += sum(v["cost"] for v in r.values()); calls += sum(v["calls"] for v in r.values())
    print("calls", calls, "cost usd", round(total, 4), "wall", round(time.time() - t0, 1))
