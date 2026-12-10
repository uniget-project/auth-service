from redis.asyncio import Redis


class RedisEventPublisher:
    def __init__(self, redis: Redis) -> None:
        self._r = redis

    async def publish(self, stream: str, fields: dict[str, str]) -> None:
        await self._r.xadd(stream, fields, maxlen=100_000, approximate=True)
