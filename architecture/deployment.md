# Deployment Guide

## 🚀 Local Development with Docker Compose

### Prerequisites
- Docker and Docker Compose installed
- `.env` file configured (see `.env.example`)
- Python 3.12+ for local development

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/areehl-crypto/AI-Engineering-Lab.git
cd AI-Engineering-Lab

# 2. Create .env file
cp .env.example .env
# Edit .env with your API keys

# 3. Build and start all services
docker-compose up -d

# 4. Verify all services are running
docker-compose ps

# 5. Access services
# RAG System: http://localhost:8001/api/docs
# Evaluation: http://localhost:8002/api/docs
# PR Reviewer: http://localhost:8003/api/docs
# Experimentation: http://localhost:8004/api/docs
```

### Docker Compose Architecture

```yaml
Services:
├── postgres (5432)      - PostgreSQL database
├── redis (6379)         - Caching layer
├── qdrant (6333)        - Vector database (alternative to pgvector)
├── rag (8001)           - Production RAG service
├── evaluation (8002)    - LLM evaluation service
├── pr_reviewer (8003)   - AI PR reviewer service
└── experimentation (8004) - Experimentation platform
```

### Managing Services

```bash
# View all services
docker-compose ps

# View logs
docker-compose logs -f

# View logs for specific service
docker-compose logs -f rag

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Restart specific service
docker-compose restart rag

# Rebuild service image
docker-compose build rag
docker-compose up rag -d
```

## 🔧 Local Development (Without Docker)

### Setup

```bash
# 1. Create virtual environment
python3.12 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install shared SDK
pip install -e ./shared-ai-sdk

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
cp .env.example .env
```

### Running Services Locally

```bash
# Terminal 1: RAG System
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
uvicorn production_rag.src.main:app --port 8001 --reload

# Terminal 2: Evaluation Framework
uvicorn llm_eval_framework.src.main:app --port 8002 --reload

# Terminal 3: PR Reviewer
uvicorn ai_pr_reviewer.src.main:app --port 8003 --reload

# Terminal 4: Experimentation Platform
uvicorn experimentation_platform.src.main:app --port 8004 --reload
```

### Database Setup (If Not Using Docker)

```bash
# Create PostgreSQL database
psql -U postgres
CREATE DATABASE aiengineering;
CREATE USER aiengineering WITH PASSWORD 'password';
ALTER ROLE aiengineering SET client_encoding TO 'utf8';
ALTER ROLE aiengineering SET default_transaction_isolation TO 'read committed';
ALTER ROLE aiengineering SET default_transaction_deferrable TO on;
ALTER ROLE aiengineering SET default_transaction_read_only TO off;
GRANT ALL PRIVILEGES ON DATABASE aiengineering TO aiengineering;
\q

# Install pgvector extension
psql -U postgres -d aiengineering
CREATE EXTENSION IF NOT EXISTS vector;
\q
```

## ☁️ Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (1.24+)
- `kubectl` configured
- Helm (optional, for package management)

### Create Namespace

```bash
kubectl create namespace ai-engineering-lab
```

### Create ConfigMap and Secrets

```bash
# ConfigMap for non-sensitive config
kubectl create configmap ai-config \
  --from-env-file=.env.example \
  -n ai-engineering-lab

# Secret for sensitive data
kubectl create secret generic ai-secrets \
  --from-literal=OPENAI_API_KEY=$(grep OPENAI_API_KEY .env | cut -d'=' -f2) \
  --from-literal=GITHUB_TOKEN=$(grep GITHUB_TOKEN .env | cut -d'=' -f2) \
  -n ai-engineering-lab
```

### PostgreSQL StatefulSet

```yaml
# k8s/postgres-statefulset.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: postgres
  namespace: ai-engineering-lab
spec:
  serviceName: postgres
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:16-alpine
        env:
        - name: POSTGRES_DB
          value: aiengineering
        - name: POSTGRES_USER
          value: aiengineering
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: ai-secrets
              key: DB_PASSWORD
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:
  - metadata:
      name: postgres-storage
    spec:
      accessModes: ["ReadWriteOnce"]
      storageClassName: standard
      resources:
        requests:
          storage: 10Gi
```

### Service Deployments

```yaml
# k8s/rag-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-service
  namespace: ai-engineering-lab
spec:
  replicas: 2
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: rag
  template:
    metadata:
      labels:
        app: rag
    spec:
      containers:
      - name: rag
        image: your-registry/rag:latest
        ports:
        - containerPort: 8001
        envFrom:
        - configMapRef:
            name: ai-config
        - secretRef:
            name: ai-secrets
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /api/v1/health
            port: 8001
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health
            port: 8001
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: rag-service
  namespace: ai-engineering-lab
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 8001
  selector:
    app: rag
```

### Deploy to Kubernetes

```bash
# Create all resources
kubectl apply -f k8s/

# Check deployments
kubectl get deployments -n ai-engineering-lab

# Check services
kubectl get services -n ai-engineering-lab

# View logs
kubectl logs -n ai-engineering-lab deployment/rag-service

# Scale a service
kubectl scale deployment rag-service --replicas=3 -n ai-engineering-lab
```

## 🔄 CI/CD with GitHub Actions

### Workflow File: `.github/workflows/ci-cd.yml`

```yaml
name: CI/CD

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: '3.12'
    
    - name: Install dependencies
      run: |
        pip install -e ./shared-ai-sdk
        pip install -r requirements.txt
    
    - name: Run tests
      run: pytest tests/ -v --cov=. --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3

  lint:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: '3.12'
    
    - name: Install dependencies
      run: pip install ruff mypy
    
    - name: Run linter
      run: ruff check .
    
    - name: Type check
      run: mypy . --ignore-missing-imports

  build:
    needs: [test, lint]
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: docker/setup-buildx-action@v2
    
    - name: Build Docker images
      run: docker-compose build

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v3
    - name: Deploy to production
      run: |
        # Add your deployment steps here
        echo "Deploying to production..."
```

## 📊 Monitoring and Observability

### Application Logs

All services output structured JSON logs:

```bash
# View logs from specific service
docker-compose logs rag | jq '.' | head -20

# Follow logs in real-time
docker-compose logs -f evaluation
```

### Prometheus Metrics (Optional)

Add to `main.py`:

```python
from prometheus_client import Counter, Histogram

request_count = Counter('app_requests_total', 'Total requests', ['method', 'endpoint'])
request_duration = Histogram('app_request_duration_seconds', 'Request duration')

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    
    request_count.labels(method=request.method, endpoint=request.url.path).inc()
    request_duration.observe(duration)
    
    return response
```

### Health Checks

All services expose `/api/v1/health`:

```bash
curl http://localhost:8001/api/v1/health
curl http://localhost:8002/api/v1/health
curl http://localhost:8003/api/v1/health
curl http://localhost:8004/api/v1/health
```

## 🛡️ Security Checklist

- [ ] `.env` file with strong secrets (not in version control)
- [ ] JWT secret rotated regularly
- [ ] HTTPS enabled in production
- [ ] PostgreSQL user password strong and unique
- [ ] CORS origins restricted to known domains
- [ ] API rate limiting enabled
- [ ] Database backups configured
- [ ] Logs aggregated and monitored
- [ ] Security headers set in FastAPI middleware
- [ ] Input validation on all endpoints

## 📝 Troubleshooting

### Container fails to start
```bash
# Check logs
docker-compose logs rag

# Rebuild container
docker-compose build --no-cache rag
docker-compose up rag
```

### Database connection refused
```bash
# Verify PostgreSQL is running
docker-compose ps postgres

# Check database URL in .env
cat .env | grep DATABASE_URL

# Try connecting directly
docker-compose exec postgres psql -U aiengineering -d aiengineering
```

### Port already in use
```bash
# Find process using port 8001
lsof -i :8001

# Stop the service
docker-compose down

# Start again with different port
docker-compose up -p "8101:8001" rag
```

---

For more information, see [README.md](../README.md) and [QUICK_START.md](../QUICK_START.md)
