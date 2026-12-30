from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

from app.models.enums import VerificationStatus
from app.schemas.student import StudentCreate, StudentResponse, StudentUpdate
from app.services.scholarship_eligibility import (
    ELIGIBLE,
    NEEDS_REVIEW,
    NOT_ELIGIBLE,
    evaluate_financial_need_requirement,
    evaluate_nationality_requirement,
    evaluate_residency_requirement,
    evaluate_scholarship,
)


def make_student(**overrides):
    defaults = {
        "id": uuid4(),
        "country": "India",
        "target_country": "Germany",
        "nationality": None,
        "country_of_residence": None,
        "residency_verification_status": VerificationStatus.UNVERIFIED,
        "financial_need_declared": None,
        "financial_need_verification_status": VerificationStatus.UNVERIFIED,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def make_academic_record(**overrides):
    defaults = {
        "id": uuid4(),
        "qualification": "Bachelor of Technology",
        "field_of_study": "Computer Science",
        "grading_system": "CGPA",
        "score": Decimal("8.50"),
        "maximum_score": Decimal("10.00"),
        "verification_status": VerificationStatus.VERIFIED,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def make_requirement(**overrides):
    defaults = {
        "id": uuid4(),
        "requirement_type": "academic",
        "qualification": None,
        "grading_system": None,
        "minimum_score": None,
        "maximum_score": None,
        "nationality": None,
        "residency_country": None,
        "degree_level": None,
        "field_of_study": None,
        "requires_financial_need": None,
        "description": None,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def make_group(requirements, **overrides):
    defaults = {
        "id": uuid4(),
        "group_name": "Default Group",
        "category": "academic",
        "is_active": True,
        "source_url": "https://example.edu/scholarship-policy",
        "last_verified_at": datetime.now(timezone.utc),
        "valid_from": None,
        "valid_until": None,
        "requirements": requirements,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def make_scholarship(groups, **overrides):
    defaults = {
        "id": uuid4(),
        "name": "Example Scholarship",
        "provider_name": "Example Foundation",
        "country": "Germany",
        "study_level": "Masters",
        "funding_type": "Partial",
        "award_amount": Decimal("10000.00"),
        "award_currency": "EUR",
        "application_deadline": date.today() + timedelta(days=60),
        "application_url": "https://example.edu/apply",
        "source_url": "https://example.edu/scholarship",
        "last_verified_at": datetime.now(timezone.utc),
        "requirement_groups": groups,
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


# --------------------------------------------------
# STUDENT SCHEMA TESTS
# --------------------------------------------------


def test_student_schema_defaults_and_new_fields():
    created = StudentCreate(first_name="Aarav", last_name="Mehta")
    assert created.nationality is None
    assert created.country_of_residence is None
    assert created.residency_verification_status == VerificationStatus.UNVERIFIED
    assert created.financial_need_declared is None
    assert (
        created.financial_need_verification_status == VerificationStatus.UNVERIFIED
    )

    updated = StudentUpdate(
        nationality="India",
        country_of_residence="India",
        residency_verification_status=VerificationStatus.VERIFIED,
        financial_need_declared=True,
        financial_need_verification_status=VerificationStatus.VERIFIED,
    )
    assert updated.nationality == "India"
    assert updated.residency_verification_status == VerificationStatus.VERIFIED

    now = datetime.now(timezone.utc)
    response = StudentResponse(
        id=uuid4(),
        first_name="Aarav",
        last_name="Mehta",
        email=None,
        phone=None,
        country="India",
        target_country="Germany",
        nationality="India",
        country_of_residence="India",
        residency_verification_status=VerificationStatus.VERIFIED,
        financial_need_declared=True,
        financial_need_verification_status=VerificationStatus.VERIFIED,
        created_at=now,
        updated_at=now,
    )
    assert response.nationality == "India"
    assert response.financial_need_declared is True


# --------------------------------------------------
# NATIONALITY TESTS
# --------------------------------------------------


def test_nationality_missing_returns_needs_review():
    req = make_requirement(requirement_type="nationality", nationality="India")
    student = make_student(country="India", nationality=None)
    result = evaluate_nationality_requirement(req, student)
    assert result.status == NEEDS_REVIEW


def test_nationality_match_is_case_insensitive():
    req = make_requirement(requirement_type="nationality", nationality="India")
    student = make_student(nationality="  india ")
    result = evaluate_nationality_requirement(req, student)
    assert result.status == ELIGIBLE


def test_nationality_mismatch_returns_not_eligible():
    req = make_requirement(requirement_type="nationality", nationality="Germany")
    student = make_student(nationality="India")
    result = evaluate_nationality_requirement(req, student)
    assert result.status == NOT_ELIGIBLE


# --------------------------------------------------
# RESIDENCY TESTS
# --------------------------------------------------


def test_residency_does_not_fallback_to_country_or_target_country():
    req = make_requirement(
        requirement_type="residency", residency_country="Germany"
    )
    student = make_student(
        country="Germany",
        target_country="Germany",
        country_of_residence=None,
        residency_verification_status=VerificationStatus.VERIFIED,
    )
    result = evaluate_residency_requirement(req, student)
    assert result.status == NEEDS_REVIEW


def test_residency_unverified_returns_needs_review():
    req = make_requirement(
        requirement_type="residency", residency_country="India"
    )
    student = make_student(
        country_of_residence="India",
        residency_verification_status=VerificationStatus.UNVERIFIED,
    )
    result = evaluate_residency_requirement(req, student)
    assert result.status == NEEDS_REVIEW


def test_residency_verified_match_and_mismatch():
    req = make_requirement(
        requirement_type="residency", residency_country="India"
    )
    matched = make_student(
        country_of_residence="India",
        residency_verification_status=VerificationStatus.VERIFIED,
    )
    mismatched = make_student(
        country_of_residence="Canada",
        residency_verification_status=VerificationStatus.VERIFIED,
    )
    assert evaluate_residency_requirement(req, matched).status == ELIGIBLE
    assert (
        evaluate_residency_requirement(req, mismatched).status == NOT_ELIGIBLE
    )


# --------------------------------------------------
# FINANCIAL NEED TESTS
# --------------------------------------------------


def test_financial_need_not_required_is_eligible():
    req = make_requirement(
        requirement_type="financial_need", requires_financial_need=False
    )
    student = make_student(financial_need_declared=None)
    assert evaluate_financial_need_requirement(req, student).status == ELIGIBLE


def test_financial_need_missing_or_unverified_returns_needs_review():
    req = make_requirement(
        requirement_type="financial_need", requires_financial_need=True
    )
    missing = make_student(financial_need_declared=None)
    unverified = make_student(
        financial_need_declared=True,
        financial_need_verification_status=VerificationStatus.UNVERIFIED,
    )
    assert (
        evaluate_financial_need_requirement(req, missing).status == NEEDS_REVIEW
    )
    assert (
        evaluate_financial_need_requirement(req, unverified).status
        == NEEDS_REVIEW
    )


def test_financial_need_verified_true_and_false():
    req = make_requirement(
        requirement_type="financial_need", requires_financial_need=True
    )
    has_need = make_student(
        financial_need_declared=True,
        financial_need_verification_status=VerificationStatus.VERIFIED,
    )
    no_need = make_student(
        financial_need_declared=False,
        financial_need_verification_status=VerificationStatus.VERIFIED,
    )
    assert evaluate_financial_need_requirement(req, has_need).status == ELIGIBLE
    assert (
        evaluate_financial_need_requirement(req, no_need).status == NOT_ELIGIBLE
    )


# --------------------------------------------------
# FULL SCHOLARSHIP EVALUATION (AND/OR, DEADLINE, POLICY)
# --------------------------------------------------


def test_full_scholarship_eligible_with_all_verified_criteria():
    academic_group = make_group(
        [
            make_requirement(
                requirement_type="academic",
                qualification="Bachelor",
                field_of_study="Computer Science",
                grading_system="CGPA",
                minimum_score=Decimal("8.0"),
                maximum_score=Decimal("10.0"),
            ),
            make_requirement(
                requirement_type="degree_level",
                degree_level="Bachelor",
            ),
        ],
        category="academic",
        group_name="Academic Track",
    )
    profile_group = make_group(
        [
            make_requirement(
                requirement_type="nationality",
                nationality="India",
            ),
            make_requirement(
                requirement_type="residency",
                residency_country="India",
            ),
            make_requirement(
                requirement_type="financial_need",
                requires_financial_need=True,
            ),
        ],
        category="profile",
        group_name="Profile Eligibility",
    )
    scholarship = make_scholarship([academic_group, profile_group])
    student = make_student(
        nationality="India",
        country_of_residence="India",
        residency_verification_status=VerificationStatus.VERIFIED,
        financial_need_declared=True,
        financial_need_verification_status=VerificationStatus.VERIFIED,
    )
    result = evaluate_scholarship(
        student, scholarship, [make_academic_record()]
    )
    assert result.status == ELIGIBLE
    assert result.warnings == []


def test_alternative_groups_in_same_category_use_or_logic():
    option_a = make_group(
        [make_requirement(requirement_type="nationality", nationality="Canada")],
        category="eligibility",
        group_name="Canadian Citizens",
    )
    option_b = make_group(
        [make_requirement(requirement_type="nationality", nationality="India")],
        category="eligibility",
        group_name="Indian Citizens",
    )
    scholarship = make_scholarship([option_a, option_b])
    student = make_student(nationality="India")
    result = evaluate_scholarship(student, scholarship, [])
    assert result.status == ELIGIBLE


def test_expired_deadline_returns_not_eligible():
    group = make_group(
        [make_requirement(requirement_type="nationality", nationality="India")],
        category="eligibility",
    )
    scholarship = make_scholarship(
        [group],
        application_deadline=date.today() - timedelta(days=1),
    )
    student = make_student(nationality="India")
    result = evaluate_scholarship(student, scholarship, [])
    assert result.status == NOT_ELIGIBLE
    assert any("deadline" in w.lower() for w in result.warnings)


def test_unverified_policy_triggers_needs_review_and_warning():
    group = make_group(
        [make_requirement(requirement_type="nationality", nationality="India")],
        category="eligibility",
        source_url=None,
        last_verified_at=None,
    )
    scholarship = make_scholarship(
        [group],
        source_url=None,
        last_verified_at=None,
    )
    student = make_student(nationality="India")
    result = evaluate_scholarship(student, scholarship, [])
    assert result.status == NEEDS_REVIEW
    assert len(result.warnings) >= 2
