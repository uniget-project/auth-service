import asyncio
import logging
import signal
from datetime import timedelta

from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.db.session import engine
from app.use_cases.workers import outbox_cleanup_scope, outbox_relay_scope

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(f"{settings.SERVICE_NAME}.outbox")

CLEANUP_INTERVAL_SEC = 3600


async def run() -> None:
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stop.set)

    redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    retention = timedelta(days=settings.OUTBOX_RETENTION_DAYS)
    next_cleanup = loop.time()
    logger.info("outbox relay started")
    try:
        while not stop.is_set():
            if loop.time() >= next_cleanup:
                next_cleanup = loop.time() + CLEANUP_INTERVAL_SEC
                try:
                    async with outbox_cleanup_scope(redis) as cleanup:
                        deleted = await cleanup.cleanup(retention)
                    logger.info("deleted %s published events", deleted)
                except (RedisError, SQLAlchemyError):
                    logger.exception("outbox cleanup failed")
            try:
                async with outbox_relay_scope(redis) as relay:
                    sent = await relay.relay(settings.OUTBOX_BATCH_SIZE)
            except (RedisError, SQLAlchemyError):
                logger.exception("outbox relay failed")
                sent = 0
            if sent:
                logger.info("published %s events", sent)
            else:
                await asyncio.sleep(settings.OUTBOX_IDLE_SEC)
    finally:
        await redis.aclose()
        await engine.dispose()
    logger.info("outbox relay stopped")


if __name__ == "__main__":
    asyncio.run(run())
