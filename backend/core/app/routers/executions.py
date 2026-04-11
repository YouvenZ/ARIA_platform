import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import User, Workflow, Execution, ExecutionStatus
from app.schemas import ExecutionCreate, ExecutionResponse, PaginatedResponse
from app.auth import get_current_user
from app.pipeline_executor import execute_pipeline

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/executions", tags=["executions"])


@router.post("/", response_model=ExecutionResponse, status_code=201)
async def create_execution(
    data: ExecutionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify workflow exists
    result = await db.execute(select(Workflow).where(Workflow.id == data.workflow_id))
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    execution = Execution(
        workflow_id=data.workflow_id,
        triggered_by=current_user.id,
        status=ExecutionStatus.QUEUED,
        inputs=data.inputs,
    )
    db.add(execution)
    workflow.execution_count += 1
    await db.flush()
    await db.refresh(execution)

    execution.status = ExecutionStatus.RUNNING
    execution.started_at = datetime.utcnow()
    await db.flush()

    try:
        pipeline_result = await execute_pipeline(
            workflow.definition or {},
            data.inputs,
        )
        execution.status = ExecutionStatus.SUCCESS
        execution.outputs = pipeline_result
        execution.logs = pipeline_result.get("execution_log", [])
        execution.node_statuses = {
            nid: res.get("status", "completed")
            for nid, res in pipeline_result.get("node_results", {}).items()
        }
    except Exception as exc:
        logger.exception("Pipeline execution failed for workflow %s", data.workflow_id)
        execution.status = ExecutionStatus.FAILED
        execution.outputs = {"error": str(exc)}
        execution.logs = [
            {
                "timestamp": datetime.utcnow().isoformat(),
                "level": "error",
                "message": f"Pipeline failed: {exc}",
            }
        ]

    execution.completed_at = datetime.utcnow()
    await db.flush()
    await db.refresh(execution)
    return execution


@router.get("/", response_model=PaginatedResponse[ExecutionResponse])
async def list_executions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    workflow_id: str | None = None,
    status: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    base_query = select(Execution).where(Execution.triggered_by == current_user.id)

    if workflow_id:
        base_query = base_query.where(Execution.workflow_id == workflow_id)
    if status:
        base_query = base_query.where(Execution.status == status)

    # Count total
    count_result = await db.execute(select(func.count()).select_from(base_query.subquery()))
    total = count_result.scalar() or 0

    query = (
        base_query
        .order_by(Execution.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
    )

    result = await db.execute(query)
    import math
    return {
        "items": result.scalars().all(),
        "total": total,
        "page": page,
        "page_size": per_page,
        "pages": math.ceil(total / per_page) if per_page else 0,
    }


@router.get("/{execution_id}", response_model=ExecutionResponse)
async def get_execution(
    execution_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Execution).where(
            Execution.id == execution_id,
            Execution.triggered_by == current_user.id,
        )
    )
    execution = result.scalar_one_or_none()
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return execution
