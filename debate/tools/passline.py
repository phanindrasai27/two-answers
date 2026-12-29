#!/usr/bin/env python3
"""Every threshold in a pass line must be a denominator the label files can produce.

    python3 passline.py [git-rev]      # default: HEAD
exit 0 the stated denominators are all supported; exit 1 one is not; exit 3 cannot tell.
"""
import json, re, subprocess, sys

REV = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
src = subprocess.run(["git", "show", f"{REV}:strata/writing/grader.py"],
                     capture_output=True, text=True).stdout
stated = [int(n) for n in re.findall(r'"need":\s*"<=1/(\d+)"', src)]
if not stated:
    print(f"cannot tell: no false-alarm threshold found at {REV}"); sys.exit(3)

v = lambda x: x.get("verdict") or x.get("label")
A = {x["item_id"]: v(x) for x in map(json.loads, open("data/labels-wrongside-5.jsonl"))}
B = {x["item_id"]: v(x) for x in map(json.loads, open("blind/labels-r2-wrongside.jsonl"))}
ac = {i for i in A if A[i] == "correct"}
bc = {i for i in B if B[i] == "correct"}
supported = {"both": len(ac & bc), "record": len(ac), "union": len(ac | bc)}

bad = [n for n in stated if n not in supported.values()]
for n in stated:
    where = [k for k, val in supported.items() if val == n]
    print(f"{REV}: threshold 1/{n} -> {'supported as ' + ','.join(where) if where else 'NO LABEL FILE GIVES THIS'}")
print(f"{REV}: label files give {supported}")
sys.exit(1 if bad else 0)
