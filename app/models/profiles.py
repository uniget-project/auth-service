import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ApplicantProfile(Base):
    __tablename__ = "applicant_profiles"
    __table_args__ = (
        CheckConstraint(
            "(gpa IS NULL) = (gpa_scale IS NULL) AND gpa <= gpa_scale",
            name="ck_applicant_profiles_gpa",
        ),
        CheckConstraint(
            "(budget_amount IS NULL) = (budget_currency IS NULL)",
            name="ck_applicant_profiles_budget",
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    citizenship_country: Mapped[str | None] = mapped_column(String(2), nullable=True)
    target_degree: Mapped[str | None] = mapped_column(String(16), nullable=True)
    gpa: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    gpa_scale: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    budget_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 2), nullable=True
    )
    budget_currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
    interests: Mapped[list[str]] = mapped_column(
        ARRAY(String(32)), default=list, server_default="{}", nullable=False
    )
    languages: Mapped[list[str]] = mapped_column(
        ARRAY(String(2)), default=list, server_default="{}", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class ExamResult(Base):
    __tablename__ = "exam_results"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "exam",
            "subject",
            postgresql_nulls_not_distinct=True,
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    exam: Mapped[str] = mapped_column(String(16), nullable=False)
    subject: Mapped[str | None] = mapped_column(String(64), nullable=True)
    score: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
