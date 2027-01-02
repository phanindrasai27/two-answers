"""The principles table must match the grid, or the table is prose again.

The seven grid columns are printed from `basis/docs/principles.json` by
`debate/principles_table.py`. This test regenerates them and compares the table inside
`debate/PRINCIPLES-ACROSS-TOOLS.md` against the result, cell by cell.

Where the columns come from depends on what is here. With a `basis` checkout beside this repository
(`BASIS_FAMILY`, or the parent directory) the test compares against the live grid, so a grid that
moves shows up as a failing test rather than as a stale page - that is the whole point, and the
fixture alone could never do it. Without one, it compares against the committed fixture and prints
which commit that pins, so the fallback is visible rather than assumed.

Planting a wrong cell must fail it; `test_a_planted_wrong_cell_fails` proves it does.
"""
import os
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TABLE = ROOT / "debate" / "PRINCIPLES-ACROSS-TOOLS.md"
FIXTURE = ROOT / "debate" / "principles-grid-cols.txt"
GENERATOR = ROOT / "debate" / "principles_table.py"
BASIS = pathlib.Path(os.environ.get("BASIS_FAMILY") or ROOT.parent) / "basis"


def grid_rows(text):
    """The seven grid columns of each P-row in a table, keyed by principle."""
    out = {}
    for line in text.split("\n"):
        if not line.startswith("| P") or line.count("|") != 13:
            continue
        parts = [c.strip() for c in line.strip("|").split("|")]
        out[parts[0][:2]] = parts[1:8]
    return out


def column_rows(text):
    """The seven printed grid columns, keyed by principle: the generator's output or the fixture."""
    out = {}
    for line in text.split("\n"):
        if line.startswith("| P"):
            parts = [c.strip() for c in line.strip("|").split("|")]
            out[parts[0]] = parts[1:]
    return out


def live_columns():
    """The columns printed from a basis checkout beside this repository, or None when there is none."""
    if not (BASIS / "docs" / "principles.json").is_file():
        return None
    done = subprocess.run([sys.executable, str(GENERATOR), str(BASIS)],
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise AssertionError(f"principles_table.py failed against {BASIS}: {done.stderr[-400:]}")
    return done.stdout


def mismatches(table, reference):
    return [(p, i, t[i], reference[p][i]) for p, t in table.items() for i in range(7)
            if t[i] != reference[p][i]]


class PrinciplesTable(unittest.TestCase):
    def test_table_matches_the_grid(self):
        live = live_columns()
        if live is None:
            print(f"no basis checkout at {BASIS}: comparing against {FIXTURE.name}, which pins the "
                  f"grid at the commit named in the table's caption and cannot notice it moving")
            reference = column_rows(FIXTURE.read_text())
        else:
            reference = column_rows(live)
        table = grid_rows(TABLE.read_text())
        self.assertEqual(sorted(table), sorted(reference),
                         "the table and the grid cover different principles")
        differ = mismatches(table, reference)
        self.assertEqual(differ, [], f"{len(differ)} cell(s) differ from the grid: {differ}")

    def test_a_planted_wrong_cell_fails(self):
        """The guard must fail when a cell is wrong, not only when the file is missing."""
        table = grid_rows(TABLE.read_text())
        table["P4"][0] = "M 1/2"
        reference = column_rows(FIXTURE.read_text())
        self.assertEqual([p for p in table if table[p] != reference[p]], ["P4"])

    def test_the_live_grid_is_the_one_that_is_compared(self):
        """When a basis checkout is here, a table that disagrees with it must fail, not fall back."""
        live = live_columns()
        if live is None:
            self.skipTest(f"no basis checkout at {BASIS}")
        table = grid_rows(TABLE.read_text())
        table["P1"][1] = "M 2/2" if table["P1"][1] != "M 2/2" else "q 2/2"
        self.assertTrue(mismatches(table, column_rows(live)))


if __name__ == "__main__":
    unittest.main()
