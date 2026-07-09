# Quick Start Guide

## One-Minute Setup

### Option 1: Docker Compose (Easiest)

```bash
# 1. Navigate to project
cd c:\AI-Engineering-Lab

# 2. Create environment file
copy .env.example .env

# 3. Start all services
docker-compose up -d

# 4. Verify services are running
docker-compose ps

# 5. Access services
# RAG System: http://localhost:8001/api/docs
# Evaluation: http://localhost:8002/api/docs
# PR Reviewer: http://localhost:8003/api/docs
# Experimentation: http://localhost:8004/api/docs
```

### Option 2: Local Development

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment file
copy .env.example .env

# 4. Start PostgreSQL and Redis (Docker only, optional)
docker-compose up postgres redis qdrant -d

# 5. In separate terminals:
# Terminal 1
uvicorn projects.production_rag.src.main:app --port 8001 --reload

# Terminal 2
uvicorn projects.evaluation_framework.src.main:app --port 8002 --reload

# Terminal 3
uvicorn projects.pr_reviewer.src.main:app --port 8003 --reload

# Terminal 4
uvicorn projects.experimentation_platform.src.main:app --port 8004 --reload
```

## Testing the Services

### 1. Get Authentication Token

```bash
# Create a token
curl -X POST http://localhost:8001/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123"}'

# Response will include access_token
```

### 2. Upload a Document (RAG System)

```bash
TOKEN="your_token_here"

# Create a test file
echo "This is a test document about AI and machine learning. AI is transforming the world." > test.txt

# Upload
curl -X POST http://localhost:8001/api/v1/documents/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@test.txt"
```

### 3. Search Documents

```bash
TOKEN="your_token_here"

curl -X POST http://localhost:8001/api/v1/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "AI machine learning", "top_k": 5}'
```

### 4. Create A/B Experiment

```bash
TOKEN="your_token_here"

curl -X POST http://localhost:8004/api/v1/experiments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Homepage Button Test",
    "target_metric": "conversion_rate",
    "baseline_value": 0.05,
    "minimum_lift": 0.15
  }'
```

### 5. Log Experiment Event

```bash
curl -X POST http://localhost:8004/api/v1/events \
  -H "Content-Type: application/json" \
  -d '{
    "experiment_id": "ab_xxx",
    "user_id": "user123",
    "event_type": "conversion",
    "metric_value": 1.0
  }'
```

## Common Commands

### View Service Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f rag

# Last 100 lines
docker-compose logs --tail=100
```

### Stop Services

```bash
# Stop all
docker-compose down

# Stop specific
docker-compose stop rag
```

### Run Tests

```bash
# All tests
pytest tests/ -v

# Specific file
pytest tests/test_rag.py -v

# With coverage
pytest tests/ --cov=. --cov-report=html
```

### Access Database

```bash
# Connect to PostgreSQL
psql -U aiengineering -h localhost -d aiengineering

# Common queries
SELECT * FROM documents;
SELECT * FROM eval_experiments;
SELECT * FROM exp_experiments;
SELECT * FROM pr_pull_requests;
```

### View Redis

```bash
# Connect to Redis
redis-cli -h localhost

# Common commands
KEYS *
INFO
DBSIZE
FLUSHALL
```

## Troubleshooting

### Port Already in Use

```bash
# Find process using port
netstat -ano | findstr :8001  # Windows
lsof -i :8001  # Mac/Linux

# Kill process (Windows)
taskkill /PID <PID> /F
```

### Database Connection Error

```bash
# Check if PostgreSQL is running
docker-compose ps

# Check connection string in .env
cat .env | grep DATABASE_URL

# Try connecting directly
psql -U aiengineering -h localhost
```

### Python Import Errors

```bash
# Ensure correct Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Out of Disk Space

```bash
# Clean up Docker
docker system prune -a

# Remove volume data
docker-compose down -v
```

## API Documentation

Once services are running, visit:

- **RAG System** - http://localhost:8001/api/docs
- **Evaluation Framework** - http://localhost:8002/api/docs
- **PR Reviewer** - http://localhost:8003/api/docs
- **Experimentation Platform** - http://localhost:8004/api/docs

Each endpoint is interactive with built-in "Try it out" functionality.

## Performance Tips

1. **Batch operations** - Use batch embedding endpoints
2. **Caching** - Redis is available for rate limiting
3. **Async** - All I/O operations are async
4. **Connection pooling** - PostgreSQL uses pooling by default
5. **Vector indexing** - Qdrant handles indexing automatically

## Next Steps

1. Explore the architecture in [architecture.md](architecture.md)
2. Read implementation details in [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
3. Set up your IDE with Python 3.12 support
4. Add your API keys to .env file
5. Start experimenting with the APIs!

## Need Help?

- Check README.md for detailed documentation
- Review test files for usage examples
- Visit API docs at /api/docs endpoints
- Check logs with `docker-compose logs`

---

**Ready to go! 🚀**
