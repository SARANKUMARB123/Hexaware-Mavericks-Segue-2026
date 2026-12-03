from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo


# Task 1: Due date and overdue days

@dataclass
class Invoice:
    invoice_id: int
    amount: float
    invoice_date: date

    def due_date(self):
        return self.invoice_date + timedelta(days=30)

    def overdue_days(self, today):
        return max(0, (today - self.due_date()).days)


# Task 2: Time-zone conversion

def convert_timezone(timestamp, timezone):
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("Timestamp must be timezone-aware")

    return timestamp.astimezone(ZoneInfo(timezone))


# Task 3: Next working day

def next_working_day(current_date, holidays):
    day = current_date + timedelta(days=1)

    while day.weekday() >= 5 or day in holidays:
        day += timedelta(days=1)

    return day


# Task 4: Optional return type and guard clause

def find_invoice(invoices, invoice_id) -> Invoice | None:
    for invoice in invoices:
        if invoice.invoice_id == invoice_id:
            return invoice

    return None


def invoice_details(invoices, invoice_id):
    invoice = find_invoice(invoices, invoice_id)

    if invoice is None:
        return "Invoice not found"

    return f"Invoice {invoice.invoice_id}: Rs. {invoice.amount}"


# Task 5: Sorting overdue invoices

def sort_overdue(invoices, today):
    overdue = [
        i for i in invoices if i.overdue_days(today) > 0
    ]

    return sorted(
        overdue,
        key=lambda i: (i.overdue_days(today), i.amount),
        reverse=True
    )


# Main program

def main():

    today = date(2026, 12, 3)

    invoices = [
        Invoice(101, 5000, date(2026, 10, 20)),
        Invoice(102, 8000, date(2026, 10, 20)),
        Invoice(103, 3000, date(2026, 11, 3)),
        Invoice(104, 6000, date(2026, 11, 10)),
        Invoice(105, 4000, date(2026, 10, 25))
    ]

    print("=" * 65)
    print("GLOBAL BILLING MANAGEMENT SYSTEM".center(65))
    print("=" * 65)

    print("\nReference Date:", today)

    print("\n1. INVOICE DETAILS")

    print(f"{'ID':<8}{'Amount':<12}{'Due Date':<15}{'Overdue Days'}")
    print("-" * 50)

    for i in invoices:
        print(
            f"{i.invoice_id:<8}"
            f"{i.amount:<12.2f}"
            f"{str(i.due_date()):<15}"
            f"{i.overdue_days(today)}"
        )

    print("\n2. TIME-ZONE CONVERSION")

    timestamp = datetime(
        2026, 12, 3, 20, 0,
        tzinfo=ZoneInfo("UTC")
    )

    for zone in ["UTC", "Asia/Kolkata", "America/New_York"]:
        converted = convert_timezone(timestamp, zone)
        print(f"{zone:<20}: {converted}")

    summer = datetime(
        2026, 7, 1, 12, 0,
        tzinfo=ZoneInfo("UTC")
    )

    print(
        "New York Summer     :",
        convert_timezone(summer, "America/New_York")
    )

    print("\n3. NEXT WORKING DAY")

    friday = date(2026, 12, 4)
    holidays = [date(2026, 12, 7)]

    print("Current Date:", friday)
    print("Without Holiday:", next_working_day(friday, []))
    print("With Holiday:", next_working_day(friday, holidays))

    print("\n4. INVOICE SEARCH")

    print(invoice_details(invoices, 101))
    print(invoice_details(invoices, 999))

    print("\n5. SORTED OVERDUE INVOICES")

    print(f"{'ID':<8}{'Overdue Days':<18}{'Amount'}")
    print("-" * 40)

    for i in sort_overdue(invoices, today):
        print(
            f"{i.invoice_id:<8}"
            f"{i.overdue_days(today):<18}"
            f"{i.amount:.2f}"
        )

    print("\n6. BOUNDARY CASES")

    leap_invoice = Invoice(106, 1000, date(2024, 1, 30))

    print("Leap Year Due Date:", leap_invoice.due_date())
    print("Invoice Due Today:", invoices[2].overdue_days(today))
    print("Future Due Date:", invoices[3].overdue_days(today))

    try:
        convert_timezone(datetime(2026, 12, 3), "UTC")
    except ValueError as error:
        print("Naive Datetime Error:", error)

    print("\nProgram completed successfully!")


if __name__ == "__main__":
    main()