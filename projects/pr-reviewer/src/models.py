"""
Database models for AI PR Reviewer
"""
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, Float, ForeignKey, Index, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSON

from shared.database import Base
from shared.utils import generate_id


class PullRequest(Base):
    """GitHub Pull Request being reviewed"""
    __tablename__ = "pr_pull_requests"

    id = Column(String, primary_key=True, default=lambda: generate_id("pr"))
    github_pr_number = Column(Integer, nullable=False)
    repo_name = Column(String(255), nullable=False, index=True)
    repo_owner = Column(String(255), nullable=False)
    
    # PR Info
    title = Column(String(500))
    description = Column(Text)
    author = Column(String(255))
    branch = Column(String(255))
    diff = Column(Text)
    
    # Review metadata
    reviewed = Column(Boolean, default=False)
    review_score = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    reviewed_at = Column(DateTime)
    
    # Relationships
    reviews = relationship("CodeReview", back_populates="pr", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("ix_pr_repo_created", "repo_name", "created_at"),
    )


class CodeReview(Base):
    """AI-generated code review"""
    __tablename__ = "pr_code_reviews"

    id = Column(String, primary_key=True, default=lambda: generate_id("rev"))
    pr_id = Column(String, ForeignKey("pr_pull_requests.id"), nullable=False, index=True)
    
    # Review content
    overall_score = Column(Float)
    summary = Column(Text)
    issues = Column(JSON, default=[])  # List of issues found
    strengths = Column(JSON, default=[])
    suggestions = Column(JSON, default=[])
    
    # Context used
    retrieved_files = Column(JSON, default=[])
    architecture_context = Column(Text)
    similar_code_patterns = Column(JSON, default=[])
    
    # Metrics
    confidence_score = Column(Float)
    processing_time_ms = Column(Float)
    
    # Feedback
    user_accepted = Column(Boolean)
    user_feedback = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    pr = relationship("PullRequest", back_populates="reviews")
    
    __table_args__ = (
        Index("ix_reviews_created_at", "created_at"),
    )


class ReviewMetric(Base):
    """Metrics tracking for reviews"""
    __tablename__ = "pr_review_metrics"

    id = Column(String, primary_key=True, default=lambda: generate_id("met"))
    review_id = Column(String, ForeignKey("pr_code_reviews.id"))
    
    # Metrics
    precision = Column(Float)  # True positives / (TP + FP)
    recall = Column(Float)     # True positives / (TP + FN)
    false_positive_rate = Column(Float)
    avg_confidence = Column(Float)
    
    # Issue distribution
    bugs_found = Column(Integer, default=0)
    security_issues = Column(Integer, default=0)
    performance_issues = Column(Integer, default=0)
    style_issues = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
