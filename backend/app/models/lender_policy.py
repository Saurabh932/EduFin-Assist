import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Date,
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


class LenderPolicy(Base):
    __tablename__ = "lender_policies"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    loan_product_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("loan_products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    policy_version: Mapped[str | None] = mapped_column(String(50), nullable=True)
    effective_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Structured eligibility terms
    eligible_nationality: Mapped[str | None] = mapped_column(String(100), nullable=True)
    min_academic_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)
    grading_system: Mapped[str | None] = mapped_column(String(30), nullable=True)
    maximum_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)
    requires_co_applicant: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    requires_collateral: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    last_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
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

    loan_product: Mapped["LoanProduct"] = relationship(back_populates="policies")
