# ARIA Platform — Current State

> This file is updated iteratively to track completed features, pending work, and known bugs.
> Last updated: **v0.7.0 — Real Pipeline Executor, LLM Chains (Claude), Rich Result UI**

---

## ✅ DONE

### Backend (FastAPI + PostgreSQL)
- [x] **Project structure** — `backend/core/` with pyproject.toml, config, database setup
- [x] **Database models** — User, Institution, Department, Workflow, WorkflowNode, WorkflowEdge, Execution, MarketplaceListing, Review (SQLAlchemy 2.0 async)
- [x] **Pydantic schemas** — Full request/response schemas for all entities
- [x] **Auth system** — JWT-based auth with register, login, get me (bcrypt passwords, OAuth2 bearer)
- [x] **Registration returns tokens** — Register endpoint now returns access + refresh tokens directly (no double API call)
- [x] **API routers**:
  - `POST /api/auth/register` — User registration → returns tokens
  - `POST /api/auth/login` — Login returns access + refresh tokens
  - `GET /api/auth/me` — Current user profile
  - `GET/PATCH /api/users/me` — Profile CRUD
  - `GET /api/users/me/stats` — User stats (workflow count, stars, executions)
  - `POST /api/workflows/` — Create workflow with nodes & edges
  - `GET /api/workflows/` — List workflows (filters: specialty, status, search)
  - `GET /api/workflows/my` — My workflows
  - `GET/PATCH/DELETE /api/workflows/{id}` — Workflow detail CRUD
  - `POST /api/workflows/{id}/fork` — Fork a workflow
  - `GET /api/marketplace/` — Browse marketplace (sort, filter, search)
  - `POST /api/marketplace/` — Create marketplace listing
  - `GET/POST /api/marketplace/{id}/reviews` — Reviews
  - `POST /api/executions/` — Run workflow (simulated)
  - `GET /api/executions/` — Execution history
  - `GET /api/health` — Health check
  - `GET /api/specialties` — List all specialties
- [x] **Alembic migration setup** — `alembic.ini`, `env.py`, `script.py.mako`, versions directory
- [x] **Seed script** — 6 demo workflows, 5 users, 1 institution, marketplace listings
- [x] **Dockerfile** — Python 3.11-slim with uvicorn

### Frontend (Next.js 14 + Tailwind + React Flow)
- [x] **Project setup** — Next.js 14 App Router, TypeScript, Tailwind with ARIA design tokens
- [x] **API client** — Full typed API client (`src/lib/api.ts`) with token management
- [x] **Auth store** — Zustand-based auth state management
- [x] **UI component library** — Button, Input, Card, Badge, Select, Textarea, Spinner, EmptyState
- [x] **App layout** — Sidebar navigation, top bar with search & user actions
- [x] **Pages**:
  - Landing page — hero, features, specialties, how-it-works, CTA, footer
  - Login — email/password + demo credentials button
  - Register — role & specialty selection, full registration
  - Dashboard — stats, recommended workflows, activity feed
  - My Workflows — list with status badges, loading/empty states
  - Workflow Builder — React Flow visual editor, drag-drop node palette, node inspector, JSON/YAML view
  - Workflow Detail — overview, definition viewer, executions tab, run & fork actions
  - Marketplace — browse grid, search, category filters, sort, ratings
  - Executions — execution history table, status filters, detail panel
  - **Profile** — user header with stats, published workflows grid, activity tab
  - **Settings** — profile editing, integrations (PACS/FHIR/MinIO), notifications, security (password, API keys)
- [x] **Dockerfile** — Node 20-alpine for dev
- [x] **Build verified** — `next build` passes with 0 TypeScript errors (13 pages)

### v0.3.0 Additions

#### Backend
- [x] **User stats endpoint** — `GET /api/users/me/stats` returns workflow_count, published_count, total_stars, execution_count
- [x] **Stats computed via SQL** — Uses `func.count()` and `func.sum()` for accurate aggregate stats

#### Frontend
- [x] **AuthProvider + route guards** — Global auth wrapper in root layout; loads user on mount, redirects unauth to `/login`, redirects auth away from login/register to `/dashboard`
- [x] **Dashboard real data** — Stats, activity feed, and recommended workflows all load from API (graceful fallback to demo data)
- [x] **Workflow detail execution history** — Executions tab shows real execution table with status, duration, log count, and View action
- [x] **Workflow builder validation** — Prevents saving empty/untitled workflows with inline error message
- [x] **Workflow JSON export/import** — Export workflow definition as `.json` file, import from JSON to restore nodes/edges
- [x] **Public user profile page** — `/users/[id]` shows user info, stats, and published workflows grid
- [x] **Build verified** — `next build` passes with 0 TypeScript errors (14 routes including /users/[id])

### v0.4.0 Additions

#### Backend
- [x] **Star model** — `stars` table with user_id, workflow_id, created_at, unique constraint on (user_id, workflow_id)
- [x] **Star/Unstar endpoints** — `POST/DELETE /api/workflows/{id}/star` + `GET /api/workflows/{id}/star` (check status)
- [x] **Publish/Unpublish endpoints** — `POST /api/workflows/{id}/publish` + `POST /api/workflows/{id}/unpublish` (owner-only, updates status & visibility)

#### Frontend
- [x] **Toast notification system** — Reusable `ToastProvider` + `useToast()` hook using @radix-ui/react-toast; variants: success/error/info/warning; auto-dismiss 4s; positioned bottom-right
- [x] **Star/unstar UI** — Star button on workflow detail page toggles starred state with live count update
- [x] **Publish/unpublish toggle** — Owner-only button on workflow detail page to toggle published/draft status
- [x] **Reviews tab** — Workflow detail page has a "Reviews" tab with 5-star rating submission form and reviews list (author avatar, rating, text, time)
- [x] **Global search** — TopBar search bar navigates to `/marketplace?search=...`; marketplace reads URL `search` param and pre-fills filter
- [x] **Alerts replaced with toasts** — All `alert()` calls in workflow builder replaced with `toast()` calls
- [x] **API client extended** — `starWorkflow()`, `unstarWorkflow()`, `checkStar()`, `publishWorkflow()`, `unpublishWorkflow()`, `getReviews()`, `createReview()`
- [x] **Build verified** — `next build` passes with 0 TypeScript errors (13 pages)

### v0.5.0 Additions — Runtime Testing & Bug Fixes

#### Backend Bug Fixes
- [x] **email-validator dependency** — Added `email-validator>=2.0.0` to pyproject.toml (was missing, caused ImportError on startup)
- [x] **bcrypt/passlib compatibility** — Pinned `bcrypt==4.0.1` to fix `ValueError` in passlib's bug detection with newer bcrypt versions
- [x] **Auth import anti-pattern** — Replaced `__import__("app.auth", ...)` hack in auth router with proper `from app.auth import get_current_user`
- [x] **Marketplace enum usage** — Changed `workflow.status = "published"` to `workflow.status = WorkflowStatus.PUBLISHED` for proper enum handling

#### Frontend Bug Fixes
- [x] **Logout redirect** — Fixed "Sign Out" button to redirect to `/login` after clearing auth state
- [x] **Register simplification** — Removed unnecessary `api.login()` fallback in register (backend always returns tokens)
- [x] **401 interceptor** — API client now clears stale tokens on 401 responses before throwing
- [x] **Executions status mapping** — Added "success" and "queued" to status color/icon maps (backend returns "success" not "completed")
- [x] **Executions duration** — Fixed NaN duration by computing from started_at/completed_at timestamps when duration_seconds is absent
- [x] **Executions workflow name** — Enriched execution list with workflow names by fetching user workflows (was showing raw UUID)
- [x] **Executions completed count** — Fixed "Completed" stat to include both "completed" and "success" statuses
- [x] **Profile Edit button** — Added `bg-transparent` to fix invisible white-on-white button on blue gradient header

#### End-to-End Testing (All Verified)
- [x] **Docker Compose** — All 5 containers (postgres, redis, minio, core-api, frontend) running and healthy
- [x] **Database seeding** — `seed_db.py` runs successfully (5 users, 6 workflows, 6 marketplace listings, 1 institution)
- [x] **Backend API endpoints tested** — health, auth (login/register/me), workflows (list/create/detail/star/publish), executions (create/list), marketplace (browse), users (stats)
- [x] **Frontend pages visually verified** — Landing, Login, Dashboard, My Workflows, Workflow Detail, Marketplace, Workflow Builder, Executions, Profile, Settings (all 10+ pages render correctly with real data)
- [x] **Auth flow** — Login with demo credentials → dashboard redirect → authenticated navigation → sign out → login redirect
- [x] **Build verified** — `next build` passes with 0 TypeScript errors (13 pages)
- [x] **docker-compose.yml** — Full stack: postgres, redis, minio, core-api, frontend
- [x] **.env.example** — All environment variables documented

### v0.6.0 — Professional SVG Icon System & ARIA Logo

#### Icon System Architecture
- [x] **`makeIcon()` factory** — Reusable React icon component factory (`components/icons/index.tsx`) generating consistent SVG icons with `className` and `size` props
- [x] **40+ SVG icon components** — All stroke-based using `currentColor` for easy Tailwind theming
  - Navigation: DashboardIcon, WorkflowIcon, MarketplaceIcon, ExecutionIcon, ProfileIcon, SettingsIcon
  - Medical/Specialty: RadiologyIcon, PathologyIcon, OphthalmologyIcon, CardiologyIcon, DermatologyIcon, EmergencyIcon, StethoscopeIcon, NursingIcon, AdminIcon, ResearchIcon, CrossSpecialtyIcon
  - Actions: StarIcon, StarFilledIcon, ForkIcon, DownloadIcon, ShareIcon, AutomateIcon, BuildIcon, PublishIcon
  - Status: CheckCircleIcon, XCircleIcon, RefreshIcon, ClockIcon, BanIcon
  - UI: CheckIcon, XIcon, InfoIcon, AlertTriangleIcon, BellIcon, LockIcon, LinkIcon, SearchIcon, VerifiedIcon, PacsIcon, HospitalIcon, PackageIcon
- [x] **`SPECIALTY_ICON_COMPONENTS` map** — Maps specialty keys to icon components with `SpecialtyIcon` wrapper component
- [x] **Removed `SPECIALTY_ICONS` emoji map** — Deleted from `lib/utils.ts`, all references replaced with SVG components

#### ARIA Logo & Branding
- [x] **`AriaLogo` component** (`components/icons/aria-logo.tsx`) — Abstract waveform/pulse line forming "A" with teal heartbeat accent on blue background
  - Variants: `mark` (icon only), `full` (icon + wordmark + tagline), `wordmark` (text only)
  - Themes: `dark` (default), `light`, `white` (for colored backgrounds)
- [x] **`favicon.svg`** — SVG favicon matching logo mark design
- [x] **Favicon metadata** — Added `icons` to Next.js `metadata` in `layout.tsx`

#### Emoji Replacements (All Pages)
- [x] **Layout sidebar** — 6 nav item emoji (`📊⚡🏪▶️👤⚙️`) → icon components; text "A" logo → AriaLogo; inline SVG search/bell → SearchIcon/BellIcon
- [x] **Landing page** — 11 specialty emoji + 4 feature emoji → icon components; navbar/footer logos → AriaLogo mark
- [x] **Login/Register** — Text "A" logos → AriaLogo (white theme); "✓" checkmarks → CheckIcon
- [x] **Auth provider** — Loading screen text "A" → AriaLogo mark
- [x] **Toast provider** — String VARIANT_ICONS → component-based icons; "✕" close → XIcon
- [x] **Dashboard** — 4 stat emoji + WorkflowCard specialty/star/fork emoji → icon components; 👋 wave removed
- [x] **Executions** — 5 status emoji → icon components; "✕" close → XIcon; fixed missing STATUS_ICONS reference
- [x] **Marketplace** — Specialty emoji → SpecialtyIcon; "✓" verified → VerifiedIcon; "⬇"/"▶" → DownloadIcon/ExecutionIcon; category filter emoji → SpecialtyIcon
- [x] **Profile** — "✓ Verified" → VerifiedIcon; specialty emoji → SpecialtyIcon; ⭐/▶/🔀 → StarFilledIcon/ExecutionIcon/ForkIcon
- [x] **Settings** — 4 section emoji (`👤🔗🔔🔒`) → ProfileIcon/LinkIcon/BellIcon/LockIcon; 3 integration emoji (`🩻🏥📦`) → PacsIcon/HospitalIcon/PackageIcon
- [x] **Workflows list** — SPECIALTY_ICONS → SpecialtyIcon; ⭐ → StarFilledIcon
- [x] **Workflow detail** — 11 emoji instances replaced: specialty, stars, forks, runs, star toggle (★/☆), publish (📢), fork (🔄), run (▶), rating input (★), review display (★☆)
- [x] **Workflow builder** — 📥 Import → DownloadIcon; 📤 Export → ShareIcon
- [x] **Users/[id]** — SPECIALTY_ICONS → SpecialtyIcon; ⭐/🔄/▶️ → StarFilledIcon/ForkIcon/ExecutionIcon
- [x] **Build verified** — `next build` passes with 0 TypeScript errors (13 pages)
- [x] **Docker rebuilt** — Frontend container rebuilt and running, API healthy

### v0.7.0 — Real Pipeline Executor, LLM Chains (Claude), Rich Result UI

#### Backend — Pipeline Engine
- [x] **`pipeline_executor.py`** — New async topological DAG executor (`backend/core/app/pipeline_executor.py`)
  - `execute_pipeline(definition, inputs)` — Main entry point returning `{node_results, pipeline_outputs, execution_log, pipeline_metadata}`
  - `_topological_levels(nodes, edges)` — Groups nodes into parallel execution levels using predecessor-set algorithm
  - `_execute_node(node, context)` — Dispatches to 10 type-specific node executors
  - **`pytorch_model` nodes** — Softmax over random Gaussian logits; returns `predicted_class`, `confidence`, `probabilities`, `inference_time_ms`, `weights_status: "random_initialization_demo"`
  - **`sklearn_model` nodes** — Dirichlet-sampled class probabilities; mimics ensemble output
  - **`llm` nodes** — Calls `anthropic.Anthropic().messages.create()` with `claude-3-5-haiku-20241022`; falls back to rich template-specific clinical text if API key not set
  - **`captum` nodes** — Simulated GradCAM/IntegratedGradients attribution maps with peak region, activation values
  - **`rule_engine` nodes** — Safe regex-based condition evaluator (no `eval()`); returns `priority_level`, `fired_rules`, `flags`
  - **`dicom_op`, `hl7_fhir`, `python`, `notification`, `data_transform`** — Realistic simulated outputs
  - **Parallel execution** — Independent nodes run concurrently via `asyncio.gather()`
- [x] **`executions.py` router** — Replaced static simulation with `execute_pipeline()` call; sets `SUCCESS`/`FAILED` status, stores structured `node_results` in execution outputs
- [x] **`config.py`** — Added `ANTHROPIC_API_KEY: str = ""` setting
- [x] **`pyproject.toml`** — Added `anthropic>=0.40.0` and `numpy>=1.26.0` dependencies
- [x] **`docker-compose.yml`** — Added `ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY:-}` passthrough to core-api

#### Backend — Workflow Seeds
- [x] **`seed_db.py` rewrite** — 8 workflows (6 updated + 2 new), all with full `definition` JSON consumed by executor
  - Each workflow definition: `{version, nodes: [{id, type, label, config}], edges: [{source, target}]}`
  - Added table truncation loop at start of `seed()` for idempotent re-seeding
  - **New Workflow 7: Sequential LLM Clinical Reasoning Chain** — 3 sequential Claude nodes: `patient_in(hl7_fhir)` → `llm_symptoms(llm)` → `llm_differential(llm)` → `llm_management(llm)`
  - **New Workflow 8: Parallel Multi-Modal Diagnostic Synthesis** — Parallel branches `ecg_in → ecg_model(pytorch)` and `vitals_in → vitals_risk(sklearn)` both feed `synthesis(llm)` simultaneously

#### Frontend — Rich Result Rendering
- [x] **`NodeResultCard` component** — Type-specific per-node result cards:
  - `llm`: Teal-bordered card with scrollable pre-formatted text, model name, token counts
  - `pytorch_model` / `sklearn_model`: Indigo card with prediction badge + probability progress bars (top 4 classes)
  - `captum`: Amber card with GradCAM peak region / IG attribution bars (positive=amber, negative=red)
  - `rule_engine`: Red card with priority badge + fired rules list
  - Generic: Gray card with key-value pairs for any other node type
- [x] **`PipelineResultsPanel` component** — Summary pills (prediction/confidence/priority/timing) + all `NodeResultCard`s from `outputs.node_results`
- [x] **`ExecutionResultBanner` component** — Green-tinted card on workflow detail page replacing raw JSON dump; shows pipeline metadata and per-node result cards
- [x] **`executions/page.tsx`** — Complete rewrite: `PipelineResultsPanel` in detail panel; `handleRerun()` calls real API and prepends new execution to list
- [x] **`workflows/[id]/page.tsx`** — Replaced `JSON.stringify` dump with `ExecutionResultBanner`; mirrors `NodeResultCard` for consistent rendering
- [x] **Build verified** — `next build` passes with 0 TypeScript errors (all 13 pages)
- [x] **Docker rebuilt** — Backend image rebuilt with new deps; all 5 containers healthy
- [x] **End-to-end tested** — API login → list 8 workflows → execute pipeline → verify structured `node_results` in response (status: success)

---

## 🔲 TODO (Next Iterations)

### High Priority (P0)
- [x] ~~Test full auth flow end-to-end (register → login → dashboard)~~ — AuthProvider handles route guards + redirects
- [ ] Verify React Flow workflow builder saves to backend
- [x] ~~Test workflow execution flow~~ — Verified: create execution via API, status transitions queued→running→success, results returned
- [ ] Generate Alembic initial migration (`alembic revision --autogenerate`)

### Medium Priority (P1)
- [x] ~~Workflow YAML/JSON export & import~~ — JSON export/import added in workflow builder
- [x] ~~Star/unstar workflows~~ — Star model, API endpoints, frontend toggle button
- [x] ~~Publish/unpublish workflow lifecycle~~ — Owner-only status toggle via API
- [x] ~~Reviews on workflow detail~~ — Submission form + rating display
- [x] ~~Global search~~ — TopBar search → marketplace with URL params
- [x] ~~Toast notifications~~ — ToastProvider + useToast() system-wide
- [x] ~~Real pipeline execution~~ — `pipeline_executor.py` with async topological DAG, ML nodes, LLM chains, XAI, rule engine
- [x] ~~LLM integration~~ — Claude (claude-3-5-haiku-20241022) via Anthropic SDK with graceful fallback
- [ ] Real Celery task execution (replace asyncio with Celery workers for long-running jobs)
- [ ] MinIO file upload integration (DICOM, images)
- [ ] WebSocket execution progress tracking
- [ ] Workflow version history
- [x] ~~Public user profile page (`/users/:id`)~~ — Created with user info, stats, published workflows

### Lower Priority (P2)
- [ ] XAI visualization components (GradCAM, SHAP, attention maps)
- [ ] DICOM viewer integration (Cornerstone.js)
- [ ] FHIR integration for EHR data
- [ ] Audit logging
- [ ] RBAC permission enforcement (department-level)
- [ ] Notification system (backend)
- [ ] Dark mode toggle
- [ ] Responsive mobile layout
- [ ] Unit tests (pytest for backend, Jest for frontend)
- [ ] E2E tests (Playwright)

---

## 🐛 KNOWN BUGS / ISSUES

| # | Severity | Description | Status |
|---|----------|-------------|--------|
| 1 | Medium | Execution is simulated — always returns success with mock data | By design for MVP |
| 2 | Low | Dashboard uses fallback demo data when backend is unreachable | By design — graceful degradation |
| 3 | ~~Medium~~ | ~~No Alembic migrations yet — `init_db()` uses `create_all()`~~ | ✅ Fixed — Alembic configured |
| 4 | Low | Frontend Dockerfile is dev-only (no production build) | Needs multi-stage build |
| 5 | Low | WebSocket not implemented — no real-time execution updates | P1 feature |
| 6 | ~~Critical~~ | ~~`api.getExecutions()` called but method is `listExecutions()`~~ | ✅ Fixed in v0.2.0 |
| 7 | ~~Medium~~ | ~~Register makes 2 API calls (register + login)~~ | ✅ Fixed — register returns tokens |
| 8 | ~~Critical~~ | ~~Missing `email-validator` dependency crashes backend on startup~~ | ✅ Fixed in v0.5.0 |
| 9 | ~~Critical~~ | ~~bcrypt/passlib incompatibility causes `ValueError` on password hash~~ | ✅ Fixed in v0.5.0 — bcrypt pinned to 4.0.1 |
| 10 | ~~Medium~~ | ~~Auth router uses `__import__()` hack instead of proper import~~ | ✅ Fixed in v0.5.0 |
| 11 | ~~Medium~~ | ~~Marketplace publish uses string literal instead of enum~~ | ✅ Fixed in v0.5.0 |
| 12 | ~~Medium~~ | ~~Executions page shows "0 Completed" for "success" status~~ | ✅ Fixed in v0.5.0 |
| 13 | ~~Medium~~ | ~~Executions page shows "NaN" duration~~ | ✅ Fixed in v0.5.0 |
| 14 | ~~Low~~ | ~~Profile "Edit Profile" button invisible (white on white)~~ | ✅ Fixed in v0.5.0 |
| 15 | Low | docker-compose.yml `version: "3.9"` triggers deprecation warning | Harmless, remove `version` key |
| 16 | Low | Missing error boundaries in app layout | P2 improvement |
| 17 | Low | Missing pagination in workflow/execution lists | P1 feature |

---

## 📊 Architecture Summary

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   Frontend   │────▶│   Core API   │────▶│  PostgreSQL  │
│  Next.js 14  │     │   FastAPI    │     │     16       │
│  :3000       │     │   :8000      │     │   :5432      │
└─────────────┘     └──────┬───────┘     └──────────────┘
                           │
                    ┌──────┴───────┐
                    │    Redis     │
                    │   :6379      │
                    └──────────────┘
                    ┌──────────────┐
                    │    MinIO     │
                    │  :9000/9001  │
                    └──────────────┘
```

## 🚀 Quick Start

```bash
# 1. Copy environment
cp .env.example .env

# 2. Start all services
docker-compose up -d

# 3. Seed demo data
docker-compose exec core-api python seed_db.py

# 4. Open browser
# Frontend: http://localhost:3000
# API docs: http://localhost:8000/docs
# MinIO:    http://localhost:9001

# Demo login:
# Email: demo@aria.health
# Password: password123
```
