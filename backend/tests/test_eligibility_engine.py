
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.models.enums import LanguageScoreFormat, LanguageTestType
from app.services.eligibility_engine import (
    ELIGIBLE,
    NEEDS_REVIEW,
    NOT_ELIGIBLE,
    combine_and,
    combine_or,
    evaluate_academic_requirement,
    evaluate_language_requirement,
    evaluate_requirement,
    qualification_matches,
)


def make_academic_requirement(**overrides):
    values = {
        "id": uuid4(),
        "requirement_type": "academic",
        "qualification": "Bachelor's Degree",
        "minimum_score": Decimal("7.0"),
        "grading_system": "cgpa",
        "maximum_score": Decimal("10"),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_academic_record(**overrides):
    values = {
        "id": uuid4(),
        "qualification": "Bachelor of Technology",
        "verification_status": "verified",
        "grading_system": "cgpa",
        "score": Decimal("8.0"),
        "maximum_score": Decimal("10"),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_language_requirement(**overrides):
    values = {
        "id": uuid4(),
        "requirement_type": "language",
        "language_test_type": LanguageTestType.IELTS,
        "language_score_format": LanguageScoreFormat.IELTS_BAND,
        "minimum_score": Decimal("6.5"),
        "minimum_listening_score": Decimal("6.0"),
        "minimum_reading_score": Decimal("6.0"),
        "minimum_writing_score": Decimal("6.0"),
        "minimum_speaking_score": Decimal("6.0"),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_language_record(**overrides):
    values = {
        "id": uuid4(),
        "test_type": LanguageTestType.IELTS,
        "score_format": LanguageScoreFormat.IELTS_BAND,
        "verification_status": "verified",
        "overall_score": Decimal("7.0"),
        "listening_score": Decimal("7.0"),
        "reading_score": Decimal("7.0"),
        "writing_score": Decimal("6.5"),
        "speaking_score": Decimal("6.5"),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_combine_and_requires_every_requirement_to_pass():
    assert combine_and([ELIGIBLE, ELIGIBLE]) == ELIGIBLE
    assert combine_and([ELIGIBLE, NEEDS_REVIEW]) == NEEDS_REVIEW
    assert combine_and([ELIGIBLE, NOT_ELIGIBLE]) == NOT_ELIGIBLE


def test_combine_or_accepts_any_passing_group():
    assert combine_or([NOT_ELIGIBLE, ELIGIBLE]) == ELIGIBLE
    assert combine_or([NOT_ELIGIBLE, NEEDS_REVIEW]) == NEEDS_REVIEW
    assert combine_or([NOT_ELIGIBLE, NOT_ELIGIBLE]) == NOT_ELIGIBLE


def test_empty_requirement_combinations_need_review():
    assert combine_and([]) == NEEDS_REVIEW
    assert combine_or([]) == NEEDS_REVIEW


@pytest.mark.parametrize(
    "required,actual,expected",
    [
        ("Bachelor's Degree", "Bachelor of Technology", True),
        ("Bachelor's Degree", "B.Tech", True),
        ("Master's Degree", "M.Sc Computer Science", True),
        ("Bachelor's Degree", "High School", False),
        ("Bachelor's Degree", None, False),
        (None, "Bachelor of Technology", True),
    ],
)
def test_qualification_matching(required, actual, expected):
    assert qualification_matches(required, actual) is expected


def test_academic_requirement_passes_with_verified_matching_record():
    requirement = make_academic_requirement()
    record = make_academic_record()

    result = evaluate_academic_requirement(requirement, [record])

    assert result.status == ELIGIBLE
    assert result.matched_record_id == record.id


def test_academic_requirement_needs_review_for_unverified_record():
    requirement = make_academic_requirement()
    record = make_academic_record(verification_status="pending")

    result = evaluate_academic_requirement(requirement, [record])

    assert result.status == NEEDS_REVIEW


def test_academic_requirement_fails_when_score_is_too_low():
    requirement = make_academic_requirement()
    record = make_academic_record(score=Decimal("6.5"))

    result = evaluate_academic_requirement(requirement, [record])

    assert result.status == NOT_ELIGIBLE


def test_academic_requirement_does_not_convert_grading_scales():
    requirement = make_academic_requirement()
    record = make_academic_record(
        grading_system="percentage",
        score=Decimal("85"),
        maximum_score=Decimal("100"),
    )

    result = evaluate_academic_requirement(requirement, [record])

    assert result.status == NEEDS_REVIEW
    assert "not automatically converted" in result.message


def test_academic_requirement_can_pass_without_score_minimum():
    requirement = make_academic_requirement(
        minimum_score=None,
        grading_system=None,
        maximum_score=None,
    )
    record = make_academic_record()

    result = evaluate_academic_requirement(requirement, [record])

    assert result.status == ELIGIBLE


def test_language_requirement_passes_when_all_scores_meet_minimums():
    requirement = make_language_requirement()
    record = make_language_record()

    result = evaluate_language_requirement(requirement, [record])

    assert result.status == ELIGIBLE
    assert result.matched_record_id == record.id


def test_language_requirement_fails_when_section_score_is_too_low():
    requirement = make_language_requirement()
    record = make_language_record(writing_score=Decimal("5.5"))

    result = evaluate_language_requirement(requirement, [record])

    assert result.status == NOT_ELIGIBLE
    assert "writing" in result.message


def test_language_requirement_needs_review_when_section_scores_missing():
    requirement = make_language_requirement()
    record = make_language_record(
        overall_score=Decimal("8.0"),
        listening_score=None,
        reading_score=None,
        writing_score=None,
        speaking_score=None,
    )

    result = evaluate_language_requirement(requirement, [record])

    assert result.status == NEEDS_REVIEW
    assert "missing language score" in result.message.lower()


def test_language_requirement_needs_review_for_unverified_test():
    requirement = make_language_requirement()
    record = make_language_record(verification_status="pending")

    result = evaluate_language_requirement(requirement, [record])

    assert result.status == NEEDS_REVIEW


def test_language_requirement_rejects_different_score_format():
    requirement = make_language_requirement()
    record = make_language_record(
        score_format=LanguageScoreFormat.TOEFL_LEGACY_120
    )

    result = evaluate_language_requirement(requirement, [record])

    assert result.status == NEEDS_REVIEW


def test_language_requirement_needs_review_without_configured_minimums():
    requirement = make_language_requirement(
        minimum_score=None,
        minimum_listening_score=None,
        minimum_reading_score=None,
        minimum_writing_score=None,
        minimum_speaking_score=None,
    )
    record = make_language_record()

    result = evaluate_language_requirement(requirement, [record])

    assert result.status == NEEDS_REVIEW


def test_unsupported_requirement_type_needs_review():
    requirement = SimpleNamespace(
        id=uuid4(),
        requirement_type="work_experience",
    )

    result = evaluate_requirement(requirement, [], [])

    assert result.status == NEEDS_REVIEW
