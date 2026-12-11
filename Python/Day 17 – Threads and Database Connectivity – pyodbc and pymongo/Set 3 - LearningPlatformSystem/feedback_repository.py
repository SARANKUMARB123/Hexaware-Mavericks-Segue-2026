from datetime import datetime, timezone
from connections import retry

class FeedbackRepository:
    def __init__(self, client):
        db = client.learning_platform_assignment
        self.feedback = db.feedback
        self.activity = db.activity_logs

    def create(self, document):
        return self.feedback.insert_one(document).inserted_id

    def find(self, learner_id):
        return retry(lambda: list(self.feedback.find({'learner_id': learner_id}, {'_id':0,'learner_id':1,'rating':1,'comment':1}).sort('_id',1)))

    def update(self, fid, comment):
        return self.feedback.update_one({'_id':fid},{'$set':{'comment':comment}}).modified_count

    def delete(self, fid):
        return self.feedback.delete_one({'_id':fid}).deleted_count

    def create_indexes(self):
        self.activity.create_index('event_id', unique=True, name='unique_event')
        self.activity.create_index('created_at', expireAfterSeconds=86400, name='ttl_activity')
        self.feedback.create_index('learner_id')

    def log_activity(self, event_id, learner_id):
        self.activity.insert_one({'event_id':event_id,'learner_id':learner_id,'created_at':datetime.now(timezone.utc)})

    def seed(self):
        for i in range(1,51):
            self.feedback.update_one({'_id':f'sample-{i}'},{'$set':{'learner_id':i,'rating':4,'comment':'Good course'}},upsert=True)
