
from uuid import UUID

from pydantic import BaseModel

from app.schemas.eligibility import EligibilityResponse


class ProgrammeMatch(BaseModel):
    rank: int
    eligibility: EligibilityResponse


class UniversityMatchingResponse(BaseModel):
    student_id: UUID
    total_matches: int
    matches: list[ProgrammeMatch]
