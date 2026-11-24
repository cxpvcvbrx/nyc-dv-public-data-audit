# Appendix — How findings are stated, and the security model behind them
**Date:** 2026-09-29 · **Revised:** 2026-09-30 (cross-reference items XR-01 to XR-25; see
[`audit/CROSS_REFERENCE_CLAIMS_STANDARD.md`](audit/CROSS_REFERENCE_CLAIMS_STANDARD.md))
**Companion to:** [`findings/POLICY_ANALYSIS.md`](findings/POLICY_ANALYSIS.md), [`SANITIZATION_RULES.md`](SANITIZATION_RULES.md)

> This is not legal advice. Statements about what a law covers are textual readings, with the source cited.

---

# Part A — Claims standard

The project's principle is that the data speaks for itself. That only holds if the *grammar* of
every claim matches the strength of what's behind it. This is the house style.

## A.1 Four tiers, and the verbs that belong to each

| Tier | What it rests on | Verbs that are honest | Verbs that are not |
|---|---|---|---|
| **Statutory** | Text of a law, charter, or regulation | *requires, defines, applies to, falls outside* | — |
| **Record** | A complete, mandated dataset read in full | *records, contains, lists, does not itemize* | *proves, reveals, exposes* |
| **Reported** | A figure an agency or source published | *the City reports, X states, according to* | stating it unattributed as fact |
| **Unresolved** | Sources disagree, or a question is open | *has not been reconciled, we could not determine, no public source permits* | *appears to, suggests, likely* |

The most common failure is a Tier-3 figure written in Tier-2 grammar — quoting an agency's number
without attribution, so it reads as established. "17 of 54" was exactly that.

## A.2 Absence is data. It is never evidence of concealment.

An absence can be: written out of a law's scope, never collected, collected and not published,
published and not found, or withheld on purpose for safety. Those are five different findings and
they have five different remedies. Never let one stand in for another, and never let any of them
become an accusation.

| Instead of | Write |
|---|---|
| "The city doesn't track this." | "Local Law 97 of 2021 applies to DHS and its contracted providers; HRA domestic violence shelters fall outside that definition" (a textual reading, cited in [Finding 1](findings/FINDING_01_statutory_scope.md); not legal advice). |
| "There is no pet funding." | "No dedicated city or state budget line was identified. One federal award was: $471,757, OVC FY2021, 15POVC-21-GG-00999-NONF." |
| "Contracts hide pet spending." | "No title among 315 awards mentions pets or animals. The contract record does not itemize at that level, so it cannot show this either way." |
| "Shelters won't say if they take pets." | "This project withholds which shelters accept pets. Identifying them narrows the search space for anyone trying to locate a survivor. The analytical cost is accepted deliberately." |

That last row matters: **some gaps are yours.** Say so, or a reader will assume you couldn't find
the data rather than that you chose not to publish it.

## A.3 Every number carries its unit and its source in the same sentence

- **Award value ≠ annual spending.** $4,598,661,694 ([Finding 3](findings/FINDING_03_contract_record.md)) is multi-year award value. Stating it bare is a
  material misrepresentation even though the figure is correct.
- **Reported ≠ verified.** "17 of 54" is a figure attributed to the Mayor's Office (December 2025);
  no published document stating it has been located, so it is marked unverified wherever it is
  used. "Two agencies publicly confirm" is what directories show. They are not the same kind of
  claim.
- **Filtered ≠ complete.** 51,516 animal-abuse 311 records is a filtered subset. Say which filter.
- **Suppressed ≠ zero.** A blank cell means 1–4, not none. Never write "no reports in that ZIP."

## A.4 Discrepancies are findings; errors are noted, not diagnosed

When sources disagree, publish both values, both sources, both dates, and the word *unreconciled*.
Do not adjudicate. Do not guess which is right. Do not speculate why they differ.

When a source contains an obvious error — a spelling variant, a total that doesn't add, a listing
for a program that ended — record it as a data-quality observation with the evidence, and stop
there. "Vendor name appears in five spellings including 'Safe Horizone, Inc.'" is a finding.
"The city's records are sloppy" is a characterization.

**One exception, and it's important.** When a data error has a *safety* consequence, name the
consequence — still without assigning cause. A directory listing a discontinued crisis program is
not merely stale: someone may call it. Say that plainly. The obligation there runs to the person
who might call, not to the tidiness of the record.

## A.5 The discreet details

Small specifics carry disproportionate weight and disproportionate risk:

- **Never republish a lookup key.** A request ID, notice number, service-request number or intake number is a
  pointer to an unredacted record. The redaction is only as good as the pointer's absence. (Contract notice IDs
  are no longer published at all; contracts are published as totals only, owner decision XR-12.)
- **Watch free-text fields.** Column-name guardrails don't read values. An address inside a
  contract title passes every schema check ever written.
- **Beware the second cut.** Two tables that are each safe can be unsafe together. Secondary suppression
  addresses this (see [`SANITIZATION_RULES.md`](SANITIZATION_RULES.md) §3 and §6).
- **Precision implies a source.** "Approximately 20" and "20" make different claims. Round when the underlying number is inferred, and say you rounded.
- **Dates are identifiers.** An exact timestamp plus a small geography is often a unique event.

## A.6 Hold the standard against yourself first

The funding sentence was wrong in the direction of the expected story. That is the specific failure
mode this whole standard exists to catch, and it caught it — in the mismatch log, before a
policymaker did.

Publish that, in one place: corrections are recorded in `DEV_LOG.md` and in the finding that carried the
error. A project with a visible correction history is more credible than one that appears never to have needed
one. The log is not an admission of weakness; it's the evidence that the
method works.

---

# Part B — Security analysis

## B.1 The adversary is not generic

Standard data-protection thinking assumes a bulk attacker: someone who wants many records, at
scale, for resale. **That model is wrong here and designing against it produces the wrong
controls.**

The realistic adversary is an abusive current or former partner or family member, seeking **one
specific person**. Their capability profile is unusual:

| Capability | Why it changes the threat model |
|---|---|
| Already knows the target | Doesn't need identifying data — needs *confirming* data. One field completes a guess. |
| Knows the pet | Species, breed, name, medical needs. A pet is an unusually strong selector and it's exactly what this dataset is about. |
| Prior device or account access | Shared plans, saved credentials, installed monitoring. Assume some history of access. |
| Social-engineering standing | Can plausibly call a provider as family. |
| Legal process access | Custody or property proceedings can compel disclosures a stranger could never obtain. |
| Unlimited patience, single target | Will cross-reference sources by hand for weeks. Automated-attack assumptions don't apply. |

**Consequence:** aggregation risk dominates. No single published field is dangerous. The danger is
the *join*. A table that is safe alone can be unsafe beside a second table, a directory listing, or
something the adversary already knows.

This is why k=5 suppression is a floor and not a solution: suppression protects against inference
from *this* table. It does nothing about a join with a table the adversary brings.

## B.2 Funding transparency is an attack surface

Rule D keeps public funding visible because it is accountability data. Rule E protects shelter locations.
**The contract record is where these two rules meet.** Financial records can carry location signals in several
ways, some of them through figures that must stay public. Each is handled under rule E; the specific paths are
deliberately not described here, because a list of them would be a map
([`AGGREGATION_RISK.md`](AGGREGATION_RISK.md), "What is never done here").

**The honest conclusion:** rule D and rule E cannot both be fully satisfied in a record-level contract file.
The project therefore publishes contracts **as totals only**, by agency, vendor, category and year, with no
titles or notice IDs (owner decision XR-12; [`SANITIZATION_RULES.md`](SANITIZATION_RULES.md) §5). Accountability
survives; row-level joins do not. Some residual inference risk from public totals is accepted and stated.

## B.3 Controls in force

The list of controls and their current status lives in [`SANITIZATION_RULES.md`](SANITIZATION_RULES.md) §4–§6,
so it is kept in one place. In summary: data minimization at collection; deny-by-default publication (the
`.gitignore` allowlist); a code-enforced guardrail in `process_data.py`; an aggregation floor (no finer than
ZIP, community district or precinct; demographics and shelter-related data by borough only); small-cell and
secondary suppression (k=5); local-only processing of raw data; one-directional data layers; provenance logs for
scripted downloads (hand-downloaded raw files are described in [`raw_references/`](raw_references/README.md));
a sanitization log for each run; and CI guardrail checks on every pull request
([`AUDIT_PROCESS.md`](AUDIT_PROCESS.md)). Some published tables still predate the latest rules and need a local
rebuild ([`audit/AUDIT_REPORT.md`](audit/AUDIT_REPORT.md)).

## B.4 Open weaknesses

**Secondary suppression is new.** It is implemented in code (B2-08, owner decision), but the published tables
predate it until the owner rebuilds them locally. Until then, some hidden cells may be partly inferable.

**k=5 is below the norm for sensitive populations.** HHS/CMS uses 11 for beneficiary data. Defensible
here because the inputs are complaint and arrest counts rather than survivor records — but that
reasoning must be written down, not assumed.

**Checksums are computed but not yet verified before processing.** Recorded as a known limitation in
[`SANITIZATION_RULES.md`](SANITIZATION_RULES.md) §6; a small code fix for the owner.

**No independent review.** One person writes the rules, implements them, reviews the output and
approves publication. NIST SP 800-188 expects separation. Unavoidable solo — so document it as a
known limitation and get one external read before any high-stakes release.

**No motivated-intruder test.** The standard method for validating de-identification: take your own
published outputs and spend an hour trying to locate a shelter or identify a household using only
them plus public sources. Keep the notes private (they would be a map); publish only the date and whether
anything was found. It is the cheapest control remaining and the most persuasive to a reviewer.

**Supply chain: the local model.** The default model is now pinned by name to `llama3.2` (B3-04, owner
decision). Recording its digest and where it was obtained is still open for the owner.

**Retention and disposal are undefined.** Raw data accumulates with no stated lifetime or secure
deletion step. NIST treats this as part of de-identification governance and it's the most common
omission in otherwise-solid projects.

**The repository was public, and history is not yet cleaned.** It was readable anonymously as of
2026-09-29, before going private. Two removed files and one earlier document detail remain in git history
(R2-B1-01; cleanup pending). History rewriting does not retract what was fetched or cached while public. Treat anything
published before that date as permanently disclosed, and make re-publication decisions on that
basis rather than on the assumption that the rewrite undid it.

## B.5 Operational security for the author

Publishing under your own name on advocacy-adjacent work has a personal exposure profile worth
being deliberate about:

- **Commit metadata.** Every commit carries an email address permanently. GitHub's `noreply`
  address exists for this.
- **Timestamps are a pattern.** Commit times across months describe a routine.
- **Private-repo caution.** Private is an access control, not a guarantee — collaborators, tokens,
  integrations and future permission changes all widen it.
- **Report route before you need one.** [`SECURITY.md`](../SECURITY.md) gives a private channel, so a
  privacy problem arrives as a quiet message rather than a public issue.
- **Separate the safety notice from the vulnerability policy.** `SECURITY.md` is for people reporting a
  flaw. A safety notice for a person in crisis who finds this repository (a planned `LEGAL_AND_SAFETY.md`,
  not yet written) serves a different reader with different urgency.

## B.6 Incident procedure

The procedure lives in one place: [`SECURITY.md`](../SECURITY.md) ("What happens next"). It covers making a
file private first, fixing the cause in code, removing it from history, and asking GitHub to purge cached views.
Past incidents are recorded in general terms in `DEV_LOG.md` and [`audit/AUDIT_REPORT.md`](audit/AUDIT_REPORT.md);
counts and field names are not repeated here.

---

## Sources

- [NIST SP 800-188, De-Identifying Government Datasets](https://csrc.nist.gov/pubs/sp/800/188/final)
- [NNEDV Safety Net Project — Confidentiality Toolkit](https://www.techsafety.org/confidentiality)
- [Confidentiality in VAWA, FVPSA and VOCA](https://www.techsafety.org/confidentiality-in-vawa-fvpsa)
- [Local Law 97 of 2021](https://www.nyc.gov/assets/hra/downloads/pdf/news/Local-Law-97-of-2021.pdf)
- [NYC Open Data Law](https://opendata.cityofnewyork.us/open-data-law/)
