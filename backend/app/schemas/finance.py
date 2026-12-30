import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class LenderCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    lender_type: str = Field(default="bank", max_length=50)
    country: str | None = Field(default=None, max_length=100)
    website_url: str | None = Field(default=None, max_length=1000)
    description: str | None = None
    is_active: bool = True


class LenderUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    lender_type: str | None = Field(default=None, max_length=50)
    country: str | None = Field(default=None, max_length=100)
    website_url: str | None = Field(default=None, max_length=1000)
    description: str | None = None
    is_active: bool | None = None


class LenderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    lender_type: str
    country: str | None
    website_url: str | None
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class LenderPolicyCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    summary: str | None = None
    policy_version: str | None = Field(default=None, max_length=50)
    effective_date: date | None = None
    eligible_nationality: str | None = Field(default=None, max_length=100)
    min_academic_score: Decimal | None = Field(default=None, ge=0)
    grading_system: str | None = Field(default=None, max_length=30)
    maximum_score: Decimal | None = Field(default=None, gt=0)
    requires_co_applicant: bool | None = None
    requires_collateral: bool | None = None
    source_url: str | None = Field(default=None, max_length=1000)
    last_verified_at: datetime | None = None
    is_active: bool = True


class LenderPolicyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    loan_product_id: uuid.UUID
    title: str
    summary: str | None
    policy_version: str | None
    effective_date: date | None
    eligible_nationality: str | None
    min_academic_score: Decimal | None
    grading_system: str | None
    maximum_score: Decimal | None
    requires_co_applicant: bool | None
    requires_collateral: bool | None
    source_url: str | None
    last_verified_at: datetime | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class LoanProductCreate(BaseModel):
    lender_id: uuid.UUID
    name: str = Field(min_length=2, max_length=255)
    target_country: str | None = Field(default=None, max_length=100)
    study_level: str | None = Field(default=None, max_length=50)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    min_amount: Decimal | None = Field(default=None, ge=0)
    max_amount: Decimal | None = Field(default=None, ge=0)
    interest_rate_type: str = Field(default="unknown", max_length=30)
    interest_rate_min: Decimal | None = Field(default=None, ge=0)
    interest_rate_max: Decimal | None = Field(default=None, ge=0)
    processing_fee_percent: Decimal | None = Field(default=None, ge=0)
    processing_fee_fixed: Decimal | None = Field(default=None, ge=0)
    repayment_tenure_months: int | None = Field(default=None, gt=0)
    moratorium_months: int | None = Field(default=None, ge=0)
    collateral_required: bool | None = None
    co_applicant_required: bool | None = None
    description: str | None = None
    source_url: str | None = Field(default=None, max_length=1000)
    policy_version: str | None = Field(default=None, max_length=50)
    effective_date: date | None = None
    last_verified_at: datetime | None = None
    is_active: bool = True


class LoanProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    target_country: str | None = Field(default=None, max_length=100)
    study_level: str | None = Field(default=None, max_length=50)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    min_amount: Decimal | None = Field(default=None, ge=0)
    max_amount: Decimal | None = Field(default=None, ge=0)
    interest_rate_type: str | None = Field(default=None, max_length=30)
    interest_rate_min: Decimal | None = Field(default=None, ge=0)
    interest_rate_max: Decimal | None = Field(default=None, ge=0)
    processing_fee_percent: Decimal | None = Field(default=None, ge=0)
    processing_fee_fixed: Decimal | None = Field(default=None, ge=0)
    repayment_tenure_months: int | None = Field(default=None, gt=0)
    moratorium_months: int | None = Field(default=None, ge=0)
    collateral_required: bool | None = None
    co_applicant_required: bool | None = None
    description: str | None = None
    source_url: str | None = Field(default=None, max_length=1000)
    policy_version: str | None = Field(default=None, max_length=50)
    effective_date: date | None = None
    last_verified_at: datetime | None = None
    is_active: bool | None = None


class LoanProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    lender_id: uuid.UUID
    lender_name: str | None = None
    name: str
    target_country: str | None
    study_level: str | None
    currency: str
    min_amount: Decimal | None
    max_amount: Decimal | None
    interest_rate_type: str
    interest_rate_min: Decimal | None
    interest_rate_max: Decimal | None
    processing_fee_percent: Decimal | None
    processing_fee_fixed: Decimal | None
    repayment_tenure_months: int | None
    moratorium_months: int | None
    collateral_required: bool | None
    co_applicant_required: bool | None
    description: str | None
    source_url: str | None
    policy_version: str | None
    effective_date: date | None
    last_verified_at: datetime | None
    is_active: bool
    policies: list[LenderPolicyResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class LoanEstimateRequest(BaseModel):
    principal: Decimal = Field(gt=0)
    annual_interest_rate: Decimal = Field(ge=0)
    tenure_months: int = Field(gt=0)
    processing_fee_percent: Decimal | None = Field(default=None, ge=0)
    processing_fee_fixed: Decimal | None = Field(default=None, ge=0)


class LoanEstimateResponse(BaseModel):
    principal: Decimal
    annual_interest_rate: Decimal
    tenure_months: int
    monthly_emi: Decimal
    total_interest: Decimal
    total_repayment: Decimal
    estimated_processing_fee: Decimal | None = None


class PolicyCheckItem(BaseModel):
    check_name: str
    status: str  # satisfied | unmet | needs_review
    message: str


class LoanComparisonItem(BaseModel):
    loan_product_id: uuid.UUID
    lender_id: uuid.UUID
    lender_name: str
    lender_type: str
    product_name: str
    target_country: str | None
    study_level: str | None
    currency: str
    min_amount: Decimal | None
    max_amount: Decimal | None
    interest_rate_type: str
    interest_rate_min: Decimal | None
    interest_rate_max: Decimal | None
    processing_fee_percent: Decimal | None
    processing_fee_fixed: Decimal | None
    repayment_tenure_months: int | None
    moratorium_months: int | None
    collateral_required: bool | None
    co_applicant_required: bool | None
    source_url: str | None
    policy_version: str | None
    effective_date: date | None
    last_verified_at: datetime | None

    status: str  # potential_match | not_match | needs_review
    estimated_emi_min: Decimal | None = None
    estimated_emi_max: Decimal | None = None
    total_repayment_min: Decimal | None = None
    total_repayment_max: Decimal | None = None
    estimated_processing_fee: Decimal | None = None
    applied_tenure_months: int | None = None
    checks: list[PolicyCheckItem] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    summary: str


class LoanComparisonListResponse(BaseModel):
    student_id: uuid.UUID
    requested_amount: Decimal | None = None
    requested_currency: str | None = None
    requested_tenure_months: int | None = None
    total: int
    comparisons: list[LoanComparisonItem]
    disclaimer: str = (
        "Loan comparisons are decision-support estimates only and do not "
        "constitute loan approval, underwriting, or a rate guarantee."
    )
