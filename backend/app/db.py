from pymongo import MongoClient
from .config import MONGO_DB, MONGO_URI

client = MongoClient(MONGO_URI)

def get_db():
    return client[MONGO_DB]
