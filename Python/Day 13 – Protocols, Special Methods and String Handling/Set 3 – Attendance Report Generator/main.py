from dataclasses import dataclass, FrozenInstanceError
from datetime import date


# Task 1: Learner Class

class Learner:

    def __init__(self, learner_id, name):
        learner_id = learner_id.strip().upper()

        if not self.validate_id(learner_id):
            raise ValueError("Invalid Learner ID")

        self._learner_id = learner_id
        self.name = name.strip()

    @property
    def learner_id(self):
        return self._learner_id

    def __eq__(self, other):
        if isinstance(other, Learner):
            return self.learner_id == other.learner_id
        return NotImplemented

    def __hash__(self):
        return hash(self.learner_id)

    # Task 5: Static Method

    @staticmethod
    def validate_id(learner_id):
        return (
            len(learner_id) == 4
            and learner_id.startswith("L")
            and learner_id[1:].isascii()
            and learner_id[1:].isdigit()
        )

    # Class Method

    @classmethod
    def from_dict(cls, data):
        return cls(data["learner_id"], data["name"])


# Task 1: Course Class

class Course:

    def __init__(self, course_id, course_name):
        self._course_id = course_id.strip().upper()
        self.course_name = course_name

    @property
    def course_id(self):
        return self._course_id

    def __eq__(self, other):
        if isinstance(other, Course):
            return self.course_id == other.course_id
        return NotImplemented

    def __hash__(self):
        return hash(self.course_id)


# Task 4: Immutable Attendance Record

@dataclass(frozen=True)
class AttendanceRecord:
    learner_id: str
    name: str
    attendance_date: str
    status: str


# Task 3: Parse and Validate Attendance Lines

def parse_attendance(line):

    parts = line.strip().split("|")

    if len(parts) != 4:
        raise ValueError("Expected four fields")

    learner_id, name, attendance_date, status = [
        part.strip() for part in parts
    ]

    learner_id = learner_id.upper()
    status = status.upper()

    if not Learner.validate_id(learner_id):
        raise ValueError("Invalid Learner ID")

    if not name:
        raise ValueError("Name cannot be empty")

    try:
        parsed_date = date.fromisoformat(attendance_date)

        if parsed_date.isoformat() != attendance_date:
            raise ValueError()

    except ValueError:
        raise ValueError("Invalid date")

    if status not in ("P", "A"):
        raise ValueError("Status must be P or A")

    return AttendanceRecord(
        learner_id, name, attendance_date, status
    )


# Task 2: Generate Attendance Report

def generate_report(records, course):

    summary = {}

    for record in records:

        learner = Learner(record.learner_id, record.name)

        if learner not in summary:
            summary[learner] = [0, 0]

        summary[learner][0] += 1

        if record.status == "P":
            summary[learner][1] += 1

    print("=" * 65)
    print("BATCH ATTENDANCE REPORT".center(65))
    print(("Course: " + course.course_name).center(65))
    print("=" * 65)

    print(
        "ID".ljust(10)
        + "Name".ljust(20)
        + "Total".rjust(10)
        + "Present".rjust(10)
        + "Attendance".rjust(15)
    )

    print("-" * 65)

    for learner, values in summary.items():

        total, present = values
        percentage = present / total

        print(
            learner.learner_id.ljust(10)
            + learner.name.ljust(20)
            + str(total).rjust(10)
            + str(present).rjust(10)
            + "{:.2%}".format(percentage).rjust(15)
        )

    print("=" * 65)


# Main Program

# Dictionary Key Demonstration

print("----- DICTIONARY KEY DEMONSTRATION -----")

l1 = Learner("L101", "Asha")
l2 = Learner("L101", "Asha")

learners = {l1: "Python Batch"}

print("Learners equal:", l1 == l2)
print("Hashes equal:", hash(l1) == hash(l2))
print("Learner dictionary value:", learners[l2])

c1 = Course("C101", "Python Programming")
c2 = Course("C101", "Python Programming")

courses = {c1: "Batch A"}

print("Courses equal:", c1 == c2)
print("Course dictionary value:", courses[c2])


# Input Attendance Records

lines = [
    "L101|Asha|2024-03-01|P",
    "L101|Asha|2024-03-02|A",
    "L101|Asha|2024-03-03|P",
    "L102|Ravi|2024-03-01|P",
    "L102|Ravi|2024-03-02|P",
    "L102|Ravi|2024-03-03|P",
    "L103|Priya|2024-03-01|A",
    "L103|Priya|2024-03-02|P",
    "L103|Priya|2024-03-03|A",
    "101|Kumar|2024-03-01|P",
    "L104|Ram|2024-03-01|X",
    "L105|Divya|2024-02-30|P",
    "L106|Arun|P"
]

records = []

print("\n----- ATTENDANCE VALIDATION -----")

for line in lines:
    try:
        records.append(parse_attendance(line))

    except ValueError as error:
        print("Malformed:", line)
        print("Reason:", error)

print("Valid records:", len(records))
print("Invalid records:", len(lines) - len(records))


# Generate Report

print()
generate_report(records, c1)


# Frozen Dataclass Demonstration

print("\n----- IMMUTABILITY TEST -----")

try:
    records[0].status = "A"

except FrozenInstanceError as error:
    print("Modification failed:", error)


# Class Method and Static Method

print("\n----- CLASS AND STATIC METHODS -----")

data = {
    "learner_id": "L107",
    "name": "Karthik"
}

learner = Learner.from_dict(data)

print("Learner ID:", learner.learner_id)
print("Learner Name:", learner.name)

print("Valid ID:", Learner.validate_id("L107"))
print("Invalid ID:", Learner.validate_id("107"))


# String Immutability

print("\n----- STRING IMMUTABILITY -----")

original = "  asha  "
modified = original.strip().upper()

print("Original:", repr(original))
print("Modified:", repr(modified))
print("Same object:", original is modified)