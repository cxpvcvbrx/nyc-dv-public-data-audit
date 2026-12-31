#!/usr/bin/env python3
"""
process_data.py -- Privacy sanitizer for the NYC DV Crisis Infrastructure project.

Reads local raw files from  raw/  (never published) and writes aggregate
tables, designed to lower re-identification risk, to  processed/public/  (the only data folder meant for GitHub).

Sanitization rules A-G (full text: docs/SANITIZATION_RULES.md):
  A  Direct identifiers removed: record keys, names, phones, emails, contact fields.
  B  Location generalized: no addresses, coordinates, BIN/BBL. ZIP / community
     district / precinct / borough only.
  C  Time generalized: exact timestamps reduced to year.
  D  Funding kept: contract amounts, agencies, vendors, award dates (public accountability).
  E  Shelter protection: DV / shelter-related facilities at borough level only; site-specific
     contract titles withheld.
  F  Small-cell suppression: any count below K_MIN is blanked and flagged.
  G  Demographics at borough level only.
  Guardrail: the script refuses to write a public file that contains a forbidden column,
  a date with a time of day, demographics below borough level, or a visible count below K_MIN.

Usage (from the repo root):
    python scripts/process_data.py
    python scripts/process_data.py --private-out ../nyc-dv-private-analysis

Private mode (--private-out): writes the same aggregate tables with rule F (small-cell suppression)
switched off, for the owner's private detailed layer (docs/ACCESS_PROTOCOL.md). Every other rule
still applies: rules A, B, C, E and G and the FORBIDDEN column guardrail are unchanged, so the private
tables never hold record keys, names, addresses, coordinates, exact times, demographics below borough
level, or shelter data below borough level. Output goes only to <folder>/tables/ outside this
repository, each file named *__private.csv; processed/ and its log are not touched, and the approved
files in processed/ are skipped. Never copy private files into this repository (check 1 refuses them).
"""
import argparse
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
OUT = ROOT / "processed" / "public"
K_MIN = 5  # small-cell suppression threshold
PRIVATE = None  # set by --private-out: folder of the private layer, outside this repository
PRIVATE_SUFFIX = "__private.csv"

# Column-name patterns that must never appear in a public file (rules A-C). Fail-safe: when in doubt, block.
FORBIDDEN = re.compile(
    # location (rule B)
    r"address|street|latitude|longitude|lat$|lon$|lng|coord|(?<![a-z])location|geometry|(?<![a-z])geom(?![a-z])|"
    r"georeferenc|(?<![a-z])(?:bbl|bin|block|lot|tract)(?![a-z])|ct20\d\d|bctcb|(?<![a-z])nta(?:name|code|20\d\d)?(?![a-z])|"
    r"hadevelop|housing.?psa|parks?.?nm|station.?name|bridge|landmark|intersection|"
    # record keys (rule A)
    r"unique.?key|arrest.?key|cmplnt.?num|sr.?number|intake.?(?:num|no\b|id)|acc.?intake|case.?(?:num|id)(?!.?count)|"
    r"objectid|(?<![a-z])uid(?![a-z])|record.?id|incident.?id|complaint.?id|summons|docket|"
    # contact details (rule A)
    r"contact(?![ _]?(?:s[ _]made|count|rate))|phone|mobile|(?<![a-z])cell(?![a-z])|"
    r"hotline(?![ _]?(?:calls|volume|count))|e.?mail|fax|web.?site|(?<![a-z])url(?![a-z])|"
    # time (rule C)
    r"date.?and.?time|datetime|timestamp(?!.?year)|(?<![a-z])tm$|_tm(?![a-z])|(?<![a-z])time$|arrest.?time|"
    r"(?<![a-z])hour|(?<![a-z])dob(?![a-z])|birth|"
    # free text that can hold any of the above
    r"resolution.?desc|additional.?(?:det|desc)|otherinfo|printout|documentlinks|narrative|comment|"
    # person / site name columns (vendorname, agencyname, agency_name, indicator_name are kept)
    r"^(?:fac)?name$|(?<![a-z])[fl]name(?![a-z])|first.?nm|name.?(?:first|last|of)|"
    r"(?:^|[ _])(?:first|last|full|person|perp|perpetrator|suspect|victim|owner|contact|facility|site|shelter|park|"
    r"respondent|complainant|caller|rehabilitator|pet|animal|client|resident|tenant|patient)[ _]?name$",
    re.IGNORECASE,
)
# Rule G: demographic columns may not appear together with sub-borough geography.
DEMOGRAPHIC = re.compile(r"(?<![a-z])(?:age(?:.?(?:group|range|bin))?|sex(?:code)?|gender|race|ethnic\w*|hispanic|"
                         r"latino|dob|birth\w*|disabilit\w*|language)(?![a-z])|(?:perp|vic|susp)_?(?:sex|race|age)",
                         re.IGNORECASE)
SUB_BOROUGH = re.compile(r"(?<![a-z])(?:zip\w*|postcode|postal\w*|precinct|pct|addr_pct\w*|community\w*|district|"
                         r"cd|boro_cd|tract|ct20\d\d|bctcb\w*|nta\w*|council\w*|schooldist|puma|neighbo\w*|sector|"
                         r"block|housing_psa)(?![a-z])", re.IGNORECASE)
# Rule C: a date followed by a time of day, anywhere in a text value.
DATETIME_VALUE = r"\d{1,4}[-/]\d{1,2}[-/]\d{1,4}[ T]\d{1,2}:\d{2}"
# Rule C: outside free text, no time of day and no exact date except in the contract date columns (rule D).
TIME_VALUE = r"(?<![\d.])\d{1,2}:\d{2}(?::\d{2})?(?![\d])|\d{8}T\d{4}"
DATE_VALUE = r"\b(?:\d{4}-\d{1,2}-\d{1,2}|\d{1,2}/\d{1,2}/\d{2,4})\b"
DATE_COLUMNS_ALLOWED = {"startdate", "enddate"}
FREE_TEXT_COLUMNS = {"shorttitle", "specialcasereasondescription"}
# Rule A: contact details in any value (free-text titles are redacted in process_contracts instead).
EMAIL_VALUE = r"[\w.+-]+@[\w-]+\.[\w.]+"
PHONE_VALUE = r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"
ID_COLUMNS = {"requestid", "pin"}

LOG = []


def log(msg):
    print(msg)
    LOG.append(msg)


def year_of(series):
    return pd.to_datetime(series, errors="coerce", format="mixed").dt.year.astype("Int64")


def suppress(df, count_col="count", margins=()):
    """Rule F: blank counts below K_MIN (primary suppression), then secondary suppression so that no
    hidden cell can be recovered by subtraction from a published total (owner decision on B2-08).
    `suppressed_reason` is "under 5" (true count 1-4) or "secondary" (true count 5 or more)."""
    df = df.copy()
    if PRIVATE is not None:  # private layer: counts stay visible; same columns as the public table
        df["suppressed"] = False
        df["suppressed_reason"] = ""
        return df
    small = df[count_col] < K_MIN
    df["suppressed"] = small
    df["suppressed_reason"] = small.map({True: "under 5", False: ""})
    df[count_col] = df[count_col].astype("Int64").mask(small)
    return secondary_suppress(df, margins, count_col)


def _group_key(df, keys):
    """One text key per row for a margin. A missing value is its own group: in pandas 3, astype(str)
    keeps NaN, which made the join fail and let groupby drop those rows from the margin."""
    k = df[keys].astype(object)
    return k.where(k.notna(), "<missing>").astype(str).agg("|".join, axis=1)


def secondary_suppress(df, margins, count_col="count"):
    """Complementary suppression. For every margin (a list of grouping columns whose total may be known
    from other published figures), a group may not contain exactly one hidden cell: if it does, the
    smallest visible cell in that group is hidden too. Repeats until nothing changes."""
    if df.empty or not margins:
        return df
    df = df.copy()
    for _ in range(100):
        changed = False
        for keys in margins:
            g = _group_key(df, keys)
            n_hidden = df["suppressed"].groupby(g).transform("sum")
            n_visible = (~df["suppressed"]).groupby(g).transform("sum")
            need = (n_hidden == 1) & (n_visible >= 1) & ~df["suppressed"]
            if not need.any():
                continue
            pick = df[need].assign(_g=g[need]).sort_values(count_col).drop_duplicates("_g").index
            df.loc[pick, "suppressed"] = True
            df.loc[pick, "suppressed_reason"] = "secondary"
            df.loc[pick, count_col] = pd.NA
            changed = True
        if not changed:
            return df
    raise SystemExit("[BLOCKED] secondary suppression did not settle; check the margins")


# Rule B (owner decision on B2-09): ZIP codes that USPS assigns to a single building, a PO-box-only
# facility or an institution are folded into "Other", together with ZIPs outside New York City.
# This is a maintained list (Manhattan business and PO-box ranges, airports, institutions); the owner
# confirms it against the official USPS / Census ZCTA lists (audit OD-03).
SINGLE_BUILDING_ZIPS = {10020, 10045, 10048, 10055, 10060, 11371, 11430, 11351, 11359, 11424, 11425, 11451}


def fold_zip(z):
    """ZIP code as text, or "Other" for single-building, institutional, missing or non-NYC codes."""
    if pd.isna(z):
        return "Other"
    z = int(z)
    nyc = 10001 <= z <= 10499 or 11001 <= z <= 11697
    single = z in SINGLE_BUILDING_ZIPS or 10041 <= z <= 10060 or 10100 <= z <= 10299
    return "Other" if single or not nyc else f"{z:05d}"


PENDING = []  # outputs are validated first and written only when every output has passed (all or nothing)


def write_public(df, name, source, rows_in):
    bad = [c for c in df.columns if FORBIDDEN.search(str(c))]
    if bad:
        raise SystemExit(f"[BLOCKED] {name} contains forbidden columns: {bad}")
    demo = [c for c in df.columns if DEMOGRAPHIC.search(str(c))]
    geo = [c for c in df.columns if SUB_BOROUGH.search(str(c))]
    if demo and geo:
        raise SystemExit(f"[BLOCKED] {name} has demographics {demo} below borough level {geo} (rule G)")
    for c in df.columns:  # every column: pandas 3 stores text as "str", not object
        text = df[c].astype(str)
        if text.str.contains(DATETIME_VALUE, regex=True).any():
            raise SystemExit(f"[BLOCKED] {name} column {c!r} contains an exact date-time (rule C)")
        if c not in FREE_TEXT_COLUMNS and text.str.contains(TIME_VALUE, regex=True).any():
            raise SystemExit(f"[BLOCKED] {name} column {c!r} contains a time of day (rule C)")
        if c not in FREE_TEXT_COLUMNS | DATE_COLUMNS_ALLOWED and text.str.contains(DATE_VALUE, regex=True).any():
            raise SystemExit(f"[BLOCKED] {name} column {c!r} contains an exact date; only years are allowed (rule C)")
        if c not in ID_COLUMNS and (text.str.contains(EMAIL_VALUE, regex=True).any()
                                    or text.str.contains(PHONE_VALUE, regex=True).any()):
            raise SystemExit(f"[BLOCKED] {name} column {c!r} contains an email address or phone number (rule A)")
    if PRIVATE is not None:
        # The private layer holds aggregates only, never row-level data: a table with as many rows as
        # its raw input is refused.
        if rows_in > 100 and len(df) >= rows_in:
            raise SystemExit(f"[BLOCKED] {name} has as many rows as its raw input; the private layer is aggregates only")
        PENDING.append((PRIVATE / "tables" / name.replace(".csv", PRIVATE_SUFFIX), df))
    else:
        if "count" in df.columns and (pd.to_numeric(df["count"], errors="coerce") < K_MIN).any():
            raise SystemExit(f"[BLOCKED] {name} has a visible count below K_MIN (rule F)")
        PENDING.append((OUT / name, df))
    n_sup = int(df["suppressed"].sum()) if "suppressed" in df.columns else 0
    # Input totals are rounded to the nearest 100 so the log cannot be used to recover hidden cells (B2-08).
    log(f"- `{name}` <- `{source}`: about {int(round(rows_in, -2)):,} raw rows (rounded) -> {len(df):,} public rows"
        f"{f' ({n_sup:,} small cells suppressed)' if n_sup else ''}")


def read_raw(name):
    path = RAW / name
    if not path.exists():
        log(f"- SKIPPED `{name}` (not found in raw/)")
        return None
    try:
        df = pd.read_csv(path, low_memory=False)
    except pd.errors.EmptyDataError:
        df = pd.DataFrame()
    if df.empty:
        log(f"- SKIPPED `{name}` (empty file)")
        return None
    return df


# ---------------------------------------------------------------- 311 Animal-Abuse (NYPD)
def process_311_animal_abuse():
    src = "311.NYC.Service.Requests2020_to_20260316.csv"
    df = read_raw(src)
    if df is None:
        return
    df.columns = [c.lower() for c in df.columns]
    t = pd.DataFrame({
        "year": year_of(df["created date"]),
        "borough": df["borough"].str.title(),
        "zip": pd.to_numeric(df["incident zip"], errors="coerce").map(fold_zip),
        "problem_detail": df["problem detail (formerly descriptor)"],
    })
    agg = t.groupby(["year", "borough", "zip", "problem_detail"], dropna=False).size().reset_index(name="count")
    margins = [["year", "borough", "zip"], ["year", "borough", "problem_detail"], ["year", "borough"]]
    write_public(suppress(agg, margins=margins), "animal_abuse_311_by_zip_year.csv", src, len(df))

    t["precinct"] = pd.to_numeric(df["police precinct"].astype(str).str.extract(r"(\d+)")[0], errors="coerce").astype("Int64")
    agg = t.groupby(["year", "borough", "precinct"], dropna=False).size().reset_index(name="count")
    write_public(suppress(agg, margins=[["year", "borough"]]), "animal_abuse_311_by_precinct_year.csv", src, len(df))


# ---------------------------------------------------------------- 311 animal-related (all agencies)
def process_311_animal_related():
    src = "nyc_311_animals_raw.csv"
    df = read_raw(src)
    if df is None:
        return
    df.columns = [c.lower() for c in df.columns]
    ctype = df["problem (formerly complaint type)"].astype(str)
    detail = df["problem detail (formerly descriptor)"].astype(str)
    # Whole words only: plain substrings matched "Certificate", "Location", "Carpet", "Competition".
    keep = (ctype.str.contains(r"\b(?:animals?|pets?)\b", case=False, regex=True)
            | detail.str.contains(r"\b(?:animals?|dogs?|cats?|pets?)\b", case=False, regex=True))
    df = df[keep]
    t = pd.DataFrame({
        "year": year_of(df["created date"]),
        "borough": df["borough"].str.title(),
        "community_board": df["community board"],
        "agency": df["agency"],
        "complaint_type": df["problem (formerly complaint type)"],
    })
    agg = t.groupby(["year", "borough", "community_board", "agency", "complaint_type"], dropna=False).size().reset_index(name="count")
    margins = [["year", "borough", "community_board"], ["year", "borough", "agency", "complaint_type"], ["year", "borough"]]
    write_public(suppress(agg, margins=margins), "animal_related_311_by_community_board_year.csv", src, int(keep.size))


# ---------------------------------------------------------------- NYPD arrests
ANIMAL_PD = {344, 815, 816, 817, 818, 844, 846, 940, 946}
# "LEAVING THE SCENE / PROPERTY DAMAGE / INJURED ANIMAL" is a traffic offense, not animal cruelty.
NOT_CRUELTY = re.compile(r"LEAVING THE SCENE", re.IGNORECASE)


def is_animal_crime(pd_cd, pd_desc):
    code = pd.to_numeric(pd_cd, errors="coerce")
    desc = pd_desc.astype(str)
    return (code.isin(ANIMAL_PD) | desc.str.contains("ANIMAL", case=False)) & ~desc.str.contains(NOT_CRUELTY)


OTHER_OFFENSE = "OTHER / NOT SPECIFIED"
BORO = {"B": "Bronx", "K": "Brooklyn", "M": "Manhattan", "Q": "Queens", "S": "Staten Island"}


def process_nypd_arrests():
    src = "NYPD_Arrest_Data__Year_to_Date_.csv"
    df = read_raw(src)
    if df is None:
        return
    t = pd.DataFrame({
        "year": year_of(df["ARREST_DATE"]),
        "borough": df["ARREST_BORO"].map(BORO),
        "precinct": pd.to_numeric(df["ARREST_PRECINCT"], errors="coerce").astype("Int64"),
        "offense": df["OFNS_DESC"],
        "law_category": df["LAW_CAT_CD"],
        "animal_crime": is_animal_crime(df["PD_CD"], df["PD_DESC"]),
    })
    # Owner decision on R2-B2-14: no animal-crime signal below borough level. Animal-crime arrests are
    # folded into a generic offense label in the precinct table; the borough table below keeps them.
    p = t.drop(columns="animal_crime")
    p.loc[t["animal_crime"] | p["offense"].isna(), "offense"] = OTHER_OFFENSE
    agg = p.groupby(["year", "borough", "precinct", "offense", "law_category"], dropna=False).size().reset_index(name="count")
    margins = [["year", "borough", "precinct"], ["year", "borough", "offense", "law_category"], ["year", "borough"]]
    write_public(suppress(agg, margins=margins), "nypd_arrests_by_precinct_offense_year.csv", src, len(df))

    # Animal-crime arrests at borough level: precinct x offense cells are almost all under K_MIN,
    # so a precinct-level view would suppress every one of them.
    a = t[t["animal_crime"]].assign(offense_detail=df.loc[t["animal_crime"], "PD_DESC"].values)
    agg = a.groupby(["year", "borough", "offense_detail"], dropna=False).size().reset_index(name="count")
    write_public(suppress(agg, margins=[["year", "borough"], ["year", "offense_detail"]]),
                 "nypd_animal_crime_arrests_by_borough_year.csv", src, int(t["animal_crime"].sum()))

    # Demographics only at borough level (never precinct) to avoid re-identification.
    d = pd.DataFrame({
        "year": t["year"], "borough": t["borough"], "offense": t["offense"],
        "age_group": df["AGE_GROUP"], "sex": df["PERP_SEX"], "race": df["PERP_RACE"],
    })
    agg = d.groupby(list(d.columns), dropna=False).size().reset_index(name="count")
    margins = [["year", "borough", "offense"], ["year", "borough", "age_group", "sex", "race"], ["year", "borough"]]
    write_public(suppress(agg, margins=margins), "nypd_arrests_demographics_by_borough_year.csv", src, len(df))


# ---------------------------------------------------------------- City facilities
DV_SHELTER = re.compile(r"domestic|shelter|victim|batter|safe ?(?:house|haven)|tier ii|transitional|"
                        r"residen|family justice|homeless|runaway|crisis|drop.?in", re.IGNORECASE)


def process_facilities():
    src = "facilities_raw.csv"
    df = read_raw(src)
    if df is None:
        return
    cols = df[["facname", "facsubgrp", "factype"]].fillna("").astype(str)
    text = cols["facname"] + " " + cols["facsubgrp"] + " " + cols["factype"]
    sensitive = text.str.contains(DV_SHELTER)
    base = pd.DataFrame({
        "borough": df["boro"].str.title(),
        "community_district": pd.to_numeric(df["cd"], errors="coerce").astype("Int64"),
        "facility_group": df["facgroup"],
        "facility_subgroup": df["facsubgrp"],
        "facility_type": df["factype"],
        "capacity": pd.to_numeric(df["capacity"], errors="coerce"),
        "dv_or_shelter_related": sensitive,
    })
    # Rule E: DV/shelter-related facilities -> borough level only.
    base.loc[sensitive, "community_district"] = pd.NA
    agg = (base.groupby(["borough", "community_district", "facility_group", "facility_subgroup",
                         "facility_type", "dv_or_shelter_related"], dropna=False)
               .agg(count=("facility_type", "size"),
                    # min_count=1: a group with no reported capacity stays blank instead of 0.
                    total_capacity=("capacity", lambda s: s.sum(min_count=1)))
               .reset_index())
    out = suppress(agg, margins=[["borough", "community_district"], ["borough", "facility_type"], ["borough"]])
    out.loc[out["suppressed"], "total_capacity"] = pd.NA
    write_public(out, "facilities_by_district_type.csv", src, len(df))


# ---------------------------------------------------------------- City contracts
KEEP_CONTRACT_COLS = ["startdate", "enddate", "agencyname", "categorydescription", "shorttitle",
                      "contractamount", "vendorname"]
DV_KEYWORDS = re.compile(r"domestic violence|gender.based|intimate partner|survivor|\bDV\b|\bD\.V\.|"
                         r"shelter|safe haven|\banimals?\b|\bpets?\b", re.IGNORECASE)
# Titles that can name or locate a specific residence -> title and lookup IDs withheld (rule E).
SITE_SPECIFIC = re.compile(r"shelt|safe (?:haven|house|dwelling)|domestic|\bDV\b|gender.based|intimate partner|"
                           r"survivor|tier[\s-]*(?:ii|2|11)\b|\bD\.?V\.?(?![a-z])|respite|safe home|crisis|runaway|emergency housing|\bDHS (?:services|program)\b|\bbeds?\b|residence|\bresid?\.|transitional|family (?:center|house|res(?:idence|\.)?\b)|"
                           r"hotel|motel|\binns?\b|drop.?in|scatter.?site|cluster|sanctuary|\bFWC\b|adult famil|"
                           r"famil(?:y|ies) with children|\bSRO\b|single room|supportive|supported (?:housing|sro)|"
                           r"congregate|rapid re-?housing|(?:senior|affordable|permanent|non-emergency) housing|"
                           r"tenant serv|ten\. serv|senior afford|formerly homeless|\bannex\b|family living cent|\bFLC\b|armory|master leas|\bmen\W?s (?:center|shelter)|\bHDFC\b|housing development fund|\bHSG\b|\bHRO\b|high service needs|\bPLWH?As?\b|\bHOPWA\b|\b\d+\s*-?\s*units?\b|\b\d+U\b",
                           re.IGNORECASE)
# Social-service agencies run residences under many names ("Renewal - X House", "at SA Y"), so for them a
# title that names a place, a ZIP code, or an address is withheld too (rule E).
SOCIAL_AGENCY = re.compile(r"homeless|social s(?:er)?v(?:ice)?s|human resources|mental hygiene|youth (?:and|&) community|"
                           r"children.?s services|aging|criminal justice|probation|gender.based|domestic",
                           re.IGNORECASE)
NAMED_PLACE = re.compile(r"\b(?:houses?|hall|place|gardens?|manor|terrace|village|towers?|apartments?|apt|"
                         r"res|SA|AF|heights|haven|facility)\b|\bNY,?\s*1[01]\d{3}\b|\[address removed\]|"
                         r"\b[A-Z][a-z]+\s+[KXQMRN]\s+20\d\d\b",  # DHS site code, e.g. "<site> K 2025"
                         re.IGNORECASE)
# House-number lists use one unambiguous separator per item (no nested optional whitespace), so the
# pattern runs in linear time even on long number lists (audit R2-B2-05).
ADDRESS = re.compile(r"(?<![\w-])\d{1,5}[A-Z]?(?:-\d{1,5})?(?:\s+\d/\d)?"
                     r"(?:(?:\s*,\s*|\s+)(?:(?:&|and)\s+)?\d{1,5}[A-Z]?(?:-\d{1,5})?)*"
                     r"(?:\s*\+\s*[A-Za-z]+)*\s+"
                     r"(?:(?:[NSEW]\.?\s+|east\s+|west\s+|north\s+|south\s+)?"
                     r"[\w.']+(?:\s+[\w.']+){0,3}\s+(?:street|st\.?|avenue|ave\.?|av\.?|road|rd\.?|place|pl\.?|"
                     r"boulevard|blvd\.?|parkway|pkwy|drive|dr\.?|lane|court|ct\.?|terrace|way|plaza|square|park|boardwalk|"
                     r"highway|hwy|expressway|turnpike|tpke|crescent|loop|walk|row|slip|alley|circle|ter|ln|plz|sq)\b|"
                     r"(?:broadway|b'?way|bowery|grand concourse|avenue of the americas|av(?:e(?:nue)?)?\.? [a-z]\b))",
                     re.IGNORECASE)


SITE_VENDOR = re.compile(r"^\s*\d{1,5}[A-Z]?[- ]|\b(?:house|residence|hall|inn|hotel|motel|HDFC|housing development|"
                         r"apartments?|gardens|towers?|manor|court|shelter|haven|annex|armory|sanctuary|realty|associates|holdings|"
                         r"properties|owners?|landlord)\b",
                         re.IGNORECASE)


def classify_withheld(title):
    t = title.lower()
    if re.search(r"domestic|\bd\.?v\.?(?![a-z])|gender.based|intimate partner|survivor", t):
        return "Domestic violence services (site-specific title withheld)"
    return "Shelter / residential services (site-specific title withheld)"


def process_contracts():
    src = "city_contracts_raw.csv"
    df = read_raw(src)
    if df is None:
        return
    out = df[KEEP_CONTRACT_COLS].copy()
    # The source uses control characters (mostly \x1a) where apostrophes were; normalize before matching.
    for col in ("shorttitle", "vendorname", "agencyname"):
        out[col] = out[col].astype("string").str.replace(r"[\x00-\x08\x0b-\x1f]", "'", regex=True)
    for col in ("startdate", "enddate"):  # date only (rule D); a time of day would break rule C
        out[col] = pd.to_datetime(out[col], errors="coerce", format="mixed").dt.strftime("%Y-%m-%d")
    title = out["shorttitle"].fillna("").astype(str)
    out["dv_shelter_or_animal_related"] = title.str.contains(DV_KEYWORDS)
    agency = out["agencyname"].fillna("").astype(str)
    social = agency.str.contains(SOCIAL_AGENCY)
    # DHS client-service contracts are mostly shelter operations and DHS construction is work on
    # shelter buildings; many of their titles name a site without any keyword, so all are withheld.
    dhs_site = agency.str.contains("homeless", case=False) & out["categorydescription"].fillna("").str.contains(
        r"Human Services|Construction", regex=True)
    withheld = (title.str.contains(SITE_SPECIFIC) | dhs_site
                | (social & (title.str.contains(NAMED_PLACE) | title.str.contains(ADDRESS))))
    # DV providers' residential programs are often titled only by a program name ("Renewal: <name>"),
    # which no keyword can catch. Any vendor with a withheld DV contract is treated as a DV provider,
    # and all of its titles, at any agency and in any category, are withheld too (audit R2-B2-04).
    vendor_key = out["vendorname"].fillna("").astype(str).str.lower().str.replace(
        r"[^a-z0-9 ]|\b(?:inc|corp|corporation|ltd|llc)\b", "", regex=True).str.split().str.join(" ")
    dv_title = title.str.contains(r"domestic|\bD\.?V\.?(?![a-z])|gender.based|intimate partner|survivor", case=False, regex=True)
    dv_vendors = set(vendor_key[withheld & dv_title]) - {""}
    client_service = out["categorydescription"].fillna("").str.contains("Human Services", regex=False)
    # Shelter contracts let through other agencies are titled "DHS <site>" or "homeless services at <site>".
    withheld |= social & client_service & title.str.contains(r"\bDHS\b|homeless services at", case=False, regex=True)
    by_dv_vendor = vendor_key.isin(dv_vendors) & ~withheld
    withheld |= by_dv_vendor
    sensitive = withheld | out["dv_shelter_or_animal_related"]
    # Owner decision on XR-12 / R2-B2-01: contracts are published as totals only (agency, vendor,
    # category, year). No titles and no notice IDs are published. Titles are used above only to find
    # sensitive rows, whose vendor is masked when the vendor name itself names a site (rule E over D).
    vendor = out["vendorname"].fillna("").astype(str)
    site_vendor = (sensitive | social) & (vendor.str.contains(SITE_VENDOR) | vendor.str.contains(ADDRESS))
    vendor = vendor.mask(site_vendor, "[vendor withheld: names a site]").replace("", "[vendor not listed]")
    # A vendor name that holds a date, a time of day, an email address or a phone number is masked, so the
    # guardrail (rules A and C) is met by removing the detail, not by loosening the check.
    detail = (vendor.str.contains(DATETIME_VALUE, regex=True) | vendor.str.contains(TIME_VALUE, regex=True)
              | vendor.str.contains(DATE_VALUE, regex=True) | vendor.str.contains(EMAIL_VALUE, regex=True)
              | vendor.str.contains(PHONE_VALUE, regex=True))
    vendor = vendor.mask(detail, "[vendor withheld: contains a date, time or contact detail]")
    totals = (pd.DataFrame({
                  "year": year_of(out["startdate"]),
                  "agency": out["agencyname"].fillna("[agency not listed]"),
                  "vendor": vendor,
                  "category": out["categorydescription"].fillna("[category not listed]"),
                  "amount": pd.to_numeric(out["contractamount"], errors="coerce"),
              })
              .groupby(["year", "agency", "vendor", "category"], dropna=False)
              .agg(awards=("amount", "size"), total_amount_usd=("amount", lambda a: a.sum(min_count=1)))
              .reset_index()
              .sort_values(["year", "agency", "vendor", "category"], kind="mergesort")
              .reset_index(drop=True))
    totals["total_amount_usd"] = totals["total_amount_usd"].round(0).astype("Int64")
    log(f"  - contracts: published as totals only; {int(sensitive.sum()):,} DV/shelter/animal-related awards "
        f"included in totals; {int(site_vendor.sum()):,} vendor names masked because they name a site; "
        f"{int(detail.sum()):,} masked because they contain a date, time or contact detail")
    write_public(totals, "city_contract_totals_by_agency_vendor_year.csv", src, len(df))


# ---------------------------------------------------------------- Approved files in processed/
# Owner decision on R2-B6-02: the approved files also follow rule F. They are not built from raw/, so
# they are read from processed/, small counts (1-4) in COUNT columns are hidden (never percentages,
# averages or dollar amounts), and secondary suppression is applied inside each row or group.
# Running this again is safe: cells hidden earlier are remembered in the suppressed_cells column.
APPROVED = ROOT / "processed"
BOROUGH_COLS = ["bronx", "brooklyn", "manhattan", "queens ", "staten island "]
NOT_A_COUNT = re.compile(r"percent|_per(?:_|$)|avg|rate", re.IGNORECASE)
# Equity table, rule F: a row is treated as a count unless it is clearly a rate, percent, amount or time.
# Units are compared without case, so "Individual" and "individual" match. A blank or unknown unit is
# treated as a count, unless the indicator's name says rate, index, percent, median, average, ratio or
# score, or the same indicator and unit has a value with a fraction (a count is a whole number).
# When in doubt, the cell is hidden.
EQUITY_COUNT_UNITS = {"individual", "individuals", "household", "households", "number of households",
                      "family", "families", "complaint", "complaints", "contract", "contracts",
                      "business", "businesses", "training", "trainings", "crash", "crashes"}
EQUITY_NOT_COUNT_UNIT = re.compile(r"^(?:pct|percent|%|dollars?|\$|minutes?|hours?|days?|years?|pm2\.5)$|^per\b",
                                   re.IGNORECASE)
EQUITY_NOT_COUNT_NAME = re.compile(r"\b(?:rate|index|percent(?:age)?|median|average|avg|ratio|score)\b",
                                   re.IGNORECASE)


def equity_count_rows(df):
    """Rows of the equity table whose value is a count (rule F applies to these)."""
    unit = df["unit"].fillna("").astype(str).str.strip()
    known_count = unit.str.lower().isin(EQUITY_COUNT_UNITS)
    not_count_unit = unit.str.contains(EQUITY_NOT_COUNT_UNIT)
    name_says_rate = df["indicator_name"].fillna("").astype(str).str.contains(EQUITY_NOT_COUNT_NAME)
    v = pd.to_numeric(df["value"], errors="coerce")
    # judged per indicator and unit, so a count stored next to percent rows of the same indicator stays a count
    fractional = (v.notna() & v.ne(v.round())).groupby([df["indicator_id"], unit], dropna=False).transform("any")
    return known_count | (~not_count_unit & ~name_says_rate & ~fractional)


def _hide_small_in_groups(df, groups, marker="suppressed_cells"):
    """Wide tables: hide 1-4 in the listed column groups, then keep at least two hidden cells per group."""
    df = df.copy()
    prev = df[marker].fillna("") if marker in df.columns else pd.Series("", index=df.index)
    hidden = {i: set(filter(None, str(prev[i]).split("; "))) for i in df.index}
    cols = sorted({c for g in groups for c in g})
    for c in cols:
        v = pd.to_numeric(df[c], errors="coerce")
        for i in df.index[(v >= 1) & (v < K_MIN)]:
            hidden[i].add(c)
    for i in df.index:
        for _ in range(len(cols)):
            changed = False
            for g in groups:
                present = [c for c in g if c in hidden[i] or pd.notna(pd.to_numeric(df.at[i, c], errors="coerce"))]
                shown = [c for c in present if c not in hidden[i]]
                if sum(c in hidden[i] for c in present) == 1 and shown:
                    hidden[i].add(min(shown, key=lambda c: pd.to_numeric(df.at[i, c], errors="coerce")))
                    changed = True
            if not changed:
                break
    for i in df.index:
        for c in hidden[i]:
            df.at[i, c] = pd.NA
    df[marker] = [("; ".join(sorted(hidden[i]))) for i in df.index]
    return df


def process_approved():
    if PRIVATE is not None:
        log("- SKIPPED approved files in processed/: they are already suppressed in place, so private mode "
            "cannot recover their small counts")
        return
    name = "endgbv_fact_sheet_clean_base.csv"
    path = APPROVED / name
    if path.exists():
        df = pd.read_csv(path)
        counts = ~df["category"].astype(str).str.contains(NOT_A_COUNT)
        part = _hide_small_in_groups(df[counts], [BOROUGH_COLS + ["citywide"]])
        df = pd.concat([part, df[~counts].assign(suppressed_cells="")]).sort_index()
        write_approved(df, path, BOROUGH_COLS + ["citywide"], rows=counts)

    name = "pets_in_shelter_clean_base.csv"
    path = APPROVED / name
    if path.exists():
        df = pd.read_csv(path)
        avg = "chose to forego shelter for how many days (avg)"
        skip = {"date - year", "date - quarter", avg, "suppressed_cells"}
        count_cols = [c for c in df.columns if c not in skip]
        groups = [[c for c in count_cols if c.startswith("client borough of entry")],
                  [c for c in count_cols if c.startswith("number of") or c == "did not report pet type"],
                  [c for c in count_cols if c.startswith("pet(s) ")],
                  [c for c in count_cols if not (c.startswith(("client borough of entry", "number of", "pet(s) "))
                                                 or c == "did not report pet type")]]
        df = _hide_small_in_groups(df, [g for g in groups if g])
        # An average over fewer than 5 people describes individuals: hide it with its base count.
        base_hidden = df["suppressed_cells"].str.contains("clients choosing to forego shelter", regex=False)
        df.loc[base_hidden, avg] = pd.NA
        df.loc[base_hidden, "suppressed_cells"] = df.loc[base_hidden, "suppressed_cells"].map(
            lambda m: "; ".join(sorted(set(filter(None, m.split("; "))) | {avg})))
        write_approved(df, path, count_cols)

    name = "equity_nyc_clean_base.csv"
    path = APPROVED / name
    if path.exists():
        df = pd.read_csv(path, low_memory=False)
        is_count = equity_count_rows(df)
        v = pd.to_numeric(df["value"], errors="coerce")
        already = df["suppressed"].astype(str).str.lower().eq("true") if "suppressed" in df.columns else pd.Series(False, index=df.index)
        small = is_count & (v >= 1) & (v < K_MIN)
        df["suppressed"] = already | small
        # read as text even when every reason is blank (pandas would read an empty column as numbers)
        df["suppressed_reason"] = df["suppressed_reason"].fillna("").astype(str) if "suppressed_reason" in df.columns else ""
        df.loc[small & ~already, "suppressed_reason"] = "under 5"
        df["value"] = v.mask(df["suppressed"])
        counts = df[is_count]
        counts = secondary_suppress(counts, [["indicator_id", "period", "dimension_category"]], count_col="value")
        df.loc[counts.index, ["suppressed", "suppressed_reason", "value"]] = counts[["suppressed", "suppressed_reason", "value"]]
        write_approved(df, path, ["value"], rows=is_count)


def write_approved(df, path, count_cols, rows=None):
    rows = pd.Series(True, index=df.index) if rows is None else rows
    for c in count_cols:  # keep whole numbers as whole numbers after cells are blanked ("73", not "73.0")
        v = pd.to_numeric(df[c], errors="coerce")
        if v.dropna().eq(v.dropna().round()).all():
            df[c] = v.astype("Int64")
    for c in count_cols:
        v = pd.to_numeric(df.loc[rows, c], errors="coerce")
        if ((v >= 1) & (v < K_MIN)).any():
            raise SystemExit(f"[BLOCKED] {path.name} column {c!r} still shows a count of 1 to 4 (rule F)")
    PENDING.append((path, df))
    log(f"- `processed/{path.name}` (approved file): small counts hidden in count columns "
        f"({int(df['suppressed'].sum()) if 'suppressed' in df.columns else int((df['suppressed_cells'] != '').sum())} "
        f"{'cells' if 'suppressed' in df.columns else 'rows with hidden cells'})")


def private_folder(path):
    """Resolve the private-layer folder and refuse one inside this repository."""
    folder = Path(path).expanduser().resolve()
    if folder == ROOT or ROOT in folder.parents:
        raise SystemExit("[BLOCKED] --private-out must be a folder outside this repository "
                         "(for example ../nyc-dv-private-analysis)")
    return folder


def write_private_marker(folder):
    (folder / "PRIVATE_LAYER.md").write_text(
        "# Private detailed layer\n\nGenerated by scripts/process_data.py --private-out. Small counts are "
        "visible. Never publish these files and never copy them into the public repository. "
        "See docs/ACCESS_PROTOCOL.md in the public repository.\n", encoding="utf-8")


def main(argv=None):
    global PRIVATE
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--private-out", metavar="FOLDER",
                    help="write unsuppressed aggregate tables to FOLDER/tables/ (outside this repository)")
    args = ap.parse_args(argv)
    if args.private_out:
        PRIVATE = private_folder(args.private_out)
    mode = "PRIVATE (rule F off)" if PRIVATE is not None else f"small-cell threshold K_MIN = {K_MIN}"
    log(f"# Sanitization log\n\nRun: {pd.Timestamp.now():%Y-%m-%d %H:%M}  |  {mode}\n")
    process_311_animal_abuse()
    process_311_animal_related()
    process_nypd_arrests()
    process_facilities()
    process_contracts()
    process_approved()
    # Every output passed its checks (a failure above stops the run before anything is written),
    # so the files and the log are written together and always agree.
    dest = PRIVATE / "tables" if PRIVATE is not None else OUT
    dest.mkdir(parents=True, exist_ok=True)
    for path, df in PENDING:
        tmp = path.with_name(path.name + ".tmp")
        df.to_csv(tmp, index=False)
        tmp.replace(path)
    if PRIVATE is not None:
        write_private_marker(PRIVATE)
        (dest / "PRIVATE_LOG.md").write_text("\n".join(LOG) + "\n", encoding="utf-8")
        print(f"\nDone. Private files are in {dest}. Do not copy them into this repository.")
        return
    (OUT / "SANITIZATION_LOG.md").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\nDone. Public files are in {OUT}")


if __name__ == "__main__":
    main()
