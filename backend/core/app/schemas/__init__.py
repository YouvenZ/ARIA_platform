import math
import uuid
from datetime import datetime
from typing import Generic, TypeVar
from pydantic import BaseModel, EmailStr, Field


# ─── Pagination ──────────────────────────────────────────────

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int


# ─── Auth Schemas ────────────────────────────────────────────

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: str | None = None


# ─── User Schemas ────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    full_name: str = Field(min_length=1, max_length=255)
    role: str = "clinician"
    specialty: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    full_name: str | None = None
    bio: str | None = None
    specialty: str | None = None
    avatar_url: str | None = None


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    role: str
    specialty: str | None
    bio: str | None
    avatar_url: str | None
    developer_badge: bool
    institution_id: uuid.UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}


class UserPublicResponse(BaseModel):
    id: uuid.UUID
    full_name: str
    role: str
    specialty: str | None
    bio: str | None
    avatar_url: str | None
    developer_badge: bool

    model_config = {"from_attributes": True}


# ─── Workflow Schemas ────────────────────────────────────────

class WorkflowNodeSchema(BaseModel):
    node_id: str
    type: str
    label: str | None = None
    config: dict | None = None
    position_x: float = 0
    position_y: float = 0


class WorkflowEdgeSchema(BaseModel):
    source_node_id: str
    target_node_id: str
    source_port: str | None = None
    target_port: str | None = None


class WorkflowCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    definition: dict | None = None
    license: str | None = None
    visibility: str = "public"
    tags: list[str] = []
    labels: list[str] = []
    category: str | None = None
    nodes: list[WorkflowNodeSchema] = []
    edges: list[WorkflowEdgeSchema] = []


class WorkflowUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    definition: dict | None = None
    visibility: str | None = None
    status: str | None = None
    tags: list[str] | None = None
    labels: list[str] | None = None
    category: str | None = None
    nodes: list[WorkflowNodeSchema] | None = None
    edges: list[WorkflowEdgeSchema] | None = None


class WorkflowResponse(BaseModel):
    id: uuid.UUID
    author_id: uuid.UUID
    name: str
    slug: str
    description: str | None
    version: str
    definition: dict | None
    license: str | None
    visibility: str
    status: str
    tags: list | None
    labels: list | None
    category: str | None
    fork_count: int
    star_count: int
    execution_count: int
    created_at: datetime
    updated_at: datetime
    author: UserPublicResponse | None = None

    model_config = {"from_attributes": True}


class WorkflowListResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    version: str
    visibility: str
    status: str
    tags: list | None
    category: str | None
    fork_count: int
    star_count: int
    execution_count: int
    created_at: datetime
    author: UserPublicResponse | None = None

    model_config = {"from_attributes": True}


# ─── Execution Schemas ───────────────────────────────────────

class ExecutionCreate(BaseModel):
    workflow_id: uuid.UUID
    inputs: dict | None = None


class ExecutionResponse(BaseModel):
    id: uuid.UUID
    workflow_id: uuid.UUID
    triggered_by: uuid.UUID
    status: str
    inputs: dict | None
    outputs: dict | None
    logs: list | None
    node_statuses: dict | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Marketplace Schemas ─────────────────────────────────────

class MarketplaceListingCreate(BaseModel):
    workflow_id: uuid.UUID
    price: float = 0.0
    pricing_model: str = "free"
    category: str | None = None


class MarketplaceListingResponse(BaseModel):
    id: uuid.UUID
    workflow_id: uuid.UUID
    price: float
    pricing_model: str
    category: str | None
    featured: bool
    downloads: int
    rating_avg: float
    rating_count: int
    created_at: datetime
    workflow: WorkflowListResponse | None = None

    model_config = {"from_attributes": True}


# ─── Review Schemas ──────────────────────────────────────────

class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    text: str | None = None


class ReviewResponse(BaseModel):
    id: uuid.UUID
    workflow_id: uuid.UUID
    author_id: uuid.UUID
    rating: int
    text: str | None
    created_at: datetime
    author: UserPublicResponse | None = None

    model_config = {"from_attributes": True}


# ─── Institution Schemas ─────────────────────────────────────

class InstitutionResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    type: str
    logo_url: str | None
    description: str | None
    contact_email: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
