1. Scalar Function - fn_OrderTotalWithTax
USE RetailDB;
GO

-- DROP FUNCTION IF EXISTS

IF OBJECT_ID('fn_OrderTotalWithTax','FN') IS NOT NULL
DROP FUNCTION fn_OrderTotalWithTax;
GO

-- SCALAR FUNCTION

CREATE FUNCTION fn_OrderTotalWithTax
(
    @OrderID INT
)
RETURNS DECIMAL(10,2)
AS
BEGIN

    DECLARE @Total DECIMAL(10,2);

    SELECT
        @Total = SUM(Quantity * UnitPrice)
    FROM Order_Items
    WHERE OrderID = @OrderID;

    IF @Total IS NULL
        SET @Total = 0;

    -- Add 18% GST
    RETURN @Total * 1.18;

END;
GO

Test the Scalar Function
SELECT
OrderID,
dbo.fn_OrderTotalWithTax(OrderID) AS TotalWithTax
FROM Orders;
GO

2. Inline Table-Valued Function
Returns all orders placed by a customer.
-- DROP FUNCTION IF EXISTS

IF OBJECT_ID('fn_CustomerOrders','IF') IS NOT NULL
DROP FUNCTION fn_CustomerOrders;
GO

-- INLINE TABLE VALUED FUNCTION

CREATE FUNCTION fn_CustomerOrders
(
    @CustomerID INT
)

RETURNS TABLE

AS

RETURN
(
    SELECT

        o.OrderID,
        o.OrderDate,
        o.OrderStatus,
        oi.ProductID,
        p.ProductName,
        oi.Quantity,
        oi.UnitPrice,
        (oi.Quantity * oi.UnitPrice) AS TotalAmount

    FROM Orders o

    INNER JOIN Order_Items oi
        ON o.OrderID = oi.OrderID

    INNER JOIN Products p
        ON oi.ProductID = p.ProductID

    WHERE o.CustomerID = @CustomerID
);
GO

Test
SELECT *
FROM dbo.fn_CustomerOrders(1);
GO

3. Stored Procedure
Retrieve all orders of a customer.
-- DROP PROCEDURE IF EXISTS

IF OBJECT_ID('usp_GetCustomerOrders','P') IS NOT NULL
DROP PROCEDURE usp_GetCustomerOrders;
GO

-- STORED PROCEDURE

CREATE PROCEDURE usp_GetCustomerOrders

@CustomerID INT

AS

BEGIN

    SET NOCOUNT ON;

    SELECT

        o.OrderID,
        o.OrderDate,
        o.OrderStatus,
        p.ProductName,
        oi.Quantity,
        oi.UnitPrice,
        (oi.Quantity * oi.UnitPrice) AS TotalAmount

    FROM Orders o

    INNER JOIN Order_Items oi
        ON o.OrderID = oi.OrderID

    INNER JOIN Products p
        ON oi.ProductID = p.ProductID

    WHERE o.CustomerID = @CustomerID

    ORDER BY o.OrderDate DESC;

END;
GO

Test
EXEC usp_GetCustomerOrders
@CustomerID = 1;
GO

Additional Test Queries
Total with Tax
SELECT dbo.fn_OrderTotalWithTax(1001);

Customer Orders
SELECT *
FROM dbo.fn_CustomerOrders(3);

Procedure
EXEC usp_GetCustomerOrders 3;


Set-Based Solution

INSERT INTO FollowUp
(
    OrderID,
    FollowUpDate,
    Remarks
)

SELECT
    OrderID,
    GETDATE(),
    'Pending order follow-up created automatically'

FROM Orders

WHERE OrderStatus='Pending'
AND OrderDate <= DATEADD(DAY,-3,GETDATE());
GO

Verify
SELECT *
FROM FollowUp;
GO