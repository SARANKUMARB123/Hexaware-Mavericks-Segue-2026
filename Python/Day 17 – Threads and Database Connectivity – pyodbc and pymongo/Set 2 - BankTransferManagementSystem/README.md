# Bank Transfer Management System
Python 3.13 (standard GIL-enabled CPython), PyCharm, SQL Server and pyodbc.

## Quick start
1. Extract ZIP and open folder in PyCharm. Select your existing Python interpreter or create a virtual environment.
2. In PyCharm terminal run `python -m pip install -r requirements.txt`.
3. Connect to SSMS, run `database.sql` in New Query. WARNING: resets Accounts in the dedicated BankTransferLab database; never run against production data.
4. Copy the exact server name from the working SSMS connection. In PowerShell set `$env:BANK_SQL_SERVER = 'YOUR_ACTUAL_SERVER_NAME'` (replace placeholder). Alternatively edit SERVER default in db_connection.py for PyCharm Run. Driver 18 and Windows authentication are assumed; change driver if necessary. TrustServerCertificate is for local lab only.
5. Run `python db_connection.py`. If error 08001 persists, check the actual instance name and running SQL Server service. SSMS alone is not a database engine.
6. Run `python -u main.py 2>&1 | Tee-Object -FilePath console_evidence.txt` to execute all tasks and save actual evidence. Run from project folder. Reset database before repeating for identical balances.
7. Execute verify_results.sql in SSMS. Fresh run final balances: 9400, 5600, 2000; total 17000.

## Without SQL Server
`python main.py --local-only` runs tasks 1 and 2 independently and writes timing_table.csv. `python main.py --db-only` runs tasks 3–5 after database setup. Windows process spawning requires the main guard already included.

## Deliverables
- concurrency_demo.py: deterministic lost update, lock and measured timing experiment.
- db_connection.py, transfer_service.py: transaction context and OUTPUT status handling.
- queue_demo.py: four producers, one consumer, 20 requests.
- main.py: all demonstrations, assertions and parallel database transfers.
- database.sql, verify_results.sql: schema, procedure, verification.
- timing_table.csv and local_console_evidence.txt: actual measurements from the build environment, not your laptop; rerun locally for your own measurements.
- expected_rollback_evidence.txt: illustrative SQL results, not executed evidence.
- console_evidence.txt: placeholder to replace with actual local output.
- written_explanation.md: task explanations.
