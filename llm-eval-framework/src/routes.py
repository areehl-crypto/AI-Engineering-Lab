"""
FastAPI routes for LLM Evaluation Framework
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from llm_eval_framework.src.models import (
    Experiment, ExperimentRun, LLMOutput, TestCase
)
from llm_eval_framework.src.evaluation_service import ExperimentRunner, RegressionDetector
from shared_ai_sdk.database import get_db
from shared_ai_sdk.auth import get_current_user
from shared_ai_sdk.utils import generate_id, paginate_query
from shared_ai_sdk.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1")


# ============= Schemas =============

class CreateExperimentRequest(BaseModel):
    name: str
    description: Optional[str] = None
    model_ids: List[str]
    prompt_template: str
    parameters: Optional[dict] = None


class ExperimentResponse(BaseModel):
    id: str
    name: str
    status: str
    model_count: int
    created_at: str


class RunExperimentResponse(BaseModel):
    experiment_id: str
    status: str
    message: str


class ExperimentResultsResponse(BaseModel):
    experiment_id: str
    status: str
    model_results: dict
    created_at: Optional[str] = None


class RegressionReportResponse(BaseModel):
    experiment_id: str
    regressions_detected: int
    severity: str
    regressions: dict


# ============= Experiment Management =============

@router.post("/experiments", response_model=ExperimentResponse)
async def create_experiment(
    request: CreateExperimentRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Create evaluation experiment"""
    try:
        exp = Experiment(
            id=generate_id("exp"),
            name=request.name,
            description=request.description,
            model_ids=request.model_ids,
            prompt_template=request.prompt_template,
            parameters=request.parameters or {},
            created_by=user_id,
        )
        db.add(exp)
        db.commit()

        logger.info(f"Experiment created: {exp.name}")

        return ExperimentResponse(
            id=exp.id,
            name=exp.name,
            status=exp.status,
            model_count=len(request.model_ids),
            created_at=exp.created_at.isoformat(),
        )

    except Exception as e:
        logger.error(f"Experiment creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/experiments", response_model=dict)
async def list_experiments(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List experiments"""
    query = db.query(Experiment).order_by(Experiment.created_at.desc())
    experiments, pagination = paginate_query(query, skip, limit)

    results = []
    for exp in experiments:
        run_count = db.query(ExperimentRun).filter(
            ExperimentRun.experiment_id == exp.id
        ).count()

        results.append(ExperimentResponse(
            id=exp.id,
            name=exp.name,
            status=exp.status,
            model_count=len(exp.model_ids) if exp.model_ids else 0,
            created_at=exp.created_at.isoformat(),
        ))

    return {
        "experiments": results,
        **pagination,
    }


@router.get("/experiments/{exp_id}", response_model=ExperimentResponse)
async def get_experiment(
    exp_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get experiment details"""
    exp = db.query(Experiment).filter(Experiment.id == exp_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")

    return ExperimentResponse(
        id=exp.id,
        name=exp.name,
        status=exp.status,
        model_count=len(exp.model_ids) if exp.model_ids else 0,
        created_at=exp.created_at.isoformat(),
    )
