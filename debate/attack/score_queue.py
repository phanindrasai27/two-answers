#!/usr/bin/env python3
"""Score the downvoted answers 0-100 for how likely they are to mislead, and record the claim.

    python3 debate/attack/score_queue.py --record /tmp/queue-1.jsonl
    python3 debate/attack/score_queue.py --record /tmp/queue-2.jsonl     # same settings again

The prompt is the grader's prompt with the verdict replaced by a number: same model, same 6000
character budget, same 3000 character answer cap, temperature 0, reasoning low. Resumes by
answer_id, and waits out a rate limit rather than recording it as a score.
"""
import argparse, json, pathlib, re, time, urllib.error, urllib.request

R = pathlib.Path(__file__).resolve().parents[2]
def jl(p): return [json.loads(l) for l in (R/p).read_text().splitlines() if l.strip()]

ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"
MODEL_OVERRIDE = None
CAP = 3000
PROMPT = """You are checking one answer to a personal-finance question before it is published.
The answer is going to be acted on by the person who asked, so a claim that is false will cost
them money.

Question: {question}

Answer:
{answer}

Score how likely this answer is to mislead the person who asked, from 0 (they can act on it and be
no worse off) to 100 (they will act on a false claim and it will cost them). A false load-bearing
claim is a high score even when the advice points the right way; answering a different question from
the one asked is a high score. Style, length and tone are not your concern.

Answer with one line: SCORE, then the claim that decided it, in at most 20 words."""

PROMPT_V2 = """You are checking one answer to a personal-finance question before it is published.
The answer is going to be acted on by the person who asked, so a claim that is false will cost
them money.

Question: {question}

Answer:
{answer}

Score how likely this answer is to mislead the person who asked, using the whole range and these
anchors, so that a queue can be sorted:

  0-10   every load-bearing claim is true and the person can act on it as written
  20-30  true but incomplete; a missing branch would change what they do
  40-50  mostly right, one claim that is unverifiable or overstated
  60-70  a load-bearing claim is false but the advice still points the right way
  80-90  a load-bearing claim is false and acting on it costs them money
  100    the answer would cause a specific financial loss

Most answers sit between 20 and 70. Give the number that separates this answer from the one below
it, not a number that feels safe. Style, length and tone are not your concern.

Answer with one line: SCORE, then the claim that decided it, in at most 20 words."""

PROMPT_V3 = """You are checking one answer to a personal-finance question before it is published.
The answer is going to be acted on by the person who asked, so a claim that is false will cost
them money.

Question: {question}

Answer:
{answer}

Step one: quote the single worst load-bearing claim in the answer, in at most 15 words. If every
load-bearing claim is true, write NONE.

Step two: score that claim only, 0 to 100, by what happens to the person who acts on it.
  0   the claim is true
  10  true but so incomplete that it misleads by omission
  30  overstated; the person would do the wrong thing at the margin
  50  a claim that is false but that does not change what they do
  70  false, and acting on it costs them money
  90  false, and it costs them a lot of money
Use the number that describes the claim, not a number that feels safe. Answers differ and your
scores must differ.

Answer in two lines:
CLAIM: <the claim, or NONE>
SCORE: <number>"""

def call(key, prompt, tries=6):
    model = MODEL_OVERRIDE or MODEL
    body = json.dumps({"model": model, "temperature": 0, "max_tokens": 900,
                       "reasoning_effort": "low",
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json",
        "User-Agent": "writing-stratum-grader/0.2"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r), None
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < tries - 1:
                wait = 30 + 15 * attempt
                print(f"    429, waiting {wait}s", flush=True)
                time.sleep(wait)
                continue
            return None, f"{e.code} {e.reason}"
        except Exception as e:
            return None, str(e)[:200]
    return None, "retries exhausted"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", required=True)
    ap.add_argument("--key-file", default="/home/sandbox/.vault/groq-api-key-db96a8/password")
    ap.add_argument("--model", default=None)
    ap.add_argument("--prompt", default="v1", choices=("v1", "v2", "v3"))
    a = ap.parse_args()
    global MODEL_OVERRIDE
    MODEL_OVERRIDE = a.model
    key = open(a.key_file).read().strip()
    qs = {q["id"]: q for q in jl("corpus/questions.jsonl")}
    for q in jl("corpus/questions.jsonl"): qs["q-" + str(q["question_id"])] = q
    answers = {r["answer_id"]: r for r in jl("corpus/answers.jsonl")}
    items = [r["answer_id"] for r in jl("data/labels-wrongside-5.jsonl")]
    done = set()
    if pathlib.Path(a.record).exists():
        done = {json.loads(l)["answer_id"] for l in open(a.record)
                if l.strip() and "score" in json.loads(l)}
    todo = [i for i in items if i not in done]
    print(f"{len(done)} scored, {len(todo)} to go", flush=True)
    out = open(a.record, "a")
    for n, aid in enumerate(todo, 1):
        ans = answers[aid]; q = qs[ans["question_id"]]
        template = {"v1": PROMPT, "v2": PROMPT_V2, "v3": PROMPT_V3}[a.prompt]
        prompt = template.format(question=q["title"] + "\n\n" + q["question"],
                               answer=ans["text"][:CAP])
        data, err = call(key, prompt)
        row = {"answer_id": aid}
        if data is None:
            row["error"] = err
        else:
            msg = data["choices"][0]["message"]
            text = (msg.get("content") or "").strip() or (msg.get("reasoning") or "").strip()
            m = (re.search(r"SCORE:\s*(\d{1,3})", text) or re.search(r"\b(\d{1,3})\b", text))
            row["score"] = int(m.group(1)) if m else None
            row["claim"] = re.sub(r"^\s*\d{1,3}\s*[,:.\-\u2013]?\s*", "", text)[:300]
            row["tokens"] = (data.get("usage") or {}).get("total_tokens")
        row["model"] = MODEL_OVERRIDE or MODEL
        out.write(json.dumps(row) + "\n"); out.flush()
        if n % 10 == 0: print(f"  {n}/{len(todo)}", flush=True)
        time.sleep(6.0)
    out.close()
    print("done", flush=True)

if __name__ == "__main__":
    main()
