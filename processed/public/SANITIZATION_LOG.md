# Sanitization log

Run: 2026-11-28 11:03  |  small-cell threshold K_MIN = 5

- `animal_abuse_311_by_zip_year.csv` <- `311.NYC.Service.Requests2020_to_20260316.csv`: about 51,500 raw rows (rounded) -> 5,539 public rows (2,961 small cells suppressed)
- `animal_abuse_311_by_precinct_year.csv` <- `311.NYC.Service.Requests2020_to_20260316.csv`: about 51,500 raw rows (rounded) -> 564 public rows (18 small cells suppressed)
- `animal_related_311_by_community_board_year.csv` <- `nyc_311_animals_raw.csv`: about 30,500 raw rows (rounded) -> 2,330 public rows (1,393 small cells suppressed)
- `nypd_arrests_by_precinct_offense_year.csv` <- `NYPD_Arrest_Data__Year_to_Date_.csv`: about 279,000 raw rows (rounded) -> 4,254 public rows (1,382 small cells suppressed)
- `nypd_animal_crime_arrests_by_borough_year.csv` <- `NYPD_Arrest_Data__Year_to_Date_.csv`: about 100 raw rows (rounded) -> 12 public rows (10 small cells suppressed)
- `nypd_arrests_demographics_by_borough_year.csv` <- `NYPD_Arrest_Data__Year_to_Date_.csv`: about 279,000 raw rows (rounded) -> 7,049 public rows (3,456 small cells suppressed)
- `facilities_by_district_type.csv` <- `facilities_raw.csv`: about 5,700 raw rows (rounded) -> 2,105 public rows (1,799 small cells suppressed)
  - contracts: published as totals only; 5,847 DV/shelter/animal-related awards included in totals; 1,057 vendor names masked because they name a site; 1 masked because they contain a date, time or contact detail
- `city_contract_totals_by_agency_vendor_year.csv` <- `city_contracts_raw.csv`: about 53,400 raw rows (rounded) -> 39,320 public rows
- `processed/endgbv_fact_sheet_clean_base.csv` (approved file): small counts hidden in count columns (28 rows with hidden cells)
- `processed/pets_in_shelter_clean_base.csv` (approved file): small counts hidden in count columns (14 rows with hidden cells)
- `processed/equity_nyc_clean_base.csv` (approved file): small counts hidden in count columns (1245 cells)
