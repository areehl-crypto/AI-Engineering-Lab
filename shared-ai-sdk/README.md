# Shared AI SDK

Centralized library for all AI Engineering Lab services.

## Features

- **Configuration Management** - Centralized settings with environment variable loading
- **Database** - SQLAlchemy session management with connection pooling
- **Authentication** - JWT token generation and verification
- **Logging** - Structured JSON logging for observability
- **Utilities** - Helper functions for pagination, hashing, ID generation

## Installation

```bash
pip install -e shared-ai-sdk/
```

## Usage

```python
from shared_ai_sdk import settings, get_db, get_logger, create_access_token

# Get logger
logger = get_logger(__name__)

# Use settings
logger.info(f"Environment: {settings.environment}")

# Generate token
token = create_access_token(user_id="user123")
```

## API Reference

See [../architecture/shared-sdk.md](../architecture/shared-sdk.md) for detailed documentation.
