"""Check 7: Spanish text uses neutral Latin American Spanish.
Flags vosotros forms and peninsular words (ordenador, móvil, coger, vale) in README.md's "Español" section and in
any Spanish section of docs/ (a heading containing "español", "Resumen en español" or "Ejemplo en español").
"Vale la pena" and "vale más/menos" are neutral and are not flagged."""
import re
from common import REPO, Report, main_wrapper

RULES = [
    (re.compile(r"\bvosotr[oa]s\b|\bvuestr[oa]s?\b|\bos\s+\w+(?:áis|éis|ís)\b", re.IGNORECASE), "vosotros form"),
    (re.compile(r"\b\w{2,}(?:áis|éis)\b", re.IGNORECASE), "vosotros verb ending (-áis / -éis)"),
    (re.compile(r"\bordenador(?:es)?\b", re.IGNORECASE), "'ordenador' (use 'computadora')"),
    (re.compile(r"\bm[óo]vil(?:es)?\b", re.IGNORECASE), "'móvil' for a phone (use 'celular' or 'teléfono')"),
    (re.compile(r"\bcog(?:er|e|es|en|i[óo]|imos)\b", re.IGNORECASE), "'coger' (use 'tomar' or 'agarrar')"),
    (re.compile(r"\bvale\b(?!\s+(?:la\s+pena|m[áa]s|menos))", re.IGNORECASE), "'vale' as 'OK' (use 'de acuerdo')"),
]
SPANISH_HEADING = re.compile(r"^#{1,6}\s+(?:español|espanol|resumen en español|ejemplo en español|versión en español)\s*$",
                             re.IGNORECASE)


def spanish_lines(path):
    """Lines inside Spanish sections: from a Spanish heading to the next heading of the same or higher level."""
    level, out = None, []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        m = re.match(r"^(#{1,6})\s", line)
        if m:
            if SPANISH_HEADING.match(line):
                level = len(m.group(1))
                continue
            if level is not None and len(m.group(1)) <= level:
                level = None
        if level is not None:
            out.append((n, line))
    return out


def run():
    r = Report("spanish", "Spanish text is neutral Latin American Spanish")
    files = [REPO / "README.md"] + sorted((REPO / "docs").rglob("*.md"))
    for f in [f for f in files if f.exists()]:
        rel = f.relative_to(REPO).as_posix()
        for n, line in spanish_lines(f):
            text = re.sub(r"`[^`]*`|https?://\S+", " ", line)
            for pattern, what in RULES:
                if pattern.search(text):
                    r.add(rel, n, what)
                    break
    return r.finish("use neutral Latin American Spanish that also reads naturally in the Caribbean and Central "
                    "America (for example 'computadora', 'celular', 'ustedes').")


if __name__ == "__main__":
    main_wrapper(run)
