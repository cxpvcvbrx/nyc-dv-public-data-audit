# Finding 7: Domestic incident reports and animal-abuse reports, borough level, NYC only

> This work is offered in memory and in respect of people harmed by domestic violence. See the [acknowledgment and disclaimer](../../README.md).

**Evidence tier:** Record (published counts, compared directly; no cause asserted)
**Sources:** ENDGBV Annual Fact Sheet data (`processed/endgbv_fact_sheet_clean_base.csv`); 311 animal-abuse
reports by precinct (`processed/public/animal_abuse_311_by_precinct_year.csv`, summed to borough; see the note on hidden cells in section 4);
NYPD animal-crime arrests (`processed/public/nypd_animal_crime_arrests_by_borough_year.csv`)
**Date:** 2026-10-04 · **Reproduce with:** `python scripts/compare_dv_pet.py` (reads only files already in this repo)

> **On method.** This compares counts that city agencies published. It does not say why the numbers move
> together or apart, and it does not speculate about any agency's intent. Not legal advice.

## 1. What was compared

Domestic incident reports (DIRs, intimate-partner plus family-related, filed by NYPD) against 311 animal-abuse
reports, by borough, for 2020 to 2023, the four full years in both sources. Borough is the only level all
sources share. The tables below are the script's output; no figure here was typed from a model.

## 2. Result

| Year | Borough | DIRs | 311 animal-abuse reports | 311 reports per 1,000 DIRs |
|---|---|---|---|---|
| 2020 | Bronx | 49,186 | 1,310 | 26.6 |
| 2020 | Brooklyn | 52,593 | 2,118 | 40.3 |
| 2020 | Manhattan | 28,326 | 1,189 | 42.0 |
| 2020 | Queens | 40,989 | 1,792 | 43.7 |
| 2020 | Staten Island | 9,282 | 481 | 51.8 |
| 2021 | Bronx | 51,153 | 1,098 | 21.5 |
| 2021 | Brooklyn | 56,750 | 2,276 | 40.1 |
| 2021 | Manhattan | 30,201 | 1,284 | 42.5 |
| 2021 | Queens | 41,611 | 1,741 | 41.8 |
| 2021 | Staten Island | 10,071 | 389 | 38.6 |
| 2022 | Bronx | 57,050 | 1,296 | 22.7 |
| 2022 | Brooklyn | 59,731 | 2,436 | 40.8 |
| 2022 | Manhattan | 30,905 | 1,242 | 40.2 |
| 2022 | Queens | 45,420 | 2,031 | 44.7 |
| 2022 | Staten Island | 11,207 | 422 | 37.7 |
| 2023 | Bronx | 56,495 | 1,599 | 28.3 |
| 2023 | Brooklyn | 60,132 | 2,407 | 40.0 |
| 2023 | Manhattan | 30,952 | 1,310 | 42.3 |
| 2023 | Queens | 47,266 | 2,063 | 43.6 |
| 2023 | Staten Island | 11,256 | 560 | 49.8 |

- **Rank correlation across the 20 borough-years: 0.79.** Within each single year it is 0.70 to 0.90, with only five
  boroughs per year, which is too few to support any significance claim.
- **Most of that agreement is borough size.** Both counts rise with the number of people in a borough. This repository
  holds no population data, so it does not adjust for that, and the correlation should not be read as DV and
  animal abuse being linked.
- **The ratio is the more informative number.** The Bronx has the lowest ratio of 311 animal-abuse reports to DIRs
  (21.5 to 28.3 per 1,000 DIRs). Brooklyn, Manhattan and Queens sit near 40 to 45. Staten Island ranges from 37.7
  to 51.8. The data shows this difference. It does not show why.
- **Change 2020 to 2023:** DIRs rose 9.3% (Manhattan) to 21.3% (Staten Island). 311 animal-abuse reports rose 10.2%
  (Manhattan) to 22.1% (Bronx). The Bronx is the one borough where the two changes differ by more than 5 points
  (+14.9% DIRs, +22.1% reports).

> **Correction, 2026-10-15 (audit defect D4).** The script was re-run after the published files were
> regenerated with small-count suppression (pull request #19). Three 311 counts in the table changed
> (2020 Manhattan 1,194 → 1,189; 2021 Bronx 1,126 → 1,098; 2022 Brooklyn 2,468 → 2,436), and with them
> the Bronx's low end (22.0 → 21.5), the Manhattan change in reports (+9.7% → +10.2%) and the arrest
> figures in row 4 below. The rank correlations did not change. Recorded rather than silently fixed.

## 3. Discrepancies found (direct, with where each one stands)

| # | What | Figures | Status |
|---|---|---|---|
| 1 | The repo's own file lists a 2002 citywide DIR total of 22,492, but the five borough values add to 222,492. | Gap is exactly 200,000 | **Likely a dropped digit in the file.** All other borough-reporting years match their citywide totals exactly. Check against the source before correcting. Not used in this comparison. |
| 2 | The 2024 ENDGBV Fact Sheet lists a citywide DIR total of 249,077. Its intimate-partner (116,051) and family (92,884) counts add to 208,935. | 40,142 unexplained (corrected 2026-10-15 from 40,061, which was a subtraction error: 249,077 − 208,935 = 40,142; audit defect D5) | **Unverified lead.** Read from a text summary of the PDF, not the PDF. Likely a third category, but the summary did not say. Check the PDF footnotes. 2024 is not in the table above for this reason. |
| 3 | A figure attributed to the Mayor's Office (December 2025) — **17 of 54** DV shelters accepting pets — set against the DHS Local Law 97 report for April to June 2025, which shows 10 of 12,727 applicants with pets. | 31% of shelters vs 0.08% of applicants | **Coverage mismatch, not an error — and the first figure is unverified.** Different populations: Local Law 97 reporting appears to cover homeless shelters, not DV shelters (this repo's reading, Finding 1, which leaves one qualification open). The report sits on the HRA site, so the label "DHS/HRA" is used in the source notes. **No published Mayor's Office document stating "17 of 54" has been located, so that figure, and the 31% derived from it, are unverified. See `POLICY_ANALYSIS.md`.** |
| 4 | NYPD animal-crime arrests by borough are published for 2025 only. 10 of 12 cells are hidden under the small-count rule (K_MIN = 5), including secondary suppression. | Visible counts total 30 citywide (Bronx 14, Manhattan 16), a lower bound | No ratio against DIRs is computed. 2025 DIRs are not in this repo. |

## 4. Limits, stated plainly

> **Correction, 2026-10-20 (audit defect D4, follow-up).** The 2026-10-15 re-run updated sections 2 and 3
> but missed this section, which still described the file before regeneration (13 hidden cells). The
> counts below are from the current file.

- **The 311 totals are lower bounds.** The precinct file hides 18 of its 564 cells across 2020 to 2026: counts under 5, plus cells hidden so those small counts cannot be worked out by subtraction. In 2020 to 2023 the hidden borough cells are two in Manhattan (2020), two in the Bronx and two in Manhattan (2021), two in Brooklyn (2022) and two in Manhattan (2023). Hidden cells are left out of the borough sums, as are 16 reports with an unspecified borough in 2023. The effect is small against borough totals of about 1,100 to 2,500, but the figures are not exact.
- **Both counts pass through the same channel.** NYC's animal-cruelty page says a 311 report is connected to the local police precinct. A change in how willing people are to involve police could move both counts. (Read in a text summary of the page; check before citing.)
- **311 reporting is known to differ by neighborhood.** Published studies of NYC 311 data find that who reports varies by area and group. The studies read for this project cover other complaint types (heat and hot water, reporting delays), not animal abuse, so they cannot be applied directly to this comparison.
- **Who reports to police also differs.** ENDGBV's 2020 report finds higher intimate-partner incident rates for Black residents (227.4 vs 79.2 per 10,000) and that high-poverty neighborhoods held 42.2% of intimate-partner incident reports with 24.4% of the population. The report states that it covers only DV reported to NYPD and that DV is underreported. Language access and immigration status may also affect who reports. No source read here gives counts by borough for these.
- **Different things are counted.** A DIR is a police report of a domestic incident. A 311 animal-abuse report is a
  call from anyone about any animal, in any setting. Neither shows how many animals were in a DV situation.
- **Reporting is not occurrence.** Who calls 311, who calls the police, and what each office records differ by
  borough and over time.
- **Borough totals cannot say anything about individual households.** Reading a borough pattern as a statement
  about a person or household is a known error.
- **Four years, five boroughs.** Too little to estimate trends with confidence.
- **No record in these sources links an animal to a DV incident.** Today the public data cannot answer the question
  this comparison is reaching for. A routine written record of animals in police and child-welfare paperwork would
  make it answerable.
- Research outside this repo links animal abuse and DV (for example Ascione et al., 2007, *Violence Against Women*,
  13(4), 354-373, a sample of women in DV shelters). That is a different kind of evidence from the counts above, and
  it was read only through a text summary of the publisher's landing page, so check the paper itself before citing.

## Resumen en español

**Hallazgo 7: informes de incidentes domésticos y denuncias de maltrato animal, a nivel de condado (borough), solo Nueva York.**

- Se compararon los informes de incidentes domésticos (DIR, de la policía) con las denuncias de maltrato animal al 311, por condado, de 2020 a 2023.
- Los dos conteos suben y bajan juntos entre condados (correlación de rangos 0.79 con 20 casos), pero gran parte de eso se debe al tamaño de cada condado. Este repositorio no tiene datos de población, así que no se puede ajustar.
- La razón entre denuncias al 311 y DIR es más baja en el Bronx (22 a 28 por cada 1,000 DIR) que en Brooklyn, Manhattan y Queens (alrededor de 40 a 45). Los datos muestran la diferencia; no muestran la causa.
- Discrepancias: un total de 2002 en el archivo del repositorio parece tener un dígito de menos (diferencia de 200,000, por revisar); el total de 2024 de ENDGBV no coincide con la suma de sus partes (pista sin verificar); "17 de 54 albergues" —cifra atribuida a la Oficina del Alcalde, diciembre de 2025, **sin documento publicado localizado, por lo tanto no verificada**— y "10 de 12,727 solicitantes" miden poblaciones distintas.
- Ningún dato público une a un animal con un incidente de violencia doméstica. Anotar a los animales en los informes policiales y en los expedientes de protección infantil permitiría responder esa pregunta.
- Esto no es asesoría legal.
