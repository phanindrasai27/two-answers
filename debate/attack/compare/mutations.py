#!/usr/bin/env python3
"""The pass branch, seen to pass, and the clause-by-clause matrix over all five clauses.

    python3 debate/attack/compare/mutations.py

A check you have never seen pass is the same as one you have never seen fail. `bin/composite.py`
clears the bar. Each mutant breaks one thing the harness claims to test. Then, for each of the five
clauses in paired.py, the clause is removed and every case is re-run: a clause is load-bearing only
if removing it lets something through.
"""
import pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
PAIRED = HERE / "paired.py"
CLAUSES = ["bar", "lower", "null", "swap", "close"]

CASES = [
    ("composite.py", "designed to pass: above the bar, near 50 on the null", ""),
    ("near-miss.py", "21 of 32: above the bar, below the lower bound", ""),
    ("mut-bar.py",   "the length rule: it is the bar", ""),
    ("mut-weak.py",  "a weak reader: no lower bound above chance", ""),
    ("mut-null.py",  "always the second answer: nothing to read on the null arm", ""),
    ("mut-swap.py",  "always the first answer: cannot survive the swap", ""),
]

def run(checker, disable=()):
    cmd = [sys.executable, str(PAIRED), "--checker", str(HERE / "bin" / checker)]
    if disable:
        cmd += ["--disable", ",".join(disable)]
    out = subprocess.run(cmd, capture_output=True, text=True)
    clauses = [l.strip()[2:].strip() for l in out.stdout.splitlines() if l.strip().startswith("- ")]
    return out.returncode, clauses

print("which clauses fire, per case")
print(f"  {'case':16s} {'':56s} {'':5s} clauses")
for checker, why, _ in CASES:
    code, clauses = run(checker)
    print(f"  {checker:16s} {why:56s} {'GREEN' if code == 0 else 'RED':5s} "
          f"{'; '.join(c.split('(')[0].strip() for c in clauses) if clauses else '-'}")

print("\nremoving one clause at a time: which cases escape (go green)")
print(f"  {'clause removed':16s} escaping cases")
for clause in CLAUSES:
    escaped = []
    for checker, _, _ in CASES:
        code, _ = run(checker, [clause])
        if code == 0 and checker != "composite.py":
            escaped.append(checker)
    print(f"  {clause:16s} {', '.join(escaped) if escaped else 'none - no case escapes on its own'}")
