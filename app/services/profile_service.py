import uuid
from typing import Any

from app.abstractions.errors import (
    ExamResultNotFoundError,
    InvalidGpaError,
)
from app.abstractions.profiles import IExamResultRepository, IProfileRepository
from app.models.profiles import ApplicantProfile, ExamResult


class ProfileService:
    def __init__(
        self, profiles: IProfileRepository, exams: IExamResultRepository
    ) -> None:
        self._profiles = profiles
        self._exams = exams

    async def get(
        self, user_id: uuid.UUID
    ) -> tuple[ApplicantProfile | None, list[ExamResult]]:
        return await self._profiles.get(user_id), await self._exams.list_by_user(user_id)

    async def update(
        self, user_id: uuid.UUID, fields: dict[str, Any]
    ) -> tuple[ApplicantProfile, list[ExamResult]]:
        _check_gpa(fields)
        if "budget" in fields:
            budget = fields.pop("budget") or {"amount": None, "currency": None}
            fields["budget_amount"] = budget["amount"]
            fields["budget_currency"] = budget["currency"]
        profile = await self._profiles.upsert(user_id, fields)
        return profile, await self._exams.list_by_user(user_id)

    async def add_exam(self, user_id: uuid.UUID, fields: dict[str, Any]) -> ExamResult:
        return await self._exams.create(user_id, fields)

    async def update_exam(
        self, user_id: uuid.UUID, result_id: uuid.UUID, fields: dict[str, Any]
    ) -> ExamResult:
        exam = await self._get_exam(user_id, result_id)
        return await self._exams.update(exam, fields)

    async def delete_exam(self, user_id: uuid.UUID, result_id: uuid.UUID) -> None:
        await self._exams.delete(await self._get_exam(user_id, result_id))

    async def _get_exam(self, user_id: uuid.UUID, result_id: uuid.UUID) -> ExamResult:
        exam = await self._exams.get(user_id, result_id)
        if exam is None:
            raise ExamResultNotFoundError("Exam result not found")
        return exam


def _check_gpa(fields: dict[str, Any]) -> None:
    if ("gpa" in fields) != ("gpa_scale" in fields):
        raise InvalidGpaError("gpa and gpa_scale must be set together")
    gpa, scale = fields.get("gpa"), fields.get("gpa_scale")
    if (gpa is None) != (scale is None):
        raise InvalidGpaError("gpa and gpa_scale must be set together")
    if gpa is not None and gpa > scale:
        raise InvalidGpaError("gpa must not exceed gpa_scale")
