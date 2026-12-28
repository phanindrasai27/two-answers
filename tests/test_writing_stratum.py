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
