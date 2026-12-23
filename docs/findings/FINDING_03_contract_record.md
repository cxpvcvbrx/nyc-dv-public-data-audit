# Finding 3 — Some City contract titles name animal work. We found none in social services award titles.

> **Count under review.** The published count is 81 awards; the best re-check gives 83 (see §5). The re-check has not
> yet confirmed which agencies hold the two extra awards. Please say "about 80" until it does.

> This work is offered in memory and in respect of people harmed by domestic violence. See the [acknowledgment and disclaimer](../../README.md).

**Evidence tier:** Record (City Record award notices as published on NYC Open Data; completeness not independently verified)
**Source:** City Record contract award notices, NYC Open Data "Recent Contract Awards" (`qyyg-4tf5`), 53,447 award rows (local copy, not published)
**Date:** 2026-09-29

---

## 1. The finding

> Across **315 city contract awards** to Urban Resource Institute, vendors named Volunteers of America
> (120 of 146 explicitly the Greater New York affiliate, §6.1) and Safe Horizon — **$4,598,661,694** in combined award value — **no title mentions a pet or
> an animal.**
>
> This is not because the City avoids the subject. Citywide, **81 awards across 10 agencies**
> carry a pet or animal term in the title, totalling **$1,834,655,364**. The Department of Citywide
> Administrative Services does it 33 times. Parks does it 15 times. Health and Mental Hygiene does
> it 10 times, for $1.58 billion.
>
> **The Department of Social Services / Human Resources Administration — the agency that runs New
> York City's domestic violence shelter system — does it zero times.**

The City knows how to write "animal" into a contract title. It has done so about 80 times. No award title
in this dataset (2003–2026) does so in a social services contract, or in an award to any of these three
domestic violence providers.

---

## 2. The evidence

### 2.1 The three providers

| Vendor | Awards | Award value | Distinct spellings | Pet/animal titles |
|---|---|---|---|---|
| Urban Resource Institute | 66 | $2,984,123,178 | 1 | **0** |
| Volunteers of America (all variants) | 146 | $1,249,162,811 | 26 | **0** |
| Safe Horizon | 103 | $365,375,705 | 7 | **0** |
| **Combined** | **315** | **$4,598,661,694** | — | **0** |

> **Correction, 2026-10-15 (audit defect D1).** The Volunteers of America row earlier read
> $1,249,163,321, which was $510 too high: with it, the three rows summed to $4,598,662,204, not the
> combined total. The row now reads $1,249,162,811 and the three rows add to the combined total
> above, which is unchanged. The error is recorded rather than silently fixed, per the claims standard.

### 2.2 Where the City does itemize animals

| Agency | Awards | Award value |
|---|---|---|
| Citywide Administrative Services | 33 | $80,590,645 |
| Parks and Recreation | 15 | $17,094,393 |
| Health and Mental Hygiene | 10 | $1,575,433,647 |
| Design and Construction | 9 | $127,010,560 |
| Sanitation | 4 | $6,008,600 |
| Correction | 3 | $316,500 |
| Police Department | 3 | $1,938,400 |
| Emergency Management | 2 | $96,173 |
| Housing Preservation and Development | 1 | $381,572 |
| Transportation | 1 | $25,784,874 |
| **Social Services / HRA** | **0** | **$0** |

Representative titles: *ANIMAL CARE SERVICES*, *ADULT PET FOOD*, *Bronx Animal Care Center &
Veterinary Clinic*, *Brooklyn Animal Care Center Rebid*, *ANIMAL CONTROL SERVICES*,
*Washington Park Dog Run Reconstruction*, *Bed Bug Detection Dogs — Provision, Training, Kenneling,
daily care, medical services and retirement*.

The City writes contracts for bed-bug detection dogs, dog run reconstruction, and adult pet food.
Ten agencies itemize animal work. No DSS/HRA award title in the published count does.

---

## 3. What this establishes

**The contract record cannot show whether public money reaches pet accommodation in DV shelter,
because no award title in this dataset uses such a category in social services contracting.** Two of these three providers
demonstrably operate pet-inclusive DV shelter programs. Neither program appears anywhere in $4.6
billion of their award titles.

This is a statement about **record structure**, and it is supported by the contrast: in this dataset the
absence is not a property of City contracting generally. It appears in this agency's awards and these
providers' awards.

---

## 4. What this does **not** establish

- **Not that no money reaches pet programs.** Pet services may be funded inside broader service
  contracts. The record cannot show it either way — which is the finding.
- **Not that anyone concealed anything.** Contract titles are summaries. Nothing requires them to
  enumerate program components, and most don't.
- **Not that HRA should itemize.** Whether this level of granularity is appropriate in social
  services contracting is a policy question this finding does not answer.
- **Not annual spending.** These are **award values**, frequently multi-year. $4.6B is committed
  value across awards spanning 2003–2026, not a yearly figure. Any use of this number without that
  qualifier misrepresents it.

---

## 5. Method, including an error found and corrected

Case-insensitive vendor-name matching on `URBAN RESOURCE INST`, `VOLUNTEERS OF AMERICA` and
`SAFE HORIZ`, against all 53,447 award rows. Amounts summed from `contractamount`. Title matching on
`pet(s)`, `animal(s)`, `dog(s)`, `kennel`, `veterinar`, `companion animal`, `puppy`, `feline`,
`canine`.

**Error found in the first pass, recorded per the claims standard.** The initial pattern included
`\bcats?\b`, which matched **`CAT-212E`, `CAT-337`, `CAT 533`** and similar — Catskill watershed and
contract-category codes, not animals. This produced a false count of **94** awards and falsely
attributed 30 animal contracts worth $275M to Environmental Protection, which turned out to be dam
and reservoir engineering. It also produced four phantom DSS/HRA "animal" contracts.

Corrected count: **81**. The bare token `cat` is unusable in this corpus and should be excluded from
any future pattern.

> **Correction, 2026-10-20 (audit defect D2).** The figures in this section do not reconcile. Going from
> 94 to 81 removes 13 awards, yet the paragraph above itemizes 34 false positives (30 Environmental
> Protection and 4 DSS/HRA), already more than 13. Recomputed from the full 53,447-row extract (the
> owner's resolution note of 2026-10-09), removing the bare token `cat` takes out **39** awards, and the
> best reconstruction of the corrected count is **83** awards worth $1,834,712,484.48. **The count of 81,
> which is this finding's title figure and the sum of the §2.2 table, could not be independently
> reproduced.** It stays as published, marked here, until a committed script re-derives both 94 and 81.
> Until then this figure carries an open defect and should not be cited.

This is logged rather than quietly fixed because it is the exact failure mode — a plausible number
produced by a careless regex — that the documentation standard exists to catch.

---

## 6. Corrections to `CL_RAW_W23`

| W23 stated | Verified | Note |
|---|---|---|
| 313 awards | **315** | W23's `SAFE HORIZON` pattern missed the misspelling **`SAFE HORIZION INC.`** (2 awards, $11,617,500) |
| Safe Horizon: 101 awards | **103** | Same cause |
| $4.58B | **$4,598,661,694** | State precisely |
| VOA: 146 awards | 146 ✓ | Confirmed — but see below |

### 6.1 A caveat W23 anticipated and this confirms

`M09` flagged vendor-name inconsistency. It is worse than a tidiness problem.

**26 of the 146 "Volunteers of America" awards — $143,716,014 — carry a vendor name with no chapter
specified:** `VOLUNTEERS OF AMERICA` (23 awards), `VOLUNTEERS OF AMERICA, INC.` (2),
`VOLUNTEERS OF AMERICA, INC` (1). These cannot be confirmed as Greater New York from the record
alone. They may be the GNY affiliate, another chapter, or the national organization.

**Recommended published phrasing:** *"146 awards to vendors named Volunteers of America, of which
120 explicitly identify the Greater New York affiliate."* Do not assert all 146 are VOA-GNY.

Safe Horizon appears under **7 spellings**, including two distinct typos — `SAFE HORIZION` and
`SAFE HORIZONE`. URI appears under exactly one, cleanly.

### 6.2 An observation for the rule E review

One vendor name contains a street address (the value is not reproduced here, because an address attached to a DV
provider's name could be a program site).

Location data in this dataset is not confined to contract titles. It appears in the vendor-name
field. The audit branch's sweep of vendor names that identify a site was correct, and this is a
concrete instance of why.

---

## 7. Sources

- **Primary:** City Record contract award notices, 53,447 rows, retrieved 2026-08-23.
  NYC Open Data — [Recent Contract Awards `qyyg-4tf5`](https://data.cityofnewyork.us/City-Government/Recent-Contract-Awards/qyyg-4tf5)
- The author's private working note on these three vendors (not published) — corrected here
- The author's private mismatch log (not published) — items `M09`, `M10`, `M11`
- Pet-inclusive program operation by URI (PALS) and VOA-GNY (SPOT) — `CL_RAW_W20`, Safe Havens for
  Pets directory (Animal Welfare Institute)
