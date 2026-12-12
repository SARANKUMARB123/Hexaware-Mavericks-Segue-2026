# Test design (prepared before implementation)
Baseline: age 35, salary 50000, score 750, employment 24 months, debt ratio 0.2, loan 100000. All other fields remain at baseline for each case.

| Rule | Positive | Negative | Boundary | Edge |
|---|---|---|---|---|
| Age 21–60 inclusive | 35 eligible | 20, 61 rejected | 21, 60 eligible | -1 invalid |
| Salary >= 25000 INR/month | 50000 eligible | 24999 rejected | 25000 eligible | 0 rejected; -1 invalid |
| Credit score >= 700 | 750 eligible | 650 rejected | 699 rejected, 700 eligible | 300 rejected, 900 eligible; 299/901 invalid |
| Employment >= 12 months | 24 eligible | 11 rejected | 12 eligible | 0 rejected; -1 invalid |
| Debt-to-income ratio <= 0.40 | 0.2 eligible | 0.41 rejected | 0.40 eligible | 0 eligible; 1 rejected; 1.01 invalid |
| Loan amount <= 12 times monthly salary | 100000 eligible | 600001 rejected | 600000 eligible | 1 eligible; 0 invalid |

Additional cases: NaN/infinity invalid; multiple failed rules reported together; credit bands poor (300–649), fair (650–699), good (700–749), excellent (750–900). The first three thresholds match earlier practice; remaining rules and bands are illustrative assumptions, not verified Day 11 specifications.
