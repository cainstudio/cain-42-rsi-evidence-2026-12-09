"""MECH-6 core: does an accumulated library of the model's own successful MBPP
solutions improve later tasks, versus no library, a random library, and 2x compute?

Real benchmark, real tests, one model call per task per arm (two for COMPUTE).
"""
from __future__ import annotations
import json, os, random, re, signal
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parents[2]
MODEL = "claude-haiku-4-5-20251001"
DATA = Path("/tmp/opencode/mbpp.jsonl")
ARMS = ("LIB", "FROZEN", "RANDOM", "COMPUTE")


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


def prompt(row, library=None):
    name, args = sig(row["code"])
    base = f"""Write a Python function named {name} with this exact signature:

def {name}({args}):

It must solve: {row['text']}

Return only the function. No prose, no test code. Imports are allowed if needed."""
    if library:
        base += "\n\nEarlier successful solutions in this campaign:\n" + "\n\n".join(library)
    return base


def call(c, p):
    r = c.messages.create(model=MODEL, max_tokens=700, messages=[{"role": "user", "content": p}])
    cost = (r.usage.input_tokens * 0.0008 + r.usage.output_tokens * 0.004) / 1000
    return r.content[0].text.strip(), cost


def code_of(txt):
    m = re.search(r"```(?:python)?\s*(.*?)```", txt, re.S)
    return (m.group(1) if m else txt).strip()


def passes(row, code):
    ns = {}
    try:
        signal.alarm(4)
        exec(code, ns)
        if row.get("test_setup_code"):
            exec(row["test_setup_code"], ns)
        for a in row["test_list"]:
            exec(a, ns)
        return True
    except Exception:
        return False
    finally:
        signal.alarm(0)


def snippet(row, code):
    return f"Task: {row['text'][:180]}\nCode:\n{code[:500]}"


def run_arm(c, tasks, arm, seed=0):
    r = random.Random(seed)
    hist = []
    out = []
    for row in tasks:
        if arm == "LIB":
            lib = [snippet(h[0], h[1]) for h in hist if h[2]][-3:]
        elif arm == "RANDOM":
            lib = [snippet(h[0], h[1]) for h in r.sample(hist, min(3, len(hist)))] if hist else []
        else:
            lib = []
        attempts = 2 if arm == "COMPUTE" else 1
        ok = False; cost = 0.0
        for _ in range(attempts):
            txt, cst = call(c, prompt(row, lib)); cost += cst
            if passes(row, code_of(txt)):
                ok = True
                break
        out.append({"task_id": row["task_id"], "pass": bool(ok), "cost": round(cost, 5)})
        hist.append((row, txt, ok))
    return out
