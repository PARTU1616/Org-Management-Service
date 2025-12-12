from pymongo import MongoClient
from config import Config

class Database:
    client = None
    db = None

    @classmethod
    def initialize(cls):
        try:
            cls.client = MongoClient(Config.MONGO_URI)
            cls.db = cls.client[Config.DB_NAME]
            print(f"Connected to MongoDB: {Config.DB_NAME}")
        except Exception as e:
            print(f"Database Connection Error: {e}")

    @classmethod
    def get_collection(cls, collection_name):
        if cls.db is None:
            cls.initialize()
        return cls.db[collection_name]

# Auto-initialize on import
Database.initialize()