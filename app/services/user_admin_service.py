import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

from app.abstractions.errors import SelfModificationError, UserNotFoundError
from app.abstractions.outbox import USER_BLOCKED, USER_UNBLOCKED, IEventOutbox
from app.abstractions.transaction import ITransaction
from app.abstractions.users import IBlockedUsers, IUserEditor, IUserFinder
from app.models.users import User
from app.schemas.enums import Role
from app.services._cursor import decode_cursor, encode_cursor


@dataclass(slots=True)
class UserPage:
    items: list[User]
    next_cursor: str | None


class UserAdminService:
    def __init__(
        self,
        users: IUserEditor,
        finder: IUserFinder,
        blocked: IBlockedUsers,
        outbox: IEventOutbox,
        transaction: ITransaction,
    ) -> None:
        self._users = users
        self._finder = finder
        self._blocked = blocked
        self._outbox = outbox
        self._transaction = transaction

    async def list_users(
        self,
        *,
        limit: int,
        q: str | None = None,
        role: Role | None = None,
        blocked: bool | None = None,
        cursor: str | None = None,
    ) -> UserPage:
        before = decode_cursor(cursor) if cursor else None
        items = await self._finder.search(
            limit=limit + 1, q=q, role=role, blocked=blocked, before=before
        )
        next_cursor = None
        if len(items) > limit:
            items = items[:limit]
            last = items[-1]
            next_cursor = encode_cursor(last.created_at, last.id)
        return UserPage(items=items, next_cursor=next_cursor)

    async def get(self, user_id: uuid.UUID) -> User:
        user = await self._finder.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError("User not found")
        return user

    async def set_role(self, admin_id: uuid.UUID, user_id: uuid.UUID, role: Role) -> User:
        if admin_id == user_id:
            raise SelfModificationError("You cannot change your own role")
        user = await self._get(user_id)
        self._users.update(user, {"role": role})
        await self._transaction.commit()
        return user

    async def block(self, admin_id: uuid.UUID, user_id: uuid.UUID) -> User:
        if admin_id == user_id:
            raise SelfModificationError("You cannot block yourself")
        user = await self._get(user_id)
        if user.blocked_at is None:
            self._users.update(user, {"blocked_at": datetime.now(timezone.utc)})
            self._outbox.add(USER_BLOCKED, {"user_id": str(user.id), "email": user.email})
            await self._transaction.commit()
        await self._blocked.add(user.id)
        return user

    async def unblock(self, user_id: uuid.UUID) -> User:
        user = await self._get(user_id)
        if user.blocked_at is not None:
            self._users.update(user, {"blocked_at": None})
            self._outbox.add(USER_UNBLOCKED, {"user_id": str(user.id)})
            await self._transaction.commit()
        await self._blocked.remove(user.id)
        return user

    async def set_student(self, user_id: uuid.UUID, university_id: uuid.UUID) -> User:
        user = await self._get(user_id)
        self._users.update(
            user,
            {
                "student_university_id": university_id,
                "student_since": datetime.now(timezone.utc),
            },
        )
        await self._transaction.commit()
        return user

    async def remove_student(self, user_id: uuid.UUID) -> User:
        user = await self._get(user_id)
        self._users.update(user, {"student_university_id": None, "student_since": None})
        await self._transaction.commit()
        return user

    async def _get(self, user_id: uuid.UUID) -> User:
        user = await self._users.get_for_update(user_id)
        if user is None:
            raise UserNotFoundError("User not found")
        return user
