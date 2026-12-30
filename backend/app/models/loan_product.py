import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class LoanProduct(Base):
    __tablename__ = "loan_products"

    __table_args__ = (
        CheckConstraint(
            "min_amount IS NULL OR min_amount >= 0",
            name="ck_loan_products_min_amount_non_negative",
        ),
        CheckConstraint(
            "max_amount IS NULL OR max_amount >= 0",
            name="ck_loan_products_max_amount_non_negative",
        ),
        CheckConstraint(
            "min_amount IS NULL OR max_amount IS NULL OR min_amount <= max_amount",
            name="ck_loan_products_amount_range",
        ),
        CheckConstraint(
            "interest_rate_min IS NULL OR interest_rate_min >= 0",
            name="ck_loan_products_rate_min_non_negative",
        ),
        CheckConstraint(
            "interest_rate_max IS NULL OR interest_rate_max >= 0",
            name="ck_loan_products_rate_max_non_negative",
        ),
        CheckConstraint(
            "interest_rate_min IS NULL OR interest_rate_max IS NULL "
            "OR interest_rate_min <= interest_rate_max",
            name="ck_loan_products_rate_range",
        ),
        CheckConstraint(
            "repayment_tenure_months IS NULL OR repayment_tenure_months > 0",
            name="ck_loan_products_tenure_positive",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    lender_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("lenders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    target_country: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    study_level: Mapped[str | None] = mapped_column(String(50), nullable=True)

    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    min_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    max_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)

    # Examples: fixed, floating, hybrid, unknown
    interest_rate_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="unknown",
    )
    interest_rate_min: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    interest_rate_max: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)

    processing_fee_percent: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    processing_fee_fixed: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)

    repayment_tenure_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    moratorium_months: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Tri-state: True = required, False = not required, None = unknown
    collateral_required: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    co_applicant_required: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    policy_version: Mapped[str | None] = mapped_column(String(50), nullable=True)
    effective_date: Mapped[date | None] = mapped_column(Date, nullable=True)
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

    lender: Mapped["Lender"] = relationship(back_populates="loan_products")
    policies: Mapped[list["LenderPolicy"]] = relationship(
        back_populates="loan_product",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
