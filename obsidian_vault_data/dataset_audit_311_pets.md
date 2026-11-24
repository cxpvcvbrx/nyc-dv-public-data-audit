# Dataset Audit: 311 Animal Complaints and Pets in Shelter

## 1. Where the data comes from
- **Raw files (local only, never published):** a 311 export of animal-abuse requests (2020 to March 2026) and a 311 export of other animal-related requests. Both live in `raw/`, which is not in this repository.
- **Script:** `scripts/process_data.py` counts the raw rows and writes only totals.
- **Published files (in `processed/public/`):**
  - `animal_abuse_311_by_zip_year.csv`: year, borough, ZIP code, problem detail, count
  - `animal_abuse_311_by_precinct_year.csv`: year, borough, police precinct, count
  - `animal_related_311_by_community_board_year.csv`: year, borough, community board, agency, complaint type, count
- **Related file (in `processed/`):** `pets_in_shelter_clean_base.csv`, a city report of shelter applicants with pets, by year, quarter, and borough of entry.
- **Goal:** show how often people report animal problems to 311, next to what the city reports about shelter applicants who have pets.

## 2. Columns in the published files
- `year`: the year the request was made. No month, day, or time is published.
- `borough`, `zip`, `precinct`, `community_board`: the area. No address, street, or map point is published.
- `problem_detail`, `complaint_type`, `agency`: the type of request and the agency that got it.
- `count`: how many requests. Counts from 1 to 4 are hidden (blank) to protect privacy.
- `suppressed`: `True` when the count is hidden.

Record numbers, exact dates, addresses, and map points from the raw 311 files are **never** published. See `docs/SANITIZATION_RULES.md`.

## 3. Limits of this data
* **311 counts are reports, not events.** A count shows how many people called or filed online. It does not show how many animals were hurt.
* **A low count does not mean no problem.** People may not call 311 for many reasons. This data cannot tell us why.
* **Complaint types are broad.** An "animal abuse" request can be about a stray, a neighbor's pet, or a pet in a home. The data does not say whether a request was linked to domestic violence.
* **Hidden cells.** Many small counts are blank. Adding the visible numbers will give a total that is too low.

## 4. Rules for local AI helpers (Ollama)
> 1. Use only numbers that appear in the published files. Do not make up or estimate numbers.
> 2. Do not say why a count is high or low. Say what the data shows and what it cannot show.
> 3. A blank count means 1 to 4, not zero. Say so when it matters.
> 4. Never try to find, guess, or map a person, home, or shelter.
