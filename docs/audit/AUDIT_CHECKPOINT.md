# Audit checkpoint (round 1, complete; round 2 is tracked in `RUN_CHECKPOINT.md`)

Branch: `audit/line-by-line` (created from `main` at `9c7fe33`).
Findings go in `docs/audit/AUDIT_REPORT.md`. Never redo a finished batch.

## Batches
| # | Batch | Status |
|---|---|---|
| 1 | Repo hygiene | done |
| 2 | `scripts/process_data.py` | done |
| 3 | `scripts/fetch_raw_opendata.py`, `scripts/query_engine.py` | done |
| 4 | Documentation | done |
| 5 | Published data part 1 (`processed/public/` except contracts) | done |
| 6 | Published data part 2 (contracts in 5,000-row chunks; then approved `processed/` files) | done |
| 7 | `obsidian_vault_data/` tracked files | done |
| 8 | Compliance matrix and summary; open PR | done (PR opened after this commit) |

## Batch 6 chunk progress (city_contract_awards.csv, 53,447 data rows)
Method: detectors on every title and vendor name, then manual read of every flagged unique title and every vendor name on withheld rows.
- Chunk 1 (lines 2-5001): done
- Chunk 2 (lines 5002-10001): done. Rule E patterns in process_data.py widened after chunks 1-2 (see B6 findings when written). Working notes kept outside the repo.
- Chunk 3 (lines 10002-15001): done
- Chunk 4 (lines 15002-20001): done. Critical rule E finding (B6-01).
- Chunk 5 (lines 20002-25001): done
- Chunk 6 (lines 25002-30001): done
- Chunk 7 (lines 30002-35001): done
- Chunk 8 (lines 35002-40001): done
- Chunk 9 (lines 40002-45001): done
- Chunk 10 (lines 45002-50001): done
- Chunk 11 (lines 50002-53448): done. Vendor-name sweep of withheld rows done.
- Approved processed/ files reviewed; B6 findings written.

## Open questions for the owner
1. `docs/STANDARDS_AND_ETHICS.md` and `docs/AGGREGATION_RISK.md` do not exist. Were they meant to be committed? (B4-01)
2. One approved `processed/` file broke rules A and C (B1-01). Removed from the allowlist and untracked (owner approved). Clean up history after merge?
3. Is the `rehabilitator` column in the ranger file organizations or individuals? (B1-02)
4. Was the repository ever public before the 2026-09-28 history rewrite? (B1-10)
5. Complementary suppression: add secondary suppression, one geography per source, or drop exact totals from the public log? (B2-08)
6. How was the raw 311 animal-abuse file filtered? (B2-10)
7. Contracts: keep exact amount and dates for withheld DV/shelter rows (rule D), or coarsen them (rule E)? (B2-17)
8. Confirm the meaning of PD codes 344, 816, 940, 946. (B2-15)
9. Keep the abliterated default model? Document the choice and pin a digest. (B3-04)
10. Where do the four raw files used by process_data.py come from (dataset IDs, filters)? (B3-12)
11. Did the OD11 pull succeed with the quoted PD-code filter? (B3-11)
12. Citations for the README key findings, S8035 session year, Local Law 83 year, and Local Law 97 of 2021 scope. (B4-10)
13. Single-building ZIP codes: roll into "Other ZIP"? (B5-02)
14. CRITICAL: the contracts output broke rule E (B6-01); removed from the allowlist and untracked (owner approved). Re-run, review, re-allowlist, and clean up history?
15. Individual vendor names: keep (rule D) or replace (rule A)? (B6-08)
16. Re-check pets-in-shelter quarters that look duplicated. (B6-15)
17. Suppress small counts in the approved processed/ files, or document an exception? (B6-11, B6-12, B6-14)
18. Add SECURITY.md with a private reporting and takedown route? (B8-01)
