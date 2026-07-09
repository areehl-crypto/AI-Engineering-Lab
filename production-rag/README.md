# Production RAG System

Fast, scalable production-ready RAG system built with FastAPI and pgvector.

## Features

- Hybrid search (vector + keyword)
- Streaming responses
- Conversation tracking
- Citation extraction
- Multi-LLM support (OpenAI, Anthropic)

## Quick Start

```bash
cd production-rag
pip install -r requirements.txt
uvicorn src.main:app --port 8001 --reload
```

Visit http://localhost:8001/api/docs

## API Endpoints

- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents` - List documents
- `POST /api/v1/search` - Hybrid search
- `POST /api/v1/chat` - RAG chat
