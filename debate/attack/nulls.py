#!/usr/bin/env python3
"""Is reject-the-longest the strongest cheap null? Reproduce the 2x2 first, then test the alternatives.

    python3 debate/attack/nulls.py

The frame is discriminate.py's: the items the grader judged that fall in the two sets the readers
agree on - 30 both call correct, 21 neither calls correct. Balanced accuracy is
(rejected among the 21 + accepted among the 30) / 2, which reproduces 0.6095 for the grader.

Every null rejects the same number of items the grader rejected (42 of the 51) and is scored the
same way. A null that reaches the grader's number means the grader's advantage is what any rule at
that budget gets. The random row is the honest floor: 2000 draws at the same rejection count.
"""
import json, pathlib, random, re, statistics

R = pathlib.Path(__file__).resolve().parents[2]
def jl(p): return [json.loads(l) for l in (R/p).read_text().splitlines() if l.strip()]

pass_rec = {r["item_id"]: r["verdict"] for r in jl("data/labels-wrongside-5.jsonl")}
r2 = {r["item_id"]: r["verdict"] for r in jl("blind/labels-r2-wrongside.jsonl")}
item_of = {r["answer_id"]: r["item_id"] for r in jl("data/labels-wrongside-5.jsonl")}
byid = {r["answer_id"]: r for r in jl("corpus/answers.jsonl")}
rows = [r for r in jl("strata/writing/runs/grader-107-groq.jsonl") if r.get("verdict")]
verdict = {r["answer_id"]: r["verdict"] for r in rows}
qs = {q["id"]: q for q in jl("corpus/questions.jsonl")}
for q in jl("corpus/questions.jsonl"): qs["q-" + str(q["question_id"])] = q

both = [a for a in verdict if pass_rec[item_of[a]] == "correct" and r2[item_of[a]] == "correct"]
neither = [a for a in verdict if pass_rec[item_of[a]] != "correct" and r2[item_of[a]] != "correct"]
items = both + neither

STOP = set("the a an and or of to in for on with is are was were be been it its this that as at by "
           "from you your i my me we our they their he she not no if but so than then there what which "
           "who when where how why do does did can could would should will just about into over under "
           "more most less least very much many any all some".split())
def words_of(t): return {w for w in re.findall(r"[a-z]{3,}", t.lower()) if w not in STOP}
HEDGE = re.compile(r"\b(maybe|might|could|generally|typically|usually|often|probably|likely|"
                   r"it depends|in general|roughly|about)\b", re.I)

def feats(a):
    t = byid[a]["text"]
    q = qs[byid[a]["question_id"]]
    question = q["title"] + " " + q["question"]
    sents = [s for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]
    return {
        "chars": len(t),
        "words": len(t.split()),
        "sentences": len(sents),
        "digits": len(re.findall(r"\d[\d,\.]*", t)),
        "percentages": t.count("%"),
        "claims_with_a_number": sum(1 for s in sents if re.search(r"\d", s)),
        "hedges": len(HEDGE.findall(t)),
        "avg_sentence_words": len(t.split()) / max(1, len(sents)),
        "question_overlap": len(words_of(t) & words_of(question)) / max(1, len(words_of(question))),
        "asks_a_question": t.count("?"),
    }

def ba(rej):
    tpr = sum(1 for a in neither if rej[a]) / len(neither)
    tnr = sum(1 for a in both if not rej[a]) / len(both)
    return tpr, tnr, (tpr + tnr) / 2

K = sum(1 for a in items if verdict[a] == "fail")
gt, gn, gba = ba({a: verdict[a] == "fail" for a in items})
print(f"judged {len(verdict)}; both-correct {len(both)}, neither-correct {len(neither)}; "
      f"grader rejects {K} of {len(items)}")
print(f"{'rule':30s} {'TPR':>6s} {'TNR':>6s} {'BA':>6s}")
print(f"{'the grader (groq)':30s} {gt:6.3f} {gn:6.3f} {gba:6.3f}")

F = {a: feats(a) for a in items}
best = ("", -1)
for name in next(iter(F.values())):
    for d in ("high", "low"):
        order = sorted(items, key=lambda a: F[a][name], reverse=(d == "high"))
        rej = {a: i < K for i, a in enumerate(order)}
        t, n, v = ba(rej)
        mark = "  <-- beats the grader" if v > gba else ""
        if v > best[1]: best = (f"{name} ({d})", v)
        print(f"{name + ' (' + d + ')':30s} {t:6.3f} {n:6.3f} {v:6.3f}{mark}")

random.seed(11); draws = []
for _ in range(4000):
    pick = set(random.sample(items, K))
    draws.append(ba({a: a in pick for a in items})[2])
draws.sort()
at_or_above = sum(1 for v in draws if v >= gba) / len(draws)
print(f"{'random at the same rejection count':30s} {'':6s} {'':6s} {statistics.mean(draws):6.3f}"
      f"   4000 draws, 97.5th {draws[int(.975*len(draws))]:.4f}; "
      f"{at_or_above:.3f} of draws reach the grader's {gba:.4f}")
print(f"\nbest cheap feature: {best[0]} at {best[1]:.4f}; grader {gba:.4f}")
