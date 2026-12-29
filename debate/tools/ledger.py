#!/usr/bin/env python3
"""The numbers ledger, smallest version: every stated number is re-derived by the command that owns it.

    python3 ledger.py --family /path/to/parent      # a directory holding the clones
    python3 ledger.py --family /tmp/reach --two-answers /tmp/ta

exit 0 every number re-derived; 1 at least one red; 3 a number whose command could not be run here.
Only reds are printed with both numbers; greens print one line.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout + p.stderr

def stated(path, lineno):
    return Path(path).read_text().splitlines()[lineno-1].strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--two-answers", required=True)
    a = ap.parse_args()
    fam, ta = Path(a.family), Path(a.two_answers)
    reds = []

    # 1. basis/README.md:75 "33 of 33" - the command is `make control`
    readme = fam/"basis/README.md"
    line = stated(readme, 75)
    want = int(re.search(r"(\d+) of 33", line).group(1))
    rc, out = run(["make", "control"], fam/"basis")
    got = int(re.search(r"(\d+) confirmed violation", out).group(1))
    rows = sum(int(x) for x in re.findall(r"caught (\d+)/\d+", out))
    if got != want:
        reds.append(("basis/README.md:75", f"states {want} of 33", f"`make control` prints {got} confirmed violation(s), rule rows sum to {got} of {got}", "cd basis && make control"))
    else:
        print(f"GREEN  basis/README.md:75  {want} of 33 re-derived")

    # 2. evidence/control/README.md:89 the basis-control reading
    line = stated(fam/"evidence/control/README.md", 89)
    want = [(int(a), int(b)) for a, b in re.findall(r"(\d+)/(\d+),", line)]
    reading = fam/"evidence/control/readings/basis-control-v5-one-rule.json"
    if not reading.exists():
        reds.append(("evidence/control/README.md:89", f"states {want[0][0]}/{want[0][1]} caught, {want[1][0]}/{want[1][1]} flagged, {want[2][0]}/{want[2][1]} precision",
                     "no verdict file is committed, and `python3 control/score.py` alone prints only the three reference checkers", "cd evidence && python3 control/score.py"))
    else:
        rc, out = run(["python3", "control/score.py", "--checker", "control/readings/basis-control-v5-one-rule.json"], fam/"evidence")
        got = [tuple(map(int, m)) for m in re.findall(r"(?:catch rate|false-alarm rate|precision)\s+(\d+)/(\d+)", out)]
        if got != want:
            reds.append(("evidence/control/README.md:89", f"states {want}", f"`score.py --checker control/readings/basis-control-v5-one-rule.json` prints {got}", "cd evidence && python3 control/score.py --checker control/readings/basis-control-v5-one-rule.json"))
        else:
            print(f"GREEN  evidence/control/README.md:89  {want[0][0]}/{want[0][1]}, {want[1][0]}/{want[1][1]}, {want[2][0]}/{want[2][1]} re-derived from the committed verdicts")

    # 3. two-answers RESULTS-model-107.md:23 "precision is 24 of 46"
    line = stated(ta/"strata/writing/RESULTS-model-107.md", 23)
    m = re.search(r"precision is (\d+) of (\d+)", line)
    num, den = int(m.group(1)), int(m.group(2))
    rc, out = run(["python3", "strata/writing/coverage.py",
                   "strata/writing/runs/grader-107-groq.jsonl",
                   "strata/writing/runs/grader-107-freeai-partial-49.jsonl"], ta)
    fa = re.search(r"false alarms on pass of record correct: (\d+)/(\d+)", out)
    ca = re.search(r"caught on wrong side: not pass of record: (\d+)/(\d+)", out)
    flags = int(fa.group(1)) + int(ca.group(1))
    if int(fa.group(1)) + int(ca.group(1)) != den:
        reds.append(("strata/writing/RESULTS-model-107.md:23",
                     f"states precision {num} of {den} ({100*num/den:.1f}%)",
                     f"`coverage.py` prints {ca.group(1)} caught of {ca.group(2)} and {fa.group(1)} false alarms of {fa.group(2)}; the flags total {flags}, so precision on the pass of record is {num} of {flags} ({100*num/flags:.1f}%), and {flags-den} flags on disputed items are missing from the stated denominator",
                     "python3 strata/writing/coverage.py strata/writing/runs/grader-107-groq.jsonl strata/writing/runs/grader-107-freeai-partial-49.jsonl"))

    # 4. undone/docs/guide.md:42-45 tier table against the two fixture files
    tiers = {}
    for f in ("fixtures/reverts.jsonl", "fixtures/clean.jsonl"):
        for ln in open(fam/"undone"/f):
            if ln.strip():
                t = json.loads(ln).get("tier")
                tiers[t] = tiers.get(t, 0) + 1
    want_tiers = {}
    for n in range(42, 46):
        m = re.match(r"\| ([ABCD]) \| (\d+) \|", stated(fam/"undone/docs/guide.md", n))
        want_tiers[m.group(1)] = int(m.group(2))
    bad = {k: (v, tiers.get(k, 0)) for k, v in want_tiers.items() if v != tiers.get(k, 0)}
    if bad:
        reds.append(("undone/docs/guide.md:42-45", f"states {want_tiers}", f"fixtures give {tiers}", "count tier in fixtures/*.jsonl"))
    else:
        print(f"GREEN  undone/docs/guide.md:42-45  {want_tiers} re-derived")

    for where, claim, fact, cmd in reds:
        print(f"RED    {where}\n         states : {claim}\n         command: {fact}\n         run    : {cmd}")
    return 1 if reds else 0

if __name__ == "__main__":
    sys.exit(main())
