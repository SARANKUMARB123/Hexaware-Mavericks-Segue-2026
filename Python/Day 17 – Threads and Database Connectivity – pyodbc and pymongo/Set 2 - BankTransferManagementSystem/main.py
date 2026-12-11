import argparse
from concurrency_demo import race_demo, timing_demo

def database_demo():
    from transfer_service import TransferService, TransferError
    from queue_demo import queue_demo
    from concurrent.futures import ThreadPoolExecutor
    service = TransferService()
    initial = service.balances()
    print('Initial:', initial)
    print('Direct transfer:', service.transfer(1,2,100))
    before = service.balances()
    for label, method, dest, amount in [
        ('Direct missing destination',service.transfer,999,50),
        ('Direct insufficient funds',service.transfer,2,before[1]+1),
        ('Procedure missing destination',service.transfer_procedure,999,50),
        ('Procedure insufficient funds',service.transfer_procedure,2,before[1]+1)]:
        try:
            method(1,dest,amount)
        except TransferError as exc:
            print(label, ':', exc)
        else:
            raise AssertionError('Expected failure')
        after=service.balances()
        print('Before:', before, 'After:', after, 'Rollback verified:', before==after)
        assert before==after
    print('Procedure OUTPUT status:',service.transfer_procedure(1,2,100))
    before=service.balances()
    with ThreadPoolExecutor(max_workers=5) as pool:
        results=list(pool.map(lambda _: service.transfer(1,2,10),range(20)))
    after=service.balances()
    assert len(results)==20 and before[1]-after[1]==200 and after[2]-before[2]==200
    print('Parallel database transfers:',len(results))
    queue_demo(service)
    final=service.balances()
    assert sum(initial.values())==sum(final.values())
    print('Final:',final)
    print('All database checks passed')

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--local-only',action='store_true')
    parser.add_argument('--db-only',action='store_true')
    args=parser.parse_args()
    if args.local_only and args.db_only: parser.error('Choose only one mode')
    if not args.db_only:
        race_demo(); timing_demo()
    if not args.local_only:
        database_demo()
