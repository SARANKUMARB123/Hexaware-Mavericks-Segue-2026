CREATE DATABASE BankAuditDB;
GO
USE BankAuditDB;
GO
CREATE TABLE dbo.accounts (
    account_id INT PRIMARY KEY,
    account_name VARCHAR(80) NOT NULL,
    account_type VARCHAR(20) NOT NULL CHECK (account_type IN ('Savings','Current')),
    balance DECIMAL(14,2) NOT NULL CHECK (balance >= 0)
);
CREATE TABLE dbo.account_transaction (
    transaction_id INT PRIMARY KEY,
    account_id INT NOT NULL REFERENCES dbo.accounts(account_id),
    amount DECIMAL(14,2) NOT NULL CHECK (amount <> 0)
);
-- Append-only ledger prevents ordinary UPDATE/DELETE of audit rows.
CREATE TABLE dbo.transaction_audit (
    audit_id BIGINT IDENTITY PRIMARY KEY,
    transaction_id INT NOT NULL,
    old_account_id INT NULL,
    new_account_id INT NULL,
    old_amount DECIMAL(14,2) NULL,
    new_amount DECIMAL(14,2) NULL,
    action_type VARCHAR(10) NOT NULL,
    changed_by SYSNAME NOT NULL,
    changed_at DATETIME2 NOT NULL
) WITH (LEDGER = ON (APPEND_ONLY = ON));
CREATE TABLE dbo.balance_audit (
    audit_id BIGINT IDENTITY PRIMARY KEY,
    account_id INT NOT NULL,
    old_balance DECIMAL(14,2) NOT NULL,
    new_balance DECIMAL(14,2) NOT NULL,
    changed_by SYSNAME NOT NULL,
    changed_at DATETIME2 NOT NULL
) WITH (LEDGER = ON (APPEND_ONLY = ON));
INSERT dbo.accounts VALUES
(101,'Arun','Savings',1000), (102,'Priya','Savings',800),
(103,'Rahul','Savings',600), (104,'Asha','Savings',400),
(105,'Kumar','Savings',100);
GO
-- Transaction IDs are stable so old and new rows can be matched safely.
CREATE OR ALTER TRIGGER dbo.trg_transaction_audit
ON dbo.account_transaction
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    IF UPDATE(transaction_id) AND EXISTS (SELECT 1 FROM deleted)
       AND EXISTS (SELECT 1 FROM inserted)
        THROW 50001, 'Transaction ID cannot be changed.', 1;

    INSERT dbo.transaction_audit
        (transaction_id, old_account_id, new_account_id, old_amount,
         new_amount, action_type, changed_by, changed_at)
    SELECT COALESCE(i.transaction_id,d.transaction_id),
           d.account_id,i.account_id,d.amount,i.amount,
           CASE WHEN d.transaction_id IS NULL THEN 'INSERT'
                WHEN i.transaction_id IS NULL THEN 'DELETE'
                ELSE 'UPDATE' END,
           ORIGINAL_LOGIN(),SYSUTCDATETIME()
    FROM inserted i FULL OUTER JOIN deleted d
        ON i.transaction_id = d.transaction_id;
END;
GO
-- Record actual balance changes, including direct authorized table updates.
CREATE OR ALTER TRIGGER dbo.trg_balance_audit
ON dbo.accounts AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF UPDATE(account_id)
        THROW 50002, 'Account ID cannot be changed.', 1;
    INSERT dbo.balance_audit
        (account_id,old_balance,new_balance,changed_by,changed_at)
    SELECT i.account_id,d.balance,i.balance,ORIGINAL_LOGIN(),SYSUTCDATETIME()
    FROM inserted i JOIN deleted d ON i.account_id=d.account_id
    WHERE i.balance <> d.balance;
END;
GO
CREATE OR ALTER VIEW dbo.vw_accounts AS
SELECT account_id,account_name,account_type,balance FROM dbo.accounts;
GO
CREATE OR ALTER TRIGGER dbo.trg_validate_balance
ON dbo.vw_accounts INSTEAD OF UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF UPDATE(account_id) OR UPDATE(account_name) OR UPDATE(account_type)
        THROW 50003, 'Only balance updates are allowed through this view.', 1;
    IF EXISTS (SELECT 1 FROM inserted WHERE account_type='Savings' AND balance<0)
        THROW 50004, 'Savings balance cannot be negative.', 1;
    IF EXISTS (SELECT 1 FROM inserted WHERE balance IS NULL OR balance<0)
        THROW 50005, 'Balance must be nonnegative.', 1;
    UPDATE a SET a.balance=i.balance
    FROM dbo.accounts a JOIN inserted i ON a.account_id=i.account_id;
END;
GO
CREATE ROLE BankOperator;
GRANT SELECT ON dbo.vw_accounts TO BankOperator;
GRANT UPDATE ON dbo.vw_accounts TO BankOperator;
DENY UPDATE ON dbo.accounts TO BankOperator;
GRANT SELECT ON dbo.transaction_audit TO BankOperator;
GRANT SELECT ON dbo.balance_audit TO BankOperator;
DENY INSERT, UPDATE, DELETE ON dbo.transaction_audit TO BankOperator;
DENY INSERT, UPDATE, DELETE ON dbo.balance_audit TO BankOperator;
GO
-- A separate sandbox demonstrates recursion without touching bank balances.
CREATE TABLE dbo.recursion_demo (id INT PRIMARY KEY, counter INT NOT NULL);
INSERT dbo.recursion_demo VALUES (1,0);
CREATE TABLE dbo.recursion_trace (depth INT NOT NULL, counter INT NOT NULL);
GO
CREATE OR ALTER TRIGGER dbo.trg_recursion_demo
ON dbo.recursion_demo AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @depth INT = TRIGGER_NESTLEVEL(OBJECT_ID('dbo.trg_recursion_demo'));
    INSERT dbo.recursion_trace SELECT @depth,counter FROM inserted;
    -- Safety cap for the demonstration; never allow an unlimited loop.
    IF @depth >= 3 RETURN;
    UPDATE r SET counter=r.counter+1
    FROM dbo.recursion_demo r JOIN inserted i ON r.id=i.id;
END;
GO
