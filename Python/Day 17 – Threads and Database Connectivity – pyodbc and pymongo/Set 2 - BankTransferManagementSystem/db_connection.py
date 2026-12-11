import os
from contextlib import contextmanager
import pyodbc

SERVER = os.getenv('BANK_SQL_SERVER', 'localhost')
DRIVER = os.getenv('BANK_ODBC_DRIVER', 'ODBC Driver 18 for SQL Server')

@contextmanager
def get_connection(autocommit=False):
    conn = pyodbc.connect(f'DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE=BankTransferLab;Trusted_Connection=yes;TrustServerCertificate=yes;', autocommit=autocommit, timeout=5)
    try:
        yield conn
        if not autocommit:
            conn.commit()
    except Exception:
        if not autocommit:
            conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    with get_connection() as conn:
        print('Connected:', conn.cursor().execute('SELECT DB_NAME()').fetchone()[0])
