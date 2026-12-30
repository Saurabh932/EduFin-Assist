import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.enums import VerificationStatus


class StudentCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    country: str | None = Field(default=None, max_length=100)
    target_country: str | None = Field(default=None, max_length=100)
    nationality: str | None = Field(default=None, max_length=100)
    country_of_residence: str | None = Field(default=None, max_length=100)
    residency_verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    financial_need_declared: bool | None = None
    financial_need_verification_status: VerificationStatus = (
        VerificationStatus.UNVERIFIED
    )


class StudentUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    country: str | None = Field(default=None, max_length=100)
    target_country: str | None = Field(default=None, max_length=100)
    nationality: str | None = Field(default=None, max_length=100)
    country_of_residence: str | None = Field(default=None, max_length=100)
    residency_verification_status: VerificationStatus | None = None
    financial_need_declared: bool | None = None
    financial_need_verification_status: VerificationStatus | None = None


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    first_name: str
    last_name: str
    email: str | None
    phone: str | None
    country: str | None
    target_country: str | None
    nationality: str | None
    country_of_residence: str | None
    residency_verification_status: VerificationStatus
    financial_need_declared: bool | None
    financial_need_verification_status: VerificationStatus
    created_at: datetime
    updated_at: datetime