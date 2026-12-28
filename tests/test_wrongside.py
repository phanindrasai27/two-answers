"""The wrong side's composition has to stay checkable, and the pages have to match the file."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

import wrongside

ROOT = Path(__file__).resolve().parents[1]


class WrongSide(unittest.TestCase):

    def setUp(self):
        self.wrong, self.rows = wrongside.load()

    def test_every_downvoted_answer_has_a_verdict_and_nothing_else_does(self):
        self.assertEqual(wrongside.check(self.wrong, self.rows), [])

    def test_a_missing_verdict_is_a_failure(self):
        problems = wrongside.check(self.wrong, self.rows[1:])
        self.assertTrue(problems)
        self.assertIn("no verdict", problems[0])

    def test_a_verdict_for_an_answer_outside_the_wrong_side_is_a_failure(self):
        rows = self.rows + [{"answer_id": "a-000000", "verdict": "wrong", "why": "made up"}]
        problems = wrongside.check(self.wrong, rows)
        self.assertTrue(any("not on the wrong side" in p for p in problems))

    def test_an_unknown_verdict_is_a_failure(self):
        rows = [dict(r) for r in self.rows]
        rows[0]["verdict"] = "off-topic"
        problems = wrongside.check(self.wrong, rows)
        self.assertTrue(any("are not one of" in p for p in problems))

    def test_a_verdict_without_a_reason_is_a_failure(self):
        rows = [dict(r) for r in self.rows]
        rows[0].pop("why")
        problems = wrongside.check(self.wrong, rows)
        self.assertIn("a verdict has no reason", problems)

    def test_the_pages_carry_the_counts_this_file_supports(self):
        result = subprocess.run([sys.executable, "wrongside.py", "--check"], cwd=str(ROOT),
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("the pages carry these numbers", result.stdout)


if __name__ == "__main__":
    unittest.main()
