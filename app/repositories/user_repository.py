import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import or_, select, tuple_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.abstractions.errors import UserAlreadyExistsError
from app.models.users import User
from app.schemas.enums import Role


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

    async def search(
        self,
        *,
        limit: int,
        q: str | None = None,
        role: Role | None = None,
        blocked: bool | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[User]:
        stmt = select(User)
        if q:
            stmt = stmt.where(
                or_(
                    User.username.icontains(q, autoescape=True),
                    User.email.icontains(q, autoescape=True),
                )
            )
        if role is not None:
            stmt = stmt.where(User.role == role)
        if blocked is not None:
            stmt = stmt.where(
                User.blocked_at.is_not(None) if blocked else User.blocked_at.is_(None)
            )
        if before is not None:
            stmt = stmt.where(tuple_(User.created_at, User.id) < tuple_(*before))
        stmt = stmt.order_by(User.created_at.desc(), User.id.desc()).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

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
