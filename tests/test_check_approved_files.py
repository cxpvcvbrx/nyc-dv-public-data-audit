"""Test for CI check 12 (scripts/checks/check_approved_files.py) on throwaway copies of the approved files."""
import contextlib, io, shutil, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "checks"))
sys.path.insert(0, str(ROOT / "scripts"))
import check_approved_files as caf  # noqa: E402


class ApprovedFilesCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        (self.repo / "processed").mkdir()
        self.name = "pets_in_shelter_clean_base.csv"
        saved = caf.REPO
        caf.REPO = self.repo
        self.addCleanup(lambda: setattr(caf, "REPO", saved))

    def run_check(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return caf.run()

    def test_visible_small_count_fails_then_regenerated_passes(self):
        path = self.repo / "processed" / self.name
        path.write_text("date - year,date - quarter,total applicants,had pet\n2024,1,12000,3\n2024,2,11000,40\n",
                        encoding="utf-8")
        self.assertEqual(self.run_check(), 1)
        p = caf.load_process_data()  # regenerate the copy with the sanitizer itself, as the owner would
        p.APPROVED, p.PENDING[:] = self.repo / "processed", []
        with contextlib.redirect_stdout(io.StringIO()):
            p.process_approved()
        for out, df in p.PENDING:
            df.to_csv(out, index=False)
        self.assertEqual(self.run_check(), 0)

    def test_no_approved_files_passes(self):
        self.assertEqual(self.run_check(), 0)


if __name__ == "__main__":
    unittest.main()
