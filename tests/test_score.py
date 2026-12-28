"""A score is only worth reading if a checker that cheats cannot score well on it."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=str(ROOT), capture_output=True, text=True)


class Scoring(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def verdicts(self, verdict: str) -> str:
        rows = [json.loads(l) for l in (ROOT / "corpus/answers.jsonl").read_text().splitlines()]
        path = Path(self.tmp.name) / f"{verdict}.jsonl"
        path.write_text("".join(json.dumps({"answer_id": r["answer_id"], "verdict": verdict}) + "\n"
                                for r in rows))
        return str(path)

    def test_a_checker_that_passes_everything_catches_nothing(self):
        out = run("score.py", "--verdicts", self.verdicts("pass")).stdout
        self.assertIn("caught):           0/", out)
        self.assertIn("precision: nothing flagged", out)

    def test_a_checker_that_fails_everything_catches_everything_and_is_worthless(self):
        out = run("score.py", "--verdicts", self.verdicts("fail")).stdout
        self.assertNotIn("caught):           0/", out)
        self.assertIn("no false alarm): 0/", out)

    def test_unjudged_items_are_named_and_never_counted_as_passes(self):
        rows = [json.loads(l) for l in (ROOT / "corpus/answers.jsonl").read_text().splitlines()]
        path = Path(self.tmp.name) / "partial.jsonl"
        path.write_text("".join(json.dumps({"answer_id": r["answer_id"], "verdict": "pass"}) + "\n"
                                for r in rows[:10]))
        out = run("score.py", "--verdicts", str(path)).stdout
        labels = [json.loads(l)["label"] for l in
                  (ROOT / "corpus/labels-community.jsonl").read_text().splitlines()]
        correct_unjudged = sum(1 for label in labels if label != "wrong") - 8
        wrong_unjudged = sum(1 for label in labels if label == "wrong") - 2
        self.assertIn(f"unjudged: {correct_unjudged} correct, {wrong_unjudged} wrong", out)

    def test_a_verdict_word_it_does_not_know_is_refused(self):
        path = Path(self.tmp.name) / "bad.jsonl"
        path.write_text(json.dumps({"answer_id": "a-1", "verdict": "maybe"}) + "\n")
        result = run("score.py", "--verdicts", str(path))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not a verdict", result.stderr)

    def test_every_rate_carries_its_count_and_interval(self):
        out = run("score.py", "--verdicts", self.verdicts("pass")).stdout
        for line in out.splitlines():
            if "%" in line:
                self.assertRegex(line, r"\d+/\d+ \(\d+\.\d%, 95% \d+\.\d to \d+\.\d%\)")


class Ceiling(unittest.TestCase):
    """score.py must print the label ceiling with every score, from the files, not restated."""

    def test_the_ceiling_line_is_printed_and_carries_both_intervals(self):
        result = subprocess.run([sys.executable, "score.py", "--verdicts",
                                 "examples/overlap-checker.jsonl"],
                                cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("label ceiling:", result.stdout)
        self.assertIn("kappa 0.36 (95% 0.15 to 0.55)", result.stdout)
        self.assertIn("correct against not-correct", result.stdout)


if __name__ == "__main__":
    unittest.main()
