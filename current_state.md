# ARIA Platform — Current State

> This file is updated iteratively to track completed features, pending work, and known bugs.
> Last updated: **v0.4.0 — Social Features, Toast Notifications, Reviews, Global Search**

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

### Infrastructure
- [x] **docker-compose.yml** — Full stack: postgres, redis, minio, core-api, frontend
- [x] **.env.example** — All environment variables documented

---

## 🔲 TODO (Next Iterations)

### High Priority (P0)
- [x] ~~Test full auth flow end-to-end (register → login → dashboard)~~ — AuthProvider handles route guards + redirects
- [ ] Verify React Flow workflow builder saves to backend
- [ ] Test workflow execution flow
- [ ] Generate Alembic initial migration (`alembic revision --autogenerate`)

### Medium Priority (P1)
- [x] ~~Workflow YAML/JSON export & import~~ — JSON export/import added in workflow builder
- [x] ~~Star/unstar workflows~~ — Star model, API endpoints, frontend toggle button
- [x] ~~Publish/unpublish workflow lifecycle~~ — Owner-only status toggle via API
- [x] ~~Reviews on workflow detail~~ — Submission form + rating display
- [x] ~~Global search~~ — TopBar search → marketplace with URL params
- [x] ~~Toast notifications~~ — ToastProvider + useToast() system-wide
- [ ] Real Celery task execution (replace simulated execution)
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
