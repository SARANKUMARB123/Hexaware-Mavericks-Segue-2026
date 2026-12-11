import csv
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from uuid import uuid4
from pymongo.errors import PyMongoError, DuplicateKeyError
import pyodbc
from connections import mongo_client, DatabaseUnavailable
from feedback_repository import FeedbackRepository
from learner_dao import LearnerDAO, LearningService

def main():
    with mongo_client() as client:
        repo = FeedbackRepository(client)
        repo.seed()
        print('TASK 1: Feedback CRUD')
        fid = repo.create({'learner_id':1,'rating':5,'comment':'Demo'})
        print('Inserted:',fid)
        print('Filtered projection:',repo.find(1))
        print('Updated:',repo.update(fid,'Updated demo'))
        print('Deleted:',repo.delete(fid))
        print('TASK 2: Combined SQL and MongoDB')
        print(LearningService(LearnerDAO(),repo).learner_summary(1))
        print('TASK 3: Activity indexes')
        repo.create_indexes()
        event = str(uuid4())
        repo.log_activity(event,1)
        try:
            repo.log_activity(event,1)
        except DuplicateKeyError:
            print('Duplicate event rejected')
        print('Indexes:',repo.activity.index_information())
        print('TASK 4: Feedback for 50 learners')
        ids = list(range(1,51))
        repo.find(1)
        timings = []
        for _ in range(3):
            start = time.perf_counter()
            serial = [repo.find(i) for i in ids]
            s = time.perf_counter()-start
            start = time.perf_counter()
            with ThreadPoolExecutor(max_workers=10) as pool:
                parallel = list(pool.map(repo.find,ids))
            t = time.perf_counter()-start
            assert serial == parallel
            timings.append((s,t))
        s = median(x[0] for x in timings)
        t = median(x[1] for x in timings)
        print(f'Sequential: {s:.6f}s; concurrent: {t:.6f}s; speedup: {s/t:.2f}x')
        print('Results matched:',len(serial))
        with Path(__file__).with_name('timing_table.csv').open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['trial','sequential_seconds','concurrent_seconds','speedup'])
            for i,(a,b) in enumerate(timings,1):
                writer.writerow([i,a,b,a/b])
            writer.writerow(['median',s,t,s/t])
        print('TASK 5: Retry and timeout handling enabled')
        print('ALL FIVE TASKS COMPLETED')

if __name__ == '__main__':
    try:
        main()
    except DatabaseUnavailable as exc:
        print(exc)
        raise SystemExit(1) from None
    except (PyMongoError,pyodbc.Error,ValueError):
        print('Database operation failed. Check services and credentials. Sensitive details omitted.')
        raise SystemExit(1) from None
