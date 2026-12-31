"""Keep corrected wording corrected: phrases withdrawn on 2026-12-31 must not return to current public text.
DEV_LOG.md and docs/audit/ are left out because they are dated records of what was said at the time."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WITHDRAWN = [
    # rows exist; it is the reported figures that do not appear in them
    r"quarters are missing from", r"is missing two quarters", r"faltan dos trimestres", r"not in the open data file at all",
    # no cause has been established for the repeated figures
    r"consistent with a copied row", r"cannot coincide", r"drop and duplicate rows", r"holds a copy of another",
    # privacy steps lower risk; they do not guarantee anonymity
    r"so no person or household can be identified", r"no se pueda identificar a ninguna persona",
    r"makes publication safe\b", r"hace segura la publicaci", r"non-identifying",
]


class PublicClaims(unittest.TestCase):
    def test_withdrawn_phrases_stay_out(self):
        files = [p for p in REPO.rglob("*") if p.suffix in (".md", ".html", ".py")
                 and not {".git", "raw", "audit", "tests"} & set(p.relative_to(REPO).parts) and p.name != "DEV_LOG.md"]
        self.assertGreater(len(files), 30)
        for p in files:
            text = re.sub(r"[\s>]+", " ", p.read_text(encoding="utf-8")).lower()
            for phrase in WITHDRAWN:
                with self.subTest(file=str(p.relative_to(REPO)), phrase=phrase):
                    self.assertIsNone(re.search(phrase, text))

    def test_both_languages_have_the_research_summary_and_its_limits(self):
        en, es = (REPO / "README.md").read_text(encoding="utf-8").split("\n## Español\n")
        for text, needed in ((en, ("## Research summary", "**What I did.**", "**What AI did.**", "**Limits.**")),
                             (es, ("### Resumen de la investigación", "**Lo que hice yo.**",
                                   "**Lo que hizo la inteligencia artificial.**", "**Límites.**"))):
            for part in (*needed, "29", "43"):
                self.assertIn(part, text)


if __name__ == "__main__":
    unittest.main()
