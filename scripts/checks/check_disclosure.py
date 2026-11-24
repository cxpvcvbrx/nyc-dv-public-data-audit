"""Check 11: responsible-disclosure material never enters the repository (docs/RESPONSIBLE_DISCLOSURE.md).
Fails on:
  - any tracked file under raw/disclosures/, or named like a disclosure case (except the helper script and its test);
  - any tracked *tracker*.csv, or any CSV with the tracker's header, that has data rows;
  - a template in docs/disclosure_templates/ missing any of its placeholders (listed in disclosure_templates.json),
    or a new template not listed there;
  - a filled-in copy saved anywhere else (a file outside the template folder with a template's checklist line);
  - a case ID (C-<year>-<number>) outside the helper script and its test;
  - a sentence that links RESPONSIBLE_DISCLOSURE.md and also names an organization and a weakness. This last rule is
    scoped to sentences that link the policy; audit reports legitimately describe weaknesses in general terms.
Reports file and line only."""
import csv
import fnmatch
import io
import json
import re
from common import REPO, Report, tracked_files, main_wrapper

TEMPLATE_DIR = "docs/disclosure_templates/"
TRACKER_TEMPLATE = TEMPLATE_DIR + "TRACKER_TEMPLATE.csv"
CASE_NAME_ALLOWED = {"scripts/new_disclosure_case.py", "tests/test_new_disclosure_case.py"}
REQUIRED_PLACEHOLDERS = REPO / "scripts" / "checks" / "disclosure_templates.json"
FILLED_MARKERS = ("This filled-in copy stays on my computer", "Esta copia llena se queda en mi computadora")
MARKER_ALLOWED = {"scripts/checks/check_disclosure.py", "tests/test_check_disclosure.py"}
CASE_ID = re.compile(r"\bC-\d{4}-\d{3,}\b")
CASE_ID_ALLOWED = CASE_NAME_ALLOWED | {"tests/test_check_disclosure.py", "scripts/checks/check_disclosure.py"}

WEAKNESS = re.compile(r"\b(expos\w*|leak\w*|vulnerab\w*|weakness\w*|insecure|breach\w*|misconfigur\w*|"
                      r"without https|no https|trackers?|unencrypted)\b", re.IGNORECASE)
# Patterns to recognize an organization name. Being listed here implies no finding about anyone.
KNOWN_ORGS = re.compile(r"\b(Urban Resource Institute|URI|Volunteers of America|VOA|Safe Horizon|Sanctuary for "
                        r"Families|Day One|Barrier Free Living|HRA|DHS|DSS|NYPD|DCAS|ENDGBV|OTI|Comptroller|"
                        r"Checkbook NYC|City Record)\b")
GENERIC_ORG = re.compile(r"\b(?:[A-Z][a-z]+ ){1,5}(?:Inc|LLC|Corp|Institute|Center|Centre|Services|Department|"
                         r"Agency|Foundation|Coalition|Alliance|Society|Network|Shelter)\b")
SENTENCE = re.compile(r"[^.!?\n]+(?:[.!?]|$)")


def _csv_rows(text):
    return [r for r in csv.reader(io.StringIO(text)) if any(c.strip() for c in r)]


def run():
    r = Report("disclosure", "No disclosure details, tracker rows or filled-in templates are committed")
    try:
        tracker_header = _csv_rows((REPO / TRACKER_TEMPLATE).read_text(encoding="utf-8"))[0]
    except (OSError, IndexError):
        tracker_header = None
    try:
        required = json.loads(REQUIRED_PLACEHOLDERS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        required = {}
        r.add(str(REQUIRED_PLACEHOLDERS.relative_to(REPO)), None, "placeholder list is missing or unreadable")
    for path in tracked_files():
        low = path.lower()
        if path.startswith("raw/disclosures/") or "/raw/disclosures/" in path:
            r.add(path, None, "files under raw/disclosures/ must never be committed")
            continue
        if fnmatch.fnmatch(low, "*disclosure*case*") and path not in CASE_NAME_ALLOWED:
            r.add(path, None, "looks like a disclosure case record")
        if low.endswith(".csv"):
            try:
                rows = _csv_rows((REPO / path).read_text(encoding="utf-8", errors="replace"))
            except OSError:
                rows = []
            is_tracker = "tracker" in low.rsplit("/", 1)[-1] or (tracker_header and rows and rows[0] == tracker_header)
            if is_tracker and len(rows) > 1:
                r.add(path, None, "a tracker file with data rows; trackers stay in raw/disclosures/")
        is_text = low.endswith((".md", ".csv", ".txt", ".json", ".py", ".yml", ".yaml", ".toml", ".tsv"))
        text = (REPO / path).read_text(encoding="utf-8", errors="replace") if is_text else ""
        if path.startswith(TEMPLATE_DIR) and low.endswith(".md") and not low.endswith("readme.md"):
            if path not in required:
                r.add(path, None, "new template: add its placeholders to scripts/checks/disclosure_templates.json")
            elif any(ph not in text for ph in required[path]):
                r.add(path, None, "this template looks filled in (a placeholder is missing)")
        elif path not in MARKER_ALLOWED and any(m in text for m in FILLED_MARKERS):
            r.add(path, None, "looks like a filled-in disclosure message saved outside the template folder")
        if path not in CASE_ID_ALLOWED:
            for n, line in enumerate(text.splitlines(), start=1):
                if CASE_ID.search(line):
                    r.add(path, n, "contains a disclosure case ID; case records stay in raw/disclosures/")
        if low.endswith(".md"):
            for n, line in enumerate(text.splitlines(), start=1):
                if "RESPONSIBLE_DISCLOSURE.md" not in line:
                    continue
                # protect the dots inside file names before splitting into sentences
                safe = re.sub(r"\.(md|py|csv|org|gov|com)\b", r"_\1", line)
                for sentence in SENTENCE.findall(safe):
                    if "RESPONSIBLE_DISCLOSURE_md" in sentence and WEAKNESS.search(sentence) and \
                            (KNOWN_ORGS.search(sentence) or GENERIC_ORG.search(sentence)):
                        r.add(path, n, "names an organization next to a weakness where the disclosure policy is "
                                       "linked")
    return r.finish("keep case records, trackers and filled-in messages in raw/disclosures/ on your computer only, "
                    "and never name an organization together with a weakness (docs/RESPONSIBLE_DISCLOSURE.md).")


if __name__ == "__main__":
    main_wrapper(run)
