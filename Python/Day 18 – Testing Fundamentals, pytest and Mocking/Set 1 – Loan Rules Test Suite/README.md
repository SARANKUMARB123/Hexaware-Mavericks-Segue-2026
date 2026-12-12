# Bank loan eligibility regression assignment
Python 3.13. Open this folder in PyCharm or VS Code. In its terminal run:

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=loan_eligibility --cov-branch --cov-report=term-missing --cov-report=html --cov-fail-under=91
    python -m pytest -m smoke
    python -m pytest -m regression

To enable the skipped test in PowerShell: `$env:RUN_EXTENDED='1'` then `python -m pytest -v`.

## Evidence and coverage
coverage_report.txt is the actual run on Python 3.13.5. Open htmlcov/index.html for the detailed report. The suite includes function- and module-scoped fixtures, parametrized credit bands, invalid input exceptions, and registered markers. The final suite achieved 100% statement and branch coverage; no intermediate coverage run was recorded. Coverage does not prove the rules are correct, all combinations are tested, assertions are meaningful, or the implementation is secure. The input contract assumes numeric applicant fields; runtime type validation is not comprehensive.

## Assumptions
The original six-rule Day 11 module was not available. The age, salary and score thresholds follow earlier practice; employment, debt ratio, loan limit and credit bands are illustrative. Replace them with official Day 11 rules if different. This is an educational example, not a production lending policy.
