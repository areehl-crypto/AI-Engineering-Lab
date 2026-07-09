"""
Embedding generation and management
"""
from typing import List
import numpy as np

from sentence_transformers import SentenceTransformer

from shared.config import settings
from shared.logging import get_logger

logger = get_logger(__name__)


class EmbeddingService:
    """Service for generating embeddings"""

    def __init__(self, model_name: str = settings.embedding_model):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        logger.info(f"Loaded embedding model: {model_name}, dimension: {self.embedding_dim}")

    def embed_text(self, text: str) -> List[float]:
        """
        Embed a single text string
        
        Args:
            text: Text to embed
        
        Returns:
            Embedding vector
        """
        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Embed multiple texts in batch
        
        Args:
            texts: List of texts to embed
        
        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(
            texts,
            batch_size=settings.embedding_batch_size,
            show_progress_bar=False,
            convert_to_tensor=False,
        )
        return embeddings.tolist()

    def similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Compute cosine similarity between embeddings
        
        Args:
            embedding1: First embedding
            embedding2: Second embedding
        
        Returns:
            Similarity score (0-1)
        """
        e1 = np.array(embedding1)
        e2 = np.array(embedding2)
        
        dot_product = np.dot(e1, e2)
        norm1 = np.linalg.norm(e1)
        norm2 = np.linalg.norm(e2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))

    def batch_similarity(
        self, query_embedding: List[float], embeddings: List[List[float]]
    ) -> List[float]:
        """
        Compute similarities between query and multiple embeddings
        
        Args:
            query_embedding: Query embedding
            embeddings: List of embeddings to compare
        
        Returns:
            List of similarity scores
        """
        query = np.array(query_embedding)
        embeddings_arr = np.array(embeddings)
        
        # Normalize
        query_norm = query / (np.linalg.norm(query) + 1e-8)
        embeddings_norm = embeddings_arr / (np.linalg.norm(embeddings_arr, axis=1, keepdims=True) + 1e-8)
        
        # Compute similarities
        similarities = embeddings_norm @ query_norm.T
        
        return similarities.tolist()


# Global embedding service instance
_embedding_service: EmbeddingService = None


def get_embedding_service() -> EmbeddingService:
    """Get or create global embedding service"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
