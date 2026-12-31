# Threat model

**What this is.** A map of how public data about DV services could be misused, what this project does about each
risk, and the known weaknesses found by the audits, each labeled with a standard security identifier. Every table
has two lenses: a **framework ID** (so a security reviewer can check it) and a **risk to survivors** (so everyone
can see why it matters).

> This is not legal advice. Identifiers come only from official framework sites (attack.mitre.org,
> cwe.mitre.org, capec.mitre.org, owasp.org, linddun.org, nist.gov). Most were confirmed for this version; a few
> names were not re-checked and are marked "(name not re-checked)" where used. See §7.

Related: [claims standard and security model](CLAIMS_STANDARD_and_SECURITY.md) (adversary profile in full, Part B) ·
[aggregation risk](AGGREGATION_RISK.md) · [cost of friction](COST_OF_FRICTION.md) ·
[standards and ethics](STANDARDS_AND_ETHICS.md) · [case study](CASE_STUDY_SECURITY_FRICTION.md) ·
[audit report](audit/AUDIT_REPORT.md)

---

## 1. In plain words

The person most likely to misuse this kind of data is not a hacker looking for millions of records. It is an
abusive partner or family member looking for **one person** they already know a lot about. They do not need a
name; they need one more clue, such as a borough, a program, or a pet, to confirm a guess. So the main danger is
**combining** public facts that look harmless. The rules in this project (hide small counts, no addresses, no site names,
borough-level only for shelters) are built to lower that risk.

## 2. Adversary profile (summary)

The full profile is in [`CLAIMS_STANDARD_and_SECURITY.md`](CLAIMS_STANDARD_and_SECURITY.md) Part B.1 and is not
repeated here. In short: one target, strong prior knowledge (including the pet), possible past access to devices
or accounts, social-engineering standing ("I'm family"), and unlimited patience. The adversary searches public
sources by hand; this model assumes no technical intrusion skill.

## 3. Reconnaissance, mapped

MITRE ATT&CK describes intrusions into organizations. It is used here only as a shared vocabulary for the
*reconnaissance* an individual adversary could do with public sources. LINDDUN names privacy threat types
(risk types only; no attack method is described). The MITRE PANOPTIC Privacy Threat Model covers the same ground;
its activity identifiers were not verified for this version, so none are cited.

| Adversary activity (type only) | ATT&CK ID | CAPEC | LINDDUN risk type | Risk to survivors | Control in this project |
|---|---|---|---|---|---|
| Searching public websites, directories and search engines for program information | T1593 Search Open Websites/Domains; T1593.002 Search Engines | CAPEC-118 Collect and Analyze Information | Identifying; Linking | A directory entry or report confirms which program a person may have used | Rule E: no site names or site-level details; borough-level only for shelter data |
| Reading a DV program's own website | T1594 Search Victim-Owned Websites | CAPEC-169 Footprinting | Detecting | Program pages (services, intake details, photos) can narrow down where a site is | Rule E; responsible disclosure; tracker risk to visitors is covered in §6 |
| Gathering information about a specific person | T1589 Gather Victim Identity Information | CAPEC-118 | Identifying | A small count or demographic cell can confirm one household | Rules A, F (K_MIN = 5, secondary suppression) and G (demographics by borough) |
| Working out physical locations | T1591.001 Determine Physical Locations | CAPEC-118 | Linking; Data Disclosure | A confidential shelter or program site is located | Rules B and E; single-building ZIPs folded into "Other"; no addresses or coordinates |
| Gathering information about organizations (funding, vendors, capacity) | T1591 Gather Victim Org Information | CAPEC-118 | Linking | Contract or capacity details narrow down a site | Contracts published as totals by agency, vendor, category and year; no titles or notice IDs |
| Relying on people not knowing what is published about them | T1593 Search Open Websites/Domains | CAPEC-118 | Unawareness | A survivor cannot tell what public data exists about their program | Plain-language docs; private reporting route in [`SECURITY.md`](../SECURITY.md) |

## 4. Severity scale (survivor-impact lens)

Used for new findings and for responsible disclosure. The audit's own labels (Critical/High/Medium/Low) map as
shown.

| Level | Meaning | Audit label |
|---|---|---|
| **Severe** | Could reveal a survivor's identity or a confidential shelter or program location | Critical |
| **High** | Could narrow the search for a person or site when combined with other public facts | High |
| **Moderate** | Weakens a protection, or misstates facts in a way that could mislead decisions about survivors | Medium |
| **Low** | Friction or quality problem with no plausible path to a person or site | Low / Info |

## 5. Weakness register

Every Critical, High and Medium finding in [`audit/AUDIT_REPORT.md`](audit/AUDIT_REPORT.md) and
[`audit/CROSS_REFERENCE_CLAIMS_STANDARD.md`](audit/CROSS_REFERENCE_CLAIMS_STANDARD.md), plus the delta audit in
PR #8 (not yet merged). Details stay in those reports; this table adds the weakness class and the control.

**How to read the CWE column.** CWE-212 is *Improper Removal of Sensitive Information Before Storage or Transfer*
(the sanitizer let something through). CWE-359 is *Exposure of Private Personal Information to an Unauthorized
Actor*. CWE-200 is *Exposure of Sensitive Information to an Unauthorized Actor* (including by inference from small
counts). CWE-494 is *Download of Code Without Integrity Check* and CWE-400 *Uncontrolled Resource Consumption* (name not
re-checked). Where no CWE fits (documentation, accuracy or
claims problems), the table says so rather than forcing one. CAPEC-118 is *Collect and Analyze Information*.
**Update, 2026-12-23:** the public tables were rebuilt on 2026-11-28 with the fixes in place, and this repository was
started fresh on 2026-11-24 without earlier history, so rows about old files or history describe the earlier repository.
The wording of each row is from 2026-09-30 and has not been re-checked one by one. "Public files not yet regenerated" means the fix is in the code but the
published tables still come from the older run; the owner regenerates them locally with `python scripts/process_data.py`.
Rows D1-xx and D2-xx are from the delta audit in PR #8, which is not merged yet.

| Finding | Severity | Weakness (CWE) | CAPEC | Status | Control (NIST CSF 2.0) | Risk to survivors |
|---|---|---|---|---|---|---|
| B1-01 | Critical | CWE-359 | — | Needs owner | PR (Protect) | Could identify or confirm a specific person or household |
| R2-B1-01 | Critical | CWE-212 | — | Needs owner | RS (Respond) | Sensitive files stay retrievable from history or caches after removal |
| XR-01 | Critical | CWE-200 | CAPEC-118 | Fixed (PR #12); old text remains in git history (cleanup pending) | GV (Govern), PR (Protect) | Documentation could teach someone how to narrow down a location |
| D1-01 | Critical | CWE-212 | CAPEC-118 | Fixed; old text is only in the earlier private repository | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B1-02 | High | CWE-359 | — | Needs owner | PR (Protect) | Could identify or confirm a specific person or household |
| B2-01 | High | No CWE fits (analytical accuracy) | — | Fixed in code; public files not yet regenerated | ID (Identify) | A wrong figure misstates the conditions survivors face |
| B2-02 | High | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B2-03 | High | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B2-08 | High | CWE-200 | CAPEC-118 | Implemented (PR #6: secondary suppression); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| B3-01 | High | No CWE fits (analytical accuracy) | — | Fixed | ID (Identify) | A wrong figure misstates the conditions survivors face |
| B4-01 | High | No CWE fits (governance) | — | Fixed | GV (Govern) | Without a private channel or review gate, a safety problem may go unreported or unchecked |
| B4-02 | High | No CWE fits (documentation accuracy) | — | Fixed; part needs owner | GV (Govern) | Readers may trust a protection that is not fully in place |
| B6-03 | High | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B6-04 | High | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B6-05 | High | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated; part needs owner | PR (Protect) | Could help someone locate a confidential shelter or program site |
| R2-B3-01 | High | CWE-200 | — | Fixed | PR (Protect) | Data meant to stay local could reach an outside service |
| R2-B4-01 | High | CWE-200 | CAPEC-118 | Fixed | GV (Govern), PR (Protect) | Documentation could teach someone how to narrow down a location |
| R2-B4-02 | High | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B2-01 | High | CWE-212 | CAPEC-118 | Implemented (PR #6: contract IDs dropped); public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| R2-B2-02 | High | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| R2-B2-03 | High | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| R2-B2-04 | High | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| XR-02 | High | CWE-200 | CAPEC-118 | Fixed (PR #12) | GV (Govern), PR (Protect) | Documentation could teach someone how to narrow down a location |
| XR-03 | High | CWE-212 | CAPEC-118 | Fixed (PR #7); history purge needs owner | PR (Protect) | Could help someone locate a confidential shelter or program site |
| XR-04 | High | CWE-359 | — | Fixed (PR #7) | PR (Protect) | Could identify or confirm a specific person or household |
| XR-05 | High | No CWE fits (documentation accuracy) | — | Needs owner | GV (Govern) | Readers may trust a protection that is not fully in place |
| XR-06 | High | CWE-200 | CAPEC-118 | Needs owner | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| XR-07 | High | CWE-200 | CAPEC-118 | Fixed (PR #12) | GV (Govern), PR (Protect) | Documentation could teach someone how to narrow down a location |
| D1-02 | High | CWE-200 | CAPEC-118 | Fix proposed in PR #8 (open) | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| D1-03 | High | CWE-200 | CAPEC-118 | Fix proposed in PR #8 (open) | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| D1-04 | High | CWE-212 | CAPEC-118 | Fix proposed in PR #8 (open) | PR (Protect) | Could help someone locate a confidential shelter or program site |
| D1-05 | High | No CWE fits (analytical accuracy) | — | Fix proposed in PR #8 (open) | ID (Identify) | A wrong figure misstates the conditions survivors face |
| D1-06 | High | No CWE fits (analytical accuracy) | — | Fix proposed in PR #8 (open) | ID (Identify) | A wrong figure misstates the conditions survivors face |
| D1-07 | High | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D1-08 | High | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D1-09 | High | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D2-01 | High | CWE-200 | CAPEC-118 | Fix proposed in PR #8 (open); part needs owner | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| D2-02 | High | CWE-200 | CAPEC-118 | Fix proposed in PR #8 (open) | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| B1-03 | Medium | CWE-200 (via OWASP A05:2021 Security Misconfiguration) | — | Fixed | PR (Protect), GV (Govern) | An unreviewed file could be published by accident |
| B1-04 | Medium | CWE-200 (via OWASP A05:2021 Security Misconfiguration) | — | Fixed | PR (Protect), GV (Govern) | An unreviewed file could be published by accident |
| B1-05 | Medium | CWE-200 (via OWASP A05:2021 Security Misconfiguration) | — | Fixed | PR (Protect), GV (Govern) | An unreviewed file could be published by accident |
| B1-09 | Medium | No CWE fits (governance) | — | Needs owner (branch protection) | GV (Govern) | Without a private channel or review gate, a safety problem may go unreported or unchecked |
| B1-10 | Medium | CWE-212 | — | Needs owner | RS (Respond) | Sensitive files stay retrievable from history or caches after removal |
| B2-04 | Medium | CWE-212 | CAPEC-118 | Implemented (PR #6: contract IDs dropped); public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B2-05 | Medium | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B2-06 | Medium | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B2-07 | Medium | CWE-359 | — | Fixed | PR (Protect) | Could identify or confirm a specific person or household |
| B2-09 | Medium | CWE-200 | CAPEC-118 | Implemented (PR #6: single-building ZIPs folded); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| B2-10 | Medium | No CWE fits (data provenance) | — | Needs owner | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| B2-17 | Medium | CWE-212 | CAPEC-118 | Needs owner | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B3-02 | Medium | No CWE fits (claims standard) | — | Fixed | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| B3-03 | Medium | No CWE fits (analytical accuracy) | — | Fixed | ID (Identify) | A wrong figure misstates the conditions survivors face |
| B3-04 | Medium | CWE-494 | — | Implemented (PR #6: llama3.2 pinned); digest to record | GV (Govern), ID (Identify) | An unverified model could mislead analysis of survivor data |
| B3-08 | Medium | CWE-200 (via OWASP A05:2021 Security Misconfiguration) | — | Fixed | PR (Protect), GV (Govern) | An unreviewed file could be published by accident |
| B3-11 | Medium | No CWE fits (data provenance) | — | Needs owner | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| B3-12 | Medium | No CWE fits (data provenance) | — | Needs owner | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| B4-03 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| B4-04 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| B4-05 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| B4-06 | Medium | No CWE fits (data provenance) | — | Fixed; part needs owner | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| B4-07 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| B4-10 | Medium | No CWE fits (claims standard) | — | Fixed; part needs owner | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| B5-01 | Medium | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B5-02 | Medium | CWE-200 | CAPEC-118 | Implemented (PR #6: ZIP fold); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| B6-06 | Medium | CWE-212 | CAPEC-118 | Fixed; part needs owner | PR (Protect) | Could help someone locate a confidential shelter or program site |
| B6-11 | Medium | CWE-200 | CAPEC-118 | Implemented (PR #6, R2-B6-02); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| B6-12 | Medium | CWE-200 | CAPEC-118 | Implemented (PR #6, R2-B6-02); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| B6-14 | Medium | CWE-200 | CAPEC-118 | Implemented (PR #6, R2-B6-02); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| B6-15 | Medium | No CWE fits (data provenance) | — | Needs owner | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| B7-01 | Medium | CWE-359 | — | Fixed | PR (Protect) | Could identify or confirm a specific person or household |
| B7-02 | Medium | CWE-359 | — | Fixed | PR (Protect) | Could identify or confirm a specific person or household |
| B7-06 | Medium | No CWE fits (claims standard) | — | Fixed | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| B7-07 | Medium | CWE-200 | CAPEC-118 | Fixed | GV (Govern), PR (Protect) | Documentation could teach someone how to narrow down a location |
| B8-01 | Medium | No CWE fits (governance) | — | SECURITY.md added (PR #6); owner enables private vulnerability reporting | GV (Govern) | Without a private channel or review gate, a safety problem may go unreported or unchecked |
| R2-B1-07 | Medium | No CWE fits (governance) | — | Needs owner (branch protection) | GV (Govern) | Without a private channel or review gate, a safety problem may go unreported or unchecked |
| R2-B5-01 | Medium | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| R2-B5-03 | Medium | CWE-200 | CAPEC-118 | Implemented (PR #6); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| R2-B6-02 | Medium | CWE-200 | CAPEC-118 | Implemented (PR #6: K_MIN on approved files); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| R2-B3-02 | Medium | CWE-200 | — | Fixed | PR (Protect) | Data meant to stay local could reach an outside service |
| R2-B3-03 | Medium | CWE-200 | — | Fixed | PR (Protect) | Data meant to stay local could reach an outside service |
| R2-B3-04 | Medium | No CWE fits (request etiquette and site terms) | — | Fixed | GV (Govern) | Heavy traffic could burden public services that survivors rely on |
| R2-B3-05 | Medium | CWE-200 | — | Fixed | PR (Protect) | Data meant to stay local could reach an outside service |
| R2-B4-03 | Medium | CWE-200 | CAPEC-118 | Fixed | GV (Govern), PR (Protect) | Documentation could teach someone how to narrow down a location |
| R2-B4-04 | Medium | CWE-200 | CAPEC-118 | Fixed | GV (Govern), PR (Protect) | Documentation could teach someone how to narrow down a location |
| R2-B4-05 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-06 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-07 | Medium | No CWE fits (documentation accuracy) | — | Fixed in code; public files not yet regenerated | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-08 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-09 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-10 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-11 | Medium | No CWE fits (claims standard) | — | Fixed; part needs owner | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| R2-B4-12 | Medium | No CWE fits (claims standard) | — | Fixed; part needs owner | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| R2-B4-13 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B2-05 | Medium | CWE-400 | — | Fixed | PR (Protect) | The sanitizer could stall, delaying a safe rebuild |
| R2-B2-06 | Medium | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| R2-B2-07 | Medium | CWE-212 | CAPEC-118 | Fixed in code; public files not yet regenerated | PR (Protect) | Could help someone locate a confidential shelter or program site |
| R2-B2-08 | Medium | CWE-212 | CAPEC-118 | Fixed; part needs owner | PR (Protect) | Could help someone locate a confidential shelter or program site |
| R2-B2-09 | Medium | CWE-359 | — | Fixed | PR (Protect) | Could identify or confirm a specific person or household |
| R2-B2-10 | Medium | CWE-359 | — | Fixed | PR (Protect) | Could identify or confirm a specific person or household |
| R2-B2-11 | Medium | No CWE fits (data provenance) | — | Fixed | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| R2-B2-12 | Medium | No CWE fits (data provenance) | — | Fixed | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| R2-B2-13 | Medium | CWE-359 | — | Fixed | PR (Protect) | Could identify or confirm a specific person or household |
| R2-B2-14 | Medium | CWE-200 | CAPEC-118 | Implemented (PR #6: precinct animal flag removed); public files not yet regenerated | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| R2-B4-50 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-51 | Medium | No CWE fits (documentation accuracy) | — | Fixed; part needs owner | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-52 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-53 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| R2-B4-58 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| XR-08 | Medium | No CWE fits (governance) | — | SECURITY.md added (PR #6); CS still needs owner | GV (Govern) | Without a private channel or review gate, a safety problem may go unreported or unchecked |
| XR-09 | Medium | No CWE fits (governance) | — | Fixed (PR #12) | GV (Govern) | Without a private channel or review gate, a safety problem may go unreported or unchecked |
| XR-10 | Medium | No CWE fits (documentation accuracy) | — | Fixed (PR #12) | GV (Govern) | Readers may trust a protection that is not fully in place |
| XR-11 | Medium | CWE-212 | CAPEC-118 | Implemented (PR #6: IDs dropped) | PR (Protect) | Could help someone locate a confidential shelter or program site |
| XR-12 | Medium | CWE-212 | CAPEC-118 | Implemented (PR #6: contracts as totals) | PR (Protect) | Could help someone locate a confidential shelter or program site |
| XR-13 | Medium | No CWE fits (claims standard) | — | Fixed (PR #12) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| XR-14 | Medium | No CWE fits (claims standard) | — | Needs owner | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| XR-15 | Medium | No CWE fits (claims standard) | — | Needs owner | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| XR-16 | Medium | No CWE fits (documentation accuracy) | — | Fixed (PR #12) | GV (Govern) | Readers may trust a protection that is not fully in place |
| XR-17 | Medium | No CWE fits (data provenance) | — | Fixed (PR #12) | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| XR-18 | Medium | No CWE fits (data provenance) | — | Fixed (PR #12) | ID (Identify) | A wrong or unverified figure misstates the conditions survivors face |
| XR-19 | Medium | No CWE fits (documentation accuracy) | — | Fixed | GV (Govern) | Readers may trust a protection that is not fully in place |
| XR-20 | Medium | CWE-200 | CAPEC-118 | Needs owner | GV (Govern), PR (Protect) | Documentation could teach someone how to narrow down a location |
| D1-10 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open) | GV (Govern) | Readers may trust a protection that is not fully in place |
| D1-11 | Medium | No CWE fits (analytical accuracy) | — | Fix proposed in PR #8 (open); part needs owner | ID (Identify) | A wrong figure misstates the conditions survivors face |
| D1-12 | Medium | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D1-13 | Medium | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D1-14 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open) | GV (Govern) | Readers may trust a protection that is not fully in place |
| D1-15 | Medium | CWE-212 | CAPEC-118 | Fix proposed in PR #8 (open) | PR (Protect) | Could help someone locate a confidential shelter or program site |
| D1-16 | Medium | No CWE fits (analytical accuracy) | — | Fix proposed in PR #8 (open) | ID (Identify) | A wrong figure misstates the conditions survivors face |
| D1-17 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open) | GV (Govern) | Readers may trust a protection that is not fully in place |
| D1-18 | Medium | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D1-19 | Medium | CWE-200 | CAPEC-118 | Fix proposed in PR #8 (open) | PR (Protect) | A small count can confirm one household in one area to someone who already suspects it |
| D1-20 | Medium | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D1-21 | Medium | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D1-22 | Medium | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D1-23 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open); part needs owner | GV (Govern) | Readers may trust a protection that is not fully in place |
| D2-03 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open) | GV (Govern) | Readers may trust a protection that is not fully in place |
| D2-04 | Medium | No CWE fits (analytical accuracy) | — | Fix proposed in PR #8 (open); part needs owner | ID (Identify) | A wrong figure misstates the conditions survivors face |
| D2-05 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open) | GV (Govern) | Readers may trust a protection that is not fully in place |
| D2-06 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open) | GV (Govern) | Readers may trust a protection that is not fully in place |
| D2-07 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open) | GV (Govern) | Readers may trust a protection that is not fully in place |
| D2-08 | Medium | No CWE fits (documentation accuracy) | — | Fix proposed in PR #8 (open) | GV (Govern) | Readers may trust a protection that is not fully in place |
| D2-09 | Medium | No CWE fits (claims standard) | — | Fix proposed in PR #8 (open) | GV (Govern) | Overclaiming or implied intent erodes trust with the agencies and advocates survivors depend on |
| D2-10 | Medium | No CWE fits (analytical accuracy) | — | Fix proposed in PR #8 (open) | ID (Identify) | A wrong figure misstates the conditions survivors face |

**Open weaknesses described in [`CLAIMS_STANDARD_and_SECURITY.md`](CLAIMS_STANDARD_and_SECURITY.md) Part B.4** that
have no audit ID:

| Weakness | Weakness (CWE) | Status | Control (NIST CSF 2.0) | Risk to survivors |
|---|---|---|---|---|
| Raw-file checksums are computed but never verified before processing | CWE-354 Improper Validation of Integrity Check Value (name not re-checked) | Open; needs owner | PR (Protect) | A changed or wrong file could be sanitized and published without anyone noticing |
| No independent review: one person writes, implements and approves the rules | No CWE fits (governance) | Open; partly addressed by CI guardrails | GV (Govern) | A mistake in the rules can go unnoticed |
| No motivated-intruder test of the published outputs | No CWE fits (governance) | Open; needs owner | ID (Identify) | Real-world re-identification risk is estimated, not tested |
| Retention and disposal of raw data are undefined | No CWE fits (governance) | Open; needs owner | GV (Govern), PR (Protect) | Raw data kept longer than needed is more to lose if the laptop is compromised |

Part B.4 was updated in PR #12 to reflect that secondary suppression (B2-08) is implemented in code.

## 6. The friction checker's checks, mapped

What [`scripts/check_resource_friction.py`](../scripts/check_resource_friction.py) looks for, and the weakness class
each observation relates to. The checker **observes**; it never tests or exploits anything (see
[`COST_OF_FRICTION.md`](COST_OF_FRICTION.md) §4).

| Observation | CWE | OWASP Top 10:2021 | Risk to survivors |
|---|---|---|---|
| Page not served over HTTPS at the end of redirects | CWE-319 Cleartext Transmission of Sensitive Information (name not re-checked) | A02 Cryptographic Failures | A visit to a help page can be seen or altered on a shared or monitored network |
| Third-party script or frame domains in the HTML | CWE-829 Inclusion of Functionality from Untrusted Control Sphere; CWE-359 | A08 Software and Data Integrity Failures | An outside company may learn that someone visited a help page |
| No quick-exit control on a DV help page | No CWE (tech-safety guidance, NNEDV Safety Net) | — | A person interrupted while reading has no fast way off the page |
| No safety guidance text (history, safer device) | No CWE (tech-safety guidance) | — | A visitor may not know their browsing can be seen |
| Error status, timeout or unavailability | No CWE (availability, CSF RC) | — | Help cannot be reached in the moment it is needed |
| No visible "last updated" date | No CWE (integrity of information, CSF ID) | — | A visitor cannot tell whether a phone number or program is current |

## 7. Controls, mapped to NIST CSF 2.0 and the NIST Privacy Framework

| Control | NIST CSF 2.0 function | NIST Privacy Framework function |
|---|---|---|
| Written rules A–G with reasons ([`SANITIZATION_RULES.md`](SANITIZATION_RULES.md)) | GV (Govern) | Govern-P |
| Data inventory and sources ([`SOURCES.md`](SOURCES.md), raw-file references) | ID (Identify) | Identify-P |
| Sanitizer guardrail: forbidden columns, timestamps, small-area demographics, small counts | PR (Protect) | Control-P |
| Small-cell and secondary suppression (K_MIN = 5) | PR (Protect) | Control-P |
| Allowlist `.gitignore`; raw data local only | PR (Protect) | Protect-P |
| CI guardrails on every pull request (paths, secrets, public data, text leaks, links, Spanish, risk docs, this table) | DE (Detect) | Control-P |
| Audits with findings logged ([`audit/`](audit/AUDIT_REPORT.md)) | ID (Identify), DE (Detect) | Govern-P |
| Private reporting route ([`SECURITY.md`](../SECURITY.md)) and responsible disclosure | RS (Respond) | Communicate-P |
| History cleanup and cache purge for exposed files (pending, owner) | RS (Respond), RC (Recover) | Protect-P |
| Plain-language, bilingual documentation | GV (Govern) | Communicate-P |

**Identifier check for this version.** ATT&CK T1589, T1591, T1591.001, T1593, T1593.002, T1594; CWE-200, 212, 359,
494, 829; CAPEC-118, 169; OWASP Top 10:2021 A02 and A08; LINDDUN's seven threat types; and the six CSF 2.0
functions were confirmed from official-site titles or summaries. The names of CWE-319, CWE-354 and CWE-400, the NIST
Privacy Framework function names, and the MITRE PANOPTIC activity identifiers were **not** re-checked in this build
(the official sites were unreachable) and should be confirmed before this document is cited. OWASP has also
published a 2025 Top 10; the 2021 labels are used here and named as such.

## 8. Responsible disclosure reminder

Weaknesses at other organizations are never published here. Records that could expose a survivor or a
confidential site are reported privately and never published, not even after a fix. The severity scale in §4 is
the one the policy uses. Full policy: [`RESPONSIBLE_DISCLOSURE.md`](RESPONSIBLE_DISCLOSURE.md). Problems in this
repository itself: [`SECURITY.md`](../SECURITY.md).
