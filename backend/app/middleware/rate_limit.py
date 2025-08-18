from __future__ import annotations

import time
from typing import Dict, Tuple

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import settings
from app.core.cache import get_redis


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Very simple in-memory fixed-window rate limiter.

    Keyed by authenticated user id if available, otherwise by client IP.
    Enforces settings.RATE_LIMIT_PER_MINUTE and settings.RATE_LIMIT_PER_HOUR.

    Note: This is per-process and non-persistent; suitable for single-instance dev.
    """

    # store: key -> {
    #   "minute": (window_start_epoch, count),
    #   "hour": (window_start_epoch, count)
    # }
    _counters: Dict[str, Dict[str, Tuple[int, int]]] = {}

    async def dispatch(self, request: Request, call_next):
        # Skip docs and static
        path = request.url.path
        if path.startswith("/docs") or path.startswith("/redoc") or path.startswith("/openapi"):
            return await call_next(request)

        key = await self._make_key(request)
        now = int(time.time())

        # minute window
        minute_window = now // 60
        hour_window = now // 3600

        # Redis path if configured
        r = None
        try:
            r = get_redis()
        except Exception:
            r = None

        if r is not None:
            # Use Redis INCR with TTL per window
            m_key = f"rl:m:{key}:{now//60}"
            h_key = f"rl:h:{key}:{now//3600}"
            try:
                m_count = int(r.incr(m_key))
                if r.ttl(m_key) < 0:
                    r.expire(m_key, 60)
                h_count = int(r.incr(h_key))
                if r.ttl(h_key) < 0:
                    r.expire(h_key, 3600)
            except Exception:
                m_count = h_count = 0
            if m_count > settings.RATE_LIMIT_PER_MINUTE or h_count > settings.RATE_LIMIT_PER_HOUR:
                return Response(
                    content="Rate limit exceeded. Try again later.",
                    status_code=429,
                    media_type="text/plain",
                )
            response = await call_next(request)
            response.headers["X-RateLimit-Limit-Minute"] = str(settings.RATE_LIMIT_PER_MINUTE)
            response.headers["X-RateLimit-Remaining-Minute"] = str(max(0, settings.RATE_LIMIT_PER_MINUTE - m_count))
            response.headers["X-RateLimit-Limit-Hour"] = str(settings.RATE_LIMIT_PER_HOUR)
            response.headers["X-RateLimit-Remaining-Hour"] = str(max(0, settings.RATE_LIMIT_PER_HOUR - h_count))
            return response

        data = self._counters.get(key, {})

        m_start, m_count = data.get("minute", (minute_window, 0))
        if m_start != minute_window:
            m_start, m_count = minute_window, 0

        h_start, h_count = data.get("hour", (hour_window, 0))
        if h_start != hour_window:
            h_start, h_count = hour_window, 0

        # Check limits
        if m_count >= settings.RATE_LIMIT_PER_MINUTE or h_count >= settings.RATE_LIMIT_PER_HOUR:
            return Response(
                content="Rate limit exceeded. Try again later.",
                status_code=429,
                media_type="text/plain",
            )

        # increment and save
        m_count += 1
        h_count += 1
        self._counters[key] = {"minute": (m_start, m_count), "hour": (h_start, h_count)}

        response = await call_next(request)
        # Include simple headers
        remaining_min = max(0, settings.RATE_LIMIT_PER_MINUTE - m_count)
        remaining_hour = max(0, settings.RATE_LIMIT_PER_HOUR - h_count)
        response.headers["X-RateLimit-Limit-Minute"] = str(settings.RATE_LIMIT_PER_MINUTE)
        response.headers["X-RateLimit-Remaining-Minute"] = str(remaining_min)
        response.headers["X-RateLimit-Limit-Hour"] = str(settings.RATE_LIMIT_PER_HOUR)
        response.headers["X-RateLimit-Remaining-Hour"] = str(remaining_hour)
        return response

    async def _make_key(self, request: Request) -> str:
        # Try to extract user id from token via scope state set by auth dependency (if present later)
        # Fallback to client host
        # In our codebase, dependencies read token inside routes; for middleware we use header presence only.
        auth = request.headers.get("authorization") or ""
        client = request.client.host if request.client else "unknown"
        # Use a coarse key to avoid exploding memory: per user token hash or IP
        if auth.lower().startswith("bearer "):
            token_hash = hash(auth[7:])
            return f"usr:{token_hash}"
        return f"ip:{client}"
