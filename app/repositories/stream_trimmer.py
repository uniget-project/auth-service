from datetime import datetime

from redis.asyncio import Redis


class RedisStreamTrimmer:
    def __init__(self, redis: Redis) -> None:
        self._r = redis

    async def trim_before(self, stream: str, cutoff: datetime) -> int:
        return await self._r.xtrim(
            stream, minid=int(cutoff.timestamp() * 1000), approximate=False
        )
