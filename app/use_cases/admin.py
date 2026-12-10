from fastapi import Depends

from app.db.redis import RedisDep
from app.repositories.blocked_users import BlockedUsersRepository
from app.repositories.outbox_repository import OutboxRepository
from app.repositories.transaction import SessionTransaction
from app.repositories.user_repository import UserRepository
from app.services.user_admin_service import UserAdminService
from app.use_cases.users import (
    get_outbox_repository,
    get_transaction,
    get_user_repository,
)


def get_blocked_users(redis: RedisDep) -> BlockedUsersRepository:
    return BlockedUsersRepository(redis)


def get_user_admin_service(
    users: UserRepository = Depends(get_user_repository),
    blocked: BlockedUsersRepository = Depends(get_blocked_users),
    outbox: OutboxRepository = Depends(get_outbox_repository),
    transaction: SessionTransaction = Depends(get_transaction),
) -> UserAdminService:
    return UserAdminService(
        users=users,
        finder=users,
        blocked=blocked,
        outbox=outbox,
        transaction=transaction,
    )
