"""Offline tests for scripts/process_data.py. Synthetic data only; raw/ is never read.
Run from the repo root:  python -m unittest tests/test_process_data.py
"""
import glob, os, sys, tempfile, time, unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import process_data as p  # noqa: E402


class GuardrailTest(unittest.TestCase):
    def setUp(self):
        p.PENDING.clear()
        p.LOG.clear()

    def test_current_public_tables_still_pass(self):
        for f in glob.glob(os.path.join(os.path.dirname(p.OUT), "public", "*.csv")):
            df = pd.read_csv(f, dtype=str, keep_default_na=False)
            if "count" in df.columns:
                df["count"] = pd.to_numeric(df["count"], errors="coerce")
            if "suppressed" in df.columns:
                df["suppressed"] = df["suppressed"].str.lower().eq("true")
            if name_is_contracts(f):
                continue
            p.write_public(df, os.path.basename(f), "test", len(df))  # raises SystemExit if blocked
        self.assertTrue(p.PENDING)

    def blocked(self, df):
        with self.assertRaises(SystemExit):
            p.write_public(df, "x.csv", "test", 1)

    def test_blocks(self):
        self.blocked(pd.DataFrame({"incident_address": ["x"]}))
        self.blocked(pd.DataFrame({"the_geom": ["x"]}))
        self.blocked(pd.DataFrame({"year": [2024], "note": ["10:30"]}))
        self.blocked(pd.DataFrame({"year": [2024], "day": ["2024-01-15"]}))
        self.blocked(pd.DataFrame({"year": [2024], "agency": ["call 212-555-0100"]}))
        self.blocked(pd.DataFrame({"year": [2024], "agency": ["someone@example.org"]}))
        self.blocked(pd.DataFrame({"agegroup": ["18-24"], "boro_cd": ["101"], "count": [9]}))
        self.blocked(pd.DataFrame({"year": [2024], "count": [3]}))

    def test_address_regex_is_linear(self):
        start = time.monotonic()
        p.ADDRESS.search("Repairs at " + "12, " * 60 + "Main Street")
        p.ADDRESS.search("Repairs at " + "1, " * 60 + "x")
        self.assertLess(time.monotonic() - start, 1.0)
        self.assertTrue(p.ADDRESS.search("123 1/2 Main St"))
        self.assertTrue(p.ADDRESS.search("45 Ocean Ter"))


def name_is_contracts(f):
    return "contract" in os.path.basename(f)


def contracts_raw():
    rows = [
        # id, agency, category, title, vendor
        ("1", "Administration for Children\x1as Services", "Human Services", "Renewal - Example House", "Some Org"),
        ("2", "Department of Homeless Services", "Human Services", "Operation of Example Site", "Some Org"),
        ("3", "Human Resources Administration", "Human Services", "Domestic violence shelter services", "Example DV Provider Inc"),
        ("4", "Housing Preservation and Development", "Services (other than human services)", "Renewal: Example Program", "Example DV Provider, Inc."),
        ("5", "Human Resources Administration", "Human Services", "Tier-II family residence", "Other Org"),
        ("6", "Human Resources Administration", "Human Services", "D.V. counseling", "Other Org 2"),
        ("7", "Parks and Recreation", "Construction", "Park benches, call 212-555-0100", "Bench Co"),
        ("8", "Parks and Recreation", "Construction", "Resurfacing", "Road Co"),
    ]
    return pd.DataFrame({
        "requestid": [20240101000 + int(r[0]) for r in rows], "pin": [f"P{r[0]}" for r in rows],
        "startdate": ["01/15/2024 12:00:00 AM"] * len(rows), "enddate": ["2025-06-30T00:00:00"] * len(rows),
        "agencyname": [r[1] for r in rows], "categorydescription": [r[2] for r in rows],
        "shorttitle": [r[3] for r in rows], "selectionmethoddescription": ["x"] * len(rows),
        "specialcasereasondescription": [""] * len(rows), "contractamount": [100 * (i + 1) for i in range(len(rows))],
        "vendorname": [r[4] for r in rows]})


class ContractsTest(unittest.TestCase):
    def setUp(self):
        p.PENDING.clear()
        p.LOG.clear()
        self._read = p.read_raw
        p.read_raw = lambda name: contracts_raw()

    def tearDown(self):
        p.read_raw = self._read

    def test_totals_only(self):
        p.process_contracts()
        path, out = p.PENDING[-1]
        self.assertEqual(path.name, "city_contract_totals_by_agency_vendor_year.csv")
        self.assertEqual(list(out.columns), ["year", "agency", "vendor", "category", "awards", "total_amount_usd"])
        self.assertEqual(int(out["awards"].sum()), 8)
        self.assertEqual(int(out["total_amount_usd"].sum()), sum(100 * (i + 1) for i in range(8)))
        self.assertFalse(out["agency"].str.contains("\x1a").any())
        self.assertTrue(out["year"].eq(2024).all())

    def test_vendor_with_date_time_or_contact_is_masked(self):
        raw = contracts_raw()
        raw.loc[7, "vendorname"] = "Road Co 10:30 shift"
        raw.loc[6, "vendorname"] = "Bench Co since 2019-04-01"
        raw.loc[5, "vendorname"] = "Other Org 2 call 212-555-0100"
        p.read_raw = lambda name: raw
        p.process_contracts()  # would raise SystemExit (rules A and C) without the mask
        _, out = p.PENDING[-1]
        masked = out["vendor"].eq("[vendor withheld: contains a date, time or contact detail]")
        self.assertGreaterEqual(int(out.loc[masked, "awards"].sum()), 2)
        self.assertFalse(out["vendor"].str.contains("10:30|2019-04-01|555", regex=True).any())


class SecondarySuppressionTest(unittest.TestCase):
    def test_no_group_with_one_hidden_cell(self):
        df = pd.DataFrame({"year": [2024] * 6, "borough": ["A", "A", "A", "B", "B", "B"],
                           "zip": ["1", "2", "3", "4", "5", "6"], "count": [2, 50, 60, 3, 4, 70]})
        out = p.suppress(df, margins=[["year", "borough"]])
        per_group = out.groupby("borough")["suppressed"].sum()
        self.assertTrue((per_group != 1).all())
        self.assertEqual(out.loc[1, "suppressed_reason"], "secondary")  # 50: smallest visible in A
        self.assertTrue(out.loc[5, "suppressed"] == False)  # B already has two hidden cells

    def test_missing_key_is_its_own_group(self):
        # pandas 3: a missing margin key must not crash or drop rows from secondary suppression
        for zip_col in (["1", None, None], [1.0, float("nan"), float("nan")]):
            df = pd.DataFrame({"year": [2024] * 3, "zip": zip_col, "count": [40, 2, 60]})
            for margins in ([["year", "zip"]], [["zip"]]):
                out = p.suppress(df, margins=margins)
                self.assertEqual(out.loc[2, "suppressed_reason"], "secondary")
                self.assertFalse(bool(out.loc[0, "suppressed"]))

    def test_fold_zip(self):
        self.assertEqual(p.fold_zip(10025), "10025")
        for z in (10048, 10105, 11430, 90210, None):
            self.assertEqual(p.fold_zip(z), "Other")


class ArrestsTest(unittest.TestCase):
    def test_no_animal_flag_below_borough(self):
        raw = pd.DataFrame({"ARREST_DATE": ["2025-01-02"] * 7, "ARREST_BORO": ["K"] * 7,
                            "ARREST_PRECINCT": [70] * 7, "OFNS_DESC": ["ASSAULT 3"] * 6 + ["AGRICULTURE & MRKTS LAW"],
                            "LAW_CAT_CD": ["M"] * 7, "PD_CD": [101] * 6 + [344], "PD_DESC": ["X"] * 6 + ["ANIMAL CRUELTY"],
                            "AGE_GROUP": ["25-44"] * 7, "PERP_SEX": ["M"] * 7, "PERP_RACE": ["WHITE"] * 7})
        p.PENDING.clear(); p.LOG.clear()
        old, p.read_raw = p.read_raw, lambda name: raw
        try:
            p.process_nypd_arrests()
        finally:
            p.read_raw = old
        tables = {path.name: df for path, df in p.PENDING}
        precinct = tables["nypd_arrests_by_precinct_offense_year.csv"]
        self.assertNotIn("animal_crime", precinct.columns)
        self.assertFalse(precinct["offense"].str.contains("AGRICULTURE").any())
        self.assertIn("nypd_animal_crime_arrests_by_borough_year.csv", tables)
        self.assertIn("rounded", p.LOG[0])


class ApprovedFilesTest(unittest.TestCase):
    def test_no_small_counts_and_idempotent(self):
        with tempfile.TemporaryDirectory() as d:
            old = p.APPROVED
            try:
                for f in ("endgbv_fact_sheet_clean_base.csv", "pets_in_shelter_clean_base.csv",
                          "equity_nyc_clean_base.csv"):
                    (Path(d) / f).write_bytes((old / f).read_bytes())
                p.APPROVED = Path(d)
                snaps = []
                for _ in range(2):
                    p.PENDING.clear()
                    p.process_approved()  # raises SystemExit if a count of 1-4 is still visible
                    for path, df in p.PENDING:
                        df.to_csv(path, index=False)
                    snaps.append({path.name: path.read_bytes() for path, _ in p.PENDING})
                self.assertEqual(snaps[0], snaps[1])
            finally:
                p.APPROVED = old
                p.PENDING.clear()


class EquityCountRowsTest(unittest.TestCase):
    """Rule F in the equity table: unit case, blank units and unknown units must not let a 1-4 count through."""

    def test_classifier(self):
        df = pd.DataFrame({
            "indicator_id": [1, 2, 3, 4, 5, 6, 7, 8, 8, 9],
            "indicator_name": ["Adult Families in Shelters", "Residential Evictions", "Contracts", "Share",
                               "Heat Vulnerability Index", "Unemployment Rate", "Infant deaths", "Admissions",
                               "Admissions", "Wait"],
            "unit": ["Individual", None, "contract", "pct", None, None, "per 1,000 live births", None, None,
                     "minutes"],
            "value": [3, 2, 4, 2, 3, 2, 3, 1.6, 2, 3]})
        got = list(p.equity_count_rows(df))
        self.assertEqual(got, [True, True, True, False, False, False, False, False, False, False])

    def test_count_next_to_percent_rows_stays_a_count(self):
        df = pd.DataFrame({"indicator_id": [15, 15, 15], "indicator_name": ["Daily Population"] * 3,
                           "unit": ["pct", "pct", None], "value": [2.5, 40.1, 3]})
        self.assertEqual(list(p.equity_count_rows(df)), [False, False, True])

    def test_small_counts_hidden(self):
        with tempfile.TemporaryDirectory() as d:
            old = p.APPROVED
            df = pd.DataFrame({"indicator_id": [1, 1, 1], "indicator_name": ["Evictions"] * 3,
                               "domain": ["x"] * 3, "agency_name": ["x"] * 3, "dimension_category": ["Borough"] * 3,
                               "dimension": ["Bronx", "Brooklyn", "Queens"], "industry": [None] * 3,
                               "interval": ["Year"] * 3, "period": [2021] * 3, "unit": [None] * 3,
                               "value": [3, 40, 50], "suppressed": [False] * 3, "suppressed_reason": [""] * 3})
            df.to_csv(Path(d) / "equity_nyc_clean_base.csv", index=False)
            try:
                p.APPROVED = Path(d)
                p.PENDING.clear()
                p.process_approved()
                out = dict((path.name, t) for path, t in p.PENDING)["equity_nyc_clean_base.csv"]
                self.assertTrue(out["value"].isna().sum() >= 2)  # the 3, plus one more so it can't be subtracted back
                self.assertFalse(((out["value"] >= 1) & (out["value"] < p.K_MIN)).any())
            finally:
                p.APPROVED = old
                p.PENDING.clear()


class AllOrNothingTest(unittest.TestCase):
    def test_block_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            old_out, p.OUT = p.OUT, Path(d)
            p.PENDING.clear()
            try:
                p.write_public(pd.DataFrame({"year": [2024], "count": [9]}), "a.csv", "t", 1)
                with self.assertRaises(SystemExit):
                    p.write_public(pd.DataFrame({"year": [2024], "count": [2]}), "b.csv", "t", 1)
                self.assertEqual(os.listdir(d), [])  # nothing is written before every output passes
            finally:
                p.OUT = old_out
                p.PENDING.clear()


if __name__ == "__main__":
    unittest.main()


class PrivateModeTest(unittest.TestCase):
    """--private-out: rule F off, every other rule on, output only outside the repository."""

    def setUp(self):
        p.PENDING.clear()
        p.LOG.clear()
        self.tmp = tempfile.TemporaryDirectory()
        p.PRIVATE = Path(self.tmp.name)

    def tearDown(self):
        p.PRIVATE = None
        p.PENDING.clear()
        self.tmp.cleanup()

    def test_small_counts_stay_visible(self):
        df = pd.DataFrame({"year": [2024, 2024, 2024], "borough": ["Bronx", "Bronx", "Queens"], "count": [2, 9, 3]})
        out = p.suppress(df, margins=[["year"]])
        self.assertEqual(out["count"].tolist(), [2, 9, 3])
        self.assertFalse(out["suppressed"].any())
        p.write_public(out, "x.csv", "test", 1000)
        path, _ = p.PENDING[-1]
        self.assertEqual(path, p.PRIVATE / "tables" / "x__private.csv")

    def test_other_rules_still_block(self):
        for df in (pd.DataFrame({"incident_address": ["x"], "count": [2]}),
                   pd.DataFrame({"latitude": [40.8], "count": [2]}),
                   pd.DataFrame({"year": [2024], "note": ["10:30"], "count": [2]}),
                   pd.DataFrame({"year": [2024], "day": ["2024-01-15"], "count": [2]}),
                   pd.DataFrame({"year": [2024], "agency": ["someone@example.org"], "count": [2]}),
                   pd.DataFrame({"agegroup": ["18-24"], "boro_cd": ["101"], "count": [2]})):
            with self.assertRaises(SystemExit):
                p.write_public(df, "x.csv", "test", 1000)

    def test_row_level_table_refused(self):
        df = pd.DataFrame({"year": [2024] * 200, "borough": ["Bronx"] * 200, "count": [1] * 200})
        with self.assertRaises(SystemExit):
            p.write_public(df, "x.csv", "test", 200)

    def test_folder_inside_repository_refused(self):
        with self.assertRaises(SystemExit):
            p.private_folder(p.ROOT / "processed")
        with self.assertRaises(SystemExit):
            p.private_folder(p.ROOT)
        self.assertEqual(p.private_folder(self.tmp.name), Path(self.tmp.name).resolve())

    def test_approved_files_skipped(self):
        p.process_approved()
        self.assertFalse(p.PENDING)

    def test_public_mode_unchanged(self):
        p.PRIVATE = None
        with self.assertRaises(SystemExit):
            p.write_public(pd.DataFrame({"year": [2024], "count": [3]}), "x.csv", "test", 1)
        out = p.suppress(pd.DataFrame({"year": [2024, 2024], "count": [2, 9]}), margins=[["year"]])
        self.assertTrue(out["suppressed"].all())


class PrivatePathCheckTest(unittest.TestCase):
    def test_check_1_refuses_private_files(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "checks"))
        import fnmatch
        import check_forbidden_paths as c
        for path in ("tables/facilities_by_district_type__private.csv", "processed/public/x__private.csv",
                     "PRIVATE_LAYER.md", "tables/PRIVATE_LOG.md", "private_layer/a.csv"):
            self.assertTrue(any(fnmatch.fnmatch(path, pat) for pat in c.PATTERNS), path)
        for path in ("processed/public/facilities_by_district_type.csv", "docs/ACCESS_PROTOCOL.md"):
            self.assertFalse(any(fnmatch.fnmatch(path, pat) for pat in c.PATTERNS), path)
