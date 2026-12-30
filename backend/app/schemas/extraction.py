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
    country_of_residence: str | None = None
    financial_need_declared: bool | None = None
    passport_number: str | None = None

    institution_name: str | None = None
    qualification: str | None = None
    program: str | None = None
    graduation_year: int | None = None
    overall_percentage: float | None = Field(default=None, ge=0, le=100)
    cgpa: float | None = Field(default=None, ge=0)

    language_test_type: str | None = None
    language_test_date: str | None = None
    language_overall_score: float | None = None
    language_listening_score: float | None = None
    language_reading_score: float | None = None
    language_writing_score: float | None = None
    language_speaking_score: float | None = None

    account_holder_name: str | None = None
    bank_name: str | None = None
    account_number: str | None = None
    statement_period: str | None = None
    co_applicant_name: str | None = None
    annual_income: str | None = None
    financial_year: str | None = None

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


class EligibilityProfilePatch(BaseModel):
    nationality: str | None = None
    country_of_residence: str | None = None
    financial_need_declared: bool | None = None


class ApplyExtractionRequest(BaseModel):
    eligibility_profile: EligibilityProfilePatch | None = None
    academic_record: dict[str, Any] | None = None
    language_test: dict[str, Any] | None = None


class ApplyExtractionResponse(BaseModel):
    document_id: str
    updated_eligibility_profile: bool = False
    created_academic_record_id: str | None = None
    created_language_test_id: str | None = None
    message: str