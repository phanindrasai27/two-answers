#!/usr/bin/env python3
"""Sweep every tracked file for the tokens a withdrawal removed, and fail if any survives.

    python3 debate/sweep_withdrawn.py
    python3 debate/sweep_withdrawn.py --file debate/withdrawn-tokens.txt
    python3 debate/sweep_withdrawn.py --paths /tmp/planted.md "a token" "another token"

Run this BEFORE the commit that withdraws a claim. It exists because a figure deleted in one file and
left in another is worse than a figure never corrected: the corrected copy makes a reader trust the
one that still says it.

The tokens live in `debate/withdrawn-tokens.txt`, which this script never scans, so listing a token
does not make it allowed in prose. An exemption is a single **path and line** (`--allow
path/to/file.md:107`), visible in the diff, and it exempts only that line: the same token anywhere
else still fails. Exits 1 when any non-exempt hit remains, 0 when clean, 2 when no tokens are given.
"""
import argparse, pathlib, subprocess, sys

DEFAULT_TOKENS = "debate/withdrawn-tokens.txt"

def read_tokens(path):
    out = []
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tokens", nargs="*")
    ap.add_argument("--file", default=None, help=f"token file (default {DEFAULT_TOKENS} when no tokens are given)")
    ap.add_argument("--allow", action="append", default=[], help="exempt one line: path/to/file:LINE")
    ap.add_argument("--paths", action="append", default=None, help="scan this file instead of git ls-files; repeat for several (tests use this)")
    a = ap.parse_args()

    token_file = a.file
    tokens = list(a.tokens)
    if not tokens:
        token_file = token_file or DEFAULT_TOKENS
        tokens = read_tokens(token_file)
    if not tokens:
        print("no tokens given and none in the token file"); return 2

    if a.paths is not None:
        files = list(a.paths)
    else:
        files = [f for f in subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split("\n") if f]
        if token_file:
            files = [f for f in files if f != token_file]

    exempt = set(a.allow)
    searched = 0
    hits, allowed = {}, {}
    for f in files:
        try:
            data = pathlib.Path(f).read_text(errors="ignore")
        except Exception:
            continue
        searched += 1
        for i, line in enumerate(data.split("\n"), 1):
            for t in tokens:
                if t in line:
                    row = f"{f}:{i}: {line.strip()[:140]}"
                    (allowed if f"{f}:{i}" in exempt else hits).setdefault(t, []).append(row)

    print(f"files searched {searched} of {len(files)}; tokens {len(tokens)}; exempt lines {len(exempt)}")
    for t in tokens:
        h, al = hits.get(t, []), allowed.get(t, [])
        print(f"  {t!r}: {len(h)} hit(s)" + (f", {len(al)} exempt" if al else ""))
        for row in h:
            print("    " + row)
        for row in al:
            print("    (exempt) " + row)
    for line_ref in sorted(exempt):
        if not any(line_ref == row.rsplit(": ", 1)[0] for rows in allowed.values() for row in rows):
            print(f"  WARNING: --allow {line_ref} matched nothing; an exemption that exempts nothing is a stale one")
    total = sum(len(v) for v in hits.values())
    print("clean" if not total else f"NOT CLEAN: {total} hit(s) that are not exempt")
    return 0 if not total else 1

if __name__ == "__main__":
    sys.exit(main())
