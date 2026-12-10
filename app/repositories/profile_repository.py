import uuid
from typing import Any

from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.profiles import ApplicantProfile


class ProfileRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, user_id: uuid.UUID) -> ApplicantProfile | None:
        return await self._session.get(ApplicantProfile, user_id)

    async def upsert(
        self, user_id: uuid.UUID, fields: dict[str, Any]
    ) -> ApplicantProfile:
        stmt = insert(ApplicantProfile).values(user_id=user_id, **fields)
        result = await self._session.execute(
            stmt.on_conflict_do_update(
                index_elements=[ApplicantProfile.user_id],
                set_={**fields, "updated_at": func.now()},
            ).returning(ApplicantProfile)
        )
        profile = result.scalar_one()
        await self._session.commit()
        return profile
