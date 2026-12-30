from datetime import date, datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

from app.models.enums import VerificationStatus
from app.services.financial_intelligence import (
    NEEDS_REVIEW,
    NOT_MATCH,
    POTENTIAL_MATCH,
    calculate_emi,
    calculate_processing_fee,
    evaluate_loan_product,
)

NOW = datetime.now(timezone.utc)


def make_student(**overrides):
    defaults = {
        "id": uuid4(),
        "country": "India",
        "target_country": "Germany",
        "nationality": "India",
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def make_product(policies=None, **overrides):
    defaults = {
        "id": uuid4(),
        "lender": SimpleNamespace(id=uuid4(), name="Demo Bank", lender_type="bank"),
        "name": "Demo EUR Loan",
        "target_country": "Germany",
        "study_level": "Masters",
        "currency": "EUR",
        "min_amount": Decimal("5000.00"),
        "max_amount": Decimal("50000.00"),
        "interest_rate_type": "fixed",
        "interest_rate_min": Decimal("9.00"),
        "interest_rate_max": Decimal("10.00"),
        "processing_fee_percent": Decimal("1.00"),
        "processing_fee_fixed": None,
        "repayment_tenure_months": 120,
        "moratorium_months": 12,
        "collateral_required": False,
        "co_applicant_required": True,
        "source_url": "https://example.com/loan-policy",
        "policy_version": "2026.1",
        "effective_date": date(2026, 1, 1),
        "last_verified_at": NOW,
        "policies": policies or [],
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def test_calculate_emi_standard_and_zero_rate():
    est = calculate_emi(Decimal("12000"), Decimal("12"), 12)
    assert est.monthly_emi == Decimal("1066.19")
    assert est.total_repayment > Decimal("12000")

    zero = calculate_emi(Decimal("12000"), Decimal("0"), 12)
    assert zero.monthly_emi == Decimal("1000.00")
    assert zero.total_interest == Decimal("0.00")


def test_calculate_processing_fee_variants():
    assert calculate_processing_fee(Decimal("20000"), None, None) is None
    assert calculate_processing_fee(
        Decimal("20000"), Decimal("1.50"), Decimal("200")
    ) == Decimal("500.00")


def test_evaluate_loan_product_potential_match():
    student = make_student()
    product = make_product()
    item = evaluate_loan_product(
        student=student,
        academic_records=[],
        product=product,
        requested_amount=Decimal("25000"),
        requested_currency="EUR",
        requested_tenure_months=120,
    )
    assert item.status == POTENTIAL_MATCH
    assert item.estimated_emi_min is not None
    assert item.estimated_emi_max is not None
    assert item.estimated_processing_fee == Decimal("250.00")


def test_evaluate_loan_product_currency_mismatch_is_needs_review():
    student = make_student()
    product = make_product(currency="EUR")
    item = evaluate_loan_product(
        student=student,
        academic_records=[],
        product=product,
        requested_amount=Decimal("25000"),
        requested_currency="USD",
    )
    assert item.status == NEEDS_REVIEW
    assert item.estimated_emi_min is None


def test_evaluate_loan_product_out_of_range_amount_is_not_match():
    student = make_student()
    product = make_product(min_amount=Decimal("5000"), max_amount=Decimal("20000"))
    item = evaluate_loan_product(
        student=student,
        academic_records=[],
        product=product,
        requested_amount=Decimal("30000"),
        requested_currency="EUR",
    )
    assert item.status == NOT_MATCH


def test_evaluate_loan_product_unverified_unknown_terms_is_needs_review():
    student = make_student()
    product = make_product(
        interest_rate_min=None,
        interest_rate_max=None,
        collateral_required=None,
        co_applicant_required=None,
        source_url=None,
        last_verified_at=None,
    )
    item = evaluate_loan_product(student=student, academic_records=[], product=product)
    assert item.status == NEEDS_REVIEW
    assert "Interest rate" in item.missing_information
    assert "Collateral requirement" in item.missing_information
    assert "Co-applicant requirement" in item.missing_information
    assert len(item.warnings) >= 1


def test_evaluate_loan_product_policy_nationality_and_academic():
    policy = SimpleNamespace(
        title="Merit Policy",
        is_active=True,
        eligible_nationality="India",
        min_academic_score=Decimal("7.50"),
        grading_system="CGPA",
        maximum_score=Decimal("10.00"),
        source_url="https://example.com/policy",
        last_verified_at=NOW,
    )
    product = make_product(policies=[policy])
    verified_rec = SimpleNamespace(
        grading_system="CGPA",
        score=Decimal("8.50"),
        maximum_score=Decimal("10.00"),
        verification_status=VerificationStatus.VERIFIED,
    )
    low_rec = SimpleNamespace(
        grading_system="CGPA",
        score=Decimal("6.50"),
        maximum_score=Decimal("10.00"),
        verification_status=VerificationStatus.VERIFIED,
    )
    ok = evaluate_loan_product(make_student(nationality="India"), [verified_rec], product)
    assert ok.status == POTENTIAL_MATCH

    fail = evaluate_loan_product(make_student(nationality="India"), [low_rec], product)
    assert fail.status == NOT_MATCH
