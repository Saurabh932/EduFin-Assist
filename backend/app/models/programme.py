
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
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


class Programme(Base):
    __tablename__ = "programmes"

    __table_args__ = (
        CheckConstraint(
            "duration_months > 0",
            name="ck_programmes_duration_positive",
        ),
        CheckConstraint(
            "tuition_fee IS NULL OR tuition_fee >= 0",
            name="ck_programmes_tuition_non_negative",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    university_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    degree_level: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    field_of_study: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    duration_months: Mapped[int] = mapped_column(
        nullable=False,
    )

    tuition_fee: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
        nullable=True,
    )

    tuition_currency: Mapped[str | None] = mapped_column(
        String(3),
        nullable=True,
    )

    delivery_mode: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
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

    university: Mapped["University"] = relationship(
        back_populates="programmes",
    )

    requirement_groups: Mapped[list["AdmissionRequirementGroup"]] = relationship(
        back_populates="programme",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )