import os
from contextlib import contextmanager
import pyodbc

SERVER = os.getenv('ORDER_SQL_SERVER', 'localhost')
DATABASE = 'OrderServiceDB'
DRIVER = os.getenv('ORDER_ODBC_DRIVER', 'ODBC Driver 18 for SQL Server')

@contextmanager
def get_connection():
    conn = pyodbc.connect(f'DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;TrustServerCertificate=yes;', autocommit=False, timeout=5)
    try:
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    with get_connection() as conn:
        print('Database connected successfully:', conn.cursor().execute('SELECT DB_NAME()').fetchone()[0])
