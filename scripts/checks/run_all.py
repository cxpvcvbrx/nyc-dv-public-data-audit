"""Run every local guardrail check (all except secret scanning, which needs gitleaks, and ruff).
Usage from the repo root:  python scripts/checks/run_all.py"""
import sys
import check_forbidden_paths, check_public_data, check_text_leaks, check_links, check_spanish, check_risk_docs, \
    check_threat_model, check_disclosure, check_approved_files, check_readability  # noqa: E401

failed = 0
for mod in (check_forbidden_paths, check_public_data, check_text_leaks, check_links, check_spanish,
            check_risk_docs, check_threat_model, check_disclosure, check_approved_files, check_readability):
    failed += mod.run()
    print()
print("All checks passed." if not failed else f"{failed} check(s) failed.")
sys.exit(1 if failed else 0)
