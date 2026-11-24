"""Check 8: docs/AGGREGATION_RISK.md and docs/COST_OF_FRICTION.md describe risk TYPES only.
Fails on URLs that point to specific records (query strings, dataset or record IDs, long numeric IDs) and on
step-by-step combination instructions (a numbered or "step" line that also says combine/join/match/link)."""
import re
from common import REPO, Report, main_wrapper

FILES = ["docs/AGGREGATION_RISK.md", "docs/COST_OF_FRICTION.md"]
URL = re.compile(r"https?://\S+")
RECORD_URL = re.compile(r"\?|/d/[a-z0-9]{4}-[a-z0-9]{4}|/resource/|/api/views/|/\d{5,}(?:[/.#]|$)|[?&](?:id|key|record)=",
                        re.IGNORECASE)
STEP = re.compile(r"^\s*(?:\d+[.)]|step\s+\d+|first,|then,?)\s", re.IGNORECASE)
COMBINE = re.compile(r"\b(?:combine|join|match|merge|cross-reference|link)\w*\b", re.IGNORECASE)


def run():
    r = Report("risk_docs", "Risk documents describe risk types only")
    for name in FILES:
        f = REPO / name
        if not f.exists():
            print(f"note: {name} does not exist yet; skipped")
            continue
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), start=1):
            for url in URL.findall(line):
                if RECORD_URL.search(url):
                    r.add(name, n, "a link points to a specific record or query")
            if STEP.search(line) and COMBINE.search(line):
                r.add(name, n, "reads like a step-by-step instruction to combine data")
    return r.finish("describe the type of risk only; never link to a specific record or explain how to combine "
                    "sources (docs/AGGREGATION_RISK.md, 'What is never done here').")


if __name__ == "__main__":
    main_wrapper(run)
