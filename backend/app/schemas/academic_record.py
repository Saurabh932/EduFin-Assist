import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.enums import AcademicSourceType, VerificationStatus


class AcademicRecordCreate(BaseModel):
    qualification: str = Field(min_length=2, max_length=100)
    institution_name: str = Field(min_length=2, max_length=255)
    field_of_study: str | None = Field(default=None, max_length=150)

    grading_system: str = Field(min_length=1, max_length=30)

    score: Decimal = Field(ge=0, max_digits=6, decimal_places=2)
    maximum_score: Decimal = Field(gt=0, max_digits=6, decimal_places=2)

    graduation_year: int | None = Field(default=None, ge=1900)
    is_current: bool = False

    @field_validator(
        "qualification",
        "institution_name",
        "grading_system",
        mode="before",
    )
    @classmethod
    def strip_required_strings(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("field_of_study")
    @classmethod
    def strip_field_of_study(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            return value or None
        return value

    @model_validator(mode="after")
    def validate_score_range(self):
        if self.score > self.maximum_score:
            raise ValueError("Score cannot exceed maximum score.")

        return self


class AcademicRecordUpdate(BaseModel):
    verification_status: VerificationStatus
    verified_by: str | None = Field(default=None, max_length=150)


class AcademicRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    student_id: uuid.UUID

    qualification: str
    institution_name: str
    field_of_study: str | None

    grading_system: str
    score: Decimal
    maximum_score: Decimal

    graduation_year: int | None
    is_current: bool

    source_type: AcademicSourceType
    verification_status: VerificationStatus

    source_document_id: uuid.UUID | None
    verified_by: str | None
    verified_at: datetime | None

    created_at: datetime
    updated_at: datetime