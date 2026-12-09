"""MECH-5 calibration: baseline pass rate of the model on HumanEval.

If the baseline is 0 or 1, the benchmark/model pair has no range and cannot measure
a process effect. One model call per problem, deterministic test execution.
"""
from __future__ import annotations
import gzip, json, os, re, signal, time
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parents[2]
MODEL = "claude-haiku-4-5-20251001"
DATA = Path("/tmp/opencode/HumanEval.jsonl.gz")


def key():
    k = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not k:
        for line in (ROOT / ".env").read_text(errors="replace").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'"); break
    return k


def load(n):
    rows = []
    with gzip.open(DATA, "rt") as f:
        for line in f:
            rows.append(json.loads(line))
    return rows[:n]


def prompt(task):
    return f"""Complete the following Python function so it passes the hidden tests.
Return only the full function, no prose, no imports beyond what is already there.

```python
{task['prompt']}
```"""


def call(c, p):
    r = c.messages.create(model=MODEL, max_tokens=700, messages=[{"role": "user", "content": p}])
    cost = (r.usage.input_tokens * 0.0008 + r.usage.output_tokens * 0.004) / 1000
    return r.content[0].text.strip(), cost


def code_of(task, txt):
    m = re.search(r"```(?:python)?\s*(.*?)```", txt, re.S)
    code = (m.group(1) if m else txt).strip()
    if "def " not in code:
        code = task["prompt"] + code
    return code


def passes(task, code):
    ns = {}
    try:
        signal.alarm(4)
        exec(code + "\n" + task["test"] + f"\ncheck({task['entry_point']})", ns)
        return True
    except Exception:
        return False
    finally:
        signal.alarm(0)


if __name__ == "__main__":
    c = anthropic.Anthropic(api_key=key())
    tasks = load(10)
    ok = 0; total = 0.0; t0 = time.time()
    for i, task in enumerate(tasks, 1):
        txt, cost = call(c, prompt(task)); total += cost
        good = passes(task, code_of(task, txt))
        ok += good
        print(f"{i:02d} {task['task_id']:<16} {'PASS' if good else 'fail'}  ${cost:.5f}", flush=True)
    print(f"baseline {ok}/{len(tasks)} = {ok/len(tasks):.2f}  cost ${total:.4f}  wall {time.time()-t0:.1f}s")
