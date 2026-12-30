"""add student eligibility profile fields

Revision ID: b4f9c2e18a73
Revises: 68abe1196ea8
Create Date: 2026-12-30 18:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "b4f9c2e18a73"
down_revision: Union[str, Sequence[str], None] = "68abe1196ea8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "students",
        sa.Column("nationality", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "students",
        sa.Column("country_of_residence", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "students",
        sa.Column(
            "residency_verification_status",
            sa.Enum(
                "UNVERIFIED",
                "VERIFIED",
                name="student_residency_verification_status",
                native_enum=False,
            ),
            server_default="UNVERIFIED",
            nullable=False,
        ),
    )
    op.add_column(
        "students",
        sa.Column("financial_need_declared", sa.Boolean(), nullable=True),
    )
    op.add_column(
        "students",
        sa.Column(
            "financial_need_verification_status",
            sa.Enum(
                "UNVERIFIED",
                "VERIFIED",
                name="student_financial_need_verification_status",
                native_enum=False,
            ),
            server_default="UNVERIFIED",
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("students", "financial_need_verification_status")
    op.drop_column("students", "financial_need_declared")
    op.drop_column("students", "residency_verification_status")
    op.drop_column("students", "country_of_residence")
    op.drop_column("students", "nationality")
