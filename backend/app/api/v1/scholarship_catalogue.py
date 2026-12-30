
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

from app.schemas.scholarship import (
    ScholarshipCreate,
    ScholarshipUpdate,
    ScholarshipResponse,
    ScholarshipRequirementGroupCreate,
    ScholarshipRequirementGroupUpdate,
    ScholarshipRequirementGroupResponse,
    ScholarshipRequirementCreate,
    ScholarshipRequirementUpdate,
    ScholarshipRequirementResponse,
)

from app.services.scholarship_catalogue import (
    create_scholarship,
    list_scholarships,
    get_scholarship,
    update_scholarship,
    create_scholarship_requirement_group,
    list_scholarship_requirement_groups,
    get_scholarship_requirement_group,
    update_scholarship_requirement_group,
    create_scholarship_requirement,
    list_scholarship_requirements,
    get_scholarship_requirement,
    update_scholarship_requirement,
)


scholarship_catalogue_router = APIRouter()


def not_found(message: str):
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=message,
    )


# --------------------------------------------------
# SCHOLARSHIP ENDPOINTS
# --------------------------------------------------

@scholarship_catalogue_router.post(
    "/scholarships",
    response_model=ScholarshipResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Scholarship Catalogue"],
)
async def create_scholarship_endpoint(
    payload: ScholarshipCreate,
    db: AsyncSession = Depends(get_db),
):
    return await create_scholarship(db, payload)


@scholarship_catalogue_router.get(
    "/scholarships",
    response_model=list[ScholarshipResponse],
    tags=["Scholarship Catalogue"],
)
async def list_scholarships_endpoint(
    country: str | None = Query(default=None, max_length=100),
    search: str | None = Query(default=None, max_length=255),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await list_scholarships(
        db=db,
        country=country,
        search=search,
        limit=limit,
        offset=offset,
    )


@scholarship_catalogue_router.get(
    "/scholarships/{scholarship_id}",
    response_model=ScholarshipResponse,
    tags=["Scholarship Catalogue"],
)
async def get_scholarship_endpoint(
    scholarship_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    scholarship = await get_scholarship(db, scholarship_id)

    if scholarship is None:
        not_found("Scholarship not found.")

    return scholarship


@scholarship_catalogue_router.patch(
    "/scholarships/{scholarship_id}",
    response_model=ScholarshipResponse,
    tags=["Scholarship Catalogue"],
)
async def update_scholarship_endpoint(
    scholarship_id: uuid.UUID,
    payload: ScholarshipUpdate,
    db: AsyncSession = Depends(get_db),
):
    scholarship = await get_scholarship(db, scholarship_id)

    if scholarship is None:
        not_found("Scholarship not found.")

    return await update_scholarship(db, scholarship, payload)


# --------------------------------------------------
# SCHOLARSHIP REQUIREMENT GROUP ENDPOINTS
# --------------------------------------------------

@scholarship_catalogue_router.post(
    "/scholarships/{scholarship_id}/requirement-groups",
    response_model=ScholarshipRequirementGroupResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Scholarship Requirements"],
)
async def create_scholarship_requirement_group_endpoint(
    scholarship_id: uuid.UUID,
    payload: ScholarshipRequirementGroupCreate,
    db: AsyncSession = Depends(get_db),
):
    group = await create_scholarship_requirement_group(
        db,
        scholarship_id,
        payload,
    )

    if group is None:
        not_found("Scholarship not found.")

    return group


@scholarship_catalogue_router.get(
    "/scholarships/{scholarship_id}/requirement-groups",
    response_model=list[ScholarshipRequirementGroupResponse],
    tags=["Scholarship Requirements"],
)
async def list_scholarship_requirement_groups_endpoint(
    scholarship_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    groups = await list_scholarship_requirement_groups(
        db,
        scholarship_id,
        limit,
        offset,
    )

    if groups is None:
        not_found("Scholarship not found.")

    return groups


@scholarship_catalogue_router.get(
    "/scholarship-requirement-groups/{group_id}",
    response_model=ScholarshipRequirementGroupResponse,
    tags=["Scholarship Requirements"],
)
async def get_scholarship_requirement_group_endpoint(
    group_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    group = await get_scholarship_requirement_group(db, group_id)

    if group is None:
        not_found("Scholarship requirement group not found.")

    return group


@scholarship_catalogue_router.patch(
    "/scholarship-requirement-groups/{group_id}",
    response_model=ScholarshipRequirementGroupResponse,
    tags=["Scholarship Requirements"],
)
async def update_scholarship_requirement_group_endpoint(
    group_id: uuid.UUID,
    payload: ScholarshipRequirementGroupUpdate,
    db: AsyncSession = Depends(get_db),
):
    group = await get_scholarship_requirement_group(db, group_id)

    if group is None:
        not_found("Scholarship requirement group not found.")

    return await update_scholarship_requirement_group(
        db,
        group,
        payload,
    )


# --------------------------------------------------
# INDIVIDUAL SCHOLARSHIP REQUIREMENT ENDPOINTS
# --------------------------------------------------

@scholarship_catalogue_router.post(
    "/scholarship-requirement-groups/{group_id}/requirements",
    response_model=ScholarshipRequirementResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Scholarship Requirements"],
)
async def create_scholarship_requirement_endpoint(
    group_id: uuid.UUID,
    payload: ScholarshipRequirementCreate,
    db: AsyncSession = Depends(get_db),
):
    requirement = await create_scholarship_requirement(
        db,
        group_id,
        payload,
    )

    if requirement is None:
        not_found("Scholarship requirement group not found.")

    return requirement


@scholarship_catalogue_router.get(
    "/scholarship-requirement-groups/{group_id}/requirements",
    response_model=list[ScholarshipRequirementResponse],
    tags=["Scholarship Requirements"],
)
async def list_scholarship_requirements_endpoint(
    group_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    requirements = await list_scholarship_requirements(
        db,
        group_id,
        limit,
        offset,
    )

    if requirements is None:
        not_found("Scholarship requirement group not found.")

    return requirements


@scholarship_catalogue_router.get(
    "/scholarship-requirements/{requirement_id}",
    response_model=ScholarshipRequirementResponse,
    tags=["Scholarship Requirements"],
)
async def get_scholarship_requirement_endpoint(
    requirement_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    requirement = await get_scholarship_requirement(
        db,
        requirement_id,
    )

    if requirement is None:
        not_found("Scholarship requirement not found.")

    return requirement


@scholarship_catalogue_router.patch(
    "/scholarship-requirements/{requirement_id}",
    response_model=ScholarshipRequirementResponse,
    tags=["Scholarship Requirements"],
)
async def update_scholarship_requirement_endpoint(
    requirement_id: uuid.UUID,
    payload: ScholarshipRequirementUpdate,
    db: AsyncSession = Depends(get_db),
):
    requirement = await get_scholarship_requirement(
        db,
        requirement_id,
    )

    if requirement is None:
        not_found("Scholarship requirement not found.")

    return await update_scholarship_requirement(
        db,
        requirement,
        payload,
    )
