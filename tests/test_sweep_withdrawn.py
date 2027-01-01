"""The withdrawal sweep must fail on a planted withdrawal, or it is a note about a checker.

Each test plants the thing the sweep exists to catch and asserts it exits 1; a clean file must exit 0.
No test writes a real withdrawn token into a tracked file: the real-token case reads the token from
`debate/withdrawn-tokens.txt` at run time and plants it in a temporary file, so this test file can be
scanned by the sweep without exempting anything.
"""
import pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SWEEP = ROOT / "debate" / "sweep_withdrawn.py"
TOKENS = ROOT / "debate" / "withdrawn-tokens.txt"
PLANT = "PLANTED-WITHDRAWN-TOKEN"

def run(*args):
    return subprocess.run([sys.executable, str(SWEEP), *args], capture_output=True, text=True, cwd=ROOT)

def real_tokens():
    return [l.strip() for l in TOKENS.read_text().splitlines() if l.strip() and not l.startswith("#")]

class WithdrawalSweep(unittest.TestCase):
    def test_a_planted_withdrawal_fails(self):
        with tempfile.TemporaryDirectory() as d:
            planted = pathlib.Path(d) / "planted.md"
            planted.write_text(f"The arm caught {PLANT} pairs, {PLANT} per cent.\n")
            r = run("--paths", str(planted), PLANT)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("NOT CLEAN", r.stdout)
            self.assertIn("planted.md:1", r.stdout)

    def test_a_real_withdrawn_token_planted_fails(self):
        toks = real_tokens()
        self.assertTrue(toks, "the token file is empty, so this test would pass for the wrong reason")
        with tempfile.TemporaryDirectory() as d:
            planted = pathlib.Path(d) / "PRINCIPLES-ACROSS-TOOLS.md"
            planted.write_text(f"The arm's real side at {toks[0]} against the length rule.\n")
            r = run("--paths", str(planted))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("NOT CLEAN", r.stdout)

    def test_a_clean_file_passes(self):
        with tempfile.TemporaryDirectory() as d:
            clean = pathlib.Path(d) / "clean.md"
            clean.write_text("Nothing withdrawn is named here.\n")
            r = run("--paths", str(clean), PLANT)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("clean", r.stdout)

    def test_an_exemption_is_one_line_not_a_token(self):
        with tempfile.TemporaryDirectory() as d:
            a = pathlib.Path(d) / "a.md"
            b = pathlib.Path(d) / "b.md"
            a.write_text(f"exempt line naming {PLANT}\n")
            b.write_text(f"a different line naming {PLANT}\n")
            r = run("--paths", str(a), "--paths", str(b), "--allow", f"{a}:1", PLANT)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("(exempt)", r.stdout)
            self.assertIn("b.md:1", r.stdout)
            r = run("--paths", str(a), "--paths", str(b), "--allow", f"{a}:1", "--allow", f"{b}:1", PLANT)
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_the_tree_is_clean(self):
        """The real tree, with the token file excluded from its own scan."""
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("clean", r.stdout)

if __name__ == "__main__":
    unittest.main()
