CREATE OR ALTER FUNCTION fn_PremiumWithNoClaimDiscount
(
    @Premium DECIMAL(12,2),
    @NoClaimYears INT
)
RETURNS DECIMAL(12,2)
AS
BEGIN
    DECLARE @Discount DECIMAL(5,2);

    SET @Discount =
        CASE
            WHEN @NoClaimYears >= 3 THEN 0.30
            WHEN @NoClaimYears = 2 THEN 0.20
            WHEN @NoClaimYears = 1 THEN 0.10
            ELSE 0
        END;

    RETURN @Premium * (1 - @Discount);
END;
GO

SELECT dbo.fn_PremiumWithNoClaimDiscount(10000, 2)
    AS RenewedPremium;