

USE RetailDB1;
GO

-- vw_order_summary

CREATE VIEW vw_order_summary
AS
SELECT
    o.OrderID,
    o.OrderDate,
    c.CustomerID,
    c.CustomerName,
    p.ProductID,
    p.ProductName,
    oi.Quantity,
    oi.UnitPrice,
    (oi.Quantity * oi.UnitPrice) AS TotalAmount
FROM Orders o
INNER JOIN Customers c
    ON o.CustomerID = c.CustomerID
INNER JOIN Order_Items oi
    ON o.OrderID = oi.OrderID
INNER JOIN Products p
    ON oi.ProductID = p.ProductID;
GO

SELECT *
FROM vw_order_summary;
GO

-- vw_low_stock

CREATE VIEW vw_low_stock
AS
SELECT
    ProductID,
    ProductName,
    Category,
    StockQuantity,
    SellingPrice
FROM Products
WHERE StockQuantity < 10;
GO

View 2 Output
SELECT *
FROM vw_low_stock;
GO

-- vw_active_products

CREATE VIEW vw_active_products
AS
SELECT
    ProductID,
    ProductName,
    Category,
    StockQuantity,
    SellingPrice
FROM Products
WHERE StockQuantity > 0
WITH CHECK OPTION;
GO

Demonstrating the Updatable View
Valid Update
UPDATE vw_active_products
SET SellingPrice = SellingPrice + 50
WHERE ProductID = 1;
GO

Valid Insert
INSERT INTO vw_active_products
(
    ProductName,
    Category,
    StockQuantity,
    SellingPrice
)
VALUES
(
    'Wireless Mouse',
    'Accessories',
    25,
    799
);
GO

Invalid Insert (Fails because of CHECK OPTION)
INSERT INTO vw_active_products
(
    ProductName,
    Category,
    StockQuantity,
    SellingPrice
)
VALUES
(
    'Out of Stock Keyboard',
    'Accessories',
    0,
    1499
);
GO