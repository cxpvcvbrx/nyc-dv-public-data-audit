"""Check 4: text leak scan of processed/public/ and docs/.
- street-address pattern (ADDRESS from scripts/process_data.py) and phone-number pattern, everywhere;
- in public CSVs, the shelter/site keyword list (SITE_SPECIFIC from process_data.py) in any text value;
- in docs, a named site (a capitalized name followed by a site word such as House, Residence or Shelter).
Only the file and line are reported, never the matched text."""
import csv
import re
from common import REPO, Report, load_process_data, main_wrapper

PHONE = re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
NAMED_SITE = re.compile(r"\b[A-Z][a-z]{2,}(?:\s+[A-Z][a-z]+)*\s+(?:House|Residence|Shelter|Haven|Manor|Family Center)\b")
MAX_LINE = 400  # very long lines are split, so a pattern can never run for long on one line
SAFE_DOC_PATTERNS = re.compile(r"https?://\S+")  # links are checked by other checks; code spans ARE scanned
# Long runs of numbers ("1, 2, 3, ...") are collapsed first: no address has more than three house numbers, and
# older versions of the ADDRESS pattern backtrack badly on such runs (audit R2-B2-05).
NUMBER_RUN = re.compile(r"(?:\d{1,5}[A-Z]?\s*(?:,|&|\band\b|\s)\s*){4,}")


# Site keywords are checked only in free-text columns (titles, descriptions, names, vendors). Category columns such
# as a 311 problem type or a facility type use generic words ("No Shelter") that are not site names.
FREE_TEXT_COL = re.compile(r"title|desc|name|vendor|note|comment|detail_text", re.IGNORECASE)


def scan_text(r, rel, lineno, text, pd_mod, csv_value=False):
    for start in range(0, len(text), MAX_LINE):
        chunk = text[start:start + MAX_LINE]
        if csv_value is None:
            chunk = SAFE_DOC_PATTERNS.sub(" ", chunk)
        chunk = NUMBER_RUN.sub("N ", chunk)
        if pd_mod.ADDRESS.search(chunk):
            r.add(rel, lineno, "looks like a street address")
            return
        if PHONE.search(chunk):
            r.add(rel, lineno, "looks like a phone number")
            return
        if csv_value and pd_mod.SITE_SPECIFIC.search(chunk):
            r.add(rel, lineno, "a text value contains a shelter/site keyword (rule E)")
            return
        if csv_value is None and NAMED_SITE.search(chunk):
            r.add(rel, lineno, "looks like the name of a specific site")
            return


def run():
    pd_mod = load_process_data()
    r = Report("text_leaks", "No addresses, phone numbers or site names in public files and docs")
    for f in sorted((REPO / "processed" / "public").glob("*.csv")):
        rel = f.relative_to(REPO).as_posix()
        with open(f, newline="", encoding="utf-8") as fh:
            reader = csv.reader(fh)
            header = next(reader, [])
            free_text = {i for i, c in enumerate(header) if FREE_TEXT_COL.search(c)}
            for n, row in enumerate(reader, start=2):
                for i, v in enumerate(row):
                    if any(ch.isalpha() for ch in v) or any(ch.isdigit() for ch in v):
                        scan_text(r, rel, n, v, pd_mod, csv_value=i in free_text)
    for f in sorted((REPO / "docs").rglob("*.md")):
        rel = f.relative_to(REPO).as_posix()
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), start=1):
            scan_text(r, rel, n, line, pd_mod, csv_value=None)
    return r.finish("remove or generalize the text (describe it instead of quoting it). For processed/ files, fix "
                    "scripts/process_data.py and run it locally (needs local run: python scripts/process_data.py). "
                    "A reviewed false positive can be listed in scripts/checks/allowlist.json with a reason.")


if __name__ == "__main__":
    main_wrapper(run)
