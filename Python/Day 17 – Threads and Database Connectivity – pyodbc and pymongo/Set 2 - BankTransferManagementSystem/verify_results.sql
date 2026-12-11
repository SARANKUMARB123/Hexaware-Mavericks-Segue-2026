USE BankTransferLab;
SELECT * FROM dbo.Accounts ORDER BY account_id;
SELECT SUM(balance) AS total_balance FROM dbo.Accounts;
