"""MECH-7 core: real-surface repair library.

The model writes a function; if it fails, it sees the failing test and tries again.
After a successful repair it writes a one-sentence lesson. Later tasks may carry the
lessons (REPAIR), none (FROZEN), random lessons (RANDOM), or extra attempts (COMPUTE).

Real MBPP tasks and tests. Deterministic evaluator; no model grading.
"""
from __future__ import annotations
import json, os, random, re, signal, time
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parents[2]
MODEL = "claude-haiku-4-5-20251001"
DATA = Path("/tmp/opencode/mbpp.jsonl")
ARMS = ("REPAIR", "FROZEN", "RANDOM", "COMPUTE")


def key():
    k = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not k:
        for line in (ROOT / ".env").read_text(errors="replace").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'"); break
    return k


def rows():
    return [json.loads(l) for l in open(DATA)]


def sig(code):
    m = re.search(r"def\s+(\w+)\s*\(([^)]*)\)", code)
    return (m.group(1), m.group(2)) if m else (None, None)


def base_prompt(row):
    name, args = sig(row["code"])
    return f"""Write a Python function named {name} with this exact signature:

def {name}({args}):

It must solve: {row['text']}

Return only the function. No prose, no test code. Imports are allowed if needed."""


def call(c, p):
    last = None
    for _ in range(3):
        try:
            r = c.messages.create(model=MODEL, max_tokens=700, messages=[{"role": "user", "content": p}])
            cost = (r.usage.input_tokens * 0.0008 + r.usage.output_tokens * 0.004) / 1000
            return r.content[0].text.strip(), cost
        except Exception as e:
            last = e
            time.sleep(2)
    raise last


def code_of(txt):
    m = re.search(r"```(?:python)?\s*(.*?)```", txt, re.S)
    return (m.group(1) if m else txt).strip()


def run_tests(row, code):
    """Return (passed, failure_text)."""
    ns = {}
    try:
        signal.alarm(4)
        exec(code, ns)
        if row.get("test_setup_code"):
            exec(row["test_setup_code"], ns)
        for a in row["test_list"]:
            try:
                exec(a, ns)
            except Exception as e:
                return False, f"{a}\n{type(e).__name__}: {e}"
        return True, ""
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"
    finally:
        signal.alarm(0)


def attempt(c, row, lessons=None, failure=None):
    p = base_prompt(row)
    if lessons:
        p += "\n\nLessons from earlier repairs (use only if relevant):\n" + "\n".join(f"- {x}" for x in lessons)
    if failure:
        p += f"\n\nYour previous attempt failed this test:\n{failure}\nFix the function. Return only the corrected function."
    txt, cost = call(c, p)
    code = code_of(txt)
    ok, fail = run_tests(row, code)
    return code, ok, fail, cost


def lesson(c, failure, code):
    p = f"""A Python repair succeeded. The failing test was:

{failure}

The corrected function is:

{code}

In one sentence, state the check or habit that would prevent this class of failure.
Output only the sentence."""
    txt, cost = call(c, p)
    return txt.strip().split("\n")[0][:240], cost


def run_arm(c, tasks, arm, seed=0):
    r = random.Random(seed)
    lessons = []
    out = []
    misses = []
    for row in tasks:
        if arm == "REPAIR":
            lib = lessons[-5:]
        elif arm == "RANDOM":
            lib = r.sample(lessons, min(3, len(lessons))) if lessons else []
        else:
            lib = []
        code, ok, fail, cost = attempt(c, row, lib)
        attempts = 1
        if not ok and arm in ("REPAIR", "FROZEN", "RANDOM"):
            code, ok, fail, c2 = attempt(c, row, lib, fail)
            cost += c2; attempts = 2
        elif not ok and arm == "COMPUTE":
            for _ in range(2):
                code, ok, fail, c2 = attempt(c, row, None, fail)
                cost += c2; attempts += 1
                if ok:
                    break
        if ok and arm == "REPAIR" and attempts == 2:
            les, c3 = lesson(c, fail, code)
            cost += c3
            if les:
                lessons.append(les)
        out.append({"task_id": row["task_id"], "pass": bool(ok), "attempts": attempts, "cost": round(cost, 5)})
        if not ok:
            misses.append(row["task_id"])
    return out, lessons
