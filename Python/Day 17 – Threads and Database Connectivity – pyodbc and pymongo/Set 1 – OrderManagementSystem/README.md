# Order Management System — Day 17

## Setup (Windows / PyCharm)
1. Extract the ZIP and open this folder in PyCharm. Select your existing Python 3.13 virtual environment or another supported interpreter.
2. In the terminal run `python -m pip install -r requirements.txt` (avoids launching the standalone pip executable).
3. Open SSMS, connect to the Database Engine, and execute database.sql in a New Query window. WARNING: this resets the dedicated OrderServiceDB practice tables. Do not run on valuable data.
4. In SSMS copy the actual connected server name from Object Explorer or the connection dialog. The previous localhost\\SQLEXPRESS connection failed; this package defaults to localhost, which is only a guess. Set the actual name in db_connection.py or in the same PowerShell terminal: `$env:ORDER_SQL_SERVER = 'YOUR_ACTUAL_SERVER_NAME'`. If SSMS cannot connect, check `Get-Service -Name 'MSSQL*' -ErrorAction SilentlyContinue`. Start the correct installed service if authorized. SSMS alone is not a database engine.
5. Run `python -c "import pyodbc; print(pyodbc.drivers())"`. Driver 18 is assumed; set ORDER_ODBC_DRIVER if needed. Windows authentication and a trusted local development server are assumed. TrustServerCertificate is for local development only.
6. Run `python db_connection.py`.
7. Run `python -u main.py 2>&1 | Tee-Object -FilePath console_evidence.txt` to generate actual evidence. Run only once per fresh database. If repeating, reset sample data with database.sql first.
8. Execute verify_results.sql in SSMS. Expected final count: 24 orders, 0 failed customer orders, 20 concurrent orders. Final stock: laptop 30, mouse 96, keyboard 29, monitor 10, headphones 5.

## Deliverables
- database.sql: schema, seed data, view and procedure.
- db_connection.py: connection context manager.
- order_dao.py: parameterised CRUD and procedure call.
- main.py: all five demonstrations.
- verify_results.sql: independent database verification.
- requirements.txt: dependency.
- written_explanation.md: assignment discussion.
- expected_console_evidence.txt: illustrative output, NOT actual evidence.
- console_evidence.txt: placeholder to be replaced by the actual run.

## Limitations
Python syntax was checked, but SQL Server integration was not executed in the packaging environment. Your local server name is unknown. Actual console evidence requires a successful local run. The pending/reviewed states are used for CRUD without reserving stock; placed orders are created through the procedure. Deleting placed orders is intentionally prohibited. The demo assumes exclusive use of the practice database during verification.
