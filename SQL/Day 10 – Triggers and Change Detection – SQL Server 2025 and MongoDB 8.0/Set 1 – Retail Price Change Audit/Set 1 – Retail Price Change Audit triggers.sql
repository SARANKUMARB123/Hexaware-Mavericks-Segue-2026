
CREATE DATABASE RetailDB;
GO

USE RetailDB;
GO

-- 1. Create product price table

CREATE TABLE dbo.product_price (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    cost_price DECIMAL(10,2) NOT NULL
        CHECK (cost_price >= 0),
    selling_price DECIMAL(10,2) NOT NULL,
    CONSTRAINT CK_PriceAboveCost
        CHECK (selling_price >= cost_price)
);
GO

-- 2. Create price audit table

CREATE TABLE dbo.price_audit (
    audit_id INT IDENTITY(1,1) PRIMARY KEY,
    product_id INT NOT NULL,
    old_price DECIMAL(10,2),
    new_price DECIMAL(10,2),
    changed_by NVARCHAR(128),
    changed_at DATETIME2 DEFAULT SYSUTCDATETIME(),
    action_type VARCHAR(20),
    remarks VARCHAR(255)
);
GO

-- 3. Insert sample products

INSERT INTO dbo.product_price VALUES
(101, 'Laptop', 30000, 40000),
(102, 'Mobile', 10000, 15000),
(103, 'Keyboard', 500, 800),
(104, 'Mouse', 300, 500),
(105, 'Monitor', 7000, 10000);
GO

-- =============================================
-- 4. AFTER UPDATE TRIGGER
-- =============================================

CREATE OR ALTER TRIGGER dbo.trg_price_audit
ON dbo.product_price
AFTER UPDATE
AS
BEGIN

    SET NOCOUNT ON;

    INSERT INTO dbo.price_audit
    (
        product_id,
        old_price,
        new_price,
        changed_by,
        changed_at,
        action_type,
        remarks
    )
    SELECT
        i.product_id,
        d.selling_price,
        i.selling_price,
        ORIGINAL_LOGIN(),
        SYSUTCDATETIME(),
        'UPDATED',
        'Price updated successfully'
    FROM inserted i
    INNER JOIN deleted d
        ON i.product_id = d.product_id
    WHERE i.selling_price <> d.selling_price;

END;
GO

-- =============================================
-- 5. INSTEAD OF UPDATE TRIGGER
-- =============================================

CREATE OR ALTER TRIGGER dbo.trg_validate_price
ON dbo.product_price
INSTEAD OF UPDATE
AS
BEGIN

    SET NOCOUNT ON;

    -- Prevent changes to the primary key

    IF UPDATE(product_id)
    BEGIN
        PRINT 'Product ID cannot be modified.';
        RETURN;
    END;

    -- Check whether any proposed price is invalid

    IF EXISTS (
        SELECT 1
        FROM inserted
        WHERE selling_price < cost_price
            OR cost_price < 0
            OR selling_price IS NULL
            OR cost_price IS NULL
    )
    BEGIN

        -- Log rejected price changes

        INSERT INTO dbo.price_audit
        (
            product_id,
            old_price,
            new_price,
            changed_by,
            changed_at,
            action_type,
            remarks
        )
        SELECT
            i.product_id,
            d.selling_price,
            i.selling_price,
            ORIGINAL_LOGIN(),
            SYSUTCDATETIME(),
            'REJECTED',
            'Invalid price or price below cost'
        FROM inserted i
        INNER JOIN deleted d
            ON i.product_id = d.product_id
        WHERE i.selling_price < i.cost_price
            OR i.cost_price < 0
            OR i.selling_price IS NULL
            OR i.cost_price IS NULL;

        PRINT 'Update rejected: Selling price cannot be below cost.';

        -- Reject the entire update statement
        -- without rolling back the audit insert

        RETURN;

    END;

    -- Apply valid updates

    UPDATE p
    SET
        p.product_name = i.product_name,
        p.cost_price = i.cost_price,
        p.selling_price = i.selling_price
    FROM dbo.product_price p
    INNER JOIN inserted i
        ON p.product_id = i.product_id;

    PRINT 'Price validation successful.';

END;
GO

-- =============================================
-- 6. Protect audit records from ordinary users
-- =============================================

CREATE ROLE PriceOperator;
GO

GRANT SELECT ON dbo.product_price
TO PriceOperator;

GRANT UPDATE ON dbo.product_price
TO PriceOperator;

GRANT SELECT ON dbo.price_audit
TO PriceOperator;

DENY INSERT, UPDATE, DELETE ON dbo.price_audit
TO PriceOperator;

DENY ALTER ON OBJECT::dbo.price_audit
TO PriceOperator;

DENY ALTER ON OBJECT::dbo.product_price
TO PriceOperator;
GO

-- 7. Display initial product records

SELECT * FROM dbo.product_price;

SELECT * FROM dbo.price_audit;
GO
