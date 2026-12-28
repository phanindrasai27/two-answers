"""The wrong-side agreement figure is computed from the committed files, not restated."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.run([sys.executable, "agreement.py", *args], cwd=str(ROOT),
                          capture_output=True, text=True)


class WrongSideAgreement(unittest.TestCase):

    def test_the_two_committed_files_agree_at_the_published_number(self):
        result = run("--a", "data/labels-wrongside-5.jsonl",
                     "--b", "blind/labels-r2-wrongside.jsonl", "--binary")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("65 of 107 items agree (60.7%, 95% 51.3 to 69.5%)", result.stdout)
        self.assertIn("kappa 0.37 (95% 0.23 to 0.50)", result.stdout)
        self.assertIn("68 of 107 agree (63.6%, 95% 54.1 to 72.1%)", result.stdout)
        self.assertIn("kappa 0.31 (95% 0.15 to 0.46)", result.stdout)

    def test_the_page_carries_that_number_and_its_disclosures(self):
        page = (ROOT / "AGREEMENT.md").read_text()
        self.assertIn("65 of 107 agree (60.7%, 95% 51.3 to 69.5), kappa 0.37 (95% 0.23 to 0.50)", page)
        self.assertIn("My pass is not independent of my first pass", page)
        self.assertIn("never pooled with the 50-item sample", page)

    def test_the_second_reader_file_is_the_one_that_was_hashed(self):
        import hashlib
        committed = hashlib.sha256((ROOT / "blind/labels-r2-wrongside.jsonl").read_bytes()).hexdigest()
        stated = (ROOT / "blind/labels-r2-wrongside.sha256").read_text().split()[0]
        self.assertEqual(committed, stated)
        rows = [json.loads(line) for line in
                (ROOT / "blind/labels-r2-wrongside.jsonl").read_text().splitlines()]
        self.assertEqual(len(rows), 107)
        self.assertEqual({r["verdict"] for r in rows},
                         {"correct", "wrong", "dodge", "non-answer"})

    def test_the_boundary_file_is_committed_beside_the_schema(self):
        self.assertTrue((ROOT / "blind/wrongside-boundary.md").is_file())
        self.assertTrue((ROOT / "blind/wrongside-boundary.sha256").is_file())


class Reconciliation(unittest.TestCase):
    """The 32 disputed items: both reasons present, an empty response field, and it says it is not blind."""

    def rows(self):
        return [json.loads(line) for line in
                (ROOT / "blind/reconciliation-32.jsonl").read_text().splitlines()]

    def test_it_holds_exactly_the_items_one_reader_called_correct_and_the_other_did_not(self):
        mine = {json.loads(l)["item_id"]: json.loads(l)["verdict"]
                for l in (ROOT / "data/labels-wrongside-5.jsonl").read_text().splitlines()}
        other = {json.loads(l)["item_id"]: json.loads(l)["verdict"]
                 for l in (ROOT / "blind/labels-r2-wrongside.jsonl").read_text().splitlines()}
        expected = sorted(i for i in mine if mine[i] == "correct" and other[i] != "correct")
        self.assertEqual([r["item_id"] for r in self.rows()], expected)

    def test_both_reasons_are_present_and_the_response_is_empty(self):
        for row in self.rows():
            self.assertTrue(row["r1"]["note"], row["item_id"])
            self.assertTrue(row["r2"]["note"], row["item_id"])
            self.assertIsNone(row["response"]["verdict"], row["item_id"])
            self.assertIsNone(row["response"]["moved"], row["item_id"])

    def test_the_page_says_it_is_not_a_blind_pass(self):
        page = (ROOT / "blind/RECONCILIATION.md").read_text()
        self.assertIn("reconciliation, not a blind pass", page)
        self.assertIn("Moving is a good outcome", page)


class TheReconciliation(unittest.TestCase):
    """8 moved, 24 held, and the page says the kappas are a definitional gap rather than noise."""

    def rows(self):
        return [json.loads(line) for line in
                (ROOT / "blind/reconciliation-r2.jsonl").read_text().splitlines()]

    def test_it_moved_eight_and_held_twenty_four(self):
        moved = sum(1 for r in self.rows() if r["response"]["moved"])
        self.assertEqual((moved, len(self.rows()) - moved), (8, 24))

    def test_six_moves_landed_on_correct(self):
        to_correct = [r["item_id"] for r in self.rows()
                      if r["response"]["moved"] and r["response"]["verdict"] == "correct"]
        self.assertEqual(len(to_correct), 6)

    def test_the_committed_file_is_the_one_that_was_hashed(self):
        import hashlib
        committed = hashlib.sha256((ROOT / "blind/reconciliation-r2.jsonl").read_bytes()).hexdigest()
        self.assertEqual(committed, (ROOT / "blind/reconciliation-r2.sha256").read_text().split()[0])

    def test_the_page_reads_the_kappas_as_a_definitional_gap(self):
        page = (ROOT / "AGREEMENT.md").read_text()
        self.assertIn("not a measurement of label noise", page)
        self.assertIn("grading different properties", page)

    def test_the_protocol_carries_the_definition_and_refuses_to_relabel(self):
        protocol = (ROOT / "PROTOCOL.md").read_text()
        self.assertIn("load-bearing claims to be true", protocol)
        self.assertIn("are **not** relabelled", protocol)


if __name__ == "__main__":
    unittest.main()
