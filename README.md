# EduFin Assist

AI-powered education and financial services workflow assistant built for education counsellors. Combines document intelligence, hybrid RAG, deterministic eligibility/loan rules, and stateful LangGraph orchestration in a local-first modular monolith.

> **Decision support only:** EduFin Assist does not approve admissions, guarantee scholarships, or underwrite loans. All synthetic data is labelled as demo/synthetic.

---

## Features Implemented (8 / 8 MVP)

| # | Feature | Capabilities |
|---|---|---|
| 1 | **Student Profiles & Document AI** | Student CRUD, PDF/DOCX upload, PyMuPDF/python-docx parsing, local Ollama extraction (`qwen3:4b`), missing-field detection, human review/correction |
| 2 | **Knowledge Base & Hybrid RAG** | Token chunking, `all-MiniLM-L6-v2` embeddings, Qdrant + BM25 + Reciprocal Rank Fusion (RRF), grounded answers with source citations & insufficient-evidence abstention |
| 3 | **University Intelligence** | University/programme catalogue, AND/OR requirement groups, academic & language test record verification, deterministic eligibility & matching |
| 4 | **Scholarship Intelligence** | Scholarship catalogue, nationality/residency/financial-need eligibility profiles, deterministic evaluation, deadlines & policy verification warnings |
| 5 | **Financial Intelligence** | Lenders, loan products, versioned policies, deterministic EMI/processing-fee calculators, strict no-currency-conversion comparisons |
| 6 | **LangGraph Orchestration** | Compiled `StateGraph` coordinating university, scholarship, finance, and optional RAG nodes with partial-failure capture, event tracing, and human review gating |
| 7 | **Counsellor Dashboard** | Unified React UI with live KPIs across all modules, recent students/assessments, awaiting-review counters, and quick actions |
| 8 | **Testing & Documentation** | 56 passing pytest unit tests, ESLint (0 errors, 0 warnings), clean Vite production build, idempotent seed scripts, and synthetic test documents |

---

## Tech Stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x (async), Alembic, asyncpg, LangGraph
- **Frontend:** React, JavaScript, Vite, Tailwind CSS v4, React Router, TanStack Query, Axios, Lucide React
- **Data & Infra:** PostgreSQL 17, Redis 7, Qdrant (via Docker Compose)
- **AI / Retrieval:** Ollama (`qwen3:4b`), Sentence Transformers (`all-MiniLM-L6-v2`), BM25, RRF, PyMuPDF, python-docx

---

## Local Setup

### 1. Start Infrastructure
```powershell
docker compose up -d
```
Services: PostgreSQL (`127.0.0.1:5432`), Redis (`127.0.0.1:6379`), Qdrant (`127.0.0.1:6333`).

### 2. Backend
```powershell
cd backend
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m scripts.seed_demo_data
.\.venv\Scripts\python.exe -m scripts.seed_financial_catalogue
.\.venv\Scripts\uvicorn.exe app.main:app --reload
```
API docs: `http://127.0.0.1:8000/docs`

### 3. Frontend
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```
App UI: `http://localhost:5173`

### 4. Local LLM (for Feature 1 AI extraction & Feature 2 RAG)
Install Ollama on the host and pull `qwen3:4b`.

---

## Key API Routes (`/api/v1`)

- **Students & Records:** `/students`, `/students/{id}/documents`, `/students/{id}/academic-records`, `/students/{id}/language-tests`
- **Knowledge RAG:** `/knowledge/documents`, `/knowledge/query`
- **University:** `/universities`, `/students/{id}/programmes/{pid}/eligibility`, `/students/{id}/programme-matches`
- **Scholarship:** `/scholarships`, `/students/{id}/scholarships/{sid}/eligibility`, `/students/{id}/scholarship-matches`
- **Finance:** `/lenders`, `/loan-products`, `/students/{id}/loan-comparisons`, `/loans/estimate`
- **Assessments (LangGraph):** `/assessments`, `/assessments/{id}`, `/assessments/{id}/review`

---

## Verification Results

```text
pytest tests -v          -> 56 passed, 1 warning (sandbox cache warning)
npm.cmd run lint         -> 0 errors, 0 warnings
npm.cmd run build        -> succeeded (vite build)
alembic current / head   -> d9e2a4b7c105 (head)
```

---

## Synthetic Test Data

- Demo seed scripts: `backend/scripts/seed_demo_data.py` (15 rich + 5 bare students, 5 universities, 15 programmes, 30 scholarships) and `backend/scripts/seed_financial_catalogue.py` (5 lenders, 7 loan products, 2 policies).
- Sample PDF/DOCX documents for AI extraction & RAG testing are in `docs/Test/`.

## Known Limitations (Pre-Production Backlog)

- Authentication / RBAC and hardened upload validation are not yet implemented (use synthetic data only).
- AI extraction uses synchronous requests and requires human review due to potential LLM inaccuracies.
- Automated tests focus primarily on unit/rule logic; full DB/API integration test coverage and RAG citation precision evaluation remain backlog items.
