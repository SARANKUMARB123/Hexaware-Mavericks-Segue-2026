IF DB_ID('OrderServiceDB') IS NULL CREATE DATABASE OrderServiceDB;
GO
USE OrderServiceDB;
GO
-- Practice database only: resets sample data.
DROP VIEW IF EXISTS dbo.vw_order_summary;
DROP PROCEDURE IF EXISTS dbo.usp_PlaceOrder;
DROP TABLE IF EXISTS dbo.Orders;
DROP TABLE IF EXISTS dbo.Products;
GO
CREATE TABLE dbo.Products(product_id INT PRIMARY KEY, product_name NVARCHAR(100) NOT NULL, price DECIMAL(10,2) NOT NULL CHECK(price>=0), stock INT NOT NULL CHECK(stock>=0));
CREATE TABLE dbo.Orders(order_id INT IDENTITY PRIMARY KEY, customer_name NVARCHAR(100) NOT NULL, product_id INT NOT NULL REFERENCES dbo.Products(product_id), quantity INT NOT NULL CHECK(quantity>0), total_amount DECIMAL(18,2) NOT NULL, status VARCHAR(20) NOT NULL CHECK(status IN ('PENDING','REVIEWED','PLACED','SHIPPED','DELIVERED')), order_date DATETIME2 NOT NULL DEFAULT SYSDATETIME());
INSERT dbo.Products VALUES (1,'Laptop',50000,50),(2,'Mouse',500,100),(3,'Keyboard',1500,30),(4,'Monitor',12000,10),(5,'Headphones',2000,5);
GO
CREATE VIEW dbo.vw_order_summary AS SELECT o.order_id,o.customer_name,p.product_name,o.quantity,o.total_amount,o.status,o.order_date FROM dbo.Orders o JOIN dbo.Products p ON p.product_id=o.product_id;
GO
-- Caller owns the transaction; execute with autocommit disabled.
CREATE PROCEDURE dbo.usp_PlaceOrder @CustomerName NVARCHAR(100), @ProductID INT, @Quantity INT AS
BEGIN
 SET NOCOUNT ON;
 SET XACT_ABORT ON;
 IF @@TRANCOUNT=0 THROW 50004,'An active transaction is required.',1;
 IF @Quantity IS NULL OR @Quantity<=0 THROW 50001,'Invalid quantity.',1;
 DECLARE @Price DECIMAL(10,2), @OrderID INT;
 SELECT @Price=price FROM dbo.Products WITH (UPDLOCK,HOLDLOCK) WHERE product_id=@ProductID;
 IF @Price IS NULL THROW 50002,'Product not found.',1;
 INSERT dbo.Orders(customer_name,product_id,quantity,total_amount,status) VALUES(@CustomerName,@ProductID,@Quantity,@Price*@Quantity,'PLACED');
 SET @OrderID=SCOPE_IDENTITY();
 UPDATE dbo.Products SET stock=stock-@Quantity WHERE product_id=@ProductID AND stock>=@Quantity;
 IF @@ROWCOUNT=0 THROW 50003,'Insufficient stock. Order failed.',1;
 SELECT @OrderID AS order_id;
END;
GO
