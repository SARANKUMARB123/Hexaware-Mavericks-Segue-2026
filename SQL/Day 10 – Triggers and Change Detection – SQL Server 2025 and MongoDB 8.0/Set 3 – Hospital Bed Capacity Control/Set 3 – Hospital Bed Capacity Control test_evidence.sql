-- Run after triggers.sql, once on the fresh sample database.
USE HospitalDB;
GO
SET NOCOUNT ON;
PRINT 'Test 1: Initial occupancy';
SELECT * FROM dbo.wards ORDER BY ward_id;

PRINT 'Test 2: Batch insert with insufficient capacity';
DECLARE @before INT = (SELECT COUNT(*) FROM dbo.admission_audit);
DECLARE @rejected BIT = 0;
BEGIN TRY
    -- General has only one free bed. The second row exceeds capacity.
    -- The ICU row would fit, but the entire statement must fail.
    INSERT dbo.admissions (ward_id, patient_name)
    VALUES (1, 'Batch A'), (1, 'Batch B'), (2, 'Batch C');
END TRY
BEGIN CATCH
    IF ERROR_NUMBER() <> 50001 THROW;
    SET @rejected = 1;
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
SELECT CASE WHEN @rejected = 1
    AND NOT EXISTS (SELECT 1 FROM dbo.admissions WHERE patient_name LIKE 'Batch %')
    AND (SELECT COUNT(*) FROM dbo.admission_audit) = @before
    AND (SELECT occupied_beds FROM dbo.wards WHERE ward_id = 1) = 2
    AND (SELECT occupied_beds FROM dbo.wards WHERE ward_id = 2) = 1
    THEN 'PASS' ELSE 'FAIL' END AS BatchAtomicity;
SELECT * FROM dbo.wards ORDER BY ward_id;
GO
PRINT 'Test 3: Fill General ward and reject another admission';
INSERT dbo.admissions (ward_id, patient_name) VALUES (1, 'Patient D');
BEGIN TRY
    INSERT dbo.admissions (ward_id, patient_name) VALUES (1, 'Overflow');
    SELECT 'FAIL' AS FullWardTest;
END TRY
BEGIN CATCH
    IF ERROR_NUMBER() <> 50001 THROW;
    SELECT 'PASS' AS FullWardTest, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
PRINT 'Test 4: Transfer a patient to ICU, then delete an admission';
UPDATE dbo.admissions SET ward_id = 2 WHERE patient_name = 'Patient D';
DELETE dbo.admissions WHERE patient_name = 'Patient B';
SELECT * FROM dbo.wards ORDER BY ward_id;
SELECT * FROM dbo.admissions ORDER BY admission_id;
SELECT * FROM dbo.admission_audit ORDER BY audit_id;
SELECT action_type, COUNT(*) AS audit_count FROM dbo.admission_audit GROUP BY action_type;
SELECT CASE WHEN NOT EXISTS (
    SELECT 1 FROM dbo.wards AS w
    WHERE w.occupied_beds <> (SELECT COUNT(*) FROM dbo.admissions AS a WHERE a.ward_id = w.ward_id)
) THEN 'PASS' ELSE 'FAIL' END AS OccupancyConsistency;
GO
-- Expected: General 1/3, ICU 2/2; audit INSERT 4, UPDATE 1, DELETE 1.
-- Capture actual SSMS result grids as evidence.
