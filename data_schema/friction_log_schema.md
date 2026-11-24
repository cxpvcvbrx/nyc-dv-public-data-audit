# Friction log schema

A **friction log** records each time a public resource gets in the way of a task: a page that does not load, a
form that only exists on paper, a filter that returns nothing. It measures the cost of friction in minutes and
blocked tasks. Guide for filling it in: [`docs/FRICTION_LOG_GUIDE.md`](../docs/FRICTION_LOG_GUIDE.md).

## Where the log lives
- **Private log (full detail):** `raw/friction/friction_log.csv` on the owner's computer. `raw/` is gitignored, so
  this file is never committed. Only this copy holds URLs and organization names.
- **Public outputs:** counts by category only (for example "9 entries were PDF-only"), and only when every cell
  covers at least 5 entries (rule F). No URL, organization name, or free text is published.

## Columns

| Column | Type | Required | Allowed values / format | Published? |
|---|---|---|---|---|
| `entry_id` | text | yes | `F0001`, `F0002`, … (a running number in this log only) | no |
| `date` | date | yes | `YYYY-MM-DD` (the day only; no time) | year only |
| `site_category` | text | yes | one of the categories below | yes (counts) |
| `url` | text | yes | the page address | **never** |
| `organization` | text | no | who runs the site | **never** |
| `error_type` | text | yes | one of the error types below | yes (counts) |
| `task_blocked` | text | yes | one of the task types below | yes (counts) |
| `task_note` | text | no | a short description; no personal data, no addresses | **never** |
| `minutes_lost` | number | no | whole minutes, best estimate; blank if not remembered | yes (totals / medians) |
| `workaround` | text | yes | one of the workaround types below | yes (counts) |
| `workaround_note` | text | no | what was done instead | **never** |
| `reported_to_agency` | text | yes | `yes`, `no` | yes (counts) |
| `reported_date` | date | no | `YYYY-MM-DD` if reported | no |
| `mismatch_log_ref` | text | no | an item from the private mismatch log, e.g. `X04` | no |

### `site_category`
`city_open_data` · `city_agency_page` · `city_report_pdf` · `state_agency_page` · `federal_agency_page` ·
`dv_program_page` · `hotline_directory` · `legal_text` · `other`

### `error_type`
| Value | Meaning |
|---|---|
| `http_404` | page not found |
| `timeout` | the page did not load within about 20 seconds (the checker's limit) |
| `temporarily_unavailable` | the site says it is down or under maintenance |
| `pdf_only` | the information exists only as a PDF (no table or data file) |
| `paper_only` | the information or form exists only on paper or in person |
| `broken_filter` | a search or filter returns nothing or the wrong records |
| `login_wall` | an account or login is required to see public information |
| `outdated_info` | the page is visibly out of date (old dates, closed programs, wrong numbers) |
| `data_not_collected` | the information is not collected or not published anywhere (a gap, not an outage) |
| `other` | anything else (explain in `task_note`) |

`data_not_collected` is included so that existing mismatch-log items, which are mostly
data gaps, can be logged too (see the guide).

### `task_blocked`
`find_data` · `verify_figure` · `find_service_info` · `find_report` · `download_file` · `read_law_or_rule` · `other`

### `workaround`
`none_found` · `archived_copy` · `other_source` · `manual_transcription` · `records_request` · `asked_agency` · `other`

## Rules
1. No personal data, no survivor information, no street addresses, no shelter names in any column.
2. The log records **what happened to the task**, never a guess about why an agency did something.
3. A single entry is never published. Public summaries are counts by category with at least 5 entries per cell.
4. An organization-level security weakness seen while logging (for example, a page served without HTTPS) is not
   published; see the responsible-disclosure section of [`docs/COST_OF_FRICTION.md`](../docs/COST_OF_FRICTION.md).
