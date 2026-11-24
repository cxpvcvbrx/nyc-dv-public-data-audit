# REFERENCE: `NYPD_Arrest_Data__Year_to_Date_.csv` (hand-downloaded; description only, no data)

- **What it is:** NYPD Arrest Data (Year to Date), full file.
- **Where it came from:** NYC Open Data (data.cityofnewyork.us); dataset ID listed in `docs/SOURCES.md` as uip8-fykc (to confirm).
- **Date range:** year to date at download (published tables show 2025).
- **How it was obtained:** downloaded by hand from the public portal before the download scripts existed.
- **Where it is kept:** `raw/NYPD_Arrest_Data__Year_to_Date_.csv` on the owner's computer only. Never published.
- **Sensitivity of the raw file:** HIGH: row-level arrests with arrest keys, exact dates, map coordinates and demographics.
- **Columns `scripts/process_data.py` uses:** `ARREST_DATE` (year only), `ARREST_BORO`, `ARREST_PRECINCT`, `OFNS_DESC`, `LAW_CAT_CD`, `PD_CD` and `PD_DESC` (animal-crime flag), `AGE_GROUP`, `PERP_SEX`, `PERP_RACE` (borough level only). No other column is read.
- **Public outputs made from it:** `nypd_arrests_by_precinct_offense_year.csv`, `nypd_animal_crime_arrests_by_borough_year.csv`, `nypd_arrests_demographics_by_borough_year.csv`.
- **Still to confirm (owner):** Dataset ID confirmation; download date; whether any filter was applied.
- **Checksum:** to record. Run `python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" raw/NYPD_Arrest_Data__Year_to_Date_.csv` and add the result here.
