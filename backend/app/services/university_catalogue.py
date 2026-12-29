
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.university import University
from app.models.programme import Programme
from app.models.admission_requirement_group import AdmissionRequirementGroup
from app.models.admission_requirement import AdmissionRequirement


# --------------------------------------------------
# UNIVERSITIES
# --------------------------------------------------

async def create_university(db: AsyncSession, payload):
    university = University(**payload.model_dump())
    db.add(university)
    await db.commit()
    await db.refresh(university)
    return university


async def list_universities(
    db: AsyncSession,
    country: str | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
):
    query = select(University)

    if country:
        query = query.where(University.country.ilike(country.strip()))

    if search:
        query = query.where(University.name.ilike(f"%{search.strip()}%"))

    query = (
        query.order_by(University.name.asc())
        .offset(offset)
        .limit(limit)
    )

    result = await db.execute(query)
    return result.scalars().all()


async def get_university(db: AsyncSession, university_id: UUID):
    return await db.get(University, university_id)


async def update_university(db: AsyncSession, university, payload):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(university, field, value)

    await db.commit()
    await db.refresh(university)
    return university


# --------------------------------------------------
# PROGRAMMES
# --------------------------------------------------

async def create_programme(
    db: AsyncSession,
    university_id: UUID,
    payload,
):
    university = await db.get(University, university_id)

    if university is None:
        return None

    programme = Programme(
        university_id=university_id,
        **payload.model_dump(),
    )

    db.add(programme)
    await db.commit()
    await db.refresh(programme)
    return programme


async def list_programmes(
    db: AsyncSession,
    university_id: UUID,
    limit: int = 50,
    offset: int = 0,
):
    university = await db.get(University, university_id)

    if university is None:
        return None

    result = await db.execute(
        select(Programme)
        .where(Programme.university_id == university_id)
        .order_by(Programme.name.asc())
        .offset(offset)
        .limit(limit)
    )

    return result.scalars().all()


async def get_programme(db: AsyncSession, programme_id: UUID):
    return await db.get(Programme, programme_id)


async def update_programme(db: AsyncSession, programme, payload):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(programme, field, value)

    await db.commit()
    await db.refresh(programme)
    return programme


# --------------------------------------------------
# ADMISSION REQUIREMENT GROUPS
# --------------------------------------------------

async def create_requirement_group(
    db: AsyncSession,
    programme_id: UUID,
    payload,
):
    programme = await db.get(Programme, programme_id)

    if programme is None:
        return None

    group = AdmissionRequirementGroup(
        programme_id=programme_id,
        **payload.model_dump(),
    )

    db.add(group)
    await db.commit()
    await db.refresh(group)
    return group


async def list_requirement_groups(
    db: AsyncSession,
    programme_id: UUID,
    limit: int = 50,
    offset: int = 0,
):
    programme = await db.get(Programme, programme_id)

    if programme is None:
        return None

    result = await db.execute(
        select(AdmissionRequirementGroup)
        .where(AdmissionRequirementGroup.programme_id == programme_id)
        .order_by(AdmissionRequirementGroup.created_at.asc())
        .offset(offset)
        .limit(limit)
    )

    return result.scalars().all()


async def get_requirement_group(
    db: AsyncSession,
    group_id: UUID,
):
    return await db.get(AdmissionRequirementGroup, group_id)


async def update_requirement_group(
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
# INDIVIDUAL ADMISSION REQUIREMENTS
# --------------------------------------------------

async def create_admission_requirement(
    db: AsyncSession,
    group_id: UUID,
    payload,
):
    group = await db.get(AdmissionRequirementGroup, group_id)

    if group is None:
        return None

    requirement = AdmissionRequirement(
        group_id=group_id,
        **payload.model_dump(),
    )

    db.add(requirement)
    await db.commit()
    await db.refresh(requirement)
    return requirement


async def list_admission_requirements(
    db: AsyncSession,
    group_id: UUID,
    limit: int = 50,
    offset: int = 0,
):
    group = await db.get(AdmissionRequirementGroup, group_id)

    if group is None:
        return None

    result = await db.execute(
        select(AdmissionRequirement)
        .where(AdmissionRequirement.group_id == group_id)
        .order_by(AdmissionRequirement.created_at.asc())
        .offset(offset)
        .limit(limit)
    )

    return result.scalars().all()


async def get_admission_requirement(
    db: AsyncSession,
    requirement_id: UUID,
):
    return await db.get(AdmissionRequirement, requirement_id)


async def update_admission_requirement(
    db: AsyncSession,
    requirement,
    payload,
):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(requirement, field, value)

    await db.commit()
    await db.refresh(requirement)
    return requirement
