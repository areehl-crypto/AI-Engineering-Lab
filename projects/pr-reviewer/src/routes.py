"""
FastAPI routes for AI PR Reviewer
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel

from projects.pr_reviewer.src.models import PullRequest, CodeReview
from projects.pr_reviewer.src.pr_service import CodeReviewService
from shared.database import get_db
from shared.auth import get_current_user
from shared.utils import paginate_query
from shared.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1")


# Schemas

class ReviewPRRequest(BaseModel):
    repo_name: str  # owner/repo
    pr_number: int


class ReviewResponse(BaseModel):
    pr_id: str
    review_id: str
    overall_score: float
    issues_count: int
    severity: str


class PRListResponse(BaseModel):
    github_pr_number: int
    repo_name: str
    reviewed: bool
    score: Optional[float]


# Routes

@router.post("/reviews/pr", response_model=ReviewResponse)
async def review_pr(
    request: ReviewPRRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Trigger PR review"""
    try:
        service = CodeReviewService(db)
        
        # Run review in background
        background_tasks.add_task(
            service.review_pr,
            request.repo_name,
            request.pr_number,
        )
        
        return ReviewResponse(
            pr_id="pending",
            review_id="pending",
            overall_score=0.0,
            issues_count=0,
            severity="pending",
        )
    
    except Exception as e:
        logger.error(f"Review initiation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/reviews", response_model=dict)
async def list_reviews(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List reviews"""
    query = db.query(PullRequest).order_by(PullRequest.created_at.desc())
    prs, pagination = paginate_query(query, skip, limit)
    
    results = []
    for pr in prs:
        review = db.query(CodeReview).filter(
            CodeReview.pr_id == pr.id
        ).first()
        
        results.append(PRListResponse(
            github_pr_number=pr.github_pr_number,
            repo_name=pr.repo_name,
            reviewed=pr.reviewed,
            score=pr.review_score,
        ))
    
    return {
        "reviews": results,
        **pagination,
    }


@router.get("/reviews/{pr_id}", response_model=dict)
async def get_review(
    pr_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get review details"""
    pr = db.query(PullRequest).filter(PullRequest.id == pr_id).first()
    if not pr:
        raise HTTPException(status_code=404, detail="PR not found")
    
    review = db.query(CodeReview).filter(CodeReview.pr_id == pr_id).first()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    return {
        "pr_id": pr.id,
        "github_pr_number": pr.github_pr_number,
        "repo": pr.repo_name,
        "score": review.overall_score,
        "issues": review.issues,
        "strengths": review.strengths,
        "suggestions": review.suggestions,
    }


@router.get("/health")
async def health_check():
    return {"status": "healthy"}
