import uuid
from typing import Any, runtime_checkable, Protocol
from app.models.users import User


@runtime_checkable
class IUserRepository(Protocol):
    async def add(
        self,
        *,
        email: str,
        username: str,
        password_hash: str,
    ) -> User: ...

    async def get_by_id(self, user_id: uuid.UUID) -> User | None: ...
    async def get_by_username(self, username: str) -> User | None: ...
    async def exists_by_email_or_username(self, email: str, username: str) -> bool: ...


@runtime_checkable
class IUserEditor(Protocol):
    async def get_for_update(self, user_id: uuid.UUID) -> User | None: ...
    def update(self, user: User, fields: dict[str, Any]) -> None: ...


@runtime_checkable
class IBlockedUsers(Protocol):
    async def add(self, user_id: uuid.UUID) -> None: ...
    async def remove(self, user_id: uuid.UUID) -> None: ...
