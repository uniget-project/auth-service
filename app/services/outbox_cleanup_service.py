from datetime import datetime, timedelta, timezone

from app.abstractions.outbox import EVENT_STREAMS, IOutboxCleaner, IStreamTrimmer


class OutboxCleanupService:
    def __init__(self, outbox: IOutboxCleaner, streams: IStreamTrimmer) -> None:
        self._outbox = outbox
        self._streams = streams

    async def cleanup(self, retention: timedelta) -> int:
        cutoff = datetime.now(timezone.utc) - retention
        for stream in EVENT_STREAMS:
            await self._streams.trim_before(stream, cutoff)
        return await self._outbox.delete_published_before(cutoff)
