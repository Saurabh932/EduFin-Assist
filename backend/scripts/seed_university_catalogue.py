
import asyncio
from decimal import Decimal

from sqlalchemy import select

from app.db.session import AsyncSessionLocal, engine
from app.models.university import University
from app.models.programme import Programme
from app.models.admission_requirement_group import AdmissionRequirementGroup
from app.models.admission_requirement import AdmissionRequirement
from app.models.enums import (
    RequirementCategory,
    LanguageTestType,
    LanguageScoreFormat,
)


# All admission requirements below are illustrative test data.
# They are intentionally NOT marked as verified university policies.

UNIVERSITIES = [
    {
        "name": "University of Example",
        "country": "Germany",
        "city": "Berlin",
        "website_url": "https://example.edu",
        "institution_type": "public",
        "programmes": [
            {
                "name": "MSc Computer Science",
                "field": "Computer Science",
                "duration": 24,
                "fee": "15000",
                "currency": "EUR",
            },
            {
                "name": "MSc Data Science",
                "field": "Data Science",
                "duration": 24,
                "fee": "16000",
                "currency": "EUR",
            },
        ],
    },
    {
        "name": "University of Toronto (Demo)",
        "country": "Canada",
        "city": "Toronto",
        "website_url": None,
        "institution_type": "public",
        "programmes": [
            {
                "name": "MSc Computer Science",
                "field": "Computer Science",
                "duration": 24,
                "fee": "35000",
                "currency": "CAD",
            },
            {
                "name": "MSc Data Science",
                "field": "Data Science",
                "duration": 24,
                "fee": "38000",
                "currency": "CAD",
            },
        ],
    },
    {
        "name": "University of Manchester (Demo)",
        "country": "United Kingdom",
        "city": "Manchester",
        "website_url": None,
        "institution_type": "public",
        "programmes": [
            {
                "name": "MSc Advanced Computer Science",
                "field": "Computer Science",
                "duration": 12,
                "fee": "32000",
                "currency": "GBP",
            },
            {
                "name": "MSc Data Science",
                "field": "Data Science",
                "duration": 12,
                "fee": "30000",
                "currency": "GBP",
            },
        ],
    },
]


async def get_or_create_university(db, data):
    result = await db.execute(
        select(University).where(
            University.name == data["name"],
            University.country == data["country"],
        )
    )
    university = result.scalar_one_or_none()

    if university:
        return university, False

    university = University(
        name=data["name"],
        country=data["country"],
        city=data["city"],
        website_url=data["website_url"],
        institution_type=data["institution_type"],
        description="Illustrative university catalogue entry.",
        is_active=True,
    )
    db.add(university)
    await db.flush()

    return university, True


async def get_or_create_programme(db, university, data):
    result = await db.execute(
        select(Programme).where(
            Programme.university_id == university.id,
            Programme.name == data["name"],
        )
    )
    programme = result.scalar_one_or_none()

    if programme:
        return programme, False

    programme = Programme(
        university_id=university.id,
        name=data["name"],
        degree_level="masters",
        field_of_study=data["field"],
        description="Illustrative programme for EduFin Assist testing.",
        duration_months=data["duration"],
        tuition_fee=Decimal(data["fee"]),
        tuition_currency=data["currency"],
        delivery_mode="on_campus",
        is_active=True,
    )
    db.add(programme)
    await db.flush()

    return programme, True


async def get_or_create_group(db, programme, category, group_name):
    result = await db.execute(
        select(AdmissionRequirementGroup).where(
            AdmissionRequirementGroup.programme_id == programme.id,
            AdmissionRequirementGroup.category == category,
            AdmissionRequirementGroup.group_name == group_name,
        )
    )
    group = result.scalar_one_or_none()

    if group:
        return group, False

    group = AdmissionRequirementGroup(
        programme_id=programme.id,
        category=category,
        group_name=group_name,
        description="Illustrative admission requirement for testing.",
        source_name="EduFin Assist Demo Dataset",
        source_url=None,
        valid_from=None,
        valid_until=None,
        last_verified_at=None,
        is_active=True,
    )
    db.add(group)
    await db.flush()

    return group, True


async def get_or_create_requirement(db, group, data):
    query = select(AdmissionRequirement).where(
        AdmissionRequirement.group_id == group.id,
        AdmissionRequirement.requirement_type == data["requirement_type"],
        AdmissionRequirement.qualification == data.get("qualification"),
        AdmissionRequirement.grading_system == data.get("grading_system"),
        AdmissionRequirement.minimum_score == (
            Decimal(data["minimum_score"])
            if data.get("minimum_score") is not None else None
        ),
        AdmissionRequirement.maximum_score == (
            Decimal(data["maximum_score"])
            if data.get("maximum_score") is not None else None
        ),
        AdmissionRequirement.language_test_type == data.get("language_test_type"),
        AdmissionRequirement.language_score_format == data.get("language_score_format"),
    )

    result = await db.execute(query)
    requirement = result.scalar_one_or_none()

    if requirement:
        return False

    requirement = AdmissionRequirement(
        group_id=group.id,
        requirement_type=data["requirement_type"],
        qualification=data.get("qualification"),
        grading_system=data.get("grading_system"),
        minimum_score=(
            Decimal(data["minimum_score"])
            if data.get("minimum_score") is not None else None
        ),
        maximum_score=(
            Decimal(data["maximum_score"])
            if data.get("maximum_score") is not None else None
        ),
        language_test_type=data.get("language_test_type"),
        language_score_format=data.get("language_score_format"),
        minimum_listening_score=(
            Decimal(data["minimum_listening_score"])
            if data.get("minimum_listening_score") is not None else None
        ),
        minimum_reading_score=(
            Decimal(data["minimum_reading_score"])
            if data.get("minimum_reading_score") is not None else None
        ),
        minimum_writing_score=(
            Decimal(data["minimum_writing_score"])
            if data.get("minimum_writing_score") is not None else None
        ),
        minimum_speaking_score=(
            Decimal(data["minimum_speaking_score"])
            if data.get("minimum_speaking_score") is not None else None
        ),
        description=data["description"],
    )

    db.add(requirement)
    await db.flush()

    return True


async def seed_programme_requirements(db, programme):
    created_groups = 0
    created_requirements = 0

    # Pathway 1: CGPA-based academic eligibility.
    group, created = await get_or_create_group(
        db,
        programme,
        RequirementCategory.ACADEMIC,
        "Standard Academic Requirements",
    )
    created_groups += int(created)

    created_requirements += await get_or_create_requirement(
        db,
        group,
        {
            "requirement_type": "academic",
            "qualification": "Bachelor's Degree",
            "grading_system": "CGPA",
            "minimum_score": "7.0",
            "maximum_score": "10.0",
            "description": "Illustrative minimum CGPA of 7.0 out of 10.",
        },
    )

    # Pathway 2: Percentage-based alternative.
    # This is a separate group, so the two pathways are OR alternatives.
    group, created = await get_or_create_group(
        db,
        programme,
        RequirementCategory.ACADEMIC,
        "Alternative Percentage Pathway",
    )
    created_groups += int(created)

    created_requirements += await get_or_create_requirement(
        db,
        group,
        {
            "requirement_type": "academic",
            "qualification": "Bachelor's Degree",
            "grading_system": "Percentage",
            "minimum_score": "70",
            "maximum_score": "100",
            "description": "Illustrative minimum percentage of 70.",
        },
    )

    # English language requirement.
    group, created = await get_or_create_group(
        db,
        programme,
        RequirementCategory.LANGUAGE,
        "English Language Requirements",
    )
    created_groups += int(created)

    created_requirements += await get_or_create_requirement(
        db,
        group,
        {
            "requirement_type": "language",
            "language_test_type": LanguageTestType.IELTS,
            "language_score_format": LanguageScoreFormat.IELTS_BAND,
            "minimum_score": "6.5",
            "maximum_score": "9.0",
            "minimum_listening_score": "6.0",
            "minimum_reading_score": "6.0",
            "minimum_writing_score": "6.0",
            "minimum_speaking_score": "6.0",
            "description": (
                "Illustrative IELTS overall 6.5 with at least "
                "6.0 in each section."
            ),
        },
    )

    return created_groups, created_requirements


async def main():
    university_created = 0
    programme_created = 0
    group_created = 0
    requirement_created = 0

    try:
        async with AsyncSessionLocal() as db:
            async with db.begin():
                for university_data in UNIVERSITIES:
                    university, created = await get_or_create_university(
                        db, university_data
                    )
                    university_created += int(created)

                    print(
                        f"University: {university.name} "
                        f"({'created' if created else 'reused'})"
                    )

                    for programme_data in university_data["programmes"]:
                        programme, created = await get_or_create_programme(
                            db,
                            university,
                            programme_data,
                        )
                        programme_created += int(created)

                        print(
                            f"  Programme: {programme.name} "
                            f"({'created' if created else 'reused'})"
                        )

                        groups, requirements = await seed_programme_requirements(
                            db, programme
                        )
                        group_created += groups
                        requirement_created += requirements

        print("\nUniversity catalogue seeding completed.")
        print(f"New universities: {university_created}")
        print(f"New programmes: {programme_created}")
        print(f"New requirement groups: {group_created}")
        print(f"New requirements: {requirement_created}")
        print("Existing matching records were reused.")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
