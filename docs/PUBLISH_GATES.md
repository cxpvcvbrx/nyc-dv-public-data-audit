# When to pause, and when to make this public

Draft for the owner's review. Nothing here has been done unless it is checked. The owner decides when each gate is passed, and no agent or assistant makes the repository public.

## Gates (all must be passed before the repository is made public)

| # | Gate | Done when | Who |
|---|---|---|---|
| 1 | History cleaned | The two files that were once committed and later removed (row-level animal-rescue records and the contract-awards file) are removed from all of Git history by rewriting history (or a fresh repository is started), and clones and forks are checked. See `docs/audit/AUDIT_REPORT.md`, R2-B1-01 | Owner, with help. **Done 2026-11-24 for this repository:** it was started fresh from one commit of the cleaned tree; the earlier repository stays private and must never be made public |
| 2 | Published files match the stated rules | `pets_in_shelter_clean_base.csv` and the facilities files are regenerated locally so counts under 5 are suppressed or merged, and `python scripts/checks/run_all.py` passes, including check 12 (approved files) | Owner (needs local raw data) |
| 3 | License and settings | A license is chosen, branch protection is on for `main`, secret scanning is on, private vulnerability reporting is on | Owner |
| 4 | Legal and factual claims verified | Each legal citation and each outside figure is checked against an official source and logged in `docs/SOURCE_REGISTER.md`, or removed. Unverified items are labeled | Owner, with a second reader |
| 5 | Sources logged | Every website used has a row with terms, robots.txt and visit dates | Assistant drafts, owner confirms |
| 6 | Disclosure cases settled | Any report that a public record may expose a confidential location has been sent privately and followed up (day 14 and day 30). Nothing about it is posted publicly | Owner |
| 7 | Safety review by a person | A DV advocate or a privacy professional reads the repository for locating risk and survivor safety and the review is recorded | Owner arranges |
| 8 | Small-count policy applied | The two-tier plan is applied: public files merged or suppressed, detailed layer kept private with a named access list | Owner |
| 9 | Language check | Spanish text is read by a native speaker, and the checks pass | Owner |
| 10 | Owner sign-off | The owner reads the final README, findings and files once more and says go | Owner |

## Pause rules (stop and do not publish when any is true)
- A file in `processed/public/` has a visible count under 5 or any location finer than borough for shelter data.
- A new source was used without its terms and robots.txt being read first.
- A claim appears that is not verified or labeled unverified.
- Anyone reports a possible locating risk. Fix it first, privately.
- A visual (chart, Canva or Tableau) shows a number that is not in a published file.
- The README still contains a `[PLACEHOLDER` or `[PENDIENTE` marker.

Latest check against these gates: [`docs/audit/PREPUBLICATION_CHECK_2026-11-24.md`](audit/PREPUBLICATION_CHECK_2026-11-24.md).

## After going public
Check the repository from a signed-out browser, search for any removed file name in the history view, keep the private tracker local, and review again after each new data file.
