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

def call(key, prompt, tries=6):
    body = json.dumps({"model": MODEL, "temperature": 0, "max_tokens": 900,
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
                wait = 60 + 45 * attempt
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
    a = ap.parse_args()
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
        prompt = PROMPT.format(question=q["title"] + "\n\n" + q["question"],
                               answer=ans["text"][:CAP])
        data, err = call(key, prompt)
        row = {"answer_id": aid}
        if data is None:
            row["error"] = err
        else:
            msg = data["choices"][0]["message"]
            text = (msg.get("content") or "").strip() or (msg.get("reasoning") or "").strip()
            m = re.search(r"\b(\d{1,3})\b", text)
            row["score"] = int(m.group(1)) if m else None
            row["claim"] = re.sub(r"^\s*\d{1,3}\s*[,:.\-\u2013]?\s*", "", text)[:300]
            row["tokens"] = (data.get("usage") or {}).get("total_tokens")
        out.write(json.dumps(row) + "\n"); out.flush()
        if n % 10 == 0: print(f"  {n}/{len(todo)}", flush=True)
        time.sleep(1.2)
    out.close()
    print("done", flush=True)

if __name__ == "__main__":
    main()
