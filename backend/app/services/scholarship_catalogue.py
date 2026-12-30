
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.scholarship import Scholarship
from app.models.scholarship_requirement_group import ScholarshipRequirementGroup
from app.models.scholarship_requirement import ScholarshipRequirement


# --------------------------------------------------
# SCHOLARSHIPS
# --------------------------------------------------

async def create_scholarship(db: AsyncSession, payload):
    scholarship = Scholarship(**payload.model_dump())

    db.add(scholarship)
    await db.commit()
    await db.refresh(scholarship)

    return scholarship


async def list_scholarships(
    db: AsyncSession,
    country: str | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
):
    query = select(Scholarship)

    if country:
        query = query.where(
            Scholarship.country.ilike(country.strip())
        )

    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            Scholarship.name.ilike(term)
            | Scholarship.provider_name.ilike(term)
        )

    query = (
        query
        .order_by(Scholarship.name.asc())
        .offset(offset)
        .limit(limit)
    )

    result = await db.execute(query)
    return result.scalars().all()


async def get_scholarship(db: AsyncSession, scholarship_id: UUID):
    return await db.get(Scholarship, scholarship_id)


async def update_scholarship(db: AsyncSession, scholarship, payload):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(scholarship, field, value)

    await db.commit()
    await db.refresh(scholarship)

    return scholarship


# --------------------------------------------------
# SCHOLARSHIP REQUIREMENT GROUPS
# --------------------------------------------------

async def create_scholarship_requirement_group(
    db: AsyncSession,
    scholarship_id: UUID,
    payload,
):
    scholarship = await db.get(Scholarship, scholarship_id)

    if scholarship is None:
        return None

    group = ScholarshipRequirementGroup(
        scholarship_id=scholarship_id,
        **payload.model_dump(),
    )

    db.add(group)
    await db.commit()
    await db.refresh(group)

    return group


async def list_scholarship_requirement_groups(
    db: AsyncSession,
    scholarship_id: UUID,
    limit: int = 50,
    offset: int = 0,
):
    scholarship = await db.get(Scholarship, scholarship_id)

    if scholarship is None:
        return None

    result = await db.execute(
        select(ScholarshipRequirementGroup)
        .where(
            ScholarshipRequirementGroup.scholarship_id == scholarship_id
        )
        .order_by(ScholarshipRequirementGroup.created_at.asc())
        .offset(offset)
        .limit(limit)
    )

    return result.scalars().all()


async def get_scholarship_requirement_group(
    db: AsyncSession,
    group_id: UUID,
):
    return await db.get(ScholarshipRequirementGroup, group_id)


async def update_scholarship_requirement_group(
    db: AsyncSession,
    group,
    payload,
):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(group, field, value)

    await db.commit()
    await db.refresh(group)

    return group


# --------------------------------------------------
# INDIVIDUAL SCHOLARSHIP REQUIREMENTS
# --------------------------------------------------

async def create_scholarship_requirement(
    db: AsyncSession,
    group_id: UUID,
    payload,
):
    group = await db.get(ScholarshipRequirementGroup, group_id)

    if group is None:
        return None

    requirement = ScholarshipRequirement(
        group_id=group_id,
        **payload.model_dump(),
    )

    db.add(requirement)
    await db.commit()
    await db.refresh(requirement)

    return requirement


async def list_scholarship_requirements(
    db: AsyncSession,
    group_id: UUID,
    limit: int = 50,
    offset: int = 0,
):
    group = await db.get(ScholarshipRequirementGroup, group_id)

    if group is None:
        return None

    result = await db.execute(
        select(ScholarshipRequirement)
        .where(ScholarshipRequirement.group_id == group_id)
        .order_by(ScholarshipRequirement.created_at.asc())
        .offset(offset)
        .limit(limit)
    )

    return result.scalars().all()


async def get_scholarship_requirement(
    db: AsyncSession,
    requirement_id: UUID,
):
    return await db.get(ScholarshipRequirement, requirement_id)


async def update_scholarship_requirement(
    db: AsyncSession,
    requirement,
    payload,
):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(requirement, field, value)

    await db.commit()
    await db.refresh(requirement)

    return requirement
