from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import User, Workflow, Execution
from app.schemas import UserResponse, UserPublicResponse, UserUpdate
from app.auth import get_current_user

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/me/stats")
async def get_my_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Count workflows
    wf_result = await db.execute(
        select(func.count()).select_from(Workflow).where(Workflow.author_id == current_user.id)
    )
    workflow_count = wf_result.scalar() or 0

    # Count published workflows
    pub_result = await db.execute(
        select(func.count()).select_from(Workflow).where(
            Workflow.author_id == current_user.id, Workflow.status == "published"
        )
    )
    published_count = pub_result.scalar() or 0

    # Sum stars
    star_result = await db.execute(
        select(func.coalesce(func.sum(Workflow.star_count), 0)).where(
            Workflow.author_id == current_user.id
        )
    )
    total_stars = star_result.scalar() or 0

    # Count executions
    exec_result = await db.execute(
        select(func.count()).select_from(Execution).where(
            Execution.triggered_by == current_user.id
        )
    )
    execution_count = exec_result.scalar() or 0

    return {
        "workflow_count": workflow_count,
        "published_count": published_count,
        "total_stars": total_stars,
        "execution_count": execution_count,
    }


@router.patch("/me", response_model=UserResponse)
async def update_profile(
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    await db.flush()
    await db.refresh(current_user)
    return current_user


@router.get("/{user_id}", response_model=UserPublicResponse)
async def get_user(user_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
