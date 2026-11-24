#!/usr/bin/env python3
"""
fetch_raw_opendata.py
NYC DV x Pets -- RAW intake puller (NYC Open Data / Socrata)

PURPOSE
  Pulls NEW open-data sources (ones NOT already in the DV pipeline folder) into a
  raw, immutable layer, writes a REFERENCE sidecar per source (where it came from,
  exact filters, retrieval timestamp, row count, sha256), then zips everything.

  RAW = NOT FOR THE PUBLIC PORTFOLIO. This output is for local-AI cleanup only.
  Several sources contain addresses / lat-long / victim demographics. Sanitize in
  the Silver layer before anything is published.

USAGE (from the repo root)
  python3 scripts/fetch_raw_opendata.py                   # pull everything
  python3 scripts/fetch_raw_opendata.py --only OD09 OD10  # pull selected sources
  Optional: set env var SOCRATA_APP_TOKEN to avoid throttling (never write it in code).

OUTPUT (always inside raw/, which .gitignore keeps local)
  raw/raw_opendata_<YYYYMMDDTHHMMSSZ>/<SOURCE_ID>_<slug>/data.csv
  raw/raw_opendata_<YYYYMMDDTHHMMSSZ>/<SOURCE_ID>_<slug>/REFERENCE.md
  raw/raw_opendata_<YYYYMMDDTHHMMSSZ>/MANIFEST.csv
  raw/CL_DV_Pet_Raw_OpenData_<YYYYMMDDTHHMMSSZ>.zip  (never overwritten)
  Exits with status 1 if any source failed.
"""
import argparse, csv, datetime as dt, hashlib, io, os, sys, time, urllib.error, urllib.parse, urllib.request, zipfile

BASE = "https://data.cityofnewyork.us"
RAW = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw")
PAGE = 50000  # Socrata page size
USER_AGENT = "nyc-dv-crisis-infrastructure-fetch/1.0 (public-data research; low volume)"
MIN_INTERVAL = 1.0              # at most 1 request per second
MAX_BYTES = 200 * 1024 * 1024   # size cap per page
DEADLINE = 600                  # seconds per page (slow-drip guard)
HOST = urllib.parse.urlsplit(BASE).hostname
CLOUD_SYNC_MARKERS = ("onedrive", "dropbox", "icloud", "clouddocs", "mobile documents", "library/cloudstorage",
                      "google drive", "googledrive", "my drive", "box sync")


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    """Follow redirects only to HTTPS on the same host, so the app token header never leaves it."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        p = urllib.parse.urlsplit(newurl)
        if p.scheme != "https" or p.hostname != HOST:
            raise urllib.error.URLError(f"redirect to {p.scheme}://{p.hostname} refused")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_SafeRedirect())
_last = [0.0]

# Animal-crime PD codes observed in NYPD Complaint Data Current (5uac-w243) on 2026-09-28.
# Some of these codes (344, 816, 940, 946) come from an earlier owner list; their meaning is still to be
# confirmed against the NYPD code list (audit finding B2-15, docs/SOURCES.md).
ANIMAL_PD_CODES = ["344", "815", "816", "817", "818", "844", "846", "940", "946"]
ANIMAL_WHERE = ("pd_cd in(" + ",".join("'%s'" % c for c in ANIMAL_PD_CODES) + ") "
                "OR upper(pd_desc) like '%ANIMAL%'")

SOURCES = [
    # id, slug, dataset_id, where, portal_steps, sensitivity, notes
    ("OD01", "endgbv_resource_directory", "5ziv-wcy4", None,
     "data.cityofnewyork.us > search 'ENDGBV Resource Directory' > Export > CSV (no filter).",
     "HIGH: address, zip, phone, hotline, lat/long, BIN/BBL. Raw only.",
     "Last data update 2019. Check svcs_provided / specialized_svcs text for any pet/animal mention."),
    ("OD02", "family_justice_centers_directory", "xggi-kgx9", None,
     "Search 'Directory of Family Justice Centers' > Export > CSV.",
     "MEDIUM: FJC street addresses + lat/long (public walk-in sites, not confidential shelters).",
     "5 FJCs, one per borough. Join key: borough."),
    ("OD03", "ipv_snapshots_community_district", "qiwj-eg47", None,
     "Search 'Intimate Partner Violence Related Snapshots' > Export > CSV.",
     "LOW: aggregate counts by community district.",
     "Years 2016-2019 observed. Rows include borough 'Total' and JIA/Unknown rows -- do not double count."),
    ("OD04", "family_violence_snapshots_community_district", "a35y-93e7", None,
     "Search 'Family Violence Related Snapshots' > Export > CSV.",
     "LOW: aggregate counts.",
     "Family (incl. child/parent) DIRs, fel. assault, rape by CD. Children angle."),
    ("OD05", "foundation_report_family_violence", "uhw3-ky8e", None,
     "Search 'A Foundation Report: Family Violence' > Export > CSV.",
     "LOW-MEDIUM: aggregate; includes homicide method/sex counts (small cells).",
     "Has child/parent relationship splits + FJC family-client service counts."),
    ("OD06", "dv_race_ethnicity_sex_incidents", "2rb7-7eqa", None,
     "Search 'ENDGBV: The Intersection of Domestic Violence, Race/Ethnicity and Sex' > pick the 2022-12-15 version (2rb7-7eqa; older version ge9t-ywzs) > Export > CSV.",
     "HIGH: incident-level rows with victim/suspect race, sex, age, report_date, precinct. Raw only; aggregate before any use.",
     "2020-2021 NYPD DV incidents with CD poverty/income/unemployment."),
    ("OD07", "dv_and_shootings_precinct", "rvmf-4sg6", None,
     "Search 'relationship between domestic violence and shooting incidents' > Export > CSV.",
     "LOW: precinct aggregates.",
     "2020-2022; DV rates vs shootings by precinct and demographic."),
    ("OD08", "dv_fatality_review_committee", "jcs8-anmt", None,
     "Search 'Domestic Violence Fatality Review Committee Annual Report' > About > Attachments (data dictionary xlsx) + Export.",
     "MEDIUM: homicide counts (small cells).",
     "Portal metadata lists no columns; data may be attachment-only. If CSV pull fails, download attachments manually."),
    # ---- Pet-related crime (new; complements 311 animal abuse + NYPD arrests already held) ----
    ("OD09", "nypd_complaints_historic_animal_crimes", "qgea-i56i", ANIMAL_WHERE,
     "NYPD Complaint Data Historic > Actions > Query/Filter: PD Code is one of {344,815,816,817,818,844,846,940,946} OR PD Description contains 'ANIMAL' > Export filtered CSV. (Full file is multi-GB -- always filter.)",
     "HIGH: complaint-level with victim age group/race/sex, date, precinct, lat/long.",
     "Complaint-level animal crimes (you currently hold arrests + 311 + precinct complaint totals, not complaint rows). No DV flag exists in this dataset."),
    ("OD10", "nypd_complaints_ytd_animal_crimes", "5uac-w243", ANIMAL_WHERE,
     "NYPD Complaint Data Current (Year To Date) > same filter as OD09 > Export.",
     "HIGH: same as OD09.",
     "2026 YTD. Grouped counts by PD code: see the local REFERENCE.md (not published; some are under 5)."),
    ("OD11", "nypd_arrests_ytd_animal_crimes", "uip8-fykc", ANIMAL_WHERE,
     "NYPD Arrest Data (Year to Date) > filter PD Code as OD09 > Export.",
     "HIGH: arrestee age group/sex/race + lat/long.",
     "Extends your NYPD animal-cruelty arrests (held through 2025) into 2026."),
]


def fetch_csv(dataset_id, where):
    """Page through the Socrata CSV endpoint; returns (header, rows, request_urls)."""
    token = os.environ.get("SOCRATA_APP_TOKEN")
    header, rows, urls, offset = None, [], [], 0
    while True:
        params = {"$limit": PAGE, "$offset": offset, "$order": ":id"}
        if where:
            params["$where"] = where
        url = f"{BASE}/resource/{dataset_id}.csv?" + urllib.parse.urlencode(params)
        urls.append(url)
        hdrs = {"User-Agent": USER_AGENT}
        if token:
            hdrs["X-App-Token"] = token
        req = urllib.request.Request(url, headers=hdrs)
        for attempt in range(4):
            wait = MIN_INTERVAL - (time.monotonic() - _last[0])
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.monotonic()
            try:
                with _OPENER.open(req, timeout=120) as r:
                    chunks, size, start = [], 0, time.monotonic()
                    while True:
                        chunk = r.read(1 << 16)
                        if not chunk:
                            break
                        size += len(chunk)
                        if size > MAX_BYTES or time.monotonic() - start > DEADLINE:
                            raise RuntimeError("page over the size or time limit")
                        chunks.append(chunk)
                    text = b"".join(chunks).decode("utf-8")
                break
            except urllib.error.HTTPError as e:  # retry throttling and server errors, honouring Retry-After
                if attempt == 3 or e.code not in (429, 500, 502, 503, 504):
                    raise
                ra = e.headers.get("Retry-After", "") if e.headers else ""
                time.sleep(min(60, int(ra)) if ra.isdigit() else 3 * (attempt + 1))
            except (OSError, RuntimeError) as e:  # retry transient network errors
                if attempt == 3 or isinstance(e, RuntimeError):
                    raise
                time.sleep(3 * (attempt + 1))
        page = list(csv.reader(io.StringIO(text)))
        if not page:
            break
        if header is None:
            header = page[0]
        body = page[1:]
        rows.extend(body)
        if len(body) < PAGE:
            break
        offset += PAGE
    return header or [], rows, urls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", choices=[s[0] for s in SOURCES], help="source ids e.g. OD09 OD10")
    args = ap.parse_args()
    low = os.path.realpath(RAW).lower().replace("\\", "/")
    if any(m in low for m in CLOUD_SYNC_MARKERS) or "box" in low.split("/"):
        print("[REFUSED] raw/ is inside a cloud-synced folder (for example OneDrive). The sync client would upload "
              "raw data to the cloud. Move the project to a local folder first.", file=sys.stderr)
        return 2
    stamp = dt.datetime.now(dt.timezone.utc)
    day = stamp.strftime("%Y%m%dT%H%M%SZ")  # date and time: a second run never overwrites the first
    root = os.path.join(RAW, f"raw_opendata_{day}")
    os.makedirs(root, exist_ok=False)
    manifest = []
    for sid, slug, dsid, where, steps, sens, notes in SOURCES:
        if args.only and sid not in args.only:
            continue
        folder = os.path.join(root, f"{sid}_{slug}")
        os.makedirs(folder, exist_ok=True)
        print(f"[{sid}] {dsid} ...", flush=True)
        status, n, sha = "ok", 0, ""
        try:
            header, rows, urls = fetch_csv(dsid, where)
            n = len(rows)
            path = os.path.join(folder, "data.csv")
            with open(path, "x", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(header)
                w.writerows(rows)
            with open(path, "rb") as f:
                sha = hashlib.sha256(f.read()).hexdigest()
        except Exception as e:
            status, urls = f"FAILED: {type(e).__name__} {getattr(e, 'code', '')}".strip(), [f"{BASE}/resource/{dsid}.csv"]
            n, sha = 0, ""
        ref = f"""# REFERENCE -- {sid} {slug}

- Portfolio: NO (raw layer, local-AI cleanup only)
- Publisher: City of New York via NYC Open Data
- Dataset page: {BASE}/d/{dsid}
- About/metadata: {BASE}/api/views/{dsid}.json
- Retrieved (UTC): {stamp.isoformat(timespec='seconds')}
- Method: Socrata SODA CSV endpoint, paged {PAGE} rows, ordered by :id
- API filter ($where): {where or 'none (full dataset)'}
- Manual portal steps to reproduce: {steps}
- Request URLs:
""" + "\n".join(f"  - {u}" for u in urls) + f"""
- Rows: {n}
- SHA-256 of data.csv: {sha}
- Status: {status}
- Sensitivity: {sens}
- Notes: {notes}
"""
        open(os.path.join(folder, "REFERENCE.md"), "w", encoding="utf-8").write(ref)
        manifest.append([sid, slug, dsid, n, sha, status, where or ""])
    with open(os.path.join(root, "MANIFEST.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_id", "slug", "dataset_id", "rows", "sha256", "status", "where"])
        w.writerows(manifest)
    zpath = os.path.join(RAW, f"CL_DV_Pet_Raw_OpenData_{day}.zip")
    with zipfile.ZipFile(zpath, "x", zipfile.ZIP_DEFLATED) as z:
        for dirpath, _, files in os.walk(root):
            for fn in files:
                p = os.path.join(dirpath, fn)
                z.write(p, os.path.relpath(p, RAW))  # relative names: no local user path in the zip
    failed = [m[0] for m in manifest if m[5] != "ok"]
    print(f"Done. {len(manifest)} sources -> {zpath}" + (f"  FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
