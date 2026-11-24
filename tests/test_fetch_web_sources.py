"""Offline tests for scripts/fetch_web_sources.py. No network; fake replies only (no real data).
Run from the repo root:  python -m unittest tests/test_fetch_web_sources.py
"""
import csv, json, os, shutil, sys, tempfile, unittest, zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import fetch_web_sources as f  # noqa: E402

VENDOR_ROWS = ["URBAN RESOURCE INSTITUTE", "URBAN OTHER CORP", "SAFE HORIZON INC", "SAFE HORIZONS CATERING LLC",
               "VOLUNTEERS OF AMERICA - GREATER NEW YORK INC"]


def fake_http(method, url, body=None, headers=None):
    f.check_url(url)
    if "checkbooknyc" in url:
        tag = "payee_name" if "<type_of_data>Spending" in body else "vendor"
        start = int(body.split("<records_from>")[1].split("<")[0])
        rows = VENDOR_ROWS if start == 1 else []
        recs = "".join(f"<transaction><{tag}>{v}</{tag}><agency>X</agency></transaction>" for v in rows)
        x = ("<?xml version='1.0'?><response xmlns='urn:fake'><result_records><record_count>5</record_count>"
             f"<contract_transactions>{recs}</contract_transactions></result_records></response>")
        return x.encode(), "application/xml; charset=utf-8", url, 200
    if "usaspending" in url:
        page = json.loads(body)["page"]
        return (json.dumps({"results": [{"Award ID": "FAKE"}] * 3, "page_metadata": {"hasNext": page < 2}}).encode(),
                "application/json", url, 200)
    if "www.nysenate.gov" in url:
        return b"<!DOCTYPE html><html><body>fake</body></html>", "text/html; charset=utf-8", url, 200
    if "legislation.nysenate.gov" in url:
        return b'{"success": true, "result": {"text": "fake"}}', "application/json", url, 200
    raise AssertionError(url)


class FetchWebSourcesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="fetchtest_")
        self._http = f.http
        f.http = fake_http
        os.environ.pop("NYSENATE_API_KEY", None)

    def tearDown(self):
        f.http = self._http
        os.environ.pop("NYSENATE_API_KEY", None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_main(self, *extra):
        return f.main(["--out", self.tmp, "--zip-dest", self.tmp, "--fiscal-years", "2026", *extra])

    def test_full_run_filters_vendors_and_zips(self):
        self.assertEqual(self.run_main(), 0)
        rows = list(csv.DictReader(open(os.path.join(self.tmp, "MANIFEST.csv"), encoding="utf-8")))
        cb = [r for r in rows if r["source_id"] == "W24"]
        self.assertEqual(len(cb), 6)
        self.assertTrue(all(r["records"] == "1" for r in cb))  # only the exact vendor kept, look-alikes dropped
        zips = [n for n in os.listdir(self.tmp) if n.endswith(".zip")]
        self.assertEqual(len(zips), 1)
        with zipfile.ZipFile(os.path.join(self.tmp, zips[0])) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(sum(n.startswith("MANIFEST_") for n in z.namelist()), 1)
            self.assertNotIn("MANIFEST.csv", z.namelist())

    def test_second_run_does_not_overwrite(self):
        self.assertEqual(self.run_main("--source", "ojp"), 0)
        first = set(os.listdir(self.tmp))
        import time; time.sleep(1.1)
        self.assertEqual(self.run_main("--source", "ojp"), 0)
        self.assertTrue(first <= set(os.listdir(self.tmp)))

    def test_key_never_recorded(self):
        os.environ["NYSENATE_API_KEY"] = "SECRET-TEST-KEY"
        self.assertEqual(self.run_main("--source", "nylaw", "--no-zip"), 0)
        for name in os.listdir(self.tmp):
            with open(os.path.join(self.tmp, name), "rb") as fh:
                self.assertNotIn(b"SECRET-TEST-KEY", fh.read(), name)

    def test_missing_key_is_reported_not_failed(self):
        self.assertEqual(self.run_main("--source", "nylaw", "--no-zip"), 0)
        self.assertEqual(sum(n.endswith(".json") for n in os.listdir(self.tmp)), 0)

    def test_file_checks(self):
        with self.assertRaises(f.Refused):
            f.check_file(b"MZ\x90\x00binary", "application/octet-stream", "json")
        with self.assertRaises(f.Refused):
            f.check_file(b"<html><body>Please complete the CAPTCHA</body></html>", "text/html", "html")
        with self.assertRaises(f.Refused):
            f.check_file(b"<html></html>", "text/html", "json")  # error page where JSON was expected
        with self.assertRaises(f.Refused):
            f.check_file(b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><x/>', "application/xml", "xml")
        self.assertIsNone(f.sniff(b"Error, something went wrong"))
        self.assertEqual(f.check_file(b"%PDF-1.4 x", "application/pdf", "pdf"), "pdf")

    def test_urls_and_paths(self):
        for u in ["http://api.usaspending.gov/x", "https://evil.example.com/", "https://u:p@www.nysenate.gov/"]:
            with self.assertRaises(f.Refused):
                f.check_url(u)
        for p in ["~/OneDrive/x", "~/Library/Mobile Documents/com~apple~CloudDocs/x", "~/Box/x",
                  os.path.join(f.REPO, "docs", "x")]:
            with self.assertRaises(f.Refused):
                f.safe_dir(p, "out")

    def test_unknown_layout_is_refused(self):
        with self.assertRaises(f.Refused):
            f.checkbook_keep_vendor(b"<response><status>failure</status></response>", "Safe Horizon")
        self.assertEqual(f.checkbook_keep_vendor(b"<r><record_count>0</record_count></r>", "Safe Horizon")[1:], (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
