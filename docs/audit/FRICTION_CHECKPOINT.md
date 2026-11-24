# Cost-of-friction run checkpoint

Branch: `analysis/cost-of-friction` (from main e66382b). Started 2026-09-30.

## Status
- [x] Task 1 — evidence research (4 subagents + 1 for threat-model IDs) — done; notes kept out of the repo, figures cited in COST_OF_FRICTION.md
- [x] Task 2 — friction log schema, `.gitignore` coverage, `docs/FRICTION_LOG_GUIDE.md` — done
- [x] Task 3 — `scripts/check_resource_friction.py` (passive) and `tests/test_check_resource_friction.py` (16 offline tests) — done
- [x] Task 4 — `docs/COST_OF_FRICTION.md`, links from README (EN/ES) and STANDARDS_AND_ETHICS — done
- [x] Task 4b — `docs/THREAT_MODEL.md` (143-row weakness register, dual-lens check passes) — done
- [x] Task 5 — `docs/CASE_STUDY_SECURITY_FRICTION.md` — done
- [x] Task 6 — review subagent (37 findings), fixes, PR — done

## Decisions
1. **`data_not_collected` added as an error type** so mismatch-log items (mostly data gaps) fit the schema. Additive; no rule changed.
2. **`raw/friction/` listed explicitly in `.gitignore`** although `raw/` already covers it. Additive only.
3. **Mismatch items X01–X10 are private.** Only X04 and X05 are described in the repo, so the guide maps those two and leaves the rest for the owner to fill in privately.
4. **A friction summary file stays private by default:** `processed/public/` is an allowlist, so a new `friction_summary_<date>.csv` is not committed until the owner names it in `.gitignore`.
5. **Category values are a fixed list** (the schema's site categories). A free-text category could carry an organization name into the public summary, so it is refused.
6. **Summary rule (revised after review F-02):** saved only if every category covers at least 5 sites; within a category, a count is hidden when it or its complement is 1 to 4, and "all"/"none" is hidden in categories under 10 sites; medians need at least 5 loaded pages. This is the most protective reading of rule F for sites; the owner may relax it (needs owner to confirm).
7. **No retries:** one page load per page. Redirect hops are followed like a browser (max 5), each at least 2 s apart (review F-03).
8. **Scripts on pages are never run;** only `script` and `iframe` sources in the HTML are read for third-party domains. Pixels loaded by JavaScript are therefore not seen (stated as a limitation).
9. **Research figures are snippet-level:** the egress proxy blocked every primary page, so each figure is marked "verify before citing".
10. **Cross-check with CLAIMS_STANDARD:** the threat model points to CS Part B.1 for the adversary profile instead of repeating it. CS B.3/B.4 still describe B2-08 and other controls as open; that is CS's own staleness (XR-16), left for the owner, not edited here.
11. **Unverified identifiers are named as unverified** (CWE-319, CWE-400 names, Privacy Framework function names, PANOPTIC IDs), not dropped silently. No PANOPTIC or aggregation CAPEC ID is cited.
12. **HRA facility counts not repeated;** only citywide bed and unit capacity is cited, from HRA's own report.
13. **Workforce burnout** was not researched in this run; the doc says so instead of giving a figure.

## Blockers
- Egress proxy blocks nyc.gov, usa.gov, ny.gov and the research sources (connect_rejected). The live test of the checker ran and recorded URLError for all three pages; the logic was tested end to end against a local test server instead. The owner runs the real check on her laptop.

14. **Every outside figure now carries †** (review F-01): none could be checked against its primary source here.
15. **Register status wording:** "public files not yet regenerated" where the fix is in code only; delta-audit rows say "Fix proposed in PR #8 (open)".

## Needs owner
- Verify each † figure in `docs/COST_OF_FRICTION.md` against its source (open each link on your laptop).
- Confirm or relax the summary suppression rule (decision 6); it is recorded in `docs/SANITIZATION_RULES.md` §5.
- Update `CLAIMS_STANDARD_and_SECURITY.md` B.4 (B2-08 now implemented) and fix line 129 (XR-01).
- Confirm the names of CWE-319, CWE-354 and CWE-400, the Privacy Framework function names, and (optionally) add PANOPTIC activity IDs.
- After a real run: review `processed/public/friction_summary_<date>.csv` and add it to the `.gitignore` allowlist only if you want it published.
- Workforce burnout evidence was not researched.

## Language availability (2026-09-30, branch `analysis/language-availability`, stacked on PR #9)
16. **Owner request:** count which languages help pages offer, so the impression that some communities (for example
    Arabic and South Asian language speakers) rarely see DV outreach can be measured.
17. **Passive only:** the page's `<html lang>`, `hreflang` links, and links whose whole text is a language's name. A
    machine-translation widget is recorded separately and never counted as a language offered.
18. **12 languages tracked:** the ten the project understands NYC Local Law 30 of 2017 to name (Spanish, Chinese,
    Russian, Bengali, Haitian Creole, Korean, Arabic, Urdu, French, Polish), plus Yiddish and Hebrew at the owner's
    suggestion. The owner should verify the city's current list.
19. **Same small-count rule** as the other summary columns. Results describe availability only, never why.
