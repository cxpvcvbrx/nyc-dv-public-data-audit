#!/usr/bin/env python3
"""
reconcile_ll97.py — Reconcile the NYC Open Data Local Law 97 pets-in-shelter extract
against the figures printed in the City's own quarterly PDF reports.

Reproduces the PDF-to-extract matching, the rows with repeated figures, the fiscal-quarter labels and
the reconciled totals in docs/findings/FINDING_04_data_integrity.md. It keeps two questions apart:
does the extract have a ROW labeled for a quarter, and do the PDF's FIGURES appear in any row?

WHY THIS EXISTS
    The City publishes this data twice: as quarterly PDF reports and as a
    machine-readable Open Data extract. They do not agree. This script makes the
    disagreement reproducible by anyone holding the same two sources, so the finding
    rests on arithmetic rather than on assertion.

WHAT IT DOES NOT DO
    It does not decide which publication is correct. That is DHS's to state.
    It does not explain why figures differ or repeat. The two sources do not show that.
    It writes no data file. It prints a report in which every count from 1 to 4 is shown as "<5"
    (rule F), so its output can be shared. The City extract it reads is row-level City data that
    includes small counts, so it is kept in raw/ (local only, never committed).

PROVENANCE OF THE PDF FIGURES
    Every number in PDF_REPORTS below was transcribed by hand from a City PDF and
    re-checked against the page image. The PDFs are not redistributed by this
    repository; SOURCE_NOTE records where each came from so a reader can obtain
    them independently. If you re-transcribe them and get a different number,
    that is a bug in this file and should be raised as an issue.

USAGE
    Download the extract first (NYC Open Data: "Local Law 97 of 2021 - Pets in Shelter Report", CSV)
    and save it as raw/Local_Law_97_of_2021_-_Pets_in_Shelter_Report.csv, then:
    python scripts/reconcile_ll97.py
    python scripts/reconcile_ll97.py --csv path/to/extract.csv
    python scripts/reconcile_ll97.py --json      # machine-readable result

EXIT CODES
    0  reconciliation ran; findings printed (disagreements are the expected result)
    2  the extract could not be read, or its schema is not what this script expects
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import pandas as pd
except ImportError:  # pragma: no cover
    sys.exit("pandas is required: pip install 'pandas>=2.0'")


DEFAULT_CSV = Path("raw") / "Local_Law_97_of_2021_-_Pets_in_Shelter_Report.csv"
K_MIN = 5  # counts from 1 to 4 are never printed (rule F)

SOURCE_NOTE = (
    "Figures transcribed from DHS/HRA/DSS quarterly reports issued under Local Law 97 "
    "of 2021, titled 'LL 97 of 2021 Quarterly Report on Pets Whose Owners Enter "
    "Homeless Shelters'. Retrieved 2026-09-29. See FINDING_04 section 9."
)

# --- Ground truth, transcribed from the City's own PDFs -----------------------------
# 'period' is the reporting timeframe as printed on the PDF itself.
# None means the cell was blank on the PDF (not zero — blank).
PDF_REPORTS = {
    "FY23 Q4": dict(period="2023-04-01..2023-06-30", applicants=17256, had_pet=34,
                    forego=17, days=None, would=33),
    "FY24 Q1": dict(period="2023-07-01..2023-09-30", applicants=11651, had_pet=3,
                    forego=1, days=10.0, would=2),
    "FY24 Q2": dict(period="2023-10-01..2023-12-31", applicants=13526, had_pet=1,
                    forego=0, days=None, would=1),
    "FY24 Q3": dict(period="2024-01-01..2024-03-31", applicants=10824, had_pet=17,
                    forego=14, days=8.57, would=15),
    "FY24 Q4": dict(period="2024-04-01..2024-06-30", applicants=12274, had_pet=4,
                    forego=None, days=None, would=4),
    "FY25 Q1": dict(period="2024-07-01..2024-09-30", applicants=11901, had_pet=2,
                    forego=None, days=None, would=2),
    "FY25 Q2": dict(period="2024-10-01..2024-12-31", applicants=11847, had_pet=2,
                    forego=None, days=None, would=2),
    "FY25 Q3": dict(period="2025-01-01..2025-03-31", applicants=11704, had_pet=10,
                    forego=1, days=7.0, would=8),
    "FY25 Q4": dict(period="2025-04-01..2025-06-30", applicants=12727, had_pet=10,
                    forego=2, days=12.50, would=8),
}

# Rows with no PDF at the URL pattern the other reports use (HTTP 404 when checked). The FY26 Q1
# report was later found on another City site and checked by hand (FINDING_04 section 4.3); its
# figures have not been added to PDF_REPORTS, so this script does not check that row.
NO_PDF_LOCATED = ("2026 Qtr 1", "2026 Qtr 2")

# The combined first report covers three periods at once (its own footnote explains why)
# and is a three-column table. Its body figures were read by automated extraction, which
# is less reliable on multi-column layouts, so the rows below are NOT used for
# reconciliation here. They were verified by hand on 2026-10-08. See FINDING_04 section 5.
NEEDS_HAND_VERIFICATION = ("2022 ANNUAL", "2023 Qtr 2", "2023 Qtr 3")

COL_APPLICANTS = "Total Applicants"
COL_HAD_PET = "Had Pet"
COL_FOREGO = "Clients Choosing to Forego Shelter"
COL_WOULD = "Clients Who Would Have Entered Shelter with Pet if allowed"
COL_DAYS = "Chose to Forego Shelter for How Many Days (avg)"
COL_YEAR = "Date - Year"
COL_QTR = "Date - Quarter"

# NYC fiscal year runs July 1 - June 30. Established from the FY25 Q1 and FY25 Q2
# PDFs, which print both the fiscal label and the calendar months. See
# docs/findings/FINDING_04_data_integrity.md section 6.1.
FISCAL_QUARTER_MONTHS = {1: "Jul-Sep", 2: "Oct-Dec", 3: "Jan-Mar", 4: "Apr-Jun"}


def fail(msg: str) -> None:
    print(msg, file=sys.stderr)
    sys.exit(2)


def load_extract(path: Path) -> pd.DataFrame:
    if not path.exists():
        fail(f"[error] extract not found: {path}\n"
             f"        download it (see USAGE) or pass --csv with the correct path")
    df = pd.read_csv(path)
    # Match column names without regard to case or surrounding spaces.
    by_lower = {c.strip().lower(): c for c in df.columns}
    wanted = (COL_YEAR, COL_QTR, COL_APPLICANTS, COL_HAD_PET, COL_FOREGO, COL_WOULD, COL_DAYS)
    missing = [c for c in wanted if c.lower() not in by_lower]
    if missing:
        fail(f"[error] extract is missing expected columns: {missing}\n"
             f"        the published schema may have changed; update this script "
             f"rather than the finding")
    return df.rename(columns={by_lower[c.lower()]: c for c in wanted})


def as_int(x) -> int:
    return 0 if pd.isna(x) else int(x)


def show(n) -> str:
    """A count for printing: '<5' for 1 to 4 (rule F), '' for blank."""
    if n is None or (isinstance(n, float) and pd.isna(n)):
        return ""
    n = int(n)
    return "<5" if 0 < n < K_MIN else str(n)


def quarterly_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Quarterly rows only. The series also carries one annual (2022) row, which is a
    different unit of observation and must never be summed with the quarterly rows."""
    q = df[df[COL_QTR].notna()].copy()
    q["label"] = q[COL_YEAR].astype(int).astype(str) + " " + q[COL_QTR].astype(str)
    return q


def fiscal_to_calendar(fiscal_year: int, quarter_no: int) -> str:
    months = FISCAL_QUARTER_MONTHS[quarter_no]
    calendar_year = fiscal_year - 1 if quarter_no in (1, 2) else fiscal_year
    return f"{months} {calendar_year}"


def match_pdfs(q: pd.DataFrame) -> list[dict]:
    """Match each PDF to the extract on two independent fields."""
    out = []
    for name, p in PDF_REPORTS.items():
        hits = q[(q[COL_APPLICANTS] == p["applicants"]) & (q[COL_HAD_PET] == p["had_pet"])]
        rows = list(hits["label"])
        out.append({
            "report": name,
            "period_on_pdf": p["period"],
            "applicants": p["applicants"],
            "had_pet": show(p["had_pet"]),
            "forego": show(p["forego"]),
            "row_with_this_label": bool((q["label"] == expected_label(name)).any()),
            "matching_rows": rows,
            "status": ("FIGURES_NOT_FOUND" if len(hits) == 0
                       else "FIGURES_IN_SEVERAL_ROWS" if len(hits) > 1
                       else "matched" if rows[0] == expected_label(name)
                       else "FIGURES_UNDER_ANOTHER_LABEL"),
        })
    return out


def find_repeated_rows(q: pd.DataFrame) -> list[dict]:
    """Rows whose figures are identical on every data field. Applicant count is compared
    separately, so a pair differing only there is still listed. This reports that figures
    repeat; it does not show why."""
    ignore = {COL_YEAR, COL_QTR, "label"}
    data_cols = [c for c in q.columns if c not in ignore and c != COL_APPLICANTS]
    groups: dict[tuple, list[tuple[str, int]]] = {}
    for _, r in q.iterrows():
        key = tuple(r[data_cols].fillna(-1).tolist())
        groups.setdefault(key, []).append((r["label"], int(r[COL_APPLICANTS])))
    return [{"rows": [{"label": l, "applicants": a} for l, a in v],
             "identical_except_applicants": len({a for _, a in v}) > 1}
            for v in groups.values() if len(v) > 1]


def expected_label(report_name: str) -> str:
    """'FY24 Q3' -> '2024 Qtr 3' — the extract label this PDF's data belongs under,
    given that the extract's year/quarter columns are fiscal (Finding 4 section 6.1)."""
    fy, qn = report_name.split()
    return f"20{fy.removeprefix('FY')} Qtr {qn.removeprefix('Q')}"


def reconciled_totals(q: pd.DataFrame) -> dict:
    """Published totals, and the totals after using the PDF's figures where a PDF was checked.

    For each PDF, the extract row labeled for that quarter is REPLACED, not added to: its values
    come out and the PDF's go in, so no quarter is counted twice. A blank PDF cell is not
    zero, so the extract's value is kept there.

    "Reconciled", not "corrected" or "floor": this does not show which publication is right, and
    rows not yet checked could move a total up or down.
    """
    fields = {"had_pet": COL_HAD_PET, "forego": COL_FOREGO, "would": COL_WOULD,
              "applicants": COL_APPLICANTS}
    published = {k: int(q[c].sum()) for k, c in fields.items()}
    change = dict.fromkeys(fields, 0)
    differing: list[dict] = []
    no_row: list[str] = []

    for name, p in PDF_REPORTS.items():
        label = expected_label(name)
        rows = q[q["label"] == label]
        if len(rows) != 1:
            no_row.append(name)
            continue
        row = {k: as_int(rows.iloc[0][c]) for k, c in fields.items()}
        diffs = {k: p[k] - row[k] for k in fields if p[k] is not None and p[k] != row[k]}
        for k, d in diffs.items():
            change[k] += d
        if diffs:
            differing.append({"report": name, "row": label,
                              "fields": {k: {"extract": show(row[k]), "pdf": show(p[k])} for k in diffs}})

    return {
        "published": published,
        "reconciled": {k: published[k] + change[k] for k in fields},
        "change": change,
        "rows_that_differ": differing,
        "reports_without_one_labeled_row": no_row,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", type=Path, default=DEFAULT_CSV,
                    help=f"path to the Open Data extract (default: {DEFAULT_CSV})")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of a report")
    args = ap.parse_args()

    q = quarterly_rows(load_extract(args.csv))
    matches = match_pdfs(q)
    repeated = find_repeated_rows(q)
    totals = reconciled_totals(q)

    calendar = []
    for _, r in q.iterrows():
        qn = int(str(r[COL_QTR]).split()[-1])
        calendar.append({
            "file_label": r["label"],
            "actual_period": fiscal_to_calendar(int(r[COL_YEAR]), qn),
            "applicants": int(r[COL_APPLICANTS]),
            "had_pet": show(as_int(r[COL_HAD_PET])),
        })

    if args.json:
        print(json.dumps({
            "source_note": SOURCE_NOTE,
            "extract": str(args.csv),
            "pdf_matches": matches,
            "repeated_rows": repeated,
            "totals": totals,
            "fiscal_calendar": calendar,
            "quarters_checked": len(PDF_REPORTS),
            "quarters_in_extract": len(q),
        }, indent=2))
        return 0

    w = 78
    print("=" * w)
    print("LL97 RECONCILIATION — City PDF reports vs. NYC Open Data extract")
    print("=" * w)
    print(SOURCE_NOTE)
    print(f"\nextract: {args.csv}")
    print(f"quarterly rows in extract: {len(q)}   quarters checked against a PDF: {len(PDF_REPORTS)}")

    print("\n" + "-" * w)
    print("1. DO EACH PDF'S FIGURES APPEAR IN THE EXTRACT?")
    print("-" * w)
    for m in matches:
        where = ", ".join(m["matching_rows"]) if m["matching_rows"] else "none has these figures"
        label = expected_label(m["report"])
        flag = {"FIGURES_NOT_FOUND": (f"  <-- row '{label}' exists, with other figures" if m["row_with_this_label"]
                                      else f"  <-- and no row is labeled '{label}'"),
                "FIGURES_IN_SEVERAL_ROWS": "  <-- same figures in more than one row",
                "FIGURES_UNDER_ANOTHER_LABEL": f"  <-- UNDER ANOTHER LABEL (expected {label})"}.get(m["status"], "")
        print(f"  {m['report']}  {m['period_on_pdf']}")
        print(f"     applicants={m['applicants']:>6}  had_pet={m['had_pet']:>3}  "
              f"forego={m['forego']:>4}")
        print(f"     extract row: {where}{flag}")

    print("\n" + "-" * w)
    print("2. ROWS WITH REPEATED FIGURES (the extract does not show why)")
    print("-" * w)
    if not repeated:
        print("  none")
    for g in repeated:
        note = " (differ only in Total Applicants)" if g["identical_except_applicants"] else ""
        print(f"  identical on every data field{note}:")
        for r in g["rows"]:
            print(f"     {r['label']:<14} Total Applicants = {r['applicants']:,}")

    print("\n" + "-" * w)
    print("3. EFFECT ON THE HEADLINE NUMBERS")
    print("-" * w)
    pub, rec = totals["published"], totals["reconciled"]
    print(f"  {'measure':<38} {'published':>10} {'reconciled':>10} {'change':>10}")
    for key, name in (("had_pet", "households reporting a pet"),
                      ("forego", "CHOSE TO FOREGO SHELTER"),
                      ("would", "would have entered with pet"),
                      ("applicants", "total applicants")):
        change = f"{totals['change'][key]:+d}"
        print(f"  {name:<38} {show(pub[key]):>10} {show(rec[key]):>10} {change:>10}")
    for d in totals["rows_that_differ"]:
        print(f"\n  Row '{d['row']}' differs from the {d['report']} report on: {', '.join(d['fields'])}.")
    if totals["reports_without_one_labeled_row"]:
        print(f"\n  Not reconciled (no single row with that label): "
              f"{', '.join(totals['reports_without_one_labeled_row'])}")
    print("\n  'Reconciled' means the PDF's figures replace the extract's in the rows checked. Rows")
    print("  not checked could move a total up or down. These are not final totals, and this does")
    print("  not show which publication is right.")

    print("\n" + "-" * w)
    print("4. WHAT EACH FILE LABEL ACTUALLY COVERS (fiscal, not calendar)")
    print("-" * w)
    for c in calendar:
        print(f"  '{c['file_label']}'  =  {c['actual_period']:<14} "
              f"applicants={c['applicants']:>6}  had_pet={c['had_pet']:>3}")
    print("\n  NYC fiscal year: July 1 - June 30. Confirmed from the FY25 Q1 and FY25 Q2 PDFs,")
    print("  which print both the fiscal label and the calendar months. The extract itself")
    print("  carries no field stating this. Charts built without the conversion are")
    print("  mislabeled by up to six months.")

    print("\n" + "=" * w)
    print("This script reports a disagreement between two City publications.")
    print("It does not determine which is authoritative. See FINDING_04 section 7.")
    print("=" * w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
