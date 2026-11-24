"""Offline tests for scripts/check_resource_friction.py. No real website is contacted: pages are served by a
local test server on 127.0.0.1, and all HTML is invented."""
import contextlib, http.server, io, os, sys, tempfile, threading, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import check_resource_friction as crf  # noqa: E402

PAGE_WITH_EXIT = """<html><head>
<meta name="dcterms.modified" content="2026-03-04T10:22:00Z">
<script src="https://www.googletagmanager.com/gtag/js?id=G-TEST"></script>
<script src="https://cdn.example-analytics.net/a.js"></script>
<script src="/static/site.js"></script>
<script>var x = "quick exit inside a script is not visible text";</script>
</head><body>
<a id="quick-exit" href="https://weather.example.com">Leave this site</a>
<p>If you think your computer is being monitored, use a safer device and clear your browser history.</p>
<footer>Last updated: March 4, 2026</footer>
<iframe src="https://www.youtube.com/embed/xyz"></iframe>
</body></html>"""

PAGE_PLAIN = """<html><body><h1>Annual report</h1>
<script>// escape key handler; not visible text</script>
<p>Download the PDF.</p></body></html>"""


class AnalyseHtmlTest(unittest.TestCase):
    def test_languages_offered(self):
        page = ("<html lang='en-US'><head><link rel='alternate' hreflang='es' href='/es/'></head><body>"
                "<nav><a href='/ar/'>العربية</a> <a href='/zh/'> 中文 </a> <a href='/bn/'>বাংলা</a>"
                "<a href='/about'>About Spanish Harlem</a></nav>"
                "<p>We help Arabic speakers.</p></body></html>")
        info = crf.analyse_html("https://x.example.org/", page)
        self.assertEqual(info["page_lang"], "en")
        self.assertEqual(info["languages_offered"], ["ar", "bn", "en", "es", "zh"])
        self.assertFalse(info["machine_translation_widget"])

    def test_machine_translation_widget_is_not_a_language(self):
        page = ("<html lang='en'><body><div id='google_translate_element'></div>"
                "<script src='https://translate.google.com/translate_a/element.js'></script></body></html>")
        info = crf.analyse_html("https://x.example.org/", page)
        self.assertTrue(info["machine_translation_widget"])
        self.assertEqual(info["languages_offered"], ["en"])

    def test_escape_in_prose_is_not_a_quick_exit(self):
        info = crf.analyse_html("https://x.example.org/", "<p>Make an escape plan. Help to escape abuse.</p>")
        self.assertFalse(info["quick_exit"])

    def test_features_found(self):
        info = crf.analyse_html("https://help.example.org/page", PAGE_WITH_EXIT)
        self.assertTrue(info["quick_exit"])
        self.assertTrue(info["safety_text"])
        self.assertEqual(info["third_party_domains"], ["example-analytics.net", "googletagmanager.com", "youtube.com"])
        self.assertEqual(info["last_updated"], "2026-03-04")

    def test_script_text_is_not_visible_text(self):
        info = crf.analyse_html("https://www.example.gov/report", PAGE_PLAIN)
        self.assertFalse(info["quick_exit"])
        self.assertFalse(info["safety_text"])
        self.assertEqual(info["third_party_domains"], [])
        self.assertEqual(info["last_updated"], "")

    def test_spanish_patterns(self):
        info = crf.analyse_html("https://x.example.org/", "<a class='btn'>Salida rápida</a>"
                                "<p>Puede borrar el historial de su navegador.</p>")
        self.assertTrue(info["quick_exit"])
        self.assertTrue(info["safety_text"])

    def test_same_site_subdomain_is_first_party(self):
        info = crf.analyse_html("https://www.agency.ny.gov/a", '<script src="https://static.agency.ny.gov/x.js">'
                                "</script>")
        self.assertEqual(info["third_party_domains"], [])

    def test_meta_date_keeps_day_only(self):
        info = crf.analyse_html("https://a.example.org/", '<meta property="article:modified_time" '
                                'content="2025-11-02T08:15:00-05:00">')
        self.assertEqual(info["last_updated"], "2025-11-02")


class TargetsTest(unittest.TestCase):
    def _write(self, text):
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        f.write(text)
        f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_valid_and_deduplicated(self):
        p = self._write("url,category\nhttps://a.example.gov/,city_agency_page\n"
                        "https://a.example.gov/,city_agency_page\nhttps://b.example.org/,dv_program_page\n")
        self.assertEqual(crf.load_targets(p), [("https://a.example.gov/", "city_agency_page"),
                                               ("https://b.example.org/", "dv_program_page")])
        self.assertEqual(crf.load_targets(p, "dv_program_page"), [("https://b.example.org/", "dv_program_page")])

    def test_free_text_category_refused(self):
        p = self._write("url,category\nhttps://a.example.org/,Some Organization Name\n")
        with self.assertRaises(ValueError):
            crf.load_targets(p)

    def test_non_web_and_credentials_refused(self):
        for bad in ("ftp://a.example.org/", "https://user:pw@a.example.org/", "file:///etc/passwd"):
            p = self._write(f"url,category\n{bad},other\n")
            with self.assertRaises(ValueError):
                crf.load_targets(p)

    def test_header_required(self):
        with self.assertRaises(ValueError):
            crf.load_targets(self._write("https://a.example.org/,other\n"))


def _row(cat, ok=True, https=True, qe=False, tp=0):
    return {"category": cat, "http_status": 200 if ok else 404, "final_https": https, "redirected": False,
            "quick_exit": qe, "safety_text": False, "n_third_party": tp if ok else "", "last_updated": "",
            "response_ms": 100}


class SummaryTest(unittest.TestCase):
    def test_small_category_not_publishable(self):
        rows = [_row("city_agency_page") for _ in range(6)] + [_row("dv_program_page") for _ in range(4)]
        self.assertFalse(crf.summary_is_publishable(crf.summarise(rows)))

    def test_counts_and_no_identifiers(self):
        rows = [_row("city_agency_page", qe=i < 6, tp=i % 2) for i in range(12)] + \
               [_row("dv_program_page", ok=i > 0) for i in range(5)]
        s = crf.summarise(rows)
        self.assertTrue(crf.summary_is_publishable(s))
        city = next(r for r in s if r["category"] == "city_agency_page")
        self.assertEqual((city["sites"], city["quick_exit"], city["pct_quick_exit"], city["any_third_party"]),
                         (12, 6, 50.0, 6))
        self.assertEqual(set(s[0]), set(crf.SUMMARY_FIELDS))
        self.assertNotIn("url", crf.SUMMARY_FIELDS)
        self.assertEqual(s[-1]["category"], "all")

    def test_small_counts_hidden(self):
        # 1 of 5 pages failing to load: both the 4 that loaded and the 1 that did not are small -> hidden.
        rows = [_row("dv_program_page", ok=i > 0, qe=True) for i in range(5)]
        dv = crf.summarise(rows)[0]
        self.assertEqual((dv["loaded_ok"], dv["pct_loaded_ok"]), ("", ""))
        self.assertIn("loaded_ok", dv["suppressed_cells"])
        # all 4 loaded pages have quick exit: base 4 < 5 -> hidden; medians over < 5 pages hidden too
        self.assertEqual(dv["quick_exit"], "")
        self.assertEqual(dv["median_response_ms"], "")

    def test_all_or_none_hidden_in_small_rows(self):
        rows = [_row("hotline_directory", https=False) for _ in range(6)]
        row = crf.summarise(rows)[0]
        self.assertEqual(row["https_at_end"], "")  # 0 of 6: hidden because the row has fewer than 10 sites
        rows = [_row("hotline_directory", https=False) for _ in range(12)]
        self.assertEqual(crf.summarise(rows)[0]["https_at_end"], 0)

    def test_language_counts_in_summary(self):
        rows = [dict(_row("city_agency_page"), languages_offered="en;es" + (";ar" if i < 6 else ""))
                for i in range(12)]
        row = crf.summarise(rows)[0]
        self.assertEqual((row["lang_es"], row["lang_ar"], row["pct_lang_ar"]),
                         (12, 6, 50.0))
        self.assertEqual(row["lang_ko"], 0)  # 0 of 12: shown, because the row has 10 or more sites
        rows = [dict(_row("dv_program_page"), languages_offered="en;es" + (";ar" if i < 2 else ""))
                for i in range(12)]
        self.assertEqual(crf.summarise(rows)[0]["lang_ar"], "")  # 2 of 12: hidden (rule F)

    def test_feature_percent_uses_loaded_pages(self):
        rows = [_row("other", ok=i >= 5, qe=True) for i in range(15)]
        row = crf.summarise(rows)[0]
        self.assertEqual((row["loaded_ok"], row["quick_exit"], row["pct_quick_exit"]), (10, 10, 100.0))


class _Handler(http.server.BaseHTTPRequestHandler):
    hits = []

    def do_GET(self):
        _Handler.hits.append((self.command, self.path, self.headers.get("User-Agent"), crf.time.monotonic()))
        if self.path == "/old":
            self.send_response(301)
            self.send_header("Location", "/help")
            self.end_headers()
            return
        if self.path.startswith("/loop"):
            n = int(self.path[5:] or 0)
            self.send_response(302)
            self.send_header("Location", f"/loop{n + 1}")
            self.end_headers()
            return
        if self.path == "/to-ftp":
            self.send_response(302)
            self.send_header("Location", "ftp://example.org/file")
            self.end_headers()
            return
        if self.path == "/report.pdf":
            body = b"%PDF-1.4 quick exit clear your browser history"
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/help":
            body = PAGE_WITH_EXIT.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)

    def log_message(self, *a):
        pass


class LocalServerTest(unittest.TestCase):
    """End to end against a local server: one GET per page, the project's User-Agent, redirects recorded."""

    @classmethod
    def setUpClass(cls):
        cls.server = http.server.HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_check_one(self):
        _Handler.hits.clear()
        crf._last_request[0] = 0.0
        r = crf.check_one(self.base + "/old", "dv_program_page", "2026-09-30")
        self.assertEqual(r["http_status"], 200)
        self.assertTrue(r["redirected"])
        self.assertFalse(r["https"])
        self.assertTrue(r["quick_exit"])
        self.assertEqual(r["n_third_party"], 3)
        self.assertEqual([h[:2] for h in _Handler.hits], [("GET", "/old"), ("GET", "/help")])
        self.assertTrue(all(h[2] == crf.USER_AGENT for h in _Handler.hits))
        # the redirect hop waited too: requests at least MIN_INTERVAL_S apart
        self.assertGreaterEqual(_Handler.hits[1][3] - _Handler.hits[0][3], crf.MIN_INTERVAL_S - 0.05)

        missing = crf.check_one(self.base + "/nope", "other", "2026-09-30")
        self.assertEqual((missing["http_status"], missing["error"]), (404, "HTTP 404"))

    def test_no_response_is_not_counted_as_https(self):
        r = crf.check_one("https://unreachable.example.org/", "other", "2026-09-30",
                          fetcher=lambda url: ("", url, "", 0, 5, "URLError", ""))
        self.assertEqual(r["final_https"], "")
        self.assertEqual(crf.summarise([r] * 12)[0]["https_at_end"], 0)

    def test_pdf_is_not_analysed(self):
        crf._last_request[0] = 0.0
        r = crf.check_one(self.base + "/report.pdf", "city_report_pdf", "2026-09-30")
        self.assertEqual((r["http_status"], r["content_type"], r["quick_exit"], r["safety_text"]),
                         (200, "application/pdf", "", ""))

    def test_redirect_to_other_scheme_not_followed(self):
        _Handler.hits.clear()
        crf._last_request[0] = 0.0
        r = crf.check_one(self.base + "/to-ftp", "other", "2026-09-30")
        self.assertEqual(r["http_status"], 302)
        self.assertEqual([h[1] for h in _Handler.hits], ["/to-ftp"])

    def test_redirect_cap(self):
        _Handler.hits.clear()
        crf._last_request[0] = 0.0
        orig = crf.MIN_INTERVAL_S
        crf.polite_wait.__defaults__ = (0.0,)  # keep this test fast; spacing is tested above
        try:
            r = crf.check_one(self.base + "/loop0", "other", "2026-09-30")
        finally:
            crf.polite_wait.__defaults__ = (orig,)
        self.assertEqual(r["http_status"], 302)
        self.assertLessEqual(len(_Handler.hits), crf.MAX_REDIRECTS + 1)

    def test_rate_limit(self):
        crf._last_request[0] = 0.0
        t0 = crf.time.monotonic()
        crf.polite_wait()
        crf.polite_wait()
        self.assertGreaterEqual(crf.time.monotonic() - t0, crf.MIN_INTERVAL_S - 0.05)


class MainTest(unittest.TestCase):
    def test_small_run_writes_results_privately_and_no_summary(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        targets = os.path.join(tmp.name, "targets.csv")
        with open(targets, "w", encoding="utf-8") as f:
            f.write("url,category\nhttps://a.example.gov/,city_agency_page\n")
        raw_dir, pub_dir = os.path.join(tmp.name, "raw", "friction"), os.path.join(tmp.name, "public")
        saved = crf.RAW_DIR, crf.PUBLIC_DIR, crf.fetch, crf.safe_dir
        crf.RAW_DIR, crf.PUBLIC_DIR = raw_dir, pub_dir
        crf.fetch = lambda url: (200, url, "<p>hi</p>", 9, 5, "", "text/html")
        crf.safe_dir = lambda path, label, must_be_under_raw: os.path.realpath(path)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(crf.main(["--targets", targets]), 0)
        finally:
            crf.RAW_DIR, crf.PUBLIC_DIR, crf.fetch, crf.safe_dir = saved
        self.assertEqual(len(os.listdir(raw_dir)), 1)
        self.assertFalse(os.path.exists(pub_dir))  # fewer than 5 sites: summary printed, not saved


class DryRunTest(unittest.TestCase):
    def test_dry_run_makes_no_requests(self):
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        f.write("url,category\nhttps://a.example.gov/,city_agency_page\n")
        f.close()
        self.addCleanup(os.unlink, f.name)
        called = []
        orig = crf.fetch
        crf.fetch = lambda url: called.append(url)  # check_one looks fetch up at call time
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = crf.main(["--targets", f.name, "--dry-run"])
        finally:
            crf.fetch = orig
        self.assertEqual(code, 0)
        self.assertEqual(called, [])
        self.assertIn("Dry run", out.getvalue())

    def test_cloud_folder_refused(self):
        with self.assertRaises(crf.Refused):
            crf.safe_dir("/Users/x/OneDrive/raw/friction", "results folder", must_be_under_raw=False)
        with self.assertRaises(crf.Refused):
            crf.safe_dir(os.path.join(crf.REPO, "processed"), "results folder", must_be_under_raw=True)


if __name__ == "__main__":
    unittest.main()
