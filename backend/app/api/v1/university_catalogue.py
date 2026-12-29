
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

from app.schemas.university_catalogue import (
    UniversityCreate,
    UniversityUpdate,
    UniversityResponse,
    ProgrammeCreate,
    ProgrammeUpdate,
    ProgrammeResponse,
    RequirementGroupCreate,
    RequirementGroupUpdate,
    RequirementGroupResponse,
    AdmissionRequirementCreate,
    AdmissionRequirementUpdate,
    AdmissionRequirementResponse,
)

from app.services.university_catalogue import (
    create_university,
    list_universities,
    get_university,
    update_university,
    create_programme,
    list_programmes,
    get_programme,
    update_programme,
    create_requirement_group,
    list_requirement_groups,
    get_requirement_group,
    update_requirement_group,
    create_admission_requirement,
    list_admission_requirements,
    get_admission_requirement,
    update_admission_requirement,
)


university_catalogue_router = APIRouter()


def not_found(message: str):
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=message,
    )


# --------------------------------------------------
# UNIVERSITY ENDPOINTS
# --------------------------------------------------

@university_catalogue_router.post(
    "/universities",
    response_model=UniversityResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["University Catalogue"],
)
async def create_university_endpoint(
    payload: UniversityCreate,
    db: AsyncSession = Depends(get_db),
):
    return await create_university(db, payload)


@university_catalogue_router.get(
    "/universities",
    response_model=list[UniversityResponse],
    tags=["University Catalogue"],
)
async def list_universities_endpoint(
    country: str | None = Query(default=None, max_length=100),
    search: str | None = Query(default=None, max_length=255),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await list_universities(
        db=db,
        country=country,
        search=search,
        limit=limit,
        offset=offset,
    )


@university_catalogue_router.get(
    "/universities/{university_id}",
    response_model=UniversityResponse,
    tags=["University Catalogue"],
)
async def get_university_endpoint(
    university_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    university = await get_university(db, university_id)

    if university is None:
        not_found("University not found.")

    return university


@university_catalogue_router.patch(
    "/universities/{university_id}",
    response_model=UniversityResponse,
    tags=["University Catalogue"],
)
async def update_university_endpoint(
    university_id: uuid.UUID,
    payload: UniversityUpdate,
    db: AsyncSession = Depends(get_db),
):
    university = await get_university(db, university_id)

    if university is None:
        not_found("University not found.")

    return await update_university(db, university, payload)


# --------------------------------------------------
# PROGRAMME ENDPOINTS
# --------------------------------------------------

@university_catalogue_router.post(
    "/universities/{university_id}/programmes",
    response_model=ProgrammeResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["University Catalogue"],
)
async def create_programme_endpoint(
    university_id: uuid.UUID,
    payload: ProgrammeCreate,
    db: AsyncSession = Depends(get_db),
):
    programme = await create_programme(db, university_id, payload)

    if programme is None:
        not_found("University not found.")

    return programme


@university_catalogue_router.get(
    "/universities/{university_id}/programmes",
    response_model=list[ProgrammeResponse],
    tags=["University Catalogue"],
)
async def list_programmes_endpoint(
    university_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    programmes = await list_programmes(
        db,
        university_id,
        limit,
        offset,
    )

    if programmes is None:
        not_found("University not found.")

    return programmes


@university_catalogue_router.get(
    "/programmes/{programme_id}",
    response_model=ProgrammeResponse,
    tags=["University Catalogue"],
)
async def get_programme_endpoint(
    programme_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    programme = await get_programme(db, programme_id)

    if programme is None:
        not_found("Programme not found.")

    return programme


@university_catalogue_router.patch(
    "/programmes/{programme_id}",
    response_model=ProgrammeResponse,
    tags=["University Catalogue"],
)
async def update_programme_endpoint(
    programme_id: uuid.UUID,
    payload: ProgrammeUpdate,
    db: AsyncSession = Depends(get_db),
):
    programme = await get_programme(db, programme_id)

    if programme is None:
        not_found("Programme not found.")

    return await update_programme(db, programme, payload)


# --------------------------------------------------
# REQUIREMENT GROUP ENDPOINTS
# --------------------------------------------------

@university_catalogue_router.post(
    "/programmes/{programme_id}/requirement-groups",
    response_model=RequirementGroupResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Admission Requirements"],
)
async def create_requirement_group_endpoint(
    programme_id: uuid.UUID,
    payload: RequirementGroupCreate,
    db: AsyncSession = Depends(get_db),
):
    group = await create_requirement_group(db, programme_id, payload)

    if group is None:
        not_found("Programme not found.")

    return group


@university_catalogue_router.get(
    "/programmes/{programme_id}/requirement-groups",
    response_model=list[RequirementGroupResponse],
    tags=["Admission Requirements"],
)
async def list_requirement_groups_endpoint(
    programme_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    groups = await list_requirement_groups(
        db,
        programme_id,
        limit,
        offset,
    )

    if groups is None:
        not_found("Programme not found.")

    return groups


@university_catalogue_router.get(
    "/requirement-groups/{group_id}",
    response_model=RequirementGroupResponse,
    tags=["Admission Requirements"],
)
async def get_requirement_group_endpoint(
    group_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    group = await get_requirement_group(db, group_id)

    if group is None:
        not_found("Requirement group not found.")

    return group


@university_catalogue_router.patch(
    "/requirement-groups/{group_id}",
    response_model=RequirementGroupResponse,
    tags=["Admission Requirements"],
)
async def update_requirement_group_endpoint(
    group_id: uuid.UUID,
    payload: RequirementGroupUpdate,
    db: AsyncSession = Depends(get_db),
):
    group = await get_requirement_group(db, group_id)

    if group is None:
        not_found("Requirement group not found.")

    return await update_requirement_group(db, group, payload)


# --------------------------------------------------
# INDIVIDUAL REQUIREMENT ENDPOINTS
# --------------------------------------------------

@university_catalogue_router.post(
    "/requirement-groups/{group_id}/requirements",
    response_model=AdmissionRequirementResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Admission Requirements"],
)
async def create_admission_requirement_endpoint(
    group_id: uuid.UUID,
    payload: AdmissionRequirementCreate,
    db: AsyncSession = Depends(get_db),
):
    requirement = await create_admission_requirement(
        db,
        group_id,
        payload,
    )

    if requirement is None:
        not_found("Requirement group not found.")

    return requirement


@university_catalogue_router.get(
    "/requirement-groups/{group_id}/requirements",
    response_model=list[AdmissionRequirementResponse],
    tags=["Admission Requirements"],
)
async def list_admission_requirements_endpoint(
    group_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    requirements = await list_admission_requirements(
        db,
        group_id,
        limit,
        offset,
    )

    if requirements is None:
        not_found("Requirement group not found.")

    return requirements


@university_catalogue_router.get(
    "/requirements/{requirement_id}",
    response_model=AdmissionRequirementResponse,
    tags=["Admission Requirements"],
)
async def get_admission_requirement_endpoint(
    requirement_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    requirement = await get_admission_requirement(db, requirement_id)

    if requirement is None:
        not_found("Admission requirement not found.")

    return requirement


@university_catalogue_router.patch(
    "/requirements/{requirement_id}",
    response_model=AdmissionRequirementResponse,
    tags=["Admission Requirements"],
)
async def update_admission_requirement_endpoint(
    requirement_id: uuid.UUID,
    payload: AdmissionRequirementUpdate,
    db: AsyncSession = Depends(get_db),
):
    requirement = await get_admission_requirement(db, requirement_id)

    if requirement is None:
        not_found("Admission requirement not found.")

    return await update_admission_requirement(
        db,
        requirement,
        payload,
    )
 