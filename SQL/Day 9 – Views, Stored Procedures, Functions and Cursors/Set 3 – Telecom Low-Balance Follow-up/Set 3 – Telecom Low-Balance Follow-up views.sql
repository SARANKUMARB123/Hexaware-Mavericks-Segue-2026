CREATE DATABASE TelecomDB;
GO

USE TelecomDB;
GO

-- 1. Create Plans table

CREATE TABLE Plans (
    PlanID INT PRIMARY KEY,
    PlanName VARCHAR(100) NOT NULL,
    PlanType VARCHAR(20) NOT NULL
        CHECK (PlanType IN ('Prepaid', 'Postpaid')),
    RechargeAmount DECIMAL(10,2) NOT NULL,
    ValidityDays INT NOT NULL
);
GO

-- 2. Create Subscribers table

CREATE TABLE Subscribers (
    SubscriberID INT PRIMARY KEY,
    SubscriberName VARCHAR(100) NOT NULL,
    MobileNumber VARCHAR(15) NOT NULL UNIQUE,
    SubscriberType VARCHAR(20) NOT NULL
        CHECK (SubscriberType IN ('Prepaid', 'Postpaid')),
    PlanID INT REFERENCES Plans(PlanID),
    Balance DECIMAL(10,2) NOT NULL DEFAULT 0,
    ValidityDate DATE NOT NULL,
    Status VARCHAR(20) DEFAULT 'Active'
);
GO

-- 3. Create Recharge History table

CREATE TABLE RechargeHistory (
    RechargeID INT IDENTITY(1,1) PRIMARY KEY,
    SubscriberID INT REFERENCES Subscribers(SubscriberID),
    PlanID INT REFERENCES Plans(PlanID),
    Amount DECIMAL(10,2) NOT NULL,
    RechargeDate DATETIME2 DEFAULT SYSDATETIME()
);
GO

-- 4. Create Notifications table

CREATE TABLE Notifications (
    NotificationID INT IDENTITY(1,1) PRIMARY KEY,
    SubscriberID INT REFERENCES Subscribers(SubscriberID),
    Message VARCHAR(255) NOT NULL,
    IsRead BIT DEFAULT 0,
    NotificationDate DATETIME2 DEFAULT SYSDATETIME(),
    ProcessingMethod VARCHAR(20)
);
GO

-- 5. Insert sample plans

INSERT INTO Plans VALUES
(1, 'Basic Prepaid', 'Prepaid', 199, 28),
(2, 'Standard Prepaid', 'Prepaid', 299, 56),
(3, 'Premium Prepaid', 'Prepaid', 499, 84),
(4, 'Postpaid Unlimited', 'Postpaid', 599, 30);
GO

-- 6. Insert sample subscribers

INSERT INTO Subscribers VALUES
(101, 'Arun', '9876543210', 'Prepaid', 1, 25,
 DATEADD(DAY, 10, CAST(GETDATE() AS DATE)), 'Active'),

(102, 'Priya', '9876543211', 'Prepaid', 2, 150,
 DATEADD(DAY, 20, CAST(GETDATE() AS DATE)), 'Active'),

(103, 'Rahul', '9876543212', 'Prepaid', 1, 35,
 DATEADD(DAY, 5, CAST(GETDATE() AS DATE)), 'Active'),

(104, 'Asha', '9876543213', 'Postpaid', 4, 20,
 DATEADD(DAY, 30, CAST(GETDATE() AS DATE)), 'Active'),

(105, 'Kumar', '9876543214', 'Prepaid', 3, 10,
 DATEADD(DAY, 15, CAST(GETDATE() AS DATE)), 'Active'),

(106, 'Divya', '9876543215', 'Prepaid', 2, 200,
 DATEADD(DAY, 25, CAST(GETDATE() AS DATE)), 'Active');
GO

-- 7. Insert sample recharge history

INSERT INTO RechargeHistory
(SubscriberID, PlanID, Amount, RechargeDate)
VALUES
(101, 1, 199, DATEADD(DAY, -30, GETDATE())),
(101, 1, 199, DATEADD(DAY, -60, GETDATE())),
(102, 2, 299, DATEADD(DAY, -10, GETDATE())),
(103, 1, 199, DATEADD(DAY, -15, GETDATE())),
(105, 3, 499, DATEADD(DAY, -20, GETDATE())),
(106, 2, 299, DATEADD(DAY, -5, GETDATE()));
GO

-- 8. Create prepaid subscribers view
-- Postpaid subscribers are hidden using WHERE

CREATE OR ALTER VIEW dbo.vw_prepaid_subscribers
AS
SELECT
    s.SubscriberID,
    s.SubscriberName,
    s.MobileNumber,
    p.PlanName,
    s.SubscriberType,
    s.Balance,
    s.ValidityDate,
    s.Status
FROM dbo.Subscribers s
JOIN dbo.Plans p
    ON s.PlanID = p.PlanID
WHERE s.SubscriberType = 'Prepaid';
GO

-- 9. Create recharge summary view

CREATE OR ALTER VIEW dbo.vw_recharge_summary
AS
SELECT
    s.SubscriberID,
    s.SubscriberName,
    COUNT(r.RechargeID) AS TotalRecharges,
    ISNULL(SUM(r.Amount), 0) AS TotalRechargeAmount,
    ISNULL(AVG(r.Amount), 0) AS AverageRechargeAmount,
    MAX(r.RechargeDate) AS LastRechargeDate
FROM dbo.Subscribers s
LEFT JOIN dbo.RechargeHistory r
    ON s.SubscriberID = r.SubscriberID
WHERE s.SubscriberType = 'Prepaid'
GROUP BY
    s.SubscriberID,
    s.SubscriberName;
GO

-- 10. Apply row-level hiding through permissions

CREATE ROLE PrepaidViewer;
GO

GRANT SELECT ON dbo.vw_prepaid_subscribers
TO PrepaidViewer;

GRANT SELECT ON dbo.vw_recharge_summary
TO PrepaidViewer;

DENY SELECT ON dbo.Subscribers
TO PrepaidViewer;

DENY SELECT ON dbo.RechargeHistory
TO PrepaidViewer;
GO

-- 11. Demonstrate restricted access

CREATE USER PrepaidTestUser WITHOUT LOGIN;
GO

ALTER ROLE PrepaidViewer
ADD MEMBER PrepaidTestUser;
GO

EXECUTE AS USER = 'PrepaidTestUser';

SELECT * FROM dbo.vw_prepaid_subscribers;

SELECT * FROM dbo.vw_recharge_summary;

REVERT;
GO

-- 12. Display results

PRINT 'PREPAID SUBSCRIBERS';

SELECT * FROM dbo.vw_prepaid_subscribers;

PRINT 'RECHARGE SUMMARY';

SELECT * FROM dbo.vw_recharge_summary;
GO
