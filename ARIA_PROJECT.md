# ARIA — Augmented Real-time Intelligent Assistant for Healthcare

> **"Forging the future of healthcare, one workflow at a time."**

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [App Name & Branding](#2-app-name--branding)
3. [Problem Statement](#3-problem-statement)
4. [Solution — The ARIA Vision](#4-solution--the-aria-vision)
5. [Target Users & Personas](#5-target-users--personas)
6. [Core Features](#6-core-features)
7. [Medical Standards & Interoperability](#7-medical-standards--interoperability)
8. [Technical Architecture](#8-technical-architecture)
9. [Tech Stack (Detailed)](#9-tech-stack-detailed)
10. [Data Model (High-Level)](#10-data-model-high-level)
11. [UI/UX Design System](#11-uiux-design-system)
12. [Page-by-Page UI/UX Breakdown](#12-page-by-page-uiux-breakdown)
13. [Workflow Catalog by Specialty](#13-workflow-catalog-by-specialty)
14. [Security, Privacy & Compliance](#14-security-privacy--compliance)
15. [Deployment Strategy](#15-deployment-strategy)
16. [MVP Scope & Hackathon Roadmap](#16-mvp-scope--hackathon-roadmap)
17. [Pitch Structure](#17-pitch-structure)
18. [Gaps, Risks & Open Questions](#18-gaps-risks--open-questions)
19. [Glossary](#19-glossary)

---

## 1. Project Overview

### Vision

ARIA is an **AI-powered healthcare workflow platform** that combines the best of:

| Inspiration   | What ARIA takes from it                                              |
| ------------- | -------------------------------------------------------------------- |
| **HuggingFace** | Model/pipeline sharing, community profiles, open-source ecosystem  |
| **Netflix**     | Content discovery, personalized recommendations, elegant browsing  |
| **Google**      | Universal search, organization, knowledge indexing                 |
| **N8N**         | Visual node-based workflow builder, automation engine              |
| **Fiverr**      | Marketplace for services, developer profiles, paid commissions     |

ARIA empowers **every healthcare stakeholder** — nurses, radiologists, pathologists, ophthalmologists, administrators, researchers, and data scientists — to **create, discover, share, and automate AI-powered workflows** that seamlessly integrate into existing clinical infrastructure.

### Core Principles

1. **Human-in-the-Loop** — The practitioner retains full control at every step. AI augments; it never decides alone.
2. **Transparency & Explainability (XAI)** — Every AI decision is interpretable and auditable.
3. **Zero Friction Integration** — Native support for DICOM, HL7 FHIR, PACS, RIS, and other medical standards.
4. **Democratized AI** — From plain-text descriptions to production pipelines, anyone can build.
5. **Collaborative Intelligence** — Shared workflows, peer review, institutional knowledge, and marketplace economics.
6. **Privacy-First** — HIPAA/GDPR-compliant, on-premise deployable, end-to-end encrypted.

---

## 2. App Name & Branding

### Name: **ARIA**

- **Acronym**: **A**ugmented **R**eal-time **I**ntelligent **A**ssistant
- **Meaning**: In music, an "aria" is a self-contained, expressive piece — reflecting personalized, self-contained workflows crafted by each practitioner.
- **Sound**: Short, elegant, easy to pronounce in any language, memorable.
- **Tagline Options**:
  - *"Your AI Workflow Companion for Healthcare"*
  - *"Forging the future of healthcare, one workflow at a time."*
  - *"Build. Share. Heal."*

### Brand Identity

- **Primary Color**: Deep Medical Blue (`#1A56DB`) — trust, professionalism
- **Accent Color**: Warm Teal (`#0D9488`) — care, vitality
- **Secondary Accent**: Soft Amber (`#F59E0B`) — innovation, energy
- **Typography**: Inter (UI) / Space Grotesk (headings) — clean, modern, highly legible
- **Logo Concept**: Abstract waveform/pulse line forming the letter "A", conveying life, flow, and intelligence

---

## 3. Problem Statement

### The Healthcare AI Gap

1. **Awareness Gap**: The vast majority of healthcare professionals are unaware of the AI tools and open-source models available today that could directly enhance their clinical practice.
2. **Complexity Barrier**: Even when aware, deploying AI models requires software engineering expertise (Docker, Python environments, GPU configuration, API integration) that most clinicians do not have.
3. **Time Poverty**: Healthcare practitioners are chronically short on time. Manual reporting, triage, documentation, and administrative tasks consume hours that could be spent on patient care.
4. **Fragmented Tools**: Existing AI solutions are siloed — a radiology AI tool here, a pathology tool there — with no unified platform or workflow orchestration layer.
5. **No Bridge Between Research & Clinical Use**: AI healthcare researchers train powerful models, but translating them into clinical-ready pipelines deployable in hospitals remains a massive bottleneck.
6. **No Incentive Layer for Developers**: Data scientists who build healthcare AI solutions have no structured marketplace to offer their work to institutions that need it.
7. **Lack of Standardization**: Most AI tools ignore medical interoperability standards (DICOM, HL7 FHIR, PACS, RIS), making integration with Hospital Information Systems (HIS) painful.

### Who Suffers?

- **Clinicians**: Overwhelmed, fatigued, unable to adopt AI despite its potential.
- **Patients**: Receive less time, less personalized care, and potentially delayed diagnoses.
- **AI Researchers**: Build powerful tools that never reach clinical impact.
- **Hospitals**: Cannot efficiently leverage their own data science teams.

---

## 4. Solution — The ARIA Vision

ARIA is a **unified healthcare AI workflow platform** that solves every layer of the problem:

```
┌─────────────────────────────────────────────────────────┐
│                    ARIA PLATFORM                        │
│                                                         │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  WORKFLOW    │  │  MARKETPLACE │  │  INSTITUTION  │  │
│  │  ENGINE      │  │  & COMMUNITY │  │  MANAGEMENT   │  │
│  │             │  │              │  │               │  │
│  │ • Builder   │  │ • Browse     │  │ • Org Pages   │  │
│  │ • Visual    │  │ • Purchase   │  │ • Services    │  │
│  │   Editor    │  │ • Review     │  │ • Private     │  │
│  │ • YAML/JSON │  │ • Share      │  │   Workflows   │  │
│  │ • AI Gen    │  │ • Developer  │  │ • RBAC        │  │
│  │ • Scheduler │  │   Profiles   │  │ • Audit Logs  │  │
│  └─────────────┘  └──────────────┘  └───────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │          MEDICAL STANDARDS LAYER                  │   │
│  │  DICOM • HL7 FHIR • PACS • RIS • IHE • CDA      │   │
│  └──────────────────────────────────────────────────┘   │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │          AI / ML EXECUTION ENGINE                 │   │
│  │  PyTorch • ONNX • scikit-learn • Captum (XAI)    │   │
│  │  Hugging Face • Custom Models • Docker Runners    │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### How ARIA Works (User Journey)

1. **Sign Up** → Choose your role (Nurse, Radiologist, Pathologist, Admin, Developer, Researcher, etc.)
2. **Personalized Dashboard** → Role-specific recommended workflows, trending pipelines, institution feed.
3. **Create or Discover** → Build a workflow from plain text, visual editor, YAML/JSON upload, or browse the marketplace.
4. **Connect to Your Infrastructure** → Link to PACS, RIS, EHR via DICOM/HL7 FHIR, or connect to patient records.
5. **Run & Automate** → Execute workflows on-demand or schedule them (daily pre-analysis, meeting prep, triage queues).
6. **Collaborate** → Share, review, discuss, fork, and optimize workflows with peers.
7. **Publish** → Place workflows on the marketplace for other institutions or individuals to adopt.

---

## 5. Target Users & Personas

### Primary Personas

| Persona | Role | Needs | ARIA Value |
|---------|------|-------|------------|
| **Dr. Sarah** | Radiologist | Pre-screen 200+ scans/day, reduce report time | AI-assisted pre-screening, auto-report drafting, priority queue |
| **James** | ER Nurse | Triage efficiency, shift handoff, medication checks | Triage scoring workflow, automated handoff reports, drug interaction alerts |
| **Dr. Patel** | Ophthalmologist | Diabetic retinopathy screening scale | Retinal scan analysis pipeline, OCT automated reporting |
| **Dr. Chen** | Pathologist | Slide analysis backlog, Ki-67 scoring | Histopathology AI pipeline, cell classification workflow |
| **Maria** | Hospital Admin | Scheduling, documentation, billing, coding | ICD coding assistant, documentation improvement, scheduling optimization |
| **Alex** | AI Researcher / Data Scientist | Deploy trained models to clinical use | Publish pipeline to marketplace, connect models to clinical infrastructure |
| **Dr. Kim** | General Practitioner | Patient summaries, referral letters, care gap analysis | NLP-powered summarization, preventive care alerts |
| **Omar** | Freelance ML Developer | Monetize healthcare AI expertise | Developer profile, marketplace listings, commissions from institutions |

### Secondary Personas

| Persona | Role | ARIA Value |
|---------|------|------------|
| **Hospital CTO** | IT Decision Maker | On-premise deployment, compliance dashboard, usage analytics |
| **Clinical Trial Coordinator** | Research | Cohort selection workflows, protocol compliance checks |
| **Medical Student** | Learner | Access educational workflows, learn AI-assisted diagnostics |
| **Pharmacist** | Drug Safety | Medication interaction checking, dosage validation pipelines |

---

## 6. Core Features

### 6.1 Workflow Engine

The heart of ARIA. A workflow is a directed acyclic graph (DAG) of nodes, each performing a discrete operation.

#### Workflow Definition Format

Workflows are defined in **YAML** or **JSON** format with the following schema:

```yaml
# Example: Chest X-ray Pre-Screening Workflow
workflow:
  id: "cxr-prescreen-v1"
  name: "Chest X-Ray AI Pre-Screening"
  version: "1.0.0"
  author: "dr.sarah@hospital.org"
  description: "Automated pre-screening of chest X-rays for pneumonia, nodules, and cardiomegaly."
  license: "CC-BY-4.0"
  tags: ["radiology", "chest-xray", "screening", "pneumonia"]
  labels:
    - "Approved by: Radiology Dept, City Hospital"
    - "Published"
    - "Peer-Reviewed"
  
  inputs:
    - name: "dicom_image"
      type: "dicom"
      description: "Input chest X-ray DICOM file"
      source: "pacs"  # Can pull from connected PACS
  
  nodes:
    - id: "preprocess"
      type: "python"
      script: "preprocess_cxr.py"
      description: "DICOM to normalized tensor conversion"
      inputs: ["dicom_image"]
      outputs: ["tensor_image", "metadata"]
    
    - id: "inference"
      type: "pytorch_model"
      model: "chexnet-v2"
      description: "CheXNet-based multi-label classification"
      inputs: ["tensor_image"]
      outputs: ["predictions", "confidence_scores"]
    
    - id: "xai_explain"
      type: "captum"
      method: "GradCAM"
      description: "Generate heatmap explanation of model attention"
      inputs: ["tensor_image", "predictions"]
      outputs: ["heatmap", "attribution_scores"]
    
    - id: "report_gen"
      type: "llm"
      model: "medical-llama-3"
      prompt_template: "report_template.jinja2"
      description: "Generate structured radiology report draft"
      inputs: ["predictions", "confidence_scores", "heatmap", "metadata"]
      outputs: ["report_draft"]
    
    - id: "priority_flag"
      type: "rule_engine"
      description: "Flag critical findings for urgent review"
      rules:
        - condition: "predictions.pneumothorax > 0.8"
          action: "flag_urgent"
        - condition: "predictions.nodule > 0.7"
          action: "flag_review"
      inputs: ["predictions", "confidence_scores"]
      outputs: ["priority_level", "flags"]
  
  outputs:
    - name: "report_draft"
      type: "text/html"
      destination: "ris"  # Push to connected RIS
    - name: "heatmap"
      type: "image/png"
    - name: "priority_level"
      type: "enum"
      values: ["normal", "review", "urgent"]

  schedule:
    enabled: true
    cron: "0 6 * * *"  # Every day at 6 AM
    trigger: "new_study_arrival"  # Or on-event trigger
    patient_filter: "department=radiology&modality=CR"
```

#### Workflow Creation Methods

| Method | Target User | Description |
|--------|-------------|-------------|
| **Plain Text (AI-Generated)** | Any practitioner | Describe what you need in natural language. ARIA's AI agent generates the full YAML/JSON workflow, selects appropriate models, and configures the pipeline. |
| **Visual Node Editor** | Technical & non-technical users | Drag-and-drop interface (React Flow-based) for composing workflows visually. Each node represents a step. |
| **YAML/JSON Upload** | Developers, researchers | Directly upload a workflow definition file. |
| **GitHub/GitLab Import** | Developers | Provide a repo URL. ARIA's agent clones the repo, analyzes `README.md`, `requirements.txt`, Dockerfiles, and code to understand the pipeline, then wraps it as an ARIA workflow. |
| **Fork & Customize** | Any user | Fork a published workflow and modify nodes, parameters, or models. |
| **Template-Based** | Any user | Start from role-specific templates (e.g., "Nurse Triage Template", "Radiology Report Template"). |

#### Workflow Node Types

| Node Type | Description | Language/Runtime |
|-----------|-------------|-----------------|
| `python` | Arbitrary Python script execution | Python 3.11+ in isolated venv/container |
| `javascript` | JavaScript/Node.js script execution | Node.js 20+ |
| `pytorch_model` | PyTorch model inference | PyTorch + ONNX Runtime |
| `sklearn_model` | scikit-learn model inference | scikit-learn |
| `llm` | Large Language Model call (local or API) | Ollama, vLLM, OpenAI-compatible |
| `captum` | Explainability / XAI step | Captum (GradCAM, SHAP, LIME, IntegratedGradients) |
| `api_call` | External REST/GraphQL API call | HTTP client |
| `dicom_op` | DICOM operations (read, write, anonymize, convert) | pydicom, dcm4che |
| `hl7_fhir` | HL7 FHIR resource operations (read, create, search) | fhir.resources |
| `rule_engine` | Conditional logic / business rules | JSON-based rule definitions |
| `notification` | Send alerts (email, SMS, in-app, webhook) | Configurable |
| `human_review` | Pause for human approval/annotation | In-app review UI |
| `data_transform` | ETL operations (filter, map, aggregate) | Pandas / custom |
| `docker` | Run arbitrary Docker container | Docker Runtime |
| `command` | Execute shell command | OS subprocess (sandboxed) |

#### Workflow Execution Modes

1. **On-Demand**: User triggers manually from the UI or API.
2. **Scheduled (Cron)**: Runs at specified intervals (e.g., daily at 6 AM).
3. **Event-Driven**: Triggers on events (new DICOM study arrival, new patient admission, HL7 message received).
4. **Patient-Linked**: Workflow bound to a specific patient record; runs when relevant patient data is updated.
5. **Batch**: Process a queue of items (e.g., all unread chest X-rays from the past 24 hours).

#### Workflow Labels & Lifecycle

Every workflow has a lifecycle status and trust labels:

| Label | Meaning |
|-------|---------|
| `Draft` | Work in progress, not published |
| `Published` | Available for use/discovery |
| `Peer-Reviewed` | Reviewed by other clinicians/developers |
| `Approved by: [Entity]` | Officially endorsed by an institution, department, or authority |
| `Open Source` | Source code and definition freely available |
| `Proprietary` | Available for purchase/licensing |
| `Deprecated` | No longer maintained, successor available |
| `Certified` | Passed clinical validation or regulatory review |

### 6.2 Visual Workflow Editor

- **Engine**: React Flow (open-source node graph library)
- **Features**:
  - Drag-and-drop node placement
  - Node palette organized by type (AI, Data, Medical Standards, Logic, I/O)
  - Edge connections with typed ports (DICOM, tensor, text, JSON, FHIR resource)
  - Real-time validation of connections (type checking between ports)
  - Mini-map for large workflows
  - Undo/redo history
  - Zoom and pan
  - Node configuration panel (side drawer)
  - Inline code editor (Monaco Editor) for `python` and `javascript` nodes
  - Live preview of workflow execution status
  - Export to YAML/JSON
  - Import from YAML/JSON

### 6.3 AI Workflow Generation (Natural Language → Pipeline)

ARIA's built-in AI agent can generate complete workflows from plain-text descriptions:

**User Input**:
> "I need a workflow that takes a retinal fundus image, runs diabetic retinopathy grading, generates a GradCAM explanation, and produces a short clinical note for the referring physician."

**ARIA Agent Output**:
- Complete YAML workflow with 5 nodes
- Selected model: `retfound-dr-grading` from ARIA model registry
- XAI node: Captum GradCAM
- Report node: LLM with ophthalmology prompt template
- Suggested DICOM output format for PACS integration

**Technical Implementation**:
- LLM backend: Local Ollama instance or API-based (configurable)
- Context: ARIA workflow schema, available models, user's role/specialty, connected infrastructure
- RAG: Retrieval-Augmented Generation over workflow documentation and medical ontologies

### 6.4 Marketplace

The ARIA Marketplace is where workflows are discovered, shared, and transacted.

#### Marketplace Structure

```
MARKETPLACE
├── Browse by Specialty
│   ├── Radiology
│   ├── Pathology
│   ├── Ophthalmology
│   ├── Nursing
│   ├── Cardiology
│   ├── Dermatology
│   ├── Emergency Medicine
│   ├── General Practice
│   ├── Administration
│   └── Research / Data Science
├── Browse by Institution
│   ├── City General Hospital
│   │   ├── Radiology Dept
│   │   ├── Pathology Dept
│   │   └── ...
│   └── University Medical Center
│       └── ...
├── Browse by Developer
│   ├── Top Contributors
│   ├── Certified Developers
│   └── New Developers
├── Trending
├── Most Popular
├── Recently Published
└── Staff Picks
```

#### Marketplace Features

- **Free & Paid Workflows**: Developers/institutions can list free or paid workflows.
- **Pricing Models**: One-time purchase, subscription, per-execution, or institutional license.
- **Reviews & Ratings**: 5-star rating system, written reviews, clinical validation reports.
- **Version History**: Every workflow maintains a changelog with semantic versioning.
- **Fork Count**: Shows how many times a workflow has been forked/adapted.
- **Execution Stats**: Number of times executed, average runtime, success rate.
- **License Information**: Open source (MIT, Apache-2.0, CC-BY, etc.) or proprietary.
- **Search & Filters**: Full-text search, filter by specialty, modality, institution, rating, price, label.
- **Social Sharing**: Share any workflow to LinkedIn, Twitter/X, email, or generate a shareable link.

### 6.5 User Profiles & Developer Ecosystem

#### Practitioner Profile

- Name, role, specialty, institution affiliation
- Published workflows, saved workflows, execution history
- Collaboration activity (reviews, comments, forks)
- Certifications and credentials

#### Developer Profile

- Portfolio of published workflows/pipelines
- **Developer Badge**: Verified badge for developers who pass quality/security review
- Skills & expertise tags
- Hire-ability status: Available for commissions from institutions
- Earnings dashboard (for paid marketplace listings)
- GitHub/GitLab linked accounts
- Publications / papers linked
- Rating & review history

#### Institution Profile (Hospital/Clinic Page)

- Institution logo, description, departments/services
- Official published workflows per department
- Staff directory (linked ARIA profiles)
- Private workflow space (visible only to institution members)
- Compliance status (HIPAA, etc.)
- Contact for AI development commissions

### 6.6 Collaboration Features

- **Workflow Comments**: Threaded discussions on any workflow.
- **Review Requests**: Request peer review before publishing.
- **Forking & Pull Requests**: Fork a workflow, modify it, submit changes back to the original author.
- **Real-time Co-editing**: Multiple users can edit a workflow simultaneously (via CRDT/OT).
- **Discussion Forums**: Per-specialty discussion boards.
- **Direct Messaging**: Secure messaging between users.
- **@mentions & Notifications**: Tag collaborators, receive activity notifications.

### 6.7 Scheduling & Automation

- **Cron-based Scheduling**: Standard cron expressions for periodic execution.
- **Event-driven Triggers**:
  - New DICOM study received from PACS
  - New HL7 message (ADT, ORM, ORU)
  - Patient admission/discharge
  - Lab result arrival
  - Manual trigger via API / webhook
- **Patient-Linked Automation**: Bind a workflow to a patient context; automatically runs when relevant data updates.
- **Batch Processing**: Queue-based execution for processing backlogs.
- **Execution Dashboard**: View running, queued, completed, and failed workflow executions with logs.

### 6.8 Documentation & Knowledge

Every workflow on ARIA includes:

- **Description**: What the workflow does, who it's for, clinical context.
- **Input/Output Specification**: Exact data types, formats, and sources.
- **Step-by-Step Explanation**: What each node does and why.
- **Reference Papers**: Links to academic papers validating the approach.
- **Model Cards**: For each AI model used, a model card with training data, performance metrics, known limitations, and bias assessment.
- **Usage Guide**: How to set up, configure, and run the workflow.
- **Changelog**: Version history with what changed and why.
- **FAQ**: Common questions and troubleshooting.

### 6.9 Git Integration

- **Import from GitHub/GitLab/Bitbucket**: Provide a repository URL (public or private with token).
- **ARIA Agent Contextual Import**:
  1. Clone the repository
  2. Analyze `README.md`, `requirements.txt`, `Dockerfile`, `setup.py`, code structure
  3. Infer input/output schema
  4. Generate an ARIA workflow YAML wrapping the repository
  5. Build a Docker image for isolated execution
  6. Register the workflow in the user's library
- **Sync**: Keep workflows synced with upstream repo changes.
- **Export to Git**: Push workflow definitions back to a Git repository.

---

## 7. Medical Standards & Interoperability

### Supported Standards

| Standard | Version | Purpose | ARIA Integration |
|----------|---------|---------|-----------------|
| **DICOM** | 3.0 (PS3) | Medical imaging storage, retrieval, and communication | Native DICOM read/write via `pydicom`, DICOM Web (WADO-RS, STOW-RS, QIDO-RS), integration with Orthanc DICOM server |
| **HL7 FHIR** | R4 / R5 | Healthcare data exchange (patients, observations, reports, etc.) | FHIR client for reading/writing resources, SMART on FHIR for authentication, FHIR-based workflow triggers |
| **HL7 v2** | 2.x | Legacy message-based integration (ADT, ORM, ORU) | MLLP listener/sender for receiving HL7 v2 messages as workflow triggers |
| **PACS** | — | Picture Archiving and Communication System | DICOM C-FIND, C-MOVE, C-STORE for querying and retrieving studies |
| **RIS** | — | Radiology Information System | HL7/FHIR integration for order management and report distribution |
| **IHE Profiles** | Various | Interoperability profiles (XDS, PIX, PDQ) | Support for key IHE transaction patterns |
| **CDA** | R2 | Clinical Document Architecture | Parse and generate CDA documents |
| **SNOMED CT** | — | Clinical terminology | Terminology binding for workflow labels and clinical concepts |
| **ICD-10/11** | — | Diagnostic coding | AI-assisted ICD code suggestion workflow |
| **LOINC** | — | Lab/clinical observation codes | Mapping workflow outputs to LOINC codes |

### Interoperability Architecture

```
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   Hospital   │      │    ARIA      │      │    ARIA      │
│   PACS       │◄────►│   DICOM      │◄────►│   Workflow   │
│              │      │   Gateway    │      │   Engine     │
└──────────────┘      └──────────────┘      └──────────────┘
                             │
┌──────────────┐      ┌──────┴───────┐
│   Hospital   │      │    ARIA      │
│   EHR/EMR    │◄────►│   FHIR       │
│   (Epic,     │      │   Server     │
│    Cerner)   │      │              │
└──────────────┘      └──────────────┘
                             │
┌──────────────┐      ┌──────┴───────┐
│   Hospital   │      │    ARIA      │
│   RIS        │◄────►│   HL7 v2     │
│              │      │   Interface  │
└──────────────┘      └──────────────┘
```

---

## 8. Technical Architecture

### System Architecture (High-Level)

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                         │
│  ┌───────────────────────────────────────────────────────┐  │
│  │           Next.js Frontend (React + TypeScript)       │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐ │  │
│  │  │Dashboard │ │Workflow  │ │Market-   │ │Profile  │ │  │
│  │  │          │ │Editor    │ │place     │ │& Admin  │ │  │
│  │  └──────────┘ └──────────┘ └──────────┘ └─────────┘ │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTPS / WebSocket
┌─────────────────────────┴───────────────────────────────────┐
│                      API GATEWAY (Kong / Traefik)           │
│                Load Balancing, Rate Limiting, Auth           │
└────────┬────────────────┬────────────────┬──────────────────┘
         │                │                │
┌────────┴───────┐ ┌──────┴──────┐ ┌───────┴──────┐
│   CORE API     │ │  WORKFLOW   │ │  ML/AI       │
│   (FastAPI)    │ │  EXECUTOR   │ │  SERVICE     │
│                │ │  (Celery +  │ │  (FastAPI)   │
│ • Auth/Users   │ │  Docker)    │ │              │
│ • Profiles     │ │             │ │ • Inference  │
│ • Marketplace  │ │ • DAG       │ │ • Training   │
│ • Search       │ │   Engine    │ │ • XAI        │
│ • Social       │ │ • Sandboxed │ │ • Model      │
│ • Billing      │ │   Execution │ │   Registry   │
│ • Institutions │ │ • Logging   │ │              │
└────────┬───────┘ └──────┬──────┘ └───────┬──────┘
         │                │                │
┌────────┴────────────────┴────────────────┴──────────────────┐
│                     DATA LAYER                               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────────┐  │
│  │PostgreSQL│ │  Redis   │ │  MinIO   │ │   Orthanc     │  │
│  │(Users,   │ │(Cache,   │ │(Object   │ │   (DICOM      │  │
│  │Workflows,│ │ Queues,  │ │ Storage: │ │    Server)    │  │
│  │Market-   │ │ Sessions,│ │ Models,  │ │               │  │
│  │ place)   │ │ Pub/Sub) │ │ Files,   │ │               │  │
│  │          │ │          │ │ Reports) │ │               │  │
│  └──────────┘ └──────────┘ └──────────┘ └───────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Service Decomposition

| Service | Technology | Responsibilities |
|---------|-----------|-----------------|
| **Core API** | Python / FastAPI | User management, authentication, profiles, marketplace CRUD, search, social features, institution management, billing |
| **Workflow Executor** | Python / Celery + Docker SDK | Parse workflow DAGs, orchestrate node execution, manage container lifecycle, log execution, handle retries and failures |
| **ML/AI Service** | Python / FastAPI | Model inference, model registry, XAI computation (Captum), model versioning, Hugging Face integration |
| **Realtime Service** | Node.js / Socket.io or ws | WebSocket connections for live collaboration, notifications, execution status updates, chat |
| **Medical Gateway** | Python / FastAPI | DICOM gateway (pydicom, requests for DICOMweb), HL7 v2 listener (python-hl7), FHIR client (fhir.resources), PACS integration |
| **AI Agent Service** | Python / FastAPI + LangChain/LlamaIndex | Natural language → workflow generation, Git repo analysis, intelligent recommendations |
| **Frontend** | Next.js (React + TypeScript) | SPA with SSR for SEO on marketplace pages |

### Communication Patterns

- **Synchronous**: REST APIs (JSON) between frontend and backend services.
- **Asynchronous**: Celery task queue (Redis as broker) for workflow execution.
- **Real-time**: WebSocket for live updates (execution progress, collaboration, notifications).
- **Event Bus**: Redis Pub/Sub for inter-service events (new workflow published, execution completed, etc.).

---

## 9. Tech Stack (Detailed)

### Backend

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Language** | Python | 3.11+ | Core backend, ML services, medical integrations |
| **Framework** | FastAPI | 0.110+ | REST API framework (async, OpenAPI docs, Pydantic validation) |
| **Task Queue** | Celery | 5.3+ | Distributed task execution for workflow processing |
| **Message Broker** | Redis | 7.x | Task queue broker, caching, sessions, pub/sub |
| **ORM** | SQLAlchemy | 2.0+ | Database ORM with async support |
| **Migration** | Alembic | 1.13+ | Database schema migrations |
| **Auth** | python-jose, passlib, python-multipart | — | JWT token generation, password hashing, OAuth2 |
| **Validation** | Pydantic | 2.x | Request/response validation, settings management |
| **Testing** | pytest, pytest-asyncio, httpx | — | Unit and integration testing |
| **Realtime** | Node.js + Socket.io **or** Python websockets | — | WebSocket server for live features |

### Frontend

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Framework** | Next.js | 14+ (App Router) | React SSR/SSG framework |
| **Language** | TypeScript | 5.x | Type-safe frontend development |
| **UI Library** | React | 18+ | Component-based UI |
| **Component Kit** | shadcn/ui | Latest | Accessible, customizable component library (built on Radix UI) |
| **Styling** | Tailwind CSS | 3.4+ | Utility-first CSS framework |
| **Workflow Editor** | React Flow | 11+ | Visual node-based graph editor |
| **Code Editor** | Monaco Editor | — | In-browser code editing (for workflow code nodes) |
| **State Management** | Zustand | 4+ | Lightweight global state management |
| **Data Fetching** | TanStack Query (React Query) | 5+ | Server state management, caching |
| **Forms** | React Hook Form + Zod | — | Form handling with schema validation |
| **Charts** | Recharts / Tremor | — | Analytics and dashboard visualizations |
| **DICOM Viewer** | Cornerstone.js / OHIF Viewer | — | In-browser DICOM image viewing |
| **Markdown** | MDX / react-markdown | — | Workflow documentation rendering |
| **Testing** | Vitest, Playwright | — | Unit and E2E testing |

### AI / ML

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Deep Learning** | PyTorch | 2.2+ | Model inference, custom model support |
| **Inference Optimization** | ONNX Runtime | 1.17+ | Optimized cross-platform inference |
| **Classical ML** | scikit-learn | 1.4+ | Classical ML model inference |
| **XAI** | Captum | 0.7+ | Explainability (GradCAM, Integrated Gradients, SHAP, LIME) |
| **NLP / LLM** | Hugging Face Transformers | 4.x | Pretrained models, tokenizers, pipelines |
| **Local LLM** | Ollama / vLLM | — | Self-hosted LLM inference for AI agent features |
| **AI Agent** | LangChain / LlamaIndex | — | Agentic workflow generation, RAG, tool usage |
| **Computer Vision** | torchvision, albumentations | — | Image preprocessing, augmentation |
| **Medical Imaging** | MONAI | 1.3+ | Medical-specific image analysis (optional, for advanced workflows) |
| **Environment Manager** | venv / conda (Miniconda) | — | Isolated Python environments per workflow |

### Medical Standards

| Category | Technology | Purpose |
|----------|-----------|---------|
| **DICOM** | pydicom | Read/write/modify DICOM files |
| **DICOM Web** | requests + DICOMweb URLs | WADO-RS, STOW-RS, QIDO-RS |
| **DICOM Server** | Orthanc | Lightweight DICOM server with REST API |
| **DICOM Viewer** | OHIF Viewer / Cornerstone.js | Browser-based DICOM visualization |
| **HL7 FHIR** | fhir.resources / fhirclient | FHIR R4 resource handling |
| **HL7 v2** | python-hl7, hl7apy | Parse/generate HL7 v2 messages |
| **FHIR Server** | HAPI FHIR (Java) or fhirpath.py | Optional local FHIR server for development |

### Infrastructure & DevOps

| Category | Technology | Purpose |
|----------|-----------|---------|
| **Containerization** | Docker | Service containerization |
| **Orchestration** | Docker Compose (dev) / Kubernetes (prod) | Multi-container orchestration |
| **Database** | PostgreSQL 16 | Primary relational database |
| **Object Storage** | MinIO | S3-compatible storage for models, images, reports |
| **Reverse Proxy** | Traefik / Nginx | Routing, SSL termination, load balancing |
| **CI/CD** | GitHub Actions | Automated testing, building, deployment |
| **Monitoring** | Prometheus + Grafana | Metrics collection and dashboard |
| **Logging** | ELK Stack (Elasticsearch, Logstash, Kibana) or Loki + Grafana | Centralized logging |
| **Search Engine** | Meilisearch / Elasticsearch | Full-text search for marketplace and workflows |

---

## 10. Data Model (High-Level)

### Entity Relationship Overview

```
┌──────────┐       ┌───────────────┐       ┌──────────────┐
│   User   │──────>│  Institution  │<──────│  Department  │
│          │  M:N  │  (Hospital)   │  1:N  │              │
└────┬─────┘       └───────────────┘       └──────────────┘
     │ 1:N
     ▼
┌──────────┐       ┌───────────────┐       ┌──────────────┐
│ Workflow  │──────>│  Execution    │       │  Model       │
│          │  1:N  │  (Run)        │       │  Registry    │
└────┬─────┘       └───────────────┘       └──────────────┘
     │ M:N              │ 1:1
     ▼                  ▼
┌──────────┐       ┌───────────────┐
│  Tag /   │       │  Patient      │
│  Label   │       │  Context      │
└──────────┘       └───────────────┘
     
┌──────────┐       ┌───────────────┐       ┌──────────────┐
│  Review  │       │  Comment      │       │  Marketplace │
│          │       │  / Thread     │       │  Listing     │
└──────────┘       └───────────────┘       └──────────────┘
```

### Key Entities

| Entity | Key Fields |
|--------|-----------|
| **User** | `id`, `email`, `password_hash`, `role` (enum: clinician, nurse, admin, developer, researcher), `specialty`, `institution_id`, `developer_badge`, `bio`, `avatar_url`, `created_at` |
| **Institution** | `id`, `name`, `type` (hospital, clinic, research_center), `logo_url`, `description`, `compliance_status`, `contact_info` |
| **Department** | `id`, `institution_id`, `name`, `specialty` |
| **Workflow** | `id`, `author_id`, `name`, `description`, `version`, `definition_yaml`, `definition_json`, `license`, `visibility` (public, private, institution), `status` (draft, published, deprecated), `labels[]`, `tags[]`, `forked_from`, `created_at`, `updated_at` |
| **WorkflowNode** | `id`, `workflow_id`, `type`, `config`, `position_x`, `position_y`, `inputs[]`, `outputs[]` |
| **WorkflowEdge** | `id`, `workflow_id`, `source_node_id`, `target_node_id`, `source_port`, `target_port` |
| **Execution** | `id`, `workflow_id`, `triggered_by`, `status` (queued, running, success, failed, cancelled), `started_at`, `completed_at`, `logs`, `inputs`, `outputs`, `patient_context_id` |
| **MarketplaceListing** | `id`, `workflow_id`, `price`, `pricing_model` (free, one_time, subscription, per_exec), `category`, `featured`, `downloads`, `rating_avg` |
| **Review** | `id`, `listing_id`, `author_id`, `rating`, `text`, `created_at` |
| **Comment** | `id`, `workflow_id`, `author_id`, `parent_id`, `text`, `created_at` |
| **Schedule** | `id`, `workflow_id`, `cron_expression`, `event_trigger`, `patient_filter`, `enabled`, `last_run`, `next_run` |
| **PatientContext** | `id`, `external_patient_id`, `fhir_reference`, `linked_workflows[]` |
| **ModelRegistryEntry** | `id`, `name`, `version`, `framework`, `task`, `file_path`, `model_card`, `performance_metrics`, `uploaded_by` |
| **Notification** | `id`, `user_id`, `type`, `message`, `read`, `created_at` |

---

## 11. UI/UX Design System

### Design Principles

1. **Minimalist**: Clean layouts with generous whitespace. No clutter.
2. **Modern**: Glass-morphism accents, subtle gradients, rounded corners, smooth animations.
3. **Elegant**: Medical-grade professionalism. No playful aesthetics — trust and clarity.
4. **Intuitive**: Every action achievable within 3 clicks. Progressive disclosure of complexity.
5. **Accessible**: WCAG 2.1 AA compliant. High contrast, keyboard navigable, screen reader friendly.
6. **Responsive**: Desktop-first, fully functional on tablet, essential features on mobile.

### Design Tokens

```css
/* Colors */
--color-primary: #1A56DB;       /* Deep Blue — Trust */
--color-primary-hover: #1E40AF;
--color-accent: #0D9488;         /* Teal — Care */
--color-accent-hover: #0F766E;
--color-warning: #F59E0B;        /* Amber — Attention */
--color-danger: #EF4444;         /* Red — Critical */
--color-success: #22C55E;        /* Green — Success */
--color-bg-primary: #FFFFFF;
--color-bg-secondary: #F8FAFC;
--color-bg-tertiary: #F1F5F9;
--color-text-primary: #0F172A;
--color-text-secondary: #475569;
--color-text-muted: #94A3B8;
--color-border: #E2E8F0;

/* Dark Mode */
--color-bg-primary-dark: #0F172A;
--color-bg-secondary-dark: #1E293B;
--color-text-primary-dark: #F8FAFC;

/* Typography */
--font-family-body: 'Inter', sans-serif;
--font-family-heading: 'Space Grotesk', sans-serif;
--font-family-mono: 'JetBrains Mono', monospace;

/* Spacing (8px grid) */
--space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px;
--space-5: 20px; --space-6: 24px; --space-8: 32px; --space-10: 40px;

/* Border Radius */
--radius-sm: 6px; --radius-md: 8px; --radius-lg: 12px; --radius-xl: 16px;
--radius-full: 9999px;

/* Shadows */
--shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
--shadow-md: 0 4px 6px -1px rgba(0,0,0,0.1);
--shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1);
```

### Component Library (shadcn/ui Customizations)

- **Buttons**: Primary (blue), Secondary (outline), Accent (teal), Danger (red), Ghost
- **Cards**: Workflow card (thumbnail, title, author, rating, tags), Institution card, Developer card
- **Modals / Dialogs**: Confirmations, workflow preview, patient context selector
- **Tables**: Sortable, filterable data tables for execution history, patient lists
- **Forms**: Input fields with floating labels, inline validation, auto-complete
- **Navigation**: Sidebar (collapsible), top breadcrumb bar, role-based menu items
- **Notification Toasts**: Success (green), Error (red), Info (blue), Warning (amber)

---

## 12. Page-by-Page UI/UX Breakdown

### 12.1 Landing Page (`/`)

- **Hero Section**: Bold tagline, animated workflow visualization, CTA buttons ("Get Started", "Explore Marketplace")
- **Value Proposition**: 3 columns — "Create" (workflow icon), "Share" (community icon), "Automate" (clock icon)
- **Specialty Showcase**: Carousel of specialty-specific workflow demos (Radiology, Pathology, Nursing, etc.)
- **Social Proof**: Logos of partner institutions, testimonial quotes, usage statistics
- **How It Works**: 4-step visual guide (Sign Up → Build → Share → Automate)
- **Footer**: Links, legal, social media, contact

### 12.2 Authentication Pages (`/login`, `/register`)

- **Login**: Email + password, OAuth (Google, institutional SSO via SAML/OIDC), 2FA support
- **Register**: Role selection (Clinician / Developer / Researcher / Admin), specialty picker, optional institution affiliation
- **Design**: Centered card, split layout with illustration on one side

### 12.3 Dashboard (`/dashboard`)

Role-specific personalized home screen.

- **Top Bar**: Search (global), notifications bell, user avatar dropdown
- **Left Sidebar**: Navigation — Dashboard, My Workflows, Marketplace, Institution, Executions, Patients, Settings
- **Main Content Area**:
  - **Welcome Card**: "Good morning, Dr. Sarah" with quick stats (workflows run today, pending reviews)
  - **Quick Actions**: "New Workflow", "Browse Marketplace", "View Executions"
  - **Recommended Workflows**: AI-curated based on role, specialty, usage patterns (Netflix-style rows)
  - **Recent Activity Feed**: Latest executions, new comments on your workflows, marketplace updates
  - **Trending in Your Specialty**: Popular workflows in the user's field
  - **Execution Status Widget**: Running, queued, completed, failed counts with links

### 12.4 Workflow Builder (`/workflows/new`, `/workflows/:id/edit`)

- **Top Toolbar**: Workflow name (editable), version indicator, save/publish buttons, share button, settings gear
- **Left Panel (Node Palette)**:
  - Collapsible categories: Input/Output, AI Models, Data Transform, Medical Standards, Logic, Notification, Code, Human Review
  - Search within palette
  - Drag nodes onto canvas
- **Center Canvas (React Flow)**:
  - Infinite canvas with grid background
  - Nodes with typed input/output ports
  - Animated edge connections showing data flow
  - Execution mode: Nodes light up green (success) / red (failure) as workflow runs
  - Mini-map in bottom-right corner
  - Zoom controls
- **Right Panel (Node Inspector)**:
  - Selected node's configuration form
  - Inline code editor (Monaco) for code nodes
  - Model selector for AI nodes
  - DICOM/FHIR configuration for medical standard nodes
  - Preview of node inputs/outputs
- **Bottom Panel (Toggleable)**:
  - Execution log console
  - YAML/JSON source view (live-synced with visual editor)
  - Validation warnings/errors
- **AI Assistant Button**: Floating button to describe a workflow in natural language → AI generates nodes

### 12.5 Workflow Detail Page (`/workflows/:id`)

- **Header**: Title, author (linked profile), version, labels/badges, star/fork counts
- **Tab Navigation**: Overview | Documentation | Execution History | Reviews | Discussion
- **Overview Tab**:
  - Visual read-only view of the workflow graph
  - Input/output specification
  - Tags, license, last updated
  - "Run Workflow" and "Fork" buttons
- **Documentation Tab**: Rendered Markdown documentation, paper links, model cards
- **Execution History Tab**: Table of past runs with status, duration, inputs/outputs, logs
- **Reviews Tab**: Star rating, written reviews, clinical validation notes
- **Discussion Tab**: Threaded comments

### 12.6 Marketplace (`/marketplace`)

- **Hero Banner**: Featured/promoted workflows, rotating carousel
- **Filter Sidebar**: Specialty, modality, institution, price range, rating, label, license
- **Main Grid**: Workflow cards in a responsive grid (thumbnail, title, author, rating, price/free badge, tags)
- **Sort Options**: Most Popular, Newest, Highest Rated, Most Forked
- **Category Tabs**: By Specialty | By Institution | By Developer | Trending
- **Search Bar**: Full-text search with auto-complete and semantic suggestions

### 12.7 Institution Page (`/institutions/:id`)

- **Header**: Logo, institution name, description, location, compliance badges
- **Department Tabs**: List of departments/services
- **Per Department**: Grid of published workflows, team members
- **Stats**: Total workflows, total executions, team size
- **Contact**: Commission request form for AI development

### 12.8 User Profile (`/users/:id`)

- **Header**: Avatar, name, role, specialty, institution, developer badge (if applicable)
- **Bio & Links**: Description, GitHub link, publications, social media
- **Published Workflows**: Grid of user's public workflows
- **Activity**: Recent contributions, reviews, discussions
- **Hire/Contact**: (For developers) Commission request button, hourly rate

### 12.9 Execution Monitor (`/executions`)

- **Table View**: All workflow executions with filters (status, workflow, date range)
- **Detail View** (`/executions/:id`):
  - Workflow graph with node-by-node execution status
  - Inputs provided, outputs generated
  - Logs per node (expandable)
  - Duration per node, total duration
  - Retry / Re-run button
  - Patient context link (if applicable)

### 12.10 Patient Context (`/patients`)

- **Patient List**: Searchable table of linked patients (from FHIR/HL7)
- **Patient Detail** (`/patients/:id`):
  - Demographic summary (from FHIR Patient resource)
  - Linked workflows and their execution history
  - Upcoming scheduled workflow runs
  - Clinical timeline (executions, reports generated)

### 12.11 Settings (`/settings`)

- **Profile Settings**: Edit personal info, specialty, avatar
- **Institution Settings**: (Admins) Manage members, departments, access controls
- **Integration Settings**: Configure PACS connection (DICOM host/port), FHIR server URL, HL7 endpoint
- **Notification Preferences**: Email, in-app, webhook configurations
- **API Keys**: Manage API keys for external integrations
- **Billing**: (If using marketplace) Payment methods, earnings, transaction history
- **Security**: Change password, 2FA setup, session management

### 12.12 Admin Panel (`/admin`) — Institution Admins

- **User Management**: Add/remove members, assign roles
- **Workflow Governance**: Approve/reject workflows for institutional use
- **Compliance Dashboard**: Audit logs, data access logs, HIPAA compliance checks
- **Usage Analytics**: Workflow execution stats, model usage, cost tracking

---

## 13. Workflow Catalog by Specialty

### 13.1 Core / Cross-Specialty Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Clinical Document Summarizer** | Summarizes long clinical notes, discharge summaries, or referral letters into concise briefs | Text (CDA/FHIR DocumentReference) | Structured summary | LLM (Medical LLaMA / BioMistral) |
| 2 | **ICD-10/11 Auto-Coder** | Suggests diagnostic codes from clinical text | Clinical note text | ICD code suggestions with confidence | NLP, medical NER, code mapping |
| 3 | **Medication Interaction Checker** | Checks a patient's medication list for harmful interactions | Medication list (FHIR MedicationStatement) | Interaction alerts with severity | Drug interaction database + rule engine |
| 4 | **Patient Data Anonymizer** | Strips PII/PHI from clinical data for research use | FHIR Bundle / DICOM study | Anonymized dataset | Regex NER, DICOM anonymization, k-anonymity |
| 5 | **Clinical Trial Matcher** | Matches patients to eligible clinical trials | Patient demographics + conditions | Ranked trial matches | NLP, eligibility criteria parsing, ClinicalTrials.gov API |
| 6 | **Meeting Preparation Brief** | Auto-generates pre-meeting summaries for tumor boards, case conferences | Patient ID + context | Structured brief with images, history, labs | FHIR data aggregation + LLM summarization |
| 7 | **Report Translation** | Translates clinical reports to patient-friendly language or other languages | Clinical report text | Simplified/translated report | LLM with medical prompt engineering |

### 13.2 Nurse Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Triage Severity Scorer** | Calculates ESI (Emergency Severity Index) level from patient presentation | Vital signs, chief complaint, symptoms | ESI level (1-5), recommended action | ML classification model, rule engine |
| 2 | **Shift Handoff Report Generator** | Compiles end-of-shift patient summaries from EHR data | Patient list + recent notes | Structured handoff document (SBAR format) | FHIR data extraction + LLM formatting |
| 3 | **Wound Assessment Analyzer** | Analyzes wound photographs for healing progress, classification | Wound photograph (image) | Wound classification, area measurement, healing trend | CNN image classification, image segmentation |
| 4 | **Vital Signs Anomaly Detector** | Monitors real-time vital sign streams and flags anomalies | Vital signs time series (FHIR Observation) | Alert with anomaly type and severity | Time-series anomaly detection (LSTM / Isolation Forest) |
| 5 | **Fall Risk Predictor** | Predicts patient fall risk based on demographics and clinical factors | Patient data (age, medications, mobility, history) | Risk score (low/medium/high), recommended interventions | Gradient boosted classifier |
| 6 | **Medication Administration Verifier** | Verifies correct medication, dose, route, and timing before administration | Order details, patient ID, scanned barcode | Verification result + alerts | Rule engine, barcode parser, FHIR MedicationRequest |

### 13.3 Radiologist Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Chest X-Ray Pre-Screener** | Detects pneumonia, nodules, cardiomegaly, pleural effusion, pneumothorax | DICOM CXR image | Multi-label findings + confidence + GradCAM heatmap | CheXNet / TorchXRayVision, Captum GradCAM |
| 2 | **CT Pulmonary Embolism Detector** | Flags suspected PE on CT pulmonary angiograms | DICOM CTPA series | PE probability + location markup | 3D CNN, MONAI |
| 3 | **Mammography Suspicious Region Highlighter** | Identifies and highlights suspicious regions in mammograms | DICOM mammogram | Annotated image + BI-RADS category suggestion | Object detection (RetinaNet / YOLO), classification |
| 4 | **Radiology Report Draft Generator** | Generates structured report from study findings | Study metadata + AI findings | Structured radiology report (text) | LLM with radiology templates |
| 5 | **Prior Study Comparison** | Automatically retrieves and compares with prior studies | Current study DICOM | Side-by-side comparison + change detection report | PACS C-FIND + image registration + change detection |
| 6 | **Urgent Findings Priority Queue** | Triages worklist by urgency based on AI pre-screening | PACS worklist | Re-ordered worklist with urgency flags | Ensemble of pre-screening models + rule engine |
| 7 | **Brain MRI Segmentation** | Segments brain structures and detects anomalies in MRI | DICOM brain MRI series | Segmentation masks + volume measurements | U-Net / nnU-Net, MONAI |

### 13.4 Ophthalmologist Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Diabetic Retinopathy Grader** | Grades DR severity from fundus imagery (ETDRS-like) | Retinal fundus image (DICOM or JPEG) | DR grade (0-4) + GradCAM + clinical note | EyePACS-trained CNN, Captum, LLM |
| 2 | **Glaucoma Risk Assessor** | Analyzes OCT RNFL thickness maps for glaucoma indicators | OCT RNFL scans | Risk score + RNFL thickness analysis + trend chart | CNN on OCT images + statistical analysis |
| 3 | **AMD Grading (Age-Related Macular Degeneration)** | Classifies AMD stage from OCT or fundus images | OCT / Fundus image | AMD stage + drusen analysis + referral recommendation | Multi-class CNN |
| 4 | **Visual Field Analysis Summarizer** | Summarizes visual field test results and progression | Visual field test data (HFA export) | Trend analysis + progression risk + clinical summary | Time-series analysis + LLM summary |
| 5 | **Retinal Vessel Segmentation** | Segments retinal vasculature for analysis | Fundus image | Segmented vessel map + tortuosity/branching metrics | U-Net segmentation model |

### 13.5 Pathologist Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Histopathology Slide Pre-Screener** | Flags regions of interest in H&E-stained whole slide images | WSI (whole slide image, SVS/NDPI) | Annotated slide with ROIs + classification | Patch-based CNN, attention-based MIL |
| 2 | **Ki-67 Proliferation Index Calculator** | Automated Ki-67 scoring for breast/other cancers | IHC stained slide image | Ki-67 percentage + cell count + heatmap | Cell detection + classification (HoVerNet) |
| 3 | **Tumor Margin Detector** | Identifies tumor boundaries in resection specimens | WSI of resection specimen | Margin annotations + distance measurements | Segmentation model |
| 4 | **Cell Type Classifier** | Classifies cell types in tissue samples | WSI or patch images | Cell-wise classification map + distribution statistics | HoVerNet / StarDist |
| 5 | **Gleason Grading Assistant** | Assists with Gleason grading of prostate biopsies | Prostate biopsy WSI | Gleason pattern detection + suggested grade group | Multi-class CNN, attention-based MIL |
| 6 | **Digital Pathology Report Generator** | Generates pathology report from AI-assisted analysis | AI findings + specimen metadata | Structured pathology report text | LLM with pathology templates |

### 13.6 Cardiologist Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **ECG Anomaly Detector** | Classifies 12-lead ECG for arrhythmias, ST changes, conduction abnormalities | 12-lead ECG data (DICOM waveform or CSV) | Classification results + highlighted intervals | 1D CNN / Transformer, PhysioNet models |
| 2 | **Echocardiogram Auto-Measurement** | Automates ejection fraction, chamber dimensions, valve measurements | Echocardiogram DICOM video | EF%, chamber measurements + measurement overlay | EchoNet-Dynamic, video classification |
| 3 | **Heart Failure Risk Predictor** | Predicts 30-day readmission risk for heart failure patients | Patient demographics + labs + medications | Risk score + contributing factors (SHAP) | Gradient boosted model, SHAP explainability |
| 4 | **Cardiac MRI Segmentation** | Segments cardiac structures in MRI | Cardiac MRI DICOM series | Segmentation masks + volumetric analysis | nnU-Net |

### 13.7 Dermatologist Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Skin Lesion Classifier** | Classifies dermoscopic images (melanoma, BCC, SCC, benign, etc.) | Dermoscopy image | Classification + confidence + GradCAM | EfficientNet trained on ISIC, Captum |
| 2 | **Treatment Response Tracker** | Compares lesion images over time to assess treatment response | Series of lesion images with timestamps | Size/color change metrics + trend chart | Image registration + measurement |
| 3 | **Psoriasis Severity Scorer (PASI)** | Estimates PASI score from photographs | Full-body photographs | PASI score estimate + area calculations | Segmentation + severity classification |

### 13.8 Emergency Medicine Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Sepsis Early Warning System** | Predicts sepsis onset from vitals and lab trends | Vitals + lab results time series | Sepsis risk score + qSOFA/SOFA | LSTM / Transformer, qSOFA rules |
| 2 | **Trauma Assessment Assistant** | Guides structured trauma assessment and documentation | Structured trauma form input | Prioritized injury list + recommended imaging | Rule engine + NLP |
| 3 | **Chest Pain Risk Stratifier** | Calculates HEART score and risk stratification | Patient presentation data | HEART score + disposition recommendation | Validated clinical scoring + enhancement |
| 4 | **Stroke Detection Alert** | Flags imaging studies with suspected stroke findings for rapid response | CT/MRI DICOM | Stroke probability + affected region | CNN, ASPECTS scoring |

### 13.9 General Practitioner Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Patient Visit Summarizer** | Generates post-visit summary from audio or notes | Audio recording or text notes | SOAP note + billing codes | Speech-to-text (Whisper) + LLM + ICD coder |
| 2 | **Preventive Care Gap Analyzer** | Identifies overdue screenings, vaccinations, checkups | Patient record (FHIR) | Gap list + recommendations + reminders | Rule engine on USPSTF guidelines |
| 3 | **Referral Letter Drafter** | Generates referral letters with relevant history | Patient ID + referral context | Formatted referral letter text | FHIR data extraction + LLM |
| 4 | **Chronic Disease Monitor** | Tracks diabetes/hypertension/asthma metrics over time | Patient vitals/labs time series | Trend charts + alerts + adjustment suggestions | Time-series analysis + guideline rules |

### 13.10 Administrative Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Clinical Documentation Improvement (CDI)** | Reviews notes for completeness and suggests improvements | Clinical documentation text | Improvement suggestions + completeness score | NLP, medical NER |
| 2 | **Insurance Pre-Authorization Automator** | Pre-fills authorization forms from patient/order data | Order details + patient record | Completed pre-auth form | FHIR extraction + form filling logic |
| 3 | **Appointment Scheduling Optimizer** | Optimizes scheduling based on provider availability, patient priority, procedure duration | Schedule data + constraints | Optimized schedule recommendation | Constraint optimization (OR-Tools) |
| 4 | **Billing Code Auditor** | Reviews billing codes for accuracy and compliance | Submitted billing codes + clinical notes | Audit report + correction suggestions | NLP + ICD/CPT validation rules |

### 13.11 Research & Data Science Workflows

| # | Workflow | Description | Input | Output | Key AI/Tech |
|---|---------|-------------|-------|--------|-------------|
| 1 | **Data Anonymization Pipeline** | Full PHI removal for research datasets | Raw clinical data | De-identified dataset (Safe Harbor method) | NER, regex, structured anonymization |
| 2 | **Cohort Selection** | Identifies patient cohorts matching research criteria | Inclusion/exclusion criteria text | Matched patient list + statistics | NLP criteria parsing + FHIR query |
| 3 | **Model Training Pipeline** | End-to-end ML model training with versioning | Training data + hyperparameters | Trained model + metrics + model card | PyTorch + MLflow + MONAI |
| 4 | **Federated Learning Coordinator** | Coordinates model training across institutions without sharing data | Model architecture + training config | Aggregated model | Flower / PySyft |

---

## 14. Security, Privacy & Compliance

### Regulatory Framework

| Regulation | Scope | ARIA Compliance Approach |
|------------|-------|------------------------|
| **HIPAA** (USA) | PHI protection | Encryption at rest (AES-256) and in transit (TLS 1.3), access controls, audit logging, BAA support |
| **GDPR** (EU) | Personal data protection | Consent management, right to erasure, data portability, DPO documentation |
| **PIPEDA** (Canada) | Personal health information | Equivalent protections to HIPAA/GDPR |
| **FDA 21 CFR Part 11** | Electronic records/signatures | Audit trails, electronic signatures, data integrity |
| **SOC 2 Type II** | Security controls | (Roadmap) Organizational security controls |

### Security Architecture

1. **Authentication**:
   - OAuth 2.0 / OpenID Connect
   - SAML 2.0 for institutional SSO
   - Multi-factor authentication (TOTP / WebAuthn)
   - JWT access tokens (short-lived) + refresh tokens (secure, httpOnly cookies)

2. **Authorization**:
   - Role-Based Access Control (RBAC) with fine-grained permissions
   - Institution-level data isolation (multi-tenancy)
   - Workflow-level visibility controls (public / private / institution-only)
   - Patient data access governed by user role and patient consent

3. **Data Protection**:
   - AES-256 encryption at rest for all stored data
   - TLS 1.3 for all data in transit
   - Field-level encryption for PHI in database
   - MinIO server-side encryption for stored files
   - DICOM anonymization tools built-in

4. **Execution Sandboxing**:
   - Every workflow execution runs in an isolated Docker container
   - Containers have no network access by default (configurable per-node)
   - Resource limits (CPU, memory, time) per execution
   - Read-only filesystem mounts where possible
   - Code review requirement for community-contributed `python`/`javascript` nodes

5. **Audit & Logging**:
   - Every data access, workflow execution, and administrative action is logged
   - Immutable audit trail stored separately from application data
   - Log retention configurable per compliance requirements
   - Alerting on suspicious access patterns

6. **Vulnerability Management**:
   - Dependency scanning (Dependabot / Snyk)
   - Container image scanning (Trivy)
   - Static Application Security Testing (SAST) in CI/CD
   - Regular penetration testing (roadmap)

### Data Residency

- **On-Premise Deployment**: ARIA is designed for on-premise deployment within hospital infrastructure, ensuring data never leaves the institution's network.
- **Cloud Option**: For institutions comfortable with cloud, ARIA can be deployed on private cloud (AWS, Azure, GCP) within the institution's VPC with data residency guarantees.

---

## 15. Deployment Strategy

### Local / Development

```yaml
# docker-compose.yml (simplified)
version: "3.9"
services:
  frontend:
    build: ./frontend
    ports: ["3000:3000"]
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
    depends_on: [core-api]

  core-api:
    build: ./backend/core
    ports: ["8000:8000"]
    environment:
      - DATABASE_URL=postgresql://aria:aria@postgres:5432/aria
      - REDIS_URL=redis://redis:6379/0
      - MINIO_ENDPOINT=minio:9000
    depends_on: [postgres, redis, minio]

  workflow-executor:
    build: ./backend/executor
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock  # Docker-in-Docker for sandboxed execution
    environment:
      - REDIS_URL=redis://redis:6379/0
      - DATABASE_URL=postgresql://aria:aria@postgres:5432/aria
    depends_on: [redis, postgres]

  ml-service:
    build: ./backend/ml
    ports: ["8001:8001"]
    environment:
      - MODEL_STORAGE=s3://aria-models
      - MINIO_ENDPOINT=minio:9000
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    depends_on: [minio]

  medical-gateway:
    build: ./backend/medical-gateway
    ports: ["8002:8002", "2575:2575"]  # REST + HL7 MLLP
    environment:
      - ORTHANC_URL=http://orthanc:8042
    depends_on: [orthanc]

  postgres:
    image: postgres:16-alpine
    environment:
      - POSTGRES_USER=aria
      - POSTGRES_PASSWORD=aria
      - POSTGRES_DB=aria
    volumes: ["pgdata:/var/lib/postgresql/data"]
    ports: ["5432:5432"]

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    environment:
      - MINIO_ROOT_USER=aria
      - MINIO_ROOT_PASSWORD=ariapassword
    ports: ["9000:9000", "9001:9001"]
    volumes: ["minio_data:/data"]

  orthanc:
    image: orthancteam/orthanc
    ports: ["4242:4242", "8042:8042"]  # DICOM + REST
    volumes: ["orthanc_data:/var/lib/orthanc/db"]

  meilisearch:
    image: getmeili/meilisearch:latest
    ports: ["7700:7700"]
    environment:
      - MEILI_MASTER_KEY=aria_search_key
    volumes: ["meili_data:/meili_data"]

volumes:
  pgdata:
  minio_data:
  orthanc_data:
  meili_data:
```

### Production (Kubernetes)

- **Helm Charts** provided for Kubernetes deployment
- **Horizontal Pod Autoscaling** for Core API and ML Service
- **GPU Node Pools** for ML inference pods
- **Persistent Volume Claims** for PostgreSQL, MinIO, Orthanc
- **Ingress Controller** (Traefik / Nginx Ingress) with TLS termination
- **Secrets Management**: Kubernetes Secrets or external (HashiCorp Vault)
- **Monitoring Stack**: Prometheus + Grafana deployed via Helm

---

## 16. MVP Scope & Hackathon Roadmap

### Hackathon MVP (48-72 hours)

**Goal**: A functional demo that showcases ARIA's vision with 2-3 working workflows.

#### MVP Features (Must Have)

| Priority | Feature | Implementation |
|----------|---------|---------------|
| P0 | **User Registration & Login** | FastAPI + JWT auth, simple role selection |
| P0 | **Dashboard** | Role-specific landing page with recommended workflows |
| P0 | **Workflow Builder (Visual Editor)** | React Flow-based, 4-5 node types (python, pytorch_model, captum, rule_engine, llm) |
| P0 | **Workflow Execution** | Celery-based executor, run a complete workflow end-to-end |
| P0 | **2-3 Demo Workflows** | Chest X-ray pre-screener, Diabetic Retinopathy grader, Clinical note summarizer |
| P0 | **Marketplace Browse** | Basic grid view with search and filter |
| P0 | **DICOM Integration** | Basic DICOM read/display via Orthanc + Cornerstone.js |
| P1 | **Workflow YAML/JSON Export/Import** | Upload and download workflow definitions |
| P1 | **User Profiles** | Basic profile page showing published workflows |
| P1 | **XAI Visualization** | GradCAM heatmap overlay on medical images |

#### MVP Features (Nice to Have)

| Priority | Feature |
|----------|---------|
| P2 | AI-powered workflow generation from text |
| P2 | Institution pages |
| P2 | Scheduling & automation |
| P2 | Full marketplace with reviews |
| P2 | Git repository import |
| P2 | Real-time collaboration |

### Hackathon Demo Script

1. **Intro** (30s): Show the problem — clinician overwhelmed with scans
2. **Sign Up** (15s): Register as a radiologist
3. **Dashboard** (15s): See personalized workflow recommendations
4. **Run Demo Workflow** (60s): Execute Chest X-ray pre-screener
   - Upload a DICOM chest X-ray
   - See AI classification results (pneumonia detected, 0.87 confidence)
   - View GradCAM heatmap showing model attention
   - Generate a draft radiology report
5. **Build a Workflow** (45s): Show visual editor, drag-and-drop nodes, connect them
6. **Marketplace** (30s): Browse available workflows by specialty
7. **Vision** (30s): Show mockups of developer profiles, marketplace, institution pages

### Post-Hackathon Roadmap

| Phase | Timeline | Features |
|-------|----------|----------|
| **Alpha** | Month 1-2 | Full workflow engine, marketplace with payments, institution pages, HL7 FHIR integration |
| **Beta** | Month 3-4 | AI workflow generation, Git import, scheduling, real-time collaboration |
| **v1.0** | Month 5-6 | Production hardening, compliance certifications, mobile responsive, public launch |
| **v2.0** | Month 7-12 | Federated learning, mobile app, international standards (IHE profiles), multi-language |

---

## 17. Pitch Structure

### Elevator Pitch (30 seconds)

> "Healthcare practitioners spend hours on tasks AI could handle in seconds — but they can't access or deploy AI tools. ARIA is the HuggingFace-meets-N8N for healthcare: a platform where clinicians build, discover, and automate AI workflows without writing a single line of code. From radiology pre-screening to pathology slide analysis, ARIA puts healthcare AI in the hands of those who need it most."

### Full Pitch Deck Outline (5 minutes)

| Slide | Content | Duration |
|-------|---------|----------|
| 1. **Title** | ARIA — Build. Share. Heal. | 10s |
| 2. **Problem** | Healthcare AI gap: powerful tools exist but clinicians can't use them. Stats on clinician burnout, time wasted on manual tasks. | 45s |
| 3. **Solution** | ARIA platform overview. Visual workflow builder. Marketplace. Medical standards integration. | 60s |
| 4. **Demo** | Live demo: Run a chest X-ray workflow, see results + XAI, show visual editor. | 90s |
| 5. **How It Works** | Architecture diagram. YAML workflow format. Node types. | 30s |
| 6. **Market & Users** | Target personas. Market size. | 30s |
| 7. **Business Model** | Marketplace commission, institutional licenses, developer ecosystem. | 30s |
| 8. **Traction / Proof** | Demo workflows built. Technology validated. Open-source community potential. | 20s |
| 9. **Team** | Team members, expertise, why this team. | 15s |
| 10. **Ask / CTA** | What we're looking for (investment, partners, pilot hospitals). Vision for the future. | 30s |

### Key Metrics to Highlight

- Number of workflow templates available at launch
- Time saved per workflow (e.g., "Chest X-ray pre-screening: 3 minutes → 15 seconds")
- Number of supported medical AI models
- Standards supported (DICOM, HL7 FHIR, PACS, RIS)

---

## 18. Gaps, Risks & Open Questions

### Identified Gaps (Items Missing from Original Spec)

| # | Gap | Resolution in This Document |
|---|-----|---------------------------|
| 1 | **No authentication/authorization design** | Added: OAuth 2.0, RBAC, JWT, SAML SSO (Section 14) |
| 2 | **No data model / schema** | Added: Full entity relationship model (Section 10) |
| 3 | **No API design** | Implied in architecture; detailed OpenAPI spec should be generated from FastAPI models |
| 4 | **No security/compliance plan** | Added: HIPAA, GDPR, encryption, sandboxing, audit trail (Section 14) |
| 5 | **No deployment architecture** | Added: Docker Compose for dev, Kubernetes for prod (Section 15) |
| 6 | **UI/UX had no page breakdown** | Added: 12 pages with detailed component descriptions (Section 12) |
| 7 | **Workflow format not specified** | Added: Full YAML/JSON schema with example (Section 6.1) |
| 8 | **No event-driven / trigger system** | Added: Cron, event-driven, patient-linked, batch modes (Section 6.7) |
| 9 | **Marketplace economics not defined** | Added: Pricing models, developer earnings, reviews (Section 6.4) |
| 10 | **No searchability / discovery** | Added: Meilisearch, full-text search, filters, categories (Sections 6.4, 9) |
| 11 | **Patient context not formalized** | Added: PatientContext entity, linked workflows, FHIR reference (Sections 10, 12.10) |
| 12 | **XAI not detailed** | Added: Captum integration with specific methods, model cards (Sections 6.1, 6.8) |
| 13 | **"Incomplete sentence" in original** | Original text cuts off at "And also make the either individual person taking the c" — Interpreted as developer/freelancer marketplace features (Section 6.5) |
| 14 | **No monitoring/observability** | Added: Prometheus, Grafana, execution dashboards (Sections 9, 12.9) |
| 15 | **No multi-language/i18n** | Not in MVP; flagged for v2.0 roadmap |
| 16 | **No mobile design** | Desktop-first noted; responsive design in MVP, mobile app in v2.0 |
| 17 | **Notification system not specified** | Added: In-app, email, webhook notifications (Section 6.7) |
| 18 | **No error handling / retry strategy** | Added: Execution failure handling, retry mechanics in workflow engine |

### Technical Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| **Docker-in-Docker security** | Container escape vulnerability | Use rootless Docker, gVisor sandboxing, strict seccomp profiles |
| **LLM hallucination in clinical context** | Incorrect medical information | Always human-in-the-loop review; disclaimers; confidence scores |
| **GPU resource contention** | Slow inference under load | Queue management, model optimization (ONNX), horizontal scaling |
| **Medical data breach** | Legal, ethical, reputational | Defense-in-depth security, encryption, audit trails, penetration testing |
| **Regulatory compliance scope** | FDA SaMD classification may apply | Clearly label AI outputs as "assistive, not diagnostic"; consult regulatory counsel |
| **Workflow code injection** | Malicious code in user-submitted nodes | Sandboxed execution, code review, static analysis, resource limits |

### Open Questions

1. **SaMD (Software as a Medical Device) Classification**: Does ARIA or any specific workflow require FDA 510(k) or CE marking? → Likely need regulatory counsel.
2. **Payment Processing**: For marketplace — Stripe Connect or similar? → Define in Alpha phase.
3. **Model Liability**: Who is liable when an AI model within a workflow provides incorrect results? → Needs legal framework and clear disclaimers.
4. **Data Ownership**: When workflows are shared, who owns the processed patient data vs. the workflow definition? → Clear licensing and terms.
5. **Offline Mode**: Should ARIA support offline execution for institutions with limited connectivity? → Flagged for v2.0.
6. **Multi-tenancy Architecture**: Shared database with row-level security vs. separate databases per institution? → Recommended: Shared DB with schema isolation for MVP, separate for enterprise.
7. **Integration Testing with Real PACS/RIS**: Need access to test environments with actual medical systems → Partner with a pilot hospital.

---

## 19. Glossary

| Term | Definition |
|------|-----------|
| **ARIA** | Augmented Real-time Intelligent Assistant — the platform name |
| **CDA** | Clinical Document Architecture — HL7 standard for clinical documents |
| **DICOM** | Digital Imaging and Communications in Medicine — standard for medical imaging |
| **EHR / EMR** | Electronic Health Record / Electronic Medical Record |
| **ESI** | Emergency Severity Index — triage scoring system |
| **FHIR** | Fast Healthcare Interoperability Resources — modern HL7 standard for healthcare data exchange |
| **GradCAM** | Gradient-weighted Class Activation Mapping — XAI technique for CNN visualization |
| **HL7** | Health Level 7 — standards for healthcare data exchange |
| **ICD** | International Classification of Diseases — diagnostic coding system |
| **IHE** | Integrating the Healthcare Enterprise — interoperability profiles |
| **LOINC** | Logical Observation Identifiers Names and Codes — lab/clinical observation codes |
| **MIL** | Multiple Instance Learning — ML technique for weakly-labeled data (used in pathology) |
| **MLLP** | Minimal Lower Layer Protocol — TCP-based protocol for HL7 v2 messages |
| **MONAI** | Medical Open Network for AI — PyTorch-based framework for medical imaging |
| **OCT** | Optical Coherence Tomography — retinal imaging technique |
| **PACS** | Picture Archiving and Communication System — medical image management |
| **PHI** | Protected Health Information — HIPAA-defined sensitive health data |
| **RBAC** | Role-Based Access Control — authorization model |
| **RIS** | Radiology Information System — radiology workflow management |
| **SaMD** | Software as a Medical Device — regulatory classification |
| **SHAP** | SHapley Additive exPlanations — XAI technique |
| **SNOMED CT** | Systematized Nomenclature of Medicine Clinical Terms — clinical terminology |
| **WSI** | Whole Slide Image — high-resolution digitized pathology slide |
| **XAI** | Explainable AI — techniques to make AI decisions interpretable |

---

## File Structure (Proposed Repository Layout)

```
aria/
├── README.md
├── LICENSE
├── docker-compose.yml
├── docker-compose.prod.yml
├── .env.example
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── cd.yml
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   ├── tailwind.config.ts
│   ├── public/
│   │   └── assets/
│   ├── src/
│   │   ├── app/                    # Next.js App Router pages
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx            # Landing page
│   │   │   ├── login/
│   │   │   ├── register/
│   │   │   ├── dashboard/
│   │   │   ├── workflows/
│   │   │   │   ├── page.tsx        # Workflow list
│   │   │   │   ├── new/
│   │   │   │   │   └── page.tsx    # Workflow builder
│   │   │   │   └── [id]/
│   │   │   │       ├── page.tsx    # Workflow detail
│   │   │   │       └── edit/
│   │   │   ├── marketplace/
│   │   │   ├── institutions/
│   │   │   │   └── [id]/
│   │   │   ├── users/
│   │   │   │   └── [id]/
│   │   │   ├── executions/
│   │   │   │   └── [id]/
│   │   │   ├── patients/
│   │   │   │   └── [id]/
│   │   │   ├── settings/
│   │   │   └── admin/
│   │   ├── components/
│   │   │   ├── ui/                 # shadcn/ui components
│   │   │   ├── workflow-editor/    # React Flow components
│   │   │   ├── marketplace/
│   │   │   ├── dashboard/
│   │   │   ├── dicom-viewer/      # Cornerstone.js integration
│   │   │   └── shared/
│   │   ├── lib/
│   │   │   ├── api.ts             # API client
│   │   │   ├── auth.ts            # Auth utilities
│   │   │   └── utils.ts
│   │   ├── hooks/
│   │   ├── stores/                # Zustand stores
│   │   └── types/
│   └── tests/
├── backend/
│   ├── core/                      # Core API service
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── alembic/
│   │   │   └── versions/
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── models/            # SQLAlchemy models
│   │   │   │   ├── user.py
│   │   │   │   ├── workflow.py
│   │   │   │   ├── institution.py
│   │   │   │   ├── marketplace.py
│   │   │   │   ├── execution.py
│   │   │   │   └── patient.py
│   │   │   ├── schemas/           # Pydantic schemas
│   │   │   ├── routers/           # API route handlers
│   │   │   │   ├── auth.py
│   │   │   │   ├── users.py
│   │   │   │   ├── workflows.py
│   │   │   │   ├── marketplace.py
│   │   │   │   ├── institutions.py
│   │   │   │   ├── executions.py
│   │   │   │   └── patients.py
│   │   │   ├── services/          # Business logic
│   │   │   ├── middleware/
│   │   │   │   ├── auth.py
│   │   │   │   └── logging.py
│   │   │   └── utils/
│   │   └── tests/
│   ├── executor/                  # Workflow Executor service
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── dag_engine.py      # DAG parsing and execution
│   │   │   ├── node_runners/      # Per-node-type execution logic
│   │   │   │   ├── python_runner.py
│   │   │   │   ├── pytorch_runner.py
│   │   │   │   ├── llm_runner.py
│   │   │   │   ├── captum_runner.py
│   │   │   │   ├── dicom_runner.py
│   │   │   │   ├── fhir_runner.py
│   │   │   │   ├── rule_engine.py
│   │   │   │   └── docker_runner.py
│   │   │   ├── sandbox/           # Container isolation logic
│   │   │   ├── tasks.py           # Celery task definitions
│   │   │   └── scheduler.py       # Cron/event scheduler
│   │   └── tests/
│   ├── ml/                        # ML/AI Service
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── inference.py       # Model inference endpoints
│   │   │   ├── model_registry.py  # Model version management
│   │   │   ├── xai.py             # Captum-based explainability
│   │   │   └── models/            # Pre-loaded model definitions
│   │   └── tests/
│   ├── medical-gateway/           # Medical Standards Gateway
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── dicom_gateway.py   # DICOM operations
│   │   │   ├── fhir_client.py     # FHIR resource operations
│   │   │   ├── hl7v2_listener.py  # HL7 v2 MLLP listener
│   │   │   └── pacs_connector.py  # PACS query/retrieve
│   │   └── tests/
│   └── agent/                     # AI Agent Service
│       ├── Dockerfile
│       ├── pyproject.toml
│       ├── app/
│       │   ├── main.py
│       │   ├── workflow_generator.py  # NL → workflow generation
│       │   ├── git_importer.py        # Git repo analysis
│       │   ├── recommender.py         # Workflow recommendations
│       │   └── prompts/               # LLM prompt templates
│       └── tests/
├── workflows/                     # Pre-built workflow templates
│   ├── radiology/
│   │   ├── chest_xray_prescreen.yaml
│   │   ├── ct_pe_detector.yaml
│   │   └── brain_mri_segmentation.yaml
│   ├── ophthalmology/
│   │   ├── diabetic_retinopathy.yaml
│   │   └── glaucoma_risk.yaml
│   ├── pathology/
│   │   ├── histopath_prescreener.yaml
│   │   └── ki67_scorer.yaml
│   ├── nursing/
│   │   ├── triage_scorer.yaml
│   │   └── shift_handoff.yaml
│   ├── cardiology/
│   │   ├── ecg_anomaly.yaml
│   │   └── echo_measurement.yaml
│   ├── emergency/
│   │   ├── sepsis_warning.yaml
│   │   └── chest_pain_stratifier.yaml
│   ├── general/
│   │   ├── clinical_summarizer.yaml
│   │   ├── icd_coder.yaml
│   │   └── med_interaction_checker.yaml
│   └── admin/
│       ├── cdi_reviewer.yaml
│       └── scheduling_optimizer.yaml
├── models/                        # Pre-trained model artifacts (or download scripts)
│   ├── README.md
│   └── download_models.sh
├── docs/
│   ├── architecture.md
│   ├── api-reference.md
│   ├── deployment-guide.md
│   ├── workflow-schema.md
│   ├── contributing.md
│   └── security.md
└── scripts/
    ├── setup.sh
    ├── seed_db.py
    ├── create_demo_data.py
    └── run_demo.sh
```

---

*This document serves as the complete specification for ARIA. It is designed to be consumed by agentic AI coding tools and human developers alike to build the platform from scratch.*

**Document Version**: 1.0.0  
**Last Updated**: April 10, 2026  
**Status**: Ready for Implementation
