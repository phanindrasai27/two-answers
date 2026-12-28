"""The grader is written but not run, and these tests hold the parts that can be held without a key."""
import os
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
GRADER = ROOT / "strata/writing/grader.py"


def run(*args, env=None):
    return subprocess.run([sys.executable, str(GRADER), *args], capture_output=True, text=True,
                          cwd=str(ROOT), env=env)


class TheDryRunProvesTheMachinery(unittest.TestCase):
    def test_every_prompt_builds_and_the_pass_line_is_printed(self):
        result = run("--dry-run")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("8 built", result.stdout)
        self.assertIn("written_catches: 8/8", result.stdout)
        self.assertIn("kappa >= 0.36", result.stdout)

    def test_it_says_the_dry_run_is_not_a_result(self):
        out = run("--dry-run").stdout
        self.assertIn("100% by construction", out)
        self.assertIn("Nothing has been graded until --record", out)

    def test_the_labels_scored_against_themselves_read_8_of_8(self):
        out = run("--dry-run").stdout
        self.assertIn("wrong answers it rejected (caught):           8/8", out)


class ItRefusesWithoutAKey(unittest.TestCase):
    def test_no_key_is_exit_2_and_no_file(self):
        target = ROOT / "strata/writing/.never-written.jsonl"
        if target.exists():
            target.unlink()
        env = {k: v for k, v in os.environ.items() if k != "GROQ_API_KEY"}
        result = run("--record", str(target), env=env)
        self.assertEqual(result.returncode, 2)
        self.assertIn("GROQ_API_KEY is not set", result.stderr)
        self.assertFalse(target.exists(), "a refused run must not leave a file that looks like one")


class ThePassLineIsInTheFile(unittest.TestCase):
    def test_the_three_conditions_are_constants_in_the_source(self):
        source = GRADER.read_text(encoding="utf-8")
        for needle in ('"written_catches": {"need": "8/8"', '"reader_false_alarms": {"need": "<=1/67"',
                       '"reader_agreement": {"need": ">=32/50 and kappa >= 0.36"'):
            self.assertIn(needle, source, "the pass line moved; that is a change to the instrument")

    def test_the_prompt_is_a_constant_with_one_place_to_change_it(self):
        source = GRADER.read_text(encoding="utf-8")
        self.assertEqual(source.count('PROMPT = """'), 1)


if __name__ == "__main__":
    unittest.main()
