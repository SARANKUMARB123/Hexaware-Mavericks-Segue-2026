
-- =============================================
-- FILE: procedures.sql
-- =============================================

USE TelecomDB;
GO

-- 1. Create Recharge Stored Procedure

CREATE OR ALTER PROCEDURE dbo.usp_Recharge
    @SubscriberID INT,
    @PlanID INT,
    @Amount DECIMAL(10,2),
    @NewBalance DECIMAL(10,2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @PlanAmount DECIMAL(10,2);
    DECLARE @ValidityDays INT;
    DECLARE @PlanType VARCHAR(20);
    DECLARE @OldBalance DECIMAL(10,2);
    DECLARE @CurrentValidity DATE;
    DECLARE @Today DATE = CAST(GETDATE() AS DATE);

    SET @NewBalance = NULL;

    BEGIN TRY

        BEGIN TRANSACTION;

        -- Validate recharge amount

        IF @Amount IS NULL OR @Amount <= 0
            THROW 50001, 'Recharge amount must be positive.', 1;

        -- Validate subscriber

        SELECT
            @OldBalance = Balance,
            @CurrentValidity = ValidityDate
        FROM dbo.Subscribers WITH (UPDLOCK, HOLDLOCK)
        WHERE SubscriberID = @SubscriberID
            AND SubscriberType = 'Prepaid'
            AND Status = 'Active';

        IF @OldBalance IS NULL
            THROW 50002, 'Invalid or inactive prepaid subscriber.', 1;

        -- Validate plan

        SELECT
            @PlanAmount = RechargeAmount,
            @ValidityDays = ValidityDays,
            @PlanType = PlanType
        FROM dbo.Plans WITH (HOLDLOCK)
        WHERE PlanID = @PlanID;

        IF @PlanAmount IS NULL
            THROW 50003, 'Invalid recharge plan.', 1;

        IF @PlanType <> 'Prepaid'
            THROW 50004, 'Selected plan is not prepaid.', 1;

        -- Validate amount against selected plan

        IF @Amount <> @PlanAmount
            THROW 50005, 'Amount does not match selected plan.', 1;

        -- Calculate new balance

        SET @NewBalance = @OldBalance + @Amount;

        -- Update subscriber balance and validity

        UPDATE dbo.Subscribers
        SET
            Balance = @NewBalance,
            PlanID = @PlanID,
            ValidityDate = DATEADD(
                DAY,
                @ValidityDays,
                CASE
                    WHEN @CurrentValidity > @Today
                    THEN @CurrentValidity
                    ELSE @Today
                END
            )
        WHERE SubscriberID = @SubscriberID;

        -- Insert recharge history

        INSERT INTO dbo.RechargeHistory
        (
            SubscriberID,
            PlanID,
            Amount,
            RechargeDate
        )
        VALUES
        (
            @SubscriberID,
            @PlanID,
            @Amount,
            SYSDATETIME()
        );

        COMMIT TRANSACTION;

        PRINT 'Recharge completed successfully.';

    END TRY

    BEGIN CATCH

        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        SET @NewBalance = NULL;

        THROW;

    END CATCH
END;
GO

-- 2. Create scalar function
-- Calculate remaining validity days

CREATE OR ALTER FUNCTION dbo.fn_ValidityDaysLeft
(
    @SubscriberID INT
)
RETURNS INT
AS
BEGIN

    DECLARE @ValidityDate DATE;
    DECLARE @DaysLeft INT;

    SELECT @ValidityDate = ValidityDate
    FROM dbo.Subscribers
    WHERE SubscriberID = @SubscriberID;

    IF @ValidityDate IS NULL
        RETURN NULL;

    SET @DaysLeft = DATEDIFF(
        DAY,
        CAST(GETDATE() AS DATE),
        @ValidityDate
    );

    IF @DaysLeft < 0
        SET @DaysLeft = 0;

    RETURN @DaysLeft;

END;
GO

-- 3. Create table-valued function
-- Return last five recharges of a subscriber

CREATE OR ALTER FUNCTION dbo.fn_LastFiveRecharges
(
    @SubscriberID INT
)
RETURNS TABLE
AS
RETURN
(
    SELECT TOP (5)
        r.RechargeID,
        r.SubscriberID,
        p.PlanName,
        r.Amount,
        r.RechargeDate
    FROM dbo.RechargeHistory r
    JOIN dbo.Plans p
        ON r.PlanID = p.PlanID
    WHERE r.SubscriberID = @SubscriberID
    ORDER BY
        r.RechargeDate DESC,
        r.RechargeID DESC
);
GO

-- 4. Execute recharge stored procedure

DECLARE @Balance DECIMAL(10,2);

EXEC dbo.usp_Recharge
    @SubscriberID = 102,
    @PlanID = 2,
    @Amount = 299,
    @NewBalance = @Balance OUTPUT;

SELECT @Balance AS NewBalance;
GO

-- 5. Execute scalar function

SELECT
    SubscriberID,
    SubscriberName,
    ValidityDate,
    dbo.fn_ValidityDaysLeft(SubscriberID)
        AS ValidityDaysLeft
FROM dbo.Subscribers
WHERE SubscriberType = 'Prepaid';
GO

-- 6. Execute table-valued function

SELECT *
FROM dbo.fn_LastFiveRecharges(102)
ORDER BY RechargeDate DESC, RechargeID DESC;
GO

-- 7. Display updated subscriber details

SELECT *
FROM dbo.Subscribers;

SELECT *
FROM dbo.RechargeHistory;
GO

-- 8. Test invalid recharge amount

BEGIN TRY

    DECLARE @InvalidBalance DECIMAL(10,2);

    EXEC dbo.usp_Recharge
        @SubscriberID = 101,
        @PlanID = 1,
        @Amount = -100,
        @NewBalance = @InvalidBalance OUTPUT;

END TRY
BEGIN CATCH

    SELECT ERROR_MESSAGE() AS ValidationError;

END CATCH;
GO

-- 9. Test invalid recharge plan

BEGIN TRY

    DECLARE @InvalidPlanBalance DECIMAL(10,2);

    EXEC dbo.usp_Recharge
        @SubscriberID = 101,
        @PlanID = 99,
        @Amount = 199,
        @NewBalance = @InvalidPlanBalance OUTPUT;

END TRY
BEGIN CATCH

    SELECT ERROR_MESSAGE() AS ValidationError;

END CATCH;
GO
