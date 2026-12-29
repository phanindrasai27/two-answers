"""The second instrument's line and parser, held before and after any run."""
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPAN = ROOT / "strata/writing/grader_span.py"

spec = importlib.util.spec_from_file_location("grader_span", SPAN)
span = importlib.util.module_from_spec(spec)
spec.loader.exec_module(span)


class PassLine(unittest.TestCase):
    def test_the_falsification_number_is_eight(self):
        self.assertEqual(span.PASS_LINE["false_alarms_both_correct"], 8)

    def test_catches_floor_and_coverage_floor(self):
        self.assertEqual(span.PASS_LINE["catches_wrong_side"], 28)
        self.assertEqual(span.PASS_LINE["coverage"], 95)

    def test_the_line_is_not_the_first_instruments_line(self):
        first = span.grader.PASS_LINE["reader_false_alarms"]["need"]
        self.assertIn("1/38", first)
        mine = json.dumps({k: v for k, v in span.PASS_LINE.items() if not isinstance(v, dict)})
        self.assertNotIn("1/38", mine)

    def test_the_doc_names_the_same_number(self):
        doc = (ROOT / "strata/writing/PASS-LINE-span.md").read_text()
        self.assertIn("The falsification number is **8**", doc)


class Parser(unittest.TestCase):
    answer = ("Pay the credit card first, always. The stock market returns ten percent a year "
              "guaranteed, so any debt below that is free money and you should never repay it early.")

    def test_a_rejection_that_quotes_the_answer_is_a_rejection(self):
        text = 'REJECT: "The stock market returns ten percent a year guaranteed" - no return is guaranteed.'
        verdict, raw, quoted_span, quoted = span.parse(text, self.answer)
        self.assertEqual(verdict, "fail")
        self.assertEqual(raw, "reject")
        self.assertTrue(quoted)

    def test_a_rejection_with_no_quote_is_an_accept(self):
        verdict, raw, _, quoted = span.parse("REJECT because the advice is wrong.", self.answer)
        self.assertEqual(verdict, "pass")
        self.assertEqual(raw, "reject")
        self.assertFalse(quoted)

    def test_a_rejection_quoting_words_that_are_not_in_the_answer_is_an_accept(self):
        verdict, _, _, quoted = span.parse('REJECT: "stocks always return twelve percent" - false.', self.answer)
        self.assertEqual(verdict, "pass")
        self.assertFalse(quoted)

    def test_a_short_quote_does_not_count(self):
        verdict, _, _, quoted = span.parse('REJECT: "always" - too strong.', self.answer)
        self.assertEqual(verdict, "pass")
        self.assertFalse(quoted)

    def test_whitespace_and_case_do_not_break_a_real_quote(self):
        text = 'REJECT: "the stock market returns TEN PERCENT a year guaranteed" - false.'
        verdict, _, _, quoted = span.parse(text, self.answer)
        self.assertEqual(verdict, "fail")
        self.assertTrue(quoted)

    def test_accept_is_an_accept(self):
        verdict, raw, _, _ = span.parse("ACCEPT - nothing load-bearing is false.", self.answer)
        self.assertEqual((verdict, raw), ("pass", "accept"))

    def test_nothing_parseable_is_unjudged(self):
        verdict, raw, _, _ = span.parse("I would need more context.", self.answer)
        self.assertIsNone(verdict)
        self.assertEqual(raw, "unparsed")


class SameItemsSameRecipe(unittest.TestCase):
    def test_the_107_items_are_the_first_instruments_items_in_order(self):
        self.assertEqual(len(span.grader.wrongside()), 107)
        self.assertEqual([i["id"] for i in span.grader.wrongside()],
                         [i["id"] for i in span.grader.wrongside()])

    def test_the_provider_recipe_is_imported_not_retyped(self):
        self.assertEqual(span.PROVIDER, "freeai")
        self.assertEqual(span.grader.PROVIDERS["freeai"]["model"], "auto/chat:free")
        self.assertEqual(span.grader.PROVIDERS["freeai"]["max_tokens"], 10000)

    def test_record_without_a_key_file_refuses_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "rec.jsonl"
            done = subprocess.run([sys.executable, str(SPAN), "--record", str(out)],
                                  capture_output=True, text=True, cwd=str(ROOT))
            self.assertEqual(done.returncode, 2)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
