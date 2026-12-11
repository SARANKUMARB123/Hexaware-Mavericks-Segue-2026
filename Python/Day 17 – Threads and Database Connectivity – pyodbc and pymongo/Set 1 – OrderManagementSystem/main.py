import threading
from concurrent.futures import ThreadPoolExecutor
import pyodbc
from db_connection import get_connection
from order_dao import OrderDAO

dao = OrderDAO()

def task1():
    print('\nTASK 1: CRUD')
    oid = dao.create('Arun', 1, 2)
    print('Created:', oid, 'Retrieved:', dao.get_by_id(oid))
    assert dao.update_status(oid, 'REVIEWED')
    print('Updated:', dao.get_by_id(oid).status)
    print('List:', dao.list())
    assert dao.delete(oid)
    assert dao.get_by_id(oid) is None
    print('Deletion verified: True')

def task2():
    print('\nTASK 2: ROLLBACK')
    print('Successful order:', dao.place_order('Priya', 2, 2))
    before = (dao.get_stock(5), dao.count_orders())
    print('Before (stock, orders):', before)
    try:
        dao.place_order('Failed Customer', 5, before[0]+1)
    except pyodbc.Error as exc:
        if 'Insufficient stock' not in str(exc):
            raise
        print('Expected error:', exc)
    else:
        raise AssertionError('Expected insufficient stock error')
    after = (dao.get_stock(5), dao.count_orders())
    print('After (stock, orders):', after)
    assert before == after
    print('Rollback verified: True')

def task3():
    print('\nTASK 3: SQL INJECTION (local sample data only)')
    for name, product in [('Alice',2),('Bob',3),('Charlie',2)]:
        dao.place_order(name, product, 1)
    value = "' OR 1=1 --"
    with get_connection() as conn:
        cursor = conn.cursor()
        unsafe = f"SELECT order_id,customer_name FROM dbo.Orders WHERE customer_name='{value}'"
        print('Unsafe SQL:', unsafe)
        rows = cursor.execute(unsafe).fetchall()
        print('Unsafe rows:', len(rows), rows)
        safe = cursor.execute('SELECT order_id,customer_name FROM dbo.Orders WHERE customer_name=?', value).fetchall()
        print('Safe rows:', len(safe))
        assert len(rows)>0 and not safe
        print('Injection prevented: True')

def task4():
    print('\nTASK 4: FETCH METHODS')
    query = 'SELECT * FROM dbo.vw_order_summary ORDER BY order_id'
    with get_connection() as conn:
        c = conn.cursor()
        print('fetchone:', c.execute(query).fetchone())
        print('fetchmany(2):', c.execute(query).fetchmany(2))
        rows = c.execute(query).fetchall()
        print('fetchall:', rows)
        print('Total records:', len(rows))
        del rows
        c.execute(query)
        while batch := c.fetchmany(2):
            print('Batch size:', len(batch))
    print('Python row storage: O(1), O(batch size), O(total rows), respectively.')

def worker(n):
    oid = dao.place_order(f'Customer_{n}', 1, 1)
    return threading.current_thread().name, n, oid

def task5():
    print('\nTASK 5: CONCURRENT ORDERS')
    stock, count = dao.get_stock(1), dao.count_orders()
    successes = 0
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(worker, n) for n in range(1,21)]
        for f in futures:
            try:
                print('SUCCESS:', f.result())
                successes += 1
            except pyodbc.Error as exc:
                print('FAILED:', exc)
    print('Requests: 20; Successful:', successes, '; Failed:', 20-successes)
    print('Stock before:', stock, 'Stock after:', dao.get_stock(1))
    assert stock-dao.get_stock(1)==successes
    assert dao.count_orders()-count==successes
    assert successes==20
    print('Inventory consistency: True')
    print('Each operation owns a separate connection and transaction.')

if __name__ == '__main__':
    for task in (task1,task2,task3,task4,task5):
        task()
    print('\nALL FIVE TASKS COMPLETED SUCCESSFULLY')
