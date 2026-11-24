"""Borough-level comparison: domestic incident reports (DIRs) vs 311 animal-abuse reports (NYC only).

Reads ONLY files already published in this repo (no raw data, no network):
  processed/endgbv_fact_sheet_clean_base.csv   (DIRS_IPV, DIRS_FAM by borough)
  processed/public/animal_abuse_311_by_precinct_year.csv  (summed to borough)
  processed/public/nypd_animal_crime_arrests_by_borough_year.csv (shown only as published, suppression kept)
Code computes; the numbers in the findings doc come from this script's output.
Usage from the repo root:  python scripts/compare_dv_pet.py > /tmp/out.md
"""
import pandas as pd

K_MIN = 5
BOROUGHS = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"]

dv = pd.read_csv("processed/endgbv_fact_sheet_clean_base.csv")
dv.columns = [c.strip() for c in dv.columns]
dv["category"] = dv["category"].str.strip()
dv = dv[dv["category"].isin(["DIRS_IPV", "DIRS_FAM"])]
wide = dv.groupby("year")[["bronx", "brooklyn", "manhattan", "queens", "staten island"]].sum(min_count=1)
wide.columns = BOROUGHS
# both categories must be present for a year, otherwise the total is not comparable
have_both = dv.groupby("year")["category"].nunique() == 2
dirs = wide[have_both].stack().rename("dirs").reset_index()
dirs.columns = ["year", "borough", "dirs"]

a311 = pd.read_csv("processed/public/animal_abuse_311_by_precinct_year.csv")
a311 = a311[a311["borough"].isin(BOROUGHS)]
a311 = a311.groupby(["year", "borough"], as_index=False)["count"].sum().rename(columns={"count": "reports_311"})

m = dirs.merge(a311, on=["year", "borough"])
m = m[m["year"].between(2020, 2023)]  # full years in both sources (2026 is partial)
m["per_1000_dirs"] = (m["reports_311"] / m["dirs"] * 1000).round(1)

print("# Output of scripts/compare_dv_pet.py\n")
print("## Borough x year: DIRs (intimate partner + family) and 311 animal-abuse reports\n")
print("| Year | Borough | DIRs | 311 animal-abuse reports | 311 reports per 1,000 DIRs |\n|---|---|---|---|---|")
for r in m.sort_values(["year", "borough"]).itertuples():
    print(f"| {r.year} | {r.borough} | {int(r.dirs):,} | {int(r.reports_311):,} | {r.per_1000_dirs} |")

print("\n## Rank correlation (Spearman) across borough-years\n")
print(f"n = {len(m)} borough-years (5 boroughs x 4 years). Pooled: {m['dirs'].corr(m['reports_311'], method='spearman'):.2f}")
print("\nWithin each year (n = 5, too small for any significance claim):\n")
for y, g in m.groupby("year"):
    print(f"- {y}: {g['dirs'].corr(g['reports_311'], method='spearman'):.2f}")

print("\n## Change 2020 to 2023 by borough (percent)\n")
print("| Borough | DIRs | 311 animal-abuse reports |\n|---|---|---|")
p = m.pivot(index="borough", columns="year", values=["dirs", "reports_311"])
for b in BOROUGHS:
    d = (p.loc[b, ("dirs", 2023)] / p.loc[b, ("dirs", 2020)] - 1) * 100
    c = (p.loc[b, ("reports_311", 2023)] / p.loc[b, ("reports_311", 2020)] - 1) * 100
    print(f"| {b} | {d:+.1f}% | {c:+.1f}% |")

print("\n## NYPD animal-crime arrests, as published (year 2025 only; counts under 5 are suppressed)\n")
ar = pd.read_csv("processed/public/nypd_animal_crime_arrests_by_borough_year.csv")
vis = ar[~ar["suppressed"].astype(bool)].groupby(["year", "borough"])["count"].sum()
supp = ar[ar["suppressed"].astype(bool)].groupby(["year", "borough"]).size()
print("| Year | Borough | Visible arrests (lower bound) | Hidden cells |\n|---|---|---|---|")
for (y, b) in sorted(set(vis.index) | set(supp.index)):
    print(f"| {y} | {b} | {int(vis.get((y, b), 0))} | {int(supp.get((y, b), 0))} |")
print(f"\nDIRs 2025 are not in the repo's file, so no arrests-vs-DIRs ratio is computed.")
