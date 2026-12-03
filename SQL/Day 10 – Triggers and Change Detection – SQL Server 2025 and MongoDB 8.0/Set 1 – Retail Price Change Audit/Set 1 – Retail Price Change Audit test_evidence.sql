USE RetailDB;
GO

-- =============================================
-- TEST 1: Display initial product prices
-- =============================================

PRINT 'TEST 1: INITIAL PRODUCT DETAILS';

SELECT * FROM dbo.product_price;
GO

-- =============================================
-- TEST 2: Valid single-row update
-- =============================================

PRINT 'TEST 2: VALID SINGLE-ROW UPDATE';

UPDATE dbo.product_price
SET selling_price = 42000
WHERE product_id = 101;

SELECT *
FROM dbo.product_price
WHERE product_id = 101;

SELECT *
FROM dbo.price_audit
WHERE product_id = 101;
GO

-- =============================================
-- TEST 3: Valid multi-row update
-- =============================================

PRINT 'TEST 3: VALID MULTI-ROW UPDATE';

UPDATE dbo.product_price
SET selling_price = selling_price + 500
WHERE product_id IN (102, 103, 104);

SELECT *
FROM dbo.product_price
WHERE product_id IN (102, 103, 104);

SELECT *
FROM dbo.price_audit
WHERE product_id IN (102, 103, 104);
GO

-- =============================================
-- TEST 4: Invalid single-row update
-- =============================================

PRINT 'TEST 4: PRICE BELOW COST';

UPDATE dbo.product_price
SET selling_price = 25000
WHERE product_id = 101;

-- Selling price should remain 42000

SELECT *
FROM dbo.product_price
WHERE product_id = 101;

SELECT *
FROM dbo.price_audit
WHERE action_type = 'REJECTED';
GO

-- =============================================
-- TEST 5: Invalid multi-row update
-- =============================================

PRINT 'TEST 5: INVALID MULTI-ROW UPDATE';

UPDATE dbo.product_price
SET selling_price = cost_price - 100
WHERE product_id IN (102, 103, 104);

-- All three updates should be rejected

SELECT *
FROM dbo.product_price
WHERE product_id IN (102, 103, 104);

SELECT *
FROM dbo.price_audit
WHERE action_type = 'REJECTED';
GO

-- =============================================
-- TEST 6: Mixed valid and invalid update
-- =============================================

PRINT 'TEST 6: MIXED VALID AND INVALID UPDATE';

UPDATE dbo.product_price
SET selling_price =
    CASE
        WHEN product_id = 101 THEN 45000
        WHEN product_id = 105 THEN 5000
        ELSE selling_price
    END
WHERE product_id IN (101, 105);

-- Entire statement should be rejected
-- Laptop remains 42000
-- Monitor remains 10000

SELECT *
FROM dbo.product_price
WHERE product_id IN (101, 105);
GO

-- =============================================
-- TEST 7: Update without changing price
-- =============================================

PRINT 'TEST 7: NO PRICE CHANGE';

UPDATE dbo.product_price
SET selling_price = selling_price
WHERE product_id = 101;

-- No new UPDATED audit row should be created

SELECT *
FROM dbo.price_audit
WHERE product_id = 101;
GO

-- =============================================
-- TEST 8: Selling price equal to cost
-- =============================================

PRINT 'TEST 8: SELLING PRICE EQUAL TO COST';

UPDATE dbo.product_price
SET selling_price = cost_price
WHERE product_id = 105;

SELECT *
FROM dbo.product_price
WHERE product_id = 105;
GO

-- =============================================
-- TEST 9: Audit tampering prevention
-- =============================================

PRINT 'TEST 9: AUDIT PROTECTION';

CREATE USER RetailTestUser WITHOUT LOGIN;
GO

ALTER ROLE PriceOperator
ADD MEMBER RetailTestUser;
GO

EXECUTE AS USER = 'RetailTestUser';

BEGIN TRY

    DELETE FROM dbo.price_audit
    WHERE audit_id = 1;

END TRY
BEGIN CATCH

    SELECT ERROR_MESSAGE() AS SecurityError;

END CATCH;

REVERT;
GO

-- =============================================
-- TEST 10: Final product details
-- =============================================

PRINT 'FINAL PRODUCT DETAILS';

SELECT
    product_id,
    product_name,
    cost_price,
    selling_price
FROM dbo.product_price
ORDER BY product_id;
GO

-- =============================================
-- TEST 11: Complete audit history
-- =============================================

PRINT 'COMPLETE PRICE AUDIT HISTORY';

SELECT
    audit_id,
    product_id,
    old_price,
    new_price,
    changed_by,
    changed_at,
    action_type,
    remarks
FROM dbo.price_audit
ORDER BY audit_id;
GO

-- =============================================
-- TEST 12: Audit summary
-- =============================================

PRINT 'AUDIT SUMMARY';

SELECT
    action_type,
    COUNT(*) AS TotalRecords
FROM dbo.price_audit
GROUP BY action_type;
GO

-- =============================================
-- TEST 13: Automated verification
-- =============================================

SELECT
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM dbo.product_price
            WHERE selling_price < cost_price
        )
        THEN 'FAIL'
        ELSE 'PASS'
    END AS BelowCostValidation;

SELECT
    CASE
        WHEN COUNT(*) = 5
        THEN 'PASS'
        ELSE 'FAIL'
    END AS SuccessfulAuditTest
FROM dbo.price_audit
WHERE action_type = 'UPDATED';

SELECT
    CASE
        WHEN COUNT(*) = 5
        THEN 'PASS'
        ELSE 'FAIL'
    END AS RejectedAuditTest
FROM dbo.price_audit
WHERE action_type = 'REJECTED';
GO
