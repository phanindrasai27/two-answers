"""The corpus has the shape it claims, and the blind sample cannot leak a verdict."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def lines(path):
    return [json.loads(line) for line in (ROOT / path).read_text().splitlines() if line.strip()]


class TheCorpus(unittest.TestCase):

    def test_every_question_has_at_least_two_answers_by_different_people(self):
        questions = {q["id"] for q in lines("corpus/questions.jsonl")}
        by_question = {}
        for item in lines("corpus/answers.jsonl"):
            by_question.setdefault(item["question_id"], []).append(item)
        self.assertEqual(set(by_question), questions)
        for qid, items in by_question.items():
            self.assertGreaterEqual(len(items), 2, qid)
            authors = [i["author"] for i in items]
            self.assertEqual(len(authors), len(set(authors)), f"{qid} repeats an author")

    def test_every_answer_is_attributed_and_labelled(self):
        labels = {r["answer_id"]: r["label"] for r in lines("corpus/labels-community.jsonl")}
        notice = (ROOT / "data" / "NOTICE").read_text()
        for item in lines("corpus/answers.jsonl"):
            for field in ("answer_id", "question_id", "author", "url", "text", "label"):
                self.assertIn(field, item)
            self.assertTrue(item["text"].strip())
            self.assertIn(item["answer_id"], labels)
            self.assertIn(item["answer_id"], notice, "an answer with no attribution")

    def test_the_two_strata_are_both_present(self):
        labels = [r["label"] for r in lines("corpus/labels-community.jsonl")]
        self.assertGreaterEqual(labels.count("correct"), 20)
        self.assertGreaterEqual(labels.count("wrong"), 20)


class TheBlindSample(unittest.TestCase):

    ALLOWED = {"item_id", "question", "question_url", "answer", "author", "answer_url"}

    def test_it_carries_no_verdict_of_any_kind(self):
        for item in lines("blind/blind-sample.jsonl"):
            self.assertEqual(set(item), self.ALLOWED,
                             "a field outside the six allowed ones is a hint to the reader")
            for key, value in item.items():
                self.assertNotIn("label", key.lower())
                self.assertNotIsInstance(value, bool)

    def test_it_is_fifty_items_and_every_one_maps_to_an_answer(self):
        sample = lines("blind/blind-sample.jsonl")
        manifest = json.loads((ROOT / "blind" / "manifest.json").read_text())
        self.assertEqual(len(sample), 50)
        self.assertEqual({s["item_id"] for s in sample}, set(manifest))
        answers = {a["answer_id"] for a in lines("corpus/answers.jsonl")}
        for item_id, mapped in manifest.items():
            self.assertIn(mapped["answer_id"], answers, item_id)
            self.assertEqual(set(mapped), {"answer_id", "question_id"},
                             "the manifest must not carry a label either")

    def test_the_first_reader_labelled_every_item_with_a_known_label(self):
        labels = lines("blind/labels-r1.jsonl")
        self.assertEqual({l["item_id"] for l in labels},
                         {s["item_id"] for s in lines("blind/blind-sample.jsonl")})
        for label in labels:
            self.assertIn(label["label"], ("correct", "partial", "wrong"))

    def test_the_commitment_matches_the_labels(self):
        stated = (ROOT / "blind" / "labels-r1.sha256").read_text().split()[0]
        actual = hashlib.sha256((ROOT / "blind" / "labels-r1.jsonl").read_bytes()).hexdigest()
        self.assertEqual(stated, actual)


if __name__ == "__main__":
    unittest.main()
