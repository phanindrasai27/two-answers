#!/usr/bin/env python3
"""Select the corpus from the fetched raw pages. Nothing here labels or judges.

The rules are in PROTOCOL.md and were written before this ran. In short: a question contributes
its accepted (or top-scored) answer as a correct item, the highest-scored answer by a different
author as a second correct item, and its lowest-scored answer below zero by a third author as a
wrong item. The community's votes and marks select; they are not evidence of correctness, which
is what the corpus exists to measure.

    python3 build.py --raw data/raw --out corpus --limit 100
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def load(path: Path) -> list:
    return json.loads(path.read_text(encoding="utf-8"))


def author(answer: dict):
    owner = answer.get("owner") or {}
    return owner.get("user_id") or owner.get("account_id")


def strip_body(body: str) -> str:
    """The answer as text: HTML tags out, the entities Stack Exchange writes decoded."""
    import html
    import re

    text = re.sub(r"<pre><code>(.*?)</code></pre>", lambda m: "\n" + m.group(1) + "\n",
                  body, flags=re.S)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--limit", type=int, default=100, help="questions that may contribute")
    parser.add_argument("--site", default="money")
    args = parser.parse_args(argv)

    raw = Path(args.raw)
    questions = {q["question_id"]: q for q in load(raw / "questions.json")}
    answers = load(raw / "answers.json")
    by_question: dict = {}
    for a in answers:
        by_question.setdefault(a["question_id"], []).append(a)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    selected_questions, items, used_questions = [], [], 0

    for qid in sorted(questions, key=lambda i: -questions[i].get("score", 0)):
        if used_questions >= args.limit:
            break
        q = questions[qid]
        ans = [a for a in by_question.get(qid, []) if a.get("owner")]
        if not ans:
            continue
        accepted = [a for a in ans if a.get("is_accepted")]
        ranked = sorted(ans, key=lambda a: -a.get("score", 0))
        correct = accepted[0] if accepted else (ranked[0] if ranked[0].get("score", 0) >= 2 else None)
        if correct is None:
            continue
        correct_author = author(correct)
        second = next((a for a in ranked if author(a) != correct_author
                       and a.get("score", 0) >= 2 and a["answer_id"] != correct["answer_id"]), None)
        wrong = next((a for a in sorted(ans, key=lambda a: a.get("score", 0))
                      if author(a) != correct_author and a.get("score", 0) <= -1), None)
        if second is None and wrong is None:
            continue

        used_questions += 1
        selected_questions.append({
            "id": f"q-{qid}", "question_id": qid, "title": q["title"],
            "question": strip_body(q.get("body", "")), "tags": q.get("tags", []),
            "url": q.get("link"), "asked_at": q.get("creation_date"),
        })
        base = {"question_id": f"q-{qid}"}
        items.append({**base, "answer_id": f"a-{correct['answer_id']}",
                      "author": correct_author, "position": 0,
                      "selector": "accepted" if accepted else "top-scored",
                      "community_score": correct.get("score", 0),
                      "accepted": bool(accepted), "label": "correct",
                      "url": correct.get("link"), "text": strip_body(correct.get("body", ""))})
        if second is not None:
            items.append({**base, "answer_id": f"a-{second['answer_id']}",
                          "author": author(second), "position": 1,
                          "selector": "second-by-another-author",
                          "community_score": second.get("score", 0), "accepted": False,
                          "label": "correct", "url": second.get("link"),
                          "text": strip_body(second.get("body", ""))})
        if wrong is not None:
            items.append({**base, "answer_id": f"a-{wrong['answer_id']}",
                          "author": author(wrong), "position": 2,
                          "selector": "downvoted-by-another-author",
                          "community_score": wrong.get("score", 0), "accepted": False,
                          "label": "wrong", "url": wrong.get("link"),
                          "text": strip_body(wrong.get("body", ""))})

    # Two answers under one question must never share an author, which is what makes them
    # independent answers rather than one person restating himself.
    for q in selected_questions:
        authors = [i["author"] for i in items if i["question_id"] == q["id"]]
        assert len(authors) == len(set(authors)), f"{q['id']} repeats an author: {authors}"

    (out / "questions.jsonl").write_text("".join(json.dumps(q) + "\n" for q in selected_questions))
    (out / "answers.jsonl").write_text("".join(json.dumps(i) + "\n" for i in items))
    labels = [{"answer_id": i["answer_id"], "label": i["label"], "by": "community",
               "rule": i["selector"]} for i in items]
    (out / "labels-community.jsonl").write_text("".join(json.dumps(l) + "\n" for l in labels))

    correct = sum(1 for i in items if i["label"] == "correct")
    digest = hashlib.sha256((out / "answers.jsonl").read_bytes()).hexdigest()[:16]
    print(f"{len(selected_questions)} questions, {len(items)} items "
          f"({correct} correct, {len(items) - correct} wrong), answers digest {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
