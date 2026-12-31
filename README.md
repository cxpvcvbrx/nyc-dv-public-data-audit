# NYC Domestic Violence Crisis Infrastructure — Public Data Audit

**Language / Idioma:** English · [Español](#español)

> **In memory, and in respect.**
> This work exists because people have been hurt and killed by someone close to them, and because families, children and the animals they loved have lost safety, home and each other. We remember them. We will not turn their lives into case studies. This project uses only public counts, grouped to lower the risk that anyone could be identified.
>
> We write for survivors, for those in an active situation, for the advocates who stand beside them, and for those who can change the systems around them. Their grief, their courage and their own words belong to them.
>
> **Please read this too.**
> - This is not legal advice, and it is not a substitute for an advocate, an attorney or emergency help. Laws and services differ by place and change over time.
> - Public data shows only what was reported and counted. It does not show everyone who was harmed, and it does not explain why numbers differ.
> - If you are in danger now, call 911. For confidential support, call the [National Domestic Violence Hotline](https://www.thehotline.org/) at 800-799-SAFE (7233) or text START to 88788. In New York City, [NYC HOPE](https://www.nyc.gov/nychope) lists local help. If it isn't safe to be seen looking, use a device and account the other person cannot reach ([tips on safer device use](https://www.techsafety.org/)).
> - If you see anything here that could reveal a person or a confidential location, please tell us privately, as described in [`SECURITY.md`](SECURITY.md). Do not post it publicly.

## At a glance
The City counts how many shelter applicants with a pet chose to go without homeless shelter. It publishes those counts in two places, and they don't match. The quarterly counts in its data file add up to **29**. With the City's own reports, they add up to **43**. I found the gap by checking one against the other, row by row ([Finding 4](docs/findings/FINDING_04_data_integrity.md)).

The newer reports are also **hard to find**. That means they are public, but the page where people would look for them doesn't list them or say where they are. It doesn't mean they are missing, or that anyone hid them.

That is the work here. Read what the record says. Test it against its source. Write down what it can't tell us. And keep people safe the whole way through.

- **See the numbers:** [public data dashboard](docs/dashboard/index.html), in English and Spanish. Download the file and open it in your browser.
- **Read the findings:** [what the records show](#findings), and what they don't.
- **See how people are protected:** [privacy and safety](#privacy--safety-first).

## Purpose
Some people have to leave home to be safe from someone who hurts them. Many of them have pets, and many have children. Leaving is harder when a shelter can't take your dog or cat.

New York City shares a lot of public information about help for domestic violence (DV): shelters, services, money and safety. But it is spread out across many websites and reports. This project puts the pieces together to ask simple questions:

- What help does the City say is available for people with pets?
- How much space is there really?
- Who can use it: families, adults on their own, children?
- What do public contract and grant records show about pets and DV shelter?

We only count things. We don't publish anyone's name or home address. We don't guess why things are the way they are; we show what the public records say.

## Research summary
*For reviewers, employers and partners who want the short version.*

**Question.** Does New York City's downloadable data on shelter applicants with pets match the reports the City publishes about the same people and dates?

**Answer.** Not for three quarters in a row. [Finding 4](docs/findings/FINDING_04_data_integrity.md) has every row.

| Verified finding | Detail |
|---|---|
| **Three mismatches, all in fiscal year 2024** | `2024 Qtr 2`, `Qtr 3` and `Qtr 4` (October 2023 to June 2024) differ from the City's PDF reports. Nine of the twelve quarters checked have no conflicting figure. |
| **29 becomes 43** | The file's quarterly rows add up to 29 households that chose to forgo shelter. Using the PDF figures for the quarters checked, the count is 43. The whole difference is in one quarter, January to March 2024: the file shows 0 and the report shows 14. |
| **The rows exist; the reported figures don't appear in them** | The file has a row for every one of these quarters. For `Qtr 2` and `Qtr 3`, the applicant and pet counts in the PDF appear in no row of the file. |
| **Some rows repeat the same figures** | Two pairs of rows match on every field, one of them apart from the applicant total. The record doesn't show why. |

**Method.** I compared two official City publications of the same data, row by row, on three fields. PDF figures were typed in by hand. A [Python script](scripts/reconcile_ll97.py) redoes the matching and the totals, and [tests](tests/test_reconcile_ll97.py) check its arithmetic. I sent the City a correction request on December 26, 2026 ([status](docs/findings/FINDING_04_data_integrity.md#71-asking-the-city-to-correct-it)).

**What I did.** I set the research questions, the privacy rules and what gets published. I ran the pipeline on the raw data on my own computer, opened a City report by hand that automated tools couldn't reach, and reviewed the results.

**What AI did.** Claude wrote and changed much of the code, tests and text, and helped with research and audits. Google Gemini drafted early versions. A local model explains tables but doesn't produce figures ([full disclosure](#ai-assistance--transparency)).

**Limits.**
- The comparison shows that two publications disagree. It doesn't show which one is right, or why. Only the City can say.
- Three newer quarters haven't been compared with a report yet.
- These counts cover people who applied for homeless shelter and reported a pet. They don't measure everyone affected, and they don't cover the City's domestic violence shelters.
- The privacy steps lower the risk of identifying someone. They can't remove it ([remaining risk](docs/AGGREGATION_RISK.md#remaining-risk)).

## What this project is

A privacy-first civic data pipeline. Public NYC datasets go in at one end; aggregate tables designed
to lower the risk of identifying anyone come out the other. The sanitizer enforces seven rules in code and
**refuses to write a file that violates any of them** — the guardrail is a hard failure, not a
warning. Raw data never enters version control. Published files are an explicit allowlist, named one
by one, deny-by-default.

The analysis on top of that pipeline compares what the City is statutorily required to publish
against what it actually publishes, and documents the difference.

| | |
|---|---|
| **Core challenge** | Every input is public, and most look harmless on their own. The risk is *aggregation* — joining public facts until they point at one person or one confidential shelter. The pipeline is designed against that, not against any single field. |
| **Stack** | Python 3.10+, pandas, requests · Socrata / NYC Open Data API · Ollama (local LLM, offline) · HTML/JavaScript dashboard · Git, GitHub Actions |
| **Engineering** | Rule-based sanitizer with pre-write guardrails · deny-by-default `.gitignore` allowlist · provenance logging (source, filter, timestamp, row count, checksum per pull) · manual review of every published file · 13 CI checks on every pull request, including a whole-history secret scan and a small-count check on every published file ([`guardrails.yml`](.github/workflows/guardrails.yml)) · reproduction scripts for Findings 4 and 7 |
| **Governance** | Documented sanitization rules with stated reasons · claims standard with evidence tiers · threat model (who might misuse the data, and how) · logged errors and corrections · bilingual (EN/ES) review of published text |
| **AI posture** | Python computes every number; models never produce figures. Local Ollama only for analysis; cloud models blocked at the analysis layer. All AI output reviewed by me. Errors are logged in place, not quietly fixed. |
| **My role** | I set the questions, the privacy rules and the publishing decisions, ran the pipeline on the raw data, and reviewed the output. AI tools helped write much of the code and text (see [AI Assistance](#ai-assistance--transparency)). |

```mermaid
flowchart LR
    subgraph LOCAL["Local machine only — never committed"]
        A[NYC Open Data<br/>City Record] --> B[raw/<br/>gitignored]
        B --> C{{"process_data.py<br/>rules A–G"}}
        P[DHS PDFs<br/>figures typed in by hand] --> R{{"reconcile_ll97.py"}}
    end
    C -->|"refuses to write<br/>on any violation"| D[processed/public/]
    D --> E{{"manual review<br/>of each file"}}
    E --> F[committed only if<br/>allowlisted by name]
    F --> G[local Ollama · public dashboard]
    F --> H[docs/findings/]
    R --> H
    C -.->|"rows in · rows out<br/>cells suppressed"| L[SANITIZATION_LOG.md]

    style LOCAL fill:#fff4f4,stroke:#c44
    style C fill:#f4f8ff,stroke:#46c
    style E fill:#f4f8ff,stroke:#46c
    style F fill:#f4fff4,stroke:#4a4
```

A worked before-and-after showing each rule firing on a single record:
[`docs/SANITIZATION_EXAMPLE.md`](docs/SANITIZATION_EXAMPLE.md).

### How the work is held together

| Practice | Where it lives |
|---|---|
| **Privacy engineering** — turning legal and ethical limits into rules that code enforces | [`docs/SANITIZATION_RULES.md`](docs/SANITIZATION_RULES.md), `scripts/process_data.py` |
| **Compliance mapping** — matching each control to NIST Privacy Framework, SP 800-122, SP 800-188 and CSF 2.0, and saying where a gap remains | [`docs/STANDARDS_AND_ETHICS.md`](docs/STANDARDS_AND_ETHICS.md), [`docs/audit/AUDIT_REPORT.md`](docs/audit/AUDIT_REPORT.md) |
| **Threat modeling** — misuse paths mapped to MITRE ATT&CK, LINDDUN and CWE, each with its risk to survivors | [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) |
| **Data work in Python** — cleaning, joining and aggregating public datasets with pandas, with small-count suppression | `scripts/process_data.py`, `scripts/compare_dv_pet.py` |
| **Data integrity checks** — reconciling a City open-data file against the City's own PDF reports | [Finding 4](docs/findings/FINDING_04_data_integrity.md), `scripts/reconcile_ll97.py` |
| **Audit and incident response** — a line-by-line audit, a logged privacy incident, a history rewrite and its verification | [`docs/audit/AUDIT_REPORT.md`](docs/audit/AUDIT_REPORT.md), [`DEV_LOG.md`](DEV_LOG.md) |
| **Security automation** — CI guardrails, secret scanning, tests | `.github/workflows/guardrails.yml`, `scripts/checks/`, `tests/` |
| **Legal and policy research** — reading statutes and grant records, and saying what they do not establish | [`docs/findings/`](docs/findings/) |
| **Bilingual technical writing (English and Spanish)** — plain-language text for families, technical text for reviewers | This README, finding summaries in Spanish |

## Findings

Each finding is a standalone document with its own sources, its own stated limits, and an explicit
account of what it does **not** establish. Figures are computed in Python from primary sources.
Findings 4 and 7 have reproduction scripts; the others list their sources and method.

| # | Finding | What it rests on |
|---|---|---|
| [1](docs/findings/FINDING_01_statutory_scope.md) | The City's pet-in-shelter reporting law reaches homeless shelters only. It does not reach domestic violence shelters. | Statutory text, NYC Admin. Code §§ 21-301, 21-327 |
| [2](docs/findings/FINDING_02_federal_funding.md) | A dedicated federal grant program for pet-inclusive DV shelter has existed since 2018. Cities are eligible to apply. A NYC nonprofit has won one. | 34 U.S.C. § 20127; OVC solicitations and award records |
| [3](docs/findings/FINDING_03_contract_record.md) | City contract titles name animal work in about 80 awards, and none of the awards counted is in social services ([how they were counted](docs/findings/FINDING_03_contract_record.md)). | City Record contract awards, 53,447 rows |
| [4](docs/findings/FINDING_04_data_integrity.md) | **The City's machine-readable file does not match its own published PDF reports in three quarters. For two of them, the reported figures appear in no row of the file.** | Eleven DHS PDF reports vs. NYC Open Data `5nux-zfmw`; twelve quarters checked |
| [6](docs/findings/FINDING_06_textual_reading.md) | The statute records no City action, has no value for a pet staying with its household, and never asks why separation occurred. | Local Law 97 of 2021, enacted text |
| [7](docs/findings/FINDING_07_dv_vs_animal_reports.md) | From 2020 to 2023, boroughs with more domestic incident reports also tended to have more 311 animal-abuse reports, mostly because of borough size. The Bronx has the lowest ratio of animal-abuse reports to domestic incident reports. The data shows the difference, not its cause. | ENDGBV fact sheet data, 311 and NYPD tables published here; `scripts/compare_dv_pet.py` |

Supporting analysis: [policy analysis](docs/findings/POLICY_ANALYSIS.md) ·
[statutory anomalies log](docs/findings/STATUTORY_ANOMALIES_LOG.md) ·
[data architecture](docs/DATA_ARCHITECTURE.md) ·
[claims standard and security](docs/CLAIMS_STANDARD_and_SECURITY.md) ·
[cost of friction](docs/COST_OF_FRICTION.md) ·
[threat model](docs/THREAT_MODEL.md) ·
[case study: security friction](docs/CASE_STUDY_SECURITY_FRICTION.md) ·
[responsible disclosure](docs/RESPONSIBLE_DISCLOSURE.md)

*There is no separate Finding 5. That question, a wording error in the law, is noted in
[Finding 1](docs/findings/FINDING_01_statutory_scope.md) §9.*

### If you read only one thing

New York City publishes its Local Law 97 pet data twice — as quarterly PDFs and as a machine-readable
Open Data file. **They disagree.** The quarter of January–March 2024 appears in the City's own PDF,
reporting 17 households with a pet and **14 that chose to forgo shelter** (as recorded on the pet
questionnaire). The Open Data file has a row labeled for that
quarter, but **the report's figures are not in it, or in any other row**. That row shows fewer than 5 households with a pet
and 0 forgoing shelter. Some rows in the file also repeat the same figures. The record does not show why.

The published file reports 29 households forgoing shelter in its quarterly rows (October 2022 on; a separate row for 2022 reports 26 more). Using the PDF
figures for the quarters checked, the count is **43**. See [Finding 4](docs/findings/FINDING_04_data_integrity.md),
reproducible with `python scripts/reconcile_ll97.py` after downloading the Open Data extract (see the
script's usage notes).

### Three cautions for anyone reusing this data

1. **The quarter labels are fiscal, not calendar.** `2026 Qtr 1` is **July–September 2025**. The file
   carries no field saying so. A chart built without the conversion is mislabeled by up to six months.
2. **The borough field is not where survivors live.** The City's PDFs state that borough of entry is
   *"based on the intake center location."* Do not map it as client geography. This project does not
   publish a borough map of this dataset.
3. **These totals are not final.** They count only the people the City recorded, and they could change. On December 26, 2026, the City's file had fifteen quarterly rows.
   Twelve have been checked against a PDF. The three newest have not been checked yet.

## Privacy & Safety First
Survivor safety comes before analytical convenience. Every design decision follows from that.

- **Public sources only.** We use no case records and no data about individual survivors. We did not get personal information through public-records requests (FOIL, New York's Freedom of Information Law).
- **Raw data never leaves the local computer.** The `raw/` folder is excluded from version control. The download scripts save only to `raw/` and refuse to run if that folder is inside a cloud-synced folder such as OneDrive.
- **Allowlist publishing.** A file is published only after a privacy review. It must also be named, one by one, in `.gitignore`. This applies to `processed/` and to `processed/public/`.
- **Sanitization rules** (enforced in code for `processed/public/` and for the count columns of the approved files in `processed/`):
  - **A — Direct identifiers:** removed (names, phone numbers, emails, record numbers that let someone look up the original record). Exception: public organization hotlines in `processed/`.
  - **B — Location:** no street addresses, coordinates, or building/lot numbers. Geography is limited to ZIP code, community district, police precinct, or borough. ZIP codes that cover a single building or institution are grouped as "Other".
  - **C — Time:** no exact times; dates are reduced to the year. Exception: the citywide pets-in-shelter report is shown by quarter, as the City publishes it.
  - **D — Funding:** contract amounts are published as totals by agency, vendor, category, and year — they are public accountability data.
  - **E — Shelter details:** nothing that could help locate a confidential shelter or narrow down which shelters accept pets. Shelter-related facilities are shown by borough only; contract titles are never published.
  - **F — Small counts:** any count below 5 is hidden ("suppressed"). A hidden cell means the true count is between 1 and 4. A few more cells are hidden on purpose ("secondary suppression") to make the small ones harder to work out by subtraction. The approved files in `processed/` follow the same rule. *Correction, December 2026:* earlier versions of one table (`processed/equity_nyc_clean_base.csv`, indicators from a City report) showed 810 counts from 1 to 4 because a check missed some labels. The current file hides them; the earlier versions are still in this repository's history. None of them is about domestic violence, and none names a person.
  - **G — Demographics:** age, sex, and race are published by borough only.
  - Full rules, reasons, and per-dataset decisions: [`docs/SANITIZATION_RULES.md`](docs/SANITIZATION_RULES.md).
- **Main risk:** every input is already public. The danger is *aggregation*: joining public records that look harmless until they point to one survivor. Risk types and what we do about each: [`docs/AGGREGATION_RISK.md`](docs/AGGREGATION_RISK.md).
- **Standards and ethics:** which laws and standards apply directly and which are adopted voluntarily, and our ethical commitments: [`docs/STANDARDS_AND_ETHICS.md`](docs/STANDARDS_AND_ETHICS.md). This is not legal advice.
- **Responsible disclosure:** if a public record could expose a survivor or a confidential shelter, it is reported privately to the publisher and never published, not even after it is fixed ([`docs/RESPONSIBLE_DISCLOSURE.md`](docs/RESPONSIBLE_DISCLOSURE.md), with blank templates).
- **Threat model and cost of friction:** how public data could be misused, with each risk labeled by a standard security ID and by its risk to survivors ([`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md)); and how obstacles on public help websites add up to harm, measured with passive, one-visit-per-page checks whose per-site results are never published ([`docs/COST_OF_FRICTION.md`](docs/COST_OF_FRICTION.md)).
- **A cost this project states openly:** suppressing counts under 5 lowers the risk to individuals and, in a dataset this small, also hides much of it. The method that makes publication safer is the same method that makes the population statistically invisible. See [`docs/DATA_ARCHITECTURE.md`](docs/DATA_ARCHITECTURE.md) §2.1.
- **Audit:** a line-by-line privacy and security audit is in [`docs/audit/AUDIT_REPORT.md`](docs/audit/AUDIT_REPORT.md), with open items the owner still has to resolve.

## What's in This Repository
| Path | Contents |
|---|---|
| `docs/findings/` | The findings above, each standalone and sourced |
| `docs/dashboard/` | Public dashboard in English and Spanish, built by `scripts/build_dashboard.py` from the published tables |
| `processed/public/` | Aggregate tables written by `scripts/process_data.py` after all rules and checks pass |
| `processed/` | Four other datasets approved by name in `.gitignore` (see the audit report for their review status) |
| `scripts/process_data.py` | The sanitizer: applies rules A–G and refuses to write a file that breaks them |
| `scripts/reconcile_ll97.py` | Reproduces Finding 4: compares the Open Data extract against the City's own PDF reports |
| `scripts/CL_finding_arithmetic.py` | Produces every derived number in the queued findings from quoted published figures; flags bounds and unverified inputs (e.g. the "17 of 54" figure, D11) at the point of use |
| `scripts/fetch_raw_opendata.py` | Downloads NYC Open Data sources into `raw/` (local only); logs source, filters, time, row count, and checksum for every pull |
| `scripts/fetch_web_sources.py` | Downloads three official web sources (Checkbook NYC, federal award data, NY State law text; `docs/SOURCES.md` W24–W26) into `raw/web_intake/` (local only), with the same logging. Manual steps: `docs/MANUAL_DOWNLOAD_STEPS.md` |
| `scripts/query_engine.py` | Asks a local AI model neutral questions about the public tables; all numbers are computed by Python first |
| `scripts/check_resource_friction.py` | Passive check of public help pages (one visit per page): loads, HTTPS, quick-exit control, safety text, third-party scripts, languages offered. Per-site results stay in `raw/friction/`; only aggregated counts can be published |
| `docs/STANDARDS_AND_ETHICS.md` | Which laws and standards apply, and the project's ethical commitments |
| `docs/AGGREGATION_RISK.md` | Types of aggregation risk found and how each is handled (no specific records) |
| `docs/THREAT_MODEL.md` | Threat model: adversary, reconnaissance mapped to ATT&CK and LINDDUN, weakness register with CWE IDs |
| `docs/COST_OF_FRICTION.md` | How friction on public help resources compounds harm, and how it is measured |
| `docs/PET_CRISIS_WORKFLOW.md` | De-identified, illustrative DV and pet crisis workflow (role-based steps and the first 48 hours); not legal advice |
| `docs/RESPONSIBLE_DISCLOSURE.md` | How problems in other organizations' public records are reported privately; blank templates in `docs/disclosure_templates/` |
| `scripts/new_disclosure_case.py` | Opens a case in the private tracker `raw/disclosures/tracker.csv` (never committed) |
| `data_schema/friction_log_schema.md` | Columns for the private friction log (guide: `docs/FRICTION_LOG_GUIDE.md`) |
| `docs/SANITIZATION_RULES.md` | The privacy rules and the reasons for them |
| `docs/SOURCES.md` | Every source, dataset ID, filter, and known overlap between datasets |
| `docs/SOURCE_REGISTER.md` | Register of each website used: terms of use, robots.txt result, reuse terms, and a dated visit log |
| `docs/raw_references/` | Descriptions (no data) of the raw files that were downloaded by hand |
| `SECURITY.md` | How to report a safety or security problem privately |
| `docs/audit/` | Audit report, checkpoints, and review overflow |
| `obsidian_vault_data/dataset_audit_*.md` | Written audits of each dataset: history, columns, gaps, and biases |
| `CLAUDE.md` | Rules for AI coding sessions in this repository |

**Published datasets:**
- `processed/` — ENDGBV annual fact sheet, NYC equity indicators, HRA DV partner phone numbers (not a crisis list, and not re-checked; for help now, see the top of this page), Local Law 97 of 2021 pets-in-shelter report.
- `processed/public/` — 311 animal-abuse reports (by ZIP and by precinct, per year); animal-related 311 complaints (by community board, per year); NYPD arrests (by precinct and offense; demographics by borough only); NYPD animal-cruelty arrests (by borough); and city facilities (by district and type; shelter-related ones by borough only). City contract totals (by agency, vendor, category and year; no titles) stay private until the owner reviews the regenerated file. Each run writes `SANITIZATION_LOG.md` with rows in, rows out, and hidden cells.

## Pipeline
1. **Collect (local only):** public datasets are downloaded into `raw/`. `fetch_raw_opendata.py` does this for the NYC Open Data sources and `fetch_web_sources.py` for the web sources W24–W26 in `docs/SOURCES.md`. Some raw files used by the sanitizer were downloaded by hand; their sources are being added to `docs/SOURCES.md`.
2. **Sanitize:** `process_data.py` applies rules A–G, groups data into larger areas to lower the risk of identifying anyone, and hides counts under 5. Before writing any file it stops if it finds a forbidden column (such as an address, coordinate, record number, or contact field), a date with a time of day, demographics below borough level, or a visible count under 5. This is done in code, not by an AI model, so it can be repeated and checked.
3. **Review:** a person reads the outputs before they are committed, including a bilingual (English/Spanish) review of text fields.
4. **Analyze:** a [public dashboard](docs/dashboard/index.html), built by `scripts/build_dashboard.py` from the published tables only, and a local, offline AI model (Ollama). Raw data is never sent to cloud AI services; cloud AI (Claude) works only with the files in this repository.

**Run it** (Python 3.10 or newer, with `pandas` 2.0 or newer and `requests`; last tested with `pip install "pandas==3.0.6" "requests==2.33.1"`):
```
python scripts/fetch_web_sources.py --dry-run     # list the web-source requests (W24-W26); add --source all to download
python scripts/fetch_raw_opendata.py              # download into raw/ (needs internet)
python scripts/process_data.py                    # rebuild processed/public/ (needs raw/)
python scripts/reconcile_ll97.py                  # reproduce Finding 4 (needs the Open Data extract in raw/)
python scripts/CL_finding_arithmetic.py           # print every derived number in the findings (no data needed)
python scripts/query_engine.py --show-context     # see the numbers the AI model would get
python scripts/check_resource_friction.py --dry-run  # list the pages in raw/friction/targets.csv; no requests
python -m unittest discover -s tests               # offline tests
```

## AI Assistance & Transparency
This project was built with AI help. In full:
- Earlier versions of the scripts and this README were drafted with Google Gemini, including helper `.py` files used to update documentation.
- Claude (Anthropic) helped with source research, privacy reviews and audits of the repository, the findings documents, and this README. It also wrote and changed much of the code, the tests and the dashboard, so most commits here carry its name. These sessions can read the files published here.
- A local model through Ollama runs offline. It summarizes documentation and explains the public tables through `scripts/query_engine.py`. Python computes every number first; the model only explains them, and its output is a draft. The default local model is Meta's `llama3.2`, run through Ollama; any other local model can be chosen with `OLLAMA_MODEL`, and cloud models are blocked.

The author reviews all AI output. Privacy decisions and sanitization rules are made and checked by the author, not handed to a model.

**Errors are logged, not quietly fixed.** Where an analysis in this repository produced a wrong number, the error and its cause are recorded in the finding that carried it — see Finding 3 §5 and Finding 6 §4. A repository that never records a mistake is not a repository that never made one.

### How I build with AI

I use AI as a fast pair of hands, not as the decision-maker. My workflow:

1. **I set the rules.** The privacy rules, the questions and what may be published are my decisions, written down in [`docs/SANITIZATION_RULES.md`](docs/SANITIZATION_RULES.md). An early version of this project let too much detail through. I took it private and rebuilt it around those written rules.
2. **Code enforces the rules, not the model.** The sanitizer refuses to write a file that breaks a rule, and 13 CI checks run on every pull request (12 can block it; the reading-level check only advises). AI-written code goes through the same checks as mine.
3. **Numbers come from Python, never from a model.** Models explain figures; they don't produce them. Cloud models are blocked at the analysis layer.
4. **I decide what is published.** Every published file is reviewed by hand and allowlisted by name.
5. **Mistakes are logged in the open.** When an analysis produced a wrong number, the cause was recorded in place (Finding 3 §5, Finding 6 §4).

**Why it is built this way:** AI let one person build a pipeline, an audit, a threat model and bilingual documentation. The guardrails are there because fast work can still be wrong, and the people behind this data would pay for the mistake.

## Limitations
- Public data shows only what agencies collect and release. Missing data does not mean missing need.
- Datasets use different areas, time periods, and definitions. Overlaps are documented, not silently merged.
- Some sources are PDFs or press releases. Their figures are typed in by hand and still need to be checked against the original.
- Hiding small counts lowers the risk of identifying someone but does not remove it (see `docs/SANITIZATION_RULES.md`, section 6).
- **Grouped by year for privacy, not because the sources are yearly.** Some sources update continually or every quarter; this project reduces time to the year so exact timing can't help confirm one household's move. Each source's own schedule is listed in [`docs/SOURCES.md`](docs/SOURCES.md#how-often-each-source-publishes-and-how-it-is-shown-here).
- **This project controls only what it publishes.** The original public sources remain available, and anyone can filter them directly.
- **This project measures records, not need.** Everything here begins after a person has already applied for shelter. Anyone deterred earlier — by a pet policy, a waitlist, or anything else — is outside every dataset used here, by construction. See [Finding 6](docs/findings/FINDING_06_textual_reading.md) §3.1.

## Open work
- Compare the three newest Local Law 97 quarters with their reports (Finding 4 §7 — the highest-value open task).
- New York State layer: OPDV and OCFS reporting requirements, unexamined so far.
- Private philanthropic funding of pet-inclusive DV sheltering, not yet documented here.
- Co-occurring conditions: DV rarely presents alone, and no dataset used here disaggregates it.
- Comparison jurisdictions, including states with stronger pet-protection statutes than New York's.
- Full Spanish translation of the findings documents.

## Words Used Here
- **Aggregate / aggregation:** adding records up into totals (for example, reports per borough per year). The *aggregation risk* is the opposite: joining separate public facts until they point to one person or place.
- **Suppressed:** a count under 5 that is hidden. The file shows a blank and `suppressed = True`.
- **Borough / community district / precinct / ZIP code:** areas of New York City, from largest to smallest. There are 5 boroughs, 59 community districts, and 78 police precincts (including the newer 116th Precinct in Queens).
- **Fiscal year:** New York City's budget year, running July 1 to June 30. A quarter labeled `Qtr 1` of fiscal year 2026 is July–September **2025**.
- **PD code:** the NYPD's code for a type of offense.
- **Raw data:** files exactly as downloaded. They stay on the local computer and are never published.

## License
Code is under the [MIT License](LICENSE). The writing is under [CC BY 4.0](LICENSE-DOCS.md): use it, and give credit. No rights are claimed in public data; its publishers' terms, if any, apply.

## Author
**Denise Cabral** — Secure Data Infrastructure & Cybersecurity.

I came to security and data work from administration and operations in disaster relief and higher education, where I learned compliance by doing it. I build data systems for high-stakes, regulated settings that serve people at risk, and I write about them in English and Spanish.

This project is mine to steer: the questions, the rules, and what gets published. No agency or organization directs it.

My work reaches past this one subject, into data pipelines, privacy, data quality and security. If you are building something that calls for this kind of care, I'm glad to talk: [LinkedIn](https://www.linkedin.com/in/denise--cabral).

The people behind these numbers are not a selling point. This work is here for them first.

Certifications: CompTIA CySA+ · Splunk Core · GIAC GFACT.

---

## Español

> **En memoria y con respeto.**
> Este trabajo existe porque hay personas que han sido lastimadas o asesinadas por alguien cercano, y porque familias, niñas, niños y los animales que amaban han perdido su seguridad, su hogar y su compañía. Las recordamos. No vamos a convertir sus vidas en casos de estudio. Este proyecto usa solamente conteos públicos, agrupados para reducir el riesgo de que se pueda identificar a alguien.
>
> Escribimos para las personas sobrevivientes, para las defensoras y los defensores que las acompañan, y para quienes pueden cambiar los sistemas que las rodean. Su dolor, su valentía y sus propias palabras les pertenecen.
>
> **Por favor lean también esto.**
> - Esto no es asesoría legal ni reemplaza a una persona defensora, un abogado o una abogada, ni la ayuda de emergencia. Las leyes y los servicios cambian según el lugar y con el tiempo.
> - Los datos públicos muestran solo lo que se denunció y se contó. No muestran a todas las personas que sufrieron daño ni explican por qué los números son distintos.
> - Si están en peligro ahora, llamen al 911. Para apoyo confidencial, llamen a la [Línea Nacional contra la Violencia Doméstica](https://espanol.thehotline.org/) al 800-799-SAFE (7233) o envíen START por mensaje de texto al 88788. En la Ciudad de Nueva York, [NYC HOPE](https://www.nyc.gov/nychope) reúne ayuda local. Si no es seguro que las vean buscando ayuda, usen un celular y una cuenta que la otra persona no pueda ver ([consejos para usar los dispositivos con más seguridad](https://www.techsafety.org/), en inglés).
> - Si ven aquí algo que pueda revelar a una persona o un lugar confidencial, avísennos en privado, como se explica en [`SECURITY.md`](SECURITY.md). No lo publiquen.

**Versión en español.** Los documentos de hallazgos (`docs/findings/`) están en inglés; su traducción
completa está en curso y aparece en la lista de trabajo pendiente.

### En pocas palabras

La Ciudad cuenta cuántas personas que solicitaron albergue con una mascota decidieron renunciar al albergue para personas sin hogar. Publica esas cifras en dos lugares, y no coinciden. Las cifras trimestrales de su archivo de datos suman **29**. Con los informes de la propia Ciudad, suman **43**. Encontré la diferencia al comparar uno con otro, fila por fila ([Hallazgo 4](docs/findings/FINDING_04_data_integrity.md), en inglés).

Los informes más nuevos también son **difíciles de encontrar**. Eso significa que son públicos, pero la página donde la gente los buscaría no los incluye ni dice dónde están. No significa que falten, ni que alguien los haya escondido.

Ese es el trabajo aquí. Leer lo que dice el registro. Compararlo con su fuente. Escribir lo que no puede decirnos. Y cuidar a las personas en todo momento.

- **Vean las cifras:** [panel de datos públicos](docs/dashboard/index.html), en español y en inglés. Descarguen el archivo y ábranlo en su navegador.
- **Lean los hallazgos:** [lo que muestran los registros](#hallazgos), y lo que no.
- **Vean cómo se protege a las personas:** [privacidad y seguridad](#privacidad-y-seguridad-ante-todo).

### Propósito

Algunas personas tienen que irse de su casa para estar a salvo de alguien que les hace daño. Muchas tienen mascotas, y muchas tienen niñas y niños. Irse es más difícil cuando un albergue no acepta a su perro o a su gato.

La Ciudad de Nueva York comparte mucha información pública sobre la ayuda para la violencia doméstica: albergues, servicios, dinero y seguridad. Pero está repartida en muchos sitios web e informes. Este proyecto junta las piezas para hacer preguntas sencillas:

- ¿Qué ayuda dice la Ciudad que existe para personas con mascotas?
- ¿Cuánto espacio hay de verdad?
- ¿Quién puede usarla: familias, personas adultas solas, niñas y niños?
- ¿A dónde va el dinero público?

Solo contamos. No publicamos el nombre ni la dirección de la casa de nadie. No adivinamos por qué las cosas son como son; mostramos lo que dicen los registros públicos.

### Resumen de la investigación
*Para quienes revisan, contratan o colaboran y quieren la versión corta.*

**Pregunta.** ¿Los datos descargables de la Ciudad sobre solicitantes de albergue con mascotas coinciden con los informes que la Ciudad publica sobre las mismas personas y fechas?

**Respuesta.** No en tres trimestres seguidos. El [Hallazgo 4](docs/findings/FINDING_04_data_integrity.md) (en inglés) muestra cada fila.

| Hallazgo verificado | Detalle |
|---|---|
| **Tres diferencias, todas en el año fiscal 2024** | `2024 Qtr 2`, `Qtr 3` y `Qtr 4` (octubre de 2023 a junio de 2024) no coinciden con los informes en PDF de la Ciudad. Nueve de los doce trimestres revisados no tienen ninguna cifra en conflicto. |
| **De 29 a 43** | Las filas trimestrales del archivo suman 29 hogares que decidieron renunciar al albergue. Con las cifras de los PDF para los trimestres revisados, son 43. Toda la diferencia está en un trimestre, de enero a marzo de 2024: el archivo muestra 0 y el informe muestra 14. |
| **Las filas existen; las cifras de los informes no aparecen en ellas** | El archivo tiene una fila para cada uno de estos trimestres. Para `Qtr 2` y `Qtr 3`, los conteos de solicitantes y de mascotas del PDF no aparecen en ninguna fila del archivo. |
| **Algunas filas repiten las mismas cifras** | Dos pares de filas coinciden en todos los campos; en uno de ellos solo cambia el total de solicitantes. El registro no muestra por qué. |

**Método.** Comparé dos publicaciones oficiales de la Ciudad con los mismos datos, fila por fila, en tres campos. Las cifras de los PDF se escribieron a mano. Un [programa en Python](scripts/reconcile_ll97.py) repite la comparación y los totales, y unas [pruebas](tests/test_reconcile_ll97.py) revisan sus cálculos. Le envié a la Ciudad una solicitud de corrección el 26 de diciembre de 2026.

**Lo que hice yo.** Definí las preguntas, las reglas de privacidad y lo que se publica. Procesé los datos originales en mi propia computadora, abrí a mano un informe de la Ciudad al que las herramientas automáticas no podían entrar, y revisé los resultados.

**Lo que hizo la inteligencia artificial.** Claude escribió y cambió gran parte del código, las pruebas y los textos, y ayudó con la investigación y las auditorías. Google Gemini redactó versiones iniciales. Un modelo local explica las tablas, pero no produce cifras ([más detalles](#uso-de-inteligencia-artificial)).

**Límites.**
- La comparación muestra que dos publicaciones no coinciden. No muestra cuál es la correcta ni por qué. Solo la Ciudad puede decirlo.
- Tres trimestres más recientes todavía no se han comparado con un informe.
- Estos conteos incluyen a personas que solicitaron albergue para personas sin hogar y dijeron tener una mascota. No miden a todas las personas afectadas ni incluyen los albergues de la Ciudad para sobrevivientes de violencia doméstica.
- Las medidas de privacidad reducen el riesgo de identificar a alguien. No pueden eliminarlo.

### Hallazgos

| # | Hallazgo | En qué se basa |
|---|---|---|
| [1](docs/findings/FINDING_01_statutory_scope.md) | La ley municipal que exige informar sobre mascotas en albergues abarca únicamente los albergues para personas sin hogar. No abarca los albergues para sobrevivientes de violencia doméstica. | Texto legal, Código Administrativo de NYC §§ 21-301, 21-327 |
| [2](docs/findings/FINDING_02_federal_funding.md) | Desde 2018 existe un programa federal de subvenciones dedicado específicamente a albergues para sobrevivientes con mascotas. Las ciudades pueden solicitar sus subvenciones. Una organización sin fines de lucro de Nueva York ya recibió una de ellas. | 34 U.S.C. § 20127; convocatorias y registros de adjudicación de la OVC |
| [3](docs/findings/FINDING_03_contract_record.md) | La Ciudad detalla trabajo relacionado con animales en los títulos de unos 80 contratos, y ninguno de los contados es de servicios sociales ([cómo se contaron](docs/findings/FINDING_03_contract_record.md), en inglés). | Registro de contratos del City Record, 53,447 filas |
| [4](docs/findings/FINDING_04_data_integrity.md) | **El archivo de datos abiertos de la Ciudad no coincide con los informes en PDF de la propia Ciudad en tres trimestres. En dos de ellos, las cifras del informe no aparecen en ninguna fila del archivo.** | Once informes en PDF del DHS frente a NYC Open Data `5nux-zfmw`; se verificaron doce trimestres |
| [6](docs/findings/FINDING_06_textual_reading.md) | La ley no registra ninguna acción de la Ciudad, no tiene ninguna opción para que la mascota permanezca con su familia, y nunca pregunta por qué ocurrió la separación. | Ley Local 97 de 2021, texto promulgado |
| [7](docs/findings/FINDING_07_dv_vs_animal_reports.md) | De 2020 a 2023, los condados con más informes de incidentes domésticos también tendían a tener más denuncias de maltrato animal al 311, sobre todo por el tamaño de cada condado. El Bronx tiene la razón más baja entre denuncias de maltrato animal e informes de incidentes domésticos. Los datos muestran la diferencia, no su causa. | Datos de ENDGBV y tablas del 311 y de la policía (NYPD) publicadas aquí; `scripts/compare_dv_pet.py` |

### Lo más importante

La Ciudad de Nueva York publica los datos de la Ley Local 97 sobre mascotas de dos maneras: como
informes trimestrales en PDF y como un archivo de datos abiertos. **No coinciden.** El trimestre de
enero a marzo de 2024 aparece en el PDF de la propia Ciudad, con 17 hogares con mascota y **14 que
decidieron renunciar al albergue** (según lo registrado en el cuestionario sobre mascotas). El archivo de datos abiertos
tiene una fila para ese trimestre, pero **las cifras del informe no están en ella ni en ninguna otra fila**. Esa fila muestra
menos de 5 hogares con mascota y 0 que renunciaron al albergue. Algunas filas del archivo también repiten las mismas
cifras. El registro no muestra por qué.

El archivo publicado reporta 29 hogares que renunciaron al albergue en sus filas trimestrales (desde octubre de 2022; una fila aparte de 2022 reporta 26 más). Con las cifras de los PDF para los
trimestres revisados, el total es **43**.

### Tres advertencias para quien reutilice estos datos

1. **Las etiquetas de trimestre son del año fiscal, no del calendario.** `2026 Qtr 1` corresponde a
   **julio–septiembre de 2025**. El archivo no incluye ningún campo que lo indique. Una gráfica hecha
   sin esta conversión queda mal etiquetada hasta por seis meses.
2. **El campo de condado (*borough*) no indica dónde viven las personas sobrevivientes.** Los PDF de
   la Ciudad señalan que el condado de entrada *"se basa en la ubicación del centro de admisión"*. No
   debe usarse como geografía de las personas atendidas. Este proyecto no publica ningún mapa por
   condado de este conjunto de datos.
3. **Estos totales no son definitivos.** Cuentan solo a las personas que la Ciudad registró, y podrían cambiar. El 26 de diciembre de 2026, el archivo de la Ciudad tenía
   quince filas trimestrales. Doce se verificaron contra un PDF. Las tres más recientes
   todavía no se han verificado.

### Privacidad y seguridad ante todo

La seguridad de las personas sobrevivientes está por encima de la comodidad analítica.

- Solo se usan fuentes públicas. No se usan expedientes de casos ni información sobre personas
  identificables.
- Los datos sin procesar nunca salen de la computadora local. Los programas que descargan datos (`fetch_raw_opendata.py` y `fetch_web_sources.py`) guardan todo en la carpeta local `raw/` y no permiten guardar en carpetas que se sincronizan con la nube, como OneDrive.
- Se eliminan nombres, números de teléfono, correos electrónicos y números de registro. (Las líneas de ayuda públicas de las organizaciones se mantienen a propósito).
- No se publican direcciones, coordenadas, la hora exacta de los reportes ni ninguna información que
  pueda ayudar a ubicar un albergue (refugio) confidencial. Las fechas se reducen al año, excepto en el informe municipal de mascotas en albergues, que se muestra por trimestre. Los contratos se publican solo como totales (por dependencia, proveedor, categoría y año), sin títulos.
- Las cifras menores de 5 se ocultan, y se ocultan algunas más a propósito para que sea más difícil calcularlas por resta. Esto también se aplica a los archivos aprobados en `processed/`. Los datos de edad, sexo y raza se publican solo por condado. Los códigos postales que corresponden a un solo edificio se agrupan como "Otro".
- *Corrección, diciembre de 2026:* versiones anteriores de una tabla (`processed/equity_nyc_clean_base.csv`, con indicadores de un informe de la Ciudad) mostraban 810 cifras de 1 a 4 porque una revisión no detectó algunas etiquetas. El archivo actual las oculta; las versiones anteriores siguen en el historial de este repositorio. Ninguna trata de violencia doméstica ni nombra a una persona.
- Las reglas de protección de datos (reglas A–G) se aplican con código a los archivos de `processed/public/`,
  no con inteligencia artificial. Los archivos aprobados en `processed/` también se revisan con código.
- Un archivo solo se publica después de una revisión de privacidad y si aparece por nombre en `.gitignore`.
- **Riesgo principal:** todos los datos ya son públicos. El peligro es combinar datos que parecen inofensivos hasta señalar a una persona o un lugar. Más detalles (en inglés): `docs/AGGREGATION_RISK.md`.
- **Divulgación responsable:** si un registro público puede revelar a una persona sobreviviente o un albergue confidencial, se avisa en privado a quien lo publicó y nunca se publica, ni siquiera después de corregirse. Más detalles: [`docs/RESPONSIBLE_DISCLOSURE.md`](docs/RESPONSIBLE_DISCLOSURE.md) (incluye un resumen en español y plantillas en español).
- **Modelo de amenazas y costo de la fricción:** cómo podrían usarse mal los datos públicos y cómo los obstáculos en los sitios web de ayuda se suman hasta causar daño. La herramienta de este proyecto visita cada página pública una sola vez y nunca publica resultados por sitio. Más detalles (en inglés): [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) y [`docs/COST_OF_FRICTION.md`](docs/COST_OF_FRICTION.md) (este último incluye un resumen en español).
- **Flujo de trabajo de crisis con mascotas:** ejemplo desidentificado, por funciones, de cómo una persona defensora y una persona sobreviviente pueden actuar en las primeras 48 horas; no es asesoría legal. Más detalles: [`docs/PET_CRISIS_WORKFLOW.md`](docs/PET_CRISIS_WORKFLOW.md) (incluye un resumen en español).
- **Un costo que este proyecto reconoce abiertamente:** ocultar las cifras menores de 5 reduce el riesgo para las
  personas y, en un conjunto de datos tan pequeño, también oculta buena parte de él. El mismo método que hace más segura la publicación es el que
  vuelve estadísticamente invisible a esta población.

### Límites de este trabajo

- Los datos públicos muestran solo lo que las dependencias recopilan y divulgan. Que falten datos
  no significa que falte necesidad.
- Los conjuntos de datos usan áreas, periodos y definiciones distintos. Las superposiciones se
  documentan; no se combinan en silencio.
- **Este proyecto mide registros, no necesidad.** Todo lo que aparece aquí comienza después de que
  una persona ya solicitó albergue. Quien haya desistido antes — por una política sobre mascotas, por
  una lista de espera o por cualquier otra razón — queda fuera de todos estos datos por construcción.
- Ocultar cifras pequeñas reduce el riesgo de identificar a alguien, pero no lo elimina.
- **Los datos se agrupan por año para proteger la privacidad, no porque las fuentes sean anuales.** Algunas fuentes se actualizan de forma continua o cada trimestre; este proyecto reduce el tiempo al año para que la fecha exacta no ayude a confirmar la mudanza de un hogar. El calendario de cada fuente está en `docs/SOURCES.md` (en inglés).
- **Este proyecto solo controla lo que publica.** Las fuentes públicas originales siguen disponibles y cualquier persona puede filtrarlas directamente.
- Algunas leyes y normas aplican directamente; otras (como el Marco de Privacidad del NIST) se adoptan de forma voluntaria; esto no es asesoría legal. Más detalles (en inglés): `docs/STANDARDS_AND_ETHICS.md`.

### Uso de inteligencia artificial

La autora definió las preguntas, las reglas de privacidad y qué se publica, y procesó los datos originales en su computadora.
El proyecto se hizo con ayuda de herramientas de inteligencia artificial (Google Gemini, Claude de
Anthropic y un modelo local con Ollama). Python calcula todas las cifras; el modelo solo las explica,
y la autora revisa todo el resultado antes de usarlo. **Los errores se documentan, no se corrigen
en silencio:** cuando un análisis produjo una cifra equivocada, el error y su causa quedan
registrados en el hallazgo correspondiente. El modelo local predeterminado es `llama3.2` (de Meta), que se ejecuta con
Ollama; los modelos en la nube están bloqueados. Claude también escribió y cambió gran parte del código, las pruebas y el panel de datos; por eso la mayoría de los cambios registrados aquí llevan su nombre. Sus sesiones pueden leer
los archivos publicados aquí.

**Registro de fuentes:** antes de usar un sitio web nuevo se leen sus términos de uso y su `robots.txt`, y el resultado y la fecha de cada visita se anotan en [`docs/SOURCE_REGISTER.md`](docs/SOURCE_REGISTER.md) (en inglés).

**Auditoría:** la auditoría de privacidad y seguridad está en `docs/audit/AUDIT_REPORT.md` (en inglés).

#### Cómo trabajo con inteligencia artificial

Uso la inteligencia artificial como un par de manos rápidas, no como quien toma las decisiones. Así trabajo:

1. **Yo fijo las reglas.** Las reglas de privacidad, las preguntas y lo que se publica son decisiones mías, escritas en [`docs/SANITIZATION_RULES.md`](docs/SANITIZATION_RULES.md) (en inglés). Una versión anterior de este proyecto dejó pasar demasiados detalles. La hice privada y la reconstruí a partir de esas reglas escritas.
2. **El código hace cumplir las reglas, no el modelo.** El programa de limpieza se niega a escribir un archivo que rompa una regla, y 13 controles automáticos (CI) se ejecutan en cada pull request (12 pueden bloquearlo; el de nivel de lectura solo da consejos). El código escrito con IA pasa por los mismos controles que el mío.
3. **Las cifras salen de Python, nunca de un modelo.** Los modelos explican las cifras; no las producen. Los modelos en la nube están bloqueados en la capa de análisis.
4. **Yo decido qué se publica.** Cada archivo publicado se revisa a mano y se autoriza por nombre.
5. **Los errores se registran a la vista de todos.** Cuando un análisis produjo una cifra equivocada, la causa quedó registrada en el hallazgo (Hallazgo 3 §5, Hallazgo 6 §4).

**Por qué está hecho así:** la IA le permitió a una sola persona construir un sistema de datos, una auditoría, un modelo de amenazas y documentación bilingüe. Los controles existen porque el trabajo rápido también puede estar equivocado, y las personas detrás de estos datos pagarían por el error.

### Trabajo pendiente

- Comparar los tres trimestres más recientes con sus informes
  (la tarea abierta de mayor valor).
- El nivel estatal de Nueva York: los requisitos de reporte de OPDV y OCFS, aún sin examinar.
- El financiamiento filantrópico privado de los albergues que aceptan mascotas, que todavía no está
  documentado aquí.
- Condiciones concurrentes: la violencia doméstica rara vez se presenta sola, y ninguno de los
  conjuntos de datos usados aquí la desagrega.
- Jurisdicciones de comparación, incluidos estados con leyes de protección de mascotas más avanzadas
  que las de Nueva York.
- Traducción completa al español de los documentos de hallazgos.

### Licencia
El código usa la [licencia MIT](LICENSE). Los textos usan [CC BY 4.0](LICENSE-DOCS.md): puedes usarlos si das crédito. No se reclama ningún derecho sobre los datos públicos; aplican las condiciones de quien los publica, si las hay.

### Autora
**Denise Cabral** — Infraestructura Segura de Datos y Ciberseguridad.

Llegué a la seguridad y a los datos desde la administración y las operaciones en ayuda ante desastres y en la educación superior, donde aprendí a cumplir normas en la práctica. Construyo sistemas de datos para entornos regulados y de alto riesgo que atienden a personas en situación vulnerable, y escribo sobre ellos en inglés y en español.

Este proyecto lo dirijo yo: las preguntas, las reglas y lo que se publica. Ninguna dependencia ni organización lo dirige.

Mi trabajo va más allá de este tema: sistemas de datos, privacidad, calidad de datos y seguridad. Si están construyendo algo que pide este tipo de cuidado, conversemos con gusto: [LinkedIn](https://www.linkedin.com/in/denise--cabral).

Las personas detrás de estas cifras no son un argumento de venta. Este trabajo es, primero, para ellas.

Certificaciones: CompTIA CySA+ · Splunk Core · GIAC GFACT.
