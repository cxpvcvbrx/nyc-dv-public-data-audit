# Case study: measuring security friction on public help resources, without harming anyone

## Problem
People leaving domestic violence often look for help on a shared or monitored device, in a short safe window.
Broken pages, paper-only processes, outdated information, and third-party trackers on help pages all cost time or
expose the visit. No public source was found that measures this friction for New York City's DV resources, and measuring it carelessly
(scanning sites, naming organizations with weaknesses) could itself cause harm.

## Approach
- **Frameworks.** Friction is framed as failures of availability, integrity and confidentiality (the CIA triad)
  and mapped to the six NIST Cybersecurity Framework 2.0 functions. Weaknesses are labeled with CWE, CAPEC and
  OWASP Top 10:2021 identifiers, reconnaissance with MITRE ATT&CK, and privacy threats with LINDDUN risk types,
  each paired with a plain "risk to survivors" statement ([threat model](THREAT_MODEL.md)).
- **Who might misuse the data.** The realistic risk is one person who already knows a survivor and is seeking them, not a bulk attacker, so
  the design targets aggregation and confirmation rather than mass exposure.
- **Passive methods only.** One ordinary page load per site, rate-limited, clearly identified. No scanning,
  probing, logins or form submissions.
- **Evidence standard.** Every figure carries its source in the same sentence; gaps are stated as findings; nothing
  is attributed to intent ([cost of friction](COST_OF_FRICTION.md)).

## What the tooling measures
| Tool | Status | What it records |
|---|---|---|
| `scripts/check_resource_friction.py` | **Built**, tested offline (unit tests and a local test server). One trial run from the cloud build environment was blocked by its network proxy; no real-site results exist. | HTTP status, redirects, HTTPS, load time, size, quick-exit control, safety guidance text, third-party script/frame domains, visible "last updated" date, languages offered (12 tracked) and machine-translation widgets |
| Friction log ([schema](../data_schema/friction_log_schema.md), [guide](FRICTION_LOG_GUIDE.md)) | **Built** (schema and guide). No entries published yet. | Obstacles met while doing the research: type, task blocked, minutes lost, workaround |
| Aggregated summary | **Built**; written only when every category covers at least 5 sites, with small counts hidden, then reviewed by the owner before publishing | Counts and percentages by site category; no URLs or organization names |
| CI guardrails | **Built** (merged) | Checks every pull request for forbidden files, secrets, small counts, address-like text, broken links, Spanish register, and this threat model's two-lens rule |

## Ethical boundaries
- **Responsible disclosure.** Per-site results stay on the owner's computer (`raw/friction/`, never committed).
  Weaknesses at named organizations are never published; serious ones are reported privately.
- **Small numbers stay hidden.** The summary is saved only if every category covers at least 5 sites, and any
  count that would single out 1 to 4 sites (with or without a feature) is hidden.
- **No intent claims.** A missing button is recorded as missing, not explained.
- **No legal advice.**

## Limits, stated plainly
- The checker reads HTML only; trackers added by JavaScript are not seen, so counts are a floor.
- Most outside evidence was read from search summaries because the build environment could not reach the
  sources; those figures are marked and must be verified before citing.
- The friction log records one researcher's experience, not survivors'.
- No real-site results exist yet.

## Skills demonstrated
- **Governance, risk and compliance:** NIST CSF 2.0 and Privacy Framework mapping, a survivor-impact severity
  scale, and a weakness register tied to audit findings.
- **Threat modeling:** adversary profile, ATT&CK/CAPEC/LINDDUN mapping, and two-lens (framework + human impact)
  tables enforced by CI.
- **Privacy engineering:** data minimization, small-cell suppression, allowlist publishing, aggregation-risk design.
- **Python:** a standard-library, rate-limited checker with unit tests and a dry-run mode.
- **Responsible disclosure:** private per-site data, aggregated publishing, no organization named with a weakness.
- **Bilingual communication:** English and neutral Latin American Spanish summaries.

## Resumen en español

Este estudio de caso muestra cómo medir la "fricción" (páginas caídas, información desactualizada, rastreadores
de terceros) en los recursos públicos de ayuda sin causar daño: una sola visita normal por página, sin escaneos,
resultados por sitio guardados solo en la computadora de la autora, y publicación únicamente de conteos agregados
cuando cada grupo tiene al menos 5 sitios. La herramienta está construida y probada sin conexión, pero todavía no se ha usado
con sitios reales.
