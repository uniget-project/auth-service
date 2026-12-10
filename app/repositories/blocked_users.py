import uuid

from redis.asyncio import Redis

from app.core.config import settings


class BlockedUsersRepository:
    def __init__(self, redis: Redis) -> None:
        self._r = redis

    async def add(self, user_id: uuid.UUID) -> None:
        await self._r.sadd(settings.BLOCKED_USERS_KEY, str(user_id))

    async def remove(self, user_id: uuid.UUID) -> None:
        await self._r.srem(settings.BLOCKED_USERS_KEY, str(user_id))
