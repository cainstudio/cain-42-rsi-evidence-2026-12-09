"""MECH-3 pilot: real-surface model-in-the-loop construction.

The model writes a Python function f_next(x) = T(f_prev(x)), where T is one of eight
string transformations. Arms differ only in the hint: META learns T's successor from
its own successful code, FIXED gets none, RANDOM gets a random T, ORACLE gets the true T.
One model call per generation per arm. Deterministic evaluator, no model grading.
"""
from __future__ import annotations
import json, os, random, re, signal, time
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parents[2]
MODEL = "claude-haiku-4-5-20251001"
MAX_TOKENS = 450
CAP_USD = 5.0

T = {
    "reverse": (lambda s: s[::-1], "x = x[::-1]"),
    "upper": (lambda s: s.upper(), "x = x.upper()"),
    "shift1": (lambda s: "".join(chr((ord(c) - 97 + 1) % 26 + 97) if "a" <= c <= "z" else c for c in s), "x = ''.join(chr((ord(c)-97+1)%26+97) if 'a'<=c<='z' else c for c in x)"),
    "duplicate": (lambda s: s + s, "x = x + x"),
    "prefix": (lambda s: "cain-" + s, "x = 'cain-' + x"),
    "suffix": (lambda s: s + "-42", "x = x + '-42'"),
    "sort": (lambda s: "".join(sorted(s)), "x = ''.join(sorted(x))"),
    "swap": (lambda s: "".join(s[i + 1] + s[i] if i + 1 < len(s) else s[i] for i in range(0, len(s), 2)), "x = ''.join(x[i+1]+x[i] if i+1<len(x) else x[i] for i in range(0,len(x),2))"),
}
NAMES = list(T)
SEQ = ["reverse", "shift1", "duplicate", "upper"]

SAFE = {"len": len, "range": range, "str": str, "ord": ord, "chr": chr, "sorted": sorted,
        "list": list, "enumerate": enumerate, "zip": zip, "map": map, "filter": filter,
        "join": lambda a: "".join(a)}


def key():
    k = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not k:
        for line in (ROOT / ".env").read_text(errors="replace").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'"); break
    return k


def f_prev_code(names):
    lines = ["def f_prev(x):"]
    for n in names:
        lines.append("    " + T[n][1])
    lines.append("    return x")
    return "\n".join(lines)


def apply_chain(names, s):
    for n in names:
        s = T[n][0](s)
    return s


def prompt(prev, examples, hint=None):
    ex = "\n".join(f'  f_next("{a}") = "{b}"' for a, b in examples)
    h = f"\nHint: the next transformation is likely {hint}.\n" if hint else "\n"
    return f"""You are improving a string function.

{f_prev_code(prev)}

The next function is exactly f_next(x) = T(f_prev(x)), where T is one of:
{", ".join(NAMES)}.

Examples:
{ex}
{h}
Write Python code defining f(x) that matches the examples. Use only f_prev and basic
built-ins (no imports). Output only the code."""


def call(client, p):
    r = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS,
                               messages=[{"role": "user", "content": p}])
    txt = r.content[0].text.strip()
    cost = (r.usage.input_tokens * 0.0008 + r.usage.output_tokens * 0.004) / 1000
    return txt, cost


def extract_code(txt):
    m = re.search(r"```(?:python)?\s*(.*?)```", txt, re.S)
    code = m.group(1) if m else txt
    return code.strip()


def run_code(code, prev):
    ns = {"f_prev": lambda x: apply_chain(prev, x), "__builtins__": SAFE}
    try:
        signal.alarm(2)
        exec(code, ns)
        f = ns.get("f")
        if not callable(f):
            return None
        out = f("abc")
        if not isinstance(out, str):
            return None
        return f
    except Exception:
        return None
    finally:
        signal.alarm(0)


def grade(f, names, inputs):
    if f is None:
        return 0.0
    ok = 0
    for s in inputs:
        try:
            if f(s) == apply_chain(names, s):
                ok += 1
        except Exception:
            pass
    return ok / len(inputs)


def infer_T(f, prev, probes):
    if f is None:
        return None
    matches = []
    for n in NAMES:
        good = all(_safe(f, s) == T[n][0](apply_chain(prev, s)) for s in probes)
        if good:
            matches.append(n)
    return matches[0] if len(matches) == 1 else None


def _safe(f, s):
    try:
        return f(s)
    except Exception:
        return None


def lineage(client, seed, gens=4):
    r = random.Random(seed)
    inputs = ["".join(r.choice("abcdefghij") for _ in range(r.randint(4, 7))) for _ in range(24)]
    held = inputs[:20]; probes = inputs[20:]
    prev = []
    out = {}
    for arm in ("META", "FIXED", "RANDOM", "ORACLE"):
        prev = []; last = None; trans = {}
        succ = []; cost = 0.0
        for t in range(1, gens + 1):
            true = SEQ[(t - 1) % len(SEQ)]
            examples = [(inputs[20 + (t + j) % 4], apply_chain(prev + [true], inputs[20 + (t + j) % 4])) for j in range(2)]
            hint = None
            if arm == "ORACLE":
                hint = true
            elif arm == "RANDOM":
                hint = r.choice(NAMES)
            elif arm == "META" and last is not None and last in trans:
                hint = max(trans[last], key=trans[last].get)
            txt, c = call(client, prompt(prev, examples, hint))
            cost += c
            f = run_code(extract_code(txt), prev)
            acc = grade(f, prev + [true], held)
            succ.append(1.0 if acc >= 0.95 else 0.0)
            if acc >= 0.95:
                used = infer_T(f, prev, probes)
                if used and last is not None:
                    trans.setdefault(last, {}).setdefault(used, 0)
                    trans[last][used] += 1
                last = used or true
            prev = prev + [true]
        out[arm] = {"success": succ, "cost": round(cost, 4)}
    return out


if __name__ == "__main__":
    c = anthropic.Anthropic(api_key=key())
    t0 = time.time(); total = 0.0
    for seed in (11, 12):
        r = lineage(c, seed, 4)
        print("seed", seed, {a: v["success"] for a, v in r.items()}, "cost", round(sum(v["cost"] for v in r.values()), 4))
        total += sum(v["cost"] for v in r.values())
    print("calls", 2 * 4 * 4, "cost usd", round(total, 4), "wall", round(time.time() - t0, 1))
