# Team Four: what to build next

**Build `nullcheck`: one command that tells a team whether their checker beats the cheapest thing that could produce the same verdicts, and what it costs as a filter.**

```
$ python3 debate/tools/nullcheck.py strata/writing/runs/grader-107-groq.jsonl
frame        agreed: 30 both-correct against 21 neither-correct
checker      balanced accuracy 0.6095  (51 judged)
null (length) balanced accuracy 0.6095  at its best threshold (reject the 42 shortest), against 0.5738 the other way
             it ties the checker exactly at that threshold
difference   +0.0000   95% interval [-0.1250, +0.1346]  (2000 bootstrap draws)
as a filter  per 100 items: 17.6 reviews skipped, 2.0 wrong answers admitted unreviewed
break-even   at 5 minutes a review, 88 minutes saved against 2.0 escaped wrong answers
             so the filter pays only if one escaped wrong answer costs more than 45 minutes of someone's time
verdict      not established: the null is inside the interval            exit=1
```

It takes the caller's own verdicts, their own labels and their own answer texts. Nothing in it depends on our corpus, our readers or our prompt, so it survives the corpus changing and it is not a benchmark.

**The question it answers.** Not "is this grader good" - that question is not answerable here - but "should I keep paying for it". Two numbers decide that: the reviews a filter skips and the wrong answers it admits unreviewed. On this data the grader skips 17.6 reviews per 100 and admits 2.0 wrong answers, so at five minutes a review it saves 88 minutes and buys 2.0 escapes: **it pays only if one escaped wrong answer costs more than 45 minutes of someone's time.** (The full-frame figure was 18 minutes; the method is the same and the population is the difference.) That is the condition the ecosystem has never stated, and it is arithmetic, not judgement.

**What would make it fail.** If a team's stream has almost no wrong answers, the false alarms dominate and the filter's price is negative whatever the balanced accuracy says - the tool must print that, and it does, because the break-even goes to infinity when nothing wrong gets through. Second failure: one feature. If length is not the cheapest correlate in a domain - citations, hedges, question length - the null is too weak and the checker passes cheaply. The next feature is a flag, not a rewrite, and the tool should refuse to pass a checker whose margin is inside the interval rather than round it up.

**What it means for this ecosystem.** Stop selling the grader as a reader. It is a triage device with a published price: heavy-handed, 85 percent rejection, and worth its cost only where an escaped wrong answer is expensive. That is a real product with a real buyer - the team whose wrong answers reach customers - and it is the only claim the numbers support.

**Why not the other three.** More labels: two readers disagree on 39 items and a third does not resolve them; it adds a number, not information. A bigger model: the null is about the instrument, and a stronger model with the same threshold prints the same 2x2. A benchmark: the supply wall is exactly what killed my round-one build, and nullcheck needs no supply at all - it runs on whatever the caller already has.

One command, one number, exit 1 when the number does not support the claim. That is the whole proposal.
