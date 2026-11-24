# How to keep the friction log

**What this is for.** Every time a public website, report, or data portal slows you down, write it down. Over
time the log shows how much time is lost, and on which kinds of sites. That is the "cost of friction" described
in [`COST_OF_FRICTION.md`](COST_OF_FRICTION.md). The column definitions are in
[`data_schema/friction_log_schema.md`](../data_schema/friction_log_schema.md).

## Before you start
1. Create the folder `raw/friction/` in the project on your computer. `raw/` is never committed, so everything
   in it stays private.
2. Create `raw/friction/friction_log.csv` with this first line (the header):

   ```
   entry_id,date,site_category,url,organization,error_type,task_blocked,task_note,minutes_lost,workaround,workaround_note,reported_to_agency,reported_date,mismatch_log_ref
   ```

3. Do **not** save the log in OneDrive, Dropbox, iCloud, Google Drive, or Box. Those apps upload files to the
   cloud.

## Each time something gets in the way
Add one line. It takes about a minute.

| Question | Column | Example |
|---|---|---|
| What number is this entry? | `entry_id` | `F0012` |
| What day was it? (no time) | `date` | `2026-10-02` |
| What kind of site was it? | `site_category` | `city_report_pdf` |
| What was the address? (stays private) | `url` | the page address |
| Who runs it? (stays private) | `organization` | the agency name |
| What went wrong? | `error_type` | `http_404` |
| What were you trying to do? | `task_blocked` | `find_report` |
| A short note (no personal data) | `task_note` | "quarterly report for the next quarter" |
| About how many minutes did you lose? | `minutes_lost` | `25` |
| What did you do instead? | `workaround` | `archived_copy` |
| A short note on the workaround | `workaround_note` | "used an older copy" |
| Did you tell the agency? | `reported_to_agency` | `no` |
| When did you tell them? | `reported_date` | (blank) |
| Is it already in the mismatch log? | `mismatch_log_ref` | `X05` |

**Tips**
- Log it even if the delay was short. Small delays add up, and that is the point.
- Estimate minutes honestly. A round number is fine.
- Write what happened, not why you think it happened. "The page returned 404" is a fact; a guess about the
  agency's reasons is not something the log records.
- Never write a survivor's information, a street address, or a shelter name in the log.

## How the existing mismatch-log items fit in
The private mismatch log (items `X01` to `X10`) records gaps between what should be published and what is. Most of
these are **data gaps** rather than outages. Log each one once, with `error_type = data_not_collected` (or
`pdf_only`, `outdated_info`, etc. if that fits better) and put the item number in `mismatch_log_ref`.

Two items are already described in this repository, so their mapping is shown here. **Do not fill in the other
rows in this file**: copy the table to `raw/friction/` and complete it there, from your private log.

| Mismatch item | What the repository says about it | `site_category` | `error_type` | `task_blocked` |
|---|---|---|---|---|
| `X04` | NYPD complaint data carries no DV flag ([`DATA_ARCHITECTURE.md`](DATA_ARCHITECTURE.md)) | `city_open_data` | `data_not_collected` | `find_data` |
| `X05` | No pet indicator in the Mayor's Management Report ([`findings/POLICY_ANALYSIS.md`](findings/POLICY_ANALYSIS.md) §2.3) | `city_report_pdf` | `data_not_collected` | `find_report` |
| `X01`–`X03`, `X06`–`X10` | Filled in only in your private copy | | | |

For mismatch items, `minutes_lost` is the time spent looking before concluding the data does not exist. If you do
not remember, leave it blank rather than guess.

## Publishing a summary
Only counts are ever published, and only when every count is at least 5 (rule F). For example:
"12 of 40 entries were `pdf_only`" can be published; "2 entries were `login_wall`" cannot, so it is folded into
"other" or left out. No URL, organization name, or note is ever published. A new summary file must also be named
in `.gitignore` by you before it can be committed.

## Checking websites automatically
The checker `scripts/check_resource_friction.py` looks at a list of public pages once each, like a normal
visitor, and records things such as whether the page loads, uses HTTPS, and has a quick-exit button. See
[`COST_OF_FRICTION.md`](COST_OF_FRICTION.md) §5 for how to run it.

---

## Resumen en español

El registro de fricción anota cada vez que un sitio web público, un informe o un portal de datos le hace perder
tiempo. Se guarda solo en su computadora, en `raw/friction/friction_log.csv`, que nunca se sube al repositorio.
Anote la fecha (sin hora), el tipo de sitio, qué falló, qué intentaba hacer, cuántos minutos perdió y qué hizo en
su lugar. No escriba datos personales, direcciones ni nombres de albergues. Escriba lo que pasó, no por qué cree
que pasó. Solo se publican conteos por categoría, y solo cuando cada cifra es de 5 o más.
