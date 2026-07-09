"""
Basic tests for Production RAG System
"""
import pytest
from fastapi.testclient import TestClient

from projects.production_rag.src.main import app
from projects.production_rag.src.embeddings import EmbeddingService
from projects.production_rag.src.chunking import DocumentChunker, TextCleaner


@pytest.fixture
def client():
    """Test client"""
    return TestClient(app)


@pytest.fixture
def valid_token():
    """Valid JWT token for testing"""
    from shared.auth import create_access_token
    return create_access_token("test_user")


class TestEmbeddings:
    """Test embedding service"""

    def test_embed_text(self):
        service = EmbeddingService()
        embedding = service.embed_text("Hello world")
        assert isinstance(embedding, list)
        assert len(embedding) == service.embedding_dim

    def test_similarity(self):
        service = EmbeddingService()
        e1 = service.embed_text("hello")
        e2 = service.embed_text("hello")
        
        similarity = service.similarity(e1, e2)
        assert 0.9 < similarity <= 1.0  # Nearly identical


class TestChunking:
    """Test document chunking"""

    def test_chunk_text(self):
        chunker = DocumentChunker()
        text = "A" * 5000
        chunks = chunker.chunk_text(text)
        assert len(chunks) > 1

    def test_text_cleaner(self):
        text = "Hello  \n\n  world   "
        cleaned = TextCleaner.clean(text)
        assert cleaned == "Hello world"


class TestRAGAPI:
    """Test RAG API endpoints"""

    def test_health_check(self, client):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_list_documents_unauthorized(self, client):
        response = client.get("/api/v1/documents")
        assert response.status_code == 403  # Unauthorized

    def test_search_empty(self, client, valid_token):
        response = client.post(
            "/api/v1/search",
            json={"query": "test"},
            headers={"Authorization": f"Bearer {valid_token}"}
        )
        # Should handle no documents gracefully
        assert response.status_code in [200, 404]
