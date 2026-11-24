# REFERENCE: `311.NYC.Service.Requests2020_to_20260316.csv` (hand-downloaded; description only, no data)

- **What it is:** NYC 311 Service Requests, filtered to animal-abuse requests handled by NYPD.
- **Where it came from:** NYC Open Data (data.cityofnewyork.us).
- **Date range:** 2020 to 2026-03-16 (from the file name).
- **How it was obtained:** downloaded by hand from the public portal before the download scripts existed.
- **Where it is kept:** `raw/311.NYC.Service.Requests2020_to_20260316.csv` on the owner's computer only. Never published.
- **Sensitivity of the raw file:** HIGH: row-level service requests with addresses, map coordinates, exact times and request numbers.
- **Columns `scripts/process_data.py` uses:** `created date` (year only), `borough`, `incident zip` (folded: single-building and non-NYC ZIPs become "Other"), `problem detail (formerly descriptor)`, `police precinct`. No other column is read.
- **Public outputs made from it:** `animal_abuse_311_by_zip_year.csv`, `animal_abuse_311_by_precinct_year.csv`.
- **Still to confirm (owner):** Dataset ID; the exact filter used (agency and complaint type); download date. The script assumes every row is an animal-abuse request (audit B2-10).
- **Checksum:** to record. Run `python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" raw/311.NYC.Service.Requests2020_to_20260316.csv` and add the result here.
