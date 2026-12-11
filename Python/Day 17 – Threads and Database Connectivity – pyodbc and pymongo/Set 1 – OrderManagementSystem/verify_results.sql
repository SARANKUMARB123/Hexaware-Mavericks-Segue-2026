USE OrderServiceDB;
SELECT * FROM dbo.Products ORDER BY product_id;
SELECT * FROM dbo.vw_order_summary ORDER BY order_id;
SELECT COUNT(*) AS total_orders FROM dbo.Orders;
SELECT COUNT(*) AS failed_orders FROM dbo.Orders WHERE customer_name='Failed Customer';
SELECT COUNT(*) AS concurrent_orders FROM dbo.Orders WHERE customer_name LIKE 'Customer[_]%';
