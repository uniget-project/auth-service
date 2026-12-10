import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models.profiles import ApplicantProfile, ExamResult
from app.schemas.enums import Currency, Degree, Exam, StudyField, Subject

Country = Annotated[str, Field(pattern="^[A-Z]{2}$")]
Language = Annotated[str, Field(pattern="^[a-z]{2}$")]
Gpa = Annotated[Decimal, Field(gt=0, max_digits=5, decimal_places=2)]
Score = Annotated[Decimal, Field(ge=0, max_digits=6, decimal_places=2)]
BudgetAmount = Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]


class Budget(BaseModel):
    amount: BudgetAmount
    currency: Currency


class ProfileUpdate(BaseModel):
    citizenship_country: Country | None = None
    target_degree: Degree | None = None
    gpa: Gpa | None = None
    gpa_scale: Gpa | None = None
    budget: Budget | None = None
    interests: list[StudyField] = Field(None, max_length=len(StudyField))
    languages: list[Language] = Field(None, max_length=10)


class ExamResultCreate(BaseModel):
    exam: Exam
    subject: Subject | None = None
    score: Score


class ExamResultUpdate(BaseModel):
    exam: Exam = None
    subject: Subject | None = None
    score: Score = None


class ExamResultOut(BaseModel):
    id: uuid.UUID
    exam: str
    subject: str | None
    score: Decimal

    model_config = ConfigDict(from_attributes=True)


class BudgetOut(BaseModel):
    amount: Decimal
    currency: str


class ProfileOut(BaseModel):
    citizenship_country: str | None = None
    target_degree: str | None = None
    gpa: Decimal | None = None
    gpa_scale: Decimal | None = None
    budget: BudgetOut | None = None
    interests: list[str] = []
    languages: list[str] = []
    exams: list[ExamResultOut]

    @classmethod
    def of(
        cls, profile: ApplicantProfile | None, exams: list[ExamResult]
    ) -> "ProfileOut":
        exams_out = [ExamResultOut.model_validate(item) for item in exams]
        if profile is None:
            return cls(exams=exams_out)
        budget = None
        if profile.budget_amount is not None:
            budget = BudgetOut(
                amount=profile.budget_amount, currency=profile.budget_currency
            )
        return cls(
            citizenship_country=profile.citizenship_country,
            target_degree=profile.target_degree,
            gpa=profile.gpa,
            gpa_scale=profile.gpa_scale,
            budget=budget,
            interests=profile.interests,
            languages=profile.languages,
            exams=exams_out,
        )
