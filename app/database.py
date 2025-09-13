from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pymongo import ASCENDING
import os

load_dotenv()

MONGO_URL = os.getenv("MONGO_URI")
DB_NAME = "assessment_db"

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

# Employees collection
employees_collection = db["employees"]

# Create index on employee_id
async def init_indexes():
    await employees_collection.create_index([("employee_id", ASCENDING)], unique=True)
