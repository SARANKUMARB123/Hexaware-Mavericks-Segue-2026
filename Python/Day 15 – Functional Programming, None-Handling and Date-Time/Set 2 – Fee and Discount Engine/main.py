
from functools import reduce
from dataclasses import dataclass


# TASK 1: Callable class

class DiscountRule:
    def __init__(self, name, percentage):
        self.name = name
        self.percentage = percentage

    def __call__(self, amount):
        return amount - (amount * self.percentage / 100)


early_bird = DiscountRule("Early Bird", 10)
sibling = DiscountRule("Sibling", 5)
scholarship = DiscountRule("Scholarship", 20)

base_fee = 10000

print("Original Fee:", base_fee)
print("Early Bird Discount:", early_bird(base_fee))
print("Sibling Discount:", sibling(base_fee))
print("Scholarship Discount:", scholarship(base_fee))


# TASK 2: Chain discounts using reduce()

discounts = [early_bird, sibling, scholarship]


def apply_discount(amount, rule):
    result = rule(amount)
    print(f"{rule.name}: {amount:.2f} -> {result:.2f}")
    return result


print("\nDISCOUNT CHAIN")

final_fee = reduce(apply_discount, discounts, base_fee)

print(f"Final Payable Fee: Rs. {final_fee:.2f}")


# TASK 3: Original procedural function

def original_function(fees):
    result = []

    for fee in fees:
        if fee >= 10000:
            discounted_fee = fee - (fee * 10 / 100)
            result.append(discounted_fee)

    return result


# Refactored using lambda and comprehension

def refactored_function(fees):
    discount = lambda fee: fee - (fee * 10 / 100)

    return [discount(fee) for fee in fees if fee >= 10000]


fees = [5000, 10000, 15000, 8000, 20000]

print("\nFUNCTION COMPARISON")
print("Original:", original_function(fees))
print("Refactored:", refactored_function(fees))


# TASK 4: Bound methods and constructor references

@dataclass
class Student:
    name: str
    fee: float

    def get_fee(self):
        return self.fee


class FeeManager:

    def get_sort_key(self, student):
        return student.get_fee()

    def add_discount(self, student):
        return student.fee * 0.90

    def full_payment(self, amount):
        return amount

    def installment(self, amount):
        return amount / 2


manager = FeeManager()

names = ["Arun", "Priya", "Kumar"]
student_fees = [15000, 10000, 12000]

# Constructor reference using map()

students = list(map(Student, names, student_fees))

# Bound method using sorted()

sorted_students = sorted(
    students,
    key=manager.get_sort_key
)

print("\nSTUDENTS SORTED BY FEE")

for student in sorted_students:
    print(student.name, student.fee)


# Bound method using map()

discounted_fees = list(
    map(manager.add_discount, students)
)

print("Discounted Fees:", discounted_fees)


# Dictionary dispatch table

dispatch = {
    "early_bird": early_bird,
    "sibling": sibling,
    "scholarship": scholarship,
    "full": manager.full_payment,
    "installment": manager.installment,
    "create_student": Student
}

print("\nDICTIONARY DISPATCH")

print("Early Bird:", dispatch["early_bird"](10000))
print("Sibling:", dispatch["sibling"](10000))
print("Scholarship:", dispatch["scholarship"](10000))
print("Full Payment:", dispatch["full"](10000))
print("Per Installment:", dispatch["installment"](10000))

new_student = dispatch["create_student"]("Ravi", 18000)

print("New Student:", new_student)


# TASK 5: Closure late-binding problem

rates = [10, 5, 20]

wrong_functions = []

for rate in rates:
    wrong_functions.append(
        lambda amount: amount - amount * rate / 100
    )

print("\nLATE-BINDING PROBLEM")

print([func(10000) for func in wrong_functions])


# Fix using default arguments

correct_functions = []

for rate in rates:
    correct_functions.append(
        lambda amount, rate=rate:
        amount - amount * rate / 100
    )

print("\nAFTER FIXING LATE BINDING")

print([func(10000) for func in correct_functions])


# UNIT-TEST STYLE ASSERTIONS

assert callable(early_bird)
assert early_bird(10000) == 9000
assert sibling(10000) == 9500
assert scholarship(10000) == 8000

assert final_fee == 6840

# Verify discount application order
history = []

def track_discount(amount, rule):
    history.append(rule.name)
    return rule(amount)

assert reduce(track_discount, discounts, 10000) == 6840

assert history == [
    "Early Bird",
    "Sibling",
    "Scholarship"
]

assert original_function(fees) == refactored_function(fees)
assert original_function([]) == refactored_function([])
assert original_function([5000]) == refactored_function([5000])

assert sorted_students[0].name == "Priya"
assert discounted_fees == [13500, 9000, 10800]

assert dispatch["installment"](10000) == 5000
assert isinstance(new_student, Student)

assert [func(10000) for func in wrong_functions] == [
    8000, 8000, 8000
]

assert [func(10000) for func in correct_functions] == [
    9000, 9500, 8000
]

print("\nAll test cases passed successfully!")
