from typing import Final, Protocol
from io import StringIO
from timeit import timeit


# Task 4: Constant using Final

TAX_RATE: Final[float] = 0.18


# Task 3: InvoiceLine Class

class InvoiceLine:

    def __init__(self, name, quantity, price):
        self.name = name
        self.quantity = quantity
        self.price = price

    def total(self):
        return self.quantity * self.price

    def __str__(self):
        return (
            f"{self.name:<20}"
            f"{self.quantity:>5}"
            f"  ₹{self.price:>12,.2f}"
            f"  ₹{self.total():>12,.2f}"
        )

    def __repr__(self):
        return (
            f"InvoiceLine({self.name!r}, "
            f"{self.quantity}, {self.price})"
        )


# Invoice Class

class Invoice:

    def __init__(self, invoice_id, items):
        self.invoice_id = invoice_id
        self.items = items

    def subtotal(self):
        return sum(item.total() for item in self.items)

    def tax(self):
        return self.subtotal() * TAX_RATE

    def grand_total(self):
        return self.subtotal() + self.tax()

    # Task 1: Using +=

    def build_using_plus(self):
        result = ""

        for item in self.items:
            result += str(item) + "\n"

        return result

    # Using join()

    def build_using_join(self):
        return "".join(
            str(item) + "\n" for item in self.items
        )

    # Using StringIO

    def build_using_stringio(self):
        result = StringIO()

        for item in self.items:
            result.write(str(item) + "\n")

        return result.getvalue()

    # Task 2: Triple-quoted template

    def __str__(self):
        return f"""
=====================================================
                  FINANCE INVOICE
=====================================================
Invoice ID: {self.invoice_id}
-----------------------------------------------------
{'Product':<20}{'Qty':>5}{'Price':>15}{'Amount':>15}
-----------------------------------------------------
{self.build_using_join()}-----------------------------------------------------
Subtotal:                              ₹{self.subtotal():>12,.2f}
Tax (18%):                             ₹{self.tax():>12,.2f}
Grand Total:                           ₹{self.grand_total():>12,.2f}
=====================================================
              Thank you for your purchase!
=====================================================
"""

    def __repr__(self):
        return (
            f"Invoice({self.invoice_id!r}, "
            f"{self.items!r})"
        )

    def print_details(self):
        print(self)


# Task 5: Printable Protocol

class Printable(Protocol):

    def print_details(self) -> None:
        ...


# Unrelated Class

class Receipt:

    def __init__(self, receipt_id, amount):
        self.receipt_id = receipt_id
        self.amount = amount

    def print_details(self):
        print(f"Receipt ID: {self.receipt_id}")
        print(f"Paid Amount: ₹{self.amount:,.2f}")


def print_document(document: Printable):
    document.print_details()


# Main Program

# Create 1,000 invoice line items

items = [
    InvoiceLine(f"Product {i}", 2, 150.00)
    for i in range(1, 1001)
]

large_invoice = Invoice("INV1001", items)


# Measure Execution Time

print("----- PERFORMANCE COMPARISON -----")

methods = [
    ("Using +=", large_invoice.build_using_plus),
    ("Using join()", large_invoice.build_using_join),
    ("Using StringIO", large_invoice.build_using_stringio)
]

for name, method in methods:
    elapsed = timeit(method, number=100) / 100
    print(f"{name:<20}: {elapsed * 1000:.4f} ms")


# Verify all methods produce identical results

assert (
    large_invoice.build_using_plus()
    == large_invoice.build_using_join()
    == large_invoice.build_using_stringio()
)

print("All methods produce identical results.")


# Sample Invoice

sample_items = [
    InvoiceLine("Laptop", 2, 45000),
    InvoiceLine("Mouse", 3, 500),
    InvoiceLine("Keyboard", 2, 1200)
]

invoice = Invoice("INV1002", sample_items)

print_document(invoice)


# Demonstrate __str__ and __repr__

print("----- SPECIAL METHODS -----")

print("str():", str(sample_items[0]))
print("repr():", repr(sample_items[0]))
print("Invoice repr():", repr(invoice))


# Demonstrate Protocol

print("\n----- PRINTABLE PROTOCOL -----")

receipt = Receipt("REC101", invoice.grand_total())

print_document(receipt)


# Demonstrate Final constant

print("\nTax Rate:", TAX_RATE)

# Uncomment to test using mypy:
# TAX_RATE = 0.20