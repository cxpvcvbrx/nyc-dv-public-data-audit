# How this project is audited

This project publishes public data about domestic violence (DV) services, so mistakes can put people at risk.
It is checked in two layers.

## Layer 1: automatic checks on every change
Every pull request, and every push to `main`, runs the guardrail checks in `.github/workflows/guardrails.yml`.
They take a few minutes and fail with a plain message that says what is wrong and how to fix it.

| # | What it checks |
|---|---|
| 1 | No forbidden files are in git: raw data, zips, downloads, `.txt` dumps, script outputs, vault folders |
| 2 | No secrets or personal email addresses anywhere in the history (GitHub no-reply addresses are fine) |
| 3 | Public tables follow the rules: no forbidden columns, no visible count under 5, demographics by borough only, no map coordinates |
| 4 | No street addresses, phone numbers or site names in public tables or in `docs/` |
| 5 | Python files have no syntax errors or undefined names |
| 6 | Links between documents work |
| 7 | Spanish text is neutral Latin American Spanish |
| 8 | The aggregation-risk and cost-of-friction documents never link to specific records or explain how to combine data |
| 9 | The offline unit tests pass (`python -m unittest discover -s tests`) |
| 10 | Every row of the threat model has both a framework ID and a "risk to survivors" entry |
| 11 | No disclosure case records, tracker rows or filled-in templates are committed, and no sentence linking the disclosure policy names an organization next to a weakness ([`RESPONSIBLE_DISCLOSURE.md`](RESPONSIBLE_DISCLOSURE.md)) |
| 12 | The owner-approved files in `processed/` (ENDGBV fact sheet, pets in shelter, equity indicators) show no counts the rules would hide: the sanitizer's own approved-file step is re-run on a copy and must change nothing |
| 13 | Advisory: the reading level of family-facing English sections (README Purpose, "In plain words") is reported; above about grade 8 is flagged for a second look. Never fails the build |

The checks only report **the file and line**, never the matched text, so a check cannot leak what it found.
If a check is wrong about a line (a false positive), the line can be listed in `scripts/checks/allowlist.json`
with a reason. Never use the allowlist to hide real personal data.

To run the same checks on your computer: `python scripts/checks/run_all.py`. The secret scan (check 2) and the
linter (check 5) need `gitleaks` and `ruff`; the workflow installs pinned versions.

## Layer 2: delta audit after changes
The automatic checks catch known patterns. A person, or a read-only review session, still reads what changed:
1. Find the latest audit tag (named `audit-YYYYMMDD`, for example `audit-20260930`).
2. List what changed since then: `git diff --name-only audit-YYYYMMDD..main`.
3. Read every changed line, and everything that depends on it (a changed script → the docs and tables it
   affects; an English change → the Spanish summary).
4. Record findings in `docs/audit/AUDIT_REPORT.md` under a heading with the date and the tag range.
5. After the fixes are merged, mark the new baseline:
   ```bash
   git tag audit-YYYYMMDD
   git push origin audit-YYYYMMDD
   ```

## When to run a full audit instead
Read **every** file, not only what changed:
- every 3 months;
- before making the repository public;
- after any change to the sanitization rules (`docs/SANITIZATION_RULES.md` or the rule code in `scripts/process_data.py`).

Full-audit results go in `docs/audit/AUDIT_REPORT.md` as a new round, and end with a new `audit-YYYYMMDD` tag.
