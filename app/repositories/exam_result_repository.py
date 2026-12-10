import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.abstractions.errors import ExamResultExistsError
from app.models.profiles import ExamResult


class ExamResultRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_user(self, user_id: uuid.UUID) -> list[ExamResult]:
        result = await self._session.execute(
            select(ExamResult)
            .where(ExamResult.user_id == user_id)
            .order_by(ExamResult.created_at)
        )
        return list(result.scalars().all())

    async def get(
        self, user_id: uuid.UUID, result_id: uuid.UUID
    ) -> ExamResult | None:
        result = await self._session.execute(
            select(ExamResult).where(
                ExamResult.id == result_id, ExamResult.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def create(self, user_id: uuid.UUID, fields: dict[str, Any]) -> ExamResult:
        exam = ExamResult(user_id=user_id, **fields)
        self._session.add(exam)
        await self._commit()
        return exam

    async def update(self, result: ExamResult, fields: dict[str, Any]) -> ExamResult:
        for name, value in fields.items():
            setattr(result, name, value)
        await self._commit()
        return result

    async def delete(self, result: ExamResult) -> None:
        await self._session.delete(result)
        await self._session.commit()

    async def _commit(self) -> None:
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise ExamResultExistsError("Result for this exam and subject already exists") from exc
