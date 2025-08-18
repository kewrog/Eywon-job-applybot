from __future__ import annotations

from typing import Optional

from app.core.config import settings

_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is not None:
        return _redis_client
    if not settings.REDIS_URL:
        return None
    try:
        import redis  # type: ignore

        _redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
        # Ping to verify
        try:
            _redis_client.ping()
        except Exception:
            return None
        return _redis_client
    except Exception:
        return None
