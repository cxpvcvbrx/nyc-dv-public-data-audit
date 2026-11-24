"""Check 13 (advisory): reading level of family-facing English sections.
Measures the Flesch-Kincaid grade of the README "Purpose" section and every "In plain words" / "In plain language"
section in docs/. Sections above grade 8 are reported as WARN. Readability scores are rough guides, so this check
never fails the build; it only points at text to look at again (CLAUDE.md, house style)."""
import re
from common import REPO, main_wrapper

TARGET_GRADE = 8.0
HEADINGS = re.compile(r"^#{2,3}\s+(?:\d+\.\s+)?(Purpose|In plain words|In plain language)\s*$", re.IGNORECASE)
NEXT_HEADING = re.compile(r"^#{1,3}\s")
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")


def syllables(word):
    w = word.lower().strip("'’-")
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def plain(text):
    text = re.sub(r"`[^`]*`", " code ", text)                  # inline code counts as one short word
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)       # keep link text, drop the address
    text = re.sub(r"[*_>#|]", " ", text)
    return text


def grade(text):
    text = plain(text)
    sentences = [s for s in re.split(r"[.!?]+\s|\n\s*[-*]\s|\n\n", text) if WORD.search(s)]
    words = WORD.findall(text)
    if not words or not sentences:
        return None
    syl = sum(syllables(w) for w in words)
    return 0.39 * len(words) / len(sentences) + 11.8 * syl / len(words) - 15.59


def sections(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        if HEADINGS.match(lines[i]):
            start, body = i + 1, []
            i += 1
            while i < len(lines) and not NEXT_HEADING.match(lines[i]):
                body.append(lines[i])
                i += 1
            yield start, lines[start - 1].strip("# ").strip(), "\n".join(body)
        else:
            i += 1


def run():
    files = [REPO / "README.md"] + sorted((REPO / "docs").glob("*.md"))
    warned = 0
    for f in files:
        for line, title, body in sections(f):
            g = grade(body)
            if g is None:
                continue
            rel = f.relative_to(REPO).as_posix()
            status = "ok  " if g <= TARGET_GRADE else "WARN"
            warned += g > TARGET_GRADE
            print(f"  {status} {rel}:{line} \"{title}\" reads at about grade {g:.1f}")
    print(f"PASS  Reading level is advisory ({warned} section(s) above grade {TARGET_GRADE:.0f}; never fails)")
    return 0


if __name__ == "__main__":
    main_wrapper(run)
