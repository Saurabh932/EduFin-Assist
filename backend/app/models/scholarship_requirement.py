
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ScholarshipRequirement(Base):
    __tablename__ = "scholarship_requirements"

    __table_args__ = (
        CheckConstraint(
            "minimum_score IS NULL OR minimum_score >= 0",
            name="ck_scholarship_requirements_score_non_negative",
        ),
        CheckConstraint(
            "maximum_score IS NULL OR maximum_score > 0",
            name="ck_scholarship_requirements_maximum_positive",
        ),
        CheckConstraint(
            "minimum_score IS NULL OR maximum_score IS NULL "
            "OR minimum_score <= maximum_score",
            name="ck_scholarship_requirements_score_range",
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
            "scholarship_requirement_groups.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    # Examples: academic, nationality, language, financial, other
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

    nationality: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    residency_country: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    degree_level: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    field_of_study: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    requires_financial_need: Mapped[bool | None] = mapped_column(
        Boolean,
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

    group: Mapped["ScholarshipRequirementGroup"] = relationship(
        back_populates="requirements",
    )
