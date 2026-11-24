# Responsible disclosure

> This is not legal advice. The author is not a lawyer. Standards and laws are cited so readers can check them.

## In plain words

Public records sometimes show things they should not, such as the location of a confidential domestic violence
(DV) shelter hidden inside a contract record or a data file. When this project finds something like that, it
**tells the right people privately** and **never publishes it**, not in this repository and not anywhere else.

Here is the whole policy in short:

1. **If it could point to a survivor or a confidential shelter, it is never made public, ever.** Not after it is
   fixed, and not after any waiting period.
2. **Tell the publisher first**: the agency that posted the record. Then, privately, the organization it affects.
3. **Share as little as possible.** Say where the record is, never what it says. No addresses in messages, no
   screenshots.
4. **Follow up** after 14 days, **escalate** after 30 days, and keep following up until it is fixed.
5. **Keep records only on the owner's computer**, in `raw/disclosures/`, which is never committed.
6. **Never go looking.** No visiting places, no searching maps to "check" an address, no probing websites.

Why "never public"? In security research, a problem is often published after a set waiting period (45 days is a
common default) so that people can protect themselves and companies have a reason to fix things. That logic does not work here. A shelter's
location cannot be patched like software: once it is out, it stays out, and the person most likely to use it is an
abuser looking for one survivor. Publishing would help that person more than anyone else. So this project gives up
the usual publication deadline for anything that could reveal a location.

---

## 1. Why this exists

Harmless public records can become dangerous when combined ([`AGGREGATION_RISK.md`](AGGREGATION_RISK.md)), and a
public record can also contain a detail it should not. New York law treats the street address of a DV residential
program as confidential ([NY Social Services Law § 459-h](https://www.nysenate.gov/legislation/laws/SOS/459-H)), and federal law requires FVPSA-funded programs not to
make a confidential shelter's location public without written authorization ([42 U.S.C. § 10406(c)(5)](https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title42-section10406&num=0&edition=prelim)); see [`STANDARDS_AND_ETHICS.md`](STANDARDS_AND_ETHICS.md). This policy says what the
project does when it meets such a record.

## 2. Scope

| Kind of finding | Examples (types only) | Handling |
|---|---|---|
| **Severe or High** (see §3) | A possible confidential residential or shelter location; information that could identify a survivor; site-specific capacity or services tied to a location; details that narrow the search for a person or site | Private report; **never published** |
| **Moderate or Low** (see §3) | Broken links, outdated information, missing HTTPS, third-party trackers on help pages | Private report for Moderate, optional for Low; may appear **only as aggregated counts** (for example "7 of 20 pages"), never with an organization's name |

A **public administrative office** (an agency's headquarters, a publicly listed walk-in center) is not
confidential. The policy is for locations that are, or might be, confidential.

## 3. Severity (survivor-impact lens)

The same scale as [`THREAT_MODEL.md`](THREAT_MODEL.md) §4.

| Level | Meaning | Disclosure |
|---|---|---|
| **Severe** | Could reveal a survivor's identity or a confidential shelter or program location | Private only. Never published. |
| **High** | Could narrow the search for a person or site when combined with other public facts | Private only. Never published. |
| **Moderate** | Weakens a protection or misstates facts in a way that could mislead decisions about survivors | Private report; aggregated counts only |
| **Low** | Friction or quality problem with no plausible path to a person or site | Aggregated counts only; a private note if helpful |

## 4. Decision tree

```
Found a problem in someone else's public record or website
│
├─ Could it show a location, identify someone, or narrow the search for a person or site?
│     No  ──► Moderate or Low (§3): count it in the aggregated summary; a private note to the
│             publisher is optional (recommended for Moderate). Stop here.
│     Yes ──► continue below.
│
├─ Look once, briefly. Only two questions:
│    - Where is it published?
│    - Does it look like a residence or shelter, or a public office?
│   (No map searches. No digging further.)
│
├─ Clearly a public office?  ──► No disclosure needed. Stop.
│
└─ Looks residential, or unsure?  ──► Treat it as CONFIDENTIAL, and write "unsure" in the tracker.
     │
     1. Open a case:  python scripts/new_disclosure_case.py
     2. Contact the PUBLISHER first (the agency that posted it), privately, with the template.
     3. Contact the AFFECTED ORGANIZATION privately: phone its main office first and ask for
        whoever handles safety or confidentiality, then send the template if they ask for it in writing.
     4. Day 14: follow up.   Day 30: escalate.   Keep following up until resolved.
     5. Log every step in the private tracker.
```

### Who to contact

Every route below comes from an official page title or summary, but **none could be opened from the environment
where this policy was written**. Check each page yourself before using it, and use only the contact method the page
itself shows. No email addresses or phone numbers are listed here because none could be verified.

| Order | Who | Official route (verify before use) | Status |
|---|---|---|---|
| First | **Publisher of an NYC Open Data dataset** | "Contact dataset owner" on the dataset page (Actions menu), per the platform's help: [support.socrata.com](https://support.socrata.com/hc/en-us/articles/360000046448-Contact-Dataset-Owner-How-does-it-work). The platform says your email is shared with the owner, and the button may be missing on some datasets. NYC Open Data also has a contact page: [opendata.cityofnewyork.us/engage](https://opendata.cityofnewyork.us/engage/) | Needs owner: confirm the button appears on the datasets used |
| First | **Publisher of Checkbook NYC data** (NYC Comptroller) | [Contact the Comptroller's office](https://comptroller.nyc.gov/about/contact-our-office/) | Needs owner: no Checkbook-specific route found |
| First | **Publisher of City Record notices** (DCAS) | [The City Record page on nyc.gov](https://www.nyc.gov/site/dcas/about/city-record.page) | Needs owner: contact details not verified |
| Second | **Affected organization** (for example the DV provider named as vendor) | Its own main office, asking for whoever handles safety or confidentiality | Owner finds the main office contact on the organization's official site |
| Escalation | **Mayor's Office to End Domestic and Gender-Based Violence (ENDGBV)** | [Contact ENDGBV](https://www.nyc.gov/site/ocdv/about/contact-endgbv.page) (an email form; not the hotline) | Needs owner: verify |
| Escalation | **NYC Office of Information Privacy** (now part of the Office of Technology and Innovation) | [Contact the Office of Information Privacy](https://www.nyc.gov/content/oti/pages/contact-the-office-of-information-privacy) | Needs owner: contact method not seen |
| Fallback | **NYC 311** | "City Agency or Worker Feedback" form on the 311 portal (search the portal for it); use the method the portal shows | Needs owner: verify. Keep the message to "a privacy problem in a published record; please route to the publishing agency's privacy officer", with no details |

## 5. Minimum-necessary rule

- Share **only what the recipient needs to find the record**: the dataset or notice name, and a link or record ID
  sent privately.
- **Never paste the address** or the sensitive text into any message. Say "a field in this record contains
  location detail", not the detail.
- Use a dedicated project email address or alias, not a personal one. Some channels share your email with the
  recipient (the Open Data form does), and phone calls log your number.
- **Never attach screenshots** showing the sensitive detail.
- Use private channels only: a form, an email, or a phone call. Never a public comment, issue, or social media post.
- Don't give your personal contact details beyond what the channel requires.

## 6. Timelines

| When | What |
|---|---|
| First contact | Ask the recipient to confirm they received the message |
| Day 14 | Follow up ([template](disclosure_templates/follow_up_14_days.md)) |
| Day 30 | Escalate ([template](disclosure_templates/escalation_30_days.md)) to ENDGBV or the Office of Information Privacy, still privately |
| After that | Keep following up at a steady pace until the record is corrected, removed or restricted |
| Publication | **Never**, for Severe and High findings. Moderate and Low findings may be counted in an aggregated summary, with no organization named |

## 7. What this project never does

- Visit, photograph or "verify" any location.
- Search maps or listing sites for an address.
- Probe, scan or test any system (see [`COST_OF_FRICTION.md`](COST_OF_FRICTION.md) §4 for the only website checks
  allowed: one ordinary page load per page).
- Post about a finding publicly, including in GitHub issues.
- Name an organization next to a weakness.
- Put disclosure details in this repository: no organization tied to a finding, addresses, record IDs, record
  links, screenshots, message text, or contact dates.

## 8. How this policy lines up with the standards

The standards below were checked only through search-result titles and summaries from their official domains; their
full texts were not reviewed when this was written, so each summary should be confirmed against the source. Where a standard sets a publication deadline, this policy **deliberately differs** for location
risks.

| Standard | What it says (as summarized on the official site) | This policy |
|---|---|---|
| **ISO/IEC 29147:2018**, vulnerability disclosure ([iso.org](https://www.iso.org/standard/72311.html)) | Organizations publish a contact route; reporters use it; the organization acknowledges receipt (the exact time frame was not verified against the full text). | Follows: publisher's own channel first; asks for acknowledgement. |
| **ISO/IEC 30111:2019**, vulnerability handling ([iso.org](https://www.iso.org/standard/69725.html)) | The receiving organization's process for triage and fixing. | Applies to the publisher, not to this project; the templates ask the publisher to review and correct or restrict. |
| **NIST SP 800-216** (2023), federal vulnerability disclosure ([csrc.nist.gov](https://csrc.nist.gov/pubs/sp/800/216/final)) | Agency disclosure offices handle reports, with a federal coordination body for oversight. | Follows the idea of a coordinator: escalation goes to ENDGBV or the city privacy office. |
| **CISA coordinated vulnerability disclosure** ([cisa.gov](https://www.cisa.gov/resources-tools/programs/coordinated-vulnerability-disclosure-cvd-program)) | Contact the vendor first; CISA may publish as early as 45 days after first contact if the vendor does not respond. | Follows first contact; **differs**: no publication for location risks, ever. |
| **CERT/CC disclosure policy** ([certcc.github.io](https://certcc.github.io/certcc_disclosure_policy/)) | Default: public disclosure 45 days after the first report, whether or not a fix exists. | **Differs**: no publication deadline for location risks. |
| **disclose.io** ([disclose.io](https://disclose.io/)) | Report through official channels; collect only the data needed; publication models include coordinated, discretionary, and non-disclosure. | Follows minimum data. Uses non-disclosure for location risks, a model that disclose.io's terms (as summarized) treat as generally unsuitable for software vulnerability programs; here the "vulnerability" is a person's safety, not software. |

## 9. Record-keeping

- Cases live **only** in `raw/disclosures/tracker.csv` on the owner's computer. `raw/` and `raw/disclosures/` are
  in `.gitignore`, and CI fails if anything from there is committed.
- Start a case with `python scripts/new_disclosure_case.py`. It refuses to run in a folder git would track or in a
  cloud-synced folder (OneDrive and similar).
- Column meanings: [`disclosure_templates/TRACKER_TEMPLATE.csv`](disclosure_templates/TRACKER_TEMPLATE.csv)
  (headers only). The tracker records **where** a record is (dataset and record ID), never what it says: no
  addresses or sensitive text, even in `notes_private`.
- Keep the laptop's disk encrypted. The script's cloud-folder check catches common folder names (OneDrive, Dropbox,
  iCloud Drive, Google Drive, Box) but not every sync or backup setup (for example macOS "Desktop & Documents" sync),
  so also check your sync settings.
- The repository may show **aggregate counts only** (for example "3 cases opened, 2 resolved"), and only for Moderate
  and Low findings.

## 10. Templates

Blank, fill-in-the-blank messages: [`disclosure_templates/`](disclosure_templates/README.md). Each starts with a
short checklist. Filled-in copies stay on the owner's computer.

---

## Resumen en español

Los registros públicos a veces muestran algo que no deberían, como la ubicación de un albergue confidencial para
personas sobrevivientes de violencia doméstica. Cuando este proyecto encuentra algo así, **avisa en privado** a
quien corresponde y **nunca lo publica**.

- Si puede revelar a una persona sobreviviente o un albergue confidencial, **no se publica nunca**, ni siquiera
  después de corregirse. En la investigación de seguridad se suele publicar el problema después de un plazo fijo (45 días es un plazo común), pero una
  ubicación no se puede "reparar": una vez que se conoce, sigue expuesta.
- Primero se avisa a la dependencia que publicó el registro; después, en privado, a la organización afectada,
  pidiendo hablar con quien se encarga de la seguridad o la confidencialidad.
- Se comparte lo mínimo: dónde está el registro, nunca lo que dice. Ni direcciones en los mensajes ni capturas de
  pantalla.
- Se hace seguimiento a los 14 días, se escala a los 30 días y se sigue insistiendo hasta que se resuelva.
- Los registros de cada caso se guardan solo en la computadora de la autora, en `raw/disclosures/`.
- Nunca se visitan lugares, no se buscan direcciones en mapas y no se hacen pruebas en sitios web.

Esto no es asesoría legal.
