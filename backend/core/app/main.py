from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import init_db
from app.routers import auth, users, workflows, marketplace, executions, files

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="ARIA — Augmented Real-time Intelligent Assistant for Healthcare",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(workflows.router)
app.include_router(marketplace.router)
app.include_router(executions.router)
app.include_router(files.router)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "app": settings.APP_NAME, "version": settings.APP_VERSION}


@app.get("/api/specialties")
async def list_specialties():
    return [
        {"id": "radiology",        "name": "Radiology",             "icon": "scan"},
        {"id": "pathology",        "name": "Pathology & Lab",       "icon": "microscope"},
        {"id": "ophthalmology",    "name": "Ophthalmology",         "icon": "eye"},
        {"id": "cardiology",       "name": "Cardiology",            "icon": "heart-pulse"},
        {"id": "dermatology",      "name": "Dermatology",           "icon": "hand"},
        {"id": "emergency",        "name": "Emergency Medicine",    "icon": "siren"},
        {"id": "neurology",        "name": "Neurology",             "icon": "brain"},
        {"id": "pediatrics",       "name": "Pediatrics",            "icon": "baby"},
        {"id": "pharmacy",         "name": "Pharmacy",              "icon": "pill"},
        {"id": "nursing",          "name": "Nursing",               "icon": "activity"},
        {"id": "general_practice", "name": "General Practice",      "icon": "stethoscope"},
        {"id": "administration",   "name": "Administration",        "icon": "clipboard"},
        {"id": "research",         "name": "Research / Data Science","icon": "flask-conical"},
        {"id": "cross_specialty",  "name": "Cross-Specialty",       "icon": "layers"},
    ]


@app.get("/api/workflow-categories")
async def list_workflow_categories():
    return [
        "radiology", "pathology", "ophthalmology", "cardiology",
        "dermatology", "emergency", "neurology", "pediatrics",
        "pharmacy", "nursing", "general_practice",
        "administration", "research", "cross_specialty",
    ]
