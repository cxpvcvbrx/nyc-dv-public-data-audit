"""Check 3: every CSV in processed/public/ follows the sanitization rules.
- no column name matches FORBIDDEN from scripts/process_data.py (imported, not copied);
- no visible count below 5 in any count column ("count" or a name ending in "_count");
- tables with demographic columns have no precinct or ZIP column (rule G);
- no latitude/longitude-like values (NYC range with 4+ decimals), as pairs of columns or inside text."""
import csv
import re
from common import REPO, Report, load_process_data, main_wrapper

LAT = re.compile(r"^4[01]\.\d{4,}$")
LON = re.compile(r"^-7[34]\.\d{4,}$")
PAIR_IN_TEXT = re.compile(r"4[01]\.\d{4,}\s*[,;]\s*-7[34]\.\d{4,}")
COUNT_COL = re.compile(r"^count$|_count$", re.IGNORECASE)
SMALL_AREA = re.compile(r"precinct|zip", re.IGNORECASE)


def run():
    pd_mod = load_process_data()
    r = Report("public_data", "Public data files follow rules A, B, F and G")
    for f in sorted((REPO / "processed" / "public").glob("*.csv")):
        rel = f.relative_to(REPO).as_posix()
        with open(f, newline="", encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        if not rows:
            continue
        header, body = rows[0], rows[1:]
        for c in header:
            if pd_mod.FORBIDDEN.search(c):
                r.add(rel, 1, f"column {header.index(c) + 1} has a forbidden name (rules A-C)")
        demo = [c for c in header if pd_mod.DEMOGRAPHIC.search(c)]
        if demo and any(SMALL_AREA.search(c) for c in header):
            r.add(rel, 1, "demographic columns appear together with a precinct or ZIP column (rule G)")
        counts = [i for i, c in enumerate(header) if COUNT_COL.search(c)]
        lat_cols, lon_cols = set(), set()
        for n, row in enumerate(body, start=2):
            for i in counts:
                try:
                    v = float(row[i])
                except (ValueError, IndexError):
                    continue
                if 0 < v < 5:
                    r.add(rel, n, f"column {i + 1} shows a count below 5 that is not suppressed (rule F)")
            for i, v in enumerate(row):
                if LAT.match(v.strip()):
                    lat_cols.add(i)
                if LON.match(v.strip()):
                    lon_cols.add(i)
                if PAIR_IN_TEXT.search(v):
                    r.add(rel, n, f"column {i + 1} contains a latitude/longitude-like pair (rule B)")
        if lat_cols and lon_cols:
            r.add(rel, None, "has columns with latitude-like and longitude-like values (rule B)")
    return r.finish("do not edit processed/ files by hand. Fix scripts/process_data.py and run it locally "
                    "(needs local run: python scripts/process_data.py), then review the output.")


if __name__ == "__main__":
    main_wrapper(run)
