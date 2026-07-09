# AI Engineering Portfolio Architecture

This document outlines an integrated AI Engineering portfolio consisting of four interconnected projects that demonstrate production-grade skills while sharing common components and engineering practices.

## Overview: One Integrated System

Rather than building four isolated projects, these components form a **unified AI Engineering platform** where:
- All services share common infrastructure (FastAPI, PostgreSQL, vector database, Docker)
- Later projects build upon and leverage earlier ones
- Architecture mirrors real product development workflows
- Each project adds new capabilities while reinforcing core engineering patterns

## High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       React Frontend UI                          │
└────────────────────┬────────────────────────────────────────────┘
                     │
          ┌──────────▼─────────────┐
          │    FastAPI Backend     │
          └──────┬─────────────────┘
                 │
    ┌────────────┼────────────┬──────────────┬──────────────┐
    │            │            │              │              │
    │            │            │              │              │
┌───▼──┐  ┌─────▼────┐  ┌───▼──────┐  ┌────▼────┐  ┌─────▼──────┐
│  Auth│  │   RAG    │  │   LLM    │  │Evaluation│  │Experiment  │
│      │  │ Engine   │  │ Gateway  │  │  Metrics │  │  Platform  │
└───┬──┘  └─────┬────┘  └───┬──────┘  └────┬────┘  └─────┬──────┘
    │           │            │              │             │
    │           │            │              │             │
┌───▼──────────▼────────────▼──────────────▼────────────▼──┐
│            PostgreSQL (Primary Database)                  │
└─────────────────────────────────────────────────────────┘
    │               │               │
    │               │               │
┌───▼────────┐ ┌───▼──────────┐ ┌─▼──────────────┐
│  Vector DB │ │   Metrics DB │ │ Embeddings DB  │
│ (pgvector/ │ │              │ │                │
│  Qdrant)   │ │              │ │                │
└────────────┘ └────────────────┘ └────────────────┘
    │
┌───▼──────────────────┐
│ Embedding Models     │
│ - Sentence-BERT      │
│ - BGE                │
└─────────────────────┘
    │
┌───▼──────────────────┐
│ Document Repository  │
│ - PDFs               │
│ - Word Docs          │
│ - Markdown           │
│ - Code Repos         │
└─────────────────────┘
```

## Technology Stack

**Core Technologies:**
- Python 3.12+
- FastAPI
- PostgreSQL with pgvector extension
- Qdrant or Pinecone (vector database alternative)
- Docker & Docker Compose
- GitHub Actions (CI/CD)

**AI/ML:**
- OpenAI API / Azure OpenAI
- Claude (Anthropic)
- Sentence Transformers
- Cross-encoder models for reranking

**Infrastructure:**
- SQLAlchemy (ORM)
- Alembic (database migrations)
- Redis (optional, for caching)
- pytest (testing)
- ruff, mypy (linting/type checking)

**Frontend (Optional):**
- React
- TypeScript
- Tailwind CSS

---

# Project 1: Production RAG System

**Role:** Foundation layer for the entire platform  
**Difficulty:** Medium  
**Timeline:** 3-4 weeks

### Purpose

A production-grade Retrieval-Augmented Generation system that serves as the core retrieval engine for all other projects. Demonstrates expertise in vector databases, embeddings, and building reliable ingestion pipelines.

### Key Features

- **Document Ingestion**
  - Upload PDFs, Word documents, Markdown files, code repositories
  - Automatic text extraction and cleaning
  - Support for multiple file formats

- **Chunking & Embeddings**
  - Configurable chunk sizes with overlap
  - Batch embedding generation
  - Multiple embedding models supported

- **Hybrid Search**
  - Vector similarity search
  - BM25 keyword search
  - Merged ranking of both approaches

- **Retrieval Enhancement**
  - Cross-encoder reranking
  - Citation generation
  - Metadata preservation

- **Conversation Features**
  - Conversation history storage
  - Context accumulation
  - Streaming responses

- **Operations**
  - Health check endpoints
  - Comprehensive logging
  - API documentation (Swagger)

### Repository Structure

```
production-rag/
│
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   ├── schemas.py
│   │   └── dependencies.py
│   │
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── extractors.py      # PDF, Word, Markdown extraction
│   │   ├── processors.py      # Text cleaning
│   │   ├── chunker.py         # Document chunking
│   │   └── embedder.py        # Embedding generation
│   │
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── vector_search.py   # Vector similarity
│   │   ├── keyword_search.py  # BM25
│   │   ├── reranker.py        # Cross-encoder reranking
│   │   └── merger.py          # Result merging
│   │
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── client.py          # LLM API wrapper
│   │   ├── prompts.py         # Prompt templates
│   │   └── streaming.py       # Stream handling
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── session.py         # DB connection pool
│   │   └── migrations/        # Alembic migrations
│   │
│   ├── evaluation/
│   │   ├── __init__.py
│   │   ├── metrics.py         # RAGAS metrics
│   │   └── benchmarks.py      # Evaluation sets
│   │
│   ├── config.py              # Configuration
│   ├── logging.py             # Logging setup
│   └── main.py                # FastAPI app
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
│
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
│
├── requirements.txt
├── pyproject.toml
└── README.md
```

### Data Flow Pipelines

#### Document Ingestion Pipeline

```
PDF/Document
    ↓
Extract Text (pypdf, python-docx, pandoc)
    ↓
Clean Text (remove extra whitespace, special chars)
    ↓
Split into Chunks (overlap: 20%)
    ↓
Generate Embeddings (batch processing)
    ↓
Store in Vector DB (with metadata)
    ↓
Index in PostgreSQL
```

#### Retrieval Pipeline

```
User Query
    ↓
Generate Query Embedding
    ↓
Vector Similarity Search (top-k results)
    ↓
BM25 Keyword Search (parallel)
    ↓
Merge Results (weighted scoring)
    ↓
Cross-Encoder Reranking
    ↓
Select Top Context Windows
    ↓
Build Prompt with Context
    ↓
Stream LLM Response
    ↓
Format with Citations
    ↓
Return to User
```

### API Endpoints

```
POST   /api/v1/documents/upload           - Upload document
GET    /api/v1/documents                  - List documents
DELETE /api/v1/documents/{id}             - Delete document
POST   /api/v1/search                     - Hybrid search query
POST   /api/v1/chat                       - Chat with RAG
GET    /api/v1/chat/{conversation_id}    - Get conversation history
POST   /api/v1/embeddings/recompute       - Force recomputation
GET    /api/v1/health                     - Health check
GET    /api/v1/docs                       - OpenAPI documentation
```

### Skills Demonstrated

- Vector databases and embeddings
- Retrieval-Augmented Generation
- Prompt engineering
- FastAPI production patterns
- Batch processing
- Database optimization
- Streaming responses
- Citation tracking

### Success Metrics

- Query latency < 500ms
- Retrieval precision > 0.8
- RAGAS score > 0.7
- 99.9% API uptime
- Comprehensive test coverage > 85%

---

# Project 2: LLM Evaluation Framework

**Role:** Quality measurement system for AI outputs  
**Difficulty:** Medium-High  
**Timeline:** 3-4 weeks  
**Depends on:** Project 1 (optional, but demonstrates continuity)

### Purpose

A comprehensive framework for evaluating multiple LLM models and prompts. This is a system many AI companies maintain internally to track model performance, cost, and quality over time.

### Key Components

#### Evaluation Loop

```
Prompt Definition
    ↓
LLM Selection (GPT-4, GPT-5, Claude, Gemini, Llama)
    ↓
Run Inference (parallel execution)
    ↓
Collect Outputs
    ↓
Automatic Evaluation
    │   ├── RAGAS metrics
    │   ├── Token counting
    │   ├── Latency measurement
    │   └── Cost calculation
    ↓
Human Evaluation (optional)
    ↓
Store Results
    ↓
Detect Regressions
    ↓
Dashboard Visualization
```

### Multi-Model Comparison

Support evaluating multiple models:
- OpenAI GPT-4 / GPT-5
- Claude (Anthropic)
- Gemini (Google)
- Llama (Meta)
- Any OpenAI-compatible API

### Evaluation Metrics

**Automatic Metrics:**
- **Latency** - Time to first token, total response time
- **Cost** - Per-request cost based on model pricing
- **Token Efficiency** - Input/output tokens
- **Hallucination Rate** - Factual consistency
- **Citation Accuracy** - Proper source attribution
- **Faithfulness** - Alignment with context
- **Toxicity** - Harmful content detection

**Manual Metrics:**
- Relevance rating (1-5)
- Completeness (1-5)
- Clarity (1-5)
- Coherence (1-5)
- Utility (1-5)

### Database Schema

```
Experiments Table:
  - experiment_id (PK)
  - name
  - description
  - created_at
  - status (running, completed, failed)
  - version

Prompts Table:
  - prompt_id (PK)
  - experiment_id (FK)
  - version
  - template
  - parameters
  - created_at

Models Table:
  - model_id (PK)
  - name
  - provider (openai, anthropic, google)
  - cost_per_1k_input_tokens
  - cost_per_1k_output_tokens
  - context_window

Outputs Table:
  - output_id (PK)
  - experiment_id (FK)
  - prompt_id (FK)
  - model_id (FK)
  - input_text
  - output_text
  - tokens_used_input
  - tokens_used_output
  - latency_ms
  - cost
  - timestamp

Evaluations Table:
  - evaluation_id (PK)
  - output_id (FK)
  - metric_type (ragas, custom, manual)
  - score
  - details (JSON)
  - evaluator_type (automatic, human)
  - created_at

GroundTruth Table:
  - ground_truth_id (PK)
  - prompt_id (FK)
  - expected_output
  - metadata (JSON)
```

### Regression Testing

**Key Feature:** Automated regression detection when prompts change

```
Workflow:
1. Define 100 test cases (curated examples)
2. For each test case:
   - Run with current prompt
   - Run with all models
   - Compute metrics
3. Compare to baseline metrics
4. Generate regression report:
   - Metrics that worsened
   - Severity levels
   - Model-specific impacts
5. Require approval before promotion
```

### Dashboard Components

**Visualizations:**
- Cost trends over time
- Accuracy by model
- Latency by model
- Pass rate trends
- Human evaluation scores
- Regression detection alerts

**Tables:**
- Experiment results
- Model comparison
- Prompt versions
- Evaluation history

### API Endpoints

```
POST   /api/v1/experiments              - Create experiment
GET    /api/v1/experiments              - List experiments
POST   /api/v1/experiments/{id}/run     - Execute experiment
GET    /api/v1/experiments/{id}/results - Get results
POST   /api/v1/models                   - Register model
POST   /api/v1/evaluations/manual       - Submit human eval
GET    /api/v1/metrics/regression       - Check regressions
GET    /api/v1/dashboard/summary        - Dashboard data
```

### Skills Demonstrated

- Multi-model API integration
- Statistical analysis
- Performance monitoring
- Cost tracking
- Regression testing frameworks
- Dashboard design
- Prompt versioning

### Success Metrics

- Support ≥5 models simultaneously
- Regression detection latency < 1 min
- Manual evaluation UI usable
- All metrics logged and queryable

---

# Project 3: AI Pull Request Reviewer

**Role:** Automated code review with RAG and LLM  
**Difficulty:** High  
**Timeline:** 4-5 weeks  
**Depends on:** Projects 1 & 2 (uses RAG for context retrieval, evaluation framework)

### Purpose

An AI-powered GitHub bot that reviews pull requests by analyzing code changes in context of the broader codebase. This impresses teams building AI developer tools and demonstrates retrieval-augmented reasoning for code.

### Workflow

```
GitHub Pull Request Event
    ↓
Clone Repository (shallow)
    ↓
Extract Git Diff
    ↓
Parse Changed Files
    ↓
Retrieve Relevant Code Context (RAG)
    │   ├── Find related classes
    │   ├── Locate related tests
    │   ├── Find config files
    │   └── Look up architecture docs
    ↓
Build Review Prompt
    ↓
Send to LLM with Context
    ↓
Generate Review (structured JSON)
    ↓
Score Confidence
    ↓
Post Comments to PR
    ↓
Log for Dashboard Analysis
```

### Git Diff Parsing

Example diff:
```diff
@@ -45,6 +45,12 @@ public class AuthService {
     public void ValidateToken(string token) {
         try {
             var decoded = JwtSecurityTokenHandler.ReadToken(token);
+            if (DateTime.UtcNow > decoded.ValidFrom.AddMinutes(5)) {
+                throw new SecurityException("Token expired");
+            }
             this.userId = decoded.Subject;
         }
         catch (Exception ex) {
+            logger.Error($"Token validation failed: {ex.Message}");
         }
     }
```

### Context Retrieval (RAG-based)

For each changed file, retrieve:
1. **Related Implementation Files**
   - Classes that use this one
   - Dependencies
   - Concrete implementations

2. **Related Test Files**
   - Existing tests for similar functionality
   - Testing patterns used in codebase
   - Mock examples

3. **Configuration & Architecture**
   - Architecture decision records
   - Config files
   - Security guidelines
   - Performance requirements

4. **Similar Code Patterns**
   - Other validation implementations
   - Error handling patterns
   - Authentication examples

### Review Prompt Template

```
You are an expert code reviewer. Analyze this PR and return a JSON response.

CODEBASE CONTEXT:
<retrieved related files>

PULL REQUEST:
<git diff>

ARCHITECTURE GUIDELINES:
<retrieved architecture docs>

SIMILAR PATTERNS IN CODEBASE:
<examples of similar code>

Analyze for:
1. Bugs (logic errors, null references, race conditions)
2. Security (injection, auth failures, data leaks)
3. Performance (N+1 queries, inefficient algorithms)
4. Maintainability (unclear code, tech debt, anti-patterns)
5. Test Coverage (missing tests, insufficient assertions)
6. Best Practices (follows team conventions)

Return JSON with this schema:
{
    "overall_score": 0.0-1.0,
    "issues": [
        {
            "type": "bug|security|performance|maintainability|test",
            "severity": "critical|high|medium|low",
            "line": "...",
            "message": "...",
            "suggestion": "...",
            "confidence": 0.0-1.0
        }
    ],
    "strengths": ["..."],
    "summary": "..."
}
```

### Output Format

GitHub comment posted to PR:

```markdown
## 🤖 AI Code Review

### Overall Score: 8.5/10

### Issues Found: 3

🔴 **Critical** - Line 52: Potential SQL injection
```sql
query = f"SELECT * FROM users WHERE id = {user_id}"
```
**Suggestion:** Use parameterized queries
**Confidence:** 0.94

🟡 **Medium** - Line 67: Missing error handling
**Suggestion:** Wrap in try-catch, log to security audit

🟠 **Low** - Line 12: Style inconsistency
**Suggestion:** Use underscore prefix for private methods

### Strengths ✨
- Good test coverage
- Proper input validation
- Clear variable names

### Context Retrieved
- Related: `auth_service.py`, `token_validator.py`
- Tests found: 5 similar test patterns
- Architecture: Follows auth guidelines
```

### Dashboard Features

**Metrics Tracked:**
- Total PRs reviewed
- Average review confidence
- False positive rate (when author disagrees)
- Issues found by severity
- Average resolution time

**Visualizations:**
- Review acceptance rate over time
- Precision/recall of issue detection
- Most common issue types
- Reviewer accuracy by issue type

**Data to Collect:**
- User accepted vs rejected suggestions
- Follow-up commits (did they fix suggested issues?)
- Time to merge with/without issues
- Re-opened PRs with original issues

### Integration with GitHub Actions

```yaml
name: AI Code Review
on:
  pull_request:
    types: [opened, synchronize]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run AI Review
        run: python -m src.pr_reviewer ${{ github.event.pull_request.number }}
      - name: Post Comment
        uses: actions/github-script@v6
```

### API Endpoints

```
POST   /api/v1/reviews/pr/{owner}/{repo}/{pr_number}  - Review PR
GET    /api/v1/reviews/{repo}                         - Review history
POST   /api/v1/feedback/{review_id}                   - Submit feedback
GET    /api/v1/dashboard/metrics                      - Dashboard data
```

### Skills Demonstrated

- Git/GitHub API integration
- RAG-based context retrieval
- Structured output generation
- Confidence scoring
- GitHub Actions CI/CD
- Code analysis
- Real-world workflow automation

### Success Metrics

- Review latency < 60 seconds
- Reviewer precision > 0.85
- Acceptance rate > 0.70
- Active on ≥5 repositories

---

# Project 4: Experimentation Platform

**Role:** Statistical rigor for feature experiments  
**Difficulty:** High  
**Timeline:** 4-5 weeks  
**Depends on:** Shared infrastructure (PostgreSQL, FastAPI)

### Purpose

A production-grade A/B testing platform demonstrating applied statistics and experimental design. Shows understanding of statistical methods, variance reduction techniques, and how companies measure impact.

### Core Workflow

```
Users/Traffic
    ↓
Randomization (deterministic assignment)
    ├── Control Group
    └── Treatment Group
    ↓
Assign Experience
    ↓
Collect Metrics
    │   ├── Clicks
    │   ├── Conversions
    │   ├── Revenue
    │   ├── Retention
    │   └── Custom Events
    ↓
Aggregate Data
    ↓
Statistics Engine
    │   ├── T-test
    │   ├── Chi-square
    │   ├── Mann-Whitney
    │   ├── Bayesian comparison
    │   └── CUPED variance reduction
    ↓
Generate Report
    ↓
Dashboard Visualization
```

### Randomization Strategy

**Deterministic User Assignment:**

```python
def get_experiment_group(user_id: str, experiment_id: str) -> str:
    """
    Deterministic assignment: same user always gets same treatment
    """
    hash_input = f"{user_id}:{experiment_id}"
    hash_value = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)
    return "treatment" if hash_value % 2 == 0 else "control"
```

**Benefits:**
- Consistent user experience
- No sticky session required
- Scalable without state

### Metrics & Analytics

**Metric Types:**

1. **Engagement**
   - Click-through rate (CTR)
   - Interactions per session
   - Time on page

2. **Conversion**
   - Conversion rate
   - Revenue per user
   - Order value

3. **Retention**
   - Day-7 retention
   - Day-30 retention
   - Churn rate

4. **Performance**
   - Page load time
   - API latency
   - Error rate

### Statistical Methods

#### Power Analysis

Calculate required sample size before running experiment:

```
Input:
  - Baseline conversion rate: 5%
  - Expected lift: +15% (to 5.75%)
  - Significance level: 0.05
  - Power: 0.80

Output:
  - Required sample size per group: 12,847
  - Minimum experiment duration: 3 days (at 10k traffic/day)
```

#### CUPED (Controlled experiment Using Pre-Experiment Data)

Variance reduction technique:

```
Metric_adjusted = Metric_observed - theta * (Metric_pre - Metric_pre_mean)

Where:
  - Metric_observed: Post-experiment value
  - Metric_pre: Pre-experiment baseline
  - theta: Coefficient of regression
  - Metric_pre_mean: Average pre-experiment value

Result: ~2-4x variance reduction
```

**Benefits:**
- Shorter experiment duration
- Detect smaller effects
- Higher statistical power

#### Statistical Tests

1. **T-test** (default for continuous metrics)
   - Assumes normal distribution
   - Sensitive to outliers

2. **Chi-square** (for proportions/CTR)
   - For count data
   - Categorical outcomes

3. **Mann-Whitney U** (non-parametric)
   - Robust to outliers
   - No normality assumption

4. **Bayesian Comparison** (optional advanced)
   - Posterior probability of superiority
   - Account for priors
   - Continuous update

### Database Schema

```
Experiments Table:
  - experiment_id (PK)
  - name
  - description
  - status (draft, running, completed, paused)
  - start_date
  - end_date
  - target_metric
  - baseline_value
  - minimum_lift
  - confidence_level (0.90, 0.95, 0.99)
  - power (0.80, 0.90)
  - required_sample_size
  - created_by
  - created_at

UserAssignments Table:
  - assignment_id (PK)
  - experiment_id (FK)
  - user_id
  - group (control, treatment)
  - assigned_at
  - cohort_date

Events Table:
  - event_id (PK)
  - experiment_id (FK)
  - user_id
  - event_type (click, conversion, custom)
  - metric_value (numeric)
  - timestamp
  - session_id

MetricSnapshots Table:
  - snapshot_id (PK)
  - experiment_id (FK)
  - group (control, treatment)
  - date
  - metric_type
  - count
  - sum
  - mean
  - variance

Results Table:
  - result_id (PK)
  - experiment_id (FK)
  - test_type (ttest, chi_square, mann_whitney, bayesian)
  - p_value
  - effect_size
  - confidence_interval_lower
  - confidence_interval_upper
  - is_significant
  - power_achieved
  - created_at
```

### Dashboard Components

**Real-time Metrics:**
- Daily conversion rate (control vs treatment)
- P-value progression
- Confidence interval convergence
- Sample size progress
- Expected experiment end date

**Visualizations:**
```
1. Metric Trend Chart
   - Control line
   - Treatment line
   - Confidence bands

2. P-value Evolution
   - Current p-value
   - Significance threshold
   - When will it be significant?

3. Sample Size Progress
   - Required samples
   - Collected samples
   - % complete

4. Effect Size Distribution
   - Histogram of daily lifts
   - Mean lift with CI

5. Variance Reduction Impact (with CUPED)
   - Before variance
   - After variance
   - Reduction factor
```

**Experiment Health:**
- Traffic imbalance detection
- Flicker detection (user group changed)
- SRM (Sample Ratio Mismatch) check
- Novelty effects alert

### API Endpoints

```
POST   /api/v1/experiments              - Create experiment
POST   /api/v1/experiments/{id}/start   - Start experiment
GET    /api/v1/experiments/{id}         - Get experiment details
POST   /api/v1/events                   - Log user event
GET    /api/v1/experiments/{id}/results - Get results
POST   /api/v1/power-analysis           - Calculate sample size
GET    /api/v1/dashboard/{experiment_id} - Dashboard data
```

### Example Experiment Report

```
EXPERIMENT REPORT
================

Experiment: Homepage Button Color Test
Duration: 2024-01-15 to 2024-01-22 (7 days)

METRIC: Conversion Rate
  Control:    4.2% ± 0.15%
  Treatment:  4.98% ± 0.16%
  Lift:       +18.6% [+9.2%, +29.1%]

STATISTICAL TEST: Two-sample T-test
  Test Statistic:  2.89
  P-value:         0.0038 **
  Significance:    Statistically significant at α=0.05

SAMPLE INFORMATION
  Control Group:     15,247 users
  Treatment Group:   15,314 users
  Total:             30,561 users

POWER ANALYSIS
  Power Achieved:    0.87 (target 0.80) ✓
  Minimum Detectable Effect: 5.1%

VARIANCE REDUCTION (CUPED)
  Baseline Variance:  0.0432
  Adjusted Variance:  0.0158
  Reduction Factor:   2.73x

RECOMMENDATION: Launch treatment (high confidence, strong effect size)
```

### Skills Demonstrated

- Statistical methodology
- Experimental design
- A/B testing infrastructure
- Variance reduction techniques
- Real-time data aggregation
- Dashboard implementation
- Mathematical rigor
- Decision support systems

### Success Metrics

- Power analysis accuracy > 90%
- Experiment results reproducible
- Dashboard latency < 500ms
- Support ≥20 concurrent experiments
- CUPED variance reduction > 2.0x

---

# Shared Engineering Practices

Apply these patterns consistently across all four projects:

## Docker & Containerization

**docker-compose.yml** (shared across projects):
```yaml
version: '3.8'
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_PASSWORD: dev_password
      POSTGRES_USER: aiengineering
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  pgvector:
    image: pgvector/pgvector:pg16
    # Extended postgres image with vector extension

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"

volumes:
  postgres_data:
```

## Testing Strategy

**Unit Tests** - Isolated component testing:
```python
# tests/unit/test_embedder.py
def test_embedding_generation():
    embedder = SentenceTransformerEmbedder()
    result = embedder.embed("test query")
    assert len(result) == 384  # Model dimension
    assert isinstance(result, list)

def test_chunking_overlap():
    text = "A" * 1000
    chunks = chunk_text(text, chunk_size=100, overlap=20)
    assert len(chunks) > 0
    # Verify overlap
    assert chunks[0][-20:] == chunks[1][:20]
```

**Integration Tests** - Multi-component workflows:
```python
# tests/integration/test_rag_pipeline.py
@pytest.mark.asyncio
async def test_full_rag_pipeline(db_session, vector_store):
    # 1. Ingest document
    doc_id = await ingest_document("test.pdf", db_session)
    
    # 2. Query
    results = await hybrid_search("test query", db_session, vector_store)
    
    # 3. Verify
    assert len(results) > 0
    assert results[0]["score"] > 0.5
```

**Test Organization:**
```
tests/
├── unit/                  # Fast, isolated tests
│   ├── test_embedder.py
│   ├── test_chunker.py
│   └── test_search.py
├── integration/           # Slower, component interaction
│   ├── test_rag_pipeline.py
│   ├── test_api_endpoints.py
│   └── test_database.py
├── e2e/                   # End-to-end workflows
│   ├── test_document_upload_to_answer.py
│   └── test_experiment_full_workflow.py
└── fixtures/              # Shared test data
    ├── conftest.py        # pytest plugins/fixtures
    ├── sample_documents/
    └── mock_responses.py
```

**pytest Configuration** (pyproject.toml):
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov=src --cov-report=html --cov-fail-under=80"
markers = [
    "unit: unit tests",
    "integration: integration tests",
    "slow: slow tests",
]
asyncio_mode = "auto"
```

## Database Migrations

**Alembic Setup:**
```bash
alembic init migrations
```

**Example Migration:**
```python
# migrations/versions/001_initial_schema.py
def upgrade():
    op.create_table(
        'documents',
        sa.Column('id', sa.String, primary_key=True),
        sa.Column('name', sa.String, nullable=False),
        sa.Column('content', sa.Text),
        sa.Column('created_at', sa.DateTime, default=datetime.utcnow),
    )

def downgrade():
    op.drop_table('documents')
```

**Running migrations:**
```bash
alembic upgrade head      # Apply all migrations
alembic downgrade -1      # Rollback one
```

## CI/CD Pipeline (GitHub Actions)

**.github/workflows/ci.yml:**
```yaml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:16-alpine
        env:
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
          cache: 'pip'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      
      - name: Lint
        run: |
          ruff check src/ tests/
          mypy src/
      
      - name: Test
        run: pytest --cov=src
        env:
          DATABASE_URL: postgresql://postgres:test@localhost/test
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

## Structured Logging

**Logging Configuration:**
```python
# src/logging.py
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_obj = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_obj)

def get_logger(name):
    logger = logging.getLogger(name)
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)
    return logger
```

**Usage:**
```python
logger = get_logger(__name__)
logger.info("Processing document", extra={"doc_id": doc_id, "size_mb": 2.5})
```

## Health Check Endpoints

**FastAPI Health Checks:**
```python
# src/api/health.py
from fastapi import APIRouter
from sqlalchemy import text

router = APIRouter()

@router.get("/health")
async def health_check():
    return {"status": "healthy"}

@router.get("/health/detailed")
async def health_detailed(db: Session = Depends(get_db)):
    checks = {
        "api": "healthy",
        "database": "unknown",
        "cache": "unknown",
        "vector_db": "unknown",
    }
    
    try:
        db.execute(text("SELECT 1"))
        checks["database"] = "healthy"
    except Exception as e:
        checks["database"] = f"unhealthy: {str(e)}"
    
    try:
        redis.ping()
        checks["cache"] = "healthy"
    except:
        checks["cache"] = "unhealthy"
    
    return checks
```

## OpenAPI/Swagger Documentation

**Auto-generated docs:**
```python
app = FastAPI(
    title="AI Engineering Platform",
    version="1.0.0",
    description="Integrated RAG, Evaluation, PR Review, and Experimentation",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)
```

Accessible at: `http://localhost:8000/api/docs`

## Environment Management

**.env (template):**
```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost/aiengineering

# Vector Database
VECTOR_DB_URL=qdrant://localhost:6333
VECTOR_DB_TYPE=qdrant  # or pgvector

# LLM APIs
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Redis
REDIS_URL=redis://localhost:6379

# Environment
ENVIRONMENT=development
LOG_LEVEL=INFO
```

**Loading config:**
```python
# src/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    openai_api_key: str
    environment: str = "development"
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## Type Hints & Linting

**pyproject.toml:**
```toml
[tool.ruff]
target-version = "py312"
line-length = 100

[tool.mypy]
python_version = "3.12"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

**Usage:**
```python
from typing import Optional, List
from pydantic import BaseModel

class Document(BaseModel):
    id: str
    name: str
    chunks: List[str]
    metadata: Optional[dict] = None

def process_document(doc: Document) -> dict:
    return {"processed": True}
```

## Dependency Injection

**Using FastAPI dependencies:**
```python
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/documents/{doc_id}")
async def get_document(
    doc_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    return doc
```

---

# What Makes This Portfolio Stand Out

Most AI engineering candidates build only chat interfaces. These projects demonstrate the full production lifecycle:

## Beyond Chat Interfaces

✅ **Evaluation Dashboards** - Historical metrics, model comparisons, regression detection
✅ **Prompt Versioning** - Track versions, rollback, A/B test prompts
✅ **Cost Tracking** - Per-request accounting, model economics analysis
✅ **Confidence Calibration** - Know when the system is uncertain
✅ **Human-in-the-Loop** - Feedback collection and incorporation
✅ **Observability** - Latency, token usage, error rates in dashboards
✅ **Regression Testing** - Automated tests catch prompt/model degradation
✅ **Multi-Model Routing** - Smart fallback and routing logic
✅ **Statistical Rigor** - Understanding variance, power analysis, significance
✅ **Real-World Integration** - GitHub Actions, API usage, asynchronous processing

## Production Engineering Patterns

- Comprehensive test coverage with unit + integration tests
- Containerized deployment with Docker Compose
- Database migrations and versioning
- CI/CD automation with GitHub Actions
- Structured logging and observability
- Type safety with Python type hints
- API documentation with OpenAPI/Swagger
- Configuration management with environment variables
- Health checks and graceful degradation
- Monitoring dashboards and alerts

## Interview Talking Points

When discussing these projects with interviewers:

1. **Architecture Decisions**
   - "Why pgvector vs Qdrant?"
   - "How does hybrid search improve relevance?"
   - "What tradeoffs did you make in chunking strategy?"

2. **Statistical Rigor**
   - "How do you detect false positives in A/B testing?"
   - "Why is CUPED variance reduction important?"
   - "How do you calculate required sample sizes?"

3. **Scale & Performance**
   - "How would this handle 10M documents?"
   - "What's your retrieval latency SLA?"
   - "How do you optimize embedding generation?"

4. **Real-World Constraints**
   - "How do you handle prompt drift over time?"
   - "What's your strategy for model deprecation?"
   - "How do you handle context window limits?"

---

# Getting Started

## Quick Start Order

1. **Start with Project 1 (RAG System)**
   - Build the retrieval foundation
   - Get comfortable with vectors and embeddings
   - Establish shared infrastructure patterns

2. **Then Project 2 (Evaluation Framework)**
   - Measure quality systematically
   - Integrate multiple LLMs
   - Build dashboard skills

3. **Then Project 3 (PR Reviewer)**
   - Apply RAG to real problem
   - GitHub integration
   - Practical use case

4. **Finally Project 4 (Experimentation Platform)**
   - Advanced statistics
   - Demonstrate experimental rigor
   - Complete platform perspective

## Repository Organization

```
ai-engineering-portfolio/
├── projects/
│   ├── production-rag/
│   ├── evaluation-framework/
│   ├── pr-reviewer/
│   └── experimentation-platform/
├── shared/
│   ├── database/
│   ├── auth/
│   ├── utils/
│   └── docker/
├── docs/
│   ├── architecture.md (this file)
│   ├── api.md
│   └── deployment.md
└── README.md
```

## Development Environment

```bash
# Setup
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Start infrastructure
docker-compose up -d

# Run migrations
alembic upgrade head

# Start development server
uvicorn src.main:app --reload

# Run tests
pytest --cov=src
```

## Success Criteria

When this portfolio is complete, you'll be able to:

✅ Explain production RAG systems end-to-end
✅ Design statistical experiments with power analysis
✅ Integrate multiple LLM APIs reliably
✅ Build observable, testable production systems
✅ Discuss tradeoffs between design choices
✅ Handle real-world constraints and edge cases
✅ Demonstrate DevOps and operational excellence

This portfolio showcases not just AI capability, but production engineering maturity.
