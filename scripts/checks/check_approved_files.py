"""Check 12: the owner-approved files in processed/ already follow rule F (owner decision R2-B6-02).
The check runs the sanitizer's own approved-file step (scripts/process_data.py, process_approved) on a temporary
copy of each approved file. If the result differs from the committed file, the committed file still shows small
counts that the rules would hide, so it has not been regenerated. No rule is copied here: the sanitizer decides."""
import contextlib
import io
import shutil
import tempfile
from pathlib import Path
from common import REPO, Report, load_process_data, main_wrapper

APPROVED_FILES = ("endgbv_fact_sheet_clean_base.csv", "pets_in_shelter_clean_base.csv",
                  "equity_nyc_clean_base.csv")


def run():
    r = Report("approved_files", "Approved files in processed/ follow rule F (no visible counts under 5)")
    p = load_process_data()
    with tempfile.TemporaryDirectory() as d:
        present = []
        for name in APPROVED_FILES:
            src = REPO / "processed" / name
            if src.exists():
                shutil.copy(src, Path(d) / name)
                present.append(name)
        p.APPROVED = Path(d)
        p.PENDING.clear()
        p.LOG.clear()
        try:
            with contextlib.redirect_stdout(io.StringIO()):  # the sanitizer's own log lines are not needed here
                p.process_approved()
        except SystemExit:
            r.add("processed/", None, "the sanitizer refused an approved file (a count of 1 to 4 would stay visible)")
            return r.finish("regenerate locally: python scripts/process_data.py")
        for path, df in p.PENDING:
            df.to_csv(path, index=False)
        for name in present:
            before = (REPO / "processed" / name).read_bytes()
            after = (Path(d) / name).read_bytes()
            if before != after:
                r.add(f"processed/{name}", None, "shows counts the rules would hide (not yet regenerated)")
    return r.finish("on your computer run: python scripts/process_data.py, review the file, and commit it on a branch "
                    "(docs/PUBLISH_GATES.md, gate 2). Never edit processed/ files by hand.")


if __name__ == "__main__":
    main_wrapper(run)
