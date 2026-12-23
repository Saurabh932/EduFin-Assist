# EduFin Assist: Project Overview & Technical Architecture

> AI-powered education and financial services workflow assistant

| Attribute | Detail |
|---|---|
| **Product focus** | Student profile intelligence, document processing, opportunity matching, education-finance research, counsellor decision support |
| **Architecture style** | Modular monolith with a separate AI subsystem |
| **MVP approach** | Local-first, human-in-the-loop, explainable, evidence-oriented |
| **Current milestone** | Feature 1: Student Profiles & Intelligent Document Processing (MVP accepted) |

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Problem Statement](#2-problem-statement)
3. [Goals and Non-Goals](#3-goals-and-non-goals)
4. [Users and Roles](#4-users-and-roles)
5. [End-to-End Workflow](#5-end-to-end-workflow)
6. [Feature Map](#6-feature-map)
7. [System Architecture](#7-system-architecture)
8. [Technology Stack](#8-technology-stack)
9. [Data Model](#9-data-model)
10. [Feature 1: Current Implementation](#10-feature-1-current-implementation)
11. [Feature 2: Hybrid RAG (Planned)](#11-feature-2-hybrid-rag-planned)
12. [Planned Intelligence Modules](#12-planned-intelligence-modules)
13. [API Design Direction](#13-api-design-direction)
14. [Security, Privacy and Responsible AI](#14-security-privacy-and-responsible-ai)
15. [Testing Strategy](#15-testing-strategy)
16. [Repository and Git Workflow](#16-repository-and-git-workflow)
17. [Local Development Setup](#17-local-development-setup)
18. [Project Status and Next Steps](#18-project-status-and-next-steps)
19. [Demonstration Scenario](#19-demonstration-scenario)

---

## 1. Introduction

EduFin Assist is an AI-assisted platform that helps education counsellors and advisors manage the information-heavy process of guiding students toward higher-education opportunities and understanding education-financing options.

A typical student journey involves collecting personal and academic details, reviewing transcripts and supporting documents, identifying suitable universities and scholarships, understanding lender requirements, and preparing an informed assessment. These activities often require switching between documents, spreadsheets, websites and policy material.

EduFin Assist brings these tasks into one workflow. It:

- converts student documents into structured information;
- retrieves relevant knowledge from trusted sources;
- evaluates explicit criteria using deterministic rules;
- compares documented financial products; and
- coordinates the results into a reviewable assessment.

> **Important:** The platform is a decision-support tool. It does not replace counsellors, universities, scholarship committees or lenders.

## 2. Problem Statement

Education-finance counselling requires users to:

- collect and maintain student information from multiple documents;
- manually extract academic and personal details;
- identify missing, conflicting or outdated information;
- compare university admission requirements;
- find scholarships and interpret eligibility criteria and deadlines;
- review lender policies, fees, rates, collateral and co-applicant conditions; and
- explain recommendations with evidence while keeping a human accountable for the final review.

Manual handling is repetitive and error-prone, and unstructured documents and policy text make consistent, traceable assessments difficult. EduFin Assist addresses this by combining document intelligence, retrieval-augmented generation (RAG), deterministic business rules and workflow orchestration.

## 3. Goals and Non-Goals

### 3.1 Goals

1. Maintain a structured student profile.
2. Extract information from uploaded documents and identify missing or inconsistent fields.
3. Keep AI outputs reviewable and separate from verified human corrections.
4. Answer policy and knowledge questions using retrieved source evidence.
5. Match students to universities and scholarships using transparent criteria.
6. Compare education-loan products using source-backed structured terms.
7. Coordinate relevant capabilities through a stateful workflow.
8. Provide counsellors with one interface and an auditable review process.

### 3.2 Non-Goals

- Automatically approving or rejecting university admissions.
- Guaranteeing scholarship eligibility or awards.
- Approving, underwriting or guaranteeing education loans.
- Verifying document authenticity merely by extracting text.
- Replacing professional counselling or institutional policy interpretation.
- Building a generic chatbot that answers without evidence.
- Introducing microservices or complex distributed infrastructure before the MVP needs them.

## 4. Users and Roles

| Role | Description | MVP status |
|---|---|---|
| **Counsellor / Advisor** (primary user) | Creates and maintains student profiles; uploads and reviews documents; inspects extracted data and warnings; corrects or approves fields; requests matches; compares lender products; retrieves policy evidence; reviews the consolidated assessment and decides next actions | In scope |
| **Student** (secondary subject) | Subject of the profile and documents. A future portal may support submitting information, uploading documents and tracking requests | Not in Feature 1 |
| **System Administrator / Operations** | Responsible for user access, reference data, policy updates, audit review and system health | Future; authentication and role-based access not yet implemented |

## 5. End-to-End Workflow

```text
Counsellor creates or opens a student profile
                    |
         Uploads supporting documents
                    |
        Document parser extracts text
                    |
       AI extracts structured candidate data
                    |
     Schema validation + missing-field checks
                    |
       Human reviews, corrects or rejects
                    |
       Approved profile data is available
                    |
          +---------+----------+
          |         |          |
          v         v          v
     University Scholarship Financial
      matching    matching   comparison
          |         |          |
          +---------+----------+
                    |
      Knowledge retrieval supplies policy evidence
                    |
       Workflow aggregates relevant results
                    |
       Counsellor reviews evidence and actions
```

The workflow is delivered incrementally. The currently implemented path covers student profile, document parsing, AI extraction and human review. Features 2–8 are planned.

## 6. Feature Map

| # | Feature | Purpose | Main output | Status |
|---|---|---|---|---|
| 1 | Student profiles & document intelligence | Create student records; parse and extract document data | Candidate fields, validation warnings, review record | ✅ MVP accepted |
| 2 | Knowledge ingestion & hybrid RAG | Index policies and reference material | Evidence-backed answers with citations | 🔲 Planned |
| 3 | University intelligence | Compare student profile with course and admission requirements | Explainable university/course shortlist | 🔲 Planned |
| 4 | Scholarship intelligence | Evaluate structured scholarship criteria | Potential matches, unmet/unknown criteria, deadlines | 🔲 Planned |
| 5 | Financial intelligence | Compare education-loan products and lender policies | Source-backed comparison and missing requirements | 🔲 Planned |
| 6 | LangGraph orchestration | Coordinate relevant capabilities | Stateful assessment with traceable intermediate results | 🔲 Planned |
| 7 | Counsellor dashboard | Present capabilities in one interface | Student workspace and assessment views | 🟡 Feature 1 UI exists |
| 8 | Testing, safety and delivery | Verify quality and prepare reproducible handoff | Tests, operational visibility, documentation | 🔲 Planned |

## 7. System Architecture

### 7.1 Architecture Choice: Modular Monolith

The MVP uses one FastAPI backend divided into business modules, a dedicated AI subsystem, one relational database and a separate React frontend. This keeps deployment and local development simple while preserving boundaries between student management, document processing, knowledge retrieval, matching, finance and orchestration. It avoids the operational overhead of microservices while the product and data model are still evolving.

```text
                         COUNSELLOR
                             |
                             v
                 React + JavaScript + Vite
              Tailwind | Router | TanStack Query
                             |
                       HTTP / JSON
                             |
                             v
                    FastAPI application
          +------------------+-------------------+
          |                  |                   |
          v                  v                   v
      API routers       Business services     AI subsystem
                         - Student             - Document AI
                         - Matching            - LLM client
                         - Finance             - Embeddings
                                               - Hybrid RAG
                                               - LangGraph
          |                  |                   |
          +------------------+-------------------+
                             |
                 SQLAlchemy async persistence
                             |
             +---------------+----------------+
             |               |                |
             v               v                v
         PostgreSQL        Redis            Qdrant
       source of truth   cache/coord.     vector index

   Local document storage          Ollama (local LLM inference)
```

### 7.2 Component Responsibilities

| Component | Responsibilities |
|---|---|
| **Frontend** | React pages and reusable components; Axios API client; TanStack Query for server state; React Router for navigation; React Hook Form and Zod for forms and validation where appropriate |
| **FastAPI API layer** | Versioned REST endpoints under `/api/v1`; request validation and response schemas; dependency and session injection; no large business workflows in route handlers |
| **Business services** | Student/document use cases; deterministic admission, scholarship and finance rules; coordination of repositories and AI services; business rules kept independent from free-form LLM output |
| **AI subsystem** | Document parsing and model input preparation; local Ollama calls; Pydantic validation of model output; later, embeddings, retrieval and LangGraph orchestration |
| **PostgreSQL** | Authoritative store for profiles, documents, extraction records, review actions and future business entities |
| **Qdrant** | Vector index for semantic retrieval (Feature 2); stores embeddings and retrieval metadata; not the authoritative business database |
| **Redis** | Optional cache and short-lived coordination or task state when justified; no duplication of authoritative records |
| **Local document storage** | Uploaded files stored outside the public web root; private, access-controlled, excluded from Git |
| **Ollama** | Local LLM inference. Qwen3:4b was used in the Feature 1 extraction test. Availability and performance depend on machine resources |

## 8. Technology Stack

### 8.1 Backend

| Technology | Responsibility |
|---|---|
| Python 3.12 | Backend runtime |
| FastAPI | REST API framework |
| Pydantic v2 | Request, response and AI-output validation |
| pydantic-settings | Environment-based configuration |
| SQLAlchemy 2.x (async) | ORM and asynchronous database access |
| Alembic | Database schema migrations |
| asyncpg | PostgreSQL async driver |
| HTTPX | Async HTTP client, including local model service calls |
| PyJWT / Argon2 | Selected for future authentication and password handling; verify actual use before reporting as implemented |

### 8.2 Frontend

| Technology | Responsibility |
|---|---|
| React | UI component framework |
| JavaScript | Frontend language (TypeScript intentionally not used) |
| Vite | Development server and build tooling |
| Tailwind CSS | Styling |
| React Router | Client-side navigation |
| TanStack Query | Server state, caching and refetching |
| Axios | HTTP requests |
| React Hook Form + Zod | Form state and client validation |
| Lucide React | Icons |
| Recharts | Charts, when meaningful data is available |

### 8.3 AI, Retrieval and Orchestration

| Technology | Responsibility | Status |
|---|---|---|
| Ollama | Local model runtime | In use |
| Qwen3:4b | Local LLM for extraction | Used in Feature 1 test |
| LangChain | Model and retrieval integration utilities | Where useful |
| LangGraph | Stateful workflow orchestration | Planned |
| Sentence Transformers | Local embedding generation | Planned |
| `all-MiniLM-L6-v2` | 384-dimensional embedding model | Planned |
| Qdrant | Vector retrieval | Planned |
| BM25 | Lexical retrieval | Planned |
| Reciprocal Rank Fusion | Combining vector and keyword rankings | Planned |
| Cross-encoder | Reranking | Optional, not an MVP prerequisite |

### 8.4 Document Processing

| Technology | Responsibility |
|---|---|
| PyMuPDF | PDF text extraction |
| python-docx | DOCX parsing |
| OpenPyXL / Pandas | Spreadsheet processing, if required by later scope |
| Tesseract / Pillow | Optional OCR for scanned images and PDFs |
| Docling | Optional richer parsing, if document complexity justifies it |

### 8.5 Infrastructure and Quality

- Docker and Docker Compose for local PostgreSQL, Redis and Qdrant.
- pytest, pytest-asyncio and HTTPX for automated tests.
- Ruff for linting; Mypy where useful.
- Git/GitHub with feature branches, integrating through `develop`.
- OpenTelemetry and structured logging are later improvements, not yet implemented.

### 8.6 Explicit Exclusions

The current MVP does not use Kubernetes, Terraform, Kafka, microservices, MongoDB, Pinecone, Weaviate, CrewAI, AutoGen or Next.js. Celery and advanced observability remain conditional.

## 9. Data Model

This section separates the **implemented Feature 1 schema** from the **conceptual future schema**. The migrations and SQLAlchemy models in the repository are authoritative.

### 9.1 Implemented Tables (Feature 1)

The first migration has been applied and the table listing verified.

| Table | Purpose |
|---|---|
| `students` | Student profile. Known fields: `first_name`, `last_name`, `email`, `phone`, `country`, `target_country` |
| `documents` | Uploaded files: student relationship, original filename, type, size, processing status, stored path and timestamps as implemented |
| `extraction_results` | Structured output from document processing and AI extraction, kept separate from the source file and review record |
| `document_reviews` | Human review actions and supported corrections; the original extraction is preserved so AI output and human changes stay distinguishable |
| `alembic_version` | Alembic migration bookkeeping |

> **Note:** Read exact column types, nullability, constraints and timestamps from the current models and migrations. Source file bytes remain in private local storage, never in Git or a public static directory.

### 9.2 Conceptual Future Schema

These domains are planned; not all are implemented.

| Domain | Proposed entities | Purpose |
|---|---|---|
| Student | `students`, possibly `academic_profiles` | Identity and structured academic profile |
| Documents | `documents`, `extraction_results`, `document_reviews` | Source files, candidate data, review history |
| University | `universities`, `courses`, `admission_requirements` | Course catalogue and admission criteria |
| Scholarship | `scholarships`, `scholarship_criteria` | Opportunities, criteria and deadlines |
| Finance | `lenders`, `loan_products`, `lender_policies` | Lender terms, policy versions, source references |
| Knowledge | `knowledge_documents`, `knowledge_chunks` | Source metadata and chunk records |
| Workflow | `assessments`, `workflow_executions`, `workflow_events` | Assessment state, graph execution, event history |
| Operations | `tasks`, `review_actions` | Background tasks and audit operations |

### 9.3 Relationship Overview

```text
Student            1 ---- *  Document
Document           1 ---- *  ExtractionResult
Document           1 ---- *  DocumentReview

University         1 ---- *  Course
Course             1 ---- *  AdmissionRequirement

Scholarship        1 ---- *  ScholarshipCriterion

Lender             1 ---- *  LoanProduct
LoanProduct        1 ---- *  LenderPolicy

KnowledgeDocument  1 ---- *  KnowledgeChunk

Student            1 ---- *  Assessment
Assessment         1 ---- *  WorkflowExecution
WorkflowExecution  1 ---- *  WorkflowEvent
```

This is a conceptual map. Confirm cardinality, cascade behaviour, uniqueness and foreign keys in migrations before building dependent features.

### 9.4 Data Ownership Principles

- PostgreSQL is the source of truth for structured business records.
- Qdrant stores vector representations and retrieval metadata.
- Redis is not an authoritative data store.
- Original documents remain distinct from extracted content.
- Raw AI extraction remains distinct from human corrections.
- Policy values retain source and effective-date/version metadata.
- Synthetic demo data is labelled as synthetic.

## 10. Feature 1: Current Implementation

### 10.1 User Journey

1. The counsellor creates a student.
2. The counsellor opens the student profile.
3. The counsellor uploads a PDF or DOCX.
4. The backend stores the file and creates a document record.
5. The appropriate parser extracts the text.
6. AI extraction calls the local Ollama model.
7. Pydantic validates the structured response.
8. The application identifies missing fields and inconsistencies.
9. Extraction results are persisted.
10. The counsellor approves, rejects or submits corrections.

### 10.2 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/v1/students` | Create student |
| `GET` | `/api/v1/students` | List students |
| `GET` | `/api/v1/students/{id}` | Retrieve student |
| `PATCH` | `/api/v1/students/{id}` | Update student |
| `POST` | `/api/v1/students/{id}/documents` | Upload document |
| `GET` | `/api/v1/students/{id}/documents` | List student's documents |
| `GET` | `/api/v1/documents/{id}` | Retrieve document details |
| `POST` | `/api/v1/documents/{id}/process` | Extract document text |
| `GET` | `/api/v1/documents/{id}/extraction` | Retrieve extraction data |
| `POST` | `/api/v1/documents/{id}/extract` | Run AI extraction |
| `GET` | `/api/v1/documents/{id}/ai-extraction` | Retrieve AI extraction |
| `POST` | `/api/v1/documents/{id}/review` | Submit human review or correction |

See `/docs` for exact request schemas, response models and status codes.

### 10.3 Document Status Lifecycle

```text
UPLOADED -> PROCESSING -> PARSED -> EXTRACTED -> REVIEW_REQUIRED
                                                      |
                                          +-----------+-----------+
                                          |           |           |
                                      APPROVED    REJECTED    CORRECTED

Processing errors may result in FAILED.
```

Confirm exact enum values and allowed transitions in source code. A rejected review is distinct from a parser or model processing failure.

### 10.4 Known Limitations

#### AI extraction accuracy

In testing, the synthetic "Aarav Mehta" profile produced an extraction containing unrelated values such as "John Doe". Structured JSON and schema validation alone do not guarantee factual correctness.

The pipeline is accepted for MVP experimentation, with these conditions:

- Extracted values must not be silently trusted.
- Counsellor review is required before values become verified profile data.
- Parser text, prompt input and raw model output need investigation.
- Source-grounding checks and an evaluation dataset are required before production.

#### Long-running extraction requests

The frontend's initial 30-second Axios timeout cancelled the browser request while local inference continued on the backend. As an MVP mitigation, the request-specific timeout was increased to five minutes.

The production direction is asynchronous processing:

1. `POST /extract` creates a job and returns quickly (for example, HTTP 202).
2. A worker performs parsing and inference.
3. The frontend polls a status endpoint or subscribes to updates.
4. The UI shows `queued`, `processing`, `review_required` or `failed` from persisted state.

Celery should not be introduced until the simpler job strategy and operational need are understood.

## 11. Feature 2: Hybrid RAG (Planned)

Feature 2 adds a trusted knowledge base for university policies, scholarship rules, lender policies and other reference material.

### 11.1 Ingestion and Query Pipeline

```text
Source file
    |
Parse text + page/source metadata
    |
Normalize and clean text
    |
Split into overlapping chunks
    |
    +---------------------------+
    |                           |
Generate embeddings         Build BM25 index
    |                           |
Store vectors + payload         |
in Qdrant                       |
    |                           |
    +-------------+-------------+
                  |
             User question
                  |
          +-------+-------+
          |               |
    Vector search    BM25 search
          |               |
          +-------+-------+
                  |
        Reciprocal Rank Fusion
                  |
       Optional reranking stage
                  |
     Evidence-constrained LLM answer
                  |
       Answer + source citations
```

### 11.2 Design Principles

- Preserve document ID, title, source, page, version and chunk identity.
- Keep a stable link between Qdrant payloads and PostgreSQL knowledge records.
- Combine semantic and lexical retrieval, which solve complementary search problems.
- Use RRF to combine rankings without assuming raw scores are comparable.
- Citations must refer to actual retrieved chunks and source pages.
- If evidence is insufficient, say so rather than invent an answer.
- Track source version and effective date for changeable policies.
- Evaluate retrieval and citation quality with known questions.

## 12. Planned Intelligence Modules

### 12.1 University Intelligence

- Store universities, courses, intakes and admission requirements.
- Normalize criteria into typed fields and evaluate with deterministic rules.
- Return requirement-level explanations.
- Distinguish `eligible`, `not_eligible` and `insufficient_information`.
- Preserve source and last-verified metadata.

### 12.2 Scholarship Intelligence

- Store opportunities and structured criteria.
- Evaluate academic, nationality, course, financial and deadline requirements.
- Distinguish satisfied, unmet and unknown criteria.
- Return potential matches and missing information without implying a guaranteed award.

### 12.3 Financial Intelligence

- Store lenders, loan products, policy documents and policy versions.
- Compare interest rates, fees, collateral, co-applicant requirements and repayment terms.
- Keep unknown terms explicit.
- Use deterministic calculations for numeric comparisons and cited RAG for policy explanations.
- Never claim a loan is approved or guaranteed.

### 12.4 LangGraph Orchestration

LangGraph will coordinate existing application services rather than duplicate business logic. Potential stages:

1. Load the student profile and available documents.
2. Determine relevant capabilities.
3. Route to document, university, scholarship, finance and knowledge nodes.
4. Collect structured results and evidence.
5. Validate completeness and provenance.
6. Pause for human review when required.
7. Persist assessment output and execution history.

The graph must handle bounded retries, timeouts, partial failures and resumable human checkpoints.

## 13. API Design Direction

All backend APIs are versioned under `/api/v1`. The following are **design candidates**, not existing routes.

| Domain | Candidate endpoints |
|---|---|
| Knowledge ingestion | `POST /api/v1/knowledge/documents` |
| Knowledge query | `POST /api/v1/knowledge/query` |
| University matches | `GET /api/v1/students/{id}/university-matches` |
| Scholarship matches | `GET /api/v1/students/{id}/scholarships` |
| Loan comparisons | `GET /api/v1/students/{id}/loan-comparisons` |
| Assessments | `POST /api/v1/assessments`, `GET /api/v1/assessments/{id}` |
| Workflow status | `GET /api/v1/workflows/{id}` |

Contracts are finalized alongside each feature's schema and tests.

## 14. Security, Privacy and Responsible AI

Student records and documents can contain personal and financial information. The MVP uses synthetic data only.

### 14.1 Required Before Handling Real Data

- Authentication and role-based authorization.
- Private file storage with access checks.
- Backend-enforced size limits and file-type allowlists.
- File-signature/content validation and safe parser handling.
- Safe path generation; client filenames are never trusted as storage paths.
- PII-safe logging and error reporting.
- Audit history for review and correction actions.
- Retention and deletion policy for source files and extracted data.
- Secrets in environment configuration; `.env` is never committed.
- Dependency and container image review.

### 14.2 Responsible AI Rules

- AI extraction is not authenticity verification.
- Model confidence is not a calibrated probability by default.
- Schema-valid JSON can still contain false values.
- Source evidence is kept for extracted fields wherever feasible.
- Absent values are not filled with guesses.
- Human review is mandatory for uncertain or consequential outputs.
- Admission, scholarship and lending decisions belong to the relevant institutions and authorized people.

## 15. Testing Strategy

| Area | Coverage |
|---|---|
| **Feature** | Student CRUD and validation; supported and unsupported uploads; parser success and failure; empty, malformed and incomplete documents; LLM unavailable, timeout and malformed output; missing-field detection; approval, rejection and correction; persistence after refresh; duplicate and concurrent processing |
| **RAG** | Retrieval relevance; hybrid ranking contribution; citations resolving to actual source/page/chunk; superseded sources; insufficient-evidence responses; ingestion update and deletion consistency |
| **Business rules** | Requirement boundaries; eligibility and deadline boundaries; unknown data treated as neither failed nor satisfied; loan calculations and comparisons; policy version selection |
| **Workflow** | Graph routing; retry limits and timeouts; partial failures; human checkpoint and resume; persisted state and final aggregation |

Record actual commands, pass/fail counts and known failures. Never report unmeasured test metrics.

## 16. Repository and Git Workflow

### 16.1 Branch Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable release |
| `develop` | Integration |
| `feature/01-student-document-processing` | Feature 1 |
| `feature/02-hybrid-rag` | Feature 2 |
| `feature/03-university-intelligence` | Feature 3 |
| `feature/04-scholarship-intelligence` | Feature 4 |
| `feature/05-financial-intelligence` | Feature 5 |
| `feature/06-agentic-orchestration` | Feature 6 |
| `feature/07-counsellor-dashboard` | Feature 7 |
| `feature/08-testing-and-delivery` | Feature 8 |

Each feature is developed end to end on its own branch, merged to `develop` after acceptance testing and review, and promoted to `main` once the integrated MVP is stable.

### 16.2 Definition of Done

An HTTP 200 response alone does not make a feature complete. A feature should:

- [ ] Have a defined user journey and acceptance criteria.
- [ ] Have migrations and validated data contracts where needed.
- [ ] Use persisted data.
- [ ] Handle expected error paths.
- [ ] Have appropriate automated tests.
- [ ] Be integrated into the frontend where relevant.
- [ ] Have one end-to-end test.
- [ ] Document known limitations and architectural decisions.

## 17. Local Development Setup

- Backend virtual environment with Python 3.12.
- Python dependencies in `requirements.txt`. `uv` may manage the environment and installs; do not replace this workflow with Poetry.
- Docker Compose for PostgreSQL, Redis and Qdrant.
- Ollama installed on the host.
- Vite development server for the frontend.

| Service | Local address |
|---|---|
| Frontend | `http://localhost:5173` |
| FastAPI | `http://127.0.0.1:8000` |
| OpenAPI docs | `http://127.0.0.1:8000/docs` |
| PostgreSQL | `127.0.0.1:5432` |
| Redis | `127.0.0.1:6379` |
| Qdrant | `http://127.0.0.1:6333` |

Verify the actual `.env`, Compose configuration and ports before running. Do not commit environment files or uploaded documents.

## 18. Project Status and Next Steps

### 18.1 Completed

- Product purpose, user journey and eight-feature roadmap.
- Modular-monolith architecture and technology decisions.
- Backend foundation, database connection and Alembic setup.
- Docker Compose services for PostgreSQL, Redis and Qdrant.
- Feature 1 student, document, extraction and review backend.
- Feature 1 React frontend.
- Manual end-to-end testing of the primary Feature 1 journey.
- Feature 1 accepted for MVP with known limitations.

### 18.2 Next Steps

1. Push the Feature 1 branch and verify the remote.
2. Re-run backend tests and the frontend build.
3. Review changed and untracked files; ensure secrets and storage are ignored.
4. Merge Feature 1 into `develop`.
5. Create `feature/02-hybrid-rag` from the updated `develop`.
6. Implement ingestion, chunking, embeddings, Qdrant, BM25, RRF, grounded answers and citations.

### 18.3 Open Limitations

- AI extraction can return incorrect values despite valid JSON and schema validation.
- Source-grounding checks and a repeatable evaluation set are incomplete.
- Extraction uses a synchronous request with a five-minute client timeout.
- Authentication, authorization and production-grade upload security are incomplete.
- OCR for scanned documents is not confirmed.
- Features 2–8 are not implemented, apart from the Feature 1 portion of the dashboard UI.

## 19. Demonstration Scenario

This scenario shows the target end-to-end product using synthetic student data and clearly labelled sample policy material. Only steps 1–5 are currently implemented.

1. Create a student profile.
2. Upload an academic transcript.
3. Parse the document and inspect the extracted text.
4. Run AI extraction and inspect missing or uncertain fields.
5. Review and correct the candidate information.
6. Ask a knowledge question and inspect source citations.
7. Generate university and scholarship matches.
8. Compare documented education-loan products.
9. Run a LangGraph assessment workflow.
10. Review the consolidated result, evidence and next actions.
