from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DocumentType


class ExtractedStudentData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str | None = None
    date_of_birth: str | None = None
    email: str | None = None
    phone: str | None = None
    nationality: str | None = None
    passport_number: str | None = None

    institution_name: str | None = None
    qualification: str | None = None
    program: str | None = None
    graduation_year: int | None = None
    overall_percentage: float | None = Field(default=None, ge=0, le=100)
    cgpa: float | None = Field(default=None, ge=0)

    account_holder_name: str | None = None
    bank_name: str | None = None
    account_number: str | None = None
    statement_period: str | None = None

    additional_information: dict[str, Any] = Field(default_factory=dict)


class ExtractionPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_type: DocumentType
    extracted_data: ExtractedStudentData

    field_confidence: dict[str, float] = Field(default_factory=dict)
    missing_fields: list[str] = Field(default_factory=list)
    inconsistencies: list[dict[str, Any]] = Field(default_factory=list)


class ExtractionResultResponse(BaseModel):
    document_id: str
    document_type: DocumentType
    extracted_data: dict[str, Any]
    field_confidence: dict[str, float]
    missing_fields: list[str]
    inconsistencies: list[dict[str, Any]]
    model_name: str | None
    prompt_version: str