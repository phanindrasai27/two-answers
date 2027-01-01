"""The withdrawal sweep must fail on a planted withdrawal, or it is a note about a checker.

Each test plants the thing the sweep exists to catch and asserts it exits 1, and asserts a clean tree
exits 0. The token used here is synthetic so the test cannot be satisfied by the tree already being
clean of it.
"""
import pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SWEEP = ROOT / "debate" / "sweep_withdrawn.py"
TOKEN = "PLANTED-WITHDRAWN-TOKEN"

def run(*args):
    return subprocess.run([sys.executable, str(SWEEP), *args], capture_output=True, text=True, cwd=ROOT)

class WithdrawalSweep(unittest.TestCase):
    def test_a_planted_withdrawal_fails(self):
        with tempfile.TemporaryDirectory() as d:
            planted = pathlib.Path(d) / "planted.md"
            planted.write_text("The real arm caught 6 of 32 pairs, PLANTED-WITHDRAWN-TOKEN per cent.\n")
            r = run("--paths", str(planted), TOKEN)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("NOT CLEAN", r.stdout)
            self.assertIn("planted.md:1", r.stdout)

    def test_a_clean_file_passes(self):
        with tempfile.TemporaryDirectory() as d:
            clean = pathlib.Path(d) / "clean.md"
            clean.write_text("Nothing withdrawn is named here.\n")
            r = run("--paths", str(clean), TOKEN)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("clean", r.stdout)

    def test_an_exemption_is_one_line_not_a_token(self):
        with tempfile.TemporaryDirectory() as d:
            a = pathlib.Path(d) / "a.md"
            b = pathlib.Path(d) / "b.md"
            a.write_text(f"exempt line naming {TOKEN}\n")
            b.write_text(f"a different line naming {TOKEN}\n")
            # exempting a's line must not exempt b's
            r = run("--paths", str(a), str(b), "--allow", f"{a}:1", TOKEN)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("(exempt)", r.stdout)
            self.assertIn("b.md:1", r.stdout)
            # exempting both lines is clean
            r = run("--paths", str(a), str(b), "--allow", f"{a}:1", "--allow", f"{b}:1", TOKEN)
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_a_real_withdrawn_token_planted_fails(self):
        """The reviewer's case: a real withdrawn figure, planted in a tracked document."""
        real = (ROOT / "debate" / "withdrawn-tokens.txt").read_text().split("\n")
        real = [l.strip() for l in real if l.strip() and not l.startswith("#")]
        self.assertTrue(real, "the token file is empty, so this test would pass for the wrong reason")
        with tempfile.TemporaryDirectory() as d:
            planted = pathlib.Path(d) / "PRINCIPLES-ACROSS-TOOLS.md"
            planted.write_text(f"The arm's real side at {real[1]} against the length rule's 62.5%.\n")
            r = run("--paths", str(planted))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("NOT CLEAN", r.stdout)

    def test_the_token_file_is_not_scanned(self):
        """A token listed in the token file must not make itself allowed anywhere else."""
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("clean", r.stdout)

if __name__ == "__main__":
    unittest.main()
