# Sanitization Rules

How this project turns public raw data into publishable data. The rules are enforced in code by
[`scripts/process_data.py`](../scripts/process_data.py); every run writes an audit trail to
`processed/public/SANITIZATION_LOG.md`.

**Principle:** survivor safety comes before analytical convenience. When a rule and an analysis goal
conflict, the rule wins and the limitation is documented.

---

## 1. Threat model
All inputs are already public. The main risk is **aggregation**: combining public records that look harmless in a way that
could help someone find a survivor, a household, or a confidential shelter. The risk types and how each is handled
are in [`AGGREGATION_RISK.md`](AGGREGATION_RISK.md); which standards apply is in
[`STANDARDS_AND_ETHICS.md`](STANDARDS_AND_ETHICS.md). Every rule below exists to weaken those links before data is published. None of them guarantees anonymity (§6).

## 2. Data layers
| Layer | Location | Public? | Contents |
|---|---|---|---|
| Raw | `raw/` | **Never** | Original downloads, unchanged. Excluded by `.gitignore`. |
| Processed (approved) | `processed/` | Allowlist only | Datasets reviewed one by one and named in `.gitignore`. They are **not** produced by `process_data.py`, so the automated checks do not cover them (see `docs/audit/AUDIT_REPORT.md`, batch 6). |
| Public outputs | `processed/public/` | Allowlist only | Tables written only by `process_data.py` after all rules and checks pass, and named in `.gitignore`. |

`.gitignore` is an **allowlist**: anything in `processed/` or `processed/public/` is private unless it is named there.

## 3. The rules
| Rule | What it protects | How it is applied |
|---|---|---|
| **A. Direct identifiers** | People and records | Remove record keys that allow lookup of the original record (311 Unique Key, NYPD Arrest Key), names, phone numbers, emails, fax numbers, and contact fields. |
| **B. Location** | Homes and addresses | Remove street addresses, cross streets, intersections, landmarks, coordinates, and building/lot IDs (BIN/BBL). Publish geography only at ZIP code, community district, police precinct, or borough level. ZIP codes that belong to a single building, a PO-box facility or an institution, and codes outside New York City, are folded into "Other" (owner decision 2026-09-30, B2-09; the list is in `process_data.py` and still to be confirmed against official USPS / Census lists). |
| **C. Time** | Patterns of daily life | Reduce exact timestamps to **year**. |
| **D. Funding** | Public accountability | **Keep** contract amounts, agencies, vendors and categories, published as **totals by agency, vendor, category and year** (owner decision 2026-09-30, XR-12). How public money is spent stays visible; titles, notice IDs and exact dates are not published. |
| **E. Shelters** | Confidential shelter locations | DV- and shelter-related facilities (including safe havens, Tier II, transitional and other residences) are reported at **borough level only**. Contract titles are never published. They are read only to find DV-, shelter- and residence-related awards; on those awards (and on awards by social-service agencies), a vendor name that itself names a site or an address is replaced with "[vendor withheld: names a site]" before totals are made. |
| **F. Small cells** | Rare events that point to one household | Any count **below 5** is suppressed (blanked) and flagged with `suppressed = True` and `suppressed_reason = "under 5"` (true count 1 to 4; zero counts are not listed). **Secondary suppression** (owner decision 2026-09-30, B2-08): no group whose total can be known (for example a borough-year) may contain exactly one hidden cell, so the next smallest cell is hidden too, with `suppressed_reason = "secondary"` (true count 5 or more). The log gives input totals rounded to the nearest 100. The approved files in `processed/` follow the same rule for count columns (owner decision, R2-B6-02); their hidden cells are listed in a `suppressed_cells` column. |
| **G. Demographics** | Re-identification by combination | Demographic breakdowns (age group, sex, race) are published at **borough level only**, never by precinct or ZIP. |

## 4. Automated guardrail
Before writing any public file, the script runs these checks on every output. If any check fails, it **stops and
writes nothing**. No output is written until every output has passed, so the files and the log always match.
1. **Column names** against a blocklist:
   - location: addresses, streets, coordinates, geometry, BIN/BBL, block/lot, census tracts and blocks, NTA codes and named places;
   - record keys: 311, arrest, complaint, intake, case, incident, record, summons and docket numbers;
   - contact details: phone, mobile, hotline number, email, fax, website, URL;
   - time: date-and-time, time and hour columns, birth dates;
   - free-text note fields;
   - person or site name columns.
2. **Exact times and dates (rule C):**
   - any value with a date plus a time of day;
   - outside free-text titles, any time of day;
   - any full date, except the contract start and end dates (rule D).
3. **Contact details (rule A):** any email address or phone number in a value. Free-text contract titles are redacted instead.
4. **Demographics (rule G):** any age, sex, gender, race, ethnicity or similar column together with any geography
   smaller than a borough (ZIP, precinct, community district, tract, NTA and others).
5. **Small counts (rule F):** any visible `count` below 5.
6. **Contracts (rules D and E):** only totals are written; no title, notice ID or exact date is in the output.

## 5. Decisions by dataset
| Public output | Source | Key decisions |
|---|---|---|
| 311 animal-abuse reports by ZIP / precinct and year | NYC 311 (NYPD Animal-Abuse) | A, B, C, F |
| Animal-related 311 complaints by community board and year | NYC 311 (all agencies) | A, B, C, F |
| NYPD arrests by precinct, offense, and year | NYPD Arrest Data | A, B, C, F; no animal-crime flag below borough level: those arrests are counted under "OTHER / NOT SPECIFIED" (owner decision, R2-B2-14) |
| NYPD arrest demographics by borough and year | NYPD Arrest Data | A, B, C, F, G |
| NYPD animal-cruelty arrests by borough and year | NYPD Arrest Data | A, B, C, F; borough level because precinct-level cells were almost all under 5; excludes the traffic offense "leaving the scene / injured animal" |
| City facilities by district and type | NYC Facilities Database | A, B, E, F |
| City contract totals by agency, vendor, category and year | City Record contract awards | A, B, C, D, E; totals only, no titles or notice IDs (owner decision, XR-12). **Private until the owner reviews the regenerated file and adds it to the allowlist** |
| Approved files in `processed/` (ENDGBV fact sheet, equity indicators, pets in shelter) | City reports | F (counts 1–4 hidden in count columns; secondary suppression within each row or group; averages over fewer than 5 people hidden; in the equity indicators, a row whose unit is blank or unknown is treated as a count unless it is clearly a rate, percent, amount or time) |
| Friction summary by site category (`friction_summary_<date>.csv`, from `scripts/check_resource_friction.py`) | Passive checks of public web pages ([`COST_OF_FRICTION.md`](COST_OF_FRICTION.md)) | F applied to **sites**: saved only if every category has at least 5 sites; a count is hidden when it or its complement is 1–4, and "all" or "none" is hidden in categories under 10 sites; language counts use the same rule; no URLs, domains or organization names. **Private until the owner reviews the file and adds it to the allowlist** |

## 6. Known limitations
- Suppression under 5 reduces, but does not eliminate, re-identification risk; it is a common minimum threshold,
  not a guarantee.
- Secondary suppression covers the totals a reader can know from these tables. It cannot cover totals published
  elsewhere, or what a person already knows.
- The single-building ZIP list is maintained by hand and may be incomplete; very small residential ZIPs are not
  folded (audit B2-09).
- Keyword rules (for shelters, DV, and addresses) can miss unusual wording; outputs are also manually reviewed.
- Raw-file checksums are recorded when a file is downloaded but are not yet re-checked before processing, so
  nothing confirms the file being sanitized is the one retrieved (a small code fix, open for the owner).
- Aggregation hides local detail, so some analyses are only possible at borough level. That trade-off is intentional.
- Public data reflects what agencies collect and release. The absence of a record is not the absence of need.

## 7. Review process
1. Raw data is pulled into `raw/`. For NYC Open Data sources, `scripts/fetch_raw_opendata.py` logs the source, filters, retrieval time, and checksum. Files downloaded by hand are described in `docs/raw_references/` (no data).
2. `scripts/process_data.py` applies rules A–G and the guardrail.
3. Outputs are manually reviewed, including bilingual (English/Spanish) review where text fields are involved.
4. Only reviewed outputs are committed, adding files by name (never `git add .`), and each new public file is added by name to the `.gitignore` allowlist.
