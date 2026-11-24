# Run checkpoint (autonomous run started 2026-09-30)

Read this first when resuming. "Hard rule n" below means rule n of this run's instructions (1 no data or secrets, 2 never weaken .gitignore or rules, 3 never push to main or merge, 4 official sources only, no logins, 5 never document how to locate a person or shelter, 6 no speculation about intent, no legal advice), not the numbering in CLAUDE.md. Resume from the first step that is not **done**. Never redo finished work.

## Task 1 — Safe downloader (branch `data/web-sources-fetch`, from `main` at `9f45daa`)
| Step | What | Status |
|---|---|---|
| 1 | Research: Checkbook NYC, OJP/OVC PAWS awards, NY SOS § 459-h (3 subagents) | done (results below) |
| 2 | `scripts/fetch_web_sources.py` | done (offline tests with fake replies in `tests/test_fetch_web_sources.py`; `.gitignore` already had `raw/` and `*.zip`, no change) |
| 3 | Docs: `docs/SOURCES.md` rows W24–W26; `docs/MANUAL_DOWNLOAD_STEPS.md` | done |
| 4 | Review subagent; fix findings | done (31 findings fixed; see below) |
| 5 | Open PR | done: https://github.com/cxpvcvbrx/nyc-dv-crisis-infrastructure/pull/3 (draft) |

## Task 2 — Line-by-line audit (branch `audit/line-by-line`, recreated from `data/web-sources-fetch`)
| Batch | What | Status |
|---|---|---|
| B1 | Repo hygiene | done (7 findings; 1 Critical carry-over needs owner) |
| B2 | `scripts/process_data.py` | done (29 findings, 0 Critical, 4 High; 21 fixed, 8 need owner or are informational; tests in `tests/test_process_data.py`) |
| B3 | fetch scripts and `query_engine.py` | done (17 findings, 0 Critical, 1 High; 14 fixed, 3 need owner) |
| B4 | Docs | done (49 findings, 0 Critical, 2 High; 41 fixed, 8 need owner or local run) |
| B5 | `processed/public/` except contracts | done (3 findings) |
| B6 | Contracts (5,000-row chunks), then approved `processed/` files | done (contracts file no longer tracked, so no chunks to read; 4 findings) |
| B7 | `obsidian_vault_data/` | done (privacy checks clean; accuracy checked in B4) |
| B8 | Compliance matrix, counts, top risks, fix list | done |
| XR | Cross-reference of `CLAIMS_STANDARD_and_SECURITY.md` and the two new docs (owner request) | done (40 items, 1 Critical; see `CROSS_REFERENCE_CLAIMS_STANDARD.md`) |
| PR | Open audit PR | done: https://github.com/cxpvcvbrx/nyc-dv-crisis-infrastructure/pull/4 (draft) |

## Step 4 review (2026-09-30): 31 findings, 0 Critical, 3 High, 11 Medium, 17 Low; all fixed in branch
Hard rule 5 failed before the fixes (RV-01, RV-02); it passes after them. Top 25:
| ID | Sev. | Fix made |
|---|---|---|
| RV-01 | High | Public docs no longer list which fields can reveal sites; generic "rule E" wording only |
| RV-02 | High | `--include-purpose` removed; purpose text can never be requested |
| RV-03 | High | Namespace-safe tag match; replies with no records and no zero count are refused, not saved |
| RV-04 | Medium | Contract IDs and version dropped from requested columns |
| RV-05 | Medium | Manual Checkbook steps: keep-only column list, delete the rest right away |
| RV-06 | Medium | Manual USAspending steps: keep-only column list, delete address columns |
| RV-07 | Medium | iCloud (`Mobile Documents`, `CloudDocs`, `Library/CloudStorage`) and `Box` folder refused; tested |
| RV-08 | Medium | UTC time in file names; create-only writes (never overwrite) |
| RV-09 | Medium | Per-run manifest goes in the zip; cumulative manifest stays local |
| RV-10 | Medium | Exact vendor-name match; look-alike names dropped; tested |
| RV-11 | Medium | Paging follows `record_count` (or reads until empty); `TRUNCATED` status at the page cap |
| RV-12 | Medium | One expected file type per source; challenge/CAPTCHA pages stop the source |
| RV-13 | Medium | CSV needs 2+ rows with consistent columns; `text/plain`/octet-stream no longer accepted |
| RV-14 | Medium | Decision 5 corrected |
| RV-15 | Low | README (English and Español) mentions the new script |
| RV-16 | Low | XML with DOCTYPE/ENTITY refused before parsing |
| RV-17 | Low | `--fiscal-years` validated (2000 to next FY, start <= end, max 15 years) |
| RV-18 | Low | Retry-After honoured (max 60 s) |
| RV-19 | Low | Chunked read with an overall 300 s deadline |
| RV-20 | Low | Retries also cover resets and incomplete reads |
| RV-21 | Low | Final URL after redirect recorded (redacted) |
| RV-22 | Low | Key entry without shell history (`read -s`, `Read-Host -MaskInput`) |
| RV-23 | Low | A zip that fails verification is deleted |
| RV-24 | Low | Offline tests added to the repo; "works with key" reworded as not tested |
| RV-25 | Low | Messages show paths relative to the repo or with `~` |
RV-26 to RV-31 (Low): see `docs/audit/REVIEW_OVERFLOW.md` (all fixed).

## Owner addendum (2026-09-30, applies for the rest of the run)
For small decisions not covered by the instructions: choose the option **most protective of privacy and survivor
safety**, and record the choice and reason here. Do **not** decide alone anything that is irreversible (deleting files,
rewriting git history, force-pushing) or that changes what data is published (adding, removing or un-suppressing
anything in `processed/` or `processed/public/`). The addendum text ended mid-list; anything of similar weight
(merging, closing PRs, posting outside this repo's PRs) is also treated as the owner's decision.

**Review rule (owner, 2026-09-30):** every review subagent uses **Critical** as the top severity (anything that
could expose personal data, a location, or a secret). If a review has more than 25 findings, the top 25 are listed,
the number left out is stated, and the rest go to `docs/audit/REVIEW_OVERFLOW.md`, so nothing is dropped. Review
subagents are read-only, so they return the overflow list and the main session writes the file.

## Step 1 research results (no live request succeeded; this sandbox's network policy blocks all three sites)
| ID | Source | Access | Key? | Format | Status from this sandbox | Expected from owner's computer |
|---|---|---|---|---|---|---|
| W24 | Checkbook NYC (www.checkbooknyc.com) | `POST /api`, XML request body; `type_of_data` Contracts / Spending; paging `records_from` + `max_records` | No | XML | BLOCKED (proxy 403) | Should work (documented public API) |
| W25 | USAspending.gov (api.usaspending.gov) | `POST /api/v2/search/spending_by_award/`, JSON body; `limit`/`page` | No | JSON | BLOCKED (proxy 403) | Should work (documented public API) |
| W25 alt | OJP award data (www.ojp.gov, data.ojp.usdoj.gov) | Award search and a Socrata CSV; dataset ID not confirmed | No | CSV | BLOCKED | MANUAL ONLY until the dataset ID is confirmed |
| W26 | NY Senate web page (www.nysenate.gov) | `GET /legislation/laws/SOS/459-H` | No | HTML | BLOCKED | Should work (one page) |
| W26 | NY Senate Open Legislation API (legislation.nysenate.gov) | `GET /api/3/laws/SOS/459-H?key=` | **Yes, free** | JSON | BLOCKED; NEEDS KEY | Expected to work with `NYSENATE_API_KEY` (not tested) |
Robots.txt and terms of use could not be read for any site (blocked); the owner should check them once before the
first run (listed in the PR). No test samples were saved; the subagents deleted their scratch folders.

## Decisions
1. **Updated 2026-09-30:** the owner added `docs/STANDARDS_AND_ETHICS.md` and `docs/AGGREGATION_RISK.md` to `main`; merged into both branches; B4-01 resolved and both docs re-checked (Round 2 B4 addendum). Original note: they did not exist when this run started. This run does **not** invent them. Standards are taken from the first audit's compliance matrix (`docs/audit/AUDIT_REPORT.md`, batch 8). Writing an aggregation-risk document is left to the owner, because it must not describe specific records or methods (hard rule 5).
2. The first line-by-line audit (95 findings) was merged in PR #2. Its branch name is reused for this second audit (round 2), which is restarted from `data/web-sources-fetch` as the task asks. Round 2 audits the **new and changed** lines in full and re-checks every open round-1 finding. Lines unchanged since round 1 are not re-audited (never redo finished work). Findings get IDs `R2-B<n>-<nn>`.
3. The branch `findings-batch-20260929` exists on the remote. It is not merged, and it is not part of either task. This run leaves it alone.
4. The Critical history rewrite (round-1 findings B1-01, B6-01) needs a force-push to `main`. That is the owner's job (hard rule 3), so it is listed in the final commands.
5. **Checkbook: only the named vendor's records are kept.** The API matches vendor names by their first
   letters, so replies include other vendors. Most protective: drop non-matching records before saving (data
   minimization), using an exact name match (look-alike names are dropped). The REFERENCE file records the SHA-256
   of the reply as received and of the saved file, plus both counts. A reply with no records and no zero record
   count (an error page or unknown layout), or with no vendor field, is **not saved** and is reported as REFUSED.
6. **Checkbook: a fixed, minimal list of columns is requested** (amounts, agency, dates, categories). Columns that
   could identify program sites or open full contract records are never requested (rule E). After review finding
   RV-02 the opt-in flag for purpose text was **removed**: the public script cannot fetch it at all. The reasons for
   each excluded column are deliberately not written in public docs (hard rule 5).
7. **W25 uses USAspending.gov, not the OJP portal,** because it is a documented official API with no key. The OJP
   awards CSV goes to the manual steps, since its dataset ID could not be confirmed.
8. **W26 fetches the web page (HTML) always, and the API only when `NYSENATE_API_KEY` is set.** Without the key,
   that request is skipped and reported as NEEDS KEY; it is not treated as a failure. The key is optional because
   getting one means registering an email address (close to hard rule 4).
9. **Cloud folders refused.** Besides OneDrive (required), the script refuses Dropbox, iCloud (including
   `Mobile Documents` / `CloudDocs` and `Library/CloudStorage`), Google Drive and Box folders, and any path inside
   the repository that is not under `raw/`. Tested in `tests/test_fetch_web_sources.py`.
10. **Each source has one expected file type** (Checkbook XML, USAspending JSON, Senate page HTML, Senate API JSON).
    Anything else, including challenge or CAPTCHA pages, stops that source. XML with DOCTYPE/ENTITY is refused.
11. **Raw files are never overwritten.** File names carry the UTC date and time, and files are opened in
    create-only mode. Each zip holds that run's files and a per-run manifest (`MANIFEST_<time>.csv`); the
    cumulative `MANIFEST.csv` stays local. Manual downloads go in a separate `MANUAL_MANIFEST.csv`.
12. **Manual downloads keep only listed columns.** A manual export contains every column, so the manual steps say
    which columns to keep and to delete the rest right away (RV-05, RV-06).
13. **Review findings over 25 were written to `docs/audit/REVIEW_OVERFLOW.md`** (owner rule).

14. **`query_engine.py` refuses to send anything when it cannot confirm the model is local** (Ollama `/api/show`
    unreachable or reporting a remote model). This is the most protective reading of "local Ollama only".
15. **`query_engine.py` reads only CSVs allowlisted in `.gitignore`.** Local files that were made private (such as
    the contracts table) are no longer summarized.
16. **No User-Agent contact was added** to the web downloader: the only candidates were a personal email (not
    allowed) or a private repository URL. Left for the owner.

17. **Row numbers withheld in the round-1 report.** The run's instructions say to report contract rows by number,
    and the round-1 report listed them. Hard rule 5 and the addendum take priority: while history is uncleaned and
    small cells are still published, those lists point to sensitive rows. They were replaced with "[withheld]".
    This is reversible (git history of this doc), and the fixes are rule-based.
18. **CLAUDE.md:** first left alone (R2-B4-32); edited after the owner asked for links to the two new docs, and the
    wrong "needs raw data" line was corrected at the same time (R2-B4-62).
19. **`fetch_raw_opendata.py` now also refuses cloud-synced folders,** so the README's promise holds for both scripts.

20. **Contract rows are sorted, not stripped of IDs** (R2-B2-01). Removing notice IDs from every row changes what
    is published, so it is the owner's call; sorting removes the neighbour-inference risk without removing data.
21. **The precinct table's animal-crime flag is left as is** (R2-B2-14) for the same reason, and flagged to the owner.
22. **Over-matching withholding patterns are kept** (R2-B2-22): withholding more is the protective direction.
23. **Free-text contract titles are redacted, not blocked,** for emails and phone numbers, so a single title cannot
    stop the whole run; all other columns are blocked.
24. **Cross-reference of `CLAIMS_STANDARD_and_SECURITY.md` (owner request, 2026-09-30):** that file is on the
    unmerged branch `findings-batch-20260929`. Read-only review against `DATA_ARCHITECTURE.md` and
    `SANITIZATION_EXAMPLE.md` (same branch) and this run's docs; the owner's branch is not edited. Results go to
    `docs/audit/CROSS_REFERENCE_CLAIMS_STANDARD.md`.

25. **Stop rule triggered (2026-09-30).** The cross-reference found a Critical item (XR-01, plus XR-03) in docs on
    the owner's unmerged branch `findings-batch-20260929`. The report was pushed first, then the audit PR was
    opened, and the run stops here. The owner's branch was not edited: fixing its tip would not remove the
    content from its history, and deleting or rewriting the branch is irreversible, so it is the owner's decision.

## Blockers
- All three live sources are blocked from this cloud sandbox (proxy 403), so the script cannot be run end to end
  here. It is tested offline with fake replies (`python -m unittest tests/test_fetch_web_sources.py`, no real data); the owner runs it for real on their own computer.

## Responsible disclosure run (2026-09-30), branch `docs/responsible-disclosure`
Stacked on `analysis/cost-of-friction` (PR #9) because the policy links `docs/THREAT_MODEL.md` and uses its severity
scale. Merge PR #9 first.

- [x] Task 1: research (3 subagents). Every official site was blocked by the build environment's proxy; all
  findings are from official-domain search titles and summaries.
- [x] Task 2: `docs/RESPONSIBLE_DISCLOSURE.md`, linked from README (EN/ES), SECURITY.md, STANDARDS_AND_ETHICS,
  AGGREGATION_RISK, THREAT_MODEL and COST_OF_FRICTION. The duplicate disclosure text in those docs was replaced by
  links.
- [x] Task 3: blank templates in `docs/disclosure_templates/` (EN, plus ES for the agency and provider templates).
- [x] Task 4: `TRACKER_TEMPLATE.csv` (headers only), `scripts/new_disclosure_case.py`, 10 tests.
- [x] Task 5: CI check 11 (`check_disclosure.py`), `raw/disclosures/*` added to check 1, check 9 runs the unit tests
  in CI, and the PR template has a new checklist line.
- [x] Reviewer passes (privacy, supply chain, docs and claims, Spanish): 62 findings, 7 High. All High fixed; most
  Medium and Low fixed; the rest listed in `docs/audit/REVIEW_OVERFLOW.md`.
- [x] PR opened.

38. **Breadcrumbs removed (P-01/C-01).** The policy no longer says the audits found real examples in procurement data,
    and its examples no longer name the field or the vendor-provider link. Those lines together pointed to where to look.
39. **Filled-in templates are detected by a placeholder manifest** (`scripts/checks/disclosure_templates.json`): a
    template missing any original placeholder fails CI. A new template must be added to the manifest.
40. **processed/ restored.** A sanitizer run in the cloud session (likely by a review helper) rewrote four
    `processed/` files, and a `git add -A` swept them into PR #9. They were restored to main's versions on both
    branches. From now on files are staged by name, and `git status` is checked before each commit.

Decisions:
32. **No email addresses or phone numbers in the policy.** None could be verified from an official page here, so
    each route is listed by its official page only and marked "needs owner: verify".
33. **The 311 route is the general "City Agency or Worker Feedback" form**, with a no-details message. 311 is a
    fallback only.
34. **Unsure means confidential.** The decision tree treats any doubt as confidential and records "unsure".
35. **CI check 9 (unit tests) added.** This adds a check; nothing is weakened. The tests use no network except a
    local test server.
36. **Case IDs are `C-<year>-<number>`.** The tracker file is `raw/disclosures/tracker.csv`, and the folder is set
    to owner-only permissions where the system allows it.
37. **The owner's five steps** ("look once, decide, contact the publisher, contact the provider, log and follow
    up") became the decision tree in the policy.
## Delta audit 2026-09-30 (baseline 9f45daa..main 84b6218), branch `audit/delta-20260930`
No `audit-YYYYMMDD` tag existed, so the baseline is the audit/line-by-line merge commit 9f45daa.

- [x] Group D1a — findings docs and `reconcile_ll97.py`: FINDING_03, FINDING_04, FINDING_06, POLICY_ANALYSIS,
  `scripts/reconcile_ll97.py` (small counts shown as "<5", neutral wording, not-legal-advice lines, figures aligned
  to 126 / 43 / 106 and 315 awards).
- [x] Group D1b — FINDING_01, FINDING_02, STATUTORY_ANOMALIES_LOG (not-legal-advice lines, 126 floor, S04 resolved, S05 left open on naming)
- [x] Group D2 — README (EN and ES), script references, FINDING_04 blank cells
- [x] Guardrails rerun, AUDIT_REPORT delta section
- [x] PR: https://github.com/cxpvcvbrx/nyc-dv-crisis-infrastructure/pull/8 (opened by the owner from this branch; title and body set)

Decisions:
26. **Per-provider shelter counts removed** from POLICY_ANALYSIS (D1-04). Counting the shelters of named providers
    narrows where a pet-inclusive shelter is; the text now says only that directories do not account for the figure.
27. **Small counts in findings docs shown as "<5"** (D1 group), matching rule F, even where the source report is public.
28. **S05 not marked resolved.** Finding 4 does not state whether the PDFs name the organizations, so S05 stays open
    on that point rather than being closed on inference.
29. **FINDING_02 §4.1 comparison restated.** With the reconciled floor (126 over about three years) the old "more in
    one year" line no longer held; it now says "about as many".
30. **PR #7's text fixes to `SANITIZATION_EXAMPLE.md` and `AUDIT_REPORT.md` copied verbatim**, so both branches
    carry identical lines and merge without conflict.
31. **PDF transcriptions left in `reconcile_ll97.py`** (source values from public PDFs, masked on output). Moving them
    out changes reproducibility; left for the owner (D2-01).
## XR-01 resolution (2026-09-30, branch `fix/xr01-claims-standard`)
41. **The owner asked for all checks to be green before continuing.** CLAIMS_STANDARD_and_SECURITY.md was revised
    for every cross-reference item that lives in it. XR-01 (the B.2 table) was removed rather than reworded,
    because any path-by-path list is a map. CI check 4 now passes on main's content.
42. **gitleaks on main is clean.** The finding seen in a local full-repo scan was in the unmerged #9 branch's
    history, and #9 already carries the allowlist fix.
43. **PR #7 had been merged with check 4 failing** (known at the time, XR-01). This PR clears it.

## Gate 2 (2026-10-05, branch `fix/gate2-approved-files-check`)
44. **process_data.py cannot rebuild the public tables in a cloud session.** raw/ is not there, so every raw source
    is SKIPPED and only the three approved files are rewritten. Those outputs were not committed (CLAUDE.md: cloud
    sessions edit code and docs only; the log would not match the published tables). The owner regenerates locally.
45. **Gap found:** the checks passed on main while `pets_in_shelter_clean_base.csv` showed 85 count cells of 1–4.
    No check covered the approved `processed/` files. New check 12 re-runs the sanitizer's own approved-file step on
    a copy and fails if anything would change. It fails on main until the owner regenerates; that is intended (pause
    rule in PUBLISH_GATES).
46. **Facilities file:** no visible count or capacity under 5, and the DV/shelter rows are borough-level only. It
    still predates the widened shelter filter (R2-B5-01), so a local rebuild is needed anyway.
47. **Local run (owner's machine, pandas 3.0.6) crashed in secondary suppression.** `astype(str)` keeps NaN in
    pandas 3, so joining margin keys failed; with a single-column margin, groupby would also have dropped rows with a
    missing key from the margin (under-suppression). Fixed with `_group_key` (a missing value is its own group) and a
    regression test. Nothing was written: the all-or-nothing guardrail held.
48. **Local run then BLOCKED by rule C** on `city_contract_totals_by_agency_vendor_year.csv`: one vendor name holds a
    "number:number" pattern (very likely not a time). Not changed: relaxing the rule C check or masking the name is an
    owner decision. Until it is settled, no output is regenerated, including `pets_in_shelter_clean_base.csv`
    (87 visible cells of 1–4; check 12 fails). Current public facilities file: no visible count or capacity of 1–4.
