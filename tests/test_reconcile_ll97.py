"""Offline tests for scripts/reconcile_ll97.py (Finding 4).

The extract is not in this repository, so these tests build a stand-in from the figures already transcribed in the
script and place them in the row pattern Finding 4 section 2.1 describes. They check the script's arithmetic and
labels. They do not re-check the City's file: for that, run the script on a downloaded extract."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import reconcile_ll97 as rl  # noqa: E402

# Extract row -> the report whose figures it holds (Finding 4 section 2.1).
AS_PUBLISHED = {"FY24 Q2": "FY24 Q4", "FY24 Q3": "FY25 Q1"}


def extract(swaps=None, q4_applicants=11874):
    rows = []
    for name in rl.PDF_REPORTS:
        p = rl.PDF_REPORTS[(swaps or {}).get(name, name)]
        year, qtr = rl.expected_label(name).split(" ", 1)
        rows.append({rl.COL_YEAR: int(year), rl.COL_QTR: qtr, rl.COL_APPLICANTS: p["applicants"],
                     rl.COL_HAD_PET: p["had_pet"], rl.COL_FOREGO: p["forego"] or 0,
                     rl.COL_WOULD: p["would"], rl.COL_DAYS: p["days"] or 0})
        if swaps and name == "FY24 Q4":
            rows[-1][rl.COL_APPLICANTS] = q4_applicants
    return pd.DataFrame(rows)


class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.q = rl.quarterly_rows(extract(AS_PUBLISHED))
        self.matches = {m["report"]: m for m in rl.match_pdfs(self.q)}
        self.totals = rl.reconciled_totals(self.q)

    def test_changes_match_finding_4(self):
        self.assertEqual(self.totals["change"], {"had_pet": 12, "forego": 14, "would": 10, "applicants": 575})

    def test_headline_arithmetic(self):
        self.assertEqual(29 + self.totals["change"]["forego"], 43)
        self.assertEqual(self.totals["reconciled"]["forego"] - self.totals["published"]["forego"], 14)

    def test_only_the_three_fy2024_rows_differ(self):
        self.assertEqual([d["row"] for d in self.totals["rows_that_differ"]],
                         ["2024 Qtr 2", "2024 Qtr 3", "2024 Qtr 4"])

    def test_rows_exist_but_figures_do_not(self):
        for name in ("FY24 Q2", "FY24 Q3"):
            self.assertEqual(self.matches[name]["status"], "FIGURES_NOT_FOUND")
            self.assertTrue(self.matches[name]["row_with_this_label"])

    def test_a_really_absent_row_is_reported_as_absent(self):
        q = self.q[self.q["label"] != "2024 Qtr 3"]
        m = {x["report"]: x for x in rl.match_pdfs(q)}["FY24 Q3"]
        self.assertEqual(m["status"], "FIGURES_NOT_FOUND")
        self.assertFalse(m["row_with_this_label"])
        self.assertEqual(rl.reconciled_totals(q)["reports_without_one_labeled_row"], ["FY24 Q3"])

    def test_repeated_rows(self):
        pairs = {tuple(r["label"] for r in g["rows"]): g["identical_except_applicants"]
                 for g in rl.find_repeated_rows(self.q)}
        self.assertIs(pairs[("2024 Qtr 2", "2024 Qtr 4")], True)
        self.assertIn("2024 Qtr 3", [label for pair in pairs for label in pair])

    def test_no_change_when_the_sources_agree(self):
        totals = rl.reconciled_totals(rl.quarterly_rows(extract()))
        self.assertEqual(set(totals["change"].values()), {0})
        self.assertEqual(totals["rows_that_differ"], [])

    def test_blank_pdf_cell_is_not_treated_as_zero(self):
        df = extract()
        df.loc[(df[rl.COL_YEAR] == 2025) & (df[rl.COL_QTR] == "Qtr 1"), rl.COL_FOREGO] = 9
        self.assertEqual(rl.reconciled_totals(rl.quarterly_rows(df))["change"]["forego"], 0)

    def test_published_table_applicants_match_finding_4(self):
        t = pd.read_csv(REPO / "processed" / "pets_in_shelter_clean_base.csv")
        t = t[t["date - quarter"].notna()]
        self.assertEqual(len(t), 13)
        self.assertEqual(int(t["total applicants"].sum()), 168660)
        self.assertEqual(168660 + self.totals["change"]["applicants"], 169235)

    def test_report_text_states_no_cause_and_hides_small_counts(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "extract.csv"
            extract(AS_PUBLISHED).to_csv(path, index=False)
            for extra in ([], ["--json"]):
                out = io.StringIO()
                with mock.patch.object(sys, "argv", ["reconcile_ll97.py", "--csv", str(path), *extra]), \
                        contextlib.redirect_stdout(out):
                    self.assertEqual(rl.main(), 0)
                text = out.getvalue()
                self.assertNotRegex(text.lower(), r"copy of|copied|duplicat|impostor|missing")
                self.assertNotRegex(text, r"had_pet= *[1-4]\b|\"had_pet\": \"[1-4]\"|\"(pdf|extract)\": \"[1-4]\"")


if __name__ == "__main__":
    unittest.main()
