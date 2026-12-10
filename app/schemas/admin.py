import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.enums import Role


class RoleUpdate(BaseModel):
    role: Role


class StudentUpdate(BaseModel):
    university_id: uuid.UUID


class UserAdminOut(BaseModel):
    id: uuid.UUID
    email: str
    username: str
    role: str
    blocked_at: datetime | None
    student_university_id: uuid.UUID | None
    student_since: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserAdminPage(BaseModel):
    items: list[UserAdminOut]
    next_cursor: str | None
