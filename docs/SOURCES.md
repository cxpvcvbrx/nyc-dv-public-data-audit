# Sources

All data is public. Raw pulls stay local (`raw/` is gitignored); only sanitized outputs are published.
Terms of use, robots.txt results and visit dates for each website are in [`SOURCE_REGISTER.md`](SOURCE_REGISTER.md). Read the terms first before using a new site.
Reproduce raw pulls with `python scripts/fetch_raw_opendata.py` (writes to `raw/`: a REFERENCE.md per source, a MANIFEST.csv, and a zip).

## NYC Open Data (added 2026-09-28)
| ID | Dataset | Portal ID | Filter |
|---|---|---|---|
| OD01 | ENDGBV Resource Directory | 5ziv-wcy4 | none |
| OD02 | Directory of Family Justice Centers | xggi-kgx9 | none |
| OD03 | IPV Related Snapshots by Community District | qiwj-eg47 | none |
| OD04 | Family Violence Related Snapshots by Community District | a35y-93e7 | none |
| OD05 | A Foundation Report: Family Violence | uhw3-ky8e | none |
| OD06 | DV x Race/Ethnicity/Sex | 2rb7-7eqa | none |
| OD07 | DV and Shooting Incidents | rvmf-4sg6 | none |
| OD08 | DV Fatality Review Committee | jcs8-anmt | none |
| OD09 | NYPD Complaint Data Historic | qgea-i56i | animal-crime PD codes |
| OD10 | NYPD Complaint Data YTD | 5uac-w243 | animal-crime PD codes |
| OD11 | NYPD Arrest Data YTD | uip8-fykc | animal-crime PD codes |

Animal-crime PD codes: 344, 815, 816, 817, 818, 844, 846, 940, 946, or pd_desc contains "ANIMAL".
`process_data.py` does not count descriptions containing "LEAVING THE SCENE" (a traffic offense involving an injured animal) as animal crimes; those arrests stay in the general precinct table.
The meaning of codes 344, 816, 940 and 946 still needs to be confirmed against the NYPD code list (audit finding B2-15).

## Raw files used by `scripts/process_data.py` (sources to be completed by the owner)
These files are not downloaded by `fetch_raw_opendata.py`. Each one is described (no data) in [`raw_references/`](raw_references/README.md). Their dataset IDs, filters and download dates
still need to be recorded here (audit finding B3-12).
| Raw file | Dataset | Portal ID | Filter / date range |
|---|---|---|---|
| `311.NYC.Service.Requests2020_to_20260316.csv` | NYC 311 Service Requests (NYPD Animal-Abuse) | to add | to add (2020 to 2026-03-16) |
| `nyc_311_animals_raw.csv` | NYC 311 Service Requests (animal-related, all agencies) | to add | to add |
| `NYPD_Arrest_Data__Year_to_Date_.csv` | NYPD Arrest Data (Year to Date), full file | uip8-fykc (to confirm) | none (to confirm) |
| `facilities_raw.csv` | NYC Facilities Database | to add | to add |
| `city_contracts_raw.csv` | City Record contract awards | to add | to add |

## Official web sources (added 2026-09-30; fetched by `scripts/fetch_web_sources.py`)
Raw output goes to `raw/web_intake/` (local only). Each file gets a `.REFERENCE.md` and a line in `MANIFEST.csv`.
If a source cannot be reached, follow `docs/MANUAL_DOWNLOAD_STEPS.md`.
| ID | Source | Official host | Access | Key | Status (2026-09-30) | What is kept |
|---|---|---|---|---|---|---|
| W24 | Checkbook NYC (NYC Comptroller): contracts and spending for Urban Resource Institute, Volunteers of America-Greater New York, Safe Horizon | www.checkbooknyc.com | `POST /api`, XML request | none | Not tested: blocked from the cloud sandbox; expected to work from the owner's computer | Named vendor's records only, and only a fixed list of columns (amounts, agency, dates, category). Columns that could identify program sites are not requested (rule E). |
| W25 | Federal grant awards to New York: OVC PAWS pet-shelter program (assistance listing 16.582, narrowed by keyword) and OJP awards that mention pets or animals | api.usaspending.gov | `POST /api/v2/search/spending_by_award/`, JSON | none | Not tested: blocked from the cloud sandbox; expected to work | Requested fields (award ID, recipient, amount, agency, dates, description) plus the API's own record IDs |
| W25 (manual) | OJP award data (OJP awards since FY 2021) | www.ojp.gov | Web download | none | MANUAL ONLY (dataset ID not confirmed) | See manual steps |
| W26 | NY Social Services Law § 459-h ("Confidentiality"), current text | www.nysenate.gov (page); legislation.nysenate.gov (API) | `GET /legislation/laws/SOS/459-H`; API `GET /api/3/laws/SOS/459-H?key=` | API only (optional): free key in `NYSENATE_API_KEY` | Page: not tested (blocked here). API: NEEDS KEY (optional; not tested) | Law text only |

Notes:
- Assistance listing 16.582 covers several OVC programs, so W25 also filters by keywords. The listing number and
  the USAspending filter names come from documentation and could not be tested here; check the first run's counts.
- Robots.txt and terms of use for these hosts could not be read from the sandbox. Read them once before the first run.
- The keywords `pet` and `animal` may also match unrelated award text. Check the first run's counts and the
  descriptions before using W25 results.

## How often each source publishes, and how it is shown here
Every table in this project is grouped **by year** (rule C in [`SANITIZATION_RULES.md`](SANITIZATION_RULES.md)).
That is a privacy choice, not how the sources publish: a year-level table hides the exact timing that could help
confirm one household's move. The sources themselves publish on their own schedules. Entries marked *(to verify)*
have not yet been checked on the source's own page.

| Source | How often the source publishes or updates | Shown in this project as |
|---|---|---|
| Local Law 97 of 2021 pets-in-shelter report | Quarterly, by NYC fiscal quarter (the statute requires a report every three months; see [Finding 1](findings/FINDING_01_statutory_scope.md)) | Quarterly rows as published by the City, with counts under 5 hidden; quarter labels are fiscal, not calendar |
| NYC 311 service requests | Updated continually on NYC Open Data *(to verify: update frequency on the dataset page)* | Counts by year and area |
| NYPD Arrest Data (Year to Date) | Updated periodically during the year *(to verify: update frequency on the dataset page)* | Counts by year, offense and precinct or borough |
| NYC Facilities Database | Updated periodically *(to verify)* | Counts by district and type; shelter-related facilities by borough only |
| City Record contract awards | Notices published as awards are made *(to verify)* | Totals by agency, vendor, category and year |
| ENDGBV annual fact sheet | Yearly *(to verify)* | As published, with counts under 5 hidden |
| Equity NYC indicators | Varies by indicator *(to verify)* | As published, with counts under 5 hidden |

## Known overlaps (handled at cleanup)
- OD03/OD04/OD05 share identical `dv_fel_assault` and `dv_rape` values; take them from one dataset only.
- OD03 and OD04 both use `fam_*` column names with different meanings; rename before merging.

## Public reports and web sources
HRA Mayor's Management Report (DV indicators), NYC Council HRA budget reports, MOCS HRA procurement plan,
HRA Local Law 83 DV exit reports (year to be added), Local Law 97 of 2021 pets-in-shelter reports, NYC press releases on pet-inclusive shelters,
provider and funder pages (URI PALS, VOA-GNY SPOT, RedRover, Purina Purple Leash), SAF-T directory,
NY State legislation (S8035; session year to be added), federal PAWS Act / OVC grants, NYC IBO (2007).
