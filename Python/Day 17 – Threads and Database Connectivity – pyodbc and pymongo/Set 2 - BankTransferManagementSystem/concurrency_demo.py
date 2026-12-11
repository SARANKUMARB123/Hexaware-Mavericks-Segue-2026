from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from threading import Barrier, Lock
from time import sleep, perf_counter
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def race_demo():
    workers = 10
    balance = 1000
    barrier = Barrier(workers)
    def unsafe(_):
        nonlocal balance
        snapshot = balance
        barrier.wait()  # force all threads to read the same old balance
        balance = snapshot - 10
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(unsafe, range(workers)))
    print('Unsafe balance:', balance, '| Expected:', 900)
    assert balance == 990
    balance = 1000
    lock = Lock()
    def safe(_):
        nonlocal balance
        with lock:
            balance -= 10
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(safe, range(workers)))
    print('Locked balance:', balance, '| Expected:', 900)
    assert balance == 900

def io_work(_):
    sleep(0.15)
    return 1

def cpu_work(n):
    return sum(i*i % 97 for i in range(n))

def timing_demo():
    rows = []
    for label, fn, args in [('I/O simulation', io_work, [0]*8), ('CPU Python', cpu_work, [1500000]*8)]:
        for mode, executor in [('Sequential', None), ('Threads', ThreadPoolExecutor), ('Processes', ProcessPoolExecutor)]:
            start = perf_counter()
            if executor is None:
                results = list(map(fn,args))
            else:
                with executor(max_workers=4) as pool:
                    results = list(pool.map(fn,args))
            elapsed = perf_counter()-start
            if mode == 'Sequential':
                baseline, expected = elapsed, results
            assert results == expected
            rows.append((label, mode, round(elapsed,6), round(baseline/elapsed,3)))
    with (ROOT/'timing_table.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(['Workload','Mode','Seconds','Speedup']); writer.writerows(rows)
    for row in rows: print(*row, sep=' | ')

if __name__ == '__main__':
    race_demo()
    timing_demo()
