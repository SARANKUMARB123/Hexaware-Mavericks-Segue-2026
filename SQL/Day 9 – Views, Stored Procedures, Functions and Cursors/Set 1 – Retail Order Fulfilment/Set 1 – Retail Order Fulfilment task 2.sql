procedures.sql
USE RetailDB;
GO

-- DROP PROCEDURE IF EXISTS
IF OBJECT_ID('usp_PlaceOrder', 'P') IS NOT NULL
    DROP PROCEDURE usp_PlaceOrder;
GO

-- STORED PROCEDURE

CREATE PROCEDURE usp_PlaceOrder
(
    @CustomerID INT,
    @ProductID INT,
    @Quantity INT,
    @OrderNumber INT OUTPUT
)
AS
BEGIN

    SET NOCOUNT ON;

    BEGIN TRY

        BEGIN TRANSACTION;

        DECLARE @Stock INT;
        DECLARE @Price DECIMAL(10,2);

        -- Get available stock and selling price
        SELECT
            @Stock = StockQuantity,
            @Price = SellingPrice
        FROM Products
        WHERE ProductID = @ProductID;

        -- Product validation
        IF @Stock IS NULL
        BEGIN
            RAISERROR('Product not found.',16,1);
        END

        -- Stock validation
        IF @Stock < @Quantity
        BEGIN
            RAISERROR('Insufficient stock available.',16,1);
        END

        -- Insert Order
        INSERT INTO Orders
        (
            CustomerID,
            OrderDate,
            OrderStatus
        )
        VALUES
        (
            @CustomerID,
            GETDATE(),
            'Pending'
        );

        -- Return Order Number
        SET @OrderNumber = SCOPE_IDENTITY();

        -- Insert Order Item
        INSERT INTO Order_Items
        (
            OrderID,
            ProductID,
            Quantity,
            UnitPrice
        )
        VALUES
        (
            @OrderNumber,
            @ProductID,
            @Quantity,
            @Price
        );

        -- Update Stock
        UPDATE Products
        SET StockQuantity = StockQuantity - @Quantity
        WHERE ProductID = @ProductID;

        COMMIT TRANSACTION;

        PRINT 'Order placed successfully.';

    END TRY

    BEGIN CATCH

        ROLLBACK TRANSACTION;

        PRINT 'Transaction Failed';

        PRINT ERROR_MESSAGE();

    END CATCH

END;
GO

Execute the Procedure
DECLARE @NewOrderID INT;

EXEC usp_PlaceOrder
    @CustomerID = 1,
    @ProductID = 2,
    @Quantity = 3,
    @OrderNumber = @NewOrderID OUTPUT;

SELECT @NewOrderID AS NewOrderNumber;
GO

Verify Order
SELECT *
FROM Orders
ORDER BY OrderID DESC;
GO

Verify Order Item
SELECT *
FROM Order_Items
ORDER BY OrderItemID DESC;
GO

Verify Stock Updated
SELECT
    ProductID,
    ProductName,
    StockQuantity
FROM Products
WHERE ProductID = 2;
GO