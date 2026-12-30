import asyncio
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select

from app.db.session import AsyncSessionLocal, engine
from app.models.scholarship import Scholarship
from app.models.scholarship_requirement import ScholarshipRequirement
from app.models.scholarship_requirement_group import ScholarshipRequirementGroup

# All scholarships below are synthetic demo data for testing Feature 4.
# They include mock source URLs/verification timestamps so counselors can
# exercise eligible, not_eligible, and needs_review paths in the UI.

VERIFIED_AT = datetime.now(timezone.utc)

SCHOLARSHIPS = [
    {
        "name": "Global STEM Merit Grant (Demo)",
        "provider_name": "Example STEM Foundation",
        "description": "Illustrative merit + need-based STEM scholarship for testing.",
        "country": "Germany",
        "study_level": "Masters",
        "funding_type": "Partial",
        "award_amount": Decimal("12000.00"),
        "award_currency": "EUR",
        "application_deadline": date.today() + timedelta(days=180),
        "application_url": "https://example.org/stem-grant/apply",
        "source_url": "https://example.org/stem-grant/policy",
        "last_verified_at": VERIFIED_AT,
        "groups": [
            {
                "category": "academic",
                "group_name": "STEM Academic Threshold",
                "description": "Bachelor's degree in Computer Science with >= 8.0/10 CGPA.",
                "source_name": "Example STEM Policy 2026 (Demo)",
                "source_url": "https://example.org/stem-grant/policy",
                "last_verified_at": VERIFIED_AT,
                "requirements": [
                    {
                        "requirement_type": "academic",
                        "qualification": "Bachelor",
                        "field_of_study": "Computer Science",
                        "grading_system": "CGPA",
                        "minimum_score": Decimal("8.00"),
                        "maximum_score": Decimal("10.00"),
                        "description": "Minimum 8.0/10 CGPA in Computer Science.",
                    },
                    {
                        "requirement_type": "degree_level",
                        "degree_level": "Bachelor",
                        "description": "Completed Bachelor's qualification required.",
                    },
                ],
            },
            {
                "category": "financial",
                "group_name": "Verified Financial Need",
                "description": "Student must have verified financial need.",
                "source_name": "Example STEM Policy 2026 (Demo)",
                "source_url": "https://example.org/stem-grant/policy",
                "last_verified_at": VERIFIED_AT,
                "requirements": [
                    {
                        "requirement_type": "financial_need",
                        "requires_financial_need": True,
                        "description": "Verified financial need declaration required.",
                    },
                ],
            },
        ],
    },
    {
        "name": "South Asia Scholars Fellowship (Demo)",
        "provider_name": "Example Global Trust",
        "description": "Illustrative nationality/residency OR-group scholarship for testing.",
        "country": "United Kingdom",
        "study_level": "Masters",
        "funding_type": "Partial",
        "award_amount": Decimal("8000.00"),
        "award_currency": "GBP",
        "application_deadline": date.today() + timedelta(days=120),
        "application_url": "https://example.org/south-asia/apply",
        "source_url": "https://example.org/south-asia/policy",
        "last_verified_at": VERIFIED_AT,
        "groups": [
            {
                "category": "eligibility",
                "group_name": "Option A: Indian Nationality",
                "description": "Open to citizens of India.",
                "source_name": "Example Global Trust 2026 (Demo)",
                "source_url": "https://example.org/south-asia/policy",
                "last_verified_at": VERIFIED_AT,
                "requirements": [
                    {
                        "requirement_type": "nationality",
                        "nationality": "India",
                        "description": "Nationality must be India.",
                    },
                ],
            },
            {
                "category": "eligibility",
                "group_name": "Option B: Nepali Citizen & Resident",
                "description": "Open to Nepali nationals with verified Nepal residency.",
                "source_name": "Example Global Trust 2026 (Demo)",
                "source_url": "https://example.org/south-asia/policy",
                "last_verified_at": VERIFIED_AT,
                "requirements": [
                    {
                        "requirement_type": "nationality",
                        "nationality": "Nepali",
                        "description": "Nationality must be Nepali.",
                    },
                    {
                        "requirement_type": "residency",
                        "residency_country": "Nepal",
                        "description": "Verified residency in Nepal required.",
                    },
                ],
            },
        ],
    },
    {
        "name": "Closed Legacy Award (Demo)",
        "provider_name": "Example Archive Fund",
        "description": "Illustrative scholarship with an expired deadline for testing.",
        "country": "Canada",
        "study_level": "Masters",
        "funding_type": "Fixed",
        "award_amount": Decimal("5000.00"),
        "award_currency": "CAD",
        "application_deadline": date.today() - timedelta(days=30),
        "application_url": "https://example.org/legacy-award/apply",
        "source_url": "https://example.org/legacy-award/policy",
        "last_verified_at": VERIFIED_AT,
        "groups": [
            {
                "category": "eligibility",
                "group_name": "General Nationality",
                "description": "Open to Nepali or Indian students (expired deadline).",
                "source_name": "Example Archive Fund (Demo)",
                "source_url": "https://example.org/legacy-award/policy",
                "last_verified_at": VERIFIED_AT,
                "requirements": [
                    {
                        "requirement_type": "nationality",
                        "nationality": "Nepali",
                        "description": "Nationality must be Nepali.",
                    },
                ],
            },
        ],
    },
]


async def seed_scholarships() -> None:
    created_scholarships = 0
    created_groups = 0
    created_requirements = 0

    async with AsyncSessionLocal() as db:
        for data in SCHOLARSHIPS:
            result = await db.execute(
                select(Scholarship).where(
                    Scholarship.name == data["name"],
                    Scholarship.provider_name == data["provider_name"],
                )
            )
            scholarship = result.scalar_one_or_none()

            if scholarship is None:
                scholarship = Scholarship(
                    name=data["name"],
                    provider_name=data["provider_name"],
                    description=data["description"],
                    country=data["country"],
                    study_level=data["study_level"],
                    funding_type=data["funding_type"],
                    award_amount=data["award_amount"],
                    award_currency=data["award_currency"],
                    application_deadline=data["application_deadline"],
                    application_url=data["application_url"],
                    source_url=data["source_url"],
                    last_verified_at=data["last_verified_at"],
                    is_active=True,
                )
                db.add(scholarship)
                await db.flush()
                created_scholarships += 1

            for group_data in data["groups"]:
                group_result = await db.execute(
                    select(ScholarshipRequirementGroup).where(
                        ScholarshipRequirementGroup.scholarship_id == scholarship.id,
                        ScholarshipRequirementGroup.group_name == group_data["group_name"],
                    )
                )
                group = group_result.scalar_one_or_none()

                if group is None:
                    group = ScholarshipRequirementGroup(
                        scholarship_id=scholarship.id,
                        category=group_data["category"],
                        group_name=group_data["group_name"],
                        description=group_data["description"],
                        source_name=group_data["source_name"],
                        source_url=group_data["source_url"],
                        last_verified_at=group_data["last_verified_at"],
                        is_active=True,
                    )
                    db.add(group)
                    await db.flush()
                    created_groups += 1

                for req_data in group_data["requirements"]:
                    req_result = await db.execute(
                        select(ScholarshipRequirement).where(
                            ScholarshipRequirement.group_id == group.id,
                            ScholarshipRequirement.requirement_type
                            == req_data["requirement_type"],
                            ScholarshipRequirement.description == req_data["description"],
                        )
                    )
                    if req_result.scalar_one_or_none() is None:
                        db.add(ScholarshipRequirement(group_id=group.id, **req_data))
                        created_requirements += 1

        await db.commit()

    await engine.dispose()
    print(
        f"Scholarship seed complete: "
        f"{created_scholarships} scholarships, "
        f"{created_groups} groups, "
        f"{created_requirements} requirements created."
    )


if __name__ == "__main__":
    asyncio.run(seed_scholarships())
