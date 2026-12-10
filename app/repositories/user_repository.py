import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.abstractions.errors import UserAlreadyExistsError
from app.models.users import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(
        self,
        *,
        email: str,
        username: str,
        password_hash: str,
    ) -> User:
        user = User(
            email=email.lower(),
            username=username,
            password_hash=password_hash,
        )
        self._session.add(user)
        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise UserAlreadyExistsError("Email or username already in use") from exc
        return user

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self._session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_for_update(self, user_id: uuid.UUID) -> User | None:
        result = await self._session.execute(
            select(User).where(User.id == user_id).with_for_update()
        )
        return result.scalar_one_or_none()

    def update(self, user: User, fields: dict[str, Any]) -> None:
        for name, value in fields.items():
            setattr(user, name, value)

    async def get_by_username(self, username: str) -> User | None:
        result = await self._session.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()

    async def exists_by_email_or_username(self, email: str, username: str) -> bool:
        result = await self._session.execute(
            select(User.id).where(
                (User.email == email.lower()) | (User.username == username)
            )
        )
        return result.first() is not None
