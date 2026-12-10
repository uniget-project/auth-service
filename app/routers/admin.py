import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.abstractions.errors import (
    InvalidCursorError,
    SelfModificationError,
    UserNotFoundError,
)
from app.core.security.deps import require_admin
from app.schemas.admin import RoleUpdate, StudentUpdate, UserAdminOut, UserAdminPage
from app.schemas.enums import Role
from app.schemas.user import UserPayload
from app.services.user_admin_service import UserAdminService
from app.use_cases.admin import get_user_admin_service

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/users", response_model=UserAdminPage)
async def list_users(
    limit: int = Query(20, ge=1, le=100),
    q: str | None = Query(None, min_length=1, max_length=128),
    role: Role | None = None,
    blocked: bool | None = None,
    cursor: str | None = Query(None, max_length=256),
    service: UserAdminService = Depends(get_user_admin_service),
) -> UserAdminPage:
    try:
        page = await service.list_users(
            limit=limit, q=q, role=role, blocked=blocked, cursor=cursor
        )
    except InvalidCursorError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    return UserAdminPage(
        items=[UserAdminOut.model_validate(user) for user in page.items],
        next_cursor=page.next_cursor,
    )


@router.get("/users/{user_id}", response_model=UserAdminOut)
async def get_user(
    user_id: uuid.UUID,
    service: UserAdminService = Depends(get_user_admin_service),
) -> UserAdminOut:
    try:
        user = await service.get(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UserAdminOut.model_validate(user)


@router.put("/users/{user_id}/role", response_model=UserAdminOut)
async def set_role(
    user_id: uuid.UUID,
    body: RoleUpdate,
    admin: UserPayload = Depends(require_admin),
    service: UserAdminService = Depends(get_user_admin_service),
) -> UserAdminOut:
    try:
        user = await service.set_role(admin.user_id, user_id, body.role)
    except SelfModificationError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    except UserNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UserAdminOut.model_validate(user)


@router.post("/users/{user_id}/block", response_model=UserAdminOut)
async def block(
    user_id: uuid.UUID,
    admin: UserPayload = Depends(require_admin),
    service: UserAdminService = Depends(get_user_admin_service),
) -> UserAdminOut:
    try:
        user = await service.block(admin.user_id, user_id)
    except SelfModificationError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    except UserNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UserAdminOut.model_validate(user)


@router.post("/users/{user_id}/unblock", response_model=UserAdminOut)
async def unblock(
    user_id: uuid.UUID,
    service: UserAdminService = Depends(get_user_admin_service),
) -> UserAdminOut:
    try:
        user = await service.unblock(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UserAdminOut.model_validate(user)


@router.put("/users/{user_id}/student", response_model=UserAdminOut)
async def set_student(
    user_id: uuid.UUID,
    body: StudentUpdate,
    service: UserAdminService = Depends(get_user_admin_service),
) -> UserAdminOut:
    try:
        user = await service.set_student(user_id, body.university_id)
    except UserNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UserAdminOut.model_validate(user)


@router.delete("/users/{user_id}/student", response_model=UserAdminOut)
async def remove_student(
    user_id: uuid.UUID,
    service: UserAdminService = Depends(get_user_admin_service),
) -> UserAdminOut:
    try:
        user = await service.remove_student(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UserAdminOut.model_validate(user)
