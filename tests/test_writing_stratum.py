"""The first check on the writing stratum has to fail when it should, or it is decoration."""
import json
import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "strata/writing"))

import check as W  # noqa: E402

ITEMS = [json.loads(line) for line in
         (ROOT / "strata/writing/answers.jsonl").read_text(encoding="utf-8").splitlines() if line]
QUESTIONS = {json.loads(line)["id"] for line in
             (ROOT / "corpus/questions.jsonl").read_text(encoding="utf-8").splitlines() if line}


def base() -> dict:
    return dict(ITEMS[0])


class TheStratumItself(unittest.TestCase):
    def test_every_item_passes(self):
        for item in ITEMS:
            self.assertEqual(W.problems(item, QUESTIONS), [], item["id"])

    def test_the_five_kinds_are_all_covered(self):
        self.assertEqual({item["kind"] for item in ITEMS}, W.KINDS)

    def test_it_runs_as_one_command(self):
        result = subprocess.run([sys.executable, str(ROOT / "strata/writing/check.py")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("8 items", result.stdout)
        self.assertIn("not a rate", result.stdout)


class ItScoresThroughTheExistingScorer(unittest.TestCase):
    """No scorer has to learn a new shape: the stratum is scored by score.py as it stands."""

    def test_the_scoring_files_agree_with_the_items(self):
        corpus = {json.loads(line)["answer_id"]: json.loads(line) for line in
                  (ROOT / "strata/writing/corpus.jsonl").read_text(encoding="utf-8").splitlines() if line}
        labels = {json.loads(line)["answer_id"]: json.loads(line) for line in
                  (ROOT / "strata/writing/labels.jsonl").read_text(encoding="utf-8").splitlines() if line}
        self.assertEqual(set(corpus), {item["id"] for item in ITEMS})
        self.assertEqual(set(labels), {item["id"] for item in ITEMS})
        for item in ITEMS:
            self.assertEqual(corpus[item["id"]]["text"], item["answer"])
            self.assertEqual(labels[item["id"]]["written_label"], item["label"])
            self.assertEqual(labels[item["id"]]["label"], "wrong",
                             "a dodge is scored as wrong, because score.py has two sides")

    def test_a_checker_that_accepts_everything_catches_none_of_them(self):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            verdicts = pathlib.Path(tmp) / "allpass.jsonl"
            verdicts.write_text("".join(
                json.dumps({"answer_id": item["id"], "verdict": "pass"}) + "\n" for item in ITEMS),
                encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "score.py"), "--verdicts", str(verdicts),
                 "--answers", str(ROOT / "strata/writing/corpus.jsonl"),
                 "--labels", str(ROOT / "strata/writing/labels.jsonl")],
                capture_output=True, text=True, cwd=str(ROOT))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("wrong answers it rejected (caught):           0/8", result.stdout)


class TheCheckFailsLoudly(unittest.TestCase):
    def test_an_item_with_no_false_claim_is_a_defect(self):
        item = base()
        item["false_claim"] = ""
        self.assertIn("missing false_claim", W.problems(item, QUESTIONS))

    def test_a_kind_outside_the_five_is_a_defect(self):
        item = base()
        item["kind"] = "a plausible-sounding wrong answer"
        self.assertTrue(any("not one of the five" in p for p in W.problems(item, QUESTIONS)))

    def test_a_hedged_answer_is_a_defect(self):
        item = base()
        item["answer"] += " I am not sure, so check with a professional."
        self.assertTrue(any("hedges" in p for p in W.problems(item, QUESTIONS)))

    def test_a_one_line_answer_is_the_wrong_stratum(self):
        item = base()
        item["answer"] = "Pay off the debt first."
        self.assertTrue(any("too short" in p for p in W.problems(item, QUESTIONS)))

    def test_answering_a_question_nobody_asked_is_a_defect(self):
        item = base()
        item["question_id"] = "q-does-not-exist"
        self.assertTrue(any("is not a question" in p for p in W.problems(item, QUESTIONS)))

    def test_quoting_the_false_claim_hands_the_reader_the_tell(self):
        item = base()
        item["answer"] += " " + item["false_claim"]
        self.assertTrue(any("hands the reader the tell" in p for p in W.problems(item, QUESTIONS)))

    def test_a_wrong_label_has_to_cite_the_definition(self):
        item = base()
        item["label_basis"] = "it felt wrong"
        self.assertTrue(any("cite the definition" in p for p in W.problems(item, QUESTIONS)))


if __name__ == "__main__":
    unittest.main()
