"""
query_engine.py -- Ask a LOCAL Ollama model neutral questions about the PUBLIC tables.

How it works ("code computes, AI explains"):
- Python reads the FULL public tables in processed/public/ and computes exact summaries
  (totals by borough and year, top categories, change over time).
- Suppressed cells (1 to 4 each) are never shown as 0: a total that includes them is
  shown as a range "low to high", computed by Python.
- Only those small, pre-computed summaries are sent to the model, so answers are
  faster and the numbers come from code, not from the model guessing.
- Never reads raw/. Runs against a local Ollama server only (":cloud" models blocked).
- The prompt asks for patterns and limitations, not a predetermined conclusion.
- Output is a draft for human review, never a finding on its own.

Usage (from the repo root, with Ollama running):
    python scripts/query_engine.py "Which boroughs show the largest change in 311 animal-abuse reports?"
    OLLAMA_MODEL=<other local model> python scripts/query_engine.py "..."   # any other local model
    python scripts/query_engine.py --show-context                   # print summaries only, no AI
"""
import ipaddress
import os
import sys
import urllib.parse
from pathlib import Path

import pandas as pd
import requests

REPO = Path(__file__).resolve().parent.parent
PUBLIC_DIR = REPO / "processed" / "public"
K_MIN = 5  # must match scripts/process_data.py
OLLAMA_BASE = "http://127.0.0.1:11434"  # loopback only; proxies from the environment are ignored
OLLAMA_URL = OLLAMA_BASE + "/api/generate"
# Default model; override per run:  OLLAMA_MODEL=llama3.2 python scripts/query_engine.py "question"
# Owner decision on B3-04: the default is the official llama3.2 model (not a modified community model).
# Record its digest with `ollama list` and note it in DEV_LOG.md, so results can be reproduced.
MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")  # LOCAL models only

SYSTEM_GUIDE = """You are assisting a data analyst reviewing PUBLIC, aggregated NYC data.
The summaries below were computed by code from the full tables; treat their numbers as exact.
Rules:
1. Use only numbers that appear in the summaries. Quote them exactly. Do not calculate new
   numbers (totals, differences, percentages); if one is needed, say it is missing.
2. When comparing over time, compare the SAME borough or category across DIFFERENT years.
3. If the summaries cannot answer the question, say so and name the missing data.
4. Note limitations: counts under 5 are hidden, so some totals are ranges ("low to high");
   quote the whole range, never one end of it. Reports reflect reporting, not all incidents;
   the latest year may be partial.
5. Do not speculate about the intent of any agency or organization.
6. Do not attempt to identify, locate, or infer any individual, household, or shelter.
Answer in plain language, then list 'Limitations'."""


def _public_files():
    """CSV names allowlisted in .gitignore (the published set). Local files not on the list are never read."""
    prefix = "!processed/public/"
    lines = (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
    return {l.strip()[len(prefix):] for l in lines if l.strip().startswith(prefix) and l.strip().endswith(".csv")}


def _read(name):
    path = PUBLIC_DIR / name
    if name not in _public_files() or not path.exists():
        return None
    return pd.read_csv(path, low_memory=False)


def _num(s):
    return pd.to_numeric(s, errors="coerce").fillna(0)


def _bounds(df, value="count"):
    """Per-row lower and upper bound. A cell hidden because it is small ("under 5") holds 1 to 4
    (zero cells are not listed). A cell hidden by secondary suppression ("secondary") holds K_MIN or
    more, with no upper bound, so totals that include one are open-ended ("N or more")."""
    d = df.copy()
    if "suppressed" in d.columns:
        flag = d["suppressed"].astype(str).str.strip().str.lower()
        if not flag.isin(["true", "false"]).all():
            raise ValueError("suppressed column has values other than True/False")
        sup = flag.eq("true")
    else:
        sup = pd.Series(False, index=d.index)
    missing = pd.to_numeric(d[value], errors="coerce").isna() & ~sup
    if missing.any():
        raise ValueError(f"{int(missing.sum())} rows have no {value} but are not marked suppressed")
    reason = d["suppressed_reason"].fillna("").astype(str) if "suppressed_reason" in d.columns else pd.Series("", index=d.index)
    secondary = sup & reason.eq("secondary")
    d["lo"] = _num(d[value]).where(~sup, 1).where(~secondary, K_MIN).astype(float)
    d["hi"] = _num(d[value]).where(~sup, K_MIN - 1).where(~secondary, float("inf")).astype(float)
    return d


def _fmt(lo, hi):
    """'n' when exact, 'lo to hi' when the total includes hidden small counts, 'lo or more' when it
    includes a secondary-suppressed cell, and 'unknown' when a change cannot be bounded."""
    def one(a, b):
        if a == float("-inf") or b == float("inf") and a == float("-inf"):
            return "unknown"
        if b == float("inf"):
            return f"{int(a)} or more"
        return str(int(a)) if a == b else f"{int(a)} to {int(b)}"
    return pd.Series([one(a, b) for a, b in zip(lo, hi)], index=lo.index)


def _sum_range(df, keys):
    """Grouped totals as display strings (exact number or 'lo to hi')."""
    g = _bounds(df).groupby(keys)[["lo", "hi"]].sum()
    return _fmt(g["lo"], g["hi"]).rename("count"), g


def _pivot_by_year(df, row):
    """Row x year tables of low and high totals (equal where nothing is suppressed)."""
    d = _bounds(df.dropna(subset=["year"]))
    lo, hi = (d.pivot_table(index=row, columns="year", values=v, aggfunc="sum", fill_value=0)
              for v in ("lo", "hi"))
    for t in (lo, hi):
        t.columns = [str(int(c)) for c in t.columns]
    return lo.astype(float), hi.astype(float)


def _show(lo, hi):
    """Display table: each cell is an exact count or a 'lo to hi' range."""
    return lo.apply(lambda c: _fmt(c, hi[c.name]))


def _with_change(lo, hi, first=None, last=None):
    """Display table plus change between two years (defaults: first year and the last FULL year).
    With ranges, the change is also a range: [lo_last - hi_first, hi_last - lo_first]."""
    t = _show(lo, hi)
    years = list(lo.columns)
    if len(years) < 3 and not last:
        return t  # with two years the latest may be partial and there is no full year to compare
    first = first or years[0]
    last = last or years[-2]  # latest year is usually partial
    t[f"change_{first}_to_{last}"] = _fmt(lo[last] - hi[first], hi[last] - lo[first])
    pct_lo = ((lo[last] - hi[first]) / hi[first].where(hi[first] != 0) * 100).round(1)
    pct_hi = ((hi[last] - lo[first]) / lo[first].where(lo[first] != 0) * 100).round(1)
    pct = pct_lo.astype(str).where(pct_lo == pct_hi, pct_lo.astype(str) + " to " + pct_hi.astype(str))
    pct = pct.where(pct_lo.notna() & pct_hi.notna(), "n/a (base is 0)")
    open_ended = (hi[last] == float("inf")) | (hi[first] == float("inf"))
    t[f"pct_change_{first}_to_{last}"] = pct.where(~open_ended, "n/a (secondary suppression)")
    return t


def _years(df):
    ys = sorted(int(y) for y in pd.to_numeric(df["year"], errors="coerce").dropna().unique())
    return ", ".join(map(str, ys)) or "unknown"


def build_context():
    parts = []

    df = _read("animal_abuse_311_by_precinct_year.csv")
    if df is not None:
        t = _with_change(*_pivot_by_year(df, "borough"))
        parts.append("### 311 animal-abuse reports (NYPD), total by borough and year. "
                     "Latest year is partial; change is measured to the last full year.\n" + t.to_csv())

    df = _read("animal_abuse_311_by_zip_year.csv")
    if df is not None:
        parts.append("### 311 animal-abuse reports by problem type and year (citywide)\n"
                     + _show(*_pivot_by_year(df, "problem_detail")).to_csv())

    df = _read("animal_related_311_by_community_board_year.csv")
    if df is not None:
        parts.append("### Animal-related 311 complaints (all agencies), by borough and year\n"
                     + _show(*_pivot_by_year(df, "borough")).to_csv())

    df = _read("nypd_arrests_by_precinct_offense_year.csv")
    if df is not None:
        by_boro, _ = _sum_range(df, "borough")
        top, g = _sum_range(df, "offense")
        top = top[g["lo"].sort_values(ascending=False).head(10).index]
        parts.append(f"### NYPD arrests (arrest years in file: {_years(df)})\nTotal arrests by borough:\n"
                     + by_boro.to_csv() + "\nTop 10 offenses citywide:\n" + top.to_csv())

    df = _read("nypd_animal_crime_arrests_by_borough_year.csv")
    if df is not None:
        by_boro, _ = _sum_range(df, "borough")
        by_type, g = _sum_range(df, "offense_detail")
        by_type = by_type[g["lo"].sort_values(ascending=False).index]
        parts.append(f"### NYPD animal-cruelty arrests (arrest years in file: {_years(df)}), borough level\n"
                     "By borough:\n" + by_boro.to_csv() + "\nBy offense:\n" + by_type.to_csv())

    df = _read("facilities_by_district_type.csv")
    if df is not None:
        t, _ = _sum_range(df, ["borough", "dv_or_shelter_related"])
        t = t.unstack(fill_value="0")
        parts.append("### City facilities by borough (column True = DV/shelter-related; borough level only)\n"
                     + t.to_csv())

    df = _read("city_contract_totals_by_agency_vendor_year.csv")
    if df is not None:
        d = df.assign(total_amount_usd=_num(df["total_amount_usd"]), awards=_num(df["awards"]))
        recent = sorted(pd.to_numeric(d["year"], errors="coerce").dropna().unique())[-10:]
        t = (d[d["year"].isin(recent)].groupby(["year", "category"])
             .agg(awards=("awards", "sum"), total_usd=("total_amount_usd", "sum")))
        t["total_usd"] = t["total_usd"].round(0).astype("int64")
        parts.append("### City contract awards by award start year and category (totals only; award values, "
                     "often multi-year)\n" + t.to_csv())

    notes = []
    for name in sorted(_public_files()):
        d = _read(name)
        if d is not None and "suppressed" in d.columns:
            notes.append(f"- {name}: {int(d['suppressed'].astype(str).str.lower().eq('true').sum()):,} suppressed cells")
    parts.append("### Suppression notes (a cell hidden as 'under 5' is 1 to 4; a 'secondary' cell is 5 or more "
                 "and is hidden so the small ones cannot be worked out; that is why some totals are ranges or "
                 "open-ended)\n" + "\n".join(notes))
    return "\n\n".join(parts)


def _local_session():
    """A requests session that ignores HTTP(S)_PROXY and other environment settings, so prompts cannot
    be routed through a proxy, and that only talks to a loopback address."""
    host = urllib.parse.urlsplit(OLLAMA_BASE).hostname
    if not ipaddress.ip_address(host).is_loopback:
        raise SystemExit(f"[BLOCKED] {OLLAMA_BASE} is not a loopback address. Prompts must stay on this computer.")
    s = requests.Session()
    s.trust_env = False
    return s


def _check_model_is_local(session):
    """Guardrail: refuse cloud models, including local aliases of them. Ollama reports remote models
    with remote_model / remote_host in /api/show; if the check cannot be made, nothing is sent."""
    if "cloud" in MODEL.lower():
        raise SystemExit(f"[BLOCKED] {MODEL} runs in the cloud. Use a local model only.")
    try:
        r = session.post(OLLAMA_BASE + "/api/show", json={"model": MODEL}, timeout=30)
        r.raise_for_status()
        info = r.json()
    except (requests.exceptions.RequestException, ValueError) as e:
        raise SystemExit(f"[BLOCKED] could not confirm that {MODEL} is a local model ({type(e).__name__}); nothing sent.")
    if info.get("remote_model") or info.get("remote_host"):
        raise SystemExit(f"[BLOCKED] {MODEL} is served by a remote host. Use a local model only.")


def ask(question):
    session = _local_session()
    _check_model_is_local(session)
    prompt = (f"{SYSTEM_GUIDE}\n\nSUMMARIES (computed from the full public tables):\n{build_context()}"
              f"\n\nQUESTION: {question}")
    try:
        r = session.post(OLLAMA_URL, json={"model": MODEL, "prompt": prompt, "stream": False,
                                           "options": {"num_ctx": 8192}}, timeout=600)
        r.raise_for_status()
        return r.json().get("response", "")
    except requests.exceptions.RequestException as e:
        return f"Could not reach Ollama at {OLLAMA_URL}: {type(e).__name__}"


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--show-context"]:
        print(build_context())
        sys.exit(0)
    q = " ".join(args) or "Summarize what the public tables show about animal-related reports by borough and year."
    print(f"Model: {MODEL}\nQuestion: {q}\n")
    print(ask(q))
    print("\n[Draft generated by a local model -- review before using as a finding.]")
