"""
Shared utilities and helpers
"""
import hashlib
import json
from typing import Any, Optional
from datetime import datetime
import uuid


def generate_id(prefix: str = "") -> str:
    """Generate unique ID with optional prefix"""
    unique_id = str(uuid.uuid4()).replace("-", "")
    if prefix:
        return f"{prefix}_{unique_id}"
    return unique_id


def hash_string(text: str) -> str:
    """Generate SHA256 hash of string"""
    return hashlib.sha256(text.encode()).hexdigest()


def deterministic_assignment(user_id: str, experiment_id: str) -> str:
    """
    Deterministic user assignment for experiments
    
    Args:
        user_id: User identifier
        experiment_id: Experiment identifier
    
    Returns:
        "control" or "treatment"
    """
    hash_input = f"{user_id}:{experiment_id}"
    hash_value = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)
    return "treatment" if hash_value % 2 == 0 else "control"


def format_json_safe(obj: Any) -> str:
    """
    Convert object to JSON string with safe serialization
    
    Args:
        obj: Object to serialize
    
    Returns:
        JSON string
    """
    def default_handler(o: Any) -> str:
        if isinstance(o, datetime):
            return o.isoformat()
        if isinstance(o, (set, frozenset)):
            return list(o)
        return str(o)

    return json.dumps(obj, default=default_handler)


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate string to max length with suffix"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


class RateLimit:
    """Simple in-memory rate limiter (use Redis for production)"""

    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict[str, list[datetime]] = {}

    def is_allowed(self, key: str) -> bool:
        """Check if request is allowed for key"""
        now = datetime.utcnow()
        
        if key not in self.requests:
            self.requests[key] = []
        
        # Remove old requests outside window
        cutoff = now - __import__("datetime").timedelta(seconds=self.window_seconds)
        self.requests[key] = [t for t in self.requests[key] if t > cutoff]
        
        if len(self.requests[key]) < self.max_requests:
            self.requests[key].append(now)
            return True
        
        return False


class PaginationParams:
    """Pagination parameters"""

    def __init__(self, skip: int = 0, limit: int = 100):
        self.skip = max(0, skip)
        self.limit = min(max(1, limit), 1000)  # Max 1000 items

    def to_offset(self) -> tuple[int, int]:
        """Convert to offset and limit"""
        return self.skip, self.limit


def paginate_query(query: Any, skip: int = 0, limit: int = 100) -> tuple[Any, dict]:
    """
    Apply pagination to query
    
    Args:
        query: SQLAlchemy query
        skip: Number of items to skip
        limit: Maximum items to return
    
    Returns:
        Paginated query and pagination metadata
    """
    params = PaginationParams(skip, limit)
    offset, lim = params.to_offset()
    
    total = query.count()
    items = query.offset(offset).limit(lim).all()
    
    metadata = {
        "total": total,
        "skip": offset,
        "limit": lim,
        "pages": (total + lim - 1) // lim,
    }
    
    return items, metadata
