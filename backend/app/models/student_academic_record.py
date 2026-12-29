import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import AcademicSourceType, VerificationStatus


class StudentAcademicRecord(Base):
    __tablename__ = "student_academic_records"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    student_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    qualification: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    institution_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    field_of_study: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    grading_system: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    score: Mapped[Decimal] = mapped_column(
        Numeric(6, 2),
        nullable=False,
    )

    maximum_score: Mapped[Decimal] = mapped_column(
        Numeric(6, 2),
        nullable=False,
    )

    graduation_year: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    is_current: Mapped[bool] = mapped_column(
        nullable=False,
        default=False,
    )

    source_type: Mapped[AcademicSourceType] = mapped_column(
        Enum(
            AcademicSourceType,
            name="academic_source_type",
            native_enum=False,
        ),
        nullable=False,
        default=AcademicSourceType.MANUAL,
    )

    verification_status: Mapped[VerificationStatus] = mapped_column(
        Enum(
            VerificationStatus,
            name="verification_status",
            native_enum=False,
        ),
        nullable=False,
        default=VerificationStatus.UNVERIFIED,
    )

    source_document_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("documents.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    verified_by: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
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

    student: Mapped["Student"] = relationship(
        back_populates="academic_records",
    )