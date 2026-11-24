#!/usr/bin/env python3
"""
check_resource_friction.py
Passive "security friction" checker for public help and government pages.

WHAT IT DOES
  Loads each public page in a list ONCE, the way a normal visitor's browser would, and records what a visitor
  could see: HTTP status, redirects, HTTPS, load time, page size, whether a quick-exit control is present,
  whether safety guidance text is present (clearing history, safer device), which third-party script or frame
  domains the HTML references, and a "last updated" date if one is shown.

WHAT IT NEVER DOES (passive observation only; see docs/COST_OF_FRICTION.md section 4)
  No port scans, no vulnerability scanning, no guessing of paths or parameters, no fuzzing, no logins, no forms,
  no bypassing of anything. One page load (GET) per page, no retries, at most one request every 2 seconds
  including redirect hops (at most 5), a User-Agent that names this project. Scripts on the page are NOT run; only
  HTML pages are read (PDFs and other files are not analysed).

WHERE RESULTS GO (responsible disclosure)
  - Per-site results (URLs, one row per page) go ONLY to raw/friction/results_<date>.csv. raw/ is never
    committed. Organization-level weaknesses are never published.
  - An aggregated summary (counts and percentages by category; no URLs, no organization names) is written to
    processed/public/friction_summary_<date>.csv ONLY if every category covers at least 5 sites (rule F); within
    a category, counts that would single out 1 to 4 sites are hidden (see _hide).
    Otherwise the summary is printed and not saved. processed/public/ is an allowlist: the owner must review
    the file and name it in .gitignore before it can be committed.

INPUT
  raw/friction/targets.csv (never committed), with a header row and two columns:
      url,category
  category must be one of the site categories in data_schema/friction_log_schema.md.

USAGE
  python scripts/check_resource_friction.py --dry-run            # show what would be checked; no requests
  python scripts/check_resource_friction.py                      # check every target
  python scripts/check_resource_friction.py --category dv_program_page

EXIT CODES
  0 done   1 nothing to do or a refused path   2 bad targets file
"""
import argparse, csv, datetime as dt, html.parser, os, re, statistics, sys, time, urllib.error, urllib.parse, \
    urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_TARGETS = os.path.join(REPO, "raw", "friction", "targets.csv")
RAW_DIR = os.path.join(REPO, "raw", "friction")
PUBLIC_DIR = os.path.join(REPO, "processed", "public")

USER_AGENT = ("nyc-dv-crisis-infrastructure-friction-check/1.0 (passive public-page check; one request per page; "
              "public-data research project on GitHub)")
MIN_INTERVAL_S = 2.0   # at most one request every 2 seconds; cannot be lowered from the command line
TIMEOUT_S = 20
MAX_BYTES = 5_000_000  # read at most 5 MB of a page
MAX_REDIRECTS = 5
TOTAL_DEADLINE_S = 60  # stop reading a page after this long, even if data keeps trickling in
K_MIN = 5              # rule F: a summary is saved only if every category covers at least 5 sites

# Same categories as data_schema/friction_log_schema.md. Free-text categories are refused, so an
# organization name can never end up in the public summary by way of the category column.
CATEGORIES = ("city_open_data", "city_agency_page", "city_report_pdf", "state_agency_page", "federal_agency_page",
              "dv_program_page", "hotline_directory", "legal_text", "other")

CLOUD_SYNC_MARKERS = ("onedrive", "dropbox", "icloud", "clouddocs", "mobile documents", "library/cloudstorage",
                      "google drive", "googledrive", "my drive")
CLOUD_SYNC_SEGMENTS = ("box",)

QUICK_EXIT_TEXT = re.compile(
    r"\b(quick[\s-]?exit|exit[\s-]?(this[\s-]?)?(site|page|website)(\s+quickly|\s+now)?|leave[\s-]?(this[\s-]?)?"
    r"(site|page|website)(\s+quickly|\s+now)?|hide[\s-]?(this[\s-]?)?(site|page)|salida\s+r[aá]pida|"
    r"salir\s+(r[aá]pido|de\s+(este|la)\s+(sitio|p[aá]gina)))\b", re.I)
QUICK_EXIT_ATTR = re.compile(r"(quick[-_]?exit|exit[-_]?(site|button|btn|now)|escape[-_]?(button|btn|site)|"
                             r"panic[-_]?(button|btn)|safe[-_]?exit|hide[-_]?site)", re.I)
SAFETY_TEXT = re.compile(
    r"(clear(ing)?\s+(your\s+)?(browser|browsing|internet|search)?\s*history|delete\s+(your\s+)?"
    r"(browsing\s+|browser\s+)?history|safer\s+(computer|device|phone)|(computer|device|phone)\s+(use\s+)?"
    r"(may\s+be|is|could\s+be)\s+(being\s+)?monitored|private\s+(browsing|window)|incognito|"
    r"borrar\s+(el\s+|su\s+)?historial|navegaci[oó]n\s+privada)", re.I)
LAST_UPDATED = re.compile(
    r"(last\s+(updated|modified|reviewed|revised)|page\s+updated|updated\s+on|[uú]ltima\s+actualizaci[oó]n)"
    r"\s*:?\s*(on\s+)?(?P<date>[A-Za-z]{3,9}\.?\s+\d{1,2},?\s+\d{4}|\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2}|"
    r"\d{1,2}\s+[A-Za-z]{3,9}\.?\s+\d{4})", re.I)
META_MODIFIED = ("last-modified", "dcterms.modified", "article:modified_time", "og:updated_time", "dc.date.modified",
                 "date.modified")

# Language availability (see docs/COST_OF_FRICTION.md section 5). Starting list: the ten languages NYC's language-
# access law (Local Law 30 of 2017) names for City agencies, as the project understands it (verify on nyc.gov),
# plus Yiddish and Hebrew. A language counts as "offered" only if the page is in it (<html lang>), links to a
# version in it (hreflang), or has a link labeled with that language's name. A machine-translation widget is
# recorded separately and does not count as offering a language.
LANGUAGES = ("es", "zh", "ru", "bn", "ht", "ko", "ar", "ur", "fr", "pl", "yi", "he")
LANGUAGE_NAMES = {
    "es": ("español", "espanol", "spanish", "en español"),
    "zh": ("中文", "简体中文", "繁體中文", "繁体中文", "chinese", "中文(简体)", "中文(繁體)"),
    "ru": ("русский", "russian", "по-русски"),
    "bn": ("বাংলা", "bengali", "bangla"),
    "ht": ("kreyòl ayisyen", "kreyol ayisyen", "kreyòl", "kreyol", "haitian creole"),
    "ko": ("한국어", "korean"),
    "ar": ("العربية", "عربي", "arabic"),
    "ur": ("اردو", "urdu"),
    "fr": ("français", "francais", "french"),
    "pl": ("polski", "polish"),
    "yi": ("ייִדיש", "יידיש", "yiddish"),
    "he": ("עברית", "hebrew"),
}
_NAME_TO_CODE = {name: code for code, names in LANGUAGE_NAMES.items() for name in names}
MT_WIDGET = re.compile(r"translate\.google(apis)?\.com|google_translate_element|goog-te-|gtranslate|weglot", re.I)

RESULT_FIELDS = ["checked_date", "category", "url", "http_status", "final_url", "content_type", "redirected",
                 "https", "final_https", "response_ms", "bytes", "quick_exit", "safety_text", "third_party_domains",
                 "n_third_party", "last_updated", "page_lang", "languages_offered", "machine_translation_widget",
                 "error"]


class Refused(Exception):
    """A safety rule stopped this run."""


# ---------------------------------------------------------------- paths
def show(path):
    """Path for messages: relative to the repo, or with the home folder as ~."""
    real = os.path.realpath(path)
    repo = os.path.realpath(REPO)
    if real == repo or real.startswith(repo + os.sep):
        return os.path.relpath(real, repo)
    home = os.path.expanduser("~")
    return "~" + real[len(home):] if real.startswith(home) else real


def safe_dir(path, label, must_be_under_raw):
    real = os.path.realpath(os.path.expanduser(path))
    low = real.lower().replace("\\", "/")
    if any(m in low for m in CLOUD_SYNC_MARKERS) or any(s in low.split("/") for s in CLOUD_SYNC_SEGMENTS):
        raise Refused(f"{label} {show(real)!r} is inside a cloud-synced folder (for example OneDrive). "
                      "Per-site results must stay on this computer.")
    if must_be_under_raw:
        raw = os.path.realpath(os.path.join(REPO, "raw"))
        if not (real == raw or real.startswith(raw + os.sep)):
            raise Refused(f"{label} {show(real)!r} is not under raw/, so git could publish per-site results.")
    return real


# ---------------------------------------------------------------- targets
def load_targets(path, only_category=None):
    """Read url,category rows. Returns a list of (url, category); raises ValueError on a bad file."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = [c.strip().lower() for c in (reader.fieldnames or [])]
        if "url" not in cols or "category" not in cols:
            raise ValueError("targets file needs a header row with the columns url,category")
        seen, out = set(), []
        for n, row in enumerate(reader, start=2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            url, cat = row.get("url", ""), row.get("category", "").lower()
            if not url:
                continue
            p = urllib.parse.urlsplit(url)
            if p.scheme not in ("http", "https") or not p.hostname:
                raise ValueError(f"line {n}: not a web address (http or https)")
            if p.username or p.password:
                raise ValueError(f"line {n}: addresses with a user name or password are not allowed")
            if cat not in CATEGORIES:
                raise ValueError(f"line {n}: category must be one of: {', '.join(CATEGORIES)}")
            if only_category and cat != only_category:
                continue
            if url in seen:
                continue  # one request per page, even if listed twice
            seen.add(url)
            out.append((url, cat))
    return out


# ---------------------------------------------------------------- HTML reading (no scripts are run)
def site_of(host):
    """Approximate registrable domain: example.org, or example.co.uk / agency.ny.gov style names."""
    host = (host or "").lower().rstrip(".")
    parts = host.split(".")
    if len(parts) >= 3 and len(parts[-1]) == 2 and parts[-2] in ("co", "com", "org", "gov", "net", "ac", "edu"):
        return ".".join(parts[-3:])
    if len(parts) >= 3 and parts[-1] == "gov" and len(parts[-2]) == 2:  # state portals such as ny.gov, ca.gov
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


class _PageReader(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.src = []            # script and iframe sources
        self.attr_hits = False   # quick-exit words in id/class/aria-label/title
        self.meta_dates = []
        self.text = []
        self._skip = 0           # inside <script> or <style>
        self.page_lang = ""
        self.hreflangs = set()
        self.link_texts = []     # visible text of links, buttons and menu options (for language switchers)
        self._link = 0
        self.mt_widget = False

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in ("script", "style"):
            self._skip += 1
        if tag in ("script", "iframe") and a.get("src"):
            self.src.append(a["src"])
            if MT_WIDGET.search(a["src"]):
                self.mt_widget = True
        if tag == "html" and a.get("lang"):
            self.page_lang = a["lang"].split("-")[0].strip().lower()
        if tag in ("a", "link") and a.get("hreflang"):
            self.hreflangs.add(a["hreflang"].split("-")[0].strip().lower())
        if tag in ("a", "button", "option"):
            self._link += 1
            self.link_texts.append("")
        if MT_WIDGET.search(" ".join(a.get(k, "") for k in ("id", "class"))):
            self.mt_widget = True
        if tag in ("a", "button", "div", "span", "input", "nav"):
            label = " ".join(a.get(k, "") for k in ("id", "class", "aria-label", "title", "value"))
            if QUICK_EXIT_ATTR.search(label) or QUICK_EXIT_TEXT.search(a.get("aria-label", "") + " " +
                                                                      a.get("title", "")):
                self.attr_hits = True
        if tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key in META_MODIFIED and a.get("content"):
                self.meta_dates.append(a["content"])

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag in ("a", "button", "option") and self._link:
            self._link -= 1

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)
            if self._link and self.link_texts:
                self.link_texts[-1] += data


def _to_iso_day(text):
    text = text.strip().replace(".", "").replace(",", "")
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%B %d %Y", "%b %d %Y", "%d %B %Y", "%d %b %Y"):
        try:
            return dt.datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            pass
    m = re.match(r"(\d{4}-\d{2}-\d{2})", text)  # ISO timestamps from meta tags: keep the day only
    return m.group(1) if m else ""


def analyse_html(page_url, body):
    """Everything the checker reads from a page's HTML. Pure function; used by the tests."""
    reader = _PageReader()
    try:
        reader.feed(body)
        reader.close()
    except Exception:
        pass  # malformed HTML: keep what was read
    text = " ".join(" ".join(reader.text).split())
    page_site = site_of(urllib.parse.urlsplit(page_url).hostname)
    third = set()
    for src in reader.src:
        host = urllib.parse.urlsplit(urllib.parse.urljoin(page_url, src)).hostname
        if host and site_of(host) != page_site:
            third.add(site_of(host))
    last = ""
    m = LAST_UPDATED.search(text)
    if m:
        last = _to_iso_day(m.group("date"))
    if not last:
        for value in reader.meta_dates:
            last = _to_iso_day(value)
            if last:
                break
    offered = set(reader.hreflangs)
    if reader.page_lang:
        offered.add(reader.page_lang)
    for label in reader.link_texts:
        code = _NAME_TO_CODE.get(" ".join(label.split()).lower())
        if code:
            offered.add(code)
    return {
        "page_lang": reader.page_lang,
        "languages_offered": sorted(c for c in offered if re.fullmatch(r"[a-z]{2,3}", c)),
        "machine_translation_widget": reader.mt_widget,
        "quick_exit": bool(reader.attr_hits or QUICK_EXIT_TEXT.search(text)),
        "safety_text": bool(SAFETY_TEXT.search(text)),
        "third_party_domains": sorted(third),
        "last_updated": last,
    }


# ---------------------------------------------------------------- network (one GET per page)
class _CountingRedirect(urllib.request.HTTPRedirectHandler):
    max_redirections = MAX_REDIRECTS

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        p = urllib.parse.urlsplit(newurl)
        if p.scheme not in ("http", "https"):
            return None  # never follow to another scheme
        polite_wait()  # each redirect hop is a request too: keep hops at least MIN_INTERVAL_S apart
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_CountingRedirect())
_last_request = [0.0]


def polite_wait(interval=MIN_INTERVAL_S):
    wait = _last_request[0] + interval - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_request[0] = time.monotonic()


def _read_capped(resp):
    """Read at most MAX_BYTES, and stop after TOTAL_DEADLINE_S even if the server sends slowly."""
    chunks, total, deadline = [], 0, time.monotonic() + TOTAL_DEADLINE_S
    while total < MAX_BYTES and time.monotonic() < deadline:
        chunk = resp.read(min(65536, MAX_BYTES - total))
        if not chunk:
            break
        chunks.append(chunk)
        total += len(chunk)
    return b"".join(chunks)


def fetch(url):
    """One page load. Returns (status, final_url, body_text, bytes_read, elapsed_ms, error, content_type).
    body_text is empty unless the page is HTML: PDFs and other files are not analysed."""
    polite_wait()
    req = urllib.request.Request(url, method="GET", headers={
        "User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5"})
    start = time.monotonic()
    try:
        with _OPENER.open(req, timeout=TIMEOUT_S) as resp:
            raw = _read_capped(resp)
            status, final = resp.status, resp.geturl()
            ctype = resp.headers.get_content_type() or ""
            charset = resp.headers.get_content_charset() or "utf-8"
    except urllib.error.HTTPError as e:
        final = e.geturl() or url
        e.close()
        return e.code, final, "", 0, int((time.monotonic() - start) * 1000), f"HTTP {e.code}", ""
    except Exception as e:  # timeout, DNS, TLS, connection refused
        return "", url, "", 0, int((time.monotonic() - start) * 1000), type(e).__name__, ""
    elapsed = int((time.monotonic() - start) * 1000)
    if ctype not in ("text/html", "application/xhtml+xml"):
        return status, final, "", len(raw), elapsed, "", ctype
    try:
        body = raw.decode(charset, errors="replace")
    except LookupError:
        body = raw.decode("utf-8", errors="replace")
    return status, final, body, len(raw), elapsed, "", ctype


def check_one(url, category, today, fetcher=None):
    status, final, body, size, ms, err, ctype = (fetcher or fetch)(url)
    row = {
        "checked_date": today, "category": category, "url": url, "http_status": status, "final_url": final,
        "content_type": ctype,
        "redirected": urllib.parse.urldefrag(final or url)[0] != urllib.parse.urldefrag(url)[0],
        "https": url.lower().startswith("https://"),
        # No response at all (timeout, DNS, TLS): the final address is unknown, so HTTPS is not counted.
        "final_https": (final or "").lower().startswith("https://") if status != "" else "",
        "response_ms": ms, "bytes": size,
        "quick_exit": "", "safety_text": "", "third_party_domains": "", "n_third_party": "", "last_updated": "",
        "page_lang": "", "languages_offered": "", "machine_translation_widget": "", "error": err,
    }
    if body:
        info = analyse_html(final or url, body)
        row.update(quick_exit=info["quick_exit"], safety_text=info["safety_text"],
                   third_party_domains=";".join(info["third_party_domains"]),
                   n_third_party=len(info["third_party_domains"]), last_updated=info["last_updated"],
                   page_lang=info["page_lang"], languages_offered=";".join(info["languages_offered"]),
                   machine_translation_widget=info["machine_translation_widget"])
    return row


# ---------------------------------------------------------------- aggregation
SUMMARY_FIELDS = ["category", "sites", "loaded_ok", "pct_loaded_ok", "https_at_end", "pct_https_at_end",
                  "redirected", "pct_redirected", "quick_exit", "pct_quick_exit", "safety_text", "pct_safety_text",
                  "any_third_party", "pct_any_third_party", "median_third_party_domains", "median_response_ms",
                  "last_updated_shown", "pct_last_updated_shown", "machine_translation_widget",
                  "pct_machine_translation_widget"] + \
                 [f"{p}lang_{c}" for c in LANGUAGES for p in ("", "pct_")] + ["suppressed_cells"]
# Counted over every site in the category:
SITE_COUNTS = ("loaded_ok", "https_at_end", "redirected")
# Counted over pages that loaded (a feature cannot be seen on a page that did not load):
PAGE_COUNTS = ("quick_exit", "safety_text", "any_third_party", "last_updated_shown", "machine_translation_widget") + \
    tuple(f"lang_{c}" for c in LANGUAGES)
SMALL_ROW = 10  # in rows with fewer sites than this, "all" or "none" is also hidden


def _is_ok(r):
    return str(r["http_status"]).isdigit() and 200 <= int(r["http_status"]) < 300


def _hide(count, base):
    """Rule F for the summary. Hide a count when it, or the number of sites WITHOUT the feature, is 1 to 4
    (either one could point at a few organizations), and, in small rows, when it is all or none of them."""
    if base == 0:
        return True
    if 1 <= count < K_MIN or 1 <= base - count < K_MIN:
        return True
    return base < SMALL_ROW and count in (0, base)


def summarise(rows):
    """Counts and percentages by category plus an 'all' row. No URLs, no domains, no organization names.
    Small counts are hidden (see _hide); hidden cells are left blank and listed in suppressed_cells."""
    groups = {}
    for r in rows:
        groups.setdefault(r["category"], []).append(r)
    out = []
    for cat in sorted(groups) + ["all"]:
        rs = rows if cat == "all" else groups[cat]
        ok = [r for r in rs if _is_ok(r)]
        n, n_ok = len(rs), len(ok)
        c = {
            "loaded_ok": n_ok,
            "https_at_end": sum(1 for r in rs if r["final_https"] is True),
            "redirected": sum(1 for r in rs if r["redirected"] is True),
            "quick_exit": sum(1 for r in ok if r["quick_exit"] is True),
            "safety_text": sum(1 for r in ok if r["safety_text"] is True),
            "any_third_party": sum(1 for r in ok if isinstance(r["n_third_party"], int) and r["n_third_party"] > 0),
            "last_updated_shown": sum(1 for r in ok if r["last_updated"]),
            "machine_translation_widget": sum(1 for r in ok if r.get("machine_translation_widget") is True),
        }
        for code in LANGUAGES:
            c[f"lang_{code}"] = sum(1 for r in ok if code in (r.get("languages_offered") or "").split(";"))
        row, hidden = {"category": cat, "sites": n}, []
        for k, v in c.items():
            base = n if k in SITE_COUNTS else n_ok
            if _hide(v, base):
                row[k] = row["pct_" + k] = ""
                hidden.append(k)
            else:
                row[k] = v
                row["pct_" + k] = round(100 * v / base, 1)
        tp = [r["n_third_party"] for r in ok if isinstance(r["n_third_party"], int)]
        ms = [r["response_ms"] for r in ok]
        enough = n_ok >= K_MIN  # a median over fewer than 5 pages describes those few pages
        row["median_third_party_domains"] = statistics.median(tp) if tp and enough else ""
        row["median_response_ms"] = int(statistics.median(ms)) if ms and enough else ""
        row["suppressed_cells"] = ";".join(hidden)
        out.append(row)
    return out


def summary_is_publishable(summary):
    """Rule F: every category row must cover at least K_MIN sites."""
    return bool(summary) and all(r["sites"] >= K_MIN for r in summary)


def unused_path(folder, stem):
    """results_<date>.csv, or results_<date>_2.csv and so on: never overwrite an earlier run."""
    path, n = os.path.join(folder, f"{stem}.csv"), 2
    while os.path.exists(path):
        path, n = os.path.join(folder, f"{stem}_{n}.csv"), n + 1
    return path


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def print_summary(summary):
    print("\ncategory                sites  ok  https  quick_exit  safety_text  third_party  last_updated")
    for r in summary:
        print(f"{r['category']:<22} {r['sites']:>6} {r['loaded_ok']:>3} {r['https_at_end']:>6} "
              f"{r['quick_exit']:>11} {r['safety_text']:>12} {r['any_third_party']:>12} "
              f"{r['last_updated_shown']:>13}")


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description="Passive, one-request-per-page check of public pages.")
    ap.add_argument("--targets", default=DEFAULT_TARGETS, help="CSV with url,category (default: raw/friction/"
                    "targets.csv)")
    ap.add_argument("--category", choices=CATEGORIES, help="check only this category")
    ap.add_argument("--dry-run", action="store_true", help="show what would be checked; make no requests")
    args = ap.parse_args(argv)

    try:
        safe_dir(os.path.dirname(os.path.abspath(args.targets)), "targets folder", must_be_under_raw=False)
        out_dir = safe_dir(RAW_DIR, "results folder", must_be_under_raw=True)
    except Refused as e:
        print(f"[refused] {e}", file=sys.stderr)
        return 1
    if not os.path.exists(args.targets):
        print(f"[error] targets file not found: {show(args.targets)}\n"
              "        create it with a header row 'url,category' (see docs/COST_OF_FRICTION.md section 5)",
              file=sys.stderr)
        return 1
    try:
        targets = load_targets(args.targets, args.category)
    except ValueError as e:
        print(f"[error] {show(args.targets)}: {e}", file=sys.stderr)
        return 2
    if not targets:
        print("Nothing to check.")
        return 1

    by_cat = {}
    for _, cat in targets:
        by_cat[cat] = by_cat.get(cat, 0) + 1
    print(f"{len(targets)} page(s) to check, one GET each, at least {MIN_INTERVAL_S:.0f} s apart "
          f"(about {int(len(targets) * MIN_INTERVAL_S)} s or more).")
    for cat, n in sorted(by_cat.items()):
        note = "" if n >= K_MIN else f"  (fewer than {K_MIN}: the summary will be printed, not saved)"
        print(f"  {cat:<22} {n}{note}")
    if args.dry_run:
        print("\nDry run: no requests were made. Pages that would be checked:")
        for url, cat in targets:
            print(f"  [{cat}] {url}")
        return 0

    today = dt.date.today().isoformat()
    rows = []
    for i, (url, cat) in enumerate(targets, start=1):
        row = check_one(url, cat, today)
        rows.append(row)
        print(f"  {i}/{len(targets)} [{cat}] status={row['http_status'] or row['error']}")

    os.makedirs(out_dir, exist_ok=True)
    results_path = unused_path(out_dir, f"results_{today}")
    write_csv(results_path, RESULT_FIELDS, rows)
    print(f"\nPer-site results (private, never commit): {show(results_path)}")

    summary = summarise(rows)
    print_summary(summary)
    if summary_is_publishable(summary):
        os.makedirs(PUBLIC_DIR, exist_ok=True)
        path = unused_path(PUBLIC_DIR, f"friction_summary_{today}")
        write_csv(path, SUMMARY_FIELDS, summary)
        print(f"\nAggregated summary written: {show(path)}\n"
              "It stays private until you review it and name it in .gitignore (processed/public/ is an allowlist).")
    else:
        print(f"\nSummary NOT saved: at least one category covers fewer than {K_MIN} sites (rule F). "
              "Add more pages to that category, or check it with the others under 'other'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
