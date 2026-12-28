"""The wrong-side blind file: six fields, 107 items, and nothing in it that hints at a verdict."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"item_id", "question", "question_url", "answer", "author", "answer_url"}
HINTS = ("label", "verdict", "vote", "score", "accepted", "reason", "class")


def rows():
    return [json.loads(line) for line in (ROOT / "blind/wrongside-blind.jsonl").read_text().splitlines()]


class WrongSideBlind(unittest.TestCase):

    def test_every_item_has_exactly_the_six_fields(self):
        for row in rows():
            self.assertEqual(set(row), FIELDS, row.get("item_id"))

    def test_no_field_name_hints_at_a_verdict(self):
        for row in rows():
            for field in row:
                for hint in HINTS:
                    self.assertNotIn(hint, field.lower(), f"{row['item_id']} has a field {field}")

    def test_all_107_items_are_present_once(self):
        ids = [row["item_id"] for row in rows()]
        self.assertEqual(len(ids), 107)
        self.assertEqual(ids, [f"w-{i:03d}" for i in range(1, 108)])

    def test_the_manifest_maps_every_item_and_carries_no_verdict(self):
        manifest = json.loads((ROOT / "blind/wrongside-manifest.json").read_text())
        self.assertEqual(sorted(manifest), [row["item_id"] for row in rows()])
        for item in manifest.values():
            self.assertEqual(set(item), {"answer_id", "question_id"})

    def test_the_schema_names_the_labels_the_reader_may_use(self):
        schema = json.loads((ROOT / "blind/wrongside.schema.json").read_text())
        self.assertEqual(set(schema["labels"]),
                         {"correct", "wrong", "dodge", "non-answer", "cannot-tell"})
        self.assertEqual(schema["rows"], 107)
        self.assertTrue(any("not looking for rescues" in rule for rule in schema["rules"]))
        # a classification of wrongness that cannot say "correct" manufactures the answer it wants
        self.assertIn("correct", schema["fields"]["verdict"])
        self.assertIn("manufactures", schema["$comment"])


if __name__ == "__main__":
    unittest.main()
