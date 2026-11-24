"""Check 6: internal links and anchors in README.md and docs/ point to files and headings that exist.
External links are not fetched (no network in this check)."""
import re
from common import REPO, Report, main_wrapper

LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def slug(heading):
    h = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return h.replace(" ", "-")


def anchors(path):
    out, seen = set(), {}
    in_code = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", line)
        if m and not in_code:
            s = slug(re.sub(r"`|\*\*|\*|\[|\]\([^)]*\)", "", m.group(2)))
            n = seen.get(s, 0)
            out.add(s if n == 0 else f"{s}-{n}")
            seen[s] = n + 1
    return out


def run():
    r = Report("links", "Internal links and anchors work")
    files = [REPO / "README.md", REPO / "SECURITY.md"] + sorted((REPO / "docs").rglob("*.md"))
    for f in [f for f in files if f.exists()]:
        rel = f.relative_to(REPO).as_posix()
        in_code = False
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), start=1):
            if line.strip().startswith("```"):
                in_code = not in_code
            if in_code:
                continue
            for target in LINK.findall(line):
                if re.match(r"^[a-z]+:", target):  # http, https, mailto: not checked here
                    continue
                path_part, _, anchor = target.partition("#")
                dest = (f.parent / path_part).resolve() if path_part else f
                if not dest.exists():
                    r.add(rel, n, "link to a file that does not exist")
                elif anchor and dest.suffix == ".md" and anchor.lower() not in anchors(dest):
                    r.add(rel, n, "link to a heading that does not exist")
    return r.finish("fix the link path or heading name, or remove the link.")


if __name__ == "__main__":
    main_wrapper(run)
