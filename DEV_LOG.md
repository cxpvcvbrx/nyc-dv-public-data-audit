# Development Log & Milestone Tracking

## [2026-12-31] - Accuracy review and research summary (branch `claude/accuracy-and-research-summary`)
* **Why:** the owner reports that a separate review confirmed the three fiscal year 2024 mismatches and the change from 29 to 43, and asked for four corrections.
* **Missing figures, not missing rows:** the City's file has rows labeled for October–December 2023 and January–March 2024. The figures in the City's PDFs for those quarters appear in no row. Finding 4, Finding 6 and the README (EN/ES) now say so.
* **No cause claimed:** text that explained the repeated figures as a copied or dropped row is removed from Finding 4 and `scripts/reconcile_ll97.py`. They now state that figures repeat and that the cause is not established.
* **Privacy wording:** statements that no one can be identified now say the rules lower the risk (README EN/ES, standards, rules, threat model, worked example EN/ES, data architecture). One clause of the owner's opening note changed in each language, at the owner's request.
* **Research summary (README EN/ES):** verified findings, method, the owner's part, AI's part, and limits.
* **"Floor" is now "reconciled count":** rows not yet checked could move a total up or down.
* **Also corrected:** `docs/DATA_ARCHITECTURE.md` §2.2 quoted an average for fewer than 5 households (rule F hides these) and called a July–September quarter winter, and §2.1 gave the wrong quarterly range. `docs/SANITIZATION_EXAMPLE.md` §5 named a script that is not in this repository.
* **`scripts/reconcile_ll97.py`:** now computes the total-applicants line too. In `--json`, `floor` is now `reconciled`, `duplicate_groups` is now `repeated_rows`, and the status names changed.
* **Tests:** new `tests/test_reconcile_ll97.py` and `tests/test_public_claims.py`.
* **Not changed:** no figure or total in Finding 4, no data file, no sanitization rule, no `.gitignore` entry, no dashboard file.
* **Owner must run locally:** `python scripts/reconcile_ll97.py` on the downloaded extract, to confirm the published totals (29, 114, 96 and 168,660) with the updated script. The cloud session does not have that file.
* **Open, needs the owner:** `scripts/reconcile_ll97.py` holds some counts under 5, typed from the City's published PDFs. Its output hides them, but the code shows them. Earlier versions of `docs/DATA_ARCHITECTURE.md` stay in the history.
* Made by Claude (cloud coding session) at the owner's request.

## [2026-12-26] - FY26 Q1 report checked; what small numbers mean (branch `claude/finding4-fy26q1`)
* **Finding 4 §4.3:** the owner downloaded the FY26 Q1 report by hand. All 15 printed figures match the file. Twelve of fifteen quarterly rows are now checked; 29 and 43 do not change.
* **Finding 4 §1.1:** says that these numbers count the people the City recorded, not everyone affected.
* **README (EN/ES):** row counts updated.
* **Finding 4 §3.1 and Finding 6 §4:** totals added for all fifteen quarterly rows (157 with a pet, 130 would have entered, 43 chose to forego). Finding 6 notes the first pet surrender recorded in a quarterly row.
* **Finding 4 §7.1:** records the correction request to the City and its status (sent 2026-12-26, no reply yet).
* **Open, needs the owner's computer:** `processed/pets_in_shelter_clean_base.csv` and the dashboard still end at `2026 Qtr 2`.
* **Not changed:** `scripts/reconcile_ll97.py` does not include this report yet.
* Made by Claude (cloud coding session) at the owner's request.

## [2026-12-26] - README opening, dashboard link and current row counts (branch `claude/readme-independent-practice`)
* **README (EN/ES):** a short "At a glance" section now follows the opening note, the dashboard is linked, planned items that do not exist yet are removed, and the author section says who directs the project.
* **Finding 3 count:** the README now says "about 80". The open question about the exact count stays in Finding 3 §5.
* **Finding 4:** a dated update records the live file on 2026-12-26: fifteen quarterly rows, the same three mismatches, the same 29 and 43.
* **"Hard to find" defined:** Finding 4 §4.2 and the README (EN/ES) say what the phrase means for the newer Local Law 97 reports, and what it does not mean.
* Made by Claude (cloud coding session) at the owner's request.

## [2026-12-26] - Audit notes brought in line with house rules (branch `claude/shorten-audit-notes`)
* **Changed:** some audit rows, the matching threat-model and pre-publication lines, and a short side note in Finding 3 now describe risk types only, as `CLAUDE.md` asks. Statuses are up to date, and the audit report opens with a note explaining that it describes an earlier, private repository.
* **Not changed:** no data file, figure or conclusion.
* Made by Claude (cloud coding session) at the owner's request.

## [2026-12-23] - Pre-publication cleanup (branch `claude/prepublish-cleanup`)
* **Owner decisions:** publish this repository as it is, without another fresh start. MIT for code, CC BY 4.0 for the writing. The "time saved" placeholder is removed (EN/ES).
* **Small counts in history:** the 810 counts of 1 to 4 fixed on 2026-11-24 remain in earlier versions of `processed/equity_nyc_clean_base.csv`. They are indicators the City publishes (mostly contracts, Wi-Fi hotspots, kiosks and street projects; about 140 are about people or homes, mainly evictions and tenant outreach by ZIP code). None is about domestic violence. The owner accepted this on 2026-12-23, and the README says so (EN/ES).
* **Review:** three AI reviewers read the repository from nine outside viewpoints (safety, government and legal, funding and employers). Their confirmed points are fixed here: overstated wording, the README role statement, Finding 3's count, Finding 4's scope, a provider name in the worked example, and stale notes. This does not replace a review by a DV advocate or privacy professional (Gate 7).
* Made by Claude (cloud coding session) at the owner's request.

## [2026-11-24] - Equity table: small counts that slipped past the unit check (branch `claude/equity-small-counts`)
* **Problem:** the equity table's small-count rule only applied to rows whose unit exactly matched a short list ("individual", "household" and three more). It missed "Individual" with a capital letter, "contract", "business", "training", "crashes" and every row with a blank unit, so 810 counts of 1 to 4 stayed visible. Check 12 reused the same rule, so it passed too.
* **Fix (`scripts/process_data.py`, `equity_count_rows`):** units are compared without case. A row is treated as a count unless its unit is a percent, dollar amount, time or "per ..." rate, or its indicator's name says rate, index, percent, median, average, ratio or score, or the same indicator and unit has a value with a fraction. A blank or unknown unit counts as a count, so when in doubt the cell is hidden. This also hides some small counts of things rather than people (for example Wi-Fi hotspots or kiosks); that is the cautious side. A run on today's file hides 819 cells: the 810 small counts and 9 more so they can't be worked out by subtraction.
* **Also:** a blank `suppressed_reason` column no longer crashes the step. New tests in `tests/test_process_data.py`; the rule is described in `docs/SANITIZATION_RULES.md`.
* **Owner must run locally:** `python scripts/process_data.py`, then review and commit both `processed/equity_nyc_clean_base.csv` and `processed/public/SANITIZATION_LOG.md` on this branch, so the log matches the table (other log lines may change on a fresh run too, so read the whole diff). Then run `python scripts/checks/run_all.py` and confirm check 12 passes. Until then check 12 fails on purpose: it now sees the visible small counts. Private mode is unchanged (it skips the approved files). Made by Claude (cloud coding session).

## [2026-11-24] - Public data dashboard (branch `claude/dv-dashboard`)
* **What:** `docs/dashboard/index.html`, a self-contained bilingual (English/Spanish) dashboard of the cleaned public tables: hotline calls, NYPD domestic incident reports (citywide and by borough), Family Justice Center civil visits, the 2022 Pets in Shelter figures, and 311 animal-abuse complaints by year. Every chart has a table view.
* **How:** `scripts/build_dashboard.py` reads only committed public tables (never `raw/`, never writes `processed/`), computes every number, and inlines it into `docs/dashboard/dashboard.template.html`. Hidden cells stay hidden and are drawn as dashed outlines; borough is the finest level; no ZIP map because 2,961 of 5,539 ZIP cells are hidden.
* **Data checks found:** the 2002 citywide total of all DV incident reports (22,492) does not match its borough sum (222,492), so 2002 is left out of that series; the 2023 Family Justice Center citywide figure is 20 below its borough sum and is shown as published.
* **Not done (owner):** GitHub Pages and a README link wait until the repository is public. Made by Claude (cloud coding session).

## [2026-11-24] - Private mode for the detailed layer (branch `feature/private-mode`)
* **What:** `scripts/process_data.py --private-out <folder>` writes the same aggregate tables with rule F off, for the private detailed layer in `docs/ACCESS_PROTOCOL.md`. Rules A, B, C, E and G and the forbidden-column guardrail are unchanged.
* **Separation:** output only outside this repository, named `*__private.csv`; `.gitignore` ignores those names and check 1 refuses them. Approved files in `processed/` are skipped in private mode.
* **Tests:** 7 new offline tests (synthetic data only). Not run against raw data in a cloud session.
* **Owner action:** run the command locally, review `PRIVATE_LOG.md`, then commit the tables to the private repository only.

## [2026-11-24] - Fresh repository (Gate 1 closed for this repository)
* **Owner decision:** GitHub Support did not answer the request to purge pull-request refs, so the owner chose to start a fresh repository instead.
* **What was done:** one commit holding the tree of the earlier `main` plus the README pass (earlier pull request 29). No other branches, no tags, no pull-request refs and no earlier history were carried over. Made by Claude (cloud coding session); the repository is private.
* **The earlier repository** stays private and untouched. It still holds the items in `docs/audit/PREPUBLICATION_CHECK_2026-11-24.md` (P1 to P5) and must never be made public. Commit IDs and pull-request links in older entries and audit files refer to it.

## [2026-11-24] - Pre-publication check and README portfolio pass (branch `claude/portfolio-readme-polish`)
* **Check:** every branch, tag and pull-request ref, and every version of every file, scanned again. No secrets, personal emails or local paths anywhere. Still blocking publication: the 25 pull-request refs (R2-B1-01) and the provider address in old versions of Finding 3 (D1-01). Full list: `docs/audit/PREPUBLICATION_CHECK_2026-11-24.md`.
* **Correction to 2026-10-15:** `local-work-20260929` is on GitHub again; the 2026-11-06 force-push recreated it.
* **README:** Finding 7 added to the findings tables (EN/ES); the engineering row now names the 13 CI checks; new "What this project shows I can do" table; author background and certifications; a marked placeholder for time saved (EN/ES), which is now a pause rule in `docs/PUBLISH_GATES.md`.

## [2026-11-06] - Gate 1: two Critical files removed from all branches and tags; pull-request refs still hold them (R2-B1-01, open)
* **Authorization:** one-time exception to "never push to `main`", granted by the owner on 2026-11-06 for this history removal only. The rule resumed immediately after.
* **Scope:** `git filter-repo --invert-paths` on two paths only, `processed/ranger_animal_rescues_clean_base.csv` and `processed/public/city_contract_awards.csv`, across all branches and tags. The rewrite was done by an AI session in a fresh mirror clone; the owner ran the force-push.
* **Verified on GitHub after the push** (fresh clone compared against an untouched pre-rewrite mirror): neither path is in any of the 159 commits on any branch or tag; neither file's content exists in the object store under any path; no commit was dropped; every other file is identical in every commit; authors, dates and messages are unchanged, except two messages where filter-repo replaced old commit IDs with the new ones; `git fsck --full --strict` is clean.
* **Every commit ID changed.** Old to new tips: `main` `fd3b678` to `ac0f761`; `finding02/paws-ny-recipients` `b9c624f` to `8cc0d05`; `local-work-20260929` `c01a47b` to `a4b9c5a`; tag `Audit20260930` `a6692f8` to `40cdb9c`. The full old-to-new map (159 commits) is kept by the owner, outside the repository. Commit IDs written in older entries and in the audit files (for example `5bcf4fd`, `0a8b083`, `7758b5d`, `8bd0f1a`) are not rewritten and now point to the old history; the map translates them.
* **Residual, confirmed after the push (2026-11-06):** the push did not reach GitHub's pull-request refs, which no one can force-push. A fetch of all `refs/pull/*` found 25 of them (every PR before this entry's) still pointing at pre-rewrite commits; 29 commits reachable through them contain one or both files, and both files' contents can still be fetched by anyone with read access to the repository. So Gate 1 is **not closed**: the branches and tag are clean, the pull-request refs are not.
* **Not yet done (owner):** a GitHub Support request to purge those pull-request refs, the old commits and cached views. Every clone made before 2026-11-06 must be deleted and re-cloned, not pulled; pushing from an old clone would bring the files back. Forks: to check.

## [2026-11-03] - README parity and the Finding 4 hand-check
* **D12 closed.** The hand-check of the combined first report (2026-10-08) is applied to Finding 4: §1, §2, §3, §5, §5.2 and §7 updated, §5.3 and §5.4 added. Verified coverage moves from 9 to 11 of 13 rows. Finding 6 §4 and the README (EN/ES) follow.
* **D10 still open.** The patch as supplied does not include the combined report's footnote text, so "Every PDF carries this footnote" (Finding 4 §6.2) is not changed here.
* **D14.** Finding 4 §3 now says the +12 and +10 rest partly on FY24 Q2 counts under 5, and where to trace them. The values are not printed (rule F).
* **Item 1 (D2 extended).** The README table flags 81 in both languages, using the wording of the D2 note in Finding 3 §5.
* **Not changed:** no rule D date exception was added to the Spanish privacy section. Neither the English README nor `docs/SANITIZATION_RULES.md` has one, and the rules say exact dates are not published.
* **Logged, not fixed:** the hand-check compared the report against the 2026-03-16 Open Data snapshot, which ends at `2026 Qtr 1`, while Finding 4 cites the 2026-09-29 extract. The comparison script is local and not committed. Re-running it against the cited extract is listed in Finding 4 §7.

## [2026-10-15] - Near-miss: two row-level files in the local Obsidian vault
* **What:** two local files, `obsidian_vault_data/nypd_arrests_sanitized_summary.md` and `obsidian_vault_data/311_sanitized_summary.md`, are copies of the first rows of raw input, not summaries. They hold record keys, exact dates and times, and (arrests) coordinates for individual cases. "Sanitized" in their names is wrong.
* **Exposure check:** neither file, nor `pets_shelter_sanitized_summary.md`, appears in any commit on any branch or pull request ref of this repository. A search of all history for arrest-key values and coordinate-like numbers found column names only, no values. They were never published.
* **Why it did not happen:** the existing `.gitignore` pattern `obsidian_vault_data/*_sanitized_summary.md` already kept them out.
* **Hardening:** both files are now also ignored by exact path, so removing or narrowing the pattern cannot expose them. The branch `local-work-20260929` is deleted without merging; it was on GitHub and carried Obsidian settings files and a methodology note, but not these two files.
* **Owner action:** delete or rewrite the two local files so the vault holds counts only; never rename them to get past the ignore rule.

## [2026-10-15] - Audit defects batch 1 (branch `fix/audit-defects-batch-1`)
* **Corrected in place, each with a dated note:** D1 (Finding 3, VOA row), D4 and D5 (Finding 7, re-run of `scripts/compare_dv_pet.py` on the regenerated public files), D6, D7 and D8 (Finding 2), D9 (Policy analysis, Local Law 109), D15 (Finding 4 §3 now matches Finding 6 §4).
* **Not changed here:** D2 (the text to correct was not found in Finding 3 §5), D10 and D12 (their patches are in a working file kept outside the repository).
* **Governance exception, logged and not rewritten:** commit `8bd0f1a` (2026-09-30, "Add standards and ethics mapping and aggregation risk documentation") went directly to `main` instead of through a pull request. Its content was later reviewed through the audit pull requests. History is not rewritten for it.

## [2026-09-30] - Owner decisions on open audit items (branch `fix/owner-decisions`)
* **Contracts:** published only as totals by agency, vendor, category and year; no titles, notice IDs or exact dates (XR-12, R2-B2-01).
* **Suppression:** secondary suppression in every public table (B2-08); log input totals rounded to 100; small counts (1-4) now hidden in the count columns of the approved `processed/` files too (R2-B6-02).
* **Geography:** single-building, institutional and non-NYC ZIP codes folded into "Other" (B2-09).
* **Arrests:** no animal-crime flag below borough level; the borough table keeps it (R2-B2-14).
* **AI:** default local model pinned to `llama3.2` (B3-04); record its digest here after `ollama pull llama3.2`.
* **Security:** `SECURITY.md` with private vulnerability reporting; REFERENCE descriptions for the five hand-downloaded raw files in `docs/raw_references/`.
* Public files change only after the owner runs `python scripts/process_data.py` locally and reviews each file.

## [2026-09-30] - Web-source downloader and audit round 2
* **Correction to 2026-09-28:** the clean-rebuild commit still contained two files that were later made private (audit B1-01, B6-01). They remain in git history until the owner cleans it up; the note below that earlier files are "no longer retrievable" does not apply to these two.
* **Downloader:** added `scripts/fetch_web_sources.py` (Checkbook NYC, USAspending.gov federal awards, NY Social Services Law § 459-h), `docs/MANUAL_DOWNLOAD_STEPS.md`, and offline tests in `tests/`. Output stays in `raw/web_intake/`.
* **Audit round 2:** `query_engine.py` now ignores proxy settings, talks only to 127.0.0.1, refuses models Ollama reports as remote, and reads only allowlisted public files. `fetch_raw_opendata.py` got a User-Agent, rate limit, safe redirects, size caps, timestamped outputs and a cloud-folder refusal. Row-number lists in the round-1 audit report were withheld. See `docs/audit/AUDIT_REPORT.md` (Round 2) and `docs/audit/RUN_CHECKPOINT.md`.

## [2026-09-29] - Line-by-line audit (branch `audit/line-by-line`)
* **Audit:** Privacy, security, correctness, documentation, and standards review of every tracked file and the full git history. Findings and status are in `docs/audit/AUDIT_REPORT.md`; progress in `docs/audit/AUDIT_CHECKPOINT.md`.
* **Allowlist tightened:** `processed/public/` and `obsidian_vault_data/` are now allowlisted file by file; fetch-script output, `.env`/key files, spreadsheet formats, and Python bytecode are ignored.
* **Sanitizer:** the guardrail now also blocks exact date-times (rule C), visible counts under 5 (rule F), and demographics below borough level (rule G). Shelter keywords, address patterns, and contract ID removal were widened; the animal-complaint filter now matches whole words. Outputs must be regenerated locally.
* **AI summaries:** `query_engine.py` shows hidden small counts as ranges instead of zero, forbids the model from computing new numbers, and separates DV contracts from general shelter contracts.
* **Scope note:** the earlier scope line "pet accommodations per zip code" (below) is superseded: shelter information is published at borough level only (rule E).

## [2026-09-28] - Privacy Incident Review & Clean Rebuild
* **Privacy review:** Audited every published file and found that some "clean" datasets still contained street addresses, coordinates, exact timestamps, record keys, and city staff contact details. Treated it as an incident: set the repository to private, then rebuilt it.
* **History rewrite:** Replaced the repository history with a single clean commit, so the earlier files are no longer retrievable from GitHub history. Commits now use a GitHub no-reply email.
* **Allowlist publishing:** `.gitignore` now blocks everything in `processed/` unless explicitly approved; `raw/` never leaves the local machine.
* **Enforced sanitizer:** Rewrote `scripts/process_data.py` to apply rules A-G (identifiers, location, time, funding, shelters, small-cell suppression under 5, borough-only demographics), with a guardrail that refuses to write any public file containing a forbidden column, and an audit log (`processed/public/SANITIZATION_LOG.md`). Testing caught contract titles that named shelter sites and bed counts; these are now withheld.
* **Documentation:** Added `docs/SANITIZATION_RULES.md` (threat model, rules, per-dataset decisions, limitations) and `docs/SOURCES.md`; rewrote the README with an AI-assistance disclosure and a Spanish summary written for Latin American and Caribbean readers.
* **Reproducible ingestion:** Added `scripts/fetch_raw_opendata.py`, which logs source, filters, retrieval time, row count, and checksum for every pull.
* **Neutral local AI queries:** Rewrote `scripts/query_engine.py` to read only public tables and to describe patterns and limitations rather than argue a predetermined conclusion.
* **Data cleanup:** Removed about 600 MB of duplicate raw copies across local folders.


## [2026-08-24] - Local AI Pipeline & Architecture Refinement
* **Model Stack Transition:** Switched the local model, run through Ollama and Odysseus, to `richardyoung/qwen2.5-14b-instruct-abliterated` (a version with refusals removed), because the standard model declined some legal and technical text. The default is now the standard `llama3.2`.
* **Documentation Clean-Up:** Streamlined the root repository structure by finalizing a professional `README.md` that explicitly frames the NYC municipal data analysis problem, local containerized architecture, and execution workflow.
* **Data Governance & Privacy:** Re-verified local data segregation protocols to ensure raw municipal datasets, support services records, and localized crime metrics remain isolated and excluded from version control.

## [Previous Milestones]
* **Initial Setup:** Deployed local containerized architecture utilizing Docker Desktop, Odysseus, and Ollama.
* **Scope Definition:** Defined project focus around NYC municipal resources, domestic violence crisis support infrastructure, shelter policies, and pet accommodations per zip code.
