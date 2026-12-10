from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.exam_result_repository import ExamResultRepository
from app.repositories.profile_repository import ProfileRepository
from app.services.profile_service import ProfileService


def get_profile_repository(session: SessionDep) -> ProfileRepository:
    return ProfileRepository(session)


def get_exam_result_repository(session: SessionDep) -> ExamResultRepository:
    return ExamResultRepository(session)


def get_profile_service(
    profiles: ProfileRepository = Depends(get_profile_repository),
    exams: ExamResultRepository = Depends(get_exam_result_repository),
) -> ProfileService:
    return ProfileService(profiles=profiles, exams=exams)
