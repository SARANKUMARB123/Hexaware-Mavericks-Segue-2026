DAILY PAYMENT SETTLEMENT SYSTEM
Run: python generate_input.py
Then: python payment_settlement.py
No third-party libraries required. Designed for Python 3.13.
The included input is synthetic and includes a duplicate ID to test ReconciliationError.
Specific child exceptions precede parent exceptions. InvalidAmountError chains the original cause using raise ... from ... . The custom context manager closes the audit log even on exceptions. Totals include valid payments only.

ANTI-PATTERN CORRECTIONS
No supplied snippet was attached, so these are representative examples.
1. Bare except:
   Before: except: print('Error')
   After: except ValueError as error: print(error)
   Catch only expected exceptions rather than hiding interrupts or programming errors.
2. Swallowing exceptions:
   Before: except ValueError: pass
   After: except ValueError as error: audit.write(f'{error}\n')
   In the actual program, each rejected record is also saved to failed_payments.csv and counted. Unexpected file or programming failures propagate rather than being silently ignored.
