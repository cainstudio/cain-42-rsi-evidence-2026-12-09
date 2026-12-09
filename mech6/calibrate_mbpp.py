"""MECH-6 calibration: baseline pass rate on 20 MBPP tasks."""
from __future__ import annotations
import json, os, re, signal, sys, time
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parents[2]
MODEL = "claude-haiku-4-5-20251001"
DATA = Path("/tmp/opencode/mbpp.jsonl")


def key():
    k = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not k:
        for line in (ROOT / ".env").read_text(errors="replace").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'"); break
    return k


def sig(code):
    m = re.search(r"def\s+(\w+)\s*\(([^)]*)\)", code)
    return (m.group(1), m.group(2)) if m else (None, None)


def prompt(row):
    name, args = sig(row["code"])
    return f"""Write a Python function named {name} with this exact signature:

def {name}({args}):

It must solve: {row['text']}

Return only the function. No prose, no test code. Imports are allowed if needed."""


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


if __name__ == "__main__":
    c = anthropic.Anthropic(api_key=key())
    rows = [json.loads(l) for l in open(DATA)]
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    tasks = rows[start:start + count]
    ok = 0; total = 0.0; t0 = time.time()
    for i, row in enumerate(tasks, 1):
        txt, cost = call(c, prompt(row)); total += cost
        good = passes(row, code_of(txt)); ok += good
        print(f"{i:02d} {row['task_id']:<8} {'PASS' if good else 'fail'}  ${cost:.5f}", flush=True)
    print(f"baseline {ok}/{len(tasks)} = {ok/len(tasks):.2f}  cost ${total:.4f}  wall {time.time()-t0:.1f}s")
