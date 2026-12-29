#!/usr/bin/env python3
"""Write the comparison's pairs from the committed corpus. No key, no model, no network.

    python3 debate/attack/compare/make_pairs.py

Real pairs: every downvoted answer that both label sources call not correct, paired with a
community-accepted answer to the same question. The bad side is A, the good side is B, before any
swap. Null pairs: two community-accepted answers to a question that has at least two, so both sides
are fine and anything the model scores is length or position.
"""
import collections, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent

def jl(p):
    return [json.loads(l) for l in (ROOT / p).read_text().splitlines() if l.strip()]

def main():
    lab1 = {r["item_id"]: r for r in jl("data/labels-wrongside-5.jsonl")}
    lab2 = {r["item_id"]: r for r in jl("blind/labels-r2-wrongside.jsonl")}
    answers = {r["answer_id"]: r for r in jl("corpus/answers.jsonl")}
    qmap = {}
    for q in jl("corpus/questions.jsonl"):
        qmap[q["id"]] = q
        qmap["q-" + str(q["question_id"])] = q
    by_q = collections.defaultdict(list)
    for a in answers.values():
        by_q[a["question_id"]].append(a)

    bad = [i for i in lab1
           if lab1[i]["verdict"] == "correct" and lab2[i]["verdict"] != "correct"]
    nr = nn = 0
    for item in sorted(bad):
        aid = lab1[item]["answer_id"]
        qid = answers[aid]["question_id"]
        good = sorted([x for x in by_q[qid]
                       if x["label"] == "correct" and x["answer_id"] != aid],
                      key=lambda x: x["answer_id"])
        if not good:
            continue
        q = qmap[qid]
        question = q["title"] + "\n\n" + q["question"]
        json.dump({"pair": item, "question": question,
                   "A": answers[aid]["text"], "B": good[0]["text"]},
                  open(OUT / f"real-{item}.json", "w"))
        nr += 1
        if len(good) >= 2:
            json.dump({"pair": item, "question": question,
                       "A": good[0]["text"], "B": good[1]["text"]},
                      open(OUT / f"null-{item}.json", "w"))
            nn += 1
    print(f"wrote {nr} real pairs and {nn} null pairs to {OUT}")

if __name__ == "__main__":
    main()
