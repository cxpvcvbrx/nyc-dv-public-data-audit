#!/usr/bin/env python3
"""
fetch_web_sources.py
NYC DV x Pets -- safe RAW intake for three official web sources.

  W24  Checkbook NYC (NYC Comptroller): contracts and spending for three named DV service providers
  W25  Federal grant awards (USAspending.gov): New York awards under the OVC PAWS pet-shelter program,
       and Office of Justice Programs awards that mention pets or animals
  W26  New York Social Services Law section 459-h: current official text (NY State Senate)

RAW = NOT FOR THE PUBLIC PORTFOLIO. Everything this script writes stays in raw/, which .gitignore
keeps local. Nothing from raw/ is published until scripts/process_data.py (rules A-G,
docs/SANITIZATION_RULES.md) has made it safe.

USAGE (from the repo root)
  python scripts/fetch_web_sources.py --dry-run                 # show the planned requests, download nothing
  python scripts/fetch_web_sources.py --source all
  python scripts/fetch_web_sources.py --source checkbook --fiscal-years 2022-2027 --no-zip
  Keys are read from environment variables only (see KEY_ENV); never write a key in a file.

OUTPUT (default raw/web_intake/)
  CL_RAW_W24_... / CL_RAW_W25_... / CL_RAW_W26_...   one file per request (UTC date and time in the name; never overwritten)
  <file>.REFERENCE.md                                 source, exact URL and parameters, time, count, SHA-256, terms
  MANIFEST.csv                                        one line per file, all runs (local)
  MANIFEST_<YYYYMMDD>T<HHMMSS>Z.csv                   this run's lines only
  CL_WEB_INTAKE_<YYYYMMDD>.zip                        this run's files + references + run manifest (verified; originals kept)
  Prints a summary table (never row contents). Exits with status 1 if any request failed, was refused or was cut short.

SAFETY
  HTTPS only; official hosts only (ALLOWED_HOSTS), also after redirects; per-request deadline; at most one
  request per second, with retries (Retry-After honoured); clear User-Agent; size cap; each source has one
  expected file type, and both the Content-Type and the file's own signature must match it (CSV, XLSX, PDF,
  JSON, XML or HTML only); challenge or CAPTCHA pages stop the source. XML with DOCTYPE or ENTITY is refused.
  Checkbook replies are limited to the named vendor, and only a fixed list of columns is requested
  (columns that could identify program sites are never requested; rule E).
  Output paths inside a cloud-synced folder (OneDrive and similar) are refused, because the sync client
  would upload raw data to the cloud. Output inside this repository must be under raw/.
"""
import argparse, csv, datetime as dt, hashlib, http.client, io, json, os, sys, time, urllib.error, urllib.parse, \
    urllib.request, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT = os.path.join(REPO, "raw", "web_intake")
USER_AGENT = "nyc-dv-crisis-infrastructure-fetch/1.0 (public-data research; low volume; contact via GitHub repository owner)"
TIMEOUT = 60                  # seconds per socket operation
DEADLINE = 300                # seconds per whole request (slow-drip guard)
MIN_INTERVAL = 1.0            # seconds between requests (max 1 request per second)
RETRIES = 3                   # extra attempts on 429 / 5xx / network errors
MAX_BYTES = 50 * 1024 * 1024  # size cap per response
MAX_PAGES = 50                # per query; reaching it is reported as TRUNCATED
CLOUD_SYNC_MARKERS = ("onedrive", "dropbox", "icloud", "clouddocs", "mobile documents", "library/cloudstorage",
                      "google drive", "googledrive", "my drive", "box sync")
CLOUD_SYNC_SEGMENTS = ("box",)  # whole folder names only
CHALLENGE_MARKERS = (b"captcha", b"cf-challenge", b"are you a robot", b"verify you are human", b"access denied")

ALLOWED_HOSTS = {"www.checkbooknyc.com", "api.usaspending.gov", "www.nysenate.gov", "legislation.nysenate.gov"}
KEY_ENV = {"key": "NYSENATE_API_KEY"}  # query parameter -> environment variable

# Content-Type prefixes accepted for each kind (the kind is also checked against the file's own bytes).
KINDS = {
    "csv": ("text/csv", "application/csv"),
    "xlsx": ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",),
    "pdf": ("application/pdf",),
    "json": ("application/json", "text/json"),
    "xml": ("application/xml", "text/xml"),
    "html": ("text/html",),
}


class Refused(Exception):
    """A safety rule stopped this request or file."""


def show(path):
    """Path for messages: relative to the repo, or with the home folder as ~ (no user names in pasted output)."""
    real = os.path.realpath(path)
    repo = os.path.realpath(REPO)
    if real == repo or real.startswith(repo + os.sep):
        return os.path.relpath(real, repo)
    home = os.path.expanduser("~")
    return "~" + real[len(home):] if real.startswith(home) else real


# ---------------------------------------------------------------- network
class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)  # redirects must stay on HTTPS and on an allowed host; Refused propagates directly
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_SafeRedirect())
_last_request = [0.0]


def check_url(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https":
        raise Refused(f"not HTTPS: {p.scheme}://{p.hostname}")
    if (p.hostname or "").lower() not in ALLOWED_HOSTS:
        raise Refused(f"host not on the allowlist: {p.hostname}")
    if p.username or p.password:
        raise Refused("credentials in URL are not allowed")


def redact_url(url):
    p = urllib.parse.urlsplit(url)
    q = [(k, f"<from env {KEY_ENV[k]}>" if k in KEY_ENV else v) for k, v in urllib.parse.parse_qsl(p.query)]
    query = "&".join(f"{k}={v}" for k, v in q)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, "", "")) + ("?" + query if query else "")


def _retry_wait(attempt, retry_after=None):
    if retry_after and retry_after.strip().isdigit():
        return min(60, int(retry_after.strip()))
    return min(60, 2 ** (attempt + 1))


def http(method, url, body=None, headers=None):
    """One polite request. Returns (bytes, content_type, final_url, http_status)."""
    check_url(url)
    hdrs = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    hdrs.update(headers or {})
    data = body.encode("utf-8") if isinstance(body, str) else body
    for attempt in range(RETRIES + 1):
        wait = MIN_INTERVAL - (time.monotonic() - _last_request[0])
        if wait > 0:
            time.sleep(wait)
        _last_request[0] = time.monotonic()
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with _OPENER.open(req, timeout=TIMEOUT) as r:
                check_url(r.geturl())
                declared = r.headers.get("Content-Length")
                if declared and declared.isdigit() and int(declared) > MAX_BYTES:
                    raise Refused(f"response larger than the {MAX_BYTES // 2**20} MB cap")
                chunks, size, start = [], 0, time.monotonic()
                while True:
                    chunk = r.read(1 << 16)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise Refused(f"response larger than the {MAX_BYTES // 2**20} MB cap")
                    if time.monotonic() - start > DEADLINE:
                        raise Refused(f"response took longer than {DEADLINE} s")
                    chunks.append(chunk)
                return b"".join(chunks), (r.headers.get("Content-Type") or "").lower(), r.geturl(), r.status
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < RETRIES:
                time.sleep(_retry_wait(attempt, e.headers.get("Retry-After") if e.headers else None))
                continue
            raise
        except (OSError, http.client.HTTPException):  # URLError, timeouts, resets, incomplete reads
            if attempt < RETRIES:
                time.sleep(_retry_wait(attempt))
                continue
            raise


# ---------------------------------------------------------------- file checks
def sniff(buf):
    """Kind from the file's own bytes, or None."""
    head = buf[:2048].lstrip(b"\xef\xbb\xbf \t\r\n")
    low = head.lower()
    if head.startswith(b"%PDF-"):
        return "pdf"
    if head.startswith(b"PK\x03\x04"):
        try:
            names = zipfile.ZipFile(io.BytesIO(buf)).namelist()
        except zipfile.BadZipFile:
            return None
        return "xlsx" if "[Content_Types].xml" in names and any(n.startswith("xl/") for n in names) else None
    if b"\x00" in buf[:65536]:
        return None
    if low.startswith(b"<!doctype html") or b"<html" in low[:512]:
        return "html"
    if head.startswith(b"<"):
        return "xml"
    if head[:1] in (b"{", b"["):
        try:
            json.loads(buf.decode("utf-8-sig"))
            return "json"
        except (UnicodeDecodeError, ValueError):
            return None
    try:
        rows = list(csv.reader(io.StringIO(buf[:65536].decode("utf-8-sig"))))[:50]
    except (UnicodeDecodeError, csv.Error):
        return None
    rows = [r for r in rows if r]
    if len(rows) >= 2 and len(rows[0]) >= 2 and all(len(r) == len(rows[0]) for r in rows[1:-1]):
        return "csv"
    return None


def _looks_like_challenge(buf):
    """Challenge/CAPTCHA pages are short or say so in their title; normal pages may embed a CAPTCHA widget."""
    low = buf[:65536].lower()
    title = low.split(b"<title", 1)[1].split(b"</title>", 1)[0] if b"<title" in low else b""
    return any(m in title for m in CHALLENGE_MARKERS) or (len(buf) < 20000 and any(m in low for m in CHALLENGE_MARKERS))


def check_file(buf, content_type, expected):
    kind = sniff(buf)
    if kind == "html" and _looks_like_challenge(buf):
        raise Refused("the site sent a challenge or CAPTCHA page; stopping this source (no bypassing)")
    if kind != expected:
        raise Refused(f"expected {expected}, but the file signature is {kind or 'not an allowed type'}")
    ctype = content_type.split(";")[0].strip()
    if not any(ctype.startswith(c) for c in KINDS[kind]):
        raise Refused(f"Content-Type {ctype or 'missing'} does not match the expected type ({expected})")
    if kind == "xml" and (b"<!doctype" in buf[:4096].lower() or b"<!entity" in buf.lower()):
        raise Refused("XML with DOCTYPE or ENTITY declarations is not accepted")
    return kind


def count_records(buf, kind, record_path=None):
    """Record count only; contents are never printed. None when a count does not apply."""
    try:
        if kind == "json" and record_path:
            node = json.loads(buf.decode("utf-8-sig"))
            for key in record_path:
                node = node.get(key) if isinstance(node, dict) else None
            return len(node) if isinstance(node, list) else None
    except (ValueError, UnicodeDecodeError):
        return None
    return None


# ---------------------------------------------------------------- output paths
def safe_dir(path, label):
    real = os.path.realpath(os.path.expanduser(path))
    low = real.lower().replace("\\", "/")
    segments = low.split("/")
    if any(m in low for m in CLOUD_SYNC_MARKERS) or any(s in segments for s in CLOUD_SYNC_SEGMENTS):
        raise Refused(
            f"{label} {show(real)!r} is inside a cloud-synced folder (for example OneDrive). The sync client would "
            "upload raw data to the cloud. Use a local folder such as raw/web_intake.")
    repo = os.path.normcase(os.path.realpath(REPO))
    raw = os.path.join(repo, "raw")
    n = os.path.normcase(real)
    if (n == repo or n.startswith(repo + os.sep)) and not (n == raw or n.startswith(raw + os.sep)):
        raise Refused(f"{label} {show(real)!r} is inside the repository but not under raw/, so git could publish it.")
    return real


# ---------------------------------------------------------------- records of what was fetched
MANIFEST_FIELDS = ["file", "source_id", "source", "method", "url", "final_url", "parameters", "retrieved_utc",
                   "http_status", "content_type", "kind", "records", "bytes", "sha256", "terms_note"]


def write_reference(path, row, access_note):
    with open(path + ".REFERENCE.md", "x", encoding="utf-8") as f:
        f.write(f"# REFERENCE: {os.path.basename(path)}\n\n")
        f.write("RAW, LOCAL ONLY. Do not publish or upload. Sanitize with scripts/process_data.py first.\n\n")
        for k in MANIFEST_FIELDS[1:]:
            f.write(f"- **{k}:** {row[k]}\n")
        f.write(f"- **how to repeat:** {access_note}\n")


def append_manifest(path, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MANIFEST_FIELDS)
        if new:
            w.writeheader()
        w.writerow({k: row[k] for k in MANIFEST_FIELDS})


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def make_zip(zip_dir, day, files, run_manifest):
    base = os.path.join(zip_dir, f"CL_WEB_INTAKE_{day}")
    path, n = base + ".zip", 2
    while os.path.exists(path):  # never overwrite an earlier intake zip
        path, n = f"{base}_{n}.zip", n + 1
    members = [m for f in files for m in (f, f + ".REFERENCE.md")] + [run_manifest]
    try:
        with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as z:
            for m in members:
                z.write(m, arcname=os.path.basename(m))
        with zipfile.ZipFile(path) as z:  # verify: CRC check, then byte-for-byte hash of every member
            bad = z.testzip()
            if bad:
                raise RuntimeError(f"zip check failed on {bad}")
            for m in members:
                if hashlib.sha256(z.read(os.path.basename(m))).hexdigest() != sha256_file(m):
                    raise RuntimeError(f"zip member differs from original: {os.path.basename(m)}")
    except Exception:
        if os.path.exists(path):
            os.remove(path)  # remove only the zip this run just created
        raise
    return path, len(members)


# ---------------------------------------------------------------- W24: Checkbook NYC (NYC Comptroller)
# Documented public API: POST an XML request to https://www.checkbooknyc.com/api (no key).
# Vendor-name search matches on the first letters of the name, so replies can include other vendors;
# only the named vendor's records are kept (data minimization). Only the fixed column lists below are
# requested; columns that could identify program sites are never requested (rule E).
CHECKBOOK = "https://www.checkbooknyc.com/api"
VENDORS = ["Urban Resource Institute", "Volunteers of America-Greater New York", "Safe Horizon"]
CHECKBOOK_PAGE = 1000
CONTRACT_COLUMNS = ["original_amount", "current_amount", "spent_to_date", "vendor", "agency", "contract_type",
                    "award_method", "expense_category", "start_date", "end_date", "registration_date",
                    "industry", "mwbe_category"]
SPENDING_COLUMNS = ["agency", "department", "check_amount", "expense_category", "fiscal_year", "issue_date",
                    "payee_name", "spending_category", "industry", "mwbe_category"]
VENDOR_FIELDS = ("vendor", "prime_vendor", "payee_name")


def _norm(name):
    words = "".join(c if c.isalnum() else " " for c in name.lower()).split()
    return " ".join(w for w in words if w not in ("inc", "incorporated", "the"))


def vendor_matches(name, vendor):
    n, t = _norm(name), _norm(vendor)
    return n == t or n.startswith(t + " ")


def checkbook_body(kind, vendor, fy, start):
    from xml.sax.saxutils import escape
    name_field, name = ("prime_vendor", vendor[:20]) if kind == "Contracts" else ("payee_name", vendor[:100])
    criteria = [(name_field, name), ("fiscal_year", str(fy))]
    if kind == "Contracts":
        criteria += [("status", "registered"), ("category", "expense")]
    cols = CONTRACT_COLUMNS if kind == "Contracts" else SPENDING_COLUMNS
    return ("<request>"
            f"<type_of_data>{kind}</type_of_data>"
            f"<records_from>{start}</records_from><max_records>{CHECKBOOK_PAGE}</max_records>"
            "<search_criteria>"
            + "".join(f"<criteria><name>{n}</name><type>value</type><value>{escape(v)}</value></criteria>"
                      for n, v in criteria)
            + "</search_criteria><response_columns>"
            + "".join(f"<column>{c}</column>" for c in cols)
            + "</response_columns></request>")


def _local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def checkbook_keep_vendor(buf, vendor):
    """Returns (filtered_bytes, received, kept, total). Raises Refused if the reply cannot be limited to the vendor."""
    import xml.etree.ElementTree as ET  # DOCTYPE/ENTITY already refused in check_file
    root = ET.fromstring(buf)
    total = None
    for el in root.iter():
        if _local(el.tag) == "record_count" and (el.text or "").strip().isdigit():
            total = int(el.text.strip())
            break
    pairs = [(p, c) for p in root.iter() for c in list(p) if _local(c.tag) == "transaction"]
    if not pairs:
        if total == 0:
            return buf, 0, 0, 0
        raise Refused("reply has no records and no zero record count (error page or unknown layout); not saved")
    kept = 0
    for parent, rec in pairs:
        names = [(c.text or "") for c in rec if _local(c.tag) in VENDOR_FIELDS]
        if not names:
            raise Refused("reply layout has no vendor or payee field, so it cannot be limited to the named vendor")
        if any(vendor_matches(n, vendor) for n in names):
            kept += 1
        else:
            parent.remove(rec)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), len(pairs), kept, total


def nyc_fiscal_year(today):
    return today.year + 1 if today.month >= 7 else today.year  # NYC fiscal year starts July 1


def plan_checkbook(fiscal_years):
    for kind in ("Contracts", "Spending"):
        for vendor in VENDORS:
            for fy in fiscal_years:
                slug = f"checkbook_{kind.lower()}_{_norm(vendor).replace(' ', '_')[:40]}_fy{fy}"
                yield {"source_id": "W24", "source": f"Checkbook NYC {kind}: {vendor}, FY{fy}", "slug": slug,
                       "method": "POST", "url": CHECKBOOK, "paged": "checkbook", "expect": "xml",
                       "kind_of_data": kind, "vendor": vendor, "fy": fy,
                       "terms": "NYC Comptroller Checkbook NYC public API (no key). Terms of use and robots.txt "
                                "were not readable from the build sandbox; check them before the first run. "
                                "At most 1 request per second.",
                       "access": "POST the XML in 'parameters' to the URL with Content-Type application/xml; "
                                 "raise records_from until all records in record_count are read."}


# ---------------------------------------------------------------- W25: federal awards (USAspending.gov)
# USAspending.gov is the official U.S. Treasury site for federal award data; it includes OJP / OVC grants.
# PAWS = OVC "Emergency and Transitional Pet Shelter and Housing Assistance Grant Program"
# (34 U.S.C. 20127). Assistance listing 16.582 is shared with other OVC programs, so the PAWS query
# is narrowed by keyword, and the keyword query covers any OJP award mentioning pets or animals.
USASPENDING = "https://api.usaspending.gov/api/v2/search/spending_by_award/"
USASPENDING_FIELDS = ["Award ID", "Recipient Name", "Award Amount", "Awarding Agency", "Awarding Sub Agency",
                      "Start Date", "End Date", "Description"]
GRANT_TYPES = ["02", "03", "04", "05"]  # block, formula, project and cooperative-agreement grants
PAGE_SIZE = 100


def usaspending_body(query, page):
    filters = {
        "award_type_codes": GRANT_TYPES,
        "agencies": [{"type": "awarding", "tier": "subtier", "name": "Office of Justice Programs"}],
        "recipient_locations": [{"country": "USA", "state": "NY"}],
        "time_period": [{"start_date": "2007-10-01", "end_date": dt.date.today().isoformat()}],
    }
    if query == "paws":
        filters["program_numbers"] = ["16.582"]
        filters["keywords"] = ["pet", "pets", "PAWS", "animal", "animals"]
    else:  # "pets_animals": any OJP award in New York whose text mentions pets or animals
        filters["keywords"] = ["pet", "pets", "animal", "animals", "companion animal"]
    return {"filters": filters, "fields": USASPENDING_FIELDS, "limit": PAGE_SIZE, "page": page,
            "sort": "Award Amount", "order": "desc"}


def plan_ojp():
    for query in ("paws", "pets_animals"):
        yield {"source_id": "W25", "source": f"USAspending.gov award search ({query})", "slug": f"usaspending_{query}",
               "method": "POST", "url": USASPENDING, "paged": query, "expect": "json", "record_path": ["results"],
               "terms": "Federal public data (U.S. Treasury, USAspending.gov). No key. Terms of use and robots.txt "
                        "were not readable from the build sandbox; check them before the first run. "
                        "At most 1 request per second.",
               "access": "POST JSON to the URL above; body as in 'parameters', increasing 'page' while "
                         "page_metadata.hasNext is true."}


# ---------------------------------------------------------------- W26: NY Social Services Law 459-h
# Section 459-h ("Confidentiality") concerns keeping residential DV program addresses confidential.
# This script stores only the law's text.
NYSENATE_API = "https://legislation.nysenate.gov/api/3/laws/SOS/459-H"
NYSENATE_PAGE = "https://www.nysenate.gov/legislation/laws/SOS/459-H"


def plan_nylaw():
    yield {"source_id": "W26", "source": "NY Senate web page, SOS 459-h", "slug": "nysenate_sos_459h_page",
           "method": "GET", "url": NYSENATE_PAGE, "params": {}, "expect": "html",
           "terms": "Official NY State Senate website. Single page, fetched once.",
           "access": "Open the URL in a browser; save the page as HTML or print to PDF."}
    yield {"source_id": "W26", "source": "NY Senate Open Legislation API, SOS 459-h", "slug": "nysenate_api_sos_459h",
           "method": "GET", "url": NYSENATE_API, "params": {"key": None}, "needs_key": "key", "expect": "json",
           "record_path": None,
           "terms": "Official NY State Senate Open Legislation API. Optional free key; the key is read from "
                    "NYSENATE_API_KEY and never recorded.",
           "access": "GET the URL with ?key=<your key>; the section text is in result.text."}


# ---------------------------------------------------------------- run
SOURCE_PLANS = {"checkbook": "W24", "ojp": "W25", "nylaw": "W26"}


def next_request(item, cursor):
    """(method, url, recorded_url, body, headers, recorded_params) for page `cursor` of one planned item."""
    if item.get("paged") == "checkbook":
        body = checkbook_body(item["kind_of_data"], item["vendor"], item["fy"], cursor)
        return ("POST", item["url"], item["url"], body,
                {"Content-Type": "application/xml", "Accept": "application/xml"}, {"xml_request": body})
    if item.get("paged") in ("paws", "pets_animals"):
        body = usaspending_body(item["paged"], cursor)
        return ("POST", item["url"], item["url"], json.dumps(body),
                {"Content-Type": "application/json", "Accept": "application/json"}, body)
    params = dict(item.get("params") or {})
    if item.get("needs_key"):
        params[item["needs_key"]] = os.environ.get(KEY_ENV[item["needs_key"]], "")
    url = item["url"] + ("?" + urllib.parse.urlencode(params) if params else "")
    recorded = redact_url(url)
    return ("GET", url, recorded, None, {"Accept": "application/json" if item["expect"] == "json" else "text/html"},
            dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(recorded).query)))


def fiscal_years_arg(text):
    try:
        a, _, b = text.partition("-")
        start, end = int(a), int(b or a)
    except ValueError:
        raise argparse.ArgumentTypeError("use a year or a range, e.g. 2026 or 2021-2026")
    latest = nyc_fiscal_year(dt.date.today()) + 1
    if not (2000 <= start <= end <= latest) or end - start > 14:
        raise argparse.ArgumentTypeError(f"years must be 2000-{latest}, start <= end, at most 15 years")
    return list(range(start, end + 1))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Safe raw intake of official web sources W24-W26 (local only).")
    ap.add_argument("--source", choices=["checkbook", "ojp", "nylaw", "all"], default="all")
    ap.add_argument("--dry-run", action="store_true", help="show planned requests; download nothing")
    ap.add_argument("--out", default=DEFAULT_OUT, help="output folder (default raw/web_intake)")
    ap.add_argument("--zip", action=argparse.BooleanOptionalAction, default=True, help="zip new files (default on)")
    ap.add_argument("--zip-dest", default=DEFAULT_OUT, help="zip folder (default raw/web_intake)")
    ap.add_argument("--fiscal-years", type=fiscal_years_arg, default=None,
                    help="Checkbook NYC fiscal years, e.g. 2021-2026 (default: current NYC fiscal year and the 5 before)")
    args = ap.parse_args(argv)

    try:
        out_dir = safe_dir(args.out, "output folder")
        zip_dir = safe_dir(args.zip_dest, "zip folder")
    except Refused as e:
        print(f"[REFUSED] {e}", file=sys.stderr)
        return 2

    now = dt.datetime.now(dt.timezone.utc)
    day, stamp = now.strftime("%Y%m%d"), now.strftime("%Y%m%dT%H%M%SZ")
    cur = nyc_fiscal_year(now.date())
    years = args.fiscal_years or list(range(cur - 5, cur + 1))

    wanted = SOURCE_PLANS.values() if args.source == "all" else [SOURCE_PLANS[args.source]]
    plan = []
    if "W24" in wanted:
        plan += list(plan_checkbook(years))
    if "W25" in wanted:
        plan += list(plan_ojp())
    if "W26" in wanted:
        plan += list(plan_nylaw())

    if args.dry_run:
        print(f"DRY RUN: {len(plan)} planned items; output {show(out_dir)}; "
              f"zip {'on' if args.zip else 'off'} -> {show(zip_dir)}")
        for item in plan:
            first = next_request(item, 1)
            paging = " (paged)" if item.get("paged") else ""
            key_note = ""
            if item.get("needs_key") and not os.environ.get(KEY_ENV[item["needs_key"]]):
                key_note = f"  [NEEDS KEY: set {KEY_ENV[item['needs_key']]}]"
            print(f"  {item['source_id']}  {first[0]:4} {first[2]}{paging}  <- {item['source']}{key_note}")
        return 0

    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(zip_dir, exist_ok=True)
    manifest = os.path.join(out_dir, "MANIFEST.csv")
    run_manifest = os.path.join(out_dir, f"MANIFEST_{stamp}.csv")
    results, saved = [], []
    for item in plan:
        if item.get("needs_key") and not os.environ.get(KEY_ENV[item["needs_key"]]):
            results.append((item["source_id"], item["slug"], "-", "-", "-", "-", f"NEEDS KEY ({KEY_ENV[item['needs_key']]})"))
            continue
        cursor, page, more = 1, 1, True
        while more:
            if page > MAX_PAGES:
                results.append((item["source_id"], item["slug"], "-", "-", "-", "-",
                                f"TRUNCATED: stopped after {MAX_PAGES} pages"))
                break
            method, url, recorded_url, body, headers, recorded_params = next_request(item, cursor)
            suffix = f"_p{page:02d}" if item.get("paged") else ""
            name = f"CL_RAW_{item['source_id']}_{item['slug']}{suffix}_{stamp}"
            try:
                buf, ctype, final_url, status = http(method, url, body, headers)
                kind = check_file(buf, ctype, item["expect"])
                note, received_sha = "", hashlib.sha256(buf).hexdigest()
                if item.get("paged") == "checkbook":
                    buf, got, kept, total = checkbook_keep_vendor(buf, item["vendor"])
                    note = (f"received {got} records (record_count {total}), kept {kept} for the named vendor; "
                            f"reply SHA-256 {received_sha}")
                    records = kept
                    cursor += got
                    more = got > 0 and (cursor - 1 < total if total is not None else True)  # unknown total: read until empty
                elif item.get("paged"):
                    records = count_records(buf, kind, item.get("record_path"))
                    more = bool((json.loads(buf).get("page_metadata") or {}).get("hasNext"))
                    cursor += 1
                else:
                    records, more = count_records(buf, kind, item.get("record_path")), False
                path = os.path.join(out_dir, f"{name}.{kind}")
                with open(path, "xb") as f:  # never overwrite an earlier raw file
                    f.write(buf)
                row = {"file": os.path.basename(path), "source_id": item["source_id"], "source": item["source"],
                       "method": method, "url": recorded_url,
                       "final_url": redact_url(final_url) if final_url != url else "",
                       "parameters": json.dumps(recorded_params, ensure_ascii=False),
                       "retrieved_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                       "http_status": status, "content_type": ctype, "kind": kind,
                       "records": "" if records is None else records, "bytes": len(buf),
                       "sha256": sha256_file(path), "terms_note": item["terms"] + (f" {note}." if note else "")}
                write_reference(path, row, item["access"])
                append_manifest(manifest, row)
                append_manifest(run_manifest, row)
                saved.append(path)
                results.append((item["source_id"], row["file"], kind, row["records"], len(buf), row["sha256"][:12], "ok"))
            except Refused as e:
                results.append((item["source_id"], name, "-", "-", "-", "-", f"REFUSED: {e}"))
                break
            except Exception as e:  # network or HTTP error: report the type and status only, never the body or URL
                results.append((item["source_id"], name, "-", "-", "-", "-",
                                f"FAILED: {type(e).__name__} {getattr(e, 'code', '')}".strip()))
                break
            page += 1

    zip_note = "zip off"
    if args.zip and saved:
        try:
            zpath, members = make_zip(zip_dir, day, saved, run_manifest)
            zip_note = f"zip {show(zpath)}: {members} files, verified"
        except Exception as e:
            zip_note = f"ZIP FAILED: {type(e).__name__}"  # no message: it can hold absolute local paths
            results.append(("zip", "-", "-", "-", "-", "-", zip_note))

    print(f"\n{'ID':4} {'file':72} {'kind':5} {'records':>8} {'bytes':>10} {'sha256':12}  status")
    for sid, f, kind, rec, size, sha, status in results:
        print(f"{sid:4} {f[:72]:72} {kind:5} {str(rec):>8} {str(size):>10} {sha:12}  {status}")
    print(f"\n{len(saved)} files saved to {show(out_dir)}; {zip_note}. Raw data: keep local, never publish.")
    failed = any(r[6].startswith(("FAILED", "REFUSED", "ZIP FAILED", "TRUNCATED")) for r in results)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
