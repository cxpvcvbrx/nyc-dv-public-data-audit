# Finding 4 — Three consecutive quarters of the City's machine-readable file do not match the City's own published reports

> This work is offered in memory and in respect of people harmed by domestic violence. See the [acknowledgment and disclaimer](../../README.md).

**Evidence tier:** Record (two official City publications, compared directly)
**Sources:** Eleven DHS PDF reports, covering twelve quarters, issued under Local Law 97 of 2021, and the NYC Open Data
extract `5nux-zfmw` retrieved 2026-09-29
**Date:** 2026-09-29 · **Revised:** 2026-09-30, coverage extended from 5 to 9 verified quarters; 2026-11-03, coverage extended from 9 to 11 after hand verification of the combined first report; 2026-12-31, wording corrected (note below)

> **Update, 2026-12-26.** The live file was read again. The three rows in §2 are unchanged. The file now also
> has `2026 Qtr 3` (January–March 2026) and `2026 Qtr 4` (April–June 2026). The four fiscal year 2026
> reports were not at the web addresses the earlier reports use. Search results show newer reports on another City
> website, the Government Publications Portal. This project calls those reports **hard to find**, and §4.2 says exactly
> what that means. The owner has since opened the FY26 Q1 report, and it matches the file (§4.3). The
> other three have not been compared yet. That brings the total to twelve of the file's fifteen quarterly rows checked. Neither new row adds to the count of households
> choosing to forego shelter, so the file's quarterly total is still 29 and the reconciled figure is still 43. The
> other totals below describe the thirteen quarterly rows in the 2026-09-29 extract; §3.1 gives them for all fifteen.

> **Correction of wording, 2026-12-31.** Earlier versions said two quarters were "missing from the file". That was not
> precise. The file **has rows labeled** for both quarters. What does not appear, in those rows or any others, is the set of
> **figures the City's PDF reports give** for them. Earlier versions also described the repeated figures as a "copied" or
> "dropped" row. The record shows that figures repeat; it does not show how that happened. "Floor" is now "reconciled
> count", because unchecked rows could move the total either way. No figure or total changed.

> **On method.** This finding compares two documents the City published. It does not assert a cause,
> and it does not assert which of the two is correct — only that they disagree, and by how much.
> Every figure below is transcribed from the source named beside it and is reproducible by anyone
> holding the same two sources. §7 states what DHS would need to say to resolve it. This is a reading of
> public documents, not legal advice.

---

## 1. The finding

> New York City publishes its Local Law 97 pet-in-shelter data twice: as quarterly PDF reports on
> `nyc.gov`, and as a machine-readable file on NYC Open Data.
>
> **Twelve of the file's fifteen quarterly rows have been checked against a published PDF. Seven match
> on all three fields compared. Two more match except that the PDF leaves the forego-shelter cell blank. Three do not — and they are consecutive.** **Three of the four fiscal year 2024 quarters**
> (October 2023 through June 2024) disagree with the City's own reports.
>
> **For two of those quarters, the reported figures appear nowhere in the file.** The file has rows labeled for
> October–December 2023 and January–March 2024, so the quarterly records exist. But the applicant and pet counts in the
> City's PDFs for those quarters do not match those rows, or any other row.
>
> The variable this affects most is the one the entire policy question rests on. The published file
> reports **29** households that chose to forego shelter in its quarterly rows (October 2022 on; a separate row for 2022 reports 26 more). Reconciled against the City's own PDFs, the
> figure is **43**.
>
> **Fourteen of those 43 households, about a third, are not reflected in the quarterly rows of the file
> a researcher, a journalist, or a Council staffer would download.** The data does not record
> why a household chose to forego shelter, or where it went.
>
> The mismatch is **localized, not general.** That should make it easier to check, and it is why this
> finding is stated as a data-quality problem rather than as a reason to distrust the series.

---

### 1.1 A small number on paper is not a small number of people

> These are the people the City recorded, not everyone this happened to. A small number here means few were
> counted. It does not mean few were affected.

The reports count only applicants who came to a homeless-shelter intake center and reported a pet on the City's
questionnaire. They cannot show people who never applied because they expected a pet to be turned away, people
who had a pet and did not report it, or people who entered a domestic violence shelter, which this report does not
cover ([Finding 1](FINDING_01_statutory_scope.md)). How many people that is cannot be known from this record.

---

## 2. The comparison, row by row

Each PDF was compared with the Open Data file on three fields (the reproduction script matches on the first two).
Counts from 1 to 4 are shown as "<5" (rule F).

| Open Data row | Period covered | PDF report | Applicants (CSV vs PDF) | Had pet | Chose to forego | |
|---|---|---|---|---|---|---|
| `2023 Qtr 4` | Apr–Jun 2023 | FY23 Q4 | 17,256 = 17,256 | 34 = 34 | 17 = 17 | ✓ |
| `2024 Qtr 1` | Jul–Sep 2023 | FY24 Q1 | 11,651 = 11,651 | <5 = <5 | <5 = <5 | ✓ |
| **`2024 Qtr 2`** | **Oct–Dec 2023** | **FY24 Q2** | **12,274 ≠ 13,526** | **<5 ≠ <5** | 0 = 0 | **✗** |
| **`2024 Qtr 3`** | **Jan–Mar 2024** | **FY24 Q3** | **11,901 ≠ 10,824** | **<5 ≠ 17** | **0 ≠ 14** | **✗** |
| **`2024 Qtr 4`** | **Apr–Jun 2024** | **FY24 Q4** | **11,874 ≠ 12,274** | <5 = <5 | 0 / blank† | **✗** |
| `2025 Qtr 1` | Jul–Sep 2024 | FY25 Q1 | 11,901 = 11,901 | <5 = <5 | 0 / blank† | ✓ |
| `2025 Qtr 2` | Oct–Dec 2024 | FY25 Q2 | 11,847 = 11,847 | <5 = <5 | 0 / blank† | ✓ |
| `2025 Qtr 3` | Jan–Mar 2025 | FY25 Q3 | 11,704 = 11,704 | 10 = 10 | <5 = <5 | ✓ |
| `2025 Qtr 4` | Apr–Jun 2025 | FY25 Q4 | 12,727 = 12,727 | 10 = 10 | <5 = <5 | ✓ |
| `2023 Qtr 2` | Oct–Dec 2022 | combined first report | 15,371 = 15,371 | <5 = <5 | <5 = <5 | ✓ |
| `2023 Qtr 3` | Jan–Mar 2023 | combined first report | 15,974 = 15,974 | 6 = 6 | <5 = <5 | ✓ |
| `2026 Qtr 1` | Jul–Sep 2025 | FY26 Q1 (added 2026-12-26) | 12,062 = 12,062 | 16 = 16 | <5 = <5 | ✓ |
| `2026 Qtr 2` | Oct–Dec 2025 | **no PDF located** | 12,118 | 17 | <5 | — |

† The PDF cell is blank, not zero. A blank is not counted as a mismatch.

**Nine of the twelve checked rows have no conflicting figure**: seven match on all three fields in this table, and
two match on the two fields the PDF fills in. The two
combined-report rows carry the borough-column exception in §5.3. The file is not generally unreliable.
On these three fields, the mismatches are confined to three consecutive rows in fiscal year 2024.

### 2.1 What is in the three rows that do not match

All three rows are present in the file. The figures inside them differ from the PDF for the same period. In
two rows, they match the PDF for a **different** period:

| Open Data row | What the PDF for that period says | What the row actually contains |
|---|---|---|
| `2024 Qtr 2` | 13,526 applicants, fewer than 5 pet households | figures that match the FY24 Q4 report (12,274 applicants, fewer than 5 pet households, and the same species and placement fields) |
| `2024 Qtr 3` | 10,824 applicants, **17** pet households, **14 foregoing shelter**, 8.57 avg days | figures that match the FY25 Q1 report (11,901 applicants, fewer than 5 pet households) |
| `2024 Qtr 4` | 12,274 applicants, fewer than 5 pet households | the same pet figures, but applicants **11,874**, which matches none of the reports checked |

`2024 Qtr 2` and `2024 Qtr 4` are identical on **every** data field — species, boroughs, placements,
forego counts — and differ only in applicant count. `2024 Qtr 3` and `2025 Qtr 1` are identical
including applicant count.

**What this does not show.** Matching figures are an observation, not an explanation. Many of these cells are zero or
under 5, so some agreement between quarters could happen by chance. This project has not established why the figures
repeat, or at what step. Only DHS or the Open Data publisher can say.

### 2.2 The consequential one

The City's FY24 Q3 report is a signed DHS publication on Department of Social Services letterhead.
For January through March 2024 it reports:

| | |
|---|---|
| Total applicants | **10,824** |
| Had pet | **17** |
| **Chose to forego shelter** | **14** |
| Average days foregone | **8.57** |
| Would have entered shelter with pet if allowed | **15** |
| Borough of entry (intake-center location) | Bronx 15; other boroughs fewer than 5 each |
| Placement | family 12; friend and other fewer than 5 each |

Searching the Open Data file for `Total Applicants = 10,824` returns **zero rows**. Searching for a
2024-labelled row with `Had Pet = 17` returns **zero rows**. The file does have a row labeled for this
quarter (`2024 Qtr 3`). It is this report's figures that were not found, under that label or any other.

---

## 3. What this does to the headline numbers

Reconciled means: where a published PDF exists for a row, the PDF's figures replace the file's.

| Measure | As published | Reconciled | Change |
|---|---|---|---|
| Households reporting a pet | 114 | **126** | +12 |
| **Chose to forego shelter** | **29** | **43** | **+48%** |
| Would have entered shelter with pet if allowed | 96 | **106** | +10 |
| Total applicants | 168,660 | **169,235** | +575 |

**The differences run in both directions:** `2024 Qtr 2` shows more pet households than its PDF (both are under 5), while `2024 Qtr 3`
shows fewer than 5 against the PDF's 17, and none of the PDF's 14 foregoing households.

The +12 and +10 rest partly on the FY24 Q2 PDF's counts under 5, which rule F keeps out of this document;
those cells can be traced in the City's PDF (§9) and in the transcription in `scripts/reconcile_ll97.py`.

**These figures are not final.** As of 2026-11-03, two quarterly rows could not be checked (the first has since been checked, §4.3): `2026 Qtr 1` and `2026 Qtr 2`,
the two most recent, have no published PDF located (§4). *Corrected 2026-10-15 (audit defect D15) to count
four rows, matching Finding 6 §4. Updated 2026-11-03 to two, in both findings, after the hand verification
recorded in §5. The reconciled figures above do not change, because the combined-report rows match the file
on these fields.*

### 3.1 The same totals with the two newest quarters (added 2026-12-26)

The City's file now has fifteen quarterly rows, October 2022 through June 2026. The new rows are `2026 Qtr 3` (10,663
applicants, 19 with a pet) and `2026 Qtr 4` (10,561 applicants, 12 with a pet). Neither records anyone choosing to
forego shelter.

| Measure | As published | Reconciled | Change |
|---|---|---|---|
| Households reporting a pet | 145 | **157** | +12 |
| **Chose to forego shelter** | **29** | **43** | **+14** |
| Would have entered shelter with pet if allowed | 120 | **130** | +10 |
| Total applicants | 189,884 | **190,459** | +575 |

The differences are the same as in the table above, because they come from the same three rows. Three of the fifteen
rows (`2026 Qtr 2`, `2026 Qtr 3` and `2026 Qtr 4`) have not been compared with a report. They are included here as the
City published them. These totals count the people the City recorded, not everyone affected (§1.1).

---

## 4. Two quarters in the file have no published report

`2026 Qtr 1` (July–September 2025) and `2026 Qtr 2` (October–December 2025) are present in the Open
Data file. No corresponding PDF was found at the URL pattern every other report in the series uses:

```
https://www.nyc.gov/assets/hra/downloads/pdf/news/FY{YY}Q{N}-LL-97-of-2021-Quarterly-Report-on-Pets-Whose-Owners-Enter-Homeless-Shelters.pdf
```

Both `FY26Q1` and `FY26Q2` return **HTTP 404**.

§ 21-327(c) requires that each quarterly report be **posted** on the department's website *and*
submitted to the Speaker and the Mayor. These two quarters carry among the largest pet counts in the recent
series — **16 and 17 households**. They are the only rows in the file that cannot be verified against
anything, and they are the rows a current analysis would lean on hardest.

This is stated as an observation about what this project could locate, not as a finding of
non-compliance. A report may be posted at a URL outside the established pattern. §7 lists it as an
open question.

### 4.1 The next report was not located

The latest quarter in the file covers **October–December 2025**. On the timing shown by the first
report (data through September 30 reported on January 15, about three and a half months later), the
report for **January–March 2026** would be expected by about mid-July 2026. As of 2026-09-30 it was not
located in the file or at the URL pattern. The report for **April–June 2026** would have been expected by about
mid-October 2026. Last checked 2026-09-30; both may have been posted since. This is an observation about what this project could locate, not a finding of
non-compliance, and it is not legal advice.

### 4.2 What "hard to find" means here (added 2026-12-26)

**"Hard to find" means the reports are public, but the page where people would look for them doesn't list them
or say where they are.**

What was checked on 2026-12-26:

- The Department of Homeless Services [Stats & Reports page](https://www.nyc.gov/site/dhs/about/stats-and-reports.page)
  lists the Local Law 97 pet reports through FY25 Q4 (April–June 2025). It lists none after that, and it has no link
  or note pointing to the Government Publications Portal.
- Search results show at least three newer reports on that portal: [FY26 Q1](https://a860-gpp.nyc.gov/concern/nyc_government_publications/6m311v28x?locale=en)
  (July–September 2025), FY26 Q2 (October–December 2025) and FY27 Q1 (July–September 2026).
- The owner opened the portal by hand and downloaded the FY26 Q1 report (§4.3).
- FY26 Q3 and FY26 Q4 did not appear in those results. The portal refused an automated visit, so it was not
  searched directly.

What the phrase does not mean:

- **Not "missing."** At least three of the newer reports are listed on the portal. The other two may be there too.
- **Not "hidden."** That word would suggest a purpose. The record shows where the reports are listed, not why.

This section updates the "not located" statements in §2, §4 and §4.1, which describe what was checked by 2026-09-30.
It is not a finding of non-compliance, and it is not legal advice.

### 4.3 The FY26 Q1 report matches the file (added 2026-12-26)

The owner downloaded the July–September 2025 report from the Government Publications Portal and compared it with the
City's file as read the same day. **All 15 figures printed in the report match `2026 Qtr 1`.** Five cells in the
report are blank (Brooklyn, Manhattan, foster care provider, nonprofit provider, animal shelter). The file shows 0 for
each. The report does not say whether a blank means zero or missing.

This adds one checked row and changes no total: the file still shows 29, and the reconciled figure is still 43.
Three rows have not been compared with a report: `2026 Qtr 2`, `2026 Qtr 3` and `2026 Qtr 4`. The statements in §3 and §4
that count fewer checked rows, or say this report was not located, describe what was known by 2026-11-03.

---

## 5. The first report, and a number that appears nowhere in the data

The earliest publication in the series is a **combined report** covering three periods at once. Its
own footnote explains why:

> *"The first report submission for LL 97 of 2021 will contain the three reports that were due on
> January 15, 2023, April 15, 2023, and July 15, 2023."*

> *"The first report required by this local law due on January 15, 2023 includes all data obtained
> since the inception of the Pets in Shelter Questionnaire on February 1, 2022 through September 30,
> 2022."*

This resolves a long-standing question about the file's single annual row: it covers **1 February –
30 September 2022**, an eight-month inception period, and must never be summed with the quarterly
rows.

### 5.1 The 730 days

The same report carries this footnote, verbatim:

> *"Of the 26 households who reported delayed shelter entry, their responses in terms of how long
> they delayed entry ranged from 1 to 730 days."*

The reported range reaches up to two years.

The Open Data file's annual row records those 26 households. Its `Chose to Forego Shelter for How
Many Days (avg)` field for that row is **blank**. The range exists only in a footnote on a PDF, so it is
invisible to anyone who downloads the dataset without opening the PDFs. The footnote does not record
why entry was delayed.

*Hand-verified 2026-10-08 against the page itself (SHA-256 `dfbdd499…f95a96`). The body figures are
confirmed on every field except the borough split described in §5.3. The two footnotes quoted above are
verbatim. The file used for this comparison was the 2026-03-16 Open Data snapshot, not the 2026-09-29
extract cited at the top of this finding; repeating the comparison against the cited extract is an open
task (§7).*

### 5.2 A column that has never been used, and why

Across every quarterly row in the file, `Pet(s) placed with non-profit` is **0** — in all thirteen
rows and the annual row. The combined first report, however, reports a small non-profit count (fewer
than 5) for the inception period.

In the Open Data file the same small count appears in a different column, `Pet(s) placed with foster care
provider`, while the file's own *non-profit* column holds zero.

§ 21-327 asks the report to name any affiliated not-for-profit organization for these placements (see the statute's exact text). A column
that never receives a value cannot surface a naming failure. Verified 2026-10-08. The report prints this count under Non-Profit and has no foster-care category at
all. The Open Data file carries the value in its foster-care column and shows zero under non-profit. The
other four placement values match the report exactly in all three periods.

### 5.3 Manhattan and Brooklyn are exchanged in both quarterly columns

For both `2023 Qtr 2` (Oct–Dec 2022) and `2023 Qtr 3` (Jan–Mar 2023), the report places a suppressed,
under-5 count of households in Manhattan and shows Brooklyn as 0. The Open Data file reverses this:
Manhattan 0, and the count in Brooklyn.

Three things are worth stating precisely:

- The borough totals agree in both quarters. Only the split between the two boroughs differs.
- The annual row is correct. Its Bronx, Manhattan and Brooklyn values match the report exactly. The
  exchange affects the two quarterly columns only.
- The report's row order is Bronx, Brooklyn, Manhattan. The file's column order is Bronx, Manhattan,
  Brooklyn. That is a factual difference in ordering between the two documents. No claim is made here
  about how the values came to be placed as they are.

Per §6.2 and the report's own footnote 5, borough is the intake-center location, not where the household
lives. The discrepancy is therefore about which center recorded the household, not about where anyone is.
It is still a disagreement between the City's two publications of the same quarter.

### 5.4 A total the report prints and the file does not carry

The report carries a `Pet Placement` total row — 67, `<5` and 5 for the three periods. The Open Data file
has no corresponding column. The value equals the sum of the five placement rows in every period, so
nothing is lost arithmetically, but the published total itself is not in the file.

---

## 6. Three interpretation rules established from the PDFs

### 6.1 The quarter labels are fiscal, not calendar

The FY25 Q1 report states **"July–September 2024," "Fiscal Year 2025," "Qtr 1."** The FY25 Q2 report
states **"October–December 2024," "Fiscal Year 2025," "Qtr 2."** New York City's fiscal year runs
**July 1 – June 30**.

| File label | Actual period |
|---|---|
| `Qtr 1` | July – September of the **previous** calendar year |
| `Qtr 2` | October – December of the **previous** calendar year |
| `Qtr 3` | January – March |
| `Qtr 4` | April – June |

The file carries no field stating this. **A chart built without the conversion is mislabeled by up to
six months.** `2026 Qtr 1` is July–September 2025.

### 6.2 The borough field is where the building is, not where the person is

Every PDF carries this footnote:

> *"Borough of shelter entry is the based on the intake center location."*

The file records **107 of 114** pet-reporting households in the Bronx and **zero** in Manhattan
across the quarterly rows. That does not describe where applicants with animals live. It describes
**which intake centers they were routed to.**

**Any map built from this field maps City facilities, not people.** This project does not publish a
borough map of this dataset. This also explains anomaly `S04`: Queens and Staten Island have no
columns because the relevant intake centers are not there, and the omission originates in the City's
own PDFs rather than in the Open Data conversion.

### 6.3 The City's stated error model places every discrepancy on the applicant

Every report in the series carries this footnote, verbatim:

> *"All responses received on the Pets in Shelter Questionnaire are applicant provided. Any
> discrepancies in the data are attributable to applicant reporting."*

Stated as a matter of record: the report's only declared source of error is the person answering the
question. **The discrepancies documented in §2 are between two City publications of the same quarters.** The footnote
describes how answers were collected. It does not, by itself, explain why two publications of those answers differ.

---

## 7. What would resolve this

Only DHS can say which publication is authoritative. The questions are narrow and answerable:

| Question | Who answers it |
|---|---|
| Which publication governs where they disagree — the PDF or the Open Data extract? | DHS / DSS |
| Where are the October–December 2023 and January–March 2024 figures in the Open Data file? | DHS / DSS or the Open Data publisher |
| Why does `2024 Qtr 4` report 11,874 applicants when its PDF reports 12,274? | DHS / DSS |
| Can the DHS reports page list the FY26 and later reports, or link to the portal that has them (§4.2)? | DHS / DSS |
| Where are the January–March and April–June 2026 reports posted? | DHS / DSS |
| Will the file be corrected and re-published? | NYC Open Data, per the Open Data Law's data-quality provisions |
| Which borough split is correct for `2023 Qtr 2` and `2023 Qtr 3`, where the City's two publications of the same quarter disagree (§5.3)? | DHS / DSS |
| Does the combined-report comparison in §5 hold against the 2026-09-29 extract cited here, not only the 2026-03-16 snapshot? | **Re-run the comparison — open task** |

**This looks correctable, and naming it is not an accusation.** Nine of the twelve checked rows have no conflicting
figure, and all three mismatches fall in one fiscal year. This project does not know what caused them.

It matters because of which figures are affected. The January–March 2024 report has the **second-largest quarterly
forego count among the quarters checked**. Including it raises the total by 48%, and that total is the one a policy
argument would be likely to cite.

### 7.1 Asking the City to correct it

**Status: sent by email on 2026-12-26. No reply yet.** This section will be updated when the City replies.

The owner sent a request to the NYC Open Data team, addressed to the Department of Homeless Services, which owns the
data. It asks the City to:

1. Say which figures are right for the three quarters in §2, and correct the file with a note or explain the difference.
2. Say whether a blank in a report means zero or missing.
3. Check every field in those rows, including the count of people who had a pet.
4. List the newer reports on the DHS reports page, or link to where they are (§4.2).

The request links to each row and report, so the City can check the same evidence. It does not say what caused the
difference. A reply will be recorded here whichever publication turns out to be right.

---

## 8. Why this finding matters most

Findings 1, 3 and 6 establish that the instrument does not reach HRA DV shelters, that the contract
record has no category for this work, and that the statute contains no field for a refusal. Finding 2
establishes that federal money for exactly this purpose exists and that cities may apply for it.

This finding establishes something narrower and more immediate: **the number the City publishes in
machine-readable quarterly rows is about a third lower than the count of households recorded as choosing to
forego shelter in the City's own PDF reports.**

The other findings ask what the measurement covers. This one shows that, for three quarters, the City's two
publications of that measurement do not agree.

A correction or an explanation from the City could resolve it, and neither would appear to need new legislation.

---

## 9. Sources

**City quarterly reports (PDF)** — Department of Social Services / HRA / DHS, at
`nyc.gov/assets/hra/downloads/pdf/news/`:

- [Combined first report](https://www.nyc.gov/assets/hra/downloads/pdf/news/LL-97-of-2021-Quarterly-Report-on-Pets-Whose-Owners-Enter-Homeless-Shelters.pdf) — 2/1/22–9/30/22, 10/1/22–12/31/22, 1/1/23–3/31/23
- [FY23 Q4](https://www.nyc.gov/assets/hra/downloads/pdf/news/FY23Q4-LL-97-of-2021-Quarterly-Report-on-Pets-Whose-Owners-Enter-Homeless-Shelters.pdf) · [FY24 Q1](https://www.nyc.gov/assets/hra/downloads/pdf/news/FY24Q1-LL-97-of-2021-Quarterly-Report-on-Pets-Whose-Owners-Enter-Homeless-Shelters.pdf) · [FY24 Q2](https://www.nyc.gov/assets/hra/downloads/pdf/news/FY24Q2-LL-97-of-2021-Quarterly-Report-on-Pets-Whose-Owners-Enter-Homeless-Shelters.pdf) · FY24 Q3 · FY24 Q4
- FY25 Q1 · FY25 Q2 · [FY25 Q3](https://www.nyc.gov/assets/hra/downloads/pdf/news/FY25Q3-LL-97-of-2021-Quarterly-Report-on-Pets-Whose-Owners-Enter-Homeless-Shelters.pdf) · [FY25 Q4](https://www.nyc.gov/assets/hra/downloads/pdf/news/FY25Q4-LL-97-of-2021-Quarterly-Report-on-Pets-Whose-Owners-Enter-Homeless-Shelters.pdf)
- [FY26 Q1](https://a860-gpp.nyc.gov/concern/nyc_government_publications/6m311v28x?locale=en), Government Publications Portal, opened by the owner 2026-12-26. Courtesy of the Municipal Library, City of New York
- `FY26Q1` and `FY26Q2` at the same pattern: **HTTP 404** when checked (on or before 2026-09-30; exact date to confirm)

**Machine-readable extract**
- [Local Law 97 of 2021 — Pets in Shelter Report, NYC Open Data `5nux-zfmw`](https://data.cityofnewyork.us/d/5nux-zfmw), retrieved 2026-09-29

**Statute** — NYC Administrative Code § 21-327 (Local Law 97 of 2021)

**Reproduction** — `scripts/reconcile_ll97.py` reads the Open Data extract (download it first; see the
script's USAGE) and the PDF figures transcribed in the script. It re-derives the PDF matching (§2), the
rows with repeated figures (§2.1), the fiscal labels (§6.1) and the reconciled counts for pet households, forego,
would-have-entered and total applicants (§3). It does not include the FY26 Q1 report (§4.3) or compute §5.
`tests/test_reconcile_ll97.py` checks the arithmetic. Counts under 5
are printed as "<5".

**Cross-references**
- `docs/findings/FINDING_06_textual_reading.md` — §4 figures superseded by §3 here
- `docs/findings/STATUTORY_ANOMALIES_LOG.md` — `S04` resolved by §6.2; `S05` addressed by §5.2 (naming question still open)
- The author's private mismatch log (not published) — this finding adds items `M13`–`M18`
