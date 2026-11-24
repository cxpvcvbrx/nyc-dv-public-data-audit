# Instructions for AI coding sessions

This repo publishes privacy-sanitized, aggregate NYC public data about domestic violence (DV) resources and survivors with pets. Survivor safety comes before analytical convenience.

Read first: [`docs/STANDARDS_AND_ETHICS.md`](docs/STANDARDS_AND_ETHICS.md) (which laws and standards apply, and the ethical commitments), [`docs/AGGREGATION_RISK.md`](docs/AGGREGATION_RISK.md) (risk types; never document specific records or methods), and [`docs/SANITIZATION_RULES.md`](docs/SANITIZATION_RULES.md) (rules A–G).

## Hard rules
- Never add, request, or reconstruct raw data. `raw/` is local-only and gitignored; it is not in this clone, and that is intentional.
- Never publish addresses, coordinates, exact timestamps, record keys, contact fields, or anything that could help locate a person, household, or confidential shelter. See `docs/SANITIZATION_RULES.md` (rules A–G).
- Keep the rules intact: small-cell suppression (K_MIN = 5), the FORBIDDEN column guardrail in `scripts/process_data.py`, and borough-level demographics and shelter data.
- Never weaken `.gitignore`. It is an allowlist; nothing new in `processed/` is published without the owner's explicit approval.
- Never commit data files, `.zip`, `.txt`, `outputs/`, or anything under `obsidian_vault_data/` except files the owner names.
- Never add secrets, tokens, or credentials.
- Source rule: before any agent uses or fetches data from a new website, read its terms of use and `robots.txt`, record the result and visit date in `docs/SOURCE_REGISTER.md`, and stop and ask the owner if the terms forbid the use or are unclear.
- Code computes, AI explains: numbers come from Python, never from a model. Local Ollama models only; `:cloud` models are blocked.
- Work on a branch and open a pull request. Never push to `main`. The owner reviews and merges.
- Keep ONE README. The Spanish section lives inside `README.md` under `## Español` and uses neutral Latin American Spanish that also reads naturally for the Caribbean (Greater and Lesser Antilles) and Central America, not European Spanish (e.g. "computadora", "ustedes", "personas sobrevivientes", "niñas y niños").
- Do not speculate about the intent of any agency or organization; the data speaks for itself.

## You cannot run here
`scripts/process_data.py` needs local raw data; the fetch scripts (`fetch_raw_opendata.py`, `fetch_web_sources.py`) need internet access to the official sites. In cloud sessions, edit code and docs only. Say in the PR which scripts the owner must run locally to regenerate outputs. Never run `process_data.py` against the real repository in a cloud session, and never commit `processed/` files produced there: without `raw/` it skips every raw source and rewrites the log, so the log no longer matches the published tables.

## Working rules
- Stage files by name (`git add <file>`), never `git add -A` or `git add .`. Check `git status` before every commit.
- Agents only **draft** outward messages (emails, comments, disclosure notes, replies to critics). The owner reviews and sends.
- Do not subscribe to or monitor pull requests unless the owner asks.

## House style for public text (README, docs, findings)
- Write for the reader of each section. Families with pets often include children, so family-facing parts aim at
  about age 12:

  | Section | Main reader | Target |
  |---|---|---|
  | README opening and Purpose, "In plain words" sections, Spanish summaries, safety notices | Families, survivors, children in the household, advocates | About age 12 (grades 6–7): short sentences, everyday words |
  | Disclosure templates | Busy staff at agencies and providers | Grades 7–8: short and calm |
  | Finding summaries | Advocates, journalists, Council staff | About grade 8 |
  | Finding details, standards, policy analysis | Policymakers, lawyers, reviewers | Grades 10–12, but each opens with a plain summary |
  | Threat model, audit files, code docs | Security and data reviewers | Technical; no target |

  Family-facing text has no graphic descriptions of harm and nothing that reads like instructions for finding
  someone. Safety pointers link to official pages (911, the national hotline's own site, NYC's own pages) rather
  than relying on typed numbers alone. CI check 13 reports reading levels as advice; it never fails a build.
- The owner's own words (for example the memorial note at the top of the README) are not rewritten; only links
  may be added, with the owner's agreement.
- Calm and factual. No blame, no sarcasm, no "gotcha" framing. Describe what a record shows, not what someone meant.
- Plain language first: each document opens with a short summary a non-specialist can follow. Security and legal terms belong in the threat model and audit files; elsewhere, say it plainly (for example "someone trying to find a person who left", not "adversary").
- Use the same words everywhere: "survivor", "household", "the owner" (in process docs), "public record". Use they/them unless a source says otherwise.
- Every outside figure or legal statement carries its source in the same sentence, and a link to the official text where one exists (U.S. Code at uscode.house.gov, New York laws at nysenate.gov, NYC laws and data at nyc.gov or opendata.cityofnewyork.us). Mark anything not yet checked against the source as *(to verify)*. Never present an unverified figure as fact.
- Proportionality: describe risks honestly, without exaggerating them. Say when no documented case is known. Keep public-accountability data visible unless a rule requires otherwise.
- When time is reduced to the year, say so, and say how often the source itself publishes (see `docs/SOURCES.md`).
- Not legal advice: say so wherever a law is discussed.

## PR checklist
- [ ] No raw or row-level data added
- [ ] No forbidden columns or location detail introduced
- [ ] `docs/SANITIZATION_RULES.md` and README updated if rules or outputs changed
- [ ] Spanish section updated if the English section it summarizes changed
- [ ] Local commands the owner needs to run are listed
