from queue import Queue
from threading import Thread, Lock
from transfer_service import TransferService

def queue_demo(service):
    requests = Queue(maxsize=5)
    results = []
    lock = Lock()
    def producer(number):
        for i in range(5):
            requests.put((f'P{number}-{i}', 1, 2, 10))
    def worker():
        while True:
            item = requests.get()
            try:
                if item is None:
                    return
                name, source, dest, amount = item
                try:
                    service.transfer(source, dest, amount)
                    result = (name, True, 'SUCCESS')
                except Exception as exc:
                    result = (name, False, str(exc))
                with lock:
                    results.append(result)
            finally:
                requests.task_done()
    before = service.balances()
    consumer = Thread(target=worker)
    consumer.start()
    producers = [Thread(target=producer,args=(i,)) for i in range(4)]
    for p in producers: p.start()
    for p in producers: p.join()
    requests.put(None)
    requests.join()
    consumer.join()
    for result in results: print(result)
    after = service.balances()
    assert len(results)==20 and all(r[1] for r in results)
    assert before[1]-after[1]==200 and after[2]-before[2]==200
    assert sum(before.values())==sum(after.values())
    print('Queue: 20 successful transfers; total conserved:', sum(after.values()))
