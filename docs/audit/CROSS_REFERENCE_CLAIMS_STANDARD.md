# Cross-reference: `CLAIMS_STANDARD_and_SECURITY.md` and the other docs (2026-09-30)

Requested by the owner. `CLAIMS_STANDARD_and_SECURITY.md` ("CS"), `DATA_ARCHITECTURE.md` ("DA") and
`SANITIZATION_EXAMPLE.md` ("EX") are on the **unmerged branch `findings-batch-20260929`**. This run did not edit
that branch.

CS, DA and EX were compared with `STANDARDS_AND_ETHICS.md` ("SE"), `AGGREGATION_RISK.md` ("AR"),
`SANITIZATION_RULES.md`, `SOURCES.md`, `MANUAL_DOWNLOAD_STEPS.md`, the README and the audit files. The method was
a separate AI review session (read-only), and **nothing sensitive is quoted in this file**.

**Result: 40 items** — Critical 1, High 6, Medium 13, Low 18, Info 2. The top 25 are below; the other 15 are in
`REVIEW_OVERFLOW.md`.

> **Critical: do not merge `findings-batch-20260929` as it is.** CS Part B (XR-01) describes how contract records
> could lead to site information. EX (XR-03) reproduces a real vendor value that contains a street address. The
> old contract file is still in git history (R2-B1-01), so this text works as a method. The branch is on the
> (private) remote now. Recommended: keep the repository private; fix or remove those passages on that branch;
> and remove the branch's old commits the same way as R2-B1-01 (deleting or rewriting the branch is irreversible,
> so it is the owner's decision).

| ID | Sev. | Type | Where | Problem (generic) | Fix | Status |
|---|---|---|---|---|---|---|
| XR-01 | **Critical** | conflict (rule: never document how to locate) | CS B.2 table vs AR and RV-01 | Explains, path by path, how contract records could lead to site information, including one path marked "not mitigated" and a join with another table. | Delete the table. CS keeps one generic sentence and points to AR "Remaining risk" and rule E. | needs owner (branch not edited) |
| XR-02 | High | conflict / stale | CS B.6 and B.2 vs audit R2-B1-01 | Gives a count of exposed DV contracts and names sensitive fields; says the files are "unpublished" while they are still in history. The count differs from the audit's. | Generic sentence; "history cleanup pending (R2-B1-01)"; no counts or field names. | needs owner |
| XR-03 | High (Critical if the address is a program site) | conflict (same rule) | EX §2, §3.1 vs AR, rules B and E | Reproduces a real vendor value with a street address and calls it real. | Replace with a placeholder; keep only the generic lesson (location can hide in non-location fields). | needs owner |
| XR-04 | High | conflict | EX input record vs README, SE | Shows a survivor intake record and says the columns are from the project's sources; uses a realistic street, coordinates and lot number. | State that the project processes no such record; use obvious placeholders or the real 311/arrest column shapes. | needs owner |
| XR-05 | High | stale | EX §3.1, §5 vs SANITIZATION_RULES §2, R2-B6-02 | Describes a verification script that does not exist on any branch. | Remove; say approved files are checked by hand. | needs owner |
| XR-06 | High | conflict | DA §2.1–2.2, EX §4.1 vs rule F, R2-B6-02 | Quotes small quarterly household figures from an unsuppressed file. | Remove the figures; any change to time detail is an owner rule decision. | needs owner |
| XR-07 | High | conflict (same rule) | CS A.5, B.4 vs R2-B4-03 | Explains how published totals can narrow hidden cells while B2-08 is open. | "Hidden cells may be partly inferable (B2-08; fix pending)", with a pointer to SANITIZATION_RULES §6. | needs owner |
| XR-08 | Medium | conflict | CS B.5 vs SE, AR, B8-01 | CS says report privately; SE and AR invited a public issue. | **SE and AR fixed in branch:** no public issue for safety problems; private route planned (`SECURITY.md`, B8-01). CS pending. | fixed in branch (SE, AR); needs owner (CS, SECURITY.md) |
| XR-09 | Medium | duplicate / conflict | CS B.6 vs B8-02, fix lists | Incident steps in two places; CS leaves out the history rewrite, cache purge and fork check. | `SECURITY.md` (owner) owns the procedure; others point to it. | needs owner |
| XR-10 | Medium | stale | CS B.4; SE CSF row vs R2-B1-01 | History described as cleaned. | **SE fixed in branch** (R2-B4-53); CS pending. | fixed in branch (SE); needs owner (CS) |
| XR-11 | Medium | conflict | CS A.5 vs README rule A, decision 20 | "Never republish a lookup key", but notice IDs stay on non-sensitive contract rows. | Owner decision (fix list #3); the rules doc states the result and CS points to it. | needs owner |
| XR-12 | Medium | conflict | CS B.2 vs SANITIZATION_RULES §5, EX §3 | Planned form for republishing contracts differs (aggregate only vs row-level after review). | Owner decides; record it in SANITIZATION_RULES §5. | needs owner |
| XR-13 | Medium | conflict (legal) | CS A.1, A.2 vs README (R2-B4-11), SE | States a law's scope as fact, with no citation. | SE owns legal applicability; reword with a citation and "not legal advice". | needs owner |
| XR-14 | Medium | conflict | CS A.2 vs README key findings | CS names federal pet-related funding; the README says pet funding found so far is private. | Reconcile after the citation check; the funding finding document is the single source; update the README. | needs owner |
| XR-15 | Medium | conflict (intent) | DA §5 vs SE ethics #4, CLAUDE.md | Attributes a choice to the city (speculation about intent). | "No public instrument records this intersection." | needs owner |
| XR-16 | Medium | stale | CS B.3 vs R2-B6-02, R2-B5-01, B2-09, R2-B2-14 | Presents the controls as complete; some are partly in force; out-of-date guardrail description. | SANITIZATION_RULES owns a control list with status; CS points to it. | needs owner |
| XR-17 | Medium | stale | CS B.3; SE Open Data row; DA §7–8 vs SOURCES (B3-12) | Provenance overclaimed ("every pull"); DA says four hand-downloaded raw files, but there are five. | **SE fixed in branch**; DA and CS pending. | fixed in branch (SE); needs owner |
| XR-18 | Medium | duplicate | CS B.4 vs DA §7 | The raw-file checksum is never verified before processing (true). | SANITIZATION_RULES §6 should own the limitation, plus a code task for the owner. | needs owner |
| XR-19 | Medium | conflict | AR vs CS B.1, B.4 | AR overstated protection. | **Fixed in branch:** AR "Remaining risk" now covers outside knowledge, pending secondary suppression, and the rule D vs E trade-off (also R2-B4-58). | fixed in branch |
| XR-20 | Medium | duplicate (borderline method) | CS B.1, EX §4 (and Spanish), AR, rules §1, README | The adversary model is told five times; EX walks through confirming a guess. | AR owns a generic profile; EX keeps one sentence and a pointer. | needs owner (CS, EX) |
| XR-21 | Low | conflict (same rule) | CS B.4 vs AR | "Write down what you tried" in a motivated-intruder test would create the map AR forbids. | Notes stay private; publish only the date and pass/fail. | needs owner |
| XR-22 | Low | conflict | SE vs CS B.2, EX | Three versions of the date rule. | **SE fixed in branch** (R2-B4-50); EX column naming pending. | fixed in branch (SE); needs owner (EX) |
| XR-23 | Low | stale (same rule) | CS B.2 vs R2-B2-17 | Names which address forms the redaction misses. | Delete; AR already says keyword redaction can miss wording. | needs owner |
| XR-24 | Low | conflict | EX §2 vs rule E (R2-B4-19) | Describes the vendor rule wrongly. | Copy the rule E wording. | needs owner |
| XR-25 | Low | conflict | SE ethics #6 vs CS A.6 | Two correction logs named. | SE names `DEV_LOG.md` as the one log; CS points to it. | needs owner (CS) |

## Proposed structure (one owner per topic)
- **`STANDARDS_AND_ETHICS.md`**: standards, legal applicability, ethics, citations, and a short "How findings
  are stated" section taken from CS Part A.
- **`AGGREGATION_RISK.md`**: risk types, a generic adversary profile, the rule D vs E trade-off (generic, no
  fields or paths), remaining risk, and responsible disclosure. Reader reporting points to `SECURITY.md`.
- **`SANITIZATION_RULES.md`**: rules, guardrail, a control list with status, known limitations (k = 5 rationale
  with a citation, the checksum gap, secondary suppression), and review process.
- **`SECURITY.md`** (new, owner): private reporting, incident procedure (including history rewrite, cache purge
  and fork check), model pinning, and data retention. The author's personal opsec goes to private notes.
- **`DATA_ARCHITECTURE.md`**: layers diagram, geography, what each source records, limits and reproducibility,
  with pointers and no small-cell figures. **`SANITIZATION_EXAMPLE.md`** becomes fully synthetic.
- **`CLAIMS_STANDARD_and_SECURITY.md`**: retire it after the split, or keep it as a short index of pointers.

## Resolution in `docs/CLAIMS_STANDARD_and_SECURITY.md` (2026-09-30, branch `fix/xr01-claims-standard`)
The owner asked for these to be fixed so that every check passes. Items that live in CS are resolved there:

| Item | What changed in CS |
|---|---|
| XR-01 (Critical) | B.2 table removed. One generic paragraph remains, pointing to AGGREGATION_RISK. CI check 4 passes. |
| XR-02 | B.6 no longer gives a count or field names; points to SECURITY.md and the audit report |
| XR-07 | A.5 and B.4 describe secondary suppression generically, with its status |
| XR-08, XR-09 | B.5 and B.6 point to the existing SECURITY.md, the single incident procedure |
| XR-10 | B.4 states that history cleanup is pending (R2-B1-01) |
| XR-11, XR-12 | A.5 and B.2 reflect the owner decisions (no notice IDs; contracts as totals only) |
| XR-13 | "Not legal advice" note; the legal-scope example cites Finding 1 |
| XR-16, XR-17, XR-18 | B.3 points to SANITIZATION_RULES §4–§6 for controls and their status. Provenance is described accurately. The checksum limitation now lives in SANITIZATION_RULES §6 |
| XR-21 | Motivated-intruder notes stay private; only the date and pass/fail are published |
| XR-23 | Removed with the B.2 table |
| XR-25 | A.6 names `DEV_LOG.md` as the correction log |
| Stale figures | 313 → 315 awards; $4.58B → $4,598,661,694; B3-04 (model pinned) and B2-08 (secondary suppression) statuses updated; broken companion-file reference fixed |

Still open, outside CS:
- XR-20: the adversary model also appears in EX.
- The old table stays in **git history** until the planned history cleanup (together with R2-B1-01 and the vendor-address item).
