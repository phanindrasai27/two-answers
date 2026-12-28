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


if __name__ == "__main__":
    unittest.main()
