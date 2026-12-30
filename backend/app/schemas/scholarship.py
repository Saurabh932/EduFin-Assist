
from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class ScholarshipBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# SCHOLARSHIP SCHEMAS
# --------------------------------------------------

class ScholarshipCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    provider_name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    country: str | None = Field(default=None, max_length=100)
    study_level: str | None = Field(default=None, max_length=50)
    funding_type: str | None = Field(default=None, max_length=50)
    award_amount: Decimal | None = Field(default=None, ge=0)
    award_currency: str | None = Field(default=None, min_length=3, max_length=3)
    application_deadline: date | None = None
    application_url: str | None = Field(default=None, max_length=1000)
    source_url: str | None = Field(default=None, max_length=1000)
    last_verified_at: datetime | None = None
    is_active: bool = True

    @field_validator("name", "provider_name")
    @classmethod
    def clean_required_strings(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

    @field_validator("country", "study_level", "funding_type")
    @classmethod
    def clean_optional_strings(cls, value: str | None) -> str | None:
        return value.strip() or None if value is not None else None

    @field_validator("award_currency")
    @classmethod
    def uppercase_currency(cls, value: str | None) -> str | None:
        return value.strip().upper() if value else None


class ScholarshipUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    provider_name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    country: str | None = Field(default=None, max_length=100)
    study_level: str | None = Field(default=None, max_length=50)
    funding_type: str | None = Field(default=None, max_length=50)
    award_amount: Decimal | None = Field(default=None, ge=0)
    award_currency: str | None = Field(default=None, min_length=3, max_length=3)
    application_deadline: date | None = None
    application_url: str | None = Field(default=None, max_length=1000)
    source_url: str | None = Field(default=None, max_length=1000)
    last_verified_at: datetime | None = None
    is_active: bool | None = None

    @field_validator(
        "name",
        "provider_name",
        "country",
        "study_level",
        "funding_type",
    )
    @classmethod
    def clean_strings(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("String fields cannot be empty.")
        return value

    @field_validator("award_currency")
    @classmethod
    def uppercase_currency(cls, value: str | None) -> str | None:
        return value.strip().upper() if value else None


class ScholarshipResponse(ScholarshipBase):
    id: UUID
    name: str
    provider_name: str
    description: str | None
    country: str | None
    study_level: str | None
    funding_type: str | None
    award_amount: Decimal | None
    award_currency: str | None
    application_deadline: date | None
    application_url: str | None
    source_url: str | None
    last_verified_at: datetime | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


# --------------------------------------------------
# SCHOLARSHIP REQUIREMENT GROUP SCHEMAS
# --------------------------------------------------

class ScholarshipRequirementGroupCreate(BaseModel):
    category: Literal[
        "academic",
        "nationality",
        "residency",
        "financial",
        "study",
        "other",
    ]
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


class ScholarshipRequirementGroupUpdate(BaseModel):
    category: Literal[
        "academic",
        "nationality",
        "residency",
        "financial",
        "study",
        "other",
    ] | None = None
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


class ScholarshipRequirementGroupResponse(ScholarshipBase):
    id: UUID
    scholarship_id: UUID
    category: str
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
# SCHOLARSHIP REQUIREMENT SCHEMAS
# --------------------------------------------------

class ScholarshipRequirementCreate(BaseModel):
    requirement_type: Literal[
        "academic",
        "nationality",
        "residency",
        "degree_level",
        "field_of_study",
        "financial_need",
        "other",
    ]

    qualification: str | None = Field(default=None, max_length=100)
    grading_system: str | None = Field(default=None, max_length=30)
    minimum_score: Decimal | None = Field(default=None, ge=0)
    maximum_score: Decimal | None = Field(default=None, gt=0)
    nationality: str | None = Field(default=None, max_length=100)
    residency_country: str | None = Field(default=None, max_length=100)
    degree_level: str | None = Field(default=None, max_length=50)
    field_of_study: str | None = Field(default=None, max_length=150)
    requires_financial_need: bool | None = None
    description: str | None = None

    @model_validator(mode="after")
    def validate_requirement(self):
        if (
            self.minimum_score is not None
            and self.maximum_score is not None
            and self.minimum_score > self.maximum_score
        ):
            raise ValueError("minimum_score cannot exceed maximum_score.")
        return self


class ScholarshipRequirementUpdate(BaseModel):
    requirement_type: Literal[
        "academic",
        "nationality",
        "residency",
        "degree_level",
        "field_of_study",
        "financial_need",
        "other",
    ] | None = None

    qualification: str | None = Field(default=None, max_length=100)
    grading_system: str | None = Field(default=None, max_length=30)
    minimum_score: Decimal | None = Field(default=None, ge=0)
    maximum_score: Decimal | None = Field(default=None, gt=0)
    nationality: str | None = Field(default=None, max_length=100)
    residency_country: str | None = Field(default=None, max_length=100)
    degree_level: str | None = Field(default=None, max_length=50)
    field_of_study: str | None = Field(default=None, max_length=150)
    requires_financial_need: bool | None = None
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


class ScholarshipRequirementResponse(ScholarshipBase):
    id: UUID
    group_id: UUID
    requirement_type: str
    qualification: str | None
    grading_system: str | None
    minimum_score: Decimal | None
    maximum_score: Decimal | None
    nationality: str | None
    residency_country: str | None
    degree_level: str | None
    field_of_study: str | None
    requires_financial_need: bool | None
    description: str | None
    created_at: datetime
    updated_at: datetime
