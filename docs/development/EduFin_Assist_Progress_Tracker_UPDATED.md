# EduFin Assist — Project Progress Tracker

**Last updated:** 2026-12-29  
**Project phase:** MVP implementation  
**Current feature:** Feature 3 — University Intelligence  
**Current branch:** `feature/03-university-intelligence`  
**Feature 1 status:** MVP accepted; production hardening remains  
**Feature 2 status:** MVP implementation completed; PR created; merge status unconfirmed  
**Feature 3 status:** Backend implementation and manual API verification completed; final cleanup, automated coverage, frontend and Git delivery pending

> This tracker distinguishes implemented functionality from planned architecture. Verification claims reflect the actual development outputs reported during development. The current pytest suite has only two automatically collected health/root tests; separate Feature 3 schema tests and manual API tests are recorded independently.

---

## 1. Current Project Status

EduFin Assist has completed its initial foundation and two major feature implementations. Feature 3's backend now includes a structured university catalogue, deterministic eligibility evaluation and student-specific programme matching.

| Area | Status | Notes |
|---|---|---|
| Product definition and MVP scope | Complete | Eight features defined |
| Git and repository foundation | Complete | Main, develop and feature branches |
| Local infrastructure | Implemented | PostgreSQL, Redis and Qdrant |
| Backend foundation | Implemented | FastAPI, SQLAlchemy, Alembic |
| Feature 1 — Student Document Processing | MVP accepted | Backend, frontend and manual testing |
| Feature 2 — Hybrid RAG | MVP implemented | Ingestion, retrieval, generation and citations |
| Feature 2 PR | Created | Merge status not confirmed |
| Feature 3 — University Intelligence backend | Implemented | Catalogue, eligibility and matching |
| Feature 3 seed dataset | Verified | 3 universities, 6 programmes, 17 groups and 17 requirements |
| Feature 3 manual API tests | Passed | CRUD, eligibility, matching and filters |
| Feature 3 automated coverage | Incomplete | 2 health/root pytest tests; separate schema script passed |
| Feature 3 frontend | Pending | Not yet implemented |
| Feature 3 Git delivery | Pending | Final cleanup, review, commit and PR |
| Feature 4 — Scholarship Intelligence | Not started | Planned |
| Feature 5 — Financial Intelligence | Not started | Planned |
| Feature 6 — Agentic Orchestration | Not started | Planned |
| Feature 7 — Counsellor Dashboard | Partially implemented | Future expansion required |
| Feature 8 — Testing and Delivery | In progress later | Integrated quality and production hardening |

### Current Next Actions

1. Remove temporary raw Ollama debug `print()` statements from Feature 2's `knowledge_qa.py`.
2. Integrate Feature 3 schema validation tests into the pytest test suite.
3. Add meaningful automated tests for university catalogue, eligibility and matching services.
4. Review the progress tracker formatting and verify the final Git diff.
5. Build the Feature 3 frontend.
6. Complete final backend and frontend acceptance checks.
7. Commit and push Feature 3, then create its PR.
8. Confirm Feature 2 and Feature 3 merge statuses before planning integration work.

---

## 2. Product Decisions

- Build an independent portfolio project inspired by common education-finance operations.
- Do not reproduce employer-confidential systems, workflows, data or implementation details.
- The primary user is an education counsellor/advisor.
- Students are the subjects of records and may eventually use a limited self-service experience.
- Use synthetic or appropriately licensed sample data.
- Human review is required for uncertain or consequential information.
- The application supports decisions; it does not make authoritative admissions, scholarship-award or loan-approval decisions.
- Never present AI-generated information as verified facts without source evidence and review.
- Missing information must remain explicitly unknown. Do not fabricate values to fill gaps.
- Deterministic Python services should evaluate structured eligibility and financial criteria.
- AI should explain evidence and assist workflows, not replace deterministic business rules.

---

## 3. Architectural Decisions and Technology Stack

### Architecture

**Selected approach: Modular Monolith**

One FastAPI backend with clearly separated business modules and an AI subsystem, plus one React frontend.

Avoid microservices for the MVP.

Responsibilities:

- API/router layer: HTTP contracts, validation and dependency injection.
- Service layer: business workflows and use cases.
- Persistence layer: SQLAlchemy models, async sessions and PostgreSQL.
- Schema layer: Pydantic request/response validation.
- AI subsystem: extraction, embeddings, retrieval, generation and later LangGraph.
- Frontend: feature-oriented pages, reusable components, API services and server-state management.

### Confirmed Technology Choices

| Area | Technology | Current status |
|---|---|---|
| Runtime | Python 3.12 | Verified |
| Backend | FastAPI | Implemented |
| Validation | Pydantic v2 | Implemented |
| ORM | SQLAlchemy 2.x async | Implemented |
| Migrations | Alembic | Implemented |
| Relational DB | PostgreSQL | Running |
| Cache | Redis | Running |
| Vector DB | Qdrant | Integrated in Feature 2 |
| Frontend | React + JavaScript + Vite | Implemented |
| Styling | Tailwind CSS v4 | Configured |
| Routing | React Router | Implemented |
| Server state | TanStack Query | Implemented |
| HTTP client | Axios | Implemented |
| Forms | React Hook Form + Zod | Installed |
| Icons | Lucide React | Implemented |
| Charts | Recharts | Selected |
| Local LLM | Ollama | Integrated |
| LLM model | Qwen3:4b | Used |
| Embeddings | Sentence Transformers | Integrated |
| Embedding model | all-MiniLM-L6-v2 | 384 dimensions |
| Keyword retrieval | BM25 | Integrated |
| Hybrid retrieval | Reciprocal Rank Fusion | Integrated |
| Orchestration | LangGraph | Planned for Feature 6 |
| PDF parsing | PyMuPDF | Implemented |
| DOCX parsing | python-docx | Implemented |
| Testing | pytest, pytest-asyncio, HTTPX | Implemented; feature coverage needs expansion |
| Infrastructure | Docker Compose | Implemented |

### Explicitly Deferred / Excluded

- Microservices, Kubernetes, Terraform and Kafka.
- Multiple competing vector databases.
- CrewAI or AutoGen alongside LangGraph.
- Next.js or TypeScript migration.
- Celery until background processing requirements justify it.
- Advanced reranking and Ragas until retrieval evaluation justifies them.
- Prometheus/Grafana and public hosting until core MVP functionality is complete.
- Cloud LLM dependency for normal local development.

### Environment Facts

- Windows 11 development environment.
- Intel i7 12th Gen.
- NVIDIA RTX 4050 with 6 GB VRAM.
- Node.js 24.21.0.
- npm 11.19.0.
- Docker Desktop.
- PostgreSQL: `127.0.0.1:5432`
- Redis: `127.0.0.1:6379`
- Qdrant: `127.0.0.1:6333-6334`

Keep `.env`, local document storage and credentials out of Git.

---

## 4. Feature Progress

| # | Feature | Status | Description |
|---|---|---|---|
| 1 | Student Profiles & Intelligent Document Processing | MVP accepted | Student CRUD, document upload, extraction and human review |
| 2 | Knowledge Ingestion & Hybrid RAG | MVP implemented | Document ingestion, embeddings, hybrid retrieval and grounded answers |
| 3 | University Intelligence | Backend implemented; delivery in progress | Catalogue CRUD, deterministic eligibility and programme matching |
| 4 | Scholarship Intelligence | Not started | Scholarship discovery and deterministic eligibility |
| 5 | Financial Intelligence | Not started | Lender policies and financing comparisons |
| 6 | LangGraph Agentic Workflow Orchestration | Not started | Coordinate existing business services |
| 7 | Counsellor Dashboard | Partially implemented | Existing student dashboard with future expansion |
| 8 | Testing, Safety, Observability & Delivery | In progress later | Integrated quality, security and delivery |

---

## 5. Feature 1 — Student Profiles & Intelligent Document Processing

**Status:** MVP accepted; production hardening remains.

### Delivered Backend Capabilities

Student endpoints:

- `POST /api/v1/students`
- `GET /api/v1/students`
- `GET /api/v1/students/{id}`
- `PATCH /api/v1/students/{id}`

Document endpoints:

- `POST /api/v1/students/{id}/documents`
- `GET /api/v1/students/{id}/documents`
- `GET /api/v1/documents/{id}`
- `POST /api/v1/documents/{id}/process`

AI extraction and review:

- `POST /api/v1/documents/{id}/extract`
- `GET /api/v1/documents/{id}/ai-extraction`
- `GET /api/v1/documents/{id}/extraction`
- `POST /api/v1/documents/{id}/review`

### Delivered Data Models

- Student
- Document
- ExtractionResult
- DocumentReview

The implementation separates original AI extraction results from human corrections and review records.

### Document Lifecycle

`UPLOADED → PROCESSING → PARSED → EXTRACTED → REVIEW_REQUIRED → APPROVED / REJECTED / CORRECTED`

`FAILED` is also represented.

### Delivered Frontend Capabilities

- Dashboard using student API data.
- Student listing and creation.
- Student profile and detail pages.
- PDF/DOCX upload.
- Document listing and status.
- Text extraction.
- AI extraction.
- Missing-field and inconsistency display.
- Human approval, rejection and correction.

### Manual Testing

A synthetic student profile for Aarav Mehta was used.

The AI extraction produced some unrelated values, including John Doe instead of the source student's details.

This is recorded as an AI accuracy and grounding issue, not acceptable verified output.

The frontend timeout issue was mitigated by increasing the extraction request-specific Axios timeout to five minutes while retaining the global timeout for ordinary requests.

### Acceptance Decision

**Accepted for MVP development and integration. Not production-ready.**

Production hardening and extraction accuracy improvements remain in the backlog.

---

## 6. Feature 1 — Improvement Backlog

### Security and Reliability

| Item | Priority |
|---|---|
| Backend file size and type validation | High |
| File signature and parser compatibility validation | High |
| Secure storage and path traversal protection | High |
| Authentication and authorization | High |
| PII-safe logging and error responses | High |
| Audit trail for reviews and corrections | High |
| Correction validation and permissions | High |
| Idempotency and duplicate processing protection | Medium |
| Background processing and status polling | Medium |

### AI Accuracy

| Item | Priority |
|---|---|
| Investigate hallucinated extraction values | High |
| Add source-grounding checks | High |
| Add field-level evaluation dataset | High |
| Improve prompt constraints and null handling | Medium |
| Improve bounded retries and error handling | Medium |
| Add OCR if scanned documents require it | Conditional |

---

## 7. Feature 2 — Knowledge Ingestion & Hybrid RAG Assistant

**Branch:** `feature/02-hybrid-rag`  
**Status:** MVP implementation completed; PR created.  
**Merge status:** Not yet confirmed.

### Delivered Backend Capabilities

- Knowledge document ingestion and validation.
- PDF and DOCX text extraction.
- Page-aware extraction and metadata preservation.
- Token-based chunking with overlap.
- Sentence Transformers embedding generation.
- 384-dimensional embeddings using `all-MiniLM-L6-v2`.
- Qdrant vector storage.
- PostgreSQL knowledge document and chunk persistence.
- Semantic retrieval.
- BM25 keyword retrieval.
- Hybrid retrieval using Reciprocal Rank Fusion.
- Ollama-based answer generation.
- Pydantic structured response validation.
- Source citations with document and page metadata.
- Insufficient-evidence handling.

### Delivered Data Models

- KnowledgeDocument
- KnowledgeChunk

The applied migration:

`5824a4739fa3` — Add knowledge base tables.

### Retrieval Architecture

```text
Knowledge Document
       |
       v
Text Extraction
       |
       v
Token-based Chunking
       |
       v
Embedding Generation
       |
       v
PostgreSQL + Qdrant
       |
       v
     Query
       |
       +-------------------+
       |                   |
       v                   v
 Semantic Retrieval    BM25 Retrieval
       |                   |
       +---------+---------+
                 |
                 v
       Reciprocal Rank Fusion
                 |
                 v
          Ollama LLM
                 |
                 v
       Grounded Answer
                 |
                 v
       Source Citations
```

### Delivered Frontend Capabilities

- Knowledge Base page.
- Document upload and listing.
- Document indexing status.
- Knowledge Assistant interface.
- Question submission.
- Generated answer display.
- Source citations.
- Loading, error and insufficient-evidence states.

### Verification Performed

- Knowledge database migration applied and verified.
- PDF extraction and page-aware chunking tested.
- Embedding generation tested.
- Qdrant collection creation and vector indexing verified.
- Semantic retrieval tested.
- BM25 retrieval tested.
- Hybrid retrieval and RRF ranking tested.
- RAG generation tested with synthetic documents.
- Citation metadata tested.
- Insufficient-evidence response tested.
- Frontend manually exercised.

### Synthetic Test Documents

- `EduFinAssist_Sample_Student_Profile.pdf`
- `EduFinAssist_Knowledge_Test_Policy_2026.pdf`

The second document contains fictional Northstar Institute admission, tuition and scholarship information.

### Acceptance Decision

**Accepted for MVP development and integration. Not production-ready.**

The implementation demonstrates a working document ingestion, hybrid retrieval and evidence-grounded generation pipeline.

### Feature 2 Improvement Backlog

| Item | Priority | Notes |
|---|---|---|
| Retrieval evaluation dataset | High | Evaluate relevance and recall |
| Citation precision evaluation | High | Verify citations support claims |
| Prompt-injection testing | High | Treat source documents as untrusted |
| PostgreSQL/Qdrant recovery | High | Handle partial failures and reindexing |
| Background ingestion processing | Medium | Avoid long synchronous requests |
| Bounded generation retries | Medium | Recover from invalid model output |
| BM25 optimization | Medium | Avoid rebuilding the corpus per request |
| Structured response formats | Medium | Tables, bullets and summaries |
| Conversational follow-up context | Medium | Transform and elaborate on previous answers |
| Observability | Medium | Track retrieval and generation failures safely |

These improvements are deferred to the project-wide enhancement and hardening phase unless a defect blocks subsequent features.

---

## 8. Feature 3 — University Intelligence

**Branch:** `feature/03-university-intelligence`  
**Status:** Backend implementation and manual API verification completed; final cleanup, automated coverage, frontend and Git delivery pending.

### Objective

Build a university intelligence module that allows education counsellors to discover universities, explore programmes, understand admission requirements and evaluate student eligibility using structured and traceable information.

### Delivered Backend Capabilities

**1. University Catalogue**

- University creation and retrieval.
- University name, country, city and website information.
- Active/inactive status.
- Programme catalogue associated with universities.

**2. Programme Catalogue**

- Programme creation and retrieval.
- Degree level.
- Field of study.
- Duration.
- Tuition fee and currency.
- Study mode.
- University relationship.

**3. Admission Requirement Groups**

- Requirement groups associated with programmes.
- Requirement categories.
- Alternative groups within a category.
- Active status and policy validity information.
- Source URL and last verification metadata.

**4. Admission Requirements**

- Academic qualification requirements.
- Minimum academic score and grading scale.
- Language test requirements.
- Overall and section-level language score requirements.
- Structured requirement types.

**5. Student Academic and Language Records**

- Student academic record model.
- Student language test model.
- Academic score and maximum-score validation.
- Language test score format support.
- IELTS and TOEFL format validation.

**6. Deterministic Eligibility Engine**

- Evaluates structured student records against programme requirements.
- Supports AND logic within a requirement group.
- Supports OR logic between alternative groups in a category.
- Requires all applicable requirement categories to be satisfied.
- Identifies missing, unverified or unsupported information.
- Returns explainable status and reasons.
- Does not use an LLM to decide admissions eligibility.

**7. University Programme Matching**

- Matches a student against active programmes.
- Evaluates eligibility for each candidate programme.
- Returns ranked results with nested eligibility details.
- Supports country, degree level and field-of-study filters.
- Supports maximum tuition fee filtering with an explicit currency.
- Rejects a maximum tuition filter without a currency.

### Implemented API Areas

University catalogue:

- `POST /api/v1/universities`
- `GET /api/v1/universities`
- Programme and requirement-group/requirement CRUD endpoints under the university catalogue router.

Eligibility:

- `GET /api/v1/students/{student_id}/programmes/{programme_id}/eligibility`

Matching:

- `GET /api/v1/students/{student_id}/programme-matches`

The current OpenAPI document is the source of truth for the exact catalogue sub-route contracts.

### Delivered Data Models

- University
- Programme
- AdmissionRequirementGroup
- AdmissionRequirement
- StudentAcademicRecord
- StudentLanguageTest

The models are registered through the application model package.

### Database Migrations

Feature 3 database changes include:

- `a7961d7dc46c` — Add university intelligence catalogue.
- `bd811165f8da` — Add language test score format.
- `d70c6c15bb32` — Add student academic and language records.

These migrations were generated during Feature 3 development. Verify the current database migration head before merging.

### Eligibility Evaluation Rules

The evaluator uses deterministic Python logic.

- Requirements inside one group use AND logic.
- Alternative groups within the same category use OR logic.
- Different requirement categories use AND logic.
- Unverified student records produce `needs_review`.
- Unsupported requirement types produce `needs_review`.
- Policy groups without a source URL or verification timestamp produce `needs_review`.
- Expired or invalid policy groups require review.
- Academic grading scales are not automatically converted.
- Language tests must match the configured test type and score format.
- Overall and configured section-level language minimums are evaluated.

The evaluator distinguishes confirmed eligibility from cases requiring human review. It does not guarantee admission.

### Seed Dataset

Seed script:

`backend/scripts/seed_university_catalogue.py`

The script creates or reuses synthetic university catalogue data.

**Verified seed result:**

| Entity | Count |
|---|---:|
| Universities | 3 |
| Programmes | 6 |
| Requirement groups | 17 |
| Admission requirements | 17 |

Seed universities:

| University | Country | Programmes |
|---|---|---|
| University of Example | Germany | MSc Computer Science, MSc Data Science |
| University of Toronto (Demo) | Canada | MSc Computer Science, MSc Data Science |
| University of Manchester (Demo) | United Kingdom | MSc Advanced Computer Science, MSc Data Science |

The seed data contains illustrative programme and admission requirements. It must not be presented as verified real-world university policy.

### Seed Idempotency Verification

First execution created the missing records and reused existing records.

Second execution reported:

- New universities: 0
- New programmes: 0
- New requirement groups: 0
- New requirements: 0

Existing matching records were reused.

This confirms the seed script's idempotency for the tested dataset.

### Manual API Verification

The following operations were manually tested:

- University creation and retrieval.
- Programme creation and retrieval.
- Requirement-group creation and retrieval.
- Admission-requirement creation and retrieval.
- Student-specific programme eligibility.
- Programme matching without filters.
- Country filters.
- Field-of-study filters.
- Degree-level filtering.
- Tuition filtering with currency validation.

### Matching Filter Test Results

| Test | Filter | Result |
|---|---|---:|
| 1 | No filters | 6 matches |
| 2 | Germany | 2 matches |
| 3 | Canada | 2 matches |
| 4 | United Kingdom | 2 matches |
| 5 | Computer Science | 3 matches |
| 6 | Data Science | 3 matches |
| 7 | Germany + master's | 2 matches |
| 8 | Maximum tuition 20,000 EUR | 2 matches |
| 9 | Maximum tuition 20,000 CAD | 0 matches |
| 10 | Maximum tuition without currency | HTTP 422 as expected |

The missing-currency validation returned:

`tuition_currency is required when max_tuition_fee is provided.`

All 10 manual filter scenarios passed.

### Eligibility Verification

A student/programme eligibility request returned `needs_review`.

The response correctly identified that:

- A matching academic record existed but required verification.
- The admission requirement group required policy source verification.
- The programme and university details were included in the response.

This is expected because the test student's academic record was unverified and the sample policy group did not have the required source URL and verification timestamp.

### Schema Verification

The standalone Feature 3 schema validation script passed:

- Academic score cannot exceed maximum.
- Valid IELTS record accepted.
- New TOEFL format accepted.
- Legacy TOEFL format accepted.
- Incorrect TOEFL format rejected.

All five schema checks passed.

The script was executed as:

`python test_feature3_schemas.py`

At the time of this update, it was still located at the backend root. Integrating it into pytest collection remains pending.

### Automated Test Verification

The latest backend test run reported:

```text
collected 2 items

tests/test_health.py::test_health_check PASSED
tests/test_health.py::test_root_endpoint PASSED

2 passed in 6.91s
```

Important: these two automatically collected tests cover the health and root endpoints. They do not establish comprehensive automated coverage for Feature 3's catalogue, eligibility or matching services.

### Acceptance Assessment

**Feature 3 backend functionality has passed the recorded manual API and schema checks. Final acceptance is pending.**

Remaining work:

- Remove temporary debug output from the RAG service.
- Integrate schema tests into pytest.
- Add automated tests for Feature 3 business logic and API paths.
- Complete frontend implementation.
- Review migration and Git diffs.
- Run final acceptance checks.
- Commit, push and create the Feature 3 PR.

### Feature 3 Known Limitations

| Item | Current limitation | Follow-up |
|---|---|---|
| Policy verification | Demo policies lack source URL and verification date | Add verified source data |
| Academic verification | Demo student record is unverified | Add counsellor verification workflow |
| Grading conversion | Different grading scales are not automatically converted | Add validated conversion rules if required |
| Work experience | Structured work-experience evaluation is not implemented | Add data model and requirement evaluator |
| Language validity | Test expiry and validity rules are not comprehensive | Add configurable validity rules |
| Qualification matching | Qualification alias matching is basic | Improve normalization and equivalence rules |
| Matching performance | Student records may be queried repeatedly per programme | Batch-load records |
| Matching pagination | No pagination currently | Add pagination when catalogue grows |
| Ranking | Rank is deterministic ordering, not a probability or compatibility score | Add explainable scoring only if justified |
| Automated coverage | Feature 3 business logic lacks comprehensive pytest coverage | Add service and API tests |
| Frontend | Feature 3 UI is pending | Implement university discovery and matching views |

### Architecture Principles

- PostgreSQL stores structured university and programme information.
- Deterministic Python services evaluate eligibility.
- Preserve source information and update timestamps.
- Do not fabricate missing admission requirements or fee information.
- Human counsellor review remains part of the workflow.
- AI may explain matching results but must not independently determine eligibility.
- Ranking must not be represented as an admission probability.

---

## 9. Feature 4–8 Roadmap

### Feature 4 — Scholarship Intelligence

- Scholarship catalogue.
- Scholarship eligibility criteria.
- Academic and financial requirements.
- Scholarship deadlines.
- Deterministic eligibility evaluation.
- Missing information handling.
- Student-specific scholarship matching.

### Feature 5 — Financial Intelligence

- Lender profiles.
- Education loan products.
- Interest rate and repayment information.
- Eligibility criteria.
- Collateral and co-applicant requirements.
- Loan comparison.
- Source-backed financial assessments.

### Feature 6 — LangGraph Agentic Workflow Orchestration

- Coordinate existing feature services.
- Build student assessment workflows.
- Introduce conditional routing.
- Handle retries and partial failures.
- Preserve human review checkpoints.
- Avoid duplicating business logic inside graph nodes.

### Feature 7 — Counsellor Dashboard

- Student overview.
- University matches.
- Scholarship matches.
- Financial assessments.
- Knowledge assistant integration.
- Workflow status and next actions.

### Feature 8 — Testing, Safety, Observability & Delivery

- Integrated automated testing.
- Security and authorization.
- AI evaluation.
- Retrieval and citation evaluation.
- Logging and monitoring.
- Error handling and recovery.
- Docker and deployment documentation.
- Final demo and project documentation.

---

## 10. Git Workflow and Branch Plan

Branches:

- `main`
- `develop`
- `feature/01-student-document-processing`
- `feature/02-hybrid-rag`
- `feature/03-university-intelligence`
- `feature/04-scholarship-intelligence`
- `feature/05-financial-intelligence`
- `feature/06-agentic-orchestration`
- `feature/07-counsellor-dashboard`
- `feature/08-testing-and-delivery`

### Current Branch Status

- Feature 1 branch created.
- Feature 2 branch created and PR submitted.
- Feature 2 merge status remains unconfirmed.
- Feature 3 branch created from `develop`.
- Feature 3 is the current working branch.
- Feature 3 commit and PR are pending.

### Git Rules

- `main`: stable release branch.
- `develop`: integration branch.
- Create feature branches from the latest `develop`.
- Each feature should contain its complete vertical slice.
- Run acceptance checks before creating a PR.
- Merge feature branches into `develop` after review.
- Promote `develop` to `main` when the integrated MVP is stable.

Do not assume a PR is merged until the merge is confirmed.

---

## 11. Quality and Verification Checklist

### Before Merging Each Feature

- [ ] Check Git status.
- [ ] Ensure no local secrets or generated files are staged.
- [ ] Verify `.env` and local storage are ignored.
- [ ] Run backend tests.
- [ ] Run frontend production build.
- [ ] Run frontend lint.
- [ ] Verify migrations.
- [ ] Complete the feature's manual acceptance journey.
- [ ] Review changed files.
- [ ] Commit and push the feature branch.
- [ ] Create and review the PR.
- [ ] Merge into `develop` after approval.

### Feature 3 Specific Final Checks

- [x] University and programme catalogue CRUD manually tested.
- [x] Requirement groups and admission requirements manually tested.
- [x] Eligibility endpoint manually tested.
- [x] Matching endpoint manually tested.
- [x] Country, degree and field filters tested.
- [x] Tuition currency validation tested.
- [x] Seed dataset creation tested.
- [x] Seed idempotency tested.
- [x] Five schema validation checks passed.
- [x] Existing backend health/root tests passed.
- [ ] Move schema tests into pytest collection.
- [ ] Add automated eligibility and matching service tests.
- [ ] Add automated catalogue API tests.
- [ ] Remove temporary debug prints from `knowledge_qa.py`.
- [ ] Complete Feature 3 frontend.
- [ ] Review migrations and migration head.
- [ ] Review complete staged diff.
- [ ] Commit and push Feature 3.
- [ ] Create Feature 3 PR.

### Before Production

- [ ] Authentication and authorization.
- [ ] Secure document storage.
- [ ] Upload validation.
- [ ] Audit history.
- [ ] PII-safe logging.
- [ ] Background processing.
- [ ] Source-grounded AI extraction.
- [ ] RAG retrieval and citation evaluation.
- [ ] Recovery from partial database/vector-store failures.
- [ ] Dependency and security review.

### Whole-Project Delivery

- [ ] Fresh clone startup instructions verified.
- [ ] Environment variables documented in `.env.example`.
- [ ] Migrations work from a clean database.
- [ ] Unit and API integration tests pass.
- [ ] RAG citations and insufficient-evidence behavior tested.
- [ ] University matching tested.
- [ ] Scholarship eligibility tested.
- [ ] Financial calculations tested.
- [ ] LangGraph routing, retries and partial failures tested.
- [ ] No secrets or real student records committed.
- [ ] README and architecture documentation updated.
- [ ] Screenshots and demos use synthetic data.
- [ ] Resume claims match implemented and verified behavior.

---

## 12. Bugs, Risks and Known Limitations

| ID | Issue | Priority | Status |
|---|---|---|---|
| F1-AI-01 | AI extraction returned values inconsistent with source | High | Known; accuracy backlog |
| F1-UI-01 | 30-second Axios timeout caused misleading failure | Medium | Mitigated with five-minute extraction timeout |
| F1-SEC-01 | Upload validation and storage hardening | High | Backlog |
| F1-AUTH-01 | Authentication and authorization not implemented | High | Backlog |
| F1-JOB-01 | Long extraction uses synchronous request pattern | Medium | Background processing planned |
| F2-RAG-01 | Retrieval quality not comprehensively evaluated | High | Backlog |
| F2-RAG-02 | Citation precision requires broader evaluation | High | Backlog |
| F2-RAG-03 | Conversational follow-up context not implemented | Medium | Deferred |
| F2-RAG-04 | Table and structured presentation formats not implemented | Medium | Deferred |
| F2-RAG-05 | PostgreSQL and Qdrant writes are not atomic | High | Recovery backlog |
| F2-RAG-06 | BM25 corpus rebuilt per request | Medium | Optimization backlog |
| F2-DEBUG-01 | Temporary raw Ollama response debug prints remain in `knowledge_qa.py` | Medium | Cleanup pending |
| F3-TEST-01 | Feature 3 automated business-logic coverage is incomplete | High | Pending |
| F3-POLICY-01 | Demo policies lack verification metadata | High | Expected for synthetic data; real policy verification needed |
| F3-MATCH-01 | Matching service repeats student record queries per programme | Medium | Optimization backlog |
| F3-MATCH-02 | Matching endpoint has no pagination | Medium | Enhancement backlog |
| F3-FRONTEND-01 | University discovery and matching frontend not implemented | Medium | Pending |

---

## 13. Important Product Safety Rules

- AI extraction is not proof of document authenticity.
- Model-reported confidence is not calibrated probability unless evaluated.
- Syntactically valid JSON is not necessarily factually correct.
- Preserve original extraction, human corrections and approval history.
- Never silently replace source values with model guesses.
- Deterministic code should evaluate structured university, scholarship and loan criteria.
- RAG answers must cite actual retrieved evidence and disclose insufficient evidence.
- Retrieved documents must be treated as untrusted input.
- University matching is not an admission guarantee.
- Scholarship matching is not an award guarantee.
- Financial comparisons are not loan approvals.
- Human and institutional authorities retain final decision-making responsibility.

---

## 14. Session Log

### Planning and Foundation — 2026-12-19 onward

- Defined EduFin Assist purpose and target workflow.
- Defined eight-feature roadmap.
- Selected modular monolith architecture.
- Configured Docker Compose infrastructure.
- Created FastAPI foundation and Alembic setup.
- Verified database connectivity and migrations.

### Feature 1 Development — 2026-12-20 to 2026-12-22

- Implemented student and document models.
- Implemented document extraction and AI integration.
- Built human review and correction workflow.
- Built React frontend for student management.
- Tested the end-to-end student/document workflow.
- Investigated AI extraction accuracy issues.
- Mitigated frontend timeout issue.
- Accepted Feature 1 for MVP.

### Feature 2 Development — 2026-12-22 to 2026-12-23

- Implemented knowledge document ingestion.
- Added PDF/DOCX extraction and chunking.
- Integrated Sentence Transformers.
- Integrated Qdrant vector storage.
- Implemented semantic retrieval and BM25.
- Implemented hybrid retrieval with RRF.
- Integrated Ollama-based answer generation.
- Added citation construction and insufficient-evidence handling.
- Built Knowledge Base and Knowledge Assistant frontend pages.
- Tested ingestion, retrieval and answer generation.
- Created Feature 2 PR.
- Merge status remains unconfirmed.

### Feature 3 Development — 2026-12-23 to 2026-12-29

- Created `feature/03-university-intelligence` from `develop`.
- Implemented university and programme catalogue models.
- Implemented admission requirement groups and requirements.
- Implemented student academic and language test records.
- Created and generated three Feature 3 database migrations.
- Implemented catalogue schemas, services and API routes.
- Implemented deterministic eligibility evaluation.
- Implemented student-specific programme matching.
- Added country, degree, field and tuition filters.
- Added tuition currency validation.
- Created an idempotent university catalogue seed script.
- Seeded three synthetic universities and six programmes.
- Verified seed idempotency.
- Manually tested catalogue CRUD operations.
- Manually tested eligibility evaluation.
- Manually tested matching and all ten filter scenarios.
- Executed five standalone schema validation checks successfully.
- Ran backend pytest: two health/root tests passed.
- Identified temporary debug prints in the existing RAG service.
- Identified progress tracker formatting and final Git review as remaining cleanup.

### Next Action

Complete Feature 3 cleanup and automated test integration, then implement the frontend and finish Git delivery.

---

## 15. Session Entry Template

```text
Date:
Feature:
Time spent:

Implemented:
-

Files changed:
-

Commands / tests run:
-

Verification evidence:
-

Issues / decisions:
-

Next action:
-
```