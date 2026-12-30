
import re
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.student import Student
from app.models.student_academic_record import StudentAcademicRecord
from app.models.student_language_test import StudentLanguageTest
from app.models.scholarship import Scholarship
from app.models.scholarship_requirement_group import (
    ScholarshipRequirementGroup,
)
from app.models.scholarship_requirement import ScholarshipRequirement

from app.schemas.scholarship_eligibility import (
    ScholarshipEligibilityResponse,
    ScholarshipCategoryEvaluation,
    ScholarshipRequirementGroupEvaluation,
    ScholarshipRequirementEvaluation,
    ScholarshipMatchListResponse,
)


ELIGIBLE = "eligible"
NOT_ELIGIBLE = "not_eligible"
NEEDS_REVIEW = "needs_review"


# --------------------------------------------------
# COMMON HELPERS
# --------------------------------------------------

def decimal_value(value):
    if value is None:
        return None
    return Decimal(str(value))


def normalize(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def qualification_matches(required, actual) -> bool:
    required_text = normalize(required)
    actual_text = normalize(actual)

    if not required_text:
        return True

    if not actual_text:
        return False

    if required_text in actual_text or actual_text in required_text:
        return True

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


def field_matches(required, actual) -> bool:
    required_text = normalize(required)
    actual_text = normalize(actual)

    if not required_text:
        return True

    return bool(
        actual_text
        and (
            required_text in actual_text
            or actual_text in required_text
        )
    )


def is_status_verified(status_value) -> bool:
    value = status_value.value if hasattr(status_value, "value") else status_value
    return value == "verified"


def is_verified(record) -> bool:
    return is_status_verified(record.verification_status)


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


# --------------------------------------------------
# ACADEMIC REQUIREMENTS
# --------------------------------------------------

def evaluate_academic_requirement(requirement, records):
    matching = [
        record
        for record in records
        if qualification_matches(
            requirement.qualification,
            record.qualification,
        )
        and field_matches(
            requirement.field_of_study,
            record.field_of_study,
        )
    ]

    verified = [
        record for record in matching if is_verified(record)
    ]

    unverified = [
        record for record in matching if not is_verified(record)
    ]

    if not verified:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="academic",
            status=NEEDS_REVIEW,
            message=(
                "A matching academic record exists but requires verification."
                if unverified
                else "No verified academic record matches this requirement."
            ),
        )

    minimum = decimal_value(requirement.minimum_score)

    if minimum is None:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="academic",
            status=ELIGIBLE,
            message="Verified academic requirement satisfied.",
            matched_record_id=verified[0].id,
        )

    required_grading = (
        requirement.grading_system.strip().lower()
        if requirement.grading_system
        else None
    )

    required_maximum = decimal_value(requirement.maximum_score)

    comparable_records = []

    for record in verified:
        actual_grading = (
            record.grading_system.strip().lower()
            if record.grading_system
            else None
        )

        if required_grading and actual_grading != required_grading:
            continue

        # Do not compare scores from different grading scales.
        if (
            required_maximum is not None
            and decimal_value(record.maximum_score) != required_maximum
        ):
            continue

        score = decimal_value(record.score)

        if score is None:
            continue

        comparable_records.append((record, score))

        if score >= minimum:
            return ScholarshipRequirementEvaluation(
                requirement_id=requirement.id,
                requirement_type="academic",
                status=ELIGIBLE,
                message="Verified academic score meets the requirement.",
                matched_record_id=record.id,
                observed_score=str(score),
                required_score=str(minimum),
            )

    if unverified:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="academic",
            status=NEEDS_REVIEW,
            message="An unverified academic record may affect the result.",
        )

    if not comparable_records:
        scale_label = requirement.grading_system or "required grading scale"
        if required_maximum is not None:
            scale_label = f"{scale_label} (out of {required_maximum})"
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="academic",
            status=NEEDS_REVIEW,
            message=(
                f"No verified academic record uses the {scale_label}; "
                "grading scales are not automatically converted."
            ),
        )

    observed_record, observed_score = comparable_records[0]

    return ScholarshipRequirementEvaluation(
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


# --------------------------------------------------
# OTHER REQUIREMENT TYPES
# --------------------------------------------------

def evaluate_field_requirement(requirement, records):
    if not requirement.field_of_study:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="field_of_study",
            status=NEEDS_REVIEW,
            message="No field of study has been configured.",
        )

    matching = [
        record for record in records
        if field_matches(
            requirement.field_of_study,
            record.field_of_study,
        )
    ]

    verified = [record for record in matching if is_verified(record)]
    unverified = [record for record in matching if not is_verified(record)]

    if verified:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="field_of_study",
            status=ELIGIBLE,
            message="Verified field of study matches the requirement.",
            matched_record_id=verified[0].id,
        )

    return ScholarshipRequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type="field_of_study",
        status=NEEDS_REVIEW,
        message=(
            "A matching field-of-study record requires verification."
            if unverified
            else "No verified matching field-of-study record was found."
        ),
    )


def evaluate_degree_requirement(requirement, records):
    if not requirement.degree_level:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="degree_level",
            status=NEEDS_REVIEW,
            message="No degree level has been configured.",
        )
    matching = [
        record for record in records
        if qualification_matches(
            requirement.degree_level,
            record.qualification,
        )
    ]

    verified = [record for record in matching if is_verified(record)]
    unverified = [record for record in matching if not is_verified(record)]

    if verified:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="degree_level",
            status=ELIGIBLE,
            message="Verified academic qualification matches the required degree level.",
            matched_record_id=verified[0].id,
        )

    return ScholarshipRequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type="degree_level",
        status=NEEDS_REVIEW,
        message=(
            "A matching qualification requires verification."
            if unverified
            else "No verified matching qualification was found."
        ),
    )


def evaluate_nationality_requirement(requirement, student):
    if not requirement.nationality:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="nationality",
            status=NEEDS_REVIEW,
            message="No nationality requirement has been configured.",
        )

    if not student.nationality:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="nationality",
            status=NEEDS_REVIEW,
            message="Student nationality is not provided in the profile.",
        )

    if normalize(requirement.nationality) == normalize(student.nationality):
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="nationality",
            status=ELIGIBLE,
            message="Student nationality matches the requirement.",
        )

    return ScholarshipRequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type="nationality",
        status=NOT_ELIGIBLE,
        message="Student nationality does not match the required nationality.",
    )


def evaluate_residency_requirement(requirement, student):
    if not requirement.residency_country:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="residency",
            status=NEEDS_REVIEW,
            message="No residency country requirement has been configured.",
        )

    if not student.country_of_residence:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="residency",
            status=NEEDS_REVIEW,
            message="Student country of residence is not provided in the profile.",
        )

    if not is_status_verified(student.residency_verification_status):
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="residency",
            status=NEEDS_REVIEW,
            message="Student country of residence requires verification.",
        )

    if normalize(requirement.residency_country) == normalize(
        student.country_of_residence
    ):
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="residency",
            status=ELIGIBLE,
            message="Verified student residency matches the requirement.",
        )

    return ScholarshipRequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type="residency",
        status=NOT_ELIGIBLE,
        message="Verified student residency does not match the required country.",
    )


def evaluate_financial_need_requirement(requirement, student):
    if requirement.requires_financial_need is None:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="financial_need",
            status=NEEDS_REVIEW,
            message="No financial-need requirement has been configured.",
        )

    if requirement.requires_financial_need is False:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="financial_need",
            status=ELIGIBLE,
            message="Scholarship does not require demonstrated financial need.",
        )

    if student.financial_need_declared is None:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="financial_need",
            status=NEEDS_REVIEW,
            message="Student financial-need declaration is not provided in the profile.",
        )

    if not is_status_verified(student.financial_need_verification_status):
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="financial_need",
            status=NEEDS_REVIEW,
            message="Student financial-need information requires verification.",
        )

    if student.financial_need_declared is True:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="financial_need",
            status=ELIGIBLE,
            message="Verified financial need satisfies the requirement.",
        )

    return ScholarshipRequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type="financial_need",
        status=NOT_ELIGIBLE,
        message="Verified student profile indicates no financial need.",
    )


def evaluate_language_requirement(requirement, language_records):
    """Evaluate optional scholarship language criteria using StudentLanguageTest."""
    if not language_records:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="language",
            status=NEEDS_REVIEW,
            message="No language test records are available for this student.",
        )

    minimum = decimal_value(requirement.minimum_score)
    expected_test = normalize(requirement.grading_system) if requirement.grading_system else ""

    matching = [
        rec
        for rec in language_records
        if not expected_test
        or normalize(
            rec.test_type.value if hasattr(rec.test_type, "value") else rec.test_type
        )
        == expected_test
    ]

    verified = [rec for rec in matching if is_verified(rec)]
    unverified = [rec for rec in matching if not is_verified(rec)]

    if not verified:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="language",
            status=NEEDS_REVIEW,
            message=(
                "A matching language test exists but requires verification."
                if unverified
                else "No verified matching language test was found."
            ),
        )

    if minimum is None:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="language",
            status=ELIGIBLE,
            message="Verified language test satisfies the requirement.",
            matched_record_id=verified[0].id,
        )

    for rec in verified:
        overall = decimal_value(rec.overall_score)
        if overall is not None and overall >= minimum:
            return ScholarshipRequirementEvaluation(
                requirement_id=requirement.id,
                requirement_type="language",
                status=ELIGIBLE,
                message="Verified language test score meets the minimum requirement.",
                matched_record_id=rec.id,
                observed_score=str(overall),
                required_score=str(minimum),
            )

    if unverified:
        return ScholarshipRequirementEvaluation(
            requirement_id=requirement.id,
            requirement_type="language",
            status=NEEDS_REVIEW,
            message="An unverified language test may affect the result.",
        )

    return ScholarshipRequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type="language",
        status=NOT_ELIGIBLE,
        message=(
            f"Verified language score ({verified[0].overall_score}) is below "
            f"the required minimum ({minimum})."
        ),
        matched_record_id=verified[0].id,
        observed_score=str(verified[0].overall_score),
        required_score=str(minimum),
    )


def evaluate_requirement(requirement, student, academic_records, language_records=None):
    requirement_type = requirement.requirement_type

    if requirement_type == "academic":
        return evaluate_academic_requirement(
            requirement,
            academic_records,
        )

    if requirement_type == "language":
        return evaluate_language_requirement(
            requirement,
            language_records or [],
        )

    if requirement_type == "field_of_study":
        return evaluate_field_requirement(
            requirement,
            academic_records,
        )

    if requirement_type == "degree_level":
        return evaluate_degree_requirement(
            requirement,
            academic_records,
        )

    if requirement_type == "nationality":
        return evaluate_nationality_requirement(
            requirement,
            student,
        )

    if requirement_type == "residency":
        return evaluate_residency_requirement(
            requirement,
            student,
        )

    if requirement_type == "financial_need":
        return evaluate_financial_need_requirement(
            requirement,
            student,
        )

    return ScholarshipRequirementEvaluation(
        requirement_id=requirement.id,
        requirement_type=requirement_type,
        status=NEEDS_REVIEW,
        message=f"Automatic evaluation is not implemented for '{requirement_type}'.",
    )


# --------------------------------------------------
# SCHOLARSHIP EVALUATION
# --------------------------------------------------

def evaluate_scholarship(
    student,
    scholarship,
    academic_records,
    language_records=None,
):
    today = date.today()
    warnings = []
    category_groups = {}

    active_groups = [
        group
        for group in scholarship.requirement_groups
        if group.is_active
    ]

    for group in active_groups:
        requirement_results = [
            evaluate_requirement(
                requirement,
                student,
                academic_records,
                language_records,
            )
            for requirement in group.requirements
        ]

        group_status = combine_and(
            [item.status for item in requirement_results]
        )

        # Policy verification is independent of student eligibility.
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
                f"Requirement group '{group.group_name}' needs policy verification."
            )
            group_status = NEEDS_REVIEW

        if not currently_valid:
            warnings.append(
                f"Requirement group '{group.group_name}' is outside its validity period."
            )
            group_status = NEEDS_REVIEW

        group_evaluation = ScholarshipRequirementGroupEvaluation(
            group_id=group.id,
            group_name=group.group_name,
            category=group.category,
            status=group_status,
            requirements=requirement_results,
        )

        category_groups.setdefault(group.category, []).append(
            group_evaluation
        )

    categories = [
        ScholarshipCategoryEvaluation(
            category=category,
            status=combine_or(
                [group.status for group in groups]
            ),
            groups=groups,
        )
        for category, groups in category_groups.items()
    ]

    overall_status = combine_and(
        [category.status for category in categories]
    )

    # Scholarship-level source verification.
    scholarship_verified = (
        scholarship.last_verified_at is not None
        and bool(scholarship.source_url)
    )

    if not scholarship_verified:
        warnings.append(
            "Scholarship policy needs source verification "
            "(source URL and verification date)."
        )
        overall_status = NEEDS_REVIEW

    if not active_groups:
        warnings.append(
            "No active scholarship requirement groups are configured."
        )
        overall_status = NEEDS_REVIEW

    if (
        scholarship.application_deadline is not None
        and scholarship.application_deadline < today
    ):
        warnings.append("The scholarship application deadline has passed.")
        overall_status = NOT_ELIGIBLE

    if overall_status == ELIGIBLE:
        summary = "All configured scholarship eligibility requirements are satisfied."
    elif overall_status == NOT_ELIGIBLE:
        summary = "At least one required scholarship eligibility condition is not satisfied or the application deadline has passed."
    else:
        summary = "Scholarship eligibility requires additional student or policy verification."

    return ScholarshipEligibilityResponse(
        student_id=student.id,
        scholarship_id=scholarship.id,
        scholarship_name=scholarship.name,
        provider_name=scholarship.provider_name,
        country=scholarship.country,
        study_level=scholarship.study_level,
        funding_type=scholarship.funding_type,
        award_amount=scholarship.award_amount,
        award_currency=scholarship.award_currency,
        application_deadline=scholarship.application_deadline,
        application_url=scholarship.application_url,
        status=overall_status,
        categories=categories,
        warnings=warnings,
        summary=summary,
    )


# --------------------------------------------------
# DATABASE OPERATIONS
# --------------------------------------------------

async def get_student_and_records(db, student_id):
    student = await db.get(Student, student_id)

    if student is None:
        return None, None, None

    result = await db.execute(
        select(StudentAcademicRecord)
        .where(StudentAcademicRecord.student_id == student_id)
        .order_by(StudentAcademicRecord.created_at.desc())
    )
    lang_result = await db.execute(
        select(StudentLanguageTest)
        .where(StudentLanguageTest.student_id == student_id)
        .order_by(StudentLanguageTest.created_at.desc())
    )

    return student, list(result.scalars().all()), list(lang_result.scalars().all())


async def get_scholarship_with_groups(db, scholarship_id):
    result = await db.execute(
        select(Scholarship)
        .options(
            selectinload(Scholarship.requirement_groups)
            .selectinload(ScholarshipRequirementGroup.requirements)
        )
        .where(
            Scholarship.id == scholarship_id,
            Scholarship.is_active.is_(True),
        )
    )

    return result.scalar_one_or_none()


async def evaluate_student_scholarship(
    db: AsyncSession,
    student_id,
    scholarship_id,
):
    student, academic_records, language_records = await get_student_and_records(
        db,
        student_id,
    )

    if student is None:
        return None, "student"

    scholarship = await get_scholarship_with_groups(
        db,
        scholarship_id,
    )

    if scholarship is None:
        return None, "scholarship"

    return evaluate_scholarship(
        student,
        scholarship,
        academic_records,
        language_records,
    ), None


async def match_student_scholarships(
    db: AsyncSession,
    student_id,
):
    student, academic_records, language_records = await get_student_and_records(
        db,
        student_id,
    )

    if student is None:
        return None, "student"

    result = await db.execute(
        select(Scholarship)
        .options(
            selectinload(Scholarship.requirement_groups)
            .selectinload(ScholarshipRequirementGroup.requirements)
        )
        .where(Scholarship.is_active.is_(True))
        .order_by(Scholarship.name.asc())
    )

    scholarships = result.scalars().unique().all()

    matches = [
        evaluate_scholarship(
            student,
            scholarship,
            academic_records,
            language_records,
        )
        for scholarship in scholarships
    ]

    return ScholarshipMatchListResponse(
        student_id=student_id,
        total=len(matches),
        matches=matches,
    ), None
