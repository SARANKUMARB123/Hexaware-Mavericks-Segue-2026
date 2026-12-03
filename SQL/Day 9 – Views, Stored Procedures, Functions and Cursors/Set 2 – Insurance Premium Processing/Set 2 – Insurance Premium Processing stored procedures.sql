CREATE OR ALTER PROCEDURE usp_RenewPolicy
    @PolicyID INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @OldPremium DECIMAL(12,2);
    DECLARE @NewPremium DECIMAL(12,2);
    DECLARE @NoClaimYears INT;
    DECLARE @DueDate DATE;

    BEGIN TRY
        BEGIN TRANSACTION;

        SELECT
            @OldPremium = Premium,
            @NoClaimYears = NoClaimYears,
            @DueDate = DueDate
        FROM Policies WITH (UPDLOCK, HOLDLOCK)
        WHERE PolicyID = @PolicyID
          AND Status = 'Active';

        IF @OldPremium IS NULL
            THROW 50001, 'Policy not found or inactive.', 1;

        IF EXISTS (
            SELECT 1 FROM Claims WITH (UPDLOCK, HOLDLOCK)
            WHERE PolicyID = @PolicyID
              AND ClaimStatus = 'Pending'
        )
            THROW 50002, 'Policy has a pending claim.', 1;

        IF @DueDate > DATEADD(DAY, 30, CAST(GETDATE() AS DATE))
            THROW 50003, 'Policy is not yet due for renewal.', 1;

        SET @NewPremium =
            dbo.fn_PremiumWithNoClaimDiscount(
                @OldPremium, @NoClaimYears
            );

        UPDATE Policies
        SET Premium = @NewPremium,
            DueDate = DATEADD(YEAR, 1, DueDate),
            PremiumPaid = 0
        WHERE PolicyID = @PolicyID;

        INSERT INTO PolicyAudit
        (PolicyID, ActionType, OldPremium, NewPremium)
        VALUES
        (@PolicyID, 'Renewed', @OldPremium, @NewPremium);

        COMMIT TRANSACTION;

        PRINT 'Policy renewed successfully.';

    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        THROW;
    END CATCH;
END;
GO