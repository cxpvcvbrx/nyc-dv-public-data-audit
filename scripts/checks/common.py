"""Shared helpers for the guardrail checks. Findings are reported as file and line only; matched values are
never printed, so a check can never leak what it found into a public CI log."""
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ALLOWLIST_FILE = REPO / "scripts" / "checks" / "allowlist.json"


def tracked_files():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=REPO, capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def load_process_data():
    """Import scripts/process_data.py so the checks use the sanitizer's own patterns (never a copy)."""
    spec = importlib.util.spec_from_file_location("process_data", REPO / "scripts" / "process_data.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def line_fingerprint(path, line):
    """SHA-256 of the stripped line text: identifies a reviewed line without storing its words, and still
    matches after other lines are added above it."""
    try:
        text = (REPO / path).read_text(encoding="utf-8").splitlines()[line - 1]
    except (OSError, IndexError, TypeError):
        return None
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


def allowlisted(check, path, line):
    """Reviewed exceptions in allowlist.json: {"check": [{"file": ..., "line_sha256": ..., "reason": ...}]}.
    "line_sha256" is the fingerprint of the reviewed line; an entry with neither it nor "line" covers the file."""
    try:
        entries = json.loads(ALLOWLIST_FILE.read_text(encoding="utf-8")).get(check, [])
    except FileNotFoundError:
        return False
    fp = line_fingerprint(path, line) if line else None
    for e in entries:
        if e.get("file") != path:
            continue
        if e.get("line_sha256"):
            if fp and e["line_sha256"] == fp:
                return True
        elif e.get("line") in (line, None):
            return True
    return False


class Report:
    def __init__(self, check, title):
        self.check, self.title, self.problems = check, title, []

    def add(self, path, line, what):
        if not allowlisted(self.check, path, line):
            self.problems.append((path, line, what))

    def finish(self, how_to_fix):
        if not self.problems:
            print(f"PASS  {self.title}")
            return 0
        print(f"FAIL  {self.title}: {len(self.problems)} problem(s)")
        for path, line, what in self.problems[:200]:
            where = f"{path}:{line}" if line else path
            print(f"  - {where}: {what}")
        if len(self.problems) > 200:
            print(f"  ... and {len(self.problems) - 200} more")
        print(f"How to fix: {how_to_fix}")
        return 1


def main_wrapper(fn):
    sys.exit(fn())
