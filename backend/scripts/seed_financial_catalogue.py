"""Idempotent synthetic seed script for Feature 5 — Financial Intelligence."""

import asyncio
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import select

from app.db.session import AsyncSessionLocal, engine
from app.models.lender import Lender
from app.models.lender_policy import LenderPolicy
from app.models.loan_product import LoanProduct

NOW = datetime.now(timezone.utc)
EFF = date(2026, 1, 1)

LENDERS = [
    {
        "name": "GlobalEdu Bank (Demo)",
        "lender_type": "bank",
        "country": "India",
        "website_url": "https://globaledu-bank.example.com",
        "description": "Public-sector demo bank offering collateral-backed international study loans.",
        "products": [
            {
                "name": "Global Scholars Secured Loan (EUR)",
                "target_country": "Germany",
                "study_level": "Masters",
                "currency": "EUR",
                "min_amount": "5000",
                "max_amount": "60000",
                "interest_rate_type": "floating",
                "interest_rate_min": "8.50",
                "interest_rate_max": "9.75",
                "processing_fee_percent": "1.00",
                "processing_fee_fixed": None,
                "repayment_tenure_months": 120,
                "moratorium_months": 30,
                "collateral_required": True,
                "co_applicant_required": True,
                "source_url": "https://globaledu-bank.example.com/policies/eur-2026",
                "policy_version": "2026.1",
                "effective_date": EFF,
                "last_verified_at": NOW,
                "policies": [
                    {
                        "title": "Indian Citizen Academic Criterion",
                        "eligible_nationality": "India",
                        "min_academic_score": "7.00",
                        "grading_system": "CGPA",
                        "maximum_score": "10.00",
                        "requires_co_applicant": True,
                        "requires_collateral": True,
                        "policy_version": "2026.1",
                        "effective_date": EFF,
                        "source_url": "https://globaledu-bank.example.com/policies/eur-2026",
                        "last_verified_at": NOW,
                    }
                ],
            },
            {
                "name": "UK Postgraduate Secured Loan (GBP)",
                "target_country": "United Kingdom",
                "study_level": "Masters",
                "currency": "GBP",
                "min_amount": "8000",
                "max_amount": "50000",
                "interest_rate_type": "floating",
                "interest_rate_min": "8.90",
                "interest_rate_max": "10.20",
                "processing_fee_percent": "1.25",
                "processing_fee_fixed": None,
                "repayment_tenure_months": 120,
                "moratorium_months": 18,
                "collateral_required": True,
                "co_applicant_required": True,
                "source_url": "https://globaledu-bank.example.com/policies/gbp-2026",
                "policy_version": "2026.1",
                "effective_date": EFF,
                "last_verified_at": NOW,
                "policies": [],
            },
        ],
    },
    {
        "name": "CrediLaunch FinTech (Demo)",
        "lender_type": "fintech",
        "country": "United States",
        "website_url": "https://credilaunch.example.com",
        "description": "No-collateral, no-cosigner international lender for STEM & Masters programmes.",
        "products": [
            {
                "name": "No-Cosigner International Loan (USD)",
                "target_country": "United States",
                "study_level": "Masters",
                "currency": "USD",
                "min_amount": "10000",
                "max_amount": "80000",
                "interest_rate_type": "fixed",
                "interest_rate_min": "11.25",
                "interest_rate_max": "12.99",
                "processing_fee_percent": "2.00",
                "processing_fee_fixed": None,
                "repayment_tenure_months": 120,
                "moratorium_months": 6,
                "collateral_required": False,
                "co_applicant_required": False,
                "source_url": "https://credilaunch.example.com/terms/usd-2026",
                "policy_version": "2026.2",
                "effective_date": EFF,
                "last_verified_at": NOW,
                "policies": [
                    {
                        "title": "Merit-Based Eligibility",
                        "min_academic_score": "7.50",
                        "grading_system": "CGPA",
                        "maximum_score": "10.00",
                        "requires_co_applicant": False,
                        "requires_collateral": False,
                        "policy_version": "2026.2",
                        "effective_date": EFF,
                        "source_url": "https://credilaunch.example.com/terms/usd-2026",
                        "last_verified_at": NOW,
                    }
                ],
            },
            {
                "name": "EU Unsecured Study Loan (EUR)",
                "target_country": "Germany",
                "study_level": "Masters",
                "currency": "EUR",
                "min_amount": "10000",
                "max_amount": "45000",
                "interest_rate_type": "fixed",
                "interest_rate_min": "10.50",
                "interest_rate_max": "11.90",
                "processing_fee_percent": "1.50",
                "processing_fee_fixed": "250",
                "repayment_tenure_months": 96,
                "moratorium_months": 6,
                "collateral_required": False,
                "co_applicant_required": False,
                "source_url": "https://credilaunch.example.com/terms/eur-2026",
                "policy_version": "2026.1",
                "effective_date": EFF,
                "last_verified_at": NOW,
                "policies": [],
            },
        ],
    },
    {
        "name": "Maple Student Credit (Demo)",
        "lender_type": "nbfc",
        "country": "Canada",
        "website_url": "https://maplestudent.example.com",
        "description": "NBFC specializing in Canadian graduate study financing.",
        "products": [
            {
                "name": "Canada Graduate Flex Loan (CAD)",
                "target_country": "Canada",
                "study_level": "Masters",
                "currency": "CAD",
                "min_amount": "10000",
                "max_amount": "70000",
                "interest_rate_type": "floating",
                "interest_rate_min": "9.25",
                "interest_rate_max": "10.75",
                "processing_fee_percent": "1.00",
                "processing_fee_fixed": "150",
                "repayment_tenure_months": 120,
                "moratorium_months": 24,
                "collateral_required": False,
                "co_applicant_required": True,
                "source_url": "https://maplestudent.example.com/cad-policy",
                "policy_version": "2026.1",
                "effective_date": EFF,
                "last_verified_at": NOW,
                "policies": [],
            }
        ],
    },
    {
        "name": "EuroStudy Cooperative (Demo)",
        "lender_type": "bank",
        "country": "Netherlands",
        "website_url": "https://eurostudy.example.com",
        "description": "European cooperative lender for Netherlands & Germany Masters students.",
        "products": [
            {
                "name": "Benelux Tuition Loan (EUR)",
                "target_country": "Netherlands",
                "study_level": "Masters",
                "currency": "EUR",
                "min_amount": "5000",
                "max_amount": "40000",
                "interest_rate_type": "fixed",
                "interest_rate_min": "6.80",
                "interest_rate_max": "7.90",
                "processing_fee_percent": "0.50",
                "processing_fee_fixed": None,
                "repayment_tenure_months": 84,
                "moratorium_months": 12,
                "collateral_required": False,
                "co_applicant_required": True,
                "source_url": "https://eurostudy.example.com/nl-2026",
                "policy_version": "2026.1",
                "effective_date": EFF,
                "last_verified_at": NOW,
                "policies": [],
            }
        ],
    },
    {
        "name": "Draft Heritage Lender (Demo)",
        "lender_type": "nbfc",
        "country": "India",
        "website_url": None,
        "description": "Illustrative lender with incomplete/unverified terms to verify needs_review handling.",
        "products": [
            {
                "name": "Unverified Study Loan Draft (GBP)",
                "target_country": "United Kingdom",
                "study_level": "Masters",
                "currency": "GBP",
                "min_amount": "5000",
                "max_amount": "35000",
                "interest_rate_type": "unknown",
                "interest_rate_min": None,
                "interest_rate_max": None,
                "processing_fee_percent": None,
                "processing_fee_fixed": None,
                "repayment_tenure_months": None,
                "moratorium_months": None,
                "collateral_required": None,
                "co_applicant_required": None,
                "source_url": None,
                "policy_version": None,
                "effective_date": None,
                "last_verified_at": None,
                "policies": [],
            }
        ],
    },
]


async def seed_finance() -> None:
    created_lenders = 0
    created_products = 0
    created_policies = 0

    async with AsyncSessionLocal() as db:
        for l_data in LENDERS:
            lender_res = await db.execute(
                select(Lender).where(Lender.name == l_data["name"])
            )
            lender = lender_res.scalar_one_or_none()
            if lender is None:
                lender = Lender(
                    name=l_data["name"],
                    lender_type=l_data["lender_type"],
                    country=l_data["country"],
                    website_url=l_data["website_url"],
                    description=l_data["description"],
                    is_active=True,
                )
                db.add(lender)
                await db.flush()
                created_lenders += 1

            for p_data in l_data["products"]:
                prod_res = await db.execute(
                    select(LoanProduct).where(
                        LoanProduct.lender_id == lender.id,
                        LoanProduct.name == p_data["name"],
                    )
                )
                product = prod_res.scalar_one_or_none()
                if product is None:
                    product = LoanProduct(
                        lender_id=lender.id,
                        name=p_data["name"],
                        target_country=p_data["target_country"],
                        study_level=p_data["study_level"],
                        currency=p_data["currency"],
                        min_amount=Decimal(p_data["min_amount"]) if p_data["min_amount"] else None,
                        max_amount=Decimal(p_data["max_amount"]) if p_data["max_amount"] else None,
                        interest_rate_type=p_data["interest_rate_type"],
                        interest_rate_min=Decimal(p_data["interest_rate_min"]) if p_data["interest_rate_min"] else None,
                        interest_rate_max=Decimal(p_data["interest_rate_max"]) if p_data["interest_rate_max"] else None,
                        processing_fee_percent=Decimal(p_data["processing_fee_percent"]) if p_data["processing_fee_percent"] else None,
                        processing_fee_fixed=Decimal(p_data["processing_fee_fixed"]) if p_data["processing_fee_fixed"] else None,
                        repayment_tenure_months=p_data["repayment_tenure_months"],
                        moratorium_months=p_data["moratorium_months"],
                        collateral_required=p_data["collateral_required"],
                        co_applicant_required=p_data["co_applicant_required"],
                        source_url=p_data["source_url"],
                        policy_version=p_data["policy_version"],
                        effective_date=p_data["effective_date"],
                        last_verified_at=p_data["last_verified_at"],
                        is_active=True,
                    )
                    db.add(product)
                    await db.flush()
                    created_products += 1

                for pol_data in p_data["policies"]:
                    pol_res = await db.execute(
                        select(LenderPolicy).where(
                            LenderPolicy.loan_product_id == product.id,
                            LenderPolicy.title == pol_data["title"],
                        )
                    )
                    if pol_res.scalar_one_or_none() is None:
                        db.add(
                            LenderPolicy(
                                loan_product_id=product.id,
                                title=pol_data["title"],
                                eligible_nationality=pol_data.get("eligible_nationality"),
                                min_academic_score=Decimal(pol_data["min_academic_score"]) if pol_data.get("min_academic_score") else None,
                                grading_system=pol_data.get("grading_system"),
                                maximum_score=Decimal(pol_data["maximum_score"]) if pol_data.get("maximum_score") else None,
                                requires_co_applicant=pol_data.get("requires_co_applicant"),
                                requires_collateral=pol_data.get("requires_collateral"),
                                policy_version=pol_data.get("policy_version"),
                                effective_date=pol_data.get("effective_date"),
                                source_url=pol_data.get("source_url"),
                                last_verified_at=pol_data.get("last_verified_at"),
                                is_active=True,
                            )
                        )
                        created_policies += 1

        await db.commit()

    await engine.dispose()
    print(
        f"Finance seed complete: {created_lenders} lenders, "
        f"{created_products} loan products, {created_policies} policies created."
    )


if __name__ == "__main__":
    asyncio.run(seed_finance())
