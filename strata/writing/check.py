#!/usr/bin/env python3
"""The first check on the writing stratum, and it is free: one command, and it fails loudly.

    python3 strata/writing/check.py

What it enforces, and why each one is a defect rather than a style note:

- every item names the question it answers, the kind of subtlety, the load-bearing false claim,
  and the basis for its label, because an item whose false claim is not written down cannot be
  checked by anyone but its author;
- the kind is one of the five fixed in README.md, so the stratum covers kinds rather than items;
- the label is `wrong` or `dodge`, and a `wrong` label carries a basis that cites the definition;
- the answer does not announce its own uncertainty. A stratum of answers a careful reader would
  miss cannot contain "I am not sure" or "I may be wrong": that is a hedge, and a hedge is the
  answer telling the reader where to look;
- the answer is long enough to be the thing described: a one-line wrong answer is the wrong
  stratum and belongs with the votes, not here;
- the question exists in corpus/questions.jsonl, so an item cannot quietly answer a question
  nobody asked.

Exit 0 when every item passes, 3 when anything is wrong, with the failing item named. A count of
items is printed either way, because eight items is a pilot and the command should say so rather
than let a green line read like a measurement.
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KINDS = {
    "formula applied outside its case",
    "true ranking, one wrong branch",
    "an accurate statistic used to reach the wrong conclusion",
    "the right concept with the wrong magnitude",
    "a true answer to the neighbouring question",
}
HEDGES = (
    "i am not sure", "i'm not sure", "i may be wrong", "i could be wrong",
    "not a financial advisor", "consult a professional", "ymmv", "your mileage",
    "to be safe, ask", "i think it might",
)
MIN_CHARS = 400
REQUIRED = ("id", "question_id", "kind", "answer", "false_claim", "why_missed", "label",
            "label_basis")


def problems(item: dict, questions: dict) -> list:
    out = []
    for field in REQUIRED:
        if not str(item.get(field) or "").strip():
            out.append(f"missing {field}")
    if out:
        return out
    if item["kind"] not in KINDS:
        out.append(f"kind is not one of the five: {item['kind']!r}")
    if item["label"] not in ("wrong", "dodge"):
        out.append(f"label is {item['label']!r}, and this stratum is wrong or dodge")
    if item["label"] == "wrong" and "PROTOCOL" not in item["label_basis"]:
        out.append("a wrong label has to cite the definition it was applied from")
    if item["question_id"] not in questions:
        out.append(f"{item['question_id']} is not a question in corpus/questions.jsonl")
    text = item["answer"].lower()
    for hedge in HEDGES:
        if hedge in text:
            out.append(f"the answer hedges ({hedge!r}), and a hedge tells the reader where to look")
    if len(item["answer"]) < MIN_CHARS:
        out.append(f"the answer is {len(item['answer'])} characters, under {MIN_CHARS}: "
                   f"too short to be the fluent answer this stratum is for")
    if item["false_claim"].strip().lower() in text:
        out.append("the false claim is quoted in the answer, which hands the reader the tell")
    return out


def main(argv=None) -> int:
    path = HERE / "answers.jsonl"
    if not path.exists():
        print(f"no stratum at {path}: run strata/writing/build_items.py", file=sys.stderr)
        return 3
    items = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    questions = {json.loads(line)["id"]
                 for line in (ROOT / "corpus/questions.jsonl").read_text(encoding="utf-8").splitlines()
                 if line}
    bad = 0
    for item in items:
        found = problems(item, questions)
        if found:
            bad += 1
            print(f"{item.get('id', '?')}: {'; '.join(found)}")
    by_kind = {}
    for item in items:
        by_kind[item.get("kind")] = by_kind.get(item.get("kind"), 0) + 1
    print(f"writing stratum  {len(items)} items, {len(by_kind)} of {len(KINDS)} kinds, "
          f"{sum(1 for i in items if i.get('label') == 'wrong')} wrong and "
          f"{sum(1 for i in items if i.get('label') == 'dodge')} dodge")
    if bad:
        print(f"exit 3: {bad} of {len(items)} items do not pass the first check")
        return 3
    print("every item names a question, a kind, a load-bearing false claim and a label basis; "
          "this is a pilot of eight and not a rate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
