#!/usr/bin/env python3
"""Run the forced choice over the pairs, one call per (pair, order), logging each result.

    python3 pairs_run.py --arm real --log /tmp/pairs-real.jsonl
    python3 pairs_run.py --arm null --log /tmp/pairs-null.jsonl

Resumes: a (pair, order) already in the log is skipped.
"""
import argparse, json, pathlib, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent

def ask(payload):
    out = subprocess.run([sys.executable, str(HERE / "bin" / "model.py")],
                         input=json.dumps(payload), capture_output=True, text=True, timeout=300)
    v = out.stdout.strip().upper()[:1]
    return v if v in ("A", "B") else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=("real", "null"))
    ap.add_argument("--log", required=True)
    ap.add_argument("--dir", default=str(HERE))
    ap.add_argument("--pace", type=float, default=4.0)
    a = ap.parse_args()
    files = sorted(pathlib.Path(a.dir).glob(f"{a.arm}-*.json"))
    log = pathlib.Path(a.log)
    done = set()
    if log.exists():
        for l in log.read_text().splitlines():
            if l.strip():
                r = json.loads(l)
                done.add((r["pair"], r["order"]))
    out = open(log, "a"); n = 0
    for f in files:
        d = json.load(open(f))
        for order in (0, 1):
            if (d["pair"], order) in done: continue
            payload = dict(d, order=order)
            if order == 1:
                payload["A"], payload["B"] = d["B"], d["A"]
            letter = ask(payload)
            out.write(json.dumps({"arm": a.arm, "pair": d["pair"], "order": order,
                                  "letter": letter,
                                  "lenA": len(payload["A"]), "lenB": len(payload["B"])}) + "\n")
            out.flush(); n += 1
            time.sleep(a.pace)
            if n % 10 == 0: print(f"  {n} calls", flush=True)
    out.close(); print(f"done, {n} new calls", flush=True)

if __name__ == "__main__":
    main()
