USE BankAuditDB;
GO
SET NOCOUNT ON;
PRINT 'Test 1: Transaction insert, update and delete';
INSERT dbo.account_transaction VALUES (1,101,200),(2,102,-50);
UPDATE dbo.account_transaction SET amount=amount+10 WHERE transaction_id IN (1,2);
DELETE dbo.account_transaction WHERE transaction_id=2;
SELECT * FROM dbo.transaction_audit ORDER BY audit_id;
-- Expected: 2 INSERT, 2 UPDATE, 1 DELETE audit rows.
SELECT action_type,COUNT(*) AS total FROM dbo.transaction_audit GROUP BY action_type;
GO
PRINT 'Test 2: Five-account batch with one invalid balance';
SELECT * FROM dbo.vw_accounts ORDER BY account_id;
BEGIN TRY
    UPDATE dbo.vw_accounts SET balance=balance-200
    WHERE account_id IN (101,102,103,104,105);
    PRINT 'FAIL: invalid batch accepted';
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS error_number,ERROR_MESSAGE() AS error_message;
END CATCH;
SELECT * FROM dbo.vw_accounts ORDER BY account_id;
SELECT CASE WHEN COUNT(*)=5 THEN 'PASS' ELSE 'FAIL' END AS unchanged_accounts
FROM dbo.accounts WHERE (account_id=101 AND balance=1000)
 OR (account_id=102 AND balance=800) OR (account_id=103 AND balance=600)
 OR (account_id=104 AND balance=400) OR (account_id=105 AND balance=100);
SELECT COUNT(*) AS balance_audit_rows_after_rejection FROM dbo.balance_audit;
-- Expected: error 50004, all five balances unchanged, zero balance audit rows.
GO
PRINT 'Test 3: Valid five-account batch';
UPDATE dbo.vw_accounts SET balance=balance-50;
SELECT * FROM dbo.vw_accounts ORDER BY account_id;
SELECT * FROM dbo.balance_audit ORDER BY audit_id;
-- Expected balances: 950,750,550,350,50; five audit rows.
GO
PRINT 'Test 4: Ledger rejects audit modification';
BEGIN TRY
    EXEC sys.sp_executesql N'UPDATE dbo.transaction_audit SET new_amount=0 WHERE audit_id=1';
    PRINT 'FAIL: audit update accepted';
END TRY
BEGIN CATCH
    SELECT ERROR_MESSAGE() AS ledger_protection;
END CATCH;
GO
PRINT 'Test 5: Bounded recursive trigger';
-- Only changes a database-level option in this dedicated practice database.
ALTER DATABASE BankAuditDB SET RECURSIVE_TRIGGERS ON;
UPDATE dbo.recursion_demo SET counter=counter+1 WHERE id=1;
SELECT * FROM dbo.recursion_trace;
SELECT * FROM dbo.recursion_demo;
-- Expected depths 1,2,3 and final counter 3 when nested triggers are enabled.
GO
PRINT 'Test 6: Prevent recursive work using an object-specific guard';
GO
CREATE OR ALTER TRIGGER dbo.trg_recursion_demo
ON dbo.recursion_demo AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF TRIGGER_NESTLEVEL(OBJECT_ID('dbo.trg_recursion_demo')) > 1 RETURN;
    INSERT dbo.recursion_trace
    SELECT TRIGGER_NESTLEVEL(OBJECT_ID('dbo.trg_recursion_demo')),counter FROM inserted;
    UPDATE r SET counter=r.counter+1
    FROM dbo.recursion_demo r JOIN inserted i ON r.id=i.id;
END;
GO
DELETE dbo.recursion_trace;
UPDATE dbo.recursion_demo SET counter=counter+1 WHERE id=1;
SELECT * FROM dbo.recursion_trace;
SELECT * FROM dbo.recursion_demo;
-- Expected: one trace row; counter increases by two, then stops.
ALTER DATABASE BankAuditDB SET RECURSIVE_TRIGGERS OFF;
GO
-- Nested trigger example: updating vw_accounts invokes its INSTEAD OF
-- trigger, which updates accounts and invokes trg_balance_audit.
-- Test 3 demonstrates this chain without recursion.
