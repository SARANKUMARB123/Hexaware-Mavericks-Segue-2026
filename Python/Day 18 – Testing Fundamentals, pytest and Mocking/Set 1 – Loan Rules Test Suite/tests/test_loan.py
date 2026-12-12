import os
from dataclasses import replace
import pytest
from loan_eligibility import credit_band, failed_rules, is_eligible

@pytest.mark.smoke
def test_eligible(applicant):
    assert is_eligible(applicant)

@pytest.mark.smoke
def test_rejected(applicant):
    assert not is_eligible(replace(applicant, age=20))

@pytest.mark.regression
@pytest.mark.parametrize('field,value,expected', [
    ('age', 21, []), ('age', 60, []), ('age', 20, ['age']), ('age', 61, ['age']),
    ('salary', 25000, []), ('salary', 24999, ['salary']), ('salary', 0, ['salary','loan_amount']),
    ('credit_score', 699, ['credit_score']), ('credit_score', 700, []),
    ('employment_months', 11, ['employment']), ('employment_months', 12, []), ('employment_months', 0, ['employment']),
    ('debt_ratio', .40, []), ('debt_ratio', .41, ['debt_ratio']), ('debt_ratio', 0, []), ('debt_ratio', 1, ['debt_ratio']),
    ('loan_amount', 600000, []), ('loan_amount', 600001, ['loan_amount']), ('loan_amount', 1, []),
])
def test_rules(applicant, field, value, expected):
    changed = replace(applicant, **{field: value})
    assert failed_rules(changed) == expected
    assert is_eligible(changed) == (not expected)

@pytest.mark.regression
@pytest.mark.parametrize('score,band,eligible', [(300,'poor',False),(649,'poor',False),(650,'fair',False),(699,'fair',False),(700,'good',True),(749,'good',True),(750,'excellent',True),(900,'excellent',True)])
def test_credit_bands(applicant, score, band, eligible):
    assert credit_band(score) == band
    assert is_eligible(replace(applicant, credit_score=score)) == eligible

@pytest.mark.regression
@pytest.mark.parametrize('field,value', [('age',-1),('salary',-1),('employment_months',-1),('credit_score',299),('credit_score',901),('debt_ratio',1.01),('debt_ratio',-.01),('loan_amount',0),('salary',float('nan')),('salary',float('inf'))])
def test_invalid(applicant, field, value):
    with pytest.raises(ValueError):
        is_eligible(replace(applicant, **{field:value}))

@pytest.mark.regression
def test_multiple_failures(applicant):
    assert failed_rules(replace(applicant, age=20, credit_score=650)) == ['age','credit_score']

@pytest.mark.regression
@pytest.mark.skipif(os.getenv('RUN_EXTENDED') != '1', reason='Enable extended scenario with RUN_EXTENDED=1')
def test_extended(baseline):
    assert is_eligible(replace(baseline, age=60, salary=25000, credit_score=700, employment_months=12, debt_ratio=.4, loan_amount=300000))
