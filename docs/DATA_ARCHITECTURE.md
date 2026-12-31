# Data architecture and methodology
**What the pipeline is, why it's shaped this way, and what each choice does to the answer.**
Date: 2026-09-29

---

## 1. The layer model

```
  raw/                    processed/                processed/public/
  ─────────               ──────────                ─────────────────
  As downloaded.          Reviewed, named           Written only by
  Never published.        one by one in             process_data.py, after
  Never edited.           .gitignore.               rules A–G and the guardrail.
        │                       │                          │
        └──── one direction ────┴──── one direction ───────┘
```

Three properties do the work:

**One-directional.** Nothing flows back. A public file is never an input. This prevents the failure
where a sanitized output gets re-joined to raw and quietly re-identified.

**Raw is immutable.** Files are never edited in place. Every correction happens downstream, so the
original remains re-verifiable against the source portal.

**Deny by default.** `processed/*` is excluded; individual files are re-included by name. Adding a
dataset is a deliberate act that leaves a diff. Forgetting to exclude something is not possible —
only forgetting to *include* it, which fails safe.

The fourth property is the one that isn't in the diagram: **the raw layer never leaves the machine.**
No cloud AI in the data path, no sync folder. That is the control everything else assumes.

---

## 2. The transformation ladder

Each rung discards information on purpose. Read top to bottom, the ladder is also a list of what
this project can no longer answer.

| Rung | Operation | What it protects | What it destroys |
|---|---|---|---|
| 1 | **Filter** to relevant records | Scope discipline | Context — the denominator disappears |
| 2 | **Drop identifiers** (rule A) | Lookup paths to the original record | Ability to verify a single record or dedupe across sources |
| 3 | **Generalize geography** (rule B) | Address-level location | Spatial precision; block-level patterns |
| 4 | **Generalize time** (rule C) | Daily-life patterns | Seasonality, time-of-day, event sequencing |
| 5 | **Aggregate** to counts | Row-level linkage | Every individual trajectory |
| 6 | **Suppress** below k=5 (rule F) | Rare events pointing at one household | **Rare events — which is the subject** |
| 7 | **Guardrail** on write | Mistakes reaching publication | Nothing (pure check) |

### 2.1 The honest problem with rung 6

Small-cell suppression is a real protection and it is also, here, in direct tension with the
research question.

Homeless-shelter applicants with a pet number from **under 5 to 34 per quarter** ([Finding 4](findings/FINDING_04_data_integrity.md) §2), and
many cells are under 5. The method lowers the risk to these households by making the population
statistically invisible — and the invisibility is itself the finding the project is trying to
document.

This is not a flaw to fix. It is a property to state. Two consequences follow:

- **Never infer from a suppressed cell.** A blank marked "under 5" means 1–4, a blank marked "secondary" means 5 or more, and writing "few" or "almost none" is
  reconstruction by other means.
- **The argument cannot rest on the counts.** It rests on the *structural* facts — a statute whose
  scope stops at an agency line, a contract record with no line item, a charter-mandated report with
  no indicator. Those survive suppression because they aren't counts.

That's why Part 2 of the policy analysis carries the weight and the tables support it, rather than
the reverse.

### 2.2 What rung 4 costs specifically

Reducing to year would erase differences between quarters in the pets-in-shelter data. Any seasonal pattern would
disappear into a yearly total.

*Correction, 2026-12-31: an earlier version quoted an average for one quarter and suggested a winter pattern. The
average described fewer than 5 households, which rule F hides, and `2026 Qtr 1` is July–September 2025, not winter.*

The LL97 source is published quarterly and is already aggregate, so quarterly grain is available
without breaching rule C. **Don't annualize it.** Rule C exists to destroy daily-life patterns, and
a quarter is not one.

---

## 3. Geography: four lenses that don't nest

The project publishes at ZIP, community district, police precinct, and borough. These are **not** a
hierarchy.

| Unit | Count | Drawn by | Aligns with |
|---|---|---|---|
| Borough | 5 | County lines | Everything, coarsely |
| Community district | 59 | City Planning | Nothing else |
| Police precinct | 78 | NYPD operations | Nothing else |
| ZIP code | ~180 | USPS delivery routes | Nothing — not even geography; a ZIP is a set of delivery routes, not an area |

Consequences to state, not solve:

- **A ZIP figure and a precinct figure cannot be summed, differenced, or overlaid.** They partition
  the city differently.
- **Cross-boundary joins are approximations.** Any borough total built from ZIP rows is an estimate.
- **The choice of lens is inherited, not chosen.** 311 gives ZIP and precinct; NYPD gives precinct;
  facilities give community district. The analysis is shaped by which agency drew which line for its
  own operational reasons decades ago.

That last point is worth publishing. **The geography of the data is a record of administrative
history, not of where anything actually is.** A survivor's situation doesn't respect a precinct
boundary; the dataset has no way to know that.

---

## 4. What each source is actually telling us

Each dataset is a record of an **institutional response**, not of an underlying phenomenon. Reading
them as the latter is the most common error in this kind of work.

| Source | Records | Does **not** record |
|---|---|---|
| 311 animal abuse | Someone called the city about an animal | Animal abuse. Only the reported, only by callers who call. |
| NYPD arrests | An arrest occurred | Crime. Arrests measure enforcement activity as much as incidence. |
| LL97 pets-in-shelter | What DHS intake asked and recorded | Households with pets. Only those who applied, and only DHS. |
| City contracts | An award was published in the City Record | Spending. Awards are commitments, often multi-year. |
| Facilities database | A facility is registered | Capacity, availability, or whether it's operating. |
| Provider directories | What an organization published about itself | Actual capacity. W21 found 13 of 20 explicitly stating "no pet accommodations," while provider sites are mostly silent — the same fact, visible or not depending on the platform. |

**The methodological consequence:** a rise in 311 animal complaints might mean more abuse, more
awareness, more trust in 311, or a change in how a descriptor is coded. The data cannot distinguish
these. Any temporal claim needs that caveat attached or it is over-read.

---

## 5. The reporting asymmetry — a finding about the architecture itself

Put the sources side by side and a pattern appears that isn't in any single one:

| Question | Instrument | Grain | Cadence |
|---|---|---|---|
| Pets in **homeless** shelter | Local Law 97 of 2021 | Household, borough | Quarterly, statutory |
| Pets in **DV** shelter | — | — | — |
| Animal abuse reports | 311 | ZIP, precinct | Continuous |
| Animal-cruelty arrests | NYPD | Precinct | Continuous |
| DV arrests | NYPD | Precinct | Continuous |
| DV homicides, hotline volume, shelter beds | ENDGBV fact sheet | Borough, citywide | Annual |

Animals are counted continuously. Domestic violence is counted continuously. The **intersection** —
survivors with pets in DV shelter — has no instrument at all.

That is a statement about how the city has chosen to see, and it is visible only by placing the
architecture of the sources beside each other. It doesn't require a single count to make.

---

## 6. What this architecture cannot answer

State these plainly. The limits are part of the method.

- **How many DV survivors have pets.** No instrument exists.
- **How many were turned away over a pet.** LL97 captures declining, not being refused, and only at
  DHS.
- **Whether animal abuse and DV co-occur in the same household.** No dataset links them; NYPD
  complaint data carries no DV flag (`X04`).
- **Whether pet funding reaches pet programs.** Contract titles don't itemize (`M11`).
- **Which shelters actually accept pets today.** Withheld on purpose under rule E, and the public
  figures are unreconciled.
- **Whether the pattern is changing.** Suppression plus short series plus differing collection
  periods make trend claims unsupportable right now.

---

## 7. Integrity of the chain

| Stage | Evidence produced | Gap |
|---|---|---|
| Retrieval | `REFERENCE.md` per source: URL, filters, timestamp, row count, SHA-256; plus `MANIFEST.csv` | — |
| Processing | `SANITIZATION_LOG.md`: rows in, rows out, cells suppressed, per file | Does not verify the checksum from retrieval |
| Publication | `.gitignore` allowlist + guardrail | Allowlisted `processed/` files bypass the in-code guardrail |
| Review | Human read before commit, incl. bilingual review of text fields | Not recorded per run — no artifact says it happened |

Two cheap fixes close the visible gaps: have `process_data.py` assert the manifest checksum before
reading a raw file, and add a reviewer line to the sanitization log. Both convert an assertion into
evidence.

---

## 8. Reproducibility contract

What someone else needs to reproduce this, in order:

1. `docs/SOURCES.md` — dataset ID, filter, retrieval date per source *(incomplete: four raw files used
   by the sanitizer are not yet listed — `B3-12`)*
2. `scripts/fetch_raw_opendata.py` — pulls and records provenance
3. `scripts/process_data.py` — applies the rules deterministically
4. `docs/SANITIZATION_RULES.md` — the rules and reasoning
5. Environment: Python 3.10+, pandas 2.0+, requests

They will not reproduce byte-identical files, because the sources update. They should reproduce the
same **structure**, and the sanitization log lets them compare row counts against yours. That is the
achievable standard, and it should be stated as such rather than implying exact reproduction.
