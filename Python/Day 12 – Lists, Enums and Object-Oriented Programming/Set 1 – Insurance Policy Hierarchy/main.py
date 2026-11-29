
from abc import ABC, abstractmethod
from enum import Enum


# Task 1: Policy Status Enumeration
class PolicyStatus(Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    LAPSED = "LAPSED"
    CANCELLED = "CANCELLED"


# Task 2: Abstract Base Class
class Policy(ABC):

    def __init__(self, policy_number, status):
        self.policy_number = policy_number
        self.status = status

    @property
    def policy_number(self):
        return self.__policy_number

    @policy_number.setter
    def policy_number(self, number):
        if not isinstance(number, str) or not number.strip():
            raise ValueError("Invalid policy number")
        self.__policy_number = number

    @abstractmethod
    def calculate_premium(self):
        pass


# Motor Policy
class MotorPolicy(Policy):

    def __init__(self, number, status, vehicle_value):
        super().__init__(number, status)
        self.vehicle_value = vehicle_value

    def calculate_premium(self):
        return self.vehicle_value * 0.03


# Health Policy
class HealthPolicy(Policy):

    def __init__(self, number, status, age):
        super().__init__(number, status)
        self.age = age

    def calculate_premium(self):
        return 5000 + self.age * 100


# Travel Policy
class TravelPolicy(Policy):

    def __init__(self, number, status, days):
        super().__init__(number, status)
        self.days = days

    def calculate_premium(self):
        return self.days * 250


# Task 5: New Home Policy (Open/Closed Principle)
class HomePolicy(Policy):

    def __init__(self, number, status, property_value):
        super().__init__(number, status)
        self.property_value = property_value

    def calculate_premium(self):
        return self.property_value * 0.005


# Task 3: List of 8 Policies
policies = [
    MotorPolicy("M101", PolicyStatus.ACTIVE, 500000),
    MotorPolicy("M102", PolicyStatus.DRAFT, 300000),
    HealthPolicy("H101", PolicyStatus.ACTIVE, 25),
    HealthPolicy("H102", PolicyStatus.LAPSED, 40),
    TravelPolicy("T101", PolicyStatus.ACTIVE, 10),
    TravelPolicy("T102", PolicyStatus.CANCELLED, 5),
    HomePolicy("HM101", PolicyStatus.ACTIVE, 2000000),
    HomePolicy("HM102", PolicyStatus.DRAFT, 3000000)
]


# Runtime Polymorphism
print("INSURANCE POLICY REPORT")
print("-" * 60)

print(f"{'Number':<10}{'Type':<16}{'Status':<14}{'Premium'}")

for p in policies:
    print(f"{p.policy_number:<10}"
          f"{type(p).__name__:<16}"
          f"{p.status.value:<14}"
          f"Rs.{p.calculate_premium():.2f}")


# Task 4: 2D List of Monthly Premium Collection
collections = [
    [10000, 15000, 20000],
    [12000, 18000, 22000],
    [14000, 16000, 24000]
]

regions = ["North", "South", "East"]
months = ["January", "February", "March"]

print("\nMONTHLY PREMIUM COLLECTION")
print("-" * 60)

print(f"{'Region':<10}{'Jan':>10}{'Feb':>10}{'Mar':>10}{'Total':>10}")

# Row Totals
for i in range(len(collections)):
    row = collections[i]
    print(f"{regions[i]:<10}{row[0]:>10}{row[1]:>10}"
          f"{row[2]:>10}{sum(row):>10}")

# Column Totals
column_totals = [
    sum(row[i] for row in collections)
    for i in range(len(months))
]

print("-" * 60)

print(f"{'Total':<10}{column_totals[0]:>10}"
      f"{column_totals[1]:>10}{column_totals[2]:>10}"
      f"{sum(column_totals):>10}")
