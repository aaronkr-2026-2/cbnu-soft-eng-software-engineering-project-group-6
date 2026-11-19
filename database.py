import os
from pathlib import Path
import certifi
from pymongo import MongoClient
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise ValueError("MONGO_URI is missing from the .env file")

client = MongoClient(
    MONGO_URI,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=10000
)

db = client["habit_builder"]
habits_collection = db["habits"]


def get_habits():
    """Get all habits from MongoDB."""
    return list(habits_collection.find({}, {"_id": 0}))


def save_habit(habit):
    """Save a new habit."""
    habits_collection.insert_one(habit)


def update_habit(habit_id, updated_data):
    """Update a habit by its ID."""
    from bson import ObjectId

    habits_collection.update_one(
        {"_id": ObjectId(habit_id)},
        {"$set": updated_data}
    )


def delete_habit(habit_id):
    """Delete a habit by its ID."""
    from bson import ObjectId

    habits_collection.delete_one(
        {"_id": ObjectId(habit_id)}
    )
