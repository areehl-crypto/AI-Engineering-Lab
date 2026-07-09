# Experimentation Platform

Production A/B testing with statistical rigor and CUPED (Controlled Variable using Pre-Experiment Data) for variance reduction.

## Quick Start

### Prerequisites
- Python 3.10+
- PostgreSQL database

### Installation

```bash
cd experimentation-platform
pip install -e .
```

### Configuration

Set environment variables:
```bash
export DATABASE_URL="postgresql://user:password@localhost/exp_db"
```

### Running the Service

```bash
uvicorn experimentation_platform.src.main:app --reload --port 8004
```

Visit http://localhost:8004/docs for API documentation.

## Features

- **A/B Testing**: Create and manage statistically rigorous A/B tests
- **Power Analysis**: Calculate required sample sizes for desired power and effect size
- **Statistical Testing**: Built-in support for two-proportion and continuous metric tests
- **CUPED**: Variance reduction using pre-experiment data
- **User Assignment**: Deterministic and stratified random assignment algorithms

## API Endpoints

### Experiments
- `POST /api/v1/experiments` - Create A/B test experiment
- `POST /api/v1/experiments/{exp_id}/start` - Start experiment
- `GET /api/v1/experiments` - List experiments
- `POST /api/v1/events` - Log experiment events
- `POST /api/v1/power-analysis` - Perform power analysis

## Architecture

Uses SQLAlchemy ORM with PostgreSQL for data persistence, SciPy for statistical analysis, and integrates with shared-ai-sdk for common utilities.
