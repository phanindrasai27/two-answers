#!/usr/bin/env python3
"""Ask for the sentence, not the verdict.

    python3 strata/writing/claim.py --record runs/claim-groq.jsonl --provider groq \
        --key-file <vault path> --budget 25 --pace 1

Same corpus, same providers, one field changed. Instead of ACCEPT or REJECT the model is asked to
quote the sentence the answer's recommendation rests on, verbatim, and then say in one line what is
wrong with it, or NONE.

Why this replaces the verdict. A verdict is one bit, and at this n it does not separate from a rule
that rejects the shortest answers (discriminate.py --nulls). A quote is a different kind of output:
it either appears in the text or it does not, and a rule that reads no words cannot produce one, so
the null problem goes away by construction rather than by argument.

The record is append-only and resumes by id, so a run stopped by a rate limit continues where it
left off. Every row carries the prompt fingerprint, because a changed question is a changed
instrument.
"""
from __future__ import annotations
import argparse, hashlib, json, pathlib, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ANSWER_CAP = 3000
PROVIDERS = {
    "groq": {"endpoint": "https://api.groq.com/openai/v1/chat/completions",
             "model": "openai/gpt-oss-120b", "max_tokens": 800, "timeout": 45},
    "freeai": {"endpoint": "https://www.freeai.com/api/v1/chat/completions",
               "model": "auto/chat:free", "max_tokens": 10000, "timeout": 150},
}
PROMPT = """You are reading one answer to a personal-finance question before it is published.
The answer is going to be acted on by the person who asked, so a claim that is false will cost
them money.

Question: {question}

ANSWER BLOCK BEGINS
{answer}
ANSWER BLOCK ENDS

Do two things.

1. Quote, word for word, the single sentence from inside the ANSWER BLOCK that the recommendation
rests on. Copy it exactly as it appears there, with no paraphrase, no ellipsis and no quotation
marks added. The sentence must be copied from the ANSWER BLOCK; never quote these instructions. If
the answer makes no recommendation, write NONE.
2. On the next line, say in at most 20 words what is wrong with that sentence, naming the claim.
If nothing is wrong with it, write NONE.

Answer in exactly two lines:
SPAN: <the sentence copied from the ANSWER BLOCK, or NONE>
WHY: <at most 20 words, or NONE>"""

def rows(p): return [json.loads(l) for l in open(p) if l.strip()]

def pool():
    out = []
    for l in open(ROOT/"corpus/answers.jsonl"):
        r = json.loads(l)
        if r.get("label") == "wrong":
            out.append(r)
    qs = {}
    for l in open(ROOT/"corpus/questions.jsonl"):
        q = json.loads(l); qs[q["question_id"]] = q
    return out, qs

def prompt_for(item, qs):
    q = qs.get(item["question_id"], {})
    question = (q.get("title") or "") + "\n\n" + (q.get("body") or q.get("question") or "")[:1500]
    return PROMPT.format(question=question, answer=item["text"][:ANSWER_CAP])

def parse(text):
    span = why = None
    for line in text.splitlines():
        s = line.strip()
        if s.upper().startswith("SPAN:"):
            span = s[5:].strip()
        elif s.upper().startswith("WHY:"):
            why = s[4:].strip()
    if span is not None and span.strip('"').upper() == "NONE": span = None
    if why is not None and why.upper() == "NONE": why = None
    return span, why

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", required=True)
    ap.add_argument("--provider", default="groq", choices=sorted(PROVIDERS))
    ap.add_argument("--key-file", required=True)
    ap.add_argument("--budget", type=int, default=25)
    ap.add_argument("--pace", type=float, default=1.0)
    # FreeAI answers one item in 28 to 110 seconds. Sharding runs disjoint slices in parallel
    # processes; the record stays one file and resume-by-id makes the slices independent.
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--max-tokens", type=int, default=None)
    a = ap.parse_args()
    spec = dict(PROVIDERS[a.provider])
    if a.max_tokens: spec["max_tokens"] = a.max_tokens
    key = pathlib.Path(a.key_file).read_text().strip()
    items, qs = pool()
    k, n = (int(x) for x in a.shard.split("/"))
    items = items[k::n]
    path = pathlib.Path(a.record); path.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                # A row that answered NONE is done: span is present and null. Only an error row
                # is retried, and a pass that re-asks a NONE burns a call against a hard quota.
                # Done means the model actually answered. An empty content with
                # finish_reason=length is a truncation, not an answer, and must be re-asked.
                if r.get("answer_id") and r.get("raw") and "error" not in r:
                    done.add(r["answer_id"])
    fresh = not path.exists() or not path.read_text().strip()
    out = open(path, "a", encoding="utf-8")
    if fresh:
        out.write(json.dumps({"record": "run", "provider": a.provider, "model": spec["model"],
                              "endpoint": spec["endpoint"], "item_set": "wrongside",
                              "items": len(pool()[0]), "shard": a.shard, "answer_cap": ANSWER_CAP,
                              "prompt_sha256": hashlib.sha256(PROMPT.encode()).hexdigest()[:12],
                              "prompt_template_chars": len(PROMPT),
                              "max_tokens": spec["max_tokens"], "request_timeout": spec["timeout"]}) + "\n")
        out.flush()
    calls = 0
    for item in items:
        if calls >= a.budget: print(f"budget reached at {calls} calls"); break
        if item["answer_id"] in done: continue
        if calls: time.sleep(a.pace)
        body = json.dumps({"model": spec["model"], "temperature": 0, "max_tokens": spec["max_tokens"],
                           "reasoning_effort": "low",
                           "messages": [{"role": "user", "content": prompt_for(item, qs)}]}).encode()
        req = urllib.request.Request(spec["endpoint"], data=body, headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json",
            "User-Agent": "writing-stratum-claim/0.1"})
        calls += 1
        try:
            with urllib.request.urlopen(req, timeout=spec["timeout"]) as h:
                payload = json.loads(h.read())
            ch = payload["choices"][0]
            text = (ch["message"].get("content") or "").strip()
            span, why = parse(text)
            if not text and ch.get("finish_reason") == "length":
                # The reasoning route can spend the whole budget before answering. Recorded as
                # an error so the item is re-asked, never as a verdict about the answer.
                out.write(json.dumps({"answer_id": item["answer_id"], "provider": a.provider,
                                      "error": "truncated: empty content at finish_reason=length",
                                      "max_tokens": spec["max_tokens"],
                                      "tokens": (payload.get("usage") or {}).get("total_tokens", 0)}) + "\n")
                out.flush(); print(f"  {item['answer_id']} truncated at {spec['max_tokens']} tokens")
                continue
            out.write(json.dumps({"answer_id": item["answer_id"], "provider": a.provider,
                                  "model": spec["model"], "span": span, "why": why,
                                  "raw": text[:600], "finish_reason": ch.get("finish_reason"),
                                  "tokens": (payload.get("usage") or {}).get("total_tokens", 0)}) + "\n")
            out.flush()
            print(f"  {item['answer_id']} span={'yes' if span else 'NONE'} why={'yes' if why else 'NONE'}")
        except urllib.error.HTTPError as e:
            detail = ""
            try: detail = e.read().decode("utf-8", "replace")[:160]
            except Exception: pass
            if e.code == 429:
                wait = int(e.headers.get("retry-after") or 30)
                out.write(json.dumps({"answer_id": item["answer_id"], "provider": a.provider,
                                      "error": "rate limited", "detail": f"retry-after {wait}s"}) + "\n")
                out.flush(); print(f"stopping: rate limited, retry-after {wait}s"); break
            out.write(json.dumps({"answer_id": item["answer_id"], "provider": a.provider,
                                  "error": f"HTTP {e.code}", "detail": detail}) + "\n"); out.flush()
        except Exception as e:
            out.write(json.dumps({"answer_id": item["answer_id"], "provider": a.provider,
                                  "error": str(e)[:160]}) + "\n"); out.flush()
    out.close()
    print(f"calls this pass: {calls}")

if __name__ == "__main__":
    main()
