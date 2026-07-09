# LLM Evaluation Framework

Compare and evaluate multiple LLM models with comprehensive metrics including accuracy, latency, cost, hallucination rate, faithfulness, and relevance.

## Quick Start

### Prerequisites
- Python 3.10+
- PostgreSQL database
- OpenAI API key (or other LLM provider)

### Installation

```bash
cd llm-eval-framework
pip install -e .
```

### Configuration

Set environment variables:
```bash
export DATABASE_URL="postgresql://user:password@localhost/eval_db"
export OPENAI_API_KEY="your-key-here"
```

### Running the Service

```bash
uvicorn llm_eval_framework.src.main:app --reload --port 8002
```

Visit http://localhost:8002/docs for API documentation.

## Features

- **Model Comparison**: Evaluate multiple LLM models on the same test cases
- **Comprehensive Metrics**: Track accuracy, latency, cost, and hallucination rates
- **Experiment Management**: Create, run, and track evaluation experiments
- **Regression Testing**: Detect performance regressions between prompt versions
- **Integration**: Works with OpenAI, Claude, and other LLM providers

## API Endpoints

### Experiments
- `POST /api/v1/experiments` - Create new experiment
- `GET /api/v1/experiments` - List all experiments
- `GET /api/v1/experiments/{exp_id}` - Get experiment details

## Architecture

Uses SQLAlchemy ORM with PostgreSQL for data persistence and integrates with the shared-ai-sdk for common utilities.
