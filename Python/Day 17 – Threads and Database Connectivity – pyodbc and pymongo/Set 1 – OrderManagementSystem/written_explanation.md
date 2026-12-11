# Assignment explanation

## Task 1 — DAO and transactions
OrderDAO separates database access from application logic. All user values in CRUD and stored procedure calls are bound using question-mark placeholders. The context manager commits on success, rolls back on exceptions and closes the connection. Pending and reviewed orders are drafts; they do not reserve inventory. Only placed orders can progress to shipped and delivered.

## Task 2 — Stored procedure and rollback
The procedure is called using the ODBC CALL escape syntax. It runs in the caller's manual-commit transaction, locks the product row, inserts an order and conditionally deducts stock. Insufficient stock raises error 50003. XACT_ABORT and the Python rollback prevent the failed insertion from persisting. Comparing stock and order counts before and after verifies rollback. Identity gaps after rollback are normal.

## Task 3 — SQL injection
A deliberately vulnerable read-only string-formatted query against synthetic local data demonstrates how input can alter SQL logic. The parameterised version treats the same input as a literal customer name. Expected counts are four and zero. Never use the vulnerable pattern in application code.

## Task 4 — Fetch methods
| Method | Python row storage | Use |
|---|---|---|
| fetchone | O(1) | Single row or streaming |
| fetchmany(k) | O(k) | Batch processing |
| fetchall | O(n) | Small result sets |
These bounds assume previous rows are discarded; ODBC driver buffering and Python object overhead may add memory. Each example re-executes the view query to start from the beginning.

## Task 5 — Concurrent orders
ThreadPoolExecutor submits twenty tasks to five workers. Each active task opens its own connection and cursor, so commits and rollbacks do not interfere. pyodbc connections should not be shared simultaneously across threads. The SQL update lock and conditional stock deduction serialize competing updates and prevent overselling. The expected result is twenty successes and a reduction in laptop stock from fifty to thirty. Connection pooling may reuse physical connections sequentially without sharing an active transaction.

## Conclusion
The design demonstrates CRUD, transaction rollback, parameter binding, bounded retrieval and concurrent order processing. Actual integration results must be captured from SQL Server; expected evidence is not a substitute for a real execution log.
