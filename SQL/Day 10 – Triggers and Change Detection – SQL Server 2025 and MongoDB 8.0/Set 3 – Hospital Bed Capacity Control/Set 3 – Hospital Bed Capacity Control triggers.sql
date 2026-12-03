-- Run once in SQL Server Management Studio on a fresh database.
CREATE DATABASE HospitalDB;
GO
USE HospitalDB;
GO
CREATE TABLE dbo.wards (
    ward_id INT PRIMARY KEY,
    ward_name VARCHAR(80) NOT NULL,
    capacity INT NOT NULL CHECK (capacity > 0),
    occupied_beds INT NOT NULL DEFAULT 0,
    CHECK (occupied_beds >= 0 AND occupied_beds <= capacity)
);
CREATE TABLE dbo.admissions (
    admission_id INT IDENTITY PRIMARY KEY,
    ward_id INT NOT NULL REFERENCES dbo.wards(ward_id),
    patient_name VARCHAR(100) NOT NULL,
    admitted_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE TABLE dbo.admission_audit (
    audit_id BIGINT IDENTITY PRIMARY KEY,
    admission_id INT NOT NULL,
    action_type VARCHAR(10) NOT NULL,
    old_ward_id INT NULL,
    new_ward_id INT NULL,
    old_patient_name VARCHAR(100) NULL,
    new_patient_name VARCHAR(100) NULL,
    old_admitted_at DATETIME2 NULL,
    new_admitted_at DATETIME2 NULL,
    changed_by SYSNAME NOT NULL,
    changed_at DATETIME2 NOT NULL
);
INSERT dbo.wards (ward_id, ward_name, capacity)
VALUES (1, 'General', 3), (2, 'ICU', 2);
GO
-- Maintain occupancy for inserts, transfers and deletions.
-- Atomic updates of ward counters serialize competing admissions.
CREATE OR ALTER TRIGGER dbo.trg_check_capacity
ON dbo.admissions
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @changes TABLE (ward_id INT PRIMARY KEY, bed_change INT);

    INSERT @changes (ward_id, bed_change)
    SELECT ward_id, SUM(bed_change)
    FROM (
        SELECT ward_id, 1 AS bed_change FROM inserted
        UNION ALL
        SELECT ward_id, -1 FROM deleted
    ) AS changes
    GROUP BY ward_id
    HAVING SUM(bed_change) <> 0;

    DECLARE @expected INT = (SELECT COUNT(*) FROM @changes);
    DECLARE @updated INT;

    UPDATE w
    SET occupied_beds = w.occupied_beds + c.bed_change
    FROM dbo.wards AS w
    JOIN @changes AS c ON c.ward_id = w.ward_id
    WHERE w.occupied_beds + c.bed_change BETWEEN 0 AND w.capacity;
    SET @updated = @@ROWCOUNT;

    IF @updated <> @expected
        THROW 50001, 'Admission rejected: ward capacity exceeded or occupancy is inconsistent.', 1;
END;
GO
-- Audit each affected admission, not just one row per statement.
CREATE OR ALTER TRIGGER dbo.trg_admission_audit
ON dbo.admissions
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.admission_audit (
        admission_id, action_type, old_ward_id, new_ward_id,
        old_patient_name, new_patient_name, old_admitted_at,
        new_admitted_at, changed_by, changed_at
    )
    SELECT COALESCE(i.admission_id, d.admission_id),
        CASE WHEN d.admission_id IS NULL THEN 'INSERT'
             WHEN i.admission_id IS NULL THEN 'DELETE'
             ELSE 'UPDATE' END,
        d.ward_id, i.ward_id, d.patient_name, i.patient_name,
        d.admitted_at, i.admitted_at, ORIGINAL_LOGIN(), SYSUTCDATETIME()
    FROM inserted AS i
    FULL OUTER JOIN deleted AS d ON i.admission_id = d.admission_id;
END;
GO
-- Run capacity validation before audit logging for each operation.
EXEC sys.sp_settriggerorder @triggername = N'dbo.trg_check_capacity', @order = 'First', @stmttype = 'INSERT';
EXEC sys.sp_settriggerorder @triggername = N'dbo.trg_check_capacity', @order = 'First', @stmttype = 'UPDATE';
EXEC sys.sp_settriggerorder @triggername = N'dbo.trg_check_capacity', @order = 'First', @stmttype = 'DELETE';
GO
-- Ordinary admission staff cannot directly change occupancy or audit history.
CREATE ROLE AdmissionStaff;
GRANT SELECT ON dbo.wards TO AdmissionStaff;
GRANT SELECT, INSERT, UPDATE, DELETE ON dbo.admissions TO AdmissionStaff;
GRANT SELECT ON dbo.admission_audit TO AdmissionStaff;
DENY INSERT, UPDATE, DELETE ON dbo.wards TO AdmissionStaff;
DENY INSERT, UPDATE, DELETE ON dbo.admission_audit TO AdmissionStaff;
GO
-- Initial admissions: General has two occupied beds; ICU has one.
INSERT dbo.admissions (ward_id, patient_name)
VALUES (1, 'Patient A'), (1, 'Patient B'), (2, 'Patient C');
GO
