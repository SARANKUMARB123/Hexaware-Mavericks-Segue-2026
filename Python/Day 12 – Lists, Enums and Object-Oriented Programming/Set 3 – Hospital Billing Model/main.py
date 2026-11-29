
from abc import ABC, abstractmethod
from enum import Enum


# Task 1: Visit Type Enumeration
class VisitType(Enum):
    OUTPATIENT = "Outpatient"
    INPATIENT = "Inpatient"
    EMERGENCY = "Emergency"


# Patient Class
class Patient:

    def __init__(self, patient_id, name):
        self.__patient_id = patient_id
        self.name = name

    @property
    def patient_id(self):
        return self.__patient_id


# Doctor Class
class Doctor:

    def __init__(self, doctor_id, name, department):
        self.doctor_id = doctor_id
        self.name = name
        self.department = department


# Abstract Visit Class
class Visit(ABC):

    def __init__(self, patient, doctor, visit_type):
        self.patient = patient
        self.doctor = doctor
        self.visit_type = visit_type

    # Read-only property
    @property
    def patient_id(self):
        return self.patient.patient_id

    @abstractmethod
    def calculate_bill(self):
        pass


# Task 2: Outpatient Visit
class OutPatientVisit(Visit):

    def __init__(self, patient, doctor, consultation_fee):
        super().__init__(patient, doctor, VisitType.OUTPATIENT)
        self.consultation_fee = consultation_fee

    def calculate_bill(self):
        return self.consultation_fee


# Inpatient Visit
class InPatientVisit(Visit):

    def __init__(self, patient, doctor, days, daily_charge):
        super().__init__(patient, doctor, VisitType.INPATIENT)
        self.days = days
        self.daily_charge = daily_charge

    def calculate_bill(self):
        return self.days * self.daily_charge


# Emergency Visit
class EmergencyVisit(Visit):

    def __init__(self, patient, doctor, base_charge):
        super().__init__(patient, doctor, VisitType.EMERGENCY)
        self.base_charge = base_charge

    def calculate_bill(self):
        return self.base_charge + self.base_charge * 0.25


# Task 3: Creating Patient Objects
p1 = Patient("P101", "Arun")
p2 = Patient("P102", "Priya")
p3 = Patient("P103", "Kumar")
p4 = Patient("P104", "Divya")
p5 = Patient("P105", "Rahul")
p6 = Patient("P106", "Vijay")


# Creating Doctor Objects
d1 = Doctor("D101", "Dr. Ravi", "General")
d2 = Doctor("D102", "Dr. Meena", "Cardiology")
d3 = Doctor("D103", "Dr. Kumar", "Emergency")


# Task 4: List of Hospital Visits
visits = [
    OutPatientVisit(p1, d1, 500),
    InPatientVisit(p2, d2, 3, 2000),
    EmergencyVisit(p3, d3, 4000),
    OutPatientVisit(p4, d1, 800),
    InPatientVisit(p5, d2, 5, 2500),
    EmergencyVisit(p6, d3, 6000)
]


# Bill Summary using Runtime Polymorphism
print("HOSPITAL BILL SUMMARY")
print("-" * 80)

print(f"{'Patient ID':<12}{'Name':<10}"
      f"{'Doctor':<15}{'Visit Type':<15}{'Bill Amount'}")

total_revenue = 0

for visit in visits:
    amount = visit.calculate_bill()
    total_revenue += amount

    print(f"{visit.patient_id:<12}"
          f"{visit.patient.name:<10}"
          f"{visit.doctor.name:<15}"
          f"{visit.visit_type.value:<15}"
          f"Rs.{amount:.2f}")

print("-" * 80)
print(f"Total Revenue: Rs.{total_revenue:.2f}")


# Nested List for Department-wise Monthly Totals
departments = ["General", "Cardiology", "Emergency"]

monthly_totals = [
    [15000, 18000, 20000],
    [25000, 30000, 35000],
    [20000, 24000, 28000]
]

print("\nDEPARTMENT-WISE MONTHLY COLLECTION")
print("-" * 65)

print(f"{'Department':<15}{'Jan':>10}"
      f"{'Feb':>10}{'Mar':>10}{'Total':>12}")

# Row-wise Totals
for i in range(len(departments)):
    row = monthly_totals[i]

    print(f"{departments[i]:<15}"
          f"{row[0]:>10}{row[1]:>10}"
          f"{row[2]:>10}{sum(row):>12}")

# Column-wise Totals
column_totals = [
    sum(row[i] for row in monthly_totals)
    for i in range(3)
]

print("-" * 65)

print(f"{'Total':<15}"
      f"{column_totals[0]:>10}"
      f"{column_totals[1]:>10}"
      f"{column_totals[2]:>10}"
      f"{sum(column_totals):>12}")
