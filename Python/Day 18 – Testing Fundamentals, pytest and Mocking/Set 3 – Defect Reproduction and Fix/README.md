# Discount defect regression assignment
Python 3.13.5 was used for the recorded runs. Install dependencies from this directory:

    python -m pip install -r requirements.txt

Reproduce the failure:

    cd before
    python -m pytest -q test_discount.py::test_coupon_and_loyalty_regression

Exit code 1 is expected. Then run the corrected suite:

    cd ../after
    python -m pytest -v --cov=discount --cov-branch --cov-report=term-missing

Exit code 0 is expected. Run from the separate directories to avoid duplicate module names. See before_output.txt and after_output.txt for actual captured evidence, fix.diff for the change, and strategy_note.md for assumptions and testing strategy.
