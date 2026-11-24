"""Tests for CI check 11 (scripts/checks/check_disclosure.py). Each test builds a small fake repository in a
temporary folder; nothing real is used."""
import contextlib, io, json, os, shutil, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "checks"))
import check_disclosure as cd  # noqa: E402

TEMPLATE = "docs/disclosure_templates/to_publishing_agency.md"


class CheckDisclosureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        for rel in ("docs/disclosure_templates/TRACKER_TEMPLATE.csv", TEMPLATE,
                    "scripts/checks/disclosure_templates.json"):
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, self.repo / rel)
        required = json.loads((ROOT / "scripts/checks/disclosure_templates.json").read_text(encoding="utf-8"))
        (self.repo / "scripts/checks/disclosure_templates.json").write_text(
            json.dumps({TEMPLATE: required[TEMPLATE]}), encoding="utf-8")
        self.files = ["docs/disclosure_templates/TRACKER_TEMPLATE.csv", TEMPLATE]
        saved = (cd.REPO, cd.tracked_files, cd.REQUIRED_PLACEHOLDERS)
        cd.REPO, cd.tracked_files = self.repo, lambda: list(self.files)
        cd.REQUIRED_PLACEHOLDERS = self.repo / "scripts/checks/disclosure_templates.json"
        self.addCleanup(lambda: setattr(cd, "REPO", saved[0]) or setattr(cd, "tracked_files", saved[1])
                        or setattr(cd, "REQUIRED_PLACEHOLDERS", saved[2]))

    def add(self, rel, text):
        (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / rel).write_text(text, encoding="utf-8")
        self.files.append(rel)

    def failures(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return cd.run()

    def test_clean_repo_passes(self):
        self.assertEqual(self.failures(), 0)

    def test_file_under_raw_disclosures(self):
        self.add("raw/disclosures/tracker.csv", "case_id\n")
        self.assertEqual(self.failures(), 1)

    def test_tracker_with_rows(self):
        header = (ROOT / "docs/disclosure_templates/TRACKER_TEMPLATE.csv").read_text(encoding="utf-8")
        self.add("docs/notes.csv", header + "X,2026-01-01" + "," * 15 + "\n")
        self.assertEqual(self.failures(), 1)

    def test_partly_filled_template(self):
        path = self.repo / TEMPLATE
        path.write_text(path.read_text(encoding="utf-8").replace("[DATASET OR NOTICE NAME]", "Some dataset"),
                        encoding="utf-8")
        self.assertEqual(self.failures(), 1)

    def test_filled_copy_elsewhere(self):
        self.add("notes/letter.md", (ROOT / TEMPLATE).read_text(encoding="utf-8"))
        self.assertGreaterEqual(self.failures(), 1)

    def test_case_id(self):
        self.add("DEV_LOG.md", "Opened C-2026-004 today.\n")
        self.assertEqual(self.failures(), 1)

    def test_org_and_weakness_next_to_policy_link(self):
        self.add("docs/x.md", "Safe Horizon exposes a location; see [policy](RESPONSIBLE_DISCLOSURE.md).\n")
        self.assertEqual(self.failures(), 1)

    def test_generic_sentence_next_to_policy_link_passes(self):
        self.add("docs/x.md", "A record that could expose a site is reported privately "
                              "([policy](RESPONSIBLE_DISCLOSURE.md)).\n")
        self.assertEqual(self.failures(), 0)


if __name__ == "__main__":
    unittest.main()
