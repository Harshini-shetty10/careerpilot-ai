"""
MongoDB Atlas connection using Motor (async driver).
Import `db` anywhere you need collection access.
"""
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

client = AsyncIOMotorClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000, tz_aware=True)
db = client[settings.MONGODB_DB_NAME]

# Collections
users_collection = db["users"]
resumes_collection = db["resumes"]
job_descriptions_collection = db["job_descriptions"]
analyses_collection = db["analyses"]
interview_history_collection = db["interview_history"]


async def ping_database():
    """Health check used at startup and by /health endpoint."""
    await client.admin.command("ping")
    return True
