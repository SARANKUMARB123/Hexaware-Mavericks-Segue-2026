import csv
from pathlib import Path
BASE = Path(__file__).resolve().parent
modes = ['UPI', 'CARD', 'CASH', 'NET_BANKING']
with (BASE / 'settlements.csv').open('w', newline='', encoding='utf-8') as file:
    writer = csv.writer(file)
    writer.writerow(['payment_id', 'amount', 'payment_mode'])
    for i in range(1, 201):
        pid, amount, mode = f'P{i:03d}', i * 100, modes[(i-1)%4]
        if i % 50 == 0: amount = -500
        elif i % 40 == 0: amount = 'invalid'
        elif i % 30 == 0: mode = 'UNKNOWN'
        elif i % 25 == 0: pid = ''
        elif i == 199: pid = 'P001'
        writer.writerow([pid, amount, mode])
print('Generated 200 records.')
