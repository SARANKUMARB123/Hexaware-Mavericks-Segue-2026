# Loan Eligibility Pre-Screening Tool

approval_limit: int = 5
approved_count: int = 0

applicants: list = [
    {"name": "John", "age": 25, "income": 60000, "emi": 15000, "score": 780, "employment": "Salaried", "loans": 1},
    {"name": "Alice", "age": 40, "income": 90000, "emi": 25000, "score": 820, "employment": "Business", "loans": 0},
    {"name": "Bob", "age": 19, "income": 30000, "emi": 12000, "score": 650, "employment": "Student", "loans": 0},
    {"name": "David", "age": 35, "income": 0, "emi": 5000, "score": 720, "employment": "Salaried", "loans": 1},
    {"name": "Eva", "age": -5, "income": 70000, "emi": 10000, "score": 780, "employment": "Business", "loans": 0},
    {"name": "Frank", "age": 50, "income": 80000, "emi": 20000, "score": 900, "employment": "Government", "loans": 2},
    {"name": "Grace", "age": 28, "income": 45000, "emi": 12000, "score": 680, "employment": "Salaried", "loans": 2},
    {"name": "Henry", "age": 55, "income": 100000, "emi": 25000, "score": 790, "employment": "Government", "loans": 1},
    {"name": "Ivy", "age": 32, "income": 65000, "emi": 18000, "score": 720, "employment": "Business", "loans": 3},
    {"name": "Jack", "age": 45, "income": 85000, "emi": 15000, "score": 760, "employment": "Salaried", "loans": 1}
]

print("="*95)
print(f"{'Name':<10}{'Age':<6}{'Income':<10}{'Score':<8}{'Interest':<12}{'Product':<15}{'Decision'}")
print("="*95)

for applicant in applicants:

    name: str = applicant["name"]
    age: int = applicant["age"]
    income: int = applicant["income"]
    emi: int = applicant["emi"]
    score: int = applicant["score"]
    employment: str = applicant["employment"]
    loans: int = applicant["loans"]

    # Edge Cases
    if age < 0:
        print(f"{name:<10} Invalid Age")
        continue

    if income == 0:
        print(f"{name:<10} Zero Income")
        continue

    if score < 300 or score > 850:
        print(f"{name:<10} Invalid Credit Score")
        continue

    # Age Band
    if 21 <= age <= 60:
        age_status = True
    else:
        age_status = False

    # Income EMI Ratio
    ratio = income / emi

    if ratio >= 3:
        ratio_status = True
    else:
        ratio_status = False

    # Credit Score Band
    if score >= 750:
        band = "Excellent"
    elif score >= 700:
        band = "Good"
    elif score >= 650:
        band = "Average"
    else:
        band = "Poor"

    # Employment Type
    if employment in ["Salaried", "Government", "Business"]:
        employment_status = True
    else:
        employment_status = False

    # Existing Loan Rule
    if loans <= 2:
        loan_status = True
    else:
        loan_status = False

    # Final Decision (Nested Conditions)
    if age_status:
        if ratio_status:
            if employment_status:
                if loan_status:
                    if band != "Poor":
                        decision = "Approved"
                    else:
                        decision = "Rejected"
                else:
                    decision = "Rejected"
            else:
                decision = "Rejected"
        else:
            decision = "Rejected"
    else:
        decision = "Rejected"

    # Match Case
    match band:
        case "Excellent":
            interest = "8%"
            product = "Premium Loan"

        case "Good":
            interest = "10%"
            product = "Standard Loan"

        case "Average":
            interest = "12%"
            product = "Basic Loan"

        case _:
            interest = "NA"
            product = "Not Eligible"

    print(f"{name:<10}{age:<6}{income:<10}{score:<8}{interest:<12}{product:<15}{decision}")

    if decision == "Approved":
        approved_count += 1

    if approved_count == approval_limit:
        print("\nDaily approval limit reached.")
        break

else:
    print("\nAll applicants processed successfully.")