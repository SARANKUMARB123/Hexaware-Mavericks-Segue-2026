DECLARE @PolicyID INT;
DECLARE @Premium DECIMAL(12,2);

DECLARE PolicyCursor CURSOR LOCAL FAST_FORWARD FOR
SELECT PolicyID, Premium
FROM Policies
WHERE DueDate < CAST(GETDATE() AS DATE)
    AND Status = 'Active'
    AND PremiumPaid = 0;

OPEN PolicyCursor;

FETCH NEXT FROM PolicyCursor
INTO @PolicyID, @Premium;

WHILE @@FETCH_STATUS = 0
BEGIN
    BEGIN TRY
        BEGIN TRANSACTION;

        UPDATE Policies
        SET Status = 'Lapsed'
        WHERE PolicyID = @PolicyID
            AND Status = 'Active'
            AND PremiumPaid = 0
            AND DueDate < CAST(GETDATE() AS DATE);

        IF @@ROWCOUNT > 0
        BEGIN
            INSERT INTO PolicyAudit
            (PolicyID, ActionType, OldPremium, NewPremium)
            VALUES
            (@PolicyID, 'Lapsed', @Premium, @Premium);

            PRINT CONCAT('Policy ', @PolicyID, ' marked as Lapsed');
        END;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        CLOSE PolicyCursor;
        DEALLOCATE PolicyCursor;
        THROW;
    END CATCH;

    FETCH NEXT FROM PolicyCursor
    INTO @PolicyID, @Premium;
END;

CLOSE PolicyCursor;
DEALLOCATE PolicyCursor;