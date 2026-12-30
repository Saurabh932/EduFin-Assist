import uuid
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.cache import (
    cache_delete_pattern,
    cache_get_json,
    cache_set_json,
    make_cache_key,
)
from app.db.session import get_db
from app.models.lender import Lender
from app.models.lender_policy import LenderPolicy
from app.models.loan_product import LoanProduct
from app.schemas.finance import (
    LenderCreate,
    LenderPolicyCreate,
    LenderPolicyResponse,
    LenderResponse,
    LenderUpdate,
    LoanComparisonListResponse,
    LoanEstimateRequest,
    LoanEstimateResponse,
    LoanProductCreate,
    LoanProductResponse,
    LoanProductUpdate,
)
from app.services.financial_intelligence import compare_student_loans, estimate_loan
from app.services.lender_policy_analysis import (
    LenderPolicyAnalysisResult,
    analyze_lender_policies,
)

finance_router = APIRouter(tags=["Financial Intelligence"])


def _serialize_product(product: LoanProduct) -> LoanProductResponse:
    return LoanProductResponse(
        id=product.id,
        lender_id=product.lender_id,
        lender_name=product.lender.name if product.lender else None,
        name=product.name,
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
        description=product.description,
        source_url=product.source_url,
        policy_version=product.policy_version,
        effective_date=product.effective_date,
        last_verified_at=product.last_verified_at,
        is_active=product.is_active,
        policies=[LenderPolicyResponse.model_validate(p) for p in (product.policies or [])],
        created_at=product.created_at,
        updated_at=product.updated_at,
    )


# --------------------------------------------------
# LENDERS
# --------------------------------------------------


@finance_router.post(
    "/lenders",
    response_model=LenderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_lender(payload: LenderCreate, db: AsyncSession = Depends(get_db)):
    lender = Lender(**payload.model_dump())
    db.add(lender)
    await db.commit()
    await db.refresh(lender)
    await cache_delete_pattern("edufin:finance:*")
    return lender


@finance_router.get("/lenders", response_model=list[LenderResponse])
async def list_lenders(
    country: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    cache_key = make_cache_key("finance:lenders", country or "")
    cached = await cache_get_json(cache_key)
    if cached is not None:
        return [LenderResponse.model_validate(item) for item in cached]

    query = select(Lender).order_by(Lender.name.asc())
    if country:
        query = query.where(Lender.country.ilike(f"%{country}%"))
    lenders = list((await db.execute(query)).scalars().all())
    serialized = [LenderResponse.model_validate(l) for l in lenders]
    await cache_set_json(cache_key, [item.model_dump(mode="json") for item in serialized])
    return serialized


@finance_router.get("/lenders/{lender_id}", response_model=LenderResponse)
async def get_lender(lender_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    lender = await db.get(Lender, lender_id)
    if lender is None:
        raise HTTPException(status_code=404, detail="Lender not found.")
    return lender


@finance_router.patch("/lenders/{lender_id}", response_model=LenderResponse)
async def update_lender(
    lender_id: uuid.UUID,
    payload: LenderUpdate,
    db: AsyncSession = Depends(get_db),
):
    lender = await db.get(Lender, lender_id)
    if lender is None:
        raise HTTPException(status_code=404, detail="Lender not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(lender, field, value)
    await db.commit()
    await db.refresh(lender)
    await cache_delete_pattern("edufin:finance:*")
    return lender


# --------------------------------------------------
# LOAN PRODUCTS
# --------------------------------------------------


@finance_router.post(
    "/loan-products",
    response_model=LoanProductResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_loan_product(
    payload: LoanProductCreate,
    db: AsyncSession = Depends(get_db),
):
    lender = await db.get(Lender, payload.lender_id)
    if lender is None:
        raise HTTPException(status_code=404, detail="Lender not found.")
    data = payload.model_dump()
    data["currency"] = data["currency"].upper()
    product = LoanProduct(**data)
    db.add(product)
    await db.commit()
    await cache_delete_pattern("edufin:finance:*")
    result = await db.execute(
        select(LoanProduct)
        .options(selectinload(LoanProduct.lender), selectinload(LoanProduct.policies))
        .where(LoanProduct.id == product.id)
    )
    return _serialize_product(result.scalar_one())


@finance_router.get("/loan-products", response_model=list[LoanProductResponse])
async def list_loan_products(
    search: str | None = None,
    target_country: str | None = None,
    collateral_required: bool | None = None,
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    cache_key = make_cache_key(
        "finance:loan_products",
        search or "",
        target_country or "",
        "" if collateral_required is None else str(collateral_required),
        limit,
        offset,
    )
    cached = await cache_get_json(cache_key)
    if cached is not None:
        return [LoanProductResponse.model_validate(item) for item in cached]

    query = (
        select(LoanProduct)
        .join(Lender, LoanProduct.lender_id == Lender.id)
        .options(selectinload(LoanProduct.lender), selectinload(LoanProduct.policies))
        .order_by(Lender.name.asc(), LoanProduct.name.asc())
        .limit(limit)
        .offset(offset)
    )
    if search:
        pattern = f"%{search}%"
        query = query.where(
            LoanProduct.name.ilike(pattern) | Lender.name.ilike(pattern)
        )
    if target_country:
        query = query.where(LoanProduct.target_country.ilike(f"%{target_country}%"))
    if collateral_required is not None:
        query = query.where(LoanProduct.collateral_required.is_(collateral_required))

    products = list((await db.execute(query)).scalars().unique().all())
    serialized = [_serialize_product(p) for p in products]
    await cache_set_json(cache_key, [item.model_dump(mode="json") for item in serialized])
    return serialized


@finance_router.get(
    "/loan-products/{product_id}",
    response_model=LoanProductResponse,
)
async def get_loan_product(
    product_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LoanProduct)
        .options(selectinload(LoanProduct.lender), selectinload(LoanProduct.policies))
        .where(LoanProduct.id == product_id)
    )
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="Loan product not found.")
    return _serialize_product(product)


@finance_router.patch(
    "/loan-products/{product_id}",
    response_model=LoanProductResponse,
)
async def update_loan_product(
    product_id: uuid.UUID,
    payload: LoanProductUpdate,
    db: AsyncSession = Depends(get_db),
):
    product = await db.get(LoanProduct, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Loan product not found.")
    updates = payload.model_dump(exclude_unset=True)
    if "currency" in updates and updates["currency"] is not None:
        updates["currency"] = updates["currency"].upper()
    for field, value in updates.items():
        setattr(product, field, value)
    await db.commit()
    await cache_delete_pattern("edufin:finance:*")
    result = await db.execute(
        select(LoanProduct)
        .options(selectinload(LoanProduct.lender), selectinload(LoanProduct.policies))
        .where(LoanProduct.id == product_id)
    )
    return _serialize_product(result.scalar_one())


# --------------------------------------------------
# LENDER POLICIES
# --------------------------------------------------


@finance_router.post(
    "/loan-products/{product_id}/policies",
    response_model=LenderPolicyResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_lender_policy(
    product_id: uuid.UUID,
    payload: LenderPolicyCreate,
    db: AsyncSession = Depends(get_db),
):
    product = await db.get(LoanProduct, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Loan product not found.")
    policy = LenderPolicy(loan_product_id=product_id, **payload.model_dump())
    db.add(policy)
    await db.commit()
    await db.refresh(policy)
    await cache_delete_pattern("edufin:finance:*")
    return policy


@finance_router.get(
    "/loan-products/{product_id}/policies",
    response_model=list[LenderPolicyResponse],
)
async def list_lender_policies(
    product_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    product = await db.get(LoanProduct, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Loan product not found.")
    result = await db.execute(
        select(LenderPolicy)
        .where(LenderPolicy.loan_product_id == product_id)
        .order_by(LenderPolicy.created_at.desc())
    )
    return list(result.scalars().all())


# --------------------------------------------------
# DETERMINISTIC LOAN COMPARISON & ESTIMATOR
# --------------------------------------------------


@finance_router.get(
    "/students/{student_id}/loan-comparisons",
    response_model=LoanComparisonListResponse,
)
async def get_student_loan_comparisons(
    student_id: uuid.UUID,
    loan_amount: Decimal | None = Query(default=None, gt=0),
    currency: str | None = Query(default=None, min_length=3, max_length=3),
    tenure_months: int | None = Query(default=None, gt=0, le=360),
    target_country: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    if loan_amount is not None and not currency:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="currency is required when loan_amount is provided.",
        )

    result, error = await compare_student_loans(
        db=db,
        student_id=student_id,
        requested_amount=loan_amount,
        requested_currency=currency,
        requested_tenure_months=tenure_months,
        target_country=target_country,
    )
    if error == "student":
        raise HTTPException(status_code=404, detail="Student not found.")
    return result


@finance_router.post(
    "/loans/estimate",
    response_model=LoanEstimateResponse,
)
async def calculate_loan_estimate(payload: LoanEstimateRequest):
    return estimate_loan(
        principal=payload.principal,
        annual_interest_rate=payload.annual_interest_rate,
        tenure_months=payload.tenure_months,
        processing_fee_percent=payload.processing_fee_percent,
        processing_fee_fixed=payload.processing_fee_fixed,
    )


@finance_router.post(
    "/students/{student_id}/loan-policy-analysis",
    response_model=LenderPolicyAnalysisResult,
)
async def run_lender_policy_analysis(
    student_id: uuid.UUID,
    loan_amount: Decimal | None = Query(default=None, gt=0),
    currency: str | None = Query(default=None, min_length=3, max_length=3),
    tenure_months: int | None = Query(default=None, gt=0, le=360),
    target_country: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    if loan_amount is not None and not currency:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="currency is required when loan_amount is provided.",
        )

    result, error = await analyze_lender_policies(
        db=db,
        student_id=student_id,
        loan_amount=loan_amount,
        currency=currency,
        tenure_months=tenure_months,
        target_country=target_country,
    )
    if error == "student":
        raise HTTPException(status_code=404, detail="Student not found.")
    return result
