# Line-by-line audit report

Branch: `audit/line-by-line` · Started 2026-09-29 · Base commit `9c7fe33` (main)

This report lists what the audit found, file by file. It never quotes personal data, addresses,
coordinates, record numbers, or shelter names; those are described instead (for example,
"street address in row N").

**How to read a row:** ID | where | severity | category | standard affected | what is wrong | why it matters | recommended fix | status.

Severity: **Critical** (could help locate a person or shelter now) · **High** (serious gap, fix before
any public release) · **Medium** (real weakness, fix soon) · **Low** (small risk or cleanup) · **Info** (checked, no problem, or a note).

Status: *fixed in this branch* · *needs owner* (a decision or action only the owner can take) ·
*needs local run* (the owner must run a script on the machine that holds `raw/`).

> **Pre-audit note (applies to all batches).** The task asks the audit to follow
> `docs/STANDARDS_AND_ETHICS.md` and `docs/AGGREGATION_RISK.md`. **Neither file exists** in this
> repository on any branch or in any commit. The audit therefore checks against the standards named
> in the audit request (NIST Privacy Framework, SP 800-188, SP 800-122, CSF 2.0, AI RMF, FIPPs /
> Privacy Act principles, VAWA and FVPSA confidentiality principles, New York State law) and against
> `CLAUDE.md` and `docs/SANITIZATION_RULES.md`. See finding B4-01.

## Summary (read first)

> **Row numbers withheld (round 2, 2026-09-30).** The round-1 findings B5-02, B6-01 to B6-08 and B6-12 first
> listed row numbers. Until the old files are removed from git history, and while single-building ZIP codes and
> small counts are still published, those lists would point readers straight to sensitive rows. They were
> replaced with "[withheld]". The fixes are rule-based (process_data.py rules, ZIP roll-up, suppression), so the
> rows are not needed to act; re-running the audit checks locally finds them again.


**Two Critical privacy issues were found in published files.** Both files are **made private in this branch**
(removed from the `.gitignore` allowlist and untracked; the owner's local copies are kept). They stay public on
`main` until this PR is merged, and stay in git history until the owner rewrites it.

1. **B6-01 — `processed/public/city_contract_awards.csv`:** 17 visible contract titles name domestic-violence
   residential programs (row numbers withheld; names are never repeated here). The fixed `process_data.py` in this
   branch withholds them after a local re-run.
2. **B1-01 — `processed/ranger_animal_rescues_clean_base.csv`:** row-level file with exact call and response times
   and 311 / ACC record numbers, in every commit.

Findings: **95** — Critical 2 · High 12 · Medium 36 · Low 31 · Info 14. Compliance matrix, top risks and the owner's
fix list are in **Batch 8** at the end of this report.

---

## Batch 1 — Repo hygiene (NIST CSF 2.0)

Scope read line by line: `.gitignore` (36 lines), `git ls-files` (25 files), every blob in all 5
commits on all refs, remote branch list and repository visibility.

Checks that passed:
- Remote has one branch, `main` (`9c7fe33`). No other branches, no pull requests. Repository visibility is **private**.
- All 5 commits use a GitHub no-reply author and committer address. No personal email address appears in any file in any commit.
- Pattern scan of every file in every commit for API keys, tokens, passwords, private keys, AWS/GitHub/Slack token formats: **none found**. The only token reference is `os.environ.get("SOCRATA_APP_TOKEN")` (read from the environment, never stored).
- Pattern scan of every file in every commit for latitude/longitude pairs: **none found**.
- `raw/`, `raw/drive_import/`, `*.zip`, `*.txt`, `outputs/`, `DataAnalysisDV.Obsidian/`, `**/data.csv` and unlisted files directly under `processed/` were already ignored (tested with `git check-ignore`).
- No file was ever deleted from history after being added; the 25 tracked files are the only paths that have ever existed in this history.

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| B1-01 | `processed/ranger_animal_rescues_clean_base.csv` (all 8,990 rows); allowlisted at `.gitignore:26` `!processed/ranger_animal_rescues_clean_base.csv`; present in all 5 commits | **Critical** | privacy | Rules A and C; SP 800-188 (de-identification before release); SP 800-122 (PII confidentiality); NIST PF Protect-P; CSF PR.DS-01 | The file labeled "clean" keeps the columns `date and time of initial call` and `date and time of ranger response` (8,516 distinct exact timestamps), `311sr number` (3,458 distinct 311 service-request numbers) and `acc intake number` (2,240 distinct shelter intake numbers). | Rule A bans record keys "that allow lookup of the original record"; a 311 service-request number retrieves the full 311 record, which carries the incident address. Rule C bans exact timestamps. Together they tie a moment and a place to a household. | Keep the repository private. Remove the file from the allowlist and from the index until it is rebuilt through `process_data.py` as a year × borough × animal-class aggregate with suppression. Because the file is in every commit, the owner must rewrite history (for example with `git filter-repo --path processed/ranger_animal_rescues_clean_base.csv --invert-paths`) before the repository is ever made public. | made private in this branch (untracked, removed from allowlist); needs owner (history rewrite) |
| B1-02 | Same file, column `rehabilitator` | High | privacy | Rule A; SP 800-122; FIPPs (data minimization) | 52 distinct values; about 30 do not look like organization names and may be names of individual wildlife rehabilitators. | Rule A removes names. A private rehabilitator's name can lead to a home address. | Owner to check the values. Drop the column or map it to "licensed rehabilitator / organization" in the rebuilt aggregate. | needs owner |
| B1-03 | `.gitignore:28` `!processed/public/` | Medium | security | CSF PR.DS-01, ID.AM-07 (data inventory); CLAUDE.md "nothing new in `processed/` is published without the owner's explicit approval" | Re-including the whole `processed/public/` folder meant **any** new file there (tested: `processed/public/new.csv`, `processed/public/sub/x.csv`) could be committed without being named. The allowlist did not cover this folder. | A new or experimental output would be published by a routine `git add`. | Folder kept, contents now allowlisted by name: `processed/public/*` then one `!` line per approved file. | fixed in this branch |
| B1-04 | `.gitignore:6` `!obsidian_vault_data/` | Medium | security | CSF PR.DS-01; CLAUDE.md "anything under `obsidian_vault_data/` except files the owner names" | The line has no effect (nothing ignored the folder), so any new note (tested: `obsidian_vault_data/new.md`) could be committed. Only `*_sanitized_summary.md` and one subfolder were blocked. | Vault notes can embed sample rows. | Replaced with `obsidian_vault_data/*` plus the two named audit notes. | fixed in this branch |
| B1-05 | `.gitignore` (missing rule); writer at `scripts/fetch_raw_opendata.py:126` `root = f"raw_opendata_{day}"` | Medium | security | CSF PR.DS-01 | The fetch script writes to `raw_opendata_<date>/` in the current folder, not `raw/`. Only `data.csv` there was ignored; `REFERENCE.md` and `MANIFEST.csv` (with row counts, request URLs and sensitivity notes) could be committed. | Raw-layer metadata would leak into the public repo. | Added `raw_opendata_*/`. | fixed in this branch |
| B1-06 | `.gitignore` (missing rule) | Low | security | CSF PR.AA, PR.DS | `.env` and key files were not ignored, although the fetch script reads `SOCRATA_APP_TOKEN` from the environment. | A token saved in `.env` could be committed by mistake. | Added `.env`, `.env.*`, `*.pem`, `*.key`. | fixed in this branch |
| B1-07 | `.gitignore` (missing rule) | Low | security | CSF PR.DS-01 | Spreadsheet and binary data formats (`.xlsx`, `.parquet`, etc.) were not ignored outside `processed/`. | Easy route for raw extracts to reach the repo. | Added `*.xlsx *.xls *.parquet *.feather *.sqlite *.db *.pkl`. | fixed in this branch |
| B1-08 | `.gitignore:2-3` `data/raw/` `data/processed/` | Info | docs | — | Folders do not exist; the comment at line 12 already says so. | None (harmless extra rule). | Kept; removing ignore rules is not allowed. | no change |
| B1-09 | GitHub branch settings (`main` shows `protected: false`) | Medium | security | CSF PR.PS-01 (configuration management), GV.PO | "Never push to `main`" (CLAUDE.md:13) is enforced only by convention. | One mistaken push publishes unreviewed data. | If the GitHub plan allows it for a private repository, add a branch rule on `main` requiring a pull request. | needs owner |
| B1-10 | `DEV_LOG.md:5` "the earlier files are no longer retrievable from GitHub history" | Medium | compliance | CSF RS.MI (incident mitigation), RC.RP | After a force-push, GitHub can keep old commits reachable by their ID and in cached views until they are purged. The claim cannot be verified from a clone. | If the earlier history held addresses (DEV_LOG.md:4 says it did), copies may still exist. | Owner: if the repository was ever public before the rewrite, ask GitHub Support to purge cached views and unreferenced commits, and reword DEV_LOG.md to "removed from the branch history". | needs owner |
| B1-11 | `git ls-files` | Info | privacy | CSF ID.AM-07 | Of 25 tracked files, all are meant to be public except as noted in B1-01/B1-02. `processed/hra_dv_partners_clean_base.csv` (hotline numbers) and the large `processed/equity_nyc_clean_base.csv` are reviewed in batch 6. | — | — | see batch 6 |

**CSF 2.0 mapping, batch 1:** GV.PO (policy in CLAUDE.md, not enforced on GitHub → B1-09) ·
ID.AM-07 (data inventory → B1-03/04/11) · PR.AA (secrets → B1-06, pass) · PR.DS-01 (data at rest
→ B1-01/02/03/04/05/07) · PR.PS-01 (config → B1-09) · RS.MI / RC.RP (incident clean-up → B1-10).

---

## Batch 2 — `scripts/process_data.py` (NIST SP 800-188, SP 800-122)

Scope read line by line: all 251 lines at `main@9c7fe33`. Line numbers below refer to that version.
The fixed code was tested on **made-up (synthetic) rows in a scratch folder**: every function runs,
and each new guardrail check was triggered on purpose to confirm it blocks. No raw data was used or
requested. The owner must re-run the script locally to regenerate outputs.

Checks that passed:
- Rules A and B: no public table is built from an address, coordinate, BIN/BBL or record-key column; outputs only select year, borough, ZIP, precinct, community board/district, category and count columns.
- Rule C: all four aggregate builders reduce dates to year with `year_of()` (line 46-47). Contracts keep award dates by design (rule D).
- Rule F: `suppress()` (lines 50-56) blanks every count under 5 and sets `suppressed = True`; facilities also blanks `total_capacity` for suppressed rows (line 194). Counts come from `groupby().size()`, so no zero or negative cells.
- Rule G: age, sex and race appear only in `nypd_arrests_demographics_by_borough_year.csv` (lines 157-163), which has no precinct or ZIP column.
- Animal-crime definition (lines 121-129): all 12 published `offense_detail` values are animal-cruelty offenses, and no "LEAVING THE SCENE" row survives, so the exclusion works on the current data.
- pandas edge cases: unparseable dates become `<NA>` years and stay as their own group (`dropna=False`); an empty selection writes a header-only file; the `.values` alignment at line 153 is safe because `t` and `df` share the same index.

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| B2-01 | `process_data.py:107` `keep = ctype.str.contains("animal\|pet", case=False) \| detail.str.contains("animal\|dog\|cat\|pet", case=False)` | High | correctness | SP 800-188 (data quality of released data); FIPPs (data quality) | Plain substrings match inside other words: "cat" in "Certifi**cat**e", "Lo**cat**ion"; "pet" in "Car**pet**", "Com**pet**ition"; "dog" in "Hot**dog**". The published table's largest groups include DSNY "Sanitation Condition" (14,078 visible), DOHMH "Food Establishment" (4,788), DOT "Highway Condition" (1,407). Some may be real (for example a "Dead Animal" detail), but the filter cannot tell. | The "animal-related complaints" totals may be inflated by unrelated complaints. | Whole-word match: `\b(?:animals?\|pets?)\b` for type and `\b(?:animals?\|dogs?\|cats?\|pets?)\b` for detail. Owner: re-run and compare the complaint-type list before and after. | fixed in this branch; needs local run |
| B2-02 | `process_data.py:167` `DV_SHELTER = re.compile(r"domestic\|shelter\|victim\|batter\|safe ?house", re.IGNORECASE)` | High | privacy | Rule E; SP 800-188 (quasi-identifiers); VAWA/FVPSA confidentiality principle (shelter location) | The facilities keyword list misses words the contracts list (line 205) already treats as shelter-related: "safe haven", "Tier II", "transitional", "residence". Facilities with those words keep their community district. | Rule E says shelter-related facilities are borough-level only. Missed facilities could narrow a shelter to a district. | Aligned the list: added `safe haven`, `tier ii`, `transitional`, `residen`, `family justice`, `homeless`, `runaway`, `crisis`, `drop-in`. Only makes output coarser. Batch 5 checks the current file. | fixed in this branch; needs local run |
| B2-03 | `process_data.py:199-201` `KEEP_CONTRACT_COLS = [... "vendorname"]`; line 233 redacts addresses in `shorttitle` only | High | privacy | Rule E (overrides D); SP 800-188 | Building-owner vendors in NYC are often companies named after the street address. When a shelter title is withheld, the vendor name can still give the address. | Withholding the title does not protect the site if the vendor name spells out the address. | For withheld rows, street addresses inside `vendorname` are now replaced with "[address removed]"; the log counts them. Batch 6 checks the current file. | fixed in this branch; needs local run |
| B2-04 | `process_data.py:231` `out.loc[withheld, ["requestid", "pin"]] = pd.NA` | Medium | privacy | Rule A; Rule E | The notice IDs, which retrieve the full public notice (the code comment says it can include site names and addresses), were blanked only for withheld titles. DV-, shelter- or animal-related rows whose title was *not* withheld (for example matched only by "survivor" or "pets") kept them. | The full notice can give back what the title rules remove. | IDs are now blanked for `withheld \| dv_shelter_or_animal_related`. Amount, agency, vendor and dates stay (rule D). | fixed in this branch; needs local run |
| B2-05 | `process_data.py:205-206` `SITE_SPECIFIC = re.compile(r"shelter\|safe haven\|domestic violence\|\bDV\b\|tier ii\|\bbeds?\b\|" r"residence\|transitional\|family (?:center\|house)", ...)` | Medium | privacy | Rule E | Misses "safe house", "hotel", "survivor", "gender-based", "intimate partner", "domestic" (without "violence"), "drop-in", "scatter site", "cluster". The first four are already in `DV_KEYWORDS` (line 202), so a title could be flagged DV-related but still published in full. | A site-specific DV title could stay readable. | Added those terms; `classify_withheld()` (line 214) now labels gender-based, IPV and survivor titles as DV services. | fixed in this branch; needs local run |
| B2-06 | `process_data.py:207-209` `ADDRESS = re.compile(r"\b\d{1,5}(?:-\d{1,5})?\s+ ... (?:street\|st\.?\|avenue\| ... \|way)\b", ...)` | Medium | privacy | Rule B | Needs a street-type word after the name, so it misses addresses on streets without one (a house number followed by a street name that has no street-type word, such as a named avenue or boulevard) and plaza, square, highway, walk, row, slip, and similar. | Addresses in contract titles can survive redaction. | Added those forms (tested). Building names without numbers still cannot be caught by a pattern: see batch 6 manual scan. | fixed in this branch; needs local run |
| B2-07 | `process_data.py:32-36` `FORBIDDEN = re.compile(r"address\|street\|latitude\|longitude\|lat$\|lon$\|coord\|location\|geometry\|\bbbl\b\|\bbin\b\|" r"unique.?key\|arrest.?key\|contact\|phone\|email\|fax\|landmark\|intersection", ...)` and `write_public()` lines 59-62 | Medium | compliance | SP 800-122 (PII safeguards); SP 800-188 (release checks); rules A, C, F, G | The guardrail checks column names only. It misses sensitive names found in this project's source schemas: `311sr number`, `acc intake number`, `date and time of initial call` (ranger file, see B1-01), `CMPLNT_NUM`, `Lon_Lat`, `hotline`, `facname`, `Park Facility Name`; `\bbin\b` misses `bin_number` because `_` counts as a word character. It does not check rules C, F or G at all, despite `README.md:41` calling it a check before publishing. | A future output could break rules C, F or G without being stopped. | Extended the name list; added three more blocking checks before any file is written: (1) any value holding a date plus time of day (rule C); (2) any demographic column together with a ZIP, precinct, district or tract column (rule G); (3) any visible `count` under K_MIN (rule F). All current output columns still pass (tested). | fixed in this branch |
| B2-08 | `suppress()` lines 50-56; `write_public()` log line 66; tables built from the same source at lines 91/95 and 148/154/162 | High | privacy | SP 800-188 (disclosure limitation for tables, complementary suppression); NIST PF Protect-P | Only primary suppression is done. Three ways to undo it: **(a)** Rows exist only for non-zero cells, so a suppressed row means "1 to 4". **(b)** `SANITIZATION_LOG.md` prints the exact input total for each table (for example 85 animal-crime arrests); subtracting the visible cells (69) gives the sum of the suppressed ones (16 across 7 cells). **(c)** The same records are published at two geographies (311: ZIP×problem and precinct; arrests: precinct×offense, borough×demographics and borough×offense detail). Differences between them can recover suppressed cells. Batch 5 measures this on the published files. | Small-cell suppression "cannot be undone by subtraction" is not true today. | Owner decision, then code: (1) add secondary suppression, so each row or column total with a suppressed cell has at least two, and the suppressed cells together sum to K_MIN or more; (2) or publish each source at one geography only; (3) drop exact input totals from the public log (keep them in a local log). | needs owner |
| B2-09 | `process_data.py:88` `"zip": pd.to_numeric(df["incident zip"], ...)` | Medium | privacy | Rule B; SP 800-188 (geographic granularity) | ZIP is allowed by rule B, but New York City has ZIP codes assigned to a single building or institution, and very small ZIPs. A ZIP-level cell there is close to an address. | A cell of 5 or more in a single-building ZIP still points to one building. | Keep only ZIPs that match a residential ZIP Code Tabulation Area (a Census-defined area) with a population floor, or roll unknown or small ZIPs into "Other". Batch 5 checks the current file. | needs owner |
| B2-10 | `process_data.py:79-96` (no filter on complaint type) | Medium | correctness | SP 800-188 (provenance) | The table is called "animal abuse", but the function assumes the raw file `311.NYC.Service.Requests2020_to_20260316.csv` was already filtered to NYPD "Animal-Abuse". Nothing checks this. | If the raw file holds other complaints, every count is wrong without warning. | Owner: confirm how the raw file was filtered. Then add a filter on complaint type, or an `assert` that fails if other types appear. | needs owner |
| B2-11 | `process_data.py:191` `total_capacity=("capacity", "sum")` | Low | correctness | FIPPs (data quality) | pandas `sum` turns an all-missing group into `0`, so facilities with no reported capacity show capacity 0. | Reads as "zero beds" instead of "not reported". | `s.sum(min_count=1)`: stays blank. | fixed in this branch; needs local run |
| B2-12 | `process_data.py:105` (no `df.columns = [c.lower() ...]` unlike line 84) | Low | correctness | — | Column names are assumed to be lowercase already; mixed-case headers would crash. | Robustness. | Lowercased as in the first function. | fixed in this branch |
| B2-13 | `process_data.py:246` `(OUT / "SANITIZATION_LOG.md").write_text(...)` and `read_raw()` lines 70-75 | Low | correctness | CSF PR.PS | (1) Crashes if every source is skipped and `processed/public/` does not exist. (2) When a raw file is missing, its old public file is left in place while the log says "SKIPPED", so the published file may have been made by an older sanitizer. | The log and the files can disagree. | (1) fixed: `OUT.mkdir(...)` first. (2) Owner: after each run, check that every public file's date matches the log run. | fixed in this branch (1); needs owner (2) |
| B2-14 | `process_data.py:8-16` docstring "Sanitization rules (see README ...)" lists A–E and "(or year-month where noted)" | Low | docs | — | The docstring lists A–E and two unnamed "+" rules, while docs say A–G. No output uses year-month. | Inconsistent. | Rewritten to A–G and the four guardrail checks. | fixed in this branch |
| B2-15 | `process_data.py:121` `ANIMAL_PD = {344, 815, 816, 817, 818, 844, 846, 940, 946}` | Info | correctness | AI RMF MEASURE (validity) | The meanings of codes 344, 816, 940 and 946 could not be checked on the portal from this environment (network blocked). `fetch_raw_opendata.py:32` itself says "verify meaning". A code match includes the row whatever its description. | The published output currently holds only animal-cruelty descriptions, so no error is visible. | Owner: confirm each code in the NYPD PD code list and record it in `docs/SOURCES.md`. | needs owner |
| B2-16 | `process_data.py:47` `format="mixed"` | Info | correctness | CSF PR.PS | Needs pandas 2.0 or later; no dependency file exists. A `requirements.txt` would be blocked by the `*.txt` ignore rule. | Reproducibility. | Requirements added to the README (batch 4). Tested on pandas 3.0 (text columns use the `str` type; the new guardrail handles it). | fixed in this branch (batch 4) |
| B2-17 | `process_data.py:199-201, 224` (`startdate`, `enddate`, `contractamount`, `vendorname` kept for withheld rows) | Medium | privacy | Rule E vs rule D; SP 800-188 (linkage) | For a withheld DV/shelter row, the exact vendor, amount and dates together could let someone re-link the row to its original, unredacted public record. | Withholding the title does not fully break the link. | Owner decision: accept (rule D), or for withheld rows round the amount and reduce dates to year. | needs owner |
| B2-18 | `.gitignore` (found while testing) | Low | security | CSF PR.DS-01 | `__pycache__/` was not ignored; running the scripts creates it in `scripts/`. | Noise, and a way to commit compiled files by accident. | Added `__pycache__/` and `*.pyc`. | fixed in this branch |

**SP 800-188 / SP 800-122 mapping, batch 2:** de-identification of released data (rules A–C → pass;
guardrail gaps B2-07 fixed); disclosure limitation for tables (primary suppression present; complementary
suppression missing → B2-08); geographic granularity (B2-02, B2-09); data quality (B2-01, B2-10, B2-11);
PII confidentiality safeguards (B2-03, B2-04, B2-05, B2-06).

---

## Batch 3 — `scripts/fetch_raw_opendata.py` and `scripts/query_engine.py` (NIST AI RMF)

Scope read line by line: `fetch_raw_opendata.py` (181 lines) and `query_engine.py` (163 lines) at `main@9c7fe33`.
Line numbers refer to that version. `query_engine.py --show-context` (Python only, no model call) was run on the
published tables. The fetch script was tested offline with a fake network response. The real portal could not be
reached from this environment (network policy), so no data was requested.

Checks that passed:
- **HTTPS only:** `BASE = "https://data.cityofnewyork.us"` (fetch:28); all URLs are built from it.
- **Timeouts and retries:** `urlopen(req, timeout=120)` with 4 attempts and growing waits (fetch:98-106); Ollama call `timeout=600` (query:330).
- **No credentials in code:** the optional Socrata app token is read from the environment (fetch:89) and sent only as the `X-App-Token` header (fetch:97). History scan found no stored token (B1).
- **Site terms:** uses the official NYC Open Data (Socrata SODA) API for public datasets only; no login, scraping or access-control bypass; stable paging with `$order=:id` (fetch:92). An app token is Socrata's recommended way to avoid throttling.
- **Reads only public tables:** every read in `query_engine.py` goes through `PUBLIC_DIR = .../processed/public` (query:206, 225-227, 314). It never touches `raw/`.
- **Local model only:** `OLLAMA_URL` is fixed to `http://localhost:11434` and cannot be changed by an environment variable (query:207). The `:cloud` block (query:324-325) was tested: `gpt-oss:120b-cloud` → `[BLOCKED]`. `--show-context` never calls a model.
- **Numbers come from Python:** every figure in the prompt is computed by pandas in `build_context()`. The prompt is about 3 KB, well inside `num_ctx: 8192`, so the rules at the top are not cut off.

**Worked example: change calculation (first year vs last full year).**
Table: 311 animal-abuse reports by borough (`animal_abuse_311_by_precinct_year.csv`). Years in the file: 2020–2026.
The source file name ends `...2020_to_20260316`, so 2026 is partial. `_with_change()` picks `first = 2020` and
`last = years[-2] = 2025` (query:248-249). Recomputed with Python's `csv` module (no pandas), Bronx:
2020 = 1,310 (no suppressed cells); 2025 visible cells = 2,234, **plus one suppressed cell (1 to 4)**.
- Original code: 2,234 − 1,310 = **924**; 924 ÷ 1,310 × 100 = **70.5%**. The arithmetic is right, but it counts the suppressed cell as 0.
- Fixed code: 2025 = 2,235 to 2,238, so change = **925 to 928**, which is **70.6% to 70.8%**. This is the honest answer.

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| B3-01 | `query_engine.py:230-240` `return pd.to_numeric(s, errors="coerce").fillna(0)` / `"""Row x year table of summed counts (suppressed cells count as 0 -> totals are minimums)."""`; same at 279-280, 288-289, 297-298 | High | correctness | AI RMF MEASURE 2.5 (validity), MAP 2.3; CLAUDE.md "code computes" | Suppressed cells were added as 0. A category made mostly of suppressed cells showed as **0**: for example, "In Car" 311 reports in 2020 showed 0 but has 61 suppressed cells, so the true total is 61 to 244. Staten Island animal-cruelty arrests showed 0; the true value is 1 to 4. | The model is told to "quote numbers exactly", so it would report zero where there were dozens or hundreds of reports. | A suppressed row exists only for a count of 1–4, so Python now computes a low and high bound and shows `n` or `low to high`. Changes over time are ranges too. | fixed in this branch |
| B3-02 | `query_engine.py:214-215` `1. Use only numbers that appear in the summaries. Quote them exactly. Do not calculate new totals unless you show the arithmetic.` | Medium | compliance | AI RMF MANAGE 1.3 / GOVERN 1.1; CLAUDE.md:12 "numbers come from Python, never from a model" | The prompt allowed the model to make new totals. | Breaks the project's own rule; language models make arithmetic mistakes. | Rule 1 now forbids new numbers and says to name the missing figure; rule 4 says to quote whole ranges. | fixed in this branch |
| B3-03 | `query_engine.py:307-311` `flag = d["dv_shelter_or_animal_related"]...` then one total per year | Medium | correctness | AI RMF MAP 2.3 (construct validity), MEASURE 2.5 | One yearly total mixed DV-services contracts with general homeless-shelter and animal contracts. The shelter group is far larger (for example 2022: about $12.0 billion shelter/other vs about $71 million DV services). | A summary could present shelter spending as DV spending. | Split into `DV services`, `animal / pet`, `shelter / other` by a keyword match on the title, with the method stated in the heading. | fixed in this branch |
| B3-04 | `query_engine.py:209` `MODEL = os.environ.get("OLLAMA_MODEL", "richardyoung/qwen2.5-14b-instruct-abliterated")` | Medium | ethics | AI RMF GOVERN 6.1 (third-party models), MAP 4.1, MANAGE 3.1 | The default is a community model whose refusal behavior was removed on purpose ("abliterated"), published by a third party and not pinned to a checksum. Prompt rule 6 ("Do not attempt to identify, locate, or infer any individual, household, or shelter") depends on the model following instructions, which abliteration is designed to weaken. | The inputs are aggregate, so the harm is limited. But the risk choice is not written down, and the weights could change under the same name. | Owner decision: document why this model is used and its risks (for example in the README AI section); pin the model digest; or default to a mainstream local model (the script already suggests `llama3.2`). | needs owner |
| B3-05 | `query_engine.py:249` `last = last or (years[-2] if len(years) > 2 else years[-1])  # latest year is usually partial` | Low | correctness | AI RMF MEASURE 2.5 | "Last full year" is guessed from the number of years. With exactly two years it uses the latest (maybe partial) year, while the heading still says "last full year". If a file ends on December 31, a full year is skipped. | A change could compare a full year to a partial one. | Pass the last full year explicitly per table, from the source's coverage dates. | needs owner |
| B3-06 | `query_engine.py:282, 291` `"### NYPD arrests (2025 year-to-date file)..."` | Low | docs | AI RMF MEASURE 2.5 | Year labels were hard-coded and will be wrong after the next data pull. | Stale label → wrong framing. | Years are now read from the data ("arrest years in file: 2025"). | fixed in this branch |
| B3-07 | `fetch_raw_opendata.py:79` `"2026 YTD. On 2026-09-28 grouped counts were: 344=28, 815=8, 817=58, 818=45, 844=22, 846=1."` | Low | privacy | Rule F (counts under 5); SP 800-188 | A tracked code comment publishes a citywide count of 1 (PD code 846, complaint data, 2026 so far). | Rule F says no count under 5 is published anywhere. This one is citywide, so the risk is low, but the rule has no exceptions. | Counts removed from the comment; pointer to the local REFERENCE.md. The old text stays in history (B1-10 applies). | fixed in this branch |
| B3-08 | `fetch_raw_opendata.py:126` `root = f"raw_opendata_{day}"`; 171 `zpath = f"CL_DV_Pet_Raw_OpenData_{day}.zip"` | Medium | security | CSF PR.DS-01 | Output went to the current folder, not `raw/` as README:40 and SOURCES.md:3 say. Run from the repo root, the REFERENCE/MANIFEST files were not ignored (B1-05). | Raw-layer files could be committed. | Output now always goes to `<repo>/raw/`; zip entries use relative names. Tested offline. | fixed in this branch |
| B3-09 | `fetch_raw_opendata.py:145-146, 181` (`status = f"FAILED: {e}"`, `sys.exit(main())` with `main()` returning `None`) | Low | correctness | CSF DE.CM | A failed source still exits with status 0. | A failed pull is easy to miss. | Returns 1 and lists failed IDs (tested). | fixed in this branch |
| B3-10 | `fetch_raw_opendata.py:3, 16-17, 21-24` `CL_00_fetch_raw_opendata.py` | Low | docs | — | Docstring uses an old file name and old output paths. | Confusing to reproduce. | Updated. | fixed in this branch |
| B3-11 | `fetch_raw_opendata.py:34` `ANIMAL_WHERE = ("pd_cd in(" + ",".join("'%s'" % c for c in ANIMAL_PD_CODES) + ") " ...` | Medium | correctness | SP 800-188 (provenance) | Codes are quoted as text. If `pd_cd` is a number column in a dataset (possibly the arrests dataset, OD11), the portal can reject the filter as a type mismatch, and OD11 would be marked FAILED. This could not be checked from here. | A source could silently be missing. | Owner: check `Status:` in the local OD11 `REFERENCE.md`. If it failed, use unquoted numbers for that dataset. | needs owner |
| B3-12 | `process_data.py:80, 101, 136, 171, 220` (raw file names) vs `fetch_raw_opendata.py:37-84` (OD01–OD11) | Medium | compliance | SP 800-188 (document the source and process); FIPPs (transparency) | None of the 8 published tables is built from a file this fetch script downloads. The 311 extracts, the full NYPD arrest file, the Facilities Database and the contracts file are fetched some other way, and their dataset IDs and filters are not in `docs/SOURCES.md`. README:40 and SANITIZATION_RULES.md:62 say the pipeline starts with this script. | The public tables cannot be reproduced from the repository. | Owner: add those four sources (dataset ID, filter, date range) to `docs/SOURCES.md`, and ideally to the fetch script. Docs wording is corrected in batch 4. | needs owner |
| B3-13 | `animal_related_311_by_community_board_year.csv` as summarized by `query_engine.py` | Info | correctness | AI RMF MEASURE 2.5 | Animal-related 311 complaints fall by about 80–90% from 2021 to 2022 in every borough (for example Bronx: about 900–1,000 → about 140–280). That fits a change in 311 category names, or the filter problem B2-01, better than a real decline. | A summary could report a real-world drop that is only a data artifact. | Owner: after the B2-01 re-run, check the category list by year before interpreting. | needs local run |
| B3-14 | `query_engine.py:324` `if "cloud" in MODEL.lower():` | Info | security | AI RMF MANAGE 2.2 | A plain substring check. It blocks every `:cloud` / `-cloud` tag (tested); it would also block a local model with "cloud" in its name (a safe error). | — | No change. | no change |

**AI RMF mapping, batch 3:** GOVERN 1.1 / MANAGE 1.3 (policy "code computes" → B3-02 fixed) · GOVERN 6.1 / MAP 4.1
(third-party model → B3-04) · MAP 2.3 / MEASURE 2.5 (validity of summaries → B3-01, B3-03, B3-05, B3-06, B3-13) ·
MANAGE 2.2 (cloud block → pass, B3-14).

---

## Batch 4 — Documentation (README English and Español, docs/, DEV_LOG.md, CLAUDE.md)

Scope read line by line at `main@9c7fe33`: `README.md` (79 lines), `docs/SANITIZATION_RULES.md` (65),
`docs/SOURCES.md` (31), `DEV_LOG.md` (21), `CLAUDE.md` (25). `docs/STANDARDS_AND_ETHICS.md` and
`docs/AGGREGATION_RISK.md` were looked for on every branch and in every commit: **they do not exist**.
Line numbers refer to the `main` version. Nothing here is legal advice; items marked "needs verification"
should be checked by the owner or a qualified person.

Checks that passed:
- Spanish section (README:69-79): no European forms (*vosotros*, *ordenador*, *coche*, *móvil*, *vale*). It uses *computadora*, *personas sobrevivientes*, *niñas y niños*, *refugio (albergue)*, which read naturally in Latin America, the Greater and Lesser Antilles, and Central America.
- `docs/SOURCES.md:9-19`: all 11 portal IDs match `fetch_raw_opendata.py:39-83` exactly.
- No document names a shelter, gives an address, or links to a record. No document describes a step-by-step way to locate anyone. (While auditing this report, one audit sentence, B2-17, was reworded so it states the risk without describing how to act on it.)
- Rules A, B, D, F, G as written in README and SANITIZATION_RULES.md match the code.

**Readability (Flesch-Kincaid grade for English; Fernández-Huerta for Spanish, where 60–70 is about grades 8–9).**
Target: about grade 8. Tables and source lists score high because the formula treats a table as one long
sentence; they were not rewritten.

| Section | Before | After |
|---|---|---|
| README · Purpose | 11.7 | 5.8 |
| README · Privacy & Safety First | 8.7 | 7.6 |
| README · What's in This Repository | 10.5 | 8.9 |
| README · Pipeline | 10.7 | 6.3 |
| README · Key Findings | 8.2 | 6.6 |
| README · AI Assistance | 10.4 | 8.2 |
| README · Limitations | 9.2 | 7.0 |
| README · Español (Fernández-Huerta) | 63 | 66 |
| SANITIZATION_RULES · 1. Threat model | 11.2 | 9.0 |
| SANITIZATION_RULES · 4. Automated guardrail | 13.9 | 8.2 |
| SANITIZATION_RULES · 5. Decisions by dataset (table) | 13.4 | 13.4 |
| SOURCES · Public reports and web sources (list) | 30.1 | 30.1 |

A short glossary ("Words Used Here") was added to the README for aggregation, suppression, areas of the city, PD code, and raw data.

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| B4-01 | `docs/STANDARDS_AND_ETHICS.md`, `docs/AGGREGATION_RISK.md` (missing) | High | compliance | All standards in scope (GOVERN functions of NIST PF, CSF 2.0 and AI RMF expect written policy) | The two documents the audit was asked to follow do not exist. No file in the repo names the standards the project follows or says which apply by law and which are adopted voluntarily. | Reviewers cannot check the project against standards it never states. Batch 8 gives an informational applicability table the owner can start from. | Owner: write both documents. Keep the aggregation-risk document general (types of risk and safeguards), with no example records, links or methods. | resolved 2026-09-30 (owner added both docs; re-checked in Round 2 B4 addendum) |
| B4-02 | `README.md:30` `Privacy-reviewed, aggregate datasets approved for publication`; `SANITIZATION_RULES.md:22` `Aggregate datasets individually reviewed and named in .gitignore.`; `DEV_LOG.md:4` "found that some "clean" datasets still contained ... exact timestamps, record keys ..." | High | docs | FIPPs (transparency, accuracy); CSF GV.OC | `processed/ranger_animal_rescues_clean_base.csv` is row-level with exact timestamps and record numbers (B1-01), and it was in the "clean rebuild" commit `0a8b083` itself. The docs call every `processed/` file aggregate and reviewed. | Readers are told the data is safer than it is. | README and SANITIZATION_RULES now say the `processed/` files are not made by the sanitizer and point to the audit. DEV_LOG is a history log, so it is not rewritten; a new entry was added. | fixed in this branch (README, rules); needs owner (B1-01) |
| B4-03 | `README.md:19` `**C — Time patterns:** no exact timestamps; dates are reduced to year or month where needed.`; `README.md:77` `No se publican direcciones, coordenadas, fechas exactas ...` | Medium | docs, Spanish | FIPPs (transparency) | The code reduces to year only; no output uses month. Contract award dates are kept exactly (rule D), so the Spanish "no exact dates are published" is not true, and it does not match the English, which says timestamps. | Inaccurate promise. | English: "dates are reduced to the year (exception: contract award dates, rule D)". Spanish: "la hora exacta de los reportes". | fixed in this branch |
| B4-04 | `README.md:41` `scripts/process_data.py applies rules A–E, ... refuses to write any public file containing a forbidden column` | Medium | docs | — | Says A–E; the rules are A–G. The guardrail now also checks rules C, F and G (B2-07). | Inaccurate. | Updated README:Pipeline and SANITIZATION_RULES §4. | fixed in this branch |
| B4-05 | `README.md:42` `**Validate:** schema checks, duplicate removal, and manual (including bilingual) review.` | Medium | docs | FIPPs (accuracy); SP 800-188 (document the process) | No code in the repository does schema checks or duplicate removal. | Overstates the safeguards. | Reworded to "Review: a person reads the outputs before they are committed, including a bilingual review of text fields." | fixed in this branch |
| B4-06 | `README.md:40` `fetch_raw_opendata.py pulls public datasets into raw/`; `SANITIZATION_RULES.md:62` `Raw data is pulled with scripts/fetch_raw_opendata.py ...` | Medium | docs | SP 800-188 (provenance) | The published tables come from raw files this script does not download (B3-12), and the script wrote outside `raw/` (B3-08, now fixed). | Provenance is overstated. | Reworded both; added a "Raw files used by process_data.py" table to SOURCES.md with the dataset IDs left for the owner to fill in. | fixed in this branch; needs owner (IDs) |
| B4-07 | `README.md:15` `Nothing in processed/ is published unless it ... is explicitly approved in .gitignore.` | Medium | docs | CSF ID.AM-07 | Was untrue for `processed/public/` (B1-03). | Inaccurate promise. | True now that the allowlist is file by file; wording names both folders. | fixed in this branch |
| B4-08 | `README.md:28-37` (repository table and dataset list) | Low | docs | — | The table left out `process_data.py`, `query_engine.py`, `SANITIZATION_RULES.md` and `CLAUDE.md`. The dataset list left out the NYPD animal-cruelty arrests table. | Incomplete map for reviewers. | Added. | fixed in this branch |
| B4-09 | `README.md:55` `A local model via Ollama is used offline for documentation summaries.` | Low | docs | AI RMF GOVERN 4.2 (transparency), MAP 1.1 | The local model also explains the data tables (`query_engine.py`). The default model is an "abliterated" community model (B3-04), and that was not disclosed. Cloud AI sessions (such as this audit) read the published files. | Incomplete AI disclosure. | README AI section now says all three. | fixed in this branch |
| B4-10 | `README.md:46` `NYC reports that **17 of 54** HRA domestic violence shelters accept pets ... (December 2025).`; `README.md:47` `The city's pets-in-shelter reporting law covers homeless shelters (DHS) only`; `SOURCES.md:30` `NY State legislation (S8035)`; `SOURCES.md:29` `HRA Local Law 83 DV exit reports` | Medium | compliance | FIPPs (data quality); needs verification | Key findings and legal-scope statements have no specific citation (title, date, link). New York bill numbers restart every two-year session, so "S8035" alone does not identify a bill. "Local Law 83" has no year. README:47 said there is "no public data", which is an absolute claim. | Unsupported or ambiguous claims weaken the project's credibility. | README:47 reworded to "We found no public data". Owner: add a citation for each key finding; add the session year to S8035 and the year to Local Law 83; confirm the scope of Local Law 97 of 2021. | fixed in this branch (wording); needs owner (citations) |
| B4-11 | `README.md:36` `Local Law 97 pets-in-shelter report` | Low | docs | — | No year given. "Local Law 97" is widely known as a different 2019 law. | Readers may confuse the two. | "Local Law 97 of 2021" (as in SOURCES.md:29). | fixed in this branch |
| B4-12 | `CLAUDE.md:18` `scripts/process_data.py and scripts/fetch_raw_opendata.py need local raw data.` | Info | docs | — | The fetch script needs internet access, not raw data. CLAUDE.md does not mention `docs/audit/` or the missing standards documents. | Minor. | Owner's governance file, so it was not edited. Suggested wording: "...needs local raw data; fetch_raw_opendata.py needs access to the portal." | needs owner |
| B4-13 | `DEV_LOG.md:15` `Migrated away from standard filtered models to fully unhindered, abliterated weights ... without false safety refusals.` | Low | ethics | AI RMF GOVERN 6.1 | Historical note that documents the B3-04 choice without its risks. | See B3-04. | Keep as history; record the risk decision (B3-04). | needs owner |
| B4-14 | `DEV_LOG.md:17` `Re-verified local data segregation protocols ...`; `DEV_LOG.md:21` `... shelter policies, and pet accommodations per zip code.` | Low | docs | — | The 2026-08-24 claim was contradicted by the 2026-09-28 incident. The scope "per zip code" for shelter pet accommodations conflicts with rule E (borough only). | Old statements can mislead. | New 2026-09-29 entry notes that the ZIP-level scope is superseded; history entries left unchanged. | fixed in this branch |
| B4-15 | `README.md:69-79` (Español) | Low | Spanish | CLAUDE.md:14 | The summary left out small-count hiding, borough-only demographics, rules enforced in code, and the AI disclosure. | Spanish readers got fewer safety facts than English readers. | Added four short bullets and an AI paragraph in neutral Spanish, using *condado* (*borough*), the term New York City uses in Spanish. Gendered "la autora" avoided. | fixed in this branch |
| B4-16 | `README.md:65` author line | Info | privacy | — | The owner's name is published by choice. Commit metadata uses a no-reply email (B1). | — | No change. | no change |

---

## Batch 5 — Published data, part 1 (`processed/public/`, all files except contracts)

Row numbers in batches 5 and 6 are line numbers in the CSV file (the header is line 1).

Scope: every row and column of the 7 aggregate CSVs (22,070 data rows) and every line of `SANITIZATION_LOG.md`.
All checks were done with Python on the published files. **No suppressed value was recovered or written down**;
only counts of how many could be recovered.

**Columns and checks per file**

| File | Rows | Columns | Forbidden / quasi-identifying columns | Visible counts under 5 | Flag consistent | Rows and hidden cells match log |
|---|---|---|---|---|---|---|
| `animal_abuse_311_by_zip_year.csv` | 5,607 | year, borough, zip, problem_detail, count, suppressed | none (ZIP: see B5-02) | 0 | yes | yes (5,607 / 2,752) |
| `animal_abuse_311_by_precinct_year.csv` | 564 | year, borough, precinct, count, suppressed | none | 0 | yes | yes (564 / 13) |
| `animal_related_311_by_community_board_year.csv` | 2,330 | year, borough, community_board, agency, complaint_type, count, suppressed | none | 0 | yes | yes (2,330 / 1,297) |
| `nypd_arrests_by_precinct_offense_year.csv` | 4,254 | year, borough, precinct, offense, law_category, animal_crime, count, suppressed | none | 0 | yes | yes (4,254 / 1,350) |
| `nypd_animal_crime_arrests_by_borough_year.csv` | 12 | year, borough, offense_detail, count, suppressed | none | 0 | yes | yes (12 / 7) |
| `nypd_arrests_demographics_by_borough_year.csv` | 7,049 | year, borough, offense, age_group, sex, race, count, suppressed | none; demographics by borough only (rule G met) | 0 | yes | yes (7,049 / 3,456) |
| `facilities_by_district_type.csv` | 2,254 | borough, community_district, facility_group, facility_subgroup, facility_type, dv_or_shelter_related, count, total_capacity, suppressed | none | 0 | yes; capacity blank on every suppressed row | yes (2,254 / 1,936) |

Other checks that passed: no value anywhere holds a date with a time of day; every year is a 4-digit year
(311: 2020–2026; arrests: 2025 only); every ZIP is in New York City's range 10000–11699; every 311 precinct
is a real NYPD precinct; the 12 rows with a DV/shelter flag have no community district (rule E met in the
current file); rows-in totals in the log agree with visible sums plus suppressed cells (for example
precinct file: 51,494 visible + 13 hidden cells = 51,516 raw rows, so the hidden cells sum to 22).

**Complementary disclosure: measured (follows up B2-08).** For every group that appears in two tables
(311: year × borough in the ZIP and precinct tables; arrests: borough × offense in the precinct and
demographics tables), the audit checked whether one table's exact total lets someone solve the other table's
hidden cells. Result: **0 of 2,752 + 13 + 1,350 + 3,456 hidden cells can be pinned to an exact value**. No group
has a single hidden cell, and none has hidden cells forced to all-1 or all-4. For animal-cruelty arrests, the
precinct rows (53, all hidden) never reach the borough upper bound, so no borough value is pinned. The log's
exact totals do reveal the **sum** of hidden cells per file (for example 7 hidden animal-crime cells sum to 16).
This narrows the values but does not identify any single one. The protection holds today by chance, not by
design: the next data refresh could produce a solvable cell (B2-08 stays open).

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| B5-01 | `facilities_by_district_type.csv`: 276 rows at community-district level (example rows 3, 20, 59, 194, 327, 1566) | Medium | privacy | Rule E; SP 800-188 (geographic granularity) | Residential, crisis and shelter-adjacent facility types are published by community district without the shelter flag: Family Justice Center (5 rows), crisis/respite beds, drop-in centers, supported housing and SRO residences, rapid re-housing, community residences, nursing homes. 24 of these rows show a visible count. | The old keyword list (B2-02) missed them. Family Justice Centers are public walk-in sites, not confidential shelters, but respite beds and supported residences are places where people live. | The B2-02 fix flags all 276 (tested pattern), so they move to borough level after a re-run. | fixed in this branch; needs local run |
| B5-02 | `animal_abuse_311_by_zip_year.csv` rows [withheld] | Medium | privacy | Rule B; SP 800-188 (geographic granularity) | 29 rows use ZIP codes that belong to a single building or institution (office towers, a federal building, an airport). 28 are suppressed; row [withheld] shows a visible count. | For these ZIPs, a "ZIP-level" row is really a building-level row. The buildings are not residences, so survivor risk is low, but rule B's purpose (no address-level geography) is not met. | Needs owner decision (B2-09): in `process_data.py`, map ZIPs outside a list of residential ZIP Code Tabulation Areas to "Other ZIP" before grouping. | needs owner |
| B5-03 | `animal_abuse_311_by_zip_year.csv`: 28 of 200 ZIPs have every row suppressed | Low | privacy | SP 800-188 | For these ZIPs, every published row means "1 to 4 reports", so the table still shows *that* reports happened there each year. | Presence of a report is itself information in very small areas. | Covered by the B2-09 / B5-02 fix (roll small ZIPs into "Other"). | needs owner |
| B5-04 | `nypd_arrests_by_precinct_offense_year.csv`, 53 rows where `animal_crime` is True (all suppressed) | Low | privacy | SP 800-188 | Every precinct-level animal-crime row is hidden, as the docs say, but the rows still show which precincts had 1 to 4 animal-cruelty arrests of a given offense type. | Low risk: it concerns the arrested person, not a survivor. It does repeat what the borough table already says. | Owner option: drop the `animal_crime` column from the precinct table, since the borough table already covers it. | needs owner |
| B5-05 | `facilities_by_district_type.csv` rows 479 and 1691 (`total_capacity` = 0 on DV/victim services at borough level); 309 rows with capacity 0 | Low | correctness | FIPPs (data quality) | Capacity shows 0 where it was not reported (B2-11). | Reads as "no capacity". | Fixed in code (blank instead of 0). | fixed in this branch; needs local run |
| B5-06 | `nypd_arrests_by_precinct_offense_year.csv` rows 4011–4061 (precinct 116) | Info | correctness | — | Precinct 116 is a newer NYPD precinct in Queens, so the data has 78 precincts. Any lookup table with 77 precincts is out of date. The README glossary was corrected. | — | — | fixed in this branch (README) |
| B5-07 | `animal_related_311_by_community_board_year.csv` | Info | correctness | — | Confirms B2-01 and B3-13: large non-animal complaint types are included, and totals drop sharply from 2021 to 2022. | See B2-01. | Re-run after the B2-01 fix. | needs local run |
| B5-08 | `SANITIZATION_LOG.md:5-13` | Info | privacy | SP 800-188 | Exact rows-in totals let a reader compute the sum of hidden cells per file (see above). | See B2-08. | Owner option: keep exact totals in a local log only. | needs owner |

---

## Batch 6 — Published data, part 2: `city_contract_awards.csv` and the approved `processed/` files

### 6a. `processed/public/city_contract_awards.csv` (53,447 data rows, 13 columns)

**Method.** The file was read in 11 chunks of 5,000 rows, with a checkpoint after each. For every chunk: (1) automated
detectors ran on every title and every vendor name (street addresses, phone numbers, emails and links, bed/unit counts,
residence and shelter words, person titles such as "Dr."); (2) every unique title flagged by a detector was read by
hand; (3) every unique title from social-service agencies that would still be visible after the fixes was read by hand
(about 9,900 unique titles); (4) vendor names on withheld rows were read. Whenever a miss was found, the rule in
`process_data.py` was widened and the chunk was re-checked. **No site name, address or personal name is written in
this report; rows are given by CSV line number.**

Checks that passed: columns are as documented; the 1,627 rows withheld today have no `requestid` or `pin`; the 707
"[address removed]" markers match the log; no phone number, email or link appears in any title or vendor name (the
one phone-shaped value found in batch 1 is a contract PIN); no date carries a time of day.

**Effect of the fixes (after the owner re-runs `process_data.py`).** Titles withheld: 1,627 → **5,585** (3,958 more).
Newly withheld per chunk: 1: 382 · 2: 398 · 3: 534 · 4: 567 · 5: 373 · 6: 301 · 7: 296 · 8: 485 · 9: 220 · 10: 303 · 11: 99.
Visible titles whose remaining address is now redacted: 70. Vendor names withheld because they name a site: 409.
Rows whose notice IDs are now blanked: 3,989. Amount, agency, category and dates stay for every row (rule D).

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| **B6-01** | rows [withheld] (HRA human-services contracts) | **Critical** | privacy | Rule E; VAWA/FVPSA confidentiality principles (shelter location); SP 800-188; NIST PF Protect-P | Visible titles of the form "‹DV provider› Renewal: ‹program name›" or "Renewal: ‹name› House". The vendors are domestic-violence shelter providers, and the program names appear to be **names of DV residential programs**. The rule-E filter only looked for words like "shelter" or "domestic violence", so these passed. | A DV residence's program name is a search term that can lead to its location. This is the exact harm the project exists to prevent. | **Make the file private until regenerated** (remove `city_contract_awards.csv` from the `.gitignore` allowlist and the index; the repository is already private). Fixed in code: (1) any vendor with a withheld DV contract is treated as a DV provider, and all its client-service titles at social-service agencies are withheld and labeled "Client services by a DV provider (title withheld)"; (2) at social-service agencies, titles naming a place (house, hall, residence, haven, heights, facility, and similar) are withheld. After the re-run, rewrite history for this file too (see B1-01), because every earlier version is in git. | rule fixed and file made private in this branch (untracked, removed from allowlist); needs owner (history rewrite); needs local run |
| **B6-02** | rows [withheld] (named women's and family shelter sites); [withheld] (named men's shelter); [withheld] ("DHS services at/for ‹site›" under HRA) | High | privacy | Rule E; SP 800-188 | Shelter contracts filed under another agency, titled "DHS SERVICES FOR/AT ‹site›", "‹name› Mens Center", or "‹name› Women's Facility". One title has a control character where the apostrophe should be, which broke keyword matching. | Names homeless-shelter sites, including women's and family sites where DV survivors are often placed. | Fixed: "DHS services/program", "men's center/shelter", "Tier 11" (typo for Tier II), "houses", "facility"; control characters are normalized before matching (351 titles and 57 vendor names contain them). | fixed in this branch; needs local run |
| B6-03 | chunk 2 "City Sanctuary facility …" titles (for example rows [withheld]) and "Services at FWC/SA/AF ‹site›" titles in chunk 1 (for example [withheld]) | High | privacy | Rule E | DHS family and adult shelter contracts use words the filter did not know: "City Sanctuary facility", "FWC" (families with children), "SA"/"AF" site codes, and "‹site› K 2025" codes. Titles give hotel or site names, ZIP codes, unit counts, and in some cases street intersections or house numbers. | Family-shelter locations; families fleeing DV are often placed in these. | Fixed: all DHS client-service and construction titles are withheld; "sanctuary", "FWC", "adult famil…", "families with children", unit counts ("49 units", "102U"), DHS site codes and ZIP codes at social-service agencies are withheld. | fixed in this branch; needs local run |
| B6-04 | named SRO, supportive, congregate, senior and HASA residences, Family Living Centers and Master Leasing sites across chunks 1–9 (for example rows [withheld]) | High | privacy | Rule E (the rule covers any "specific shelter or residence") | Visible titles name specific residential buildings, often with unit counts or ZIP codes left after address removal. | People housed there include formerly homeless people and DV survivors; a named residence is a location. | Fixed: SRO, single room, supportive/supported/congregate housing, senior/affordable/permanent housing, tenant services, HDFC / housing development fund, HSG, HRO, HOPWA, PLWA, Family Living Center/FLC, master leasing, annex, armory. | fixed in this branch; needs local run |
| B6-05 | vendor names on withheld rows (409 rows, 211 distinct vendors) | High | privacy | Rule E over rule D (SANITIZATION_RULES.md §1 "the rule wins") | On withheld rows the vendor is often the building itself: a company named "‹house number› ‹street› HDFC", "‹name› House", "‹name› Residence", or even a vendor field that names a shelter. Withholding the title does not help if the vendor name gives the site (confirms B2-03 with data). | Same as B6-04. | Fixed: on withheld rows, vendor names with a residence or site word, an address, or a leading house number become "[vendor withheld: names a site]". Some multi-site organizations with "House" in their name are also withheld (over-withholding, safe side). Owner to review the vendor list after the re-run. | fixed in this branch; needs owner; needs local run |
| B6-06 | 70 visible titles, mostly HPD emergency demolitions (for example rows [withheld]) | Medium | privacy | Rule B | Street addresses of private buildings survived redaction because the pattern did not know "Av", lettered avenues ("Avenue P", "Av T"), "Ct", "Turnpike", "Broadway", number lists ("865, 867 … &"), or "+ Gar" joins. | Rule B says no street addresses. These are mostly private homes under emergency demolition orders. | Fixed (B2-06 extended). About 8 matches are harmless over-redactions of public places, for example "1 at ‹park›". Three forms remain that no pattern catches: a misspelled suffix (row [withheld]), "‹number› Boardwalk W" (row [withheld]), and a compact "‹number›W‹number›ST" (row [withheld]). | fixed in this branch (except 3 rows: needs owner) |
| B6-07 | rows [withheld] | Low | privacy | Rule E | Building-work titles at DHS/HRA name a shelter building (for example an armory or a named DHS facility). Most are large, publicly known shelters. | Low added risk, but still site names. | Rows at DHS are covered by the DHS category rule; HRA rows [withheld] and DHS row [withheld] (not client services) need a manual check. | needs owner |
| B6-08 | rows [withheld]; vendor names across the file | Low | privacy | Rule A vs rule D | One title is a person's name plus job title. Some vendors are individuals (sole proprietors). | Rule A removes names; rule D keeps vendors. The two rules conflict for individual vendors. | Owner decision: document that individual vendor names are kept as public accountability data, or replace individual names with "Individual contractor". Remove the name from row [withheld]'s title. | needs owner |
| B6-09 | row [withheld] and similar | Low | correctness | — | "D.V." with dots was not recognized as DV, so the DV flag was False. | Undercounts DV-related awards. | Fixed: `\bD\.V\.` added. | fixed in this branch; needs local run |
| B6-10 | `city_contract_awards.csv`, all rows | Info | privacy | SP 800-188 (utility vs risk) | The fixes withhold 10.4% of titles and 0.8% of vendor names. Amount, agency, category, selection method and dates are kept for every row. | Accountability detail is reduced for residential contracts only. | Owner may re-examine over-withheld generic titles after the re-run, but should not loosen the DV rules. | needs owner |

### 6b. Approved files in `processed/` (named in `.gitignore`)

These five files are **not produced by `process_data.py`**, so none of the automated checks apply to them.

| File | Rows | Columns | Result |
|---|---|---|---|
| `endgbv_fact_sheet_clean_base.csv` | 333 | year, category, 5 borough columns (two with trailing spaces), citywide | Aggregate. See B6-11. |
| `equity_nyc_clean_base.csv` | 24,325 | indicator_id, indicator_name, domain, agency_name, dimension_category, dimension, industry, interval, period, unit, value | Aggregate; no identifiers. See B6-12. |
| `hra_dv_partners_clean_base.csv` | 9 | provider, hotline #, borough | Organizations only. See B6-13. |
| `pets_in_shelter_clean_base.csv` | 14 | 24 count columns by year/quarter | Aggregate. See B6-14, B6-15. |
| `ranger_animal_rescues_clean_base.csv` | 8,990 | 20 | **Row-level. See B1-01 (Critical) and B1-02.** |

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| B6-11 | `endgbv_fact_sheet_clean_base.csv` rows 23, 36, 47, 56, 67, 80, 93, 119, 132, 145, 159, 160, 172, 185, 199, 200, 217, 218, 233, 234, 252, 253, 265, 266, 288, 289, 311, 312 | Medium | privacy | Rule F; SP 800-188 | 45 cells show 1 to 4 DV, IPV or family homicides for one borough in one year (categories DV_Homicides, IPV_Homicides, FAM_Homicides). | Rule F says any count under 5 is hidden. A single homicide in one borough-year can be matched to news coverage, identifying the victim's family. The figures come from an official city fact sheet, which lowers but does not remove the concern. | Suppress borough cells under 5 (keep citywide totals), or document a written exception for official published totals. Also fix column names `queens ` / `staten island ` (trailing spaces) and category typos (`DV_ HotlineC`, `IPV_Homicides_`, `FJC_Chidlren…`). Do not edit by hand: rebuild with a script. | needs owner; needs local run |
| B6-12 | `equity_nyc_clean_base.csv`, 707 count rows with value 1–4, including Family Justice Center and ENDGBV Civil Legal Service participants by gender and sexual orientation (for example rows [withheld]) | Medium | privacy | Rule F; SP 800-188; VAWA/FVPSA principles (survivor data) | Counts of 1 to 4 people. Most (404) are counts of city contracts to minority- and women-owned businesses (not people). But about 300 describe people, including **DV survivors in small subgroups** (for example Family Justice Center participants by sexual orientation) and youth in detention or residential care. | Citywide and one dimension at a time, so the risk is low, but these are the smallest and most vulnerable groups, and rule F has no exception. | Suppress count-unit values under 5 when rebuilding the file (keep percentages and rates). | needs owner; needs local run |
| B6-13 | `hra_dv_partners_clean_base.csv` rows 4, 5 (phone numbers with an extension) | Low | privacy | Rule A | The file's purpose is public DV hotlines, which help survivors. Two numbers include an extension that may reach one staff member. The column name `hotline #` would be blocked by the new guardrail if the file went through the sanitizer. | Rule A removes phone numbers and staff contact details (DEV_LOG.md:4 mentions staff contacts as an earlier incident). | Owner: confirm each number is a published public intake line; drop extensions that reach one person; record the exception ("public DV hotlines are published on purpose") in SANITIZATION_RULES.md; re-check the numbers each year. | needs owner |
| B6-14 | `pets_in_shelter_clean_base.csv`, 85 of 294 count cells | Medium | privacy | Rule F | Quarterly counts of 1 to 4 shelter applicants with pets, by borough of entry, pet type and outcome. | Small counts of homeless applicants with pets per quarter and borough; rule F applies. | Suppress cells under 5 when rebuilding; publish annual totals if quarters are too small. | needs owner; needs local run |
| B6-15 | `pets_in_shelter_clean_base.csv` rows 7, 8, 9, 10 | Medium | correctness | FIPPs (data quality) | Rows 8 (2024 Q3) and 10 (2025 Q1) are identical in every column, including total applicants. Rows 7 (2024 Q2) and 9 (2024 Q4) are identical except for total applicants. This looks like a copy error when the PDF reports were typed in. | Any trend in pets-in-shelter numbers is wrong if quarters were duplicated. README:46-47 findings rely on this source. | Owner: re-check the four quarters against the Local Law 97 of 2021 reports. | needs owner |

---

## Batch 7 — `obsidian_vault_data/` tracked files

Files: `dataset_audit_311_pets.md` (24 lines) and `dataset_audit_nypd_arrests.md` (28 lines), as tracked on `main`.
Line numbers below refer to the files as they were before this branch changed them.

**Privacy check (same as batch 5).** Neither file contains an address, map point, exact date or time, record number,
contact detail, personal or shelter name, or any count. No finding for personal data. The problems are accuracy,
wording that invites unsafe or speculative analysis, and reading level.

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| B7-01 | `dataset_audit_nypd_arrests.md:9,10,16` | Medium | Docs accuracy / privacy by design | SP 800-122 (PII minimization); NIST PF CM-P; project rules A–C | Describes the processed layer as holding `ARREST_KEY` ("Unique static identifier for each individual arrest event"), `ARREST_DATE` ("Exact timestamp") and `X_COORD_CD` / `Y_COORD_CD` ("spatial projections for GIS mapping and spatial joins"). The published files hold none of these; they are yearly counts. | A reader or local AI helper is told that record keys, exact dates and coordinates are part of the project's data and are meant for spatial joins. That contradicts rules A–C and invites re-identification work. | Describe only the published columns; state that keys, dates and map points are never published. | fixed in this branch |
| B7-02 | `dataset_audit_311_pets.md:9,10,12` | Medium | Docs accuracy / privacy by design | SP 800-122; NIST PF CM-P; rules A–C | Lists `UNIQUE_KEY`, `CREATED_DATE` / `CLOSED_DATE` and "`INCIDENT_ZIP` / `INCIDENCE_ADDRESS`" ("Geographic localization features") as the schema. None of these are published; the address field is a forbidden column. | Same as B7-01. | Same as B7-01. | fixed in this branch |
| B7-03 | `dataset_audit_311_pets.md:4,5,22`; `dataset_audit_nypd_arrests.md:4,5,28` | Low | Docs accuracy | FIPPs (data quality, transparency) | Names files that do not exist in the pipeline (`311_sanitized.csv`, `nyc_311_animals_clean_base.csv`, `pets_shelter_sanitized.csv`, `nypd_arrests_sanitized.csv`) and a folder `/data/processed/` that does not exist (the folder is `processed/`). | Lineage cannot be followed; a reader may think more data is published than is. | Name the real raw sources (local only), the script, and the real published files. | fixed in this branch |
| B7-04 | `dataset_audit_nypd_arrests.md:5` | Low | Docs accuracy | FIPPs (data quality) | "cleaned via automated script (`process_data.py`) to strip trailing whitespace, remove exact duplicates, and enforce strict string typing." `process_data.py` has no duplicate removal or whitespace stripping of arrest rows; it counts rows by year and area. | Overstates the cleaning done; users may assume duplicates were removed. | Say what the script does: counts rows and writes totals, with small counts hidden. | fixed in this branch |
| B7-05 | `dataset_audit_311_pets.md:13` | Low | Docs accuracy | FIPPs (data quality) | Lists "`SHELTER_CAPACITY` / `PET_ACCOMMODATION_FLAG`". No such columns exist; `pets_in_shelter_clean_base.csv` holds quarterly applicant counts by borough of entry. | Misdescribes the pets-in-shelter data. | Describe the file as it is. | fixed in this branch |
| B7-06 | `dataset_audit_311_pets.md:16,23`; `dataset_audit_nypd_arrests.md:51` | Medium | AI trustworthiness / speculation | NIST AI RMF (Valid & Reliable, MEASURE 2.x; GOVERN 1.x); CLAUDE.md "data speaks for itself" | Tells local models to give causes that the data cannot show: low 311 counts "often indicate a lack of accessible pet-friendly shelter resources, forcing victims to stay in dangerous environments"; an "*artificial zero* in crisis reporting for zip codes lacking pet-friendly infrastructure"; and "low arrest counts in a specific ZIP code" (arrests are not published by ZIP). | Prompts that assert causes make the AI state unsupported conclusions about places and people. That conflicts with "code computes, AI explains" and the query engine's own rules. | Replace with rules: use only published numbers; do not say why a count is high or low; a blank means 1–4; never try to locate anyone. | fixed in this branch |
| B7-07 | `dataset_audit_311_pets.md:24` | Medium | Aggregation risk | SP 800-188 (linkage); NIST PF CT-P; rule G | "Always evaluate pet shelter flags alongside HRA partner locations to identify whether a borough has multi-modal crisis support"; `dataset_audit_nypd_arrests.md:53` talks about reverse-geocoding "missing spatial coordinates". | Instructs the AI to link datasets by place and discusses reverse-geocoding. That is the kind of linkage the sanitization rules are meant to prevent. | Remove; add an explicit "never try to find, guess, or map a person, home, or shelter" rule. | fixed in this branch |
| B7-08 | `dataset_audit_nypd_arrests.md:44` | Low | Speculation about an agency | CLAUDE.md "do not speculate about intent" | "hyper-local geocoding ... may be generalized or offset in municipal public releases" states an agency practice without a source. | Unsourced claim about how an agency handles data. | Remove; describe only this project's own rules. | fixed in this branch |
| B7-09 | both files, whole text | Low | Plain language | Plain Writing Act principles (adopted voluntarily); owner goal of ~8th grade | Estimated Flesch-Kincaid grade 12.4 and 12.2 ("multi-modal crisis support", "spatial-temporal crime patterns"). | Hard for the intended audience. | Rewrite in short sentences. After rewrite: about grade 4–5 by the same estimate. | fixed in this branch |
| B7-10 | `dataset_audit_nypd_arrests.md` (new text) | Info | Docs accuracy | — | Checked against current data: arrests files cover 2025 only; `law_category` has F, M, V plus a few rows with I, 9 or blank. Both are now stated. 311 files cover 2020–2026. | Keeps the note true to the published data. | — | fixed in this branch |
| B7-11 | `dataset_audit_311_pets.md:24` | Info | Hygiene | — | File had no final newline. | Cosmetic. | Added. | fixed in this branch |

**Carried from batch 6 (committed with this batch).** `scripts/process_data.py` name rule narrowed so aggregate columns
such as `agency_name` and `indicator_name` pass, while person and site name columns (`name`, `facname`, `first name`,
`park_name`, `shelter name`, `street name`) are still blocked. Checked by running the pattern on those names.

---

## Batch 8 — Compliance matrix, severity counts, top risks, fix list

### 8a. New findings from the cross-check

| ID | Where | Severity | Category | Standard affected | What is wrong | Why it matters | Recommended fix | Status |
|---|---|---|---|---|---|---|---|---|
| B8-01 | repository root (no `SECURITY.md`; README `## Author` section, README.md:86-87, gives a name but no contact route) | Medium | Governance / incident response | CSF 2.0 GV.RR, RS.CO; NIST PF GV-P, CM-P; FIPPs (individual participation, redress) | There is no way for a survivor, advocate, or researcher to report privately that a published file exposes someone. | A takedown request would have to be made in public (an issue) or not at all. | Owner adds `SECURITY.md` with a private reporting route (for example GitHub private vulnerability reporting) and a short takedown promise (make the file private first, then fix). No contact is invented here. | needs owner |
| B8-02 | `docs/SANITIZATION_RULES.md:72` (`## 7. Review process`) | Low | Incident response | CSF 2.0 RS.MA, RS.MI, RC.RP | The review process covers publishing, not what to do after a leak (make private, rewrite history, ask GitHub to purge cached views, re-check forks). B1-10 shows this has already been needed once. | Without written steps, a leak takes longer to contain. | Add an "If something leaks" list to section 7. | needs owner |

### 8b. Severity counts (all batches, 95 findings)

| Severity | Count | IDs (Critical and High) |
|---|---|---|
| **Critical** | 2 | B1-01, B6-01 |
| **High** | 12 | B1-02, B2-01, B2-02, B2-03, B2-08, B3-01, B4-01, B4-02, B6-02, B6-03, B6-04, B6-05 |
| Medium | 36 | — |
| Low | 31 | — |
| Info | 14 | — |

By status (a finding can have more than one): fixed in this branch, fully or partly: 59 · needs owner: 37 · needs local run: 20 · no change needed: 4.

### 8c. Compliance matrix

**Applicability.** This is a private individual's research project that publishes public data. It is not a federal
agency, and nothing in the repository says it receives VAWA or FVPSA funds. So most of the standards below are
**adopted voluntarily** as good practice, not required by law. The "applies?" column is a plain reading for planning,
**not legal advice**; the owner should confirm it with a qualified advisor.

Status: **Met** · **Partly met** · **Gap**. Evidence is file:line on this branch.

| Standard | Applies? | Status | Evidence (file:line) | Main gaps (finding IDs) |
|---|---|---|---|---|
| **NIST Privacy Framework 1.0** (Identify-P, Govern-P, Control-P, Communicate-P, Protect-P) | Adopted voluntarily | Partly met | Threat model `docs/SANITIZATION_RULES.md:12-16`; data layers `:18-25`; guardrail `scripts/process_data.py:73-85`; allowlist `.gitignore:24-44`; public notice `README.md:10-26` | Row-level file published (B1-01); no standards doc (B4-01); no private reporting route (B8-01) |
| **NIST SP 800-188** (de-identifying government datasets) | Adopted voluntarily | Partly met | Small-cell suppression `process_data.py:32,64-71`; year-only time `SANITIZATION_RULES.md:32`; geography limits `:31`; demographics rule G `:36`; demographics rule `process_data.py:47-48,78-80`; limitations stated `SANITIZATION_RULES.md:60-70` | Primary suppression only (B2-08); single-building ZIPs (B2-09, B5-02); small counts in approved files not checked by code (B6-11, B6-12, B6-14); linkage of withheld contract rows (B2-17) |
| **NIST SP 800-122** (protecting PII) | Adopted voluntarily | Partly met | FORBIDDEN column list `process_data.py:35-45`; date-time value check `:50,81-83`; record IDs blanked `:308` | Ranger file holds exact times and 311/ACC record numbers (B1-01); possible individual names (B1-02); vendor names that are addresses (B2-03, B6-05, fixed pending local run) |
| **NIST CSF 2.0** (Govern, Identify, Protect, Detect, Respond, Recover) | Adopted voluntarily | Partly met | Allowlist and secret patterns `.gitignore:5-9,24-44,50+`; cloud-model block `scripts/query_engine.py:198-200`; fetch timeout `scripts/fetch_raw_opendata.py:102` | `main` not protected (B1-09); old commits may still be reachable (B1-10); no incident or takedown steps (B8-01, B8-02) |
| **NIST AI RMF 1.0** (Govern, Map, Measure, Manage) | Adopted voluntarily | Partly met | Local-only model `query_engine.py:29-31,198-200`; "code computes" prompt `:33` onward; suppressed cells shown as ranges `:57-63`; AI disclosure `README.md:65-71` and Spanish `:103` | Default "abliterated" model with no pinned digest (B3-04); vault notes told models to infer causes (B7-06, fixed) |
| **Privacy Act of 1974 / FIPPs** | Privacy Act: does not apply (federal agencies only). FIPPs: adopted voluntarily | Partly met | Transparency `README.md:10-26`; purpose `README.md:5-8`; minimization `SANITIZATION_RULES.md:27-36`; data quality notes `:60-70` | No redress route (B8-01); unsourced key findings (B4-10); duplicated quarters in pets data (B6-15) |
| **VAWA confidentiality** (34 U.S.C. 12291(b)(2)) | Applies to grantees; the project does not appear to be one. Principles adopted voluntarily | **Gap until fixed** | Shelter rule E `SANITIZATION_RULES.md:34`; shelter filters `process_data.py:234-260`; withheld titles `:302` | **Contract titles name DV residential programs (B6-01, Critical)**; shelter sites named in other titles and vendors (B6-02 to B6-05) |
| **FVPSA confidentiality** (42 U.S.C. 10406(c)(5)), including shelter address confidentiality | Same as VAWA | **Gap until fixed** | Same as VAWA | Same as VAWA (B6-01 to B6-05); facility types by district (B5-01) |
| **New York State law** (for example: address confidentiality of DV residential programs in the Social Services Law; the Address Confidentiality Program; the SHIELD Act on private information) | Owner to verify with an advisor. The SHIELD Act's "private information" (for example SSNs, account numbers, login credentials) is not in the repo | Partly met | No credentials or account data (batch 1 secret scan, AUDIT_REPORT.md:34); shelter locations kept to borough `SANITIZATION_RULES.md:34` | Same shelter-naming risk as VAWA/FVPSA (B6-01); legal-scope statements need citations (B4-10) |
| **Project rules** (`CLAUDE.md`, rules A–G) | Required by the owner | Partly met | Rules `SANITIZATION_RULES.md:27-36`; guardrail `process_data.py:73-85`; one README with Spanish section `README.md:91` | Ranger file breaks rules A and C (B1-01); contracts break rule E (B6-01); approved `processed/` files are not checked by code (B6-11 to B6-14) |

### 8d. Top risks

1. **Contract titles that name DV residential programs are public now** (B6-01, Critical). They are also in every earlier commit.
2. **A row-level file with exact times and record numbers is public now** (B1-01, Critical). It is in every commit, and its `rehabilitator` column may name individuals (B1-02).
3. **Hidden counts can be narrowed** because the same records appear in several tables and the log gives exact totals (B2-08).
4. **Very small areas:** single-building ZIP codes and facility types by district (B2-09, B5-01, B5-02).
5. **Unchecked files:** the approved `processed/` files skip the automated guardrail and include counts of 1 to 4 (B6-11, B6-12, B6-14).
6. **Process:** `main` is unprotected, there is no private reporting route, and old commits may still be cached (B1-09, B8-01, B1-10).

### 8e. Prioritized fix list (owner)

| # | Action | Findings | Type |
|---|---|---|---|
| 1 | Make `processed/public/city_contract_awards.csv` and `processed/ranger_animal_rescues_clean_base.csv` private now: remove their lines from `.gitignore` and run `git rm --cached` on both, then commit. | B6-01, B1-01, B1-02 | needs owner |
| 2 | Merge this branch, then run `python scripts/process_data.py` locally and review the new `SANITIZATION_LOG.md` (withheld titles should go from 1,627 to about 5,585). Re-publish contracts only after a manual check. | B2-01..B2-06, B6-02..B6-06, B5-01 | needs local run |
| 3 | Rewrite history to remove the old contract and ranger files (for example `git filter-repo --path <file> --invert-paths`), force-push, and ask GitHub Support to purge cached views. Check for forks and clones. | B1-01, B6-01, B1-10 | needs owner |
| 4 | Protect `main` (require a pull request; block force-push except for the one cleanup). | B1-09 | needs owner |
| 5 | Decide on complementary suppression and single-building ZIPs. | B2-08, B2-09, B5-02 | needs owner |
| 6 | Suppress or document counts of 1 to 4 in the approved `processed/` files. | B6-11, B6-12, B6-14 | needs owner; needs local run |
| 7 | Add `SECURITY.md` with a private reporting and takedown route; add leak steps to the rules doc. | B8-01, B8-02 | needs owner |
| 8 | Write `docs/STANDARDS_AND_ETHICS.md` (standards, what applies, what is voluntary) or remove references to it. | B4-01 | needs owner |
| 9 | Choose and pin the default local model; record why. | B3-04 | needs owner |
| 10 | Add citations for the key findings and legal-scope statements; check the duplicated pets-in-shelter quarters. | B4-10, B6-15 | needs owner |

---

# Round 2 (2026-09-30, branch `audit/line-by-line` recreated from `data/web-sources-fetch`)

**Scope.** Round 1 (batches 1–8 above, 95 findings) read every line and was merged in PR #2. Round 2 does not
redo that work. It (a) audits in full every line added or changed since round 1 began, including round 1's own
fixes, which no independent reviewer had checked yet; (b) re-checks every open round-1 finding against the
current files; and (c) adds the checks this run's instructions ask for that round 1 did not have. IDs are `R2-B<n>-<nn>`.

`docs/STANDARDS_AND_ETHICS.md` and `docs/AGGREGATION_RISK.md` were added to `main` by the owner on 2026-09-30 and
merged into this branch. B4-01 is resolved. Both docs are re-checked in "Round 2 — B4 addendum" below, and
`STANDARDS_AND_ETHICS.md` is now the source of truth for which standards apply.

**Review rule.** Severity: **Critical** (could expose personal data, a location or a secret) > High > Medium >
Low > Info. Reviews with more than 25 findings list the top 25; the rest go to `docs/audit/REVIEW_OVERFLOW.md`.

## Round 2 — B1 Repo hygiene (NIST CSF 2.0)

**Checks run.**
- Every blob in every commit on every branch (40 commits): secret and key formats, email addresses,
  NYC-range coordinates, date-plus-time values and phone-number shapes.
- Commit author and committer emails.
- The `.gitignore` diff since round 1.
- `git ls-files`.
- Remote branches.

| ID | Where | Severity | Category | Standard | Problem | Why it matters | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| R2-B1-01 | git history: every commit before `5bcf4fd` (files `processed/ranger_animal_rescues_clean_base.csv` and `processed/public/city_contract_awards.csv`) | **Critical** | privacy | Rules A, C, E; SP 800-122; VAWA/FVPSA principles | Round-1 findings B1-01 and B6-01 are fixed on `main` (the files are untracked since PR #2), but both files are still in history. The scan finds about 18,000 exact date-and-time values in the ranger file's old versions. | Anyone with read access can check out an old commit and read exact times, record numbers and contract titles that name DV residential programs. | Owner rewrites history (`git filter-repo --invert-paths` for both paths), force-pushes, asks GitHub to purge cached views, and checks forks and clones. Keep the repository private until then. | history rewritten 2026-11-06 (DEV_LOG); GitHub Support purge of pull-request refs and cached views: needs owner |
| R2-B1-02 | remote branches | Low | governance | CSF 2.0 PR.PS-01 | The remote has `main` plus `findings-batch-20260929` (3 unmerged commits, 12 files: findings documents, a policy analysis and `scripts/reconcile_ll97.py`), `data/web-sources-fetch` (PR #3) and `audit/line-by-line` (this audit). The first is outside this run's scope and **has not been audited**. | Unreviewed text could make legal or intent claims, or name sites, if merged. | Owner reviews it, or asks for an audit, before merging. | needs owner |
| R2-B1-03 | `findings-batch-20260929:docs/SANITIZATION_EXAMPLE.md` lines 37–38 | Info | privacy | Rule C | Two date-and-time values match the scan. The file states that every value is invented, and the values are synthetic. | No real record. | None. | no change |
| R2-B1-04 | history scan | Info | security | CSF 2.0 PR.DS-01, PR.AA | Found in history: no secret or key formats; no coordinates; commit emails are GitHub or Anthropic no-reply addresses only; the one email-shaped match is a fake URL in a test (`tests/test_fetch_web_sources.py:93`). Phone-shaped values appear only in organization hotline numbers (`processed/hra_dv_partners_clean_base.csv`, round-1 B6-13) and one contract PIN in the old contracts file. | Confirms no new leaks. | None. | no change |
| R2-B1-05 | `.gitignore` | Info | hygiene | CSF 2.0 PR.DS-01 | Only change since round 1: the two Critical files were removed from the allowlist (tighter). `raw/`, `*.zip`, `CL_RAW_*` and the secret patterns remain, and they cover the new `raw/web_intake/` output. | Allowlist still intact. | None. | no change |
| R2-B1-06 | `git ls-files` (30 files) | Info | hygiene | CSF 2.0 ID.AM-07 | New tracked files since round 1: `scripts/fetch_web_sources.py`, `tests/test_fetch_web_sources.py`, `docs/MANUAL_DOWNLOAD_STEPS.md`, `docs/audit/RUN_CHECKPOINT.md`, `docs/audit/REVIEW_OVERFLOW.md`. All are code or docs; none holds data. The four approved `processed/` files still carry open round-1 findings B6-11, B6-12 and B6-14 (small counts). | Changing what is published is the owner's decision. | See batch 5–6 re-checks. | needs owner |
| R2-B1-07 | GitHub settings for `main` | Medium | governance | CSF 2.0 PR.PS-01 | Round-1 B1-09 (`main` not protected) could not be re-checked: the available tools cannot read branch protection. | A mistaken push to `main` could republish a removed file. | Owner turns on "Require a pull request before merging" for `main`. | needs owner |

## Round 2 — B5 `processed/public/` tables except contracts (SP 800-188)

The seven public CSVs are **byte-identical to round 1** (`git diff 9c7fe33` shows no change), so round 1's
cell-by-cell review stands. The checks were run again on every row:

| Table | Rows | Forbidden columns | Demographics below borough | Visible counts 1–4 | Date-time values | Rows and suppressed cells match the log |
|---|---|---|---|---|---|---|
| animal_abuse_311_by_precinct_year | 564 | none | no | 0 | 0 | yes (564 / 13) |
| animal_abuse_311_by_zip_year | 5,607 | none | no | 0 | 0 | yes (5,607 / 2,752) |
| animal_related_311_by_community_board_year | 2,330 | none | no | 0 | 0 | yes (2,330 / 1,297) |
| facilities_by_district_type | 2,254 | none | no | 0 | 0 | yes (2,254 / 1,936) |
| nypd_animal_crime_arrests_by_borough_year | 12 | none | no | 0 | 0 | yes (12 / 7) |
| nypd_arrests_by_precinct_offense_year | 4,254 | none | no | 0 | 0 | yes (4,254 / 1,350) |
| nypd_arrests_demographics_by_borough_year | 7,049 | none | no (borough only) | 0 | 0 | yes (7,049 / 3,456) |

Round 1 found no exactly recoverable suppressed cell. Because the data is unchanged, that result still holds.

| ID | Where | Severity | Category | Standard | Problem | Why it matters | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| R2-B5-01 | all seven tables | Medium | correctness | SP 800-188; FIPPs (data quality) | The tables were made by `process_data.py` **before** round 1's fixes (whole-word animal filter B2-01, wider shelter filter B2-02 and B5-01, capacity sum, and others). They do not yet reflect the fixed rules. | Some rows are misclassified: animal words matched inside other words, and some residential facility types appear by community district. | Re-run `python scripts/process_data.py` locally and review the diff before re-publishing. | needs local run |
| R2-B5-02 | `processed/public/SANITIZATION_LOG.md:13-14` | Low | docs accuracy | FIPPs (transparency) | The log still lists `city_contract_awards.csv` as a public output, but that file is no longer tracked (made private in PR #2). | Readers may look for a file that is not published. | Regenerated by the local re-run. Do not hand-edit (processed/ rule). | needs local run |
| R2-B5-03 | round-1 B2-08, B2-09, B5-02 | Medium | privacy | SP 800-188 | Still open: primary suppression only, and single-building ZIP codes (29 rows). | Unchanged risk. It is limited today (no exact recovery measured), but grows as tables are added. | Owner decision: secondary suppression, or roll single-building ZIPs into "Other". Changing what is published is the owner's call. | needs owner |

## Round 2 — B6 contracts, then approved `processed/` files

| ID | Where | Severity | Category | Standard | Problem | Why it matters | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| R2-B6-01 | `processed/public/city_contract_awards.csv` | Info | privacy | Rule E | The file is **not tracked** on this branch or on `main` (removed in PR #2), so the current tree has no rows to read in 5,000-row chunks. Round 1 read all 53,447 rows in 11 chunks. Its old versions stay in history (R2-B1-01). | The chunk review does not need repeating until a regenerated file is proposed for publication. | When the owner re-runs `process_data.py`, review the new file (about 5,585 withheld titles expected) before adding it back to the allowlist. | needs local run |
| R2-B6-02 | `processed/endgbv_fact_sheet_clean_base.csv`, `processed/equity_nyc_clean_base.csv`, `processed/pets_in_shelter_clean_base.csv` | Medium | privacy | Rule F; SP 800-188 | Unchanged since round 1: counts of 1 to 4 are still visible (round-1 B6-11: DV, IPV and family homicides by borough and year; B6-12: small counts in the equity file; B6-14: quarterly pet counts). These files do not go through the automated guardrail. | The rules promise that counts under 5 are hidden, and these files break that promise. | Owner decides: suppress (a local script that writes new versions) or document an exception. Changing what is published is the owner's decision. | needs owner; needs local run |
| R2-B6-03 | `processed/pets_in_shelter_clean_base.csv` rows 7–10 | Low | data quality | FIPPs (data quality) | Round-1 B6-15 is still open: two quarters are identical in every column. | Duplicated quarters distort trends. | Owner checks against the source report. | needs owner |
| R2-B6-04 | `processed/hra_dv_partners_clean_base.csv` | Info | privacy | Rule A | Unchanged: 9 rows of organization names, hotline numbers and borough (round-1 B6-13). These are public organizational contacts, not personal data. | — | None. | no change |

## Round 2 — B7 `obsidian_vault_data/`

Both tracked notes were rewritten in round 1 (B7-01 to B7-11). The same automated checks as B5 were run again,
looking for street addresses, coordinates, phone numbers, emails and times of day. **No match** in either file.
Accuracy against the current data was re-checked by the B4 documentation review (see B4 below).

| ID | Where | Severity | Category | Standard | Problem | Why it matters | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| R2-B7-01 | `obsidian_vault_data/dataset_audit_311_pets.md`, `dataset_audit_nypd_arrests.md` | Info | privacy | Rules A–C | No addresses, coordinates, record keys, contact details, names or counts. The notes describe the published columns only. | — | None. | no change |

## Round 2 — B3 `fetch_raw_opendata.py`, `fetch_web_sources.py`, `query_engine.py` (NIST AI RMF)

Separate AI review session (not an independent human review) (read-only). No Critical findings.

**Worked example (year-over-year with ranges).** Source: `animal_abuse_311_by_precinct_year.csv`, Bronx. 2026 is
partial, so the change is measured from 2020 to 2025.
- 2020: 12 precincts, all exact, total 1,310.
- 2025: 11 exact precincts totalling 2,234, plus 1 hidden cell (1 to 4), so 2,235 to 2,238.
- Change: 2,235 − 1,310 = **925** to 2,238 − 1,310 = **928**.
- Percent: 925 / 1,310 = **70.6%** to 928 / 1,310 = **70.8%**.
- `_with_change` produces exactly "925 to 928" and "70.6 to 70.8".

Manhattan, where the base year is itself a range (1,195 to 1,198; 2025 = 1,882):
- Change 684 to 687.
- Percent 684 / 1,198 = 57.1% to 687 / 1,195 = 57.5%.
- The code matches, and the bounds go in the right direction.

| ID | Where | Severity | Category | Standard | Problem | Why it matters | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| R2-B3-01 | `scripts/query_engine.py:29,204` `requests.post(OLLAMA_URL, ...)` | High | security / privacy | AI RMF GOVERN 6.1; CLAUDE.md "local Ollama only" | `requests` follows `HTTP_PROXY`/`HTTPS_PROXY`, so with a proxy set the whole prompt (summaries plus the user's question) goes to the proxy instead of localhost. Confirmed. | Breaks "prompts never leave the machine". | Session with `trust_env = False`; URL `http://127.0.0.1:11434`; refuse any address that is not loopback. Tested: no proxy is used even with `HTTP_PROXY` set. | fixed in branch |
| R2-B3-02 | `query_engine.py:199` | Medium | AI governance | AI RMF GOVERN 6.1 | The cloud block checked only the model name, so a local alias of a cloud model would pass. | Prompts could leave through Ollama itself. | Before sending, ask Ollama `/api/show`. Refuse if it reports `remote_model` or `remote_host`, or if the check cannot be made (nothing sent). Tested without Ollama: blocked. | fixed in branch |
| R2-B3-03 | `query_engine.py:172,189` | Medium | privacy | Rule E; round-1 B6-01 | Read `city_contract_awards.csv` (now private; a local copy remains) and every `*.csv` in `processed/public/`, allowlisted or not. | Private contract summaries could enter prompts and pasted output. | Reads only CSVs allowlisted in `.gitignore` (`_public_files()`). Tested: contracts not read, 7 files used. | fixed in branch |
| R2-B3-04 | `scripts/fetch_raw_opendata.py:99` | Medium | terms compliance | CSF 2.0 GV.SC | No User-Agent, no pause between requests, Retry-After ignored. | Unkind to the portal and risks throttling. | Clear User-Agent, at most 1 request per second, Retry-After honoured (max 60 s). | fixed in branch |
| R2-B3-05 | `fetch_raw_opendata.py:102` | Medium | security | CSF 2.0 PR.DS-02 | The default redirect handler forwards the `X-App-Token` header to any redirect target, including plain HTTP or other hosts. | The token could leak. | Redirects allowed only to HTTPS on `data.cityofnewyork.us`. | fixed in branch |
| R2-B3-06 | `fetch_raw_opendata.py:141-179` | Low | provenance | SP 800-188 (provenance) | A same-day re-run overwrote `data.csv` and the zip, and a failed source could keep an old `data.csv` next to a "FAILED" reference. | The "immutable raw layer" claim was false. | Timestamped run folder and zip, create-only writes. Tested offline with a fake reply. | fixed in branch |
| R2-B3-07 | `fetch_raw_opendata.py:103` | Low | security | CSF 2.0 PR.DS | No size cap or overall deadline. | A huge reply could fill memory. | 200 MB per page and a 600 s deadline. | fixed in branch |
| R2-B3-08 | `fetch_raw_opendata.py:132` | Low | correctness | — | `--only` with an unknown ID did nothing and exited 0. | A typo looks like success. | argparse `choices`; tested (exit 2). | fixed in branch |
| R2-B3-09 | `fetch_raw_opendata.py:34` | Low | privacy / hygiene | FIPPs (transparency) | The comment named the owner and a private spreadsheet tab. | Private reference in tracked code. | Neutral comment pointing to B2-15. | fixed in branch |
| R2-B3-10 | `query_engine.py:61-63` | Low | correctness | AI RMF MEASURE 2.x | With no `suppressed` column, `_bounds` crashed. A flag other than True/False counted as not suppressed (0). | Could bring back "0 instead of a range" (B3-01). | Explicit fallback, and an error on unexpected flag values. | fixed in branch |
| R2-B3-11 | `query_engine.py:54` | Low | correctness | AI RMF MEASURE 2.x | A missing count on a row not marked suppressed silently became 0. | Silent undercount. | Error that names how many rows are affected. `--show-context` still runs on the current tables. | fixed in branch |
| R2-B3-12 | `fetch_web_sources.py:591` | Low | privacy | — | The zip error message could print an absolute local path (with the user name). | Leaks into pasted output. | Prints the error type only. | fixed in branch |
| R2-B3-13 | README "Run it" | Low | reproducibility | CSF 2.0 GV.SC; AI RMF MAP 4 | Library versions are not pinned, and the model has no digest (a `requirements.txt` is blocked by the `*.txt` ignore rule). | Results can drift. | README gives the last tested versions (`pandas==3.0.6`, `requests==2.33.1`). The model digest is the owner's choice (B3-04). | fixed in branch (versions); needs owner (model digest) |
| R2-B3-14 | `fetch_web_sources.py:54` | Info | correctness | — | The "captcha" marker also matched normal pages that embed a CAPTCHA widget. | A false refusal (safe but noisy). | Markers checked in the page title, or anywhere only on short pages. | fixed in branch |
| R2-B3-15 | `fetch_web_sources.py:44` | Info | terms | — | The User-Agent has no reachable contact. | Some API terms ask for one. | No change: the repository is private, and a personal email must not be added (hard rule 1). The owner may add a public project contact. | needs owner |
| R2-B3-16 | `docs/SOURCES.md` W24–W26 notes | Info | terms | — | Terms of use and robots.txt are still unread (blocked from the sandbox). | Open owner action. | Owner reads them before the first run. | needs owner |
| R2-B3-17 | `fetch_raw_opendata.py:33-35` | Info | docs accuracy | — | The comment called code 344 "observed", while SOURCES lists it as still to confirm. | Small mismatch. | Comment now matches B2-15. | fixed in branch |

**Round-1 re-check.**
- **Resolved:** B3-01, B3-02, B3-03, B3-06, B3-07, B3-08, B3-09, B3-10, and B3-05. For B3-05, `_with_change` no longer compares against a possibly partial latest year when a table has only two years.
- **Still open (needs owner):**
  - B3-04: the default model is "abliterated" and has no pinned digest.
  - B3-11: PD codes are quoted as text, so the OD11 filter needs a check.
  - B3-12: dataset IDs of the four raw files.
- **Still open (needs local run):** B3-13. The 2021 to 2022 drop in the public 311 data remains until the re-run after B2-01.
- **Accurate:** B3-14 (the name check is kept, now alongside R2-B3-02).

## Round 2 — B4 Documentation (README English and Español, docs/, DEV_LOG.md, CLAUDE.md, vault notes)

Separate AI review session (not an independent human review) (read-only): 49 findings (0 Critical, 2 High, 12 Medium, 27 Low, 8 Info). The top 25
are below; the other 24 are in `docs/audit/REVIEW_OVERFLOW.md`.
- **Spanish:** no vosotros forms or peninsular vocabulary (ordenador, móvil, coger, vale) were found.
- **Links:** no broken links or anchors inside the repo, apart from the missing standards docs (B4-01).
- **Readability** (estimates):
  - README Purpose: grade 6.5. Limitations: 5.7. Glossary: about 6. Privacy: 9.5, rewritten here to shorter sentences.
  - Español: Fernández-Huerta about 66–69, roughly grades 8–9.
  - Manual steps: about grades 5–7. Technical terms are now explained.

| ID | Where | Severity | Category | Standard | Problem | Why it matters | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| R2-B4-01 | `docs/audit/AUDIT_CHECKPOINT.md:23,35,45`; round-1 findings B5-02, B6-01 to B6-08, B6-12 in this report | High | privacy | Rule "never document how to locate a person or shelter"; SP 800-188 | While history is not yet cleaned (R2-B1-01), and while single-building ZIP codes and small counts are still published, the audit notes named file contents and **listed row numbers** that point straight to sensitive rows. | Anyone with read access could go straight to those rows. | Checkpoint wording made generic. Row-number lists replaced with "[withheld]", with a note in the Summary. The fixes are rule-based, so the rows are not needed to act. | fixed in branch |
| R2-B4-02 | `DEV_LOG.md` 2026-09-28 entry | High | docs accuracy | FIPPs (transparency) | "the earlier files are no longer retrievable from GitHub history" is no longer true for two files. | False sense of safety about Critical data. | The new 2026-09-30 entry adds a correction; the old entry is left as history. | fixed in branch |
| R2-B4-03 | `docs/SANITIZATION_RULES.md` section 6 | Medium | privacy | same rule as R2-B4-01 | Explained how hidden cells can be narrowed by subtraction while the gap (B2-08) is open. | A how-to while the risk is live. | Generic wording: "may be partly inferable from other published figures (B2-08; fix pending)". | fixed in branch |
| R2-B4-04 | `docs/SANITIZATION_RULES.md` section 6 | Medium | privacy | same | Said which ZIP-level cells come close to an address. | Same. | "Some ZIP codes cover very small areas, so ZIP-level counts carry extra risk (B2-09)". | fixed in branch |
| R2-B4-05 | `README.md` repository table and dataset list | Medium | docs accuracy | FIPPs | "Five other datasets" and the ranger data were still listed; only four `processed/` files are allowlisted. | Wrong inventory. | "Four"; ranger data removed. | fixed in branch |
| R2-B4-06 | `README.md` dataset list | Medium | docs accuracy | FIPPs | Listed city contract awards as published. | The file is private. | "City contract awards are private until they are regenerated and reviewed (B6-01)." | fixed in branch |
| R2-B4-07 | `README.md` rule E | Medium | docs accuracy | FIPPs | "Shelter-related facilities are shown by borough only", but the current file predates the widened filter (R2-B5-01). | Overclaims. | Caveat added pointing to R2-B5-01. | fixed in branch; needs local run |
| R2-B4-08 | `README.md` rules header and rule F; Español | Medium | docs accuracy | FIPPs | "Enforced in code before anything is published" and "any count below 5 is hidden", but the approved `processed/` files skip the guardrail and show counts of 1 to 4. | Overclaims. | Scope limited to `processed/public/`; open exception noted (R2-B6-02); Spanish matched. | fixed in branch |
| R2-B4-09 | `README.md` Español | Medium | docs accuracy | — | Said both download scripts refuse cloud-synced folders; only one did, and the English did not say so. | Mismatch. | `fetch_raw_opendata.py` now refuses too (tested), and the English states it. | fixed in branch |
| R2-B4-10 | `README.md` Español | Medium | translation | — | Missing rule A (identifiers) and the Limitations. | The Spanish reader gets less safety information. | Added. | fixed in branch |
| R2-B4-11 | `README.md` Key Findings | Medium | legal claim | "no legal advice" rule | "Local Law 97 of 2021 covers homeless shelters (DHS) only" reads as a legal conclusion with no citation. | Legal claim without a source. | Reworded to what the report covers, marked "scope to be verified; citation pending". | fixed in branch (wording); needs owner (citation) |
| R2-B4-12 | `README.md` Key Findings | Medium | citation | FIPPs (data quality) | "17 of 54" has no source. | An unverifiable key figure. | Marked "source citation pending". | fixed in branch (wording); needs owner (citation) |
| R2-B4-13 | `README.md` Privacy; missing standards docs | Medium | standards | B4-01 | No public doc said the standards are adopted voluntarily. | Readers may think they are legal requirements. | README Privacy (EN and ES) now says so, with "not legal advice". | fixed in branch |
| R2-B4-14 | `README.md` rule A | Low | docs accuracy | — | "Phone numbers removed", while organization hotlines are published. | Mismatch. | Noted as intentional. | fixed in branch |
| R2-B4-15 | `README.md` Pipeline | Low | docs accuracy | AI RMF | "No data is sent to cloud AI services" versus Claude reading the published files. | Looks contradictory. | "Raw data is never sent to cloud AI services; Claude only reads files already published." | fixed in branch |
| R2-B4-16 | `docs/audit/RUN_CHECKPOINT.md` | Low | docs accuracy | — | "Hard rule n" numbers did not match CLAUDE.md. | Confusing. | Clarified: they refer to this run's instructions (list added). | fixed in branch |
| R2-B4-17 | `docs/SOURCES.md` PD-code note | Low | docs accuracy | — | Said "LEAVING THE SCENE" rows are dropped; they are only left out of the animal-crime flag. | Mismatch with code. | Reworded. | fixed in branch |
| R2-B4-18 | `docs/SANITIZATION_RULES.md` dataset table | Low | docs accuracy | — | "all under 5" versus "almost all" in the code. | Overstated. | "almost all". | fixed in branch |
| R2-B4-19 | `docs/SANITIZATION_RULES.md` rule E | Low | docs accuracy | — | Said addresses in vendor names are redacted; the code replaces the whole vendor name. | Mismatch. | Reworded. | fixed in branch |
| R2-B4-20 | `docs/MANUAL_DOWNLOAD_STEPS.md` W25 | Low | docs accuracy | — | Keyword list differed from the script. | Different results. | Same five keywords. | fixed in branch |
| R2-B4-21 | `docs/MANUAL_DOWNLOAD_STEPS.md` W25 | Low | docs accuracy | — | "so the script can use it later": no script reads it. | Overclaims. | "so the dataset can be added to the script later". | fixed in branch |
| R2-B4-22 | `README.md` Español | Low | translation | — | Did not say that dates are reduced to the year. | Mismatch. | Added. | fixed in branch |
| R2-B4-23 | `README.md` Español | Low | translation | — | "mala fe" only; the English says "intent or bad faith". | Mismatch. | "intención ni mala fe". | fixed in branch |
| R2-B4-24 | `README.md` Limitations | Low | speculation | "no speculation about intent" rule | "what agencies choose to collect" hints at intent. | Tone. | "shows only what agencies collect and release". | fixed in branch |
| R2-B4-25 | `docs/SANITIZATION_RULES.md` section 6 | Low | docs accuracy | — | "a standard minimum" names no standard. | Overstated. | "a common minimum threshold". | fixed in branch |

## Round 2 — B2 `scripts/process_data.py` (SP 800-188, SP 800-122)

Separate AI review session (not an independent human review) (read-only; synthetic data only): 29 findings, 0 Critical, 4 High. The top 25 are
below; the other 4 are in `docs/audit/REVIEW_OVERFLOW.md`.

The fixes are covered by `tests/test_process_data.py` (synthetic only):
- every current public table still passes the stricter checks;
- each new block works;
- the address pattern runs in under 1 second on a 60-number list, down from minutes;
- the reviewer's contract cases are now withheld and their IDs blanked;
- a blocked run writes nothing.

All fixes take effect when the owner re-runs `process_data.py`. The owner reviews the new outputs before
anything is republished.

| ID | Where | Severity | Category | Standard | Problem | Why it matters | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| R2-B2-01 | `process_data.py` contracts output order | High | privacy | Rule E; SP 800-188 (linkage) | Rows kept the raw file order, and IDs were blanked only on sensitive rows. If the raw file is sorted by the roughly sequential notice ID, a blanked ID can be guessed from its neighbours. | Re-links a withheld DV or shelter row to its full notice. | Output sorted by agency, category, date and amount. Dropping notice IDs from **every** row would be stronger, but that changes what is published, so it is left to the owner. | fixed in branch; needs local run; needs owner (drop IDs everywhere?) |
| R2-B2-02 | contracts: agency normalization | High | privacy | Rule E | Control characters were fixed in titles and vendors but not in agency names, so an ACS title naming a residence was not matched as a social-service agency. | A site-naming title was published with its ID (synthetic test). | Agency names normalized; the pattern accepts any apostrophe form. Tested. | fixed in branch; needs local run |
| R2-B2-03 | contracts: DHS rule | High | privacy | Rule E | Exact match on "Homeless Services" missed "Department of Homeless Services" and case variants. | Same. | Any agency name containing "homeless". Tested. | fixed in branch; needs local run |
| R2-B2-04 | contracts: DV-provider rule | High | privacy | Rule E | The rule applied only to social agencies and the "Human Services" category. | A DV provider's program-name title at another agency or category was published (synthetic test). | Applies to all of a DV provider's contracts, at any agency and in any category. Tested. | fixed in branch; needs local run |
| R2-B2-05 | `ADDRESS` pattern | Medium | availability | CSF 2.0 PR.PS | Exponential backtracking: a title with about 25 comma-separated numbers took 10 to 40 s, and the pattern runs three times per row. | The sanitizer could hang. | Unambiguous separator; linear time. Tested. | fixed in branch |
| R2-B2-06 | `SITE_SPECIFIC` | Medium | privacy | Rule E | Missed "Tier-II"/"TierII", "D.V.", respite, safe home, crisis, runaway, emergency housing. | DV or shelter titles published in full. | Added (also in the DV-title and label rules). "Crisis" also withholds some non-DV crisis contracts, which is the protective direction. | fixed in branch; needs local run |
| R2-B2-07 | `SOCIAL_AGENCY` | Medium | privacy | Rule E | Missed "Social Services", "Youth & Community", and the gender-based and domestic violence offices. HPD was left out on purpose in round 1. | Place-name and address withholding did not apply there. | Added. HPD stays out; the DV-provider rule now covers HPD contracts. | fixed in branch; needs local run |
| R2-B2-08 | `SITE_VENDOR` | Medium | privacy | Rule E | Missed owner companies named after a site without a house number ("… Realty", "… Associates", "… Holdings"). | On withheld rows, the vendor can point to the building. | Added realty, associates, holdings, properties, owner(s), landlord (withheld rows only). Street names without a number still need the owner's local vendor review. | fixed in branch (partly); needs owner |
| R2-B2-09 | `FORBIDDEN` | Medium | privacy | Rules A–C; SP 800-122 | About 45 realistic sensitive column names passed (geometry, object and record IDs, time columns, birth dates, place names, NTA, person-name variants, e-mail/website/mobile, free-text notes). | Blocklist gaps. | All added; tested on the full list with none missed, and no current output column blocked. A per-file column allowlist would be stronger; that is left for later. | fixed in branch |
| R2-B2-10 | rule C value check | Medium | privacy | Rule C | Only date-plus-time was caught; time-only values and full dates (year-only rule) passed. | Rule C not enforced as documented. | New checks: time of day (outside free-text titles) and full dates (except contract start/end dates). Tested; current tables pass. | fixed in branch |
| R2-B2-11 | contract dates | Medium | correctness | Rule D | Raw date formats with a time ("… 12:00:00 AM") would trip the rule C guardrail, so contracts could not be regenerated. | Blocks the fix for B6-01. | Dates written as YYYY-MM-DD. Tested. | fixed in branch |
| R2-B2-12 | `write_public` / `main` | Medium | integrity | SP 800-188 (provenance) | A block mid-run left earlier files overwritten and the log not rewritten. | Files and log disagree. | All outputs are validated first, then written together (via a temporary file each), then the log. Tested. | fixed in branch |
| R2-B2-13 | rule G patterns | Medium | privacy | Rule G | Missed demographic names (agegroup, perpsex, hispanic, dob, …) and geography names (cd, boro_cd, pct, postcode, NTA, council, …). | Demographics below borough could pass. | Both patterns widened with word boundaries. Tested. | fixed in branch |
| R2-B2-14 | precinct arrests table (`animal_crime` flag) | Medium | privacy | Rule F; SP 800-188 | The precinct table groups by the animal-crime flag, so a True row shows 1 to 4 animal-cruelty arrests in a precinct and year. That contradicts the documented reason for the borough-only animal table. | Precinct-level presence of rare events, plus a subtraction channel with the borough table. | Remove the flag from the precinct table, or fold animal rows into "other". **This changes a published table's structure, so it is the owner's decision.** | needs owner; needs local run |
| R2-B2-15 | `FORBIDDEN` | Low | usability | — | False positives on aggregate columns (allocation, intake count, hotline calls, contacts made, case-ID count, timestamp year). | Future DV indicators would be blocked. | Word boundaries and exceptions added. Tested. Some fail-safe blocks remain (e.g. block grant, street homeless count); they fail closed. | fixed in branch |
| R2-B2-16 | README rule A; contracts guardrail | Low | docs accuracy | FIPPs | README said record numbers are removed, but notice IDs stay on non-sensitive contract rows. Nothing checked the ID blanking. | Docs and code disagreed, and a regression would go unnoticed. | README states the exception. A new guardrail stops the run if any sensitive row keeps an ID. Tested. | fixed in branch |
| R2-B2-17 | `ADDRESS` | Low | privacy | Rule B | Missed Ter, Ln, Tpke, Plz, Sq, B'way and fractions ("123 1/2 …"). Ordinal-only and spelled-out forms are still missed. | Some addresses survive. | Abbreviations and fractions added and tested. Ordinal and spelled-out forms are left open (high false-positive risk). | fixed in branch (partly) |
| R2-B2-18 | value scans | Low | privacy | Rule A | Only titles were scanned for addresses; no column was scanned for emails or phone numbers. | Contact details could pass. | Guardrail blocks emails and phone numbers in every column except the ID columns; contract titles are redacted instead. Tested. | fixed in branch |
| R2-B2-19 | rule F check | Low | privacy | Rule F | Checks only a column named `count`. | A future count column could bypass it. | No current table has another count column. Open for when tables are added. | needs owner |
| R2-B2-20 | contract IDs | Low | correctness | — | Blanking turned integer IDs into floats ("….0"). | Wrong IDs. | IDs stored as text. Tested. | fixed in branch |
| R2-B2-21 | column-name handling | Low | robustness | — | Inconsistent case handling across sources. | Crashes (which fail safe) if export formats change. | Left open: changing it without raw files could break the run. | needs owner |
| R2-B2-22 | withholding patterns | Low | rule D balance | Rule D | Some patterns over-match (cluster, congregate, facility, the site-code pattern), withholding unrelated titles. | Less funding transparency. | No change: over-withholding is the protective direction. The owner may narrow the patterns after reviewing the output. | no change (protective) |
| R2-B2-23 | `SUB_BOROUGH` | Low | usability | — | "tract" matched inside "contract"; "nta" inside "mental"/"rental". | False rule G blocks. | Word boundaries. Tested. | fixed in branch |
| R2-B2-24 | animal-crime logic | Info | correctness | — | Matches `docs/SOURCES.md`; code meanings still unverified (B2-15). | — | — | needs owner (B2-15) |
| R2-B2-25 | `docs/SANITIZATION_RULES.md` rule E | Info | docs accuracy | — | Vendor wording. | — | Already fixed in B4 (R2-B4-19). | fixed in branch |

**Round-1 re-check.**
- **Resolved:** B2-01, B2-02, B2-04, B2-11, B2-14, B2-16 and B2-18. B2-12 is resolved for the function it named.
- **Mostly resolved, remainders fixed above:** B2-05 (R2-B2-06) and B2-07 (R2-B2-09, 10, 13, 15).
- **Partly resolved:** B2-03 (R2-B2-08) and B2-06 (R2-B2-17).
- **Resolved now:** B2-13 part 2, by the all-or-nothing write.
- **Still open, needs owner:** B2-08 (complementary suppression), B2-09 (single-building ZIPs), B2-10 (animal-abuse filter), B2-15 (PD code meanings) and B2-17 (withheld-row amounts and dates).

## Round 2 — B8 Compliance matrix, severity counts, top risks, fix list

### Severity counts, round 2 (110 findings in B1–B7)
| Severity | Count | IDs (Critical and High) |
|---|---|---|
| **Critical** | 1 | R2-B1-01: old versions of the two Critical files are still in git history (carried over from B1-01 and B6-01) |
| **High** | 7 | R2-B2-01, R2-B2-02, R2-B2-03, R2-B2-04 (contract rule E gaps, all fixed in branch); R2-B3-01 (AI prompts could go through a proxy, fixed); R2-B4-01 (audit notes pointed to sensitive rows, fixed); R2-B4-02 (DEV_LOG history claim, fixed) |
| Medium | 29 | — |
| Low | 48 | — |
| Info | 25 | — |

By status (a finding can have more than one): fixed in branch 79 · needs owner 25 · needs local run 13 · no change needed 8.
The Task 1 review of the downloader (RV-01 to RV-31: 0 Critical, 3 High, 11 Medium, 17 Low) is recorded in
`docs/audit/RUN_CHECKPOINT.md`; all 31 were fixed.

### Compliance matrix (round 2 update of batch 8c)
**Which standards apply is now set by `docs/STANDARDS_AND_ETHICS.md`** (the source of truth; this table only
tracks compliance status). It agrees with 8c: every framework is **adopted voluntarily**. VAWA and FVPSA confidentiality
apply by law only to grantees, and the project does not appear to be one. New York law needs the owner's check
with a qualified advisor. **This is not legal advice.** Evidence is file:line on this branch.

| Standard | Round 1 | Round 2 | Evidence (file:line) | Remaining gaps |
|---|---|---|---|---|
| NIST Privacy Framework | Partly met | **Partly met** (improved) | Guardrail `scripts/process_data.py:35-86,100-126`; all-or-nothing write `process_data.py:97` and `main()`; allowlist `.gitignore:24-44`; voluntary-standards statement `README.md:26` | History not cleaned (R2-B1-01); no private reporting route (B8-01) |
| NIST SP 800-188 | Partly met | **Partly met** | Suppression `process_data.py:32,88-95`; year-only dates and time checks `process_data.py:67-72`; contract row sort `process_data.py:375`; ID-blanking check `process_data.py:372` | Primary suppression only (B2-08); single-building ZIPs (B2-09); precinct animal flag (R2-B2-14); small counts in approved files (R2-B6-02) |
| NIST SP 800-122 | Partly met | **Partly met** (improved) | Wider column blocklist `process_data.py:35-55`; email and phone value checks in `write_public` | Old files in history (R2-B1-01) |
| NIST CSF 2.0 | Partly met | **Partly met** | Safe redirects and caps `scripts/fetch_raw_opendata.py:41`; downloader controls `scripts/fetch_web_sources.py:47,56,202,230`; offline tests `tests/` | `main` protection unverified (R2-B1-07); no incident or takedown steps (B8-01, B8-02) |
| NIST AI RMF | Partly met | **Partly met** (improved) | Loopback-only, proxy-free session `scripts/query_engine.py:32,226`; remote-model refusal `query_engine.py:230`; allowlisted inputs only `query_engine.py:52`; worked year-over-year example (Round 2 B3) | Default model choice and digest (B3-04) |
| Privacy Act / FIPPs | Partly met | **Partly met** | Transparency `README.md:10-28`; corrected history claim `DEV_LOG.md` (2026-09-30); citations flagged `README.md` Key Findings | Citations pending (B4-10, R2-B4-11, R2-B4-12); redress route (B8-01) |
| VAWA confidentiality (principles) | Gap until B6-01 fixed | **Gap until history is cleaned** | File untracked on `main` (PR #2); rule E code fixed (Round 2 B2) | Old contract titles still in history (R2-B1-01) |
| FVPSA confidentiality (principles) | Gap until B6-01 fixed | **Gap until history is cleaned** | Same | Same; facility types by district until the re-run (R2-B5-01) |
| New York State law (e.g. SOS § 459-h address confidentiality; owner to verify) | Partly met | **Partly met** | § 459-h text can now be fetched (W26, `scripts/fetch_web_sources.py`); shelter locations are borough-level only in rules | Same history issue; legal-scope wording needs citations (R2-B4-11) |
| Project rules (CLAUDE.md, rules A–G) | Partly met | **Partly met** (improved) | Rules `docs/SANITIZATION_RULES.md:27-58`; guardrail list matches code | History (R2-B1-01); approved `processed/` files not code-checked (R2-B6-02) |

### Top risks (round 2)
1. **The old contract titles and the old row-level ranger file are still in git history** (R2-B1-01, Critical).
   Anyone with repository access can read them.
2. **Published tables still come from the old sanitizer** (R2-B5-01). They reflect none of the round-1 or round-2
   fixes until the owner re-runs `process_data.py`.
3. **Small counts** in the approved `processed/` files (R2-B6-02), and the **precinct animal-crime flag** (R2-B2-14).
4. **Hidden cells can be narrowed** (B2-08), and **single-building ZIP codes** (B2-09 and B5-02) remain.
5. **Process:** `main` protection is unverified; there is no private reporting route; and the unaudited branch
   `findings-batch-20260929` is on the remote (R2-B1-02).

### Fix list for the owner (priority order)
| # | Action | Findings |
|---|---|---|
| 1 | Clean git history of the two old files, force-push, ask GitHub to purge cached views, check forks. | R2-B1-01 |
| 2 | Merge PR #3, then the round-2 audit PR. Re-run `python scripts/process_data.py` locally and review every output before re-publishing; the contracts table stays private until then. | R2-B5-01, R2-B6-01, all "needs local run" |
| 3 | Decide: drop contract notice IDs from every row? Remove the animal-crime flag from the precinct table? | R2-B2-01, R2-B2-14 |
| 4 | Decide on small counts in approved files, secondary suppression, and single-building ZIPs. | R2-B6-02, B2-08, B2-09 |
| 5 | Protect `main`; add `SECURITY.md` with a private reporting and takedown route. | R2-B1-07, B8-01, B8-02 |
| 6 | Review or audit `findings-batch-20260929` before merging (see the cross-reference of `CLAIMS_STANDARD_and_SECURITY.md`). | R2-B1-02 |
| 7 | Read the terms of use and robots.txt of the three web sources before the first download. | R2-B3-16 |
| 8 | Citations for key findings and legal-scope statements; pin the local model. | R2-B4-11, R2-B4-12, B3-04 |


## Round 2 — B4 addendum: `docs/STANDARDS_AND_ETHICS.md` and `docs/AGGREGATION_RISK.md` (owner request)

The owner added both docs on 2026-09-30. Every standard and legal claim in them was checked against the code, the
data, and the other docs. Duplicated text was replaced by pointers, with one owner per topic:
- `STANDARDS_AND_ETHICS.md`: applicability, ethics, and safe reporting.
- `AGGREGATION_RISK.md`: risk types and responsible disclosure.
- `SANITIZATION_RULES.md`: the rules and their limitations.
- `docs/audit/`: status and findings.

`README.md` and `CLAUDE.md` now link to both docs.
**Hard-rule check:** `AGGREGATION_RISK.md` describes risk *types* only. It lists no records, links, search steps or
combinations. Pass.

| ID | Where | Severity | Category | Standard | Problem | Why it matters | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| R2-B4-50 | `docs/STANDARDS_AND_ETHICS.md`, plain-language list | Medium | docs accuracy | FIPPs (transparency) | "No addresses, map coordinates, exact dates, names, or phone numbers are ever published", but contract start/end dates (rule D), vendor names, and organization hotline numbers are published. | A promise the data does not keep. | Reworded: no exact times or names of people; dates reduced to year except contract dates; only public organization hotlines. | fixed in branch |
| R2-B4-51 | same | Medium | docs accuracy | Rule F | "Very small counts (under 5) are hidden", while approved `processed/` files still show 1–4 (R2-B6-02); some city reports are quarterly. | Same. | Open item and quarterly exception stated. | fixed in branch (wording); needs owner (R2-B6-02) |
| R2-B4-52 | same | Medium | AI transparency | AI RMF | "AI tools … run on the author's own computer", while cloud assistants (Claude, Gemini) are disclosed in the README. | Contradicts the README. | Only the AI that analyzes data runs locally; cloud assistants see only published files and code. | fixed in branch |
| R2-B4-53 | same, CSF 2.0 row | Medium | docs accuracy | CSF 2.0 | "History reviewed and cleaned" (two old files remain, R2-B1-01) and "least-privilege repository access" (not verifiable). | Overclaims a Critical item as done. | Says cleanup is pending; unverifiable claim removed. | fixed in branch |
| R2-B4-54 | same, NYC Open Data Law row | Low | legal claim | "no legal advice" rule | "Applies: Yes, as a data user". The law obliges agencies to publish; users are bound by each portal's terms of use. | Reads as a legal conclusion. | Reworded to that split. | fixed in branch |
| R2-B4-55 | same, AI RMF row | Low | docs accuracy | AI RMF | "Local models only", which is true for data analysis but not for coding help. | Ambiguous. | "Local models only for analyzing data". | fixed in branch |
| R2-B4-56 | same, "How this is checked" | Low | docs accuracy | — | Described only the column check; the guardrail now has six checks. | Understated. | Short list plus pointer to `SANITIZATION_RULES.md` section 4. | fixed in branch |
| R2-B4-57 | `docs/AGGREGATION_RISK.md`, procurement row | Low | docs accuracy | Rule E | "The notice IDs … are removed", which is true only for withheld and flagged rows. | Overclaim. | "On those rows". | fixed in branch |
| R2-B4-58 | `docs/AGGREGATION_RISK.md`, small-numbers and linkage rows | Medium | docs accuracy | SP 800-188 | "Any count under 5 is hidden" and "records cannot be lined up precisely" overstate the current state (R2-B6-02; B2-08). | False sense of safety. | Qualified, with pointers to the audit. | fixed in branch |
| R2-B4-59 | `STANDARDS_AND_ETHICS.md` / `AGGREGATION_RISK.md` / `README.md` / `SANITIZATION_RULES.md` | Low | duplication | — | Safe-reporting text was in both new docs; the README standards bullet repeated the applicability table; the rules threat model repeated the aggregation-risk intro. | Copies drift apart. | One owner per topic; the others now hold a one-line pointer. | fixed in branch |
| R2-B4-60 | `STANDARDS_AND_ETHICS.md` citations | Info | legal claim | "no legal advice" rule | Statute citations (34 U.S.C. § 12291(b)(2); 42 U.S.C. § 10406(c)(5); 5 U.S.C. § 552a; NY SOS § 459-h; NY Executive Law § 108; GBL §§ 899-aa, 899-bb; Local Law 11 of 2012; SP 800-188 2023) match common public references. They could not be checked against primary text here (official sites blocked from the sandbox). | Must stay accurate. | Owner checks them against the official texts; the § 459-h text can be fetched with the new downloader (W26). | needs owner |
| R2-B4-61 | `STANDARDS_AND_ETHICS.md` "If you see a problem" | Low | governance | CSF 2.0 RS.CO; FIPPs | Says "the author will follow up" but gives no private channel (B8-01). | Reporters may use a public issue. | Pointer to B8-01 added; the owner adds a private route (e.g. `SECURITY.md`). | needs owner |
| R2-B4-62 | `CLAUDE.md` "You cannot run here" | Low | docs accuracy | — | Round-2 R2-B4-32: said the fetch script needs raw data. | Wrong instructions for AI sessions. | Fixed while adding the links the owner asked for. | fixed in branch |


## Owner decisions implemented (2026-09-30, branch `fix/owner-decisions`)

| Finding | Owner decision | Implemented | Status |
|---|---|---|---|
| R2-B2-01 | Drop contract notice IDs from every row | Superseded by XR-12: no IDs, titles or exact dates in the contract output | fixed in branch; needs local run |
| XR-12, B2-17 | Contracts as totals only (agency, vendor, category, year) | `process_contracts()` writes `city_contract_totals_by_agency_vendor_year.csv` with award counts and total amounts; site-naming vendors on sensitive awards masked. The file stays private until the owner reviews it. | fixed in branch; needs local run; needs owner (allowlist after review) |
| R2-B2-14 | Remove the animal-crime flag from the precinct table | Flag dropped; animal-crime arrests counted under "OTHER / NOT SPECIFIED" at precinct level; borough table unchanged | fixed in branch; needs local run |
| R2-B6-02 | K_MIN = 5 for the approved `processed/` files | `process_approved()` hides 1–4 in count columns (never percentages, averages or dollars), applies secondary suppression within each row or group, and hides averages over fewer than 5 people. Hidden cells are listed in `suppressed_cells`. Safe to re-run (tested). | fixed in branch; needs local run |
| B2-08 | Secondary suppression | `suppress(..., margins=...)` on every public table; `suppressed_reason` column ("under 5" or "secondary"); log input totals rounded to 100; `query_engine.py` shows totals with a secondary cell as "N or more" | fixed in branch; needs local run |
| B2-09 | Fold single-building ZIPs into "Other" | `fold_zip()`; also folds missing and non-NYC ZIPs | fixed in branch; needs local run; needs owner (confirm list) |
| B3-04 | Pin the default model to llama3.2 | `query_engine.py` default `llama3.2`; README (EN/ES) updated | fixed in branch; needs owner (record digest) |
| B8-01 | Private reporting route | `SECURITY.md` (GitHub private vulnerability reporting); linked from README and the standards doc | fixed in branch; needs owner (turn the feature on) |
| B3-12 | Document the five hand-downloaded raw files | `docs/raw_references/` (descriptions only, fields to confirm marked, no guessed IDs) | fixed in branch; needs owner (fill in "to confirm") |

**Choices made without the owner (most protective option):**
- Award counts in the contract totals are funding records (rule D), so they are not suppressed. The owner should confirm this reading of rule F.
- Zeros in the approved files stay visible; only 1–4 is hidden.
- Averages over a hidden count are hidden too.
- Business and contract counts in the equity file are not treated as people and are not suppressed.
- Vendor masking now also covers awards by social-service agencies, not only withheld rows.

---

## Delta audit 2026-09-30 (baseline 9f45daa..main 84b6218)

**Range.** No `audit-YYYYMMDD` tag existed, so the baseline is 9f45daa (merge of the line-by-line audit). Every line
changed on main since then was reviewed, plus its ripple effects. That covers the seven files added to
`docs/findings/`, `scripts/reconcile_ll97.py`, and README changes. Two read-only review subagents were used
(D1: findings docs; D2: script and README). Branch: `audit/delta-20260930`.

**Severity counts.** D1: 1 Critical, 8 High, 14 Medium, 8 Low, 2 Info (33). D2: 0 Critical, 2 High, 8 Medium,
15 Low, 5 Info (30). Several D1 and D2 items describe the same problem from two sides (D1-02/D2-02, D1-05/D2-10,
D1-10/D2-04, D1-24/D2-15, D1-31/D2-05). The top 25 of each are listed below, and the rest are in
[`REVIEW_OVERFLOW.md`](REVIEW_OVERFLOW.md).

### D1 — `docs/findings/` (top 25)

| ID | Where | Severity | Problem | Status |
|---|---|---|---|---|
| D1-01 | FINDING_03 §6.2 | **Critical** | A vendor name containing a DV provider's street address was quoted word for word. | Fixed in this branch (text). **Needs owner:** the address remains in main's git history. |
| D1-02 | FINDING_04 tables and prose | High | Counts under 5 per quarter, plus a description of a single household. | Fixed: shown as "<5"; single-household detail removed. |
| D1-03 | FINDING_04 §5.2; FINDING_06 §4 | High | More counts under 5 in prose. | Fixed. |
| D1-04 | POLICY_ANALYSIS Finding 2 | High | Per-provider counts of pet-accepting DV shelters, plus a small remainder. | Fixed: replaced with "independent directories do not account for the full figure". |
| D1-05 | FINDING_06 §4 | High | Headline figures (129 / 109) disagreed with Finding 4 (126 / 106). | Fixed. |
| D1-06 | FINDING_06 §2.5 | High | A retracted surrender figure was still in the body text. | Fixed. |
| D1-07 | FINDING_04 §4.1; FINDING_06 §3.3 | High | Said two reports were "past due"; by the statute's timing only one was expected. | Fixed. |
| D1-08 | POLICY_ANALYSIS | High | Inferred the Council's intent ("not by accident", "admission"); adversarial framing. | Fixed. |
| D1-09 | FINDING_04 | High | Attributed a reason ("rather than surrender an animal") and a place ("sleep outside") that the data does not record. | Fixed. |
| D1-10 | FINDING_04 §9 | Medium | Overstated what `reconcile_ll97.py` reproduces. | Fixed (text now lists what the script computes). |
| D1-11 | FINDING_03 §2.1 | Medium | The combined total is $510 off the sum of the rows. | **Needs owner** (local rerun on the raw contracts file). |
| D1-12 | FINDING_03 | Medium | Headline named all 146 awards as VOA-Greater New York; unsourced "largest"; scope beyond one dataset. | Fixed. |
| D1-13 | FINDING_03; POLICY_ANALYSIS §2.5 | Medium | Called the Open Data extract a "complete" record. | Fixed: "completeness not independently verified". |
| D1-14 | POLICY_ANALYSIS | Medium | Unverified draft with stale figures and links to files that do not exist. | Fixed: working-draft banner, figures aligned, missing files marked as planned. |
| D1-15 | FINDING_01 §6; POLICY_ANALYSIS Part 4 | Medium | Absolute "no locating risk" claim for extending reporting to DV shelters. | Fixed: "designed to"; the ask now includes <5 suppression and no borough of intake. |
| D1-16 | FINDING_02 §4.1 | Medium | "114 over four and a half years" was wrong. | Fixed: 126 (reconciled floor), Oct 2022–Dec 2025; comparison restated. |
| D1-17 | STATUTORY_ANOMALIES_LOG | Medium | S04/S05 still "Open, PDFs not read". | Fixed: S04 resolved; S05 updated but left open on the naming question. |
| D1-18 | FINDING_04 §6.2 | Medium | Called DHS applicants "survivors". | Fixed. |
| D1-19 | FINDING_04 §5.1 | Medium | Singled out one household's value and added a reason. | Fixed. |
| D1-20 | FINDING_01, 06, POLICY_ANALYSIS, STATUTORY log | Medium | Legal conclusions stated as fact; no "not legal advice" line. | Fixed in all four. |
| D1-21 | FINDING_01 §3.4 | Medium | "Settled in law" overclaim. | Fixed. |
| D1-22 | FINDING_06 §2.2 | Medium | "Cannot record" overclaim. | Fixed. |
| D1-23 | all findings | Medium | No plain-language summaries. | **Needs owner** (content decision; wording is the author's). |
| D1-24 | FINDING_04; `reconcile_ll97.py` | Low | Dates after today (2026-10-01). | Fixed. |
| D1-25 | FINDING_01 | Low | "Verification closed" while §7.1 is open; stale PDF range and §9 queue. | Fixed. |

8 D1 findings are in `REVIEW_OVERFLOW.md` (D1-26 to D1-33).

### D2 — `scripts/reconcile_ll97.py` and `README.md` (top 25)

| ID | Where | Severity | Problem | Status |
|---|---|---|---|---|
| D2-01 | `reconcile_ll97.py` | High | Printed counts under 5; unused small fields (intake borough, placement) in source. | Fixed: unused fields removed; output prints "<5". **Needs owner:** the PDF figures used for matching are still in the source (public PDFs); moving them to a local file would reduce reproducibility. |
| D2-02 | FINDING_04; FINDING_06 | High | Same as D1-02/D1-03. | Fixed. |
| D2-03 | `reconcile_ll97.py`; README | Medium | Could not run from a clean clone (default path, case-sensitive headers). | Fixed: case-insensitive headers; README says to download the extract first. |
| D2-04 | `reconcile_ll97.py` | Medium | Claimed to reproduce every table; FY24 Q4 printed as "matched" under the wrong label. | Partly fixed: "MISLABELED" status, absolute changes, accurate docstring. **Needs owner:** applicant totals are not computed. |
| D2-05 | README (EN/ES) | Medium | "A full quarter missing", "five PDFs". | Fixed. |
| D2-06 | README (EN/ES) | Medium | "One quarter verified missing". | Fixed. |
| D2-07 | README (EN/ES); FINDING_06 | Medium | "Eight of thirteen quarters unchecked". | Fixed: four rows. |
| D2-08 | README | Medium | "Reproducibility script per finding". | Fixed. |
| D2-09 | FINDING_04; `reconcile_ll97.py` | Medium | Cause asserted ("signature of a copying error"), compliance framing, a juxtaposition implying intent. | Fixed. |
| D2-10 | FINDING_06 | Medium | Same as D1-05. | Fixed. |
| D2-11 | `reconcile_ll97.py` | Low | Exit code 1 where 2 is documented. | Fixed. |
| D2-12 | `reconcile_ll97.py` | Low | Only 4 columns checked; others gave a raw traceback. | Fixed. |
| D2-13 | `reconcile_ll97.py` | Low | `int(nan)` crash. | Fixed (`as_int`). |
| D2-14 | `reconcile_ll97.py` | Low | "+-N%". | Fixed (absolute, signed change). |
| D2-15 | FINDING_04; script | Low | Future dates. | Fixed. |
| D2-16 | README (EN/ES) | Low | "Remaining eight PDFs"; wrong section. | Fixed. |
| D2-17 | README (EN/ES) | Low | "De facto funder" unsupported. | Fixed. |
| D2-18 | README | Low | Tableau listed as present. | Fixed: "(planned)". |
| D2-19 | README diagram | Low | Diagram did not match the pipeline. | Fixed. |
| D2-20 | README ES | Low | "borra la mayor parte" vs "hides much of it". | Fixed. |
| D2-21 | README ES | Low | Said all standards are voluntary. | Fixed. |
| D2-22 | README ES | Low | "ya lo recibió" was ambiguous. | Fixed. |
| D2-23 | README ES | Low | Omitted the rule D exception for contract notice IDs. | Superseded: PR #6 dropped contract notice IDs, so neither language lists the exception. |
| D2-24 | FINDING_04 | Low | Cross-reference to a local `raw/` file. | Fixed. |
| D2-25 | README (EN/ES) | Low | "Rather than be separated from an animal" goes beyond the field. | Fixed: "as recorded on the pet questionnaire". |

5 D2 findings are in `REVIEW_OVERFLOW.md` (D2-26 to D2-30).

### Also fixed in this branch
- `docs/SANITIZATION_EXAMPLE.md` and this report: the same address and row-number fixes as PR #7 (identical text,
  so the two branches merge cleanly).
- `reconcile_ll97.py`: section references now point at Finding 4 §6.1, §7 and §9.
- FINDING_04 table: three PDF cells that are blank (not zero) are now marked as blank.

### Guardrails rerun (checks from `ci/guardrails`, run against this branch)
- PASS: forbidden paths, public data, links, Spanish, risk docs. Compile and ruff (E9, F63, F7, F82): OK.
  Unit tests: 12 pass. gitleaks on the tracked tree: clean.
- FAIL, text leaks: 1 line, `docs/CLAIMS_STANDARD_and_SECURITY.md:129` (XR-01). **Needs owner.** Before the fixes
  above it was 7 lines. The run also caught one false positive introduced by this audit's own edit to FINDING_06;
  it was reworded.

### Needs owner
1. **D1-01:** the provider address remains in main's git history. Deciding on a history purge is the owner's call.
2. **D1-11:** rerun the Finding 3 totals locally; the rows and the total differ by $510.
3. **D1-23:** plain-language summaries for each finding.
4. **D1-27:** confirm where the Our Family Services award (FY2023) went, and label it.
5. **D1-32:** check that no suppressed cell in Finding 4 can be recovered by subtracting visible totals.
6. **D2-01 / D2-04:** whether to move the PDF transcriptions out of the script; whether to add applicant totals.
7. **XR-01:** `CLAIMS_STANDARD_and_SECURITY.md:129`.
