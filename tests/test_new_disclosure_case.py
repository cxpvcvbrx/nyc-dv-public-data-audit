"""Tests for scripts/new_disclosure_case.py, mainly its refusal rules. Uses throwaway git repositories in a
temporary folder; no real case data is ever created."""
import csv, datetime as dt, os, subprocess, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import new_disclosure_case as ndc  # noqa: E402


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


class RefusalTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.realpath(self.tmp.name)

    def _repo(self, gitignore=None):
        repo = os.path.join(self.root, "repo")
        os.makedirs(repo)
        git("init", "-q", cwd=repo)
        if gitignore is not None:
            with open(os.path.join(repo, ".gitignore"), "w") as f:
                f.write(gitignore)
        return repo

    def test_refuses_onedrive(self):
        with self.assertRaises(ndc.Refused):
            ndc.check_folder(os.path.join(self.root, "OneDrive - Personal", "raw", "disclosures"))

    def test_refuses_other_cloud_folders(self):
        for name in ("Dropbox", "Google Drive", "Box"):
            with self.assertRaises(ndc.Refused, msg=name):
                ndc.check_folder(os.path.join(self.root, name, "cases"))

    def test_refuses_folder_git_would_track(self):
        repo = self._repo(gitignore="")
        with self.assertRaises(ndc.Refused):
            ndc.check_folder(os.path.join(repo, "docs", "cases"))

    def test_refuses_when_only_a_different_folder_is_ignored(self):
        repo = self._repo(gitignore="raw/friction/\n")
        with self.assertRaises(ndc.Refused):
            ndc.check_folder(os.path.join(repo, "raw", "disclosures"))

    def test_allows_ignored_folder(self):
        repo = self._repo(gitignore="raw/\n")
        path = os.path.join(repo, "raw", "disclosures")
        self.assertEqual(ndc.check_folder(path), path)

    def test_refusal_writes_nothing(self):
        repo = self._repo(gitignore="")
        target = os.path.join(repo, "cases")
        self.assertEqual(ndc.main(["--dir", target]), 1)
        self.assertFalse(os.path.exists(target))

    def test_refuses_force_added_tracker(self):
        repo = self._repo(gitignore="raw/\n")
        folder = os.path.join(repo, "raw", "disclosures")
        os.makedirs(folder)
        open(os.path.join(folder, ndc.TRACKER_NAME), "w").close()
        git("add", "-f", os.path.join("raw", "disclosures", ndc.TRACKER_NAME), cwd=repo)
        with self.assertRaises(ndc.Refused):
            ndc.check_folder(folder)

    def test_refuses_symlinked_tracker(self):
        folder = os.path.join(self.root, "cases")
        os.makedirs(folder)
        os.symlink(os.path.join(self.root, "elsewhere.csv"), os.path.join(folder, ndc.TRACKER_NAME))
        with self.assertRaises(ndc.Refused):
            ndc.add_case(folder)

    def test_real_repo_default_folder_is_ignored(self):
        # The project's own .gitignore must keep raw/disclosures/ out of git.
        self.assertTrue(ndc.check_folder(ndc.DEFAULT_DIR))


class AddCaseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = os.path.join(os.path.realpath(self.tmp.name), "cases")  # outside any git repo

    def test_first_run_copies_template_and_ids_increment(self):
        day = dt.date(2026, 9, 30)
        a, tracker = ndc.add_case(self.folder, today=day)
        b, _ = ndc.add_case(self.folder, today=day)
        self.assertEqual((a, b), ("C-2026-001", "C-2026-002"))
        with open(tracker, newline="") as f:
            rows = list(csv.DictReader(f))
        with open(ndc.TEMPLATE, newline="") as f:
            header = next(csv.reader(f))
        self.assertEqual(list(rows[0].keys()), header)
        self.assertEqual([r["status"] for r in rows], ["open", "open"])
        self.assertEqual({r["date_found"] for r in rows}, {"2026-09-30"})
        self.assertTrue(all(r["notes_private"] == "" for r in rows))
        self.assertEqual(os.stat(tracker).st_mode & 0o777, 0o600)

    def test_mismatched_tracker_is_not_touched(self):
        os.makedirs(self.folder)
        tracker = os.path.join(self.folder, ndc.TRACKER_NAME)
        with open(tracker, "w") as f:
            f.write("something,else\n")
        with self.assertRaises(ValueError):
            ndc.add_case(self.folder)
        with open(tracker) as f:
            self.assertEqual(f.read(), "something,else\n")

    def test_template_has_no_rows(self):
        with open(ndc.TEMPLATE, newline="") as f:
            self.assertEqual(len(list(csv.reader(f))), 1)


if __name__ == "__main__":
    unittest.main()
