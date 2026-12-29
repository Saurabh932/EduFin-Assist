
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.models.enums import LanguageScoreFormat, LanguageTestType
from app.schemas.academic_record import AcademicRecordCreate
from app.schemas.language_test import LanguageTestCreate


def test_academic_record_accepts_valid_score():
    record = AcademicRecordCreate(
        qualification="Bachelor's Degree",
        institution_name="ABC University",
        field_of_study="Computer Science",
        grading_system="percentage",
        score=Decimal("82.50"),
        maximum_score=Decimal("100"),
        graduation_year=2025,
    )

    assert record.score == Decimal("82.50")


def test_academic_record_rejects_score_above_maximum():
    with pytest.raises(ValidationError):
        AcademicRecordCreate(
            qualification="Bachelor's Degree",
            institution_name="ABC University",
            grading_system="percentage",
            score=Decimal("105"),
            maximum_score=Decimal("100"),
        )


def test_ielts_record_accepts_valid_scores():
    record = LanguageTestCreate(
        test_type=LanguageTestType.IELTS,
        score_format=LanguageScoreFormat.IELTS_BAND,
        overall_score=Decimal("7.5"),
        listening_score=Decimal("8.0"),
        reading_score=Decimal("7.5"),
        writing_score=Decimal("7.0"),
        speaking_score=Decimal("7.0"),
        test_date=date(2026, 6, 10),
    )

    assert record.overall_score == Decimal("7.5")


def test_toefl_2026_format_is_accepted():
    record = LanguageTestCreate(
        test_type=LanguageTestType.TOEFL,
        score_format=LanguageScoreFormat.TOEFL_2026,
        overall_score=Decimal("5.0"),
        test_date=date(2026, 3, 10),
    )

    assert record.score_format == LanguageScoreFormat.TOEFL_2026


def test_legacy_toefl_format_is_accepted():
    record = LanguageTestCreate(
        test_type=LanguageTestType.TOEFL,
        score_format=LanguageScoreFormat.TOEFL_LEGACY_120,
        overall_score=Decimal("105"),
        listening_score=Decimal("27"),
        test_date=date(2025, 10, 10),
    )

    assert record.overall_score == Decimal("105")


def test_toefl_format_mismatch_is_rejected():
    with pytest.raises(ValidationError):
        LanguageTestCreate(
            test_type=LanguageTestType.TOEFL,
            score_format=LanguageScoreFormat.TOEFL_2026,
            overall_score=Decimal("5"),
            test_date=date(2025, 10, 10),
        )

