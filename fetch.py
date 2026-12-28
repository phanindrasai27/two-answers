#!/usr/bin/env python3
"""Fetch the raw questions and answers this corpus is selected from, by id, from Stack Exchange.

Nothing here selects, labels or judges. It downloads and caches, so that `build.py` can run
offline, and so a reader can fetch the same ids again and compare our copy with the live one.
That comparison is the reproducibility claim doing actual work rather than being asserted.

    python3 fetch.py --site money --ids corpus/question_ids.txt --out data/raw
    python3 fetch.py --site money --discover 300 --out data/raw     # pick ids to start from

Stack Exchange's API allows 300 requests a day from one address without a key, and each request
carries up to 100 ids, so a corpus of a few hundred questions costs a handful of requests. The
script prints `quota_remaining` after every call, and stops before it runs out.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.stackexchange.com/2.3"


def get(path: str, **params) -> dict:
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read()
        if response.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    payload = json.loads(raw)
    if "error_id" in payload:
        raise SystemExit(f"the API refused: {payload.get('error_message')}")
    print(f"  {path.split('?')[0]}  items {len(payload.get('items', []))}  "
          f"quota {payload.get('quota_remaining')}", file=sys.stderr)
    if payload.get("quota_remaining", 1) < 5:
        raise SystemExit("the quota is nearly gone; run again tomorrow")
    return payload


def all_pages(path: str, **params):
    """Every page of a listing, because one page is 100 rows and a question can have more."""
    page = 1
    while True:
        payload = get(path, page=page, pagesize=100, **params)
        yield from payload.get("items", [])
        if not payload.get("has_more"):
            return
        page += 1
        time.sleep(0.3)   # the API asks for a little politeness between pages


def discover(site: str, count: int, tag: str = "") -> list:
    """Question ids to start from: the most voted questions on a site, or under one tag."""
    ids, page = [], 1
    while len(ids) < count:
        params = dict(site=site, order="desc", sort="votes", filter="default")
        if tag:
            params["tagged"] = tag
        payload = get("questions", page=page, pagesize=100, **params)
        ids += [item["question_id"] for item in payload.get("items", [])]
        if not payload.get("has_more"):
            break
        page += 1
        time.sleep(0.3)
    return ids[:count]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, help="a Stack Exchange site, e.g. money")
    parser.add_argument("--ids", help="a file of question ids, one per line")
    parser.add_argument("--discover", type=int, default=0,
                        help="pick this many question ids by votes instead of reading --ids")
    parser.add_argument("--tag", default="", help="restrict --discover to one tag")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.ids:
        ids = [int(line.strip()) for line in Path(args.ids).read_text().splitlines() if line.strip()]
    elif args.discover:
        ids = discover(args.site, args.discover, args.tag)
        (out / "question_ids.txt").write_text("".join(f"{i}\n" for i in ids))
    else:
        raise SystemExit("give --ids or --discover")

    # The API takes at most 100 ids in one path, so a bigger corpus is fetched in batches.
    questions = []
    for start in range(0, len(ids), 100):
        batch = ids[start:start + 100]
        questions += list(all_pages(f"questions/{';'.join(map(str, batch))}", site=args.site,
                                    filter="withbody"))
    (out / "questions.json").write_text(json.dumps(questions, indent=1))

    answers = []
    for start in range(0, len(ids), 50):
        batch = ids[start:start + 50]
        answers += list(all_pages(f"questions/{';'.join(map(str, batch))}/answers",
                                  site=args.site, order="desc", sort="votes",
                                  filter="withbody"))
    (out / "answers.json").write_text(json.dumps(answers, indent=1))
    (out / "meta.json").write_text(json.dumps(
        {"site": args.site, "questions": len(questions), "answers": len(answers),
         "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=1))
    print(f"{len(questions)} questions, {len(answers)} answers -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
