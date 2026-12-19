# EduFin Assist --- Development Roadmap

**Project:** EduFin Assist --- Agentic AI-Powered Education & Financial
Services Automation Platform\
**Target timeline:** 8 days\
**Daily effort:** 2--3 hours\
**Delivery target:** A functional, integrated portfolio MVP---not a
production-complete enterprise platform.

------------------------------------------------------------------------

## 1. Product overview

### 1.1 Problem and purpose

Education-finance counsellors work with student profiles, academic
documents, university admission requirements, scholarship criteria, and
lender policies. These sources are often unstructured and require
repetitive manual review.

EduFin Assist is a counsellor-facing application that brings these
activities into one workflow. It uses document processing and AI to
extract and explain information, deterministic rules to evaluate
structured requirements, retrieval-augmented generation (RAG) to answer
questions from source documents, and an agentic workflow to coordinate
the relevant capabilities.

The platform is an independent portfolio project inspired by common
EdTech and FinTech workflows. It must use synthetic or appropriately
licensed sample data and must not contain employer-confidential
information.

### 1.2 Product outcome

A counsellor should be able to create or select a student, upload
relevant documents, review extracted information, discover potentially
suitable universities and scholarships, compare available education-loan
products, ask questions about source policies, and generate a
consolidated assessment for human review.

AI assists with extraction, retrieval, summarization, and workflow
coordination. It does **not** make admission, scholarship-award, or
loan-approval decisions.

### 1.3 Primary user

The initial MVP is designed around a counsellor/admin demo user. Full
multi-tenant enterprise access control and multiple production roles are
outside the eight-day MVP unless time remains.

------------------------------------------------------------------------

## 2. Scope and priorities

### Must-have MVP capabilities

1.  Student profile and document upload.
2.  Document parsing, AI extraction, structured validation, and review
    flags.
3.  Knowledge ingestion and hybrid RAG with evidence citations.
4.  University and scholarship matching using deterministic rules.
5.  Lender/loan product comparison using verified structured data.
6.  LangGraph workflow that coordinates relevant capabilities.
7.  React counsellor dashboard connected to real backend data.
8.  Automated tests for the critical end-to-end paths.

### Stretch goals (only after the core workflow works)

-   Cross-encoder reranking.
-   Celery-based background processing for jobs that genuinely need it.
-   Redis caching where measurements or repeated operations justify it.
-   Prometheus/Grafana dashboards.
-   Advanced RBAC and multi-tenancy.
-   Public deployment of the complete local-LLM stack.

### Explicitly out of scope for the MVP

-   Microservices, Kubernetes, Terraform, Kafka.
-   Multiple competing orchestration frameworks.
-   Multiple vector databases.
-   Autonomous admission, scholarship, or loan decisions.
-   Claims of production-grade security, scale, or accuracy without
    evidence.

------------------------------------------------------------------------

## 3. Technology stack

  -----------------------------------------------------------------------
  Area                    Planned technologies    Purpose
  ----------------------- ----------------------- -----------------------
  Backend API             Python, FastAPI         Application APIs and
                                                  service orchestration

  Validation              Pydantic v2             Request, response, and
                                                  structured AI-output
                                                  validation

  ORM and migrations      SQLAlchemy 2.x async,   Relational persistence
                          Alembic, asyncpg        and schema evolution

  Primary database        PostgreSQL              Source of truth for
                                                  students, documents,
                                                  rules, products, and
                                                  workflows

  Cache/task coordination Redis                   Optional caching and
                                                  coordination

  Background jobs         Celery (conditional)    Offload slow document
                                                  or ingestion jobs if
                                                  needed

  Frontend                React, TypeScript, Vite Counsellor-facing
                                                  application

  UI                      Tailwind CSS, shadcn/ui Reusable interface
                                                  components

  AI orchestration        LangChain, LangGraph    Model integration and
                                                  stateful multi-step
                                                  workflows

  Local inference         Ollama, Qwen model      Local LLM inference
                          candidate               during development

  Embeddings              Hugging Face Sentence   Convert text into
                          Transformers            vectors for semantic
                                                  retrieval

  Vector search           Qdrant                  Store and retrieve
                                                  document vectors

  Keyword search          BM25                    Lexical retrieval
                                                  complementary to vector
                                                  search

  Document processing     Docling, PyMuPDF,       Parse common document
                          python-docx, OpenPyXL,  types and scanned
                          Tesseract/Pillow as     images
                          needed                  

  Testing                 Pytest, pytest-asyncio, Unit and API
                          HTTPX                   integration tests

  Infrastructure          Docker, Docker Compose  Reproducible local
                                                  services

  Code quality            Ruff; Mypy where        Linting and type
                          practical               checking
  -----------------------------------------------------------------------

**Hardware note:** The development machine has Windows 11, 16 GB RAM, an
Intel i7 12th Gen CPU, and an NVIDIA RTX 4050 with 6 GB VRAM. Run Ollama
natively on Windows initially; run PostgreSQL, Redis, and Qdrant in
Docker. Benchmark the selected model before deciding its final role.
Model size alone does not guarantee runtime memory or speed.

------------------------------------------------------------------------

## 4. High-level architecture

Use a **modular monolith**: one FastAPI application with clear business
modules, a separate AI subsystem, and one React frontend. Avoid
microservices for this scope.

``` text
React + TypeScript
       |
       | HTTP API (SSE only if streaming is implemented)
       v
FastAPI application
  |-- API / dependency layer
  |-- Student and document modules
  |-- University and scholarship modules
  |-- Finance module
  |-- Knowledge module
  |-- Assessment/workflow module
  |
  |-- AI subsystem
       |-- Document extraction
       |-- LLM client
       |-- Embeddings
       |-- Hybrid retrieval
       |-- LangGraph orchestration
  |
  |-- SQLAlchemy repositories/services
       |-- PostgreSQL (source of truth)
       |-- Redis (optional cache/coordination)
       |-- Qdrant (vector index)
       |-- Local document storage
```

### Architectural responsibilities

-   **API layer:** HTTP contracts, authentication/dependencies, request
    validation, status codes.
-   **Service layer:** Business use cases and coordination.
-   **Repository/data layer:** Database access and persistence.
-   **Schemas:** Pydantic request/response contracts.
-   **AI layer:** Model clients, prompts, extraction, embeddings,
    retrieval, and graph nodes.
-   **Workers:** Only for genuinely long-running jobs.
-   **Frontend feature modules:** UI, API client, types, and state for
    each business capability.

Keep business rules independent from LLM output. Validate all model
output before persistence or use.

------------------------------------------------------------------------

# 5. Feature development plans

## Feature 1 --- Student profiles and intelligent document processing

### Objective

Create a student record and transform uploaded documents into
structured, reviewable information. The system should identify the
document type, extract relevant fields, validate them, and flag missing
or inconsistent data.

### Why we are creating it

Student assessment begins with information spread across transcripts,
passports, test-score reports, offer letters, financial documents, and
other files. Manual re-entry is repetitive and can introduce errors.
This feature demonstrates practical document AI, API engineering, data
validation, and human review.

### User flow

1.  Counsellor creates or opens a student profile.
2.  Counsellor uploads a supported file.
3.  Backend validates file type and size.
4.  Backend stores the file and its metadata.
5.  A parser extracts text; OCR is used when the document is scanned.
6.  An LLM classifies the document and extracts fields into a defined
    schema.
7.  Pydantic validates the returned structure and deterministic checks
    run.
8.  System stores extracted data and flags missing, conflicting, or
    low-confidence fields.
9.  Counsellor reviews and corrects flagged information.

### Technical implementation

1.  Define SQLAlchemy models for `Student`, `Document`, `ExtractedData`,
    and (if required) `DocumentReview`.
2.  Define Pydantic schemas for upload metadata, document
    classification, extracted fields, and validation results.
3.  Build upload and retrieval endpoints. Enforce file-size/type limits
    and generate safe server-side filenames.
4.  Store files locally for the MVP; store metadata and processing
    status in PostgreSQL.
5.  Add parsers for PDF and DOCX. Add image OCR only after the basic
    text-based path works.
6.  Build a provider-neutral LLM client around Ollama so model details
    do not leak through business services.
7.  Use a structured extraction prompt and validate the result with
    Pydantic.
8.  Add deterministic checks for required fields, date formats,
    duplicate uploads, and obvious inconsistencies.
9.  Persist raw extraction output separately from reviewed/corrected
    values where useful.
10. Expose processing status and review flags to the frontend.
11. Add tests for invalid files, parser failures, malformed model
    output, missing fields, and successful extraction.

### Expected result

A counsellor can upload a sample transcript and see extracted academic
details in the student profile, together with validation status and
fields requiring review.

### Completion criteria

-   Supported files can be uploaded and retrieved safely.
-   Extraction produces schema-valid data or a clear failure/review
    state.
-   Invalid or incomplete model output is not silently accepted.
-   Extracted values and review status are persisted.
-   Critical paths have automated tests.

------------------------------------------------------------------------

## Feature 2 --- Knowledge ingestion and hybrid RAG assistant

### Objective

Answer counsellor questions using university, scholarship, and lender
source documents, with traceable evidence and citations.

### Why we are creating it

A normal LLM may produce plausible but unsupported policy answers.
Retrieval grounds answers in the application's own documents. Combining
semantic and keyword search improves coverage for both natural-language
questions and exact terms such as course names, score thresholds, policy
IDs, and fees.

### User flow

1.  Admin/counsellor adds a policy or reference document.
2.  System parses the document and records its metadata.
3.  Text is split into chunks while retaining source and page metadata.
4.  Embeddings are generated and stored in Qdrant.
5.  Chunks are also made available to a BM25 keyword index.
6.  Counsellor asks a question.
7.  System retrieves semantic and lexical candidates.
8.  Reciprocal Rank Fusion combines the result lists.
9.  Optional reranking selects the most relevant evidence.
10. LLM answers only from the supplied context and returns source
    references.
11. If evidence is insufficient, the assistant says so rather than
    inventing an answer.

### Technical implementation

1.  Define knowledge-document metadata and chunk metadata models in
    PostgreSQL.
2.  Implement ingestion status, source identity, document version, and
    parser error tracking.
3.  Parse and normalize text; preserve page number, source filename, and
    section metadata where available.
4.  Chunk by a measured size with overlap; avoid splitting useful tables
    or headings where possible.
5.  Use a Sentence Transformers embedding model and configure the Qdrant
    collection with the correct vector dimension.
6.  Implement lexical indexing with BM25. Choose an MVP persistence
    strategy (in-memory/rebuilt index or persisted index) and document
    its limitations.
7.  Implement vector and lexical retrieval behind separate interfaces.
8.  Combine rankings with Reciprocal Rank Fusion (RRF).
9.  Add optional cross-encoder reranking only if time and local hardware
    allow.
10. Build a grounded answer prompt requiring citations to retrieved
    chunk metadata.
11. Validate that cited chunk IDs were actually retrieved. Do not accept
    fabricated source references.
12. Add an evidence-sufficiency rule and a no-answer response.
13. Test retrieval relevance, metadata preservation, citation validity,
    and unsupported questions.

### Expected result

A counsellor can ask a question about an ingested policy and receive a
concise answer with source document and page/chunk references.
Unsupported questions receive an explicit limitation.

### Completion criteria

-   Documents can be ingested and searched.
-   Hybrid retrieval returns ranked evidence.
-   Answer citations map to real retrieved chunks.
-   The assistant can abstain when evidence is insufficient.
-   Retrieval and citation tests pass.

------------------------------------------------------------------------

## Feature 3 --- University intelligence and matching

### Objective

Compare a student's academic profile with seeded university/course
requirements and produce explainable potential matches.

### Why we are creating it

Counsellors need to compare requirements across institutions. A
deterministic matching engine is easier to test and explain than asking
an LLM to decide eligibility. AI can summarize the result, but the
underlying criteria should be explicit.

### User flow

1.  Student profile contains academic details and study preferences.
2.  Counsellor requests university matches.
3.  System loads relevant universities, courses, and admission
    requirements.
4.  Deterministic rules compare profile values with requirements.
5.  System identifies matched requirements, unmet requirements, and
    missing student information.
6.  Results are ranked or grouped using transparent criteria.
7.  Counsellor reviews the shortlist and explanation.

### Technical implementation

1.  Define `University`, `Course`, and `AdmissionRequirement` models.
2.  Seed a small, coherent dataset with clearly labelled sample data.
3.  Define normalized requirement fields such as minimum score, accepted
    test, country, course, and intake.
4.  Implement matching as a pure service with explicit inputs and
    outputs.
5.  Distinguish `eligible`, `not_eligible`, and
    `insufficient_information`; do not treat missing information as a
    failed requirement.
6.  Return requirement-level explanations and source/last-verified
    metadata for the seeded data.
7.  Optionally use an LLM to summarize deterministic results without
    changing the decision.
8.  Test boundary values, missing data, and conflicting preferences.

### Expected result

A counsellor can request matches for a student and see a shortlist with
requirement-by-requirement explanations and missing information.

### Completion criteria

-   Matching is deterministic and repeatable.
-   Each result has an explanation.
-   Missing data is distinct from a failed criterion.
-   Sample data is clearly identified and tests cover boundary cases.

------------------------------------------------------------------------

## Feature 4 --- Scholarship intelligence

### Objective

Identify scholarships that may fit a student and evaluate structured
criteria consistently.

### Why we are creating it

Scholarship information includes academic, nationality, course,
financial, and deadline criteria. A structured rule engine makes
potential eligibility transparent and reduces manual comparison.

### User flow

1.  Scholarship records and criteria are available in the system.
2.  Counsellor opens a student profile and requests scholarship matches.
3.  System evaluates each criterion using student data.
4.  System identifies satisfied, unmet, and unknown criteria.
5.  System checks application deadlines against the available date data.
6.  Counsellor reviews potential matches and missing information.

### Technical implementation

1.  Define `Scholarship` and `ScholarshipCriterion` models.
2.  Seed a limited dataset with source and verification metadata.
3.  Represent criteria as structured, typed fields---not free-form
    strings alone.
4.  Implement a deterministic eligibility evaluator.
5.  Return `potential_match`, `not_match`, or `needs_information`, with
    criterion-level explanations.
6.  Track deadline and source metadata; do not invent or silently assume
    dates.
7.  Add tests for threshold boundaries, unknown values, and expired
    deadlines.

### Expected result

The student profile shows potentially suitable scholarships, the reasons
for each result, missing requirements, and available deadline
information.

### Completion criteria

-   Criteria are represented in structured data.
-   Eligibility results are reproducible.
-   Unknown data is not incorrectly treated as eligible or ineligible.
-   Every seeded opportunity has traceable source metadata.

------------------------------------------------------------------------

## Feature 5 --- Financial intelligence and loan comparison

### Objective

Present a structured comparison of education-loan products and explain
how their documented requirements relate to a student's profile.

### Why we are creating it

Loan policies can differ in rates, fees, collateral, co-applicant
requirements, repayment terms, and eligibility conditions. Structuring
these fields helps counsellors compare products without relying on
unsupported model-generated financial claims.

### User flow

1.  Lender and loan-product records are ingested or seeded.
2.  Policy documents are linked to the relevant lender/product.
3.  Structured loan terms are stored with source and effective-date
    metadata.
4.  Counsellor opens a student profile and requests a comparison.
5.  Deterministic code compares available products and known student
    details.
6.  System highlights differences, missing information, and policy
    evidence.
7.  Counsellor reviews the comparison; no loan approval is made.

### Technical implementation

1.  Define `Lender`, `LoanProduct`, and `LenderPolicy` models.
2.  Store rate type, rate value/range, fees, collateral conditions,
    co-applicant requirements, repayment terms, and source metadata as
    appropriate.
3.  Clearly distinguish verified structured values from LLM-extracted
    values awaiting review.
4.  Implement comparison and requirement checks in deterministic
    services.
5.  Use RAG to explain policy text and provide citations.
6.  Handle unknown or unavailable terms explicitly; never fill gaps with
    guesses.
7.  Add policy version/effective-date fields so changes can be
    represented.
8.  Test calculations, missing values, and comparison consistency.

### Expected result

A counsellor can compare sample loan products in a consistent format,
understand documented requirements, and see which student details still
need verification.

### Completion criteria

-   Comparisons use persisted structured data.
-   Values have source/effective-date context.
-   Missing terms are displayed as unknown, not fabricated.
-   Financial calculations and requirement checks have tests.
-   The application does not claim to approve or guarantee a loan.

------------------------------------------------------------------------

## Feature 6 --- LangGraph agentic workflow orchestration

### Objective

Coordinate document analysis, matching, financial comparison, and
knowledge retrieval through a stateful multi-step assessment workflow.

### Why we are creating it

The product's value is not simply having several independent AI
endpoints. The orchestration layer demonstrates how a request can be
classified, routed to relevant capabilities, validated, and assembled
into one useful result while preserving workflow state and human
oversight.

### User flow

1.  Counsellor starts an assessment for a student.
2.  Workflow loads the student's available profile and documents.
3.  An intent/planning step determines which capabilities are relevant.
4.  Graph routes to document, university, scholarship, finance, and/or
    knowledge nodes.
5.  Nodes call existing application services and tools.
6.  Results are collected into a shared graph state.
7.  Validation checks required fields and evidence.
8.  Workflow pauses for human review where necessary.
9.  Final assessment and execution history are persisted.

### Technical implementation

1.  Define a typed graph state containing student ID, request, selected
    tasks, intermediate outputs, errors, evidence, and review status.
2.  Build small graph nodes that call existing services; do not
    duplicate business logic inside graph nodes.
3.  Implement routing using explicit conditions and constrained intent
    output.
4.  Add timeouts and bounded retries around external/model calls.
5.  Represent failures and partial results in state rather than losing
    the whole workflow.
6.  Add a validation node to check schema and evidence references.
7.  Add a human-review/interrupt checkpoint for flagged or consequential
    outputs.
8.  Configure a persistence/checkpoint strategy appropriate to the MVP.
9.  Persist execution status and a useful event history.
10. Test routing, partial failure, retry limits, checkpoint/resume, and
    result aggregation.

### Expected result

A counsellor can start one student assessment and receive a consolidated
report assembled from the relevant workflow nodes, with errors,
evidence, and human-review requirements visible.

### Completion criteria

-   At least two distinct capability nodes execute in one real workflow.
-   Routing is based on validated state.
-   Partial failures are visible and handled.
-   Outputs are validated before finalization.
-   Human review can pause or gate finalization.
-   Workflow execution can be inspected after completion.

------------------------------------------------------------------------

## Feature 7 --- Counsellor dashboard and frontend integration

### Objective

Provide a usable interface for counsellors to access the real
capabilities of the backend.

### Why we are creating it

A backend-only demonstration does not show the complete product
experience. The dashboard makes the workflow understandable and allows
reviewers to interact with the actual application rather than relying on
screenshots or mocked data.

### User flow

1.  Counsellor opens the dashboard.
2.  Dashboard shows student and workflow summaries based on backend
    data.
3.  Counsellor searches or opens a student.
4.  Counsellor uploads and reviews documents.
5.  Counsellor views university, scholarship, and loan results.
6.  Counsellor asks the knowledge assistant a question.
7.  Counsellor starts or reviews an assessment workflow.
8.  Counsellor reviews flagged information and final assessment.

### Technical implementation

1.  Create React + TypeScript + Vite application.
2.  Configure Tailwind and a reusable component system.
3.  Define typed API clients and response types.
4.  Configure routing and feature-level page structure.
5.  Build dashboard, student list, student detail, document review,
    matching, finance, assistant, and workflow views.
6.  Use TanStack Query if included in the chosen frontend setup for
    server-state fetching and cache invalidation.
7.  Implement loading, empty, error, and retry states.
8.  Display source citations and review status clearly.
9.  Connect all views to real API endpoints; avoid fake dashboard
    metrics or hard-coded success states.
10. Verify the main counsellor journey in the browser.

### Expected result

A counsellor can complete the primary student-assessment journey from
the browser and see persisted backend results.

### Completion criteria

-   Main screens use real backend data.
-   Upload, review, matching, comparison, and assistant paths work.
-   Loading, empty, and error states are handled.
-   No core workflow depends on fabricated frontend data.

------------------------------------------------------------------------

## Feature 8 --- Testing, safety, observability, and delivery

### Objective

Verify the integrated application, make failure modes understandable,
and prepare a reproducible portfolio handoff.

### Why we are creating it

AI applications can fail through malformed files, model output,
retrieval gaps, incorrect citations, unavailable services, or ambiguous
inputs. Tests and clear operational feedback make the demonstration
credible and help prevent unsupported outputs.

### User flow

1.  Developer starts the stack using documented commands.
2.  Automated tests validate core services and APIs.
3.  A sample student journey is run end to end.
4.  Failure cases are checked and recorded.
5.  Logs and workflow status help diagnose issues.
6.  README explains setup, architecture, features, limitations, and
    evidence.

### Technical implementation

1.  Add Pytest fixtures and test configuration.
2.  Unit-test deterministic matching and comparison services.
3.  API-test upload, student, knowledge, and workflow endpoints with
    HTTPX.
4.  Test malformed model output and Pydantic rejection.
5.  Test RAG citations and evidence insufficiency.
6.  Test workflow routing and partial failures.
7.  Add structured application logs and health checks.
8.  Verify Docker Compose startup and service health.
9.  Document environment variables without committing secrets.
10. Write README, architecture notes, database notes, sample-data
    provenance, and known limitations.
11. Capture screenshots only from the functioning application.
12. Record actual test results; do not invent performance or accuracy
    metrics.

### Expected result

A reproducible local application with tested core paths, documented
setup, understandable limitations, and a portfolio-ready repository.

### Completion criteria

-   Critical tests pass.
-   The stack starts from documented instructions.
-   No secrets or private source documents are committed.
-   README accurately describes implemented functionality.
-   Known limitations and unimplemented features are disclosed.

------------------------------------------------------------------------

# 6. Eight-day execution schedule

The schedule is a time-boxed plan. If a feature takes longer, reduce
stretch scope rather than leaving the core journey disconnected.

  -----------------------------------------------------------------------
  Day                     Focus                   Planned deliverable
  ----------------------- ----------------------- -----------------------
  1                       Environment,            Running project
                          repository, Docker      foundation
                          services, FastAPI,      
                          database, Alembic       

  2                       Student profile,        Working document
                          upload, parsing,        intelligence path
                          extraction, validation  

  3                       Knowledge ingestion,    Grounded knowledge
                          chunking, embeddings,   assistant
                          Qdrant, BM25, RAG       

  4                       University and          Explainable matching
                          scholarship             APIs
                          data/models/rules       

  5                       Lender products,        End-to-end assessment
                          comparison, LangGraph   workflow
                          integration             

  6                       React pages and backend Functional counsellor
                          integration             interface

  7                       Tests, edge cases,      Verified core journeys
                          safety, reliability     

  8                       Integration fixes,      Portfolio-ready MVP
                          documentation,          
                          screenshots, deployment 
                          attempt                 
  -----------------------------------------------------------------------

### Suggested time budget

-   Backend and AI implementation: approximately 13 hours.
-   Frontend and integration: approximately 4 hours.
-   Testing, documentation, and delivery: approximately 3 hours.

This is an aggressive MVP schedule. If the core journey is not complete,
defer optional monitoring, advanced reranking, Celery, and public
hosting.

------------------------------------------------------------------------

# 7. API surface (initial proposal)

These are candidate routes; finalize schemas and status codes while
implementing each feature.

  --------------------------------------------------------------------------------------------
  Domain                              Candidate endpoints
  ----------------------------------- --------------------------------------------------------
  Health                              `GET /api/v1/health`

  Students                            `POST /api/v1/students`, `GET /api/v1/students`,
                                      `GET /api/v1/students/{student_id}`

  Documents                           `POST /api/v1/documents/upload`,
                                      `GET /api/v1/documents/{document_id}`

  Extraction                          `POST /api/v1/documents/{document_id}/extract`

  University                          `GET /api/v1/students/{student_id}/university-matches`

  Scholarships                        `GET /api/v1/students/{student_id}/scholarships`

  Finance                             `GET /api/v1/students/{student_id}/loan-comparisons`

  Knowledge                           `POST /api/v1/knowledge/query`, ingestion endpoint to be
                                      designed

  Assessment                          `POST /api/v1/assessments`,
                                      `GET /api/v1/assessments/{assessment_id}`

  Workflow                            `GET /api/v1/workflows/{workflow_id}`

  Review                              Review/approve endpoint to be designed with explicit
                                      authorization and audit history
  --------------------------------------------------------------------------------------------

------------------------------------------------------------------------

# 8. Initial database domains

  Domain         Candidate tables
  -------------- ---------------------------------------------------------
  Students       `students`, `academic_profiles`
  Documents      `documents`, `extracted_data`, `document_reviews`
  Universities   `universities`, `courses`, `admission_requirements`
  Scholarships   `scholarships`, `scholarship_criteria`
  Finance        `lenders`, `loan_products`, `lender_policies`
  Knowledge      `knowledge_documents`, `knowledge_chunks` metadata
  Workflows      `assessments`, `workflow_executions`, `workflow_events`
  Operations     `tasks`, `review_actions`

PostgreSQL is the source of truth. Qdrant stores vector representations
and payload metadata; it is not a replacement for relational records.
Avoid storing duplicate authoritative business data in Redis.

------------------------------------------------------------------------

# 9. Development workflow

Every feature follows this sequence:

1.  Clarify the user story and acceptance criteria.
2.  Design the data model and relationships.
3.  Define Pydantic schemas and API contracts.
4.  Implement migrations.
5.  Implement repository/data access.
6.  Implement business services and deterministic rules.
7.  Add AI integration only where it provides value.
8.  Expose and test API endpoints.
9.  Integrate the frontend.
10. Run an end-to-end test.
11. Refactor and update documentation/progress tracker.

### Definition of done

A feature is complete only when it works with real persisted data,
handles expected errors, has appropriate tests, and is integrated into
the primary user journey. A successful HTTP response alone is not
completion.

------------------------------------------------------------------------

# 10. Final demo scenario

Use synthetic sample data and a small, clearly labelled set of reference
policies.

1.  Create a student profile.
2.  Upload a sample academic transcript.
3.  Extract and validate academic details.
4.  Review any missing or uncertain fields.
5.  Generate university and scholarship matches.
6.  Compare seeded education-loan products.
7.  Ask the knowledge assistant a policy question and inspect citations.
8.  Start an assessment workflow that coordinates multiple capabilities.
9.  Review the consolidated assessment and its evidence.

This single scenario should demonstrate the project's backend, database,
document AI, RAG, deterministic business logic, agentic orchestration,
and frontend integration.

------------------------------------------------------------------------

# 11. Portfolio and interview evidence

Before publishing, prepare:

-   A clear README with setup instructions and architecture.
-   Architecture and workflow diagrams.
-   Screenshots of real application screens.
-   Example source document and extracted structured result using
    synthetic data.
-   Example RAG answer with valid citations.
-   Example matching/comparison output.
-   Test command and actual test results.
-   A concise explanation of design choices, trade-offs, and
    limitations.

Only list a technology or capability as implemented on a resume after it
has been used in the project and can be explained in an interview.
