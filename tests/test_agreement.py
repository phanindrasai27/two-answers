"""Agreement has to be able to say perfect, chance, and worse than chance."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ["correct"] * 10 + ["wrong"] * 10


def write(directory, name, labels):
    path = Path(directory) / name
    path.write_text("".join(json.dumps({"item_id": f"b-{i:03d}", "label": label}) + "\n"
                            for i, label in enumerate(labels)))
    return str(path)


def run(a, b):
    return subprocess.run([sys.executable, "agreement.py", "--a", a, "--b", b],
                          cwd=str(ROOT), capture_output=True, text=True)


class Agreement(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_two_readers_who_agree_perfectly_have_kappa_one(self):
        a = write(self.tmp.name, "a.jsonl", LABELS)
        b = write(self.tmp.name, "b.jsonl", LABELS)
        out = run(a, b).stdout
        self.assertIn("20 of 20 items agree", out)
        self.assertIn("kappa 1.00", out)

    def test_two_readers_who_never_agree_have_kappa_at_or_below_zero(self):
        a = write(self.tmp.name, "a.jsonl", LABELS)
        b = write(self.tmp.name, "b.jsonl", ["wrong"] * 10 + ["correct"] * 10)
        out = run(a, b).stdout
        self.assertIn("0 of 20 items agree", out)
        self.assertIn("kappa -1.00", out)

    def test_files_with_no_shared_items_are_refused(self):
        a = write(self.tmp.name, "a.jsonl", LABELS)
        b = write(self.tmp.name, "b.jsonl", LABELS)
        rows = [json.loads(l) for l in Path(b).read_text().splitlines()]
        for row in rows:
            row["item_id"] = row["item_id"] + "x"
        Path(b).write_text("".join(json.dumps(r) + "\n" for r in rows))
        result = run(a, b)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("share no item ids", result.stderr)


class Pages(unittest.TestCase):
    """The published agreement number is the one the files give, or the page is wrong."""

    def test_agreement_md_headline_matches_the_two_committed_files(self):
        import agreement
        result = agreement.compare(agreement.load(ROOT / "blind/labels-r1.jsonl"),
                                   agreement.load(ROOT / "blind/labels-r2.jsonl"))
        lo, hi = result["interval"]
        page = (ROOT / "AGREEMENT.md").read_text()
        headline = (f"**{result['agree']} of {result['items']} items agree "
                    f"({result['observed']*100:.1f}%, 95% {lo*100:.1f} to {hi*100:.1f}), "
                    f"kappa {result['kappa']:.2f}.**")
        self.assertIn(headline, page)

