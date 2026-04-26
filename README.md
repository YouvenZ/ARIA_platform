# ARIA — Augmented Real-time Intelligent Assistant for Healthcare

> **"Build. Share. Heal."**

ARIA is an AI-powered healthcare workflow platform that lets clinicians, researchers, and developers **create, discover, share, and automate AI pipelines** — without needing deep software engineering expertise. Think HuggingFace meets Netflix for healthcare AI, with a built-in marketplace and full medical interoperability (DICOM, HL7 FHIR).

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Workflow Catalog](#workflow-catalog)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Environment Variables](#environment-variables)
  - [Run with Docker Compose](#run-with-docker-compose)
  - [Run Locally (Development)](#run-locally-development)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Security & Compliance](#security--compliance)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

Healthcare AI is fragmented, inaccessible, and under-deployed. ARIA closes the gap between powerful AI models and the clinicians who need them by providing:

| Problem | ARIA's Solution |
|---|---|
| Clinicians unaware of available AI tools | Curated marketplace with specialty-based discovery |
| Deployment requires engineering expertise | No-code workflow builder + one-click execution |
| Siloed, disconnected AI tools | Unified execution engine with shared pipeline registry |
| No interoperability with hospital systems | Native DICOM, HL7 FHIR, PACS, RIS support |
| No incentive for developers to build healthcare AI | Marketplace with developer profiles and commissions |

### Target Users

| Persona | Use Case |
|---|---|
| Radiologist | Pre-screen 200+ scans/day, auto-draft reports |
| ER Nurse | Triage scoring, shift handoff, drug interaction alerts |
| Ophthalmologist | Diabetic retinopathy screening at scale |
| Pathologist | Histopathology AI, Ki-67 scoring pipelines |
| Hospital Admin | ICD coding assistant, scheduling optimization |
| AI Researcher / Data Scientist | Deploy trained models directly to clinical use |
| Freelance ML Developer | Monetize healthcare AI expertise via the marketplace |

---

## Key Features

### Workflow Engine
- Define pipelines in **YAML/JSON** as directed acyclic graphs (DAGs)
- Node types: Python scripts, PyTorch models, ONNX, LLM calls, rule engines, DICOM I/O
- AI-assisted workflow generation from plain-text descriptions
- Schedule workflows or trigger on-demand

### Marketplace & Community
- Browse, fork, and publish workflows by medical specialty
- Developer profiles with ratings and usage stats
- Institutional workflow libraries with access control

### Medical Standards Layer
- DICOM ingestion and export
- HL7 FHIR patient data connectors
- PACS / RIS integration hooks

### Explainability (XAI)
- GradCAM heatmaps for image classification models
- Captum-based attribution scoring
- Audit trail for every execution

### Multi-Provider LLM Support
- Provider-agnostic via **LiteLLM**
- Supports: Anthropic Claude, OpenAI GPT, Groq, Together AI, Gemini, Azure, Ollama (self-hosted)
- Switch provider with a single environment variable

---

## Architecture

```
┌────────────────────────────────────────────────────────────┐
│                      ARIA PLATFORM                         │
│                                                            │
│  ┌──────────────┐   ┌───────────────┐   ┌──────────────┐  │
│  │  Next.js 14  │   │  FastAPI Core │   │  Workflow    │  │
│  │  Frontend    │──▶│  REST API     │──▶│  Engine      │  │
│  │  (Port 3000) │   │  (Port 8000)  │   │  (Python)    │  │
│  └──────────────┘   └───────────────┘   └──────────────┘  │
│                             │                              │
│         ┌───────────────────┼──────────────────┐           │
│         ▼                   ▼                  ▼           │
│  ┌─────────────┐   ┌──────────────┐   ┌──────────────┐    │
│  │ PostgreSQL  │   │    Redis     │   │    MinIO     │    │
│  │  (Port 5432)│   │ (Port 6379)  │   │ (Port 9000)  │    │
│  │  Primary DB │   │ Queue/Cache  │   │ File Storage │    │
│  └─────────────┘   └──────────────┘   └──────────────┘    │
│                                                            │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              LiteLLM (Multi-Provider LLM)            │  │
│  │  Anthropic · OpenAI · Groq · Together · Gemini       │  │
│  │  Azure · Ollama (self-hosted)                        │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────┘
```

All services are orchestrated via **Docker Compose** on a shared `aria-network` bridge.

---

## Tech Stack

### Backend
| Layer | Technology |
|---|---|
| API Framework | FastAPI 0.110+ (async) |
| ORM | SQLAlchemy 2.0 (async) + asyncpg |
| Database | PostgreSQL 16 |
| Cache / Queue | Redis 7 |
| Object Storage | MinIO (S3-compatible) |
| Auth | JWT (python-jose) + bcrypt |
| Migrations | Alembic |
| LLM Orchestration | LiteLLM |
| Task Queue | Celery + Redis |
| Settings | Pydantic Settings |

### Frontend
| Layer | Technology |
|---|---|
| Framework | Next.js 14 (App Router) |
| Language | TypeScript 5 |
| Styling | Tailwind CSS 3 |
| UI Primitives | Radix UI |
| Workflow Visualization | React Flow |
| Charts | Recharts |
| State Management | Zustand |

### Infrastructure
| Component | Technology |
|---|---|
| Containerization | Docker + Docker Compose |
| Runtime | Python 3.11+ |
| Node.js | 18+ |

---

## Workflow Catalog

ARIA ships with **30+ pre-built clinical workflows** across 14 specialties:

| Specialty | Workflows |
|---|---|
| **Radiology** | Chest X-Ray Pre-Screening, Parallel Diagnostic Synthesis |
| **Pathology** | Pathology Suite, Path Scanner |
| **Ophthalmology** | Ophthalmology Suite, Retina Counter |
| **Cardiology** | Cardiology Suite |
| **Neurology** | Neurology Suite, GCS Calculator, Stroke Risk |
| **Emergency** | Emergency Suite, Triage Flag, qSOFA Calculator |
| **Pediatrics** | Pediatrics Suite, Growth Plotter |
| **Pharmacy** | Pharmacy Suite, Rx Interaction Checker |
| **Nursing** | Nursing Suite |
| **Cross-Specialty** | Lab Flagr, Vitals Trend, MELD Calculator, Wells PE, Clinical Reasoning Chain, Consult Scribe, Medical Record Guard |
| **Research** | Research Suite |

Each workflow follows the `ClinicalWorkflow` abstract base class, returning a standardized `WorkflowResult` with `status`, `data`, and `artifacts`.

---

## Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (recommended)
- Or: Python 3.11+, Node.js 18+, PostgreSQL 16, Redis 7

### Environment Variables

Copy the example and fill in your API keys:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `LLM_PROVIDER` | Yes | LLM backend: `anthropic`, `openai`, `groq`, `together`, `gemini`, `ollama` |
| `ANTHROPIC_API_KEY` | If using Anthropic | Your Anthropic API key |
| `OPENAI_API_KEY` | If using OpenAI | Your OpenAI API key |
| `GROQ_API_KEY` | If using Groq | Your Groq API key |
| `TOGETHER_API_KEY` | If using Together | Your Together API key |
| `GEMINI_API_KEY` | If using Gemini | Your Google Gemini API key |
| `LLM_BASE_URL` | If using Ollama | e.g. `http://localhost:11434` |
| `SECRET_KEY` | Yes (prod) | JWT signing secret — **change in production** |
| `HF_TOKEN` | Optional | Hugging Face token for gated models |

> **Note:** Database, Redis, and MinIO credentials default to development values in `docker-compose.yml`. Override them for any non-local deployment.

### Run with Docker Compose

```bash
# 1. Clone the repository
git clone <repo-url>
cd HSIL_Hackathon

# 2. Configure environment
cp .env.example .env
# Edit .env with your LLM API keys

# 3. Start all services
docker compose up --build

# 4. Seed the database (first run only)
docker compose exec core-api python seed_db.py
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API (Swagger UI) | http://localhost:8000/docs |
| API (ReDoc) | http://localhost:8000/redoc |
| MinIO Console | http://localhost:9001 |

### Run Locally (Development)

**Backend:**

```bash
cd backend/core

# Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -e ".[dev]"

# Apply database migrations
alembic upgrade head

# Seed initial data (optional)
python seed_db.py

# Start the API server
uvicorn app.main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

---

## API Reference

The full interactive API documentation is available at **http://localhost:8000/docs** when the backend is running.

### Core Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/auth/register` | Register a new user |
| `POST` | `/api/auth/login` | Obtain JWT access token |
| `GET` | `/api/workflows` | List all workflows |
| `POST` | `/api/workflows` | Create a new workflow |
| `GET` | `/api/workflows/{id}` | Get workflow details |
| `POST` | `/api/executions` | Execute a workflow |
| `GET` | `/api/executions/{id}` | Get execution results |
| `GET` | `/api/marketplace` | Browse marketplace listings |
| `GET` | `/api/users/{id}` | Get user profile |
| `GET` | `/api/specialties` | List all medical specialties |

---

## Project Structure

```
HSIL_Hackathon/
├── backend/
│   └── core/                   # FastAPI application
│       ├── app/
│       │   ├── main.py         # App entry point, CORS, router registration
│       │   ├── config.py       # Pydantic settings (env-driven)
│       │   ├── database.py     # SQLAlchemy async engine
│       │   ├── auth.py         # JWT auth utilities
│       │   ├── pipeline_executor.py  # Workflow execution runtime
│       │   ├── input_parser.py # Input validation & parsing
│       │   ├── models/         # SQLAlchemy ORM models
│       │   ├── routers/        # API route handlers
│       │   │   ├── auth.py
│       │   │   ├── users.py
│       │   │   ├── workflows.py
│       │   │   ├── marketplace.py
│       │   │   ├── executions.py
│       │   │   └── files.py
│       │   └── schemas/        # Pydantic request/response schemas
│       ├── alembic/            # Database migrations
│       ├── seed_db.py          # Database seeder
│       ├── Dockerfile
│       └── pyproject.toml
│
├── frontend/                   # Next.js 14 application
│   └── src/
│       ├── app/                # App Router pages
│       │   ├── dashboard/
│       │   ├── workflows/      # Workflow builder & detail pages
│       │   ├── marketplace/
│       │   ├── executions/
│       │   ├── users/[id]/
│       │   ├── login/
│       │   └── register/
│       ├── components/
│       │   ├── ui/             # Shared UI primitives
│       │   └── shared/         # App-wide components (layout, auth, toasts)
│       ├── lib/
│       │   ├── api.ts          # Typed API client
│       │   └── utils.ts
│       └── stores/
│           └── auth.ts         # Zustand auth store
│
├── workflows/                  # Clinical workflow library (Python)
│   ├── base.py                 # ClinicalWorkflow abstract base + WorkflowResult
│   ├── llm_config.py           # LiteLLM provider config
│   ├── chest_xray_dx.py
│   ├── cardiology_suite.py
│   ├── radiology_suite.py
│   └── ...                     # 30+ specialty workflows
│
├── docker-compose.yml          # Full-stack service orchestration
├── .env.example                # Environment variable template
└── README.md
```

---

## Security & Compliance

- **Authentication:** JWT with short-lived access tokens (30 min) and refresh tokens (7 days)
- **Password Hashing:** bcrypt
- **CORS:** Restricted to configured origins
- **Secrets:** All credentials via environment variables — never hardcoded
- **Compliance Target:** HIPAA-aligned design; on-premise deployable for full data residency
- **Audit Trail:** Every workflow execution is logged with user, timestamp, inputs, and outputs

> **Production checklist:**
> - Replace `SECRET_KEY` with a cryptographically secure random value
> - Set `DEBUG=false`
> - Restrict `CORS_ORIGINS` to your production domain
> - Use a managed PostgreSQL instance with SSL
> - Enable MinIO TLS

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-new-workflow`
3. Follow the `ClinicalWorkflow` base class contract for new workflows
4. Add tests under `backend/core/` (pytest)
5. Open a pull request with a clear description of the change

### Adding a New Workflow

```python
# workflows/my_workflow.py
from workflows.base import ClinicalWorkflow, WorkflowResult, WorkflowStatus, InputType

class MyWorkflow(ClinicalWorkflow):
    name = "My Clinical Workflow"
    description = "What it does."
    icon = "stethoscope"
    input_types = [InputType.TEXT]

    def validate_input(self, data: dict) -> bool:
        return bool(data.get("text"))

    def execute(self, data: dict) -> WorkflowResult:
        # ... your logic ...
        return WorkflowResult(
            workflow_id=self.name,
            status=WorkflowStatus.SUCCESS,
            data={"result": "..."},
        )
```

---

## License

This project was built for the **HSIL Hackathon**. See [LICENSE](LICENSE) for details.

---

<div align="center">
  <strong>ARIA</strong> — Augmented Real-time Intelligent Assistant for Healthcare<br/>
  <em>Build. Share. Heal.</em>
</div>
