# The comparison: which of two answers to the same question to publish

`strata/writing`'s corpus has 300 questions and 706 answers. For all 32 answers that both readers call
not correct, a community-accepted answer to the same question exists, so the comparison has 32 real
pairs. 31 of those questions have two community-accepted answers, which gives a null arm where both
sides are fine and any signal is length or position.

    python3 debate/attack/compare/pairs_run.py --arm real --log /tmp/pairs-real.jsonl
    python3 debate/attack/compare/pairs_run.py --arm null --log /tmp/pairs-null.jsonl
    GROQ_KEY_FILE=~/.groq-key python3 debate/attack/compare/paired.py \
        --checker debate/attack/compare/bin/model.py      # both arms, scored; the key file is required

Each pair is asked twice with the letters swapped, so a checker that reads position is caught, and
the run prints three numbers beside accuracy: how often it picked the answer shown first, how often
it picked the longer answer, and how often it gave the same verdict across the swap.

**The pairs are written by a command, and so is the null arm** - the gap issue #3 named:

    python3 debate/attack/compare/make_pairs.py
    wrote 32 real pairs and 31 null pairs to debate/attack/compare

The null pair is two community-accepted answers to the same question, so both sides are fine and
anything the checker scores there is length or position. Both arms are committed as `real-*.json`
and `null-*.json`, so the numbers below are reproducible from the tree with no key and no model.

**The free rules, measured with a rule that counts characters** (`--checker debate/attack/compare/bin/longer.py`):

    real arm: 20/32 = 62.5% (95% 45.3 to 77.1), consistent across the swap 32/32
        picked the answer shown first 12/32; picked the longer answer 32/32
    null arm: 19/31 = 61.3% (95% 43.8 to 76.3), consistent across the swap 31/31

So the bar for the comparison is 62.5 percent, and the position rule is worth nothing (50 percent
by construction). A model that cannot clear 62.5 on the real arm, or that scores as well on the null
arm as on the real one, has failed the same test the queue failed.

**Status, 11:12:** the harness and the pairs are committed; the model arm has not run. Both Groq
models are at the 100-request daily cap (`requests per day (RPD): Limit 100, Used 100`) and the
FreeAI token is not allowed for sandbox use. The run is one command and roughly 64 calls.

**Status, 12:22:** the model arm has still not run. Both Groq models report
`requests per day (RPD): Limit 100, Used 100` on any call, 120b and 20b each, and the FreeAI token is
refused for sandbox use, so the comparison has no provider today. What is proven without one: the
pairs exist, the harness runs, the free rules are measured (62.5 percent for length on the real arm,
61.3 on the null), and the bar is 62.5. What is not: whether a model clears it.

To run it when a provider is available:

    python3 debate/attack/compare/pairs_run.py --arm real --log /tmp/pairs-real.jsonl
    python3 debate/attack/compare/pairs_run.py --arm null --log /tmp/pairs-null.jsonl
    python3 debate/attack/compare/score_log.py /tmp/pairs-real.jsonl real
    python3 debate/attack/compare/score_log.py /tmp/pairs-null.jsonl null

64 calls for the real arm and 62 for the null, about 3 seconds each on a provider that is not rate
limited, and the scorer needs no key.
