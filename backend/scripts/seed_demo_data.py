"""Reset and seed comprehensive synthetic demo data for EduFin Assist.

Creates:
- Deletes existing students (cascading documents, extractions, reviews,
  academic records, language tests), universities/programmes/admission rules,
  and scholarships/scholarship rules. Leaves knowledge_documents intact.
- 15 rich student profiles covering every eligibility & testing scenario.
- 5 bare student profiles (name/email/phone/country/target_country only)
  with no records or documents for testing AI document extraction workflows.
- 15 university programmes across 5 universities (verified & unverified policies).
- 30 scholarships covering academic, degree, field, nationality, residency,
  financial need, OR groups, expired deadlines, and unverified policies.
"""

import asyncio
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import delete, func, select

from app.db.session import AsyncSessionLocal, engine
from app.models.admission_requirement import AdmissionRequirement
from app.models.admission_requirement_group import AdmissionRequirementGroup
from app.models.enums import (
    AcademicSourceType,
    LanguageScoreFormat,
    LanguageTestType,
    RequirementCategory,
    VerificationStatus,
)
from app.models.programme import Programme
from app.models.scholarship import Scholarship
from app.models.scholarship_requirement import ScholarshipRequirement
from app.models.scholarship_requirement_group import ScholarshipRequirementGroup
from app.models.student import Student
from app.models.student_academic_record import StudentAcademicRecord
from app.models.student_language_test import StudentLanguageTest
from app.models.university import University

NOW = datetime.now(timezone.utc)
TODAY = date.today()


# ---------------------------------------------------------------------------
# 15 RICH STUDENT PROFILES
# ---------------------------------------------------------------------------
RICH_STUDENTS = [
    {
        "first_name": "Aarav",
        "last_name": "Mehta",
        "email": "aarav.mehta@demo.edu",
        "phone": "+91-9810000001",
        "country": "India",
        "target_country": "Germany",
        "nationality": "India",
        "country_of_residence": "India",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Technology", "IIT Delhi (Demo)", "Computer Science", "CGPA", "8.90", "10.00", 2025, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "7.5", "7.5", "8.0", "7.0", "7.5", date(2025, 11, 10), True),
        ],
    },
    {
        "first_name": "Sita",
        "last_name": "Gurung",
        "email": "sita.gurung@demo.edu",
        "phone": "+977-9800000002",
        "country": "Nepal",
        "target_country": "United Kingdom",
        "nationality": "Nepali",
        "country_of_residence": "Nepal",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Engineering", "Tribhuvan University (Demo)", "Computer Science", "CGPA", "9.10", "10.00", 2025, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "8.0", "8.5", "8.0", "7.5", "8.0", date(2025, 10, 5), True),
        ],
    },
    {
        "first_name": "Priya",
        "last_name": "Nair",
        "email": "priya.nair@demo.edu",
        "phone": "+91-9810000003",
        "country": "India",
        "target_country": "Canada",
        "nationality": "India",
        "country_of_residence": "India",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": False,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Science", "Mumbai University (Demo)", "Data Science", "Percentage", "84.50", "100.00", 2024, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "7.0", "7.0", "7.5", "6.5", "7.0", date(2025, 9, 12), True),
        ],
    },
    {
        "first_name": "Rohan",
        "last_name": "Kulkarni",
        "email": "rohan.kulkarni@demo.edu",
        "phone": "+91-9810000004",
        "country": "India",
        "target_country": "Germany",
        "nationality": "India",
        "country_of_residence": "India",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            # Exact boundary score (7.0 CGPA)
            ("Bachelor of Technology", "Pune University (Demo)", "Computer Science", "CGPA", "7.00", "10.00", 2025, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "6.5", "6.0", "6.0", "6.0", "6.0", date(2025, 8, 20), True),
        ],
    },
    {
        "first_name": "Ananya",
        "last_name": "Sharma",
        "email": "ananya.sharma@demo.edu",
        "phone": "+91-9810000005",
        "country": "India",
        "target_country": "United States",
        "nationality": "India",
        "country_of_residence": "India",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": False,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            # Below typical CGPA minimum (not_eligible)
            ("Bachelor of Computer Applications", "Delhi University (Demo)", "Computer Science", "CGPA", "6.10", "10.00", 2024, True),
        ],
        "languages": [
            # Low writing section (not_eligible)
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "7.0", "7.5", "7.5", "5.5", "7.0", date(2025, 7, 15), True),
        ],
    },
    {
        "first_name": "Vikram",
        "last_name": "Patel",
        "email": "vikram.patel@demo.edu",
        "phone": "+91-9810000006",
        "country": "India",
        "target_country": "Netherlands",
        "nationality": "India",
        "country_of_residence": "India",
        "residency_verification_status": VerificationStatus.UNVERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.UNVERIFIED,
        "academics": [
            # Unverified academic record (needs_review)
            ("Bachelor of Technology", "NIT Surat (Demo)", "Artificial Intelligence", "CGPA", "8.60", "10.00", 2025, False),
        ],
        "languages": [
            # Unverified language test (needs_review)
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "7.5", "7.5", "7.5", "7.0", "7.5", date(2025, 6, 1), False),
        ],
    },
    {
        "first_name": "Neha",
        "last_name": "Verma",
        "email": "neha.verma@demo.edu",
        "phone": "+91-9810000007",
        "country": "India",
        "target_country": "United Kingdom",
        "nationality": "India",
        "country_of_residence": "United Kingdom",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Commerce", "Christ University (Demo)", "Finance", "Percentage", "78.00", "100.00", 2024, True),
        ],
        "languages": [
            # Missing section scores (needs_review)
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "7.5", None, None, None, None, date(2025, 11, 2), True),
        ],
    },
    {
        "first_name": "Kabir",
        "last_name": "Hossain",
        "email": "kabir.hossain@demo.edu",
        "phone": "+880-1710000008",
        "country": "Bangladesh",
        "target_country": "Canada",
        "nationality": "Bangladesh",
        "country_of_residence": "Bangladesh",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Science", "BUET (Demo)", "Electrical Engineering", "CGPA", "3.75", "4.00", 2024, True),
        ],
        "languages": [
            (LanguageTestType.TOEFL, LanguageScoreFormat.TOEFL_LEGACY_120, "104", "27", "26", "25", "26", date(2025, 10, 18), True),
        ],
    },
    {
        "first_name": "Amara",
        "last_name": "Okafor",
        "email": "amara.okafor@demo.edu",
        "phone": "+234-8010000009",
        "country": "Nigeria",
        "target_country": "United Kingdom",
        "nationality": "Nigeria",
        "country_of_residence": "Nigeria",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Science", "University of Lagos (Demo)", "Data Science", "Percentage", "88.00", "100.00", 2025, True),
        ],
        "languages": [
            (LanguageTestType.PTE, LanguageScoreFormat.PTE_GSE, "74", "75", "76", "72", "73", date(2025, 9, 25), True),
        ],
    },
    {
        "first_name": "Liam",
        "last_name": "Carter",
        "email": "liam.carter@demo.edu",
        "phone": "+1-4160000010",
        "country": "Canada",
        "target_country": "Germany",
        "nationality": "Canada",
        "country_of_residence": "Canada",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": False,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Science", "York University (Demo)", "Computer Science", "CGPA", "8.40", "10.00", 2024, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "8.5", "8.5", "9.0", "8.0", "8.5", date(2025, 8, 10), True),
        ],
    },
    {
        "first_name": "Mei",
        "last_name": "Lin",
        "email": "mei.lin@demo.edu",
        "phone": "+65-91000011",
        "country": "Singapore",
        "target_country": "Netherlands",
        "nationality": "Singapore",
        "country_of_residence": "Singapore",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": False,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Engineering", "NUS (Demo)", "Data Science", "CGPA", "9.30", "10.00", 2025, True),
            ("Bachelor of Science", "NUS (Demo)", "Mathematics", "Percentage", "91.00", "100.00", 2025, True),
        ],
        "languages": [
            (LanguageTestType.TOEFL, LanguageScoreFormat.TOEFL_2026, "5.5", "5.5", "6.0", "5.0", "5.5", date(2026, 2, 10), True),
        ],
    },
    {
        "first_name": "Lucas",
        "last_name": "Weber",
        "email": "lucas.weber@demo.edu",
        "phone": "+49-1510000012",
        "country": "Germany",
        "target_country": "Canada",
        "nationality": "Germany",
        "country_of_residence": "Germany",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": None,
        "financial_need_verification_status": VerificationStatus.UNVERIFIED,
        "academics": [
            ("Bachelor of Science", "TU Munich (Demo)", "Mechanical Engineering", "Percentage", "81.00", "100.00", 2024, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "7.0", "7.0", "7.0", "6.5", "7.5", date(2025, 11, 20), True),
        ],
    },
    {
        "first_name": "Ayesha",
        "last_name": "Khan",
        "email": "ayesha.khan@demo.edu",
        "phone": "+92-3000000013",
        "country": "Pakistan",
        "target_country": "United Kingdom",
        "nationality": "Pakistan",
        "country_of_residence": "Pakistan",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Bachelor of Science", "LUMS (Demo)", "Public Health", "CGPA", "8.20", "10.00", 2025, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "7.0", "7.0", "7.0", "6.5", "7.0", date(2025, 10, 12), True),
        ],
    },
    {
        "first_name": "Kavinda",
        "last_name": "Perera",
        "email": "kavinda.perera@demo.edu",
        "phone": "+94-770000014",
        "country": "Sri Lanka",
        "target_country": "Germany",
        "nationality": "Sri Lanka",
        "country_of_residence": "Sri Lanka",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": True,
        "financial_need_verification_status": VerificationStatus.UNVERIFIED,
        "academics": [
            ("Bachelor of Business Administration", "Colombo University (Demo)", "Business Analytics", "CGPA", "7.80", "10.00", 2024, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "6.5", "6.5", "6.5", "6.0", "6.5", date(2025, 7, 1), True),
        ],
    },
    {
        "first_name": "Elena",
        "last_name": "Rossi",
        "email": "elena.rossi@demo.edu",
        "phone": "+39-3400000015",
        "country": "Italy",
        "target_country": "United States",
        "nationality": "Italy",
        "country_of_residence": "Italy",
        "residency_verification_status": VerificationStatus.VERIFIED,
        "financial_need_declared": False,
        "financial_need_verification_status": VerificationStatus.VERIFIED,
        "academics": [
            ("Master of Science", "Politecnico di Milano (Demo)", "Artificial Intelligence", "Percentage", "92.00", "100.00", 2025, True),
        ],
        "languages": [
            (LanguageTestType.IELTS, LanguageScoreFormat.IELTS_BAND, "8.0", "8.0", "8.5", "7.5", "8.0", date(2025, 12, 1), True),
        ],
    },
]


# ---------------------------------------------------------------------------
# 5 BARE STUDENT PROFILES (FOR AI DOCUMENT EXTRACTION TESTING)
# ---------------------------------------------------------------------------
BARE_STUDENTS = [
    ("AI Test", "Student 01", "ai.test01@demo.edu", "+91-9900000001", "India", "Germany"),
    ("AI Test", "Student 02", "ai.test02@demo.edu", "+977-9900000002", "Nepal", "United Kingdom"),
    ("AI Test", "Student 03", "ai.test03@demo.edu", "+91-9900000003", "India", "Canada"),
    ("AI Test", "Student 04", "ai.test04@demo.edu", "+1-9900000004", "United States", "Netherlands"),
    ("AI Test", "Student 05", "ai.test05@demo.edu", "+44-9900000005", "United Kingdom", "Germany"),
]


# ---------------------------------------------------------------------------
# 5 UNIVERSITIES / 15 PROGRAMMES
# ---------------------------------------------------------------------------
UNIVERSITIES = [
    {
        "name": "Berlin Technical University (Demo)",
        "country": "Germany",
        "city": "Berlin",
        "website_url": "https://btu.example.edu",
        "programmes": [
            ("MSc Computer Science", "Masters", "Computer Science", 24, "15000", "EUR", True, "7.0", "70.0", "6.5"),
            ("MSc Data Science", "Masters", "Data Science", 24, "16000", "EUR", True, "7.5", "75.0", "6.5"),
            ("MSc Artificial Intelligence", "Masters", "Artificial Intelligence", 24, "18000", "EUR", True, "8.0", "80.0", "7.0"),
        ],
    },
    {
        "name": "University of Toronto (Demo)",
        "country": "Canada",
        "city": "Toronto",
        "website_url": "https://uoft.example.edu",
        "programmes": [
            ("MSc Computer Science", "Masters", "Computer Science", 24, "35000", "CAD", True, "8.0", "80.0", "7.0"),
            ("MSc Data Science", "Masters", "Data Science", 24, "38000", "CAD", True, "7.5", "75.0", "6.5"),
            ("MEng Electrical Engineering", "Masters", "Electrical Engineering", 24, "36000", "CAD", False, "7.5", "75.0", "6.5"),
        ],
    },
    {
        "name": "University of Manchester (Demo)",
        "country": "United Kingdom",
        "city": "Manchester",
        "website_url": "https://uom.example.edu",
        "programmes": [
            ("MSc Advanced Computer Science", "Masters", "Computer Science", 12, "32000", "GBP", True, "7.5", "72.0", "6.5"),
            ("MSc Business Analytics", "Masters", "Business Analytics", 12, "29000", "GBP", True, "7.0", "68.0", "6.5"),
            ("MSc Finance", "Masters", "Finance", 12, "31000", "GBP", True, "7.5", "75.0", "7.0"),
        ],
    },
    {
        "name": "Delft University of Technology (Demo)",
        "country": "Netherlands",
        "city": "Delft",
        "website_url": "https://tudelft.example.edu",
        "programmes": [
            ("MSc Computer Science", "Masters", "Computer Science", 24, "20000", "EUR", True, "7.5", "75.0", "6.5"),
            ("MSc Mechanical Engineering", "Masters", "Mechanical Engineering", 24, "19500", "EUR", True, "7.5", "75.0", "6.5"),
            ("MSc Data Science & AI", "Masters", "Data Science", 24, "21000", "EUR", False, "8.0", "80.0", "7.0"),
        ],
    },
    {
        "name": "Boston State University (Demo)",
        "country": "United States",
        "city": "Boston",
        "website_url": "https://bsu.example.edu",
        "programmes": [
            ("MS Computer Science", "Masters", "Computer Science", 24, "42000", "USD", True, "8.0", "80.0", "7.0"),
            ("MS Public Health", "Masters", "Public Health", 24, "34000", "USD", True, "7.5", "72.0", "6.5"),
            ("PhD Artificial Intelligence", "PhD", "Artificial Intelligence", 48, "45000", "USD", True, "8.5", "85.0", "7.5"),
        ],
    },
]


# ---------------------------------------------------------------------------
# 30 SCHOLARSHIPS
# ---------------------------------------------------------------------------
def build_scholarships():
    def verified(src):
        return (src, NOW)

    specs = [
        # 1-6: Academic CGPA + Field of Study
        ("Global STEM Merit Grant", "STEM Foundation", "Germany", "Masters", "Partial", "12000", "EUR", 180, True, "academic", "Bachelor", "Computer Science", "CGPA", "8.0", "10.0", None, None, None),
        ("European AI Fellowship", "EU Tech Council", "Germany", "Masters", "Full", "22000", "EUR", 150, True, "academic", "Bachelor", "Artificial Intelligence", "CGPA", "8.5", "10.0", None, None, None),
        ("Nordic Data Science Award", "Data Trust", "Netherlands", "Masters", "Partial", "10000", "EUR", 200, True, "academic", "Bachelor", "Data Science", "CGPA", "7.5", "10.0", None, None, None),
        ("Maple Computing Grant", "Toronto Tech Fund", "Canada", "Masters", "Partial", "15000", "CAD", 140, True, "academic", "Bachelor", "Computer Science", "CGPA", "7.0", "10.0", None, None, None),
        ("UK Engineering Scholars Award", "British Eng Trust", "United Kingdom", "Masters", "Partial", "9000", "GBP", 160, True, "academic", "Bachelor", "Electrical Engineering", "CGPA", "7.5", "10.0", None, None, None),
        ("Boston Doctoral Research Fellowship", "BSU Research Office", "United States", "PhD", "Full", "40000", "USD", 210, True, "academic", "Master", "Artificial Intelligence", "CGPA", "8.5", "10.0", None, None, None),
        # 7-10: Percentage scale scholarships
        ("Manchester Merit Percentage Award", "Manchester Trust", "United Kingdom", "Masters", "Partial", "7500", "GBP", 120, True, "academic", "Bachelor", "Data Science", "Percentage", "75.0", "100.0", None, None, None),
        ("Finance Leaders Percentage Bursary", "London Finance Group", "United Kingdom", "Masters", "Partial", "8000", "GBP", 130, True, "academic", "Bachelor", "Finance", "Percentage", "70.0", "100.0", None, None, None),
        ("Delft Mechanical Excellence Award", "TU Delft Fund", "Netherlands", "Masters", "Partial", "9500", "EUR", 110, True, "academic", "Bachelor", "Mechanical Engineering", "Percentage", "78.0", "100.0", None, None, None),
        ("Global High-Achiever Scholarship", "World Scholars Org", "United States", "Masters", "Full", "30000", "USD", 170, True, "academic", "Bachelor", None, "Percentage", "85.0", "100.0", None, None, None),
        # 11-16: Nationality-focused
        ("India Future Leaders Scholarship", "Indo-Global Trust", "Germany", "Masters", "Partial", "11000", "EUR", 190, True, "nationality", None, None, None, None, None, "India", None, None),
        ("Nepal Rising Scholars Award", "Himalaya Edu Fund", "United Kingdom", "Masters", "Partial", "10000", "GBP", 180, True, "nationality", None, None, None, None, None, "Nepali", None, None),
        ("Bangladesh STEM Access Grant", "Bengal Scholars", "Canada", "Masters", "Partial", "12000", "CAD", 155, True, "nationality", None, None, None, None, None, "Bangladesh", None, None),
        ("Nigeria Commonwealth Fellowship", "Africa Futures", "United Kingdom", "Masters", "Full", "25000", "GBP", 145, True, "nationality", None, None, None, None, None, "Nigeria", None, None),
        ("Pakistan Public Health Bursary", "Health Bridge Fund", "United Kingdom", "Masters", "Partial", "8500", "GBP", 165, True, "nationality", None, None, None, None, None, "Pakistan", None, None),
        ("Sri Lanka Analytics Grant", "Lanka Edu Trust", "Germany", "Masters", "Partial", "7000", "EUR", 175, True, "nationality", None, None, None, None, None, "Sri Lanka", None, None),
        # 17-20: Residency-focused
        ("Indian Resident Mobility Award", "Asia Mobility Fund", "Canada", "Masters", "Partial", "9000", "CAD", 125, True, "residency", None, None, None, None, None, None, "India", None),
        ("Nepal Resident Tuition Grant", "Kathmandu Trust", "United Kingdom", "Masters", "Partial", "6500", "GBP", 135, True, "residency", None, None, None, None, None, None, "Nepal", None),
        ("UK Resident Transition Bursary", "UK Home Fund", "United Kingdom", "Masters", "Partial", "5000", "GBP", 100, True, "residency", None, None, None, None, None, None, "United Kingdom", None),
        ("German Resident Innovation Grant", "Berlin Civic Fund", "Germany", "Masters", "Partial", "8000", "EUR", 140, True, "residency", None, None, None, None, None, None, "Germany", None),
        # 21-24: Financial need
        ("Global Need-Based Support Grant", "Equity Edu Fund", "Germany", "Masters", "Full", "18000", "EUR", 200, True, "financial_need", None, None, None, None, None, None, None, True),
        ("Opportunity Access Scholarship", "Open Doors Trust", "Canada", "Masters", "Partial", "14000", "CAD", 150, True, "financial_need", None, None, None, None, None, None, None, True),
        ("Merit Without Need Waiver", "No-Need Foundation", "United States", "Masters", "Partial", "10000", "USD", 160, True, "financial_need", None, None, None, None, None, None, None, False),
        ("Community Support Bursary", "Global Aid Fund", "Netherlands", "Masters", "Partial", "6000", "EUR", 115, True, "financial_need", None, None, None, None, None, None, None, True),
        # 25-26: Degree level / Field of study only
        ("Postgraduate CS Fellowship", "CS Society", "Germany", "Masters", "Partial", "9500", "EUR", 190, True, "field_of_study", None, "Computer Science", None, None, None, None, None, None),
        ("Undergraduate-to-Masters Bridge", "Bridge Foundation", "Canada", "Masters", "Partial", "7500", "CAD", 185, True, "degree_level", "Bachelor", None, None, None, None, None, None, None),
        # 27-28: Expired deadlines (not_eligible)
        ("Closed Legacy Award 2025", "Archive Fund", "Canada", "Masters", "Fixed", "5000", "CAD", -30, True, "nationality", None, None, None, None, None, "India", None, None),
        ("Expired Winter Tech Grant", "Winter Trust", "Germany", "Masters", "Partial", "6000", "EUR", -15, True, "nationality", None, None, None, None, None, "Nepali", None, None),
        # 29-30: Unverified policy (needs_review warning)
        ("Unverified Global Draft Award", "Draft Foundation", "United Kingdom", "Masters", "Partial", "10000", "GBP", 180, False, "nationality", None, None, None, None, None, "India", None, None),
        ("Pending Review Science Grant", "Pending Org", "Netherlands", "Masters", "Partial", "11500", "EUR", 180, False, "field_of_study", None, "Data Science", None, None, None, None, None, None),
    ]

    scholarships = []
    for idx, spec in enumerate(specs, start=1):
        (
            name, provider, country, level, funding, amount, currency,
            days_offset, is_verified, req_type, qual, field, grading,
            min_score, max_score, nat, res, need,
        ) = spec
        src_url, ver_at = verified(f"https://example.org/scholarships/{idx}") if is_verified else (None, None)
        req_dict = {"requirement_type": req_type, "description": f"{name} ({req_type} criterion)."}
        if qual is not None and req_type == "academic":
            req_dict["qualification"] = qual
        if qual is not None and req_type == "degree_level":
            req_dict["degree_level"] = qual
        if field is not None:
            req_dict["field_of_study"] = field
        if grading is not None:
            req_dict["grading_system"] = grading
        if min_score is not None:
            req_dict["minimum_score"] = Decimal(min_score)
        if max_score is not None:
            req_dict["maximum_score"] = Decimal(max_score)
        if nat is not None:
            req_dict["nationality"] = nat
        if res is not None:
            req_dict["residency_country"] = res
        if need is not None:
            req_dict["requires_financial_need"] = need

        scholarships.append({
            "name": f"{name} (Demo)",
            "provider_name": provider,
            "description": f"Synthetic demo scholarship #{idx} for testing {req_type}.",
            "country": country,
            "study_level": level,
            "funding_type": funding,
            "award_amount": Decimal(amount),
            "award_currency": currency,
            "application_deadline": TODAY + timedelta(days=days_offset),
            "application_url": f"https://example.org/scholarships/{idx}/apply",
            "source_url": src_url,
            "last_verified_at": ver_at,
            "groups": [
                {
                    "category": req_type if req_type in ("academic", "nationality", "residency", "financial_need") else "eligibility",
                    "group_name": f"{name} Requirement",
                    "source_name": f"{provider} Policy (Demo)" if is_verified else None,
                    "source_url": src_url,
                    "last_verified_at": ver_at,
                    "requirements": [req_dict],
                }
            ],
        })
    return scholarships


async def reset_and_seed() -> None:
    async with AsyncSessionLocal() as db:
        # 1. Wipe existing domain data (keeps knowledge_documents intact).
        await db.execute(delete(ScholarshipRequirement))
        await db.execute(delete(ScholarshipRequirementGroup))
        await db.execute(delete(Scholarship))
        await db.execute(delete(AdmissionRequirement))
        await db.execute(delete(AdmissionRequirementGroup))
        await db.execute(delete(Programme))
        await db.execute(delete(University))
        await db.execute(delete(StudentAcademicRecord))
        await db.execute(delete(StudentLanguageTest))
        await db.execute(delete(Student))
        await db.commit()

        # 2. Seed 15 rich students.
        for s in RICH_STUDENTS:
            student = Student(
                first_name=s["first_name"],
                last_name=s["last_name"],
                email=s["email"],
                phone=s["phone"],
                country=s["country"],
                target_country=s["target_country"],
                nationality=s["nationality"],
                country_of_residence=s["country_of_residence"],
                residency_verification_status=s["residency_verification_status"],
                financial_need_declared=s["financial_need_declared"],
                financial_need_verification_status=s["financial_need_verification_status"],
            )
            db.add(student)
            await db.flush()

            for qual, inst, field, grading, score, max_score, year, ver in s["academics"]:
                db.add(
                    StudentAcademicRecord(
                        student_id=student.id,
                        qualification=qual,
                        institution_name=inst,
                        field_of_study=field,
                        grading_system=grading,
                        score=Decimal(score),
                        maximum_score=Decimal(max_score),
                        graduation_year=year,
                        is_current=False,
                        source_type=AcademicSourceType.MANUAL,
                        verification_status=VerificationStatus.VERIFIED if ver else VerificationStatus.UNVERIFIED,
                        verified_by="Demo Counsellor" if ver else None,
                        verified_at=NOW if ver else None,
                    )
                )

            for test_type, fmt, ov, li, re_, wr, sp, tdate, ver in s["languages"]:
                db.add(
                    StudentLanguageTest(
                        student_id=student.id,
                        test_type=test_type,
                        score_format=fmt,
                        overall_score=Decimal(ov),
                        listening_score=Decimal(li) if li is not None else None,
                        reading_score=Decimal(re_) if re_ is not None else None,
                        writing_score=Decimal(wr) if wr is not None else None,
                        speaking_score=Decimal(sp) if sp is not None else None,
                        test_date=tdate,
                        verification_status=VerificationStatus.VERIFIED if ver else VerificationStatus.UNVERIFIED,
                        verified_by="Demo Counsellor" if ver else None,
                        verified_at=NOW if ver else None,
                    )
                )

        # 3. Seed 5 bare student profiles (unassociated, for AI testing).
        for first, last, email, phone, country, target in BARE_STUDENTS:
            db.add(
                Student(
                    first_name=first,
                    last_name=last,
                    email=email,
                    phone=phone,
                    country=country,
                    target_country=target,
                    nationality=None,
                    country_of_residence=None,
                    residency_verification_status=VerificationStatus.UNVERIFIED,
                    financial_need_declared=None,
                    financial_need_verification_status=VerificationStatus.UNVERIFIED,
                )
            )

        # 4. Seed 5 universities / 15 programmes.
        for u in UNIVERSITIES:
            uni = University(
                name=u["name"],
                country=u["country"],
                city=u["city"],
                website_url=u["website_url"],
                institution_type="public",
                description="Synthetic demo university entry.",
                is_active=True,
            )
            db.add(uni)
            await db.flush()

            for p_name, level, field, duration, fee, curr, pol_ver, min_cgpa, min_pct, min_ielts in u["programmes"]:
                prog = Programme(
                    university_id=uni.id,
                    name=p_name,
                    degree_level=level,
                    field_of_study=field,
                    description=f"Synthetic demo {p_name} programme.",
                    duration_months=duration,
                    tuition_fee=Decimal(fee),
                    tuition_currency=curr,
                    delivery_mode="on_campus",
                    is_active=True,
                )
                db.add(prog)
                await db.flush()

                src_url = f"https://example.edu/{prog.id}" if pol_ver else None
                ver_at = NOW if pol_ver else None
                qual = "Master" if level == "PhD" else "Bachelor"

                g_cgpa = AdmissionRequirementGroup(
                    programme_id=prog.id,
                    category=RequirementCategory.ACADEMIC,
                    group_name="Standard Academic Requirements (CGPA)",
                    source_name="Demo Admissions Policy" if pol_ver else None,
                    source_url=src_url,
                    last_verified_at=ver_at,
                    is_active=True,
                )
                g_pct = AdmissionRequirementGroup(
                    programme_id=prog.id,
                    category=RequirementCategory.ACADEMIC,
                    group_name="Alternative Percentage Pathway",
                    source_name="Demo Admissions Policy" if pol_ver else None,
                    source_url=src_url,
                    last_verified_at=ver_at,
                    is_active=True,
                )
                g_lang = AdmissionRequirementGroup(
                    programme_id=prog.id,
                    category=RequirementCategory.LANGUAGE,
                    group_name="English Language Requirements (IELTS)",
                    source_name="Demo Admissions Policy" if pol_ver else None,
                    source_url=src_url,
                    last_verified_at=ver_at,
                    is_active=True,
                )
                db.add_all([g_cgpa, g_pct, g_lang])
                await db.flush()

                db.add_all([
                    AdmissionRequirement(
                        group_id=g_cgpa.id,
                        requirement_type="academic",
                        qualification=qual,
                        grading_system="CGPA",
                        minimum_score=Decimal(min_cgpa),
                        maximum_score=Decimal("10.00"),
                    ),
                    AdmissionRequirement(
                        group_id=g_pct.id,
                        requirement_type="academic",
                        qualification=qual,
                        grading_system="Percentage",
                        minimum_score=Decimal(min_pct),
                        maximum_score=Decimal("100.00"),
                    ),
                    AdmissionRequirement(
                        group_id=g_lang.id,
                        requirement_type="language",
                        language_test_type=LanguageTestType.IELTS,
                        language_score_format=LanguageScoreFormat.IELTS_BAND,
                        minimum_score=Decimal(min_ielts),
                        minimum_listening_score=Decimal("6.0"),
                        minimum_reading_score=Decimal("6.0"),
                        minimum_writing_score=Decimal("6.0"),
                        minimum_speaking_score=Decimal("6.0"),
                    ),
                ])

        # 5. Seed 30 scholarships.
        for s_data in build_scholarships():
            sch = Scholarship(
                name=s_data["name"],
                provider_name=s_data["provider_name"],
                description=s_data["description"],
                country=s_data["country"],
                study_level=s_data["study_level"],
                funding_type=s_data["funding_type"],
                award_amount=s_data["award_amount"],
                award_currency=s_data["award_currency"],
                application_deadline=s_data["application_deadline"],
                application_url=s_data["application_url"],
                source_url=s_data["source_url"],
                last_verified_at=s_data["last_verified_at"],
                is_active=True,
            )
            db.add(sch)
            await db.flush()

            for g_data in s_data["groups"]:
                grp = ScholarshipRequirementGroup(
                    scholarship_id=sch.id,
                    category=g_data["category"],
                    group_name=g_data["group_name"],
                    source_name=g_data["source_name"],
                    source_url=g_data["source_url"],
                    last_verified_at=g_data["last_verified_at"],
                    is_active=True,
                )
                db.add(grp)
                await db.flush()
                for req in g_data["requirements"]:
                    db.add(ScholarshipRequirement(group_id=grp.id, **req))

        await db.commit()

        # Verify exact counts.
        students_cnt = await db.scalar(select(func.count(Student.id)))
        uni_cnt = await db.scalar(select(func.count(University.id)))
        prog_cnt = await db.scalar(select(func.count(Programme.id)))
        sch_cnt = await db.scalar(select(func.count(Scholarship.id)))

    await engine.dispose()
    print(
        f"Demo seed complete: {students_cnt} students (15 full + 5 bare), "
        f"{uni_cnt} universities, {prog_cnt} programmes, {sch_cnt} scholarships."
    )


if __name__ == "__main__":
    asyncio.run(reset_and_seed())
