CREATE OR ALTER VIEW vw_policy_due AS
SELECT
    p.PolicyID,
    c.CustomerID,
    c.CustomerName,
    c.Email,
    c.Phone,
    p.Premium,
    p.DueDate,
    p.Status
FROM Policies p
JOIN Customers c
    ON p.CustomerID = c.CustomerID
WHERE p.DueDate BETWEEN CAST(GETDATE() AS DATE)
    AND DATEADD(DAY, 30, CAST(GETDATE() AS DATE))
    AND p.Status = 'Active';
GO

SELECT * FROM vw_policy_due;