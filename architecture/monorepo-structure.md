# AI Engineering Lab - Monorepo Architecture

## 📐 Repository Structure

```
AI-Engineering-Lab/
│
├── shared-ai-sdk/                    # Shared library for all services
│   ├── src/shared_ai_sdk/
│   │   ├── __init__.py              # Public API exports
│   │   ├── config.py                # Centralized configuration
│   │   ├── database.py              # SQLAlchemy setup & session management
│   │   ├── auth.py                  # JWT authentication
│   │   ├── logging.py               # Structured JSON logging
│   │   └── utils.py                 # Shared utilities (ID generation, pagination, etc.)
│   ├── tests/                        # SDK tests
│   ├── pyproject.toml               # SDK package config
│   └── README.md
│
├── production-rag/                   # Service 1: Production RAG System
│   ├── src/
│   │   ├── models.py               # SQLAlchemy ORM models
│   │   ├── embeddings.py           # Sentence Transformer integration
│   │   ├── chunking.py             # Document chunking strategies
│   │   ├── retrieval.py            # Hybrid search (vector + keyword)
│   │   ├── llm.py                  # LLM client abstraction
│   │   ├── routes.py               # FastAPI endpoints
│   │   ├── main.py                 # FastAPI app entry point
│   │   └── __init__.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── llm-eval-framework/               # Service 2: LLM Evaluation Framework
│   ├── src/
│   │   ├── models.py               # Experiment & results models
│   │   ├── evaluation_service.py    # Experiment runner & metrics
│   │   ├── routes.py               # FastAPI endpoints
│   │   ├── main.py                 # FastAPI app
│   │   └── __init__.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── ai-pr-reviewer/                   # Service 3: AI PR Reviewer
│   ├── src/
│   │   ├── models.py               # PR & review models
│   │   ├── pr_service.py           # GitHub integration & review logic
│   │   ├── routes.py               # FastAPI endpoints
│   │   ├── main.py                 # FastAPI app
│   │   └── __init__.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── experimentation-platform/         # Service 4: Experimentation Platform
│   ├── src/
│   │   ├── models.py               # A/B test & event models
│   │   ├── statistics.py           # Power analysis & statistical tests
│   │   ├── routes.py               # FastAPI endpoints
│   │   ├── main.py                 # FastAPI app
│   │   └── __init__.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── architecture/                     # Architecture documentation
│   ├── monorepo-structure.md        # This file
│   ├── shared-sdk.md                # SDK design patterns
│   ├── services-overview.md         # Service descriptions
│   └── deployment.md                # Deployment guide
│
├── docs/                            # Additional documentation
│   ├── API.md                       # API reference
│   ├── SETUP.md                     # Setup guide
│   └── CONTRIBUTING.md              # Contribution guidelines
│
├── docker/                          # Docker configuration
│   ├── Dockerfile.rag               # RAG service Dockerfile
│   ├── Dockerfile.evaluation        # Evaluation service Dockerfile
│   ├── Dockerfile.pr_reviewer       # PR reviewer Dockerfile
│   └── Dockerfile.experimentation   # Experimentation Dockerfile
│
├── .github/
│   └── workflows/
│       └── ci-cd.yml               # GitHub Actions CI/CD pipeline
│
├── docker-compose.yml               # Multi-container orchestration
├── requirements.txt                 # Unified dependencies
├── pyproject.toml                   # Root project config
├── .env.example                     # Environment variables template
├── .gitignore
├── README.md                        # Root README
└── QUICK_START.md                   # Quick start guide
```

## 🏗️ Service Topology

```
┌─────────────────────────────────────────────────────────────┐
│                    Shared AI SDK                             │
│  (config, database, auth, logging, utils)                   │
└──────────────┬──────────────┬──────────────┬─────────────────┘
               │              │              │
        ┌──────▼──────┐  ┌───▼────────┐  ┌──▼────────────┐
        │ Production  │  │   LLM      │  │     AI PR      │
        │    RAG      │  │ Evaluation │  │   Reviewer     │
        │  (8001)     │  │  (8002)    │  │   (8003)       │
        │             │  │            │  │                │
        │ • Upload    │  │ • Metrics  │  │ • GitHub API   │
        │ • Search    │  │ • Regress  │  │ • Code Review  │
        │ • Chat      │  │ • Exper... │  │ • RAG Context  │
        └──────┬──────┘  └────┬───────┘  └──┬─────────────┘
               │              │             │
               │    ┌─────────▼─────────────┘
               │    │
               └────┼─────────────┬───────────────────┐
                    │             │                   │
            ┌───────▼────────┐  ┌─▼──────────┐  ┌────▼────────┐
            │  PostgreSQL    │  │   Redis    │  │   Qdrant     │
            │   (Primary)    │  │ (Caching)  │  │  (Vector DB) │
            └────────────────┘  └────────────┘  └──────────────┘
```

### Service 4: Experimentation Platform (8004)
```
        ┌──────────────────┐
        │ Experimentation  │
        │  Platform        │
        │  (8004)          │
        │                  │
        │ • Power Analysis │
        │ • A/B Testing    │
        │ • Statistics     │
        │ • CUPED          │
        └──────┬───────────┘
               │
        ┌──────▼──────────┐
        │   PostgreSQL    │
        └─────────────────┘
```

## 🔌 Shared SDK API

All services import from `shared_ai_sdk`:

```python
# Configuration
from shared_ai_sdk import settings, get_settings, Settings

# Database
from shared_ai_sdk import Base, SessionLocal, engine, get_db, init_db, drop_db

# Authentication
from shared_ai_sdk import (
    create_access_token,
    verify_token,
    get_current_user,
    AuthService,
    TokenPayload,
)

# Logging
from shared_ai_sdk import get_logger

# Utilities
from shared_ai_sdk import (
    generate_id,
    hash_string,
    deterministic_assignment,
    format_json_safe,
    truncate_string,
    RateLimit,
    PaginationParams,
    paginate_query,
)
```

## 📦 Dependencies Strategy

### Shared (in shared-ai-sdk/pyproject.toml)
- FastAPI, SQLAlchemy, PostgreSQL driver, Pydantic
- JWT, logging utilities
- Minimal set of core dependencies

### Service-Specific (in each service's pyproject.toml)
- Service-specific libraries (e.g., sentence-transformers for RAG)
- ML/statistics libraries (e.g., scipy for experimentation)
- External API clients (e.g., PyGithub for PR reviewer)

### Root requirements.txt
- Unified for Docker builds
- Includes all service-specific + shared dependencies

## 🔄 Import Patterns

### Cross-Service Imports (When Needed)

**PR Reviewer uses RAG**:
```python
# ai_pr_reviewer/src/pr_service.py
from production_rag.src.retrieval import HybridRetriever
from shared_ai_sdk import get_db

retriever = HybridRetriever(db_session)
results = retriever.retrieve(query="code context")
```

**Evaluation uses Production RAG**:
```python
# llm_eval_framework/src/evaluation_service.py
from production_rag.src.llm import LLMClient

llm_client = LLMClient(provider="openai")
response, usage = llm_client.query(prompt)
```

## 🐳 Docker Build Context

```dockerfile
# Each Dockerfile copies:
COPY shared-ai-sdk /app/shared-ai-sdk          # Shared library
COPY {SERVICE_NAME} /app/{SERVICE_NAME}        # Service code
COPY requirements.txt /app/requirements.txt    # Dependencies

# Install in service container:
RUN pip install -e /app/shared-ai-sdk          # Install SDK as editable
RUN pip install -r /app/requirements.txt       # Install all dependencies

# Run:
CMD ["uvicorn", "{SERVICE_MODULE}.src.main:app", "--port", "{PORT}"]
```

## 🚀 Development Workflow

### Local Development
```bash
# Setup once
python -m venv venv
source venv/bin/activate
pip install -e ./shared-ai-sdk
pip install -r requirements.txt

# Run individual services
uvicorn production_rag.src.main:app --port 8001
uvicorn llm_eval_framework.src.main:app --port 8002
uvicorn ai_pr_reviewer.src.main:app --port 8003
uvicorn experimentation_platform.src.main:app --port 8004
```

### Docker Development
```bash
# Build and run all services
docker-compose up -d

# View logs
docker-compose logs -f

# Run tests in container
docker-compose exec rag pytest tests/
```

## 📊 Database Schema

Single PostgreSQL instance with tables from all services:

```sql
-- RAG System
CREATE TABLE documents (id, title, ...);
CREATE TABLE document_chunks (id, document_id, content, embedding, ...);
CREATE TABLE conversations (id, user_id, ...);
CREATE TABLE conversation_messages (id, conversation_id, ...);
CREATE TABLE retrieval_results (id, chunk_id, ...);

-- Evaluation Framework
CREATE TABLE eval_experiments (id, name, ...);
CREATE TABLE eval_experiment_runs (id, experiment_id, ...);
CREATE TABLE eval_test_cases (id, experiment_id, ...);
CREATE TABLE eval_llm_outputs (id, ...);
CREATE TABLE eval_evaluations (id, ...);

-- PR Reviewer
CREATE TABLE pr_pull_requests (id, github_pr_number, ...);
CREATE TABLE pr_code_reviews (id, pr_id, ...);
CREATE TABLE pr_review_metrics (id, review_id, ...);

-- Experimentation
CREATE TABLE exp_experiments (id, name, ...);
CREATE TABLE exp_user_assignments (id, user_id, experiment_id, group, ...);
CREATE TABLE exp_experiment_events (id, experiment_id, user_id, ...);
CREATE TABLE exp_metric_snapshots (id, experiment_id, ...);
CREATE TABLE exp_experiment_results (id, experiment_id, ...);
```

## 🔐 Authentication Flow

```
Client Request
    ↓
[Authorization: Bearer {JWT_TOKEN}]
    ↓
HTTPBearer extracts token
    ↓
get_current_user dependency
    ↓
verify_token() decodes JWT
    ↓
Returns user_id to route handler
    ↓
Operation proceeds with user context
```

## 🔄 CI/CD Pipeline

```
Push to GitHub
    ↓
GitHub Actions triggered (.github/workflows/ci-cd.yml)
    ↓
┌─────────────────────────────────┐
│ 1. Test Job                      │
│ - Install shared-ai-sdk          │
│ - Run pytest on all tests/       │
│ - Check coverage (min 70%)       │
└────────────┬────────────────────┘
             ↓
┌─────────────────────────────────┐
│ 2. Lint Job                      │
│ - Run ruff for style             │
│ - Run mypy for type checking     │
└────────────┬────────────────────┘
             ↓
┌─────────────────────────────────┐
│ 3. Build Job                     │
│ - Build Docker images            │
│ - Push to registry               │
└────────────┬────────────────────┘
             ↓
┌─────────────────────────────────┐
│ 4. Deploy Job (main branch only) │
│ - Deploy to production           │
└─────────────────────────────────┘
```

## 📈 Scalability Considerations

### Horizontal Scaling
- Each service can be scaled independently
- Multiple instances behind load balancer
- Stateless design (session state in PostgreSQL/Redis)

### Vertical Scaling
- Increase resources for CPU-bound tasks (embeddings)
- Increase memory for large model loading
- Database connection pooling configured

### Database
- PostgreSQL with proper indexing on frequently queried fields
- pgvector for vector storage (alternative: Qdrant for dedicated vector DB)
- Redis for caching and rate limiting

## 🎯 Why This Structure?

1. **Unified Deployment**: Single docker-compose for all services
2. **Code Reuse**: Shared SDK eliminates duplication
3. **Independent Scaling**: Services scale independently
4. **Clean Separation**: Each service has clear boundaries
5. **GitHub-Ready**: Monorepo structure mirrors GitHub organization
6. **Production-Ready**: Follows microservices best practices
7. **Team Growth**: Easy to onboard new team members
8. **Interview-Ready**: Shows production engineering maturity

---

**For more details, see:**
- [Shared SDK Design](shared-sdk.md)
- [Services Overview](services-overview.md)
- [Deployment Guide](deployment.md)
