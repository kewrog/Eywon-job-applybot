from datetime import datetime, timedelta, timezone
import uuid
from typing import Any, Dict, Optional, Union
from jose import jwt
from jose.exceptions import JWTError
from passlib.context import CryptContext
from app.core.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT token configuration
ALGORITHM = "HS256"


def _create_token(payload: Dict[str, Any], expires_delta: Optional[timedelta], token_type: str) -> str:
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=15))
    to_encode = payload.copy()
    to_encode.update({"exp": expire, "type": token_type, "jti": to_encode.get("jti") or uuid.uuid4().hex})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(data: dict, expires_delta: Union[timedelta, None] = None) -> str:
    """Create JWT access token with type=access."""
    return _create_token(data, expires_delta, token_type="access")


def create_refresh_token(data: dict, expires_delta: Union[timedelta, None] = None) -> str:
    """Create JWT refresh token with type=refresh (defaults to 30 days)."""
    return _create_token(data, expires_delta or timedelta(days=30), token_type="refresh")


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify JWT token and return payload dict (sub, type, token_version, etc.)."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        if not payload.get("sub"):
            return None
        return payload
    except JWTError:
        return None


def get_token_id(token: str) -> Optional[str]:
    payload = verify_token(token)
    if not payload:
        return None
    return payload.get("jti")


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)
