from typing import Any

from pymongo import ASCENDING, AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings


async def connect_mongo(settings: Settings) -> tuple[AsyncMongoClient[dict[str, Any]], AsyncDatabase]:
    client: AsyncMongoClient[dict[str, Any]] = AsyncMongoClient(
        settings.mongodb_uri,
        serverSelectionTimeoutMS=5000,
    )
    await client.admin.command("ping")
    db = client[settings.mongodb_db]

    await db.ai_jobs.create_index([("job_id", ASCENDING)], unique=True)
    await db.ai_jobs.create_index([("created_at", ASCENDING)])
    return client, db


async def close_mongo(client: AsyncMongoClient[dict[str, Any]]) -> None:
    await client.close()
