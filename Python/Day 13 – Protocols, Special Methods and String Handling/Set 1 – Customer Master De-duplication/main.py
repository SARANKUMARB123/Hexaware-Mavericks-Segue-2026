from dataclasses import dataclass
from typing import NamedTuple, Protocol
import sys
import csv


# Task 1: Customer Class
class Customer:

    def __init__(self, name, email, phone):
        self.name = name.strip()
        self._email = email.strip().lower()
        self.phone = phone.strip()

    @property
    def email(self):
        return self._email

    def __eq__(self, other):
        if isinstance(other, Customer):
            return self.email == other.email
        return NotImplemented

    def __hash__(self):
        return hash(self.email)

    def __repr__(self):
        return f"Customer(email={self.email!r})"

    def __str__(self):
        return self.email

    # Task 3: String Cleaning Methods

    def split_name(self):
        return self.name.split()

    def mask_phone(self):
        return "*" * max(0, len(self.phone) - 4) + self.phone[-4:]

    # Task 5: Alternative Constructor

    @classmethod
    def from_csv_line(cls, line):
        name, email, phone = next(csv.reader([line]))

        if not cls.validate_email(email):
            raise ValueError("Invalid email address")

        return cls(name, email, phone)

    @staticmethod
    def validate_email(email):
        parts = email.strip().split("@")
        return (len(parts) == 2
                and bool(parts[0])
                and "." in parts[1]
                and not any(c.isspace() for c in email.strip()))


# Task 2: Frozen Dataclass

@dataclass(frozen=True)
class CustomerData:
    email: str

    def __post_init__(self):
        object.__setattr__(
            self, "email", self.email.strip().lower()
        )


# Task 2: NamedTuple

class CustomerTuple(NamedTuple):
    email: str

    @classmethod
    def create(cls, email):
        return cls(email.strip().lower())


# Task 4: Protocol

class Notifier(Protocol):

    def send(self, message: str) -> None:
        ...


class EmailNotifier:

    def send(self, message: str) -> None:
        print("Email Notification:", message)


class SmsNotifier:

    def send(self, message: str) -> None:
        print("SMS Notification:", message)


def notify(notifier: Notifier, message: str):
    notifier.send(message)


# Main Program

# Customer records from three channels

c1 = Customer(
    "  Arun Kumar  ",
    " ARUN@gmail.com ",
    "9876543210"
)

c2 = Customer(
    "Arun Kumar",
    "arun@gmail.com",
    "9876543210"
)

c3 = Customer(
    "Priya Sharma",
    "priya@gmail.com",
    "9123456780"
)

customers = [c1, c2, c3]

# Duplicate Removal

print("----- DUPLICATE REMOVAL -----")

unique_customers = set(customers)

print("Total records:", len(customers))
print("Unique records:", len(unique_customers))
print("Duplicates removed:",
      len(customers) - len(unique_customers))

print("Unique Customers:")

for customer in sorted(unique_customers,
                       key=lambda c: c.email):
    print(customer)

print("Equal customers:", c1 == c2)
print("Equal hashes:", hash(c1) == hash(c2))
print("Representation:", repr(c1))


# Dataclass and NamedTuple

print("\n----- VALUE OBJECTS -----")

d1 = CustomerData(" ARUN@gmail.com ")
d2 = CustomerData("arun@gmail.com")

t1 = CustomerTuple.create(" ARUN@gmail.com ")
t2 = CustomerTuple.create("arun@gmail.com")

print("Dataclass equality:", d1 == d2)
print("NamedTuple equality:", t1 == t2)

print("Customer:", sys.getsizeof(c1), "bytes")
print("Dataclass:", sys.getsizeof(d1), "bytes")
print("NamedTuple:", sys.getsizeof(t1), "bytes")

print("Customer including dictionary:",
      sys.getsizeof(c1) + sys.getsizeof(c1.__dict__))

print("Dataclass including dictionary:",
      sys.getsizeof(d1) + sys.getsizeof(d1.__dict__))


# String Cleaning

print("\n----- STRING CLEANING -----")

print("Cleaned Name:", c1.name)
print("Normalized Email:", c1.email)
print("Split Name:", c1.split_name())
print("Masked Phone:", c1.mask_phone())


# String Immutability

original = "  HELLO  "
modified = original.strip().lower()

print("\n----- STRING IMMUTABILITY -----")

print("Original:", repr(original))
print("Modified:", modified)
print("Original ID:", id(original))
print("Modified ID:", id(modified))


# String Interning

s1 = sys.intern("customer")
s2 = sys.intern("".join(["cus", "tomer"]))

print("\n----- STRING INTERNING -----")

print("String 1 ID:", id(s1))
print("String 2 ID:", id(s2))
print("Same object:", s1 is s2)


# Protocol Demonstration

print("\n----- NOTIFICATIONS -----")

notify(EmailNotifier(), "Customer registered")
notify(SmsNotifier(), "Customer registered")


# Class Method and Static Method

print("\n----- CSV AND VALIDATION -----")

c4 = Customer.from_csv_line(
    "Ravi Kumar,RAVI@gmail.com,9988776655"
)

print("CSV Customer:", c4)
print("Valid Email:",
      Customer.validate_email("ravi@gmail.com"))

print("Invalid Email:",
      Customer.validate_email("ravigmail.com"))