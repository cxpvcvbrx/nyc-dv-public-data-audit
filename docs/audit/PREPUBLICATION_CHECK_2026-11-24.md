# Pre-publication check, 2026-11-24

> **Update, same day: the owner chose option 1.** This repository was started fresh from a single commit of the cleaned tree. It has one branch, no tags, no pull-request refs, and no earlier history, so P1 to P5 do not apply here. They still apply to the earlier repository, which stays private and must never be made public. Commit IDs and pull-request links in older audit files and `DEV_LOG.md` refer to that earlier repository.

**In plain words:** before this repository is made public, everything anyone could download from it was checked again: every branch, tag and pull-request ref, and every version of every file in history. The current files are clean. Old versions in history still hold things that must not go public. The repository should stay private until the items marked **Blocks publication** are closed. Making it public is the owner's step alone.

Checked by Claude (cloud coding session) at the owner's request. Nothing was deleted, rewritten, merged, or changed in the repository's settings. No raw data was used; `raw/` is not in this clone.

## What was checked

- All refs on GitHub: 3 branches, 1 tag, and 25 pull-request refs, fetched 2026-11-24. 432 distinct file versions across 31 paths.
- Every file version scanned for: secret and key formats (cloud keys, GitHub tokens, private keys, API tokens), email addresses, phone numbers, coordinates, street addresses, ID-number shapes, and local file paths (Windows user folders, `/Users/`, `/home/`).
- Every version of the published tables on `main` checked for visible counts under 5.
- The 13 guardrail checks (`python scripts/checks/run_all.py`) run on the current tree.
- GitHub settings readable from this session: visibility, license, forks.

## Results

| # | Item | Severity | Status |
|---|---|---|---|
| P1 | The two Critical files removed on 2026-11-06 (R2-B1-01) are still reachable through all 25 pull-request refs. Re-confirmed on 2026-11-24: branches and the tag are clean; pull-request refs are not. | Critical | **Blocks publication.** Needs GitHub Support purge, or a fresh repository (see "Options") |
| P2 | Older versions of Finding 3 in the earlier repository's history quote a value that could point to a program site (D1-01). The current text is fixed. The Gate 1 rewrite did not cover this file. | Critical | **Blocks publication.** Needs a second history rewrite of that text, or a fresh repository |
| P3 | Versions of the published tables from before 2026-10-05 are in `main`'s history. They predate secondary suppression and the single-building ZIP grouping; one older version of `pets_in_shelter_clean_base.csv` shows 21 counts between 1 and 4 (borough level). A code comment with a count of 1 is also in history (B3-07). | Medium | Owner decision: rule F says no count under 5 is published anywhere, history included |
| P4 | The branch `local-work-20260929` is on GitHub again. DEV_LOG (2026-10-15) records it as deleted; the 2026-11-06 force-push recreated it from the rewritten history. It holds Obsidian settings files, a methodology note, a recovery script and pre-suppression versions of the tables. No local paths or personal data were found in it. | Medium | Owner decision: delete the branch before publishing |
| P5 | The branch `finding02/paws-ny-recipients` is not merged into `main`. It would become public with the repository. | Low | Owner decision: merge through a pull request, or delete |
| P6 | No license file. Branch protection, secret scanning and private vulnerability reporting could not be read from this session. `SECURITY.md` tells readers to use private vulnerability reporting, so it must be on before publishing. | Medium | Gate 3, owner |
| P7 | `docs/SOURCE_REGISTER.md`: terms of use are read and logged for S1 only. S2 to S10 are marked "could not open" or "not read", and the sources listed under "Not yet registered" have no row. | Medium | Gate 5, owner confirms |
| P8 | README rule E says the facilities file predates the widened shelter filter (R2-B5-01). The current `SANITIZATION_LOG.md` shows a run on 2026-10-05, after the filter change on 2026-09-30, so the caveat may be out of date. Not changed here. | Low | Owner confirms, then close R2-B5-01 and update the caveat |
| P9 | README has a marked placeholder for time saved. | Low | Owner fills it in before publishing (pause rule in `docs/PUBLISH_GATES.md`) |

## What was found clean

- No secrets, keys, tokens or credentials in any version of any file, on any ref.
- No personal email addresses. Commit emails are GitHub or Anthropic no-reply addresses only. The email-shaped matches are test fixtures.
- No local file paths. The only matches are a fake test path and a public website path.
- No raw data, and nothing from the local Obsidian vault except the two audit notes the owner named and, on the old branch only, Obsidian settings files with no file paths in them.
- Phone numbers appear only as public organization hotlines (`processed/hra_dv_partners_clean_base.csv`, allowed under rule A) and safety numbers in the README.
- The street address in `docs/SANITIZATION_EXAMPLE.md` is in a page that says every record on it is invented.
- The repository is private and has no forks.
- All 13 guardrail checks pass on the current tree.

## Options for P1 to P4 (owner decides)

1. **Start a fresh repository from the current `main` tree.** One commit, no old branches, tags or pull-request refs. This closes P1 to P4 at once and does not depend on GitHub Support. The cost is losing the pull-request discussion history on GitHub; the audit trail stays in `DEV_LOG.md` and `docs/audit/`. Gate 1 already allows this route.
2. **Keep this repository.** Run a second `git filter-repo` pass (replace the address text in every old version of Finding 3, and decide on the older tables), force-push, delete `local-work-20260929`, then ask GitHub Support to purge pull-request refs and cached views. Publication waits on GitHub Support.

Either way, every clone made before the rewrite must be deleted and re-cloned, not pulled.
