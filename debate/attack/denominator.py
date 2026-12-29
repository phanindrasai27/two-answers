#!/usr/bin/env python3
"""The check the numbers ledger is missing: a rate that is true of one denominator and false of another.

The ledger's test is "the number the claim names is the number the command prints". That passes a
defect this repository produced this morning. `strata/writing/coverage.py` prints three false-alarm
rates for the same run, because the corpus supports three readings of "the answers a reader calls
correct":

  false alarms on both readers correct: 22/30 (73.3%) of 38 in the set
  false alarms on pass of record correct: 41/51 (80.4%) of 70 in the set
  false alarms on either reader correct: 45/55 (81.8%) of 77 in the set

One command, one run, three numbers, and "the grader rejects 73% of what careful readers call
correct" is exactly what the command prints. It is also the most favourable of the three, and a
ledger keyed on digits goes green on it.

    python3 denominator.py claim-73.json      # RED, names the two other denominators
    python3 denominator.py claim-22of30.json  # GREEN, the denominator is named

A rate claim is accepted only when it carries its denominator. A bare percentage is accepted only
if the command prints no other rate of the same shape over a different set. Exit 1 on any claim
that is true of a denominator it does not name.
"""
import argparse, json, re, subprocess, sys

RATE = re.compile(r"^(?P<label>[^:]+): (?P<k>\d+)/(?P<n>\d+) "
                  r"\((?P<pct>[\d.]+)%, 95% [\d.]+-[\d.]+%\) of (?P<tot>\d+) in the set")
PAIR = re.compile(r"\b\d+/\d+\b")
PCT = re.compile(r"\b\d+(?:\.\d+)?%")

def rates(output):
    out = []
    for line in output.splitlines():
        m = RATE.match(line.strip())
        if m: out.append(m.groupdict())
    return out

def words(s):
    return {w for w in re.findall(r"[a-z]+", s.lower()) if len(w) > 3}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("claim")
    ap.add_argument("--cwd", default=".")
    a = ap.parse_args()
    c = json.load(open(a.claim))
    out = subprocess.run(c["command"], cwd=a.cwd, capture_output=True, text=True)
    if out.returncode != 0:
        print(f"RED  the command exits {out.returncode}: {out.stderr.strip()[:200]}")
        return 1
    text = out.stdout
    degenerate = [ln.strip() for ln in text.splitlines()
                  if any(m in ln.lower() for m in
                         ("by construction", "dry run only", "say nothing about a model"))]
    if degenerate:
        print("RED  the command's own output says this number measures nothing:")
        for ln in degenerate: print("       " + ln[:160])
        return 1

    rows = rates(text)
    if not rows:
        print("RED  the command prints no rate in the recognised shape; nothing to verify")
        return 1
    print(f"ledger check: the command prints {len(rows)} rates over "
          f"{len({r['tot'] for r in rows})} different sets")

    claimed_pairs = PAIR.findall(c["claim"])
    claimed_pcts = PCT.findall(c["claim"])
    if not claimed_pairs and not claimed_pcts:
        print("RED  the claim carries no number")
        return 1

    # 1. every claimed numerator/denominator must be printed verbatim
    for p in claimed_pairs:
        if p not in text:
            print(f"RED  {p} is not printed by the command")
            return 1

    # 2. a bare percentage must sit on a line the claim names, and must be the only rate of its shape
    hit = [r for r in rows if any(p == f"{r['pct']}%" for p in claimed_pcts)]
    if claimed_pcts and not hit:
        print(f"RED  {', '.join(claimed_pcts)} is not printed by the command")
        return 1
    if claimed_pcts and not claimed_pairs:
        for r in hit:
            siblings = [s for s in rows
                        if s is not r and s["tot"] != r["tot"]
                        and len(words(s["label"]) & words(r["label"])) >= 2]
            if siblings:
                print(f"RED  {r['pct']}% is true of one set and not the others. "
                      f"The command prints {len(siblings)+1} denominators for this quantity:")
                for s in [r] + siblings:
                    print(f"       {s['label']}: {s['k']}/{s['n']} ({s['pct']}%) of {s['tot']}")
                print("     the claim names no denominator, so it is the most favourable reading "
                      "of a number that has three")
                return 1
    print(f"GREEN {c['claim']!r} carries the denominator the command prints")
    return 0

if __name__ == "__main__":
    sys.exit(main())
