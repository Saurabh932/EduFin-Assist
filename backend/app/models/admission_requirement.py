
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import LanguageScoreFormat, LanguageTestType


class AdmissionRequirement(Base):
    __tablename__ = "admission_requirements"

    __table_args__ = (
        CheckConstraint(
            "minimum_score IS NULL OR minimum_score >= 0",
            name="ck_admission_requirements_score_non_negative",
        ),
        CheckConstraint(
            "maximum_score IS NULL OR maximum_score > 0",
            name="ck_admission_requirements_maximum_positive",
        ),
        CheckConstraint(
            "minimum_score IS NULL OR maximum_score IS NULL "
            "OR minimum_score <= maximum_score",
            name="ck_admission_requirements_score_range",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    group_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey(
            "admission_requirement_groups.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    requirement_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    qualification: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    grading_system: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    minimum_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    maximum_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    language_test_type: Mapped[LanguageTestType | None] = mapped_column(
        Enum(
            LanguageTestType,
            name="admission_language_test_type",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=True,
    )

    language_score_format: Mapped[LanguageScoreFormat | None] = mapped_column(
        Enum(
            LanguageScoreFormat,
            name="admission_language_score_format",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=True,
    )

    minimum_listening_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    minimum_reading_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    minimum_writing_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    minimum_speaking_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    group: Mapped["AdmissionRequirementGroup"] = relationship(
        back_populates="requirements",
    )
