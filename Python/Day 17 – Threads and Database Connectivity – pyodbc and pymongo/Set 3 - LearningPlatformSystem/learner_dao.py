from connections import sql_connection, retry

class LearnerDAO:
    def get_progress(self, learner_id):
        def read():
            with sql_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT learner_id,name,course,progress FROM dbo.vw_learner_progress WHERE learner_id=?', learner_id)
                columns = [c[0] for c in cursor.description]
                return [dict(zip(columns,row)) for row in cursor.fetchall()]
        return retry(read)

class LearningService:
    def __init__(self, dao, repository):
        self.dao = dao
        self.repository = repository

    def learner_summary(self, learner_id):
        return {'learner_id':learner_id,'progress':self.dao.get_progress(learner_id),'feedback':self.repository.find(learner_id)}
