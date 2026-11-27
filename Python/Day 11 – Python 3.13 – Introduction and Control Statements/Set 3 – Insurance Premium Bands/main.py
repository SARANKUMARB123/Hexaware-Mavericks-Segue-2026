
print("========== INSURANCE PREMIUM SYSTEM ==========\n")

batch_validation = True

applicants = [
    {"name":"John","age":25,"weight":70,"height":1.75,"smoker":"No","term":10},
    {"name":"Alice","age":35,"weight":80,"height":1.65,"smoker":"Yes","term":20},
    {"name":"Bob","age":45,"weight":95,"height":1.70,"smoker":"No","term":15},
    {"name":"David","age":55,"weight":60,"height":1.70,"smoker":"No","term":25},
    {"name":"Eva","age":29,"weight":50,"height":1.68,"smoker":"Yes","term":10},
    {"name":"Frank","age":65,"weight":85,"height":1.72,"smoker":"No","term":20},
    {"name":"Grace","age":40,"weight":72,"height":1.65,"smoker":"No","term":30},
    {"name":"Henry","age":31,"weight":90,"height":1.80,"smoker":"Yes","term":15}
]

print("=" * 95)
print(f"{'Name':<10}{'BMI':<10}{'Category':<15}{'Loading':<12}"
      f"{'Base':<10}{'Final Premium'}")
print("=" * 95)

for person in applicants:

    name = person["name"]
    age = person["age"]
    weight = person["weight"]
    height = person["height"]
    smoker = person["smoker"]
    term = person["term"]

    # Ineligible Applicant
    if age < 18 or age > 60:
        print(f"{name:<10} Ineligible Applicant")
        if batch_validation:
            print("\nBatch Validation Stopped.")
            break
        continue

    # BMI Calculation
    bmi = weight / (height ** 2)

    # Nested if statements
    if bmi < 18.5:
        category = "Underweight"
        loading = 5

    else:
        if bmi < 25:
            category = "Normal"
            loading = 0

        else:
            if bmi < 30:
                category = "Overweight"
                loading = 10

            else:
                category = "Obese"
                loading = 20

    # Match Case with Guards
    match age:

        case x if 18 <= x <= 30 and term <= 15:
            base = 5000

        case x if 18 <= x <= 30:
            base = 6000

        case x if 31 <= x <= 45 and term <= 20:
            base = 7000

        case x if 31 <= x <= 45:
            base = 8000

        case x if 46 <= x <= 60:
            base = 10000

        case _:
            base = 0

    # Final Premium Calculation
    # ** has highest precedence
    # * and / are evaluated before + and -
    # Comparison operators evaluate before logical operators

    smoker_charge = 0

    if smoker == "Yes":
        smoker_charge = base * 0.15

    loading_charge = base * (loading / 100)

    final_premium = base + loading_charge + smoker_charge

    print(f"{name:<10}{bmi:<10.2f}{category:<15}"
          f"{str(loading)+'%':<12}"
          f"{base:<10}"
          f"{final_premium:.2f}")

else:
    print("\nAll applicants are valid.")

print("\n========== TYPE CONVERSION EXAMPLES ==========\n")

# Example 1
try:
    age = int("abc")
except ValueError:
    print("Handled ValueError : Cannot convert 'abc' to integer.")

# Example 2
try:
    age = int("")
except ValueError:
    print("Handled ValueError : Empty string cannot be converted to integer.")