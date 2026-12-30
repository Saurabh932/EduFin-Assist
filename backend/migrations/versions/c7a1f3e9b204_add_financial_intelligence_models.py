"""add financial intelligence models

Revision ID: c7a1f3e9b204
Revises: b4f9c2e18a73
Create Date: 2026-12-30 19:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c7a1f3e9b204"
down_revision: Union[str, Sequence[str], None] = "b4f9c2e18a73"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "lenders",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("lender_type", sa.String(length=50), nullable=False),
        sa.Column("country", sa.String(length=100), nullable=True),
        sa.Column("website_url", sa.String(length=1000), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_lenders_country"), "lenders", ["country"], unique=False)
    op.create_index(op.f("ix_lenders_name"), "lenders", ["name"], unique=False)

    op.create_table(
        "loan_products",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("lender_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("target_country", sa.String(length=100), nullable=True),
        sa.Column("study_level", sa.String(length=50), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("min_amount", sa.Numeric(precision=14, scale=2), nullable=True),
        sa.Column("max_amount", sa.Numeric(precision=14, scale=2), nullable=True),
        sa.Column("interest_rate_type", sa.String(length=30), nullable=False),
        sa.Column("interest_rate_min", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("interest_rate_max", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column(
            "processing_fee_percent",
            sa.Numeric(precision=5, scale=2),
            nullable=True,
        ),
        sa.Column(
            "processing_fee_fixed",
            sa.Numeric(precision=12, scale=2),
            nullable=True,
        ),
        sa.Column("repayment_tenure_months", sa.Integer(), nullable=True),
        sa.Column("moratorium_months", sa.Integer(), nullable=True),
        sa.Column("collateral_required", sa.Boolean(), nullable=True),
        sa.Column("co_applicant_required", sa.Boolean(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("source_url", sa.String(length=1000), nullable=True),
        sa.Column("policy_version", sa.String(length=50), nullable=True),
        sa.Column("effective_date", sa.Date(), nullable=True),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "min_amount IS NULL OR min_amount >= 0",
            name="ck_loan_products_min_amount_non_negative",
        ),
        sa.CheckConstraint(
            "max_amount IS NULL OR max_amount >= 0",
            name="ck_loan_products_max_amount_non_negative",
        ),
        sa.CheckConstraint(
            "min_amount IS NULL OR max_amount IS NULL OR min_amount <= max_amount",
            name="ck_loan_products_amount_range",
        ),
        sa.CheckConstraint(
            "interest_rate_min IS NULL OR interest_rate_min >= 0",
            name="ck_loan_products_rate_min_non_negative",
        ),
        sa.CheckConstraint(
            "interest_rate_max IS NULL OR interest_rate_max >= 0",
            name="ck_loan_products_rate_max_non_negative",
        ),
        sa.CheckConstraint(
            "interest_rate_min IS NULL OR interest_rate_max IS NULL "
            "OR interest_rate_min <= interest_rate_max",
            name="ck_loan_products_rate_range",
        ),
        sa.CheckConstraint(
            "repayment_tenure_months IS NULL OR repayment_tenure_months > 0",
            name="ck_loan_products_tenure_positive",
        ),
        sa.ForeignKeyConstraint(["lender_id"], ["lenders.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_loan_products_lender_id"),
        "loan_products",
        ["lender_id"],
        unique=False,
    )
    op.create_index(op.f("ix_loan_products_name"), "loan_products", ["name"], unique=False)
    op.create_index(
        op.f("ix_loan_products_target_country"),
        "loan_products",
        ["target_country"],
        unique=False,
    )

    op.create_table(
        "lender_policies",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("loan_product_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("policy_version", sa.String(length=50), nullable=True),
        sa.Column("effective_date", sa.Date(), nullable=True),
        sa.Column("eligible_nationality", sa.String(length=100), nullable=True),
        sa.Column("min_academic_score", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column("grading_system", sa.String(length=30), nullable=True),
        sa.Column("maximum_score", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column("requires_co_applicant", sa.Boolean(), nullable=True),
        sa.Column("requires_collateral", sa.Boolean(), nullable=True),
        sa.Column("source_url", sa.String(length=1000), nullable=True),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["loan_product_id"],
            ["loan_products.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_lender_policies_loan_product_id"),
        "lender_policies",
        ["loan_product_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        op.f("ix_lender_policies_loan_product_id"),
        table_name="lender_policies",
    )
    op.drop_table("lender_policies")
    op.drop_index(op.f("ix_loan_products_target_country"), table_name="loan_products")
    op.drop_index(op.f("ix_loan_products_name"), table_name="loan_products")
    op.drop_index(op.f("ix_loan_products_lender_id"), table_name="loan_products")
    op.drop_table("loan_products")
    op.drop_index(op.f("ix_lenders_name"), table_name="lenders")
    op.drop_index(op.f("ix_lenders_country"), table_name="lenders")
    op.drop_table("lenders")
