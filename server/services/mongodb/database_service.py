from server.db.mongo import close_mongo, get_mongo_db


class MongoDatabaseService:
    def get_database(self):
        return get_mongo_db()

    async def close(self):
        await close_mongo()
