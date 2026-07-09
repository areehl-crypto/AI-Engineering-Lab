"""
Document retrieval and search functionality
"""
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from projects.production_rag.src.models import DocumentChunk, Document
from projects.production_rag.src.embeddings import get_embedding_service
from shared.config import settings
from shared.logging import get_logger

logger = get_logger(__name__)


@dataclass
class RetrievalResult:
    """Single retrieval result"""
    chunk_id: str
    document_id: str
    document_title: str
    content: str
    vector_score: float
    keyword_score: float
    combined_score: float
    metadata: dict


class HybridRetriever:
    """Hybrid search combining vector and keyword search"""

    def __init__(self, db: Session):
        self.db = db
        self.embedding_service = get_embedding_service()

    def retrieve(
        self,
        query: str,
        top_k: int = settings.retrieval_top_k,
        vector_weight: float = 0.7,
        keyword_weight: float = 0.3,
    ) -> List[RetrievalResult]:
        """
        Hybrid retrieval combining vector and keyword search
        
        Args:
            query: Search query
            top_k: Number of results to return
            vector_weight: Weight for vector search
            keyword_weight: Weight for keyword search
        
        Returns:
            List of retrieval results sorted by score
        """
        # Vector search
        vector_results = self._vector_search(query, top_k * 2)
        
        # Keyword search
        keyword_results = self._keyword_search(query, top_k * 2)
        
        # Merge and re-rank
        merged = self._merge_results(
            vector_results,
            keyword_results,
            vector_weight,
            keyword_weight,
        )
        
        # Return top-k
        return sorted(merged, key=lambda x: x.combined_score, reverse=True)[:top_k]

    def _vector_search(self, query: str, limit: int = 10) -> List[RetrievalResult]:
        """Vector similarity search"""
        try:
            query_embedding = self.embedding_service.embed_text(query)
            
            # Get all chunks with embeddings
            chunks = self.db.query(DocumentChunk).filter(
                DocumentChunk.embedding.isnot(None)
            ).limit(limit * 5).all()
            
            if not chunks:
                return []
            
            results = []
            for chunk in chunks:
                if not chunk.embedding:
                    continue
                    
                score = self.embedding_service.similarity(query_embedding, chunk.embedding)
                
                doc = self.db.query(Document).filter(Document.id == chunk.document_id).first()
                if doc:
                    results.append(RetrievalResult(
                        chunk_id=chunk.id,
                        document_id=chunk.document_id,
                        document_title=doc.title,
                        content=chunk.content,
                        vector_score=score,
                        keyword_score=0.0,
                        combined_score=score,
                        metadata=chunk.metadata or {},
                    ))
            
            return sorted(results, key=lambda x: x.vector_score, reverse=True)[:limit]
        
        except Exception as e:
            logger.error(f"Vector search failed: {str(e)}")
            return []

    def _keyword_search(self, query: str, limit: int = 10) -> List[RetrievalResult]:
        """Simple keyword-based search"""
        try:
            query_words = query.lower().split()
            
            chunks = self.db.query(DocumentChunk).join(
                Document, Document.id == DocumentChunk.document_id
            ).filter(
                DocumentChunk.content.ilike(f"%{query_words[0]}%") if query_words else True
            ).limit(limit * 2).all()
            
            results = []
            for chunk in chunks:
                # Simple scoring: count matching words
                score = sum(1 for word in query_words if word.lower() in chunk.content.lower())
                score = score / (len(query_words) + 1) if query_words else 0
                
                doc = self.db.query(Document).filter(Document.id == chunk.document_id).first()
                if doc and score > 0:
                    results.append(RetrievalResult(
                        chunk_id=chunk.id,
                        document_id=chunk.document_id,
                        document_title=doc.title,
                        content=chunk.content,
                        vector_score=0.0,
                        keyword_score=score,
                        combined_score=score,
                        metadata=chunk.metadata or {},
                    ))
            
            return sorted(results, key=lambda x: x.keyword_score, reverse=True)[:limit]
        
        except Exception as e:
            logger.error(f"Keyword search failed: {str(e)}")
            return []

    def _merge_results(
        self,
        vector_results: List[RetrievalResult],
        keyword_results: List[RetrievalResult],
        vector_weight: float,
        keyword_weight: float,
    ) -> List[RetrievalResult]:
        """Merge vector and keyword results"""
        # Create combined results dict
        combined: dict[str, RetrievalResult] = {}
        
        # Add vector results
        for result in vector_results:
            combined[result.chunk_id] = result
            result.combined_score = result.vector_score * vector_weight
        
        # Add/update with keyword results
        for result in keyword_results:
            if result.chunk_id in combined:
                combined[result.chunk_id].keyword_score = result.keyword_score
                combined[result.chunk_id].combined_score = (
                    combined[result.chunk_id].vector_score * vector_weight +
                    result.keyword_score * keyword_weight
                )
            else:
                result.combined_score = result.keyword_score * keyword_weight
                combined[result.chunk_id] = result
        
        return list(combined.values())
