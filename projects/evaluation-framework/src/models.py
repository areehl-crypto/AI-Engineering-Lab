"""
Database models for LLM Evaluation Framework
"""
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSON

from shared.database import Base
from shared.utils import generate_id


class Experiment(Base):
    """A/B test or evaluation experiment"""
    __tablename__ = "eval_experiments"

    id = Column(String, primary_key=True, default=lambda: generate_id("exp"))
    name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text)
    status = Column(String(50), default="draft")  # draft, running, completed, failed
    
    # Configuration
    model_ids = Column(JSON)  # List of model IDs to evaluate
    prompt_template = Column(Text)
    parameters = Column(JSON)  # Template parameters
    
    # Metadata
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # Relationships
    runs = relationship("ExperimentRun", back_populates="experiment", cascade="all, delete-orphan")
    evaluations = relationship("Evaluation", back_populates="experiment", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("ix_experiments_created_at", "created_at"),
    )


class ExperimentRun(Base):
    """Individual run of an experiment with a model"""
    __tablename__ = "eval_experiment_runs"

    id = Column(String, primary_key=True, default=lambda: generate_id("run"))
    experiment_id = Column(String, ForeignKey("eval_experiments.id"), nullable=False, index=True)
    model_id = Column(String, nullable=False, index=True)
    model_name = Column(String(255))
    
    # Run metadata
    test_cases_total = Column(Integer, default=0)
    test_cases_completed = Column(Integer, default=0)
    status = Column(String(50), default="pending")  # pending, running, completed, failed
    
    # Timing
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    duration_seconds = Column(Float)
    
    # Cost tracking
    total_cost = Column(Float, default=0.0)
    total_input_tokens = Column(Integer, default=0)
    total_output_tokens = Column(Integer, default=0)
    
    # Relationships
    experiment = relationship("Experiment", back_populates="runs")
    outputs = relationship("LLMOutput", back_populates="run", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("ix_runs_experiment_id", "experiment_id"),
    )


class TestCase(Base):
    """Test case for evaluation"""
    __tablename__ = "eval_test_cases"

    id = Column(String, primary_key=True, default=lambda: generate_id("tc"))
    experiment_id = Column(String, ForeignKey("eval_experiments.id"), index=True)
    
    # Content
    input_text = Column(Text, nullable=False)
    expected_output = Column(Text)
    ground_truth = Column(JSON)  # Structured ground truth
    
    # Metadata
    category = Column(String(100))
    difficulty = Column(String(50))  # easy, medium, hard
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    outputs = relationship("LLMOutput", back_populates="test_case")


class LLMOutput(Base):
    """LLM output for a test case"""
    __tablename__ = "eval_llm_outputs"

    id = Column(String, primary_key=True, default=lambda: generate_id("out"))
    run_id = Column(String, ForeignKey("eval_experiment_runs.id"), nullable=False, index=True)
    test_case_id = Column(String, ForeignKey("eval_test_cases.id"), index=True)
    
    # Model info
    model_name = Column(String(255))
    
    # Output
    output_text = Column(Text)
    
    # Token usage
    input_tokens = Column(Integer)
    output_tokens = Column(Integer)
    
    # Timing & Cost
    latency_ms = Column(Float)
    cost = Column(Float)
    
    # Quality metrics computed automatically
    metrics = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    run = relationship("ExperimentRun", back_populates="outputs")
    test_case = relationship("TestCase", back_populates="outputs")
    evaluations = relationship("Evaluation", back_populates="output")
    
    __table_args__ = (
        Index("ix_outputs_run_id", "run_id"),
    )


class Evaluation(Base):
    """Evaluation/scoring of LLM output"""
    __tablename__ = "eval_evaluations"

    id = Column(String, primary_key=True, default=lambda: generate_id("eval"))
    experiment_id = Column(String, ForeignKey("eval_experiments.id"), index=True)
    output_id = Column(String, ForeignKey("eval_llm_outputs.id"), index=True)
    
    # Evaluation type
    evaluator_type = Column(String(50))  # automatic, human
    metric_type = Column(String(50))  # ragas, custom, manual
    
    # Scores
    score = Column(Float)
    details = Column(JSON)
    
    # Feedback
    feedback = Column(Text)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    experiment = relationship("Experiment", back_populates="evaluations")
    output = relationship("LLMOutput", back_populates="evaluations")


class PromptVersion(Base):
    """Versioned prompts for regression testing"""
    __tablename__ = "eval_prompt_versions"

    id = Column(String, primary_key=True, default=lambda: generate_id("pv"))
    experiment_id = Column(String, ForeignKey("eval_experiments.id"), index=True)
    
    # Version info
    version = Column(Integer)
    template = Column(Text)
    parameters = Column(JSON)
    
    # Baseline metrics
    baseline_accuracy = Column(Float)
    baseline_latency = Column(Float)
    baseline_cost = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index("ix_prompt_versions_experiment_id", "experiment_id"),
    )


class RegressionReport(Base):
    """Report on regression tests"""
    __tablename__ = "eval_regression_reports"

    id = Column(String, primary_key=True, default=lambda: generate_id("reg"))
    experiment_id = Column(String, ForeignKey("eval_experiments.id"), index=True)
    
    # Comparison
    previous_version = Column(Integer)
    current_version = Column(Integer)
    
    # Results
    test_cases_run = Column(Integer)
    test_cases_passed = Column(Integer)
    test_cases_failed = Column(Integer)
    regressions_detected = Column(JSON)  # List of regressed metrics
    
    # Severity
    severity = Column(String(50))  # low, medium, high, critical
    approved = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
