# Electricity Billing System

print("========== ELECTRICITY BILLING SYSTEM ==========")

# Consumer Category
category = input("Enter Consumer Category (domestic/commercial/industrial): ").lower()

# Match Case for Fixed Charges
match category:
    case "domestic":
        fixed_charge = 50
    case "commercial":
        fixed_charge = 100
    case "industrial":
        fixed_charge = 200
    case _:
        print("Invalid Consumer Category!")
        exit()

# User Reading
reading = input("Enter Units Consumed: ")

try:
    units: float = float(reading)

    if units < 0:
        print("Invalid Reading! Units cannot be negative.")
        exit()

except ValueError:
    print("Invalid Reading!")
    exit()

# Slab Calculation using if-elif
if units <= 100:
    energy_charge = units * 2

elif units <= 200:
    energy_charge = (100 * 2) + ((units - 100) * 3)

elif units <= 400:
    energy_charge = (100 * 2) + (100 * 3) + ((units - 200) * 5)

else:
    energy_charge = (100 * 2) + (100 * 3) + (200 * 5) + ((units - 400) * 7)

subtotal = energy_charge + fixed_charge

late_payment = input("Late Payment? (yes/no): ").lower()
online_payment = input("Online Payment? (yes/no): ").lower()

surcharge = 0
rebate = 0

if late_payment == "yes":
    surcharge = subtotal * 0.10

if online_payment == "yes":
    rebate = subtotal * 0.05

# Operator precedence:
# Multiplication (*) happens before Addition (+) and Subtraction (-)
total_bill = subtotal + surcharge - rebate

print("\n========== ELECTRICITY BILL ==========")
print(f"{'Consumer Category':<25}: {category.capitalize()}")
print(f"{'Units Consumed':<25}: {units:.2f}")
print(f"{'Energy Charge':<25}: ₹{energy_charge:.2f}")
print(f"{'Fixed Charge':<25}: ₹{fixed_charge:.2f}")
print(f"{'Late Surcharge':<25}: ₹{surcharge:.2f}")
print(f"{'Online Rebate':<25}: ₹{rebate:.2f}")
print("-" * 40)
print(f"{'TOTAL BILL':<25}: ₹{total_bill:.2f}")

# --------------------------------------------
# FOR LOOP (12-Month Consumption Statement)
# --------------------------------------------

print("\n========== 12 MONTH CONSUMPTION ==========")

monthly_units = [120, 150, 180, 220, 250, 300,
                 350, 280, 260, 240, 200, 175]

for month in range(12):
    print(f"Month {month+1:<2} : {monthly_units[month]} Units")

# --------------------------------------------
# WHILE LOOP
# --------------------------------------------

print("\nEnter Meter Readings ('q' to quit)")

while True:

    value = input("Reading : ")

    if value.lower() == 'q':
        print("Reading Entry Closed.")
        break

    try:
        value = float(value)

        if value < 0:
            print("Invalid Reading!")

        else:
            print(f"Reading Accepted : {value:.2f}")

    except ValueError:
        print("Invalid Reading!")