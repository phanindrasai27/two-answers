"""The three denominators are the pass line's arithmetic, so they are held by a test."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
COVERAGE = ROOT / "strata/writing/coverage.py"


def answer_ids():
    labels = [json.loads(l) for l in
              (ROOT / "data/labels-wrongside-5.jsonl").read_text().splitlines() if l.strip()]
    return [row["answer_id"] for row in labels]


def run(verdicts):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "rec.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in verdicts))
        out = subprocess.run([sys.executable, str(COVERAGE), str(path)],
                             capture_output=True, text=True, cwd=str(ROOT))
    if out.returncode != 0:
        raise AssertionError(out.stderr)
    return out.stdout


class Coverage(unittest.TestCase):
    def test_the_three_denominators_are_38_70_77(self):
        text = run([])
        self.assertIn("both 38, pass of record 70, union 77", text)
        self.assertIn("wrong side 69 / 37 / 30", text)

    def test_rejecting_everything_is_38_false_alarms_and_37_catches(self):
        rows = [{"answer_id": a, "verdict": "fail"} for a in answer_ids()]
        text = run(rows)
        self.assertIn("false alarms on both readers correct: 38/38", text)
        self.assertIn("caught on wrong side: not pass of record: 37/37", text)

    def test_an_unjudged_item_is_not_a_pass(self):
        rows = [{"answer_id": answer_ids()[0], "verdict": "pass"}]
        text = run(rows)
        self.assertIn("verdicts 1 of 107", text)
        self.assertIn("unjudged 106", text)
        # The one item judged is one of the 107; whatever side it is on, the rate is out of one.
        self.assertIn("/1 (", text)

    def test_an_error_row_is_counted_as_unjudged(self):
        rows = [{"answer_id": answer_ids()[0], "error": "timeout"}]
        text = run(rows)
        self.assertIn("verdicts 0 of 107", text)
        self.assertIn("error rows 1", text)


if __name__ == "__main__":
    unittest.main()
