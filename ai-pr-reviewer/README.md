# AI Pull Request Reviewer

AI-powered GitHub PR analysis with context awareness, using RAG (Retrieval-Augmented Generation) to provide intelligent code reviews with architecture understanding.

## Quick Start

### Prerequisites
- Python 3.10+
- PostgreSQL database
- GitHub API token
- OpenAI API key

### Installation

```bash
cd ai-pr-reviewer
pip install -e .
```

### Configuration

Set environment variables:
```bash
export DATABASE_URL="postgresql://user:password@localhost/pr_db"
export GITHUB_TOKEN="your-github-token"
export OPENAI_API_KEY="your-key-here"
```

### Running the Service

```bash
uvicorn ai_pr_reviewer.src.main:app --reload --port 8003
```

Visit http://localhost:8003/docs for API documentation.

## Features

- **Intelligent Code Reviews**: AI-powered analysis of pull requests
- **Context-Aware**: Uses RAG to consider repository architecture and patterns
- **GitHub Integration**: Automatic fetching of PR diffs and repo context
- **Review Scoring**: Comprehensive scoring with issue categorization
- **Metrics Tracking**: Precision, recall, and confidence scoring

## API Endpoints

### Reviews
- `POST /api/v1/reviews/pr` - Trigger PR review
- `GET /api/v1/reviews` - List all reviews

## Architecture

Integrates with GitHub API, uses RAG for context retrieval, and leverages the shared-ai-sdk for common utilities including database and authentication.
