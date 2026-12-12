from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Applicant:
    age: int
    salary: float
    credit_score: int
    employment_months: int
    debt_ratio: float
    loan_amount: float


def credit_band(score: int) -> str:
    if not 300 <= score <= 900:
        raise ValueError('Invalid credit score')
    if score < 650:
        return 'poor'
    if score < 700:
        return 'fair'
    if score < 750:
        return 'good'
    return 'excellent'


def failed_rules(a: Applicant) -> list[str]:
    if not all(isfinite(v) for v in (a.age, a.salary, a.credit_score,
                                    a.employment_months, a.debt_ratio, a.loan_amount)):
        raise ValueError('Non-finite input')
    if a.age < 0 or a.salary < 0 or a.employment_months < 0:
        raise ValueError('Negative input')
    if not 0 <= a.debt_ratio <= 1 or a.loan_amount <= 0:
        raise ValueError('Invalid debt ratio or loan amount')
    band = credit_band(a.credit_score)
    checks = {
        'age': 21 <= a.age <= 60,
        'salary': a.salary >= 25000,
        'credit_score': band in ('good', 'excellent'),
        'employment': a.employment_months >= 12,
        'debt_ratio': a.debt_ratio <= 0.40,
        'loan_amount': a.loan_amount <= 12 * a.salary,
    }
    return [name for name, passed in checks.items() if not passed]


def is_eligible(a: Applicant) -> bool:
    return not failed_rules(a)
