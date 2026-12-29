
"""add university intelligence catalogue

Revision ID: a7961d7dc46c
Revises: bd811165f8da
Create Date: 2026-12-29 00:43:07.491229

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a7961d7dc46c"
down_revision: Union[str, Sequence[str], None] = "bd811165f8da"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        "universities",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=True),
        sa.Column("website_url", sa.String(length=500), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("institution_type", sa.String(length=30), nullable=True),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default="true",
            nullable=False,
        ),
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

    op.create_index(
        op.f("ix_universities_country"),
        "universities",
        ["country"],
        unique=False,
    )
    op.create_index(
        op.f("ix_universities_name"),
        "universities",
        ["name"],
        unique=False,
    )

    op.create_table(
        "programmes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("university_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("degree_level", sa.String(length=50), nullable=False),
        sa.Column("field_of_study", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("duration_months", sa.Integer(), nullable=False),
        sa.Column("tuition_fee", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("tuition_currency", sa.String(length=3), nullable=True),
        sa.Column("delivery_mode", sa.String(length=30), nullable=True),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default="true",
            nullable=False,
        ),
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
            "duration_months > 0",
            name="ck_programmes_duration_positive",
        ),
        sa.CheckConstraint(
            "tuition_fee IS NULL OR tuition_fee >= 0",
            name="ck_programmes_tuition_non_negative",
        ),
        sa.ForeignKeyConstraint(
            ["university_id"],
            ["universities.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_programmes_field_of_study"),
        "programmes",
        ["field_of_study"],
        unique=False,
    )
    op.create_index(
        op.f("ix_programmes_name"),
        "programmes",
        ["name"],
        unique=False,
    )
    op.create_index(
        op.f("ix_programmes_university_id"),
        "programmes",
        ["university_id"],
        unique=False,
    )

    op.create_table(
        "admission_requirement_groups",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("programme_id", sa.Uuid(), nullable=False),
        sa.Column(
            "category",
            sa.Enum(
                "academic",
                "language",
                "work_experience",
                "other",
                name="requirement_category",
            ),
            nullable=False,
        ),
        sa.Column("group_name", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("source_name", sa.String(length=255), nullable=True),
        sa.Column("source_url", sa.String(length=1000), nullable=True),
        sa.Column("valid_from", sa.Date(), nullable=True),
        sa.Column("valid_until", sa.Date(), nullable=True),
        sa.Column(
            "last_verified_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default="true",
            nullable=False,
        ),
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
            "valid_until IS NULL OR valid_from IS NULL "
            "OR valid_until >= valid_from",
            name="ck_requirement_groups_validity_dates",
        ),
        sa.ForeignKeyConstraint(
            ["programme_id"],
            ["programmes.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_admission_requirement_groups_category"),
        "admission_requirement_groups",
        ["category"],
        unique=False,
    )
    op.create_index(
        op.f("ix_admission_requirement_groups_programme_id"),
        "admission_requirement_groups",
        ["programme_id"],
        unique=False,
    )

    op.create_table(
        "admission_requirements",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("requirement_type", sa.String(length=30), nullable=False),
        sa.Column("qualification", sa.String(length=100), nullable=True),
        sa.Column("grading_system", sa.String(length=30), nullable=True),
        sa.Column("minimum_score", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column("maximum_score", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column(
            "language_test_type",
            sa.Enum(
                "ielts",
                "toefl",
                "pte",
                name="admission_language_test_type",
            ),
            nullable=True,
        ),
        sa.Column(
            "language_score_format",
            sa.Enum(
                "ielts_band",
                "toefl_2026",
                "toefl_legacy_120",
                "pte_gse",
                name="admission_language_score_format",
            ),
            nullable=True,
        ),
        sa.Column(
            "minimum_listening_score",
            sa.Numeric(precision=6, scale=2),
            nullable=True,
        ),
        sa.Column(
            "minimum_reading_score",
            sa.Numeric(precision=6, scale=2),
            nullable=True,
        ),
        sa.Column(
            "minimum_writing_score",
            sa.Numeric(precision=6, scale=2),
            nullable=True,
        ),
        sa.Column(
            "minimum_speaking_score",
            sa.Numeric(precision=6, scale=2),
            nullable=True,
        ),
        sa.Column("description", sa.Text(), nullable=True),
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
            "maximum_score IS NULL OR maximum_score > 0",
            name="ck_admission_requirements_maximum_positive",
        ),
        sa.CheckConstraint(
            "minimum_score IS NULL OR maximum_score IS NULL "
            "OR minimum_score <= maximum_score",
            name="ck_admission_requirements_score_range",
        ),
        sa.CheckConstraint(
            "minimum_score IS NULL OR minimum_score >= 0",
            name="ck_admission_requirements_score_non_negative",
        ),
        sa.ForeignKeyConstraint(
            ["group_id"],
            ["admission_requirement_groups.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_admission_requirements_group_id"),
        "admission_requirements",
        ["group_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_index(
        op.f("ix_admission_requirements_group_id"),
        table_name="admission_requirements",
    )
    op.drop_table("admission_requirements")

    op.drop_index(
        op.f("ix_admission_requirement_groups_programme_id"),
        table_name="admission_requirement_groups",
    )
    op.drop_index(
        op.f("ix_admission_requirement_groups_category"),
        table_name="admission_requirement_groups",
    )
    op.drop_table("admission_requirement_groups")

    op.drop_index(
        op.f("ix_programmes_university_id"),
        table_name="programmes",
    )
    op.drop_index(
        op.f("ix_programmes_name"),
        table_name="programmes",
    )
    op.drop_index(
        op.f("ix_programmes_field_of_study"),
        table_name="programmes",
    )
    op.drop_table("programmes")

    op.drop_index(
        op.f("ix_universities_name"),
        table_name="universities",
    )
    op.drop_index(
        op.f("ix_universities_country"),
        table_name="universities",
    )
    op.drop_table("universities")
