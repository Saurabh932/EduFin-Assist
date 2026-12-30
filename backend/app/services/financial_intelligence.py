import re
import uuid
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.lender import Lender
from app.models.lender_policy import LenderPolicy
from app.models.loan_product import LoanProduct
from app.models.student import Student
from app.models.student_academic_record import StudentAcademicRecord
from app.schemas.finance import (
    LoanComparisonItem,
    LoanComparisonListResponse,
    LoanEstimateResponse,
    PolicyCheckItem,
)

POTENTIAL_MATCH = "potential_match"
NOT_MATCH = "not_match"
NEEDS_REVIEW = "needs_review"

SATISFIED = "satisfied"
UNMET = "unmet"
CHECK_REVIEW = "needs_review"

TWO_PLACES = Decimal("0.01")


def _money(value: Decimal) -> Decimal:
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def _normalize(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def _is_verified(record) -> bool:
    status = record.verification_status
    val = status.value if hasattr(status, "value") else status
    return val == "verified"


# ---------------------------------------------------------------------------
# PURE DETERMINISTIC CALCULATIONS
# ---------------------------------------------------------------------------


def calculate_emi(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
) -> LoanEstimateResponse:
    """Standard amortizing loan EMI formula. Handles 0% interest cleanly."""
    if annual_interest_rate == 0:
        emi = principal / Decimal(tenure_months)
    else:
        monthly_rate = (annual_interest_rate / Decimal("100")) / Decimal("12")
        factor = (Decimal("1") + monthly_rate) ** tenure_months
        emi = principal * monthly_rate * factor / (factor - Decimal("1"))

    emi_rounded = _money(emi)
    total_repayment = _money(emi * Decimal(tenure_months))
    total_interest = _money(total_repayment - principal)

    return LoanEstimateResponse(
        principal=_money(principal),
        annual_interest_rate=annual_interest_rate,
        tenure_months=tenure_months,
        monthly_emi=emi_rounded,
        total_interest=total_interest,
        total_repayment=total_repayment,
    )


def calculate_processing_fee(
    principal: Decimal,
    processing_fee_percent: Decimal | None,
    processing_fee_fixed: Decimal | None,
) -> Decimal | None:
    if processing_fee_percent is None and processing_fee_fixed is None:
        return None
    fee = Decimal("0")
    if processing_fee_percent is not None:
        fee += principal * (processing_fee_percent / Decimal("100"))
    if processing_fee_fixed is not None:
        fee += processing_fee_fixed
    return _money(fee)


def estimate_loan(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
    processing_fee_percent: Decimal | None = None,
    processing_fee_fixed: Decimal | None = None,
) -> LoanEstimateResponse:
    result = calculate_emi(principal, annual_interest_rate, tenure_months)
    result.estimated_processing_fee = calculate_processing_fee(
        principal, processing_fee_percent, processing_fee_fixed
    )
    return result


# ---------------------------------------------------------------------------
# DETERMINISTIC COMPARISON LOGIC
# ---------------------------------------------------------------------------


def evaluate_loan_product(
    student,
    academic_records: list,
    product: LoanProduct,
    requested_amount: Decimal | None = None,
    requested_currency: str | None = None,
    requested_tenure_months: int | None = None,
) -> LoanComparisonItem:
    checks: list[PolicyCheckItem] = []
    warnings: list[str] = []
    missing_info: list[str] = []

    # 1. Source & policy verification check
    product_verified = product.last_verified_at is not None and bool(product.source_url)
    if not product_verified:
        warnings.append(
            "Loan product terms lack source verification (source URL and verification date)."
        )

    # 2. Target country check (when both specified)
    if product.target_country and student.target_country:
        if _normalize(product.target_country) == _normalize(student.target_country):
            checks.append(
                PolicyCheckItem(
                    check_name="Destination country",
                    status=SATISFIED,
                    message=f"Supports study in {student.target_country}.",
                )
            )
        else:
            checks.append(
                PolicyCheckItem(
                    check_name="Destination country",
                    status=UNMET,
                    message=(
                        f"Product targets {product.target_country}, "
                        f"student target is {student.target_country}."
                    ),
                )
            )
    elif product.target_country and not student.target_country:
        missing_info.append("Student target country")
        checks.append(
            PolicyCheckItem(
                check_name="Destination country",
                status=CHECK_REVIEW,
                message="Student target country is not set.",
            )
        )

    # 3. Loan amount check (strictly no silent currency conversion)
    if requested_amount is not None:
        req_curr = (requested_currency or "").upper()
        prod_curr = product.currency.upper()
        if not req_curr:
            checks.append(
                PolicyCheckItem(
                    check_name="Loan amount",
                    status=CHECK_REVIEW,
                    message="Currency is required to compare the requested amount.",
                )
            )
        elif req_curr != prod_curr:
            checks.append(
                PolicyCheckItem(
                    check_name="Loan amount",
                    status=CHECK_REVIEW,
                    message=(
                        f"Requested currency ({req_curr}) differs from product currency "
                        f"({prod_curr}); currencies are not automatically converted."
                    ),
                )
            )
        else:
            below_min = (
                product.min_amount is not None and requested_amount < product.min_amount
            )
            above_max = (
                product.max_amount is not None and requested_amount > product.max_amount
            )
            if below_min or above_max:
                checks.append(
                    PolicyCheckItem(
                        check_name="Loan amount",
                        status=UNMET,
                        message=(
                            f"Requested {prod_curr} {requested_amount:,.2f} is outside "
                            f"the product range ({product.min_amount or 0} – "
                            f"{product.max_amount or 'no cap'})."
                        ),
                    )
                )
            else:
                checks.append(
                    PolicyCheckItem(
                        check_name="Loan amount",
                        status=SATISFIED,
                        message=f"Requested {prod_curr} {requested_amount:,.2f} is within product limits.",
                    )
                )

    # 4. Evaluate structured active lender policies
    active_policies = [p for p in (product.policies or []) if p.is_active]
    for policy in active_policies:
        if not (policy.last_verified_at is not None and bool(policy.source_url)):
            warnings.append(f"Policy '{policy.title}' needs source verification.")

        if policy.eligible_nationality:
            if not student.nationality:
                missing_info.append("Student nationality")
                checks.append(
                    PolicyCheckItem(
                        check_name=f"Policy: {policy.title} (nationality)",
                        status=CHECK_REVIEW,
                        message="Student nationality is not provided.",
                    )
                )
            elif _normalize(student.nationality) == _normalize(
                policy.eligible_nationality
            ):
                checks.append(
                    PolicyCheckItem(
                        check_name=f"Policy: {policy.title} (nationality)",
                        status=SATISFIED,
                        message=f"Nationality matches {policy.eligible_nationality}.",
                    )
                )
            else:
                checks.append(
                    PolicyCheckItem(
                        check_name=f"Policy: {policy.title} (nationality)",
                        status=UNMET,
                        message=(
                            f"Policy requires nationality '{policy.eligible_nationality}', "
                            f"student is '{student.nationality}'."
                        ),
                    )
                )

        if policy.min_academic_score is not None:
            req_grading = (policy.grading_system or "").strip().lower()
            verified_records = [r for r in academic_records if _is_verified(r)]
            unverified_records = [r for r in academic_records if not _is_verified(r)]
            comparable = [
                r
                for r in verified_records
                if (not req_grading or r.grading_system.strip().lower() == req_grading)
                and (
                    policy.maximum_score is None
                    or Decimal(str(r.maximum_score)) == Decimal(str(policy.maximum_score))
                )
            ]
            if any(
                Decimal(str(r.score)) >= Decimal(str(policy.min_academic_score))
                for r in comparable
            ):
                checks.append(
                    PolicyCheckItem(
                        check_name=f"Policy: {policy.title} (academic)",
                        status=SATISFIED,
                        message=f"Verified academic score meets minimum {policy.min_academic_score}.",
                    )
                )
            elif comparable:
                checks.append(
                    PolicyCheckItem(
                        check_name=f"Policy: {policy.title} (academic)",
                        status=UNMET,
                        message=(
                            f"Verified academic score is below minimum {policy.min_academic_score} "
                            f"({policy.grading_system or 'required scale'})."
                        ),
                    )
                )
            else:
                missing_info.append(
                    "Verified academic record on required grading scale"
                    if not unverified_records
                    else "Verification of existing academic record"
                )
                checks.append(
                    PolicyCheckItem(
                        check_name=f"Policy: {policy.title} (academic)",
                        status=CHECK_REVIEW,
                        message=(
                            "No verified academic record matches the policy grading scale "
                            f"({policy.grading_system or 'unspecified'})."
                        ),
                    )
                )

    # 5. Track explicit unknown loan terms
    if product.interest_rate_min is None and product.interest_rate_max is None:
        missing_info.append("Interest rate")
    if product.collateral_required is None:
        missing_info.append("Collateral requirement")
    if product.co_applicant_required is None:
        missing_info.append("Co-applicant requirement")

    # 6. Calculate deterministic EMI / repayment range when amount + rate + tenure exist
    applied_tenure = requested_tenure_months or product.repayment_tenure_months
    emi_min = emi_max = total_min = total_max = proc_fee = None
    can_price = (
        requested_amount is not None
        and (requested_currency or "").upper() == product.currency.upper()
        and applied_tenure is not None
        and applied_tenure > 0
    )

    if can_price:
        proc_fee = calculate_processing_fee(
            requested_amount,
            product.processing_fee_percent,
            product.processing_fee_fixed,
        )
        rate_low = product.interest_rate_min
        rate_high = product.interest_rate_max
        if rate_low is not None:
            est_low = calculate_emi(requested_amount, rate_low, applied_tenure)
            emi_min = est_low.monthly_emi
            total_min = est_low.total_repayment
        if rate_high is not None:
            est_high = calculate_emi(requested_amount, rate_high, applied_tenure)
            emi_max = est_high.monthly_emi
            total_max = est_high.total_repayment
        elif rate_low is not None:
            emi_max = emi_min
            total_max = total_min

    # 7. Determine overall comparison status conservatively
    check_statuses = [c.status for c in checks]
    if UNMET in check_statuses:
        status = NOT_MATCH
        summary = "One or more documented loan criteria are not met."
    elif (
        not product_verified
        or warnings
        or CHECK_REVIEW in check_statuses
        or missing_info
    ):
        status = NEEDS_REVIEW
        summary = "Requires verification of missing student details or lender policy terms."
    else:
        status = POTENTIAL_MATCH
        summary = "All checked criteria align with documented terms (not a loan approval)."

    return LoanComparisonItem(
        loan_product_id=product.id,
        lender_id=product.lender.id,
        lender_name=product.lender.name,
        lender_type=product.lender.lender_type,
        product_name=product.name,
        target_country=product.target_country,
        study_level=product.study_level,
        currency=product.currency,
        min_amount=product.min_amount,
        max_amount=product.max_amount,
        interest_rate_type=product.interest_rate_type,
        interest_rate_min=product.interest_rate_min,
        interest_rate_max=product.interest_rate_max,
        processing_fee_percent=product.processing_fee_percent,
        processing_fee_fixed=product.processing_fee_fixed,
        repayment_tenure_months=product.repayment_tenure_months,
        moratorium_months=product.moratorium_months,
        collateral_required=product.collateral_required,
        co_applicant_required=product.co_applicant_required,
        source_url=product.source_url,
        policy_version=product.policy_version,
        effective_date=product.effective_date,
        last_verified_at=product.last_verified_at,
        status=status,
        estimated_emi_min=emi_min,
        estimated_emi_max=emi_max,
        total_repayment_min=total_min,
        total_repayment_max=total_max,
        estimated_processing_fee=proc_fee,
        applied_tenure_months=applied_tenure,
        checks=checks,
        warnings=warnings,
        missing_information=missing_info,
        summary=summary,
    )


async def compare_student_loans(
    db: AsyncSession,
    student_id: uuid.UUID,
    requested_amount: Decimal | None = None,
    requested_currency: str | None = None,
    requested_tenure_months: int | None = None,
    target_country: str | None = None,
) -> tuple[LoanComparisonListResponse | None, str | None]:
    student = await db.get(Student, student_id)
    if student is None:
        return None, "student"

    academic_result = await db.execute(
        select(StudentAcademicRecord)
        .where(StudentAcademicRecord.student_id == student_id)
        .order_by(StudentAcademicRecord.created_at.desc())
    )
    academic_records = list(academic_result.scalars().all())

    query = (
        select(LoanProduct)
        .join(Lender, LoanProduct.lender_id == Lender.id)
        .options(selectinload(LoanProduct.lender), selectinload(LoanProduct.policies))
        .where(LoanProduct.is_active.is_(True), Lender.is_active.is_(True))
        .order_by(Lender.name.asc(), LoanProduct.name.asc())
    )
    if target_country:
        query = query.where(LoanProduct.target_country.ilike(f"%{target_country}%"))

    products = list((await db.execute(query)).scalars().unique().all())

    comparisons = [
        evaluate_loan_product(
            student=student,
            academic_records=academic_records,
            product=product,
            requested_amount=requested_amount,
            requested_currency=requested_currency,
            requested_tenure_months=requested_tenure_months,
        )
        for product in products
    ]

    status_rank = {POTENTIAL_MATCH: 0, NEEDS_REVIEW: 1, NOT_MATCH: 2}
    comparisons.sort(
        key=lambda item: (
            status_rank.get(item.status, 3),
            item.interest_rate_min if item.interest_rate_min is not None else Decimal("999"),
        )
    )

    return (
        LoanComparisonListResponse(
            student_id=student_id,
            requested_amount=requested_amount,
            requested_currency=requested_currency.upper() if requested_currency else None,
            requested_tenure_months=requested_tenure_months,
            total=len(comparisons),
            comparisons=comparisons,
        ),
        None,
    )
