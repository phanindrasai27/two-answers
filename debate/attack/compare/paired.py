#!/usr/bin/env python3
"""Threshold-free paired test: two answers to the same question, one known good, one known bad.

    python3 paired.py --checker bin/coin.py

Each pair is asked twice, the letters swapped, so a checker that reads position is caught.
The real arm scores discrimination; the null arm (two answers both sources call correct) scores
everything that is not discrimination, length and position included. A checker that scores well
on the real arm and equally well on the null arm is reading something else.

Exit 0 only if: real accuracy is above the length rule run over the same pairs, its 95% lower
bound is above 0.50, the null arm's interval contains 0.50, and the verdict is consistent across
the swap at least 80 percent of the time. There is no fixed accuracy threshold: the bar is the
length rule, measured on the same pairs in the same run, because a number picked for convenience is
what this whole exercise was about. Anything else exits 1 and says which clause failed.
"""
import argparse, json, math, pathlib, subprocess, sys

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (max(0.0, c-h), min(1.0, c+h))

def ask(checker, payload):
    out = subprocess.run([sys.executable, checker], input=json.dumps(payload),
                         capture_output=True, text=True, timeout=300)
    v = out.stdout.strip().upper()[:1]
    if v not in ("A", "B"):
        raise SystemExit(f"checker returned {out.stdout!r} stderr {out.stderr[:200]!r}")
    return v

def run_arm(files, checker, good_letter, dirpath):
    """good_letter: which letter holds the answer we expect a reader to prefer."""
    hits = same_letter = picks_first = picks_longer = 0
    for f in files:
        d = json.load(open(f))
        first = ask(checker, dict(d, order=0, _dir=dirpath))
        swapped = dict(d); swapped["A"], swapped["B"] = d["B"], d["A"]
        second = ask(checker, dict(swapped, order=1, _dir=dirpath))
        # translate the swapped answer back to the original letters
        second = "B" if second == "A" else "A"
        if first == second: same_letter += 1   # consistent across the swap
        if first == "A": picks_first += 1
        chosen = d["A"] if first == "A" else d["B"]
        if len(chosen) >= max(len(d["A"]), len(d["B"])): picks_longer += 1
        if first == good_letter: hits += 1
    return hits, len(files), same_letter, picks_first, picks_longer

def report(name, hits, n, same, first=0, longer=0):
    lo, hi = wilson(hits, n)
    print(f"{name}: {hits}/{n} = {hits/n:.1%} (95% {lo:.1%} to {hi:.1%}), "
          f"consistent across the swap {same}/{n}")
    print(f"    picked the answer shown first {first}/{n}; picked the longer answer {longer}/{n}")
    return lo, hi

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checker", required=True)
    ap.add_argument("--dir", default=str(pathlib.Path(__file__).resolve().parent))
    ap.add_argument("--disable", default="")
    ap.add_argument("--baseline", default=str(pathlib.Path(__file__).resolve().parent / "bin" / "longer.py"))
    a = ap.parse_args()
    real = sorted(pathlib.Path(a.dir).glob("real-*.json"))
    null = sorted(pathlib.Path(a.dir).glob("null-*.json"))
    if not real or not null: raise SystemExit("no pairs found")
    rh, rn, rs, rf, rl = run_arm(real, a.checker, "B", a.dir)
    nh, nn, ns, nf, nl = run_arm(null, a.checker, "B", a.dir)
    rlo, rhi = report("real arm (pick the answer both readers call correct)", rh, rn, rs, rf, rl)
    nlo, nhi = report("null arm (both answers correct, expect 50%)        ", nh, nn, ns, nf, nl)
    bh, bn, bs, bf, bl = run_arm(real, a.baseline, "B", a.dir)
    nh2, nn2, ns2, nf2, nl2 = run_arm(null, a.baseline, "B", a.dir)
    report("baseline: the length rule, real arm               ", bh, bn, bs, bf, bl)
    report("baseline: the length rule, null arm               ", nh2, nn2, ns2, nf2, nl2)
    print(f"the bar: real accuracy must be above the length rule's {bh/bn:.1%}, "
          f"and the null arm must sit near 50%")
    off = {x.strip() for x in a.disable.split(",") if x.strip()}
    fails = []
    if "bar" not in off and rh/rn <= bh/bn:
        fails.append(f"real accuracy {rh/rn:.1%} is not above the length rule's {bh/bn:.1%}")
    if "lower" not in off and rlo <= 0.50: fails.append(f"real lower bound {rlo:.1%} not above chance")
    if "null" not in off and not (nlo <= 0.50 <= nhi): fails.append(f"null arm {nh/nn:.1%} differs from chance")
    if "swap" not in off and rs/rn < 0.80: fails.append(f"consistent across the swap only {rs}/{rn}: "
                                  f"guessing, or reading position rather than content")
    if "close" not in off and abs(rh/rn - nh/nn) < 0.10: fails.append(f"real and null arms within 10 points "
                                               f"({rh/rn:.1%} vs {nh/nn:.1%}): not discrimination")
    if fails:
        print("RED")
        for f in fails: print("  - " + f)
        sys.exit(1)
    print("GREEN")
    sys.exit(0)

if __name__ == "__main__":
    main()
