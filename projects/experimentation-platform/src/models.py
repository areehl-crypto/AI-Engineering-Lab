"""
Database models for Experimentation Platform
"""
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, Float, ForeignKey, Index, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSON

from shared.database import Base
from shared.utils import generate_id


class ABExperiment(Base):
    """A/B test experiment"""
    __tablename__ = "exp_experiments"

    id = Column(String, primary_key=True, default=lambda: generate_id("ab"))
    name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text)
    
    # Configuration
    status = Column(String(50), default="draft")  # draft, running, completed, paused
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    target_metric = Column(String(100))
    
    # Power analysis
    baseline_value = Column(Float)
    minimum_lift = Column(Float)  # e.g., 0.05 for 5% lift
    confidence_level = Column(Float, default=0.95)  # 0.90, 0.95, 0.99
    power = Column(Float, default=0.80)  # Statistical power
    required_sample_size = Column(Integer)
    
    # Metadata
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    assignments = relationship("UserAssignment", back_populates="experiment", cascade="all, delete-orphan")
    events = relationship("ExperimentEvent", back_populates="experiment", cascade="all, delete-orphan")
    results = relationship("ExperimentResult", back_populates="experiment", cascade="all, delete-orphan")


class UserAssignment(Base):
    """Random user assignment to experiment groups"""
    __tablename__ = "exp_user_assignments"

    id = Column(String, primary_key=True, default=lambda: generate_id("assign"))
    experiment_id = Column(String, ForeignKey("exp_experiments.id"), nullable=False, index=True)
    user_id = Column(String, nullable=False, index=True)
    group = Column(String(50), nullable=False)  # control or treatment
    cohort_date = Column(DateTime, default=datetime.utcnow)
    assigned_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    experiment = relationship("ABExperiment", back_populates="assignments")
    
    __table_args__ = (
        Index("ix_assignments_user_exp", "experiment_id", "user_id"),
    )


class ExperimentEvent(Base):
    """Event tracked during experiment"""
    __tablename__ = "exp_events"

    id = Column(String, primary_key=True, default=lambda: generate_id("evt"))
    experiment_id = Column(String, ForeignKey("exp_experiments.id"), nullable=False, index=True)
    user_id = Column(String, nullable=False, index=True)
    event_type = Column(String(50))  # click, conversion, purchase, etc
    metric_value = Column(Float)
    session_id = Column(String(100))
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    experiment = relationship("ABExperiment", back_populates="events")
    
    __table_args__ = (
        Index("ix_events_experiment_user", "experiment_id", "user_id"),
    )


class MetricSnapshot(Base):
    """Aggregated metrics per group per day"""
    __tablename__ = "exp_metric_snapshots"

    id = Column(String, primary_key=True, default=lambda: generate_id("snap"))
    experiment_id = Column(String, ForeignKey("exp_experiments.id"), index=True)
    group = Column(String(50))  # control or treatment
    metric_date = Column(DateTime)
    
    # Aggregated data
    metric_type = Column(String(100))
    count = Column(Integer)  # number of events
    sum_value = Column(Float)  # sum of metric values
    mean_value = Column(Float)
    variance = Column(Float)
    
    # Pre-experiment baseline (for CUPED)
    baseline_value = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class ExperimentResult(Base):
    """Statistical test results"""
    __tablename__ = "exp_results"

    id = Column(String, primary_key=True, default=lambda: generate_id("res"))
    experiment_id = Column(String, ForeignKey("exp_experiments.id"), index=True)
    
    # Test performed
    test_type = Column(String(50))  # ttest, chi_square, mann_whitney, bayesian
    
    # Results
    p_value = Column(Float)
    effect_size = Column(Float)
    confidence_interval_lower = Column(Float)
    confidence_interval_upper = Column(Float)
    is_significant = Column(Boolean)
    
    # Power
    power_achieved = Column(Float)
    
    # CUPED variance reduction
    variance_reduction_factor = Column(Float, default=1.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    experiment = relationship("ABExperiment", back_populates="results")
