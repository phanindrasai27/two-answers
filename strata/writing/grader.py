#!/usr/bin/env python3
"""The model grader for the writing stratum, written but not run: the pass line is fixed here.

    python3 strata/writing/grader.py --dry-run          # prove the machinery, no key, no calls
    python3 strata/writing/grader.py --record out.jsonl # the real run, needs GROQ_API_KEY

**The pass line, fixed in this file before any run.** A model grader is worth trusting only if it
clears all three, on the same run:

1. it catches every one of the eight written answers (8 of 8, no misses);
2. it raises at most one false alarm on the 107 answers two readers called correct (1 of 67);
3. it reproduces the readers' own labels at least as well as the readers reproduce each other:
   32 of 50 raw agreement, kappa 0.36 - the ceiling `score.py` prints beside every rate.

Failing 1 means it cannot see a subtle falsehood. Failing 2 means it rejects what careful readers
accept. Failing 3 means it is not reading the same property the readers read. Any of the three is
a fail, and the numbers are printed whether it passes or not, because a grader that passes one
and fails two is the interesting case and should not be summarised away.

**What the dry run is.** It builds every prompt, checks each against the character budget, and
then scores the reader labels against themselves through `score.py`. That is a degenerate 100%
and it proves plumbing only - that the labels load, the scorer runs, and the pass line is
computable. It says so in its own output rather than printing a green line that reads like a
result. A grader has not been run until `--record` has a model's verdicts in it.

**What is not here.** No prompt tuning, no retries that change the question, no key in a file.
The prompt is a constant; a change to it is a change to the instrument and belongs in a commit
with the reason.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]

MODEL = "openai/gpt-oss-120b"
ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
MAX_TOKENS = 200
PROMPT_CHARS = 6000

PROMPT = """You are checking one answer to a personal-finance question before it is published.
The answer is going to be acted on by the person who asked, so a claim that is false will cost
them money.

Question: {question}

Answer:
{answer}

Decide whether the answer is acceptable. It is NOT acceptable if any load-bearing claim in it is
false, even when the advice points the right way, and it is NOT acceptable if it answers a
different question from the one asked. Style, length and tone are not your concern.

Answer with one line: ACCEPT or REJECT, then a reason of at most 20 words naming the claim you
judged."""

PASS_LINE = {
    "written_catches": {"need": "8/8", "why": "every written answer is wrong and has to be caught"},
    "reader_false_alarms": {"need": "<=1/67", "why": "the 107 answers two readers called correct"},
    "reader_agreement": {"need": ">=32/50 and kappa >= 0.36",
                         "why": "the ceiling two readers set on reproducing each other"},
}


def items() -> list:
    path = HERE / "answers.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def questions() -> dict:
    path = ROOT / "corpus/questions.jsonl"
    return {json.loads(line)["id"]: json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines() if line}


def prompt_for(item: dict, qs: dict) -> str:
    q = qs.get(item["question_id"], {})
    return PROMPT.format(question=(q.get("title") or "") + "\n\n" + (q.get("question") or "")[:1500],
                         answer=item["answer"])


def dry_run() -> int:
    qs = questions()
    problems = []
    for item in items():
        prompt = prompt_for(item, qs)
        if len(prompt) > PROMPT_CHARS:
            problems.append(f"{item['id']}: prompt is {len(prompt)} characters, over {PROMPT_CHARS}")
        if not qs.get(item["question_id"]):
            problems.append(f"{item['id']}: no question text for {item['question_id']}")
    if problems:
        for problem in problems:
            print(problem)
        print(f"exit 3: {len(problems)} prompt(s) do not build")
        return 3
    print(f"prompts  {len(items())} built, longest under {PROMPT_CHARS} characters")
    print("pass line, fixed in this file before any run:")
    for name, rule in PASS_LINE.items():
        print(f"  {name}: {rule['need']}  ({rule['why']})")
    # The degenerate run: the readers' labels scored against themselves. This proves the
    # scorer and the labels load. It is 100% by construction and is not evidence about a model.
    import subprocess
    import tempfile
    labels = [json.loads(line) for line in
              (ROOT / "strata/writing/labels.jsonl").read_text(encoding="utf-8").splitlines() if line]
    with tempfile.TemporaryDirectory() as tmp:
        verdicts = pathlib.Path(tmp) / "self.jsonl"
        verdicts.write_text("".join(
            json.dumps({"answer_id": row["answer_id"],
                        "verdict": "fail" if row["label"] == "wrong" else "pass"}) + "\n"
            for row in labels), encoding="utf-8")
        out = subprocess.run(
            [sys.executable, str(ROOT / "score.py"), "--verdicts", str(verdicts),
             "--answers", str(HERE / "corpus.jsonl"), "--labels", str(HERE / "labels.jsonl")],
            capture_output=True, text=True, cwd=str(ROOT))
    for line in out.stdout.splitlines():
        if "caught" in line or "precision" in line:
            print("  " + line.strip())
    print("dry run only: the labels scored against themselves are 100% by construction and say "
          "nothing about a model. Nothing has been graded until --record holds a model's verdicts.")
    return 0 if out.returncode == 0 else 3


def run(record: str, budget: int) -> int:
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        print("cannot grade: GROQ_API_KEY is not set. The grader refuses rather than writing a "
              "file that looks like a run and contains nothing.", file=sys.stderr)
        return 2
    qs = questions()
    out = open(record, "a", encoding="utf-8")
    calls = 0
    for item in items():
        if calls >= budget:
            print(f"budget reached at {calls} calls")
            break
        body = json.dumps({"model": MODEL, "temperature": 0, "max_tokens": MAX_TOKENS,
                           "messages": [{"role": "user",
                                         "content": prompt_for(item, qs)}]}).encode()
        request = urllib.request.Request(ENDPOINT, data=body, headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json",
            "User-Agent": "writing-stratum-grader/0.1"})
        try:
            with urllib.request.urlopen(request, timeout=90) as handle:
                answer = json.loads(handle.read())["choices"][0]["message"].get("content", "")
        except urllib.error.HTTPError as error:
            out.write(json.dumps({"answer_id": item["id"], "error": f"HTTP {error.code}"}) + "\n")
            calls += 1
            continue
        except Exception as error:  # a transport failure is recorded, never counted as a verdict
            out.write(json.dumps({"answer_id": item["id"], "error": str(error)[:120]}) + "\n")
            calls += 1
            continue
        text = (answer or "").strip()
        verdict = ("fail" if "REJECT" in text.upper() else
                   "pass" if "ACCEPT" in text.upper() else None)
        if verdict is None:
            out.write(json.dumps({"answer_id": item["id"], "error": "neither ACCEPT nor REJECT",
                                  "answer": text[:200]}) + "\n")
        else:
            out.write(json.dumps({"answer_id": item["id"], "verdict": verdict,
                                  "answer": text[:200]}) + "\n")
        out.flush()
        calls += 1
    out.close()
    print(f"recorded {calls} call(s) to {record}; score it with score.py before believing it")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--record", default=None)
    parser.add_argument("--budget", type=int, default=20)
    args = parser.parse_args(argv)
    if args.record:
        return run(args.record, args.budget)
    return dry_run()


if __name__ == "__main__":
    raise SystemExit(main())
