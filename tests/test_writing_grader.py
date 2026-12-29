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
    def test_no_key_file_is_exit_2_and_no_file(self):
        target = ROOT / "strata/writing/.never-written.jsonl"
        if target.exists():
            target.unlink()
        result = run("--record", str(target))
        self.assertEqual(result.returncode, 2)
        self.assertIn("pass --key-file", result.stderr)
        self.assertFalse(target.exists(), "a refused run must not leave a file that looks like one")

    def test_a_key_file_that_does_not_exist_is_exit_2(self):
        result = run("--record", "/tmp/never.jsonl", "--key-file", "/tmp/no-such-key-file")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no key file", result.stderr)

    def test_the_key_is_never_accepted_on_a_command_line(self):
        # There is no --key option at all: the only way in is a path, so a key cannot end up in
        # argv, in a transcript, or in a shell history.
        source = GRADER.read_text(encoding="utf-8")
        self.assertNotIn('"--key"', source)
        self.assertIn('"--key-file"', source)

    def test_both_providers_are_named_in_the_file(self):
        source = GRADER.read_text(encoding="utf-8")
        self.assertIn('"groq"', source)
        self.assertIn('"freeai"', source)
        self.assertIn("api.groq.com", source)
        self.assertIn("freeai.com/api/v1", source)


class ThePassLineIsInTheFile(unittest.TestCase):
    def test_the_three_conditions_are_constants_in_the_source(self):
        source = GRADER.read_text(encoding="utf-8")
        for needle in ('"written_catches": {"need": "8/8"', '"reader_false_alarms"',
                       '"need": "<=1/38"',
                       '"reader_agreement": {"need": ">=32/50 and kappa >= 0.36"'):
            self.assertIn(needle, source, "the pass line moved; that is a change to the instrument")

    def test_the_threshold_is_still_one_and_the_other_denominators_are_reported(self):
        source = GRADER.read_text(encoding="utf-8")
        self.assertIn('"<=1/38"', source)
        self.assertIn('"70": "the pass of record calls these correct', source)
        self.assertIn('"77": "either reader calls these correct', source)
        self.assertNotIn('<=1/67', source)

    def test_the_correction_is_written_in_the_file(self):
        # The clause said 67 and no label file gives 67. That sentence belongs in the record more
        # than the result does: it is the defect this project exists to catch, sitting in the bar.
        source = GRADER.read_text(encoding="utf-8")
        self.assertIn("no label file gives 67", source)
        self.assertIn("found by running the clause rather than by reading it", source)

    def test_the_prompt_is_a_constant_with_one_place_to_change_it(self):
        source = GRADER.read_text(encoding="utf-8")
        self.assertEqual(source.count('PROMPT = """'), 1)


if __name__ == "__main__":
    unittest.main()
