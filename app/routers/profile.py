import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import (
    ExamResultExistsError,
    ExamResultNotFoundError,
    InvalidGpaError,
)
from app.core.security.deps import get_current_user
from app.schemas.profile import (
    ExamResultCreate,
    ExamResultOut,
    ExamResultUpdate,
    ProfileOut,
    ProfileUpdate,
)
from app.schemas.user import UserPayload
from app.services.profile_service import ProfileService
from app.use_cases.profiles import get_profile_service

router = APIRouter()


@router.get("/me", response_model=ProfileOut)
async def get_profile(
    user: UserPayload = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
) -> ProfileOut:
    profile, exams = await service.get(user.user_id)
    return ProfileOut.of(profile, exams)


@router.patch("/me", response_model=ProfileOut)
async def update_profile(
    body: ProfileUpdate,
    user: UserPayload = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
) -> ProfileOut:
    try:
        profile, exams = await service.update(
            user.user_id, body.model_dump(exclude_unset=True)
        )
    except InvalidGpaError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc))
    return ProfileOut.of(profile, exams)


@router.post(
    "/me/exams", response_model=ExamResultOut, status_code=status.HTTP_201_CREATED
)
async def add_exam(
    body: ExamResultCreate,
    user: UserPayload = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
) -> ExamResultOut:
    try:
        exam = await service.add_exam(user.user_id, body.model_dump())
    except ExamResultExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return ExamResultOut.model_validate(exam)


@router.patch("/me/exams/{result_id}", response_model=ExamResultOut)
async def update_exam(
    result_id: uuid.UUID,
    body: ExamResultUpdate,
    user: UserPayload = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
) -> ExamResultOut:
    try:
        exam = await service.update_exam(
            user.user_id, result_id, body.model_dump(exclude_unset=True)
        )
    except ExamResultNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except ExamResultExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return ExamResultOut.model_validate(exam)


@router.delete("/me/exams/{result_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_exam(
    result_id: uuid.UUID,
    user: UserPayload = Depends(get_current_user),
    service: ProfileService = Depends(get_profile_service),
) -> None:
    try:
        await service.delete_exam(user.user_id, result_id)
    except ExamResultNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
