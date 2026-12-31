# Standards and Ethics

How this project handles public data about domestic violence (DV) services, and which laws and standards it follows. The first section is written for anyone; the rest is for reviewers who want the detail.

> This is not legal advice. The author is not a lawyer. Citations are given so readers can check the sources themselves.

---

## In plain language

- **Everything here comes from public sources.** No case files, no survivor records, and nothing obtained by logging in, paying, or getting around a website's protections.
- **Public does not automatically mean safe.** Public records that look harmless can become dangerous when combined, for example if they help someone work out where a survivor or a confidential shelter is. This project is built to lower that risk; it cannot remove it.
- **We publish counts, not people.** Numbers are grouped by borough, ZIP code, community district, or precinct, and by year (a few city reports are by quarter). Very small counts (under 5) are hidden because they can point to one household, and a few more are hidden to make the small ones harder to work out by subtraction.
- **No addresses, map coordinates, exact times, or names of people are published.** Dates are reduced to the year. The only phone numbers published are public organization hotlines. Shelter locations are treated as confidential even when a public record mentions them.
- **Public money stays visible.** Contract amounts are published as totals by agency, vendor, category and year, because communities have a right to see how DV services are funded.
- **Computers do the math; people check it.** Numbers are calculated by code that anyone can read. The AI that explains the data runs on the author's own computer. Cloud AI assistants help with code and writing and only see files already published here. Every result is reviewed by a person.
- **If you see a problem, say so, but safely.** Do not post addresses, names, or other identifying details anywhere. Do not open a public GitHub issue about a safety problem; report it privately as described in [`SECURITY.md`](../SECURITY.md). The author will follow up.

---

## Laws and standards

Each name links to the official text (U.S. Code at uscode.house.gov, New York laws at nysenate.gov, NIST publications at nist.gov). Links were added on 2026-10-05 and should be re-checked if a page moves. Some of these apply directly to this project. Others apply to government agencies or funded service providers, and this project **adopts them voluntarily** as the standard it holds itself to.

| Standard | What it covers | Applies to this project? | How the project follows it |
|---|---|---|---|
| **[NIST Privacy Framework 1.0](https://www.nist.gov/privacy-framework)** | Managing privacy risk: identify, govern, control, communicate, protect | Voluntary | Data inventory (`docs/SOURCES.md`); written rules (`docs/SANITIZATION_RULES.md`); controls in code (`scripts/process_data.py`); public documentation and logs |
| **[NIST SP 800-188](https://csrc.nist.gov/pubs/sp/800/188/final)** (2023), *De-Identifying Government Datasets* | De-identification of government data before release: generalization, aggregation, suppression, disclosure review | Voluntary | Geography and time generalized; small-cell suppression; automated column guardrail; every run logged in `SANITIZATION_LOG.md` |
| **[NIST SP 800-122](https://csrc.nist.gov/pubs/sp/800/122/final)**, *Protecting the Confidentiality of PII* | What counts as personally identifiable information, including "linkable" information | Voluntary | Treats quasi-identifiers (location, time, category combined) as sensitive, not only names |
| **[NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework)** | Protecting systems and data | Voluntary | Raw data stays local; allowlist `.gitignore`; no secrets in code; history reviewed (cleanup of two old files is pending, see `docs/audit/AUDIT_REPORT.md`, R2-B1-01) |
| **[NIST AI Risk Management Framework 1.0](https://www.nist.gov/itl/ai-risk-management-framework)** | Trustworthy, transparent AI use | Voluntary | AI use disclosed in README; local models only for analyzing data; code computes, AI explains; human review of all output |
| **Privacy Act of 1974** ([5 U.S.C. § 552a](https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title5-section552a&num=0&edition=prelim)) and the Fair Information Practice Principles | How federal agencies handle records about people | Not directly (applies to federal agencies) | Follows the principles: data minimization, purpose specification, transparency, security, accountability |
| **VAWA confidentiality** ([34 U.S.C. § 12291(b)(2)](https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title34-section12291&num=0&edition=prelim)) and **FVPSA confidentiality** ([42 U.S.C. § 10406(c)(5)](https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title42-section10406&num=0&edition=prelim)) | Funded DV programs may not disclose survivors' personally identifying information | Not directly (applies to funded programs) | Adopts the same line: no survivor-level data is collected or published, and nothing that could help locate a survivor or shelter |
| **[NY Social Services Law § 459-h](https://www.nysenate.gov/legislation/laws/SOS/459-H)** | Confidentiality of information about DV residential programs | Adopted as a rule | Rule E: shelter-related information is reported at borough level only; contract titles are never published. Remaining risk: see `AGGREGATION_RISK.md` |
| **NY Address Confidentiality Program** ([Executive Law § 108](https://www.nysenate.gov/legislation/laws/EXC/108)) | State program that shields survivors' home addresses | Adopted as a principle | No street addresses are ever published, from any source |
| **NY SHIELD Act** (General Business Law [§ 899-aa](https://www.nysenate.gov/legislation/laws/GBS/899-AA), [§ 899-bb](https://www.nysenate.gov/legislation/laws/GBS/899-BB)) | Security of New Yorkers' private information held by businesses | Not directly (the project holds no private information) | Follows "reasonable safeguards" anyway: local-only raw data, access control, documented handling |
| **[NYC Open Data Law](https://opendata.cityofnewyork.us/open-data-law/)** (Local Law 11 of 2012) and site terms of use | Requires city agencies to publish data; each portal's terms of use apply to users | The law applies to agencies; the terms of use apply to this project as a data user | Uses official portals and published downloads only; records source, date, and filters for scripted pulls and manual web downloads (five older hand-downloaded raw files are still being documented, audit B3-12) |

---

## Ethical commitments

1. **Do no harm.** When a rule and an analysis goal conflict, the rule wins and the trade-off is documented.
2. **Survivor-centered.** The people most affected by this data are survivors, their children, and their animals. Their safety is weighed before any reviewer's convenience.
3. **Readable by everyone.** A community organizer, advocate, or survivor should be able to understand what this project does without legal or technical training.
4. **No assumptions of bad intent.** The project shows what public data contains and where it is missing. It does not claim to know why.
5. **Responsible disclosure.** If a public record appears to expose a confidential location or a survivor, the publisher is told privately, and the record is never repeated or pointed to here, not even after it is fixed. Website checks follow the same rule: per-site results stay private and only aggregated counts are published. Policy: [`RESPONSIBLE_DISCLOSURE.md`](RESPONSIBLE_DISCLOSURE.md). Risks and controls: [`THREAT_MODEL.md`](THREAT_MODEL.md).
6. **Corrections.** Mistakes are fixed openly, with the change recorded in `DEV_LOG.md`.

---

## How this is checked

- Automated: `scripts/process_data.py` refuses to write any public file that breaks the rules (forbidden columns, exact times, contact details, small-area demographics, visible counts under 5) and logs every suppression. Details: `docs/SANITIZATION_RULES.md`, section 4.
- Manual: each published file is reviewed before it is committed, and files are added to Git by name only.
- Periodic: a line-by-line audit of code, documentation, and published data against this document, with findings recorded in `docs/audit/`.
