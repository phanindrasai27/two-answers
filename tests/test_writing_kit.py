"""The reconcile has to accept a reader's file whichever id field the reader wrote."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = ROOT / "strata/writing/kit.py"


def reconcile(a: pathlib.Path, b: pathlib.Path):
    return subprocess.run([sys.executable, str(KIT), "reconcile", "--a", str(a), "--b", str(b)],
                          capture_output=True, text=True, cwd=str(ROOT))


def write(path: pathlib.Path, rows) -> pathlib.Path:
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


class ReconcileAcceptsEitherIdField(unittest.TestCase):
    def test_item_id_rows_reconcile_against_answer_id_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            a = write(tmp / "r1.jsonl", [{"item_id": "w-01", "label": "wrong", "why": "x"},
                                         {"item_id": "w-02", "label": "correct", "why": "y"}])
            b = write(tmp / "r2.jsonl", [{"answer_id": "w-01", "label": "wrong"},
                                         {"answer_id": "w-02", "label": "correct"}])
            result = reconcile(a, b)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("every item agrees", result.stdout)
        self.assertIn("kappa: 1.0", result.stdout)

    def test_a_disagreement_is_named_and_exits_3(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            a = write(tmp / "r1.jsonl", [{"item_id": "w-01", "label": "wrong"}])
            b = write(tmp / "r2.jsonl", [{"item_id": "w-01", "label": "correct"}])
            result = reconcile(a, b)
        self.assertEqual(result.returncode, 3)
        self.assertIn("disagree w-01", result.stdout)

    def test_a_reader_who_writes_cannot_tell_with_a_space_is_not_malformed(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            a = write(tmp / "r1.jsonl", [{"item_id": "w-01", "label": "cannot tell"}])
            b = write(tmp / "r2.jsonl", [{"item_id": "w-01", "label": "cannot-tell"}])
            result = reconcile(a, b)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_a_row_with_no_id_is_named_rather_than_silently_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            a = write(tmp / "r1.jsonl", [{"label": "wrong"}])
            b = write(tmp / "r2.jsonl", [{"item_id": "w-01", "label": "wrong"}])
            result = reconcile(a, b)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no answer_id or item_id", result.stderr)


if __name__ == "__main__":
    unittest.main()
