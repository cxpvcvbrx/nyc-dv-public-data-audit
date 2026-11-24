"""Check 1: no forbidden paths are committed (raw data, zips, downloads, outputs, text dumps, vault folders)."""
import fnmatch
from common import Report, tracked_files, main_wrapper

PATTERNS = ["raw/*", "*/raw/*", "raw_opendata_*/*", "*.zip", "*/data.csv", "data.csv", "CL_RAW_*", "*/CL_RAW_*",
            "outputs/*", "*/outputs/*", "*.txt", "*.obsidian/*", "*/.obsidian/*", "DataAnalysisDV.Obsidian/*",
            "obsidian_vault_data/nyc-dv-crisis-infrastructure/*", "raw/friction/*", "raw/disclosures/*"]
VAULT_ALLOWED = {"obsidian_vault_data/dataset_audit_311_pets.md", "obsidian_vault_data/dataset_audit_nypd_arrests.md"}


def run():
    r = Report("forbidden_paths", "No forbidden files are tracked")
    for path in tracked_files():
        if any(fnmatch.fnmatch(path, p) for p in PATTERNS):
            r.add(path, None, "this kind of file must never be committed")
        elif path.startswith("obsidian_vault_data/") and path not in VAULT_ALLOWED:
            r.add(path, None, "only the owner-named vault notes may be committed")
    return r.finish("remove the file with `git rm --cached <file>` and keep it local; raw data never goes in git. "
                    "If it was already pushed, tell the owner: it must also be removed from history.")


if __name__ == "__main__":
    main_wrapper(run)
