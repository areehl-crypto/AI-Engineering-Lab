"""
FastAPI routes for Experimentation Platform
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from projects.experimentation_platform.src.models import ABExperiment, UserAssignment, ExperimentEvent
from projects.experimentation_platform.src.statistics import PowerAnalyzer, StatisticalTester
from shared.database import get_db
from shared.auth import get_current_user
from shared.utils import generate_id, deterministic_assignment, paginate_query
from shared.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1")


# Schemas

class CreateExperimentRequest(BaseModel):
    name: str
    description: Optional[str] = None
    target_metric: str
    baseline_value: float
    minimum_lift: float  # As decimal (0.05 for 5%)
    confidence_level: float = 0.95
    power: float = 0.80


class ExperimentResponse(BaseModel):
    id: str
    name: str
    status: str
    required_sample_size: Optional[int]
    created_at: str


class LogEventRequest(BaseModel):
    experiment_id: str
    user_id: str
    event_type: str
    metric_value: Optional[float] = None


class PowerAnalysisRequest(BaseModel):
    baseline_rate: float
    minimum_lift: float
    confidence_level: float = 0.95
    power: float = 0.80


class PowerAnalysisResponse(BaseModel):
    required_sample_size: int
    minimum_effect_size: float
    expected_duration_days: float


# Routes

@router.post("/experiments", response_model=ExperimentResponse)
async def create_experiment(
    request: CreateExperimentRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Create A/B test experiment"""
    try:
        # Power analysis
        analyzer = PowerAnalyzer()
        analysis = analyzer.analyze_two_proportion(
            baseline_rate=request.baseline_value,
            minimum_lift_pct=request.minimum_lift,
            confidence_level=request.confidence_level,
            power=request.power,
        )
        
        exp = ABExperiment(
            id=generate_id("ab"),
            name=request.name,
            description=request.description,
            target_metric=request.target_metric,
            baseline_value=request.baseline_value,
            minimum_lift=request.minimum_lift,
            confidence_level=request.confidence_level,
            power=request.power,
            required_sample_size=analysis.required_sample_size,
            created_by=user_id,
        )
        db.add(exp)
        db.commit()
        
        logger.info(f"Experiment created: {exp.name}, required n={analysis.required_sample_size}")
        
        return ExperimentResponse(
            id=exp.id,
            name=exp.name,
            status=exp.status,
            required_sample_size=analysis.required_sample_size,
            created_at=exp.created_at.isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Experiment creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/experiments/{exp_id}/start")
async def start_experiment(
    exp_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Start experiment"""
    exp = db.query(ABExperiment).filter(ABExperiment.id == exp_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    exp.status = "running"
    exp.start_date = datetime.utcnow()
    db.commit()
    
    return {"experiment_id": exp_id, "status": "running"}


@router.get("/experiments", response_model=dict)
async def list_experiments(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List experiments"""
    query = db.query(ABExperiment).order_by(ABExperiment.created_at.desc())
    exps, pagination = paginate_query(query, skip, limit)
    
    results = [
        ExperimentResponse(
            id=e.id,
            name=e.name,
            status=e.status,
            required_sample_size=e.required_sample_size,
            created_at=e.created_at.isoformat(),
        )
        for e in exps
    ]
    
    return {
        "experiments": results,
        **pagination,
    }


@router.post("/events")
async def log_event(
    request: LogEventRequest,
    db: Session = Depends(get_db),
):
    """Log experiment event"""
    # Assign user to experiment if not already assigned
    assignment = db.query(UserAssignment).filter(
        UserAssignment.experiment_id == request.experiment_id,
        UserAssignment.user_id == request.user_id,
    ).first()
    
    if not assignment:
        group = deterministic_assignment(request.user_id, request.experiment_id)
        assignment = UserAssignment(
            id=generate_id("assign"),
            experiment_id=request.experiment_id,
            user_id=request.user_id,
            group=group,
        )
        db.add(assignment)
        db.flush()
    
    # Log event
    event = ExperimentEvent(
        id=generate_id("evt"),
        experiment_id=request.experiment_id,
        user_id=request.user_id,
        event_type=request.event_type,
        metric_value=request.metric_value,
    )
    db.add(event)
    db.commit()
    
    return {
        "event_id": event.id,
        "group": assignment.group,
    }


@router.post("/power-analysis", response_model=PowerAnalysisResponse)
async def power_analysis(
    request: PowerAnalysisRequest,
    user_id: str = Depends(get_current_user),
):
    """Calculate required sample size"""
    analyzer = PowerAnalyzer()
    result = analyzer.analyze_two_proportion(
        baseline_rate=request.baseline_rate,
        minimum_lift_pct=request.minimum_lift,
        confidence_level=request.confidence_level,
        power=request.power,
    )
    
    return PowerAnalysisResponse(
        required_sample_size=result.required_sample_size,
        minimum_effect_size=result.minimum_effect_size,
        expected_duration_days=result.expected_duration_days,
    )


@router.get("/experiments/{exp_id}/results")
async def get_results(
    exp_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Get experiment results"""
    exp = db.query(ABExperiment).filter(ABExperiment.id == exp_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    
    # Get events by group
    assignments = db.query(UserAssignment).filter(
        UserAssignment.experiment_id == exp_id
    ).all()
    
    control_users = [a.user_id for a in assignments if a.group == "control"]
    treatment_users = [a.user_id for a in assignments if a.group == "treatment"]
    
    control_events = db.query(ExperimentEvent).filter(
        ExperimentEvent.experiment_id == exp_id,
        ExperimentEvent.user_id.in_(control_users),
    ).all()
    
    treatment_events = db.query(ExperimentEvent).filter(
        ExperimentEvent.experiment_id == exp_id,
        ExperimentEvent.user_id.in_(treatment_users),
    ).all()
    
    return {
        "experiment_id": exp_id,
        "control_events": len(control_events),
        "treatment_events": len(treatment_events),
        "control_users": len(control_users),
        "treatment_users": len(treatment_users),
    }


@router.get("/health")
async def health_check():
    return {"status": "healthy"}
