
from collections import deque
from functools import total_ordering
from typing import Generic, TypeVar


# TASK 2: Product class using total_ordering

@total_ordering
class Product:

    def __init__(self, sku, name, category, stock):
        self.sku = sku
        self.name = name
        self.category = category
        self.stock = stock

    def sort_key(self):
        return (self.category, -self.stock, self.name)

    def __eq__(self, other):
        if not isinstance(other, Product):
            return NotImplemented
        return self.sort_key() == other.sort_key()

    def __lt__(self, other):
        if not isinstance(other, Product):
            return NotImplemented
        return self.sort_key() < other.sort_key()

    def __str__(self):
        return (f"{self.sku} | {self.name:<12} | "
                f"{self.category:<12} | Stock: {self.stock}")


# Supplier class

class Supplier:

    def __init__(self, supplier_id, name):
        self.supplier_id = supplier_id
        self.name = name

    def __str__(self):
        return f"{self.supplier_id} | {self.name}"


# TASK 4: Generic Repository

T = TypeVar("T")


class Repository(Generic[T]):

    def __init__(self):
        self.items: dict[str, T] = {}

    def add(self, key: str, item: T):
        self.items[key] = item

    def get(self, key: str):
        return self.items.get(key)

    def remove(self, key: str):
        return self.items.pop(key, None)

    def get_all(self):
        return list(self.items.values())


# TASK 1: Inventory Management

class Inventory:

    def __init__(self):
        self.repository = Repository[Product]()
        self.products = self.repository.items

        # TASK 3: Recent activity log
        self.activity = deque(maxlen=10)

    def add(self, product):

        if product.sku in self.products:
            print("SKU already exists")
            return

        self.repository.add(product.sku, product)
        self.activity.append(
            f"Added {product.name}: {product.stock} units"
        )
        print(product.name, "added successfully")

    def update(self, sku, quantity):

        product = self.repository.get(sku)

        if product is None:
            print("Product not found")
            return

        if quantity < 0:
            print("Stock cannot be negative")
            return

        old_stock = product.stock
        product.stock = quantity

        self.activity.append(
            f"Updated {product.name}: {old_stock} -> {quantity}"
        )

        print(product.name, "stock updated")

    def remove(self, sku):

        product = self.repository.remove(sku)

        if product is not None:
            self.activity.append(
                f"Removed {product.name}: {product.stock} units"
            )
            print(product.name, "removed successfully")
        else:
            print("Product not found")

    def low_stock(self, limit=10):

        for product in self.products.values():
            if product.stock < limit:
                print(product)

    def display(self):

        for product in self.products.values():
            print(product)

    def sort_products(self):

        return sorted(
            self.products.values(),
            key=lambda p: (p.category, -p.stock, p.name)
        )

    def recent_activity(self):

        for movement in self.activity:
            print(movement)


# Create inventory object

inventory = Inventory()


# Sample product data

products = [
    Product("P101", "Laptop", "Electronics", 25),
    Product("P102", "Mouse", "Electronics", 50),
    Product("P103", "Keyboard", "Electronics", 8),
    Product("P104", "Rice", "Grocery", 40),
    Product("P105", "Sugar", "Grocery", 5),
    Product("P106", "Shirt", "Clothing", 20),
    Product("P107", "Jeans", "Clothing", 7),
    Product("P108", "Monitor", "Electronics", 15),
    Product("P109", "Milk", "Grocery", 12),
    Product("P110", "T-Shirt", "Clothing", 30)
]


# TASK 1: Add, update, remove and low stock

print("\nTASK 1: INVENTORY OPERATIONS")

for product in products:
    inventory.add(product)

inventory.update("P103", 18)
inventory.update("P109", 4)
inventory.remove("P108")

print("\nCurrent Inventory:")
inventory.display()

print("\nLow Stock Products:")
inventory.low_stock()


# TASK 2: Sorting and total_ordering

print("\nTASK 2: SORTED PRODUCTS")

for product in inventory.sort_products():
    print(product)

print("\nTotal Ordering Demonstration:")

p1 = inventory.products["P101"]
p2 = inventory.products["P102"]

print("Laptop < Mouse:", p1 < p2)
print("Laptop > Mouse:", p1 > p2)
print("Laptop >= Mouse:", p1 >= p2)
print("Laptop <= Mouse:", p1 <= p2)


# TASK 3: Recent activity using deque

print("\nTASK 3: LAST 10 STOCK MOVEMENTS")

inventory.recent_activity()


# TASK 4: Generic Repository

print("\nTASK 4: GENERIC REPOSITORY")

product_repo = inventory.repository

supplier_repo = Repository[Supplier]()

supplier_repo.add(
    "S101", Supplier("S101", "ABC Electronics")
)

supplier_repo.add(
    "S102", Supplier("S102", "Fresh Grocery")
)

supplier_repo.add(
    "S103", Supplier("S103", "Fashion Traders")
)

print("\nProduct Lookup:")
print(product_repo.get("P101"))

print("\nSupplier Details:")

for supplier in supplier_repo.get_all():
    print(supplier)


# TASK 5: Integer caching and is vs ==

print("\nTASK 5: INTEGER CACHING")

a = int("100")
b = int("100")

x = int("1000")
y = int("1000")

print("a == b:", a == b)
print("a is b:", a is b)

print("x == y:", x == y)
print("x is y:", x is y)
