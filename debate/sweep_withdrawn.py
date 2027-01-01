#!/usr/bin/env python3
"""Sweep every tracked file for the tokens a withdrawal removed, and print the counts.

    python3 debate/sweep_withdrawn.py 18.8 "6 of 32" 13.5 "below chance"
    python3 debate/sweep_withdrawn.py --file /tmp/withdrawn.txt

Run this BEFORE the commit that withdraws a claim, not after a reviewer asks. It exists because a
figure deleted in one file and left in another is worse than a figure never corrected: the corrected
copy makes a reader trust the one that still says it.

Every hit is printed with file and line. Exits 1 if any hit is found, 0 if the tree is clean, and 2
if no tokens were given. A token may be marked as allowed with --allow TOKEN, for a correction note
that has to name what it deleted; allowed hits are printed separately and do not fail the sweep.
"""
import argparse, pathlib, subprocess, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tokens", nargs="*")
    ap.add_argument("--file", help="read tokens from this file, one per line")
    ap.add_argument("--allow", action="append", default=[], help="token whose hits do not fail the sweep")
    a = ap.parse_args()
    tokens = list(a.tokens)
    if a.file:
        tokens += [l.strip() for l in pathlib.Path(a.file).read_text().splitlines() if l.strip()]
    if not tokens:
        print("no tokens given: pass them as arguments or with --file"); return 2
    files = [f for f in subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split("\n") if f]
    searched = 0
    hits, allowed = {}, {}
    for f in files:
        try:
            data = pathlib.Path(f).read_text(errors="ignore")
        except Exception:
            continue
        searched += 1
        for t in tokens:
            if t not in data:
                continue
            rows = [f"{f}:{i}: {line.strip()[:140]}" for i, line in enumerate(data.split("\n"), 1) if t in line]
            (allowed if t in a.allow else hits).setdefault(t, []).extend(rows)
    print(f"files searched {searched} of {len(files)} tracked; tokens {len(tokens)}")
    for t in tokens:
        h = hits.get(t, [])
        al = allowed.get(t, [])
        print(f"  {t!r}: {len(h)} hit(s)" + (f", {len(al)} allowed" if al else ""))
        for row in h:
            print("    " + row)
        for row in al:
            print("    (allowed) " + row)
    total = sum(len(v) for v in hits.values())
    print("clean" if not total else f"NOT CLEAN: {total} hit(s) that are not allowed")
    return 0 if not total else 1

if __name__ == "__main__":
    sys.exit(main())
