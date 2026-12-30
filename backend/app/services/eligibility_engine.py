
import re
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.student import Student
from app.models.student_academic_record import StudentAcademicRecord
from app.models.student_language_test import StudentLanguageTest
from app.models.programme import Programme
from app.models.admission_requirement_group import AdmissionRequirementGroup
from app.models.enums import VerificationStatus

from app.schemas.eligibility import (
    EligibilityResponse,
    CategoryEvaluation,
    RequirementGroupEvaluation,
    RequirementEvaluation,
)


ELIGIBLE = "eligible"
NOT_ELIGIBLE = "not_eligible"
NEEDS_REVIEW = "needs_review"


def value_of(value):
    return value.value if hasattr(value, "value") else value


def decimal_value(value):
    if value is None:
        return None
    return Decimal(str(value))


def is_verified(record) -> bool:
    return value_of(record.verification_status) == VerificationStatus.VERIFIED.value


def qualification_matches(required: str | None, actual: str | None) -> bool:
    if not required:
        return True

    if not actual:
        return False

    required_text = re.sub(r"[^a-z0-9]+", " ", required.lower()).strip()
    actual_text = re.sub(r"[^a-z0-9]+", " ", actual.lower()).strip()

    if required_text in actual_text or actual_text in required_text:
        return True

    # Common degree aliases for generic qualification requirements.
    if "bachelor" in required_text:
        aliases = (
            "bachelor", "b tech", "btech", "b e", "be ",
            "b sc", "bsc", "b com", "bcom", "bca", "bba",
        )
        return any(alias in actual_text for alias in aliases)

    if "master" in required_text:
        aliases = (
            "master", "m tech", "mtech", "m sc", "msc",
            "mca", "mba", "m com", "mcom",
        )
        return any(alias in actual_text for alias in aliases)

    return False


def combine_and(statuses: list[str]) -> str:
    if not statuses:
        return NEEDS_REVIEW

    if NOT_ELIGIBLE in statuses:
        return NOT_ELIGIBLE

    if NEEDS_REVIEW in statuses:
        return NEEDS_REVIEW

    return ELIGIBLE


def combine_or(statuses: list[str]) -> str:
    if not statuses:
        return NEEDS_REVIEW

    if ELIGIBLE in statuses:
        return ELIGIBLE

    if NEEDS_REVIEW in statuses:
        return NEEDS_REVIEW

    return NOT_ELIGIBLE


def evaluate_academic_requirement(requirement, records):
    matching = [
        record for record in records
        if qualification_matches(
            requirement.qualification,
            record.qualification,
        )
    ]

    verified = [record for record in matching if is_verified(record)]
    unverified = [record for record in matching if not is_verified(record)]

    if not verified:
        return RequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="academic",
            status=NEEDS_REVIEW,
            message=(
                "No verified academic record matches this qualification."
                if not unverified
                else "A matching academic record exists but requires verification."
            ),
        )

    minimum = decimal_value(requirement.minimum_score)

    # A qualification-only requirement does not need a score comparison.
    if minimum is None:
        record = verified[0]
        return RequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="academic",
            status=ELIGIBLE,
            message="Verified qualification requirement satisfied.",
            matched_record_id=record.id,
        )

    required_grading = (
        requirement.grading_system.strip().lower()
        if requirement.grading_system else None
    )

    comparable_records = []

    for record in verified:
        actual_grading = (
            record.grading_system.strip().lower()
            if record.grading_system else None
        )

        if required_grading and actual_grading != required_grading:
            continue

        # Do not silently convert between grading scales.
        if (
            requirement.maximum_score is not None
            and record.maximum_score is not None
            and decimal_value(requirement.maximum_score)
            != decimal_value(record.maximum_score)
        ):
            continue

        score = decimal_value(record.score)

        if score is None:
            continue

        comparable_records.append((record, score))

        if score >= minimum:
            return RequirementEvaluation(
                requirement_id=requirement.id,
                requirement_type="academic",
                status=ELIGIBLE,
                message="Verified academic score meets the minimum requirement.",
                matched_record_id=record.id,
                observed_score=str(score),
                required_score=str(minimum),
            )

    # An unverified record might change the outcome.
    if unverified:
        return RequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="academic",
            status=NEEDS_REVIEW,
            message="An unverified academic record may affect the result.",
        )

    if not comparable_records:
        scale_label = requirement.grading_system or "required grading scale"
        if requirement.maximum_score is not None:
            scale_label = f"{scale_label} (out of {decimal_value(requirement.maximum_score)})"
        return RequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="academic",
            status=NEEDS_REVIEW,
            message=(
                f"No verified academic record uses the {scale_label}; "
                "grading scales are not automatically converted."
            ),
        )

    observed_record, observed_score = comparable_records[0]

    return RequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type="academic",
        status=NOT_ELIGIBLE,
        message=(
            "Verified academic score is below the minimum requirement "
            f"({observed_score} < {minimum})."
        ),
        matched_record_id=observed_record.id,
        observed_score=str(observed_score),
        required_score=str(minimum),
    )


def evaluate_language_requirement(requirement, records):
    matching = [
        record for record in records
        if value_of(record.test_type)
        == value_of(requirement.language_test_type)
        and value_of(record.score_format)
        == value_of(requirement.language_score_format)
    ]

    verified = [record for record in matching if is_verified(record)]
    unverified = [record for record in matching if not is_verified(record)]

    if not verified:
        return RequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="language",
            status=NEEDS_REVIEW,
            message=(
                "No verified matching language test was found."
                if not unverified
                else "A matching language test exists but requires verification."
            ),
        )

    score_checks = [
        ("overall_score", requirement.minimum_score),
        ("listening_score", requirement.minimum_listening_score),
        ("reading_score", requirement.minimum_reading_score),
        ("writing_score", requirement.minimum_writing_score),
        ("speaking_score", requirement.minimum_speaking_score),
    ]

    configured_checks = [
        (field, decimal_value(minimum))
        for field, minimum in score_checks
        if minimum is not None
    ]

    if not configured_checks:
        return RequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="language",
            status=NEEDS_REVIEW,
            message="No minimum language score has been configured.",
        )

    has_missing_sections = False
    best_missing_detail = None
    best_failure_detail = None
    best_failed_record = None

    for record in verified:
        missing_fields = []
        failed_fields = []

        for field, minimum in configured_checks:
            raw_value = getattr(record, field)
            label = field.replace("_score", "")
            if raw_value is None:
                missing_fields.append(label)
            elif decimal_value(raw_value) < minimum:
                failed_fields.append(
                    f"{label} {decimal_value(raw_value)} < {minimum}"
                )

        if not failed_fields and not missing_fields:
            return RequirementEvaluation(
                requirement_id=requirement.id,
                requirement_type="language",
                status=ELIGIBLE,
                message="Verified language test meets all configured score requirements.",
                matched_record_id=record.id,
                observed_score=str(record.overall_score),
                required_score=str(requirement.minimum_score),
            )

        if not failed_fields and missing_fields:
            has_missing_sections = True
            best_missing_detail = (record, missing_fields)
        elif failed_fields and best_failure_detail is None:
            best_failure_detail = failed_fields
            best_failed_record = record

    if has_missing_sections and best_missing_detail is not None:
        record, missing_fields = best_missing_detail
        return RequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="language",
            status=NEEDS_REVIEW,
            message=(
                "Missing language score(s) required for evaluation: "
                f"{', '.join(missing_fields)}."
            ),
            matched_record_id=record.id,
            observed_score=str(record.overall_score),
            required_score=str(requirement.minimum_score),
        )

    if unverified:
        return RequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="language",
            status=NEEDS_REVIEW,
            message="An unverified language test may affect the result.",
        )

    return RequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type="language",
        status=NOT_ELIGIBLE,
        message=(
            "Verified language test does not meet minimum score(s): "
            f"{', '.join(best_failure_detail)}."
        ),
        matched_record_id=best_failed_record.id,
        observed_score=str(best_failed_record.overall_score),
        required_score=str(requirement.minimum_score),
    )


def evaluate_requirement(requirement, academic_records, language_records):
    requirement_type = value_of(requirement.requirement_type)

    if requirement_type == "academic":
        return evaluate_academic_requirement(
            requirement, academic_records
        )

    if requirement_type == "language":
        return evaluate_language_requirement(
            requirement, language_records
        )

    return RequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type=requirement_type,
        status=NEEDS_REVIEW,
        message=(
            f"Automatic evaluation is not implemented for "
            f"'{requirement_type}' requirements."
        ),
    )


async def evaluate_student_eligibility(
    db: AsyncSession,
    student_id,
    programme_id,
):
    student = await db.get(Student, student_id)

    if not student:
        return None, "student"

    result = await db.execute(
        select(Programme)
        .options(
            selectinload(Programme.university),
            selectinload(Programme.requirement_groups)
            .selectinload(AdmissionRequirementGroup.requirements),
        )
        .where(
            Programme.id == programme_id,
            Programme.is_active.is_(True),
        )
    )

    programme = result.scalar_one_or_none()

    if not programme or not programme.university.is_active:
        return None, "programme"

    academic_result = await db.execute(
        select(StudentAcademicRecord)
        .where(StudentAcademicRecord.student_id == student_id)
        .order_by(StudentAcademicRecord.created_at.desc())
    )
    academic_records = list(academic_result.scalars().all())

    language_result = await db.execute(
        select(StudentLanguageTest)
        .where(StudentLanguageTest.student_id == student_id)
        .order_by(StudentLanguageTest.created_at.desc())
    )
    language_records = list(language_result.scalars().all())

    today = date.today()
    warnings = []
    category_groups = {}

    active_groups = [
        group for group in programme.requirement_groups
        if group.is_active
    ]

    for group in active_groups:
        category = value_of(group.category)

        requirement_results = [
            evaluate_requirement(
                requirement,
                academic_records,
                language_records,
            )
            for requirement in group.requirements
        ]

        group_status = combine_and(
            [item.status for item in requirement_results]
        )

        # The rule may be evaluated, but unverified policy data
        # must not produce a confirmed eligibility decision.
        policy_verified = (
            group.last_verified_at is not None
            and bool(group.source_url)
        )

        currently_valid = (
            (group.valid_from is None or group.valid_from <= today)
            and (group.valid_until is None or group.valid_until >= today)
        )

        if not policy_verified:
            warnings.append(
                f"Requirement group '{group.group_name}' needs policy "
                "source verification (source URL and verification date)."
            )
            group_status = NEEDS_REVIEW

        if not currently_valid:
            warnings.append(
                f"Requirement group '{group.group_name}' is outside "
                "its configured validity period."
            )
            group_status = NEEDS_REVIEW

        group_evaluation = RequirementGroupEvaluation(
            group_id=group.id,
            group_name=group.group_name,
            category=category,
            status=group_status,
            requirements=requirement_results,
        )

        category_groups.setdefault(category, []).append(group_evaluation)

    categories = [
        CategoryEvaluation(
            category=category,
            status=combine_or([group.status for group in groups]),
            groups=groups,
        )
        for category, groups in category_groups.items()
    ]

    overall_status = combine_and(
        [category.status for category in categories]
    )

    if not categories:
        warnings.append("No active admission requirement groups are configured.")

    if overall_status == ELIGIBLE:
        summary = "All configured admission requirement categories are satisfied."
    elif overall_status == NOT_ELIGIBLE:
        summary = "At least one required admission category is not satisfied."
    else:
        summary = "Eligibility requires additional student or policy verification."

    return EligibilityResponse(
        student_id=student_id,
        programme_id=programme.id,
        programme_name=programme.name,
        university_name=programme.university.name,
        status=overall_status,
        categories=categories,
        warnings=warnings,
        summary=summary,
    ), None

