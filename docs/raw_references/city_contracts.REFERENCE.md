# REFERENCE: `city_contracts_raw.csv` (hand-downloaded; description only, no data)

- **What it is:** City Record contract awards.
- **Where it came from:** NYC Open Data or City Record Online (to confirm).
- **Date range:** to confirm.
- **How it was obtained:** downloaded by hand from the public portal before the download scripts existed.
- **Where it is kept:** `raw/city_contracts_raw.csv` on the owner's computer only. Never published.
- **Sensitivity of the raw file:** HIGH: contract titles can name residential program sites; notice IDs retrieve full notices.
- **Columns `scripts/process_data.py` uses:** `startdate` (year only), `enddate`, `agencyname`, `categorydescription`, `shorttitle` (used only to find DV-, shelter- and animal-related awards and site-naming vendors; never published), `vendorname`, `contractamount`. No other column is read.
- **Public outputs made from it:** `city_contract_totals_by_agency_vendor_year.csv` (totals only; private until the owner reviews it).
- **Still to confirm (owner):** Source, dataset ID, date range, download date.
- **Checksum:** to record. Run `python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" raw/city_contracts_raw.csv` and add the result here.
