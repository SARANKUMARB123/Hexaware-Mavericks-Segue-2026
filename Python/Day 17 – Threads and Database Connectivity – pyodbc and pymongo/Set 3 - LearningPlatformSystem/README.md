# Learning Platform System
1. Open this folder in PyCharm using Python 3.13.
2. Run `python -m pip install -r requirements.txt`.
3. Start SQL Server Database Engine and MongoDB Community Server (or use an authorized MongoDB deployment). SSMS and Compass alone are clients.
4. Execute database.sql in SSMS. It resets the dedicated assignment tables.
5. Find the actual server name using `SELECT SERVERPROPERTY('ServerName');` in SSMS. In PyCharm PowerShell set `$env:SQL_SERVER = 'YOUR_SERVER_NAME'`. Default is localhost; Windows authentication and ODBC Driver 18 are assumed. Set SQL_DRIVER if needed.
6. MongoDB defaults to mongodb://localhost:27017. Configure MONGO_URI privately in the environment for authenticated deployments; never commit or print credentials.
7. Run `python -u main.py 2>&1 | Tee-Object -FilePath console_evidence.txt`.
8. Run `python -m unittest test_retry -v` for simulated retry tests without servers.
9. Run verify_results.sql in SSMS if desired.

The MongoDB database is learning_platform_assignment. Fixed seed IDs prevent duplicate seed records. TTL is 24 hours; deletion is asynchronous. Use only practice databases. Timing CSV is generated on your machine; concurrency may be slower on localhost. Expected output is illustrative, not actual integration evidence. SQL and MongoDB integration have not been run here.
