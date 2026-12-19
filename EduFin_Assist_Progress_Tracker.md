# EduFin Assist --- Project Progress Tracker

**Project:** EduFin Assist --- Agentic AI-Powered Education & Financial
Services Automation Platform\
**Tracker purpose:** Record decisions, implementation activity,
verification, blockers, and next steps.\
**Last updated:** 2026-12-19

------------------------------------------------------------------------

## 1. Current project status

**Overall status:** Planning and scope definition completed;
implementation has not yet been confirmed as started.

> Important: A roadmap, architecture proposal, or planned technology is
> not evidence that a feature has been implemented. Update a task to
> complete only after the work exists and has been verified.

### Current milestone summary

  -------------------------------------------------------------------------
  Milestone               Status                  Notes
  ----------------------- ----------------------- -------------------------
  Product purpose and     Complete                Counsellor-facing
  problem definition                              education-finance
                                                  workflow automation

  MVP feature scope       Complete                Seven product
                                                  capabilities plus
                                                  delivery/testing

  Initial technology      Defined                 See roadmap; optional
  stack                                           technologies remain
                                                  conditional

  High-level architecture Defined                 Modular monolith with
                                                  separate AI subsystem

  Eight-day execution     Defined                 Time-boxed target, not a
  plan                                            production-completeness
                                                  guarantee

  Local development setup Not started /           No successful setup
                          unverified              output has been reported

  Backend implementation  Not started /           No code completion has
                          unverified              been confirmed

  Frontend implementation Not started /           No code completion has
                          unverified              been confirmed

  AI/RAG implementation   Not started /           No working pipeline has
                          unverified              been confirmed

  Automated testing       Not started /           No test results have been
                          unverified              reported

  Documentation and       In progress             Roadmap and tracker are
  delivery                                        being created
  -------------------------------------------------------------------------

------------------------------------------------------------------------

## 2. Decisions made so far

### Product decisions

-   Build an independent portfolio application inspired by common EdTech
    and FinTech operational workflows.
-   The platform assists counsellors with student documents, education
    opportunities, lender information, and assessments.
-   Use synthetic or appropriately licensed sample data. Do not use
    employer-confidential documents, data, or implementation details.
-   Keep human review for consequential or uncertain outputs.
-   AI must not claim to approve admission, scholarships, or loans.

### Architecture decisions

-   Use a modular monolith rather than microservices.
-   Keep business rules in deterministic services where possible.
-   Keep AI model calls and orchestration in a distinct AI subsystem.
-   PostgreSQL is the source of truth.
-   Qdrant is the vector store; Redis is for optional cache/task
    coordination.
-   LangGraph is the selected workflow orchestrator.

### Stack decisions

  -----------------------------------------------------------------------
  Area                    Selected direction      Status
  ----------------------- ----------------------- -----------------------
  Backend                 Python, FastAPI,        Planned
                          Pydantic v2             

  ORM/migrations          SQLAlchemy 2.x async,   Planned
                          Alembic, asyncpg        

  Relational DB           PostgreSQL              Planned

  Cache/coordination      Redis                   Planned; use only where
                                                  justified

  Frontend                React, TypeScript,      Planned
                          Vite, Tailwind CSS      

  AI orchestration        LangChain, LangGraph    Planned

  Local LLM               Ollama; Qwen model      Planned; benchmark
                          candidate               first

  Embeddings              Hugging Face Sentence   Planned
                          Transformers            

  Vector DB               Qdrant                  Planned

  Keyword retrieval       BM25                    Planned

  Document parsing        Docling, PyMuPDF,       Planned
                          python-docx; OCR as     
                          needed                  

  Tests                   Pytest, pytest-asyncio, Planned
                          HTTPX                   

  Infrastructure          Docker, Docker Compose  Planned
  -----------------------------------------------------------------------

### Scope decisions

-   Target eight days at approximately 2--3 hours per day.
-   Prioritize a working end-to-end MVP over implementing every item in
    the original broad stack.
-   Defer microservices, Kubernetes, Terraform, Kafka, multiple vector
    databases, and alternative agent frameworks.
-   Add Celery, cross-encoder reranking, Prometheus/Grafana, and public
    deployment only when core functionality and time allow.

------------------------------------------------------------------------

## 3. Feature progress

Use the following status values:

-   **Not started:** No implementation work has been verified.
-   **In progress:** Implementation is underway.
-   **Blocked:** Work cannot proceed due to a known dependency or issue.
-   **Implemented:** Code is present, but verification may still be
    pending.
-   **Verified:** Acceptance criteria and relevant tests/manual checks
    have passed.
-   **Deferred:** Intentionally moved outside the current MVP.

  -----------------------------------------------------------------------
  Feature                 Status                  Evidence / notes
  ----------------------- ----------------------- -----------------------
  Student profiles and    Not started             No implementation
  document intelligence                           confirmed

  Knowledge ingestion and Not started             No ingestion/retrieval
  hybrid RAG                                      test confirmed

  University matching     Not started             No seeded data or rule
                                                  engine confirmed

  Scholarship matching    Not started             No criteria evaluator
                                                  confirmed

  Financial intelligence  Not started             No lender/product
                                                  comparison confirmed

  LangGraph orchestration Not started             No executable graph
                                                  confirmed

  Counsellor dashboard    Not started             No frontend integration
                                                  confirmed

  Testing and delivery    Not started             No test results or
                                                  final README confirmed
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 4. Day-by-day execution tracker

### Day 1 --- Foundation

**Goal:** Verify the environment, create the repository, run
infrastructure services, and start FastAPI.

-   [ ] Verify Python 3.12+ and pip.
-   [ ] Verify Node.js and npm.
-   [ ] Verify Docker and Docker Compose.
-   [ ] Verify Git.
-   [ ] Verify Ollama.
-   [ ] Check NVIDIA GPU availability with `nvidia-smi`.
-   [ ] Create the project repository and initial folder structure.
-   [ ] Add `.gitignore` and `.env.example`.
-   [ ] Create Docker Compose configuration for PostgreSQL, Redis, and
    Qdrant.
-   [ ] Start services and verify their health.
-   [ ] Create the FastAPI application and health endpoint.
-   [ ] Configure environment-based settings.
-   [ ] Configure SQLAlchemy async engine and database session.
-   [ ] Initialize Alembic.
-   [ ] Verify API documentation and database connectivity.

**Evidence to record** - \[ \] `docker compose ps` output reviewed. - \[
\] Health endpoint returns the expected response. - \[ \] Database
connection succeeds. - \[ \] Initial migration can be generated/applied.

**Day 1 notes / blockers:**

*Add commands, errors, fixes, decisions, and evidence here.*

### Day 2 --- Document intelligence

-   [ ] Create student and document models.
-   [ ] Create and apply migrations.
-   [ ] Implement file upload and safe local storage.
-   [ ] Add file type and size validation.
-   [ ] Implement PDF/DOCX parsing.
-   [ ] Add OCR path if required by the sample documents.
-   [ ] Configure Ollama model client.
-   [ ] Define structured extraction prompts and Pydantic schemas.
-   [ ] Persist extraction results and processing status.
-   [ ] Add missing-field and inconsistency checks.
-   [ ] Add review flags and extraction tests.

**Acceptance evidence:** Upload a synthetic transcript and inspect
persisted, validated extracted data.

**Day 2 notes / blockers:**

*Add notes here.*

### Day 3 --- Knowledge base and RAG

-   [ ] Implement knowledge document ingestion.
-   [ ] Preserve source and page metadata.
-   [ ] Implement text chunking.
-   [ ] Configure embedding model.
-   [ ] Create Qdrant collection with correct vector dimensions.
-   [ ] Implement vector retrieval.
-   [ ] Implement BM25 retrieval.
-   [ ] Combine rankings using RRF.
-   [ ] Implement grounded answer generation.
-   [ ] Validate citations against retrieved chunks.
-   [ ] Add insufficient-evidence response.
-   [ ] Test retrieval and citation behavior.

**Acceptance evidence:** Ask a question answerable from a seeded policy
document and verify the cited source; test an unsupported question.

**Day 3 notes / blockers:**

*Add notes here.*

### Day 4 --- University and scholarship intelligence

-   [ ] Create university/course models.
-   [ ] Create admission requirement models.
-   [ ] Create scholarship and criteria models.
-   [ ] Add clearly labelled synthetic/verified sample data.
-   [ ] Implement deterministic university matching.
-   [ ] Implement scholarship eligibility evaluation.
-   [ ] Distinguish unmet criteria from unknown information.
-   [ ] Return explanations and missing requirements.
-   [ ] Add boundary and missing-data tests.

**Acceptance evidence:** Run matching for a sample student and verify
explanations against the stored criteria.

**Day 4 notes / blockers:**

*Add notes here.*

### Day 5 --- Financial intelligence and orchestration

-   [ ] Create lender, loan product, and policy models.
-   [ ] Seed source-labelled sample loan data.
-   [ ] Implement deterministic loan comparison.
-   [ ] Add policy evidence/version metadata.
-   [ ] Define LangGraph state.
-   [ ] Implement workflow nodes that call existing services.
-   [ ] Implement conditional routing.
-   [ ] Add result aggregation and validation.
-   [ ] Add human-review checkpoint.
-   [ ] Persist workflow execution status/history.
-   [ ] Test successful and partial-failure paths.

**Acceptance evidence:** Run one assessment that invokes at least two
capabilities and produces a validated consolidated result.

**Day 5 notes / blockers:**

*Add notes here.*

### Day 6 --- Frontend

-   [ ] Create React + TypeScript + Vite application.
-   [ ] Configure Tailwind and UI components.
-   [ ] Configure frontend routing.
-   [ ] Create typed API client.
-   [ ] Build dashboard using real backend data.
-   [ ] Build student list and detail views.
-   [ ] Build document upload/review interface.
-   [ ] Display university and scholarship results.
-   [ ] Display loan comparisons.
-   [ ] Build knowledge assistant view.
-   [ ] Display workflow status and final assessment.
-   [ ] Add loading, empty, and error states.

**Acceptance evidence:** Complete the primary counsellor journey in the
browser using backend-persisted data.

**Day 6 notes / blockers:**

*Add notes here.*

### Day 7 --- Testing and reliability

-   [ ] Add unit tests for business rules.
-   [ ] Add API integration tests.
-   [ ] Test invalid and oversized uploads.
-   [ ] Test parser and model failures.
-   [ ] Test Pydantic rejection of malformed extraction output.
-   [ ] Test RAG relevance and citation validity.
-   [ ] Test insufficient-evidence behavior.
-   [ ] Test university and scholarship boundary cases.
-   [ ] Test loan comparison calculations.
-   [ ] Test graph routing and partial failures.
-   [ ] Fix critical integration bugs.

**Acceptance evidence:** Record the actual test command, pass/fail
summary, and known failures.

**Day 7 notes / blockers:**

*Add notes here.*

### Day 8 --- Finalization and portfolio handoff

-   [ ] Verify fresh startup using documented Docker commands.
-   [ ] Verify environment variable documentation.
-   [ ] Fix remaining critical defects.
-   [ ] Add basic logging and health checks.
-   [ ] Complete README.
-   [ ] Complete architecture and database documentation.
-   [ ] Capture screenshots from the working application.
-   [ ] Record actual test and evaluation results.
-   [ ] Review repository for secrets and private data.
-   [ ] Attempt free deployment only if practical.
-   [ ] Update resume bullets to match verified implementation.

**Acceptance evidence:** A reviewer can clone the repository, follow the
README, run the app, and understand the working demo.

**Day 8 notes / blockers:**

*Add notes here.*

------------------------------------------------------------------------

## 5. Session log

Add one entry after each development session. Keep entries factual and
concise.

  ------------------------------------------------------------------------------
  Date           Session        Work completed  Verification /   Blockers / next
                                                evidence         action
  -------------- -------------- --------------- ---------------- ---------------
  2026-12-19     Planning       Defined project Planning         Begin Day 1
                                purpose, MVP    decisions        environment
                                capabilities,   documented;      verification.
                                architecture    implementation   
                                direction,      not yet          
                                stack, and      verified.        
                                eight-day                        
                                target.                          
                                Prepared                         
                                roadmap and                      
                                progress                         
                                tracker.                         

  ------------------------------------------------------------------------------

### Session entry template

``` text
Date:
Day / feature:
Time spent:

Implemented:
- 

Files changed:
- 

Commands run:
- 

Verification:
- 

Issues / decisions:
- 

Next step:
- 
```

------------------------------------------------------------------------

## 6. Technical decisions and change log

Record important changes so the project does not drift or accumulate
unnecessary dependencies.

  -----------------------------------------------------------------------
  Date              Decision / change Reason            Impact
  ----------------- ----------------- ----------------- -----------------
  2026-12-19        Modular monolith  Appropriate for a One backend
                    selected          small, integrated application with
                                      MVP               clear modules

  2026-12-19        PostgreSQL        Relational        Qdrant/Redis
                    selected as       student and       remain supporting
                    source of truth   business data     infrastructure

  2026-12-19        LangGraph         Stateful routing  Do not add
                    selected for      and workflow      another agent
                    orchestration     checkpoints       framework

  2026-12-19        Eight-day MVP     Time constraint   Defer stretch and
                    scope adopted     of 2--3 hours/day enterprise
                                                        features
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 7. Bugs and blockers

  ID    Date   Issue                                     Severity   Status   Resolution
  ----- ------ ----------------------------------------- ---------- -------- ------------
  ---   ---    No implementation blockers reported yet   ---        ---      ---

Add an entry when an actual issue appears. Do not use this table for
hypothetical risks; keep those in the roadmap.

------------------------------------------------------------------------

## 8. Verification and quality checklist

### Backend

-   [ ] API contracts and status codes are consistent.
-   [ ] Database access is asynchronous where intended.
-   [ ] Migrations work from a clean database.
-   [ ] Errors are handled and logged.
-   [ ] Secrets are read from environment configuration.

### AI and retrieval

-   [ ] LLM output is schema-validated.
-   [ ] Business rules do not depend on free-form LLM decisions.
-   [ ] Retrieved evidence is traceable.
-   [ ] Citations point to real source chunks.
-   [ ] Unsupported answers can be declined.
-   [ ] Model/parser failures are visible.

### Frontend

-   [ ] Main views use real API data.
-   [ ] Loading, empty, and error states exist.
-   [ ] User review actions are explicit.
-   [ ] No fake success states or fabricated metrics.

### Delivery

-   [ ] Docker startup is documented and verified.
-   [ ] README reflects the actual implementation.
-   [ ] Sample data is synthetic or appropriately licensed.
-   [ ] No secrets or confidential documents are committed.
-   [ ] Resume claims match implemented and verified features.

------------------------------------------------------------------------

## 9. Current next action

**Start Day 1 with environment verification.** Run the following in
PowerShell and record the output in this tracker:

``` powershell
python --version
pip --version
node --version
npm --version
docker --version
docker compose version
git --version
ollama --version
nvidia-smi
```

Do not mark an item complete merely because a command was attempted.
Mark it complete after the output has been checked and the relevant
service or capability works.
