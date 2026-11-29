
from abc import ABC, abstractmethod
from enum import Enum


# Task 1: Vehicle Type Enumeration
class VehicleType(Enum):
    CAR = "Car"
    BIKE = "Bike"
    VAN = "Van"


# Abstract Base Class
class Vehicle(ABC):

    def __init__(self, registration, mileage, vehicle_type):
        self.registration = registration
        self.mileage = mileage
        self.vehicle_type = vehicle_type

    @property
    def registration(self):
        return self.__registration

    @registration.setter
    def registration(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Invalid registration number")
        self.__registration = value

    @property
    def mileage(self):
        return self.__mileage

    @mileage.setter
    def mileage(self, value):
        if value < 0:
            raise ValueError("Mileage cannot be negative")
        self.__mileage = value

    @abstractmethod
    def daily_rate(self):
        pass

    @abstractmethod
    def late_fee(self, days):
        pass


# Task 2: Car Subclass
class Car(Vehicle):

    def __init__(self, registration, mileage):
        super().__init__(registration, mileage, VehicleType.CAR)

    def daily_rate(self):
        return 1500

    def late_fee(self, days):
        return days * 500


# Bike Subclass
class Bike(Vehicle):

    def __init__(self, registration, mileage):
        super().__init__(registration, mileage, VehicleType.BIKE)

    def daily_rate(self):
        return 500

    def late_fee(self, days):
        return days * 150


# Van Subclass
class Van(Vehicle):

    def __init__(self, registration, mileage):
        super().__init__(registration, mileage, VehicleType.VAN)

    def daily_rate(self):
        return 2500

    def late_fee(self, days):
        return days * 800


# Customer Class
class Customer:

    def __init__(self, customer_id, name):
        self.customer_id = customer_id
        self.name = name


# Task 3: Rental Class (HAS-A Relationship)
class Rental:

    def __init__(self, vehicle, customer, days, late_days=0):
        if days <= 0 or late_days < 0:
            raise ValueError("Invalid rental duration")

        self.vehicle = vehicle
        self.customer = customer
        self.days = days
        self.late_days = late_days

    def calculate_amount(self):
        return (self.vehicle.daily_rate() * self.days
                + self.vehicle.late_fee(self.late_days))


# Task 5: Separate Billing Class
class Billing:

    def generate_bill(self, rental):
        return rental.calculate_amount()


# Separate Report Printing Class
class Report:

    def print_report(self, rentals):
        billing = Billing()
        total_revenue = 0

        print("VEHICLE RENTAL REPORT")
        print("-" * 75)

        print(f"{'Customer':<12}{'Vehicle':<10}"
              f"{'Registration':<15}{'Days':<8}"
              f"{'Late':<8}{'Amount'}")

        # Task 4: Runtime Polymorphism
        for rental in rentals:
            amount = billing.generate_bill(rental)
            total_revenue += amount

            print(f"{rental.customer.name:<12}"
                  f"{rental.vehicle.vehicle_type.value:<10}"
                  f"{rental.vehicle.registration:<15}"
                  f"{rental.days:<8}"
                  f"{rental.late_days:<8}"
                  f"Rs.{amount:.2f}")

        print("-" * 75)
        print(f"Total Revenue: Rs.{total_revenue:.2f}")


# Creating Vehicle Objects
car1 = Car("TN01AB1234", 18)
bike1 = Bike("TN02CD5678", 45)
van1 = Van("TN03EF9012", 12)
car2 = Car("TN04GH3456", 20)
bike2 = Bike("TN05IJ7890", 50)
van2 = Van("TN06KL1234", 15)


# Creating Customer Objects
c1 = Customer(101, "Arun")
c2 = Customer(102, "Kumar")
c3 = Customer(103, "Priya")
c4 = Customer(104, "Rahul")
c5 = Customer(105, "Divya")
c6 = Customer(106, "Vijay")


# List of Current Rentals
rentals = [
    Rental(car1, c1, 3, 1),
    Rental(bike1, c2, 4, 0),
    Rental(van1, c3, 2, 1),
    Rental(car2, c4, 5, 0),
    Rental(bike2, c5, 3, 2),
    Rental(van2, c6, 4, 0)
]


# Generate Final Report
report = Report()
report.print_report(rentals)
