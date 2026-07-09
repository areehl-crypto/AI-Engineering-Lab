"""
Database models for RAG system
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, Text, DateTime, Integer, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSON, TSVECTOR

from shared.database import Base
from shared.utils import generate_id


class Document(Base):
    """Document storage model"""
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=lambda: generate_id("doc"))
    title = Column(String(500), nullable=False, index=True)
    file_name = Column(String(500))
    file_size_bytes = Column(Integer)
    mime_type = Column(String(100))
    content = Column(Text)
    metadata = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("ix_documents_created_at", "created_at"),
    )


class DocumentChunk(Base):
    """Document chunks for retrieval"""
    __tablename__ = "document_chunks"

    id = Column(String, primary_key=True, default=lambda: generate_id("chunk"))
    document_id = Column(String, ForeignKey("documents.id"), nullable=False, index=True)
    chunk_index = Column(Integer)
    content = Column(Text, nullable=False)
    embedding = Column(JSON)  # Vector stored as JSON for now
    embedding_model = Column(String(100))
    
    # Search optimization
    full_text_search = Column(TSVECTOR)
    token_count = Column(Integer)
    
    # Metadata
    metadata = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    document = relationship("Document", back_populates="chunks")
    retrieval_results = relationship("RetrievalResult", back_populates="chunk")
    
    __table_args__ = (
        Index("ix_chunks_document_id", "document_id"),
    )


class Conversation(Base):
    """Conversation history tracking"""
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, default=lambda: generate_id("conv"))
    user_id = Column(String, nullable=False, index=True)
    title = Column(String(500))
    
    # Metadata
    model_used = Column(String(100))
    total_tokens = Column(Integer, default=0)
    total_cost = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    messages = relationship("ConversationMessage", back_populates="conversation", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("ix_conversations_user_id_created_at", "user_id", "created_at"),
    )


class ConversationMessage(Base):
    """Individual messages in conversation"""
    __tablename__ = "conversation_messages"

    id = Column(String, primary_key=True, default=lambda: generate_id("msg"))
    conversation_id = Column(String, ForeignKey("conversations.id"), nullable=False, index=True)
    
    # Message content
    role = Column(String(20), nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    
    # Token usage
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    
    # Cost
    cost = Column(Float, default=0.0)
    
    # Retrieval context
    retrieved_chunks = Column(JSON, default=[])  # References to retrieved chunks
    citations = Column(JSON, default=[])
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    
    __table_args__ = (
        Index("ix_messages_conversation_id", "conversation_id"),
    )


class RetrievalResult(Base):
    """Track retrieval quality metrics"""
    __tablename__ = "retrieval_results"

    id = Column(String, primary_key=True, default=lambda: generate_id("ret"))
    conversation_message_id = Column(String, ForeignKey("conversation_messages.id"))
    chunk_id = Column(String, ForeignKey("document_chunks.id"), nullable=False)
    
    # Ranking metrics
    rank = Column(Integer)
    vector_score = Column(Float)
    keyword_score = Column(Float)
    final_score = Column(Float)
    
    # Quality metrics
    relevance_rating = Column(Integer)  # 1-5 from human
    useful = Column(Boolean)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chunk = relationship("DocumentChunk", back_populates="retrieval_results")
    
    __table_args__ = (
        Index("ix_retrieval_results_chunk_id", "chunk_id"),
    )


class EvaluationMetric(Base):
    """RAG evaluation metrics"""
    __tablename__ = "evaluation_metrics"

    id = Column(String, primary_key=True, default=lambda: generate_id("eval"))
    conversation_id = Column(String, ForeignKey("conversations.id"))
    
    # RAGAS metrics
    context_precision = Column(Float)
    context_recall = Column(Float)
    faithfulness = Column(Float)
    answer_relevancy = Column(Float)
    answer_correctness = Column(Float)
    
    # Timing
    retrieval_latency_ms = Column(Float)
    llm_latency_ms = Column(Float)
    total_latency_ms = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)
