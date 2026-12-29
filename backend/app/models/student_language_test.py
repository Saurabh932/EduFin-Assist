import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import (
    LanguageScoreFormat,
    LanguageTestType,
    VerificationStatus,
)


class StudentLanguageTest(Base):
    __tablename__ = "student_language_tests"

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

    test_type: Mapped[LanguageTestType] = mapped_column(
        Enum(
            LanguageTestType,
            name="language_test_type",
            native_enum=False,
        ),
        nullable=False,
    )

    score_format: Mapped[LanguageScoreFormat | None] = mapped_column(
        Enum(
            LanguageScoreFormat,
            name="language_score_format",
            native_enum=False,
        ),
        nullable=True,
    )

    overall_score: Mapped[Decimal] = mapped_column(
        Numeric(6, 2),
        nullable=False,
    )

    listening_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    reading_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    writing_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    speaking_score: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    test_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    source_document_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("documents.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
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
        back_populates="language_tests",
    )