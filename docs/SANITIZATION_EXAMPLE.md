# A worked example: one record, every rule

**Purpose.** This document shows exactly what the sanitizer does, field by field, so a reader can
judge the privacy design without reading the code — and so a reviewer can tell whether the rules are
actually sufficient.

> ## Every record on this page is invented.
>
> **No row below came from any real dataset.** The values were written by hand to exercise every
> rule at once. A real record is never reproduced in this repository, in this document, or anywhere
> else in version control — that is the point of the pipeline, and it would be incoherent to break it
> in the document explaining it.
>
> The **column names** are real: they are the shapes of fields that appear across the NYC Open Data
> sources this project consumes. The **values** are synthetic.

---

## 1. The input

A single synthetic intake-style record, as it might arrive in `raw/` — the layer that never leaves
the local machine and is excluded from version control.

```
record_id                 : 4417-B-2024-00831
client_name               : [REDACTED IN THIS EXAMPLE — a real raw record would carry a name here]
contact_phone             : 555-0147
contact_email             : [REDACTED IN THIS EXAMPLE]
incident_address          : [house number] [street name], Apt [unit]
latitude                  : 40.xxxxx
longitude                 : -73.xxxxx
bbl                       : [10-digit borough-block-lot number]
zip_code                  : [ZIP]
community_district        : [district]
police_precinct           : [precinct]
borough                   : Brooklyn
intake_datetime           : [exact date and time], 2024
referral_datetime         : [exact date and time], 2024
client_age                : [age]
client_sex                : [sex]
client_race               : [race]
household_children        : [number]
has_pet                   : Y
pet_type                  : dog
referred_facility_name    : [a named DV shelter site]
referred_facility_address : [street address of that site]
service_outcome           : declined — pet not accommodated
vendor_name               : [VENDOR NAME], [HOUSE NUMBER] [STREET NAME]
contract_amount           : 2410000
award_date                : 2024-02-08
agency                    : DSS/HRA
```

Nothing in that record is unusual. Most of it is the kind of field that appears in ordinary
administrative data. **That is exactly the problem** — see §4.

---

## 2. What each rule does to it

| Rule | Field | Action | Why |
|---|---|---|---|
| **A** Direct identifiers | `record_id` | **dropped** | A record key lets someone request or match the original record. |
| **A** | `client_name` | **dropped** | — |
| **A** | `contact_phone`, `contact_email` | **dropped** | Contact fields are a direct route to a person. |
| **B** Location | `incident_address` | **dropped** | Street address. Never published at any aggregation level. |
| **B** | `latitude`, `longitude` | **dropped** | Coordinates are an address in another notation. |
| **B** | `bbl` | **dropped** | A borough-block-lot number resolves to one building. |
| **B** | `zip_code`, `community_district`, `police_precinct` | **kept** *(this dataset: generalized to `borough`)* | Permitted in general, but see rule G and §3. |
| **C** Time | `intake_datetime` | **→ `2024`** | Reduced to year. A timestamp plus a small geography is close to unique. |
| **C** | `referral_datetime` | **→ `2024`** | Two timestamps hours apart also describe a *sequence*, which narrows further. |
| **D** Funding | `contract_amount`, `award_date`, `agency` | **kept, unchanged** | Public accountability data. The exception to rule C, stated as an exception. |
| **D** | `vendor_name` | **→ `[VENDOR NAME]`** | Kept, but the embedded street address is stripped. See §3.1. |
| **E** Shelter protection | `referred_facility_name` | **dropped** | Naming a site, plus anything else, helps locate a confidential shelter. |
| **E** | `referred_facility_address` | **dropped** | — |
| **F** Small counts | any output cell < 5 | **suppressed** | Cell blanked, `suppressed = True`. |
| **G** Demographics | `client_age` | **→ age band, borough only** | — |
| **G** | `client_sex`, `client_race` | **kept at borough level only** | Published below borough, demographics re-identify quickly. |
| — | `household_children` | **→ aggregated** | Household composition is a strong quasi-identifier. |
| — | `has_pet`, `pet_type`, `service_outcome` | **kept, aggregated** | The analytic payload. Carries no identifier once A–G have run. |

---

## 3. The output

The same record, after the sanitizer — now one contribution to an aggregate row, not a record:

```
year                  : 2024
borough               : Brooklyn
has_pet               : Y
pet_type              : dog
service_outcome       : declined — pet not accommodated
households            : (suppressed — true value between 1 and 4)
suppressed            : True
```

And on the funding side, published in full under rule D:

```
year                  : 2024
agency                : DSS/HRA
vendor_name           : [VENDOR NAME]
contract_amount       : 2410000
award_date            : 2024-02-08
```

Every identifier, every coordinate, every timestamp, and every facility name is gone. The
accountability data is untouched. **The analytic question — did a household decline shelter because
of a pet — survives the process.** That is the design target: minimize to the point where the
question still answers, and no further.

### 3.1 The vendor-name case, which is not hypothetical

A vendor name of the form `[VENDOR NAME], [HOUSE NUMBER] [STREET NAME]` **can occur in public contract data**,
so the sanitizer checks for it. The
example demonstrates something the rule design had to
account for:

**Location data does not stay in location fields.** A vendor-name column is not where anyone expects
to find a street address, and a sanitizer that only checks fields named like addresses would pass it
straight through. This is why `verify_allowlisted.py` applies **value-level** pattern checks in
addition to the forbidden-column check — it looks at what is *in* the cells, not only at what the
column is called.

---

## 4. What this example is really showing

Read the input record again. Nearly every field is individually innocuous, and several are published
routinely by agencies across the country.

Someone who already knows a person may need only one more clue. That is why small counts are hidden and
places are kept broad. The types of risk are described in [`AGGREGATION_RISK.md`](AGGREGATION_RISK.md).

**This is why the rules are not a checklist of scary-looking fields.** Rule F exists because a count
of 1 in a small geography is a person. Rule G exists because age-sex-race plus a precinct is close to
unique. Rule E exists because a facility name plus a date is a location. The rules are written
against the *combination*, which is the only thing that actually poses the risk.

### 4.1 The cost, stated plainly

Rule F lowers the risk to that person. It also hides much of this dataset. Several quarters of the Local
Law 97 series report fewer than 5 households with a pet.

**The same method that makes publication safer makes this population statistically invisible.** This
project does not resolve that tension, because it does not think it can be resolved at this sample
size. It states it, prominently, everywhere the suppressed data appears, and treats the invisibility
itself as one of the findings rather than as a footnote. See
[`docs/DATA_ARCHITECTURE.md`](DATA_ARCHITECTURE.md) §2.1.

---

## 5. How to verify this yourself

```bash
python scripts/process_data.py          # rebuild every published table from raw/
python scripts/checks/run_all.py        # re-check the published files
```

`process_data.py` **raises and writes nothing** if it finds a forbidden column, a datetime carrying a
time of day, demographics below borough level, or a visible count under 5. `run_all.py`
checks the published files again, and the same checks run on every pull request. Some of them import their rules from
`process_data.py`, so they are a second look, not a fully independent one. Each run writes `SANITIZATION_LOG.md` with rows in, rows out, and
cells suppressed.

These checks catch rule violations. They cannot prove how a file was made, and they do not replace a person's review.

---

## Ejemplo en español

Este documento muestra, campo por campo, qué hace el proceso de saneamiento con un registro.

> **Todos los registros de esta página son inventados.** Ninguna fila proviene de datos reales. Los
> **nombres de las columnas** sí son reales — corresponden a campos que aparecen en las fuentes de
> datos abiertos de la Ciudad de Nueva York — pero los **valores** son sintéticos. Este repositorio
> nunca reproduce un registro real.

**Lo que se elimina:** identificadores directos (nombre, teléfono, correo electrónico, número de
expediente), direcciones, coordenadas, números de edificio, la hora exacta, y cualquier dato que
permita ubicar un albergue confidencial.

**Lo que se conserva:** el año, el condado (*borough*), y los datos de financiamiento público —
montos de contratos, dependencias, proveedores y fechas de adjudicación — porque son información de
rendición de cuentas.

**Lo que se oculta:** cualquier cifra menor de 5. La celda queda en blanco y se marca
`suppressed = True`. Esto significa que el valor real está entre 1 y 4.

**Por qué las reglas se escriben contra la *combinación* de datos:** casi todos los campos del
registro de entrada parecen inofensivos por separado. El riesgo aparece al unirlos. A quien ya
conoce a una persona puede bastarle una sola pista más. Por eso las reglas no son una lista de campos
peligrosos, sino una defensa contra la agregación.

**El costo, dicho con claridad:** ocultar las cifras menores de 5 reduce el riesgo para esa persona y, en un
conjunto de datos tan pequeño, también oculta buena parte de él. El mismo método que hace más segura la
publicación es el que vuelve estadísticamente invisible a esta población. Este proyecto no resuelve
esa tensión; la documenta y la trata como uno de sus hallazgos.
