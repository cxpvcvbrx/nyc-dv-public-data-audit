# Review overflow

Findings beyond the top 25 of a review (owner rule: nothing is dropped). Severity scale: Critical > High > Medium > Low.

## Task 1 review — `scripts/fetch_web_sources.py` and its docs (2026-09-30)
The review returned 31 findings; the top 25 (RV-01 to RV-25) are summarized in `docs/audit/RUN_CHECKPOINT.md`.
These 6 were left out of the top 25:

| ID | Severity | Where | Problem | Fix | Status |
|---|---|---|---|---|---|
| RV-26 | Low | `docs/SOURCES.md`, W25 row | "What is kept" did not mention the record IDs USAspending returns with every result. | Say "requested fields plus the API's own record IDs". | fixed in branch |
| RV-27 | Low | `docs/MANUAL_DOWNLOAD_STEPS.md` | Manual manifest lines had no set column order, which would break the script's 15-column `MANIFEST.csv`. | Separate `MANUAL_MANIFEST.csv` with a fixed header. | fixed in branch |
| RV-28 | Low | `docs/MANUAL_DOWNLOAD_STEPS.md` | Signing up for the NY Senate API key is a registration, close to hard rule 4 (no logins). | Mark the key as optional; the web page needs no account. | fixed in branch |
| RV-29 | Low | `scripts/fetch_web_sources.py`, `http()` | A check for `Refused` inside `URLError` could never trigger. | Removed; a comment explains that `Refused` raised during a redirect propagates directly. | fixed in branch |
| RV-30 | Low | `scripts/fetch_web_sources.py`, `usaspending_body()` | Short keywords (`pet`, `animal`) may match unrelated award text. | Kept (the search is the official one and results are raw only); `docs/SOURCES.md` now says to check the first run's counts and descriptions. | fixed in branch (docs) |
| RV-31 | Low | `scripts/fetch_web_sources.py`, `safe_dir()` | The "inside the repo but not under raw/" check ignored letter case on Windows. | Compare with `os.path.normcase`. | fixed in branch |

## Round 2, B4 documentation review (2026-09-30)
49 findings; the top 25 (R2-B4-01 to R2-B4-25) are in `docs/audit/AUDIT_REPORT.md` (Round 2, B4). These 24 were left out of the top 25:

| ID | Severity | Where | Problem | Fix | Status |
|---|---|---|---|---|---|
| R2-B4-26 | Low | README Español, AI paragraph | Missing: abliterated default model, cloud block, Claude reads published files. | Added. | fixed in branch |
| R2-B4-27 | Low | README Español | Missing allowlist rule, aggregation risk, audit link, key findings. | Added the first three; key findings wait for the fuller Spanish version (the section says it is in preparation). | partly fixed; needs owner |
| R2-B4-28 | Low | `docs/MANUAL_DOWNLOAD_STEPS.md` W26 | `Read-Host -MaskInput` needs PowerShell 7.1 or newer. | Stated. | fixed in branch |
| R2-B4-29 | Low | `docs/MANUAL_DOWNLOAD_STEPS.md` intro | "write that down" did not say where. | "note it in MANUAL_MANIFEST.csv". | fixed in branch |
| R2-B4-30 | Low | `docs/audit/RUN_CHECKPOINT.md` | Batch statuses were out of date at review time. | Updated with this batch. | fixed in branch |
| R2-B4-31 | Low | `docs/audit/AUDIT_CHECKPOINT.md` title | Not labeled as round 1. | Title says round 1, complete. | fixed in branch |
| R2-B4-32 | Low | `CLAUDE.md` "You cannot run here" | Says the fetch script needs local raw data; it needs internet. `fetch_web_sources.py` not mentioned. | Fixed after the owner asked for CLAUDE.md links (R2-B4-62). | fixed in branch |
| R2-B4-33 | Low | `DEV_LOG.md` | No 2026-09-30 entry. | Added. | fixed in branch |
| R2-B4-34 | Low | README repository table | `docs/audit/` description out of date. | Updated. | fixed in branch |
| R2-B4-35 | Low | README "Run it" | Missing the web downloader and the offline tests. | Added. | fixed in branch |
| R2-B4-36 | Low | `obsidian_vault_data/dataset_audit_nypd_arrests.md` | `animal_crime` described as certain; code meanings are unconfirmed (B2-15). | Reworded. | fixed in branch |
| R2-B4-37 | Low | `docs/SOURCES.md` public reports | Local Law 83 and S8035 have no year or session. | Marked "to be added". | needs owner |
| R2-B4-38 | Info | `docs/SOURCES.md` W26 | Section title "Confidentiality" not yet checked against the fetched text. | Check after the first W26 run. | needs local run |
| R2-B4-39 | Info | `docs/SANITIZATION_RULES.md` guardrail list | Missing "URL" and "NTA", which the code blocks. | Added. | fixed in branch |
| R2-B4-40 | Info | `CLAUDE.md` | "raw/ is not in this clone": an empty `raw/` folder can exist. | No change needed. | no change |
| R2-B4-41 | Info | `DEV_LOG.md` model note | Risk of the abliterated model not recorded. | Tracked as round-1 B3-04. | needs owner |
| R2-B4-42 | Info | README glossary | "78 precincts" has no source; the 311 file has 77. | Add a source when available. | needs owner |
| R2-B4-43 | Info | `docs/audit/AUDIT_CHECKPOINT.md` | Question numbers out of order. | Renumbered in order. | fixed in branch |
| R2-B4-44 | Info | README Español | "se niegan a guardar" sounds like the program has a will. | "no permiten guardar". | fixed in branch |
| R2-B4-45 | Info | README Pipeline | Tableau dashboards not in the repo. | "(planned; not in this repository)". | fixed in branch |
| R2-B4-46 | Low | README Privacy, main risk | 27-word sentence (about grade 11). | Split into three short sentences. | fixed in branch |
| R2-B4-47 | Low | README Privacy, first bullets | Long sentences. | Split. | fixed in branch |
| R2-B4-48 | Low | `docs/MANUAL_DOWNLOAD_STEPS.md` intro and W26 | Jargon and packed clauses. | Rewritten in short sentences. | fixed in branch |
| R2-B4-49 | Low | `docs/MANUAL_DOWNLOAD_STEPS.md` | "SHA-256" not explained. | Explained as a file fingerprint. | fixed in branch |

## Round 2, B2 `process_data.py` review (2026-09-30)
29 findings; the top 25 are in `docs/audit/AUDIT_REPORT.md` (Round 2, B2). These 4 were left out:

| ID | Severity | Where | Problem | Fix | Status |
|---|---|---|---|---|---|
| R2-B2-26 | Info | `suppress()`, all aggregate outputs | Checked: missing group keys are handled, and the count threshold applies to all 7 tables. No visible count under 5 can be written. | None. | no change |
| R2-B2-27 | Info | `read_raw()` | An empty raw file crashed the run; a header-only file made an empty public table. | Empty files are skipped and logged. | fixed in branch |
| R2-B2-28 | Info | contracts output location | `city_contract_awards.csv` is still written into `processed/public/` and is kept private only by `.gitignore` (a `git add -f` could publish it). | Owner decides whether private outputs should go to a separate folder. That changes the pipeline's output set, so it is left to the owner. | needs owner |
| R2-B2-29 | Info | facilities `total_capacity` | Visible on borough-level DV rows with 5 or more facilities. Low risk (borough totals). | Owner may round or suppress capacity on sensitive rows. | needs owner |

## Cross-reference of `CLAIMS_STANDARD_and_SECURITY.md` (2026-09-30)
40 items; the top 25 are in `docs/audit/CROSS_REFERENCE_CLAIMS_STANDARD.md`. These 15 were left out. CS, DA and EX
are on the unmerged branch `findings-batch-20260929` (not edited by this run).

| ID | Severity | Where | Problem | Fix | Status |
|---|---|---|---|---|---|
| XR-26 | Low | CS B.4 vs SANITIZATION_RULES §6 | The k = 5 rationale is not written down; a cited threshold from another agency has no source. | Rules §6 owns the rationale, with a citation. | needs owner |
| XR-27 | Low | CS B.4 vs B3-04, README | Model supply chain is described in three places. | The audit owns it until the model is pinned; CS points to it. | needs owner |
| XR-28 | Low | CS B.4 vs MANUAL_DOWNLOAD_STEPS | No doc owns data retention and disposal. | `SECURITY.md` or rules §7 adds a line. | needs owner |
| XR-29 | Low | audit report vs CS B.4 | The audit called an AI review "independent". | Renamed "separate AI review session (not an independent human review)". | fixed in branch |
| XR-30 | Low | CS header and B.5 | Two references point to files that do not exist. | Point to `docs/findings/POLICY_ANALYSIS.md`; the safety notice goes with B8-01. | needs owner |
| XR-31 | Low | CS B.5 vs R2-B1-04 | Commit-email advice is already done. | Move personal opsec to private notes. | needs owner |
| XR-32 | Low | CS B.3, DA §4 vs SOURCES | Source IDs W20/W21 are used but not recorded. | Add them to SOURCES. | needs owner |
| XR-33 | Low | CS A.5 | "Guardrails don't read values" is now out of date (dates, times, contact details and ID blanking are checked). | Update the wording. | needs owner |
| XR-34 | Low | CS, DA, EX, README, rule F | "Suppressed is not zero" is repeated five times. | Point to rule F. | needs owner |
| XR-35 | Low | DA §1, CS B.3 vs rules §2 | The layer model is described three times. | Rules doc owns the table; DA keeps the diagram. | needs owner |
| XR-36 | Low | DA §2 vs rules §3 | Rules restated. | DA keeps "what each rule removes" and a pointer. | needs owner |
| XR-37 | Low | DA §8 vs README "Run it" | Two statements of the environment. | Point to the README. | needs owner |
| XR-38 | Low | EX §4.1 | Contradictory sentence about small cells. | Removed by the XR-06 fix. | needs owner |
| XR-39 | Info | SE § 459-h row vs CS B.2 | SE did not mention the remaining D-vs-E risk. | Pointer to AR "Remaining risk" added. | fixed in branch |
| XR-40 | Info | CS sources vs SE citations | Overlapping citations. | SE owns the citations; CS points to it. | needs owner |

## Cost-of-friction review (2026-09-30, branch `analysis/cost-of-friction`)
37 findings: 0 Critical, 4 High, 13 Medium, 15 Low, 5 Info. The top 25 are listed in the pull request. The rest:

| ID | Severity | Where | Problem | Status |
|---|---|---|---|---|
| F-26 | Low | `check_resource_friction.py` | A second run on the same day overwrote results and summary. | Fixed (numbered file names) |
| F-27 | Low | `check_resource_friction.py` | A URL with a `#fragment` always read as redirected. | Fixed |
| F-28 | Low | `check_resource_friction.py` | Other `*.ny.gov` agencies count as third-party. | Kept; documented in COST §4 |
| F-29 | Info | FRICTION_CHECKPOINT vs case study | A blocked live attempt from the cloud was not mentioned in the case study. | Fixed (case study says so) |
| F-30 | Info | FRICTION_CHECKPOINT | "Needs owner" section was empty. | Fixed |
| F-31 | Info | `CLAIMS_STANDARD_and_SECURITY.md:129` | Existing text-leak failure (XR-01), outside this diff. | Needs owner |
| F-32 | Info | THREAT_MODEL | Header claimed all IDs confirmed; CWE-319 had no inline caveat. | Fixed |
| F-33 | Low | COST (ES) | "Marco de Ciberseguridad del NIST 2.0". | Fixed |
| F-34 | Low | COST §1 | Confusing "window stays open"; unsourced "weeks". | Fixed |
| F-35 | Low | `check_resource_friction.py` | A slow server could hold a read far past the timeout. | Fixed (60 s total deadline) |
| F-36 | Low | COST §3 | PDF/paper-only mapped to CSF too firmly. | Fixed ("loose fit") |
| F-37 | Info | `.gitignore` | `raw/friction/` line is redundant with `raw/`. | No action (additive) |

## Responsible-disclosure reviews (2026-09-30, branch `docs/responsible-disclosure`)
Four read-only reviewers: privacy (P), supply chain mapped to SSDF and OWASP A08 (S), docs and claims (C), Spanish (E).
Totals: P 14, S 15, C 13, E 20. High: P-01, P-02, P-03, S-01, S-02, C-01, C-02 (all fixed except S-02, which is on main
and needs the owner). Items not fixed on this branch:

| ID | Severity | Problem | Status |
|---|---|---|---|
| S-02 | High | `processed/pets_in_shelter_clean_base.csv` on main still shows counts of 1–4; no CI check covers the approved files. | Needs owner: run `python scripts/process_data.py` locally; a CI check for approved files is a follow-up |
| P-04 / S-07 | Medium / Low | Tracker detection misses `.xlsx`, `.ods`, `.json` and renamed headers. | Partly addressed (case IDs caught anywhere; spreadsheet formats are already blocked by `.gitignore`); rest open |
| P-05 | Medium | Org-plus-weakness rule runs only on lines that link the policy. | Kept by design (audit reports describe weaknesses in general terms); scope stated in the check and AUDIT_PROCESS |
| P-09 | Medium | Cloud-sync detection cannot see every sync setup. | Documented in the script and policy §9 |
| S-03 | Medium | Actions pinned by tag, not commit SHA. | Needs owner (listed since PR #7) |
| S-04 | Medium | CI installs pandas without hashes; dependencies unpinned. | Open (follow-up: a hashed requirements file) |
| S-10 | Low | `git` found through PATH. | Open (owner's own laptop) |
| S-11 | Low | Checker follows redirects to private or loopback addresses. | Open (the owner chooses the target list) |
| S-12 | Low | Server-controlled text in `results_*.csv` could trigger spreadsheet formulas. | Open (private file; follow-up) |
| C-10 | Low | "author" and "owner" used interchangeably. | Open |
| C-13 | Info | Minor jargon in the plain-language section. | Open |
| E-03, E-04 | Medium | Spanish meaning drift in COST_OF_FRICTION. | Fixed on PR #9 |
## Delta audit 2026-09-30 (baseline 9f45daa..main 84b6218)

### D1 overflow (8)
| ID | Where | Severity | Problem | Status |
|---|---|---|---|---|
| D1-26 | FINDING_02, 03, 04; STATUTORY log | Low | Cited local `raw/` files readers cannot open. | Fixed ("author's private working note, not published"). |
| D1-27 | FINDING_02 §4 | Low | The Our Family Services award sits under "The New York award" without a location. | Needs owner (verify on the OVC page). |
| D1-28 | FINDING_02; FINDING_04 | Low | Advocacy wording ("not out of reach", "harder to defer", "wrong agency"). | Fixed. |
| D1-29 | FINDING_04 | Low | "Three fields" vs two in the script; "understatement runs in both directions". | Fixed. |
| D1-30 | FINDING_06; FINDING_04 | Low | Wrong section reference; "largest" unqualified; statute misquoted. | Fixed. |
| D1-31 | README; `reconcile_ll97.py` | Low | Stale PDF counts; script pointed to SOURCES.md and wrong sections. | Fixed. |
| D1-32 | FINDING_04 §3 | Info | Published and reconciled totals could allow subtraction of suppressed cells. | Needs owner. |
| D1-33 | general | Info | Contract counts per agency are funding data (rule D), not rule F. No action. | No action. |

### D2 overflow (5)
| ID | Where | Severity | Problem | Status |
|---|---|---|---|---|
| D2-26 | `reconcile_ll97.py` | Info | Weighted average of days foregone not in Finding 4. | Fixed (removed). |
| D2-27 | `reconcile_ll97.py` vs FINDING_04 | Info | Blank PDF cells printed as "0 = 0" in the finding. | Fixed (marked blank). |
| D2-28 | README ES | Info | "saneamiento" reads as sanitation. | Fixed ("protección de datos"). |
| D2-29 | README | Info | "labelled"; "forego" in prose. | Fixed. |
| D2-30 | README | Info | Portfolio table reads at college level; plain-language parts are grade 8–10. | No action. |
