from collections import defaultdict
from itertools import groupby, chain, islice
from functools import reduce
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean
import tracemalloc
import time

BASE = Path(__file__).resolve().parent

def read_logs(path, malformed):
    with open(path, encoding='utf-8') as file:
        for number, line in enumerate(file, 1):
            try:
                stamp, level, service, response = line.strip().split('|')
                stamp = datetime.fromisoformat(stamp)
                response = int(response)
                if response < 0 or level not in {'INFO', 'WARN', 'ERROR'} or not service:
                    raise ValueError('Invalid level, service or response time')
                yield stamp, level, service, response
            except ValueError as exc:
                malformed.append((number, str(exc)))


def analyse(path):
    malformed = []
    records = list(read_logs(path, malformed))
    # Chain two contiguous batches, preserving original file order.
    midpoint = len(records) // 2
    errors = list(chain(
        (r for r in islice(records, 0, midpoint) if r[1] == 'ERROR'),
        (r for r in islice(records, midpoint, None) if r[1] == 'ERROR')
    ))
    hour = lambda r: r[0].replace(minute=0, second=0, microsecond=0)
    hourly = {h: sum(1 for _ in group) for h, group in
              groupby(sorted(errors, key=hour), key=hour)}
    print('Errors per hour:', hourly)
    print('First 10 errors:', list(islice(errors, 10)))
    by_service = defaultdict(list)
    timings = defaultdict(list)
    for record in records:
        timings[record[2]].append(record[3])
        if record[1] == 'ERROR':
            by_service[record[2]].append(record)
    print('Errors per service:', {k: len(v) for k, v in by_service.items()})
    print('Average response (ms):', {k: mean(v) for k, v in timings.items()})
    values = [r[3] for r in records]
    reduced = reduce(lambda a, b: a if a >= b else b, values) if values else None
    builtin = max(values, default=None)
    assert reduced == builtin
    print('Maximum response (reduce / max):', reduced, builtin)
    print('Malformed lines:', malformed)


def comprehension(path):
    return [r[3] for r in read_logs(path, []) if r[1] == 'ERROR']


def explicit_loop(path):
    result = []
    for r in read_logs(path, []):
        if r[1] == 'ERROR':
            result.append(r[3])
    return result


def benchmark():
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'large.log'
        with path.open('w', encoding='utf-8') as f:
            for i in range(100_000):
                f.write(f'2026-12-04T09:00:00|{"ERROR" if i % 3 == 0 else "INFO"}|api|{i % 1000}\n')
        results = []
        for fn in (comprehension, explicit_loop):
            tracemalloc.start()
            start = time.perf_counter()
            values = fn(path)
            elapsed = time.perf_counter() - start
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            results.append((fn.__name__, len(values), elapsed, peak))
            del values
        assert comprehension(path) == explicit_loop(path)
        return results

if __name__ == '__main__':
    analyse(BASE / 'sample.log')
    for name, count, seconds, peak in benchmark():
        print(f'{name}: {count} errors, {seconds:.3f} s, {peak / 1024:.2f} KiB peak')
