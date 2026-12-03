CREATE TABLE sales(id INT, customer VARCHAR(50), category VARCHAR(50), price INT NULL, month VARCHAR(7), region VARCHAR(50), city VARCHAR(50));
INSERT INTO sales VALUES (1, 'Asha', 'Electronics', 1200, '2026-01', 'South', 'Chennai');
INSERT INTO sales VALUES (2, 'Ravi', 'Grocery', 400, '2026-01', 'South', 'Madurai');
INSERT INTO sales VALUES (3, 'Asha', 'Grocery', 600, '2026-02', 'South', 'Chennai');
INSERT INTO sales VALUES (4, 'Meera', 'Clothing', 800, '2026-02', 'West', 'Pune');
INSERT INTO sales VALUES (5, 'Ravi', 'Electronics', 1500, '2026-02', 'South', 'Madurai');
INSERT INTO sales VALUES (6, 'Dev', 'Clothing', 300, '2026-03', 'West', 'Mumbai');
INSERT INTO sales VALUES (7, 'Meera', 'Grocery', NULL, '2026-03', 'West', 'Pune');
INSERT INTO sales VALUES (8, 'Dev', 'Grocery', 500, '2026-03', 'West', 'Mumbai');

-- Revenue per category
SELECT category,SUM(price) FROM sales WHERE price IS NOT NULL GROUP BY category ORDER BY category;

-- Top 3 customers
SELECT TOP (3) customer,SUM(price) AS revenue FROM sales WHERE price IS NOT NULL GROUP BY customer ORDER BY revenue DESC,customer;

-- High/low orders
SELECT label, n FROM (SELECT 'High' AS label, COUNT(*) AS n FROM sales WHERE price>=1000 UNION ALL SELECT 'Low',COUNT(*) FROM sales WHERE price<1000) AS p ORDER BY label;

-- Monthly sales
SELECT month,SUM(price) FROM sales WHERE price IS NOT NULL GROUP BY month ORDER BY month;

-- Repeat customers
SELECT customer,COUNT(*) FROM sales WHERE price IS NOT NULL GROUP BY customer HAVING COUNT(*)>1 ORDER BY customer;

-- Average basket
SELECT 'Average',ROUND(AVG(CAST(price AS FLOAT)),2) FROM sales WHERE price IS NOT NULL HAVING COUNT(*)>0;

-- Region/city counts
SELECT region,city,COUNT(*) FROM sales WHERE price IS NOT NULL GROUP BY region,city ORDER BY region,city;
