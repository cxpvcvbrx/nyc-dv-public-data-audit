"""Check 10: dual-lens guard for docs/THREAT_MODEL.md.
Every row of every table that has a "Risk to survivors" column must have both a framework ID (a column whose
header contains "ID", "ATT&CK", "CWE", "CAPEC", "LINDDUN", "PANOPTIC", "OWASP" or "NIST") and a
"Risk to survivors" entry. Empty cells, "-", "—", "TBD" and "n/a" count as empty."""
import re
from common import REPO, Report, main_wrapper

EMPTY = {"", "-", "—", "–", "tbd", "n/a", "na", "todo"}
ID_HEADER = re.compile(r"\bID\b|ATT&CK|CWE|CAPEC|LINDDUN|PANOPTIC|OWASP|NIST", re.IGNORECASE)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def run():
    r = Report("threat_model", "Every threat-model row has a framework ID and a risk to survivors")
    f = REPO / "docs" / "THREAT_MODEL.md"
    if not f.exists():
        print("note: docs/THREAT_MODEL.md does not exist yet; skipped")
        return 0
    lines = f.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = cells(lines[i])
            risk = [k for k, h in enumerate(header) if "risk to survivors" in h.lower()]
            ids = [k for k, h in enumerate(header) if ID_HEADER.search(h)]
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                if risk:
                    row = cells(lines[j])
                    if not ids or all((row[k] if k < len(row) else "").lower() in EMPTY for k in ids):
                        r.add("docs/THREAT_MODEL.md", j + 1, "row has no framework ID")
                    if all((row[k] if k < len(row) else "").lower() in EMPTY for k in risk):
                        r.add("docs/THREAT_MODEL.md", j + 1, "row has no 'Risk to survivors' entry")
                j += 1
            i = j
        else:
            i += 1
    return r.finish("fill in both the framework ID and the risk to survivors for every row.")


if __name__ == "__main__":
    main_wrapper(run)
