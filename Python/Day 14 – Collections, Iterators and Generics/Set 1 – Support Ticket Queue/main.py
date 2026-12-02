
import heapq
from collections import Counter, defaultdict
from operator import attrgetter


class Ticket:
    def __init__(self, number, user, summary, category,
                 priority, created_time, status):
        self.number = number
        self.user = user
        self.summary = summary
        self.category = category
        self.priority = priority
        self.created_time = created_time
        self.status = status

    def __str__(self):
        return (f"{self.number:<5} {self.user:<8} "
                f"{self.summary:<20} {self.category:<10} "
                f"{self.priority:<5} {self.created_time:<8} "
                f"{self.status}")


# Test data of 30 tickets
tickets = [
    Ticket(101, "Asha", "Login issue", "Software", 3, "09:00", "Open"),
    Ticket(102, "Ravi", "WiFi issue", "Network", 2, "09:05", "Open"),
    Ticket(103, "Priya", "Mouse failure", "Hardware", 1, "09:10", "Resolved"),
    Ticket(104, "Arun", "Email error", "Software", 2, "09:15", "Open"),
    Ticket(105, "Divya", "Printer issue", "Hardware", 1, "09:20", "Open"),
    Ticket(106, "Asha", "Login issue", "Software", 3, "09:25", "Open"),
    Ticket(107, "Ravi", "VPN failure", "Network", 3, "09:30", "Open"),
    Ticket(108, "Priya", "Screen issue", "Hardware", 2, "09:35", "Resolved"),
    Ticket(109, "Arun", "App crash", "Software", 3, "09:40", "Open"),
    Ticket(110, "Divya", "Slow internet", "Network", 2, "09:45", "Open"),
    Ticket(111, "Kumar", "Password reset", "Software", 1, "09:50", "Resolved"),
    Ticket(112, "Meena", "Keyboard issue", "Hardware", 2, "09:55", "Open"),
    Ticket(113, "Ravi", "WiFi issue", "Network", 2, "10:00", "Open"),
    Ticket(114, "Asha", "System crash", "Software", 3, "10:05", "Open"),
    Ticket(115, "Kumar", "LAN issue", "Network", 3, "10:10", "Open"),
    Ticket(116, "Meena", "Audio issue", "Hardware", 1, "10:15", "Resolved"),
    Ticket(117, "Priya", "Update failure", "Software", 2, "10:20", "Open"),
    Ticket(118, "Arun", "Email error", "Software", 2, "10:25", "Open"),
    Ticket(119, "Divya", "Monitor issue", "Hardware", 2, "10:30", "Open"),
    Ticket(120, "Kumar", "Browser error", "Software", 1, "10:35", "Resolved"),
    Ticket(121, "Meena", "DNS issue", "Network", 3, "10:40", "Open"),
    Ticket(122, "Asha", "File missing", "Software", 2, "10:45", "Open"),
    Ticket(123, "Ravi", "Router failure", "Network", 3, "10:40", "Open"),
    Ticket(124, "Priya", "Mouse failure", "Hardware", 1, "10:55", "Resolved"),
    Ticket(125, "Arun", "USB failure", "Hardware", 2, "11:00", "Open"),
    Ticket(126, "Divya", "Printer issue", "Hardware", 1, "11:05", "Open"),
    Ticket(127, "Kumar", "Server down", "Network", 3, "11:10", "Open"),
    Ticket(128, "Meena", "App freeze", "Software", 2, "11:15", "Resolved"),
    Ticket(129, "Asha", "Camera issue", "Hardware", 1, "11:20", "Open"),
    Ticket(130, "Ravi", "VPN failure", "Network", 3, "11:25", "Open")
]


# Function to display tickets
def display(tickets):
    print(f"{'ID':<5} {'User':<8} {'Summary':<20} "
          f"{'Category':<10} {'Pri':<5} {'Time':<8} Status")
    print("-" * 75)

    for ticket in tickets:
        print(ticket)


# TASK 1: Remove duplicate tickets using set

seen = set()
unique_tickets = []
duplicates = []

for ticket in sorted(tickets,
                     key=attrgetter("created_time", "number")):

    key = (ticket.user, ticket.summary)

    if key not in seen:
        seen.add(key)
        unique_tickets.append(ticket)
    else:
        duplicates.append(ticket.number)

print("\nTASK 1: DUPLICATE REMOVAL")
print("Original tickets:", len(tickets))
print("Duplicate tickets:", duplicates)
print("Duplicates removed:", len(duplicates))
print("Unique tickets:", len(unique_tickets))


# TASK 2: Sort tickets

def sort_key(ticket):
    return (-ticket.priority,
            *attrgetter("created_time", "number")(ticket))


sorted_tickets = sorted(unique_tickets, key=sort_key)

print("\nTASK 2: SORTED TICKETS")
display(sorted_tickets)


# TASK 3: Priority queue using heapq

queue = []

for ticket in unique_tickets:
    if ticket.status != "Resolved":
        heapq.heappush(queue, (
            -ticket.priority,
            ticket.created_time,
            ticket.number,
            ticket
        ))

print("\nTASK 3: PRIORITY WORK QUEUE")

while queue:
    priority, time, number, ticket = heapq.heappop(queue)

    print(f"Serving {number} | Priority: {-priority} "
          f"| Time: {time} | {ticket.summary}")


# TASK 4: Counter and defaultdict

category_count = Counter(
    ticket.category for ticket in unique_tickets
)

user_count = defaultdict(int)

for ticket in unique_tickets:
    user_count[ticket.user] += 1

print("\nTASK 4: TICKET REPORT")

print("\nTickets per category:")

for category, count in category_count.items():
    print(category, ":", count)

print("\nTickets per user:")

for user, count in user_count.items():
    print(user, ":", count)


# TASK 5: Custom iterator for unresolved tickets

class UnresolvedIterator:

    def __init__(self, tickets):
        self.tickets = tickets
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):

        while self.index < len(self.tickets):

            ticket = self.tickets[self.index]
            self.index += 1

            if ticket.status != "Resolved":
                return ticket

        raise StopIteration


print("\nTASK 5: UNRESOLVED TICKETS")

unresolved = UnresolvedIterator(unique_tickets)
count = 0

for ticket in unresolved:
    print(ticket.number, ticket.user,
          ticket.summary, ticket.status)
    count += 1

print("\nTotal unresolved tickets:", count)
print("Total resolved tickets:", len(unique_tickets) - count)
