import logging

from motor.motor_asyncio import AsyncIOMotorClient

from backend.app.core.config import settings

logger = logging.getLogger(__name__)
client: AsyncIOMotorClient | None = None

def get_database():
    global client
    if client is None:
        client = AsyncIOMotorClient(settings.mongodb_uri)
    return client[settings.mongodb_db_name]


async def init_db() -> None:
    db = get_database()
    logger.info("Initializing MongoDB indexes")
    try:
        await db["users"].create_index("email", unique=True)
        await db["profiles"].create_index("user_id")
        await db["jobs"].create_index("title")
        await db["jobs"].create_index("company")
        await db["applications"].create_index("job_id")
        await db["applications"].create_index("user_id")
        await db["feedback"].create_index("application_id")
        await db["feedback"].create_index("job_id")
        logger.info("MongoDB indexes initialized")
    except Exception as exc:  # pragma: no cover - best-effort init for dev
        logger.warning("Could not initialize MongoDB indexes: %s", exc)
        logger.warning("Continuing without MongoDB indexes; database operations may fail until MongoDB is available")
