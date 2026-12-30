import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from app.models.enums import (
    LanguageScoreFormat,
    LanguageTestType,
    VerificationStatus,
)


TOEFL_SCORE_CHANGE_DATE = date(2026, 1, 21)


class LanguageTestCreate(BaseModel):
    test_type: LanguageTestType
    score_format: LanguageScoreFormat

    overall_score: Decimal = Field(
        ge=0,
        max_digits=6,
        decimal_places=2,
    )

    listening_score: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=6,
        decimal_places=2,
    )

    reading_score: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=6,
        decimal_places=2,
    )

    writing_score: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=6,
        decimal_places=2,
    )

    speaking_score: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=6,
        decimal_places=2,
    )

    test_date: date

    @model_validator(mode="after")
    def validate_test_scores(self):
        if self.test_date > date.today():
            raise ValueError("Test date cannot be in the future.")

        expected_formats = {
            LanguageTestType.IELTS: LanguageScoreFormat.IELTS_BAND,
            LanguageTestType.TOEFL: (
                LanguageScoreFormat.TOEFL_2026
                if self.test_date >= TOEFL_SCORE_CHANGE_DATE
                else LanguageScoreFormat.TOEFL_LEGACY_120
            ),
            LanguageTestType.PTE: LanguageScoreFormat.PTE_GSE,
        }

        expected_format = expected_formats[self.test_type]

        if self.score_format != expected_format:
            raise ValueError(
                f"Invalid score format for {self.test_type.value} "
                f"test dated {self.test_date}. "
                f"Expected {expected_format.value}."
            )

        scores = {
            "overall_score": self.overall_score,
            "listening_score": self.listening_score,
            "reading_score": self.reading_score,
            "writing_score": self.writing_score,
            "speaking_score": self.speaking_score,
        }

        for field_name, score in scores.items():
            if score is None:
                continue

            if self.score_format == LanguageScoreFormat.IELTS_BAND:
                if score > Decimal("9"):
                    raise ValueError(
                        f"{field_name} must be between 0 and 9."
                    )

                if score % Decimal("0.5") != 0:
                    raise ValueError(
                        f"{field_name} must use 0.5 band increments."
                    )

            elif self.score_format == LanguageScoreFormat.TOEFL_2026:
                if not Decimal("1") <= score <= Decimal("6"):
                    raise ValueError(
                        f"{field_name} must be between 1 and 6."
                    )

                if score % Decimal("0.5") != 0:
                    raise ValueError(
                        f"{field_name} must use 0.5 point increments."
                    )

            elif self.score_format == LanguageScoreFormat.TOEFL_LEGACY_120:
                maximum = (
                    Decimal("120")
                    if field_name == "overall_score"
                    else Decimal("30")
                )

                if score > maximum:
                    raise ValueError(
                        f"{field_name} cannot exceed {maximum}."
                    )

            elif self.score_format == LanguageScoreFormat.PTE_GSE:
                if not Decimal("10") <= score <= Decimal("90"):
                    raise ValueError(
                        f"{field_name} must be between 10 and 90."
                    )

                if score != score.to_integral_value():
                    raise ValueError(
                        f"{field_name} must be a whole number."
                    )

        return self


class LanguageTestUpdate(BaseModel):
    verification_status: VerificationStatus
    verified_by: str | None = Field(default=None, max_length=150)


class LanguageTestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    student_id: uuid.UUID

    test_type: LanguageTestType
    score_format: LanguageScoreFormat | None

    overall_score: Decimal

    listening_score: Decimal | None
    reading_score: Decimal | None
    writing_score: Decimal | None
    speaking_score: Decimal | None

    test_date: date

    source_document_id: uuid.UUID | None
    verification_status: VerificationStatus
    verified_by: str | None
    verified_at: datetime | None

    created_at: datetime
    updated_at: datetime