IF DB_ID('BankTransferLab') IS NULL CREATE DATABASE BankTransferLab;
GO
USE BankTransferLab;
GO
DROP PROCEDURE IF EXISTS dbo.usp_Transfer;
DROP TABLE IF EXISTS dbo.Accounts;
CREATE TABLE dbo.Accounts(account_id INT PRIMARY KEY, balance DECIMAL(18,2) NOT NULL CHECK(balance >= 0));
INSERT dbo.Accounts VALUES (1,10000),(2,5000),(3,2000);
GO
CREATE PROCEDURE dbo.usp_Transfer
 @Source INT, @Destination INT, @Amount DECIMAL(18,2), @Status INT OUTPUT
AS
BEGIN
 SET NOCOUNT ON;
 SET XACT_ABORT ON;
 SET @Status = 1;
 BEGIN TRY
  BEGIN TRANSACTION;
  IF @Amount IS NULL OR @Amount <= 0 OR @Source IS NULL OR @Destination IS NULL OR @Source = @Destination
   THROW 50001, 'Invalid transfer', 1;
  UPDATE dbo.Accounts SET balance=balance-@Amount WHERE account_id=@Source AND balance>=@Amount;
  IF @@ROWCOUNT=0 THROW 50002, 'Insufficient funds or missing source', 1;
  UPDATE dbo.Accounts SET balance=balance+@Amount WHERE account_id=@Destination;
  IF @@ROWCOUNT=0 THROW 50003, 'Destination not found', 1;
  COMMIT TRANSACTION;
  SET @Status=0;
 END TRY
 BEGIN CATCH
  IF XACT_STATE()<>0 ROLLBACK TRANSACTION;
  SET @Status=ERROR_NUMBER();
 END CATCH
END;
GO
