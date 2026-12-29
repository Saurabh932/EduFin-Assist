
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.models.enums import (
    LanguageScoreFormat,
    LanguageTestType,
    RequirementCategory,
)


class CatalogueBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# UNIVERSITY SCHEMAS
# --------------------------------------------------

class UniversityCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    country: str = Field(min_length=2, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    website_url: str | None = Field(default=None, max_length=500)
    description: str | None = None
    institution_type: str | None = Field(default=None, max_length=30)
    is_active: bool = True

    @field_validator("name", "country")
    @classmethod
    def clean_required_strings(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

    @field_validator("city", "website_url", "institution_type")
    @classmethod
    def clean_optional_strings(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class UniversityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    country: str | None = Field(default=None, min_length=2, max_length=100)
    city: str | None = Field(default=None, max_length=100)
    website_url: str | None = Field(default=None, max_length=500)
    description: str | None = None
    institution_type: str | None = Field(default=None, max_length=30)
    is_active: bool | None = None

    @field_validator(
        "name",
        "country",
        "city",
        "website_url",
        "institution_type",
    )
    @classmethod
    def clean_strings(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("String fields cannot be empty.")
        return value


class UniversityResponse(CatalogueBase):
    id: UUID
    name: str
    country: str
    city: str | None
    website_url: str | None
    description: str | None
    institution_type: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


# --------------------------------------------------
# PROGRAMME SCHEMAS
# --------------------------------------------------

class ProgrammeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    degree_level: str = Field(min_length=2, max_length=50)
    field_of_study: str = Field(min_length=2, max_length=150)
    description: str | None = None
    duration_months: int = Field(gt=0)
    tuition_fee: Decimal | None = Field(default=None, ge=0)
    tuition_currency: str | None = Field(default=None, min_length=3, max_length=3)
    delivery_mode: str | None = Field(default=None, max_length=30)
    is_active: bool = True

    @field_validator("name", "degree_level", "field_of_study")
    @classmethod
    def clean_required_strings(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

    @field_validator("tuition_currency")
    @classmethod
    def uppercase_currency(cls, value: str | None) -> str | None:
        return value.upper() if value else None

    @field_validator("delivery_mode")
    @classmethod
    def clean_delivery_mode(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None


class ProgrammeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    degree_level: str | None = Field(default=None, min_length=2, max_length=50)
    field_of_study: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    duration_months: int | None = Field(default=None, gt=0)
    tuition_fee: Decimal | None = Field(default=None, ge=0)
    tuition_currency: str | None = Field(default=None, min_length=3, max_length=3)
    delivery_mode: str | None = Field(default=None, max_length=30)
    is_active: bool | None = None

    @field_validator(
        "name",
        "degree_level",
        "field_of_study",
        "delivery_mode",
    )
    @classmethod
    def clean_strings(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("String fields cannot be empty.")
        return value

    @field_validator("tuition_currency")
    @classmethod
    def uppercase_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip().upper()


class ProgrammeResponse(CatalogueBase):
    id: UUID
    university_id: UUID
    name: str
    degree_level: str
    field_of_study: str
    description: str | None
    duration_months: int
    tuition_fee: Decimal | None
    tuition_currency: str | None
    delivery_mode: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


# --------------------------------------------------
# ADMISSION REQUIREMENT GROUP SCHEMAS
# --------------------------------------------------

class RequirementGroupCreate(BaseModel):
    category: RequirementCategory
    group_name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    source_name: str | None = Field(default=None, max_length=255)
    source_url: str | None = Field(default=None, max_length=1000)
    valid_from: date | None = None
    valid_until: date | None = None
    last_verified_at: datetime | None = None
    is_active: bool = True

    @field_validator("group_name")
    @classmethod
    def clean_group_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Group name cannot be empty.")
        return value

    @model_validator(mode="after")
    def validate_dates(self):
        if (
            self.valid_from is not None
            and self.valid_until is not None
            and self.valid_until < self.valid_from
        ):
            raise ValueError("valid_until cannot be before valid_from.")
        return self


class RequirementGroupUpdate(BaseModel):
    category: RequirementCategory | None = None
    group_name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    source_name: str | None = Field(default=None, max_length=255)
    source_url: str | None = Field(default=None, max_length=1000)
    valid_from: date | None = None
    valid_until: date | None = None
    last_verified_at: datetime | None = None
    is_active: bool | None = None

    @field_validator("group_name")
    @classmethod
    def clean_group_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Group name cannot be empty.")
        return value

    @model_validator(mode="after")
    def validate_dates(self):
        if (
            self.valid_from is not None
            and self.valid_until is not None
            and self.valid_until < self.valid_from
        ):
            raise ValueError("valid_until cannot be before valid_from.")
        return self


class RequirementGroupResponse(CatalogueBase):
    id: UUID
    programme_id: UUID
    category: RequirementCategory
    group_name: str
    description: str | None
    source_name: str | None
    source_url: str | None
    valid_from: date | None
    valid_until: date | None
    last_verified_at: datetime | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


# --------------------------------------------------
# ADMISSION REQUIREMENT SCHEMAS
# --------------------------------------------------

class AdmissionRequirementCreate(BaseModel):
    requirement_type: Literal[
        "academic",
        "language",
        "work_experience",
        "other",
    ]

    qualification: str | None = Field(default=None, max_length=100)
    grading_system: str | None = Field(default=None, max_length=30)

    minimum_score: Decimal | None = Field(default=None, ge=0)
    maximum_score: Decimal | None = Field(default=None, gt=0)

    language_test_type: LanguageTestType | None = None
    language_score_format: LanguageScoreFormat | None = None

    minimum_listening_score: Decimal | None = Field(default=None, ge=0)
    minimum_reading_score: Decimal | None = Field(default=None, ge=0)
    minimum_writing_score: Decimal | None = Field(default=None, ge=0)
    minimum_speaking_score: Decimal | None = Field(default=None, ge=0)

    description: str | None = None

    @model_validator(mode="after")
    def validate_requirement(self):
        if (
            self.minimum_score is not None
            and self.maximum_score is not None
            and self.minimum_score > self.maximum_score
        ):
            raise ValueError("minimum_score cannot exceed maximum_score.")

        if self.requirement_type == "language":
            if self.language_test_type is None:
                raise ValueError(
                    "language_test_type is required for language requirements."
                )
            if self.language_score_format is None:
                raise ValueError(
                    "language_score_format is required for language requirements."
                )

        elif (
            self.language_test_type is not None
            or self.language_score_format is not None
            or self.minimum_listening_score is not None
            or self.minimum_reading_score is not None
            or self.minimum_writing_score is not None
            or self.minimum_speaking_score is not None
        ):
            raise ValueError(
                "Language-specific fields can only be used for language requirements."
            )

        return self


class AdmissionRequirementUpdate(BaseModel):
    requirement_type: Literal[
        "academic",
        "language",
        "work_experience",
        "other",
    ] | None = None

    qualification: str | None = Field(default=None, max_length=100)
    grading_system: str | None = Field(default=None, max_length=30)

    minimum_score: Decimal | None = Field(default=None, ge=0)
    maximum_score: Decimal | None = Field(default=None, gt=0)

    language_test_type: LanguageTestType | None = None
    language_score_format: LanguageScoreFormat | None = None

    minimum_listening_score: Decimal | None = Field(default=None, ge=0)
    minimum_reading_score: Decimal | None = Field(default=None, ge=0)
    minimum_writing_score: Decimal | None = Field(default=None, ge=0)
    minimum_speaking_score: Decimal | None = Field(default=None, ge=0)

    description: str | None = None

    @model_validator(mode="after")
    def validate_score_range(self):
        if (
            self.minimum_score is not None
            and self.maximum_score is not None
            and self.minimum_score > self.maximum_score
        ):
            raise ValueError("minimum_score cannot exceed maximum_score.")
        return self


class AdmissionRequirementResponse(CatalogueBase):
    id: UUID
    group_id: UUID
    requirement_type: str
    qualification: str | None
    grading_system: str | None
    minimum_score: Decimal | None
    maximum_score: Decimal | None
    language_test_type: LanguageTestType | None
    language_score_format: LanguageScoreFormat | None
    minimum_listening_score: Decimal | None
    minimum_reading_score: Decimal | None
    minimum_writing_score: Decimal | None
    minimum_speaking_score: Decimal | None
    description: str | None
    created_at: datetime
    updated_at: datetime
