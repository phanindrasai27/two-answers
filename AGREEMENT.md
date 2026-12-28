# Agreement between the two readers

Not yet computed. `blind/labels-r1.jsonl` is committed, and `blind/labels-r1.sha256` holds the
commitment to it, so the first reader's labels cannot change after the second reader's file lands.

When `blind/labels-r2.jsonl` is committed:

```console
$ python3 agreement.py --a blind/labels-r1.jsonl --b blind/labels-r2.jsonl
```

and the result goes here, with the count each rate is out of. Until then the only agreement this
repository can report is a reader against the community's own signal, which is a selector and not a
second reader:

```console
$ python3 agreement.py --a blind/labels-r1.jsonl --b community-for-sample.jsonl --against-community
agreement  reader against the community's own signal (a selector, not a second reader)
  33 of 50 items agree (66.0%, 95% 52.2 to 77.6%)
  expected by chance 45.0%, kappa 0.38
```

That number is not published as agreement between readers and should not be quoted as if it were:
the community's votes chose the items, so agreeing with them measures the selector, not the label.
What it does say is worth keeping in view. The two sides of the selector are not equally reliable:

| stratum | reader's label | items |
|---|---|---|
| accepted or high-scored | correct | 24 of 25 |
| accepted or high-scored | partial | 1 of 25 |
| downvoted | correct | 12 of 25 |
| downvoted | partial | 4 of 25 |
| downvoted | wrong | 9 of 25 |

A downvote is a weak signal: on this sample, a downvoted answer was more likely to be judged
correct than wrong. That is why `score.py` prints what its wrong side is made of, and why
`--harsher` exists.
