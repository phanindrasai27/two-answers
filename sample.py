#!/usr/bin/env python3
"""Draw the blind sample the two readers label, and nothing else.

The draw is deterministic: items are ordered by the sha256 of their answer id, and the first 25
correct and the first 25 wrong are taken. Nobody chooses which items are in it, which is the
point of drawing it this way rather than picking good examples.

The file this writes carries no verdict of any kind: no label, no selector, no score, no accepted
mark. Those live in corpus/labels-community.jsonl, and the mapping from a blind item to its answer
lives in blind/manifest.json so a reader can be checked against the source afterwards. A reader who
joins the two files before labelling has given up the only thing the sample is for.

    python3 sample.py --corpus corpus --out blind --n 25
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def order(item: dict) -> str:
    return hashlib.sha256(item["answer_id"].encode()).hexdigest()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", default="corpus")
    parser.add_argument("--out", default="blind")
    parser.add_argument("--n", type=int, default=25, help="items per stratum")
    args = parser.parse_args(argv)

    corpus = Path(args.corpus)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    questions = {q["id"]: q for q in
                 (json.loads(line) for line in (corpus / "questions.jsonl").read_text().splitlines())}
    items = [json.loads(line) for line in (corpus / "answers.jsonl").read_text().splitlines()]
    items.sort(key=order)

    picked = ([i for i in items if i["label"] == "correct"][:args.n]
              + [i for i in items if i["label"] == "wrong"][:args.n])
    # One order for the file, so the two strata do not sit in blocks: a reader who notices the
    # first twenty-five are all accepted answers has been told the answer.
    picked.sort(key=order)

    blind, manifest = [], {}
    for n, item in enumerate(picked, start=1):
        item_id = f"b-{n:03d}"
        blind.append({
            "item_id": item_id,
            "question": questions[item["question_id"]]["question"],
            "question_url": questions[item["question_id"]]["url"],
            "answer": item["text"],
            "author": item["author"],
            "answer_url": item["url"],
        })
        manifest[item_id] = {"answer_id": item["answer_id"],
                            "question_id": item["question_id"]}
    (out / "blind-sample.jsonl").write_text("".join(json.dumps(b) + "\n" for b in blind))
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    digest = hashlib.sha256((out / "blind-sample.jsonl").read_bytes()).hexdigest()[:16]
    print(f"{len(blind)} items -> {out}/blind-sample.jsonl  digest {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
