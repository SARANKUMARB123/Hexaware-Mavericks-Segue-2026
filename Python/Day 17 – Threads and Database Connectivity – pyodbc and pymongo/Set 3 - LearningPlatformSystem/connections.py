import os
import time
from contextlib import contextmanager
import pyodbc
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

class DatabaseUnavailable(RuntimeError):
    pass

def retry(action):
    for attempt in range(3):
        try:
            return action()
        except (ConnectionFailure, pyodbc.Error) as exc:
            if isinstance(exc, pyodbc.Error):
                state = str(exc.args[0]) if exc.args else ''
                if not (state.startswith('08') or state in ('HYT00','HYT01')):
                    raise DatabaseUnavailable('SQL operation failed; check configuration.') from None
            if attempt == 2:
                raise DatabaseUnavailable('Database unavailable after three attempts.') from None
            print(f'Database retry {attempt+1}/2')
            time.sleep(0.5 * 2**attempt)

@contextmanager
def sql_connection():
    server = os.getenv('SQL_SERVER', 'localhost')
    driver = os.getenv('SQL_DRIVER', 'ODBC Driver 18 for SQL Server')
    conn = pyodbc.connect(f'DRIVER={{{driver}}};SERVER={server};DATABASE=LearningPlatformDB;Trusted_Connection=yes;TrustServerCertificate=yes;', timeout=5)
    try:
        conn.timeout = 5
        yield conn
    finally:
        conn.close()

def mongo_client():
    client = MongoClient(os.getenv('MONGO_URI','mongodb://localhost:27017'), serverSelectionTimeoutMS=3000, connectTimeoutMS=3000, socketTimeoutMS=5000, maxPoolSize=20)
    try:
        retry(lambda: client.admin.command('ping'))
        return client
    except Exception:
        client.close()
        raise
