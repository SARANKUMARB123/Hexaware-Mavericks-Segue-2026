IF DB_ID('LearningPlatformDB') IS NULL CREATE DATABASE LearningPlatformDB;
GO
USE LearningPlatformDB;
GO
DROP VIEW IF EXISTS dbo.vw_learner_progress;
DROP TABLE IF EXISTS dbo.Enrolments;
DROP TABLE IF EXISTS dbo.Learners;
CREATE TABLE dbo.Learners(learner_id INT PRIMARY KEY, name NVARCHAR(100) NOT NULL);
CREATE TABLE dbo.Enrolments(learner_id INT REFERENCES dbo.Learners(learner_id), course NVARCHAR(100), progress INT CHECK(progress BETWEEN 0 AND 100), PRIMARY KEY(learner_id,course));
DECLARE @i INT=1;
WHILE @i<=50 BEGIN
 INSERT dbo.Learners VALUES(@i, CONCAT('Learner ',@i));
 INSERT dbo.Enrolments VALUES(@i,'Python',@i*2);
 SET @i=@i+1;
END;
GO
CREATE VIEW dbo.vw_learner_progress AS SELECT l.learner_id,l.name,e.course,e.progress FROM dbo.Learners l JOIN dbo.Enrolments e ON l.learner_id=e.learner_id;
GO
