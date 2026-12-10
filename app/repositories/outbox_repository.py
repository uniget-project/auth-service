import uuid
from datetime import datetime, timezone

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.outbox import OutboxEvent


class OutboxRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def add(self, event_type: str, fields: dict[str, str]) -> None:
        event_id = uuid.uuid4()
        self._session.add(
            OutboxEvent(
                id=event_id,
                event_type=event_type,
                payload={
                    "event_id": str(event_id),
                    **fields,
                    "occurred_at": datetime.now(timezone.utc).isoformat(),
                },
            )
        )

    async def take_pending(self, limit: int) -> list[OutboxEvent]:
        result = await self._session.execute(
            select(OutboxEvent)
            .where(OutboxEvent.published_at.is_(None))
            .order_by(OutboxEvent.created_at)
            .limit(limit)
            .with_for_update(skip_locked=True)
        )
        return list(result.scalars().all())

    async def mark_published(self, events: list[OutboxEvent]) -> None:
        await self._session.execute(
            update(OutboxEvent)
            .where(OutboxEvent.id.in_([event.id for event in events]))
            .values(published_at=func.now())
        )
        await self._session.commit()

    async def delete_published_before(self, cutoff: datetime) -> int:
        result = await self._session.execute(
            delete(OutboxEvent).where(OutboxEvent.published_at < cutoff)
        )
        await self._session.commit()
        return result.rowcount
