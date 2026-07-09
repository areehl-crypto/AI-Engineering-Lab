"""
JWT-based authentication utilities
"""
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
import jwt
from pydantic import BaseModel

from shared.config import settings
from shared.logging import get_logger

logger = get_logger(__name__)
security = HTTPBearer()


class TokenPayload(BaseModel):
    """JWT token payload"""
    sub: str  # subject (user_id)
    iat: datetime  # issued at
    exp: datetime  # expiration


def create_access_token(user_id: str) -> str:
    """
    Create a JWT access token
    
    Args:
        user_id: User identifier
    
    Returns:
        Encoded JWT token
    """
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=settings.jwt_expiration_hours)
    
    payload = {
        "sub": user_id,
        "iat": now.isoformat(),
        "exp": expires.isoformat(),
    }
    
    token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    
    return token


def verify_token(token: str) -> TokenPayload:
    """
    Verify and decode JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        Decoded token payload
    
    Raises:
        HTTPException: If token is invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        return TokenPayload(**payload)
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired",
        )
    except jwt.InvalidTokenError as e:
        logger.error(f"Invalid token: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )


async def get_current_user(credentials: HTTPAuthCredentials = Depends(security)) -> str:
    """
    FastAPI dependency to extract and verify user from JWT
    
    Args:
        credentials: HTTP bearer credentials
    
    Returns:
        User ID
    
    Raises:
        HTTPException: If authentication fails
    """
    token = credentials.credentials
    payload = verify_token(token)
    return payload.sub


class AuthService:
    """Service for authentication operations"""

    @staticmethod
    def generate_token(user_id: str) -> dict:
        """Generate access token for user"""
        token = create_access_token(user_id)
        return {
            "access_token": token,
            "token_type": "bearer",
        }

    @staticmethod
    def validate_token(token: str) -> Optional[str]:
        """
        Validate token and return user_id if valid
        
        Args:
            token: JWT token
        
        Returns:
            User ID if valid, None otherwise
        """
        try:
            payload = verify_token(token)
            return payload.sub
        except HTTPException:
            return None
