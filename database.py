from motor.motor_asyncio import AsyncIOMotorClient
from config import settings


class Database:
    client: AsyncIOMotorClient = None
    database = None


db = Database()


async def connect_to_mongo():
    db.client = AsyncIOMotorClient(settings.mongodb_url)
    db.database = db.client[settings.database_name]
    print("Connected to MongoDB.")


async def close_mongo_connection():
    if db.client:
        db.client.close()
        print("Disconnected from MongoDB.")


def get_collection(collection_name: str):
    if db.database is None:
        raise RuntimeError("Database connection not established. Please call connect_to_mongo() first.")
    return db.database[collection_name] 