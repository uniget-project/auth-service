from contextlib import asynccontextmanager
from typing import AsyncIterator

from redis.asyncio import Redis

from app.db.session import async_session_maker
from app.repositories.event_publisher import RedisEventPublisher
from app.repositories.outbox_repository import OutboxRepository
from app.services.outbox_relay_service import OutboxRelayService


@asynccontextmanager
async def outbox_relay_scope(redis: Redis) -> AsyncIterator[OutboxRelayService]:
    async with async_session_maker() as session:
        yield OutboxRelayService(
            outbox=OutboxRepository(session), publisher=RedisEventPublisher(redis)
        )
