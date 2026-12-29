#!/usr/bin/env python3
"""The pass branch, seen to pass, and four mutants that make the pass mean something.

    python3 debate/attack/compare/mutations.py

A check you have never seen pass is the same as one you have never seen fail. `bin/composite.py`
clears the bar; each mutant below breaks exactly one thing the harness claims to test, and the
harness must go red on it. The last column removes the clause that should catch that mutant: if the
mutant is still red with its clause gone, the clause was decoration and something else did the work.
"""
import pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
PY_FILE = HERE / "paired.py"

CASES = [
    ("composite.py", "the checker designed to pass", ""),
    ("mut-bar.py",   "the length rule: it is the bar", "bar"),
    ("mut-weak.py",  "a weak reader: no lower bound above chance", "lower"),
    ("mut-null.py",  "always the second answer: nothing to read on the null arm", "null"),
    ("mut-swap.py",  "always the first answer: cannot survive the swap", "swap"),
]

def run(checker, disable):
    cmd = [sys.executable, str(PY_FILE), "--checker", str(HERE / "bin" / checker)]
    if disable:
        cmd += ["--disable", disable]
    out = subprocess.run(cmd, capture_output=True, text=True, cwd=str(HERE.parents[2]))
    clauses = [l.strip("  - ") for l in out.stdout.splitlines() if l.strip().startswith("- ")]
    return out.returncode, clauses

print(f"{'checker':16s} {'what it breaks':52s} {'':4s} {'clause that caught it'}")
for checker, why, clause in CASES:
    code, clauses = run(checker, "")
    status = "GREEN" if code == 0 else "RED"
    print(f"{checker:16s} {why:52s} {status:4s} {clauses[0] if clauses else '-'}")
print()
print("with the clause that should catch each mutant removed:")
for checker, why, clause in CASES:
    if not clause:
        continue
    code, clauses = run(checker, clause)
    status = "GREEN" if code == 0 else "RED"
    print(f"  {checker:16s} --disable {clause:6s} -> {status:4s} "
          f"{clauses[0] if clauses else 'no clause fires'}")
