import uuid
from typing import Any, Protocol, runtime_checkable

from app.models.profiles import ApplicantProfile, ExamResult


@runtime_checkable
class IProfileRepository(Protocol):
    async def get(self, user_id: uuid.UUID) -> ApplicantProfile | None: ...

    async def upsert(
        self, user_id: uuid.UUID, fields: dict[str, Any]
    ) -> ApplicantProfile: ...


@runtime_checkable
class IExamResultRepository(Protocol):
    async def list_by_user(self, user_id: uuid.UUID) -> list[ExamResult]: ...

    async def get(
        self, user_id: uuid.UUID, result_id: uuid.UUID
    ) -> ExamResult | None: ...

    async def create(self, user_id: uuid.UUID, fields: dict[str, Any]) -> ExamResult: ...

    async def update(self, result: ExamResult, fields: dict[str, Any]) -> ExamResult: ...

    async def delete(self, result: ExamResult) -> None: ...
