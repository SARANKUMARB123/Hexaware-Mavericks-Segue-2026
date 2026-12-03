import csv
from collections import Counter
from contextlib import contextmanager
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

BASE = Path(__file__).resolve().parent
MODES = {'UPI': 'UPI', 'CARD': 'CARD', 'CASH': 'CASH', 'NET_BANKING': 'NET_BANKING'}

class PaymentError(Exception):
    pass
class ValidationError(PaymentError):
    pass
class InvalidAmountError(ValidationError):
    pass
class ReconciliationError(PaymentError):
    pass

@contextmanager
def audit_manager(filename):
    log = (BASE / filename).open('w', encoding='utf-8')
    try:
        yield log
    finally:
        log.close()


def validate_payment(row):
    pid = row['payment_id']
    if not pid or not pid.strip():
        raise ValueError('Payment ID cannot be empty')
    raw = row['amount']
    try:
        amount = Decimal(raw)
        if not amount.is_finite() or amount <= 0:
            raise ValueError('Amount must be positive and finite')
    except (InvalidOperation, ValueError, TypeError) as error:
        raise InvalidAmountError(f'Invalid amount: {raw}') from error
    mode = MODES[row['payment_mode']]
    return {'payment_id': pid.strip(), 'amount': amount, 'payment_mode': mode}


def process_settlements():
    valid, failed, seen = [], [], set()
    with audit_manager('audit.log') as audit:
        with (BASE / 'settlements.csv').open(newline='', encoding='utf-8') as file:
            for number, row in enumerate(csv.DictReader(file), start=2):
                try:
                    payment = validate_payment(row)
                    if payment['payment_id'] in seen:
                        raise ReconciliationError('Duplicate payment ID')
                    seen.add(payment['payment_id'])
                    valid.append(payment)
                    audit.write(f'{datetime.now()} | Row {number} | SUCCESS\n')
                    continue
                except InvalidAmountError as error:
                    failure = error
                except ValidationError as error:
                    failure = error
                except ReconciliationError as error:
                    failure = error
                except PaymentError as error:
                    failure = error
                except ValueError as error:
                    failure = error
                except KeyError as error:
                    failure = error
                kind = type(failure).__name__
                failed.append({'row_number': number, **{key: row.get(key, '') for key in ('payment_id', 'amount', 'payment_mode')}, 'error_type': kind, 'error_message': str(failure)})
                audit.write(f'{datetime.now()} | Row {number} | FAILED | {kind} | {failure}\n')
                if failure.__cause__ is not None:
                    audit.write(f'Original cause: {type(failure.__cause__).__name__}: {failure.__cause__}\n')
    assert audit.closed
    return valid, failed


def write_csv(filename, records, fields):
    with (BASE / filename).open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def generate_report(valid, failed):
    counts = Counter([row['error_type'] for row in failed])
    totals = {mode: sum((row['amount'] for row in valid if row['payment_mode'] == mode), Decimal('0')) for mode in MODES}
    total = len(valid) + len(failed)
    lines = ['DAILY PAYMENT SETTLEMENT REPORT', '='*45, f'Total records: {total}', f'Successful: {len(valid)}', f'Failed: {len(failed)}', f'Success rate: {len(valid)/total*100 if total else 0:.2f}%', '', 'FAILURES PER ERROR TYPE']
    lines.extend([f'{kind}: {count}' for kind, count in counts.items()])
    lines.extend(['', 'TOTAL AMOUNT PER PAYMENT MODE'])
    lines.extend([f'{mode:15}: Rs. {amount:,.2f}' for mode, amount in totals.items()])
    lines.append(f'Grand Total: Rs. {sum(totals.values()):,.2f}')
    report = '\n'.join(lines) + '\n'
    (BASE / 'error_summary.txt').write_text(report, encoding='utf-8')
    print(report)


def main():
    valid, failed = process_settlements()
    fields = ['payment_id', 'amount', 'payment_mode']
    write_csv('valid_payments.csv', valid, fields)
    write_csv('failed_payments.csv', failed, ['row_number'] + fields + ['error_type', 'error_message'])
    generate_report(valid, failed)

if __name__ == '__main__':
    main()
