import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from slugify import slugify
from app.database import get_db
from app.models import User, Workflow, WorkflowNode, WorkflowEdge, WorkflowStatus, WorkflowVisibility, Star
from app.schemas import (
    WorkflowCreate, WorkflowUpdate, WorkflowResponse, WorkflowListResponse,
    PaginatedResponse,
)
from app.auth import get_current_user

router = APIRouter(prefix="/api/workflows", tags=["workflows"])


@router.post("/", response_model=WorkflowResponse, status_code=201)
async def create_workflow(
    data: WorkflowCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    slug = slugify(data.name)
    # Ensure unique slug for this author
    result = await db.execute(
        select(Workflow).where(Workflow.author_id == current_user.id, Workflow.slug == slug)
    )
    if result.scalar_one_or_none():
        slug = f"{slug}-{uuid.uuid4().hex[:6]}"

    workflow = Workflow(
        author_id=current_user.id,
        name=data.name,
        slug=slug,
        description=data.description,
        definition=data.definition,
        license=data.license,
        visibility=data.visibility,
        tags=data.tags,
        labels=data.labels,
        category=data.category,
    )
    db.add(workflow)
    await db.flush()

    # Add nodes
    for node_data in data.nodes:
        node = WorkflowNode(
            workflow_id=workflow.id,
            node_id=node_data.node_id,
            type=node_data.type,
            label=node_data.label,
            config=node_data.config,
            position_x=node_data.position_x,
            position_y=node_data.position_y,
        )
        db.add(node)

    # Add edges
    for edge_data in data.edges:
        edge = WorkflowEdge(
            workflow_id=workflow.id,
            source_node_id=edge_data.source_node_id,
            target_node_id=edge_data.target_node_id,
            source_port=edge_data.source_port,
            target_port=edge_data.target_port,
        )
        db.add(edge)

    await db.flush()
    await db.refresh(workflow)
    return workflow


@router.get("/", response_model=PaginatedResponse[WorkflowListResponse])
async def list_workflows(
    db: AsyncSession = Depends(get_db),
    category: str | None = None,
    status: str | None = None,
    tag: str | None = None,
    search: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    base_query = select(Workflow).where(Workflow.visibility == WorkflowVisibility.PUBLIC)

    if status:
        base_query = base_query.where(Workflow.status == status)
    if category:
        base_query = base_query.where(Workflow.category == category)
    if search:
        base_query = base_query.where(Workflow.name.ilike(f"%{search}%"))

    # Count total
    count_result = await db.execute(select(func.count()).select_from(base_query.subquery()))
    total = count_result.scalar() or 0

    query = (
        base_query
        .options(selectinload(Workflow.author))
        .order_by(Workflow.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
    )

    result = await db.execute(query)
    workflows = result.scalars().all()
    import math
    return {
        "items": workflows,
        "total": total,
        "page": page,
        "page_size": per_page,
        "pages": math.ceil(total / per_page) if per_page else 0,
    }


@router.get("/my", response_model=list[WorkflowListResponse])
async def list_my_workflows(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Workflow)
        .options(selectinload(Workflow.author))
        .where(Workflow.author_id == current_user.id)
        .order_by(Workflow.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Workflow)
        .options(selectinload(Workflow.author))
        .where(Workflow.id == workflow_id)
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


@router.patch("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: str,
    data: WorkflowUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    if workflow.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    update_data = data.model_dump(exclude_unset=True)

    # Handle nodes/edges separately
    nodes_data = update_data.pop("nodes", None)
    edges_data = update_data.pop("edges", None)

    for field, value in update_data.items():
        setattr(workflow, field, value)

    if nodes_data is not None:
        # Delete existing nodes and recreate
        existing = await db.execute(
            select(WorkflowNode).where(WorkflowNode.workflow_id == workflow.id)
        )
        for n in existing.scalars().all():
            await db.delete(n)
        for node_data in nodes_data:
            node = WorkflowNode(
                workflow_id=workflow.id,
                node_id=node_data.node_id,
                type=node_data.type,
                label=node_data.label,
                config=node_data.config,
                position_x=node_data.position_x,
                position_y=node_data.position_y,
            )
            db.add(node)

    if edges_data is not None:
        existing = await db.execute(
            select(WorkflowEdge).where(WorkflowEdge.workflow_id == workflow.id)
        )
        for e in existing.scalars().all():
            await db.delete(e)
        for edge_data in edges_data:
            edge = WorkflowEdge(
                workflow_id=workflow.id,
                source_node_id=edge_data.source_node_id,
                target_node_id=edge_data.target_node_id,
                source_port=edge_data.source_port,
                target_port=edge_data.target_port,
            )
            db.add(edge)

    await db.flush()
    await db.refresh(workflow)
    return workflow


@router.delete("/{workflow_id}", status_code=204)
async def delete_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    if workflow.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    await db.delete(workflow)


@router.post("/{workflow_id}/fork", response_model=WorkflowResponse, status_code=201)
async def fork_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    original = result.scalar_one_or_none()
    if not original:
        raise HTTPException(status_code=404, detail="Workflow not found")

    slug = f"{original.slug}-fork-{uuid.uuid4().hex[:6]}"
    forked = Workflow(
        author_id=current_user.id,
        name=f"{original.name} (Fork)",
        slug=slug,
        description=original.description,
        definition=original.definition,
        license=original.license,
        visibility=WorkflowVisibility.PRIVATE,
        tags=original.tags,
        labels=[],
        category=original.category,
        forked_from=original.id,
    )
    db.add(forked)

    original.fork_count += 1
    await db.flush()
    await db.refresh(forked)
    return forked


# ─── Star / Unstar ───────────────────────────────────────────

@router.post("/{workflow_id}/star", status_code=201)
async def star_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    existing = await db.execute(
        select(Star).where(Star.user_id == current_user.id, Star.workflow_id == workflow.id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already starred")

    star = Star(user_id=current_user.id, workflow_id=workflow.id)
    db.add(star)
    workflow.star_count += 1
    await db.flush()
    return {"starred": True, "star_count": workflow.star_count}


@router.delete("/{workflow_id}/star", status_code=200)
async def unstar_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    star_result = await db.execute(
        select(Star).where(Star.user_id == current_user.id, Star.workflow_id == workflow.id)
    )
    star = star_result.scalar_one_or_none()
    if not star:
        raise HTTPException(status_code=400, detail="Not starred")

    await db.delete(star)
    workflow.star_count = max(0, workflow.star_count - 1)
    await db.flush()
    return {"starred": False, "star_count": workflow.star_count}


@router.get("/{workflow_id}/star")
async def check_star(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Star).where(Star.user_id == current_user.id, Star.workflow_id == workflow_id)
    )
    return {"starred": result.scalar_one_or_none() is not None}


# ─── Publish / Unpublish ─────────────────────────────────────

@router.post("/{workflow_id}/publish", response_model=WorkflowResponse)
async def publish_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Workflow).options(selectinload(Workflow.author)).where(Workflow.id == workflow_id)
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    if workflow.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    workflow.status = WorkflowStatus.PUBLISHED
    workflow.visibility = WorkflowVisibility.PUBLIC
    await db.flush()
    await db.refresh(workflow)
    return workflow


@router.post("/{workflow_id}/unpublish", response_model=WorkflowResponse)
async def unpublish_workflow(
    workflow_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Workflow).options(selectinload(Workflow.author)).where(Workflow.id == workflow_id)
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    if workflow.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    workflow.status = WorkflowStatus.DRAFT
    workflow.visibility = WorkflowVisibility.PRIVATE
    await db.flush()
    await db.refresh(workflow)
    return workflow
