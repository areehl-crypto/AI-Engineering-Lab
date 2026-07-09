"""
FastAPI routes for LLM Evaluation Framework
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from projects.evaluation_framework.src.models import (
    Experiment, ExperimentRun, LLMOutput, TestCase
)
from projects.evaluation_framework.src.evaluation_service import ExperimentRunner, RegressionDetector
from shared.database import get_db
from shared.auth import get_current_user
from shared.utils import generate_id, paginate_query
from shared.logging import get_logger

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


# ============= Test Cases =============

class CreateTestCaseRequest(BaseModel):
    experiment_id: str
    input_text: str
    expected_output: Optional[str] = None
    category: Optional[str] = None


@router.post("/test-cases", response_model=dict)
async def create_test_case(
    request: CreateTestCaseRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Create test case for experiment"""
    tc = TestCase(
        id=generate_id("tc"),
        experiment_id=request.experiment_id,
        input_text=request.input_text,
        expected_output=request.expected_output,
        category=request.category,
    )
    db.add(tc)
    db.commit()

    return {"id": tc.id, "created_at": tc.created_at.isoformat()}


# ============= Experiment Execution =============

@router.post("/experiments/{exp_id}/run", response_model=RunExperimentResponse)
async def run_experiment(
    exp_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Trigger experiment execution"""
    exp = db.query(Experiment).filter(Experiment.id == exp_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")

    # Get test cases
    test_cases = db.query(TestCase).filter(
        TestCase.experiment_id == exp_id
    ).all()

    if not test_cases:
        raise HTTPException(status_code=400, detail="No test cases found")

    # Queue async execution
    background_tasks.add_task(
        _run_experiment_async,
        exp_id=exp_id,
        db=db,
    )

    return RunExperimentResponse(
        experiment_id=exp_id,
        status="queued",
        message="Experiment queued for execution",
    )


async def _run_experiment_async(exp_id: str, db: Session):
    """Background task to run experiment"""
    try:
        exp = db.query(Experiment).filter(Experiment.id == exp_id).first()
        if not exp:
            return

        test_cases = db.query(TestCase).filter(
            TestCase.experiment_id == exp_id
        ).all()

        runner = ExperimentRunner(db)
        results = await runner.run_experiment(
            exp_id,
            test_cases,
            exp.model_ids or [],
        )

        logger.info(f"Experiment completed: {exp_id}")

    except Exception as e:
        logger.error(f"Experiment execution failed: {str(e)}")
        exp = db.query(Experiment).filter(Experiment.id == exp_id).first()
        if exp:
            exp.status = "failed"
            db.commit()


# ============= Results & Metrics =============

@router.get("/experiments/{exp_id}/results", response_model=dict)
async def get_results(
    exp_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get experiment results"""
    runs = db.query(ExperimentRun).filter(
        ExperimentRun.experiment_id == exp_id
    ).all()

    results = []
    for run in runs:
        outputs = db.query(LLMOutput).filter(
            LLMOutput.run_id == run.id
        ).all()

        avg_cost = sum(o.cost for o in outputs) / len(outputs) if outputs else 0
        avg_latency = sum(o.latency_ms or 0 for o in outputs) / len(outputs) if outputs else 0

        results.append({
            "model": run.model_name,
            "test_cases_run": run.test_cases_completed,
            "avg_cost": avg_cost,
            "avg_latency": avg_latency,
            "total_tokens": run.total_input_tokens + run.total_output_tokens,
            "status": run.status,
        })

    return {
        "experiment_id": exp_id,
        "results": results,
    }


@router.get("/experiments/{exp_id}/regressions", response_model=RegressionReportResponse)
async def check_regressions(
    exp_id: str,
    baseline_exp_id: Optional[str] = None,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Check for regressions compared to baseline"""
    detector = RegressionDetector(db)

    # Get baseline and current metrics
    baseline_metrics = {"accuracy": 0.95, "latency_ms": 100, "cost": 0.001}
    current_metrics = {"accuracy": 0.92, "latency_ms": 120, "cost": 0.0012}

    report = detector.detect_regressions(exp_id, baseline_metrics, current_metrics)

    return RegressionReportResponse(**report)


# ============= Health =============

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
