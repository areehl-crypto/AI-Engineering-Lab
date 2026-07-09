# AI Engineering Portfolio

An integrated platform demonstrating production-grade AI engineering with four interconnected projects: Production RAG System, LLM Evaluation Framework, AI Pull Request Reviewer, and Experimentation Platform.

## 📋 Projects

### 1. Production RAG System (`projects/production-rag`)
Enterprise-grade Retrieval-Augmented Generation with hybrid search, embeddings, and streaming responses.

**Key Features:**
- Document ingestion (PDF, Word, Markdown)
- Hybrid search (vector + BM25)
- Conversation history
- Citation generation
- Streaming responses

**Endpoints:**
- `POST /api/v1/documents/upload` - Upload documents
- `POST /api/v1/search` - Hybrid search
- `POST /api/v1/chat` - Chat with RAG
- `GET /api/v1/health` - Health check

### 2. LLM Evaluation Framework (`projects/evaluation-framework`)
Compare and evaluate multiple LLM models with comprehensive metrics and regression testing.

**Key Features:**
- Multi-model evaluation
- Automatic metrics (latency, cost, accuracy)
- Regression testing
- Human evaluation support
- Dashboard metrics

**Endpoints:**
- `POST /api/v1/experiments` - Create experiment
- `POST /api/v1/experiments/{id}/run` - Run experiment
- `POST /api/v1/test-cases` - Add test cases
- `GET /api/v1/experiments/{id}/regressions` - Check regressions

### 3. AI Pull Request Reviewer (`projects/pr-reviewer`)
AI-powered GitHub PR analysis with context awareness using RAG.

**Key Features:**
- Automated PR analysis
- Issue detection (bugs, security, performance)
- Code context retrieval
- GitHub integration
- Confidence scoring

**Endpoints:**
- `POST /api/v1/reviews/pr` - Review PR
- `GET /api/v1/reviews` - List reviews
- `GET /api/v1/reviews/{pr_id}` - Get review details

### 4. Experimentation Platform (`projects/experimentation-platform`)
Production A/B testing with statistical rigor, power analysis, and CUPED variance reduction.

**Key Features:**
- Power analysis
- Statistical tests (t-test, chi-square, Mann-Whitney)
- CUPED variance reduction
- Multi-metric tracking
- Deterministic user assignment

**Endpoints:**
- `POST /api/v1/experiments` - Create experiment
- `POST /api/v1/experiments/{id}/start` - Start experiment
- `POST /api/v1/events` - Log event
- `POST /api/v1/power-analysis` - Calculate sample size

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Docker & Docker Compose
- PostgreSQL (or use Docker)
- API Keys: OpenAI, Anthropic (optional)

### Setup

1. **Clone and enter directory:**
```bash
cd c:\AI-Engineering-Lab
```

2. **Create environment file:**
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

3. **Using Docker Compose (Recommended):**
```bash
docker-compose up -d
```

Services will be available at:
- RAG System: http://localhost:8001/api/docs
- Evaluation Framework: http://localhost:8002/api/docs
- PR Reviewer: http://localhost:8003/api/docs
- Experimentation Platform: http://localhost:8004/api/docs
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- Qdrant: http://localhost:6333

4. **Or, Local Development:**

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Start services individually
# Terminal 1 - RAG System
python -m uvicorn projects.production_rag.src.main:app --port 8001 --reload

# Terminal 2 - Evaluation Framework
python -m uvicorn projects.evaluation_framework.src.main:app --port 8002 --reload

# Terminal 3 - PR Reviewer
python -m uvicorn projects.pr_reviewer.src.main:app --port 8003 --reload

# Terminal 4 - Experimentation Platform
python -m uvicorn projects.experimentation_platform.src.main:app --port 8004 --reload
```

### Initialize Database

```bash
# Create tables
python -c "from shared.database import init_db; init_db()"
```

## 📁 Project Structure

```
ai-engineering-portfolio/
├── shared/                          # Shared infrastructure
│   ├── config.py                   # Configuration management
│   ├── database.py                 # Database setup
│   ├── auth.py                     # JWT authentication
│   ├── logging.py                  # Structured logging
│   └── utils.py                    # Utility functions
│
├── projects/
│   ├── production-rag/             # Project 1
│   │   ├── src/
│   │   │   ├── models.py          # Database models
│   │   │   ├── embeddings.py      # Embedding generation
│   │   │   ├── chunking.py        # Document chunking
│   │   │   ├── retrieval.py       # Search & retrieval
│   │   │   ├── llm.py             # LLM clients
│   │   │   ├── routes.py          # API endpoints
│   │   │   └── main.py            # FastAPI app
│   │   └── tests/
│   │
│   ├── evaluation-framework/       # Project 2
│   │   ├── src/
│   │   │   ├── models.py
│   │   │   ├── evaluation_service.py
│   │   │   ├── routes.py
│   │   │   └── main.py
│   │   └── tests/
│   │
│   ├── pr-reviewer/               # Project 3
│   │   ├── src/
│   │   │   ├── models.py
│   │   │   ├── pr_service.py
│   │   │   ├── routes.py
│   │   │   └── main.py
│   │   └── tests/
│   │
│   └── experimentation-platform/  # Project 4
│       ├── src/
│       │   ├── models.py
│       │   ├── statistics.py
│       │   ├── routes.py
│       │   └── main.py
│       └── tests/
│
├── docker/
│   ├── Dockerfile.rag
│   ├── Dockerfile.evaluation
│   ├── Dockerfile.pr_reviewer
│   └── Dockerfile.experimentation
│
├── .github/workflows/
│   └── ci-cd.yml                  # GitHub Actions pipeline
│
├── docker-compose.yml             # Multi-container setup
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── architecture.md                # System architecture
└── README.md                      # This file
```

## 🔑 Key Technologies

- **Backend:** FastAPI, Python 3.12
- **Database:** PostgreSQL with pgvector
- **Vector DB:** Qdrant or pgvector
- **Embeddings:** Sentence Transformers
- **LLMs:** OpenAI, Anthropic, Google
- **Caching:** Redis
- **Testing:** pytest
- **CI/CD:** GitHub Actions
- **Containerization:** Docker
- **Code Quality:** ruff, mypy

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Run specific test file
pytest tests/unit/test_embeddings.py -v

# Run integration tests only
pytest tests/integration/ -v
```

## 📊 Authentication

All endpoints (except health checks) require JWT authentication:

```bash
# Get token
curl -X POST http://localhost:8001/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123"}'

# Use token
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8001/api/v1/documents
```

## 🔐 Environment Variables

See `.env.example` for all available configuration options:

```bash
ENVIRONMENT=development
LOG_LEVEL=INFO
DATABASE_URL=postgresql://user:pass@localhost/dbname
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GITHUB_TOKEN=ghp_...
```

## 📚 API Documentation

Once services are running, visit:
- RAG System Docs: http://localhost:8001/api/docs
- Evaluation Docs: http://localhost:8002/api/docs
- PR Reviewer Docs: http://localhost:8003/api/docs
- Experimentation Docs: http://localhost:8004/api/docs

Interactive Swagger UI with try-it-out functionality available at each `/api/docs` endpoint.

## 🚦 Production Deployment

### Using Docker Compose (Recommended for staging)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Kubernetes (Production)

Would use:
- Helm charts for deployment
- Persistent volumes for data
- ConfigMaps/Secrets for configuration
- HPA for auto-scaling
- Ingress for routing

### CI/CD Pipeline

GitHub Actions workflow (.github/workflows/ci-cd.yml):
1. ✅ **Test** - Run pytest with coverage
2. 🏗️ **Build** - Build Docker images
3. 🚀 **Deploy** - Deploy to production (on main branch)

## 📝 Logging

Structured JSON logging to stdout:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456",
  "level": "INFO",
  "logger": "projects.production_rag.src.routes",
  "message": "Document uploaded successfully",
  "module": "routes",
  "function": "upload_document",
  "line": 45
}
```

## 🔄 Data Flow Examples

### RAG System
```
PDF Upload → Extract → Chunk → Embed → Vector DB
                                           ↓
User Query → Embed → Hybrid Search → Retrieve → LLM → Response
```

### Evaluation Framework
```
Prompts → Test Cases → Run on Models → Collect Metrics → Evaluate
                                             ↓
                                      Compare Baselines
                                             ↓
                                      Detect Regressions
```

### PR Reviewer
```
GitHub PR → Fetch Diff → Get Context (RAG) → LLM Review → Post Comment
                                                    ↓
                                            Track Metrics → Dashboard
```

### Experimentation Platform
```
User Action → Deterministic Assignment → Log Event
                                            ↓
                                      Aggregate Metrics
                                            ↓
                                      Statistical Test → Results
```

## 🎯 Design Patterns

- **Async/await** for I/O operations
- **Dependency injection** for loose coupling
- **Repository pattern** for data access
- **Service layer** for business logic
- **Structured logging** for observability
- **Type hints** for code clarity
- **Environment-based configuration** for flexibility

## 📈 Performance Targets

- Retrieval latency: < 500ms
- LLM response: < 2s (streaming)
- API throughput: > 1000 req/sec
- Evaluation run: < 5 min per model
- Experiment event logging: < 10ms
- 99.9% API uptime

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Run tests: `pytest tests/`
4. Lint code: `ruff check .`
5. Type check: `mypy shared/`
6. Commit and push
7. Create pull request

## 📖 Architecture & Design

See [architecture.md](architecture.md) for:
- Complete system architecture
- Data flow diagrams
- Technology decisions
- Scalability considerations
- Database schemas
- API specifications

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
docker-compose ps

# Verify connection string in .env
# Ensure database exists
```

### API Port Already in Use
```bash
# Change port in docker-compose.yml or command
uvicorn projects.production_rag.src.main:app --port 9001
```

### Import Errors
```bash
# Ensure you're in project root
# Verify Python path includes project directory
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

## 📄 License

This portfolio project is open source.

## 🙋 Support

For issues or questions, check:
1. [architecture.md](architecture.md) - System design
2. Service-specific README files
3. API documentation at /api/docs endpoints
4. Test files for usage examples

---

**Built with ❤️ for AI Engineering Excellence**
