import uuid

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegisterSchema(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=128)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def smtp_compatible_email(cls, value: EmailStr) -> EmailStr:
        if not str(value).split("@", 1)[0].isascii():
            raise ValueError("Use an email address with an ASCII local part before @")
        return value


class UserLoginSchema(BaseModel):
    username: str
    password: str


class VerifyCodeSchema(BaseModel):
    email: EmailStr
    code: str = Field(..., min_length=6, max_length=6, pattern=r"^\d{6}$")


class ResendCodeSchema(BaseModel):
    email: EmailStr


class TokenSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenSchema(BaseModel):
    refresh_token: str


class UserPayload(BaseModel):
    user_id: uuid.UUID
    username: str
    email: str = ""
    role: str
    student_university_id: uuid.UUID | None = None


class MessageSchema(BaseModel):
    message: str
