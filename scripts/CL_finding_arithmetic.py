"""
CL_finding_arithmetic.py
Every derived number used in the queued findings.
Inputs are quoted figures from published sources; this file is the only
place a derived number is produced. Run: python3 scripts/CL_finding_arithmetic.py
Project rule: numbers come from Python, never from a model.

Destination: scripts/CL_finding_arithmetic.py
"""

def pct(n, d):
    return round(100.0 * n / d, 1)

print("=== A. The prevalence statistic ===")
known_programs = 250              # URI/NDVH press release 2021-05-26; 2023 Purple Leash release
nnedv_programs = 2002             # NNEDV 20th Annual DV Counts, identified US DV programs, 2025-09-10
fritz_frame    = 1740             # Fritz et al. 2025, shelters contacted
print("250 / 2,002 NNEDV-identified programs =", pct(known_programs, nnedv_programs), "%")
print("250 / 1,740 Fritz et al. contact frame =", pct(known_programs, fritz_frame), "%")

# Denominators implied by the published percentages, holding the count at 250.
# NOTE (defect D16): both published figures are INEQUALITIES, so these are BOUNDS, not points.
# "250 is less than 10% of d" gives d > 2,500. "250 is fewer than 20% of d" gives d > 1,250,
# which any d > 2,500 already satisfies. A single unchanged denominator satisfies both releases.
# Do NOT present the gap between them as a contradiction.
for label, share in [("'less than 10%' (2021)", 0.10), ("'fewer than 20%' (2023)", 0.20)]:
    print(f"implied denominator at {label}: d > {round(known_programs/share):,}")
print("note: these are lower bounds, not point estimates (D16)")

# Fritz et al. response/sample arithmetic
fritz_resp = 702
# NOTE (audit 2026-10-20): 405 is the ANALYTIC SAMPLE — shelters without an on-site programme
# THAT ALSO IDENTIFIED BARRIERS. It is an intersection of two conditions, NOT "respondents with
# no programme". The residual 297 therefore mixes shelters that have a programme with shelters
# that have none but named no barrier. Neither share is a prevalence rate.
fritz_no_program_and_named_barrier = 405
print("Fritz response rate:", pct(fritz_resp, fritz_frame), "%")
print("Fritz analytic sample (no programme AND named a barrier):",
      pct(fritz_no_program_and_named_barrier, fritz_resp), "% of respondents")
print("residual:", fritz_resp - fritz_no_program_and_named_barrier,
      "=", pct(fritz_resp - fritz_no_program_and_named_barrier, fritz_resp),
      "% — mixed category, NOT a prevalence rate")

print()
print("=== B. The funding layers ===")
uri_gov, uri_total = 73_500_000, 74_800_000    # URI audited financials FYE 6/30/2021
print("URI government support share FYE 6/30/2021:", pct(uri_gov, uri_total), "%")
print("  inputs are rounded to $0.1M, so the first decimal is undetermined; report 'about 98%'")
print("  non-government remainder: $", format(uri_total - uri_gov, ","), sep="")

nyc_private_grants = {
    "ASPCA 2014-02-27":            75_000,
    "ASPCA 2015-06-10":            75_000,
    "ASPCA 2016-08-03":            50_000,
    "PetSmart Charities 2021-06-14":260_000,
    "A Kinder World 2021-10-08":    50_000,
    "Banfield Foundation 2022-03-28":65_000,
}
disclosed = sum(nyc_private_grants.values())
print("disclosed NYC private grants to URI: $", format(disclosed, ","),
      f" across {len(nyc_private_grants)} grants", sep="")
print("  this is a FLOOR: three further NYC grants have no published amount (D16)")
pals_bucket = 3_700_000                         # Form 990 "Justice Initiatives" bucket holding PALS
print("disclosed private grants as share of the PALS program bucket ($3.7M):",
      pct(disclosed, pals_bucket), "%")
print("disclosed private grants as share of URI FY21 revenue:",
      round(100.0*disclosed/uri_total, 2), "%")

paws = {"FY2020": 2_000_000, "FY2021": 2_420_000, "FY2022": 3_000_000, "FY2023": 3_300_000}
print("PAWS Act (34 USC 20127) FY2020-FY2023 published total: $",
      format(sum(paws.values()), ","), sep="")
print("  two of four inputs are published to one significant figure; report as 'roughly $10.7M'")
print("  NOTE: the $10.7M numerator is itself approximate — two of its four inputs are")
print("  published to one significant figure ($2M, $3M). The ratios below are")
print("  order-of-magnitude statements, not precise bounds.")
print("  vs Purple Leash cumulative ('more than $1.2M', Oct 2023): roughly <=",
      round(sum(paws.values())/1_200_000, 1), "x")
print("  vs RedRover Safe Housing cumulative ('more than $2.6M', Aug 2022): roughly <=",
      round(sum(paws.values())/2_600_000, 1), "x")

print()
print("=== C. New York State shelter denials ===")
adults, children = 12_696, 11_939
print("12,696 adults + 11,939 children =", format(adults+children, ","))
print("  matches published 24,635:", adults+children == 24_635)
print("children as share of denials:", pct(children, adults+children), "%")

print()
print("=== D. Finding 7 — the coverage mismatch ===")
# The 17-of-54 figure is attributed to the Mayor's Office, December 2025. No published document
# stating it has been located (defect D11, resolved by disclosure 2026-10-28). The figure and
# everything derived from it are UNVERIFIED and must be flagged at the point of use.
shelters_accepting, shelters_total = 17, 54          # UNVERIFIED — see D11
applicants_with_pets, applicants_total = 10, 12_727  # DHS Local Law 97, April-June 2025
shelter_rate = 100.0 * shelters_accepting / shelters_total
applicant_rate = 100.0 * applicants_with_pets / applicants_total
print(f"17 / 54 shelters  = {shelter_rate:.2f}%   (UNVERIFIED, D11)")
print(f"10 / 12,727 applicants = {applicant_rate:.4f}%")
print(f"the two rates differ by a factor of {shelter_rate/applicant_rate:.1f}")
print("  these measure DIFFERENT POPULATIONS and are not a contradiction:")
print("  Local Law 97 reporting appears to cover homeless shelters, not DV shelters.")

print()
print("=== E. NYC LL97 instrument, for the contrast paragraph ===")
ll97_applicants, ll97_pet_hh = 11_651, 3        # FY24Q1 report, 7/1/23-9/30/23
print("LL97 FY24Q1: 3 pet households / 11,651 applicants =",
      round(100.0*ll97_pet_hh/ll97_applicants, 3), "%")
