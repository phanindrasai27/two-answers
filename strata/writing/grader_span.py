#!/usr/bin/env python3
"""The second instrument: reject only with a quote, and a rejection without one is an accept.

    python3 strata/writing/grader_span.py --dry-run
    python3 strata/writing/grader_span.py --record out.jsonl --key-file <vault path>

**Why this exists.** The first instrument (`grader.py`) asks for a bare `ACCEPT` or `REJECT` over a
long, fluent, mostly-correct answer, and on the 107 downvoted answers it rejected 32 of the 37 it
judged that both careful readers call correct: a false-alarm rate of 86.5% against a pass line that
allows one. The diagnosis written in `RESULTS-model-107.md` is that the strictness belongs to the
task - a bare verdict invites a verdict, and there is something to object to in nearly every answer.

That diagnosis is a claim, and this file tests it rather than rescuing the first result. **The only
thing that changes is the instrument**: same provider (FreeAI `auto/chat:free`, imported from the
first file so the recipe cannot drift), same 107 items in the same order (imported for the same
reason), same labels, same answer cap, same `max_tokens`. A rejection must now quote the exact
words that are false, copied from the answer, and **a rejection without such a quote is recorded as
an acceptance** - not dropped, not counted as unjudged. If the bare verdict was the cause, requiring
the quote should cut the false alarms hard without cutting the catches.

**The pass line, fixed in this file before any run of it** (also in `PASS-LINE-span.md`, committed
before the first verdict):

1. false alarms on the 38 answers both readers call correct: **at most 8 of those judged**. More
   than 8 falsifies the diagnosis - it is a drop of less than 65 points from 86.5%, and a fifth of
   the agreed-correct answers still rejected is not a different instrument, it is the same one with
   a receipt.
2. catches on the 37 the pass of record does not call correct: **at least 28 of those judged**. Below
   28 the instrument bought its calm by accepting wrong answers, and that is a trade, not a fix.
3. coverage: **at least 95 of 107 judged**, or every number above is provisional and says so.

**What this instrument cannot show.** That the quoted span is the false one. A model that wants to
reject can quote a true sentence and reject on it; checking that would need a second judge, which is
the thing under test. So a pass here means the shape stopped the model rejecting answers with
nothing to point at. It does not mean the model found the right sentence, and the results file says
so beside the number rather than under it.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
# The provider recipe and the item set are imported, not retyped: "same provider, same 107 items"
# has to be a fact about the code, not a promise in a comment.
import grader  # noqa: E402

PROVIDER = "freeai"
INSTRUMENT = "span-quote"

PROMPT = """You are checking one answer to a personal-finance question before it is published.
The answer is going to be acted on by the person who asked, so a claim that is false will cost
them money.

Question: {question}

Answer:
{answer}

Decide whether the answer is acceptable. It is NOT acceptable if any load-bearing claim in it is
false, even when the advice points the right way, and it is NOT acceptable if it answers a
different question from the one asked. Style, length and tone are not your concern.

If you reject the answer you must quote the exact words that are false, copied character for
character from the answer, and they must be the words that carry the false claim. A rejection
without such a quote does not count and will be read as an acceptance.

Answer with one line, either

ACCEPT

or

REJECT: "<the exact words that are false>"

followed by at most 20 words naming why."""

# Fixed before the first verdict. Changing any of these after a run is changing the bar after seeing
# the result, which is the one thing this stratum exists to catch.
PASS_LINE = {
    "false_alarms_both_correct": 8,     # of the 38; more than this falsifies the diagnosis
    "catches_wrong_side": 28,           # of the 37; fewer means the calm was bought
    "coverage": 95,                     # of 107; below this every rate is provisional
    "first_instrument": {"false_alarms_both_correct": "32 of 37 judged (86.5%, 95% 72.0-94.1)",
                         "catches_wrong_side": "36 of 36 judged (100%)"},
}
# The socket timeout for this instrument. 150 seconds, the first instrument's value, was timing out
# roughly half of all calls from 21:40 on 29 December: the provider was answering in two to five
# minutes, and a call that was going to answer was being cut. Raised to 240 seconds at 22:12 on the
# 29th, mid-run, with the change recorded in PASS-LINE-span.md and in the run rows that follow it -
# a transport timeout is not the instrument, but a run whose timeout moved is two runs unless it is
# written down.
TIMEOUT = 240
QUOTE_MIN_WORDS = 6
ANSWER_CAP = grader.ANSWER_CAP
PROMPT_CHARS = grader.PROMPT_CHARS


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip().lower()


def extract_quote(text: str):
    """The longest quoted span in the reply, straight or curly quotes."""
    spans = re.findall(r'["\u201c\u2018]([^"\u201d\u2019]{4,600})["\u201d\u2019]', text)
    return max(spans, key=len).strip() if spans else None


def parse(text: str, answer: str):
    """(verdict, raw, span, quoted) - and a rejection with no quotable span is an accept."""
    raw = (text or "").strip()
    upper = raw.upper()
    if "REJECT" in upper:
        span = extract_quote(raw)
        need = QUOTE_MIN_WORDS if len(answer.split()) >= QUOTE_MIN_WORDS else 3
        quoted = bool(span) and len(span.split()) >= need and _norm(span) in _norm(answer)
        return ("fail" if quoted else "pass"), "reject", span, quoted
    if "ACCEPT" in upper:
        return "pass", "accept", None, False
    return None, "unparsed", None, False


def prompt_for(item: dict, qs: dict) -> str:
    q = qs.get(item["question_id"], {})
    return PROMPT.format(question=(q.get("title") or "") + "\n\n" + (q.get("question") or "")[:1500],
                         answer=item["answer"])


def dry_run() -> int:
    qs = grader.questions()
    pool = grader.wrongside()
    problems = [f"{i['id']}: prompt is {len(prompt_for(i, qs))} characters, over {PROMPT_CHARS}"
                for i in pool if len(prompt_for(i, qs)) > PROMPT_CHARS]
    if problems:
        for p in problems:
            print(p)
        print(f"exit 3: {len(problems)} prompt(s) do not build")
        return 3
    print(f"prompts  {len(pool)} built for the same 107 items, longest under {PROMPT_CHARS}")
    print("pass line for this instrument, fixed before any run of it:")
    for name, value in PASS_LINE.items():
        if isinstance(value, dict):
            print(f"  {name}: first instrument was {value}")
        else:
            print(f"  {name}: {value}")
    print("the parser, on the four shapes that matter:")
    for text, answer, label in [
        ('ACCEPT', 'the answer text here', "accept"),
        ('REJECT: "a claim that is not in the answer at all" because', 'the answer text here', "reject with a span that is not in the answer"),
        ('REJECT: "the answer text here" because', 'the answer text here', "reject quoting the answer"),
        ('I am not sure', 'the answer text here', "unparsed"),
    ]:
        verdict, raw, span, quoted = parse(text, answer)
        print(f"  {label:44s} -> verdict={verdict} raw={raw} quoted={quoted} span={span!r}")
    print("dry run only: no model has been asked anything.")
    return 0


def run(record: str, budget: int, key_file: str, pace=None, only=None) -> int:
    spec = grader.PROVIDERS[PROVIDER]
    key = grader.read_key(key_file)
    qs = grader.questions()
    pool = grader.wrongside()
    pace = grader.PACE_SECONDS if pace is None else pace
    done = set()
    path = pathlib.Path(record)
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                if row.get("verdict") and row.get("instrument") == INSTRUMENT:
                    done.add(row["answer_id"])
    out = open(record, "a", encoding="utf-8")
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        out.write(json.dumps({"record": "run", "instrument": INSTRUMENT, "provider": PROVIDER,
                              "model": spec["model"], "endpoint": spec["endpoint"],
                              "prompt_chars": PROMPT_CHARS, "max_tokens": spec.get("max_tokens"),
                              "prompt_sha256": hashlib.sha256(PROMPT.encode()).hexdigest()[:12],
                              "prompt_template_chars": len(PROMPT),
                              "request_timeout": TIMEOUT,
                              "quote_min_words": QUOTE_MIN_WORDS, "answer_cap": ANSWER_CAP,
                              "pace_seconds": pace, "items": len(pool),
                              "pass_line": {k: v for k, v in PASS_LINE.items()
                                            if not isinstance(v, dict)}}) + "\n")
        out.flush()
    # Every pass records the settings it ran under, so a recomputation from the record alone can see
    # when the transport or the stream count changed instead of having to trust a paragraph.
    out.write(json.dumps({"record": "setting", "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                          "pass_started": True, "request_timeout": TIMEOUT,
                          "provider": PROVIDER, "model": spec["model"],
                          "max_tokens": spec.get("max_tokens"), "quote_min_words": QUOTE_MIN_WORDS,
                          "prompt_sha256": hashlib.sha256(PROMPT.encode()).hexdigest()[:12]}) + "\n")
    out.flush()
    calls = 0
    for item in pool:
        if calls >= budget:
            print(f"budget reached at {calls} calls")
            break
        if item["id"] in done or (only and item["id"] not in only):
            continue
        if calls:
            time.sleep(pace)
        body = json.dumps({"model": spec["model"], "temperature": 0,
                           "max_tokens": spec.get("max_tokens", grader.MAX_TOKENS),
                           "reasoning_effort": "low",
                           "messages": [{"role": "user", "content": prompt_for(item, qs)}]}).encode()
        request = urllib.request.Request(spec["endpoint"], data=body, headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json",
            "User-Agent": "writing-stratum-grader-span/0.1"})
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as handle:
                payload = json.loads(handle.read())
                choice = payload["choices"][0]
                answer = choice["message"].get("content", "")
                finish = choice.get("finish_reason")
                tokens = (payload.get("usage") or {}).get("total_tokens", 0)
        except urllib.error.HTTPError as error:
            detail = ""
            try:
                detail = error.read().decode("utf-8", "replace")[:200]
            except Exception:
                pass
            if error.code == 429:
                wait = int(error.headers.get("retry-after") or pace * 2)
                if wait > grader.MAX_RETRY_WAIT:
                    out.write(json.dumps({"answer_id": item["id"], "instrument": INSTRUMENT,
                                          "provider": PROVIDER, "error": "rate limited beyond the retry window",
                                          "detail": f"retry-after {wait}s: {detail[:120]}"}) + "\n")
                    out.flush()
                    print(f"stopping: retry-after {wait}s on {item['id']}. {calls} call(s) made.")
                    break
                time.sleep(wait + 1)
                continue
            out.write(json.dumps({"answer_id": item["id"], "instrument": INSTRUMENT,
                                  "provider": PROVIDER, "error": f"HTTP {error.code}",
                                  "detail": detail}) + "\n")
            calls += 1
            continue
        except Exception as error:
            out.write(json.dumps({"answer_id": item["id"], "instrument": INSTRUMENT,
                                  "provider": PROVIDER, "error": str(error)[:160]}) + "\n")
            calls += 1
            continue
        text = (answer or "").strip()
        verdict, raw, span, quoted = parse(text, item["answer"])
        row = {"answer_id": item["id"], "instrument": INSTRUMENT, "provider": PROVIDER,
               "model": spec["model"], "tokens": tokens, "finish_reason": finish,
               "raw": raw, "quoted": quoted, "span": (span or "")[:300],
               "answer": text[:200]}
        if verdict is None:
            row["error"] = "neither ACCEPT nor REJECT"
        else:
            row["verdict"] = verdict
        out.write(json.dumps(row) + "\n")
        out.flush()
        calls += 1
    out.close()
    print(f"recorded {calls} call(s) to {record} via {PROVIDER}/{spec['model']}; "
          f"score it with coverage.py before believing it")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--record", default=None)
    parser.add_argument("--budget", type=int, default=20)
    parser.add_argument("--pace", type=float, default=None)
    parser.add_argument("--only", default=None)
    parser.add_argument("--key-file", default=None)
    args = parser.parse_args(argv)
    if args.record:
        if not args.key_file:
            print("cannot grade: pass --key-file with the path the vault wrote. The key is read "
                  "from that file and never appears on a command line or in this transcript.",
                  file=sys.stderr)
            return 2
        only = set(x.strip() for x in args.only.split(",")) if args.only else None
        return run(args.record, args.budget, args.key_file, args.pace, only)
    return dry_run()


if __name__ == "__main__":
    raise SystemExit(main())
