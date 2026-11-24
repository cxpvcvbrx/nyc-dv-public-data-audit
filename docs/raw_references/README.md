# REFERENCE sidecars for hand-downloaded raw files

`scripts/process_data.py` reads five raw files that were downloaded by hand before the download scripts existed
(audit finding B3-12). The files themselves stay in `raw/`, which is never published. The sidecars in this folder
**describe** each file: where it came from, what the script uses, and what is still unknown. They contain no data.

Fields marked **to confirm** must be filled in by the owner from the portal's download history. They are not
guessed. When a file is downloaded again with a script, its automatic `.REFERENCE.md` replaces the sidecar here.

| Raw file | Sidecar |
|---|---|
| `311.NYC.Service.Requests2020_to_20260316.csv` | [`311_animal_abuse.REFERENCE.md`](311_animal_abuse.REFERENCE.md) |
| `nyc_311_animals_raw.csv` | [`311_animal_related.REFERENCE.md`](311_animal_related.REFERENCE.md) |
| `NYPD_Arrest_Data__Year_to_Date_.csv` | [`nypd_arrests_ytd.REFERENCE.md`](nypd_arrests_ytd.REFERENCE.md) |
| `facilities_raw.csv` | [`facilities.REFERENCE.md`](facilities.REFERENCE.md) |
| `city_contracts_raw.csv` | [`city_contracts.REFERENCE.md`](city_contracts.REFERENCE.md) |
