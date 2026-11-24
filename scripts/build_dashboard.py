"""Build the public dashboard page (docs/dashboard/index.html) from tables already published in this repo.

Code computes, the page only draws: every number on the dashboard comes from this script.

Inputs (all committed, all already sanitized; no raw data is read):
  processed/endgbv_fact_sheet_clean_base.csv  (hotline, police reports, Family Justice Centers, NYC HOPE, programs)
  processed/pets_in_shelter_clean_base.csv
  processed/public/animal_abuse_311_by_precinct_year.csv
  processed/public/*.csv (row and hidden-cell counts only, for the privacy panel)

Output:
  docs/dashboard/index.html  (dashboard.template.html with the data inlined)

Safe to run in a cloud session: it never touches raw/ and never writes to processed/.
Usage from the repo root:  python scripts/build_dashboard.py
"""
import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROCESSED = REPO / "processed"
TEMPLATE = REPO / "docs" / "dashboard" / "dashboard.template.html"
OUT = REPO / "docs" / "dashboard" / "index.html"

BOROUGHS = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"]
ENDGBV_COLS = {"Bronx": "bronx", "Brooklyn": "brooklyn", "Manhattan": "manhattan",
               "Queens": "queens", "Staten Island": "staten island"}
K_MIN = 5
# The 311 extract ends on 2026-03-16 (docs/SOURCES.md), so 2026 is a partial year and is left out of the yearly chart.
LAST_FULL_311_YEAR = 2025


def num(value):
    value = (value or "").strip()
    if value == "":
        return None
    n = float(value)
    return int(n) if n.is_integer() else n


def read(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    # Some source headers carry stray spaces ("queens "); normalise them.
    return [{k.strip(): v for k, v in r.items()} for r in rows]


def endgbv():
    rows = read(PROCESSED / "endgbv_fact_sheet_clean_base.csv")
    by_cat = {}
    for r in rows:
        cat = r["category"].strip()
        by_cat.setdefault(cat, {})[int(r["year"])] = r

    def citywide(cat):
        return [{"year": y, "value": num(r["citywide"])} for y, r in sorted(by_cat[cat].items())
                if num(r["citywide"]) is not None]

    def by_borough(cat):
        out = []
        for y, r in sorted(by_cat[cat].items()):
            out.append({"year": y, **{b: num(r[ENDGBV_COLS[b]]) for b in BOROUGHS}, "citywide": num(r["citywide"])})
        return out

    # Data-quality check: a citywide total should equal its borough sum when every borough is shown.
    mismatches = []
    for cat, years in by_cat.items():
        for y, r in years.items():
            parts = [num(r[ENDGBV_COLS[b]]) for b in BOROUGHS]
            total = num(r["citywide"])
            if total is None or any(p is None for p in parts):
                continue
            if abs(sum(parts) - total) > 0.5 and sum(parts) > 1000:
                mismatches.append({"category": cat, "year": y, "citywide": total, "borough_sum": sum(parts)})

    # DIRS (all DV incident reports) is used only where the citywide figure matches its boroughs.
    bad = {(m["category"], m["year"]) for m in mismatches}
    dirs_all = [p for p in citywide("DIRS") if ("DIRS", p["year"]) not in bad]

    hotline = citywide("DV_ HotlineC")
    hotline_years = [p["year"] for p in hotline]
    missing_hotline = [y for y in range(min(hotline_years), max(hotline_years) + 1) if y not in hotline_years]

    return {
        "hotline": hotline,
        "hotline_missing_years": missing_hotline,
        "dirs_all": dirs_all,
        "dirs_ipv": citywide("DIRS_IPV"),
        "dirs_fam": citywide("DIRS_FAM"),
        "ipv_by_borough": by_borough("DIRS_IPV"),
        "fjc_civil_visits": citywide("FJC_Total_Civil_Client_Visits"),
        "fjc_civil_visits_by_borough": by_borough("FJC_Total_Civil_Client_Visits"),
        # Ways people reached help, 2019 onward (strength-based view: help-seeking and services in use).
        "hope_unique_visitors": citywide("NYCHOPE_Unique_Visitors"),
        "fjc_unique_clients": citywide("FJC_Civil_Unique"),
        "fjc_unique_clients_by_borough": by_borough("FJC_Civil_Unique"),
        # Programs the fact sheet reports for 2021 to 2023.
        "programs": {
            "rapp_students": citywide("Early_RAPP_Student_Workshops_Participants"),
            "home_pers": citywide("Home+__Clients_PERS"),
            "fjc_mental_health": citywide("FJC_Mental_Health_Services_Clients"),
            "immigration_legal": citywide("Comm_immigration_legal_unique_clients"),
        },
        "quality_mismatches": mismatches,
    }


def assert_no_small_counts(e):
    """Every people count drawn on the page must be 0 or at least K_MIN (no visible count of 1 to 4).

    Raises SystemExit rather than using assert, so the guard still runs under python -O.
    """
    def ok(v):
        return v is None or v == 0 or v >= K_MIN

    series = [e["hope_unique_visitors"], e["fjc_unique_clients"], *e["programs"].values()]
    for s in series:
        for p in s:
            if not ok(p["value"]):
                raise SystemExit(f"visible small count: {p}")
    for r in e["fjc_unique_clients_by_borough"]:
        for b in BOROUGHS:
            if not ok(r[b]):
                raise SystemExit(f"visible small borough count: {r}")


def pets():
    rows = read(PROCESSED / "pets_in_shelter_clean_base.csv")
    annual, quarterly = None, []
    for r in rows:
        year, quarter = r["date - year"].strip(), r["date - quarter"].strip()
        rec = {
            "year": int(year),
            "quarter": quarter or None,
            "applicants": num(r["total applicants"]),
            "had_pet": num(r["had pet"]),
            "would_enter_with_pet": num(r["clients who would have entered shelter with pet if allowed"]),
            "forgo_shelter": num(r["clients choosing to forego shelter"]),
            "intend_regain": num(r["clients who intend to regain possession upon shelter exit"]),
        }
        if quarter:
            quarterly.append(rec)
        elif annual is None:
            annual = rec
    for rec in [annual] + quarterly:
        for key in ("had_pet", "would_enter_with_pet", "forgo_shelter", "intend_regain"):
            v = rec[key]
            assert v is None or v == 0 or v >= K_MIN, f"visible small count in pets table: {rec}"
    return {"annual": annual, "quarterly": quarterly}


def animal_abuse_311():
    rows = read(PROCESSED / "public" / "animal_abuse_311_by_precinct_year.csv")
    totals, hidden = {}, {}
    for r in rows:
        year, borough = int(r["year"]), r["borough"].strip()
        if year > LAST_FULL_311_YEAR or borough not in BOROUGHS:
            continue
        key = (year, borough)
        if r["suppressed"] == "True":
            hidden[key] = hidden.get(key, 0) + 1
        else:
            totals[key] = totals.get(key, 0) + int(r["count"])
    years = sorted({y for y, _ in totals})
    out = []
    for y in years:
        rec = {"year": y, **{b: totals.get((y, b), 0) for b in BOROUGHS}}
        rec["citywide"] = sum(rec[b] for b in BOROUGHS)
        rec["hidden_cells"] = sum(hidden.get((y, b), 0) for b in BOROUGHS)
        out.append(rec)
    return out


def privacy_panel():
    out = []
    for f in sorted((PROCESSED / "public").glob("*.csv")):
        rows = read(f)
        hidden = sum(1 for r in rows if r.get("suppressed") == "True")
        visible_small = [r for r in rows if r.get("suppressed") != "True" and num(r.get("count")) is not None
                         and 0 < num(r.get("count")) < K_MIN]
        assert not visible_small, f"{f.name} shows a count under {K_MIN}"
        out.append({"table": f.stem, "rows": len(rows), "hidden": hidden})
    return out


# Pet-inclusive domestic violence shelter in NYC. Published figures from New York State Senate Resolution
# J1066 of 2023 (adopted 2023-05-23), https://www.nysenate.gov/legislation/bills/2023/J1066, read 2026-11-24.
# Visit logged in docs/SOURCE_REGISTER.md row S4 (added on the source-register branch, PR 4). No shelter names or locations are recorded.
PALS_2023 = {"shelters": 10, "units": 304, "pets_served": 500, "year": 2023}


def pct(a, b):
    return round((a - b) / b * 100, 1)


def headline_numbers(e, p, a):
    hot = {d["year"]: d["value"] for d in e["hotline"]}
    ipv = {d["year"]: d["value"] for d in e["dirs_ipv"]}
    fam = {d["year"]: d["value"] for d in e["dirs_fam"]}
    fjc = {d["year"]: d["value"] for d in e["fjc_civil_visits"]}
    aa = {d["year"]: d["citywide"] for d in a}
    first_aa, last_aa = min(aa), max(aa)
    return {
        "hotline_first": {"year": min(hot), "value": hot[min(hot)]},
        "hotline_2019": hot[2019], "hotline_2020": hot[2020],
        "hotline_change_2019_2020_pct": pct(hot[2020], hot[2019]),
        "hotline_change_first_2019_pct": pct(hot[2019], hot[min(hot)]),
        "ipv_2019": ipv[2019], "ipv_2020": ipv[2020], "ipv_change_2019_2020_pct": pct(ipv[2020], ipv[2019]),
        "ipv_latest": {"year": max(ipv), "value": ipv[max(ipv)]},
        "fam_latest": {"year": max(fam), "value": fam[max(fam)]},
        "hotline_latest": {"year": max(hot), "value": hot[max(hot)]},
        "fjc_2019": fjc[2019], "fjc_2020": fjc[2020], "fjc_change_2019_2020_pct": pct(fjc[2020], fjc[2019]),
        "fjc_latest": {"year": max(fjc), "value": fjc[max(fjc)]},
        "fjc_peak": {"year": max(fjc, key=fjc.get), "value": max(fjc.values())},
        "pets_annual": p["annual"],
        "pals": PALS_2023,
        "pets_would_enter_share_pct": round(p["annual"]["would_enter_with_pet"] / p["annual"]["had_pet"] * 100),
        "aa_first": {"year": first_aa, "value": aa[first_aa]},
        "aa_last": {"year": last_aa, "value": aa[last_aa]},
        "aa_change_pct": pct(aa[last_aa], aa[first_aa]),
        **reach_numbers(e),
    }


def reach_numbers(e):
    hope = {d["year"]: d["value"] for d in e["hope_unique_visitors"]}
    fju = {d["year"]: d["value"] for d in e["fjc_unique_clients"]}
    last = max(fju)
    boro = {r["year"]: r for r in e["fjc_unique_clients_by_borough"]}
    first_b, last_b = min(boro), max(boro)
    boro_change = {b: pct(boro[last_b][b], boro[first_b][b]) for b in BOROUGHS}
    prog = {k: {d["year"]: d["value"] for d in v} for k, v in e["programs"].items()}
    return {
        "hope_2019": hope[2019], "hope_2020": hope[2020], "hope_ratio_2020_2019": round(hope[2020] / hope[2019], 1),
        "hope_2021": hope[2021], "hope_latest": {"year": max(hope), "value": hope[max(hope)]},
        "fju_2019": fju[2019], "fju_2020": fju[2020], "fju_change_2019_2020_pct": pct(fju[2020], fju[2019]),
        "fju_latest": {"year": last, "value": fju[last]}, "fju_change_2019_latest_pct": pct(fju[last], fju[2019]),
        "fjcb_first_year": first_b, "fjcb_last_year": last_b, "fjcb_change_pct": boro_change,
        "rapp_latest": {"year": max(prog["rapp_students"]), "value": prog["rapp_students"][max(prog["rapp_students"])]},
        "rapp_peak": {"year": max(prog["rapp_students"], key=prog["rapp_students"].get), "value": max(prog["rapp_students"].values())},
        "pers_first": {"year": min(prog["home_pers"]), "value": prog["home_pers"][min(prog["home_pers"])]},
        "pers_last": {"year": max(prog["home_pers"]), "value": prog["home_pers"][max(prog["home_pers"])]},
    }


def main():
    e, p, a = endgbv(), pets(), animal_abuse_311()
    assert_no_small_counts(e)
    data = {
        "endgbv": e, "pets": p, "animal_abuse_311": a, "privacy": privacy_panel(),
        "headline": headline_numbers(e, p, a), "k_min": K_MIN,
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    html = TEMPLATE.read_text(encoding="utf-8")
    assert html.count("__DASHBOARD_DATA__") == 1, "template must hold one __DASHBOARD_DATA__ marker"
    OUT.write_text(html.replace("__DASHBOARD_DATA__", blob), encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO)} ({len(blob):,} bytes of data)")
    print(json.dumps(data["headline"], indent=1))
    for m in e["quality_mismatches"]:
        print("data-quality note:", m)


if __name__ == "__main__":
    main()
