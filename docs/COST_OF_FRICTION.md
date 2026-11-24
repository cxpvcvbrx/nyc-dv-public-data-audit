# The cost of friction

**What this document is.** An analysis of how small obstacles on public help and government websites (pages
that do not load, information that exists only on paper, confusing or out-of-date pages) add up to real harm for
people leaving domestic violence (DV), and how this project measures those obstacles without harming anyone.

> **Verification status.** The build environment for this document could not open the primary sources (a network
> proxy blocked them). **Every figure marked † was read from search summaries of the named source and must be
> checked against the source before it is cited elsewhere.** All outside figures in this version carry †. This is
> not legal advice.

Related: [threat model](THREAT_MODEL.md) · [friction log guide](FRICTION_LOG_GUIDE.md) ·
[aggregation risk](AGGREGATION_RISK.md) · [standards and ethics](STANDARDS_AND_ETHICS.md) ·
[claims standard](CLAIMS_STANDARD_and_SECURITY.md) · [case study](CASE_STUDY_SECURITY_FRICTION.md)

---

## 1. In plain words

"Friction" is anything that slows a person down when they are trying to get help: a broken link, a phone number
that is out of date, a form that must be printed and mailed, a page that only works after logging in.

For most people, friction is annoying. For someone leaving an abusive home, it can be dangerous. Leaving often has
to happen in a short, safe window: while the other person is at work, or before they check the phone. Every extra
minute spent looking for the right page uses up part of that window. If the window closes, the next chance may not
come soon.

Delay also spreads. A family that waits longer to leave may move later in the school year, lose more days of work,
or stay longer with a pet or relative who depends on them. That spreading is what this document calls **the
ripple**.

This project cannot count how many people gave up because a website failed them. No public source found records
that. What it can
do is count the obstacles themselves, carefully, and show where the public evidence is strong and where it is
missing.

---

## 2. The ripple, by dimension

Each dimension gives the **mechanism** (how friction does harm), the **best available evidence** (with its source in
the same sentence), and **what is not known**. Evidence tiers follow the
[claims standard](CLAIMS_STANDARD_and_SECURITY.md#a1-four-tiers-and-the-verbs-that-belong-to-each).

### 2.1 Access to help
- **Mechanism (proposed, not measured).** Help-seeking often happens on a monitored or shared device, in a short window. A page that is
  slow, broken, or lacks a quick way to leave raises both the time cost and the risk of being seen.
- **Evidence.** NNEDV's Safety Net project explains that a quick-exit button helps mainly when someone is looking
  over the person's shoulder, and does not stop another person from seeing browsing history or monitoring a device
  remotely† ([techsafety.org](https://www.techsafety.org/exit-from-this-website-quickly)). A 2023 study by Turk
  and Hutchings reports that 404 of 2,045 websites examined across 6 countries had at least one quick-exit
  mechanism, and describes design problems such as cookie banners covering the button†
  (CHI 2023, DOI 10.1145/3544548.3581078).
- **Language and visibility.** A page can be translated on paper and still not reach people: a translation that
  is hard to find, or only a machine-translation button, is friction too. Some communities, for example Arabic- and
  South Asian-language speakers, may rarely see DV outreach aimed at them; no public count of this was found. The
  checker counts which languages help pages offer (§5), which turns that impression into a measurable question. It
  records availability only, and says nothing about why a language is or is not offered.
- **Not known.** How many NYC help-seekers abandon a search because a page failed. No public dataset records this.

### 2.2 Children and school
- **Mechanism (proposed, not measured).** A later or more chaotic move means more missed school and more school changes mid-year.
- **Evidence.** Advocates for Children of New York reports that more than 154,000 NYC students experienced
  homelessness in the 2024–25 school year, about 65,000 of whom spent time in City shelters†
  ([AFC, 2025](https://advocatesforchildren.org/policy-resource/student-homelessness-data-2025/)). The same
  organization reports that 63% of students in shelter were chronically absent in 2024–25, and that one in five
  students in shelter transferred schools at least once that year†
  ([AFC, 2026](https://advocatesforchildren.org/policy-resource/sth-educational-indicators-2025/)). HRA reports
  that its DV shelter system served 6,832 minor children in 2024†
  ([HRA Local Law 83 report, 2024](https://www.nyc.gov/assets/hra/downloads/pdf/local-law-83-dv-exit-report-2024.pdf)).
- **Not known.** School outcomes for children in **HRA DV shelters** specifically. The published figures cover
  "students in shelter" and do not say whether DV shelters are included. That gap is itself a finding. The sources
  do not say why the figure is not reported.

### 2.3 Work and financial autonomy
- **Mechanism (proposed, not measured).** Delay extends exposure to abuse that disrupts work (missed shifts, job loss, controlled
  finances), and each lost job makes independent housing harder to reach.
- **Evidence.** Peterson and colleagues (CDC authors) estimate the lifetime economic cost of intimate partner
  violence at $103,767 per female victim and $23,414 per male victim, about $3.6 trillion across 43 million U.S.
  adults in 2014 dollars, of which $1.3 trillion (37%) is lost productivity†
  ([Am J Prev Med, 2018](https://www.ajpmonline.org/article/S0749-3797(18)31904-4/abstract)). An older CDC report
  estimates nearly 8.0 million days of paid work lost each year, using 1995 data on women only†
  ([CDC, 2003](https://stacks.cdc.gov/view/cdc/6543/cdc_6543_DS1.pdf)).
- **Not known.** A New York City estimate of the economic cost of DV, and a current national count of workdays
  lost. The 2003 figure is dated and should be cited with its year.

### 2.4 Housing and homelessness
- **Mechanism (proposed, not measured).** When DV services are hard to reach, families may enter the general homeless shelter system
  instead, or later.
- **Evidence.** The NYC Comptroller reported in 2019 that DV accounted for 41% of the family population entering
  DHS shelters in Fiscal Year 2018†
  ([Comptroller, "Housing Survivors"](https://comptroller.nyc.gov/reports/housing-survivors/)). The Mayor's
  Management Report indicator for the share of eligible families at PATH intake who entered HRA DV shelters was
  reported as 23% in FY2023 and 14.1% in FY2024†, according to a third-party transcript of a 2024 City Council
  hearing; cite the Mayor's Management Report itself before using this figure.
  HRA reports a DV emergency shelter capacity of 2,290 beds and 628 Tier II units†
  ([HRA Local Law 83 report, 2024](https://www.nyc.gov/assets/hra/downloads/pdf/local-law-83-dv-exit-report-2024.pdf)).
- **Not known.** A current (FY2024 or FY2025) official share of DHS family entries due to DV. The 2019 figure is
  dated. The reasons behind the FY2023–FY2024 change are not stated in the sources found, and this project does
  not guess at them.

### 2.5 Animals
- **Mechanism (proposed, not measured).** Survivors with pets may delay leaving if they cannot find shelter that accepts the animal, or if
  they fear the animal will be harmed. Friction in finding pet-inclusive options lengthens that delay.
- **Evidence.** Faver and Strand report that over a fourth of 41 pet-owning women who had been abused said concern
  for their pets affected their decision to leave or stay†
  ([J Interpers Violence, 2003](https://doi.org/10.1177/0886260503258028)). A 2021 survey by Urban Resource
  Institute and the National Domestic Violence Hotline of nearly 2,500 people who contacted the Hotline reports
  that 50% would not consider shelter without their pet† (a self-selected advocacy survey, not peer-reviewed;
  [PALS report summary](https://urinyc.org/wp-content/uploads/2021/05/PALS-Report-Exec-Summary.pdf)). In this
  repository, [Finding 4](findings/FINDING_04_data_integrity.md) records that the City's own homeless-shelter pet
  data understates households who chose to forgo shelter.
- **Not known.** How many NYC DV survivors delay leaving because of a pet. Local Law 97 of 2021 does not reach HRA
  DV shelters ([Finding 1](findings/FINDING_01_statutory_scope.md)).

### 2.6 Caregiving
- **Mechanism (proposed, not measured).** A survivor may also care for an older parent, an adult with a disability, or another dependent.
  Leaving can disrupt that care, and fear of disrupting it can delay leaving.
- **Evidence.** Qualitative research describes older adults in shelter as part of "a multidirectional web of caring
  relations"† ([PMC11689858](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11689858/)), and describes survivors
  with disabilities at risk of losing care when the abusive person is also the caregiver†
  ([PMC10775642](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10775642/)).
- **Not known.** No figure was found for how many DV survivors are caregivers, or how often care is disrupted when
  they are displaced. **That absence is a finding:** a whole layer of the ripple is unmeasured.

### 2.7 Crime and safety
- **Mechanism (proposed, not measured).** Delay extends exposure to a dangerous household.
- **Evidence (correlation only).** Ascione and colleagues report that 54% of women in DV shelters, compared with 5%
  of a community comparison group, said their partner had harmed their pets†
  ([Violence Against Women, 2007](https://doi.org/10.1177/1077801207299201)). This shows that animal abuse and
  partner abuse **co-occur**. It does not show that one causes the other, and it does not show that friction causes
  violence. This project's own tables of animal-cruelty arrests and 311 reports are counts by area and year; they
  carry no DV flag and cannot link the two.
- **Not known.** Any causal estimate of harm caused by delayed access to help. This document makes no such claim.

### 2.8 Workforce burnout
- **Mechanism (proposed, not measured).** When public systems are hard to use, advocates and caseworkers absorb the friction: repeated
  calls, manual workarounds, re-entering information. Time spent on workarounds is time not spent with survivors.
- **Evidence.** Not researched in this version. No figure is given.
- **Not known.** Measures of advocate time lost to system friction in NYC. The friction log (§5) records the
  author's own time lost, which is one small, honest data point, not a workforce measure.

---

## 3. The security lens

Friction is also a security problem. The same failures that slow a survivor down are failures of **availability**,
**integrity**, or **confidentiality**, the three properties information security protects (the "CIA triad").

| Friction | Security property | Example (no organization named) | NIST CSF 2.0 function |
|---|---|---|---|
| Page does not load, times out, or is "temporarily unavailable" | Availability | A hotline directory page returns an error during a crisis | Protect (PR), Recover (RC) |
| Information exists only as a PDF or on paper | Availability (usability) | A required report is published only as a scanned document | Loose fit: Identify (ID), Govern (GV) |
| Outdated or contradictory information | Integrity | A directory lists a program that has closed; two City files disagree ([Finding 4](findings/FINDING_04_data_integrity.md)) | Identify (ID), Detect (DE) |
| Third-party trackers on a help page | Confidentiality | An analytics script sends page visits to an outside company | Protect (PR), Govern (GV) |
| No quick-exit control or safety guidance | Confidentiality (for the visitor) | A help page gives no advice on browsing history | Protect (PR) |
| Page served without HTTPS | Confidentiality, integrity | Traffic can be read or changed on a shared network | Protect (PR) |
| **Shadow IT**: staff use personal tools because official ones fail | Confidentiality | Case notes kept in a personal app because the official system is slow | Govern (GV), Identify (ID) |
| **Legacy software** past vendor support | Availability, integrity, confidentiality | GAO reports that 7 of the 11 federal legacy systems it reviewed in 2025 were operating with known cybersecurity vulnerabilities† ([GAO-25-107795](https://www.gao.gov/products/gao-25-107795)); the NYC Comptroller reports the City's payroll system dates from 1984† ([Comptroller, 2025](https://comptroller.nyc.gov/reports/neglecting-the-basics-the-critical-need-to-modernize-the-citys-financial-it/)) | Identify (ID), Govern (GV), Respond (RS) |
| **Tech safety**: the help-seeker's own device may be monitored | Confidentiality | NNEDV advises agencies to avoid cookies where possible, limit analytics, and collect the minimum information† ([techsafety.org](https://www.techsafety.org/agency-website-safety-tips)) | Protect (PR), Govern (GV) |

On trackers, The Markup reported in 2022 that the Meta Pixel was present on 33 of the top 100 U.S. hospital
websites† ([The Markup](https://themarkup.org/pixel-hunt/2022/06/16/facebook-is-receiving-sensitive-medical-information-from-hospital-websites)).
No comparable, verified count was found for U.S. DV program websites; this project's checker is designed to produce
an aggregated one.

The CSF 2.0 functions are Govern (GV), Identify (ID), Protect (PR), Detect (DE), Respond (RS) and Recover (RC)
([NIST CSWP 29](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf)). Weakness identifiers (CWE, OWASP) and
the adversary's reconnaissance techniques are mapped in the [threat model](THREAT_MODEL.md), not repeated here.

---

## 4. Method and ethics

**Passive observation only.** The checker loads each public page **once**, as a normal visitor would: one page
load (a GET request) per page, no retries, and at most one request every 2 seconds, including any redirects it
follows (at most 5, each also at least 2 seconds apart), with a User-Agent that names this project. PDFs and other
files are downloaded like a visitor would, but only HTML pages are read for features. It reads the HTML, the HTTP status, redirects, whether HTTPS is used, load time and page size, visible features (a
quick-exit control, safety guidance, a "last updated" date), the languages the page offers (its declared language,
`hreflang` links, and links labeled with a language's own name such as "Español" or "العربية"), whether it uses a
machine-translation widget (counted separately, not as a language offered), and the domains of third-party scripts
and frames named in the HTML. It never runs the page's scripts. A link to a language version shows the page
offers one; it does not show how complete or accurate that version is.

**What is never done.** No port scans, vulnerability scanners, directory or parameter guessing, fuzzing, login
attempts, form submissions, or anything that gets around an access control. Nothing a normal visitor would not do.

**Responsible disclosure.** A weakness at a named organization is never published. Per-site results stay in
`raw/friction/` on the author's computer, which git never commits. Public outputs are **aggregated counts by site
category only** (for example, "7 of 20 pages had no quick-exit control"), and only when every category covers at
least 5 sites. Within a category, a count is also hidden when it, or the number of sites **without** the feature,
is 1 to 4, and in categories with fewer than 10 sites "all" or "none" is hidden too, so that no small group of
organizations can be singled out (rule F in [`SANITIZATION_RULES.md`](SANITIZATION_RULES.md), applied to sites).
A different agency's domain on the same government portal (for example two `ny.gov` agencies) counts as
third-party. If a check suggests a serious problem
at one organization, the author tells that organization privately and does not publish it
([`RESPONSIBLE_DISCLOSURE.md`](RESPONSIBLE_DISCLOSURE.md)). A category name is chosen from a fixed list,
so an organization name cannot enter the public summary through it.

**No claims about intent.** A missing quick-exit button or an outdated page is recorded as what it is. Why it is
missing is not something the data shows, and this project does not guess
([claims standard A.2](CLAIMS_STANDARD_and_SECURITY.md#a2-absence-is-data-it-is-never-evidence-of-concealment)).

**Limitations.**
- The checker reads HTML only. Trackers loaded later by JavaScript, and features drawn by JavaScript, are not
  seen, so counts are a floor.
- Pattern matching for a quick-exit control or safety text can miss unusual wording or catch a false match.
  Results are indicators, not audits.
- One visit is one moment. A page that was down once may be up an hour later.
- Response time depends on the author's own network.
- The friction log is one person's experience. It shows that friction exists and what it costs one researcher; it
  does not estimate what survivors experience.
- Most evidence in §2 is national or from other places; New York City figures are marked where they exist.

---

## 5. How to measure going forward

1. **The friction log.** Record each obstacle by hand as it happens. Schema:
   [`data_schema/friction_log_schema.md`](../data_schema/friction_log_schema.md). Plain-language guide:
   [`FRICTION_LOG_GUIDE.md`](FRICTION_LOG_GUIDE.md). The log stays in `raw/friction/`.
2. **The passive checker.** `scripts/check_resource_friction.py`. Create `raw/friction/targets.csv` with the header
   `url,category` (categories are listed in the schema), then:

   ```
   python scripts/check_resource_friction.py --dry-run    # see what would be checked; no requests
   python scripts/check_resource_friction.py              # check each page once
   ```

   Per-site results go to `raw/friction/results_<date>.csv` (private). A summary goes to
   `processed/public/friction_summary_<date>.csv` only if every category has at least 5 sites. It stays private
   until the author reviews it and names it in `.gitignore`.
3. **Repeat on a schedule** (for example, each quarter) so the counts show change over time.
4. **Language availability.** The summary counts, per site category, how many pages offer each of 12 languages:
   the ten NYC's language-access law (Local Law 30 of 2017) names for City agencies, as the project understands it
   (verify the current list on nyc.gov), plus Yiddish and Hebrew. The same small-count rule applies.
4. **Verify the † figures** in §2 against their sources before citing them elsewhere.

---

## Resumen en español

**Qué es la "fricción".** Es todo lo que retrasa a una persona cuando busca ayuda: un enlace roto, un número de
teléfono desactualizado, un formulario que solo existe en papel o una página que pide iniciar sesión. Para quien
intenta salir de una situación de violencia doméstica, cada minuto cuenta: a menudo solo tiene un momento seguro
para buscar ayuda, y si ese momento pasa, la próxima oportunidad puede tardar en llegar.

**El efecto en cadena.** Un retraso afecta a toda la familia: una mudanza más tarde en el año escolar para niñas y
niños, más días de trabajo perdidos, o más tiempo en el hogar violento junto a una mascota o un familiar que
depende de la persona sobreviviente. Este
documento resume la mejor evidencia pública disponible para cada área e indica con claridad lo que no se sabe. Por
ejemplo, no se encontró ninguna cifra sobre cuántas personas sobrevivientes cuidan a un familiar mayor o con
discapacidad; esa ausencia también es un hallazgo.

**La seguridad.** Las mismas fallas que retrasan a una persona son fallas de disponibilidad, integridad o
confidencialidad. El documento las relaciona con las funciones del Marco de Ciberseguridad (CSF) 2.0 del NIST (Gobernar,
Identificar, Proteger, Detectar, Responder y Recuperar).

**Cómo se mide, con ética.** La herramienta de este proyecto visita cada página pública una sola vez, como lo haría
cualquier persona, y nunca intenta entrar a sistemas ni poner a prueba su seguridad. Los resultados por sitio se quedan en la
computadora de la autora. También cuenta en qué idiomas se ofrece cada página (por ejemplo, árabe, bengalí o
chino), sin contar los botones de traducción automática como un idioma ofrecido. Solo se publican conteos por tipo
de sitio, y solo cuando cada grupo tiene al menos 5
sitios. Nunca se publica el nombre de una organización con una debilidad. Las cifras marcadas con † deben
verificarse en su fuente antes de citarse. Esto no es asesoría legal.
