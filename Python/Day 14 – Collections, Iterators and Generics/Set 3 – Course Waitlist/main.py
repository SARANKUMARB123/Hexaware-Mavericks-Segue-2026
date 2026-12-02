
import heapq
from functools import total_ordering


# Learner class using total_ordering

@total_ordering
class Learner:

    def __init__(self, learner_id, name, course, seniority,
                 score, registration_time, completed_courses):

        self.learner_id = learner_id
        self.name = name
        self.course = course
        self.seniority = seniority
        self.score = score
        self.registration_time = registration_time
        self.completed_courses = set(completed_courses)

    def sort_key(self):
        return (self.course, -self.score, self.name)

    def __eq__(self, other):
        if not isinstance(other, Learner):
            return NotImplemented
        return self.sort_key() == other.sort_key()

    def __lt__(self, other):
        if not isinstance(other, Learner):
            return NotImplemented
        return self.sort_key() < other.sort_key()

    def __str__(self):
        return (f"{self.learner_id} | {self.name:<8} | "
                f"{self.course:<8} | Seniority: {self.seniority} "
                f"| Score: {self.score}")


# Sample learner data

learners = [
    Learner("L101", "Asha", "Python", 3, 85, "09:00", ["Basics"]),
    Learner("L102", "Ravi", "Python", 2, 90, "09:05", ["Basics"]),
    Learner("L103", "Priya", "Java", 3, 92, "09:10", ["Basics"]),
    Learner("L104", "Arun", "Python", 3, 88, "09:15", ["Basics"]),
    Learner("L105", "Divya", "Java", 2, 80, "09:20", ["Basics"]),
    Learner("L106", "Kumar", "Python", 1, 75, "09:25", []),
    Learner("L107", "Meena", "Java", 3, 95, "09:30", ["Basics"]),
    Learner("L108", "Vijay", "Python", 2, 82, "09:35", ["Basics"]),
    Learner("L109", "Sneha", "Java", 1, 78, "09:40", []),
    Learner("L110", "Rahul", "Python", 3, 91, "09:45", ["Basics"]),
    Learner("L101", "Asha", "Python", 3, 85, "09:50", ["Basics"]),
    Learner("L103", "Priya", "Java", 3, 92, "09:55", ["Basics"])
]


# TASK 2: Remove duplicate registrations

seen = set()
unique_learners = []
duplicates = 0

for learner in sorted(
        learners, key=lambda l: l.registration_time):

    key = (learner.learner_id, learner.course)

    if key not in seen:
        seen.add(key)
        unique_learners.append(learner)
    else:
        duplicates += 1

print("\nTASK 2: DUPLICATE REMOVAL")
print("Total registrations:", len(learners))
print("Duplicates removed:", duplicates)
print("Unique registrations:", len(unique_learners))


# TASK 5: Prerequisite eligibility using frozenset

mandatory_courses = frozenset(["Basics"])

eligible_learners = []

print("\nTASK 5: ELIGIBILITY CHECK")

for learner in unique_learners:

    if mandatory_courses.issubset(
            learner.completed_courses):

        eligible_learners.append(learner)
        print(learner.name, "- Eligible")

    else:
        missing = mandatory_courses - learner.completed_courses

        print(learner.name, "- Not Eligible")
        print("Missing prerequisites:", ", ".join(sorted(missing)))


# TASK 1: Priority waitlist using heapq

seats = {
    "Python": 3,
    "Java": 2
}

waitlists = {
    course: [] for course in seats
}

for learner in eligible_learners:

    heapq.heappush(
        waitlists[learner.course],
        (
            -learner.seniority,
            learner.registration_time,
            learner.learner_id,
            learner
        )
    )

final_roster = []

print("\nTASK 1: WAITLIST PROMOTION")

for course, capacity in seats.items():

    print("\nCourse:", course)

    for i in range(capacity):

        if waitlists[course]:

            _, _, _, learner = heapq.heappop(
                waitlists[course]
            )

            final_roster.append(learner)
            print("Promoted:", learner.name)

    print("Remaining waitlist:")

    for _, _, _, learner in sorted(waitlists[course]):
        print(learner.name)


# TASK 3: Sorting using key function

print("\nTASK 3: SORTED FINAL ROSTER")

sorted_roster = sorted(
    final_roster,
    key=lambda l: (l.course, -l.score, l.name)
)

for learner in sorted_roster:
    print(learner)


# Comparator-style sorting using total_ordering

print("\nSorting using total_ordering:")

comparator_roster = sorted(final_roster)

for learner in comparator_roster:
    print(learner)

print("\nBoth sorting results are equal:",
      sorted_roster == comparator_roster)


# TASK 4: Generator-based batch iterator

def learner_batches(roster, batch_size):

    if batch_size <= 0:
        raise ValueError("Batch size must be positive")

    for i in range(0, len(roster), batch_size):
        yield roster[i:i + batch_size]


print("\nTASK 4: LEARNER BATCHES")

for number, batch in enumerate(
        learner_batches(sorted_roster, 2), start=1):

    print("\nBatch", number)

    for learner in batch:
        print(learner.name, "-", learner.course)


# Final summary

print("\nFINAL SUMMARY")

print("Total registrations:", len(learners))
print("Duplicate registrations:", duplicates)
print("Unique learners:", len(unique_learners))
print("Eligible learners:", len(eligible_learners))
print("Ineligible learners:",
      len(unique_learners) - len(eligible_learners))
print("Confirmed learners:", len(final_roster))
print("Waiting learners:",
      sum(len(queue) for queue in waitlists.values()))
