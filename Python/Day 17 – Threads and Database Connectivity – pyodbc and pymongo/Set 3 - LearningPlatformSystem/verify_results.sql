USE LearningPlatformDB;
SELECT COUNT(*) AS learners FROM dbo.Learners;
SELECT * FROM dbo.vw_learner_progress WHERE learner_id=1;
