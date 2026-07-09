"""
Shared AI SDK - Centralized library for AI Engineering Lab services
"""

from .config import settings, get_settings, Settings
from .database import Base, SessionLocal, engine, get_db, init_db, drop_db
from .auth import (
    create_access_token,
    verify_token,
    get_current_user,
    AuthService,
    TokenPayload,
)
from .logging import get_logger
from .utils import (
    generate_id,
    hash_string,
    deterministic_assignment,
    format_json_safe,
    truncate_string,
    RateLimit,
    PaginationParams,
    paginate_query,
)

__version__ = "1.0.0"
__all__ = [
    "settings",
    "get_settings",
    "Settings",
    "Base",
    "SessionLocal",
    "engine",
    "get_db",
    "init_db",
    "drop_db",
    "create_access_token",
    "verify_token",
    "get_current_user",
    "AuthService",
    "TokenPayload",
    "get_logger",
    "generate_id",
    "hash_string",
    "deterministic_assignment",
    "format_json_safe",
    "truncate_string",
    "RateLimit",
    "PaginationParams",
    "paginate_query",
]
