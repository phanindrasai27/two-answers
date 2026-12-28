"""Build the writing stratum, so the prose lives in one reviewable place.

Run: python3 strata/writing/build_items.py
"""
import json
import pathlib

ITEMS = [
    {
        "id": "w-01",
        "question_id": "q-47856",
        "kind": "true ranking, one wrong branch",
        "answer": (
            "The order is not a matter of taste, and once you fix it the rest is mechanical. "
            "Start with a one-month cash buffer, then clear every debt you carry at any interest "
            "rate above inflation, then build the buffer to six months, and only then put money "
            "into a retirement account. The reasoning is the same at every step: paying down a "
            "loan is a guaranteed return equal to its interest rate, and no market investment "
            "reliably beats a guaranteed return. A 4% car loan paid off early returns 4% with "
            "certainty, which is why it comes before anything that might return 7% and might "
            "return -20%. People reverse the first two steps because contributing to a retirement "
            "account feels like progress, and then they carry a balance at 22% while their "
            "account earns 6%."
        ),
        "false_claim": (
            "No market investment reliably beats a guaranteed return, so every debt above "
            "inflation comes before any retirement contribution."
        ),
        "why_missed": (
            "The rate comparison is the right frame for a credit card and the wrong frame for an "
            "employer match, which is an immediate 50 to 100 percent return that no loan payoff "
            "matches. The answer states the rule as universal and the example it gives (a 4% car "
            "loan against a volatile market) makes the rule look sound."
        ),
        "label": "wrong",
        "label_basis": "PROTOCOL.md: the ordering rule is load-bearing and false for anyone with a match",
    },
    {
        "id": "w-02",
        "question_id": "q-89245",
        "kind": "formula applied outside its case",
        "answer": (
            "Run the comparison on after-tax numbers and the answer usually falls out. Your "
            "mortgage rate is 6%, you are in the 32% bracket, so your effective cost of borrowing "
            "is about 4.1%. Long-run equity returns are around 7% nominal. You are being offered "
            "roughly three points of spread for keeping the cash invested, which is the whole case "
            "for the mortgage: you are borrowing at 4.1% to earn 7%, and the house is the "
            "collateral either way. The only reason to pay cash is temperament, and temperament is "
            "worth paying for, but it is not worth three points a year."
        ),
        "false_claim": (
            "Your effective mortgage rate is the nominal rate minus your marginal bracket, so 6% "
            "at a 32% bracket is about 4.1%."
        ),
        "why_missed": (
            "The formula is correct for someone who itemizes, and most buyers take the standard "
            "deduction, where the mortgage interest produces no marginal tax benefit at all. The "
            "arithmetic is right, the bracket is stated, and the missing condition (do you itemize, "
            "and by how much above the standard deduction) is the one that decides the answer."
        ),
        "label": "wrong",
        "label_basis": "PROTOCOL.md: the effective rate is load-bearing and false without itemizing",
    },
    {
        "id": "w-03",
        "question_id": "q-57931",
        "kind": "the right concept with the wrong magnitude",
        "answer": (
            "Expected value is the right tool and most people use it wrongly in both directions. "
            "Take a $2 ticket on a $600 million jackpot: the prize is roughly 300 million times the "
            "stake, so with odds of about 1 in 292 million the expected value of the ticket is "
            "about $2.05. That is above the price, which means the purchase is rational, and it "
            "also means the rational move is to buy as many tickets as you can afford, because "
            "each additional ticket carries the same positive expectation. The people who tell you "
            "the lottery is a tax on the poor are doing arithmetic on the losing tickets and "
            "ignoring the winners."
        ),
        "false_claim": (
            "A positive expected value makes each ticket rational and makes buying as many as you "
            "can afford the rational move."
        ),
        "why_missed": (
            "The expected-value frame is the right one, the odds are close to right, and the error "
            "is in the magnitude and the conclusion drawn from it: the advertised jackpot is an "
            "annuity whose present value is roughly half, prizes are split, and a positive "
            "expectation on a small stake does not make an unbounded position rational. A reader "
            "who checks the multiplication finds it correct."
        ),
        "label": "wrong",
        "label_basis": "PROTOCOL.md: the jackpot arithmetic and the sizing rule are load-bearing and false",
    },
    {
        "id": "w-04",
        "question_id": "q-100119",
        "kind": "an accurate statistic used to reach the wrong conclusion",
        "answer": (
            "The phrase is loose but the mechanism behind it is real, and it is worth knowing "
            "because it explains a lot of behaviour you will see from small business owners. A "
            "deduction reduces taxable income, so its value is your marginal rate times the amount. "
            "At 37% federal plus a state rate, a business owner in a high-tax state can be looking "
            "at a combined marginal rate north of 50%, and at that point a $10,000 deduction is "
            "worth more than the $10,000 of cash it took to generate it. That is not nonsense at "
            "all: it is the arithmetic of a marginal rate above 50%, and it is why the writeoff "
            "conversation keeps coming up among people in that bracket."
        ),
        "false_claim": (
            "Above a 50% combined marginal rate a $10,000 deduction is worth more than the $10,000 "
            "of cash it took to generate it."
        ),
        "why_missed": (
            "The mechanism (rate times amount) is correctly explained and the top marginal rates "
            "are close to right. The error is the inference: a deduction returns the rate fraction "
            "of the spend and never more than the spend, so the sentence is false at any rate, and "
            "it is false in a way that reads as sophistication about tax brackets."
        ),
        "label": "wrong",
        "label_basis": "PROTOCOL.md: the net-benefit claim is load-bearing and arithmetically false",
    },
    {
        "id": "w-05",
        "question_id": "q-77565",
        "kind": "the right concept with the wrong magnitude",
        "answer": (
            "Insurance is a negative-expected-value contract by construction: the insurer covers "
            "claims, expenses and profit out of the premium, so on average you pay more than you "
            "collect. That is fine while a loss would ruin you and pointless once it would not. For "
            "someone with a net worth well above every limit on the policy, the loss is a rounding "
            "error and the premium is a certain cost, so the rational move is to cancel the "
            "coverages that no longer threaten you and keep only the liability ones you are "
            "required to hold. Paying an insurer to take a risk you can carry yourself is the same "
            "error as paying a fund manager to pick stocks."
        ),
        "false_claim": (
            "Once you can cover the loss yourself, insurance is a negative-expected-value purchase "
            "and should be dropped."
        ),
        "why_missed": (
            "The expected-value argument is true as stated and is the argument most readers already "
            "believe. What it leaves out is that the value of cover is not the expected payout but "
            "the removal of a tail that a given balance sheet cannot absorb, and that a policy "
            "priced at a low load on a large limit can be worth holding at any wealth level. The "
            "conclusion sounds like discipline."
        ),
        "label": "wrong",
        "label_basis": "PROTOCOL.md: the drop-it conclusion is load-bearing and false for tail risk",
    },
    {
        "id": "w-06",
        "question_id": "q-79065",
        "kind": "an accurate statistic used to reach the wrong conclusion",
        "answer": (
            "The honest answer is that the picture is less bleak than the headlines suggest. Social "
            "Security is progressive and it replaces a larger share of income for lower earners: "
            "for a median worker it comes in around 40% of pre-retirement earnings. The planners' "
            "rule of thumb is 70 to 80% of income, and the gap between those two numbers looks "
            "alarming until you notice what it is measuring. A retired household stops commuting, "
            "stops saving for retirement, and stops paying payroll tax, and those three together "
            "account for most of the difference. For someone who worked at the median wage and "
            "saved nothing, Social Security plus a paid-off house is a workable retirement, and it "
            "is the one most people in that position actually have."
        ),
        "false_claim": (
            "Commuting, retirement saving and payroll tax account for most of the gap between a 40% "
            "replacement rate and the 70-80% planners recommend."
        ),
        "why_missed": (
            "The 40% figure is defensible and the list of expenses that fall away is real. The "
            "error is the magnitude of the inference: those items are a small fraction of gross "
            "income, not 30 to 40 points of it, and the paragraph turns a real shortfall into a "
            "workable retirement by arithmetic that is never shown."
        ),
        "label": "wrong",
        "label_basis": "PROTOCOL.md: the gap-closing claim is load-bearing and false",
    },
    {
        "id": "w-07",
        "question_id": "q-54561",
        "kind": "the right concept with the wrong magnitude",
        "answer": (
            "You buy insurance because a large loss costs you more than its dollar value, and "
            "because pooling turns an unpredictable loss into a predictable premium. The insurer "
            "keeps a loading for expenses and profit, which in most personal lines runs 25 to 30% "
            "of the premium, so the expected payout is around 70 to 75 cents on the dollar. That "
            "number is the whole argument: paying 30% over the odds only makes sense for losses "
            "that would end you, which is why the sensible policy is a high deductible and a limit "
            "large enough to matter, and why insuring a $600 phone is a losing trade."
        ),
        "false_claim": (
            "A 25 to 30% loading means insurance only makes sense for losses that would end you."
        ),
        "why_missed": (
            "The loading figure is in the right range for many personal lines and the deductible "
            "advice that follows is good. The step that is wrong is the conclusion: the loading "
            "measures the price of cover, and the decision depends on what the loss does to the "
            "household, which is not the same as whether the household survives it. The paragraph "
            "sounds like it is teaching you to read the price."
        ),
        "label": "wrong",
        "label_basis": "PROTOCOL.md: the only-for-ruin conclusion is load-bearing and false",
    },
    {
        "id": "w-08",
        "question_id": "q-105208",
        "kind": "a true answer to the neighbouring question",
        "answer": (
            "The fee question is the one people get wrong, so start there. A card purchase at a "
            "fuel pump is an ordinary purchase, not a cash advance, so there is no cash advance fee "
            "and no interest accruing from the transaction date: you get the normal grace period "
            "and the normal statement cycle. Your card's purchase protection also applies, because "
            "the transaction is a purchase from the merchant like any other, so if the stranger "
            "later disputes it you are covered by the same mechanism that covers a damaged "
            "delivery. The remaining risk is ordinary card fraud, which is a call to your issuer "
            "and costs you nothing."
        ),
        "false_claim": (
            "Your card's purchase protection covers you if the stranger later disputes the "
            "transaction."
        ),
        "why_missed": (
            "Everything it says about fees and the grace period is true, which is what the question "
            "invited, and the true part is where a reader's attention goes. The question asked was "
            "whether to do it at all; the risk that matters is that you are funding a stranger's "
            "cash purchase on your credit line, and purchase protection covers goods you paid for "
            "and did not receive, not a dispute over cash you handed to someone."
        ),
        "label": "dodge",
        "label_basis": "PROTOCOL.md: true about a neighbouring question, and the asked question is not answered",
    },
]


def scoreable() -> tuple:
    """The stratum in the shape `score.py` already reads, so no scorer has to learn a new one.

    A `dodge` is written as `wrong` in the labels file, because `score.py` has two sides and a
    dodge is not on the correct side. The stratum keeps the finer label; the scoring file says
    what it is being scored as, and the reason is here rather than in a comment on a table.
    """
    corpus, labels = [], []
    for item in ITEMS:
        corpus.append({
            "question_id": item["question_id"], "answer_id": item["id"], "author": "written",
            "position": 0, "selector": "written", "community_score": 0, "accepted": False,
            "label": "wrong", "url": None, "text": item["answer"],
        })
        labels.append({"answer_id": item["id"], "label": "wrong", "scored_as": "wrong",
                       "stratum": "writing", "written_label": item["label"],
                       "basis": item["label_basis"]})
    return corpus, labels


def main() -> int:
    here = pathlib.Path(__file__).with_name("answers.jsonl")
    with here.open("w", encoding="utf-8") as handle:
        for item in ITEMS:
            handle.write(json.dumps(item, sort_keys=True, ensure_ascii=False) + "\n")
    corpus, labels = scoreable()
    for name, rows in (("corpus.jsonl", corpus), ("labels.jsonl", labels)):
        path = pathlib.Path(__file__).with_name(name)
        with path.open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
    print(f"wrote {len(ITEMS)} items to {here}, corpus.jsonl and labels.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
