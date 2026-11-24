# REFERENCE: `nyc_311_animals_raw.csv` (hand-downloaded; description only, no data)

- **What it is:** NYC 311 Service Requests, animal-related requests from all agencies.
- **Where it came from:** NYC Open Data (data.cityofnewyork.us).
- **Date range:** to confirm.
- **How it was obtained:** downloaded by hand from the public portal before the download scripts existed.
- **Where it is kept:** `raw/nyc_311_animals_raw.csv` on the owner's computer only. Never published.
- **Sensitivity of the raw file:** HIGH: row-level service requests with addresses, map coordinates, exact times and request numbers.
- **Columns `scripts/process_data.py` uses:** `created date` (year only), `borough`, `community board`, `agency`, `problem (formerly complaint type)`, `problem detail (formerly descriptor)` (used only to keep animal-related rows). No other column is read.
- **Public outputs made from it:** `animal_related_311_by_community_board_year.csv`.
- **Still to confirm (owner):** Dataset ID; the filter used; date range; download date.
- **Checksum:** to record. Run `python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" raw/nyc_311_animals_raw.csv` and add the result here.
