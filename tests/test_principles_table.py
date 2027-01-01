"""The principles table must match its committed grid columns, or the table is prose again.

The grid columns are printed from `basis/docs/principles.json` by `debate/principles_table.py` and
committed as `debate/principles-grid-cols.txt` at basis 64d4d8c. This test compares the table inside
`debate/PRINCIPLES-ACROSS-TOOLS.md` against that fixture cell by cell. Planting a wrong cell must fail
it; `test_a_planted_wrong_cell_fails` proves it does.
"""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TABLE = ROOT / "debate" / "PRINCIPLES-ACROSS-TOOLS.md"
FIXTURE = ROOT / "debate" / "principles-grid-cols.txt"

def grid_rows(text):
    """The seven grid columns of each P-row in a table, keyed by principle."""
    out = {}
    for line in text.split("\n"):
        if not line.startswith("| P") or line.count("|") != 13:
            continue
        parts = [c.strip() for c in line.strip("|").split("|")]
        out[parts[0][:2]] = parts[1:8]
    return out

def fixture_rows():
    out = {}
    for line in FIXTURE.read_text().split("\n"):
        if line.startswith("| P"):
            parts = [c.strip() for c in line.strip("|").split("|")]
            out[parts[0]] = parts[1:]
    return out

class PrinciplesTable(unittest.TestCase):
    def test_table_matches_the_grid_fixture(self):
        table, fixture = grid_rows(TABLE.read_text()), fixture_rows()
        self.assertEqual(sorted(table), sorted(fixture), "the table and the fixture cover different principles")
        mismatches = [(p, i, t[i], fixture[p][i]) for p, t in table.items() for i in range(7) if t[i] != fixture[p][i]]
        self.assertEqual(mismatches, [], f"{len(mismatches)} cell(s) differ from the grid: {mismatches}")

    def test_a_planted_wrong_cell_fails(self):
        """The guard must fail when a cell is wrong, not only when the file is missing."""
        table = grid_rows(TABLE.read_text())
        table["P4"][0] = "M 1/2"
        fixture = fixture_rows()
        mismatches = [p for p in table if table[p] != fixture[p]]
        self.assertEqual(mismatches, ["P4"])

if __name__ == "__main__":
    unittest.main()
