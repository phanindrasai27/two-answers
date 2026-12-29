# The length null, in the right direction

29 December 2026. Team four's null is "reject the longest". In `discriminate.py`'s own frame - the
items the grader judged inside the two sets the readers agree on, 30 both-correct and 21
neither-correct, balanced accuracy = (rejected among the 21 + accepted among the 30) / 2 - the
grader's 0.6095 reproduces exactly. Reject-the-longest does not reach it.

    python3 debate/attack/nulls.py

    the grader (groq)               0.952  0.267  0.610
    chars (high)   reject longest   0.857  0.200  0.529
    chars (low)    reject shortest  0.952  0.267  0.610
    random at the same rejection count            0.501
      4000 draws, 97.5th 0.6095; 0.044 of draws reach the grader's 0.6095

Three findings, in order of how much they cost.

**The direction is the finding.** Rejecting the longest answers scores 0.529, nine points below the
grader. Rejecting the shortest - which is the same rule with the sign flipped - scores 0.6095, the
grader's number to four places. The grader is not doing what team four said; it is doing the
opposite, and at this budget it lands on the same score as "keep the nine longest answers".

**It is not one cheap rule that ties, it is four.** Word count, average sentence length, the presence
of a question mark, and raw character count in the low direction all reach 0.6095, because at 42
rejections of 51 they all accept nearly the same nine items. Four rules that read no words reach the
grader's balanced accuracy.

**The strongest null is not a feature at all.** A random rule at the same rejection count reaches
0.6095 in 4.4 percent of 4000 draws, with a mean of 0.501. The grader clears the random floor by
about two items.

None of this rescues the grader and none of it condemns it. It says what the morning already said,
with a sharper null than the one it was said with: at this operating point a rule with no reading in
it scores the same, so whether the grader reads is not established. What would establish it is the
paired design in `paired.py`, which asks the question the accept/reject rate cannot.
