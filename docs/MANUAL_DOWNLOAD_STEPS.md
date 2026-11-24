# Manual download steps

Use these steps only if `scripts/fetch_web_sources.py` cannot reach a source. **The script is safer:** it downloads
only the columns listed below. A manual download has every column, so delete the extra ones right away.

Only use official websites. Do not log in, pay, or solve a CAPTCHA to get data; if a site asks for one, stop and
note it in `MANUAL_MANIFEST.csv`.

## Before you start
1. Save every download into `raw/web_intake/` inside this project. **Do not save into OneDrive, Dropbox, iCloud,
   Google Drive or Box.** Those apps upload files to the cloud, and raw files must stay on your computer.
2. Never add these files to git. `raw/` and `*.zip` are already ignored; do not change that.
3. Record each manual download in `raw/web_intake/MANUAL_MANIFEST.csv` (a separate file from the script's
   `MANIFEST.csv`). Use this header, in this order:
   `file,source_id,website,page_or_search_used,downloaded_utc,rows,columns_kept,sha256`
   The SHA-256 is a fingerprint of the file, so anyone can check later that it did not change. Get it with
   `python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" <file>`.

## W24 — Checkbook NYC (if the script cannot connect)
1. Go to https://www.checkbooknyc.com.
2. Choose **Contracts** at the top.
3. Search for the vendor name, for example `Urban Resource Institute`. Open only the exact vendor.
4. Pick the fiscal year.
5. Click **Export** and choose CSV. Save it as
   `raw/web_intake/CL_RAW_W24_checkbook_contracts_<vendor>_fy<year>_manual_<YYYYMMDD>.csv`.
6. **Right away**, open the file and keep only these columns; delete every other column:
   original amount, current amount, spent to date, vendor, agency, contract type, award method, expense category,
   start date, end date, registration date, industry, M/WBE category.
7. Delete any rows for other vendors. Save.
8. Repeat with **Spending**. Keep only: agency, department, check amount, expense category, fiscal year, issue
   date, payee name, spending category, industry, M/WBE category.
9. Repeat for `Volunteers of America-Greater New York` and `Safe Horizon`.
Menu and column names on the site may differ slightly. When unsure whether to keep a column, delete it
(`docs/SANITIZATION_RULES.md`, rule E).

## W25 — Federal awards (OJP data is MANUAL ONLY)
OJP award list:
1. Go to https://www.ojp.gov/funding/explore/ojp-award-data.
2. Open the list of OJP awards since fiscal year 2021 (awards by state and city).
3. Filter the state to **New York** and download the list as CSV.
4. Save it as `raw/web_intake/CL_RAW_W25_ojp_awards_ny_manual_<YYYYMMDD>.csv`.
5. **Right away**, keep only: award number, recipient name, award amount, fiscal year, program office,
   solicitation or program title, award description. Delete address or location columns and anything else.
6. Write the dataset name and the exact web address in the manual manifest, so the dataset can be added to the script later.

If the script's USAspending.gov request is blocked on your network:
1. Go to https://www.usaspending.gov → **Search** → **Award Search** → Advanced Search.
2. Filter: Grants; Agency: Department of Justice, Office of Justice Programs; Recipient location: New York;
   Assistance listing: 16.582; keywords: `pet`, `pets`, `PAWS`, `animal`, `animals`. Click **Download**.
3. **Right away**, keep only: award ID, recipient name, award amount, awarding agency, awarding sub agency,
   start date, end date, description. Delete every address, place-of-performance and other column.

## W26 — NY Social Services Law § 459-h
Web page (no account needed):
1. Go to https://www.nysenate.gov/legislation/laws/SOS/459-H.
2. Save the page (File → Save Page As, format HTML) or print it to PDF.
3. Name it `raw/web_intake/CL_RAW_W26_nysenate_sos_459h_page_manual_<YYYYMMDD>.html` (or `.pdf`).

API (optional; the web page above is enough):
The NY Senate offers a free API key. You need an email address to sign up. It is optional; the web page is enough.
1. Sign up at https://legislation.nysenate.gov. The key arrives by email.
2. Set the key for this terminal session only, without it being saved in your shell history:
   - macOS / Linux: `read -s NYSENATE_API_KEY && export NYSENATE_API_KEY` (paste the key, press Enter)
   - Windows, PowerShell 7.1 or newer: `$env:NYSENATE_API_KEY = Read-Host -MaskInput "Key"`
3. Run `python scripts/fetch_web_sources.py --source nylaw`.
Never put the key in a file, a commit, or a chat.
