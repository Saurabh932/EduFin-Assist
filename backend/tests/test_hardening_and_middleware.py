import io
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException, UploadFile
from fastapi.testclient import TestClient

from app.main import app
from app.models.enums import LanguageTestType, VerificationStatus
from app.services.document_storage import read_and_validate_upload
from app.services.scholarship_eligibility import (
    ELIGIBLE,
    NEEDS_REVIEW,
    NOT_ELIGIBLE,
    evaluate_language_requirement,
)

client = TestClient(app)


def test_security_headers_and_request_id_generated():
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Referrer-Policy") == "no-referrer"
    assert resp.headers.get("X-Request-ID")


def test_request_id_is_propagated():
    resp = client.get("/api/v1/health", headers={"X-Request-ID": "trace-12345"})
    assert resp.status_code == 200
    assert resp.headers.get("X-Request-ID") == "trace-12345"


@pytest.mark.asyncio
async def test_upload_rejects_unsupported_extension():
    fake = UploadFile(filename="malware.exe", file=io.BytesIO(b"MZ"))
    with pytest.raises(HTTPException) as exc:
        await read_and_validate_upload(fake)
    assert exc.value.status_code == 415


@pytest.mark.asyncio
async def test_upload_rejects_invalid_pdf_magic_bytes():
    fake = UploadFile(
        filename="fake.pdf",
        file=io.BytesIO(b"not a real pdf"),
        headers={"content-type": "application/pdf"},
    )
    with pytest.raises(HTTPException) as exc:
        await read_and_validate_upload(fake)
    assert exc.value.status_code == 400


def test_scholarship_language_requirement_statuses():
    req = SimpleNamespace(
        id=uuid4(),
        requirement_type="language",
        grading_system="ielts",
        minimum_score=Decimal("7.0"),
    )
    assert evaluate_language_requirement(req, []).status == NEEDS_REVIEW

    unverified = SimpleNamespace(
        id=uuid4(),
        test_type=LanguageTestType.IELTS,
        overall_score=Decimal("8.0"),
        verification_status=VerificationStatus.UNVERIFIED,
    )
    assert evaluate_language_requirement(req, [unverified]).status == NEEDS_REVIEW

    verified_pass = SimpleNamespace(
        id=uuid4(),
        test_type=LanguageTestType.IELTS,
        overall_score=Decimal("7.5"),
        verification_status=VerificationStatus.VERIFIED,
    )
    assert evaluate_language_requirement(req, [verified_pass]).status == ELIGIBLE

    verified_low = SimpleNamespace(
        id=uuid4(),
        test_type=LanguageTestType.IELTS,
        overall_score=Decimal("6.0"),
        verification_status=VerificationStatus.VERIFIED,
    )
    assert evaluate_language_requirement(req, [verified_low]).status == NOT_ELIGIBLE
