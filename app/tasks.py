from datetime import datetime, timezone
from celery import Celery
from sqlalchemy import select, delete
import asyncio
from app.config import settings
from app.database import async_session
from app.models.link import Link


celery_app = Celery("tasls", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task
def cleanup_expired_links():
    asyncio.run(_cleanup())

async def _cleanup():
    async with async_session() as session:
        result = await session.execute(
            delete(Link).where(Link.expires_at < datetime.now(timezone.utc))
        )
        await session.commit()
        print(f"Deleted {result.rowcount} expired links")