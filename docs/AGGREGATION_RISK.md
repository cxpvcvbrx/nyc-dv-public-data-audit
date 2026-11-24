# Aggregation Risk in Public DV-Related Data

## Why this document exists

While collecting data for this project, both by manual searching and with AI-assisted review of public websites, the author found that **some publicly available government records, when combined, could help a determined person narrow down where a survivor or a confidential shelter might be.** Doing so would take real effort, but "hard" is not the same as "safe," and the people who would try are exactly the people survivors are hiding from.

This document records the **types** of risk found and what this project does about each one. It deliberately **does not** list the specific records, links, search steps, or combinations involved. Writing those down would create the map this project is trying to prevent.

## Who this protects against, in plain words

Not a hacker, and not someone collecting data in bulk. The realistic risk is **one person who already knows a
survivor well**, often a former partner or a relative. They may know the pet, the neighborhood and roughly when the
person left. They do not need a name from this project. They would be looking for **one more clue that confirms
what they already suspect**. That is why small counts are hidden and shelter-related data is kept at borough level.

## How serious is this, honestly

- **The general risk is real and well documented.** People who abuse others have used public records, people-search
  sites, business and map listings, and shared devices to find someone who left. That is why New York runs an
  Address Confidentiality Program and why federal law protects the locations of confidential DV shelters (both
  linked to the official text in [`STANDARDS_AND_ETHICS.md`](STANDARDS_AND_ETHICS.md#laws-and-standards)).
- **This project knows of no documented case** of someone being located from aggregated open-data tables like these.
  It does not claim one.
- **So the precautions are meant to be proportionate.** The largest risks (row-level records, addresses, site
  names) are removed entirely. Hiding counts under 5 is a common, modest precaution. Public funding and totals stay
  visible because communities have a right to see them.

## What this project cannot control

This project controls only what **it** publishes. The original sources remain public, and anyone can use the
filters on those sites without special permission. Those tools being hard to learn is friction, not protection.
If a source itself appears to expose something it should not, that is reported privately to its publisher (see
below), and never described here.

## Types of risk found

| Risk type | What it looks like in general | How this project handles it |
|---|---|---|
| **Procurement records** | Some public contract titles and notices describe specific residential sites, their capacity, or a street address | Contracts are published only as totals by agency, vendor, category and year; no titles or notice IDs; vendor names that name a site are masked on sensitive awards |
| **Facility listings** | Some city facility datasets include shelter-type facilities with precise locations | Shelter- and DV-related facilities are reported at borough level only |
| **Row-level service and enforcement data** | Individual 311 requests and arrest records often carry map coordinates and exact timestamps | Never published; only counts by area and year |
| **Small numbers** | A table cell showing "1" or "2" in a small area can point to one household | Any count under 5 is hidden, in the generated tables and in the approved files |
| **Cross-dataset linkage** | Place, time, and category from different sources can be lined up against each other | Coarse geography and year-level time are used everywhere, so records are hard to line up precisely; secondary suppression keeps hidden counts from being worked out by subtraction within the published tables |
| **Demographics by small area** | Age, sex, and race by precinct or ZIP can single people out | Demographics are published at borough level only |

## What is never done here

- Publishing or linking to any record that appears to reveal a confidential location.
- Explaining how records could be combined.
- Collecting data by logging in, paying, scraping behind access controls, or bypassing a website's protections.
- Using cloud AI services on raw data.

## Responsible disclosure

When a public record appears to expose confidential DV program information, it is reported privately to the publisher and never published here. The full policy, templates and private tracker are in [`RESPONSIBLE_DISCLOSURE.md`](RESPONSIBLE_DISCLOSURE.md).

## Remaining risk

No method removes risk entirely. Small-cell suppression and generalization reduce re-identification risk; they do not guarantee anonymity. Suppression protects within the published tables, not against figures published elsewhere or what a person already knows. Keeping public funding visible (rule D) leaves some accepted risk even after site-specific details are withheld (rule E). Keyword-based redaction can miss unusual wording, which is why published files are also reviewed by hand. This document and the rules are revisited whenever new sources are added. Open items (for example tables awaiting regeneration under the updated rules) are tracked in `docs/audit/AUDIT_REPORT.md`. Private reporting: [`SECURITY.md`](../SECURITY.md). Rule details and limitations: `docs/SANITIZATION_RULES.md`.

## For readers

If you believe something published here could put someone at risk, follow the safe-reporting guidance in [`STANDARDS_AND_ETHICS.md`](STANDARDS_AND_ETHICS.md) ("If you see a problem"). The file will be reviewed and, if needed, removed while it is fixed.
