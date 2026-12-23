# EduFin Assist --- Project Progress Tracker

**Last updated:** 2026-12-22\
**Project phase:** MVP implementation\
**Current feature:** Feature 1 --- Student Profiles & Intelligent
Document Processing\
**Feature 1 status:** MVP accepted; production hardening remains\
**Next feature branch:** `feature/02-hybrid-rag`

> This tracker distinguishes verified implementation from planned
> architecture. Items marked implemented or tested reflect the
> development history reported during the project sessions. Re-run the
> listed checks before release; this document is not a substitute for
> the current repository state or CI results.

------------------------------------------------------------------------

## 1. Current project status

EduFin Assist has moved beyond initial setup. The foundation and the
first end-to-end feature have been implemented and manually exercised.

  -----------------------------------------------------------------------
  Area                    Current status          Notes
  ----------------------- ----------------------- -----------------------
  Product definition and  Complete                Product purpose, users,
  MVP scope                                       workflows and eight
                                                  features defined

  Git/repository          Set up                  `main`, `develop`, and
  foundation                                      Feature 1 branch
                                                  created

  Local infrastructure    Implemented and run     PostgreSQL, Redis and
                                                  Qdrant via Docker
                                                  Compose

  Backend foundation      Implemented             FastAPI, settings,
                                                  async SQLAlchemy
                                                  session, Alembic

  Feature 1 backend       MVP implemented         Student, document,
                                                  extraction and review
                                                  flow

  Feature 1 frontend      MVP implemented         React + JavaScript +
                                                  Vite counsellor UI

  Feature 1 manual        Passed with known       Student → upload →
  end-to-end test         AI-quality limitation   parse → AI extract →
                                                  review

  Feature 1 automated     Reported passing during Re-run before merge and
  tests                   development             preserve exact test
                                                  output

  Hybrid RAG              Not started             Next feature

  University intelligence Not started             Depends on student
                                                  profile and reference
                                                  data

  Scholarship             Not started             Deterministic criteria
  intelligence                                    evaluation planned

  Financial intelligence  Not started             Source-backed lender
                                                  comparison planned

  LangGraph orchestration Not started             Planned after core
                                                  capabilities exist

  Final integrated        Not started             Cross-feature quality
  testing and delivery                            and documentation
  -----------------------------------------------------------------------

### Current next actions

1.  Finish the Feature 1 commit and push from
    `feature/01-student-document-processing`.
2.  Review `git status`, run backend tests, and verify the frontend
    build.
3.  Merge Feature 1 into `develop` only after the branch is pushed and
    reviewed.
4.  Create `feature/02-hybrid-rag` from the updated `develop`.
5.  Keep Feature 1 hardening items in the backlog; do not let them block
    Feature 2 unless a defect prevents the next feature from using
    student/document data safely.

------------------------------------------------------------------------

## 2. Product decisions

-   Build an independent portfolio project inspired by common
    education-finance operations. Do not reproduce employer-confidential
    systems, workflows, data, or implementation details.
-   The primary user is an education counsellor/advisor who needs a
    consolidated, explainable view of a student's profile, documents,
    opportunities and financing options.
-   Students are the subjects of the records and may eventually use a
    limited self-service experience; the current MVP is
    counsellor-facing.
-   Use synthetic or appropriately licensed sample data only.
-   Keep human review for uncertain or consequential information.
-   The application supports decisions; it does not make authoritative
    admissions, scholarship-award, or loan-approval decisions.
-   Never present model-generated values as verified facts without
    source evidence and review.
-   Missing information must remain explicitly unknown; do not infer or
    fabricate values to fill gaps.

------------------------------------------------------------------------

## 3. Architectural decisions and stack

### Architecture

**Selected approach: modular monolith.**

One FastAPI backend with clearly separated business modules and an AI
subsystem, plus one React frontend. Avoid microservices for the MVP.

Responsibilities: - API/router layer: HTTP contracts, request
validation, dependency injection and status codes. - Service layer: use
cases and business workflow coordination. - Persistence layer:
SQLAlchemy models, async sessions and PostgreSQL. - Schema layer:
Pydantic request/response and extraction validation. - AI subsystem:
document parsing/extraction, model client, embeddings, retrieval and
later LangGraph. - Frontend: feature-oriented pages, reusable UI, API
services and server-state management.

### Confirmed technology choices

  -----------------------------------------------------------------------
  Area                    Decision                Current notes
  ----------------------- ----------------------- -----------------------
  Runtime                 Python 3.12             Backend virtual
                                                  environment was
                                                  verified on Python
                                                  3.12.15

  Backend API             FastAPI                 Implemented

  Validation/settings     Pydantic v2,            Implemented
                          pydantic-settings       

  ORM                     SQLAlchemy 2.x async    Implemented

  Migrations              Alembic                 Initialized; migration
                                                  applied

  Relational database     PostgreSQL              Source of truth;
                                                  running in Docker

  Cache/coordination      Redis                   Running in Docker; use
                                                  only where justified

  Vector database         Qdrant                  Running in Docker;
                                                  planned for Feature 2

  Frontend                React + JavaScript +    JavaScript explicitly
                          Vite                    selected; do not switch
                                                  to TypeScript

  Styling                 Tailwind CSS            Configured for frontend

  Routing                 React Router            Selected/used

  Server state            TanStack Query          Selected/used

  HTTP client             Axios                   Selected/used

  Forms/validation        React Hook Form + Zod   Installed/selected; use
                                                  where appropriate

  Icons/charts            Lucide React, Recharts  Selected

  Local LLM runtime       Ollama                  Used for local model
                                                  inference; availability
                                                  should be verified on
                                                  each machine

  Local model             Qwen3:4b                Used in the extraction
                                                  test

  Embeddings              Sentence Transformers   Planned for RAG
                          (`all-MiniLM-L6-v2`,    
                          384 dimensions)         

  Keyword retrieval       BM25                    Planned for RAG

  Orchestration           LangGraph               Selected for later
                                                  workflow orchestration

  Document parsing        PyMuPDF, python-docx    Used for initial
                                                  PDF/DOCX path

  OCR                     Tesseract/Pillow or     Deferred until
                          suitable parser         scanned-document
                                                  support is required

  Tests                   pytest, pytest-asyncio, Backend test stack;
                          HTTPX                   reported tests passed

  Infrastructure          Docker Compose          PostgreSQL, Redis and
                                                  Qdrant
  -----------------------------------------------------------------------

### Explicitly deferred / excluded

-   Microservices, Kubernetes, Terraform and Kafka.
-   Multiple competing vector databases (Pinecone, Weaviate, etc.).
-   CrewAI or AutoGen alongside LangGraph.
-   Next.js or a TypeScript migration.
-   Celery until background-job requirements justify it.
-   Advanced cross-encoder reranking, Ragas, Prometheus/Grafana and
    public hosting until core MVP paths work.
-   Cloud LLM dependency for normal local development.

### Environment facts recorded during setup

-   Windows 11 development environment.
-   16 GB RAM, Intel i7 12th Gen, NVIDIA RTX 4050 with 6 GB VRAM.
-   Node.js v24.21.0 and npm 11.19.0 were reported.
-   Docker Desktop was running; Compose services exposed locally:
    -   PostgreSQL: `127.0.0.1:5432`
    -   Redis: `127.0.0.1:6379`
    -   Qdrant: `127.0.0.1:6333-6334`
-   Keep `.env` and local document storage out of Git.

------------------------------------------------------------------------

## 4. Feature progress

  ---------------------------------------------------------------------------------
                     \# Feature          Status           Evidence / decision
  --------------------- ---------------- ---------------- -------------------------
                      1 Student profiles **MVP accepted** Backend, UI and manual
                        & intelligent                     end-to-end flow
                        document                          implemented; known AI
                        processing                        extraction accuracy issue
                                                          and production hardening
                                                          backlog

                      2 Knowledge        Not started      Next branch:
                        ingestion &                       `feature/02-hybrid-rag`
                        hybrid RAG                        

                      3 University       Not started      Structured
                        intelligence                      university/course
                                                          requirements and
                                                          explainable matching

                      4 Scholarship      Not started      Deterministic eligibility
                        intelligence                      and deadline/missing-data
                                                          handling

                      5 Financial        Not started      Source-backed lender
                        intelligence                      policy and loan-product
                                                          comparison

                      6 LangGraph        Not started      Coordinate existing
                        agentic workflow                  services; no duplicate
                        orchestration                     business logic in graph
                                                          nodes

                      7 Counsellor       Partially        Feature 1
                        dashboard        present / future student/document UI
                        expansion        expansion        exists; broader
                                                          assistant, matches and
                                                          assessment views remain

                      8 Testing, safety, In progress      Feature-level tests
                        observability &  later            exist; integrated
                        delivery                          quality, security and
                                                          delivery work remains
  ---------------------------------------------------------------------------------

------------------------------------------------------------------------

## 5. Feature 1 --- implementation record

### Delivered backend capabilities

Student endpoints: - `POST /api/v1/students` - `GET /api/v1/students` -
`GET /api/v1/students/{id}` - `PATCH /api/v1/students/{id}`

Document endpoints: - `POST /api/v1/students/{id}/documents` -
`GET /api/v1/students/{id}/documents` - `GET /api/v1/documents/{id}` -
`POST /api/v1/documents/{id}/process`

AI extraction and review: - `POST /api/v1/documents/{id}/extract` -
`GET /api/v1/documents/{id}/ai-extraction` -
`GET /api/v1/documents/{id}/extraction` -
`POST /api/v1/documents/{id}/review`

The exact request/response schemas and status codes should be checked in
the current OpenAPI document before external API documentation is
published.

### Delivered data models / tables

The applied database migration was verified to create: - `students` -
`documents` - `extraction_results` - `document_reviews` -
`alembic_version`

The implementation separates the original AI extraction result from
human review/correction records. Preserve that separation; corrections
should not silently overwrite the original model output.

### Document lifecycle

The implemented status flow includes:
`UPLOADED → PROCESSING → PARSED → EXTRACTED → REVIEW_REQUIRED → APPROVED / REJECTED / CORRECTED`

`FAILED` is also represented for processing failures. Confirm exact enum
spelling and transition guards in code before changing status contracts.

### Delivered frontend capabilities

React + JavaScript + Vite UI includes: - Dashboard using student API
data. - Student list and create flow. - Student detail/profile view. -
PDF/DOCX upload. - Document list and status display. - Text extraction
action. - AI extraction action and result display. - Human review
actions for approval, rejection and correction.

The dashboard uses real student data. Some aggregate cards were
intentionally left as placeholders rather than displaying invented
metrics.

### Feature 1 manual test journey

1.  Open dashboard and verify student list/count data.
2.  Create a student.
3.  Open the student's profile.
4.  Upload a synthetic PDF or DOCX.
5.  Run document text parsing.
6.  Run local AI extraction through Ollama.
7.  Inspect structured fields, missing fields and inconsistencies.
8.  Submit a human review/correction.
9.  Refresh and verify that the persisted result/review remains
    available.

A synthetic sample profile for Aarav Mehta was used for testing. One
extraction displayed unrelated values (for example, John Doe) rather
than the source profile values. This is recorded as an AI
accuracy/grounding issue, not as acceptable output. The pipeline's
technical success does not prove extracted facts are correct.

### Extraction timeout issue and resolution

-   The frontend Axios client originally used a global 30-second
    timeout.
-   Local Qwen3:4b extraction took longer than 30 seconds; the browser
    request was cancelled while backend processing continued.
-   The UI showed a misleading failure even though the backend later
    persisted the result.
-   The extraction request was changed to use a longer request-specific
    timeout (five minutes) while keeping the global timeout for ordinary
    API calls.
-   After refresh, the saved extraction and review action appeared.
-   This is an MVP mitigation, not the preferred long-term architecture.

### Feature 1 acceptance decision

**Accepted for MVP development and integration. Not production-ready.**

Why accepted: - Student CRUD and document upload paths are
implemented. - PDF/DOCX text parsing works in the tested path. - AI
produces structured output and validation feedback. - Missing
fields/inconsistencies are surfaced. - Human review and corrections are
available. - The frontend is connected to persisted backend data. - The
primary journey was manually exercised; backend tests were reported
passing.

Acceptance caveat: - A model can return structurally valid but factually
incorrect values. The Aarav Mehta / John Doe mismatch remains a known
issue. Do not treat AI output as verified student data until
source-grounding checks and human review are complete.

------------------------------------------------------------------------

## 6. Feature 1 backlog

### Before production / before handling real student data

  -----------------------------------------------------------------------
  Item                    Priority                Reason
  ----------------------- ----------------------- -----------------------
  Enforce file size       High                    Frontend extension
  limits and allowlisted                          checks are not a
  file types on backend                           security boundary

  Validate file           High                    MIME/extension alone
  signatures/content and                          can be spoofed
  parser compatibility                            

  Secure local storage    High                    Protect uploaded files
  paths and prevent path                          
  traversal                                       

  Add authentication and  High                    Current demo review
  reviewer authorization                          identity is not real
                                                  access control

  Avoid exposing          High                    Student data privacy
  sensitive document text                         
  in logs/errors                                  

  Add audit trail for     High                    Traceability of human
  review/correction                               changes
  actions                                         

  Validate corrected      High                    Prevent malformed or
  values and field                                unauthorized updates
  permissions                                     
  -----------------------------------------------------------------------

### Accuracy and reliability backlog

  -----------------------------------------------------------------------
  Item                    Priority                Notes
  ----------------------- ----------------------- -----------------------
  Investigate             High                    Compare parser text,
  hallucinated/wrong                              exact prompt input and
  extracted values                                raw model output

  Add source-grounding    High                    Each field should be
  checks for extracted                            traceable to source
  fields                                          text/page where
                                                  feasible

  Add confidence          High                    Confidence must be
  semantics and avoid                             explained and not
  treating model                                  overstated
  confidence as                                   
  calibrated probability                          

  Add representative      Medium                  Measure field-level
  evaluation dataset and                          precision/recall and
  extraction metrics                              missing-field detection

  Improve prompt          Medium                  Model must not fill
  constraints and                                 absent values from
  unknown/null handling                           prior knowledge

  Add retry/idempotency   Medium                  Avoid repeated or
  and                                             concurrent extraction
  duplicate-processing                            races
  protection                                      

  Add proper asynchronous Medium                  Avoid keeping HTTP
  background processing                           connection open for
  and status polling                              long LLM work

  Improve parser/model    Medium                  Clear failure state and
  error handling and                              recoverability
  bounded retries                                 

  Add scanned PDF/OCR     Medium / conditional    Only if target
  support                                         documents require it

  Add document            Medium                  Original feature scope;
  deduplication and                               not fully verified as
  expired/duplicate                               implemented
  detection                                       
  -----------------------------------------------------------------------

### Current MVP boundary

Do not block Feature 2 on optional OCR, advanced extraction evaluation,
Celery, production authentication, or public deployment. Do block any
use of extracted fields as authoritative data without human review and
evidence.

------------------------------------------------------------------------

## 7. Day-by-day / session log

### Planning and foundation --- 2026-12-19 onward

-   Defined EduFin Assist purpose, target workflow, eight-feature
    roadmap and time-boxed MVP.
-   Selected modular monolith and local-first AI direction.
-   Created project repository and initial docs.
-   Created `main`, `develop`, and Feature 1 branch workflow.
-   Configured Docker Compose services for PostgreSQL, Redis and Qdrant.
-   Created FastAPI application, settings, async database session and
    Alembic setup.
-   Applied migration and verified database tables.

### Feature 1 development --- 2026-12-20 to 2026-12-22

-   Implemented student/document/extraction/review models and APIs.
-   Implemented PDF/DOCX parsing and local Ollama extraction
    integration.
-   Added structured Pydantic validation and missing-field/inconsistency
    reporting.
-   Built React + JavaScript + Vite frontend for dashboard, students and
    document review.
-   Integrated frontend API services and TanStack Query.
-   Ran manual end-to-end tests with synthetic student document.
-   Investigated misleading frontend timeout; applied request-specific
    timeout mitigation.
-   Accepted Feature 1 for MVP with known AI accuracy and
    production-hardening backlog.

### Session entry template

``` text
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

------------------------------------------------------------------------

## 8. Git workflow and branch plan

-   `main`: stable release branch.
-   `develop`: integration branch.
-   `feature/01-student-document-processing`
-   `feature/02-hybrid-rag`
-   `feature/03-university-intelligence`
-   `feature/04-scholarship-intelligence`
-   `feature/05-financial-intelligence`
-   `feature/06-agentic-orchestration`
-   `feature/07-counsellor-dashboard`
-   `feature/08-testing-and-delivery`

Each feature branch should contain its complete vertical slice:
migrations/models, backend services/APIs, frontend integration, tests
and documentation as applicable.

Merge feature branches into `develop` after acceptance checks. Promote
`develop` to `main` when the integrated MVP is stable. Create each new
feature branch from the latest `develop`.

------------------------------------------------------------------------

## 9. Quality and verification checklist

### Before merging Feature 1

-   [ ] Check `git status` and ensure no accidental files or local
    secrets are staged.
-   [ ] Confirm `.env`, uploaded storage and `node_modules` are ignored.
-   [ ] Run backend test suite and record exact command/result.
-   [ ] Run frontend production build.
-   [ ] Verify migrations and current database schema.
-   [ ] Complete one clean end-to-end student/document/review journey.
-   [ ] Confirm extraction timeout mitigation is present.
-   [ ] Document known wrong-value extraction limitation.
-   [ ] Commit and push feature branch.
-   [ ] Merge into `develop` after review.

### Before production

-   [ ] Upload size/type/signature validation.
-   [ ] Authentication, authorization and reviewer identity.
-   [ ] Private storage and access controls.
-   [ ] Audit history and correction validation.
-   [ ] Source-grounded extraction verification.
-   [ ] Background job/status architecture.
-   [ ] Logging and error responses reviewed for PII leakage.
-   [ ] Security and dependency review.

### Whole-project delivery

-   [ ] Fresh clone startup instructions verified.
-   [ ] All environment variables documented in `.env.example`.
-   [ ] All migrations work from a clean database.
-   [ ] Unit and API integration tests pass.
-   [ ] RAG citations and insufficient-evidence behavior tested.
-   [ ] Deterministic matching and financial calculations tested.
-   [ ] LangGraph routing, retries and partial failures tested.
-   [ ] No secrets, employer data or real student records committed.
-   [ ] README, architecture, schema and limitations documented.
-   [ ] Screenshots and demo use synthetic data.
-   [ ] Resume claims match implemented and verified behavior.

------------------------------------------------------------------------

## 10. Next feature --- Feature 2: Knowledge Ingestion & Hybrid RAG

**Branch:** `feature/02-hybrid-rag`

Planned scope: 1. Ingest trusted knowledge documents (initially
PDF/DOCX/text as appropriate). 2. Extract text and preserve source, page
and version metadata. 3. Chunk documents with overlap and stable chunk
identifiers. 4. Generate embeddings with Sentence Transformers. 5. Store
vectors and metadata in Qdrant. 6. Implement BM25 keyword retrieval. 7.
Combine vector and keyword rankings using Reciprocal Rank Fusion (RRF).
8. Optionally add reranking only if retrieval quality benefits. 9.
Generate answers from retrieved evidence only. 10. Return citations that
resolve to actual source documents/chunks/pages. 11. Return an explicit
insufficient-evidence response when retrieval is weak. 12. Test
relevance, citation correctness, document updates and deletion.

Feature 2 must not turn the system into an unconstrained chatbot. It
should provide grounded answers from the ingested knowledge base.

------------------------------------------------------------------------

## 11. Bugs, risks and known limitations

  -------------------------------------------------------------------------------------
  ID                Issue / limitation             Priority          Status
  ----------------- ------------------------------ ----------------- ------------------
  F1-AI-01          AI returned values             High              Known; investigate
                    inconsistent with synthetic                      in accuracy
                    source profile                                   backlog

  F1-UI-01          30-second Axios timeout caused Medium            Mitigated with
                    false frontend failure while                     request-specific
                    backend continued                                five-minute
                                                                     timeout

  F1-SEC-01         Upload validation/storage      High              Backlog
                    hardening not fully verified                     

  F1-AUTH-01        Demo review identity;          High              Backlog
                    authentication/authorization                     
                    not implemented                                  

  F1-JOB-01         Long extraction uses           Medium            Backlog;
                    synchronous request pattern                      background
                                                                     processing planned
  -------------------------------------------------------------------------------------

------------------------------------------------------------------------

## 12. Important product safety rules

-   AI extraction is not proof of document authenticity.
-   Model-reported confidence is not a calibrated probability unless
    evaluated.
-   A syntactically valid JSON object is not necessarily factually
    correct.
-   Keep raw extraction, human corrections and approval history
    distinguishable.
-   Never silently replace source values with model guesses.
-   Deterministic code should evaluate structured admission, scholarship
    and loan criteria.
-   RAG answers must cite actual retrieved evidence and disclose when
    evidence is insufficient.
-   Human/institutional authorities make admission, scholarship and
    lending decisions.
