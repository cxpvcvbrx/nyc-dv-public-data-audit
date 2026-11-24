# Access protocol for the private detailed layer (draft)

**Status: draft for the owner's review. Not legal advice. A lawyer and a DV legal advocate should read it before it is used.** Nothing in this protocol has been put into practice.

## What this covers
The public repository holds merged and suppressed aggregate tables. The owner may keep a **private detailed layer**: the same aggregates with small counts left unmerged, and finer detail where useful for confirming gaps. See `docs/SANITIZATION_RULES.md` and `docs/AGGREGATION_RISK.md`.

**What the private layer never holds:** survivor records, row-level raw data, names, addresses, coordinates, exact times, record keys, or contact details. Row-level raw data stays only on the owner's computer (`raw/`), as `CLAUDE.md` requires. If the private layer holds no information about any person, there is nothing about a person to obtain.

**Where it lives:** on the owner's computer, or in a separate private repository with named access only, two-step login, and no public forks. A private repository is still held on a company's servers. The finest detail is safest kept local.

## How the private layer is built
Run on the owner's computer only, where `raw/` is, from the public repository's folder:

```
python scripts/process_data.py --private-out ../nyc-dv-private-analysis
```

- **What changes:** rule F (small-cell suppression) is off, so counts of 1 to 4 stay visible. Nothing else changes.
- **What still applies:** rules A, B, C, E and G and the forbidden-column guardrail. Shelter data and demographics stay at borough level. No record keys, names, addresses, coordinates or exact times.
- **Where it goes:** `<folder>/tables/`, each file named `*__private.csv`, with `PRIVATE_LOG.md` and a `PRIVATE_LAYER.md` marker. The script refuses a folder inside this repository and refuses a table with as many rows as its raw input.
- **What it skips:** the approved files in `processed/`. They are already suppressed in place, so their small counts cannot be recovered here.
- **What keeps it out of this repository:** `.gitignore` ignores those names, and check 1 fails if any of them is committed.

## Who may ask

| Requester | What they may receive | How they are verified | Conditions |
|---|---|---|---|
| Policymaker or staff | Aggregate tables and findings, no row-level data | Official email or office request, confirmed by calling the office's main line (not a number the requester gives) | Written purpose. Cite the public findings unless the owner agrees otherwise |
| DV organization | The same aggregates, plus finer detail only where the owner judges it safe | Confirmed through a public partner list or a referral from an organization the owner already trusts | Written agreement on use, no onward sharing, no finer geography than borough for any shelter data |
| Cybersecurity professional | Read-only review of pipeline code, checks and aggregate tables, not unpublished detail | Referral, or a track record the owner can check | Short written agreement. Findings reported privately (see `SECURITY.md`) |
| Police, a lawyer or another authority | Only through a lawful written request, handled by the owner's lawyer | Verified through the agency's official channel | Owner talks to a lawyer first. Ask a DV legal advocate whether any law-enforcement access is wise at all, because some survivors have good reason to fear contact with police or immigration systems |

## Rules for every request
1. **Written request:** who is asking, for what purpose, and what exactly is needed.
2. **Verify through a separate channel:** the owner reaches out to the requester, not the other way round.
3. **Minimum necessary:** the least detail that meets the purpose, merged or at borough level wherever possible.
4. **Time-limited sharing:** one export or an expiring link. No standing collaborator access.
5. **Access log:** who received what, when, why, and the deletion date. Kept on the owner's computer, never committed (like `raw/disclosures/`).
6. **Agreement:** a short written use agreement, reviewed by a lawyer, that bars re-identification attempts, onward sharing and publication of any small count.
7. **Revocation:** the owner can end access at any time and the recipient deletes the files.
8. **Safety stop:** if a request touches a survivor, a household, or the location of any shelter, the answer is no, whoever is asking.

## Honest limits
- **Detail can locate people.** A small count together with a precinct and a year can point to one household, even without a name. See `docs/AGGREGATION_RISK.md`.
- **Data held can be demanded.** Data the owner holds may be subject to legal requests. Ask a lawyer how that applies and what should be kept.
- **No one here can judge legitimacy for the owner.** The owner, with a lawyer or advocate, decides who qualifies.
- **This protocol does not make the private layer safe by itself.** The owner's own device security and a named access list matter more.

## Before first use
- [ ] Lawyer reviews this protocol and the use agreement
- [ ] A DV legal advocate reviews the police and immigration question
- [ ] Owner decides where the private layer lives (local only, or a separate private repository)
- [ ] Access log and use-agreement template created and kept private
