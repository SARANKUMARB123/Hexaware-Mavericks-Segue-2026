import pytest
from dataclasses import replace
from loan_eligibility import Applicant

@pytest.fixture(scope='module')
def baseline():
    return Applicant(35, 50000, 750, 24, 0.2, 100000)

@pytest.fixture(scope='function')
def applicant(baseline):
    return replace(baseline)
