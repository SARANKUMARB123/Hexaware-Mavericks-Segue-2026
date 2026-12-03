
-- =============================================
-- FILE: cursor.sql
-- =============================================

USE TelecomDB;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

-- 1. Declare variables

DECLARE @SubscriberID INT;
DECLARE @SubscriberName VARCHAR(100);
DECLARE @Balance DECIMAL(10,2);

DECLARE @CursorStart DATETIME2(7);
DECLARE @CursorEnd DATETIME2(7);

DECLARE @SetStart DATETIME2(7);
DECLARE @SetEnd DATETIME2(7);

DECLARE @CursorTime BIGINT;
DECLARE @SetTime BIGINT;

DECLARE @CursorCount INT = 0;
DECLARE @SetCount INT = 0;

-- Store eligible subscribers so both approaches
-- process exactly the same records

SELECT
    SubscriberID,
    SubscriberName,
    Balance
INTO #EligibleSubscribers
FROM dbo.Subscribers
WHERE Balance < 50
    AND SubscriberType = 'Prepaid'
    AND Status = 'Active';

-- =============================================
-- METHOD 1: CURSOR-BASED APPROACH
-- =============================================

SET @CursorStart = SYSDATETIME();

BEGIN TRANSACTION;

DECLARE SubscriberCursor CURSOR LOCAL FAST_FORWARD
FOR
SELECT
    SubscriberID,
    SubscriberName,
    Balance
FROM #EligibleSubscribers;

OPEN SubscriberCursor;

FETCH NEXT FROM SubscriberCursor
INTO @SubscriberID, @SubscriberName, @Balance;

WHILE @@FETCH_STATUS = 0
BEGIN

    INSERT INTO dbo.Notifications
    (
        SubscriberID,
        Message,
        IsRead,
        NotificationDate,
        ProcessingMethod
    )
    VALUES
    (
        @SubscriberID,
        CONCAT(
            'Dear ', @SubscriberName,
            ', your balance is low: ',
            @Balance,
            '. Please recharge.'
        ),
        0,
        SYSDATETIME(),
        'Cursor'
    );

    SET @CursorCount = @CursorCount + 1;

    FETCH NEXT FROM SubscriberCursor
    INTO @SubscriberID, @SubscriberName, @Balance;

END;

CLOSE SubscriberCursor;
DEALLOCATE SubscriberCursor;

COMMIT TRANSACTION;

SET @CursorEnd = SYSDATETIME();

SET @CursorTime = DATEDIFF_BIG(
    MICROSECOND,
    @CursorStart,
    @CursorEnd
);

-- =============================================
-- METHOD 2: SET-BASED APPROACH
-- =============================================

SET @SetStart = SYSDATETIME();

BEGIN TRANSACTION;

INSERT INTO dbo.Notifications
(
    SubscriberID,
    Message,
    IsRead,
    NotificationDate,
    ProcessingMethod
)
SELECT
    SubscriberID,
    CONCAT(
        'Dear ', SubscriberName,
        ', your balance is low: ',
        Balance,
        '. Please recharge.'
    ),
    0,
    SYSDATETIME(),
    'Set-Based'
FROM #EligibleSubscribers;

SET @SetCount = @@ROWCOUNT;

COMMIT TRANSACTION;

SET @SetEnd = SYSDATETIME();

SET @SetTime = DATEDIFF_BIG(
    MICROSECOND,
    @SetStart,
    @SetEnd
);

-- =============================================
-- DISPLAY TIMING COMPARISON
-- =============================================

PRINT 'EXECUTION TIME COMPARISON';

SELECT
    'Cursor-Based' AS Method,
    @CursorCount AS NotificationsInserted,
    @CursorTime AS ExecutionTimeMicroseconds,
    CAST(@CursorTime / 1000.0 AS DECIMAL(18,3))
        AS ExecutionTimeMilliseconds

UNION ALL

SELECT
    'Set-Based',
    @SetCount,
    @SetTime,
    CAST(@SetTime / 1000.0 AS DECIMAL(18,3));

-- Calculate percentage improvement

SELECT
    CASE
        WHEN @CursorTime > 0
        THEN CAST(
            (@CursorTime - @SetTime) * 100.0
            / @CursorTime AS DECIMAL(10,2)
        )
        ELSE NULL
    END AS TimeReductionPercentage;

-- Display faster method

IF @CursorTime > @SetTime
    PRINT 'Set-based approach is faster.';

ELSE IF @CursorTime < @SetTime
    PRINT 'Cursor-based approach is faster in this run.';

ELSE
    PRINT 'Both approaches took the same measured time.';

-- Display low balance subscribers

SELECT *
FROM #EligibleSubscribers;

-- Display generated notifications

SELECT
    n.NotificationID,
    s.SubscriberName,
    n.Message,
    n.IsRead,
    n.ProcessingMethod,
    n.NotificationDate
FROM dbo.Notifications n
JOIN dbo.Subscribers s
    ON n.SubscriberID = s.SubscriberID
ORDER BY n.NotificationID;

DROP TABLE #EligibleSubscribers;
GO
