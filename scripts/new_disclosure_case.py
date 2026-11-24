#!/usr/bin/env python3
"""
new_disclosure_case.py
Opens a new responsible-disclosure case in the PRIVATE tracker (docs/RESPONSIBLE_DISCLOSURE.md).

  python scripts/new_disclosure_case.py

What it does:
  1. Creates raw/disclosures/ if it does not exist.
  2. On first run, copies docs/disclosure_templates/TRACKER_TEMPLATE.csv to raw/disclosures/tracker.csv.
  3. Appends one blank case row with the next case ID (C-<year>-<number>), today's date, and status "open".
     You then fill in the rest of the row yourself, in a spreadsheet or text editor.

Safety rules (it refuses to run otherwise):
  - The folder must NOT be one git would track. It checks with `git check-ignore`; if git is missing or the
    answer is unclear, it refuses.
  - The folder must NOT be inside a cloud-synced folder (OneDrive, Dropbox, iCloud, Google Drive, Box), because
    the sync app would upload case records.
  - It refuses a tracker that git already tracks, and a folder or tracker that is a symbolic link.
  - It writes only inside the case folder and prints only the new case ID and the tracker's location.
  - The cloud-sync check looks for common folder names only; it cannot see every sync or backup setup (for example
    macOS "Desktop & Documents" sync), so check your own sync settings too.

Exit codes: 0 case added, 1 refused, 2 tracker file does not match the template.
"""
import argparse, csv, datetime as dt, os, re, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DIR = os.path.join(REPO, "raw", "disclosures")
TEMPLATE = os.path.join(REPO, "docs", "disclosure_templates", "TRACKER_TEMPLATE.csv")
TRACKER_NAME = "tracker.csv"

CLOUD_SYNC_MARKERS = ("onedrive", "dropbox", "icloud", "clouddocs", "mobile documents", "library/cloudstorage",
                      "google drive", "googledrive", "my drive")
CLOUD_SYNC_SEGMENTS = ("box",)


class Refused(Exception):
    """A safety rule stopped this run."""


def _nearest_existing(path):
    p = path
    while not os.path.isdir(p):
        parent = os.path.dirname(p)
        if parent == p:
            return None
        p = parent
    return p


def check_folder(path):
    """Raise Refused unless `path` is outside cloud sync and is not a folder git would track."""
    real = os.path.realpath(os.path.expanduser(path))
    low = real.lower().replace("\\", "/")
    if any(m in low for m in CLOUD_SYNC_MARKERS) or any(s in low.split("/") for s in CLOUD_SYNC_SEGMENTS):
        raise Refused("the case folder is inside a cloud-synced folder (for example OneDrive). Case records must "
                      "stay on this computer only.")
    base = _nearest_existing(real)
    if base is None:
        raise Refused("cannot find the case folder's parent.")
    try:
        top = subprocess.run(["git", "-C", base, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    except FileNotFoundError:
        raise Refused("git is not installed, so this script cannot confirm the case folder is never committed.")
    if top.returncode != 0:
        return real  # not inside any git working tree: nothing can commit it by accident
    toplevel = top.stdout.strip()
    probe = os.path.join(real, TRACKER_NAME)  # the file that will be written
    tracked = subprocess.run(["git", "-C", toplevel, "ls-files", "--error-unmatch", probe],
                             capture_output=True, text=True)
    if tracked.returncode == 0:
        raise Refused("the tracker file is already tracked by git (force-added), so new cases would be committed. "
                      "Remove it from git with `git rm --cached` first.")
    ignored = subprocess.run(["git", "-C", toplevel, "check-ignore", "-q", "--no-index", probe],
                             capture_output=True, text=True)
    if ignored.returncode == 0:
        return real
    if ignored.returncode == 1:
        raise Refused("the case folder is inside a git repository and is NOT ignored, so case records could be "
                      "committed. Use raw/disclosures/ (ignored by .gitignore).")
    raise Refused("git could not say whether the case folder is ignored; refusing to be safe.")


def next_case_id(rows, year):
    nums = [int(m.group(1)) for r in rows
            for m in [re.fullmatch(rf"C-{year}-(\d+)", (r.get("case_id") or "").strip())] if m]
    return f"C-{year}-{(max(nums) + 1) if nums else 1:03d}"


def add_case(folder, template=TEMPLATE, today=None):
    """Create the folder and tracker if needed, append a blank case row, and return the new case ID."""
    folder = check_folder(folder)
    today = today or dt.date.today()
    with open(template, newline="", encoding="utf-8") as f:
        header = next(csv.reader(f))
    os.makedirs(folder, exist_ok=True)
    try:
        os.chmod(folder, 0o700)  # owner-only where the system supports it
    except OSError:
        pass
    tracker = os.path.join(folder, TRACKER_NAME)
    if os.path.islink(tracker) or os.path.islink(folder):
        raise Refused("the case folder or tracker is a symbolic link; it could point somewhere git tracks.")
    if not os.path.exists(tracker):
        fd = os.open(tracker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)  # owner-only from the start
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(header)
    with open(tracker, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != header:
            raise ValueError("tracker.csv does not have the template's columns; fix it by hand before adding cases")
        rows = list(reader)
    case_id = next_case_id(rows, today.year)
    row = {k: "" for k in header}
    row.update(case_id=case_id, date_found=today.isoformat(), status="open")
    with open(tracker, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=header).writerow(row)
    return case_id, tracker


def main(argv=None):
    ap = argparse.ArgumentParser(description="Add a blank case to the private disclosure tracker.")
    ap.add_argument("--dir", default=DEFAULT_DIR, help=argparse.SUPPRESS)  # for tests; default raw/disclosures
    args = ap.parse_args(argv)
    try:
        case_id, tracker = add_case(args.dir)
    except Refused as e:
        print(f"[refused] {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"[error] {e}", file=sys.stderr)
        return 2
    shown = os.path.relpath(tracker, REPO) if tracker.startswith(REPO) else os.path.basename(tracker)
    print(f"New case {case_id} added to {shown}. Fill in the row there; never copy it into the repository.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
