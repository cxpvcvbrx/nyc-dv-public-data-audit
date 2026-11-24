# Dataset Audit: NYPD Arrests

## 1. Where the data comes from
- **Raw file (local only, never published):** NYPD Arrest Data (Year to Date) from NYC Open Data. The current published files cover 2025 only. It lives in `raw/`, which is not in this repository.
- **Script:** `scripts/process_data.py` counts the raw rows and writes only totals.
- **Published files (in `processed/public/`):**
  - `nypd_arrests_by_precinct_offense_year.csv`: year, borough, precinct, offense, law category, animal-crime flag, count
  - `nypd_arrests_demographics_by_borough_year.csv`: year, borough, offense, age group, sex, race, count
  - `nypd_animal_crime_arrests_by_borough_year.csv`: year, borough, offense detail, count
- **Goal:** show how many arrests were made, by type and area, next to other city data about domestic violence services.

## 2. Columns in the published files
- `year`: the year of the arrest. No month, day, or time is published.
- `borough`: Bronx, Brooklyn, Manhattan, Queens, or Staten Island.
- `precinct`: the police precinct. Precinct is only used in the file **without** age, sex, or race.
- `offense`, `offense_detail`, `law_category`: the type of charge. Law category codes: F = felony, M = misdemeanor, V = violation. A few rows have other codes (I, 9) or a blank code, as in the source.
- `age_group`, `sex`, `race`: shown only at the borough level, never with precinct or smaller areas (rule G).
- `animal_crime`: `True` when the charge matches the animal-crime code list in `docs/SOURCES.md` (some code meanings are still being confirmed).
- `count`: how many arrests. Counts from 1 to 4 are hidden (blank) to protect privacy.
- `suppressed`: `True` when the count is hidden.

Arrest numbers, exact dates, and map points from the raw file are **never** published. See `docs/SANITIZATION_RULES.md`.

## 3. Limits of this data
* **Arrests are not all incidents.** This data only shows cases where police made an arrest. Many incidents are never reported.
* **Domestic violence is not flagged.** The public arrest data has no field that marks a case as domestic violence. Assault, harassment, and other charges include both domestic and non-domestic cases.
* **Recent months may be low.** The source is updated over time, so the newest months may be incomplete.
* **Hidden cells.** Many small counts are blank. Adding the visible numbers will give a total that is too low.

## 4. Rules for local AI helpers (Ollama)
> 1. Use only numbers that appear in the published files. Do not make up or estimate numbers.
> 2. Say "reported arrests," not "crime rate" or "how much violence there is."
> 3. Do not say why a count is high or low. Say what the data shows and what it cannot show.
> 4. A blank count means 1 to 4, not zero. Say so when it matters.
> 5. Never try to find, guess, or map a person, home, or shelter.
