# REFERENCE: `facilities_raw.csv` (hand-downloaded; description only, no data)

- **What it is:** NYC Facilities Database.
- **Where it came from:** NYC Open Data or NYC Department of City Planning (to confirm).
- **Date range:** snapshot at download (to confirm).
- **How it was obtained:** downloaded by hand from the public portal before the download scripts existed.
- **Where it is kept:** `raw/facilities_raw.csv` on the owner's computer only. Never published.
- **Sensitivity of the raw file:** HIGH: facility names, addresses and coordinates, including shelter-type facilities.
- **Columns `scripts/process_data.py` uses:** `facname`, `facsubgrp`, `factype` (used only to find DV- and shelter-related facilities; names are never published), `facgroup`, `boro`, `cd`, `capacity`. No other column is read.
- **Public outputs made from it:** `facilities_by_district_type.csv`.
- **Still to confirm (owner):** Source (portal or agency download), dataset ID or release version, download date.
- **Checksum:** to record. Run `python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" raw/facilities_raw.csv` and add the result here.
