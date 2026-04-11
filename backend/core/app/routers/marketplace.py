from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models import (
    User, Workflow, MarketplaceListing, Review, WorkflowStatus
)
from app.schemas import (
    MarketplaceListingCreate, MarketplaceListingResponse,
    ReviewCreate, ReviewResponse, PaginatedResponse,
)
from app.auth import get_current_user

router = APIRouter(prefix="/api/marketplace", tags=["marketplace"])


@router.get("/", response_model=PaginatedResponse[MarketplaceListingResponse])
async def browse_marketplace(
    db: AsyncSession = Depends(get_db),
    category: str | None = None,
    search: str | None = None,
    sort: str = "popular",
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    base_query = select(MarketplaceListing)

    if category:
        base_query = base_query.where(MarketplaceListing.category == category)
    if search:
        base_query = base_query.join(Workflow).where(Workflow.name.ilike(f"%{search}%"))

    # Count total
    count_result = await db.execute(select(func.count()).select_from(base_query.subquery()))
    total = count_result.scalar() or 0

    query = base_query.options(
        selectinload(MarketplaceListing.workflow).selectinload(Workflow.author)
    )

    if sort == "popular":
        query = query.order_by(MarketplaceListing.downloads.desc())
    elif sort == "rating":
        query = query.order_by(MarketplaceListing.rating_avg.desc())
    elif sort == "newest":
        query = query.order_by(MarketplaceListing.created_at.desc())

    query = query.offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    import math
    return {
        "items": result.scalars().all(),
        "total": total,
        "page": page,
        "page_size": per_page,
        "pages": math.ceil(total / per_page) if per_page else 0,
    }


@router.post("/", response_model=MarketplaceListingResponse, status_code=201)
async def create_listing(
    data: MarketplaceListingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify workflow ownership
    result = await db.execute(select(Workflow).where(Workflow.id == data.workflow_id))
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    if workflow.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Check if listing already exists
    existing = await db.execute(
        select(MarketplaceListing).where(MarketplaceListing.workflow_id == data.workflow_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Listing already exists for this workflow")

    listing = MarketplaceListing(
        workflow_id=data.workflow_id,
        price=data.price,
        pricing_model=data.pricing_model,
        category=data.category,
    )
    db.add(listing)
    workflow.status = WorkflowStatus.PUBLISHED
    await db.flush()
    await db.refresh(listing)
    return listing


@router.get("/{listing_id}", response_model=MarketplaceListingResponse)
async def get_listing(listing_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(MarketplaceListing)
        .options(
            selectinload(MarketplaceListing.workflow).selectinload(Workflow.author)
        )
        .where(MarketplaceListing.id == listing_id)
    )
    listing = result.scalar_one_or_none()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing


# ─── Reviews ─────────────────────────────────────────────────

@router.get("/{workflow_id}/reviews", response_model=list[ReviewResponse])
async def get_reviews(workflow_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Review)
        .options(selectinload(Review.author))
        .where(Review.workflow_id == workflow_id)
        .order_by(Review.created_at.desc())
    )
    return result.scalars().all()


@router.post("/{workflow_id}/reviews", response_model=ReviewResponse, status_code=201)
async def create_review(
    workflow_id: str,
    data: ReviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify workflow exists
    wf_result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    if not wf_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Workflow not found")

    # Check duplicate review
    existing = await db.execute(
        select(Review).where(
            Review.workflow_id == workflow_id,
            Review.author_id == current_user.id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="You already reviewed this workflow")

    review = Review(
        workflow_id=workflow_id,
        author_id=current_user.id,
        rating=data.rating,
        text=data.text,
    )
    db.add(review)
    await db.flush()
    await db.refresh(review)
    return review
