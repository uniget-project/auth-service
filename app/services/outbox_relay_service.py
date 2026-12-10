from app.abstractions.outbox import IEventPublisher, IOutboxRepository


class OutboxRelayService:
    def __init__(self, outbox: IOutboxRepository, publisher: IEventPublisher) -> None:
        self._outbox = outbox
        self._publisher = publisher

    async def relay(self, limit: int) -> int:
        events = await self._outbox.take_pending(limit)
        if not events:
            return 0
        for event in events:
            await self._publisher.publish(event.event_type, event.payload)
        await self._outbox.mark_published(events)
        return len(events)
