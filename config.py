import os

class Config:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    DB_NAME = "master_org_db"
    
    # Secret key for JWT encoding
    SECRET_KEY = os.getenv("SECRET_KEY", "_super_secret_key_2024")